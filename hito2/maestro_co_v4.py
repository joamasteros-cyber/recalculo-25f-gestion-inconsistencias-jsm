"""Preservación del maestro común y prosa visible por ficha."""
from collections import defaultdict
from copy import deepcopy
from io import BytesIO
import re
from textwrap import wrap
from zipfile import ZipFile

from lxml import etree as X
from openpyxl import Workbook, load_workbook

from hito1.exportacion_v6 import cambio_en
from hito1.gestion_v821 import ENVOLTURA, verificar_navegacion
from hito1.motor_v6 import Libro, REL, S, bytes_xml, celdas, filas
from .base_co_v4 import empaquetar
from .comentarios_co import lista
from .libros_co import CATALOGO, EVIDENCIA, REGLAS, VARIANTES


def conciliar_maestros(git,vigente):
    """Reconoce la representación defectuosa de transporte sin descartar ediciones."""
    a,b=load_workbook(git),load_workbook(vigente)
    try:
        if a.sheetnames!=b.sheetnames:
            raise ValueError('Inventario divergente del maestro común')
        textos=0
        humanos=[]
        links=0
        for ha,hb in zip(a,b):
            if (ha.max_row,ha.max_column)!=(hb.max_row,hb.max_column):
                raise ValueError(f'Estructura divergente: {ha.title}')
            for xs,ys in zip(ha.iter_rows(),hb.iter_rows()):
                for c,d in zip(xs,ys):
                    if d.hyperlink and d.hyperlink.target=='about:blank':
                        links+=1
                    iguales=c.value==d.value or (c.data_type==d.data_type=='f' and c.value.casefold()==d.value.casefold())
                    if not iguales:
                        if ha.title=='Comunas' and d.column==7 and isinstance(d.value,str) and re.fullmatch(r'#gid=\d+',d.value):
                            textos+=1
                        else:
                            humanos.append((ha.title,d.coordinate))
                    text=lambda ce: ENVOLTURA.sub('',ce.comment.text) if ce.comment else None
                    if text(c)!=text(d):
                        humanos.append((ha.title,d.coordinate,'nota'))
        if humanos:
            raise ValueError(f'Aportes divergentes requieren conciliación explícita: {humanos[:10]}')
        return {'valores G recuperables':textos,'about:blank':links,'ediciones humanas detectadas':0}
    finally:
        a.close()
        b.close()


