"""Lectura OOXML, equivalencia almacenada y extracción de la entrada del motor 25-F."""

from collections import Counter, defaultdict
from copy import deepcopy
from decimal import Decimal
from hashlib import file_digest
import posixpath as pp
import re
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree as X
from openpyxl.formula.translate import Translator
from openpyxl.utils.cell import get_column_letter as letra, column_index_from_string as col, range_boundaries

S='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
REL='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
WB='xl/workbook.xml'
SCHEMA='H1-25F-BD-1'
EVENTO='EAF 089-2025'
ID_EVENTO=2451
BD='BD Consolidado'
LIGERA='02A BD Consolidado de trabajo.xlsx'
IDS=('ID Comunas','ID Alimentadores','ID Mecanismos','ID SE no informadas','ID LD no informados','ID registro')
MAPA={
    'A':'F','B':'G','C':'O','D':'P','E':'R','F':'BT','G':'S','H':'U','I':'W','J':'X',
    'P':'Z','Q':'AB','R':'AB','S':'AC','T':'AH','U':'AI','V':'AJ','W':'AK','Y':'BB','Z':'BC','AA':'BD',
    'X':'BV','M':'AA','AC':'Q','AD':'T','AG':'M','AH':'N','AI':'V','AJ':'Y','AK':'J','AL':'BN','AM':'BP','AN':'BQ','AO':'BO',
    'AP':'BR','AQ':'BS',
}
CONCEPTOS={'AK':'W','BP':'AM','BQ':'AN','BO':'AO','BR':'AP','AJ':'V','AI':'U'}

def xml(x):
    return X.fromstring(x,parser=X.XMLParser(huge_tree=True,no_network=True))

def bytes_xml(e):
    return X.tostring(e,encoding='UTF-8',xml_declaration=True,standalone=True)

def archivo_sha(p):
    with p.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()

def relaciones(p): return pp.join(pp.dirname(p),'_rels',pp.basename(p)+'.rels')

def destino(p,r): return pp.normpath(pp.join(pp.dirname(p),r)) if not r.startswith('/') else r.lstrip('/')

def local(e): return X.QName(e).localname

def columna(c): return re.match('[A-Z]+',c.get('r'))[0]

def celdas(row): return {columna(c):c for c in row.iterchildren(S+'c')}

def filas(x): return {int(r.get('r')):r for r in x.find(S+'sheetData')}

def c25(n): return f'C25-{n:04d}'

class Libro:
    def __init__(self,path):
        self.z=ZipFile(path)
        self.partes=set(self.z.namelist())
        self.w=self.parse(WB)
        lr={r.get('Id'):destino(WB,r.get('Target')) for r in self.parse(relaciones(WB))}
        self.hojas={e.get('name'):lr[e.get(REL+'id')] for e in self.w.find(S+'sheets')}
        self.shared=list(self.parse('xl/sharedStrings.xml')) if 'xl/sharedStrings.xml' in self.partes else []
        self.strings=[''.join(t.text or '' for t in e.iter(S+'t')) for e in self.shared]
        self.tablas={}
        for hoja,p in self.hojas.items():
            if relaciones(p) not in self.partes:
                continue
            for r in self.parse(relaciones(p)):
                if r.get('Type').endswith('/table'):
                    d=destino(p,r.get('Target'))
                    a=self.parse(d)
                    self.tablas[a.get('name')]=(hoja,d,a)
    def __enter__(self): return self
    def __exit__(self,*_): self.z.close()
    def parse(self,p): return xml(self.z.read(p))
    def valor(self,c):
        if c is None: return None
        t=c.get('t','n')
        if t=='inlineStr':
            return ''.join(e.text or '' for e in c.iter(S+'t'))
        v=c.findtext(S+'v')
        if v in ('',None): return '' if t=='str' else None
        if t=='s': return self.strings[int(v)]
        if t=='n': return Decimal(v)
        if t=='b': return v=='1'
        return v
    def stream(self,nombre,fin=None,cols=None):
        with self.z.open(self.hojas[nombre]) as f:
            for _,r in X.iterparse(f,tag=S+'row',huge_tree=True,no_network=True):
                n=int(r.get('r'))
                if fin and n>fin: break
                yield n,{k:self.valor(c) for k,c in celdas(r).items() if cols is None or k in cols}
                r.clear()
                while r.getprevious() is not None: del r.getparent()[0]
    def tabla(self, nombre):
        h,p,t=self.tablas[nombre]
        return h,p,deepcopy(t)

