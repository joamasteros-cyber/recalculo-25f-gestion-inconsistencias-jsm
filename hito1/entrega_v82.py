"""Empaquetar el canon y la matriz de evidencia de la entrega V8.2."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

from .canon_v82 import PAQUETE, VERSION
from .entrega_v8 import contenido, csv_traspaso
from .motor_v6 import archivo_sha


def empaquetar(evidencia, destino, commit):
    def leer(nombre):
        return json.loads((evidencia/nombre).read_text())

    canon=evidencia/'diagnostico-vigente.json'
    c=leer(canon.name)
    contrato=leer('contrato.json')
    aptitud=leer('matriz-aceptacion.json')
    pruebas=(evidencia/'pruebas.log').read_text()
    total=re.search(r'Ran (\d+) tests? in',pruebas)
    preflight=leer('preflight-lectura.json')
    rechazo=leer('preflight-mezcla-rechazada.json')
    nuevos=len(re.findall(r'^test_.*\(test_hito1_v82\.',pruebas,re.M))
    if not total or not nuevos or not pruebas.rstrip().endswith('OK') or re.search(r'\bskipped\b',pruebas):
        raise ValueError('Pruebas V8.2 incompletas')
    if (c['versión']!=VERSION or contrato['esquema']!=VERSION or
        contrato['canon_sha256']!=archivo_sha(canon) or
        preflight['canon_sha256']!=contrato['canon_sha256'] or
        preflight['dictamen']!='CONFORME ESTRUCTURAL' or preflight['plan compuesto'] or
        rechazo['dictamen']!='NO CONFORME'):
        raise ValueError('Contratos y evidencia estructural V8.2 incompatibles')
    if {x['hallazgo'] for x in aptitud}!={f'H1-V81-{i:02d}' for i in range(1,8)} or any(
        x['dictamen']!='CONFORME' for x in aptitud):
        raise ValueError('Matriz V8.2 incompleta')
    deltas=c['transiciones V8.1–V8.2']
    archivo=destino/PAQUETE
    resumen=leer('resumen.json')
    anexos={
      'consultas-y-destinos':{'consultas':c['consultas'],'destinos y roles':c['vínculos'],
         'destinos históricos G2':c['vínculos históricos G2'],'grupos':c['grupos']},
      'puente-ids':{'inconsistencias':[{k:r[k] for k in ('DXI','ID común','DXQ','ID consultas')} for r in c['casos']],
                   'C25 a fila de referencia':c['mapa C25']},
      'comunas':{**c['comunas V8'],'recepción DESA y Litoral':deltas},
      'alimentadores':c['alimentadores V8'],
      'mecanismos':{**c['mecanismos V8'],'comentarios compuestos':c['réplicas AM']},
      'pendientes':{'recepción y alcance':[q for q in c['consultas'] if q['recepción']!='Acreditada'],
        'reservas G2':c['reservas']['reservas_G2_V6'],'reservas G3':c['reservas']['reservas_G3_V6'],
        'reservas ME':c['mecanismos V8']['reservas restantes'],'Cipreses':c['alimentadores V8']['Cipreses'],
        'DESA':'Conservar la precisión física, conciliar si se propone homologar la conexión.',
        'validación ME':'Pendiente de ingeniería. Conservar libro original de 12 fichas.',
        'Hito 2':'Decisiones aprobadas, aplicación, exportación, recálculo nativo y verificación de EnS y cierre.'},
      'matriz-verificacion':{'commit de implementación':commit,'pruebas nuevas':nuevos,'pruebas heredadas':int(total[1])-nuevos,
        'ensayos cancelados u omitidos':0,'cotejo histórico':resumen['cotejo histórico'],
        'verificación estructural':preflight['dictamen'],'mezcla V8.1 y V8.2':rechazo['dictamen'],
        'aplicaciones':0,'cierres operativos':0,'EnS corregida':'NO CALCULADO'}
    }
    guia=f'''# Paquete técnico Hito 1 V8.2

Implementación `{commit}`. Entrega para revisión de cierre. El canon vigente y el
contrato coincidente están en `canonico/`. Las tres respuestas documentales nuevas
están en `evidencia/transiciones.json`. Buscar por DXQ, unir por ID común con el
maestro y localizar por C25 en la ligera. Las filas Excel son referencias de este corte.
La documentación de fuente contiene comparaciones de celdas, localizadores de cartas
y sus huellas. Los ensayos sintéticos se mantienen en `pruebas-negocio-v82.json`.
La matriz enlaza los siete hallazgos con la prueba integrada y el control positivo.

Reproducir mediante `python -m hito1.canon_v82` según `reproduccion.md`. El
generador histórico reproduce primero el canon y el contrato V8.1. A continuación
se acredita el delta de las cuatro fuentes. El corte auditado V8.1 y los ensayos V7
conservan su condición histórica. Las pruebas V8.2 verifican diagnóstico y preparación.
La aplicación, la exportación y el recálculo de escenarios corregidos quedan en Hito 2.

[Memoria de negocio](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/{commit}/docs/CONTINUIDAD_NEGOCIO_25F.md)
'''
    with ZipFile(archivo,'w',ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('README.md',guia)
        z.write(Path('docs/reglas_negocio/reglas_v8_2.md'),'reproduccion.md')
        z.write(canon,'canonico/diagnostico-vigente.json')
        z.write(evidencia/'contrato.json','canonico/contrato.json')
        for n in ('resumen.json','matriz-aceptacion.json','pruebas.log','pruebas-negocio-v82.json','corrida.log',
                  'reproduccion.json','reproduccion.log','fuentes-primarias.json','fuentes-nuevas.json',
                  'documentación-recibida.json','encargo-fuentes.json','preflight-lectura.json','preflight-mezcla-rechazada.json'):
            z.write(evidencia/n,'evidencia/'+n)
        z.writestr('evidencia/transiciones.json',contenido(deltas))
        z.writestr('evidencia/transiciones.csv',csv_traspaso(deltas))
        for n,datos in anexos.items():
            z.writestr(f'evidencia/{n}.json',contenido(datos))
        z.writestr('SHA256.json',contenido({n:sha256(z.read(n)).hexdigest() for n in z.namelist()}))
    with ZipFile(archivo) as z:
        if z.testzip() is not None:
            raise ValueError('Paquete técnico inválido')
    return archivo


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--evidencia',type=Path,required=True)
    p.add_argument('--destino',type=Path,required=True)
    p.add_argument('--commit',required=True)
    print(empaquetar(**vars(p.parse_args())))


if __name__=='__main__':
    main()
