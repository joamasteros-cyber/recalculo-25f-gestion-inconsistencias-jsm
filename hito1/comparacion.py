"""Contraste por DXQ con el consolidado publicado de V1."""

from collections import Counter

from openpyxl import load_workbook

from .catalogo_v2 import reglas_de


def leer_v1(ruta):
    if not ruta:
        return {}
    w = load_workbook(ruta, read_only=True, data_only=True)
    try:
        filas = iter(w['Consultas'].values)
        encabezados = next(filas)
        campos = ('DXQ', 'Respuesta', 'Alertas')
        indices = [encabezados.index(k) for k in campos]
        registro = {}
        for f in filas:
            fila = {k: f[i] for k, i in zip(campos, indices)}
            if fila['DXQ'] in registro:
                raise ValueError('DXQ repetido en referencia V1')
            registro[fila['DXQ']] = fila
        return registro
    finally:
        w.close()


def transiciones(maestro, v1):
    detalle = []
    for q in maestro:
        anterior = v1.get(q['DXQ'], {})
        detalle.append({
            'DXQ': q['DXQ'], 'DXI': q['DXI'], 'Grupo A3': q['Grupo A3'], 'Distribuidora': q['Distribuidora'],
            'Eje': q['Eje'], 'Consulta': q['Consulta'], 'V1': anterior.get('Respuesta', 'Sin referencia'),
            'Motivo V1': anterior.get('Alertas') or '', 'Reglas V2': reglas_de(q), 'V2': q['Respuesta'],
            'Motivo V2': q['Alertas'], 'Localizadores': q['Localizadores'],
        })
    return detalle, Counter((x['Eje'], x['V1'], x['V2']) for x in detalle)
