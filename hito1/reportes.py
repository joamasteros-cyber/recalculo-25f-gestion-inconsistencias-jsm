"""Las seis tablas ejecutivas, compartidas por Excel, informe e interfaz."""

from collections import Counter, defaultdict
from pathlib import Path

import xlsxwriter
from xlsxwriter.utility import xl_col_to_name

from .diagnostico import AUTO, EXTRA, INSUF, MANUAL, PENDIENTE


CONSOLIDADO = '01 Consolidado de respuestas.xlsx'
BASE = '02 Base de cálculo identificada.xlsx'
REPORTE = '03 Reporte de estado de respuesta.xlsx'
INFORME = 'Informe de resultados Hito 1.md'
NO_APLICA = 'NO APLICA'
DEFINICIONES = (
    ('Respuesta por distribuidora', ('Distribuidora', 'Consultadas', 'Respondidas', 'Pendientes', '% respuesta')),
    ('Respuesta por eje', ('Eje', 'Consultadas', 'Respondidas', 'Pendientes', '% respuesta')),
    ('Procesabilidad por eje', ('Eje', 'Respondidas', AUTO, MANUAL, INSUF, '% automático')),
    ('Procesabilidad por distribuidora', ('Distribuidora', 'Respondidas', AUTO, MANUAL, INSUF, '% automático')),
    ('Alertas de respuesta', ('Distribuidora', 'Eje', 'Alerta', 'Casos')),
    ('Información mínima faltante', ('Distribuidora', 'Eje', 'Tipo cliente', 'Campo faltante', 'Registros')),
)


def porcentaje(n, d):
    return n / d if d else NO_APLICA


def matriz(maestro, registros, distribuidora=None, eje=None):
    def seleccion(r):
        return (distribuidora in (None, r['Distribuidora']) and eje in (None, r['Eje']))
    m = [q for q in maestro if seleccion(q)]
    por = {k: defaultdict(Counter) for k in ('Distribuidora', 'Eje')}
    total = Counter()
    for q in m:
        estado = q['Respuesta']
        total[estado] += 1
        for k in por:
            por[k][q[k]][estado] += 1

    def filas(clave, procesa):
        salida = []
        for nombre, estados in [*sorted(por[clave].items()), ('Total', total)]:
            consultadas = estados.total()
            respondidas = consultadas - estados[PENDIENTE]
            if procesa:
                salida.append((nombre, respondidas, estados[AUTO], estados[MANUAL], estados[INSUF],
                               porcentaje(estados[AUTO], respondidas)))
            else:
                salida.append((nombre, consultadas, respondidas, estados[PENDIENTE],
                               porcentaje(respondidas, consultadas)))
        return salida

    alertas = defaultdict(set)
    brechas = defaultdict(set)
    for q in m:
        for a in q['Alertas']:
            alertas[q['Distribuidora'], q['Eje'], a].add(q['DXQ'])
    for r in registros:
        if not seleccion(r):
            continue
        if r['Eje'] == EXTRA:
            for a in r['Alertas']:
                alertas[r['Distribuidora'], r['Eje'], a].add(r['Registro'])
        if r['Afectación real']:
            for campo in r['Brechas']:
                brechas[r['Distribuidora'], r['Eje'], r['Tipo cliente'], campo].add(r['Registro'])
    return [filas('Distribuidora', False), filas('Eje', False), filas('Eje', True),
            filas('Distribuidora', True),
            [(*k, len(v)) for k, v in sorted(alertas.items())],
            [(*k, len(v)) for k, v in sorted(brechas.items())]]


def estilos(libro):
    return {
        'cab': libro.add_format({'bold': True, 'bg_color': '#14614B', 'font_color': '#FFFFFF', 'text_wrap': True}),
        'titulo': libro.add_format({'bold': True, 'font_size': 16, 'font_color': '#123D31'}),
        'total': libro.add_format({'bold': True, 'bg_color': '#E1F0EA'}),
        'pct': libro.add_format({'num_format': '0.0%'}),
        'total_pct': libro.add_format({'bold': True, 'bg_color': '#E1F0EA', 'num_format': '0.0%'}),
        'link': libro.add_format({'font_color': '#075D50', 'underline': 1}),
    }


def plano(v):
    if isinstance(v, (list, set, tuple)):
        return ' | '.join(str(x) for x in v)
    if isinstance(v, dict):
        return str(v)
    return v


