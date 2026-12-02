"""Ajustes localizados de las hojas existentes de gestión V7."""
from collections import Counter, defaultdict
from copy import copy, deepcopy
from textwrap import wrap
import re
from urllib.parse import quote

from lxml import etree as X
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, LIGERA, REL, S, bytes_xml, celdas, filas, relaciones
from .base_co_v4 import empaquetar
from .comentarios_co import lista
from .libros_co import CATALOGO, FORMULARIO, HABITUAL, NUEVAS, relación
from .libros_co_v6 import anotar
from .revision_co_v7 import FALSA, comuna, equivalencia_co02


def limpiar_filas(hoja,bajas):
    if not bajas:
        return
    max_fila=hoja.max_row
    dimensiones={}
    for i in range(1,max_fila+1):
        if i in bajas or i not in hoja.row_dimensions:
            continue
        n=i-sum(v<i for v in bajas)
        d=copy(hoja.row_dimensions[i])
        d.index=n
        dimensiones[n]=d
    for v in hoja.data_validations.dataValidation:
        rangos=[]
        for g in v.sqref.ranges:
            for i in range(g.min_row,g.max_row+1):
                if i in bajas:
                    continue
                n=i-sum(x<i for x in bajas)
                a,b=(get_column_letter(c)+str(n) for c in (g.min_col,g.max_col))
                rangos.append(a if a==b else a+':'+b)
        v.sqref=' '.join(rangos)
    for i in sorted(bajas,reverse=True):
        hoja.delete_rows(i)
    hoja.row_dimensions.clear()
    for i,d in dimensiones.items():
        hoja.row_dimensions[i]=d
    for row in hoja.iter_rows(min_row=6):
        for c in row:
            if c.hyperlink:
                c.hyperlink.ref=c.coordinate


