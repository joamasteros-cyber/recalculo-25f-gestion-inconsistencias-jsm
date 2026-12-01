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
from .canon_v7 import cobertura, cobertura_canon, validar, VERSION as V7
from .comunas_v5 import norm_comuna
from .comunas_v8 import comunas
from .diagnostico_v5 import escribir_comunas
from .exportacion_v6 import abrir_json, guardar_json
from .exportacion_v7 import contrato_v7
from .gestion_v3 import escribir_gestion, MAESTRO
from .mecanismos_v8 import mecanismos
from .motor_v6 import Libro, archivo_sha, snapshot, c25, BD, LIGERA
from .negocio_v8 import Fuentes, Trabajo
from .reportes import BASE, CONSOLIDADO, REPORTE, excel_reportes, matriz
from .sensibilidad import SENSIBILIDAD

VERSION='H1-25F-V8'
PAQUETE='06 Paquete técnico Hito 1 V8.zip'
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


def preparar(base,datos,motor,sec,manifiesto,destino,evidencia):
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
    t=Trabajo(c,bd,Fuentes(datos))
    ejes_revisados={'Alimentadores','Comunas','Mecanismos'}
    for r in c['respuesta literal y excepciones']:
        if r['Eje'] in ejes_revisados and r.get('Datos alineados'):
            t.fuentes.confirmar(r)
    co=comunas(t,cat)
    me=mecanismos(t)
    al=alimentadores(t,palos)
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
    c.update({'versión':VERSION,'fuente V7':archivo_sha(base/ARCHIVO_V7),'preparación potencial por DXQ':list(t.preparacion.values()),
              'transiciones V7–V8':t.transiciones,'comunas V8':co,'alimentadores V8':al,'mecanismos V8':me})
    validar(c,VERSION)
    nuevo=matriz(c['consultas'],c['respuestas para reportes'])
    assert resumen_v7[:2]==nuevo[:2], 'La recepción cambió sin nueva fuente'
    if {q['DXQ'] for q in c['consultas'] if q['Respuesta']=='Automático potencial'}!=set(t.preparacion):
        raise ValueError('La preparación no concilia con el universo automático potencial')
    destino.mkdir(exist_ok=True,parents=True)
    evidencia.mkdir(exist_ok=True,parents=True)
    for x in CONSERVADOS:
        copyfile(base/x,destino/x)
    assert validar_proyeccion(c,destino/LIGERA,destino/BASE)==cob
    escribir_gestion(destino/MAESTRO,c['casos'])
    escribir_comunas(destino,c['comunas'])
    excel_reportes(destino/REPORTE,c['consultas'],c['respuestas para reportes'],PAQUETE)
    nombre=evidencia/'diagnostico-vigente.json'
    guardar_json(nombre,c)
    guardar_json(evidencia/'contrato.json',contrato_v7(motor,destino/LIGERA,nombre,VERSION))
    guardar_json(evidencia/'transiciones.json',t.transiciones)
    guardar_json(evidencia/'fuentes-primarias.json',t.fuentes.huella)
    resumen={'V7 por eje':resumen_v7[1:3],'V8 por eje':nuevo[1:3],'preparación V8 por eje':[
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
    for x in ('base','datos','motor','sec','manifiesto','destino','evidencia'):
        p.add_argument('--'+x,type=Path,required=True)
    a=p.parse_args()
    r=preparar(a.base,a.datos,a.motor,a.sec,a.manifiesto,a.destino,a.evidencia)
    print({k:v for k,v in r.items() if k in ('ME','AL','AL DXI','proyección','literales cotejados')})


if __name__=='__main__':
    main()
