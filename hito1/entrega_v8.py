"""Empaqueta el diagnóstico V8 y la evidencia de sus verificaciones."""
from argparse import ArgumentParser
from csv import DictWriter
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

from .canon_v8 import PAQUETE, VERSION
from .exportacion_v6 import abrir_json
from .motor_v6 import archivo_sha


def contenido(tabla):
    return json.dumps(tabla, ensure_ascii=False, indent=2, default=str) + '\n'


def csv_traspaso(filas):
    campos = list(filas[0])
    s = StringIO(newline='')
    out = DictWriter(s, campos)
    out.writeheader()
    for r in filas:
        out.writerow({k:contenido(v).strip() if isinstance(v,(list,dict)) else v for k,v in r.items()})
    return s.getvalue()


def empaquetar(evidencia, destino, commit):
    canon = evidencia / 'diagnostico-vigente.json'
    c = abrir_json(canon)
    contrato = abrir_json(evidencia / 'contrato.json')
    normal = abrir_json(evidencia / 'preflight-lectura.json')
    rechazo = abrir_json(evidencia / 'preflight-mezcla-rechazada.json')
    resumen = abrir_json(evidencia / 'resumen.json')
    pruebas = (evidencia / 'pruebas.log').read_text()
    m = re.search(r'Ran (\d+) tests? in', pruebas)
    if (c['versión'] != VERSION or contrato['esquema'] != VERSION or archivo_sha(canon) != contrato['canon_sha256']
        or normal['canon_sha256'] != contrato['canon_sha256'] or normal['dictamen'] != 'CONFORME ESTRUCTURAL'
        or normal['plan compuesto'] or rechazo['dictamen'] != 'NO CONFORME'
        or not m or not pruebas.rstrip().endswith('OK') or any(resumen['integridad ligera'].values())):
        raise ValueError('Evidencia de aceptación incompleta o incoherente')
    trazas = c['transiciones V7–V8']
    recepcion = [q for q in c['consultas'] if q['recepción'] != 'Acreditada']
    datos = {
        'evidencia/consultas-y-destinos.json': {
            'consultas': c['consultas'], 'destinos y roles': c['vínculos'],
            'destinos históricos G2': c['vínculos históricos G2'], 'grupos': c['grupos']},
        'evidencia/puente-ids.json': {
            'inconsistencias': [{k:x[k] for k in ('DXI','ID común','DXQ','ID consultas')} for x in c['casos']],
            'C25 a fila física de referencia': c['mapa C25']},
        'evidencia/comunas.json': c['comunas V8'],
        'evidencia/mecanismos.json': {
            **c['mecanismos V8'], 'comentarios compuestos': c['réplicas AM']},
        'evidencia/alimentadores.json': c['alimentadores V8'],
        'evidencia/pendientes.json': {
            'G2': c['reservas']['reservas_G2_V6'], 'G3': c['reservas']['reservas_G3_V6'],
            'recepción y alcance': recepcion, 'mecanismos': c['mecanismos V8']['reservas restantes'],
            'Cipreses': c['alimentadores V8']['Cipreses'], 'suficiencia de continuidad': c['reservas']['suficiencia_V6'],
            'Hito 2': ['Aplicar decisiones revisadas y aprobar su ámbito por C25',
                       'Validar exportación y auditoría sobre escenarios corregidos',
                       'Ejecutar recálculo nativo y verificar EnS, incorporación de consumos y cierres desde Excel']},
        'evidencia/matriz-verificacion.json': {
            'implementación': commit, 'pruebas ejecutadas': int(m[1]),
            'suite': 'python -m unittest discover -s tests -v con evidencia V8 y regresión real V5',
            'censo G1': 'Se compararon DXQ, H, C y C25 con el censo adjunto',
            'campos y filas de fuentes': [resumen['literales cotejados'],resumen['filas cotejadas']],
            'normal': normal['dictamen'], 'mezcla V7/V8': rechazo['dictamen'],
            'correcciones aplicadas': 0, 'recalculo de escenarios': 'NO CALCULADO'},
    }
    guia = f"""# Paquete técnico Hito 1 V8

Implementación `{commit}`. Candidata a auditoría independiente y aprobación del usuario.
El diagnóstico vigente es `canonico/diagnostico-vigente.json`. Su contrato exacto es
`canonico/contrato.json`. Buscar un DXQ en los censos, abrir su localizador en el
Excel o carta de origen y unir por ID común con el maestro. Usar C25 en BA de la
ligera para localizar la fila de cálculo. Los vínculos indican si el C25 es destino,
candidato o contexto. El puente conserva los DXI y las relaciones de cada grupo.

Regenerar desde la referencia V7 mediante `hito1.canon_v8` con las entradas y parámetros
descritos en `reproduccion.md`. El paquete incluye transiciones de negocio, censos,
fuentes SHA-256, resultados de pruebas, reservas y compatibilidad de lectura. Los 32
Excel fueron leídos para cotejo sin guardarlos. SE y LD conservan el diagnóstico ya acreditado.

La equivalencia de referencia, la fidelidad de la ligera y los ensayos históricos
están en el paquete V7. La lectura estructural V8 usa 7.656 C25, un plan vacío y el
contrato exacto. La campaña de exportación aplicada, los ensayos nativos de Excel,
la EnS de escenarios de corrección y la verificación de cierre corresponden a Hito 2.

[Paquete V7](https://drive.google.com/file/d/1MRl5fVF_BB-rqfniCgybnUhZxuNo81wr/view)
"""
    destino = destino / PAQUETE
    with ZipFile(destino,'w',ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('README.md',guia)
        z.write(Path('docs/reglas_negocio/reglas_v8.md'),'reproduccion.md')
        z.write(canon,'canonico/diagnostico-vigente.json')
        z.write(evidencia / 'contrato.json','canonico/contrato.json')
        for x in ('resumen.json','fuentes-primarias.json','fuentes-drive.json','encargo-fuentes.json',
                  'preflight-lectura.json','preflight-mezcla-rechazada.json','continuidad.json','pruebas.log','ejecucion.log'):
            z.write(evidencia/x,'evidencia/'+x)
        z.writestr('evidencia/transiciones.json',contenido(trazas))
        z.writestr('evidencia/transiciones.csv',csv_traspaso(trazas))
        for archivo,tabla in datos.items():
            z.writestr(archivo,contenido(tabla))
        huellas = {n:sha256(z.read(n)).hexdigest() for n in z.namelist()}
        z.writestr('SHA256.json',contenido(huellas))
    with ZipFile(destino) as z:
        if z.testzip():
            raise ValueError('Fallo en la integridad del ZIP de entrega')
    return destino


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--evidencia', type=Path, required=True)
    p.add_argument('--destino', type=Path, required=True)
    p.add_argument('--commit', required=True)
    a = p.parse_args()
    print(empaquetar(a.evidencia,a.destino,a.commit))


if __name__ == '__main__':
    main()