def editar_consultas(origen,ref,salida,anexo,diagnóstico,exp,trabajo):
    w=load_workbook(origen)
    v=load_workbook(ref)
    try:
        assert w.sheetnames==v.sheetnames==[HABITUAL,FORMULARIO]
        s,h=w[FORMULARIO],w[HABITUAL]
        orig=v[FORMULARIO]
        vigentes={r[31].value:r[0].row for r in s.iter_rows(min_row=6,max_col=32) if r[31].value}
        referencia={r[31].value:r[0].row for r in orig.iter_rows(min_row=6,max_col=32) if r[31].value}
        por_id={q['ID común']:q for q in diagnóstico.values() if q['código']=='CO-02'}
        baja=set()
        decisiones=[]
        for x in anexo:
            id_=x['GC']
            co=x['CO']
            q=por_id[co]
            adicional=comuna(x['Comuna'])
            congruente=bool(equivalencia_co02(q,adicional))
            fila=vigentes.get(id_)
            if id_:
                n=referencia[id_]
                assert orig[f'AH{n}'].value=='Faltante' and orig[f'AE{n}'].value==co
                assert comuna(orig[f'AC{n}'].value)==adicional and id_ in q['consultas adicionales']
            def comentario(c):
                return (c.comment.text,c.comment.author) if c.comment else None
            edición=bool(fila and (s[f'AD{fila}'].value is not None or any(
                s.cell(fila,j).value!=orig.cell(n,j).value or
                comentario(s.cell(fila,j))!=comentario(orig.cell(n,j))
                for j in range(1,35))))
            otro=bool(fila and (s[f'AE{fila}'].value!=co or s[f'AH{fila}'].value!='Faltante'
                               or comuna(s[f'AC{fila}'].value)!=adicional))
            if id_ and congruente and not edición and not otro:
                if fila:
                    baja.add(fila)
                acción='Retirada: la respuesta distingue afectación y cobertura habitual.'
            elif not id_ and congruente:
                acción='Sin gestión adicional. Distinción suficientemente acreditada.'
            else:
                acción='Conservada para conciliación de respuesta humana o alcance independiente.'
            decisiones.append({**x,'H':q['H'],'E':q['E'],'C':q['C'],'C25':q['C25 acreditados'],'consulta original':q['ID consulta'],
                               'fuentes':q['fuentes'],'acción':acción})
        limpiar_filas(s,baja)
        después={r[31].value:r[0].row for r in s.iter_rows(min_row=6,max_col=32) if r[31].value}
        for x in exp['nuevas coberturas']:
            id_=x['ID GC']
            c=x['C25'][0]
            raw=trabajo.filas[c]
            sitio=raw.get('AH')
            texto_fuente=', '.join(sorted({y['fuente'] for fuente in x['fuentes'] for y in fuente}))
            if id_ not in después:
                n=s.max_row+1
                for col in range(1,35):
                    s.cell(n,col)._style=copy(s.cell(6,col)._style)
                valores={'A':int(raw['G']),'B':raw.get('Nombre barra 02'),'C':int(raw['D']),'D':raw.get('Nombre paño 02'),
                         'E':x['Alimentador'],'P':int(raw['H']),'Q':x['Dx'],'AA':lista(x['H original']),
                         'AB':lista(x['C']),'AC':'Listado habitual válido desconocido','AE':x['ID CO'],'AF':id_,
                         'AG':x['pregunta']+' Fuente de la rectificación: '+texto_fuente,'AH':'Vigencia / listado habitual'}
                for col,k in valores.items():
                    s[f'{col}{n}']=k
                s.row_dimensions[n].height=72
                después[id_]=n
            x['fila consulta V7']=después[id_]
            if not any(r[7].value and id_ in str(r[7].value) for r in h.iter_rows(min_row=2,max_col=8)):
                h.append([x['Dx'],sitio,x['Alimentador'],None,'Cobertura al 25-02-2025 por confirmar',
                          'Listado vigente desconocido','La rectificación agota H para este alcance. Se conserva el antecedente previo.',
                          id_+' · '+texto_fuente,None,None,x['ID CO'],None,x['Dx'],str(raw['H']),str(raw['AG']),
                          str(raw['G']),str(raw['D']),x['Alimentador']])
                n=h.max_row
                for j in range(1,9):
                    h.cell(n,j)._style=copy(h.cell(n-1,j)._style)
        for x in exp['CO-01']:
            for row in h.iter_rows(min_row=2,max_col=13):
                if x['ID CO']==row[10].value and row[3].value:
                    literal=x['fuentes'][0].get('comentario')
                    if literal:
                        anotar(row[6],literal)
        s.auto_filter.ref=f'A5:AH{s.max_row}'
        h.auto_filter.ref=f'A1:H{h.max_row}'
        filas_g2={}
        for row in s.iter_rows(min_row=6,max_col=34,values_only=False):
            if row[33].value=='Sobrante':
                ids=[x for x in str(row[30].value or '').split(' | ') if x.startswith('CO-')]
                if 'No fue consultada' in (row[32].value or ''):
                    for k in ids:
                        if k in filas_g2:
                            raise ValueError(f'G2 duplicado: {k}')
                        filas_g2[k]=row[0].row
        w.save(salida)
        return decisiones,filas_g2,s.max_row-5
    finally:
        w.close()
        v.close()


def agregar_fila(doc,ejemplo,n,valores,altura=None):
    r=deepcopy(ejemplo)
    r.set('r',str(n))
    for k,c in celdas(r).items():
        c.set('r',f'{k}{n}')
    cambio_en(r,valores)
    if altura:
        r.set('ht',str(altura))
        r.set('customHeight','1')
    doc.find(S+'sheetData').append(r)
    return r


def actualizar_fórmula(row,k,fórmula,valor):
    c=celdas(row)[k]
    c.attrib.pop('t',None)
    for part in list(c):
        c.remove(part)
    X.SubElement(c,S+'f').text=fórmula
    X.SubElement(c,S+'v').text=str(valor)


