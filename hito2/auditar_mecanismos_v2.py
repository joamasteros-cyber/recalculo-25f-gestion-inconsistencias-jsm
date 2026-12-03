"""Cotejo OOXML independiente de los cambios permitidos en la entrega ME V2."""

from collections import Counter
from hashlib import sha256
from zipfile import ZipFile

from hito1.motor_v6 import Libro, S, celdas, filas
from .base_comun import normalizar_xml
from .base_mecanismos import CAMPOS, METADATOS, localizar, indexar, historial_celda
from .fuentes_mecanismos import LIGERA, MAESTRO


def diferencias(a,b):
    return a.keys() ^ b.keys() | {k for k in a.keys()&b.keys() if normalizar_xml(a[k])!=normalizar_xml(b[k])}


def verificar_base(origen, v1, v2, efectos, revisiones):
    cambio=[]
    acumulado=[]
    protegidas=Counter()
    with Libro(origen/LIGERA) as a,Libro(v1/LIGERA) as b,Libro(v2/LIGERA) as c:
        ruta,t,_,ext=localizar(b)
        assert ext and localizar(c)[3]
        assert c.partes==b.partes and all(b.z.read(p)==c.z.read(p) for p in b.partes-{ruta})
        base=indexar(a,a.parse(a.hojas['BD Consolidado']))
        antes=indexar(b,b.parse(ruta))
        después=indexar(c,c.parse(ruta))
        assert list(base)==list(antes)==list(después)
        for id_, x in antes.items():
            original,previo,actual=map(celdas,(base[id_],x,después[id_]))
            distintos=diferencias(previo,actual)
            assert distintos<={'AM',*METADATOS},(id_,distintos)
            if distintos:
                assert distintos==revisiones[id_]['celdas'].keys(),(id_,distintos)
            for k in distintos:
                cambio.append({'C25':id_,'campo':k,'anterior':historial_celda(k,b.valor(previo.get(k))),
                               'posterior':historial_celda(k,c.valor(actual.get(k)))})
            valores=[e for k in CAMPOS if (e:=efectos.get((id_,k)))]
            for k in CAMPOS:
                ini,fin=a.valor(original.get(k)),c.valor(actual.get(k))
                if historial_celda(k,ini)!=historial_celda(k,fin):
                    efecto=efectos[id_,k]
                    assert efecto['anterior']==historial_celda(k,ini) and efecto['posterior']==historial_celda(k,fin)
                    acumulado.append({'C25':id_,'campo':k,'anterior':efecto['anterior'],
                                     'posterior':efecto['posterior'],'traza':efecto['huella acción']})
                    protegidas[k]+=1
                else:
                    assert (id_,k) not in efectos
            protegidas['fórmulas']+=sum(e.find(S+'f') is not None for e in actual.values())
            if 'BH' in actual:
                assert c.valor(actual['BH'])==('APLICADO' if valores else 'NO APLICADO')
            if 'BI' in actual and valores:
                import json
                assert json.loads(c.valor(actual['BI']))==[v['anterior'] for v in valores]
    assert protegidas['W']==835 and protegidas['AN']==16 and protegidas['fórmulas']==122496
    return dict(protegidas),cambio,acumulado


def verificar_maestro(v1,v2, fichas):
    with Libro(v1/MAESTRO) as a,Libro(v2/MAESTRO) as b:
        ruta=a.hojas['Mecanismos']
        assert a.hojas==b.hojas and a.partes==b.partes
        assert all(a.z.read(p)==b.z.read(p) for p in a.partes-{ruta})
        h=a.parse(ruta)
        n=b.parse(ruta)
        for campo in ('hyperlinks','autoFilter','dataValidations','sheetViews','cols'):
            i,j=h.find(S+campo),n.find(S+campo)
            assert (i is None)==(j is None)
            if i is not None:
                assert normalizar_xml(i)==normalizar_xml(j),campo
        prev=filas(h)
        post=filas(n)
        assert list(prev)==list(post)
        for i,x in prev.items():
            s,t=map(celdas,(x,post[i]))
            assert diferencias(s,t)<=({'H','F','G'} if i>1 else set())
            if i>1:
                ident=b.valor(t['A'])
                assert fichas[ident]['después']=={k:b.valor(t[k]) for k in 'FGH'}
                val=b.valor(t['H'])
                assert 'Respuesta de la distribuidora:' in val and 'Acción horaria:' in val
                assert 'Ver los literales recibidos en la evidencia' not in val and len(val)<=32767
        co=sum(isinstance(x.get('A'),str) and x['A'].startswith('CO-')
               for _,x in b.stream('Comunas',cols={'A'}))
        assert co==987 and len(fichas)==1135
        return {'fichas ME':len(fichas),'fichas CO idénticas':co,'navegación y hojas protegidas':'XML idéntico'}
