"""Verificación de enlaces y edición mínima del XLSX de cálculo."""

from collections import defaultdict
from copy import copy
import csv
import json
from pathlib import PurePosixPath
import posixpath
import re
from zipfile import ZipFile

from lxml import etree as xml
from openpyxl import load_workbook
from openpyxl.utils.cell import coordinate_from_string, column_index_from_string, get_column_letter, range_boundaries

from .diagnostico import fecha, identidad, normalizar


COLUMNAS = {
    '2': 'ID común inconsistencia Comunas',
    '1': 'ID común inconsistencia Alimentadores',
    '3': 'ID común inconsistencia Mecanismos de recuperación',
}
SS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def xls_cotejo(original, actual):
    a, b = fecha(original), fecha(actual)
    if a and b:
        return abs((a - b).total_seconds()) <= 0.000864
    if isinstance(original, (float, int)) and isinstance(actual, (float, int)):
        return abs(original - actual) <= 1e-8
    return normalizar(original) == normalizar(actual)


def verificar_puente(base, relaciones, consultas, unidades, renglones, libros, datos):
    libro = load_workbook(base, read_only=True, data_only=True)
    try:
        filas = {n: r for n, r in enumerate(libro['Consolidado'].values, 1)
                 if len(r) >= 7 and r[5] == 2451 and r[6] == 'EAF 089-2025'}
    finally:
        libro.close()
    if len(filas) != 7656:
        raise ValueError(f'La base tiene {len(filas)} filas del evento, se esperaban 7656')
    historial = {}
    preliminar = list(datos.rglob('02 Puente reconstruido al Consolidado.csv'))
    if len(preliminar) == 1:
        with preliminar[0].open(encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter=';'):
                if r['Referencia histórica']:
                    historial[r['Referencia histórica']] = r

    originales = {(PurePosixPath(r).parts[1].rsplit(' - ', 1)[-1], PurePosixPath(r).name): libro
                  for libro in libros if libro['grupo'].startswith('02_') for r in libro['archivos']}
    emitidos = defaultdict(list)
    for r in renglones.values():
        emitidos[r['id_consulta']].append(r)
    anexos = defaultdict(set)
    for q in consultas.values():
        if q['eje'] == '1':
            anexos[q['id_inconsistencia_confirmada']].add(json.loads(q['clave_consulta_al_corte'])[2])

    columnas = defaultdict(lambda: defaultdict(set))
    resultado = []
    for r in relaciones:
        ref = r['referencia_C25']
        dxq = r['id_consulta']
        dxi = r['id_inconsistencia']
        tipo = r['eje']
        rol = r['rol']
        n = int(ref[4:]) if re.fullmatch(r'C25-\d+', ref) else 0
        fila = filas.get(n)
        confirmada = False
        candidato_cotejado = False
        paños = []
        motivo = 'Rol contextual, candidato o sin fila propia'
        comentarios = ('', '', '', '')
        if fila:
            comentarios = tuple(fila[66:70])
        if not fila and ref:
            motivo = 'C25 no corresponde a fila del evento'
        elif fila and tipo == '3' and rol in ('Registro potencialmente afectado', 'Registro candidato') and dxq:
            [orig] = emitidos[dxq]
            hoja = originales[orig['oficio'], orig['archivo']]['hojas'][orig['hoja']]
            v = dict(hoja['filas'])[int(orig['fila'])]
            # B:T del formulario contra F:BD del Consolidado. LD mantiene «NO APLICA» en Cpph.
            pairs = zip(range(1, 20), (6, 15, 16, 18, 19, 12, 13, 17, 20, 21, 22, 23, 26, 27, 34, 35, 36, 54, 55))
            confirmada = all(
                (i == 14 and normalizar(v[11]) == 'ld' and normalizar(v[i]) == 'no aplica' and fila[j] == 0)
                or xls_cotejo(v[i], fila[j]) for i, j in pairs
            )
            motivo = 'A3: cotejo B:T contra atributos, cliente y AI/AJ/AK' if confirmada else 'A3: atributos originales divergentes'
            if rol == 'Registro candidato':
                candidato_cotejado, confirmada = confirmada, False
                motivo = 'A3: candidato por atributos; evaluar equivalencia' if candidato_cotejado else motivo
        elif fila and tipo == '1' and rol == 'Registro de origen' and dxi:
            clave = json.loads(unidades[dxi]['clave_natural_al_corte'])
            historico = historial.get(ref)
            br = fila[69]
            paños = [p for p in anexos[dxi] if re.search(r'(?<!\d)' + re.escape(p) + r'(?!\d)', str(br))]
            confirmada = (
                len(clave) == 2 and identidad(fila[20]) == clave[0] and identidad(fila[18]) == clave[1]
                and bool(historico) and historico['Fila Consolidado'] == str(n) and historico['BR'] == br
                and bool(br) and normalizar(br) != 'no aplica'
            )
            if confirmada:
                motivo = ('A1: BR literal documentado y paño objetivo explícito' if paños
                          else 'A1: origen del DXI acreditado; paño del BR sin ID numérico explícito')
            else:
                motivo = 'A1: BR de origen sin corroboración literal o de ficha'
        elif fila and tipo == '2' and rol == 'Registro de contexto' and dxq and dxi:
            subtipo = unidades[dxi]['subtipo']
            if subtipo in ('G1a', 'G1b'):
                [orig] = emitidos[dxq]
                hoja = originales[orig['oficio'], orig['archivo']]['hojas'][orig['hoja']]
                v = dict(hoja['filas'])[int(orig['fila'])]
                confirmada = (
                    identidad(fila[20]) == orig['id_distribuidora']
                    and all(xls_cotejo(v[i], fila[j]) for i, j in ((3, 12), (5, 18), (7, 15), (9, 17)))
                )
                motivo = ('G1: consulta del alimentador completo y ficha exacta acreditada' if confirmada
                          else 'G1: diferencias de ficha; permanece como contexto')
            elif subtipo == 'G3':
                dx, se, barra, pano, alimentador, comuna = json.loads(consultas[dxq]['clave_consulta_al_corte'])
                confirmada = (all(identidad(v) == esperado for v, esperado in zip(
                    (fila[20], fila[12], fila[18], fila[15]), (dx, se, barra, pano)))
                    and normalizar(fila[17]) == normalizar(alimentador))
                motivo = ('G3: ficha completa acreditada; alcance de contexto' if confirmada
                          else 'G3: variante de ficha en reserva; contexto sin cotejo completo')
        if confirmada:
            columnas[n][tipo].add(dxi)
        resultado.append({**r, 'fila verificada': n if fila else '', 'materializado': confirmada,
                          'verificación': motivo, 'candidato cotejado': candidato_cotejado, 'Paños explícitos BR': paños, 'Comuna base': fila[54] if fila else '', 'BO': comentarios[0], 'BP': comentarios[1],
                          'BQ': comentarios[2], 'BR': comentarios[3],
                          'AI': fila[34] if fila else '', 'AJ': fila[35] if fila else '', 'AK': fila[36] if fila else ''})
    return resultado, columnas


