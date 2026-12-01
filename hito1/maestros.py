"""Importación y validación de los identificadores congelados."""

from collections import Counter
import csv
from io import StringIO
import json
from pathlib import PurePosixPath

from .inventario import miembros_zip


UNIVERSO = ((55, 88, 712), (939, 1057, 1057), (1135, 1135, 1135), (5, 5, 10), (93, 93, 93))
EJES = dict(zip('12345', ('Alimentadores', 'Comunas', 'Mecanismos', 'SE no informadas', 'LD no informados')))


def unico(filas, llave, prefijo):
    resultado = {r[llave]: r for r in filas}
    if len(resultado) != len(filas) or any(not i.startswith(prefijo) for i in resultado):
        raise ValueError(f'Identificadores vacíos, inválidos o repetidos en {llave}')
    return resultado


def cargar(datos_zip):
    adjuntos, errores = miembros_zip(datos_zip)
    archivos = {PurePosixPath(n).name: b for n, b in adjuntos}
    if errores or len(archivos) != len(adjuntos) or len(archivos) != 12:
        raise ValueError('El paquete de auditoría no tiene sus 12 partes únicas y legibles')
    tablas = {
        n.split()[0]: list(csv.DictReader(StringIO(b.decode('utf-8-sig')), delimiter=';'))
        for n, b in archivos.items() if n.endswith('.csv')
    }
    for n in range(1, 11):
        if f'{n:02}' not in tablas:
            raise ValueError(f'Falta CSV {n:02} del paquete')
    if 'Auditoría y guía de uso.md' not in archivos:
        raise ValueError('Falta la guía del paquete')
    controles = json.loads(archivos['11 Control de integridad y cardinalidades.json'].decode('utf-8-sig'))
    unidades = unico(tablas['01'], 'id_inconsistencia', 'DXI-')
    consultas = unico(tablas['02'], 'id_consulta', 'DXQ-')
    renglones = unico(tablas['04'], 'id_renglon_emitido', 'DXR-')
    conteos = [Counter(r['eje'] for r in t.values()) for t in (unidades, consultas, renglones)]
    if tuple(tuple(c[e] for c in conteos) for e in EJES) != UNIVERSO:
        raise ValueError(f'El universo auditado difiere del acordado: {conteos}')
    if any(q['id_inconsistencia_confirmada'] and q['id_inconsistencia_confirmada'] not in unidades
           for q in consultas.values()):
        raise ValueError('Existe una consulta sin referencia válida a su unidad')
    if ({i['id_consulta'] for i in renglones.values()} != set(consultas)
            or len({i['localizador'] for i in renglones.values()}) != len(renglones)):
        raise ValueError('No se cubre el universo de consultas con localizadores de emisión únicos')
    if any(r['id_inconsistencia'] and r['id_inconsistencia'] not in unidades
           or r['id_consulta'] and r['id_consulta'] not in consultas for r in tablas['03']):
        raise ValueError('Puente con referencias a maestros inexistentes')
    ambiguas = {r['id_consulta'] for r in tablas['07']}
    if len(ambiguas) != 90 or len({r['id_grupo_ambiguo'] for r in tablas['07']}) != 45:
        raise ValueError('El control de 90 renglones en 45 pares no coincide')
    if any(unidades[q['id_inconsistencia_confirmada']]['subtipo'] == 'G2'
           for q in consultas.values() if q['id_inconsistencia_confirmada']):
        raise ValueError('El maestro contiene consultas G2')
    return tablas, unidades, consultas, renglones, ambiguas, controles
