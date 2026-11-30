"""Conciliación exploratoria de anexos extraordinarios con la base disponible."""

from collections import Counter, defaultdict
from datetime import datetime
from pathlib import PurePosixPath

from openpyxl import load_workbook

from .base import xls_cotejo
from .diagnostico import EXTRA, fecha, identidad, normalizar
from .formularios import valor


def cotejar_extraordinarios(base, registros, libros):
    """Conserva candidatos por identidad y documenta coincidencias observables."""
    wb = load_workbook(base, read_only=True, data_only=True)
    indice = defaultdict(list)
    def componentes(dx, barra, pano, tipo, comuna, cliente, hora):
        instante = fecha(hora)
        if not isinstance(instante, datetime) or not all(v not in ('', None) for v in (dx, barra, pano)):
            return None
        return (identidad(dx), identidad(barra), identidad(pano), normalizar(tipo), normalizar(comuna),
                identidad(cliente) if normalizar(tipo) == 'ld' else '', instante.replace(microsecond=0))
    try:
        for n, r in enumerate(wb['Consolidado'].values, 1):
            if r[5:7] != (2451, 'EAF 089-2025'):
                continue
            llave = componentes(r[20], r[18], r[15], r[22], r[54], r[23], r[34])
            if llave:
                indice[llave].append((n, r))
    finally:
        wb.close()
    hojas = {(l['SHA-256'], nombre): dict(h['filas']) for l in libros
             if l['grupo'].startswith('03_') for nombre, h in l['hojas'].items() if h['encabezado']}
    estados = Counter()
    for r in registros:
        if r['Eje'] != EXTRA:
            continue
        fila = hojas[r['SHA-256'], r['Hoja']][r['Fila']]
        llave = componentes(*(valor(fila, i) for i in (15, 0, 2, 17, 9, 18, 6)))
        candidatos = indice.get(llave, [])
        if len(candidatos) == 1:
            n, b = candidatos[0]
            campos = [(4, 17), (5, 28), (8, 36), (10, 55), (12, 26)]
            if normalizar(valor(fila, 17)) == 're':
                campos.append((20, 27))
            comparables = [(i, j) for i, j in campos if not (isinstance(valor(fila, i), str)
                                                          and valor(fila, i).startswith('='))]
            divergencias = [i + 1 for i, j in comparables if not xls_cotejo(valor(fila, i), b[j])]
            if divergencias:
                estado = 'Posible diferencia respecto de registro existente'
            elif len(comparables) < len(campos):
                estado = 'Identidad única con campos de fórmula sin cotejo'
            else:
                estado = 'Identidad y campos evaluados coinciden'
            r['Columnas de entrada divergentes'] = divergencias
        elif candidatos:
            estado = 'Varios candidatos de cálculo'
        elif llave:
            estado = 'Sin coincidencia; novedad no acreditada'
        else:
            estado = 'Identidad o episodio insuficiente para cotejo'
        r['Cotejo extraordinario'] = estado
        r['Candidatos C25'] = [f'C25-{n:04}' for n, _ in candidatos]
        r['Alertas'].append(estado)
        estados[PurePosixPath(r['Archivo']).name, estado] += 1
    return [(n, e, c) for (n, e), c in sorted(estados.items())]
