"""Ampliación de gestión V6 a partir del canon aprobado, los originales y V5."""
from collections import defaultdict
import re
from uuid import NAMESPACE_URL, uuid5

from openpyxl.utils.datetime import from_excel

from hito1.comunas_v5 import norm_comuna
from hito1.diagnostico import normalizar
from hito1.validacion_v7 import segmentos
from .comentarios_co import ADICIONALES, AUSENCIA, causal, municipios
from .comunas import AUTO, INSUF, MANUAL, contexto, identidad

ESQUEMA = 'H2.1-25F-CO-AV-V6'
G2_INTERNO = ('Inconsistencia interna de comunas sobrantes (G2). No fue consultada a la '
              'Empresa Distribuidora en la solicitud original.')
# Llaves de C25, no filtros abiertos sobre nombres de alimentadores.
DESTINOS_G3 = (
    ('CO-010', 'CO-010', range(7086,7090), 'pichilemu', 'LD', {'la estrella','paredones'}),
    ('CO-011', 'CO-011', range(1975,1979), 'mallermo', 'LD', {'la estrella','pumanque','santa cruz'}),
    ('CO-016', 'CO-015', (269,270), 'chillancito', 'LD', {'florida'}),
    ('CO-281', 'CO-281', (751,), 'ancul', 'RE', {'gorbea','loncoche'}),
)
EXCLUSIONES = {'CO-047':(6320,'21970'), 'CO-083':(165,'33030'), 'CO-219':(452,'1441')}
PREGUNTAS = {
    'CO-002':'¿Qué pronunciamiento documentado de CEC corresponde al paño de LA OBRA y acredita su cobertura habitual?',
    'CO-036':'¿La respuesta de MONTE PATRIA de la S/E 2163 puede aplicarse a C25-5855 de la S/E 578? ¿Qué antecedente concilia ambas identificaciones?',
    'CO-054':'¿Quién acredita la titularidad de NINQUIHUE y cuál candidato RE de CGE en COCHARCAS, si existe, corresponde a los LD?',
    'CO-132':'¿Quién acredita la titularidad de LONCOCHE y corresponde evaluar HUISCAPI para los LD en la misma S/E de CGE?',
    'CO-187':'¿Cuál es el titular y el respaldo de cobertura del LD en PANAMERICANA/FRONTERA/CERRILLOS frente a la respuesta de ARICA?',
    'CO-209':'¿Qué instalación y respaldo corresponden al LD PUENTE ALTO (TEC)/CAMILO HENRÍQUEZ frente a la respuesta ANDALIÉN/CONCEPCIÓN?',
    'CO-255':'¿Qué antecedente acredita la titularidad de CANADA y permite identificar un RE de CGE en SANTA RAQUEL?',
    'CO-282':'¿La fila de QUILPUÉ corresponde al paño 4602 o al 23757 y se solapa con C25-4694? ¿Basta el respaldo vigente?',
    'CO-285':'¿La propuesta de PUCHUNCAVÍ requiere alta, rectificación o apertura sin duplicar los 2,87 MW de C25-4806, conservando el CPPH informado de 0?',
    'CO-337':'¿Qué comuna corresponde al RE con SIN INFORMACION y qué antecedente confirma su identidad frente a los tres LD de CASABLANCA?',
    'CO-378':'¿Qué antecedente valida que el paño 33438 de la S/E 676 informada corresponde a los cinco C25 de la S/E 794?',
}


def observaciones(texto):
    return [(cláusula,m[2]) for cláusula in segmentos(texto) if (m:=ADICIONALES.fullmatch(cláusula))]


def retirar(texto, cláusulas):
    if not cláusulas or not any(t in cláusulas for t in segmentos(texto)):
        return texto
    return ' '.join(t for t in segmentos(texto) if t not in cláusulas) or 'NO APLICA'


def identidad_g2(clave):
    token='/'.join(('EAF 089-2025','2451','Comunas','G2',*clave))
    return f'DXI-{uuid5(NAMESPACE_URL,token)}'


