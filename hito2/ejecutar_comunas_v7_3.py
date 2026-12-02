"""Regenera exclusivamente la presentación de las fichas Comunas."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from textwrap import wrap
import json

from hito1.exportacion_v6 import cambio_en, guardar_json
from hito1.motor_v6 import Libro, S, archivo_sha, bytes_xml, celdas, filas
from .base_co_v4 import MAESTRO
from .ejecutar_comunas_v7_2 import INMUTABLES, escritura, verificar_binario
from .fuentes_co_v7_3 import DATOS, ENTRADA, Fuentes, NUEVAS
from .presentacion_co_v7_3 import reconstruir, renderizar

COMPAÑEROS = (*INMUTABLES,NUEVAS)


def conservar_altura(row,texto):
    líneas = sum(max(1,len(wrap(línea,width=56))) for línea in texto.splitlines())
    altura = min(409,max(90,15*líneas+10))
    if int(float(row.get('ht','15')))!=altura:
        row.set('ht',str(altura))
        row.set('customHeight','1')


def presentar(f,actual,salida):
    registros,comparación,conflictos = {},{},{}
    with Libro(f.v72/MAESTRO) as ref, Libro(actual) as libro:
        ruta = libro.hojas['Comunas']
        doc = libro.parse(ruta)
        r0 = filas(ref.parse(ref.hojas['Comunas']))
        actuales = filas(doc)
        if len(r0)!=988 or r0.keys()!=actuales.keys():
            raise ValueError('Rango de fichas Comunas divergente')
        protegidas = 'ABCEF'
        n_cambios = 0
        for n,row in actuales.items():
            if n==1:
                continue
            a,b = celdas(r0[n]),celdas(row)
            vals = [libro.valor(b[k]) for k in protegidas]
            if vals!=[ref.valor(a[k]) for k in protegidas]:
                raise ValueError(f'Cambió la identidad o curso del corte en fila {n}')
            co,dx,alimentador,curso,estado = vals
            if co in registros:
                raise ValueError(f'ID CO duplicado: {co}')
            r = reconstruir(f,co,dx,alimentador,curso,estado)
            texto = renderizar(r)
            congelado,vigente = ref.valor(a['G']),libro.valor(b['G'])
            registros[co] = r
            comparación[co] = {'celda':f'G{n}','antes':vigente,'propuesto':texto}
            if vigente not in (congelado,texto):
                conflictos[co] = {'celda':f'G{n}','texto vigente preservado':vigente,
                                  'origen':str(actual),'propuesta':texto,
                                  'acción pendiente':'Conciliar el aporte dentro de G con ingeniería'}
                continue
            if vigente!=texto:
                cambio_en(row,{'G':texto})
                conservar_altura(row,texto)
                n_cambios += 1
        if registros.keys()!=f.vínculos.keys():
            raise ValueError('IDs del maestro y AV no coinciden')
        escritura(libro,salida,{ruta:bytes_xml(doc)} if n_cambios else {})
    return registros,comparación,conflictos,n_cambios


def ejecutar(v72,destino,evidencia,datos=DATOS,vigente=None):
    if destino.exists() or evidencia.exists() or destino.resolve()==evidencia.resolve():
        raise ValueError('Se requieren rutas nuevas para productos y evidencia')
    f = Fuentes(v72,datos)
    entrada = vigente or v72
    if vigente:
        for nombre in COMPAÑEROS:
            verificar_binario(entrada/nombre,archivo_sha(v72/nombre))
    destino.mkdir(parents=True)
    evidencia.mkdir(parents=True)
    registros,comparación,conflictos,cuenta = presentar(f,entrada/MAESTRO,destino/MAESTRO)
    for nombre in COMPAÑEROS:
        copyfile(v72/nombre,destino/nombre)
    observaciones = [o for r in registros.values() for a in r['ámbitos'] for o in a['observaciones']]
    saldo = {'fichas':len(registros),'G modificadas en esta pasada':cuenta,
             'observaciones de cobertura y atribución':len(observaciones),'aportes G por conciliar':len(conflictos),
             'DXQ emitidas':len(f.emitidas),'libros inmutables SHA-256':{n:archivo_sha(destino/n) for n in COMPAÑEROS}}
    for nombre,valor in {
        'registro-presentación-v7-3.json':registros,'G-antes-después.json':comparación,
        'fuentes-respuestas-sha256.json':f.hashes,'fuentes-diferencias.json':f.hallazgos,
        'hallazgos-presentación.json':observaciones,'aportes-en-G.json':conflictos,
        'preguntas-manuales-vigentes.json':f.pendientes,'pregunta-territorial-resuelta.json':f.resuelta,
        'consultas-retiradas-v7-1.json':f.retiros,'resumen-v7-3.json':saldo,
    }.items():
        guardar_json(evidencia/nombre,valor)
    return saldo


def main():
    p = ArgumentParser(description=__doc__)
    for k in ('destino','evidencia'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--v72',type=Path,default=ENTRADA)
    p.add_argument('--datos',type=Path,default=DATOS)
    p.add_argument('--vigente',type=Path)
    print(json.dumps(ejecutar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
