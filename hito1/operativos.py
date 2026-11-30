"""Consolidado en formato de emisión y maestro de gestión con navegación común."""

from collections import Counter, defaultdict
from datetime import date
from pathlib import PurePosixPath
import re
from textwrap import wrap

import xlsxwriter

from .catalogo_v2 import ABIERTA, ESTADOS, INCORPORACION, REGLAS, RESPALDO, VERSION, parametros, reglas_de
from .diagnostico import AUTO, EXTRA, INSUF, MANUAL, PENDIENTE, normalizar
from .formularios import valor
from .reportes import BASE, CONSOLIDADO, escribir_tabla, estilos, plano


MAESTRO = '03 Libro maestro de gestión.xlsx'
IDS = ('ID inconsistencia (DXI)', 'ID consulta (DXQ)')
HOJAS = {
    ('1', 'RE'): 'Alimentadores RE', ('1', 'LD'): 'Alimentadores LD',
    ('2', 'G1'): 'Comunas G1', ('2', 'G3'): 'Comunas G3', ('3', 'A3'): 'Mecanismos',
    ('4', 'RE'): 'SE no informadas RE', ('4', 'LD'): 'SE no informadas LD',
    ('5', 'LD'): 'LD no informados',
}
GESTION = ('Alimentadores', 'Comunas G1', 'Comunas G3', 'Mecanismos', 'SE no informadas', 'LD no informados')


def ids(q):
    return q['DXI'] or ' | '.join(q.get('DXI candidatos', ())), q['DXQ']


def hoja_gestion(q):
    if q['Eje'] == 'Comunas':
        return 'Comunas G3' if q['Subtipo'] == 'G3' else 'Comunas G1'
    return q['Eje']


def vinculo(h, f, c, archivo, hoja, celda, texto, fmt):
    prefijo = 'external:' + archivo + '#' if archivo else 'internal:'
    h.write_url(f, c, f"{prefijo}'{hoja}'!{celda}", fmt['link'], texto)


def iniciar(libro, nombre, encabezados, fmt):
    h = libro.add_worksheet(nombre)
    h.write_row(0, 0, encabezados, fmt['cab'])
    h.set_row(0, 36)
    h.freeze_panes(1, 2)
    h.set_column(0, 1, 26)
    for i, titulo in enumerate(encabezados[2:], 2):
        h.set_column(i, i, max(16, min(43, len(titulo) + 1)))
    return h


def formatos(libro):
    f = estilos(libro)
    f['link'] = libro.add_format({'font_color': '#075D50', 'underline': 1, 'text_wrap': True, 'valign': 'vcenter'})
    f['precargado'] = libro.add_format({'text_wrap': True, 'valign': 'vcenter', 'font_color': '#43565D', 'bg_color': '#F4F6F6'})
    f['recibido'] = libro.add_format({'text_wrap': True, 'valign': 'vcenter', 'font_color': '#164838', 'bg_color': '#E5F3EB'})
    f['gestión'] = libro.add_format({'text_wrap': True, 'valign': 'vcenter', 'bg_color': '#FFF5DA'})
    f['texto'] = libro.add_format({'text_wrap': True, 'valign': 'vcenter'})
    return f


