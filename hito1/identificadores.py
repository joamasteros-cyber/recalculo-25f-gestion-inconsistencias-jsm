"""Equivalencias persistentes entre el maestro histórico y los libros operativos."""

from collections import defaultdict
from csv import DictReader
from pathlib import Path


FORMATO = {'1': ('AL', 3), '2': ('CO', 3), '3': ('ME', 4), '4': ('SE', 3), '5': ('LD', 3)}
REGISTRO = Path(__file__).with_name('identificadores_v3.csv')


def relaciones(consultas, puente):
    padres = defaultdict(set)
    for dxq, q in consultas.items():
        if q['id_inconsistencia_confirmada']:
            padres[dxq].add(q['id_inconsistencia_confirmada'])
    for r in puente:
        if r['rol'] == 'Registro candidato' and r['eje'] == '3':
            padres[r['id_consulta']].add(r['id_inconsistencia'])
    return padres


def cargar_ids(unidades, consultas, puente):
    with REGISTRO.open(encoding='utf-8', newline='') as f:
        filas = list(DictReader(f))
    ids = {r['histórico']: r['operativo'] for r in filas}
    if len(ids) != len(filas) or len(set(ids.values())) != len(ids):
        raise ValueError('Equivalencias históricas duplicadas')
    padres = relaciones(consultas, puente)
    if (set(ids) != set(unidades) | set(consultas) or set(padres) != set(consultas)
            or any(not hijos <= unidades.keys() for hijos in padres.values())):
        raise ValueError('El registro V3 no corresponde al maestro histórico auditado')
    return ids, padres, filas


REGISTRO_V4 = Path(__file__).with_name('identificadores_v4.csv')


def cargar_ids_v4(unidades, consultas, puente):
    with REGISTRO.open(encoding='utf-8', newline='') as f:
        anteriores = {r['histórico']:r['operativo'] for r in DictReader(f)}
    padres = relaciones(consultas, puente)
    with REGISTRO_V4.open(encoding='utf-8', newline='') as f:
        filas = list(DictReader(f))
    ids = {r['histórico']: r['operativo'] for r in filas}
    if (len(ids) != len(filas) or len(set(ids.values())) != len(ids)
            or {r['histórico']: r['V3'] for r in filas if r['V3']} != anteriores
            or set(ids) != set(unidades) | set(consultas) or set(padres) != set(consultas)
            or any(not d <= unidades.keys() for d in padres.values())):
        raise ValueError('La equivalencia V3–V4 difiere del registro histórico')
    return ids, padres, filas
