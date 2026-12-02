"""Contrato V5 de la candidata 02A. AV contiene exclusivamente IDs CO reales."""
from collections import Counter
from pathlib import Path

from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, S, bytes_xml, celdas, filas, relaciones

from .base_co_v4 import MAESTRO, empaquetar
from .base_comun import COLUMNAS, localización, normalizar_xml
from .revision_co_v5 import ESQUEMA, validar_av

EDITABLES = {'AO', 'AV', *COLUMNAS}


def leer_02a(path):
    with Libro(path) as libro:
        hoja, _, _, campo, _ = localización(libro)
        if campo != 'AO':
            raise ValueError('AO ya no corresponde al comentario de Comunas')
        return {r['BA']:{k:r.get(k) for k in EDITABLES} for n,r in libro.stream(hoja,cols={'BA',*EDITABLES})
                if n>4 and r.get('BA')}


def escribir(origen, salida, plan, acreditadas):
    if Path(origen).resolve() == Path(salida).resolve():
        raise ValueError('Editar una copia de desarrollo en otra ruta')
    cuenta = Counter({k:0 for k in EDITABLES})
    with Libro(origen) as l:
        hoja,*_ = localización(l,True)
        ruta=l.hojas[hoja]
        doc=l.parse(ruta)
        h=doc.find(S+'hyperlinks')
        vínculos={x.get('ref'):x for x in h} if h is not None else {}
        vistas=set()
        for n,row in filas(doc).items():
            if n<=4:
                continue
            cs=celdas(row)
            c=l.valor(cs['BA'])
            av=l.valor(cs.get('AV'))
            if c not in plan:
                validar_av(c,av,acreditadas)
                continue
            d=plan[c]
            vistos={k:l.valor(cs.get(k)) for k in EDITABLES}
            valores=d['después']
            if vistos!=d['antes'] or any(cs[k].find(S+'f') is not None for k in EDITABLES & cs.keys()):
                raise ValueError(f'Cambio concurrente o fórmulas en la gestión CO de {c}')
            validar_av(c,valores['AV'],acreditadas)
            if vistos['BE'] is not None and vistos['BE']!=d['histórico H1']:
                raise ValueError(f'BE de origen divergente en {c}')
            cambios={k:v for k,v in valores.items() if vistos[k]!=v}
            cambio_en(row,cambios)
            cuenta.update(cambios.keys())
            # Texto literal por todo el campo. El maestro proporciona navegación
            # por ficha sin depender del primer destino de una celda con varios IDs.
            if f'AV{n}' in vínculos:
                h.remove(vínculos[f'AV{n}'])
                cuenta['enlaces AV retirados']+=1
            vistas.add(c)
        if vistas!=plan.keys():
            raise ValueError('Registros esperados ausentes de la ligera')
        empaquetar(l,salida,{ruta:bytes_xml(doc)})
    return dict(cuenta)


def auditar(origen, salida, autorizadas, acreditadas):
    """Coteja partes, atributos de filas y cada celda protegida de la candidata."""
    with Libro(origen) as a, Libro(salida) as b:
        ha,tabla,_,ca,_=localización(a,True)
        hb,tab_post,_,cb,_=localización(b,True)
        if (ha,tabla,ca)!=(hb,tab_post,cb) or a.partes!=b.partes:
            raise ValueError('Cambió el contrato físico de 02A')
        ruta=a.hojas[ha]
        if any(a.z.read(p)!=b.z.read(p) for p in a.partes-{ruta}):
            raise ValueError('Se alteraron partes protegidas de la ligera')
        izq,der=a.parse(ruta),b.parse(ruta)
        anteriores,finales=filas(izq),filas(der)
        if list(anteriores)!=list(finales):
            raise ValueError('Cambió la posición de los registros')
        fórmulas=0
        for n,orig in anteriores.items():
            dest=finales[n]
            o,p=celdas(orig),celdas(dest)
            c=a.valor(o.get('BA')) if n>4 else None
            permitidas=EDITABLES if c in autorizadas else set()
            if orig.attrib!=dest.attrib or (o.keys()-permitidas)!=(p.keys()-permitidas) or any(
                normalizar_xml(o[k])!=normalizar_xml(p[k]) for k in o.keys()-permitidas
            ):
                raise ValueError(f'Celdas, estilos o fórmulas protegidas alteradas en fila {n}')
            fórmulas+=sum(x.find(S+'f') is not None for x in o.values())
            if n>4:
                validar_av(c,b.valor(p.get('AV')),acreditadas)
            if permitidas:
                d={k:b.valor(p.get(k)) for k in permitidas}
                if d!=autorizadas[c]['después']:
                    raise ValueError(f'Escritura divergente del contrato para {c}')
                validar_av(c,d['AV'],acreditadas)
                if any(p[k].find(S+'f') is not None for k in permitidas&p.keys()):
                    raise ValueError(f'Fórmula en campo de gestión de {c}')
                for k in permitidas & p.keys():
                    dest.remove(p[k])
                for k in permitidas & o.keys():
                    orig.remove(o[k])
        lado=izq.find(S+'hyperlinks')
        if lado is not None:
            por_fila={n:a.valor(celdas(r).get('BA')) for n,r in anteriores.items()}
            for x in list(lado):
                ref=x.get('ref','')
                if ref.startswith('AV') and ref[2:].isdigit() and por_fila[int(ref[2:])] in autorizadas:
                    lado.remove(x)
        h=der.find(S+'hyperlinks')
        if h is not None and any(x.get('ref','').startswith('AV') for x in h):
            raise ValueError('Enlace residual en AV. La V5 debe mostrar el ID literal.')
        if normalizar_xml(izq)!=normalizar_xml(der):
            raise ValueError('Estructura protegida de la hoja alterada')
        if relaciones(ruta) in a.partes and a.z.read(relaciones(ruta))!=b.z.read(relaciones(ruta)):
            raise ValueError('Relaciones de la hoja alteradas')
    return {'contrato':ESQUEMA,'C25':len(finales)-4,'fórmulas preservadas':fórmulas,'celdas y partes protegidas':'Cotejadas'}