def narrar(trabajo,plan):
    resultados={}
    acciones=defaultdict(list)
    diagnósticos=defaultdict(list)
    for d in trabajo.diagnostico.values():
        diagnósticos[d['ID común']].append(d)
    for c,p in plan.items():
        for id_ in p['AV nuevo'].split(' | ') if p['tipo AV']=='Ficha CO' else ():
            acciones[id_].append((c,p))
    for id_,qs in diagnósticos.items():
        m=[]
        ps=acciones[id_]
        g1=next((q for q in qs if q['grupo']=='G1' and q['curso']=='Automático'),None)
        if g1:
            msg=(f"{g1['grupo']} – {g1['código']}. La base habitual de {g1['Alimentador']} registra "
                f"{lista(g1['H'])}, conforme al formulario y a sus precisiones. ")
            if g1.get('certeza C') and not g1.get('reservas'):
                msg+='Se resolvió la observación por falta de listado. '
            if g1.get('E'):
                msg+=f"Para el evento, la empresa informó afectación en {lista(g1['E'])}. "
            if not g1.get('consultas adicionales'):
                msg+='La gestión de esta ficha conserva los consumos y sus antecedentes.'
            m.append(msg.strip())
        por_regla=defaultdict(set)
        por_c=defaultdict(set)
        for c,p in ps:
            for k in p['acciones']:
                if k.get('ID común')==id_ and k['grupo']=='G3' and k.get('comuna') and k['curso']=='Automático' and k['acción']!='Reserva':
                    por_regla[k['código']].add(k['comuna'])
                    por_c[k['código']].add(c)
        for regla,cs in sorted(por_regla.items()):
            nombres=lista(cs)
            if regla=='CO-08':
                frase=f'La base interna registra la rectificación de la cobertura histórica para {nombres}. Se retiró de 02A la explicación de declaración referencial o desactualizada.'
            elif regla=='CO-06A':
                frase=(f'La empresa ratificó la no afectación de {nombres} por la configuración topológica de la red durante el evento. '
                       'El respaldo se mantuvo y se precisó donde el texto previo era genérico.')
            elif regla=='CO-06B':
                frase=f'El comentario incorpora la no afectación de {nombres} por la configuración topológica durante el evento, conforme a la respuesta.'
            else:
                frase=f'El comentario recoge que {nombres} quedó fuera de la afectación por las transferencias de carga previas informadas por la empresa.' if len(cs)==1 else f'El comentario recoge la no afectación de {nombres} por las transferencias de carga previas informadas por la empresa.'
            n=len(por_c[regla])
            m.append(f'G3 – {regla}. {frase} Alcance: {n} '+('registro.' if n==1 else 'registros.'))
        g2=[c for c,p in ps if any(k['grupo']=='G2' for k in p['acciones'])]
        if g2:
            m.append('G2 – CO-09. El comentario queda libre de observaciones por comunas adicionales. La diferencia queda registrada en la gestión y los consumos se conservan.')
        administrativos=[c for c,p in ps if any(k.get('acción')=='Retiro administrativo V4' for k in p['acciones'])]
        if administrativos and not g2:
            m.append('G1-C. Se retiró la observación administrativa del comentario. Continúa la gestión pendiente de la ficha.')
        for q in qs:
            if q['curso']!='Automático':
                texto=q['motivo']
                if id_=='CO-282':
                    texto='Se preparó la fila recibida para QUILPUÉ. Queda pendiente conciliar los paños 4602 y 23757 y el posible solapamiento con C25-4694.'
                if id_=='CO-285':
                    texto='Chilquinta informó afectación en PUCHUNCAVÍ con tres clientes y CPPH de 0 MW. La propuesta recoge 2,87 MW, coincidentes con el RE de QUINTERO. Queda pendiente decidir la operación sin duplicar potencia.'
                m.append(f"{q['código']} – {q['curso']}. {texto}")
            elif not ps:
                m.append(f"{q['grupo']} – {q['código']}. La respuesta se mantiene documentada. Queda pendiente acreditar el registro de cálculo correspondiente.")
        reservas={c for q in qs for c in q['reservas']}
        if reservas:
            m.append('Queda pendiente conciliar '+', '.join(sorted(reservas))+' para los alcances reservados.')
        borradores=sorted({i for q in qs for i in q.get('consultas adicionales',[])})
        if borradores:
            m.append('Consultas o seguimientos preparados: '+', '.join(borradores)+'.')
        if ps:
            persistentes=sum(p['BB:BE'][2]=='APLICADO' for _,p in ps)
            nuevos=sum(p['antes']!=p['después'] for _,p in ps)
            nas=sum(p['después']=='NO APLICA' for _,p in ps)
            m.append(f'Balance de {len(ps)} C25 únicos: {persistentes} con intervención de comentario acreditada, {nuevos} actualizados en V4 y {nas} con NO APLICA.')
        if not m:
            raise ValueError(f'Ficha sin explicación {id_}')
        resultados[id_]='\n\n'.join(m)
    return resultados


