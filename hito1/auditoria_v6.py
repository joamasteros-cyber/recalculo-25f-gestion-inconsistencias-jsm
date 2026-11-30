"""Inventario de campos y dependencias, y verificación de copias recalculadas."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import posixpath
import re

from .exportacion_v6 import EDICION, ORIGINALES, abrir_json, guardar_json
from .motor_v6 import (
    BD, CALCULADAS, DEPENDENCIAS, EVENTO, MAPA, S, Libro, archivo_sha, celdas, columna,
    iguales, jvalor, snapshot,
)

UNIDADES={**dict.fromkeys('L N'.split(),'MWh'),**dict.fromkeys('P Q R S'.split(),'MW'),
          **dict.fromkeys('U V W'.split(),'fecha y hora local, serial Excel'),
          **dict.fromkeys('K M O'.split(),'número de clientes')}
FUNCIONES=re.compile(r'([\w.]+)\(')
CATALOGOS=re.compile(r'(?<![\[\w])([A-Za-z_][\w]*)\[')
HOJAS=re.compile(r"'([^']+)'!|(?<!\w)([\w]+)!")
VINCULOS_EXTERNOS=re.compile(r'\[\d+\][^!]*!')


def relacion_origen(p):
    if p=='_rels/.rels':
        return ''
    car,n=posixpath.split(p)
    return posixpath.join(posixpath.dirname(car),n.removesuffix('.rels'))


def auditar_ligera(path):
    with Libro(path) as l:
        tablas=list(l.tablas)
        relaciones_pendientes=[]
        for p in sorted(l.partes):
            if not p.endswith('.rels'):
                continue
            doc=l.parse(p)
            for x in doc:
                target=x.get('Target')
                parte=posixpath.normpath(posixpath.join(posixpath.dirname(relacion_origen(p)),target)) if not target.startswith('/') else target[1:]
                if x.get('TargetMode')=='External' or parte not in l.partes:
                    relaciones_pendientes.append((p,target))
        formulas=defaultdict(Counter)
        especies=Counter()
        tablas_usadas=Counter()
        hojas_usadas=Counter()
        errores=[]
        for h in l.hojas:
            for c in l.parse(l.hojas[h]).iter(S+'c'):
                f=c.find(S+'f')
                if f is None:
                    continue
                fun=f.text or ''
                formulas[h][columna(c)]+=1
                especies.update(FUNCIONES.findall(fun))
                tablas_usadas.update(CATALOGOS.findall(fun))
                hojas_usadas.update(a or b for a,b in HOJAS.findall(fun))
                if '#REF!' in fun or VINCULOS_EXTERNOS.search(fun):
                    errores.append((h,c.get('r'),fun))
        faltan=[*sorted(set(hojas_usadas)-set(l.hojas)),*sorted(set(tablas_usadas)-set(tablas))]
        verificar={'relaciones OOXML sin destino':relaciones_pendientes,'hojas o tablas sin referencia':faltan,
                   'referencias inválidas':errores}
        return {'comprobación':verificar,'fórmulas por hoja y columna':dict(formulas),'funciones':dict(especies),
                'tablas utilizadas':dict(tablas_usadas),'hojas utilizadas':dict(hojas_usadas),'grafo':DEPENDENCIAS}


def diccionario(motor):
    with Libro(motor) as m:
        h=snapshot(m,BD)
        out=dict(m.stream('Consolidado',fin=4))[4]
        colnames=h[4]
        primer={}
        from lxml import etree
        for hoja in (BD,'Consolidado'):
            with m.z.open(m.hojas[hoja]) as f:
                for _,r in etree.iterparse(f,tag=S+'row',huge_tree=True,no_network=True):
                    if r.get('r')=='14':
                        primer[hoja]=celdas(r)
                        break
        def excel(cs,k):
            return cs[k].findtext(S+'f') if k in cs else None
        counts=Counter((k,type(v).__name__) for n,r in h.items() if 14<=n<=7669 for k,v in r.items() if v is not None)
        return [{
            'columna':k,'encabezado':colnames[k],'tabla':'BD_Consolidado',
            'naturaleza':'Derivada protegida' if k in CALCULADAS else 'Entrada autorizable' if k in EDICION else 'Entrada protegida',
            'unidad':UNIDADES.get(k,'según encabezado original'),
            'tipos almacenados':{tipo:n for (co,tipo),n in counts.items() if co==k},
            'fórmula original de ejemplo':excel(primer[BD],k),
            'salida relacionada':MAPA.get(k),
            'encabezado salida':out.get(MAPA.get(k)),
            'fórmula ilustrativa en salida':excel(primer['Consolidado'],MAPA.get(k)),
        } for k in ORIGINALES]


def verificar_actualizaciones(copia,pre):
    with Libro(copia) as b:
        entrada=snapshot(b,BD)
        salida=snapshot(b,'Consolidado')
        s1=snapshot(b,'BD Suministradores')
        s2=snapshot(b,'Suministradores')
        revisadas=[]
        errores=[]
        for item in pre.get('altas',[]):
            n=pre['filas destino'][item['C25']]
            rb=entrada.get(n,{})
            rs=salida.get(n,{})
            if rb.get('A')!=2451 or rs.get('F')!=2451 or rb.get('B')!=EVENTO or rs.get('G')!=EVENTO:
                errores.append({'C25':item['C25'],'causa':'Falta la alta en el evento recalculado'})
            for k in ('C','D','G','H','I','J','S','U','V','W','Z','AA'):
                sal=MAPA[k]
                if not iguales(rb.get(k),rs.get(sal)):
                    errores.append({'C25':item['C25'],'campo':f'{k}/{sal}','entrada':jvalor(rb.get(k)),'salida':jvalor(rs.get(sal))})
            revisadas.append({'C25':item['C25'],'fila':n,'tipo':rb.get('I'),'EnS recalculada':jvalor(rs.get('BA'))})
        for item in pre.get('campos',[]):
            n=pre['filas destino'][item['C25']]
            k=item['campo']
            ref=MAPA.get(k)
            actual=entrada[n].get(k)
            esperado=Decimal(item['después']) if isinstance(actual,Decimal) else item['después']
            if not iguales(actual,esperado) or (ref and not iguales(actual,salida[n].get(ref))):
                errores.append({'C25':item['C25'],'campo':k,'causa':'Edición del ensayo no acreditada en entrada y salida'})
        for item in pre.get('relaciones',[]):
            hallados=[n for n,r in s1.items() if r.get('A')==2451 and r.get('N')==item['clave']]
            if len(hallados)!=1 or s2.get(hallados[0],{}).get('A')!=item['clave']:
                errores.append({'clave':item['clave'],'causa':'Salida de suministrador ausente o ambigua'})
        return {'copia recalculada sha256':archivo_sha(copia),'altas revisadas':revisadas,'diferencias':errores}


def main():
    p=ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest='accion',required=True)
    for accion,campos in (
        ('dependencias',('ligera','informe')),('diccionario',('motor','informe')),
        ('verificar-nativo',('motor','preflight','informe')),
    ):
        q=s.add_parser(accion)
        for k in campos:
            q.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    if a.accion=='dependencias':
        r=auditar_ligera(a.ligera)
        guardar_json(a.informe,r)
        if any(r['comprobación'].values()):
            raise SystemExit(2)
    elif a.accion=='diccionario':
        guardar_json(a.informe,diccionario(a.motor))
    else:
        r=verificar_actualizaciones(a.motor,abrir_json(a.preflight))
        guardar_json(a.informe,r)
        if r['diferencias']:
            raise SystemExit(2)


if __name__=='__main__':
    main()
