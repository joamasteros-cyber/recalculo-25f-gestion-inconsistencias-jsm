"""Reúne hojas OOXML originales sin reserializarlas con bibliotecas de celdas."""

from collections import defaultdict
from copy import deepcopy
from io import BytesIO
from pathlib import PurePosixPath
import posixpath as pp
import re
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree as X
from openpyxl.utils.cell import column_index_from_string, get_column_letter
import xlsxwriter

from .base import SS, REL
from .diagnostico import indice_encabezados
from .inventario import inventariar, agrupar_por_hash


def nombre(nodo):
    return X.QName(nodo).localname if isinstance(nodo.tag, str) else ''


def destino_rel(parte, objetivo):
    return objetivo.lstrip('/') if objetivo.startswith('/') else pp.normpath(pp.join(pp.dirname(parte), objetivo))


def ruta_rels(parte):
    return pp.join(pp.dirname(parte), '_rels', pp.basename(parte) + '.rels')


def raiz(z, ruta):
    return X.fromstring(z.read(ruta))


class Libro:
    def __init__(self, fuente):
        self.fuente = fuente
        self.zip = ZipFile(BytesIO(fuente.datos))
        raiz_w = raiz(self.zip, 'xl/workbook.xml')
        rels = {r.get('Id'): r.get('Target') for r in raiz(self.zip, 'xl/_rels/workbook.xml.rels')}
        self.hojas = {s.get('name'): (destino_rel('xl/workbook.xml', rels[s.get(REL+'id')]), s.get('state'))
                      for s in raiz_w.find(SS+'sheets')}
        self.cadenas = (raiz(self.zip, 'xl/sharedStrings.xml')
                        if 'xl/sharedStrings.xml' in self.zip.namelist() else [])
        self.estilos = raiz(self.zip, 'xl/styles.xml')
        self.tema = raiz(self.zip, 'xl/theme/theme1.xml')
        self.tipos = {n.get('PartName').lstrip('/'): n.get('ContentType')
                      for n in raiz(self.zip, '[Content_Types].xml') if n.get('PartName')}
        self.extensiones = {n.get('Extension'): n.get('ContentType')
                            for n in raiz(self.zip, '[Content_Types].xml') if n.get('Extension')}
        self.tablas = {}
        for hoja, (parte, _) in self.hojas.items():
            if ruta_rels(parte) in self.zip.namelist():
                for r in raiz(self.zip, ruta_rels(parte)):
                    if r.get('Type', '').endswith('/table'):
                        path = destino_rel(parte, r.get('Target'))
                        self.tablas[hoja] = (path, raiz(self.zip,path).get('name'))


COLORES = ('lt1','dk1','lt2','dk2','accent1','accent2','accent3','accent4','accent5','accent6','hlink','folHlink')


def paleta(tema):
    colores = tema.find('.//{*}clrScheme')
    return [colores.find('{*}'+n)[0].get('lastClr') or colores.find('{*}'+n)[0].get('val') for n in COLORES]


