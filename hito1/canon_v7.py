"""Diagnóstico V7, vínculos acreditados y propuestas sin ejecutar."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile

from openpyxl.utils.datetime import from_excel, to_excel

from .diagnostico_v6 import leer_csv
from .exportacion_v6 import guardar_json
from .gestion_v3 import MAESTRO, escribir_gestion
from .motor_v6 import BD, CONCEPTOS, LIGERA, Libro, archivo_sha, c25, extraer_ligera, jvalor, snapshot
from .validacion_v7 import al_segundo, componer_comentario, cortes, horas_texto, tupla
from .reportes import BASE, CONSOLIDADO, REPORTE, excel_reportes, matriz
from .sensibilidad import SENSIBILIDAD

VERSION='H1-25F-V7'
PAQUETE='06 Paquete técnico Hito 1 V7.zip'
PAQUETE_V6='06 Paquete técnico Hito 1 V6.zip'
EJES=('CO','AL','ME','SE','LD')
V6='V6/diagnostico/'


def huella(obj):
    return sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'),default=jvalor).encode()).hexdigest()


def ids(texto):
    return sorted(set(str(texto or '').split(' | '))-{''})


def agrupar_acciones(brutas):
    acciones={}
    for fila in brutas:
        key=fila['C25'],fila['campo']
        valores=acciones.setdefault(key,{})
        firma=huella([fila['antes'],fila['después'],fila.get('alcance')])
        if firma not in valores:
            valores[firma]={'antes':fila['antes'],'después':fila['después'],'alcance':fila.get('alcance'),'orígenes':{}}
        ev=fila['origen']
        valores[firma]['orígenes'][huella(ev)]=ev
    resultado=[]
    for (c,k),variantes in sorted(acciones.items()):
        alternativas=[]
        for _,x in sorted(variantes.items()):
            alternativas.append({**x,'orígenes':[ev for _,ev in sorted(x['orígenes'].items())]})
        resultado.append({'C25':c,'campo':k,'estado':'Propuesta' if len(alternativas)==1 else 'Conflicto','alternativas':alternativas})
    return resultado


def grupos_acreditados(m):
    por_q={p['DXQ']:p for p in m['planes']}
    grupos=[]
    for g in m['grupos']:
        qs=g['DXQ']
        cc=set(g['candidatos ordenados'])
        pp=[por_q[q] for q in qs]
        acredita=(g['equivalente'] and len(qs)==len(cc)==g['filas de respuesta'] and bool(cc)
                  and all(not p['reserva'] and p['clasificación']=='Automático potencial' and
                          set(p['cambios autorizables'])==cc for p in pp)
                  and len({huella(p['cambios autorizables']) for p in pp})==1)
        comunes=sorted({k for p in pp for k in p['IDs común']})
        grupos.append({**g,'acreditado V7':acredita,'IDs común':comunes})
    return grupos


def cobertura(libro):
    datos={}
    with Libro(libro) as l:
        ligera=BD in l.hojas and 'Consolidado' not in l.hojas
        columnas=('AV','AW','AX','AY','AZ') if ligera else ('BV','BW','BX')
        for n,r in l.stream(BD if ligera else 'Consolidado',fin=7660 if ligera else 7669,cols=set(columnas)|{'BA'}):
            if n<(5 if ligera else 14):
                continue
            datos[r['BA'] if ligera else c25(n)]={e:ids(r.get(k)) for e,k in zip(EJES,columnas)}
    return datos


def vinculos(puente,grupos):
    resultado=[]
    for r in puente:
        if not r['ID común']:
            continue
        rol=r['rol']
        real=(r['materializado']=='True' and rol in ('Registro de origen','Registro de contexto','Registro potencialmente afectado')
              and r['ID común'][:2] in EJES[:3])
        resultado.append({**r,'estado vínculo':'Acreditado' if real else 'Contexto/candidato/reserva','grupo equivalente':''})
    for g in grupos:
        if not g['acreditado V7']:
            continue
        for c in g['candidatos ordenados']:
            for q in g['DXQ']:
                for k in g['IDs común']:
                    # La relación es muchos a muchos. Las columnas de rol no atribuyen una asignación individual.
                    resultado.append({'referencia_C25':c,'fila verificada':int(c[4:]),'rol':'Grupo equivalente acreditado',
                        'ID común':k,'id_consulta':q,'evidencia_y_limite':g['motivo'],
                        'estado vínculo':'Acreditado','grupo equivalente':g['grupo']})
    return resultado


def cobertura_canon(v):
    resultado=defaultdict(lambda:defaultdict(set))
    for r in v:
        if r['estado vínculo']=='Acreditado' and r['referencia_C25']:
            k=r['ID común']
            resultado[r['referencia_C25']][k[:2]].add(k)
    return resultado


def serial(v):
    return str(Decimal(str(to_excel(datetime.fromisoformat(v)))))


def acciones_brutas(m,bd):
    for plan in m['planes']:
        for c,ds in plan['cambios autorizables'].items():
            for k,v in ds.items():
                campo=CONCEPTOS[k]
                yield {'C25':c,'campo':campo,'antes':jvalor(bd[c].get(campo)),
                    'después':serial(v) if campo=='W' else v,
                    'alcance':{'grupo':plan['grupo'],'C25':c},
                    'origen':{'DXQ':plan['DXQ'],'DXI':plan['DXI'],'reglas':plan['reglas'],
                              'archivo/fila':plan['propuesta'].get('Localizador','')}}



def replicas_acreditadas(bd,brutas):
    familias=defaultdict(set)
    propuestas=defaultdict(list)
    for c,r in bd.items():
        if isinstance(r.get('AM'),str) and cortes(r['AM']):
            familias[tupla(r,('B','C','D','G','H','E','I','J','AM'))].add(c)
    for a in brutas:
        if a['campo']=='AM':
            propuestas[a['C25']].append(a)
    evidencias=[]
    reemplazar=set()
    nuevas=[]
    for llave,grupo in familias.items():
        involucradas={c for c in grupo if propuestas[c]}
        if len(grupo)<2 or not involucradas:
            continue
        original=llave[-1]
        horas={from_excel(al_segundo(bd[c]['W'])/86400) for c in grupo if al_segundo(bd[c].get('W')) is not None}
        partes=horas_texto(original,horas)
        univ={h for p in partes for h in p['horas']}
        aa=[a for c in sorted(involucradas) for a in propuestas[c]]
        acabados=sorted({x['después'] for x in aa})
        final=componer_comentario(original,acabados)
        demostrado=(len(horas)==len(grupo) and len(partes)==len(horas) and univ==horas and
                    all(len(p['horas'])==1 for p in partes) and final is not None and
                    all(p['pendiente'] or p['literal'].strip() in final for p in partes))
        evidencia={'C25':sorted(grupo),'activos':sorted(involucradas),'contexto':sorted(grupo-involucradas),
           'acreditado':demostrado,'antes':original,'después':final if demostrado else None,
           'cláusulas':[{**p,'horas':[h.isoformat() for h in p['horas']]} for p in partes]}
        evidencias.append(evidencia)
        if not demostrado:
            continue
        reemplazar|=involucradas
        for c in sorted(grupo):
            for a in aa:
                nuevas.append({**a,'C25':c,'antes':original,'después':final,
                               'alcance':{'réplica C25':sorted(grupo),'C25':c,'solo texto':c not in involucradas}})
    return [a for a in brutas if a['campo']!='AM' or a['C25'] not in reemplazar]+nuevas,evidencias

def validar(c, version=VERSION):
    if c.get('versión')!=version:
        raise ValueError('Diagnóstico de versión incompatible')
    casos,qs,rs=c['casos'],c['consultas'],c['respuestas para reportes']
    d={x['DXI']:x for x in casos}
    q={x['DXQ']:x for x in qs}
    if len(d)!=len(casos) or len(q)!=len(qs) or len({x['ID común'] for x in casos})!=len(d):
        raise ValueError('Claves duplicadas')
    if len({x['ID consulta'] for x in qs})!=len(q) or set(d)!={p for x in qs for p in x['padres']}:
        raise ValueError('Cardinalidad o padres incompatibles')
    for a,v in q.items():
        if not v['padres'] or any(p not in d or a not in d[p]['DXQ'] for p in v['padres']):
            raise ValueError(f'Consulta sin correspondencia {a}')
        if (v['recepción']=='Acreditada')!=(v['Respuesta']!='Sin respuesta'):
            raise ValueError(f'Diferencia entre recepción y clasificación {a}')
    for x in casos:
        if any(a not in q or x['DXI'] not in q[a]['padres'] for a in x['DXQ']):
            raise ValueError('Maestro y consultas incompatibles')
    if any((x.get('DXQ') and x['DXQ'] not in q) for x in rs):
        raise ValueError('Respuesta con consulta inexistente')
    conocidas={v['ID común'] for v in casos}
    for v in c['vínculos']:
        fila=v.get('referencia_C25')
        if (v['ID común'] not in conocidas or (v.get('id_consulta') and v['id_consulta'] not in q)
                or (v['estado vínculo']=='Acreditado' and (fila not in c['mapa C25']))):
            raise ValueError('Vínculo canónico incompatible')
    for a in c['acciones']:
        if a['C25'] not in c['mapa C25'] or any(o['DXQ'] not in q for v in a['alternativas'] for o in v['orígenes']):
            raise ValueError('Propuesta fuera del universo')
    for rows in matriz(qs,rs)[:2]:
        if any(n!=r+p for _,n,r,p,_ in rows):
            raise ValueError('Denominador de recepción incompatible')
    for rows in matriz(qs,rs)[2:4]:
        if any(n!=a+m+b for _,n,a,m,b,_ in rows):
            raise ValueError('Denominador de procesabilidad incompatible')


def construir(base,motor,carpeta,evidencia,diagnostico_reproducido):
    with ZipFile(base/PAQUETE_V6) as z, Libro(motor) as m:
        leer=lambda n:json.loads(z.read(n))
        casos=leer(V6+'gestion_V6.json')
        estados={x['DXQ']:x for x in leer(V6+'recepción_tratamiento_DXQ_V6.json')}
        padres=defaultdict(list)
        for x in casos:
            for q in x['DXQ']:
                padres[q].append(x['DXI'])
        anterior=json.loads(diagnostico_reproducido.read_text(encoding='utf-8'))
        consultas=[{**q,'ID consulta':estados[q['DXQ']]['ID consulta'],
                     'Respuesta':estados[q['DXQ']]['V6'],'recepción':estados[q['DXQ']]['recepción'],
                     'padres':sorted(padres[q['DXQ']])} for q in anterior['maestro']]
        for q in consultas:
            if q['ID consulta']=='AL-009-01':
                q['Motivo V7']='Conciliación manual del punto LD y la atribución a paño, acreditada en V6'
        rs=anterior['registros']
        for r in rs:
            if r.get('DXQ') and estados[r['DXQ']]['ID consulta']=='AL-009-01' and r['Tipo cliente']=='LD' and 'ID punto de suministro' in r['Brechas']:
                r['Clase']='Manual'
                r['Acción']='Conciliar la atribución al paño y evitar duplicidad del consumo LD'
        me=leer('mecanismos_bloques.json')
        grupos=grupos_acreditados(me)
        puente=vinculos(leer_csv(z,'puente_calculo.csv'),grupos)
        bd={c25(n):r for n,r in snapshot(m,BD).items() if 14<=n<=7669}
        bruto=list(acciones_brutas(me,bd))
        integradas,replicas=replicas_acreditadas(bd,bruto)
        preparacion=leer_csv(z,'ejecucion_potencial.csv')
        reserva_am={o['origen']['DXQ'] for rep in replicas if not rep['acreditado'] for o in bruto
                    if o['campo']=='AM' and o['C25'] in rep['activos']}
        transiciones=[]
        for fila in preparacion:
            q=fila['DXQ']
            if q in reserva_am and fila['estado']!='Bloqueada':
                transiciones.append({'DXQ':q,'ID consulta':fila['ID consulta'],'antes':fila['estado'],'V7':'Bloqueada',
                    'causa':'Ámbito de comentario replicado pendiente de acreditar'})
                fila['estado']='Bloqueada'
                fila['motivo']='Ámbito de comentario replicado pendiente de acreditar'
        ids_canon={x['ID común'] for x in casos}
        canon={'versión':VERSION,'fuente V6':archivo_sha(base/PAQUETE_V6),'motor':archivo_sha(motor),'casos':casos,'consultas':consultas,
               'respuesta literal y excepciones':leer('registros.json'),'respuestas para reportes':rs,
               'rastro de filas recibidas':leer_csv(z,'rastreo_filas_recibidas.csv'),'fuera de formato':leer('fuera_de_formato.json'),
               'vínculos':[v for v in puente if v['ID común'] in ids_canon],
               'vínculos históricos G2':[v for v in puente if 'G2_Comunas_Sobrantes' in v.get('evidencia_y_limite','') and not v.get('id_consulta')],
               'mapa C25':{c:int(c[4:]) for c in bd},'grupos':grupos,'planes por consulta':me['planes'],
               'inventario bloques V6 acreditado':me['inventario'],'acciones':agrupar_acciones(integradas),'réplicas AM':replicas,
               'preparación potencial por DXQ':preparacion,'transiciones de preparación V6–V7':transiciones,
               'comunas':leer('comunas_G1_G2_G3.json'),
               'reservas':{n:leer(V6+n+'.json') for n in ('reservas_G2_V6','reservas_G3_V6','pendientes_recepción_V6','suficiencia_V6')}}
    validar(canon)
    guardar_json(evidencia/'diagnostico-vigente.json',canon)
    reportados=matriz(consultas,rs)
    with ZipFile(base/PAQUETE_V6) as z:
        assert json.loads(json.dumps(reportados))==json.loads(z.read(V6+'tablas_ejecutivas_V6.json'))
    rel=cobertura_canon(canon['vínculos'])
    soporte=extraer_ligera(motor,carpeta/LIGERA,rel)
    av,sec,nuevo=(cobertura(x) for x in (base/LIGERA,base/BASE,carpeta/LIGERA))
    registros=[]
    for c in bd:
        if any(sec[c][k]!=nuevo[c][k] for k in EJES[:3]) or any(nuevo[c][k] for k in EJES[3:]):
            raise ValueError(f'Proyección incoherente para {c}')
        if any(nuevo[c][k]!=av[c][k] for k in EJES):
            registros.append({'C25':c,'fila original':int(c[4:]),'fila ligera':int(c[4:])-9,
                'SEC':sec[c],'V6':av[c],'V7':nuevo[c],
                'evidencia':[x for x in puente if x['referencia_C25']==c and x['grupo equivalente']]})
    guardar_json(evidencia/'censo-vinculos.json',registros)
    guardar_json(evidencia/'soportes.json',soporte)
    guardar_json(evidencia/'tablas-ejecutivas.json',reportados)
    guardar_json(evidencia/'navegacion-maestro.json',escribir_gestion(carpeta/MAESTRO,casos))
    excel_reportes(carpeta/REPORTE,consultas,rs,PAQUETE)
    for k in (CONSOLIDADO,BASE,SENSIBILIDAD):
        copyfile(base/k,carpeta/k)
    com='Antecedentes comunas'
    (carpeta/com).mkdir(exist_ok=True)
    for x in (base/com).glob('*.xlsx'):
        copyfile(x,carpeta/com/x.name)
    resumen={'filas recuperadas':len(registros),'relaciones nuevas':sum(len(x['V7']['ME'])-len(x['V6']['ME']) for x in registros),
             'equivalentes':sum(g['acreditado V7'] for g in grupos),'reservados':sum(not g['acreditado V7'] for g in grupos),
             'acciones brutas':len(bruto),'acciones únicas antes de réplicas':len(agrupar_acciones(bruto)),
             'acciones únicas':len(canon['acciones']), 'cohortes AM acreditadas':sum(x['acreditado'] for x in replicas),
             'cohortes AM reservadas':sum(not x['acreditado'] for x in replicas),
             'conflictos':sum(a['estado']=='Conflicto' for a in canon['acciones']),
             'reservas nuevas de preparación':len(transiciones),
             'DXQ':dict(Counter(q['Respuesta'] for q in consultas)),'DXI':dict(Counter(a['Tratamiento'] for a in casos)),
             'preparación potencial por eje':[[list(k),n] for k,n in sorted(Counter((x['Eje'],x['estado']) for x in preparacion).items())]}
    guardar_json(evidencia/'resumen.json',resumen)
    return canon


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('base','motor','carpeta','evidencia','diagnostico-reproducido'):
        p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args()
    construir(a.base,a.motor,a.carpeta,a.evidencia,a.diagnostico_reproducido)


if __name__=='__main__':
    main()
