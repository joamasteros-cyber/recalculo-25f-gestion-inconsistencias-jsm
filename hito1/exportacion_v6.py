"""Preflight por C25 y exportación transaccional sobre una copia del motor."""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree as X
from openpyxl.formula.translate import Translator
from openpyxl.utils.cell import range_boundaries

from .motor_v6 import (
    BD, CALCULADAS, EVENTO, IDS, SCHEMA, S, WB, Libro, archivo_sha, asociaciones,
    bytes_xml, c25, celdas, col, columna, comparar_motor, extraer_ligera, filas,
    filtro_tabla, formula_en, jvalor, letra, literal, mover_fila, relaciones,
    snapshot,
)

ORIGINALES=tuple(letra(i) for i in range(1,48))
EDICION=frozenset('K L M N O P Q R S T U V W Y Z AA AB AL AM AN AO AP'.split())
COMENTARIOS=frozenset(('AN','AO','AP'))
NUMERICOS=frozenset('C D F G H J K L M N O P Q R S U V W'.split())
IDENTIDAD=('B','C','D','F','G','H','I','J','U','W','Z')
RELACION=('D','F','G','H')
TABLAS=(('BD_Consolidado','Consolidado'),('BD_Suministradores','Suministradores'))
ID_RE=re.compile(r'C25-[0-9]{4,9}\Z')


def guardar_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=jvalor)+'\n',encoding='utf-8')


def abrir_json(path):
    def claves_unicas(pares):
        datos={}
        for k,v in pares:
            if k in datos:
                raise ValueError(f'Propiedad JSON repetida: {k}')
            datos[k]=v
        return datos
    return json.loads(path.read_text(encoding='utf-8'),parse_float=Decimal,object_pairs_hook=claves_unicas)


def precinto(motor,light,puente,contrato,specs):
    ids=asociaciones(puente)
    guardar_json(specs,extraer_ligera(motor,light,ids))
    guardar_json(contrato,{
        'esquema':SCHEMA,'motor_sha256':archivo_sha(motor),'ligera_sha256':archivo_sha(light),
        'puente_sha256':archivo_sha(puente),'filas':{c25(n):n for n in range(14,7670)},
        'primera_alta':7670,'campos de edición':sorted(EDICION),
    })



def expandir_compartida(c,grupos):
    f=c.find(S+'f')
    if f is None or f.get('t')!='shared':
        return c
    indice=f.get('si')
    if indice is None:
        raise ValueError('Fórmula compartida sin identificador')
    pos=c.get('r')
    if f.text:
        if indice in grupos or not f.get('ref'):
            raise ValueError('Ancla compartida repetida o sin rango')
        grupos[indice]=(pos,f.text,range_boundaries(f.get('ref')))
    if indice not in grupos:
        raise ValueError('Fórmula compartida sin ancla previa')
    origen,formula,(x1,y1,x2,y2)=grupos[indice]
    k=col(columna(c))
    n=int(re.search(r'\d+$',pos)[0])
    if not (x1<=k<=x2 and y1<=n<=y2):
        raise ValueError('Fórmula compartida fuera de su rango')
    copia=deepcopy(c)
    ff=copia.find(S+'f')
    ff.attrib.clear()
    ff.text=Translator('='+formula,origin=origen).translate_formula(pos)[1:]
    return copia

def formula_canonica(c,ref):
    if c is None or c.find(S+'f') is None:
        return None
    x=deepcopy(c)
    n=int(re.search(r'\d+$',x.get('r'))[0])
    formula_en(x,n,ref)
    f=x.find(S+'f')
    if f.get('t')=='shared':
        raise ValueError('Fórmula compartida sin expansión acreditada')
    return f.text,tuple(sorted(f.attrib.items()))


@dataclass
class Entrada:
    fila: int
    valores: dict
    formulas: dict
    comunes: tuple


AUX_CO = ('Casuística CO', 'Tratamiento CO', 'Aplicación CO', 'Valor anterior CO')
AUX_ME_V3 = ('Casuística ME', 'Tratamiento ME', 'Aplicación ME',
             'Normalización anterior ME', 'Comentario anterior ME')


