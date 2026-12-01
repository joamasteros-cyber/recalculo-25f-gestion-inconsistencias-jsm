"""Ensayos V7 reproducibles: sólo copias locales y decisiones sintéticas."""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import subprocess
import sys

from hito1.auditoria_v7 import auditar, datos_resultados
from hito1.canon_v7 import agrupar_acciones, validar
from hito1.exportacion_v6 import (
    CALCULADAS, ORIGINALES, abrir_json, cambio_en, escribir_copia, guardar_json, leer_bd,
    valores_json,
)
from hito1.exportacion_v7 import PLAN, componer, contrato_v7, preflight
from hito1.motor_v6 import BD, Libro, archivo_sha, bytes_xml, c25, celdas, filas, snapshot, S
from hito1.validacion_v7 import ID_ORIGINAL, Reglas, al_segundo, componer_comentario, segmentos, texto, tupla
from scripts.verificar_v6 import agregar_candidata, candidata, orden, reescribir, revisar_extraccion


def mkplan(ct,ediciones=(),**campos):
    return {'esquema':PLAN,'ligera_sha256':ct['ligera_sha256'],'canon_sha256':ct['canon_sha256'],
            'aprobado por':'Matriz de ensayo V7','fecha de decisión':'2026-12-01',
            'decisión':'Autorización de ensayo aislado, sin aplicación al cálculo real',
            'ediciones':list(ediciones),**campos}


def edicion(c,k,a,b,q,e='Ensayo sintético con una aprobación formal'):
    return {'C25':c,'campo':k,'antes':valores_json({k:a})[k],'después':valores_json({k:b})[k],
            'DXQ':[q],'evidencia':e}


def candidato_ediciones(ref,p,datos,ediciones):
    def cambiar(_,h,t):
        rr=filas(h)
        for c,m in ediciones.items():
            cambio_en(rr[datos[c].fila],m)
    candidata(ref,p,cambiar)


def alta_plan(registro,campos,c):
    base={k:v for k,v in registro.valores.items() if k not in CALCULADAS and v is not None}
    base.update(campos)
    return {'C25':c,'valores':valores_json(base),'ID común':[],
            'evidencia':'Ensayo aislado con antecedentes de referencia'}


def comprobacion_alta(motor,reglas,datos):
    with Libro(motor) as b:
        p={tupla(r,('C','D','E','F','G')) for r in snapshot(b,'Puntos',{'C','D','E','F','G','N'}).values() if r.get('N') not in (None,'NO ESTA')}
        sup=[r for r in snapshot(b,'BD Suministradores',{'A','B','C','D','E','F','G','H','I','J','N'}).values() if r.get('A')==2451 and isinstance(r.get('J'),Decimal)]
    por=defaultdict(list)
    for e in sup:
        por[tupla(e,('D','E','F','G','H'))].append(e)
    elegidos={}
    for c,entrada in datos.items():
        r=entrada.valores
        typ=r['I']
        if typ in elegidos or typ not in ('RE','LD'):
            continue
        if r['V'] is None or r['W'] is None or not r['W']>=r['V'] or not r['V']>=r['U']:
            continue
        if r['S'] is None or (typ=='RE' and r['Q'] is None and r['R'] is None) or (typ=='LD' and r['P'] is None):
            continue
        if any(r[k] in (None,'') for k in ('B','C','D','E','F','G','H','I','J','Z','AA','AM')):
            continue
        if texto(r['Z']) not in reglas.catalogo or tupla(r,('F','G','H','I','J')) not in p:
            continue
        llave=tupla(r,('F','G','H','I','J'))
        if typ=='LD' and (len(por[llave])!=1 or por[llave][0]['J']!=1):
            continue
        elegidos[typ]=(c,entrada,por[llave][0] if typ=='LD' else None)
        if len(elegidos)==2:
            return elegidos
    raise AssertionError('Faltan precedentes RE y LD con identidad y catálogo concordante')


def buscar_rectificacion(datos,reglas):
    llaves=defaultdict(list)
    for c,x in datos.items():
        v=x.valores
        if v['I']=='RE' and v['D'] and v['W'] and v['V'] and v['W']>=v['V'] and texto(v['Z']) in reglas.catalogo:
            llaves[tupla(v,('B','C','F','G','H','I','J','Z'))].append((c,v))
    for grupo in llaves.values():
        for c,v in grupo:
            qs=sorted(reglas.vinculos[c])
            if not qs:
                continue
            for _,a in grupo:
                if a['D']!=v['D'] and all(a.get(k) for k in ('D','E')):
                    return c,qs[0],{'D':a['D'],'E':a['E']}
    raise AssertionError('Falta un precedente para el ensayo de rectificación')


