"""Integra y publica el diagnóstico de negocio V8 sin escribir el motor."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile

from .alimentadores_v8 import alimentadores, destino_nombre
from .auditoria_v6 import auditar_ligera
from .canon_v7 import cobertura, cobertura_canon, validar, ids, VERSION as V7
from .comunas_v5 import norm_comuna
from .comunas_v8 import comunas
from .diagnostico_v5 import ANTECEDENTES, CARPETA_COMUNAS
from .exportacion_v6 import abrir_json, guardar_json
from .exportacion_v7 import contrato_v7
from .gestion_v3 import escribir_gestion, MAESTRO
from .mecanismos_v8 import mecanismos
from .motor_v6 import Libro, archivo_sha, snapshot, c25, BD, LIGERA
from .negocio_v8 import Fuentes, Trabajo
from .reportes import BASE, CONSOLIDADO, REPORTE, excel_reportes, matriz
from .sensibilidad import SENSIBILIDAD

VERSION='H1-25F-V8.1'
PAQUETE='06 Paquete técnico Hito 1 V8.1.zip'
PAQUETE_V8='06 Paquete técnico Hito 1 V8.zip'
ARCHIVO_V7='06 Paquete técnico Hito 1 V7.zip'
CANON='canonico/diagnostico-vigente.json'
CONSERVADOS=(CONSOLIDADO,BASE,LIGERA,SENSIBILIDAD)
ACREDITADA='Acreditada'
PENDIENTE='Pendiente de acreditar respuesta o alcance'


def comprobar_referencia(base,manifiesto,motor,sec):
    huellas=manifiesto['producto canónico y versión']
    valores=(huellas['motor_sha256'],huellas['ligera_sha256'])
    if valores!=(archivo_sha(motor),archivo_sha(base/LIGERA)):
        raise ValueError('Motor o ligera fuera de la referencia V7')
    if archivo_sha(sec)!='9fe8cf19806799a12bcd683f3f3b86c0026ac6a7ede8441b343b28750c057bb7':
        raise ValueError('SEC fuera de la referencia auditada')
    productos={x['nombre']:x['sha256'] for x in manifiesto['productos']}
    for k in (ARCHIVO_V7,*CONSERVADOS):
        if archivo_sha(base/k)!=productos[k]:
            raise ValueError(f'Producto V7 con huella distinta: {k}')
    with ZipFile(base/ARCHIVO_V7) as z:
        datos=z.read(CANON)
        if sha256(datos).hexdigest()!=huellas['canon_sha256']:
            raise ValueError('El canon auditado V7 no coincide')
        return json.loads(datos)


def validar_proyeccion(v8,ligera,sec):
    l=cobertura(ligera)
    s=cobertura(sec)
    can=cobertura_canon(v8['vínculos'])
    if set(l)!=set(v8['mapa C25']) or set(s)!=set(l):
        raise ValueError('C25 faltantes, nuevos o renumerados')
    for k,valor in l.items():
        for e,r in valor.items():
            if set(r)!=set(can[k].get(e,())) or e in ('CO','AL','ME') and r!=s[k][e]:
                raise ValueError(f'{k}: cambió una relación acreditada de {e}')
    return {'C25':len(l),'relaciones':{e:sum(len(r[e]) for r in l.values()) for e in ('CO','AL','ME','SE','LD')}}


def integrar(t,cat,palos,proyeccion):
    c=t.canon
    co=comunas(t,cat)
    me=mecanismos(t)
    al=alimentadores(t,palos,proyeccion)
    for q in c['consultas']:
        q['Recepción visible']=ACREDITADA if q['recepción']==ACREDITADA else PENDIENTE
    for caso in c['casos']:
        detalle=t.tareas.get(caso['DXI'])
        pendientes=[t.q[q]['ID consulta'] for q in caso['DXQ'] if t.q[q]['recepción']!=ACREDITADA]
        if pendientes:
            detalle=[*(detalle or ()), f"{PENDIENTE}: {', '.join(pendientes)}. Conciliar con los antecedentes recibidos."]
        if detalle:
            campo='Alcance' if caso['Eje código']=='3' else 'Consulta realizada'
            caso[campo]=' '.join(str(x or '').strip() for x in [caso[campo],*detalle]).strip()
    c['preparación potencial por DXQ']=list(t.preparacion.values())
    c['preparación no acreditada por contenido']=list(t.reservas_contenido.values())
    c.update({'comunas V8':co,'alimentadores V8':al,'mecanismos V8':me})
    return co,me,al


def proyeccion_destinos(ligera,identificada):
    with Libro(ligera) as l:
        filas={r['BA']:{'fila ligera':n,'AL':ids(r.get('AW')),'AP':r['AP']}
               for n,r in l.stream(BD,fin=7660,cols={'BA','AW','AP'}) if r.get('BA')}
    with Libro(identificada) as l:
        for n,r in l.stream('Consolidado',fin=7669,cols={'BR'}):
            c=c25(n)
            if c in filas:
                filas[c].update({'fila identificada':n,'BR':r.get('BR')})
    return filas


def verificar_auditada(ruta, manifiesto):
    productos={r['nombre']:r['sha256'] for r in manifiesto['productos']}
    nombres=(*CONSERVADOS,MAESTRO,REPORTE,PAQUETE_V8,
             *(f'{CARPETA_COMUNAS}/{x}' for x in ANTECEDENTES))
    for nombre in nombres:
        if archivo_sha(ruta/nombre)!=productos[nombre]:
            raise ValueError(f'El producto V8 no coincide con el manifiesto: {nombre}')
    with ZipFile(ruta/PAQUETE_V8) as z:
        datos=z.read(CANON)
    if sha256(datos).hexdigest()!=manifiesto['canon y contrato']['canon_sha256']:
        raise ValueError('El canon V8 no coincide con la referencia')
    canon=json.loads(datos)
    validar(canon,'H1-25F-V8')
    return canon


def transiciones_81(antes, despues):
    planos={}
    for v,c in [(0,antes),(1,despues)]:
        qs={x['DXQ']:x for x in c['consultas']}
        ps={x['DXQ']:x for x in c['preparación potencial por DXQ']}
        ps.update({x['DXQ']:x for x in c.get('preparación no acreditada por contenido',())})
        al={x['DXQ']:x for x in c['alimentadores V8']['propuestas AL']}
        me={x['DXQ']:x['propuesta'] for x in c['planes por consulta']}
        casos={x['DXI']:x for x in c['casos']}
        for dxq,q in qs.items():
            a=al.get(dxq,{})
            m=me.get(dxq,{})
            prep=ps.get(dxq,{})
            dato={'clase':q['Respuesta'],'preparación':prep.get('estado'),
                  'C25':prep.get('C25'),'motivo de preparación':prep.get('motivo'),
                  'alcance propuesta AL':a.get('alcance'),
                  'descriptor ME':{k:m[k] for k in ('regla','acción') if k in m},
                  'tareas DXI':[{'DXI':k,'ID común':casos[k]['ID común'],'tratamiento':casos[k]['Tratamiento'],
                      'tarea':casos[k]['Alcance'] if q['Eje']=='Mecanismos' else casos[k]['Consulta realizada']}
                     for k in q['padres']]}
            planos.setdefault(dxq,{})[v]=(q,dato)
    salida=[]
    for dxq,pares in sorted(planos.items()):
        q,a=pares[0]
        _,b=pares[1]
        campos=[k for k in a if a[k]!=b[k]]
        if campos:
            salida.append({'DXQ':dxq,'ID consulta':q['ID consulta'],'DXI':q['padres'],'Eje':q['Eje'],
                           'campos con cambio':campos,'V8':a,'V8.1':b})
    return salida


def preparar(base,datos,motor,sec,manifiesto,destino,evidencia,auditada,manifiesto_auditado,lectura_integral=False):
    anterior=verificar_auditada(auditada,abrir_json(manifiesto_auditado))
    c=comprobar_referencia(base,abrir_json(manifiesto),motor,sec)
    validar(c,V7)
    resumen_v7=matriz(c['consultas'],c['respuestas para reportes'])
    cob=validar_proyeccion(c,base/LIGERA,base/BASE)
    with Libro(motor) as m:
        bd={c25(n):r for n,r in snapshot(m,BD).items() if r.get('A')==2451 and r.get('B')=='EAF 089-2025'}
        catalogos=snapshot(m,'BDIT',{'Q','R','BU'})
    if sorted(bd)!=sorted(c['mapa C25']):
        raise ValueError('El motor no representa el universo de C25')
    cat={norm_comuna(x.get('BU')) for x in catalogos.values() if x.get('BU')}
    palos={x.get('Q'):destino_nombre(x.get('R')) for x in catalogos.values() if x.get('Q') and x.get('R')}
    t=Trabajo(c,bd,Fuentes(datos),lectura_integral=lectura_integral)
    ejes_revisados={'Alimentadores','Comunas','Mecanismos'}
    for r in c['respuesta literal y excepciones']:
        if r['Eje'] in ejes_revisados and r.get('Datos alineados'):
            t.fuentes.confirmar(r)
    co,me,al=integrar(t,cat,palos,proyeccion_destinos(auditada/LIGERA,auditada/BASE))
    cambios=transiciones_81(anterior,c)
    c.update({'versión':VERSION,'fuente V7':archivo_sha(base/ARCHIVO_V7),'fuente V8':archivo_sha(auditada/PAQUETE_V8),
              'transiciones V7–V8.1':t.transiciones,'transiciones V8–V8.1':cambios})
    validar(c,VERSION)
    nuevo=matriz(c['consultas'],c['respuestas para reportes'])
    assert resumen_v7[:2]==nuevo[:2], 'La recepción cambió sin nueva fuente'
    if {q['DXQ'] for q in c['consultas'] if q['Respuesta']=='Automático potencial'}!=set(t.preparacion):
        raise ValueError('La preparación no concilia con el universo automático potencial')
    destino.mkdir(exist_ok=True,parents=True)
    evidencia.mkdir(exist_ok=True,parents=True)
    for x in (*CONSERVADOS,*(f'{CARPETA_COMUNAS}/{x}' for x in ANTECEDENTES)):
        if x.startswith(CARPETA_COMUNAS+'/'):
            (destino/CARPETA_COMUNAS).mkdir(exist_ok=True)
        copyfile(auditada/x,destino/x)
    for k in ('mapa C25','vínculos','vínculos históricos G2','grupos','respuesta literal y excepciones',
              'rastro de filas recibidas','comunas'):
        if anterior[k]!=c[k]:
            raise ValueError(f'Cambió la referencia sin nueva evidencia: {k}')
    if matriz(anterior['consultas'],anterior['respuestas para reportes'])!=nuevo:
        raise ValueError('Cambió un reporte con el mismo corte auditado')
    assert validar_proyeccion(c,destino/LIGERA,destino/BASE)==cob
    escribir_gestion(destino/MAESTRO,c['casos'])
    excel_reportes(destino/REPORTE,c['consultas'],c['respuestas para reportes'],PAQUETE)
    nombre=evidencia/'diagnostico-vigente.json'
    guardar_json(nombre,c)
    guardar_json(evidencia/'contrato.json',contrato_v7(motor,destino/LIGERA,nombre,VERSION))
    guardar_json(evidencia/'transiciones.json',cambios)
    guardar_json(evidencia/'fuentes-primarias.json',t.fuentes.huella)
    resumen={'V8 por eje':matriz(anterior['consultas'],anterior['respuestas para reportes'])[1:3],
             'V8.1 por eje':nuevo[1:3],'preparación V8.1 por eje':[
        [k,s,v] for (k,s),v in sorted(Counter((x['Eje'],x['estado']) for x in t.preparacion.values()).items())],
        'CO':{'G1':len(co['censo G1']),'relaciones':len(co['relaciones basales']),'clases':co['resumen G1'],
               'G2':co['correcciones G2']},
        'ME':{k:len(v) for k,v in me.items()},'AL':{k:len(v) for k,v in al.items()},
        'AL DXI':dict(Counter(b['Tratamiento'] for b in c['casos'] if b['Eje código']=='1')),
        'literales cotejados':t.fuentes.celdas,'filas cotejadas':len(t.fuentes.comprobadas),
        'proyección':cob,'integridad ligera':auditar_ligera(destino/LIGERA)['comprobación'],
        'cierres aplicados':0,'correcciones reales':0}
    guardar_json(evidencia/'resumen.json',resumen)
    return resumen


def main():
    p=ArgumentParser(description=__doc__)
    for x in ('base','datos','motor','sec','manifiesto','destino','evidencia','auditada','manifiesto-auditado'):
        p.add_argument('--'+x,type=Path,required=True)
    a=p.parse_args()
    r=preparar(a.base,a.datos,a.motor,a.sec,a.manifiesto,a.destino,a.evidencia,a.auditada,a.manifiesto_auditado)
    print({k:v for k,v in r.items() if k in ('ME','AL','AL DXI','proyección','literales cotejados')})


if __name__=='__main__':
    main()