def esquema_exportable(esquema):
    """Proyecta únicamente las extensiones auxiliares reconocidas del corte."""
    hoja, inicio, fin, columnas = esquema
    auxiliares = {'BE': AUX_CO, 'BJ': AUX_CO + AUX_ME_V3}
    if fin in auxiliares and columnas[53:] == tuple((n, None) for n in auxiliares[fin]):
        return hoja, inicio, 'BA', columnas[:53]
    return esquema


def leer_bd(l):
    hoja,_,t=l.tablas['BD_Consolidado']
    cols=t.find(S+'tableColumns')
    esquema=(hoja,t.get('ref').split(':')[0],t.get('ref').split(':')[-1].rstrip('0123456789'),
             tuple((e.get('name'),e.findtext(S+'calculatedColumnFormula')) for e in cols))
    fin=int(re.search(r'\d+$',t.get('ref'))[0])
    errores=[]
    datos={}
    vistos_n=set()
    grupos={}
    previo=0
    for row in l.parse(l.hojas[hoja]).find(S+'sheetData'):
        n=int(row.get('r'))
        if n<=previo:
            errores.append({'fila':n,'causa':'Fila física duplicada o fuera de orden'})
        previo=n
        if n<=4:
            continue
        cs=list(row.iterchildren(S+'c'))
        if len({columna(v) for v in cs})!=len(cs) or any(v.get('r')!=f'{columna(v)}{n}' for v in cs):
            errores.append({'fila':n,'causa':'Coordenada de celda repetida o inválida'})
        c={columna(v):expandir_compartida(v,grupos) for v in cs}
        id_c=l.valor(c.get('BA'))
        valor={k:l.valor(c.get(k)) for k in ORIGINALES}
        if n>fin and id_c is None and all(v is None for v in valor.values()):
            continue
        if n>fin:
            errores.append({'fila':n,'causa':'Datos fuera de la tabla'})
        vistos_n.add(n)
        if not isinstance(id_c,str) or not ID_RE.fullmatch(id_c) or c['BA'].find(S+'f') is not None or id_c!=c25(int(id_c[4:])):
            errores.append({'fila':n,'causa':'C25 ausente o no literal/canónico'})
            continue
        if id_c in datos:
            errores.append({'fila':n,'C25':id_c,'causa':'C25 duplicado'})
            continue
        if any(c[k].find(S+'f') is not None for k in IDS_COL if k in c):
            errores.append({'fila':n,'C25':id_c,'causa':'ID de gestión no literal'})
        datos[id_c]=Entrada(n,valor,{
            k:formula_canonica(c.get(k),int(id_c[4:])) for k in ORIGINALES
        },tuple(l.valor(c.get(k)) for k in IDS_COL))
    if vistos_n!=set(range(5,fin+1)):
        errores.append({'causa':'Rango de la tabla y filas físicas no coinciden'})
    return esquema,datos,errores


IDS_COL=tuple(letra(i) for i in range(48,53))


def proyeccion(l,h):
    if h not in l.hojas:
        return None
    tables=tuple(sorted((t,e.get('ref'),tuple(
        (c.get('name'),c.findtext(S+'calculatedColumnFormula')) for c in e.find(S+'tableColumns')
    )) for t,(nombre,_,e) in l.tablas.items() if nombre==h))
    rows=[]
    for n,r in filas(l.parse(l.hojas[h])).items():
        for c in r:
            f=c.find(S+'f')
            v=l.valor(c) if f is None else (f.text,tuple(sorted(f.attrib.items())))
            if v is not None:
                rows.append((c.get('r'),v))
    return tables,rows


def clave(v,suministro=False):
    d,f,g,h=tuple(v.get(k) for k in RELACION) if suministro else (
        v.get('F'),v.get('H'),v.get('I'),v.get('J')
    )
    if any(x is None for x in (d,f,g,h)):
        return None
    try:
        return f'B{int(d):04d}C{int(f):04d}{g}{int(h):08d}2451'
    except (ValueError,TypeError):
        return None


def identidad(v):
    return tuple(v.get(k) for k in IDENTIDAD)


def valores_json(v):
    return {k:jvalor(value) for k,value in v.items()}


def normalizar(v,k):
    if k in NUMERICOS and v is not None:
        try:
            return Decimal(v)
        except (ValueError,InvalidOperation,TypeError):
            return v
    return v