def materializar_grupos(maestro, puente, columnas):
    filas_grupo = defaultdict(list)
    por_dxq = {q['DXQ']: q for q in maestro}
    for r in puente:
        q = por_dxq.get(r['id_consulta'])
        if q and q.get('Grupo A3') and r['rol'] == 'Registro candidato':
            filas_grupo[q['Grupo A3']].append(r)
    for grupo, relaciones in filas_grupo.items():
        consultas = {r['id_consulta'] for r in relaciones}
        candidatos = {r['id_inconsistencia'] for r in relaciones}
        filas = {r['fila verificada'] for r in relaciones}
        qs = [por_dxq[i] for i in sorted(consultas)]
        for q in qs:
            q['DXI candidatos'] = sorted(candidatos - {''})
        if not all('MEC-14' in q['Reglas'] for q in qs):
            continue
        if (len(candidatos) != len(filas) or len(filas) != len(consultas) or not all(filas)
                or not all(r['candidato cotejado'] for r in relaciones)
                or {(r['id_consulta'], r['fila verificada']) for r in relaciones}
                   != {(q, n) for q in consultas for n in filas}):
            for q in qs:
                q['Respuesta'] = 'Manual'
                q['Modo de consolidación'] = 'Manual'
                q['Reglas'] = ['MEC-10']
                q['Alertas'].append('Grupo A3 sin cotejo completo de base')
            continue
        for r in relaciones:
            r['materializado'] = True
            r['verificación'] = 'A3: conjunto equivalente de candidatos; sin adjudicación individual'
            r['grupo'] = grupo
            columnas[r['fila verificada']]['3'].update(candidatos)