def escribir_consolidado(destino, maestro, registros, libros, renglones, anotaciones):
    filas_maestro = {}
    registros_grupo = defaultdict(list)
    for nombre in GESTION:
        orden = sorted((q for q in maestro if hoja_gestion(q) == nombre),
                       key=lambda q: (q['Distribuidora'], q['Consulta'], q['DXQ']))
        filas_maestro.update({q['DXQ']: (nombre, i) for i, q in enumerate(orden, 2)})
    por_procedencia = {(PurePosixPath(a).parts[1].rsplit(' - ', 1)[-1], PurePosixPath(a).name): (a, l)
                      for l in libros if l['grupo'].startswith('02_') for a in l['archivos']}
    encabezados = defaultdict(dict)
    instruccion = defaultdict(dict)
    originales = defaultdict(dict)
    for r in renglones.values():
        orig, l = por_procedencia[r['oficio'], r['archivo']]
        h = l['hojas'][r['hoja']]
        forma = (r['eje'], h['tipo'])
        valores = dict(h['filas'])[int(r['fila'])]
        idx = (r['id_consulta'], forma)
        originales[idx].setdefault('muestra', (r, orig, h, valores))
        for i, titulo in enumerate(h['encabezado'][2]):
            if titulo:
                clave = normalizar(titulo)
                encabezados[forma].setdefault(clave, titulo)
                if len(h['filas']) >= 4:
                    f4 = dict(h['filas']).get(4, ())
                    nota = valor(f4, i) if h['encabezado'][0] > 4 else ''
                    if nota:
                        instruccion[forma].setdefault(clave, str(nota))

    recibidos = defaultdict(list)
    manuales = []
    extraordinarios = []
    for r in registros:
        if r['Eje'] == EXTRA:
            extraordinarios.append(r)
        elif r.get('DXQ') and r.get('Formulario') and r['Clase'] != PENDIENTE:
            recibidos[r['DXQ'], (r['Eje código'], r['Formulario'])].append(r)
        elif (r['Clase'] != PENDIENTE and not r.get('DXQ')) or r.get('Hoja') == 'PDF':
            manuales.append(r)
            if r.get('Grupo A3'):
                registros_grupo[r['Grupo A3']].append(r)
    lugares = defaultdict(list)
    with xlsxwriter.Workbook(destino, {'strings_to_formulas': False, 'strings_to_urls': False}) as w:
        fmt = formatos(w)
        indice = w.add_worksheet('Índice')
        idx_q = w.add_worksheet('Consultas')
        indice.write(0, 0, 'Consolidado de respuestas · Hito 1 V2', fmt['titulo'])
        indice.set_column(0, 0, 36)
        indice.set_column(1, 1, 80)
        indice.write(2, 0, 'Verde: dato recibido. Gris: dato precargado. Ver las variantes de instrucciones en el paquete técnico.')
        indice.write(3, 0, 'La referencia de emisión representa una consulta o una rama sin afectación acreditada.')
        vinculo(indice, 5, 0, None, 'Consultas', 'A1', 'Buscar por DXI / DXQ', fmt)
        vinculo(indice, 6, 0, MAESTRO, 'Índice', 'A1', 'Abrir libro maestro de gestión', fmt)
        for ix, (forma, nombre) in enumerate(HOJAS.items(), 8):
            titulos = encabezados[forma]
            h = iniciar(w, nombre, (*IDS, *titulos.values(), 'Distribuidora', 'Tratamiento', 'Fuente / estado de fila'), fmt)
            h.set_column(len(titulos) + 4, len(titulos) + 4, 62)
            for col, k in enumerate(titulos, 2):
                if k in instruccion[forma]:
                    h.write_comment(0, col, instruccion[forma][k][:1500], {'author': 'Instrucción de emisión'})
            vinculo(indice, ix, 0, None, nombre, 'A1', nombre, fmt)
            fila = 1
            for q in sorted(maestro, key=lambda q: (q['Distribuidora'], q['Consulta'], q['DXQ'])):
                clave = (q['DXQ'], forma)
                if clave not in originales:
                    continue
                r, archivo, emitir, referencia = originales[clave]['muestra']
                orig_alineado = {normalizar(k): valor(referencia, i)
                                 for i, k in enumerate(emitir['encabezado'][2]) if k}
                filas = recibidos.get(clave) or [None]
                lugares[q['DXQ']].append((nombre, fila + 1))
                for rec in filas:
                    h.write(fila, 0, ids(q)[0], fmt['texto'])
                    gestion_h, gestion_f = filas_maestro[q['DXQ']]
                    vinculo(h, fila, 1, MAESTRO, gestion_h, f'A{gestion_f}', q['DXQ'], fmt)
                    lineas = 4 if q.get('DXI candidatos') else 2
                    alineado = {normalizar(k): (o, b, calculado, modo)
                                for k, o, b, calculado, modo in rec['Datos alineados']} if rec else {}
                    grupo = registros_grupo[q['Grupo A3']] if forma == ('3','A3') and 'MEC-14' in q['Reglas'] else []
                    if grupo:
                        compartidos = [{normalizar(k): (o, b, c, m) for k, o, b, c, m in g['Datos alineados']}
                                       for g in grupo]
                        for k, v in compartidos[0].items():
                            if all(c.get(k) == v for c in compartidos):
                                alineado[k] = v
                    for col, k in enumerate(titulos, 2):
                        o, b, calculado, modo = alineado.get(k, (orig_alineado.get(k), None, None, ''))
                        recibido = b is not None and b != o
                        dato = (calculado if modo and calculado is not None else b) if recibido else o
                        if not rec and isinstance(dato, str) and normalizar(dato) in ('comuna a', 'comuna b', 'comuna c', 'comuna d'):
                            dato = None
                        if dato is not None:
                            if isinstance(dato, str):
                                ancho = min(43, max(16, len(titulos[k]) + 1))
                                lineas = max(lineas, len(wrap(dato, width=max(12, int(ancho * 0.9)))))
                            if isinstance(dato, date):
                                dato = str(dato)
                            if k.startswith('id ') or k in ('interrupcion', 'barra balance', 'clave balance'):
                                dato = str(dato)
                            h.write(fila, col, plano(dato), fmt['recibido'] if recibido else fmt['precargado'])
                            if modo and recibido:
                                h.write_comment(fila, col, f'{modo}. Fórmula original recibida: {b}')
                    offset = len(titulos) + 2
                    h.write(fila, offset, q['Distribuidora'], fmt['texto'])
                    h.write(fila, offset + 1, rec['Clase'] if rec else q['Respuesta'], fmt['texto'])
                    fuente = (f"{rec['Archivo']} › {rec['Hoja']}!{rec['Fila']}" if rec else
                              f"Respuesta común {q['Grupo A3']} · consultar recepción de grupo" if grupo else
                              f"Referencia de emisión · {archivo} › {r['hoja']}!{r['fila']}")
                    h.write(fila, offset + 2, fuente, fmt['texto'])
                    lineas = max(lineas, len(wrap(fuente, width=55)))
                    h.set_row(fila, min(124, max(33, lineas * 15 + 3)))
                    fila += 1
            h.autofilter(0, 0, fila-1, len(titulos)+4)
        idx_q.write_row(0, 0, (*IDS, 'Distribuidora', 'Eje', 'Caso', 'Tratamiento', 'Ir al formulario'), fmt['cab'])
        idx_q.set_row(0, 30)
        idx_q.set_column(0, 1, 40)
        idx_q.set_column(2, 3, 23)
        idx_q.set_column(4, 4, 55)
        idx_q.set_column(5, 6, 24)
        idx_q.freeze_panes(1, 2)
        for i, q in enumerate(sorted(maestro, key=lambda q: (q['Distribuidora'], q['Eje'], q['DXQ'])), 1):
            idx_q.write_row(i, 0, (*ids(q), q['Distribuidora'], q['Eje'], q['Consulta'], q['Respuesta']))
            hoja, fila = lugares[q['DXQ']][0]
            vinculo(idx_q, i, 6, None, hoja, f'A{fila}', f'{hoja} · {fila}', fmt)
        idx_q.autofilter(0, 0, len(maestro), 6)
        escribir_tabla(w, 'Recepción manual', [
            (r['Registro'], r.get('DXQ',''), r.get('Grupo A3',''), r.get('Candidatos DXQ',''),
             r['Distribuidora'], r['Eje'], r['Archivo'], r['Hoja'], r['Fila'], r['Clase'], r['Acción'])
            for r in manuales
        ], fmt, ('Recepción', 'DXQ acreditado', 'Grupo A3', 'Candidatos DXQ', 'Dx', 'Eje', 'Archivo', 'Hoja',
                  'Fila / página', 'Tratamiento', 'Acción'))
        escribir_tabla(w, 'Evidencia de cartas', [
            (a['archivo'], a['pagina'], a['consultas'], a.get('cita'), a.get('dato'), a['acción']) for a in anotaciones
        ], fmt, ('Archivo', 'Página', 'DXQ', 'Cita', 'Antecedente', 'Acción'))
        escribir_tabla(w, 'Información extraordinaria', [
            (r['Registro'], r['Distribuidora'], r['Tipo cliente'], r['Archivo'], r['Hoja'], r['Fila'],
             r['Clase'], r.get('Cotejo extraordinario'), r['Acción']) for r in extraordinarios
        ], fmt, ('Recepción', 'Dx', 'Tipo', 'Archivo', 'Hoja', 'Fila', 'Tratamiento', 'Cotejo', 'Acción'))
        vinculo(indice, 18, 0, None, 'Recepción manual', 'A1', 'Recepción manual y ambiguos', fmt)
        vinculo(indice, 19, 0, None, 'Evidencia de cartas', 'A1', 'Evidencia de cartas', fmt)
    return lugares


