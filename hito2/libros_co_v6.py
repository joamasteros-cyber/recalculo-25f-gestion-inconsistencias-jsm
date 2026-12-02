"""Proyección del registro V6 en las hojas de trabajo existentes."""
from collections import defaultdict
from copy import copy, deepcopy
from textwrap import wrap

from lxml import etree as X
from openpyxl import load_workbook

from hito1.diagnostico import normalizar
from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, REL, S, bytes_xml, celdas, filas, relaciones

from .base_co_v4 import empaquetar
from .comentarios_co import lista, municipios
from .comunas import contexto
from .libros_co import CATALOGO, FORMULARIO, HABITUAL, NUEVAS, relación
from .maestro_co_v4 import catalogar
from .revision_co_v6 import G2_INTERNO, observaciones


def anotar(celda, frase):
    texto=str(celda.value or '')
    if frase not in texto:
        celda.value=' '.join(filter(None,(texto,frase)))


def agregar_habituales(hoja, trabajo, diag, especiales):
    por_q={q['ID consulta']:q for q in diag.values()}
    cambio=defaultdict(set)
    for x in especiales:
        if x['destino']:
            for q in x['consultas']:
                cambio[q].add(x['C25'])
    for id_,cs in sorted(cambio.items()):
        q=por_q[id_]
        n=next((r[0].row for r in hoja.iter_rows(min_row=2,max_col=13)
                if r[11].value==id_ and r[5].value=='Rectificación CO-08'),None)
        destinos='Alcance acreditado V6: '+', '.join(sorted(cs))+'.'
        if n:
            anotar(hoja[f'G{n}'],destinos)
            continue
        campos=q['identidad']
        s=trabajo.filas[min(cs)]
        anteriores={v[1] for r in q['respuestas'] for v in r['Datos alineados']
                    if normalizar(v[0])=='universo de comunas declaradas' and v[1]}
        históricos=set().union(*(municipios(x,trabajo.catalogo) for x in anteriores))
        c=q['comuna consultada']
        if c not in históricos or len(anteriores)!=1:
            raise ValueError(f'Lista histórica CO-08 no acreditada para {id_}')
        loc=' | '.join(r['fuente'] for r in q['fuentes'])
        for estado,comuna,tarea in (('Histórico',trabajo.catalogo.get(c,c.upper()),'Declaración histórica conservada.'),
                                   ('Rectificación CO-08',None,destinos)):
            vigencia='Declaración anterior' if estado=='Histórico' else 'Alcance de la respuesta del 25-F. Sin vigencia posterior inferida.'
            hoja.append([q['Dx'],s.get('AH'),q['Alimentador'],comuna,vigencia,estado,tarea,id_+' · '+loc,
                         q['DXQ'],None,q['ID común'],id_,q['Dx'],campos['ID Dx'],campos['Subestación'],campos['Barra'],
                         campos['Paño'],q['Alimentador'],c,next(iter(anteriores)),loc])
    hoja.auto_filter.ref=f'A1:H{hoja.max_row}'


def escribir_consultas(origen, salida, casos_g2, trabajo, diag, especiales):
    w=load_workbook(origen)
    try:
        if w.sheetnames!=[HABITUAL,FORMULARIO]:
            raise ValueError('El libro de consultas V6 requiere las dos hojas vigentes')
        hoja=w[FORMULARIO]
        agregar_habituales(w[HABITUAL],trabajo,diag,especiales)
        por_clave=defaultdict(list)
        por_id={}
        for row in hoja.iter_rows(min_row=6):
            if row[33].value!='Sobrante':
                continue
            key=tuple(normalizar(row[i].value) for i in (15,0,2,4))
            por_clave[key].append(row[0].row)
            if row[31].value is None and row[30].value:
                por_id[str(row[30].value)]=row[0].row
        for x in casos_g2:
            id_=x['ID CO']
            coincidencias=set()
            comunas=set(x['comunas'])
            for dx,_,barra,paño,alim in x['claves']:
                for n in por_clave[dx,barra,paño,alim]:
                    cs=municipios(hoja[f'AC{n}'].value,trabajo.catalogo)
                    if cs and cs<=comunas and hoja[f'AF{n}'].value:
                        coincidencias.add(n)
            cubiertas=set()
            for n in sorted(coincidencias):
                cubiertas |= municipios(hoja[f'AC{n}'].value,trabajo.catalogo)
                es=str(hoja[f'AE{n}'].value or '').split(' | ')
                hoja[f'AE{n}']=' | '.join(sorted({id_,*(k for k in es if k)}))
                anotar(hoja[f'AG{n}'],G2_INTERNO+' Existe una gestión previa para el mismo alcance.')
            destino=por_id.get(id_)
            restantes=comunas-cubiertas
            if restantes and destino is None:
                base=trabajo.filas[x['C25'][0]]
                destinos=sorted({r['Z'] for r in trabajo.filas.values()
                                 if r.get('Z') and contexto(r) in {tuple(k) for k in x['claves']}})
                fila=hoja.max_row+1
                for i in range(1,35):
                    hoja.cell(fila,i)._style=copy(hoja.cell(6,i)._style)
                loc='; '.join(sorted({r['Origen'] for r in x['referencias']}))
                fuente=loc or '02 Base de cálculo identificada, BO cotejado con AO H1.'
                valores={'A':int(base['G']),'B':base.get('Nombre barra 02'),'C':int(base['D']),
                         'D':base.get('Nombre paño 02'),'E':base['E'],'P':int(base['H']),'Q':x['Dx'],
                         'AB':lista(destinos),'AC':lista(restantes),'AE':id_,
                         'AG':G2_INTERNO+' Retiro documental acreditado. Registro interno sin emisión. '+fuente,
                         'AH':'Sobrante'}
                for k,v in valores.items():
                    hoja[f'{k}{fila}']=v
                hoja.row_dimensions[fila].height=64
                destino=fila
            vínculos=sorted({*coincidencias,*([destino] if destino else [])})
            if not vínculos:
                raise ValueError(f'Falta el destino de consulta interna: {id_}')
            x['filas consulta']=vínculos
            x['filas consulta preexistente reconciliada']=sorted(coincidencias)
        hoja.auto_filter.ref=f'A5:AH{hoja.max_row}'
        w.save(salida)
        return hoja.max_row-5
    finally:
        w.close()