def catalogar(plan,históricos,trabajo,version=4):
    w=Workbook()
    s=w.active
    s.title=CATALOGO
    s.append(['Grupo','Qué significa','Qué se hace','Ejemplo'])
    definiciones = (
        ('G1','Falta un listado habitual válido.','Actualizar la base interna y gestionar diferencias.','INDUSTRIAL'),
        ('G2','El cálculo contiene comunas fuera de la referencia habitual.','Registrar el antecedente interno y retirar la observación. Los consumos se conservan.','RED COIHUECO'),
        ('G3','Se consultó una comuna habitual ausente del cálculo.','Tratar el respaldo por comuna o mantener la reserva.','ROMERAL'),
    )
    reglas_vigentes = {}
    if version == 5:
        from .maestro_co_v5 import DEFINICIONES, REGLAS_V5
        definiciones = DEFINICIONES
        reglas_vigentes = REGLAS_V5
    for r in definiciones:
        s.append(r)
    s.append(['Código','Qué significa','Qué se hace','Ejemplo'])
    for code,grupo,title,cond,ejemplo,apartado in sorted(REGLAS,key=lambda r:(r[1],r[0])):
        cond={
            'CO-03':'Rectificar la base y preservar la cobertura excepcional como antecedente interno.',
            'CO-04':'Distinguir cobertura habitual y evento. Conservar sólo respaldos pertinentes de faltas.',
            'CO-06A':'Confirmar la causal. Precisar un comentario genérico cuando el respaldo vigente lo permite.',
            'CO-08':'Actualizar la declaración interna y retirar esa explicación de 02A. Preservar otros respaldos.',
            'CO-09':'Retirar toda observación de sobrantes y preservar su antecedente y los consumos.',
        }.get(code,cond)
        s.append([grupo+' – '+code,title,reglas_vigentes.get(code,cond),ejemplo])
    s.append(['Casos especiales','Tipo','Criterio','Referencia'])
    for data in VARIANTES:
        s.append(data)
    s.append(['Distinción','CO-06A es tratamiento de la causal.','G3-A acredita identidad y alcance.','CO-001 identifica una ficha.'])
    s.append(['Resultado','C25 con gestión documentada',len(plan),EVIDENCIA])
    archivo=s.max_row
    if version == 5:
        for code, grupo, *_ in sorted(REGLAS,key=lambda r:(r[1],r[0])):
            n=sum(any(a['código']==code for a in p['acciones']) for p in plan.values())
            s.append([grupo+' – '+code,'C25 únicos con ese código',n,'Universo de 7.656 C25. Los grupos pueden coexistir.'])

    s.append(['Referencia','Origen y alcance','Actuación','C25'])
    base=s.max_row
    g2={r['Referencia']:r for r in trabajo.g2}
    ids={}
    for k,cs in sorted(históricos.items()):
        origen=g2[k]['Origen'] if k in g2 else '02A del corte auditado. Literal y fuente por C25 en el paquete.'
        if version == 5 and k not in g2:
            cambios = [a for a in plan[k]['acciones'] if a['acción'] in ('Retiro G2 de BO identificado','Reserva histórica')]
            acción = ' · '.join(dict.fromkeys(a['acción'] for a in cambios))
        else:
            acción = 'Gestión interna de la observación, sin consulta nueva.'
        s.append([k,origen,acción,', '.join(sorted(set(cs)))])
        ids[k]=s.max_row
    for i,v in zip('ABCD',(25,47,65,43)):
        s.column_dimensions[i].width=v
    for r in range(2,base+1):
        s.row_dimensions[r].height=43
    s.freeze_panes='B2'
    out=BytesIO()
    w.save(out)
    with ZipFile(out) as z:
        doc=X.fromstring(z.read('xl/worksheets/sheet1.xml'))
    for n,row in filas(doc).items():
        for c in row:
            c.set('s','1' if n in (1,5,16,base) else '6')
    links=X.Element(S+'hyperlinks')
    X.SubElement(links,S+'hyperlink',{'ref':f'D{archivo}',REL+'id':'rId1'})
    doc.insert(doc.index(doc.find(S+'pageMargins')),links)
    return doc,ids