def construir_prosa(prosa,exp,decisiones,manual,final,antes):
    anexos=defaultdict(list)
    for p in exp['CO-01']:
        anexos[p['ID CO']].append('CO-01. El listado recibido coincide con los registros del alcance. Se retira en AO la ratificación redundante. La explicación literal de LuzParral se conserva en Comunas habituales.')
    for p in decisiones:
        co=p['CO']
        anexos[co].append('CO-02. Se confirma la distinción entre cobertura habitual y afectación del evento. '+p['acción']+
                          ((' Gestión histórica '+p['GC']+'.') if p['GC'] else ''))
        if p['GC'] and p['acción'].startswith('Retirada'):
            prosa[co]=re.sub(r'^Consultas y seguimientos.*'+p['GC']+r'.*\n*','',prosa[co],flags=re.M)
    for p in exp['CO-07']:
        for co in p['CO']:
            anexos[co].append('CO-07. Se homologó la redacción de las transferencias anteriores al evento, conservando su causa y el conjunto de comunas.')
    for p in exp['nuevas coberturas']:
        anexos[p['ID CO']].append(f"CO-08. Para {p['Alimentador']} se invalidó el listado anterior de {lista(p['H original'])}. "
            f"La cobertura vigente sigue desconocida. Gestión complementaria {p['ID GC']} en Consultas de comunas, sin despacho.")
    for p in exp['electrico'].values():
        co=p['ID CO']
        anexos[co].append(f"G1-C. La empresa remitió cobertura para la S/E {p['identidad emitida']['Subestación']}. "
                          f"Puntos del 02A H1 registra la barra {p['barra']} para S/E {p['S/E derivada 02A']}. "
                          'Se precisa en AO que existe una respuesta y queda pendiente acreditar la correspondencia.')
    for c,ob in exp['actuaciones'].items():
        for a in ob:
            if a['tipo']==FALSA:
                for co in a['CO']:
                    anexos[co].append(f"{FALSA}. Se retira la falta histórica de {lista(a['retiradas'])}, presente en el cálculo del mismo ámbito. Las restantes cláusulas se mantienen.")
    for co,ps in exp['manual adicional'].items():
        anexos[co].append(ps[0]['pregunta'])
        if co in manual:
            manual[co]['pregunta adicional V7']=ps[0]['pregunta']
            manual[co]['evidencia V7']=ps
        else:
            manual[co]={'curso':'Manual','pregunta':ps[0]['pregunta'],'C25':sorted({p['C25'] for p in ps}),'evidencia':ps}
    for co,adds in anexos.items():
        alcance=[c for c,r in final.items() if co in (r['AV'] or '').split(' | ')]
        escrituras=sum(final[c]['AO']!=antes[c]['AO'] for c in alcance)
        literal=prosa[co].strip()
        adds.append(f'En V7 se comprobaron {len(alcance)} C25 vinculados, con {escrituras} AO distintos de V6 en ese alcance.')
        prosa[co]=literal+'\n\n'+'\n\n'.join(dict.fromkeys(adds))
    for x in exp['nuevos'].values():
        co=x['ID CO']
        prosa[co]=x['código']+'. '+x['origen']+' Alcance de '+', '.join(x['C25'])+'. '+(
            x['pregunta'] if x['curso']=='Manual' else
            'Se retiró la observación de ausencia contradicha por cálculo del mismo episodio.')
    return prosa