def jvalor(v):
    return format(v,'f') if isinstance(v,Decimal) else v

def snapshot(l,nombre,cols=None):
    return dict(l.stream(nombre,cols=cols))

def iguales(a,b):
    if a==b: return True
    if isinstance(a,Decimal) and isinstance(b,Decimal):
        return abs(a-b)<=Decimal('0.0000000001')
    return False

def agregar_ens(filas):
    s=defaultdict(Decimal)
    for f in filas:
        v=f.get('BA')
        if isinstance(v,Decimal):
            for clave in (('total','2451'),('PC',str(f.get('D'))),('segmento',str(f.get('BD'))),('episodio',str(f.get('O')))):
                s[clave]+=v
    return {':'.join(k):str(v) for k,v in sorted(s.items())}

def comparar_motor(motor,sec):
    with Libro(motor) as m, Libro(sec) as s:
        bd=snapshot(m,BD,set(MAPA)|{'A','F','AQ'})
        salida=snapshot(m,'Consolidado')
        ref=snapshot(s,'Consolidado')
        entradas={n:r for n,r in bd.items() if r.get('A')==ID_EVENTO and r.get('B')==EVENTO}
        salidas={n:r for n,r in salida.items() if r.get('F')==ID_EVENTO and r.get('G')==EVENTO}
        secs={n:r for n,r in ref.items() if r.get('F')==ID_EVENTO and r.get('G')==EVENTO}
        campos_identidad=('G','O','P','R','S','U','W','X','AI','AJ','AK','BU')
        def firma(r): return tuple(r.get(k) for k in campos_identidad)
        # Primero acredita la posición con las fórmulas de la tabla y con campos directos.
        ejemplos={}
        for n in (14,1544,7669):
            with m.z.open(m.hojas['Consolidado']) as f:
                for _,r in X.iterparse(f,tag=S+'row',huge_tree=True):
                    if int(r.get('r'))==n:
                        c=celdas(r)
                        ejemplos[n]={k:c[k].findtext(S+'f') for k in ('G','P','X','AI','AK','BP','BQ','BO','BR')}
                        break
                    r.clear()
                    while r.getprevious() is not None: del r.getparent()[0]
        # Compara por índice acreditado y a la vez verifica la multiplicidad de las identidades SEC.
        directos={'B':'G','C':'O','D':'P','E':'R','G':'S','H':'U','I':'W','J':'X','S':'AC','U':'AI','W':'AK',
                  'AM':'BP','AN':'BQ','AO':'BO','AP':'BR'}
        mapa=[]
        for n,b in entradas.items():
            a=salidas.get(n,{})
            c=secs.get(n,{})
            errores=[f'{k}/{j}' for k,j in directos.items()
                     if not iguales(b.get(k),a.get(j)) and not(b.get(k) in (None,'') and a.get(j) in (None,'',0))]
            mapeado=not errores and bool(c) and firma(a)==firma(c)
            mapa.append({'C25':c25(n) if mapeado else '', 'fila_bd':n,'fila_motor':n if not errores else None,
                         'fila_sec':n if mapeado else None,'identidad':list(map(jvalor,firma(a))),
                         'suministrador':b.get('AQ'),'diferencias de entrada':errores})
        comparable=[letra(i) for i in range(1,74)]
        diferencias=Counter()
        detalles=[]
        for n,a in salidas.items():
            b=secs.get(n,{})
            for k in comparable:
                if not iguales(a.get(k),b.get(k)):
                    diferencias[k]+=1
                    detalles.append([n,k,jvalor(a.get(k)),jvalor(b.get(k))])
        periodo={k:[jvalor(salida.get(1,{}).get(k)),jvalor(ref.get(1,{}).get(k))] for k in ('BG','BI')}
        comparaciones={}
        for h1,h2 in [('BD Interrupciones','Interrupciones'),('BD Suministradores','Suministradores')]:
            a,b,c=(snapshot(x,y) for x,y in ((m,h1),(m,h2),(s,h2)))
            nombre=next(t for t,(h,_,_) in m.tablas.items() if h==h2)
            i,j,k,l=range_boundaries(m.tablas[nombre][2].get('ref'))
            pares={'A':'P','B':'A','E':'B','N':'I','Q':'K'} if h2=='Interrupciones' else {'E':'B','F':'D','G':'E','H':'F','J':'G','K':'H','M':'K','N':'L','O':'J'}
            original=Counter()
            fuera=Counter()
            muestras=[]
            for n in range(j+1,l+1):
                for out,inp in pares.items():
                    if not iguales(b[n].get(out),a[n].get(inp)) and not (out=='O' and inp=='J' and a[n].get(inp) in (None,'') and b[n].get(out)==0):
                        original[f'{inp}/{out}']+=1
                if n not in c:
                    fuera['fila ausente']+=1
                    continue
                for k2 in (letra(t) for t in range(i,k+1)):
                    if not iguales(b[n].get(k2),c[n].get(k2)):
                        fuera[k2]+=1
                        if len(muestras)<30:muestras.append([n,k2,jvalor(b[n].get(k2)),jvalor(c[n].get(k2))])
            comparaciones[h2]={'filas entrada/salida':l-j,'diferencias entrada directa':dict(original),
                               'diferencias SEC a mismo índice':dict(fuera),'muestras':muestras}
        return {'filas entrada':len(entradas),'filas motor':len(salidas),'filas SEC':len(secs),'mapa':mapa,
                'fuera de evento':[{'fila':n,'documento':r.get('B')} for n,r in bd.items()
                                   if 5<=n<=7669 and n not in entradas],
                'multiplicidad identidad igual':Counter(map(firma,salidas.values()))==Counter(map(firma,secs.values())),
                'formulas evidencia':ejemplos,'suministradores distintos':len({x['suministrador'] for x in mapa}),
                'diferencias por columna':dict(diferencias),'diferencias':detalles,'periodo':periodo,
                'EnS interno':agregar_ens(salidas.values()),'EnS SEC':agregar_ens(secs.values()),
                'otras parejas':comparaciones}