def prosa_fichas(modelo, final, h1, v5, manual, especiales, casos_g2):
    qs=defaultdict(list)
    filas_por_co=defaultdict(set)
    pasos=defaultdict(list)
    for q in modelo['diagnóstico por DXQ'].values():
        qs[q['ID común']].append(q)
    for c,r in final.items():
        for co in (r['AV'] or '').split(' | '):
            if co:
                filas_por_co[co].add(c)
    for x in especiales:
        pasos[x['origen']].append(x)
        if x['destino'] and x['destino']!=x['origen']:
            pasos[x['destino']].append(x)
    salida={}
    for co,v in modelo['prosa por ficha'].items():
        líneas=[l for l in v.split('\n\n') if not l.startswith(
            ('Balance de','Reserva de identidad','G2 – CO-09.'))]
        líneas=[l.replace('G1-C – Pendiente.','G1-C – Manual.') for l in líneas]
        ds=filas_por_co[co]
        x=manual.get(co)
        aprobadas=[p for p in pasos[co] if p['destino']==co]
        contextos=[p['C25'] for p in pasos[co] if p['origen']==co and p['destino']!=co]
        if aprobadas:
            alcance=lista(c for p in aprobadas for c in p['comunas'])
            líneas.append(f'G3 – CO-08. Se acreditaron {len(aprobadas)} C25 adicionales mediante el cotejo de paño, episodio y cláusula. '
                          f'Se retiró la observación de {alcance} y se rectificó la cobertura interna para el alcance de la respuesta.')
        if contextos:
            líneas.append('Quedaron fuera de esta ficha los candidatos de contexto '+', '.join(contextos)+'.')
        if x:
            if co=='CO-337':
                líneas.append('Se conserva el listado CASABLANCA para los tres LD acreditados y el comentario de origen para el RE C25-6828.')
            líneas.append(x['pregunta'])
        fuentes=sorted({f['fuente'].split(' › ')[-1] for q in qs[co] for f in q['fuentes'] if f.get('fuente')})
        if fuentes:
            sufijo=' y localizadores detallados en el paquete técnico' if len(fuentes)>3 else ''
            líneas.append('Fuentes cotejadas: '+', '.join(fuentes[:3])+sufijo+'.')
        if ds:
            cambio=sum(v5[c]['AO']!=final[c]['AO'] for c in ds)
            escritura=sum(final[c]['AO']!=h1[c]['AO'] for c in ds)
            líneas.append(f'Alcance vinculado de {len(ds)} C25. Frente a V5, {cambio} AO distintos y {len(ds)-cambio} sin escritura nueva. '
                          f'{escritura} AO difieren de H1 por correcciones vigentes que pueden incluir un G2 interno independiente.')
        salida[co]='\n\n'.join(líneas)
    for x in casos_g2:
        cs=x['C25']
        nuevos=sum(bool(observaciones(v5[c]['AO'])) for c in cs)
        originales=sum(bool(observaciones(h1[c]['AO'])) for c in cs)
        sede=' | '.join(sorted({r['Origen'] for r in x['referencias']})) or '02 identificado, BO cotejado con AO H1'
        if len(sede)>190:
            sede=sede[:sede.rfind(' | ',0,180)]+' y localizadores del paquete técnico'
        salida[x['ID CO']]=(f'G2 – CO-09. {G2_INTERNO} Comunas: {lista(x["comunas"])}. '
            f'Se retiró la observación histórica en {originales} C25 respecto de H1, con {nuevos} retiros nuevos frente a V5. '
            f'Los {len(cs)-nuevos} C25 restantes se verificaron sin reescritura G2 en esta pasada. '
            f'Se conservan los consumos y las demás cláusulas. Fuente: {sede}. '
            f'Libro de nuevas consultas, fila(s) {", ".join(map(str,x["filas consulta"]))}.')
    return salida


