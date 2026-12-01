"""Lectura de originales/recibidos y cotejo semántico previo al enlace DXQ."""

from collections import Counter, defaultdict
from io import BytesIO
from pathlib import PurePosixPath
import posixpath
import re
import unicodedata
from xml.etree import ElementTree
from zipfile import ZipFile

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter


def normalizar(valor):
    s = unicodedata.normalize('NFKD', '' if valor is None else str(valor)).casefold()
    return ' '.join(re.findall(r'[a-z0-9]+', ''.join(c for c in s if not unicodedata.combining(c))))


def valor_identidad(valor):
    if isinstance(valor, str):
        return ' '.join(valor.split()).casefold()
    return valor


def tipo_hoja(nombre):
    return {
        'comunas sin registro previo': 'G1',
        'comunas con registro previo': 'G3',
        'consultas': 'A3',
        'formato envio cliente regulado': 'RE',
        'formato envio cliente libre dx': 'LD',
    }.get(normalizar(nombre))


def registros(hoja):
    return [
        (n, tuple(fila)) for n, fila in enumerate(hoja.values, 1)
        if any(c is not None and c != '' for c in fila)
    ]


def cabecera(filas, tipo):
    # La hoja de instrucciones puede incluir prosa extensa cerca del encabezado.
    anclas = {
        'G1': {'id pano', 'nombre alimentador', 'listado comunas'},
        'A3': {'documento', 'id pano', 'tipo cliente'},
        'G3': {'id barra', 'id pano', 'tipo de cliente'},
        'RE': {'id barra', 'id pano', 'tipo de cliente'},
        'LD': {'id barra', 'id pano', 'tipo de cliente'},
    }[tipo]
    for n, fila in filas[:20]:
        claves = tuple(normalizar(v) for v in fila)
        if anclas <= set(claves):
            return n, claves, fila
    return None


def leer(fuente):
    hojas = {}
    libro = load_workbook(BytesIO(fuente.datos), read_only=True)
    try:
        for hoja in libro:
            filas = registros(hoja)
            tipo = tipo_hoja(hoja.title)
            hojas[hoja.title] = {
                'tipo': tipo, 'estado': hoja.sheet_state,
                'filas': filas, 'encabezado': cabecera(filas, tipo) if tipo else None,
            }
    finally:
        libro.close()
    # Leer las validaciones de Excel clásico y las extensiones x14 sin reserializar.
    with ZipFile(BytesIO(fuente.datos)) as xlsx:
        wxml = ElementTree.fromstring(xlsx.read('xl/workbook.xml'))
        rxml = ElementTree.fromstring(xlsx.read('xl/_rels/workbook.xml.rels'))
        relaciones = {r.get('Id'): r.get('Target') for r in rxml}
        hojas_partes = {}
        for e in wxml.iter():
            if e.tag.rsplit('}', 1)[-1] != 'sheet':
                continue
            rel_id = next((v for k, v in e.attrib.items() if k.endswith('}id')), None)
            if rel_id in relaciones:
                ruta = relaciones[rel_id]
                parte = ruta.lstrip('/') if ruta.startswith('/') else posixpath.normpath(posixpath.join('xl', ruta))
                hojas_partes[parte] = e.get('name')
        catalogos = []
        for parte in xlsx.namelist():
            if not re.fullmatch(r'xl/worksheets/sheet\d+\.xml', parte):
                continue
            xml = ElementTree.fromstring(xlsx.read(parte))
            nombre = hojas_partes.get(parte)
            if nombre and hojas[nombre]['tipo']:
                crudos = {}
                for celda in xml.iter():
                    if celda.tag.rsplit('}', 1)[-1] != 'c' or celda.get('t', 'n') != 'n':
                        continue
                    if not celda.get('r'):
                        continue
                    literal = next((h.text for h in celda if h.tag.endswith('}v')), None)
                    if literal is not None:
                        crudos[celda.get('r')] = literal
                hojas[nombre]['numéricos OOXML'] = crudos
            for elemento in xml.iter():
                if elemento.tag.rsplit('}', 1)[-1] == 'dataValidation':
                    catalogos.append({
                        'parte': parte, 'hoja': nombre, 'atributos': elemento.attrib,
                        'expresiones': [(e.tag.rsplit('}', 1)[-1], e.text)
                                        for e in elemento.iter() if e.text and e.text.strip()],
                    })
    return hojas, catalogos


