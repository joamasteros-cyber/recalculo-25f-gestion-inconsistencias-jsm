"""Consolidar V8.2.1 sobre el diagnóstico real reproducido y el maestro cotejado."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile

from .canon_v7 import validar
from .canon_v82 import PAQUETE as PAQUETE_V82
from .exportacion_v6 import guardar_json
from .exportacion_v7 import contrato_v7
from .gestion_v3 import MAESTRO, escribir_gestion
from .gestion_v821 import cambios_humanos, construir_ambitos, verificar_navegacion
from .motor_v6 import archivo_sha, LIGERA
from .reportes import CONSOLIDADO, REPORTE, excel_reportes, matriz

VERSION='H1-25F-V8.2.1'
PAQUETE='06 Paquete técnico Hito 1 V8.2.1.zip'
INFORME='Informe de resultados Hito 1 V8.2.1.md'


def construir(referencia, reproducida, maestro_vigente, motor, destino, evidencia):
    if destino.resolve()==referencia.resolve() or evidencia.resolve()==referencia.resolve():
        raise ValueError('La salida debe estar separada de los productos históricos')
    ref=json.loads(Path('manifiestos/hito1-v8-2.json').read_text())
    hashes=ref['canon y contrato']
    for p in ref['productos']:
        if archivo_sha(referencia/p['nombre'])!=p['sha256']:
            raise ValueError(f"Producto histórico divergente: {p['nombre']}")
    if archivo_sha(motor)!=hashes['motor_sha256']:
        raise ValueError('Motor ajeno al contrato V8.2')
    with ZipFile(referencia/PAQUETE_V82) as z:
        canon_original=z.read('canonico/diagnostico-vigente.json')
        contrato=z.read('canonico/contrato.json')
        if ((reproducida/'diagnostico-vigente.json').read_bytes()!=canon_original or
            (reproducida/'contrato.json').read_bytes()!=contrato or
            archivo_sha(reproducida/'diagnostico-vigente.json')!=hashes['canon_sha256'] or
            archivo_sha(reproducida/'contrato.json')!=hashes['contrato_sha256']):
            raise ValueError('La regeneración no reproduce el canon real auditado. Conciliar el delta antes de publicar.')
    c=json.loads(canon_original)
    ambitos=construir_ambitos(c,referencia/CONSOLIDADO)
    valores,notas,incidencia=cambios_humanos(referencia/MAESTRO,maestro_vigente)
    incidencia.update({'id Drive original':'1HeQiTDxgMxKynX0AEw4o3Ep2x0kl73tx',
       'huella descargada':archivo_sha(maestro_vigente),'bytes descargados':maestro_vigente.stat().st_size,
       'huella histórica intacta':next(p['sha256'] for p in ref['productos'] if p['nombre']==MAESTRO),
       'atribución del cambio':'No acreditada'})
    c.update({'versión':VERSION,'referencia V8.2':hashes['canon_sha256'],'subíndices de gestión AL':ambitos})
    validar(c,VERSION)
    destino.mkdir(parents=True,exist_ok=True)
    evidencia.mkdir(parents=True,exist_ok=True)
    for p in ref['productos']:
        n=p['nombre']
        if not n.endswith('.xlsx') or n in (MAESTRO,REPORTE):
            continue
        ruta=destino/n
        ruta.parent.mkdir(parents=True,exist_ok=True)
        copyfile(referencia/n,ruta)
    escribir_gestion(destino/MAESTRO,c['casos'],ambitos,(valores,notas))
    excel_reportes(destino/REPORTE,c['consultas'],c['respuestas para reportes'],PAQUETE)
    navega=verificar_navegacion(destino/MAESTRO,destino/CONSOLIDADO,c)
    path=evidencia/'diagnostico-vigente.json'
    guardar_json(path,c)
    guardar_json(evidencia/'contrato.json',contrato_v7(motor,destino/LIGERA,path,VERSION))
    resumen={'versión':VERSION,'canon histórico reproducido':hashes['canon_sha256'],
        'contrato histórico reproducido':hashes['contrato_sha256'],
        'DXI':len(c['casos']),'DXQ':len(c['consultas']),'C25':len(c['mapa C25']),
        'relaciones':len(c['vínculos']),'grupos':len(c['grupos']),
        'grupos con equivalencia acreditada':sum(bool(g.get('acreditado V7')) for g in c['grupos']),
        'preparación':dict(Counter(x['estado'] for x in c['preparación potencial por DXQ'])),
        'reportes':matriz(c['consultas'],c['respuestas para reportes']),
        'subíndices':len({x['Subíndice'] for x in ambitos}),
        'navegación':navega,'incidencia maestra':incidencia,'delta real por consulta':[],
        'correcciones operativas':0,'cierres aplicados':0,'EnS de escenarios corregidos':'NO CALCULADO'}
    guardar_json(evidencia/'resumen.json',resumen)
    guardar_json(evidencia/'subindices.json',ambitos)
    return resumen


def main():
    p=ArgumentParser(description=__doc__)
    for campo in ('referencia','reproducida','maestro-vigente','motor','destino','evidencia'):
        p.add_argument('--'+campo,type=Path,required=True)
    r=construir(**vars(p.parse_args()))
    print(r['navegación'])


if __name__=='__main__':
    main()
