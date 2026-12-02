"""Escritura y validación del contrato acumulativo H2.1 V4."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree as X

from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, REL, S, archivo_sha, bytes_xml, celdas, filas, relaciones
from .base_comun import CAMPO, COLUMNAS, TABLA, normalizar_xml
from .libros_co import relación

ESQUEMA='H2.1-25F-CO-AV-V4'
MAESTRO='03 Libro maestro de gestión.xlsx'
REL_TYPE='http://schemas.openxmlformats.org/package/2006/relationships'


def empaquetar(l,out,partes):
    with ZipFile(out,'w',ZIP_DEFLATED,compresslevel=6) as z:
        for name in l.z.namelist():
            z.writestr(name,partes[name] if name in partes else l.z.read(name))
        for name,raw in partes.items():
            if name not in l.partes:
                z.writestr(name,raw)


def contrato(ref,actual,proyección):
    return {'esquema':ESQUEMA,'base H1 sha256':archivo_sha(ref),'base desarrollo sha256':archivo_sha(actual),
            'proyección sha256':archivo_sha(proyección),'campos editables':['AO','AV',*COLUMNAS],
            'tipos AV':['Ficha CO','G2 histórico','Gestión CO'],'exportación oficial':False}


def ubicación(origen,destino):
    if origen=='Ficha CO':
        return f"'Comunas'!A{destino}"
    return f"'Casuísticas CO'!A{destino}"


def hoja_co(libro):
    hoja,_,tabla=libro.tabla(TABLA)
    names=[c.get('name') for c in tabla.find(S+'tableColumns')]
    if len(names)<57 or names[40]!=CAMPO or names[47]!='ID Comunas' or names[52]!='ID registro' or (
        names[53:57]!=list(COLUMNAS.values())
    ):
        raise ValueError('El diccionario V4 no reconoce AO, AV, BA y los cuatro metadatos CO')
    return hoja


def preparar(l,p,plan,ub,segunda=False):
    hoja=hoja_co(l)
    co='AO'
    ruta=l.hojas[hoja]
    rr=relaciones(ruta)
    doc=l.parse(ruta)
    rel=l.parse(rr) if rr in l.partes else X.Element('{'+REL_TYPE+'}Relationships')
    vínculos=doc.find(S+'hyperlinks')
    if vínculos is None:
        vínculos=X.Element(S+'hyperlinks')
        doc.insert(doc.index(doc.find(S+'pageMargins')),vínculos)
    links={x.get('ref'):x for x in vínculos}
    existentes=[x.get('Id') for x in rel if x.get('Target')==MAESTRO]
    vínculo=existentes[0] if existentes else relación(rel,'hyperlink',MAESTRO,True)
    vistas=set()
    for n,row in filas(doc).items():
        cs=celdas(row)
        c=l.valor(cs.get('BA'))
        if n<=4 or c not in plan:
            continue
        d=plan[c]
        vistos=l.valor(cs.get(co)),l.valor(cs.get('AV'))
        esperados=(d['después'],d['AV nuevo']) if segunda else (d['antes'],d['AV anterior'])
        if vistos!=esperados or any(cs[k].find(S+'f') is not None for k in {co,'AV',*COLUMNAS}&cs.keys()):
            raise ValueError(f'Conflicto o fórmulas en {c}: {vistos!r}')
        valores={co:d['después'],'AV':d['AV nuevo'],**dict(zip(COLUMNAS,d['BB:BE']))}
        if not segunda:
            anteriores=l.valor(cs.get('BE'))
            if anteriores is not None and anteriores!=d['histórico H1']:
                raise ValueError(f'Valor anterior CO divergente en {c}')
        campos={k:v for k,v in valores.items() if l.valor(cs.get(k))!=v}
        cambio_en(row,campos)
        target=ubicación(d['tipo AV'],ub[d['destino AV']])
        loc={'ref':f'AV{n}',REL+'id':vínculo,'location':target}
        previo=links.get(loc['ref'])
        if previo is None:
            X.SubElement(vínculos,S+'hyperlink',loc)
        elif previo.attrib!=loc:
            if segunda:
                raise ValueError(f'Vínculo AV alterado para {c}')
            previo.attrib.clear()
            previo.attrib.update(loc)
        vistas.add(c)
        yield c,campos,loc
    if vistas!=plan.keys():
        raise ValueError('Registros ausentes en la proyección')
    p.update({ruta:bytes_xml(doc),rr:bytes_xml(rel)})


def aplicar(vigente,destino,plan,ub,segunda=False):
    if Path(vigente).resolve()==Path(destino).resolve():
        raise ValueError('La escritura requiere una copia')
    with Libro(vigente) as l:
        partes={}
        datos=list(preparar(l,partes,plan,ub,segunda))
        empaquetar(l,destino,partes)
    return {'AO':sum('AO' in x for _,x,_ in datos),
            'AV':sum('AV' in x for _,x,_ in datos),
            'metadatos':sum(len(set(x)&COLUMNAS.keys()) for _,x,_ in datos),'referencias':len(datos)}


def auditar(ref,candidata,plan,ub,segunda=False):
    # El cotejo proyecta la edición autorizada y además compara todo registro protegido.
    with Libro(ref) as a, Libro(candidata) as b:
        h=hoja_co(a)
        hoja=a.hojas[h]
        vínculos=relaciones(hoja)
        esperado={}
        datos=list(preparar(a,esperado,plan,ub,segunda))
        aparte=a.partes-{hoja,vínculos}
        assert b.partes-{hoja,vínculos}==aparte
        assert all(a.z.read(p)==b.z.read(p) for p in aparte)
        assert all(raw==b.z.read(p) for p,raw in esperado.items())
        x,y=a.parse(hoja),b.parse(hoja)
        post=filas(y)
        n_form=0
        for n,row in filas(x).items():
            rr=celdas(row)
            ss=celdas(post[n])
            if n<=4:
                assert normalizar_xml(row)==normalizar_xml(post[n])
                continue
            c=a.valor(rr['BA'])
            permitidos=({'AO','AV',*COLUMNAS} if c in plan else set())
            assert all(q in ss and normalizar_xml(rr[q])==normalizar_xml(ss[q]) for q in rr.keys()-permitidos)
            assert not (ss.keys()-rr.keys()-permitidos)
            n_form+=sum(z.find(S+'f') is not None for z in rr.values())
        return {'esquema':ESQUEMA,'celdas AO':sum('AO' in vals for _,vals,_ in datos),
                'celdas AV':sum('AV' in vals for _,vals,_ in datos),'vínculos verificados':len(datos),
                'C25':len(post)-4,'fórmulas':n_form,'protegidas':'Cotejo de cada celda y parte OOXML'}