def error_registro(v,alta,campos):
    if not alta and not (set(campos)&NUMERICOS):
        return None
    for k in NUMERICOS.intersection(v if alta else campos):
        no_aplica=(alta and v['I']=='LD' and k=='S' and v[k]=='NO APLICA')
        if v[k] not in (None,'') and not no_aplica and (not isinstance(v[k],Decimal) or not v[k].is_finite()):
            return f'{k} debe ser numérico finito en unidad original'
    tiempos=[v[k] for k in ('U','V','W') if v[k] is not None]
    if tiempos and (min(tiempos)<Decimal(45000) or max(tiempos)>Decimal(47000)):
        return 'Fecha fuera del rango Excel del evento y su período de recuperación'
    if alta and (not all(v[k] not in (None,'') for k in ('B','C','D','E','F','G','H','I','J','S','U','V','W','Z','AA','AM')) or
                 v['B']!=EVENTO or v['I'] not in ('RE','LD')):
        return 'Alta incompleta o fuera del evento/segmento permitido'
    if alta and (v['I']=='RE' and (v['Q'] is None and v['R'] is None) or v['I']=='LD' and v['P'] is None):
        return 'Falta potencia/CPPH según tipo de cliente'
    if alta or 'W' in campos or 'U' in campos or 'V' in campos:
        if not all(isinstance(v[k],Decimal) for k in ('U','V','W')) or v['V']<v['U'] or v['W']<v['U']:
            return 'Inicio, disponibilidad y normalización requieren fechas válidas y evidencia temporal'
    if alta or 'S' in campos:
        if isinstance(v['S'],Decimal) and v['S']<0:
            return 'Pérdida de consumo negativa'
    return None


@dataclass
class Resultado:
    prueba: dict
    cambios: dict=field(default_factory=dict)
    altas: dict=field(default_factory=dict)
    suministros: dict=field(default_factory=dict)

    @property
    def aprobado(self):
        return not self.prueba['bloqueos']


def permisos(plan,nombre,llave,errores):
    items={}
    for e in plan.get(nombre,[]):
        k=tuple(e.get(x) for x in llave)
        if k in items or not all(k) or not str(e.get('evidencia','')).strip():
            errores.append({'clave':k,'causa':f'Plan {nombre} ambiguo o sin evidencia'})
        items[k]=e
    return items


