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


def tratamiento_individual(decisiones):
    """El curso de gestión depende de la consulta propia y sus reservas."""
    if all(q['preparación']=='Preparada' for q in decisiones):
        return 'Automático'
    if all(q['preparación']=='Insuficiente' for q in decisiones):
        return 'Insuficiente'
    return 'Manual'


def metadatos_me(decisiones, efectos, replica=False):
    reglas=sorted({q['dictamen']['regla'] for q in decisiones if q['dictamen']['regla']})
    if not reglas and decisiones:
        reglas.append('Revisión de ingeniería')
    if replica:
        reglas.append('T03 · Réplica contextual')
    prev=json.dumps([e['anterior'] for e in efectos],ensure_ascii=False,separators=(',',':')) if efectos else None
    if prev and len(prev)>32767:
        raise ValueError('El original completo excede el límite de BI')
    return (' | '.join(reglas),tratamiento_individual(decisiones),
            'APLICADO' if efectos else 'NO APLICADO',prev)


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
            consultas={q['ID consulta'] for q in qs}
            replica=(c,'AM') in resultados and any(e['campo']=='AM' for e in si) and (
                not consultas or consultas.isdisjoint(plan[c,'AM']['consultas causales']))
            meta=metadatos_me(qs,si,replica)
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


def aplicar_v2(referencia, vigente, salida, mapa, comp, decisiones, efectos_v1, plan_v1):
    """Materializa AM/BF:BI manteniendo el historial acumulado desde H2.1."""
    if Path(vigente).resolve()==Path(salida).resolve():
        raise ValueError('La materialización debe usar una salida separada')
    consultas=defaultdict(list)
    for q in decisiones:
        if q['C25']:
            consultas[q['C25']].append(q)
    dependencias=defaultdict(set)
    for (c,k),x in plan_v1.items():
        if k=='W':
            dependencias[x['CLAVE']].add(c)
    for x in comp.values():
        if digest({k:v for k,v in x.items() if k!='huella'})!=x['huella']:
            raise ValueError(f'Huella de composición alterada: {x["CLAVE"]}')
    registro={}
    efectivos=dict(efectos_v1)
    with Libro(referencia) as ref, Libro(vigente) as l:
        ruta,rt,_,ext=localizar(l)
        ruta_ref,_,_,ext_ref=localizar(ref)
        if not ext or not ext_ref or ruta!=ruta_ref:
            raise ValueError('Se requiere el esquema V1 hasta BI')
        doc=l.parse(ruta)
        nuevo=indexar(l,doc)
        base=indexar(ref,ref.parse(ruta))
        if list(nuevo)!=list(base) or not set(mapa)<=base.keys():
            raise ValueError('Cambió la cobertura o el orden C25')
        def v(libro,fila,col):
            return libro.valor(celdas(fila).get(col))
        # Cotejo exacto de la acción protegida y del primer anterior con la V1 sellada.
        for (c,k),e in efectos_v1.items():
            if e['estado']!='APLICADO' or historial_celda(k,v(ref,base[c],k))!=e['posterior']:
                raise ValueError(f'Efecto V1 no acreditado: {c}/{k}')
        for c,m in sorted(mapa.items()):
            k=m['CLAVE']
            co=comp[k]
            fila=nuevo[c]
            val=v(l,fila,'AM')
            anterior=m['AM V1']
            posterior=m['AM V2']
            if v(ref,base[c],'AM')!=anterior or c not in co['destinos'] or m['lógico V2']!=co['texto']:
                raise ValueError(f'Plan divergente en {c}/{k}')
            if posterior!=anterior and (posterior!=co['texto'] or not isinstance(posterior,str)
                                      or len(posterior)>32767 or m['destino V2'] not in
                                      ('Réplica pertinente','Efecto propio acreditado')):
                raise ValueError(f'Efecto AM no autorizado en {c}')
            alguno_protegido=any(not celda_estable(v(l,fila,campo),v(ref,base[c],campo)) for campo in ('W','AN'))
            causa=''
            if not celda_estable(val,anterior) and not celda_estable(val,posterior):
                causa='Edición concurrente AM. Se conserva el literal y su metadato.'
            elif alguno_protegido:
                causa='Edición concurrente W/AN. Se conserva el caso y se reserva su efecto dependiente.'
            elif posterior!=anterior:
                if any(not celda_estable(v(l,nuevo[d],'W'),v(ref,base[d],'W')) for d in dependencias[k]):
                    causa='Cambió una W certificada del comentario conjunto. Se conserva el literal vigente.'
            qs=consultas[c]
            copia=efectivos.get((c,'AM'))
            if not causa:
                if posterior!=m['original H2.1']:
                    if copia:
                        efectos_me={**copia,'posterior':historial_celda('AM',posterior)}
                    else:
                        efectos_me={'C25':c,'campo':'AM','estado':'APLICADO','motivo':m['fundamento'],
                                  'anterior':historial_celda('AM',m['original H2.1']),
                                  'posterior':historial_celda('AM',posterior),'huella acción':co['huella']}
                    if copia or not celda_estable(val,posterior):
                        efectivos[c,'AM']=efectos_me
                    else:
                        causa='Convergencia sin autoría. Se conserva sin atribuir aplicación.'
                else:
                    efectivos.pop((c,'AM'),None)
            efectivos_c=[efectivos[c,x] for x in CAMPOS if (c,x) in efectivos]
            edición={}
            if not causa and (qs or efectivos_c):
                propias={q['ID consulta'] for q in qs}
                causal=set(plan_v1.get((c,'AM'),{}).get('consultas causales',[]))
                réplica=(c,'AM') in efectivos and (m['destino V2']=='Réplica pertinente' or propias.isdisjoint(causal))
                edición=dict(zip(METADATOS,metadatos_me(qs,efectivos_c,réplica)))
                actuales={x:v(l,fila,x) for x in METADATOS}
                espera={x:v(ref,base[c],x) for x in METADATOS}
                if any(actuales[x] not in (espera[x],edición[x]) for x in METADATOS):
                    causa='Edición concurrente BF:BI. Se conserva la fila.'
            if causa:
                if copia:
                    efectivos[c,'AM']=copia
                else:
                    efectivos.pop((c,'AM'),None)
                registro[c]={'estado':'Reserva localizada','motivo':causa,'AM vigente':val}
                continue
            if not celda_estable(val,posterior):
                edición['AM']=posterior
            cambios={x:{'anterior':v(l,fila,x),'posterior':y} for x,y in edición.items()
                     if not celda_estable(v(l,fila,x),y)}
            if cambios:
                cambio_en(fila,{x:a['posterior'] for x,a in cambios.items()})
                registro[c]={'estado':'Actualizado','celdas':cambios}
        reempaquetar(vigente,salida,{ruta:bytes_xml(doc)})
    return registro,efectivos