def escribir_tabla(libro, nombre, filas, fmt, columnas=()):
    hoja = libro.add_worksheet(nombre)
    if filas and isinstance(filas[0], dict):
        columnas = tuple(dict.fromkeys(k for fila in filas for k in fila))
        filas = [tuple(fila.get(k) for k in columnas) for fila in filas]
    if columnas:
        hoja.write_row(0, 0, columnas, fmt['cab'])
        hoja.set_row(0, 31)
        for i, c in enumerate(columnas):
            hoja.set_column(i, i, min(45, max(15, len(c) + 3)))
        for i, row in enumerate(filas, 1):
            hoja.write_row(i, 0, [plano(x) for x in row])
        hoja.autofilter(0, 0, len(filas), len(columnas) - 1)
        hoja.freeze_panes(1, min(2, len(columnas)))
    return hoja


def excel_consolidado(destino, maestro, registros, campos, puente, reservas, excepciones, documentos,
                     anotaciones, inventario, renglones, unidades, libros, empresas):
    opts = {'strings_to_formulas': False, 'strings_to_urls': False}
    with xlsxwriter.Workbook(destino, opts) as libro:
        fmt = estilos(libro)
        consultas = sorted(maestro, key=lambda q: (q['Distribuidora'], q['Eje'], q['DXQ']))
        escribir_tabla(libro, 'Consultas', consultas, fmt)
        for e in ('Alimentadores', 'Comunas', 'Mecanismos', 'SE no informadas', 'LD no informados'):
            qs = [q for q in consultas if q['Eje'] == e]
            escribir_tabla(libro, e, [{k: q[k] for k in ('Distribuidora', 'Subtipo', 'Consulta', 'Respuesta',
                           'Pendiente documental', 'DXQ', 'DXI', 'Localizadores', 'Alertas')} for q in qs], fmt)
        activos = [r for r in registros if r['Clase'] != PENDIENTE]
        escribir_tabla(libro, 'Registros', [r for r in registros if r['Eje'] != EXTRA], fmt)
        escribir_tabla(libro, 'Extraordinarios', [r for r in registros if r['Eje'] == EXTRA], fmt)
        escribir_tabla(libro, 'Campos originales y recibidos', campos, fmt,
                       ('Registro', 'Campo', 'Original', 'Recibido', 'Procedencia', 'Selector original', 'Validación recibida', 'Serial original OOXML', 'Serial recibido OOXML'))
        escribir_tabla(libro, 'Bandeja manual', [r for r in activos if r['Clase'] in (MANUAL, INSUF)], fmt)
        escribir_tabla(libro, 'Brechas', [
            (r['Distribuidora'], r['Eje'], r['Tipo cliente'], campo, r['Registro'],
             r['Archivo'], r['Hoja'], r['Fila'], r.get('DXQ', ''))
            for r in activos if r['Afectación real'] for campo in r['Brechas']
        ], fmt, ('Distribuidora', 'Eje', 'Tipo cliente', 'Campo faltante', 'Registro', 'Archivo', 'Hoja', 'Fila', 'DXQ'))
        escribir_tabla(libro, 'Alertas', [(q['Distribuidora'], q['Eje'], a, q['DXQ'], q['Localizadores'])
                          for q in consultas for a in q['Alertas']]
                       + [(r['Distribuidora'], r['Eje'], a, r['Registro'], f"{r['Archivo']} › {r['Hoja']}!{r['Fila']}")
                          for r in registros if r['Eje'] == EXTRA for a in r['Alertas']], fmt,
                       ('Distribuidora', 'Eje', 'Alerta', 'Consulta o registro', 'Localizador'))
        escribir_tabla(libro, 'Puente cálculo', puente, fmt)
        escribir_tabla(libro, 'Emisión física', list(renglones.values()), fmt)
        escribir_tabla(libro, 'Unidades auditadas', list(unidades.values()), fmt)
        escribir_tabla(libro, 'Identidad de empresas', empresas, fmt)
        escribir_tabla(libro, 'Reservas del maestro', reservas, fmt)
        escribir_tabla(libro, 'Excepciones', excepciones, fmt, ('Archivo', 'Hoja', 'Fila', 'Motivo'))
        escribir_tabla(libro, 'Inventario de binarios', inventario, fmt)
        escribir_tabla(libro, 'Inventario documental', [
            (d['grupo'], d['archivos'], d['SHA-256'], p['pagina'], p['lectura'], p.get('observaciones') or d['adjudicación'], p['texto'])
            for d in documentos for p in d['paginas']
        ], fmt, ('Grupo', 'Procedencias', 'SHA-256', 'Página', 'Lectura', 'Adjudicación', 'Texto extraído'))
        escribir_tabla(libro, 'Anotaciones documentales', anotaciones, fmt)
        escribir_tabla(libro, 'Instrucciones de emisión', [
            (ruta, hoja, n, c + 1, valor)
            for l in libros if l['grupo'].startswith('02_') for ruta in l['archivos']
            for hoja, h in l['hojas'].items() if hoja.casefold() == 'instrucciones'
            for n, fila in h['filas'] for c, valor in enumerate(fila) if valor not in (None, '')
        ], fmt, ('Archivo', 'Hoja', 'Fila', 'Columna', 'Texto original'))
        escribir_tabla(libro, 'Validaciones de Excel', [
            (l['grupo'], l['archivos'], v['parte'], v['atributos'], v['expresiones'])
            for l in libros for v in l['validaciones']
        ], fmt, ('Grupo', 'Archivos', 'Parte XLSX', 'Atributos', 'Expresiones'))


