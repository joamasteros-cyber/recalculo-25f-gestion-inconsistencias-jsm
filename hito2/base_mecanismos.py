"""Materialización selectiva del plan ME sobre el corte común acreditado."""

from collections import Counter, defaultdict
from decimal import Decimal
import json
from pathlib import Path
import re

from lxml import etree as X

from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, S, bytes_xml, celdas, filas
from .base_comun import COLUMNAS, TABLA, normalizar_xml, reempaquetar
from .plan_mecanismos import VERSION, digest

CAMPOS = ('W', 'AM', 'AN')
METADATOS = dict(zip(('BF','BG','BH','BI'),
                    ('Casuística ME','Tratamiento ME','Aplicación ME','Valor anterior ME')))
INMUTABLES = {'AO','AV','AX',*COLUMNAS}


def localizar(libro):
    hoja,ruta,tabla = libro.tabla(TABLA)
    columnas = tabla.find(S+'tableColumns')
    nombres = [c.get('name') for c in columnas]
    fin = re.fullmatch(r'A4:(BE|BI)(\d+)',tabla.get('ref',''))
    if (not fin or nombres[52:57]!=['ID registro',*COLUMNAS.values()] or
        nombres[57:]!=(list(METADATOS.values()) if fin[1]=='BI' else []) or
        len(nombres)!=(61 if fin[1]=='BI' else 57) or
        any(nombres[i] != k for i,k in {22:'FECHA Y HORA NORMALIZACIÓN DE CONSUMO',
            38:'MECANISMO DE RECUPERACIÓN',
            39:'COMENTARIO DISTRIBUIDORA SOBRE MECANISMO DE RECUPERACIÓN',
            49:'ID Mecanismos'}.items())):
        raise ValueError('El esquema común y la extensión ME no coinciden')
    filtro = tabla.find(S+'autoFilter')
    if filtro is None or filtro.get('ref')!=tabla.get('ref'):
        raise ValueError('El filtro de la tabla no coincide con su rango')
    return libro.hojas[hoja],ruta,tabla,fin[1]=='BI'


def indexar(libro, doc):
    rows=filas(doc)
    registros={}
    for pos,r in rows.items():
        if pos<=4:
            continue
        c25=libro.valor(celdas(r).get('BA'))
        if not isinstance(c25,str) or c25 in registros:
            raise ValueError(f'C25 inválido o duplicado en fila {pos}')
        registros[c25]=r
    if len(registros)!=7656:
        raise ValueError('Universo de registros distinto de 7.656')
    return registros


def verificar_plan(plan, composiciones, decisiones):
    acreditadas={(q['C25'],q['ID consulta']):q for q in decisiones if q['preparación']=='Preparada'}
    por_id=defaultdict(list)
    for (_,q),v in acreditadas.items():
        por_id[q].append(v)
    for (c,campo),a in plan.items():
        if (a['C25'],a['campo'],a['versión'])!=(c,campo,VERSION) or campo not in CAMPOS:
            raise ValueError(f'Contrato físico inválido para {c}/{campo}')
        ids = a['consultas causales']
        if not ids or any(q not in por_id for q in ids):
            raise ValueError(f'Falta decisión preparada para {c}/{campo}')
        matches = [q for i in ids for q in por_id[i] if q['CLAVE']==a['CLAVE'] and q['bloque'] in a['bloques']]
        if (any('fuentes' in q and digest(q['fuentes'])!=q['huella fuentes'] for q in matches) or
            {q['ID consulta'] for q in matches} != set(ids) or
            set(a['huellas de fuente']) != {q['huella fuentes'] for q in matches} or
            set(a['IDs ME causales']) != {m for q in matches for m in q['IDs ME']}):
            raise ValueError(f'Orígenes no acreditados para {c}/{campo}')
        if campo=='AM':
            o=composiciones.get(a['CLAVE'])
            if (not o or digest({k:v for k,v in o.items() if k!='huella'})!=o['huella']
                or a['huella composición']!=o['huella'] or a['posterior']!=o['texto'] or
                o['destinos'].get(c) not in ('Bloque acreditado con efecto','Réplica de cohorte cotejada')
                or a['consultas causales']!=o['causas']):
                raise ValueError(f'Texto, versión o destino divergente para {c}/AM')
        else:
            valor=a['posterior']
            campo_q='normalizacion' if campo=='W' else 'respaldo'
            if (not all((c,q) in acreditadas and acreditadas[c,q]['dictamen'][campo_q]==valor for q in ids)
                or campo=='W' and (not isinstance(valor,Decimal) or not valor.is_finite())
                or campo=='AN' and (not isinstance(valor,str) or len(valor)>32767)):
                raise ValueError(f'Valor o sustento no válido para {c}/{campo}')
        if any(tuple(x) not in plan or x[1]!='W' for x in a['dependencias']):
            raise ValueError(f'Dependencia incompleta para {c}/{campo}')


