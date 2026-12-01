"""Edición de la copia 02A con el modelo y las primitivas OOXML del exportador."""
from copy import deepcopy
from pathlib import Path
import re
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree as X
from openpyxl.utils import get_column_letter as letra

from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, S, archivo_sha, bytes_xml, celdas, filas

TABLA = 'BD_Consolidado'
CAMPO = 'COMENTARIOS DISTRIBUIDORA SOBRE INCONSISTENCIA DE COMUNAS'
COLUMNAS = dict(zip(('BB','BC','BD','BE'),
                    ('Casuística CO','Tratamiento CO','Aplicación CO','Valor anterior CO')))
ESQUEMA = 'H2.1-25F-CO-1'


def localización(libro, extendida=None):
    hoja,ruta,tabla = libro.tabla(TABLA)
    cols = tabla.find(S+'tableColumns')
    nombres = tuple(c.get('name') for c in cols)
    if nombres.count(CAMPO)!=1 or len(nombres) not in (53,57) or nombres[52]!='ID registro':
        raise ValueError('Diccionario 02A incompatible o comentario CO ambiguo')
    columnas = nombres[53:]
    rango = re.fullmatch(r'A4:(BA|BE)(\d+)',tabla.get('ref',''))
    if not rango or (rango[1]=='BE')!=bool(columnas) or columnas and columnas!=tuple(COLUMNAS.values()):
        raise ValueError('Rango/columnas de gestión incompatibles')
    if extendida is not None and extendida!=bool(columnas):
        raise ValueError('Extensión CO ausente o duplicada')
    return hoja,ruta,tabla,letra(nombres.index(CAMPO)+1), bool(columnas)


def registros(path, canon):
    with Libro(path) as l:
        hoja,_,_,campo,_=localización(l)
        campos = {'A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q',
                  'R','S','U','V','W','Z','AA','AC','AD','AG','AH','AI','AJ','AM','AN','AP','BA',
                  campo}
        datos = {r['BA']:{**r,'CO':r.get(campo)} for n,r in l.stream(hoja,cols=campos)
                 if n>4 and r.get('BA') is not None}
    if len(datos)!=7656 or set(datos)!=set(canon['mapa C25']):
        raise ValueError('C25 no coinciden con el universo del canon')
    if any(x['A']!=2451 or x['B']!='EAF 089-2025' for x in datos.values()):
        raise ValueError('Evento fuera del corte')
    return datos,campo


def traza(r):
    cursos = sorted({(f"{a['grupo']} – {a['código']}" if a['código'].startswith('CO-') else a['código'],a['curso'])
                     for a in r['acciones']})
    return (*(' | '.join(x) for x in zip(*cursos)),
            'APLICADO' if r['antes']!=r['después'] else 'NO APLICADO',r['antes'])


def reempaquetar(in_, out, reemplazos):
    if Path(in_).resolve()==Path(out).resolve():
        raise ValueError('La candidata requiere una ruta separada')
    with ZipFile(in_) as a, ZipFile(out,'w',ZIP_DEFLATED,compresslevel=6) as b:
        for name in a.namelist():
            b.writestr(name,reemplazos.get(name) if name in reemplazos else a.read(name))


def aplicar(ref, vigente, salida, plan):
    with Libro(ref) as a, Libro(vigente) as b:
        h,_,_,campo,_ = localización(a,False)
        _,ruta_t,t,campo_vig,extendida = localización(b)
        if campo!=campo_vig:
            raise ValueError('Desplazamiento del campo CO')
        ruta_h=b.hojas[h]
        doc=b.parse(ruta_h)
        rows=filas(doc)
        index={b.valor(celdas(r).get('BA')):r for r in rows.values() if int(r.get('r'))>4}
        if set(plan)-index.keys() or len(index)!=7656 or None in index:
            raise ValueError('La copia vigente diverge en C25')
        verificados=auditar(ref,vigente,plan) if extendida else None
        if extendida:
            copyfile(vigente,salida)
            return {'escrituras nuevas':0,'marcas conservadas':verificados['C25 modificados']}
        if archivo_sha(ref)!=archivo_sha(vigente):
            raise ValueError('Edición concurrente en la copia sin trazabilidad')
        for r in rows.values():
            if set(COLUMNAS)&celdas(r).keys():
                raise ValueError('Colisión de las columnas BB:BE')
        cambio_en(rows[4],COLUMNAS)
        for c,x in sorted(plan.items()):
            c25=index[c]
            anterior=celdas(c25).get(campo)
            if b.valor(anterior)!=x['antes'] or anterior is not None and anterior.find(S+'f') is not None:
                raise ValueError(f'Conflicto o fórmula para {c}/{campo}')
            cambio_en(c25,dict(zip(COLUMNAS,traza(x))))
            if x['antes']!=x['después']:
                cambio_en(c25,{campo:x['después']})
        cols=t.find(S+'tableColumns')
        id_inicial=max(int(x.get('id')) for x in cols)
        for i,name in enumerate(COLUMNAS.values(),1):
            X.SubElement(cols,S+'tableColumn',id=str(id_inicial+i),name=name)
        cols.set('count',str(len(cols)))
        ref_t=t.get('ref').replace(':BA',':BE')
        t.set('ref',ref_t)
        filtro=t.find(S+'autoFilter')
        if filtro is not None:
            filtro.set('ref',ref_t)
        d=doc.find(S+'dimension')
        d.set('ref',d.get('ref').replace(':BA',':BE'))
        reempaquetar(vigente,salida,{ruta_h:bytes_xml(doc),ruta_t:bytes_xml(t)})
    x=auditar(ref,salida,plan)
    return {'escrituras nuevas':x['C25 modificados'],'marcas conservadas':0}