def internos_g2(trabajo, h1, histórico, canon, registro):
    """Censar el BO cotejado y agrupar por ficha, conservando el DXI previo."""
    casos = {}
    clave_dxi = {}
    literals = {}
    for ref in histórico:
        dxi = ref['DXI']
        x=casos.setdefault(dxi,{'DXI':dxi,'histórico':True,'referencias':[],'C25':set(),'claves':set(),'comunas':set()})
        x['referencias'].append(ref)
        x['comunas'].add(norm_comuna(ref['Comuna']))
        for c in ref['C25 acreditados']:
            k=contexto(trabajo.filas[c])
            previo=clave_dxi.setdefault(k,dxi)
            if previo!=dxi:
                raise ValueError(f'Claves históricas G2 con más de un DXI: {k}')
            x['C25'].add(c)
            x['claves'].add(k)

    for c,r in h1.items():
        obs=observaciones(r['AO'])
        if not obs:
            continue
        k=contexto(trabajo.filas[c])
        dxi=clave_dxi.get(k) or identidad_g2(k)
        if dxi not in casos:
            casos[dxi]={'DXI':dxi,'histórico':False,'referencias':[],'C25':set(),'claves':{k},'comunas':set()}
        x=casos[dxi]
        x['C25'].add(c)
        # Conservar todo el literal histórico, incluso grafías locales no homologadas.
        for _,lista in obs:
            x['comunas'].update(norm_comuna(v) for v in re.split(r'[,;]+|\s+y\s+',lista,flags=re.I) if v.strip())
        literals[c]=obs

    nombres={str(x['ID Dx']):x['Dx'] for k in ('trazas G1','G3','G2') for x in canon['comunas'][k]}
    usados={x['ID común'] for x in canon['casos'] if x['Eje código']=='2'}
    num=max(int(x.split('-')[1]) for x in usados)
    if len(set(registro.values()))!=len(registro) or usados & set(registro.values()) or set(registro)-casos.keys():
        raise ValueError('Registro persistente de G2 incompatible con el corte')
    num=max(num,*(int(x.split('-')[1]) for x in registro.values())) if registro else num
    for dxi in sorted(casos,key=lambda d: (not casos[d]['histórico'],sorted(casos[d]['claves']),d)):
        x=casos[dxi]
        if dxi not in registro:
            num+=1
            registro[dxi]=f'CO-{num:03d}'
        x['ID CO']=registro[dxi]
        x['C25']=sorted(x['C25'])
        x['claves']=sorted(x['claves'])
        x['comunas']=sorted(x['comunas'])
        x['referencias'].sort(key=lambda r:r['Referencia'])
        ejemplos=[trabajo.filas[c] for c in x['C25']]
        x['alimentador']=ejemplos[0]['E']
        x['Dx']=next((r.get('Dx') for r in x['referencias'] if r.get('Dx')),None) or nombres.get(str(ejemplos[0]['H']),str(ejemplos[0]['H']))
    return sorted(casos.values(),key=lambda x:int(x['ID CO'][3:])),literals