def preflight(motor,ref,candidato,contrato,plan,reglas=None):
    prueba={'esquema':SCHEMA,'bloqueos':[],'campos':[],'altas':[],'relaciones':[]}
    f=Resultado(prueba)
    errores=prueba['bloqueos']
    def bloquear(causa,**datos):
        errores.append({'causa':causa,**datos})
    check={'motor_sha256':archivo_sha(motor),'ligera_sha256':archivo_sha(ref)}
    prueba.update(check)
    prueba['candidato_sha256']=archivo_sha(candidato)
    if contrato.get('esquema')!=SCHEMA or any(contrato.get(k)!=v for k,v in check.items()):
        bloquear('Versión o hash de referencia incompatible')
        return f
    if contrato.get('filas')!={c25(n):n for n in range(14,7670)} or contrato.get('primera_alta')!=7670:
        bloquear('Mapa C25 de origen incompatible')
        return f
    pc=permisos(plan,'ediciones',('C25','campo'),errores)
    pa=permisos(plan,'altas',('C25',),errores)
    ps=permisos(plan,'suministradores',('clave',),errores)
    if (pc or pa or ps) and (plan.get('esquema')!=SCHEMA or plan.get('ligera_sha256')!=check['ligera_sha256']):
        bloquear('El plan no está vinculado a la versión de esquema y referencia')
    with Libro(ref) as a, Libro(candidato) as b:
        ea,aa,x=leer_bd(a)
        eb,bb,y=leer_bd(b)
        errores.extend(x+y)
        ea, eb = esquema_exportable(ea), esquema_exportable(eb)
        if ea!=eb or tuple(c[0] for c in ea[-1][-6:])!=IDS:
            bloquear('Esquema de tabla incompatible')
        if set(a.hojas)!=set(b.hojas) or set(a.tablas)!=set(b.tablas):
            bloquear('Cambio en la estructura de hojas o tablas')
        if any('externalLink' in p or p=='xl/connections.xml' for p in b.partes):
            bloquear('Vínculo externo o conexión no autorizada')
        if any(proyeccion(a,h)!=proyeccion(b,h) for h in a.hojas if h!=BD):
            bloquear('Soporte protegido modificado')
        if set(aa)!=set(contrato['filas']):
            bloquear('La referencia no contiene el universo del contrato')
        faltan=sorted(set(aa)-set(bb))
        if faltan:
            bloquear('Registros de origen ausentes; posibles sustituciones de C25',C25=faltan)
        for id_c in sorted(set(aa)&set(bb)):
            e,n=aa[id_c],bb[id_c]
            if e.formulas!=n.formulas:
                bloquear('Fórmula protegida alterada',C25=id_c)
            if e.comunes!=n.comunes:
                bloquear('ID común modificado',C25=id_c)
            cambio={}
            for k in ORIGINALES:
                if e.formulas[k] is not None or e.valores[k]==n.valores[k]:
                    continue
                p=pc.pop((id_c,k),None)
                causa=None
                if k not in EDICION and not (reglas and reglas.identidad_autorizable(id_c,k)):
                    causa='Campo de identidad o cálculo protegido'
                elif not p or e.valores[k]!=normalizar(p.get('antes'),k) or n.valores[k]!=normalizar(p.get('después'),k):
                    causa='Edición sin aprobación exacta para C25, campo y valores'
                elif reglas and (motivo:=reglas.validar_campo(id_c,k,e,n,p)):
                    causa=motivo
                elif not reglas and k in COMENTARIOS and not validar_clausula(e.valores[k],n.valores[k],p):
                    causa='La edición no conserva cláusulas protegidas o excede el reemplazo autorizado'
                if causa:
                    bloquear(causa,C25=id_c,campo=k)
                cambio[k]=n.valores[k]
                prueba['campos'].append({'C25':id_c,'campo':k,'antes':jvalor(e.valores[k]),'después':jvalor(n.valores[k]),
                    'ID común':[s for s in e.comunes if s],'evidencia':p.get('evidencia') if p else None,
                    'resultado':'bloqueado' if causa else 'preflight de campo conforme'})
            if cambio:
                f.cambios[id_c]=cambio
                err=error_registro(n.valores,False,cambio)
                if err:
                    bloquear(err,C25=id_c)
        llaves={}
        for r in snapshot(a,'BD Suministradores',{'A','D','E','F','G','H','N'}).values():
            if r.get('A')==2451 and r.get('N'):
                llaves.setdefault(r['N'],set()).add(r.get('E'))
        dic={r.get('F') for r in snapshot(a,'Diccionarios',{'F','G','H'}).values() if r.get('F')}
        balance_ld={(r.get('D'),r.get('B')) for r in snapshot(a,'Diccionario LD',{'B','D'}).values()}
        bdit=tuple(snapshot(a,'BDIT',{'E','Q','AC'}).values())
        bdit_keys={k:{r.get(k) for r in bdit} for k in ('E','Q','AC')}
        puntos={(v.get('C'),v.get('D'),v.get('E'),v.get('F'),v.get('G'))
                for v in snapshot(a,'Puntos',{'C','D','E','F','G','N'}).values() if v.get('N') not in (None,'NO ESTA')}
        episodios={r.get('B') for r in snapshot(a,'Interrupciones',{'A','B'}).values() if r.get('A')==EVENTO}
        identidades=Counter(identidad(x.valores) for x in aa.values())
        altas=sorted(set(bb)-set(aa),key=lambda i:int(i[4:]))
        if altas!=[c25(contrato['primera_alta']+i) for i in range(len(altas))]:
            bloquear('Altas fuera de correlativos reservados consecutivos')
        plantilla=next(iter(aa.values()))
        for id_c in altas:
            n=bb[id_c]
            v=n.valores
            ap=pa.pop((id_c,),None)
            campos={k:x for k,x in v.items() if n.formulas[k] is None and x is not None}
            if not ap or ap.get('valores')!=valores_json(campos) or ap.get('ID común',[])!=[x for x in n.comunes if x]:
                bloquear('Alta no aprobada con sus valores y alcance exactos',C25=id_c)
            if any((f1 is None)!=(n.formulas[k] is None) for k,f1 in plantilla.formulas.items()):
                bloquear('Fórmulas derivadas incompletas en alta',C25=id_c)
            for k in CALCULADAS:
                ref_f=plantilla.formulas[k]
                formula=n.formulas[k]
                if ref_f and formula and k not in ('A','AR','AK') and formula!=ref_f:
                    bloquear('Fórmula de alta incompatible',C25=id_c,campo=k)
                if k in ('A','AR','AK') and formula:
                    ref_n=int(next(iter(aa))[4:])
                    probe=X.Element(S+'c',r=f'{k}{ref_n}')
                    child=X.SubElement(probe,S+'f',dict(ref_f[1]))
                    child.text=ref_f[0]
                    if formula_canonica(probe,int(id_c[4:]))!=formula:
                        bloquear('Fórmula relativa de alta incompatible',C25=id_c,campo=k)
            err=error_registro(v,True,campos)
            if err:
                bloquear(err,C25=id_c)
            if v.get('C') not in episodios:
                bloquear('Episodio fuera del catálogo congelado',C25=id_c)
            if identidad(v) in identidades:
                bloquear('Posible duplicidad sustantiva; verificar registro y episodio',C25=id_c)
            identidades[identidad(v)]+=1
            if not all(v.get(k) is not None and v.get(k) in bdit_keys[b] for k,b in (('D','Q'),('G','AC'),('H','E'))):
                bloquear('Paño/barra/coordinado no acreditados en BDIT',C25=id_c)
            if tuple(v.get(k) for k in ('F','G','H','I','J')) not in puntos:
                bloquear('Nueva relación requiere homologación aprobada de Puntos',C25=id_c)
            key=clave(v)
            if v['I']=='LD' and v.get('G') not in llaves.get(key,set()):
                supply=ps.pop((key,),None)
                if supply:
                    raw=supply.get('valores',{})
                    nv=dict(raw)
                    for k2 in ('D','E','F','H','J'):
                        nv[k2]=normalizar(raw.get(k2),'J')
                    valido=(set(raw)==set('BCDEFGHIJ') and (nv['D'],nv['E'],nv['F'],nv['G'],nv['H'])==
                            tuple(v[k3] for k3 in ('F','G','H','I','J')) and nv['B']==EVENTO and nv['I'] in dic and
                            isinstance(nv['J'],Decimal) and nv['J'].is_finite() and 0<nv['J']<=1 and
                            (nv['D'],nv['C']) in balance_ld and key not in llaves)
                    if valido:
                        f.suministros[key]=nv
                        llaves[key]={v['G']}
                        prueba['relaciones'].append({'C25':id_c,'clave':key,'evidencia':supply['evidencia'],'valores':raw})
                    else:
                        bloquear('Suministrador aprobado incompleto, ambiguo o incompatible',C25=id_c,clave=key)
                else:
                    bloquear('Falta relación de suministrador aprobada',C25=id_c,clave=key)
            f.altas[id_c]=campos
            prueba['altas'].append({'C25':id_c,'ID común':[x for x in n.comunes if x],'valores':valores_json(campos),
                'evidencia':ap.get('evidencia') if ap else None,'relación':key if v['I']=='LD' else 'No aplica a RE'})
    if reglas:
        reglas.validar_lote(aa,bb,f,plan,bloquear)
    if pc or pa or ps:
        bloquear('Aprobaciones sin cambio, alta o relación correspondiente',claves=list(pc)+list(pa)+list(ps))
    prueba['originales']=len(aa)
    prueba['intactos']=len(set(aa)&set(bb))-len(f.cambios)
    prueba['reordenados']=sum(r.fila!=bb[k].fila for k,r in aa.items() if k in bb)
    prueba['filas destino']={**contrato['filas'],**{k:7670+i for i,k in enumerate(f.altas)}}
    return f


