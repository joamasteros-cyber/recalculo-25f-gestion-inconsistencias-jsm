"""Regenerar el diagnóstico V8.2 y acreditar el delta de recepción autorizado."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import xlsxwriter

from .canon_v7 import validar
from .canon_v8 import CANON, preparar, validar_proyeccion
from .comunas_v5 import ANTECEDENTES, norm_comuna
from .diagnostico_v5 import CARPETA_COMUNAS
from .exportacion_v6 import abrir_json, guardar_json
from .exportacion_v7 import contrato_v7
from .gestion_v3 import MAESTRO, escribir_gestion
from .motor_v6 import BD, LIGERA, Libro, archivo_sha, c25, snapshot
from .recepcion_v82 import consolidado_incremental, incorporar
from .reportes import BASE, CONSOLIDADO, REPORTE, escribir_tabla, estilos, excel_reportes, matriz
from .sensibilidad import SENSIBILIDAD

VERSION='H1-25F-V8.2'
PAQUETE='06 Paquete técnico Hito 1 V8.2.zip'
PAQUETE_V81='06 Paquete técnico Hito 1 V8.1.zip'
CONSERVADOS_82=(BASE,LIGERA,SENSIBILIDAD,*(f'{CARPETA_COMUNAS}/{x}' for x in ANTECEDENTES[1:]))


def corte_v81(productos, manifiesto):
    for p in manifiesto['productos']:
        if archivo_sha(productos/p['nombre'])!=p['sha256']:
            raise ValueError(f"Producto histórico divergente: {p['nombre']}")
    with ZipFile(productos/PAQUETE_V81) as z:
        b=z.read(CANON)
        t=z.read('canonico/contrato.json')
    h=manifiesto['canon y contrato']
    if sha256(b).hexdigest()!=h['canon_sha256'] or sha256(t).hexdigest()!=h['contrato_sha256']:
        raise ValueError('El canon o contrato V8.1 es ajeno a la publicación auditada')
    c=json.loads(b)
    validar(c,'H1-25F-V8.1')
    return c


def validar_delta(antes, despues, novedades):
    delta={x['DXQ'] for x in novedades}
    if not delta or len(delta)!=len(novedades):
        raise ValueError('Respuesta nueva sin conjunto DXQ único')
    for k in ('mapa C25','vínculos','vínculos históricos G2','grupos','planes por consulta','acciones',
              'réplicas AM','alimentadores V8','mecanismos V8'):
        if antes[k]!=despues[k]:
            raise ValueError(f'La recepción G1 alteró una sección histórica: {k}')
    for k,id_,permitidos in (('consultas','DXQ',delta),('casos','DXI',{x['DXI'] for x in novedades})):
        a={q[id_]:q for q in antes[k]}
        b={q[id_]:q for q in despues[k]}
        if a.keys()!=b.keys() or {x for x in a if a[x]!=b[x]}!=permitidos:
            raise ValueError(f'Delta de {k} ajeno al conjunto autorizado')
    campos=('respuesta literal y excepciones','respuestas para reportes','rastro de filas recibidas',
            'preparación potencial por DXQ')
    for k in campos:
        a,b=antes[k],despues[k]
        ag=b[len(a):]
        key=lambda r: r['DXQ'] if k!='rastro de filas recibidas' else r['DXQ'].strip("(),' ")
        if b[:len(a)]!=a or len(ag)!=len(delta) or {key(x) for x in ag}!=delta:
            raise ValueError(f'Delta sin correspondencia unívoca: {k}')
    if antes['comunas']['diferencias']!=despues['comunas']['diferencias']:
        raise ValueError('Se alteró el archivo de diferencias históricas')


def ejecutar(base, datos, motor, sec, auditada, v81, nuevos, fuentes, destino, evidencia):
    manifiesto=abrir_json(Path('manifiestos/hito1-v8-1.json'))
    anterior=corte_v81(v81,manifiesto)
    if destino.resolve().is_relative_to(datos.resolve()) or evidencia.resolve().is_relative_to(datos.resolve()):
        raise ValueError('Separar los productos de los originales')
    # Reprocesar las reglas V8.2 desde el precursor real y verificar que el corte
    # histórico, antes de la nueva recepción, se reproduce exactamente.
    with TemporaryDirectory(prefix='v82-referencia-') as tmp:
        r=Path(tmp)
        previo=preparar(base,datos,motor,sec,Path('manifiestos/hito1-v7.json'),r/'productos',r/'evidencia',
                        auditada,Path('manifiestos/hito1-v8.json'),lectura_integral=True)
        canon=r/'evidencia/diagnostico-vigente.json'
        contrato=r/'evidencia/contrato.json'
        if archivo_sha(canon)!=manifiesto['canon y contrato']['canon_sha256'] or archivo_sha(contrato)!=manifiesto['canon y contrato']['contrato_sha256']:
            raise ValueError('La lectura V8.2 cambia el corte real V8.1 antes de recibir las nuevas respuestas')
        c=json.loads(canon.read_text())
        fuentes_base=abrir_json(r/'evidencia/fuentes-primarias.json')
    with Libro(motor) as w:
        bd={c25(n):v for n,v in snapshot(w,BD).items() if v.get('A')==2451 and v.get('B')=='EAF 089-2025'}
        catalogo={norm_comuna(v['BU']) for v in snapshot(w,'BDIT',{'BU'}).values() if v.get('BU')}
    nuevas=abrir_json(fuentes)
    delta,escritos,documentos=incorporar(c,datos,nuevos,nuevas,bd,catalogo)
    c.update({'versión':VERSION,'fuente V8.1':archivo_sha(v81/PAQUETE_V81),
              'transiciones V8.1–V8.2':delta,'nuevas fuentes V8.2':nuevas,
              'documentación de recepción V8.2':documentos})
    validar(c,VERSION)
    validar_delta(anterior,c,delta)
    proyeccion=validar_proyeccion(c,v81/LIGERA,v81/BASE)
    if {q['DXQ'] for q in c['consultas'] if q['Respuesta']=='Automático potencial'}!={
        p['DXQ'] for p in c['preparación potencial por DXQ']}:
        raise ValueError('La preparación no coincide con las consultas de tratamiento automático potencial')
    destino.mkdir(parents=True,exist_ok=True)
    (destino/CARPETA_COMUNAS).mkdir(exist_ok=True)
    evidencia.mkdir(parents=True,exist_ok=True)
    for n in CONSERVADOS_82:
        copyfile(v81/n,destino/n)
    consolidado_incremental(v81/CONSOLIDADO,destino/CONSOLIDADO,escritos)
    escribir_gestion(destino/MAESTRO,c['casos'])
    excel_reportes(destino/REPORTE,c['consultas'],c['respuestas para reportes'],PAQUETE)
    with xlsxwriter.Workbook(destino/CARPETA_COMUNAS/ANTECEDENTES[0],{'strings_to_formulas':False,'strings_to_urls':False}) as w:
        escribir_tabla(w,'Listado habitual',c['comunas']['G1'],estilos(w))
    nombre=evidencia/'diagnostico-vigente.json'
    guardar_json(nombre,c)
    guardar_json(evidencia/'contrato.json',contrato_v7(motor,destino/LIGERA,nombre,VERSION))
    posterior=matriz(c['consultas'],c['respuestas para reportes'])
    anterior_tablas=matriz(anterior['consultas'],anterior['respuestas para reportes'])
    resumen={'V8.1 por eje':anterior_tablas[1:3],'V8.2 por eje':posterior[1:3],
             'preparación V8.2 por eje':[[k,s,n]
               for (k,s),n in sorted(Counter((p['Eje'],p['estado']) for p in c['preparación potencial por DXQ']).items())],
             'DXQ nuevas respuestas':len(delta),'archivos nuevos':len(nuevas),
             'filas físicas nuevas':len(escritos),'C25 contexto nuevo respaldo':len({k for r in delta for k in r['C25 contexto']}),
             'delta reportes':{f'R{i}':{'V8.1':a,'V8.2':b} for i,(a,b) in enumerate(zip(anterior_tablas,posterior),1) if a!=b},
             'DXI':len(c['casos']),'DXQ':len(c['consultas']),'relaciones':len(c['vínculos']),'grupos':len(c['grupos']),
             'cotejo histórico':{'campos':previo['literales cotejados'],'filas':previo['filas cotejadas'],
                                 'canon y contrato V8.1 reproducidos':True},'proyección':proyeccion,
             'integridad ligera':previo['integridad ligera'],'correcciones reales':0,'cierres aplicados':0,
             'EnS de escenarios corregidos':'NO CALCULADO'}
    for archivo,objeto in (('resumen',resumen),('transiciones',delta),('fuentes-primarias',fuentes_base),
                           ('fuentes-nuevas',nuevas),('documentación-recibida',documentos)):
        guardar_json(evidencia/(archivo+'.json'),objeto)
    return resumen


def main():
    p=ArgumentParser(description=__doc__)
    for argumento in ('base','datos','motor','sec','auditada','v81','nuevos','fuentes','destino','evidencia'):
        p.add_argument('--'+argumento,type=Path,required=True)
    print(ejecutar(**vars(p.parse_args()))['V8.2 por eje'])


if __name__=='__main__':
    main()