class Estilos:
    orden = ('numFmts','fonts','fills','borders','cellStyleXfs','cellXfs','cellStyles','dxfs','tableStyles')
    def __init__(self, xml, tema):
        self.xml = xml
        self.paleta = paleta(tema)
        self.llaves = defaultdict(dict)
        self.mapeos = {}

    def agregar(self, libro):
        if libro in self.mapeos:
            return self.mapeos[libro]
        original = paleta(libro.tema)
        m = defaultdict(dict)
        mapa_atr = {'fontId':'fonts','fillId':'fills','borderId':'borders','numFmtId':'numFmts','xfId':'cellStyleXfs'}
        for grupo in self.orden:
            src = libro.estilos.find(SS+grupo)
            if src is None or not len(src) or grupo=='tableStyles':
                continue
            dst = self.xml.find(SS+grupo)
            if dst is None:
                dst = X.Element(SS+grupo)
                i = next((j for j,c in enumerate(self.xml) if nombre(c) in self.orden
                          and self.orden.index(nombre(c)) > self.orden.index(grupo)), len(self.xml))
                self.xml.insert(i,dst)
            for pos, detalle in enumerate(src):
                node = deepcopy(detalle)
                for e in node.iter():
                    if e.get('theme') and e.get('theme').isdigit():
                        idx=int(e.get('theme'))
                        if idx < len(original) and original[idx] != self.paleta[idx]:
                            color=original[idx]
                            if color in self.paleta:
                                e.set('theme',str(self.paleta.index(color)))
                            else:
                                e.attrib.pop('theme')
                                e.set('rgb','FF'+color)
                    if grupo in ('cellStyleXfs','cellXfs','cellStyles'):
                        for a, otro in mapa_atr.items():
                            if a in e.attrib and int(e.get(a)) in m[otro]:
                                e.set(a,str(m[otro][int(e.get(a))]))
                if grupo=='cellStyles':
                    anterior=detalle.get('name')
                    if anterior=='Normal':
                        m['nombres'][anterior]='Normal'
                        continue
                    nuevo=f'{anterior} ({len(self.mapeos)+1})'
                    node.set('name',nuevo)
                    node.attrib.pop('builtinId',None)
                    m['nombres'][anterior]=nuevo
                if grupo=='numFmts':
                    origen=int(detalle.get('numFmtId'))
                    ya=next((int(x.get('numFmtId')) for x in dst if x.get('formatCode')==node.get('formatCode')),None)
                    if ya is None:
                        ya=max([163]+[int(x.get('numFmtId')) for x in dst])+1
                        node.set('numFmtId',str(ya))
                        dst.append(node)
                    m[grupo][origen]=ya
                    continue
                key=(node.tag,tuple(sorted(node.attrib.items())),
                     tuple((c.tag,tuple(sorted(c.attrib.items())),c.text) for c in node.iterdescendants()))
                valor=self.llaves[grupo].get(key)
                if valor is None:
                    valor=len(dst)
                    dst.append(node)
                    self.llaves[grupo][key]=valor
                m[grupo][pos]=valor
            dst.set('count',str(len(dst)))
        self.mapeos[libro]=m
        return m

    def aplicar(self, nodo, libro):
        m=self.agregar(libro)
        for e in list(nodo.iter()):
            if not isinstance(e.tag,str):
                continue
            n=nombre(e)
            for key,seccion in (('s','cellXfs'),('style','cellXfs'),('dxfId','dxfs'),('fontId','fonts')):
                if key in e.attrib and e.get(key).isdigit() and n in ('c','row','col','cfRule','phoneticPr'):
                    v=int(e.get(key))
                    if v in m[seccion]:
                        e.set(key,str(m[seccion][v]))
            if n=='c' and 's' not in e.attrib and (len(e) or e.get('t')):
                e.set('s',str(m['cellXfs'].get(0,0)))
            if n=='c' and e.get('t')=='s':
                v=e.find(SS+'v')
                if v is not None:
                    si=libro.cadenas[int(v.text)]
                    e.remove(v)
                    e.set('t','inlineStr')
                    x=X.SubElement(e,SS+'is')
                    for c in si:
                        x.append(deepcopy(c))
        return nodo


TITULOS={('1','RE'):'Alimentadores RE',('1','LD'):'Alimentadores LD',
         ('2','G1'):'Comunas sin registro previo',('2','G3'):'Comunas con registro previo',
         ('3','A3'):'Mecanismos de recuperación',('4','RE'):'SE no informadas RE',
         ('4','LD'):'SE no informadas LD',('5','LD'):'LD no informados'}