def preparar_interop(motor,ref,canon,carpeta):
    carpeta.mkdir(exist_ok=False)
    ct=contrato_v7(motor,ref,canon)
    guardar_json(carpeta/'contrato.json',ct)
    can=abrir_json(canon)
    validar(can)
    reglas=Reglas(motor,can,{})
    with Libro(ref) as l:
        _,datos,e=leer_bd(l)
        assert not e
    return ct,can,reglas,datos


def probar(motor,ref,canon,raiz,solo=None):
    ct,can,reglas,datos=preparar_interop(motor,ref,canon,raiz)
    original=archivo_sha(motor)
    casos=[]
    indice=[]
    def ejecutar(nombre,path,plan,conforme,causa=None,aud=False):
        if solo and nombre not in solo:
            return
        pp=raiz/f'{nombre}.plan.json'
        guardar_json(pp,plan)
        inf=raiz/f'{nombre}.preflight.json'
        out=raiz/f'{nombre}.motor.xlsx'
        cli=[sys.executable,'-m','hito1.exportacion_v7','exportar','--motor',str(motor),'--referencia',str(ref),
             '--canon',str(canon),'--candidata',str(path),'--contrato',str(raiz/'contrato.json'),
             '--plan',str(pp),'--informe',str(inf),'--salida',str(out)]
        llamado=subprocess.run(cli,capture_output=True,text=True)
        r=abrir_json(inf)
        motivos=[e['causa'] for e in r['bloqueos']]
        print(nombre,llamado.returncode,motivos[:5],flush=True)
        assert (llamado.returncode==0)==conforme and out.exists()==conforme,(nombre,motivos,llamado.stderr)
        assert not causa or any(causa.lower() in m.lower() for m in motivos),(nombre,motivos)
        assert archivo_sha(motor)==original
        row={'ensayo':nombre,'salida CLI':llamado.returncode,'causa esperada':causa,'causas observadas':motivos,
             'existe copia':out.exists(),'causal conforme':True,'motor inalterado':True}
        if aud:
            v=auditar(motor,ref,path,out,r)
            guardar_json(raiz/f'{nombre}.auditoria.json',v)
            assert v['dictamen']=='CONFORME',(nombre,v['diferencias incompatibles'][:8])
            row['auditoría independiente']=v['dictamen']
            indice.append({'nombre':nombre,'motor':out.name,'candidata':path.name,'preflight':inf.name,
                           'plan':pp.name,'SHA-256':archivo_sha(out)})
        casos.append(row)
    p=raiz/'ordenado.xlsx'
    candidata(ref,p,orden)
    ejecutar('00-sin-cambios-ordenado',p,{},True,aud=True)
    for nombre,mut in [('T03-C25-duplicado',{'BA':'C25-1547'}),('T04-ID-modificado',{'AX':'ME-0001'})]:
        p=raiz/f'{nombre}.xlsx'
        candidato_ediciones(ref,p,datos,{'C25-1544':mut})
        ejecutar(nombre,p,{},False,'duplicado' if nombre.startswith('T03') else 'id común')
    c='C25-1544'
    b=datos[c].valores
    qq=next(o['DXQ'] for a in can['acciones'] if a['C25']==c and a['campo']=='W' for o in a['alternativas'][0]['orígenes'])
    casos_mal=[
        ('T05-AM-total','AM','NO APLICA','bloque acreditado'),
        ('T08a-comuna','Z','COMUNA A','Comuna sin homologación'),
        ('T08b-segmento','AA','INVALIDO','Segmento zonal'),
        ('T09-fecha','W',Decimal('46500'),'fuera del episodio'),
        ('T10-anticipación','W',b['W']-Decimal('0.002'),'sin mecanismo'),
        ('T11-disponibilidad','V',b['V']+Decimal('0.002'),'alcance incompleto'),
        ('T13a-pérdida','S',None,'Falta pérdida de consumo o Cpph'),
        ('T13b-potencia','P',Decimal('-10'),'Potencia o energía negativa'),
        ('T18-identidad','D',Decimal(15866),'identidad o cálculo protegido')]
    for n,k,x,motivo in casos_mal:
        p=raiz/f'{n}.xlsx'
        candidato_ediciones(ref,p,datos,{c:{k:x}})
        ejecutar(n,p,mkplan(ct,[edicion(c,k,b[k],x,qq)]),False,motivo)
    # Conserva todas las referencias originales de dos DXQ al materializar el grupo.
    alcances={'C25-0543','C25-0544','C25-1544','C25-1547','C25-7614','C25-7618','C25-7620','C25-7626'}
    alcances |= {c for c,x in datos.items() if x.valores['E']=='CHONCHI-NOTUCO' and al_segundo(x.valores['W'])==al_segundo(datos['C25-1544'].valores['W'])}
    aqui={}
    ed=[]
    for a in can['acciones']:
        c,k=a['C25'],a['campo']
        if c not in alcances or a['estado']!='Propuesta':
            continue
        x=a['alternativas'][0]
        valor=Decimal(x['después']) if k=='W' else x['después']
        if datos[c].valores[k]==valor:
            continue
        aqui.setdefault(c,{})[k]=valor
        for o in x['orígenes']:
            ed.append(edicion(c,k,datos[c].valores[k],valor,o['DXQ'],o['archivo/fila'] or 'Propuesta canónica'))
    assert componer(mkplan(ct,ed),reglas)==componer(mkplan(ct,list(reversed(ed))),reglas)
    assert any(len(r['DXQ'])==2 for r in componer(mkplan(ct,ed),reglas))
    p=raiz/'mecanismos.xlsx'
    candidato_ediciones(ref,p,datos,aqui)
    ejecutar('T07-mecanismos-y-grupo',p,mkplan(ct,ed),True,aud=True)
    p=raiz/'conflicto.xlsx'
    candidato_ediciones(ref,p,datos,aqui)
    copia=dict(ed[0],**{'después':'0' if ed[0]['campo']=='W' else 'CONFLICTO'})
    ejecutar('T21-conflicto',p,mkplan(ct,[*ed,copia]),False,'conflicto' if copia['campo']!='W' else 'incompatibles')
    # Un respaldo G3 literal y su clause original se validan desde el diagnóstico, no desde el plan.
    co=None
    for (c,q),valores in reglas.comunas.items():
        orig=datos[c].valores['AO']
        if not isinstance(orig,str):
            continue
        for s in segmentos(orig):
            for respuesta in sorted(valores):
                fin=orig.replace(s,respuesta,1)
                if fin!=orig and reglas.validar_texto(c,'AO',orig,fin,{'DXQ':[q]}):
                    co=(c,q,orig,fin)
                    break
            if co:
                break
        if co:
            break
    assert co is not None
    c,q,orig,fin=co
    p=raiz/'comunas.xlsx'
    candidato_ediciones(ref,p,datos,{c:{'AO':fin}})
    ejecutar('T12-comuna-y-anomalías-ajenas',p,mkplan(ct,[edicion(c,'AO',orig,fin,q)]),True,aud=True)
    p=raiz/'clausula-omitida.xlsx'
    candidato_ediciones(ref,p,datos,{c:{'AO':'NO APLICA'}})
    ejecutar('T06-cláusula-ajena',p,mkplan(ct,[edicion(c,'AO',orig,'NO APLICA',q)]),False,'cláusula')
    c,q,mv=buscar_rectificacion(datos,reglas)
    antes=datos[c].valores
    rect={'C25':c,'identidad antes':valores_json({k:antes[k] for k in ID_ORIGINAL}),
          'identidad después':valores_json({k:mv.get(k,antes[k]) for k in ID_ORIGINAL}),
          'DXQ':[q],'evidencia':'Ensayo sobre dos fichas acreditadas. Se conservó el consumo físico.', 'lote C25':[c]}
    p=raiz/'rectificacion.xlsx'
    candidato_ediciones(ref,p,datos,{c:mv})
    ejecutar('T19-rectificación',p,mkplan(ct,rectificaciones_identidad=[rect]),True,aud=True)

    candidatos=comprobacion_alta(motor,reglas,datos)
    ajustes={}
    fila_alta=[]
    for i,tipo in enumerate(('RE','LD'),7670):
        c,r,s=candidatos[tipo]
        cambios={'W':r.valores['W']+Decimal('0.00263657407'),'Y':'ENSAYO SINTÉTICO V7'}
        fila_alta.append((r.fila,c25(i),cambios))
        ajustes[c25(i)]=alta_plan(r,cambios,c25(i))
    p=raiz/'altas.xlsx'
    candidata(ref,p,lambda *a:agregar_candidata(*a,fila_alta))
    ejecutar('T16-altas-RE-LD',p,mkplan(ct,altas=list(ajustes.values())),True,aud=True)
    cr,rr,ss=candidatos['LD']
    for n,d,cause in [('T14-paño-de-otra-instalación',{'D':Decimal(15866)},'Relación eléctrica'),
                       ('T15-cliente-incompatible',{'J':Decimal(76073162)},'Puntos'),
                       ('T17-alta-duplicada',{'W':rr.valores['W']},'duplicidad')]:
        campos={**fila_alta[1][2],**d}
        p=raiz/f'{n}.xlsx'
        candidata(ref,p,lambda *a:agregar_candidata(*a,[(rr.fila,'C25-7670',campos)]))
        ejecutar(n,p,mkplan(ct,altas=[alta_plan(rr,campos,'C25-7670')]),False,cause)
    guardar_json(raiz/'ensayos.json',indice)
    guardar_json(raiz/'verificaciones.json',casos)


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('motor','referencia','canon','carpeta'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--solo',nargs='+')
    a=p.parse_args()
    probar(a.motor,a.referencia,a.canon,a.carpeta,a.solo)


if __name__=='__main__':
    main()
