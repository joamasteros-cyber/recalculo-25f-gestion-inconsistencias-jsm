"""Regenerar y cotejar H2.1 después de auditoría, sobre los libros comunes vigentes."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json

from openpyxl import load_workbook

from hito1.canon_v7 import validar
from hito1.canon_v821 import PAQUETE, VERSION
from hito1.exportacion_v6 import guardar_json
from hito1.motor_v6 import LIGERA, Libro, archivo_sha
from hito1.reportes import CONSOLIDADO
from .base_comun import registros
from .base_co_v4 import MAESTRO, aplicar, auditar, contrato, hoja_co
from .ejecutar_comunas import cotejar_emision, cotejar_identificada, IDENTIFICADA
from .entregables_co_v4 import PROPUESTAS, consultas, propuestas
from .libros_co import NUEVAS, HABITUAL, FORMULARIO
from .maestro_co_v4 import conciliar_maestros, escribir_maestro, verificar_maestro
from .revision_co_v4 import cambios_cobertura, plan_revision
from .semantica_co_v4 import ComunasV4

PAQUETE_V3='Paquete técnico H2.1 Comunas.zip'


def leer_02a(path,canon):
    b,_=registros(path,canon)
    with Libro(path) as l:
        for i,x in l.stream('BD Consolidado',cols={'BA','AV'}):
            if i>4 and x.get('BA'):
                b[x['BA']]['AV']=x.get('AV')
    return b


def preparar_trabajo(h1,datos,canon):
    vínculos=defaultdict(list)
    for r in canon['vínculos']:
        if r.get('eje')=='2' and r.get('id_consulta'):
            vínculos[r['id_consulta']].append(r)
    base,_=registros(h1/LIGERA,canon)
    cotejo=cotejar_identificada(h1/IDENTIFICADA,canon,base)
    trabajo=ComunasV4(canon,base,datos,vínculos)
    return trabajo,cotejo


def comparación_consultas(antes,después):
    with antes.open('rb') as x, después.open('rb') as y:
        a,b=load_workbook(x),load_workbook(y)
        h=b[HABITUAL]
        assert b.sheetnames==[HABITUAL,FORMULARIO]
        assert h.column_dimensions['I'].hidden and h.column_dimensions['I'].max==36
        src,dest=a[FORMULARIO],b[FORMULARIO]
        assert src.max_row==dest.max_row
        tipos=Counter()
        causas=next(d for d in dest.data_validations.dataValidation if d.formula1=='COCausales')
        for n in range(6,dest.max_row+1):
            assert all(src.cell(n,c).value==dest.cell(n,c).value for c in range(1,33))
            assert dest[f'AG{n}'].value
            tipo=dest[f'AH{n}'].value
            tipos[tipo]+=1
            assert (f'AD{n}' in causas.sqref)==(tipo=='Faltante')
        a.close()
        b.close()
    return dict(tipos)


def ejecutar(h1,v3,vigente,datos,destino,evidencia):
    if destino.resolve() in (h1.resolve(),v3.resolve(),vigente.resolve()):
        raise ValueError('Usar un directorio de salida separado')
    for p in (destino,evidencia):
        p.mkdir(parents=True,exist_ok=True)
    with ZipFile(h1/PAQUETE) as z:
        canon=json.loads(z.read('canonico/diagnostico-vigente.json'))
    validar(canon,VERSION)
    with ZipFile(v3/PAQUETE_V3) as z:
        previo=json.loads(z.read('plan-co.json'))['plan por C25']
    trabajo,cotejo=preparar_trabajo(h1,datos,canon)
    relectura=trabajo.ejecutar()
    cotejar_emision(trabajo)
    cobertura=cambios_cobertura(trabajo,relectura)
    referencia=leer_02a(v3/LIGERA,canon)
    with Libro(vigente/LIGERA) as live:
        actual={r['BA']:{'AV':r.get('AV'),'CO':r.get('AO')} for i,r in live.stream(hoja_co(live),cols={'AO','AV','BA'})
                if i>4 and r.get('BA')}
    if actual.keys()!=referencia.keys():
        raise ValueError('El universo C25 cambió en la copia común vigente')
    plan,censo,internas=plan_revision(trabajo,relectura,previo,referencia,trabajo.filas)
    if set(cotejo['divergencias de subestación derivada [02A, 02]']) & {c for c in plan if any(
        a.get('DXQ') and a['acción'] in ('Incorporación','Sustitución','Ratificación') for a in plan[c]['acciones']
    )}:
        raise ValueError('Atribución de respaldo en subestación divergente')
    hay_actualización=any(actual[c]['AV']!=referencia[c]['AV'] or actual[c]['CO']!=referencia[c]['CO'] for c in actual)
    m=vigente/MAESTRO
    incidencia={}
    with Libro(m) as lm:
        h=lm.parse(lm.hojas['Comunas'])
        from hito1.motor_v6 import celdas,filas
        if any(str(lm.valor(celdas(r).get('G'))).startswith('#gid=') for r in filas(h).values()):
            incidencia=conciliar_maestros(v3/MAESTRO,m)
            m=v3/MAESTRO
    destinos,prosa=escribir_maestro(m,destino/MAESTRO,trabajo,plan,internas)
    resumen_maestro=verificar_maestro(m,destino/MAESTRO,h1/CONSOLIDADO,canon,prosa)
    cambios=aplicar(vigente/LIGERA,destino/LIGERA,plan,destinos,segunda=hay_actualización)
    integridad=auditar(vigente/LIGERA,destino/LIGERA,plan,destinos,segunda=hay_actualización)
    h=consultas(vigente/NUEVAS,v3/NUEVAS,destino/NUEVAS,trabajo,cobertura)
    tipos=comparación_consultas(vigente/NUEVAS,destino/NUEVAS)
    nuevas=propuestas(datos,destino/PROPUESTAS,trabajo)
    for p in nuevas['propuestas']:
        p['datos íntegros']={k:v.isoformat() if hasattr(v,'isoformat') else v for k,v in p['datos íntegros'].items()}
    señales={lado:dict(Counter(k for r in censo.values() for k,v in r['señales '+lado].items() if v))
             for lado in ('V3','V4')}
    summary={'ejecución sobre V4':hay_actualización,'escrituras nueva pasada':cambios,'integridad':integridad,
             'incidencia maestro Drive':incidencia,'maestro H1 preservado':True,
             'AV por tipo':dict(Counter(p['tipo AV'] for p in plan.values())),
             'AO censo completo':señales,'casos con prosa':len(prosa),'navegación':resumen_maestro,
             'AO con intervención acreditada':sum(p['BB:BE'][2]=='APLICADO' for p in plan.values()),
             'correcciones CO-08 de cobertura':len(cobertura),'habituales y consultas':h,'tipos consulta':tipos,
             'propuestas':len(nuevas['propuestas']),'universo DXQ':len(trabajo.diagnostico),
             'curso':dict(Counter(d['curso'] for d in trabajo.diagnostico.values())),
             'reservas DXQ':sum(bool(d['reservas']) for d in trabajo.diagnostico.values()),
             'comparación con 02':cotejo,'cierres operativos':0,'altas':0,'EnS corregida':'NO CALCULADO'}
    ruta=evidencia/'plan-v4.json'
    guardar_json(ruta,{'C25':plan,'destinos':destinos,'correcciones de cobertura':list(cobertura.values())})
    guardar_json(evidencia/'contrato-v4.json',contrato(h1/LIGERA,v3/LIGERA,ruta))
    guardar_json(evidencia/'censo-comentarios-v4.json',censo)
    guardar_json(evidencia/'casos-v4.json',{'diagnóstico por DXQ':trabajo.diagnostico,'diferencias G2':trabajo.g2,'consultas':trabajo.consultas,
                                           'inventario H/E/C':trabajo.inventario,'prosa por caso':prosa})
    guardar_json(evidencia/'propuestas-v4.json',nuevas)
    guardar_json(evidencia/'resumen-v4.json',summary)
    return summary


def main():
    p=ArgumentParser(description=__doc__)
    for opción in ('h1','v3','vigente','datos','destino','evidencia'):
        p.add_argument('--'+opción,type=Path,required=True)
    print(json.dumps(ejecutar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
