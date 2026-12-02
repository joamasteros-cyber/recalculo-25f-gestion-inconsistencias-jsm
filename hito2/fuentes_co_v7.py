"""Lee anexos y contrasta las identificaciones disputadas en sus fuentes."""
import re
from openpyxl import load_workbook

from hito1.motor_v6 import Libro, LIGERA
from .ejecutar_comunas import IDENTIFICADA


def anexos(path):
    texto=path.read_text()
    a,b=texto.split('## Anexo A — ',1)[1].split('## Anexo B — ',1)
    históricos={f'C25-{n}' for line in a.splitlines() if line.startswith('|') and ' / ' in line
                for n in re.findall(r'\b\d{4}\b',line.split('|')[-2])}
    casos=[]
    for line in b.splitlines():
        if not line.startswith('| CO-'):
            continue
        co,a,c,g,n=[t.strip() for t in line.strip('|').split('|')]
        casos.append({'CO':co,'Alimentador':a,'Comuna':c,'GC':g if g.startswith('GC-') else None,
                      'fila V6':int(n) if n.isnumeric() else None})
    assert len(históricos)==68 and len(casos)==15
    return históricos,casos


def subestaciones(h1,canon,diagnóstico,trabajo):
    o={}
    with Libro(h1/IDENTIFICADA) as l:
        r02=dict(l.stream('Consolidado',cols={'M','N','P','Q','R','S','T','U','W','BO'}))
    f=h1/LIGERA
    w=load_workbook(f,read_only=True,data_only=True)
    try:
        puntos=[(i,r) for i,r in enumerate(w['Puntos'].values,1) if i>1 and len(r)>=11]
    finally:
        w.close()
    for co,ns in (('CO-378',range(4801,4806)),('CO-036',(5855,))):
        q=next(q for q in diagnóstico.values() if q['ID común']==co)
        for n in ns:
            c=f'C25-{n:04d}'
            r=trabajo.filas[c]
            if int(r['AG'])==int(q['identidad']['Subestación']):
                raise ValueError(f'Subestación conciliada requiere revisar la decisión de {co}')
            ps=[{'fila':i,'ID barra':p[3],'ID Dx':p[4],'S/E medidor':list(p[7:9]),'S/E barra':list(p[9:11])}
                for i,p in puntos if p[3]==int(r['G']) and p[4]==int(r['H'])]
            n02=canon['mapa C25'][c]
            o[c]={'ID CO':co,'consulta':q['ID consulta'],'identidad emitida':q['identidad'],
                  'S/E derivada 02A':str(r['AG']),'nombre derivado':r.get('AH'),'barra':str(r['G']),'paño':str(r['D']),
                  'comuna Z':r['Z'],'02 fila':n02,'02 identificado':r02[n02],
                  'Puntos H1':ps,'respuesta':q['fuentes'],
                  'decisión':'Mantener Manual. Puntos corrobora la S/E de barra derivada y la respuesta corresponde a la ficha emitida. No acredita equivalencia de los ID de subestación para estos C25.'}
    return o