class Montaje:
    def __init__(self):
        self.hojas=[]
        self.usados={'índice'}
        self.mapas={}
        self.tablas={}
        self.activos={}
        self.recursos={}
        self.tipos={}
        self.defectos={}
        self.letras={}

    def distintivo(self, nombre_):
        nombre_=re.sub(r'[\[\]:*?/\\]',' ',nombre_).strip("' ")[:31] or 'Hoja'
        base=nombre_
        n=1
        while nombre_.casefold() in self.usados:
            n+=1
            nombre_=f'{base[:27]} {n}'
        self.usados.add(nombre_.casefold())
        return nombre_

    def registrar(self, libro, hoja, titulo, desc, oculto=False):
        k=(libro,hoja)
        if k in self.mapas:
            return self.mapas[k]
        nombre_=self.distintivo(titulo)
        i=len(self.hojas)+2
        self.hojas.append((libro,hoja,nombre_,desc,oculto))
        self.mapas[k]=nombre_
        if hoja in libro.tablas:
            original, t=libro.tablas[hoja]
            self.tablas[libro,t]=f'TablaV3_{i}'
        return nombre_

    def formulas(self, nodo, libro, tabla_extra=None):
        tabs={n:v for (b,n),v in self.tablas.items() if b is libro}
        if tabla_extra:
            tabs.update(tabla_extra)
        for e in nodo.iter():
            if nombre(e) in ('f','formula','formula1','formula2','calculatedColumnFormula','totalsRowFormula') and e.text:
                txt=e.text
                for (b, viejo), nuevo in self.mapas.items():
                    if b is libro and viejo!=nuevo:
                        txt=re.sub(r"(?<![\w.])(?:'"+re.escape(viejo)+r"'|"+re.escape(viejo)+r")!",
                                   lambda _: "'"+nuevo.replace("'","''")+"'!", txt, flags=re.I)
                for t,d in tabs.items():
                    txt=re.sub(r'(?<![\w.])'+re.escape(t)+r'(?=\[)',d,txt,flags=re.I)
                e.text=txt

    def copiar_recursos(self, libro, parte, destino, hoja, estilos, limite):
        ruta=ruta_rels(parte)
        if ruta not in libro.zip.namelist():
            return
        relaciones=raiz(libro.zip,ruta)
        for r in relaciones:
            if r.get('TargetMode')=='External':
                continue
            antiguo=destino_rel(parte,r.get('Target'))
            tipo=r.get('Type').rsplit('/',1)[-1]
            nuevo=self.activos.get((libro,antiguo))
            if nuevo is None:
                # Mantiene contenido binario de impresión, imágenes y demás dependencias.
                nuevo=pp.join(pp.dirname(antiguo), f'v3_{len(self.activos)+1}_{pp.basename(antiguo)}')
                self.activos[libro,antiguo]=nuevo
                binario=libro.zip.read(antiguo)
                if tipo=='table':
                    t=X.fromstring(binario)
                    tbl=self.tablas[libro,t.get('name')]
                    t.set('name',tbl);t.set('displayName',tbl);t.set('id',tbl.split('_')[-1])
                    if limite:
                        ref=t.get('ref')
                        extremo=re.sub(r'\d+$',str(limite),ref)
                        t.set('ref',extremo)
                        a=t.find(SS+'autoFilter')
                        if a is not None:
                            a.set('ref',extremo)
                    m=estilos.agregar(libro)
                    for e in t.iter():
                        for a in tuple(e.attrib):
                            if a.lower().endswith('dxfid') and int(e.get(a)) in m['dxfs']:
                                e.set(a,str(m['dxfs'][int(e.get(a))]))
                            if a.endswith('CellStyle') and e.get(a) in m['nombres']:
                                e.set(a,m['nombres'][e.get(a)])
                    estilo=t.find(SS+'tableStyleInfo')
                    if estilo is not None and estilo.get('name')=='TableStyleMedium2' and paleta(libro.tema)[4]!=estilos.paleta[4]:
                        if paleta(libro.tema)[4]==estilos.paleta[8]:
                            estilo.set('name','TableStyleMedium6')
                    self.formulas(t,libro)
                    binario=X.tostring(t)
                self.recursos[nuevo]=binario
                if antiguo in libro.tipos:
                    self.tipos[nuevo]=libro.tipos[antiguo]
                self.defectos.update(libro.extensiones)
                self.copiar_recursos(libro,antiguo,nuevo,hoja,estilos,None)
            r.set('Target',pp.relpath(nuevo,pp.dirname(destino)))
        self.recursos[ruta_rels(destino)]=X.tostring(relaciones)


def celdas(fila):
    return {column_index_from_string(re.match(r'[A-Z]+',c.get('r'))[0])-1:c
            for c in fila.findall(SS+'c')}


def filas_xml(hoja):
    return {int(f.get('r')):f for f in hoja.find(SS+'sheetData')}


def tiene_valor(c):
    return any(nombre(x) in ('v','f','is') for x in c)