def alcance(nombre):
    s = normalizar(nombre)
    for patron, tipo in (
        ('clientes libres no informados', 'A5'), ('se no informadas', 'A4'),
        ('mecanismos de recuperacion', 'A3'), ('alimentadores', 'A1'), ('comunas', 'A2'),
    ):
        if re.search(r'\b' + patron + r'\b', s):
            return tipo
    return None


def empresa(fuente, original=False):
    partes = PurePosixPath(fuente.localizador).parts
    nombre = partes[1].split(' - DE', 1)[0] if original else partes[2] if len(partes) > 3 else ''
    clave = normalizar(nombre)
    return 'enel distribucion' if clave == 'enel' else clave


def datos_de_hoja(hoja):
    return [(n, r) for n, r in hoja['filas'] if n > hoja['encabezado'][0]]


def valor(fila, posicion):
    return fila[posicion] if posicion < len(fila) else None


def cotejar(enviada, recibida, anexo):
    """Compara originales y retornos por encabezado e identidad, sin asumir posición."""
    original = enviada['encabezado']
    actual = recibida['encabezado']
    if not original or not actual:
        return {'alertas': ['Encabezado no reconocido'], 'filas': []}
    indices = {k: i for i, k in enumerate(actual[1]) if k and actual[1].count(k) == 1}
    mapping = {i: indices[k] for i, k in enumerate(original[1])
               if k in indices and original[1].count(k) == 1}
    tipo = enviada['tipo']
    claves = {
        'G1': (1, 2, 3, 5, 7, 9), 'G3': (0, 2, 4, 15, 28),
        'A3': tuple(range(1, 21)), 'RE': (0, 2), 'LD': (0, 2),
    }[tipo]
    if anexo == 'A4':
        claves = (0,)
    if anexo == 'A5':
        claves = (24, 25, 26)
    alertas = []
    faltan = sorted(set(original[1]) - set(actual[1]) - {''})
    nuevas = sorted(set(actual[1]) - set(original[1]) - {''})
    repetidas = sorted(k for k, cantidad in Counter(actual[1]).items() if k and cantidad > 1)
    if faltan:
        alertas.append('Encabezados ausentes')
    if nuevas:
        alertas.append('Encabezados agregados')
    if repetidas:
        alertas.append('Encabezados repetidos')
    if any(i != j for i, j in mapping.items()):
        alertas.append('Desplazamiento de columnas reconocido')
    indice_origen = defaultdict(list)
    anclas = (1, 2, 4, 8, 9, 11, 15, 16, 17) if tipo == 'A3' else claves
    for n, fila in datos_de_hoja(enviada):
        identidad = tuple(valor_identidad(valor(fila, i)) for i in claves)
        if all(valor(fila, i) not in (None, '') for i in anclas):
            indice_origen[identidad].append((n, fila))
    filas = []
    vistos = set()
    for n, fila in datos_de_hoja(recibida):
        identidad = tuple(valor_identidad(valor(fila, mapping[i])) for i in claves if i in mapping)
        candidatos = indice_origen.get(identidad, []) if len(identidad) == len(claves) else []
        detalle = {'fila': n, 'candidatos': [m for m, _ in candidatos], 'cambios': []}
        if len(candidatos) == 1:
            estado = 'Identidad original única'
            nro_origen, origen = candidatos[0]
            vistos.add(nro_origen)
            for i, j in mapping.items():
                previo, nuevo = valor(origen, i), valor(fila, j)
                if previo != nuevo:
                    detalle['cambios'].append({
                        'columna_original': get_column_letter(i+1),
                        'columna_recibida': get_column_letter(j+1),
                        'campo': original[2][i], 'original': previo, 'recibido': nuevo,
                    })
        else:
            estado = 'Identidad original no única' if candidatos else 'Identidad sin enlace'
            vistos.update(m for m, _ in candidatos)
        detalle['estado'] = estado
        filas.append(detalle)
    return {
        'alertas': alertas, 'encabezados_ausentes': faltan, 'encabezados_agregados': nuevas,
        'filas': filas,
        'renglones_sin_candidato_de_retorno': [
            n for n, _ in datos_de_hoja(enviada) if n not in vistos
        ],
    }