SOPORTES = {
    'BD Interrupciones': ('BD_Interrupciones',),
    BD: ('BD_Consolidado',),
    'BD Suministradores': ('BD_Suministradores',),
    'Diccionarios': ('Tabla229',),
    'Diccionario LD': ('Tabla14749',),
    'Diccionario LT': ('Tabla44',),
    'Interrupciones': ('Interrupciones',),
    'Puntos': ('Puntos',),
    'BDIT': ('BDIT_Empresas','BDIT_Subestaciones','BDIT_Paños','BDIT_Barras'),
}
DEPENDENCIAS = {
    'BD Consolidado:A': ['BD Interrupciones:A/P'],
    'BD Consolidado:X': ['BD Consolidado:V/W'],
    'BD Consolidado:AC': ['BDIT_Paños:id/nombre'],
    'BD Consolidado:AD/AG': ['BDIT_Barras:id/nombre/id_subestacion'],
    'BD Consolidado:AE/AF': ['Diccionario LD:B/C/D','Diccionario LT:A/B/C','BDIT_Barras:id/nombre'],
    'BD Consolidado:AH': ['BDIT_Subestaciones:id/nombre'],
    'BD Consolidado:AI': ['BDIT_Empresas:id_propietario/propietario'],
    'BD Consolidado:AJ': ['Puntos:ID CLIENTE (RUT)/CLIENTE'],
    'BD Consolidado:AK': ['Interrupciones:DOCUMENTO/EVENTO/FUERZA MAYOR (SEC)'],
    'BD Consolidado:AQ': ['BD Consolidado:A/F/H/I/J'],
    'BD Consolidado:AR': ['BD Consolidado:D/G'],
    'BD Consolidado:AS': ['BD Consolidado:AO/AQ'],
    'BD Consolidado:AT': ['BD Consolidado:F/G/J'],
    'BD Consolidado:AU': ['BD Suministradores:N'],
    'BD Interrupciones:P': ['BD Interrupciones:B/P (fila anterior)'],
    'BD Suministradores:A/K/L/N': ['BD Interrupciones:A/P','Diccionarios:F/G/H','BD Suministradores:A/D/F/G/H'],
    'Interrupciones (instantánea)': ['BD Interrupciones:A/B/K (fuente del caché)'],
}
CALCULADAS = ('A','X','AC','AD','AE','AF','AG','AH','AI','AJ','AK','AQ','AR','AS','AT','AU')
RANGO = re.compile(r'([A-Z]+)([0-9]+)')