def celda_estable(visto, esperado):
    return type(visto) is type(esperado) and visto == esperado


def historial_celda(campo, valor):
    return {'campo':campo,'tipo':type(valor).__name__,'literal':str(valor) if isinstance(valor,Decimal) else valor}


def aplicar(vigente, salida, plan, composiciones, decisiones, historial=None):
    """Aplica en una copia y reserva localmente las precondiciones incompatibles."""
    if Path(vigente).resolve()==Path(salida).resolve():
        raise ValueError('La escritura ME requiere una copia de salida')
    verificar_plan(plan,composiciones,decisiones)
    historial = {} if historial is None else historial
    por_c = defaultdict(list)
    for q in decisiones:
        if q['C25']:
            por_c[q['C25']].append(q)
    resultados = {}
    with Libro(vigente) as l:
        ruta,ruta_t,tabla,extendida=localizar(l)
        doc=l.parse(ruta)
        registros=indexar(l,doc)
        if not extendida and any(celdas(r).keys()&METADATOS.keys() for r in filas(doc).values()):
            raise ValueError('Colisión de BF:BI fuera de la tabla común')
        if {c for c,_ in plan}-registros.keys():
            raise ValueError('Destino C25 ajeno al libro')
        for c,campo in sorted(plan,key=lambda p: (p[1]=='AM',p[0],p[1])):
            a=plan[c,campo]
            r=registros[c]
            celda=celdas(r).get(campo)
            valor=l.valor(celda)
            ant=historial_celda(campo,a['anterior'])
            pos=historial_celda(campo,a['posterior'])
            pasado=historial.get((c,campo))
            motivo=''
            if celda is not None and celda.find(S+'f') is not None:
                motivo='El destino contiene una fórmula.'
            elif any(resultados[tuple(d)]['estado'] not in ('APLICADO','REAPLICACIÓN SIN CAMBIO')
                     for d in a['dependencias']):
                motivo='Una escritura horaria necesaria quedó reservada.'
            if motivo:
                estado='RESERVADA'
            elif celda_estable(valor,a['posterior']):
                estado = 'REAPLICACIÓN SIN CAMBIO' if pasado and pasado['estado'] in ('APLICADO','REAPLICACIÓN SIN CAMBIO') and (
                    pasado['anterior']==ant and pasado['posterior']==pos and pasado.get('huella acción')==digest(a)) else 'CONVERGENCIA SIN AUTORÍA'
            elif celda_estable(valor,a['anterior']):
                cambio_en(r,{campo:a['posterior']})
                estado='APLICADO'
            else:
                motivo='El valor vigente difiere del literal de entrada.'
                estado='RESERVADA'
            resultados[c,campo]={'C25':c,'campo':campo,'estado':estado,'motivo':motivo,'anterior':ant,
                                'posterior':pos,'huella acción':digest(a)}
        for c,r in registros.items():
            si=[resultados[c,k] for k in CAMPOS if (c,k) in resultados and resultados[c,k]['estado'] in ('APLICADO','REAPLICACIÓN SIN CAMBIO')]
            qs=por_c.get(c,[])
            if not si and not qs:
                continue
            reglas=sorted({q['dictamen']['regla'] for q in qs if q['dictamen']['regla']})
            if si and not qs:
                reglas=['T03 · Réplica contextual']
            curso='Automático' if si or qs and all(q['preparación']=='Preparada' for q in qs) else (
                'Insuficiente' if qs and all(q['preparación']=='Insuficiente' for q in qs) else 'Manual')
            prev=json.dumps([d['anterior'] for d in si],ensure_ascii=False,separators=(',',':')) if si else None
            if prev and len(prev)>32767:
                raise ValueError(f'El original completo de {c} excede el límite de BI')
            meta=(' | '.join(reglas) if reglas else 'Revisión de ingeniería',curso,'APLICADO' if si else 'NO APLICADO',prev)
            cambio_en(r,dict(zip(METADATOS,meta)))
        if not extendida:
            cambio_en(filas(doc)[4],METADATOS)
            cols=tabla.find(S+'tableColumns')
            comienzo=max(int(x.get('id')) for x in cols)
            for i,nombre in enumerate(METADATOS.values(),1):
                X.SubElement(cols,S+'tableColumn',id=str(comienzo+i),name=nombre)
            cols.set('count',str(len(cols)))
            for e in (tabla, tabla.find(S+'autoFilter'),doc.find(S+'dimension')):
                e.set('ref',e.get('ref').replace(':BE',':BI'))
        reempaquetar(vigente,salida,{ruta:bytes_xml(doc),ruta_t:bytes_xml(tabla)})
    return resultados