def validar_clausula(antes,despues,plan):
    if not isinstance(despues,str) or not despues.strip():
        return False
    fuente='' if antes is None else antes
    if not isinstance(fuente,str):
        return False
    if not fuente:
        return plan.get('cláusula nueva')==despues
    texto=plan.get('cláusula original')
    protegido=plan.get('cláusulas protegidas',[])
    nuevo=plan.get('cláusula nueva')
    return (isinstance(texto,str) and bool(texto) and isinstance(nuevo,str) and fuente.count(texto)==1 and
            all(isinstance(x,str) and x and fuente.count(x)==despues.count(x) and x in fuente for x in protegido) and
            fuente.replace(texto,nuevo,1)==despues)


def cambio_en(r,campos):
    c=celdas(r)
    for k,v in campos.items():
        if k not in c:
            c[k]=X.Element(S+'c',r=f'{k}{r.get("r")}')
            pos=next((i for i,x in enumerate(r) if col(columna(x))>col(k)),len(r))
            r.insert(pos,c[k])
        literal(c[k],v)


def fila_nueva(r,n,campos,entrada):
    x=deepcopy(r)
    mover_fila(x,n,general=True,limpiar=True)
    if entrada:
        for c in x:
            if c.find(S+'f') is None:
                literal(c,None)
        cambio_en(x,campos)
    return x