def escribir_maestro(origen, salida, prosa, internos, manual, especiales, trabajo, huérfanos, final):
    internos_por_id={x['ID CO']:x for x in internos}
    resumen={c:{'acciones':[{'código':t.split(' – ')[-1]} for t in r['BB'].split(' | ')]}
             for c,r in final.items() if r['BB']}
    catálogo,_=catalogar(resumen, {}, trabajo, version=5)
    filas_cat=filas(catálogo)
    cambio_en(filas_cat[3],{'B':'Diferencia interna de comunas sobrantes.','C':'Se retira CO-09 por cláusula. Se registra como caso interno CO y sobrante sin emisión.'})
    dcat=catálogo.find(S+'sheetData')
    for titulo,nota in (
        ('Correspondencia G3 V6','LD con identidad y episodio acreditados. Revisar paño y cláusula. ANCUL conserva el nombre físico.'),
        ('G2 interno en V6',f'{len(internos)} casos incorporados al final de Comunas. Sus vínculos llevan al libro de nuevas consultas.'),
        ('Aplicación BD','Diferencia válida vigente en AO contra H1. Las reversiones puras tienen NO APLICADO.'),
        ('Manual y estado','El curso Manual identifica gestión humana. Pendiente en F corresponde al estado de la gestión.'),
        *((c,x['pregunta']) for c,x in huérfanos.items())):
        fila=max(filas_cat)+1
        r=X.SubElement(dcat,S+'row',r=str(fila),ht='48',customHeight='1')
        cambio_en(r,{'A':titulo,'B':nota})
        for c in r:
            c.set('s','6')
        filas_cat[fila]=r
    catálogo.find(S+'dimension').set('ref',f'A1:D{max(filas_cat)}')
    with Libro(origen) as l:
        ruta=l.hojas['Comunas']
        doc=l.parse(ruta)
        rrel=relaciones(ruta)
        relaciones_doc=l.parse(rrel)
        filas_com=filas(doc)
        por_id={l.valor(celdas(r).get('A')):i for i,r in filas_com.items() if i>1}
        if set(por_id)-set(prosa) or set(prosa)-set(por_id)-set(internos_por_id):
            raise ValueError('Inventario maestro divergente')
        destino_libro=NUEVAS.replace(' ','%20')
        rId=next((k.get('Id') for k in relaciones_doc if k.get('Target')==destino_libro),None)
        if not rId:
            rId=relación(relaciones_doc,'hyperlink',destino_libro,True)
        links=doc.find(S+'hyperlinks')
        for co,x in internos_por_id.items():
            if co not in por_id:
                n=max(filas_com)+1
                r=deepcopy(filas_com[2])
                r.set('r',str(n))
                for k,c in celdas(r).items():
                    c.set('r',k+str(n))
                cambio_en(r,{'A':co,'B':x['Dx'],'C':x['alimentador'],'D':G2_INTERNO,
                            'E':'Automático','F':'Trabajado','G':prosa[co],
                            **{k:None for k in 'HIJKL'}})
                doc.find(S+'sheetData').append(r)
                filas_com[n]=r
                por_id[co]=n
                X.SubElement(links,S+'hyperlink',{'ref':f'A{n}',REL+'id':rId,
                           'location':f"'{FORMULARIO}'!AE{x['filas consulta'][0]}"})
            x['fila maestro']=por_id[co]
        corregidos={p['origen'] for p in especiales}|{p['destino'] for p in especiales if p['destino']}
        for co,n in por_id.items():
            r=filas_com[n]
            cs=celdas(r)
            base_e=l.valor(cs.get('E'))
            base_f=l.valor(cs.get('F'))
            cambios={}
            if l.valor(cs.get('G'))!=prosa[co]:
                cambios['G']=prosa[co]
            if co in manual:
                cambios['E']=manual[co]['curso']
                if base_f in (None,'Trabajado','Pendiente'):
                    cambios['F']='Pendiente'
            elif co in corregidos:
                cambios['E']='Automático'
                if base_f in (None,'Trabajado','Pendiente'):
                    cambios['F']='Trabajado'
            cambio_en(r,{k:v for k,v in cambios.items() if l.valor(cs.get(k))!=v})
            líneas=sum(max(1,len(wrap(t,width=58))) for t in prosa[co].split('\n'))
            r.set('ht',str(min(409,max(48,15*(líneas+1)))))
            r.set('customHeight','1')
        última=max(filas_com)
        rg=f'A1:L{última}'
        for k in ('dimension','autoFilter'):
            doc.find(S+k).set('ref',rg)
        for validación in doc.find(S+'dataValidations'):
            rang=validación.get('sqref')
            if rang.startswith(('F2:F','K2:K')):
                validación.set('sqref',rang[:4]+str(última))
        empaquetar(l,salida,{ruta:bytes_xml(doc),rrel:bytes_xml(relaciones_doc),
                            l.hojas[CATALOGO]:bytes_xml(catálogo)})
    return por_id