def excel_reportes(destino, maestro, registros):
    tablas = matriz(maestro, registros)
    with xlsxwriter.Workbook(destino, {'strings_to_formulas': False}) as libro:
        fmt = estilos(libro)
        hojas = [libro.add_worksheet(f'R{i+1}') for i in range(6)]
        datos = libro.add_worksheet('Datos auxiliares')
        datos.hide()
        for n, q in enumerate(maestro, 1):
            datos.write_row(n, 0, [q['Distribuidora'], q['Eje'], q['Respuesta']])
        base_datos = "'Datos auxiliares'!"
        ultima = len(maestro) + 1
        rangos = {k: f"{base_datos}${c}$2:${c}${ultima}"
                  for k, c in [('Distribuidora', 'A'), ('Eje', 'B'), ('Clase', 'C')]}
        for ix, (hoja, (titulo, encabezados), filas) in enumerate(zip(hojas, DEFINICIONES, tablas)):
            hoja.merge_range(0, 0, 0, len(encabezados) - 1, titulo, fmt['titulo'])
            hoja.write_row(3, 0, encabezados, fmt['cab'])
            hoja.set_row(3, 35)
            hoja.set_column(0, 0, 27)
            hoja.set_column(1, len(encabezados) - 1, 19 if ix < 4 else 28)
            hoja.freeze_panes(4, 1)
            ficha = 'Consultas' if ix < 4 else 'Alertas' if ix == 4 else 'Brechas'
            hoja.write_url(1, 0, f'external:{CONSOLIDADO}#{ficha}!A1', fmt['link'], 'Abrir detalle en consolidado')
            if ix >= 4:
                hoja.autofilter(3, 0, 3 + len(filas), len(encabezados) - 1)
                if ix == 4:
                    hoja.write(2, 0, 'Casos únicos por alerta. En Información extraordinaria se cuentan registros.')
                else:
                    hoja.write(2, 0, 'Registros por campo. Un registro puede tener varias brechas.')
                for r, fila in enumerate(filas, 4):
                    hoja.write_row(r, 0, fila)
                continue
            grupo = encabezados[0]
            filtro = 'Eje' if grupo == 'Distribuidora' else 'Distribuidora'
            opciones = ['Todos', *sorted({q[filtro] for q in maestro})]
            col = 4 + ix
            for n, opcion in enumerate(opciones):
                datos.write(n, col, opcion)
            letra = xl_col_to_name(col)
            hoja.write(2, 0, f'Filtro: {filtro}')
            hoja.write(2, 1, 'Todos')
            nombre_rango = f'Filtro_R{ix+1}'
            libro.define_name(nombre_rango, f"={base_datos}${letra}$1:${letra}${len(opciones)}")
            hoja.data_validation(2, 1, 2, 1, {'validate': 'list', 'source': f'={nombre_rango}'})
            for r, fila in enumerate(filas, 4):
                total = fila[0] == 'Total'
                hoja.write(r, 0, fila[0], fmt['total'] if total else None)
                def cuenta(clase=None, excluye=False):
                    f = [] if total else [rangos[grupo], f'$A{r+1}']
                    if clase:
                        f += [rangos['Clase'], f'"{"<>" if excluye else ""}{clase}"']
                    con_filtro = ','.join([*f, rangos[filtro], '$B$3'])
                    sin_filtro = f'COUNTIFS({",".join(f)})' if f else str(len(maestro))
                    return f'IF($B$3="Todos",{sin_filtro},COUNTIFS({con_filtro}))'
                if ix < 2:
                    expresiones = [cuenta(), cuenta(PENDIENTE, True), cuenta(PENDIENTE)]
                    expresiones.append(f'IF(B{r+1}=0,"{NO_APLICA}",C{r+1}/B{r+1})')
                else:
                    expresiones = [cuenta(PENDIENTE, True), cuenta(AUTO), cuenta(MANUAL), cuenta(INSUF)]
                    expresiones.append(f'IF(B{r+1}=0,"{NO_APLICA}",C{r+1}/B{r+1})')
                for c, (formula, cached) in enumerate(zip(expresiones, fila[1:]), 1):
                    estilo = fmt['total_pct' if total else 'pct'] if c == len(expresiones) else fmt['total'] if total else None
                    hoja.write_formula(r, c, '=' + formula, estilo, cached)