def vaciar(c, quita_meta=True):
    for e in list(c):
        if local(e) in ('f','v','is'):
            c.remove(e)
    c.attrib.pop('t',None)
    if quita_meta:
        c.attrib.pop('cm',None)
        c.attrib.pop('vm',None)


def literal(c,v):
    vaciar(c)
    if v is None:
        return
    if isinstance(v,str):
        c.set('t','inlineStr')
        t=X.SubElement(X.SubElement(c,S+'is'),S+'t')
        t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
        t.text=v
    else:
        if isinstance(v,bool):
            c.set('t','b')
            v=int(v)
        X.SubElement(c,S+'v').text=str(v)


def formula_en(c, origen, destino, general=False):
    f=c.find(S+'f')
    if f is None or origen==destino:
        return
    k=columna(c)
    if f.text and (general or k in ('A','AR')):
        f.text=Translator('='+f.text,origin=f'{k}{origen}').translate_formula(f'{k}{destino}')[1:]
    if f.get('ref')==f'{k}{origen}':
        f.set('ref',f'{k}{destino}')


def mover_fila(r,n,general=False,limpiar=False):
    origen=int(r.get('r'))
    r.set('r',str(n))
    for c in r.iterchildren(S+'c'):
        formula_en(c,origen,n,general)
        c.set('r',f'{columna(c)}{n}')
        if limpiar and c.find(S+'f') is not None:
            v=c.find(S+'v')
            if v is not None:
                c.remove(v)
            c.attrib.pop('t',None)


def filtro_tabla(t,ref):
    t.set('ref',ref)
    f=t.find(S+'autoFilter')
    if f is not None:
        f.set('ref',ref)
        orden=f.find(S+'sortState')
        if orden is not None:
            f.remove(orden)


def quitar(parent,*nombres):
    for e in list(parent):
        if local(e) in nombres:
            parent.remove(e)


def asociaciones(puente):
    import csv
    d=defaultdict(lambda:defaultdict(set))
    with puente.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f,delimiter=';'):
            c=r['ID común']
            if c[:2] not in ('CO','AL','ME','SE','LD'):
                continue
            if r['fila verificada'] and r['materializado']=='True' and r['referencia_C25']:
                if r['referencia_C25']!=c25(int(r['fila verificada'])):
                    raise ValueError(f"Fila de puente incongruente {r['referencia_C25']}")
                # Un omitido, un candidato o un contexto no se presenta como registro propio.
                if r['rol'] not in ('Registro de origen','Registro de contexto','Registro potencialmente afectado'):
                    continue
                d[r['referencia_C25']][c[:2]].add(c)
    return d