def normalizar_xml(x):
    return X.tostring(x,method='c14n',with_comments=True)


def auditar(ref, candidata, plan):
    """Verificación independiente de celdas, componentes OOXML y trazabilidad."""
    with Libro(ref) as a, Libro(candidata) as b:
        h,p_t,ta,k,_=localización(a,False)
        hb,p_tb,tb,kb,_=localización(b,True)
        p_h=a.hojas[h]
        if (h,p_t,p_h,k)!=(hb,p_tb,b.hojas[hb],kb) or a.partes!=b.partes:
            raise ValueError('Componentes o posiciones de 02A no coinciden')
        otras={x for x in a.partes-{p_h,p_t} if a.z.read(x)!=b.z.read(x)}
        if otras:
            raise ValueError(f'Soportes OOXML alterados: {sorted(otras)}')
        cols=tb.find(S+'tableColumns')
        for c in list(cols)[53:]:
            cols.remove(c)
        cols.set('count','53')
        tb.set('ref',ta.get('ref'))
        if tb.find(S+'autoFilter') is not None:
            if tb.find(S+'autoFilter').get('ref')!=ta.get('ref').replace(':BA',':BE'):
                raise ValueError('Filtro no cubre todos los metadatos')
            tb.find(S+'autoFilter').set('ref',ta.find(S+'autoFilter').get('ref'))
        if normalizar_xml(ta)!=normalizar_xml(tb):
            raise ValueError('Estructura de tabla protegida alterada')
        da,db=a.parse(p_h),b.parse(p_h)
        db.find(S+'dimension').set('ref',da.find(S+'dimension').get('ref'))
        ra,rb=filas(da),filas(db)
        if list(ra)!=list(rb):
            raise ValueError('Filas 02A alteradas o reordenadas')
        modificados=[]
        verificados=set()
        for n,rr in ra.items():
            prev,post=celdas(rr),celdas(rb[n])
            id_=a.valor(prev.get('BA')) if n>4 else None
            vals=tuple(b.valor(post.get(q)) for q in COLUMNAS)
            esperado=tuple(COLUMNAS.values()) if n==4 else traza(plan[id_]) if id_ in plan else (None,)*4
            if vals!=esperado or any(post[q].find(S+'f') is not None for q in COLUMNAS.keys()&post.keys()):
                raise ValueError(f'Traza CO incorrecta en fila {n}')
            for q in COLUMNAS.keys()&post.keys():
                if id_ not in plan and n!=4:
                    raise ValueError(f'Traza fuera de alcance {n}/{q}')
                rb[n].remove(post[q])
            antes,después=a.valor(prev.get(k)),b.valor(post.get(k))
            if id_ in plan:
                x=plan[id_]
                verificados.add(id_)
                if (antes,después)!=(x['antes'],x['después']):
                    raise ValueError(f'Plan y comentario no coinciden para {id_}')
            if antes!=después:
                if id_ not in plan or post[k].find(S+'f') is not None:
                    raise ValueError(f'Cambio no aprobado en {id_}')
                modificados.append(id_)
                if k in prev:
                    rb[n].replace(post[k],deepcopy(prev[k]))
                else:
                    rb[n].remove(post[k])
        if normalizar_xml(da)!=normalizar_xml(db) or verificados!=plan.keys():
            raise ValueError('La candidata contiene modificaciones fuera del plan y la extensión')
    return {'esquema':ESQUEMA,'C25 originales intactos':7656,
            'C25 modificados':len(modificados),'C25 alcance':len(verificados),
            'C25 IDs modificados':sorted(modificados),'metadatos':list(COLUMNAS.values()),
            'partes OOXML modificadas':sorted([p_h,p_t])}


def cotejar_identificada(identificada, canon, bd):
    """Verifica la fila histórica C25 por sus atributos y su comentario homólogo."""
    pareja={'A':'F','B':'G','C':'O','D':'P','E':'R','G':'S','H':'U','I':'W','J':'X',
            'AG':'M','Z':'BC','U':'AI','V':'AJ','W':'AK'}
    with Libro(identificada) as l:
        filas02=dict(l.stream('Consolidado',cols={*pareja.values(),'BO','BA','Q','T','AB','AC'}))
    if filas02[4]['BO']!=CAMPO:
        raise ValueError('Diccionario 02 no identifica el comentario homólogo')
    diferencias={}
    diferencias_subestación={}
    for id_,fila in canon['mapa C25'].items():
        a=bd[id_]
        b=filas02[fila]
        # Los libros ligeros materializan números de distintas representaciones.
        datos={k:(a.get(k),b.get(v)) for k,v in pareja.items() if a.get(k)!=b.get(v)}
        de={k:v for k,v in datos.items() if k not in ('U','V','W') or
            any(x is None for x in v) or abs(v[0]-v[1])*86400>1}
        if a['CO']!=b.get('BO'):
            de['CO']=(a['CO'],b.get('BO'))
        if 'AG' in de:
            diferencias_subestación[id_]=[str(v) for v in de.pop('AG')]
        if de:
            diferencias[id_]=de
        a.update({'EnS referencia SEC [MWh]':b.get('BA'),'Nombre barra 02':b.get('T'),
                  'Nombre paño 02':b.get('Q'),'CPPH referencia SEC [MW]':b.get('AB')})
    if diferencias:
        primer=next(iter(diferencias.items()))
        raise ValueError(f'Mapeo 02/C25 divergente: {len(diferencias)} casos; primero {primer}')
    return {'02 C25 cotejados':len(bd),'campos por C25':len(pareja)+1,'posición homóloga':'BO',
            'tolerancia comparación de hora [s]':1,
            'divergencias de subestación derivada [02A, 02]':diferencias_subestación}
