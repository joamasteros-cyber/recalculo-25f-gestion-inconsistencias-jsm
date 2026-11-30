"""Génesis irrepetible del registro operativo V4 a partir de la emisión auditada."""

from collections import defaultdict
from csv import DictWriter
import json
from pathlib import PurePosixPath
import re

from openpyxl import load_workbook

from .formularios import normalizar
from .identificadores import FORMATO, REGISTRO_V4, cargar_ids


def natural(dato):
    return tuple((0, int(x)) if x.isdigit() else (1, x)
                 for x in re.findall(r'\d+|[^\d]+', normalizar(dato)))


def nombre_se(barra):
    return re.split(r'\s\d+(?:[.,]\d+)?\s*k\s*v\b',
                    re.sub(r'^.*?S/E\s*', '', str(barra or ''), count=1, flags=re.I),
                    maxsplit=1, flags=re.I)[0]


def construir_orden(unidades, consultas, renglones, libros, base, padres):
    emitidos = {(PurePosixPath(a).parts[1].rsplit(' - ', 1)[-1], PurePosixPath(a).name): l['hojas']
               for l in libros if l['grupo'].startswith('02_') for a in l['archivos']}
    indice = {}
    por_dxq = {}
    for r in sorted(renglones.values(), key=lambda x: (x['oficio'],x['archivo'],x['hoja'],int(x['fila']))):
        k = r['oficio'], r['archivo'], r['hoja']
        hoja = emitidos[k[:2]][k[2]]
        if k not in indice:
            indice[k] = dict(hoja['filas'])
        por_dxq.setdefault(r['id_consulta'], (hoja['tipo'], indice[k][int(r['fila'])]))
    qs_por_caso = defaultdict(list)
    for dxq, hs in padres.items():
        for h in hs:
            qs_por_caso[h].append(dxq)
    libro = load_workbook(base, read_only=True, data_only=True)
    try:
        filas_c25 = {n: r for n,r in enumerate(libro['Consolidado'].values, 1)
                     if len(r) >= 7 and r[5] == 2451 and r[6] == 'EAF 089-2025'}
    finally:
        libro.close()
    nombres_se = defaultdict(set)
    for r in filas_c25.values():
        if r[12] and r[13]:
            nombres_se[str(r[12])].add(str(r[13]))

    def clave(h):
        u = unidades[h]
        eje = u['eje']
        k = json.loads(u['clave_natural_al_corte'])
        qs = sorted(qs_por_caso[h])
        tipo, f = por_dxq[qs[0]] if qs else ('', ())
        if eje in ('1', '4'):
            instalación = (nombre_se(f[1]), f[1], k[1])
        elif eje == '2':
            nombres = nombres_se[k[1]]
            se = f[4] if tipo == 'G1' else (min(nombres, key=natural) if nombres else nombre_se(f[1]) if f else k[1])
            barra = f[6] if tipo == 'G1' else f[1] if f else k[2]
            instalación = (se, barra, k[-1], k[2], k[3])
        elif eje == '3':
            n = int(k[1][4:])
            r = filas_c25[n]
            instalación = (r[13], r[19], r[17], r[36], r[18], r[15])
        else:
            instalación = (f[19] if len(f)>19 else k[2], k[1])
        return (eje, not bool(qs), natural(u['empresa']), *(natural(v) for v in instalación), h)

    return sorted(unidades, key=clave)


def escribir_equivalencias(unidades, consultas, renglones, libros, base, puente, destino=REGISTRO_V4):
    v3, padres, _ = cargar_ids(unidades, consultas, puente)
    orden = construir_orden(unidades, consultas, renglones, libros, base, padres)
    ids = {}
    cuenta = defaultdict(int)
    for h in orden:
        eje = unidades[h]['eje']
        p, ancho = FORMATO[eje]
        cuenta[eje] += 1
        ids[h] = f'{p}-{cuenta[eje]:0{ancho}d}'
    for q in sorted(consultas, key=lambda x: (tuple(sorted(ids[p] for p in padres[x])),
                      tuple(natural(v) for v in json.loads(consultas[x]['clave_consulta_al_corte'])), x)):
        ps = padres[q]
        padre = ids[next(iter(ps))] if len(ps) == 1 else 'ME-Q'
        cuenta[padre] += 1
        ids[q] = (f'{padre}-{cuenta[padre]:02d}' if len(ps) == 1 else f'{padre}{cuenta[padre]:04d}')
    with destino.open('x', encoding='utf-8', newline='') as f:
        escritor = DictWriter(f, ('histórico','V3','operativo','tipo','padres históricos'), lineterminator='\n')
        escritor.writeheader()
        for h, id_ in ids.items():
            escritor.writerow({'histórico':h,'V3':v3[h],'operativo':id_,'tipo':h[:3],
                               'padres históricos':' | '.join(sorted(padres[h])) if h in consultas else ''})
