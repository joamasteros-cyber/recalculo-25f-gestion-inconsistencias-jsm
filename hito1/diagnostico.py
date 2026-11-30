"""Diagnóstico H1. Conserva controles separados de evaluación y resolución."""

from collections import defaultdict
from datetime import datetime
from hashlib import sha256
from math import isfinite
from pathlib import PurePosixPath
import re

from openpyxl.utils.cell import column_index_from_string, get_column_letter

from .formularios import datos_de_hoja, normalizar, valor, valor_identidad
from .maestros import EJES
from .preauditoria import EMISION, RECEPCION


AUTO = 'Automático potencial'
MANUAL = 'Manual'
INSUF = 'Insuficiente'
PENDIENTE = 'Sin respuesta'
EXTRA = 'Información extraordinaria'
ORDEN = {PENDIENTE: 0, AUTO: 1, MANUAL: 2, INSUF: 3}


def presente(v):
    return v is not None and (not isinstance(v, str) or bool(v.strip()))


def sustantivo(v):
    return presente(v) and normalizar(v) not in {'no aplica', 'n a', 'na', 'sin informacion', 's i'}


def fecha(v):
    if isinstance(v, datetime):
        return v
    if not isinstance(v, str):
        return None
    try:
        return datetime.fromisoformat(v.strip())
    except ValueError:
        for fmt in ('%d-%m-%Y %H:%M:%S', '%d-%m-%Y %H:%M', '%d/%m/%Y %H:%M:%S', '%d/%m/%Y %H:%M'):
            try:
                return datetime.strptime(v.strip(), fmt)
            except ValueError:
                continue
    return None


def numero(v):
    if isinstance(v, bool):
        return None
    try:
        x = float(str(v).replace(',', '.'))
    except (ValueError, TypeError):
        return None
    return x if isfinite(x) else None