def auditar(original, salida, plan, resultados):
    """Control exhaustivo contra el OOXML, sin usar el resultado del escritor como lectura."""
    with Libro(original) as a, Libro(salida) as b:
        ruta,tab,ta,ea=localizar(a)
        rb,tb,tn,eb=localizar(b)
        assert (rb,tb)==(ruta,tab) and eb and not ea and a.partes==b.partes
        assert all(a.z.read(p)==b.z.read(p) for p in a.partes-{ruta,tab})
        tc=tn.find(S+'tableColumns')
        for c in list(tc)[57:]:
            tc.remove(c)
        tc.set('count','57')
        tn.set('ref',ta.get('ref'))
        tn.find(S+'autoFilter').set('ref',ta.find(S+'autoFilter').get('ref'))
        assert normalizar_xml(ta)==normalizar_xml(tn)
        da,db=a.parse(ruta),b.parse(ruta)
        idx_a, idx_b=indexar(a,da),indexar(b,db)
        assert list(idx_a)==list(idx_b)
        found=Counter()
        tiempos=[]
        for c,o in idx_a.items():
            prev,post=celdas(o),celdas(idx_b[c])
            for col,celda in post.items():
                if col in METADATOS:
                    continue
                old=prev.get(col)
                fue=(c,col) in plan and resultados[c,col]['estado']=='APLICADO'
                if fue:
                    assert col in CAMPOS and b.valor(celda)==plan[c,col]['posterior']
                    assert celda.find(S+'f') is None
                    found[col]+=1
                    if col=='W':
                        d=float(a.valor(prev['V']))
                        tiempos.append({'C25':c,'X cache':a.valor(prev['X']),
                          'X esperado antes':float(a.valor(old))<d,'X esperado después':float(b.valor(celda))<d})
                else:
                    assert old is not None and normalizar_xml(celda)==normalizar_xml(old),(c,col)
            assert prev.keys()<=post.keys(),c
            assert INMUTABLES.isdisjoint(k for k in CAMPOS if (c,k) in plan)
        esperados=Counter(campo for (_,campo),v in resultados.items() if v['estado']=='APLICADO')
        assert found==esperados
        return {'C25 cotejados':len(idx_a),'escrituras verificadas':dict(found),
                'diferencias en fórmulas, CO, otros ejes y soportes':0,'control X':tiempos,
                'Excel de escritorio':'Pendiente. X cacheado conserva sus valores originales.'}