def escribir_maestro(origen,salida,exp,plan,prosa,manual,g2):
    with Libro(origen) as l:
        hoja=l.hojas['Comunas']
        rel=relaciones(hoja)
        doc=l.parse(hoja)
        rr=l.parse(rel)
        links=doc.find(S+'hyperlinks')
        vínculos={x.get('ref'):x for x in links}
        idx=filas(doc)
        ids={l.valor(celdas(r)['A']):i for i,r in idx.items() if i>1}
        excel=quote(LIGERA)
        rid=next((x.get('Id') for x in rr if x.get('Target')==excel),None) or relación(rr,'hyperlink',excel,True)
        fila_base={c:i for i,c in enumerate(plan,5)}
        for x in exp['nuevos'].values():
            id_=x['ID CO']
            if id_ not in ids:
                fila=max(idx)+1
                idx[fila]=agregar_fila(doc,idx[2],fila,{'A':id_,'B':x['clave'][0],'C':x['clave'][-1].upper(),
                        'D':x['origen'],'E':x['curso'],'F':'Pendiente' if x['curso']=='Manual' else 'Trabajado','G':prosa[id_],
                        **{c:None for c in 'HIJKL'}},90)
                ids[id_]=fila
                X.SubElement(links,S+'hyperlink',ref=f'A{fila}',**{REL+'id':rid,
                    'location':f"'BD Consolidado'!BA{fila_base[x['C25'][0]]}"})
            x['fila maestro']=ids[id_]
        for k,n in g2.items():
            vínculos[f'A{ids[k]}'].set('location',f"'{FORMULARIO}'!AE{n}")
        for co,i in ids.items():
            row=idx[i]
            cc=celdas(row)
            vals={'G':prosa[co]}
            if co in manual and manual[co]['curso']=='Manual':
                vals['E']='Manual'
                if l.valor(cc['F'])=='Trabajado':
                    vals['F']='Pendiente'
            delta={k:v for k,v in vals.items() if l.valor(cc.get(k))!=v}
            if delta:
                cambio_en(row,delta)
                lines=sum(max(1,len(wrap(t,width=57))) for t in vals['G'].split('\n'))
                row.set('ht',str(min(409,15*(lines+1))))
                row.set('customHeight','1')
        n=max(idx)
        for nombre in ('dimension','autoFilter'):
            doc.find(S+nombre).set('ref',f'A1:L{n}')
        for dv in doc.find(S+'dataValidations'):
            r=dv.get('sqref')
            if r.startswith(('F2:F','K2:K')):
                dv.set('sqref',r[:4]+str(n))
        cat=l.parse(l.hojas[CATALOGO])
        cat_f=filas(cat)
        conteos=Counter(cod for r in plan.values() for cod in (r['BB'] or '').split(' | ') if cod)
        for i,r in cat_f.items():
            cs=celdas(r)
            if l.valor(cs.get('A'))=='C25-6729':
                co=next(x['ID CO'] for x in exp['nuevos'].values() if 'C25-6729' in x['C25'])
                cambio_en(r,{'B':f'La pregunta y antecedentes vigentes están en Comunas, ficha {co}.'})
            if l.valor(cs.get('A'))=='Resultado':
                cambio_en(r,{'C':sum(bool(x['BB']) for x in plan.values())})
            if l.valor(cs.get('B'))=='C25 únicos con ese código':
                cambio_en(r,{'C':conteos[l.valor(cs['A'])]})
        extras={
          FALSA:('Ausencia histórica contradicha por el cálculo del mismo ámbito y episodio.',conteos[FALSA]),
          'Equivalencias V7':('LLAY LLAY y TREHUACO. CALDERA y LA CALERA son distintas. FLORIDA y LA FLORIDA requieren contexto.',None),
          'Consulta complementaria CO-08':('Solicitar un listado válido cuando la rectificación agota la cobertura acreditada.',len(exp['nuevas coberturas']))}
        cidx={l.valor(celdas(r).get('A')):i for i,r in cat_f.items()}
        for k,(des,nc) in extras.items():
            if k not in cidx:
                i=max(cat_f)+1
                cat_f[i]=agregar_fila(cat,cat_f[2],i,{'A':k,'B':des,'C':nc,'D':None},48)
        cat.find(S+'dimension').set('ref',f'A1:D{max(cat_f)}')
        resumen=l.parse(l.hojas['Resumen'])
        sr=filas(resumen)
        actualizar_fórmula(sr[3],'B',"COUNTA(Comunas!A:A)-1",len(ids))
        verificados=lambda i:int(l.valor(celdas(sr[i])['C']) or 0)
        actualizar_fórmula(sr[3],'D','B3-C3',len(ids)-verificados(3))
        total=len(ids)+sum(int(l.valor(celdas(sr[i])['B'])) for i in (2,4,5,6))
        actualizar_fórmula(sr[7],'B','SUM(B2:B6)',total)
        actualizar_fórmula(sr[7],'D','SUM(D2:D6)',total-sum(verificados(i) for i in range(2,7)))
        conteo=Counter((l.valor(celdas(r).get('E')),l.valor(celdas(r).get('F'))) for i,r in idx.items() if i>1)
        extras_r={10:('Fichas CO históricas',857),11:('DXQ de Comunas históricas emitidas',1057),
                  12:('Fichas CO internas vigentes',len(ids)-857),13:('Fichas CO Manual',sum(v for (e,_),v in conteo.items() if e=='Manual')),
                  14:('Fichas CO Insuficiente',sum(v for (e,_),v in conteo.items() if e=='Insuficiente'))}
        for i,(desc,num) in extras_r.items():
            if i not in sr:
                sr[i]=agregar_fila(resumen,sr[3],i,{'A':desc,'B':num,'C':None,'D':None,'E':None})
            else:
                cambio_en(sr[i],{'A':desc,'B':num})
        resumen.find(S+'dimension').set('ref','A1:E14')
        empaquetar(l,salida,{hoja:bytes_xml(doc),rel:bytes_xml(rr),l.hojas[CATALOGO]:bytes_xml(cat),
                           l.hojas['Resumen']:bytes_xml(resumen)})
    return ids,dict((f'{k[0]} / {k[1]}',v) for k,v in conteo.items()),total
