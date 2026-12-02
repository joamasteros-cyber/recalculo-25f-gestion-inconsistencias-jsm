"""Proyección conservadora desde las partes OOXML exactas de H1."""
from pathlib import Path

from lxml import etree as X

from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, S, bytes_xml, celdas, filas, relaciones

from .base_co_v4 import empaquetar
from .base_co_v5 import EDITABLES, cotejar_h1
from .base_comun import COLUMNAS, localización


def escribir_02a(origen, salida, plan):
    if Path(origen).resolve()==Path(salida).resolve():
        raise ValueError('02A de origen requiere una copia aislada')
    with Libro(origen) as libro:
        hoja,ruta_t,tabla,campo,_=localización(libro,False)
        ruta=libro.hojas[hoja]
        doc=libro.parse(ruta)
        idx=filas(doc)
        campos=('AO','AV',*COLUMNAS)
        if campo!='AO' or len(idx)-4!=len(plan) or set(campos)!=EDITABLES:
            raise ValueError('Diccionario H1 incompatible con el plan V6')
        cambio_en(idx[4],COLUMNAS)
        for n,row in idx.items():
            if n<=4:
                continue
            cs=celdas(row)
            c=libro.valor(cs['BA'])
            d=plan[c]
            if any(k in cs and cs[k].find(S+'f') is not None for k in campos):
                raise ValueError(f'Campo editable contiene fórmula {c}')
            cambio_en(row,{k:d[k] for k in campos if libro.valor(cs.get(k))!=d[k]})
        links=doc.find(S+'hyperlinks')
        if links is not None:
            for link in list(links):
                if link.get('ref','').startswith('AV'):
                    links.remove(link)
            if not len(links):
                doc.remove(links)
        columnas=tabla.find(S+'tableColumns')
        identificadores=[int(x.get('id')) for x in columnas]
        if len(set(identificadores))!=53:
            raise ValueError('Identificadores de columnas H1 repetidos')
        for i,nombre in enumerate(COLUMNAS.values(),max(identificadores)+1):
            X.SubElement(columnas,S+'tableColumn',id=str(i),name=nombre)
        columnas.set('count',str(len(columnas)))
        for range_ in (tabla,tabla.find(S+'autoFilter'),doc.find(S+'dimension')):
            range_.set('ref',range_.get('ref').replace(':BA',':BE'))
        empaquetar(libro,salida,{ruta:bytes_xml(doc),ruta_t:bytes_xml(tabla)})
    control=cotejar_h1(origen,salida)
    with Libro(origen) as h1, Libro(salida) as v6:
        rel=relaciones(v6.hojas['BD Consolidado'])
        if rel in h1.partes and h1.z.read(rel)!=v6.z.read(rel):
            raise ValueError('La proyección V6 debe conservar relaciones exactas de H1')
    return control