def cotejar_h1(origen, candidata):
    """Compara las partes y las celdas protegidas con la ligera aprobada."""
    with Libro(origen) as a, Libro(candidata) as b:
        h, tabla, ta, campo, _ = localización(a,False)
        hb, tb, cuerpo, post, _ = localización(b,True)
        if (h,tabla,campo)!=(hb,tb,post) or a.partes!=b.partes:
            raise ValueError('La candidata no deriva de la estructura aprobada')
        hoja=a.hojas[h]
        rel=relaciones(hoja)
        protegidas=a.partes-{hoja,tabla,rel}
        if any(a.z.read(k)!=b.z.read(k) for k in protegidas):
            raise ValueError('Parte protegida de H1 alterada')
        columnas=cuerpo.find(S+'tableColumns')
        for c in list(columnas)[53:]:
            columnas.remove(c)
        columnas.set('count','53')
        for t,u in ((ta,cuerpo),(ta.find(S+'autoFilter'),cuerpo.find(S+'autoFilter'))):
            if u.get('ref')!=t.get('ref').replace(':BA',':BE'):
                raise ValueError('Las columnas de gestión no están en todo el rango y filtro')
            u.set('ref',t.get('ref'))
        if normalizar_xml(ta)!=normalizar_xml(cuerpo):
            raise ValueError('Rango o definición protegida de la tabla H1 alterados')
        apos,bpos=a.parse(hoja),b.parse(hoja)
        bpos.find(S+'dimension').set('ref',apos.find(S+'dimension').get('ref'))
        fa,fb=filas(apos),filas(bpos)
        if list(fa)!=list(fb):
            raise ValueError('Se alteró el orden de registros de H1')
        fórmulas=sum(x.find(S+'f') is not None for n,r in fa.items() if n>4 for x in celdas(r).values())
        for n in fa:
            for row in (fa[n],fb[n]):
                for k,x in celdas(row).items():
                    if k in (EDITABLES if n>4 else COLUMNAS if n==4 else ()):
                        row.remove(x)
        for d in (apos,bpos):
            l=d.find(S+'hyperlinks')
            if l is not None:
                for x in list(l):
                    if x.get('ref','').startswith('AV'):
                        l.remove(x)
                if not len(l):
                    d.remove(l)
        if normalizar_xml(apos)!=normalizar_xml(bpos):
            raise ValueError('La ligera difiere de H1 fuera de AO, AV y BB:BE')
        if rel in a.partes:
            ra,rb=a.parse(rel),b.parse(rel)
            originales={x.get('Id') for x in ra}
            añadidas=[x for x in rb if x.get('Id') not in originales]
            if any(x.get('Target')!=MAESTRO or not x.get('Type','').endswith('/hyperlink') for x in añadidas):
                raise ValueError('Relación inesperada respecto a H1')
            for x in añadidas:
                rb.remove(x)
            if normalizar_xml(ra)!=normalizar_xml(rb):
                raise ValueError('Vínculos de origen alterados')
        return {'filas C25':len(fa)-4,'fórmulas en filas C25':fórmulas,'partes protegidas idénticas':len(protegidas)}