def correspondencias(trabajo, diag, h1, anterior):
    por_co=defaultdict(list)
    for q in diag.values():
        por_co[q['ID común']].append(q)
    ampliar, excluir, controles = {}, defaultdict(set), []
    for origen,padre,nums,alimentador,tipo,esperadas in DESTINOS_G3:
        qs=[q for q in por_co[padre] if q.get('comuna consultada') in esperadas and
            any(causal(f['literal'])=='CO-08' for f in q['fuentes'])]
        if {q['comuna consultada'] for q in qs}!=esperadas:
            raise ValueError(f'Fuentes CO-08 insuficientes para el alcance aprobado de {padre}')
        for n in nums:
            c=f'C25-{n:04d}'
            r=trabajo.filas[c]
            k=contexto(r)
            grupo_original=[q for q in por_co[origen] if c in q['reservas']]
            admitidos=set().union(*(municipios(m[1],trabajo.catalogo) for t in segmentos(h1[c]['AO'])
                                    if (m:=AUSENCIA.fullmatch(t))))
            for q in qs:
                if k[:4]!=identidad(q['identidad'])[:4]:
                    raise ValueError(f'Clave eléctrica divergente para el ajuste G3 aprobado {c}')
            if not (k[-1]==alimentador and r['I']==tipo and admitidos==esperadas and grupo_original):
                raise ValueError(f'El original no confirma la atribución aprobada {c}: {k}')
            for q in qs:
                vec=[trabajo.filas[i] for i in q['C25 acreditados']]
                if vec:
                    episodio=any((x['U'],x['V'])==(r['U'],r['V']) for x in vec)
                else:
                    tiempos=tuple(str(from_excel(float(r[k])))[:19] for k in ('U','V','W'))
                    episodio=any(v['referencia_C25']==c and tuple(v[k] for k in ('AI','AJ','AK'))==tiempos
                                 for v in q['vínculos canónicos'])
                if not episodio:
                    raise ValueError(f'El episodio de {c} es distinto en {q["ID consulta"]}')
            ampliar[c]=(padre,qs,esperadas)
            excluir[c].update(q['DXQ'] for q in grupo_original)
            controles.append({'C25':c,'origen':origen,'destino':padre,'clave real':k,'tipo cliente':r['I'],
                             'episodio':str(r['V']),'comunas':sorted(esperadas),
                             'consultas':[q['ID consulta'] for q in qs],'respuestas':[q['fuentes'] for q in qs],
                             'original':h1[c]['AO'],'V5':anterior[c]['AO'],'resultado':'Correspondencia comprobada'})
    for padre,(n,paño) in EXCLUSIONES.items():
        c=f'C25-{n:04d}'
        r=trabajo.filas[c]
        qs=[q for q in por_co[padre] if c in q['reservas']]
        if not qs or str(r['D'])!=paño or h1[c]['AO']!='NO APLICA' or any(q['identidad']['Paño']==paño for q in qs):
            raise ValueError(f'Exclusión inconcluyente: {c}')
        excluir[c].update(q['DXQ'] for q in qs)
        controles.append({'C25':c,'origen':padre,'destino':None,'clave real':contexto(r),'episodio':str(r['V']),
                          'consultas':[q['ID consulta'] for q in qs],'respuestas':[q['fuentes'] for q in qs],
                          'original':h1[c]['AO'],'V5':anterior[c]['AO'],'resultado':'Candidato de contexto excluido'})
    return ampliar,excluir,controles


def explicación_pendientes(diag, excluidos, trabajo, h1, anterior):
    sal={}
    for q in diag.values():
        excluir={c for c,dxs in excluidos.items() if q['DXQ'] in dxs}
        reservas={c:m for c,m in q['reservas'].items() if c not in excluir}
        if q['curso']==AUTO and not reservas:
            continue
        co=q['ID común']
        destino=set(q['C25 acreditados'])|{c for c in reservas if c in h1 and co in (h1[c]['AV'] or '').split(' | ')}
        orig=sal.setdefault(co,{'curso':INSUF if q['curso']==INSUF else MANUAL,'pregunta':PREGUNTAS.get(co),
                                'motivos':[], 'C25':set(),'Dx':q['Dx'],'identidad':q['identidad'],'consultas':[]})
        if not orig['pregunta']:
            orig['pregunta']=f"¿Qué antecedente confirma el alcance de {q['Alimentador']} para resolver la reserva {', '.join(reservas)}?"
        orig['C25'].update(destino)
        orig['motivos'].append(q['motivo'])
        orig['consultas'].append({'ID consulta':q['ID consulta'],'DXQ':q['DXQ'],'recepción':q['recepción'],
                                  'curso histórico':q['curso'],'fuentes':q['fuentes'],'reservas':reservas})
    for co,p in sal.items():
        p['C25']=sorted(p['C25'])
        p['destinos Manual']=[c for c in p['C25'] if co!='CO-337' or
                              norm_comuna(trabajo.filas[c].get('Z'))=='sin informacion']
        p['filas']={c:{'comuna física':trabajo.filas[c].get('Z'),'clave cálculo':contexto(trabajo.filas[c]),
                       'tipo cliente':trabajo.filas[c].get('I'),'AO H1':h1[c]['AO'],'AO V5':anterior[c]['AO']} for c in p['C25']}
    return sal


def texto_co08(texto, comunas, catálogo):
    quitadas=set()
    def cláusula(t):
        m=AUSENCIA.fullmatch(t)
        if not m:
            return t
        alcance=municipios(m[1],catálogo)
        afectadas=alcance & comunas
        if not afectadas:
            return t
        quitadas.update(afectadas)
        otras=alcance-afectadas
        if not otras:
            return None
        nombres=', '.join(catálogo.get(x,x.upper()) for x in sorted(otras))
        return f"Respecto a la falta de {'la comuna' if len(otras)==1 else 'las comunas'} {nombres} la Empresa Distribuidora indica que {m[2].rstrip('.')}."
    partes=[p for t in segmentos(texto) if (p:=cláusula(t))]
    if quitadas!=comunas:
        raise ValueError(f'No se separaron todas las cláusulas CO-08: {comunas-quitadas}')
    return ' '.join(partes) or 'NO APLICA'