def agregar_ids(hoja, cabecera, ultima, ids):
    f=filas_xml(hoja)
    h=f[cabecera]
    a=celdas(h).get(ultima-1)
    for n, pareja in {cabecera:('ID común','ID consulta'), **ids}.items():
        if n not in f:
            continue
        for i,v in enumerate(pareja,1):
            if not v:
                continue
            ref=get_column_letter(ultima+i)+str(n)
            e=next((c for c in f[n] if c.get('r')==ref),None)
            if e is None:
                e=X.SubElement(f[n],SS+'c',r=ref)
            if tiene_valor(e):
                raise ValueError(f'El identificador ocuparía una celda original: {ref}')
            e.set('t','inlineStr')
            if a is not None and a.get('s'):
                e.set('s',a.get('s'))
            X.SubElement(X.SubElement(e,SS+'is'),SS+'t').text=v
        f[n][:]=sorted(f[n],key=lambda c:column_index_from_string(re.match(r'[A-Z]+',c.get('r'))[0]))
    cols=hoja.find(SS+'cols')
    if cols is None:
        cols=X.Element(SS+'cols')
        hoja.insert(hoja.index(hoja.find(SS+'sheetData')),cols)
    for i in (1,2):
        n=ultima+i
        for c in list(cols):
            ini,fin=int(c.get('min')),int(c.get('max'))
            if ini<=n<=fin:
                p=cols.index(c)
                cols.remove(c)
                if ini<n:
                    l=deepcopy(c);l.set('max',str(n-1));cols.insert(p,l)
                if fin>n:
                    l=deepcopy(c);l.set('min',str(n+1));cols.insert(p+1,l)
        X.SubElement(cols,SS+'col',min=str(n),max=str(n),width='21',customWidth='1')
    cols[:]=sorted(cols,key=lambda c:int(c.get('min')))
    dim=hoja.find(SS+'dimension')
    if dim is not None:
        dim.set('ref', 'A1:'+get_column_letter(ultima+2)+str(max(f)))


def contenido(c):
    if c is None:
        return ()
    return tuple((n.tag,tuple(sorted(n.attrib.items())),n.text)
                 for n in c.iterdescendants() if isinstance(n.tag,str))


def ancho(columnas, posicion):
    if columnas is not None:
        for c in columnas:
            if int(c.get('min'))<=posicion<=int(c.get('max')):
                return {k:v for k,v in c.attrib.items() if k not in ('min','max','style')}
    return {}


def overlay(montaje, hoja, src, plantilla, nombre_h, respuesta, recibida_h, mapeo, cabecera, estilos):
    '''Mantiene cada fila recibida en su número original y los campos en su columna de emisión.'''
    auditado=estilos.aplicar(src,respuesta)
    anterior=respuesta.tablas.get(recibida_h, ('',''))[1]
    siguiente=plantilla.tablas.get(nombre_h, ('',''))[1]
    extra={anterior:montaje.tablas[plantilla,siguiente]} if anterior and siguiente else {}
    montaje.formulas(auditado,respuesta,extra)
    base_rows=filas_xml(hoja)
    entrada_rows=filas_xml(auditado)
    data=hoja.find(SS+'sheetData')
    for n,f in base_rows.items():
        if n>cabecera:
            for c in list(f.findall(SS+'c')):
                for node in list(c):
                    c.remove(node)
                c.attrib.pop('t',None)
    for n,f in entrada_rows.items():
        if n<=cabecera:
            continue
        recibidas=celdas(f)
        if not any(tiene_valor(c) for c in recibidas.values()):
            continue
        dst=base_rows.get(n)
        if dst is None:
            dst=X.SubElement(data,SS+'row',r=str(n))
        existentes=celdas(dst)
        for original, recibida in mapeo.items():
            dato=recibidas.get(recibida)
            if dato is None or not tiene_valor(dato):
                continue
            nueva=deepcopy(dato)
            nueva.set('r',get_column_letter(original+1)+str(n))
            viejo=existentes.get(original)
            modelo=viejo if viejo is not None else celdas(base_rows.get(cabecera+1,dst)).get(original)
            if modelo is not None and modelo.get('s'):
                nueva.set('s',modelo.get('s'))
            if viejo is not None:
                dst.remove(viejo)
            dst.append(nueva)
        dst[:]=sorted(dst,key=lambda c:column_index_from_string(re.match(r'[A-Z]+',c.get('r'))[0]))
    data[:]=sorted(data,key=lambda f:int(f.get('r')))
    verificadas=formulas=0
    observadas=filas_xml(hoja)
    for n in sorted((entrada_rows.keys()|observadas.keys())-{k for k in entrada_rows.keys()|observadas.keys() if k<=cabecera}):
        a=celdas(entrada_rows.get(n,X.Element(SS+'row')))
        b=celdas(observadas.get(n,X.Element(SS+'row')))
        for k,v in mapeo.items():
            assert contenido(a.get(v))==contenido(b.get(k)), (recibida_h,n,k)
            if a.get(v) is not None and tiene_valor(a[v]):
                verificadas+=1
                formulas+=a[v].find(SS+'f') is not None
    limite=max((n for n,f in entrada_rows.items() if n>cabecera and any(tiene_valor(c) for c in celdas(f).values())),default=cabecera+1)
    return max(cabecera+1,limite), verificadas, formulas