def partes_ligera(m,sheets,tablas):
    rel=m.parse(relaciones(WB))
    for e in list(rel):
        tipo=e.get('Type').rsplit('/',1)[-1]
        if tipo not in ('styles','theme','sheetMetadata','sharedStrings','worksheet','person') or (
            tipo=='worksheet' and destino(WB,e.get('Target')) not in sheets
        ):
            rel.remove(e)
    parts={WB:bytes_xml(m.w),relaciones(WB):bytes_xml(rel)}
    for e in rel:
        d=destino(WB,e.get('Target'))
        if d not in sheets:
            parts[d]=m.z.read(d)
    rt=m.parse('_rels/.rels')
    for e in list(rt):
        if e.get('Type').rsplit('/',1)[-1]!='officeDocument':
            rt.remove(e)
    parts['_rels/.rels']=bytes_xml(rt)
    known=set(parts)|set(sheets)|set(tablas)
    ct=m.parse('[Content_Types].xml')
    for e in list(ct):
        if e.get('PartName') and e.get('PartName').lstrip('/') not in known:
            ct.remove(e)
    parts['[Content_Types].xml']=bytes_xml(ct)
    return parts


def extraer_ligera(motor, salida, ids):
    with Libro(motor) as m:
        sheets={}
        tablas={}
        specs={}
        sh=m.w.find(S+'sheets')
        activos=[e for e in sh if e.get('name')==BD]
        for e in list(sh):
            n=e.get('name')
            if n not in SOPORTES:
                sh.remove(e)
            elif n in ('BD Interrupciones','Interrupciones','Diccionarios','Diccionario LD','Diccionario LT','BDIT'):
                e.set('state','hidden')
            else:
                e.attrib.pop('state',None)
        quitar(m.w,'definedNames','externalReferences','pivotCaches','customWorkbookViews','extLst')
        if m.w.find(S+'bookViews') is not None:
            for v in m.w.find(S+'bookViews'):
                v.set('activeTab',str(list(sh).index(activos[0])))
                v.set('firstSheet','0')
        for nombre, ts in SOPORTES.items():
            p=m.hojas[nombre]
            h=m.parse(p)
            hr=relaciones(p)
            relaciones_h=m.parse(hr)
            permitidos={m.tablas[t][1]:t for t in ts}
            for e in list(relaciones_h):
                d=destino(p,e.get('Target'))
                tipo=e.get('Type').rsplit('/',1)[-1]
                if nombre==BD and tipo in ('comments','threadedComment','vmlDrawing'):
                    tablas[d]=notas_trasladadas(m.parse(d))
                elif d not in permitidos:
                    relaciones_h.remove(e)
            table_parts=h.find(S+'tableParts')
            rid={e.get('Id') for e in relaciones_h}
            for e in list(table_parts):
                if e.get(REL+'id') not in rid:
                    table_parts.remove(e)
            table_parts.set('count',str(len(table_parts)))
            comunes=('drawing','pageSetup','extLst','dataConsolidate','autoFilter')
            quitar(h,*comunes)
            if nombre!=BD:
                quitar(h,'legacyDrawing')
            elif h.find(S+'sheetPr') is not None:
                h.find(S+'sheetPr').attrib.pop('filterMode',None)
            if nombre!=BD:
                quitar(h,'dataValidations','conditionalFormatting')
            if h.find(S+'sheetViews') is not None:
                for v in h.find(S+'sheetViews'):
                    if nombre==BD:
                        v.set('tabSelected','1')
                        v.attrib.pop('topLeftCell',None)
                        for selection in v.findall(S+'selection'):
                            selection.set('activeCell','A5')
                            selection.set('sqref','A5')
                        pane=v.find(S+'pane')
                        if pane is not None and pane.get('state')=='frozen':
                            fila=int(Decimal(pane.get('ySplit','0')))+1
                            col_=int(Decimal(pane.get('xSplit','0')))+1
                            pane.set('topLeftCell',f'{letra(col_)}{fila}')
                    else:
                        v.attrib.pop('tabSelected',None)
            rangos=[]
            normalizar={'Interrupciones':{'B':'A','E':'B','Q':'C'}}.get(nombre,{})
            for t in ts:
                _, tpath, body=m.tabla(t)
                rango=range_boundaries(body.get('ref'))
                rangos.append(rango)
                columns=body.find(S+'tableColumns')
                body.attrib.pop('tableType',None)
                quitar(body,'extLst')
                for i,tc in enumerate(list(columns),rango[0]):
                    tc.attrib.pop('queryTableFieldId',None)
                    if normalizar and letra(i) not in normalizar:
                        columns.remove(tc)
                    elif nombre not in (BD,'BD Interrupciones','BD Suministradores') or (
                        nombre=='BD Interrupciones' and letra(i)!='P'
                    ) or (nombre=='BD Suministradores' and letra(i) in ('M','O')):
                        quitar(tc,'calculatedColumnFormula')
                if normalizar:
                    filtro_tabla(body,f'A4:C{rango[3]}')
                    if body.find(S+'autoFilter') is not None:
                        quitar(body.find(S+'autoFilter'),'filterColumn')
                if nombre==BD:
                    filtro_tabla(body,'A4:BA7660')
                    if body.find(S+'autoFilter') is not None:
                        quitar(body.find(S+'autoFilter'),'filterColumn')
                    primero=max(int(e.get('id')) for e in columns)+1
                    for i,c in enumerate(IDS,primero):
                        X.SubElement(columns,S+'tableColumn',id=str(i),name=c)
                columns.set('count',str(len(columns)))
                tablas[tpath]=bytes_xml(body)
            cont=Counter()
            errores=Counter()
            for r in list(h.find(S+'sheetData')):
                n=int(r.get('r'))
                if nombre==BD:
                    if 5<=n<=13 or n>7669:
                        r.getparent().remove(r)
                        continue
                    if n>=14:
                        mover_fila(r,n-9)
                        # El criterio del archivo fuente oculta casi todo el evento de trabajo.
                        r.attrib.pop('hidden',None)
                    if n>=4:
                        for i,k in enumerate(('CO','AL','ME','SE','LD','C25'),48):
                            v=(IDS[i-48] if n==4 else (
                                c25(n) if k=='C25' else ' | '.join(sorted(ids.get(c25(n),{}).get(k,())))
                            ))
                            if v:
                                c=X.SubElement(r,S+'c',r=f'{letra(i)}{r.get("r")}')
                                if n==4:
                                    c.set('s',celdas(r)['AU'].get('s','0'))
                                literal(c,v)
                        r.set('spans','1:53')
                else:
                    for c in list(r):
                        k=columna(c)
                        ix=col(k)
                        conservar=any(a<=ix<=b and t<=n<=u for a,t,b,u in rangos)
                        if not conservar or (normalizar and k not in normalizar):
                            r.remove(c)
                            continue
                        if normalizar:
                            c.set('r',f'{normalizar[k]}{n}')
                        if nombre=='BD Suministradores' and k in ('M','O') and n>4:
                            vaciar(c)
                        elif nombre not in ('BD Consolidado','BD Suministradores') and not (
                            nombre=='BD Interrupciones' and k=='P'
                        ):
                            quitar(c,'f')
                            c.attrib.pop('cm',None)
                            c.attrib.pop('vm',None)
                    if not len(r):
                        r.getparent().remove(r)
                for c in r:
                    if c.find(S+'f') is not None:
                        cont[columna(c)]+=1
                    if c.get('t')=='e':
                        errores[f'{columna(c)}:{m.valor(c)}']+=1
            if nombre==BD:
                for fmt in h.findall(S+'conditionalFormatting'):
                    refs=[]
                    for rr in fmt.get('sqref').split():
                        refs+=trasladar_ref(rr)
                    if refs:
                        fmt.set('sqref',' '.join(refs))
                    else:
                        h.remove(fmt)
                for dv in h.find(S+'dataValidations'):
                    dv.set('sqref',' '.join(ref for rr in dv.get('sqref').split() for ref in trasladar_ref(rr)))
                cs=h.find(S+'cols')
                for cc in list(cs):
                    if int(cc.get('min'))>=48:
                        cs.remove(cc)
                    elif int(cc.get('max'))>=48:
                        cc.set('max','47')
                X.SubElement(cs,S+'col',min='48',max='53',width='23',customWidth='1')
            if h.find(S+'dimension') is not None:
                cmax=53 if nombre==BD else 3 if normalizar else max(b for _,_,b,_ in rangos)
                nmax=7660 if nombre==BD else max(u for _,_,_,u in rangos)
                h.find(S+'dimension').set('ref',f'A1:{letra(cmax)}{nmax}')
            sheets[p]=h
            specs[nombre]={'fórmulas por columna':dict(cont),'errores almacenados':dict(errores),'tablas':list(ts)}
            if nombre==BD:
                specs[nombre]['filas de evento visibles al abrir']=sum(
                    5<=int(r.get('r'))<=7660 and r.get('hidden')!='1' for r in h.find(S+'sheetData')
                )
            tablas[hr]=bytes_xml(relaciones_h)
        parts=partes_ligera(m,sheets,tablas)
        # Conserva los runs y el texto original, y remapea solo las cadenas realmente usadas.
        originales={}
        sst=X.Element(S+'sst',nsmap={None:S[1:-1]})
        for hoja in sheets.values():
            for c in hoja.iter(S+'c'):
                if c.get('t')=='s' and c.find(S+'v') is not None:
                    v=c.find(S+'v')
                    j=int(v.text)
                    if j not in originales:
                        originales[j]=len(originales)
                        sst.append(deepcopy(m.shared[j]))
                    v.text=str(originales[j])
        parts.update({k:bytes_xml(v) for k,v in sheets.items()})
        parts['xl/sharedStrings.xml']=bytes_xml(sst)
        parts.update(tablas)
        with ZipFile(salida,'w',ZIP_DEFLATED,compresslevel=6) as z:
            for n,x in sorted(parts.items()):
                with z.open(n,'w') as destino_zip:
                    destino_zip.write(x)
        return specs