def ampliar_rangos(original, old, new):
    match=re.search(rb'<dimension ref="([^"]+)"/>',original[:10000])
    if match:
        actual=match[1]
        distinto=re.sub(rb'(?<=[A-Z])'+str(old).encode()+rb'$',str(new).encode(),actual)
        if actual!=distinto:
            original=original.replace(match[0],match[0].replace(actual,distinto),1)
    return original


def extender_limpio(raw,old,altas):
    inicio=raw.index(f'<row r="{old}" '.encode())
    fin=raw.index(b'</row>',inicio)+len(b'</row>')
    additions=b''.join(X.tostring(r,encoding='UTF-8',with_tail=False) for r in altas)
    resto=raw[fin:]
    for n in range(old+1,old+len(altas)+1):
        patron=rb'<row\b[^>]*\br="'+str(n).encode()+rb'"[^>]*(?:/>|>.*?</row>)'
        coincidencia=re.search(patron,resto,re.DOTALL)
        if coincidencia:
            if re.search(rb'<(?:f|v|is)(?:[\s/>])',coincidencia[0]):
                raise ValueError(f'El alta ocuparía la fila auxiliar con datos {n}')
            resto=resto[:coincidencia.start()]+resto[coincidencia.end():]
    return ampliar_rangos(raw[:fin]+additions+resto,old,old+len(altas))


def plantilla_salida(m,h,old):
    with m.z.open(m.hojas[h]) as f:
        for _,r in X.iterparse(f,tag=S+'row',huge_tree=True,no_network=True):
            if int(r.get('r'))==old:
                return deepcopy(r)
            r.clear()
            while r.getprevious() is not None:
                del r.getparent()[0]
    raise ValueError(f'No se encuentra la fila modelo de {h}')


def escribir_copia(motor,salida,result):
    if not result.aprobado:
        raise ValueError('Preflight bloqueado')
    if salida.exists() or salida.resolve()==motor.resolve():
        raise FileExistsError(f'La salida debe ser una ruta nueva: {salida}')
    if archivo_sha(motor)!=result.prueba['motor_sha256']:
        raise ValueError('El motor cambió después del preflight')
    with tempfile.NamedTemporaryFile(dir=salida.parent,prefix='.hito1-v6-',delete=False) as tf:
        temporal=Path(tf.name)
    try:
        if not (result.cambios or result.altas or result.suministros):
            shutil.copyfile(motor,temporal)
        else:
            exportar_cambios(motor,temporal,result)
        # link crea la salida exclusivamente aunque aparezca otro archivo entre comprobaciones.
        os.link(temporal,salida)
    finally:
        temporal.unlink(missing_ok=True)
    result.prueba['salida_sha256']=archivo_sha(salida)