def parte_consolidado(z):
    workbook = xml.fromstring(z.read('xl/workbook.xml'))
    hoja = next(s for s in workbook.find(SS + 'sheets') if s.get('name') == 'Consolidado')
    relaciones = xml.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    destino = next(e.get('Target') for e in relaciones if e.get('Id') == hoja.get(REL + 'id'))
    return destino.lstrip('/') if destino.startswith('/') else posixpath.normpath(posixpath.join('xl', destino))


def editar_copia(original, destino, mapa):
    if original.resolve() == destino.resolve():
        raise ValueError('El destino debe ser una copia distinta de la base')
    with ZipFile(original) as z:
        parte = parte_consolidado(z)
        hoja = xml.fromstring(z.read(parte))
        dimension = hoja.find(SS + 'dimension')
        previa = dimension.get('ref')
        a, b, ultima, fin = range_boundaries(previa)
        desplazamiento = {e: ultima + i for i, e in enumerate(COLUMNAS, 1)}
        filas = {int(r.get('r')): r for r in hoja.find(SS + 'sheetData')}
        orig = xml.tostring(hoja)
        if 4 not in filas or any(n <= 4 or n not in filas for n in mapa):
            raise ValueError('No existen las filas a etiquetar en el XLSX')
        entradas = [(4, desplazamiento[e], título) for e, título in COLUMNAS.items()]
        for n, valores in sorted(mapa.items()):
            entradas.extend((n, desplazamiento[e], ' | '.join(sorted(ids)))
                            for e, ids in sorted(valores.items(), key=lambda i: desplazamiento[i[0]]) if ids)
        agregadas = []
        for n, c, contenido in entradas:
            fila = filas[n]
            if any(column_index_from_string(coordinate_from_string(celda.get('r'))[0]) >= c
                   for celda in fila if celda.tag == SS + 'c'):
                raise ValueError('La columna nueva invade una celda existente')
            celda = xml.SubElement(fila, SS + 'c', {'r': f'{get_column_letter(c)}{n}', 't': 'inlineStr'})
            xml.SubElement(xml.SubElement(celda, SS + 'is'), SS + 't').text = contenido
            agregadas.append(celda)
        dimension.set('ref', f'{get_column_letter(a)}{b}:{get_column_letter(ultima+3)}{fin}')
        nuevo = xml.tostring(hoja)
        for celda in agregadas:
            celda.getparent().remove(celda)
        dimension.set('ref', previa)
        if xml.tostring(hoja) != orig:
            raise ValueError('Cambios ajenos a las celdas nuevas en Consolidado')
        temporal = destino.with_suffix('.tmp')
        with ZipFile(temporal, 'w') as final:
            for entrada in z.infolist():
                final.writestr(copy(entrada), nuevo if entrada.filename == parte else z.read(entrada.filename))
        with ZipFile(temporal) as final:
            if (final.testzip() is not None or final.namelist() != z.namelist()
                    or any(final.read(i) != z.read(i) for i in z.namelist() if i != parte)):
                raise ValueError('Integridad de componentes del Excel alterada')
            if final.read(parte) != nuevo:
                raise ValueError('La copia no contiene las celdas verificadas')
        temporal.replace(destino)
    return {'parte': parte, 'celdas agregadas': len(entradas), 'filas con IDs': len(mapa),
            'componentes intactos': len(z.namelist()) - 1,
            'columnas': {e: get_column_letter(c) for e, c in desplazamiento.items()}}
