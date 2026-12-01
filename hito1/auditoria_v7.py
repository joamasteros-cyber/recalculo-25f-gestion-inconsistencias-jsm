"""Auditor independiente del motor exportado y de los resultados de Excel."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zipfile import BadZipFile

from lxml import etree
from openpyxl.utils.cell import range_boundaries

from .exportacion_v6 import ORIGINALES, abrir_json, expandir_compartida, guardar_json, leer_bd, valores_json
from .motor_v6 import (
    BD, CALCULADAS, MAPA, S, WB, Libro, agregar_ens, archivo_sha, celdas, comparar_motor, iguales,
    jvalor, letra, mover_fila, relaciones, snapshot,
)
from .validacion_v7 import num

RESULTADO='Consolidado'
COLUMNAS=tuple(letra(i) for i in range(1,74))
DIRECTAS={'B':'G','C':'O','D':'P','E':'R','G':'S','H':'U','I':'W','J':'X','S':'AC','T':'AH',
          'U':'AI','W':'AK','Y':'BB','AA':'BD','AL':'BN','AM':'BP','AN':'BQ','AO':'BO','AP':'BR'}
ERRORES={'#REF!','#VALUE!','#N/A','#DIV/0!','#NUM!','#NULL!','#NAME?','#SPILL!','#CALC!'}
VARIABLES_CALC=frozenset('B C D E F G H I J K L M N O P Q R S T U V W Z AA AB'.split())
POR_DEPENDENCIA=frozenset('D E B C Z AA AB AC AD AE AF AG AL AM AN AO AP AQ AR AS AT AU AV AW AX AY AZ BA BE BF BG BH BI BJ BK BL BM BS BT BU'.split())
NO_CONFORME='NO CONFORME'
CONFORME='CONFORME'
PENDIENTE='PENDIENTE POR LIMITACIÓN'


def dictamen(incompatibles,**datos):
    return {**datos,'diferencias incompatibles':incompatibles,'dictamen':NO_CONFORME if incompatibles else CONFORME}


def cotejar(motor,sec):
    d=comparar_motor(motor,sec)
    periodo_distinto=any(v[0]!=v[1] for v in d['periodo'].values())
    periodo={'BF','BG','BH','BI','BJ'}
    contexto=[v for v in d['diferencias'] if periodo_distinto and v[1] in periodo]
    gaps=[{'causa':'Salida compartida distinta','detalle':v} for v in d['diferencias'] if not periodo_distinto or v[1] not in periodo]
    for p in (motor,sec):
        with Libro(p) as w:
            exigidas=[n for n,r in w.stream(RESULTADO,cols={'F','G','BA'}) if r.get('F')==2451 and
                       (not num(r.get('BA')) or r.get('BA')<0)]
        if exigidas:
            gaps.append({'causa':'EnS de referencia inválida','filas':exigidas,'fuente':p.name})
    if len({d['filas entrada'],d['filas motor'],d['filas SEC'],7656})!=1:
        gaps.append({'causa':'Cardinalidad del 25-F incompatible'})
    if not d['multiplicidad identidad igual'] or any(not a['C25'] for a in d['mapa']):
        gaps.append({'causa':'Identidad, multiplicidad o correspondencia incompatible'})
    if set(d['EnS interno'])!=set(d['EnS SEC']) or any(not iguales(Decimal(v),Decimal(d['EnS SEC'][k])) for k,v in d['EnS interno'].items() if k in d['EnS SEC']):
        gaps.append({'causa':'Agregaciones EnS incompatibles'})
    if any(x['diferencias entrada directa'] or x['diferencias SEC a mismo índice'] for x in d['otras parejas'].values()):
        gaps.append({'causa':'Interrupciones o suministradores incompatibles'})
    return dictamen(gaps,**d,**{'motor SHA-256':archivo_sha(motor),'SEC SHA-256':archivo_sha(sec),
                                'contexto período':'BG1/BI1 pueden diferir según corte original', 'diferencias del período justificables':contexto})


def semantica(c,l):
    f=c.find(S+'f')
    if f is None:
        v=l.valor(c)
        return ('valor',v) if v is not None else None
    if f.get('t')=='shared':
        raise ValueError('Fórmula compartida requiere expansión previa de la hoja')
    return 'fórmula',f.text,f.get('t','normal'),f.get('ref','')


def filas_semanticas(libro,hoja):
    grupos={}
    previo=0
    with libro.z.open(libro.hojas[hoja]) as f:
        for _,nodo in etree.iterparse(f,tag=S+'row',huge_tree=True,no_network=True):
            r=int(nodo.get('r'))
            if r<=previo:
                raise ValueError(f'Fila OOXML duplicada o fuera de orden en {hoja}: {r}')
            previo=r
            datos={k:s for k,c in celdas(nodo).items() if (s:=semantica(expandir_compartida(c,grupos),libro)) is not None}
            if datos:
                yield r,datos
            nodo.clear()
            while nodo.getprevious() is not None:
                del nodo.getparent()[0]


def auditar_tablas(m,x,base,candidata,pre,gaps,nativo):
    perdidas=set(m.tablas)-set(x.tablas)
    extras=set(x.tablas)-set(m.tablas)
    if perdidas or extras:
        gaps.append({'causa':'Tablas faltantes o nuevas','faltan':sorted(perdidas),'sobran':sorted(extras)})
    for t,(_,_,original) in m.tablas.items():
        if t not in x.tablas:
            continue
        _,_,nuevo=x.tablas[t]
        inicial=range_boundaries(original.get('ref'))
        actual=range_boundaries(nuevo.get('ref'))
        aumento=(len(pre.get('altas',[])) if t in ('BD_Consolidado','Consolidado') else
                  len(pre.get('relaciones',[])) if t in ('BD_Suministradores','Suministradores') else 0)
        if actual!=(*inicial[:3],inicial[3]+aumento):
            gaps.append({'causa':'Fila fuera de tabla calculada/entrada o cambios de dimensiones','tabla':t,
                         'esperado':(*inicial[:3],inicial[3]+aumento),'observado':actual})
        col=lambda a:[(c.get('name'),c.findtext(S+'calculatedColumnFormula')) for c in a.find(S+'tableColumns')]
        if col(original)!=col(nuevo):
            gaps.append({'causa':'Columnas o fórmula calculada de tabla alterada','tabla':t})
    with Libro(base) as bb,Libro(candidata) as cc:
        a,antes,er1=leer_bd(bb)
        b,despues,er2=leer_bd(cc)
    if er1 or er2 or a!=b or not set(antes)<=despues.keys():
        gaps.append({'causa':'Candidata y referencia inconsistentes o con pérdidas de C25'})
    esperado=pre.get('filas destino',{})
    asignado={n:c for c,n in esperado.items()}
    if (len(asignado)!=len(esperado) or expected_c25(antes,despues)!=esperado or
        pre.get('ligera_sha256')!=archivo_sha(base) or pre.get('candidato_sha256')!=archivo_sha(candidata) or
        pre.get('motor_sha256')!=archivo_sha(Path(m.z.filename))):
        gaps.append({'causa':'Las huellas o el mapa de destino de los libros no coinciden con la autorización'})
    autorizados={(v['C25'],v['campo']):(v['antes'],v['después']) for v in pre.get('campos',[])}
    observados=set()
    original=dict(filas_semanticas(m,BD))
    salida=dict(filas_semanticas(x,BD))
    if set(salida)-set(original)!=set(esperado.values())-set(range(14,7670)):
        gaps.append({'causa':'Filas físicas nuevas fuera de las altas autorizadas'})
    for n in sorted(original.keys() | (set(esperado.values())&salida.keys())):
        viejo=original.get(n,{})
        real=salida.get(n,{})
        c=asignado.get(n)
        if set(real)-set(ORIGINALES):
            gaps.append({'causa':'Columna técnica o ajena transferida','fila':n})
        if n<=13 or n not in asignado:
            if viejo!=real:
                gaps.append({'causa':'Entrada ajena al evento modificada','fila':n})
            continue
        for k in ORIGINALES:
            x0,x1=viejo.get(k),real.get(k)
            if x0==x1 and n in original:
                continue
            if x0 and x0[0]=='fórmula':
                gaps.append({'causa':'Fórmula de entrada alterada','fila':n,'campo':k})
                continue
            val=despues.get(c)
            if not val or ((x1 or ('valor',None))[0]!='valor' and k not in CALCULADAS):
                gaps.append({'causa':'Tipo de campo de entrada inválido','fila':n,'campo':k})
                continue
            if k in CALCULADAS and n not in original:
                if not x1 or x1[0]!='fórmula':
                    gaps.append({'causa':'Fórmula de alta ausente','fila':n,'campo':k})
                continue
            y=(x1 or ('valor',None))[1]
            if y!=val.valores[k] and not (y in (None,'') and val.valores[k] in (None,'')):
                gaps.append({'causa':'Motor y candidata discrepan','fila':n,'campo':k})
            if n in original:
                x=(x0 or ('valor',None))[1]
                if autorizados.get((c,k))!=(jvalor(x),jvalor(y)):
                    gaps.append({'causa':'Edición fuera de la autorización','C25':c,'campo':k})
                observados.add((c,k))
    if observados!=autorizados.keys():
        gaps.append({'causa':'La escritura no produjo exactamente el conjunto de campos autorizado'})
    altas_pre={a['C25']:a for a in pre.get('altas',[])}
    if set(altas_pre)!=set(despues)-set(antes):
        gaps.append({'causa':'Altas de candidata y autorización no coinciden'})
    for c,ap in altas_pre.items():
        if c in despues:
            dato=despues[c]
            literales={k:v for k,v in dato.valores.items() if dato.formulas[k] is None and v is not None}
            if valores_json(literales)!=ap['valores']:
                gaps.append({'causa':'Literales de alta no coinciden con la autorización','C25':c})
    return esperado


def expected_c25(antes,despues):
    datos={c:int(c[4:]) for c in antes}
    extras=sorted(set(despues)-set(antes),key=lambda c:int(c[4:]))
    datos.update({c:7670+i for i,c in enumerate(extras)})
    return datos


def datos_resultados(m,x,mapa,pre,gaps):
    b=snapshot(m,RESULTADO)
    a=snapshot(x,RESULTADO)
    i=snapshot(x,BD)
    if len(a)!=len(b)+len(pre.get('altas',[])):
        gaps.append({'causa':'Cardinalidad física de Consolidado incompatible'})
    cambios=defaultdict(set)
    for v in pre.get('campos',[]):
        if v['C25'] in mapa:
            cambios[mapa[v['C25']]].add(v['campo'])
    directos=set(DIRECTAS.values())|{'AJ','BC','BT'}
    dependencias={n for n,k in cambios.items() if k&VARIABLES_CALC}|(a.keys()-b.keys())
    pc={z.get('D') for n in dependencias for z in (a.get(n,{}),b.get(n,{})) if z.get('D')}
    razones=Counter()
    nuevas_ens=Decimal(0)
    if any(a.get(1,{}).get(k)!=b.get(1,{}).get(k) for k in ('BG','BI')):
        gaps.append({'causa':'Parámetro de período modificado en el motor exportado'})
    for c,n in mapa.items():
        r,s,j=a.get(n,{}),b.get(n,{}),i.get(n,{})
        if r.get('F')!=2451 or r.get('G')!='EAF 089-2025':
            gaps.append({'causa':'Fila de evento falta en salida recalculada','C25':c})
        if not num(r.get('BA')) or r['BA']<0:
            gaps.append({'causa':'EnS requerida vacía, negativa o no numérica/finita','C25':c})
        elif n not in b:
            nuevas_ens+=r['BA']
        mapeo={k:j.get(i0) for i0,k in DIRECTAS.items()}
        mapeo.update({'AJ':j.get('V') or j.get('W'),'BC':j.get('Z') or 'SIN INFORMACION',
                      'BT':j.get('G') if j.get('I')=='RE' else j.get('F')})
        p=j.get('P')
        q=j.get('Q') if j.get('Q') not in (None,'') else j.get('R')
        if num(p):
            mapeo['Z']=p.quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
        if num(q):
            mapeo['AB']=q.quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
        for o,e in mapeo.items():
            real=r.get(o)
            if not iguales(e,real) and not (e in (None,'') and real in (None,'',0)):
                gaps.append({'causa':'Transformación entrada/salida incompatible','C25':c,'campo':o})
        for k in COLUMNAS:
            if isinstance(r.get(k),str) and r[k] in ERRORES and r.get(k)!=s.get(k):
                gaps.append({'causa':'Error de fórmula nuevo','C25':c,'campo':k,'error':r[k]})
            if n not in b or iguales(s.get(k),r.get(k)):
                continue
            permitido=(k in {MAPA.get(t) for t in cambios[n]} or
                       (k in POR_DEPENDENCIA and (n in dependencias or r.get('D') in pc or s.get('D') in pc)))
            if permitido:
                razones[k]+=1
            else:
                gaps.append({'causa':'Resultado de campo no intervenido sin dependencia acreditada','C25':c,'campo':k,
                             'antes':jvalor(s.get(k)),'después':jvalor(r.get(k))})
    for n in range(5,14):
        if any(not iguales(a[n].get(k),b[n].get(k)) for k in COLUMNAS):
            gaps.append({'causa':'Salida recalculada fuera del evento cambió','fila':n})
    def agregados(rows):
        evento=[r for r in rows.values() if r.get('F')==2451]
        ext=defaultdict(Decimal)
        for r in evento:
            if num(r.get('BA')):
                ext[str(r.get('BS'))]+=r['BA']
        return {**agregar_ens(evento),**{f'suministrador:{k}':str(v) for k,v in sorted(ext.items())}}
    return {'cambios derivados por campo':dict(razones),'EnS antes':agregados(b),'EnS después':agregados(a),
            'EnS nuevas filas':str(nuevas_ens)}



def formulas_de_salida(m,x,pre,gaps):
    from itertools import zip_longest
    for h,nuevas in ((RESULTADO,len(pre.get('altas',[]))),('Suministradores',len(pre.get('relaciones',[])))):
        nombres={h:('Consolidado' if h==RESULTADO else 'Suministradores')}
        fin=range_boundaries(m.tablas[nombres[h]][2].get('ref'))[3]
        ultimo=None
        for a,b in zip_longest(filas_semanticas(m,h),filas_semanticas(x,h)):
            if a:
                n,orig=a
                if n==fin:
                    ultimo={k:v for k,v in orig.items() if v[0]=='fórmula'}
            if b:
                nr,act=b
                formulas={k:v for k,v in act.items() if v[0]=='fórmula'}
            else:
                nr,formulas=None,{}
            if a and n<=fin:
                esperado={k:v for k,v in orig.items() if v[0]=='fórmula'}
                if nr!=n or esperado!=formulas:
                    gaps.append({'causa':'Fórmulas originales de salida cambiadas','hoja':h,'fila':n})
            if not a and b and fin<nr<=fin+nuevas and (not ultimo or set(ultimo)!=set(formulas)):
                gaps.append({'causa':'Fórmulas de nueva fila calculada faltantes','hoja':h,'fila':nr})

def auditar_suministro(m,x,pre,gaps,nativo):
    rel=pre.get('relaciones',[])
    tablas=('BD Suministradores','Suministradores')
    orig_ent=dict(filas_semanticas(m,tablas[0]))
    new_ent=dict(filas_semanticas(x,tablas[0]))
    if any(v!=new_ent.get(n) for n,v in orig_ent.items()):
        gaps.append({'causa':'Una entrada histórica de suministro cambió'})
    if set(new_ent)-set(orig_ent)!=set(range(4140,4140+len(rel))):
        gaps.append({'causa':'Filas físicas de suministro incompatibles'})
    for i,item in enumerate(rel,4140):
        vals=new_ent.get(i,{})
        if any(jvalor(vals.get(k,('valor',None))[1])!=v for k,v in item['valores'].items()):
            gaps.append({'causa':'Relación de suministro incompleta o no autorizada','clave':item['clave']})
    if nativo:
        b=snapshot(x,tablas[1])
        for i,item in enumerate(rel,4140):
            o=b.get(i,{})
            if o.get('A')!=item['clave'] or not num(o.get('O')) or o['O']!=1:
                gaps.append({'causa':'Relación o participación ausente en resultados','clave':item['clave']})


def partes_protegidas(m,x,pre,gaps):
    cambios=bool(pre.get('altas') or pre.get('campos'))
    partes={m.hojas[BD],WB,relaciones(WB),'[Content_Types].xml','xl/calcChain.xml'} if cambios else set()
    for key,nombres in [('altas',('BD_Consolidado','Consolidado')),('relaciones',('BD_Suministradores','Suministradores'))]:
        if pre.get(key):
            for t in nombres:
                h,p,_=m.tablas[t]
                partes|={p,m.hojas[h]}
    for n in sorted((m.partes|x.partes)-partes):
        if n not in x.partes or n not in m.partes or x.z.getinfo(n).CRC!=m.z.getinfo(n).CRC:
            gaps.append({'causa':'Parte ajena alterada','parte':n})


def auditar(motor,ref,candidata,copia,pre,recibo=None):
    gaps=[]
    resultados={}
    nativo=recibo is not None
    hashes={x:archivo_sha(p) for x,p in [('motor',motor),('referencia',ref),('candidata',candidata),('copia',copia)]}
    if pre.get('bloqueos') or pre.get('dictamen')!='CONFORME ESTRUCTURAL':
        gaps.append({'causa':'No existe preflight V7 conforme'})
    if nativo and (recibo.get('SHA-256 salida')!=hashes['copia'] or recibo.get('SHA-256 entrada')!=pre.get('salida_sha256') or
                   recibo.get('SHA-256 entrada')==hashes['copia'] or not recibo.get('Excel versión') or
                   recibo.get('método')!='Excel.CalculateFullRebuild' or recibo.get('CalculationState')!=0):
        gaps.append({'causa':'Recibo de Excel incompleto o copia con caché sin evidencia de recálculo'})
    with Libro(motor) as m,Libro(copia) as x:
        if set(m.hojas)!=set(x.hojas):
            gaps.append({'causa':'Conjunto de hojas del motor alterado'})
        mapa=auditar_tablas(m,x,ref,candidata,pre,gaps,nativo)
        auditar_suministro(m,x,pre,gaps,nativo)
        if pre.get('altas') or pre.get('relaciones') or nativo:
            formulas_de_salida(m,x,pre,gaps)
        if nativo:
            resultados=datos_resultados(m,x,mapa,pre,gaps)
        else:
            partes_protegidas(m,x,pre,gaps)
    return dictamen(gaps,**{'huellas':hashes,'estructura comprobada':True,
        'recálculo efectivo':CONFORME if nativo and not gaps else NO_CONFORME if nativo else PENDIENTE,
        'detalle resultados':resultados})


def main():
    parser=ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='acción',required=True)
    for name,args in [('comparar',('motor','sec','informe')),('auditar',('motor','referencia','candidata','copia','preflight','informe'))]:
        p=sub.add_parser(name)
        for k in args:
            p.add_argument('--'+k,type=Path,required=True)
        if name=='auditar':
            p.add_argument('--recibo-excel',type=Path)
            p.add_argument('--exigir-nativo',action='store_true')
    a=parser.parse_args()
    try:
        if a.acción=='comparar':
            r=cotejar(a.motor,a.sec)
        else:
            recibo=abrir_json(a.recibo_excel) if a.recibo_excel else None
            r=auditar(a.motor,a.referencia,a.candidata,a.copia,abrir_json(a.preflight),recibo)
            if a.exigir_nativo and recibo is None and r['dictamen']==CONFORME:
                r['dictamen']=PENDIENTE
    except (ArithmeticError,TypeError,ValueError,KeyError,OSError,BadZipFile,etree.XMLSyntaxError) as exc:
        r=dictamen([{'causa':str(exc)}])
    guardar_json(a.informe,r)
    if r['dictamen']!=CONFORME:
        raise SystemExit(2)


if __name__=='__main__':
    main()
