"""Inventario de cálculo y correspondencia con fuentes ME autenticadas."""

from collections import defaultdict
from dataclasses import asdict
import json
import re
from zipfile import ZipFile

from hito1.diagnostico import normalizar
from hito1.motor_v6 import Libro, archivo_sha
from .mecanismos import Respuesta, segundo

LIGERA = '02A BD Consolidado de trabajo.xlsx'
MAESTRO = '03 Libro maestro de gestión.xlsx'
IDENTIFICADA = '02 Base de cálculo identificada.xlsx'
PAQUETE_H1 = '06 Paquete técnico Hito 1 V8.2.1.zip'
CLAVES = 'A B C D E G H I J U V W X Z AG AM AN AO AV AX BA BB BC BD BE'.split()
COLUMNAS_FUENTE = (
    'fecha y hora normalizacion de consumo corregida', 'mecanismo de recuperacion',
    'origen de la generacion local', 'comentarios adicionales mecanismo de recuperacion',
    'comentarios adicionales origen generacion local', 'fecha y hora disponibilidad barra',
)


def entradas(entrega):
    with ZipFile(entrega/PAQUETE_H1) as z:
        canon = json.loads(z.read('canonico/diagnostico-vigente.json'))
    if canon['versión'] != 'H1-25F-V8.2.1':
        raise ValueError('Canon ajeno al corte H1 V8.2.1')
    with Libro(entrega/LIGERA) as l:
        filas = [(r['BA'], r) for n,r in l.stream('BD Consolidado',cols=set(CLAVES)) if n > 4 and r.get('BA')]
    if len(filas) != 7656 or len(dict(filas)) != len(filas) or set(dict(filas)) != set(canon['mapa C25']):
        raise ValueError('Universo C25 incompatible')
    with Libro(entrega/IDENTIFICADA) as h:
        h1 = dict(h.stream('Consolidado',cols=set('A F G O P Q R S U W X AI AJ AK M BC'.split())))
    if h1[4]['A'] != 'CLAVE' or h1[4]['BC'] != 'COMUNAS':
        raise ValueError('No se encontraron la CLAVE y la comuna originales')
    directos = dict(zip('A B C D E G H I J Z'.split(),'F G O P R S U W X BC'.split()))
    for c25, r in filas:
        f = h1[canon['mapa C25'][c25]]
        if any(r.get(x) != f.get(y) for x,y in directos.items()) or any(
                segundo(r.get(x)) != segundo(f.get(y)) for x,y in (('U','AI'),('V','AJ'),('W','AK'))):
            raise ValueError(f'Identidad o instantes 02/H2.1 divergentes para {c25}')
        if not isinstance(f['A'],str) or not f['A']:
            raise ValueError(f'CLAVE no acreditada para {c25}')
        r['CLAVE'] = f['A']
        r['subestación discrepante'] = r.get('AG') != f.get('M')
    return canon, dict(filas)


def respuestas(canon, datos):
    fuentes = defaultdict(list)
    for x in canon['respuesta literal y excepciones']:
        if x.get('Eje') == 'Mecanismos' and x.get('SHA-256') and x.get('Fila'):
            fuentes[x['Archivo'], x['Hoja'], x['SHA-256']].append(x)
    por_dxq = defaultdict(list)
    info = []
    for (ruta, hoja, esperada), referencias in sorted(fuentes.items()):
        archivo = datos/ruta
        estado = {'archivo':ruta,'hoja':hoja,'sha256':esperada,'filas':len(referencias)}
        if not archivo.is_file() or archivo_sha(archivo) != esperada:
            info.append({**estado,'verificación':'Pendiente por acceso o huella divergente'})
            continue
        with Libro(archivo) as book:
            rangos = dict(book.stream(hoja,fin=max(x['Fila'] for x in referencias)))
        pos = {normalizar(v): k for k,v in rangos[5].items() if isinstance(v,str)}
        if not set(COLUMNAS_FUENTE) <= pos.keys():
            info.append({**estado,'verificación':'Encabezados de respuesta pendientes de reconocimiento'})
            continue
        info.append({**estado,'verificación':'Binario cotejado y literales extraídos de la fila original',
                     'columnas':{k:pos[k] for k in COLUMNAS_FUENTE}})
        for ref in referencias:
            fila = rangos[ref['Fila']]
            anterior = next((a[1] for a in ref['Datos alineados'] if normalizar(a[0]) == COLUMNAS_FUENTE[-1]),None)
            recibida = fila.get(pos[COLUMNAS_FUENTE[-1]])
            discrepancia = recibida if segundo(anterior) != segundo(recibida) else None
            valores = tuple(fila.get(pos[k]) for k in COLUMNAS_FUENTE[:5])
            localizador = f'{ruta} · {hoja}!{pos[COLUMNAS_FUENTE[0]]}{ref["Fila"]}:{pos[COLUMNAS_FUENTE[4]]}{ref["Fila"]}'
            obj = Respuesta(localizador, valores, discrepancia, (anterior,recibida))
            d = {'respuesta':obj,'sha256':esperada,'DXR':ref.get('DXR'),'tipo':ref.get('Tipo cliente'),
                 'fila':ref['Fila'],'hoja':hoja,'archivo':ruta,'DXQ individual':ref.get('DXQ')}
            dxqs = [ref['DXQ']] if ref.get('DXQ') else re.findall(r'DXQ-[a-f0-9-]{36}',ref.get('Candidatos DXQ',''))
            for q in dxqs:
                por_dxq[q].append(d)
    return por_dxq, info


def evidencia(entrada):
    original=entrada['respuesta']
    tipos=tuple(type(v).__name__ for v in original.valores)
    return {**entrada,'respuesta':{**asdict(original),'tipos V–Z':tipos,
             'tipo disponibilidad':type(original.disponibilidad).__name__}}