def escribir_plantillas(destino, datos, libros, cotejos, maestros, renglones, registros, ids, padres, anotaciones):
    fuentes, _=inventariar(datos)
    por_path={f.localizador:f for f in fuentes}
    por_hash=agrupar_por_hash(fuentes)
    lecturas={b['SHA-256']:b for b in libros}
    originales={}
    respuestas={}
    by_orig=defaultdict(list)
    for c in cotejos:
        if len(c['candidatos_de_libro'])==1:
            by_orig[c['candidatos_de_libro'][0]].append(c)
    remitidos=defaultdict(dict)
    for r in renglones.values():
        remitidos[r['oficio'],r['archivo'],r['hoja']][int(r['fila'])]=r['id_consulta']
    alcance=defaultdict(dict)
    for r in registros:
        q=r.get('DXQ','')
        candidatos=[i for i in r.get('Candidatos DXQ','').split(' | ') if i]
        if q:
            candidatos=[q]
        if candidatos:
            id_=' | '.join(sorted({ids[d] for i in candidatos for d in padres[i]}))
            alcance[r['SHA-256'], r['Hoja']][r['Fila']]=(id_,' | '.join(sorted(ids[i] for i in candidatos)),candidatos)

    m=Montaje()
    planes={}
    casos=defaultdict(list)
    vistos=set()
    primeras=set()
    instrucciones={}
    for ruta in sorted(lect for b in libros if b['grupo'].startswith('02_') for lect in b['archivos']):
        b=por_path[ruta]
        libro=Libro(b)
        originales[ruta]=libro
        oficio=PurePosixPath(ruta).parts[1].rsplit(' - ',1)[-1]
        empresa=PurePosixPath(ruta).parts[1].split(' - DE')[0]
        formularios=lecturas[b.hash]['hojas']
        for orig, lectura in formularios.items():
            if not lectura['encabezado']:
                continue
            dxs=remitidos[oficio,PurePosixPath(ruta).name,orig]
            if not dxs:
                continue
            eje=maestros[next(iter(dxs.values()))]['Número eje']
            tipo=(eje,lectura['tipo'])
            titulo=TITULOS[tipo]
            tab=m.registrar(libro,orig,titulo if tipo not in primeras else f'{empresa} · {dict(zip(TITULOS, ("AL RE","AL LD","CO G1","CO G3","ME","SE RE","SE LD","LD")))[tipo]}',ruta)
            primeras.add(tipo)
            cab, cols,_=lectura['encabezado']
            ultimo=max(i+1 for i,k in enumerate(cols) if k)
            p={'cabecera':cab,'ultima':ultimo,'ids':{},'modo':'Emisión original','ruta':ruta,'hoja':orig,'modalidad':titulo,'dx':empresa}
            opciones=by_orig[ruta]
            if len(opciones)==1:
                candidato=opciones[0]
                r_nombre=candidato['hojas'].get(orig,{}).get('hoja recibida')
                h= candidato['SHA-256']
                if r_nombre:
                    if h not in respuestas:
                        respuestas[h]=Libro(next(f for f in por_hash[h] if f.grupo.startswith('03_')))
                    fuente= respuestas[h]
                    recibido=lecturas[h]['hojas'][r_nombre]
                    if recibido['encabezado']:
                        altura, columnas,_=recibido['encabezado']
                        map_=indice_encabezados(cols,columnas)
                        campos_originales={i for i,k in enumerate(cols) if k}
                        campos_recibidos={i for i,k in enumerate(columnas) if k}
                        xml_rec=raiz(fuente.zip, fuente.hojas[r_nombre][0])
                        formulas=[x.text or '' for x in xml_rec.iter(SS+'f')]
                        hojas_formula=any('!' in x for x in formulas)
                        tabla_formula=any('[' in x for x in formulas)
                        traslado=any(k!=v for k,v in map_.items())
                        # Evita desplazar fórmulas, adjuntar un campo ajeno o dar por presente uno ausente.
                        if (altura==cab and set(map_)==campos_originales and not hojas_formula
                                and not(formulas and traslado)
                                and (not tabla_formula or (orig in libro.tablas and r_nombre in fuente.tablas))):
                            p.update(modo='Recibido en plantilla',respuesta=fuente,tab_rec=r_nombre,
                                     mapeo=map_,origen_rec=fuente.fuente.localizador)
                            for n,(id_,iq,qs) in alcance[h,r_nombre].items():
                                p['ids'][n]=(id_,iq)
                                for i in qs:
                                    casos[i].append((tab,n))
                            if set(map_.values())==campos_recibidos:
                                vistos.add((h,r_nombre))
                            else:
                                p['modo']='Recibido en plantilla; campos adicionales en anexo literal'
            if 'respuesta' not in p:
                for n,i in dxs.items():
                    p['ids'][n]=(' | '.join(sorted(ids[d] for d in padres[i])),ids[i])
                    casos[i].append((tab,n))
            planes[libro,orig]=p
        for orig in libro.hojas:
            if orig.casefold()=='config':
                m.registrar(libro,orig,f'Config {empresa}',ruta,True)
            elif orig.casefold()=='instrucciones':
                # Cada texto distinto tiene su hoja original; comparte una copia si el XML y las cadenas coinciden.
                variante=(libro.zip.read(libro.hojas[orig][0]),libro.zip.read('xl/sharedStrings.xml') if 'xl/sharedStrings.xml' in libro.zip.namelist() else b'')
                if variante in instrucciones:
                    m.mapas[libro,orig]=instrucciones[variante]
                else:
                    instrucciones[variante]=m.registrar(libro,orig,f'Instrucciones {empresa}',ruta)
    for h,l in sorted(lecturas.items()):
        if not l['grupo'].startswith('03_'):
            continue
        extras=[n for n,(meta) in l['hojas'].items()
                if n.casefold() not in ('instrucciones','config') and (h,n) not in vistos and meta['estado']=='visible']
        if not extras:
            continue
        if h not in respuestas:
            respuestas[h]=Libro(next(f for f in por_hash[h] if f.grupo.startswith('03_')))
        libro=respuestas[h]
        for hoja in libro.hojas:
            if hoja.casefold()=='config':
                m.registrar(libro,hoja,'Config anexo',libro.fuente.localizador,True)
            elif hoja in extras:
                tab=m.registrar(libro,hoja,'Anexo '+PurePosixPath(libro.fuente.localizador).stem[:17],
                                libro.fuente.localizador)
                meta=l['hojas'][hoja]
                p={'modo':'Recibido literal separado','ruta':libro.fuente.localizador,'hoja':hoja,
                   'modalidad':'Antecedente separado','dx':PurePosixPath(libro.fuente.localizador).parts[2]}
                if meta['encabezado'] and alcance[h,hoja]:
                    cab,cols,_=meta['encabezado']
                    p.update(cabecera=cab,ultima=max(i+1 for i,k in enumerate(cols) if k),ids={})
                    for n,(id_,iq,qs) in alcance[h,hoja].items():
                        p['ids'][n]=(id_,iq)
                        for i in qs:
                            casos[i].append((tab,n))
                planes[libro,hoja]=p
    sin_referencia=set(maestros)-set(casos)
    por_ruta={(PurePosixPath(a).parts[1].rsplit(' - ',1)[-1],PurePosixPath(a).name):a for a in originales}
    pendientes=defaultdict(set)
    for r in renglones.values():
        if r['id_consulta'] in sin_referencia:
            pendientes[por_ruta[r['oficio'],r['archivo']],r['hoja']].add(r['id_consulta'])
    for (ruta,hoja),qs in sorted(pendientes.items()):
        fuente=por_path[ruta]
        libro=Libro(fuente)
        tab=m.registrar(libro,hoja,'Emisión '+PurePosixPath(ruta).stem[:20],ruta)
        for n in libro.hojas:
            if n.casefold()=='config':
                m.registrar(libro,n,'Config emisión',ruta,True)
        h=lecturas[fuente.hash]['hojas'][hoja]['encabezado']
        p={'modo':'Emisión para consultas sin fila enlazada','ruta':ruta,'hoja':hoja,
           'modalidad':'Referencia de emisión','dx':PurePosixPath(ruta).parts[1].split(' - DE')[0],
           'cabecera':h[0],'ultima':max(i+1 for i,k in enumerate(h[1]) if k),'ids':{}}
        oficio=PurePosixPath(ruta).parts[1].rsplit(' - ',1)[-1]
        for n,i in remitidos[oficio,PurePosixPath(ruta).name,hoja].items():
            if i in qs:
                p['ids'][n]=(' | '.join(sorted(ids[d] for d in padres[i])),ids[i])
                casos[i].append((tab,n))
        planes[libro,hoja]=p
    assert set(casos)==set(maestros), set(maestros)-set(casos)
    # El índice es la única adaptación transversal. Las columnas de diagnóstico no forman parte de las plantillas.
    buffer=BytesIO()
    with xlsxwriter.Workbook(buffer,{'strings_to_formulas':False, 'strings_to_urls':False}) as w:
        idx=w.add_worksheet('Índice')
        cab=w.add_format({'bold':True,'bg_color':'#14614B','font_color':'#FFFFFF'})
        idx.write_row(0,0,('Hoja','Modalidad','Distribuidora','Contenido','Procedencia'),cab)
        idx.set_column(0,1,32);idx.set_column(2,2,23);idx.set_column(3,3,54);idx.set_column(4,4,76)
        idx.freeze_panes(1,0)
        i=1
        for libro,hoja,tab,desc,oculto in m.hojas:
            s=w.add_worksheet(tab)
            if oculto:
                s.hide()
                continue
            plan=planes.get((libro,hoja),{})
            idx.write_url(i,0,f"internal:'{tab}'!A1",string=tab)
            idx.write_row(i,1,(plan.get('modalidad','Instrucciones'),plan.get('dx',''),
                               plan.get('modo','Instrucciones originales'),desc))
            i+=1
        self_notes=w.add_worksheet('Cartas y antecedentes')
        self_notes.write_row(0,0,('Documento','Página','Cita literal','Dato documentado','ID común'),cab)
        self_notes.set_column(0,0,42);self_notes.set_column(1,1,10);self_notes.set_column(2,3,58);self_notes.set_column(4,4,23)
        wrap=w.add_format({'text_wrap':True,'valign':'vcenter'})
        for j,a in enumerate(anotaciones,1):
            self_notes.set_row(j,47)
            self_notes.write_row(j,0,(a['archivo'],a['pagina'],a.get('cita',''),a.get('dato',''),
                  ' | '.join(sorted({ids[d] for q in a.get('consultas',[]) for d in padres[q]}))),wrap)
        idx.write_url(i,0,"internal:'Cartas y antecedentes'!A1",string='Cartas y antecedentes')
        idx.autofilter(0,0,i,4)
        assert len(m.hojas)+2==len(w.worksheets())
    primer_original=next(iter(originales.values()))
    m.tema_salida=primer_original.zip.read('xl/theme/theme1.xml')
    controles=[]
    with ZipFile(buffer) as scaffold:
        estilos=Estilos(raiz(scaffold,'xl/styles.xml'),X.fromstring(m.tema_salida))
        tabla_original=primer_original.estilos.find(SS+'tableStyles')
        estilos.xml.find(SS+'tableStyles').attrib.update(tabla_original.attrib)
        cambios={}
        for i,(libro,hoja,tab,_,oculto) in enumerate(m.hojas,2):
            parte=libro.hojas[hoja][0]
            p=planes.get((libro,hoja),{})
            original_xml=raiz(libro.zip,parte)
            nuevo=estilos.aplicar(deepcopy(original_xml),libro)
            montaje_path=f'xl/worksheets/sheet{i}.xml'
            limite=None
            verificadas=formulas=0
            m.formulas(nuevo,libro)
            validaciones=sum(nombre(n)=='dataValidation' for n in nuevo.iter())
            encabezado_original={n:{col:contenido(c) for col,c in celdas(f).items()}
                                 for n,f in filas_xml(nuevo).items() if n<=p.get('cabecera',0)}
            if 'respuesta' in p:
                respuesta=p['respuesta']
                xml_rec=raiz(respuesta.zip,respuesta.hojas[p['tab_rec']][0])
                limite,verificadas,formulas=overlay(m,nuevo,xml_rec,libro,hoja,respuesta,p['tab_rec'],p['mapeo'],p['cabecera'],estilos)
                filtro=nuevo.find(SS+'autoFilter')
                if filtro is not None:
                    filtro.set('ref',re.sub(r'\d+$',str(limite),filtro.get('ref')))
            if 'cabecera' in p:
                agregar_ids(nuevo,p['cabecera'],p['ultima'],p['ids'])
            # Verifica fusiones y anchos de las columnas efectivas originales, previos a los dos IDs.
            if original_xml.find(SS+'mergeCells') is not None:
                assert X.tostring(original_xml.find(SS+'mergeCells'),method='c14n',exclusive=True)==X.tostring(nuevo.find(SS+'mergeCells'),method='c14n',exclusive=True)
            if 'cabecera' in p:
                for n,f in filas_xml(nuevo).items():
                    if n<=p['cabecera']:
                        assert all(contenido(celdas(f).get(col))==v
                                   for col,v in encabezado_original[n].items()
                                   if n!=p['cabecera'] or col not in (p['ultima'],p['ultima']+1))
                assert all(ancho(original_xml.find(SS+'cols'),i)==ancho(nuevo.find(SS+'cols'),i)
                           for i in range(1,p['ultima']+1))
                assert validaciones==sum(nombre(n)=='dataValidation' for n in nuevo.iter())
                controles.append({'hoja':tab,'origen':p['ruta'],'plantilla':p['hoja'],'modo':p['modo'],
                                   'cabecera':p['cabecera'],'última original':get_column_letter(p['ultima']),
                                   'primer ID':get_column_letter(p['ultima']+1),'filas con ID':len(p['ids']),
                                   'recibido':p.get('origen_rec',''),'validaciones':validaciones,
                                   'valores cotejados':verificadas,'fórmulas cotejadas':formulas})
            elif p:
                controles.append({'hoja':tab,'origen':p['ruta'],'plantilla':p['hoja'],'modo':p['modo'],
                                   'validaciones':validaciones})
            m.copiar_recursos(libro,parte,montaje_path,hoja,estilos,limite)
            cambios[montaje_path]=X.tostring(nuevo)
        cambios['xl/styles.xml']=X.tostring(estilos.xml)
        cambios['xl/theme/theme1.xml']=m.tema_salida
        tipos=raiz(scaffold,'[Content_Types].xml')
        ns=tipos.tag.split('}')[0]+'}'
        conocidos={n.get('Extension') for n in tipos}
        for k,v in m.defectos.items():
            if k not in conocidos:
                X.SubElement(tipos,ns+'Default',Extension=k,ContentType=v)
        for k,v in m.tipos.items():
            X.SubElement(tipos,ns+'Override',PartName='/'+k,ContentType=v)
        cambios['[Content_Types].xml']=X.tostring(tipos)
        with ZipFile(destino,'w',ZIP_DEFLATED) as z:
            for path in scaffold.namelist():
                z.writestr(path,cambios[path] if path in cambios else scaffold.read(path))
            for path,payload in m.recursos.items():
                z.writestr(path,payload)
    with ZipFile(destino) as z:
        assert z.testzip() is None
    return casos,controles