def trasladar_ref(ref):
    a,b=(ref.split(':')*2)[:2]
    x,y=RANGO.fullmatch(a),RANGO.fullmatch(b)
    if not x or not y:
        raise ValueError(f'Rango de validación inesperado {ref}')
    ca,na=x.group(1),int(x.group(2))
    cb,nb=y.group(1),int(y.group(2))
    out=[]
    if na<=4:
        out.append(f'{ca}{na}:{cb}{min(4,nb)}')
    if nb>=14:
        out.append(f'{ca}{max(14,na)-9}:{cb}{nb-9}')
    return out


def notas_trasladadas(doc):
    for e in doc.iter():
        if local(e) in ('comment','threadedComment') and e.get('ref'):
            ref=RANGO.fullmatch(e.get('ref'))
            n=int(ref.group(2))
            if n<14:
                raise ValueError('Nota fuera de las filas extraídas')
            e.set('ref',f'{ref.group(1)}{n-9}')
        if local(e)=='Row' and e.text:
            e.text=str(int(e.text)-9)
        if local(e)=='Anchor' and e.text:
            slots=[int(x.strip()) for x in e.text.split(',')]
            for i in (2,6):
                slots[i]-=9
            e.text=', '.join(map(str,slots))
    return bytes_xml(doc)