def condicion(q, rs):
    if q['Eje'] != 'Alimentadores':
        return REGLAS[reglas_de(q)[0]][4]
    if q['Respuesta'] in (INSUF, PENDIENTE):
        return ABIERTA
    incorpora = any(r['Afectación real'] for r in rs)
    justifica = bool(set(reglas_de(q)) & {'ALI-01', 'ALI-02'})
    if incorpora and justifica:
        return INCORPORACION + ' Verificar también respaldo válido de los otros alcances justificados.'
    return INCORPORACION if incorpora else RESPALDO if justifica else ABIERTA


def escribir_maestro(destino, maestro, registros, puente, lugares, columnas):
    antecedentes = defaultdict(list)
    por_dxi = defaultdict(list)
    por_dxq = defaultdict(list)
    for p in puente:
        if p['materializado']:
            if p['id_inconsistencia']:
                por_dxi[p['id_inconsistencia']].append(p)
            if p['id_consulta']:
                por_dxq[p['id_consulta']].append(p)
    for r in registros:
        if r.get('DXQ') and (r['Clase'] != PENDIENTE or r['Afectación real']):
            antecedentes[r['DXQ']].append(r)
    navegacion = {}
    with xlsxwriter.Workbook(destino, {'strings_to_formulas': False, 'strings_to_urls': False}) as w:
        fmt = formatos(w)
        indice = w.add_worksheet('Índice')
        indice.write(0, 0, 'Libro maestro de gestión · Hito 1 V2', fmt['titulo'])
        indice.set_column(0, 0, 41)
        indice.write(2, 0, 'Gestión humana en amarillo. Guardar una copia con decisiones. Cada regeneración usa una carpeta nueva.')
        indice.write(3, 0, 'Los IDs de la base abarcan alcance y contexto acreditado. Los roles del puente determinan el uso.')
        titulos = (*IDS, 'Distribuidora', 'Caso', 'Regla', 'Tratamiento', 'Motivo breve', 'Acción prevista',
                   'Estado inicial', 'Formulario', 'Base identificada', 'Condición futura de cierre',
                   'Responsable', 'Decisión / respaldo aprobado', 'Registro nuevo / clave', 'Estado declarado',
                   'Revisor', 'Resultado de revisión cruzada')
        for ix, nombre in enumerate(GESTION, 5):
            h = iniciar(w, nombre, titulos, fmt)
            anchos = {3: 45, 4: 21, 6: 38, 7: 50, 11: 65, 13: 36, 17: 34}
            for col, ancho in anchos.items():
                h.set_column(col, col, ancho)
            vinculo(indice, ix, 0, None, nombre, 'A1', nombre, fmt)
            qs = sorted((q for q in maestro if hoja_gestion(q) == nombre),
                        key=lambda q: (q['Distribuidora'], q['Consulta'], q['DXQ']))
            for i, q in enumerate(qs, 1):
                rs = antecedentes[q['DXQ']]
                candidatos = por_dxq[q['DXQ']]
                if nombre == 'Alimentadores':
                    # BR puede residir en un paño existente. Buscar el paño objetivo en el texto de origen.
                    paño = q['Consulta'].split()[1]
                    padre = por_dxi[q['DXI']]
                    especificas = [x for x in padre if re.search(r'(?<!\d)' + paño + r'(?!\d)', str(x['BR']))]
                    candidatos = especificas or padre
                elif not candidatos and nombre == 'Mecanismos' and q.get('DXI candidatos'):
                    # Candidatos no equivalentes se conservan en el paquete, nunca como marcación individual.
                    candidatos = []
                pp = min(candidatos, key=lambda p: p['fila verificada']) if candidatos else None
                regla = reglas_de(q)
                acciones = list(dict.fromkeys(r['Acción'] for r in rs if r['Acción']))
                if q.get('Propuesta de grupo'):
                    acciones = [q['Propuesta de grupo']['acción']]
                motivo = q['Alertas'][0] if q['Alertas'] else REGLAS[regla[0]][0]
                celdas = (*ids(q), q['Distribuidora'], q['Consulta'], ' | '.join(regla), q['Respuesta'],
                          motivo, ' | '.join(acciones[:2]) or REGLAS[regla[0]][3], ESTADOS[q['Respuesta']])
                for c, v in enumerate(celdas):
                    h.write(i, c, v, fmt['texto'])
                cierre = condicion(q, rs)
                lineas = [len(wrap(str(v), width=int(anchos.get(c, 24) * 0.9)))
                          for c, v in enumerate(celdas)]
                lineas.append(len(wrap(cierre, width=59)))
                h.set_row(i, min(124, max(36, 15 * max(lineas) + 5)))
                nom, fila = lugares[q['DXQ']][0]
                vinculo(h, i, 9, CONSOLIDADO, nom, f'A{fila}', f'{nom} · {fila}', fmt)
                base_celda = ''
                if pp:
                    base_celda = columnas[q['Número eje']] + str(pp['fila verificada'])
                    vinculo(h, i, 10, BASE, 'Consolidado', base_celda, f'{base_celda} · {pp["referencia_C25"]}', fmt)
                else:
                    h.write(i, 10, 'Sin fila propia' if q['Número eje'] in ('4', '5') else 'Ver candidatos / reserva', fmt['texto'])
                h.write(i, 11, cierre, fmt['texto'])
                for j in range(12, len(titulos)):
                    h.write_blank(i, j, None, fmt['gestión'])
                navegacion[q['DXQ']] = (nombre, i+1, nom, fila, base_celda)
            h.autofilter(0, 0, len(qs), len(titulos)-1)
        escribir_tabla(w, 'Información extraordinaria', [
            (r['Registro'], r['Distribuidora'], r['Archivo'], r['Hoja'], r['Fila'], 'EXT-01', r['Clase'],
             r['Acción'], ESTADOS[r['Clase']], REGLAS['EXT-01'][4])
            for r in registros if r['Eje'] == EXTRA
        ], fmt, ('Recepción', 'Dx', 'Archivo', 'Hoja', 'Fila', 'Regla', 'Tratamiento', 'Acción', 'Estado', 'Cierre futuro'))
        padres = defaultdict(list)
        for q in maestro:
            if q['Número eje'] == '1':
                padres[q['DXI']].append(q['DXQ'])
        escribir_tabla(w, 'Alcances DXI Alimentadores',
                       [(dxi, len(dxqs), sorted(dxqs), 'Verificar todos los DXQ necesarios y sus evidencias de cierre')
                        for dxi, dxqs in sorted(padres.items())], fmt,
                       ('DXI barra–Dx', 'Número de paños', 'DXQ que componen el alcance', 'Condición de cierre del padre'))
        vinculo(indice, 15, 0, None, 'Alcances DXI Alimentadores', 'A1', 'Alcances por padre de Alimentadores', fmt)
        escribir_tabla(w, 'Acciones por registro', [
            (q, r.get('DXI',''), r['Registro'], r['Tipo cliente'], r.get('Regla',''), r['Clase'], r['Acción'],
             r['Brechas'], f"{r['Archivo']} › {r['Hoja']}!{r['Fila']}", r.get('Requiere ingeniería', False))
            for q, rs in sorted(antecedentes.items()) for r in rs
        ], fmt, ('DXQ', 'DXI', 'Recepción', 'Rama', 'Regla', 'Tratamiento', 'Acción', 'Brechas', 'Fuente', 'Ingeniería'))
        conteos = Counter(r for q in maestro for r in reglas_de(q))
        conteos['EXT-01'] = sum(r['Eje'] == EXTRA for r in registros)
        escribir_tabla(w, 'Reglas de negocio', [
            (VERSION, k, *v, parametros(k), conteos[k]) for k, v in REGLAS.items()
        ], fmt, ('Versión', 'ID regla', 'Casuística', 'Condición y exclusiones', 'Tratamiento H1',
                 'Acción futura', 'Evidencia de cierre', 'Parámetros', 'Casos de la ejecución'))
        vinculo(indice, 13, 0, None, 'Reglas de negocio', 'A1', 'Catálogo y parámetros', fmt)
        vinculo(indice, 14, 0, None, 'Acciones por registro', 'A1', 'Acciones, fuentes y brechas por registro', fmt)
        escribir_tabla(w, 'Alertas', [
            (q['Distribuidora'], q['Eje'], a, q['DXQ'], q['Localizadores']) for q in maestro for a in q['Alertas']
        ] + [(r['Distribuidora'], r['Eje'], a, r['Registro'], f"{r['Archivo']} › {r['Hoja']}!{r['Fila']}")
             for r in registros if r['Eje'] == EXTRA for a in r['Alertas']], fmt,
             ('Distribuidora', 'Eje', 'Alerta', 'DXQ o recepción', 'Localizador'))
        escribir_tabla(w, 'Brechas', [
            (r['Distribuidora'], r['Eje'], r['Tipo cliente'], f, r['Registro'], r.get('DXQ',''),
             f"{r['Archivo']} › {r['Hoja']}!{r['Fila']}")
            for r in registros if r['Afectación real'] for f in r['Brechas']
        ], fmt, ('Distribuidora', 'Eje', 'Tipo cliente', 'Campo faltante', 'Recepción', 'DXQ', 'Localizador'))
    return navegacion