def identidad(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return str(int(v)) if v == int(v) else str(v)
    return valor_identidad(v)


def id_ruta(libro):
    return PurePosixPath(libro).name


def indice_encabezados(claves_originales, claves_recibidas):
    return {i: claves_recibidas.index(k) for i, k in enumerate(claves_originales)
            if k and claves_originales.count(k) == claves_recibidas.count(k) == 1}


def indices_identidad(tipo, eje):
    if tipo == 'A3':
        return tuple(range(1, 20))
    if tipo == 'G1':
        return 1, 2, 3, 5, 7, 9
    if tipo == 'G3':
        return 0, 2, 4, 15, 28
    if eje == '4':
        return 0, 15
    if eje == '5':
        return 24, 25, 26, 15
    return 0, 2, 15


def catalogos(libro, hoja):
    resultado = {}
    for v in libro['validaciones']:
        if v.get('hoja') != hoja or v['atributos'].get('type') != 'list':
            continue
        ex = dict(v['expresiones'])
        rangos = ex.get('sqref', v['atributos'].get('sqref', ''))
        formula = ex.get('f', ex.get('formula1', '')).lstrip('=')
        m = re.fullmatch(r"'?([^'!]+)'?!\$?([A-Z]+)\$?(\d+):\$?([A-Z]+)\$?(\d+)", formula)
        if m and m[2] == m[4]:
            nombre = next((h for h in libro['hojas'] if h.casefold() == m[1].casefold()), None)
            datos = dict(libro['hojas'][nombre]['filas']) if nombre else {}
            c = column_index_from_string(m[2]) - 1
            opciones = {normalizar(valor(datos.get(n, ()), c)) for n in range(int(m[3]), int(m[5]) + 1)}
        else:
            opciones = {normalizar(i) for i in formula.strip('"').split(',')} if formula.startswith('"') else set()
        for r in rangos.split():
            col = re.match(r'\$?([A-Z]+)', r)
            if col:
                c = column_index_from_string(col[1]) - 1
                resultado.setdefault(c, set()).update(opciones - {''})
    return resultado


def ausencia(v):
    s = normalizar(v)
    return bool(re.search(r'(no existe|sin clientes|sin consumos|no (?:se )?result[oa] afectad|'
                          r'no (?:tiene|presenta|hubo|hay|registra) (?:clientes|consumos|afectaci)|'
                          r'fuera de servicio|no abastecia)', s))


def diagnosticar_fila(tipo, eje, v, cambio, selectores, alertas):
    """Verdad de recepción y suficiencia a nivel de fila, sin imputación."""
    just = 29 if tipo == 'G3' else (24 if tipo == 'RE' else 26) if eje == '4' else 23 if tipo == 'RE' else 25
    faltas = []
    minutos = None
    real = False
    if tipo == 'G1':
        responde = any(cambio(i) and presente(v(i)) for i in (10, 11))
        lista = v(10)
        if not responde:
            return PENDIENTE, '', faltas, real, minutos
        if not sustantivo(lista):
            faltas.append('Listado de comunas')
            return INSUF, 'Solicitar listado habitual', faltas, real, minutos
        partes = [normalizar(i) for i in str(lista).split(';')]
        if not all(partes) or len(set(partes)) < len(partes) or re.search(r'[,/\n]|\d', str(lista)):
            alertas.add('Listado comunal requiere interpretación')
        return (MANUAL if alertas else AUTO), 'Contrastar listado con BC y respaldos BO', faltas, real, minutos
    if tipo == 'A3':
        responde = any(cambio(i) and presente(v(i)) for i in range(21, 26))
        if not responde:
            return PENDIENTE, '', faltas, real, minutos
        cat = selectores.get(22, set())
        mecanismo = normalizar(v(22))
        if not sustantivo(v(22)):
            faltas.append('Mecanismo de recuperación')
        elif not cat or mecanismo not in cat:
            alertas.add('Mecanismo fuera de catálogo o catálogo sin verificar')
        if mecanismo == 'generacion local' and normalizar(v(11)) == 'ld':
            if not sustantivo(v(23)):
                faltas.append('Origen de generación local')
            elif normalizar(v(23)) not in selectores.get(23, set()):
                alertas.add('Origen de generación local fuera de catálogo')
        if cambio(16):
            alertas.add('Disponibilidad original modificada')
        fecha_q, fecha_r = fecha(v(16)), fecha(v(17))
        if fecha_q and fecha_r:
            minutos = (fecha_q - fecha_r).total_seconds() / 60
        else:
            alertas.add('Horas originales sin cotejo')
        if cambio(21) and sustantivo(v(21)):
            alertas.add('Rectificación de normalización')
        observacion = ' '.join(normalizar(v(i)) for i in (24, 25))
        if re.search(r'parcial|segundo evento|diferentes eventos|estimad|verifica|no corresponde', observacion):
            alertas.add('Precisión técnica requiere revisión')
        if mecanismo == 'recuperacion con la disponibilidad de la barra':
            if minutos is None or not 0 <= minutos <= 5:
                alertas.add('Diferencia de horas fuera del candidato simple')
            else:
                alertas.add('Candidato de hasta 5 min condicionado a H2')
        bloqueantes = alertas - {'Candidato de hasta 5 min condicionado a H2'}
        return (INSUF if faltas else MANUAL if bloqueantes else AUTO), 'Evaluar mecanismo, episodio y horas en H2', faltas, False, minutos

    tiene_selector = eje != '5'
    justifica = tiene_selector and cambio(just) and sustantivo(v(just))
    justifica_libre = any(cambio(i) and ausencia(v(i)) for i in (4, 22, 23))
    real = any(cambio(i) and sustantivo(v(i)) for i in (5, 6, 8, 11, 20))
    # Un texto en nombre o comentario es un pronunciamiento cuando no hay datos de afectación.
    extra = any(cambio(i) and sustantivo(v(i)) for i in (4, 21, 22, 23) if i != just or tiene_selector)
    if real:
        clase_cliente = tipo if tipo in ('RE', 'LD') else normalizar(v(17)).upper()
        campos = [(5, 'Pérdida de consumo'), (6, 'Hora de desconexión'), (8, 'Hora de normalización'),
                  (9, 'Comuna real'), (10, 'Segmento de transmisión zonal'),
                  (0, 'ID barra'), (2, 'ID paño'), (4, 'Alimentador o consumo')]
        if clase_cliente == 'RE':
            campos.append((20, 'Cpph'))
        elif clase_cliente == 'LD':
            campos.extend(((18, 'ID cliente'), (19, 'Razón social cliente'), (24, 'ID punto de suministro')))
        else:
            alertas.add('Tipo de cliente no acreditado')
        for i, campo in campos:
            dato = v(i)
            valido = sustantivo(dato)
            if i in (5, 20):
                n = numero(dato)
                valido = n is not None and n >= 0
            if i in (6, 8):
                valido = fecha(dato) is not None
            if i == 9 and re.fullmatch(r'comuna [a-d]', normalizar(dato)):
                valido = False
                alertas.add('Comuna ficticia en afectación')
            if not valido:
                faltas.append(campo)
        desconexion, normalizacion = fecha(v(6)), fecha(v(8))
        if desconexion and normalizacion and normalizacion < desconexion:
            alertas.add('Horas de afectación incompatibles')
        if justifica or justifica_libre:
            alertas.add('Justificación y afectación en la misma fila')
        duracion = numero(v(7))
        if desconexion and normalizacion and duracion is not None:
            horas = (normalizacion - desconexion).total_seconds() / 3600
            if abs(horas - duracion) > 1 / 60:
                alertas.add('Tr y fechas incompatibles')
        return (INSUF if faltas else MANUAL), 'Revisar incorporación y alcance de la afectación', faltas, True, minutos
    if justifica:
        if normalizar(v(just)) not in selectores.get(just, set()):
            alertas.add('Justificación fuera del catálogo original')
        return (MANUAL if alertas else AUTO), 'Evaluar justificación y alcance en H2', faltas, real, minutos
    if justifica_libre or extra:
        alertas.add('Pronunciamiento fuera de selector')
        if not justifica_libre:
            alertas.add('Suficiencia no evaluada')
        return MANUAL, 'Interpretar pronunciamiento y comprobar suficiencia', faltas, real, minutos
    return PENDIENTE, '', faltas, real, minutos


def hueco(original, recibido):
    # Evita transformar 0 real o diferencias de fórmulas en valores inventados.
    return identidad(original) != identidad(recibido)


def consolidar(consultas, renglones, unidades, ambiguas, libros, cotejos, documentos, anotaciones, comunas_base=None):
    comunas_base = comunas_base or {}
    libros_origen = {ruta: l for l in libros if l['grupo'] == EMISION for ruta in l['archivos']}
    libros_recibidos = {l['SHA-256']: l for l in libros if l['grupo'] == RECEPCION}
    maestro = {}
    for dxq, q in consultas.items():
        dxi = q['id_inconsistencia_confirmada']
        maestro[dxq] = {
            'DXQ': dxq, 'DXI': dxi, 'Distribuidora': q['empresa'], 'Eje': EJES[q['eje']],
            'Número eje': q['eje'], 'Subtipo': unidades[dxi]['subtipo'] if dxi else 'A3 ambiguo',
            'Consulta': q['alcance_consultado'], 'Oficio': q['oficio'], 'Archivo emitido': q['archivo'],
            'Respuesta': PENDIENTE, 'Pendiente documental': False, 'Alertas': set(),
            'Tipos esperados': set(), 'Tipos informados': set(), 'Localizadores': set(),
            'Modo de consolidación': 'Pendiente',
        }
        if dxq in ambiguas:
            maestro[dxq]['Alertas'].add('Correspondencia A3 ambigua')

    ubicaciones = defaultdict(list)
    for r in renglones.values():
        ubicaciones[r['oficio'], r['archivo'], r['hoja']].append(r)
        q = maestro[r['id_consulta']]
        if r['tipo_cliente'] in ('RE', 'LD'):
            q['Tipos esperados'].add(r['tipo_cliente'])

    campos, registros, excepciones = [], [], []
    respuestas_agrupadas = defaultdict(list)
    for cotejo in cotejos:
        huella = cotejo['SHA-256']
        libro = libros_recibidos[huella]
        ruta = libro['archivos'][0]
        opciones = cotejo['candidatos_de_libro']
        if len(opciones) != 1:
            distribuidora = {'eec': 'EEC Colina', 'enel distribucion': 'Enel Distribución',
                            'socoepa': 'Socoepa'}.get(cotejo['empresas'][0], cotejo['empresas'][0])
            for nombre, h in libro['hojas'].items():
                if not h['encabezado']:
                    if normalizar(nombre) not in ('instrucciones', 'config'):
                        excepciones.append((ruta, nombre, '', 'Formato no reconocido o respaldo auxiliar'))
                    continue
                for n, fila in datos_de_hoja(h):
                    clave = sha256(f'{huella}:{nombre}:{n}'.encode()).hexdigest()[:24]
                    tipo = h['tipo']
                    alertas = {'Entrega extraordinaria en conciliación'}
                    v = lambda i: valor(fila, i)
                    estado, accion, faltas, real, _ = diagnosticar_fila(
                        tipo, '5' if tipo == 'LD' else '1', v, lambda i: True, {}, alertas,
                    )
                    registros.append({
                        'Registro': clave, 'DXQ': '', 'DXR': '', 'Candidatos DXQ': '',
                        'Distribuidora': distribuidora, 'Eje': EXTRA, 'Tipo cliente': tipo,
                        'Archivo': ruta, 'Hoja': nombre, 'Fila': n, 'Enlace': 'Extraordinario',
                        'Clase': INSUF if real and faltas else MANUAL, 'Modo de consolidación': 'Manual',
                        'Acción': accion or 'Conciliar entrega extraordinaria con base y expediente',
                        'Afectación real': real, 'Brechas': faltas if real else [],
                        'Alertas': sorted(alertas), 'SHA-256': huella,
                    })
                    for i, k in enumerate(h['encabezado'][2]):
                        if k and presente(v(i)):
                            campos.append((clave, k, None, v(i), 'Recibido extraordinario', '', ''))
            continue

        ruta_original = opciones[0]
        original = libros_origen[ruta_original]
        oficio = PurePosixPath(ruta_original).parts[1].rsplit(' - ', 1)[-1]
        archivo = id_ruta(ruta_original)
        eje = cotejo['anexo'][1:]
        distribuidora = next((q['Distribuidora'] for q in maestro.values()
                              if q['Oficio'] == oficio), oficio)
        for nombre, estructura in cotejo['hojas'].items():
            emitida = original['hojas'][nombre]
            tipo = emitida['tipo']
            emitidos = ubicaciones[oficio, archivo, nombre]
            indice = dict(emitida['filas'])
            if not estructura.get('hoja recibida') or not estructura.get('filas'):
                excepciones.append((ruta, nombre, '', 'Hoja ausente, vacía o sin encabezado reconocido'))
            if not estructura.get('hoja recibida'):
                continue
            recibida = libro['hojas'][estructura['hoja recibida']]
            if not recibida['encabezado'] or not emitida['encabezado']:
                continue
            catalogo = catalogos(original, nombre)
            actual_catalogo = catalogos(libro, estructura['hoja recibida'])
            columnas = indice_encabezados(emitida['encabezado'][1], recibida['encabezado'][1])
            llaves = indices_identidad(tipo, eje)
            origenes = defaultdict(list)
            for r in emitidos:
                origen = indice.get(int(r['fila']))
                if origen is None:
                    raise ValueError(f"No existe el DXR {r['localizador']} en el original cotejado")
                origenes[tuple(identidad(valor(origen, i)) for i in llaves)].append(r)
            for diagnostico in estructura['alertas']:
                excepciones.append((ruta, estructura['hoja recibida'], '', diagnostico))
            for n, fila in datos_de_hoja(recibida):
                d = lambda i: valor(fila, columnas[i]) if i in columnas else None
                buscada = tuple(identidad(d(i)) for i in llaves)
                candidatos = origenes.get(buscada, []) if all(i in columnas for i in llaves) else []
                edicion_q = False
                if tipo == 'A3' and not candidatos and all(i in columnas for i in llaves):
                    nuevos = [r for k, rr in origenes.items() if k[:15] == buscada[:15] and k[16:] == buscada[16:] for r in rr]
                    if len(nuevos) == 1:
                        candidatos = nuevos
                        edicion_q = True
                posibles = sorted({r['id_consulta'] for r in candidatos})
                dxq = posibles[0] if len(posibles) == 1 else ''
                dxr = candidatos[0]['id_renglon_emitido'] if len(candidatos) == 1 else ''
                posibles_origen = [indice[int(r['fila'])] for r in candidatos]
                if len(posibles_origen) > 1 and tipo in ('RE', 'LD'):
                    iguales = [r for r in candidatos if identidad(valor(indice[int(r['fila'])], 9)) == identidad(d(9))]
                    if len(iguales) == 1:
                        dxr = iguales[0]['id_renglon_emitido']
                        posibles_origen = [indice[int(iguales[0]['fila'])]]
                def original_celda(i):
                    opciones = [valor(f, i) for f in posibles_origen]
                    if opciones and all(not hueco(opciones[0], k) for k in opciones):
                        return opciones[0]
                    return None
                def v(i):
                    return d(i) if i in columnas else None
                def cambio(i):
                    return i in columnas and hueco(original_celda(i), v(i))
                alertas = set()
                if tipo == 'A3' and (len(posibles) > 1 or dxq in ambiguas):
                    alertas.add('Correspondencia A3 ambigua')
                if tipo == 'A3' and edicion_q:
                    alertas.add('Disponibilidad original modificada')
                if tipo == 'A3' and normalizar(distribuidora) == 'chilquinta' and not 'quintay' in normalizar(v(7)):
                    alertas.add('Episodios múltiples documentados')
                for i in catalogo:
                    dato = v(i)
                    if presente(dato) and cambio(i) and normalizar(dato) not in catalogo[i]:
                        alertas.add('Selector fuera del catálogo original')
                if not candidatos:
                    alertas.add('Renglón recibido sin alcance conciliado')
                if tipo in ('RE', 'LD') and eje == '1' and not candidatos:
                    contexto = {r['id_consulta'] for k, rs in origenes.items()
                                if k[0] == buscada[0] and k[2] == buscada[2] for r in rs}
                    if contexto:
                        alertas.add('Paño distinto o adicional en barra consultada')
                        for id_contexto in contexto:
                            maestro[id_contexto]['Alertas'].add('Paño distinto o adicional en barra consultada')
                            maestro[id_contexto]['Localizadores'].add(f"{ruta} › {estructura['hoja recibida']}!{n} (contexto)")
                if dxq and tipo == 'G1':
                    # El listado recibido puede revelar una diferencia, sin imputar afectación al evento.
                    base_comunas = comunas_base.get(dxq, set())
                    nuevas = {normalizar(c) for c in str(v(10)).split(';')} - base_comunas
                    if sustantivo(v(10)) and (base_comunas and nuevas or maestro[dxq]['Subtipo'] == 'G1b'):
                        alertas.add('Contrastar diferencia comunal con base')
                if eje == '5':
                    alertas.add('Contradicción de instrucción A5 sobre STZ y Cpph')
                estado, accion, faltas, real, minutos = diagnosticar_fila(tipo, eje, v, cambio, catalogo, alertas)
                clave = sha256(f"{huella}:{estructura['hoja recibida']}:{n}".encode()).hexdigest()[:24]
                cliente = tipo if tipo in ('RE', 'LD') else normalizar(v(11 if tipo == 'A3' else 17)).upper()
                registro = {
                    'Registro': clave, 'DXQ': dxq, 'DXR': dxr, 'Candidatos DXQ': ' | '.join(posibles),
                    'DXI': maestro[dxq]['DXI'] if dxq else '', 'Distribuidora': distribuidora, 'Eje': EJES[eje],
                    'Tipo cliente': cliente, 'Archivo': ruta, 'Hoja': estructura['hoja recibida'], 'Fila': n,
                    'Enlace': 'DXR comprobado' if dxr else 'Alcance único' if dxq else 'Candidatos' if posibles else 'Excepción',
                    'Clase': estado, 'Acción': accion or ('Conciliar identidad' if not dxq else ''),
                    'Modo de consolidación': 'Automática' if dxq else 'Manual' if estado != PENDIENTE else 'Pendiente',
                    'Afectación real': real, 'Brechas': faltas, 'Alertas': sorted(alertas),
                    'Causal literal': v(22) if tipo == 'A3' else '',
                    'Anticipación minutos': minutos, 'SHA-256': huella,
                }
                registros.append(registro)
                datos_originales = emitida['encabezado'][2]
                for i, k in enumerate(datos_originales):
                    if not k:
                        continue
                    a, b = original_celda(i), v(i)
                    if presente(a) or presente(b) or i in catalogo:
                        selector = '' if i not in catalogo else 'Vacío' if not presente(b) else 'En catálogo' if normalizar(b) in catalogo[i] else 'Fuera de catálogo'
                        origen = 'Recibido' if cambio(i) else 'Precargado conservado' if presente(a) else 'Vacío'
                        serial_a, serial_b = '', ''
                        if (tipo == 'A3' and i in (15, 16, 17, 21)) or i in (6, 8):
                            if len(candidatos) == 1:
                                nro = candidatos[0]['fila']
                                serial_a = emitida.get('numéricos OOXML', {}).get(f'{get_column_letter(i+1)}{nro}', '')
                            if i in columnas:
                                serial_b = recibida.get('numéricos OOXML', {}).get(f'{get_column_letter(columnas[i]+1)}{n}', '')
                        campos.append((clave, k, a, b, origen, selector, columnas.get(i) in actual_catalogo,
                                       serial_a, serial_b))
                # Conservar columnas adicionales aun cuando no pertenezcan al esquema.
                for i, k in enumerate(recibida['encabezado'][2]):
                    if k and i not in columnas.values() and presente(valor(fila, i)):
                        campos.append((clave, k, None, valor(fila, i), 'Columna adicional', '', i in actual_catalogo))
                if dxq:
                    q = maestro[dxq]
                    if estado == INSUF:
                        q['Alertas'].update(f'Falta o invalidez: {campo}' for campo in faltas)
                    elif estado == MANUAL:
                        q['Alertas'].update(alertas)
                    ubic = f"{ruta} › {registro['Hoja']}!{n}"
                    q['Localizadores'].add(ubic)
                    if estado != PENDIENTE:
                        q['Alertas'].update(alertas)
                        q['Respuesta'] = max((q['Respuesta'], estado), key=ORDEN.get)
                        q['Tipos informados'].add(cliente)
                        q['Modo de consolidación'] = 'Automática'
                elif posibles and estado != PENDIENTE:
                    firma = tuple(identidad(v(i)) for i in range(21, 26))
                    respuestas_agrupadas[(ruta, tuple(posibles))].append((registro, firma))
                elif not dxq:
                    excepciones.append((ruta, registro['Hoja'], n, 'Renglón sin correspondencia auditada'))
        for nombre in cotejo.get('hojas adicionales', []):
            excepciones.append((ruta, nombre, '', 'Hoja adicional o evidencia auxiliar'))

    for (_, posiciones), recibidas in respuestas_agrupadas.items():
        # La cobertura común se acredita por cardinalidad y respuesta literal idéntica.
        # Ningún registro recibido se asigna a una consulta individual por su posición.
        cobertura = len(recibidas) == len(posiciones) and len({f for _, f in recibidas}) == 1
        for dxq in posiciones:
            q = maestro[dxq]
            if cobertura:
                q['Respuesta'] = INSUF if any(r['Clase'] == INSUF for r, _ in recibidas) else MANUAL
                q['Modo de consolidación'] = 'Manual'
                q['Alertas'].add('Pronunciamiento común A3 sin asignación individual')
                q['Tipos informados'].update(r['Tipo cliente'] for r, _ in recibidas)
                q['Alertas'].update(f'Falta o invalidez: {campo}' for r, _ in recibidas for campo in r['Brechas'])
            else:
                q['Pendiente documental'] = True
                q['Alertas'].add('Pronunciamiento A3 de alcance grupal pendiente de adjudicar')
            for r, _ in recibidas:
                q['Localizadores'].add(f"{r['Archivo']} › {r['Hoja']}!{r['Fila']} (candidato)")
    for r in anotaciones:
        archivo, pagina = r['archivo'], r['pagina']
        coincidencias = [d for d in documentos if any(a.endswith(archivo) for a in d['archivos'])
                         and d['SHA-256'] == r.get('sha256', d['SHA-256'])]
        if len(coincidencias) != 1 or not any(p['pagina'] == pagina for p in coincidencias[0]['paginas']):
            excepciones.append((archivo, 'PDF', pagina, 'Anotación sin documento/página verificable'))
            continue
        página = next(p for p in coincidencias[0]['paginas'] if p['pagina'] == pagina)
        página.setdefault('observaciones', []).append(r['alerta'])
        if r.get('revisión'):
            página['lectura'] = r['revisión']
        for dxq in r['consultas']:
            q = maestro[dxq]
            q['Alertas'].add(r['alerta'])
            q['Localizadores'].add(f'{archivo}, p. {pagina}')
            if r.get('clase'):
                q['Respuesta'] = max((q['Respuesta'], r['clase']), key=ORDEN.get)
                q['Modo de consolidación'] = 'Manual'
                q['Tipos informados'].update(r.get('ramas', []))
            elif q['Respuesta'] == PENDIENTE:
                q['Pendiente documental'] = True
        if r.get('registro'):
            q = maestro[r['consultas'][0]]
            registro = r['registro']
            clave = sha256(f"{coincidencias[0]['SHA-256']}:{pagina}:{r['consultas'][0]}".encode()).hexdigest()[:24]
            registros.append({
                'Registro': clave, 'DXQ': q['DXQ'], 'DXI': q['DXI'], 'DXR': '', 'Distribuidora': q['Distribuidora'],
                'Eje': q['Eje'], 'Tipo cliente': registro['tipo'], 'Archivo': archivo, 'Hoja': 'PDF',
                'Fila': pagina, 'Enlace': 'Anotación documental', 'Clase': r['clase'], 'Modo de consolidación': 'Manual',
                'Acción': r['acción'], 'Afectación real': True, 'Brechas': registro['brechas'],
                'Alertas': [r['alerta']], 'SHA-256': coincidencias[0]['SHA-256'],
            })
            campos.extend((clave, k, '', v, 'Tabla de PDF', '', '') for k, v in registro['valores'].items())

    # Antecedente de empresa sin alcance de consulta verificado: no se declara ausencia.
    empresas_con_documentos = {normalizar(PurePosixPath(a).parts[2])
                              for d in documentos if d['grupo'] == RECEPCION for a in d['archivos']}
    empresas_con_documentos |= {'enel distribucion'} if 'enel' in empresas_con_documentos else set()
    versiones = defaultdict(set)
    for r in registros:
        if r.get('DXQ') and r['Clase'] != PENDIENTE and r['Hoja'] != 'PDF':
            versiones[r['DXQ']].add(r['SHA-256'])
    for q in maestro.values():
        if len(versiones[q['DXQ']]) > 1:
            q['Alertas'].add('Múltiples binarios de respuesta para el mismo alcance')
            q['Modo de consolidación'] = 'Manual'
        if q['Respuesta'] == AUTO and q['Alertas'] & {
            'Paño distinto o adicional en barra consultada', 'Múltiples binarios de respuesta para el mismo alcance'
        }:
            q['Respuesta'] = MANUAL
        if q['Respuesta'] == PENDIENTE and normalizar(q['Distribuidora']) in empresas_con_documentos:
            q['Pendiente documental'] = True
            q['Alertas'].add('Antecedentes de la empresa sin pronunciamiento vinculado')
        if (q['Respuesta'] != PENDIENTE and q['Número eje'] in ('1', '4')
                and q['Tipos esperados'] - q['Tipos informados']):
            q['Respuesta'] = INSUF
            q['Alertas'].add('Rama RE o LD sin pronunciamiento acreditado')
        for key in ('Alertas', 'Tipos esperados', 'Tipos informados', 'Localizadores'):
            q[key] = sorted(q[key])
    return list(maestro.values()), registros, campos, excepciones
