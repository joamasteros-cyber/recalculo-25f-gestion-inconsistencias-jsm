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


def verificar_puente(base, relaciones, consultas, unidades, renglones, libros, datos, revisar_alias=False):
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
        llaves_g3 = {}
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
                esperada = (dx, se, barra, pano, alimentador)
                observada = tuple(identidad(fila[i]) for i in (20, 12, 18, 15, 17))
                campos = ('Dx', 'S/E', 'Barra', 'Paño', 'Alimentador')
                diferencias = [k for k,a,b in zip(campos, esperada, observada) if normalizar(a) != normalizar(b)]
                llaves_g3 = {'ficha G3 emitida': esperada, 'ficha G3 cálculo': observada,
                             'diferencias ficha G3': diferencias}
                confirmada = not diferencias
                motivo = ('G3: ficha completa acreditada; alcance de contexto' if confirmada
                          else 'G3: variante de ficha en reserva; contexto sin cotejo completo')
                if (revisar_alias and not confirmada and ref == 'C25-0751' and normalizar(alimentador) == 'nancul'
                        and normalizar(fila[17]) == 'ancul'
                        and all(identidad(v) == esperado for v, esperado in zip(
                            (fila[20], fila[12], fila[18], fila[15]), (dx, se, barra, pano)))
                        and r['evidencia_y_limite'].startswith('Traza G3_Comunas_Faltantes!257;')):
                    confirmada = True
                    motivo = 'G3: NANCUL/ANCUL; C25 y cuatro identificadores coinciden con la traza histórica'
        if confirmada:
            columnas[n][tipo].add(dxi)
        resultado.append({**r, **llaves_g3, 'fila verificada': n if fila else '', 'materializado': confirmada,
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


def editar_copia_v3(original, destino, mapa, ids):
    """Usa BV–BX solo si el contenido original acredita que son residuos."""
    from collections import Counter

    etiquetas = {'2': 'ID Comunas', '1': 'ID Alimentadores', '3': 'ID Mecanismos'}
    columnas = dict(zip(etiquetas, ('BV', 'BW', 'BX')))
    numeros = [74, 75, 76]
    with ZipFile(original) as z:
        parte = parte_consolidado(z)
        original_xml = xml.fromstring(z.read(parte))
        hoja = copy(original_xml)
        filas = {int(r.get('r')): r for r in hoja.find(SS + 'sheetData')}
        residuales = Counter()
        for fila in filas.values():
            for c in fila.findall(SS + 'c'):
                col, _ = coordinate_from_string(c.get('r'))
                if col in columnas.values():
                    if len(c) or c.get('t') not in (None, 'n'):
                        raise ValueError('BV–BX contienen datos; no se reutilizarán')
                    residuales[col] += 1
        referencia = re.compile(r'(?<![A-Z0-9_])\$?B[VWX](?:\$?\d+|:\$?B[VWX])', re.I)
        tags = {'f', 'definedName', 'calculatedColumnFormula', 'totalsRowFormula', 'formula', 'formula1', 'formula2'}
        for nombre in z.namelist():
            if not nombre.startswith('xl/') or not nombre.endswith('.xml'):
                continue
            src = original_xml if nombre == parte else xml.fromstring(z.read(nombre))
            for nodo in src.iter():
                if not isinstance(nodo.tag, str):
                    continue
                n = xml.QName(nodo).localname
                # Celdas y dimensión no son dependencias. Se examinan fórmulas, rangos y anclajes.
                if n in tags and nodo.text:
                    texto = re.sub(r'\[[^\[\]]*\]', '', nodo.text)
                    if referencia.search(texto) or re.search(r'Consolidado\[\s*#(?:All|Data|Headers)\s*\]', nodo.text, re.I):
                        raise ValueError(f'Dependencia de BV–BX o de la tabla completa en {nombre}')
                if n in {'mergeCell','conditionalFormatting','dataValidation','hyperlink'}:
                    if any(referencia.search(nodo.get(a, '')) for a in ('ref','sqref')):
                        raise ValueError(f'Rango pertinente a BV–BX en {nombre}')
        rel_path = posixpath.join(posixpath.dirname(parte), '_rels', posixpath.basename(parte) + '.rels')
        relaciones = xml.fromstring(z.read(rel_path))
        tabla_rel, = [r for r in relaciones if r.get('Type', '').endswith('/table')]
        tabla_path = posixpath.normpath(posixpath.join(posixpath.dirname(parte), tabla_rel.get('Target')))
        tabla = xml.fromstring(z.read(tabla_path))
        a, b, c, d = range_boundaries(tabla.get('ref'))
        if (a,b,c) != (1,4,73) or any(n > d or n <= b for n in mapa):
            raise ValueError('La tabla de cálculo no coincide con el alcance autorizado')
        nodos_columnas = tabla.find(SS + 'tableColumns')
        ultimo_id = max(int(x.get('id')) for x in nodos_columnas)
        for i, nombre in enumerate(etiquetas.values(), 1):
            xml.SubElement(nodos_columnas, SS + 'tableColumn', id=str(ultimo_id+i), name=nombre)
        nodos_columnas.set('count', str(len(nodos_columnas)))
        rango = f'A4:BX{d}'
        tabla.set('ref', rango)
        tabla.find(SS + 'autoFilter').set('ref', rango)
        cols = hoja.find(SS + 'cols')
        for n in numeros:
            [ancho] = [x for x in cols if int(x.get('min')) <= n <= int(x.get('max'))]
            if (int(ancho.get('min')), int(ancho.get('max'))) != (n,n):
                raise ValueError('Los anchos originales BV–BX no se pueden aislar')
            ancho.set('width','24')
            ancho.set('customWidth','1')
            ancho.attrib.pop('hidden', None)
        estilo = next(c.get('s') for c in filas[4] if c.get('r') == 'BU4')
        for n, valores in [(4, etiquetas), *mapa.items()]:
            fila = filas[n]
            for eje, valores_eje in valores.items():
                ref = columnas[eje]+str(n)
                existente = next((c for c in fila if c.get('r') == ref), None)
                if existente is None:
                    existente = xml.SubElement(fila, SS + 'c', r=ref)
                existente.set('t', 'inlineStr')
                if n == 4 and estilo is not None:
                    existente.set('s', estilo)
                texto = valores_eje if n == 4 else ' | '.join(sorted(ids[i] for i in valores_eje))
                xml.SubElement(xml.SubElement(existente, SS+'is'), SS+'t').text = texto
        with ZipFile(destino, 'w') as final:
            for entrada in z.infolist():
                contenido = (xml.tostring(hoja) if entrada.filename == parte else
                             xml.tostring(tabla) if entrada.filename == tabla_path else z.read(entrada.filename))
                final.writestr(copy(entrada), contenido)
        with ZipFile(destino) as final:
            assert final.testzip() is None
            assert all(final.read(n) == z.read(n) for n in z.namelist() if n not in (parte,tabla_path))
            assert [xml.tostring(c) for c in original_xml.iter(SS+'c') if coordinate_from_string(c.get('r'))[0] not in columnas.values()] == [
                xml.tostring(c) for c in hoja.iter(SS+'c') if coordinate_from_string(c.get('r'))[0] not in columnas.values()]
    return {'columnas': columnas, 'parte': parte, 'tabla': tabla_path, 'filtro': rango,
            'residuos sin contenido': dict(residuales), 'componentes intactos': len(z.namelist())-2}