def escribir_maestro(vigente,salida,trabajo,plan,históricos,version=4):
    if version == 5:
        from .maestro_co_v5 import explicaciones
        m, tratamientos = explicaciones(trabajo,plan)
    else:
        m, tratamientos = narrar(trabajo,plan), {}
    catálogo,técnicas=catalogar(plan,históricos,trabajo,version)

    with Libro(vigente) as l:
        p=l.hojas['Comunas']
        pcat=l.hojas[CATALOGO]
        doc=l.parse(p)
        ss=l.parse('xl/styles.xml')
        xf=ss.find(S+'cellXfs')
        top=deepcopy(xf[9])
        align=top.find(S+'alignment')
        align.set('vertical','top')
        align.set('wrapText','1')
        if not any(normalizar_elemento(top)==normalizar_elemento(e) for e in xf):
            xf.append(top)
            xf.set('count',str(len(xf)))
        estilo=next(i for i,e in enumerate(xf) if normalizar_elemento(top)==normalizar_elemento(e))
        columnas=doc.find(S+'cols')
        g=next(e for e in columnas if int(e.get('min'))==7)
        if int(g.get('max'))>7:
            otras=deepcopy(g)
            otras.set('min','8')
            columnas.insert(columnas.index(g)+1,otras)
        g.set('max','7')
        g.set('width','64')
        g.set('customWidth','1')
        h=doc.find(S+'hyperlinks')
        for link in list(h):
            if re.fullmatch(r'G\d+',link.get('ref','')):
                h.remove(link)
        claves={}
        for n,r in filas(doc).items():
            if n==1:
                continue
            cx=celdas(r)
            id_=l.valor(cx['A'])
            claves[id_]=n
            texto=m[id_]
            if len(texto)>32767:
                raise ValueError(f'Prosa desbordada en {id_}')
            cambios={}
            if l.valor(cx['G'])!=texto:
                cambios['G']=texto
            if id_ in tratamientos and l.valor(cx['E'])=='Automático':
                cambios['E']=tratamientos[id_]
            cambio_en(r,cambios)
            celdas(r)['G'].set('s',str(estilo))
            líneas=sum(max(1,len(wrap(t,width=48))) for t in texto.split('\n'))
            if 15*(líneas+1)>409:
                raise ValueError(f'La prosa no cabe sin recorte en {id_}')
            r.set('ht',str(max(42,15*(líneas+1))))
            r.set('customHeight','1')
        if set(claves)!=m.keys():
            raise ValueError('La identidad de gestión difiere del canon')
        partes={p:bytes_xml(doc),pcat:bytes_xml(catálogo),'xl/styles.xml':bytes_xml(ss)}
        empaquetar(l,salida,partes)
    return {**claves,**técnicas},m


def normalizar_elemento(x):
    return X.tostring(x,method='c14n')


def verificar_maestro(ref,salida,consolidado,canon,prosa,tratamientos=None):
    with Libro(ref) as a, Libro(salida) as b:
        h=a.hojas['Comunas']
        partes={h,a.hojas[CATALOGO],'xl/styles.xml'}
        assert a.hojas==b.hojas and a.partes==b.partes
        assert all(a.z.read(p)==b.z.read(p) for p in a.partes-partes)
        aa,bb=filas(a.parse(h)),filas(b.parse(h))
        assert aa.keys()==bb.keys()
        for i,r in aa.items():
            x,y=celdas(r),celdas(bb[i])
            assert x.keys()==y.keys()
            id_=a.valor(x.get('A'))
            editables={'G'}
            if tratamientos and id_ in tratamientos and a.valor(x.get('E'))=='Automático':
                assert b.valor(y['E'])==tratamientos[id_]
                editables.add('E')
            assert all(normalizar_elemento(x[k])==normalizar_elemento(y[k]) for k in x if i==1 or k not in editables)
            if i>1:
                assert b.valor(y['G'])==prosa[a.valor(x['A'])]
        assert not any(re.fullmatch(r'G\d+',e.get('ref','')) for e in b.parse(h).find(S+'hyperlinks'))
    return verificar_navegacion(salida,consolidado,canon)
