"""Homologación auxiliar con REUC, sin reemplazar el identificador de emisión."""

from collections import defaultdict

from openpyxl import load_workbook

from .formularios import normalizar


def cotejar_reuc(ruta, consultas, libros):
    destinos = {(q['empresa'], q['id_distribuidora']) for q in consultas.values()}
    ids = defaultdict(set)
    for libro in libros:
        if not libro['grupo'].startswith('02_'):
            continue
        for h in libro['hojas'].values():
            if not h['encabezado'] or h['tipo'] == 'G1':
                continue
            columna_id = 9 if h['tipo'] == 'A3' else 15
            for n, fila in h['filas']:
                if n > h['encabezado'][0] and len(fila) > columna_id + 1 and isinstance(fila[columna_id], (int, float)):
                    ids[str(fila[columna_id])].add(fila[columna_id + 1])
    if ruta is None:
        return [{'Distribuidora': n, 'ID coordinado de emisión': i, 'Cotejo REUC': 'Fuente no disponible'}
                for n, i in sorted(destinos)]
    wb = load_workbook(ruta, read_only=True, data_only=True)
    try:
        directorio = []
        for n, fila in enumerate(wb['Datos REUC'].iter_rows(min_row=2, max_col=2, values_only=True), 2):
            if fila[0]:
                directorio.append((n, *fila))
    finally:
        wb.close()
    resultados = []
    for nombre, identificador in sorted(destinos):
        claves = {normalizar(nombre)} | {normalizar(n) for n in ids[identificador] if n}
        candidatos = [(n, r, f) for n, r, f in directorio if claves & {normalizar(r), normalizar(f)}]
        resultados.append({
            'Distribuidora': nombre, 'ID coordinado de emisión': identificador,
            'Razones sociales en emisión': sorted(str(n) for n in ids[identificador]),
            'Filas REUC': [n for n, _, _ in candidatos],
            'Razón social REUC': [r for _, r, _ in candidatos],
            'Nombre de fantasía REUC': [f for _, _, f in candidatos if f],
            'Cotejo REUC': 'Coincidencia textual' if len(candidatos) == 1 else 'Pendiente o múltiple',
        })
    return resultados