def exportar_cambios(motor,salida,result):
    with Libro(motor) as m, ZipFile(salida,'w',ZIP_DEFLATED) as z:
        parts={}
        for (ti,to),altas in zip(TABLAS,(result.altas,result.suministros.values())):
            hi,pi,t=m.tabla(ti)
            ho,po,t2=m.tabla(to)
            it=m.parse(m.hojas[hi])
            it_rows=filas(it)
            cambios=result.cambios if hi==BD else {}
            if not altas and not cambios:
                continue
            for clave_c,campos in cambios.items():
                cambio_en(it_rows[result.prueba['filas destino'][clave_c]],campos)
            if altas:
                alt=list(altas.values() if isinstance(altas,dict) else altas)
                old=int(re.search(r'\d+$',t.get('ref'))[0])
                old2=int(re.search(r'\d+$',t2.get('ref'))[0])
                if old!=old2:
                    raise ValueError('Las tablas de entrada/salida no tienen alineación posicional')
                for n in range(old+1,old+len(alt)+1):
                    preexistente=it_rows.get(n)
                    if preexistente is not None:
                        if any(c.find(S+'f') is not None or m.valor(c) not in (None,'') for c in preexistente):
                            raise ValueError(f'El alta ocuparía la fila auxiliar con datos {n} de {hi}')
                        preexistente.getparent().remove(preexistente)
                tabla_out=plantilla_salida(m,ho,old)
                rows_out=[]
                anterior=it_rows[old]
                for i,campos in enumerate(alt,1):
                    nuevo=fila_nueva(it_rows[old],old+i,campos,True)
                    anterior.addnext(nuevo)
                    anterior=nuevo
                    rows_out.append(fila_nueva(tabla_out,old+i,{},False))
                if it.find(S+'dimension') is not None:
                    e=it.find(S+'dimension')
                    lim=re.search(r'\d+$',e.get('ref'))
                    if int(lim[0])<=old:
                        e.set('ref',e.get('ref')[:lim.start()]+str(old+len(alt)))
                val=it.find(S+'dataValidations')
                if val is not None:
                    for e in val:
                        if e.findtext(S+'formula1')=='"LT,LD,RE"' or e.findtext(S+'formula1')=='"NO,SI"':
                            k=e.get('sqref')[0]
                            e.set('sqref',e.get('sqref')+f' {k}{old+1}:{k}{old+len(alt)}')
                for f,p in ((t,pi),(t2,po)):
                    filtro_tabla(f,re.sub(r'\d+$',str(old+len(alt)),f.get('ref')))
                    parts[p]=bytes_xml(f)
                parts[m.hojas[ho]]=extender_limpio(m.z.read(m.hojas[ho]),old,rows_out)
            parts[m.hojas[hi]]=bytes_xml(it)
        calc=m.w.find(S+'calcPr')
        if calc is None:
            calc=X.SubElement(m.w,S+'calcPr')
        calc.set('fullCalcOnLoad','1')
        calc.set('forceFullCalc','1')
        parts[WB]=bytes_xml(m.w)
        rel=m.parse(relaciones(WB))
        ct=m.parse('[Content_Types].xml')
        for root in (rel,ct):
            for e in list(root):
                if 'calcChain' in str(dict(e.attrib)):
                    root.remove(e)
        parts[relaciones(WB)]=bytes_xml(rel)
        parts['[Content_Types].xml']=bytes_xml(ct)
        for entry in m.z.infolist():
            if entry.filename=='xl/calcChain.xml':
                continue
            with z.open(entry.filename,'w') as out:
                if entry.filename in parts:
                    out.write(parts[entry.filename])
                else:
                    with m.z.open(entry) as source:
                        shutil.copyfileobj(source,out)


def principal():
    parser=ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='acción',required=True)
    extract=sub.add_parser('extraer')
    for n in ('motor','ligera','puente','contrato','dependencias'):
        extract.add_argument('--'+n,required=True,type=Path)
    cmp=sub.add_parser('comparar')
    for n in ('motor','sec','informe'):
        cmp.add_argument('--'+n,required=True,type=Path)
    for action in ('preflight','exportar'):
        pp=sub.add_parser(action)
        for n in ('motor','referencia','candidata','contrato','informe'):
            pp.add_argument('--'+n,required=True,type=Path)
        pp.add_argument('--plan',type=Path)
        if action=='exportar':
            pp.add_argument('--salida',required=True,type=Path)
    args=parser.parse_args()
    if args.acción=='extraer':
        for p in (args.ligera,args.contrato,args.dependencias):
            if p.exists():
                parser.error(f'La salida ya existe: {p}')
        precinto(args.motor,args.ligera,args.puente,args.contrato,args.dependencias)
        return
    if args.acción=='comparar':
        guardar_json(args.informe,comparar_motor(args.motor,args.sec))
        return
    try:
        r=preflight(args.motor,args.referencia,args.candidata,abrir_json(args.contrato),abrir_json(args.plan) if args.plan else {})
        if args.acción=='exportar' and r.aprobado:
            escribir_copia(args.motor,args.salida,r)
    except (ValueError,KeyError,TypeError) as e:
        guardar_json(args.informe,{'bloqueos':[{'causa':str(e)}]})
        raise SystemExit(2) from e
    guardar_json(args.informe,r.prueba)
    if not r.aprobado:
        raise SystemExit(2)


if __name__=='__main__':
    principal()