def aplicar_plan(trabajo, canon, h1, anterior, modelo, registro):
    diag=modelo['diagnóstico por DXQ']
    casos_g2,observadas=internos_g2(trabajo,h1,modelo['diferencias G2'],canon,registro)
    ampliar,excluir,pruebas=correspondencias(trabajo,diag,h1,anterior)
    manual=explicación_pendientes(diag,excluir,trabajo,h1,anterior)
    g2_por_fila=defaultdict(set)
    for k in casos_g2:
        for c in k['C25']:
            g2_por_fila[c].add(k['ID CO'])
    manual_por_fila=defaultdict(dict)
    for co,x in manual.items():
        for c in x['destinos Manual']:
            manual_por_fila[c][co]=x['curso']
    final,relaciones,especiales={}, {}, {}
    for c,a in anterior.items():
        r=h1[c]
        ids=set((a['AV'] or '').split(' | '))-{''}
        ids.update(g2_por_fila[c])
        ids.update(manual_por_fila[c])
        if c in ampliar:
            padre,qs,cms=ampliar[c]
        códigos=set((a['BB'] or '').split(' | '))-{''}
        # Una reserva de contexto era el origen exclusivo del metadato en estas filas.
        for dxq in excluir[c]:
            q=diag[dxq]
            if c not in q['C25 acreditados'] and q['ID común'] not in manual_por_fila[c]:
                ids.discard(q['ID común'])
        if c in ampliar:
            ids.add(padre)
            códigos.add('G3 – CO-08')
        elif excluir[c] and not ids:
            códigos.clear()
        if g2_por_fila[c]:
            códigos.add('G2 – CO-09')
        candidatas={p for p,_ in observaciones(a['AO'])}
        if candidatas and c not in observadas:
            raise ValueError(f'Una cláusula G2 vigente no se acredita en BO original: {c}')
        ao=retirar(a['AO'],candidatas)
        if 'CO-337' in manual_por_fila[c]:
            # Sólo se mantiene la falta de pronunciamiento original del RE.
            # H de CASABLANCA sigue acreditada para los LD con comuna física.
            ao=r['AO']
        if c in ampliar:
            ao=texto_co08(ao,cms,trabajo.catalogo)
        # Un CEN G1 sin ficha no puede crear un padre fuera de la ampliación
        # aprobada G2. Se presenta como antecedente manual en el catálogo.
        if not ids and códigos:
            if códigos!={'G1-C'} or 'no se pronuncia' not in normalizar(a['AO']):
                raise ValueError(f'Gestión CO sin relación acreditada: {c}, {códigos}')
            especiales[c]={'estado':'Manual para revisión de antecedente sin ficha',
                           'clave':contexto(trabajo.filas[c]),'AO H1':r['AO'],'AO V6':ao,
                           'pregunta':'¿Existe una solicitud o un pronunciamiento para este alimentador, empresa y paño que permita identificar el caso?',
                           'fuente':'02 identificado, BO cotejado con H1 y canon sin relación histórica'}
            códigos.clear()
        curso=None
        if códigos:
            cursos=set(manual_por_fila[c].values())
            curso=MANUAL if MANUAL in cursos else INSUF if INSUF in cursos else AUTO
        if ao!=r['AO'] and not códigos:
            raise ValueError(f'Corrección de AO sin caso de gestión conservado: {c}')
        final[c]={'AO':ao,'AV':' | '.join(sorted(ids)) or None,'BB':' | '.join(sorted(códigos)) or None,
                  'BC':curso,'BD':('APLICADO' if ao!=r['AO'] else 'NO APLICADO') if códigos else None,
                  'BE':r['AO'] if códigos else None}
        relaciones[c]=sorted(ids)
    for v in pruebas:
        v['V6']=final[v['C25']]['AO']
        v['AV V6']=final[v['C25']]['AV']
    return final,relaciones,casos_g2,observadas,pruebas,manual,especiales
