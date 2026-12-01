"""Libros operativos H2.1 y comprobaciones de gestión y de formularios."""
from collections import defaultdict
from copy import copy
from io import BytesIO
import re
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree as X
from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as letra
from openpyxl.utils.datetime import from_excel
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

from hito1.exportacion_v6 import cambio_en
from hito1.gestion_v821 import verificar_navegacion
from hito1.motor_v6 import Libro, REL, S, bytes_xml, celdas, filas, relaciones
from .comentarios_co import lista
from .comunas import AUTO, PEND

NUEVAS = 'Libro de nuevas consultas de Comunas.xlsx'
CATALOGO = 'Casuísticas CO'
HABITUAL = 'Comunas habituales'
FORMULARIO = 'Consultas de comunas'
EVIDENCIA = 'Paquete técnico H2.1 Comunas.zip'
G3_PLANTILLA = 'Comunas Con Registro Previo'
REGLAS = (
    ('CO-01','G1','Listado habitual sin diferencias','H acreditado y C completo. Retirar sólo G1; conservar otras cláusulas.','INDUSTRIAL · CO-001','§7.1'),
    ('CO-02','G1','Adición habitual','Incorporar H y respaldar sólo ausencias acreditadas materialmente.','CAMILA · CO-338','§7.2'),
    ('CO-03','G1','Exclusión habitual','Separar cobertura y afectación excepcional; preservar consumos y diferencias pendientes.','CENTENARIO · CO-380','§7.3'),
    ('CO-04','G1','Habitual y evento diferenciados','Separar H y E. Evaluar cada diferencia y declarar exhaustividad con evidencia.','W MARTINEZ · CO-435','§7.4'),
    ('CO-05','G1','Listado válido y diferencias pendientes','Retirar G1 y gestionar por separado las diferencias sin respaldo.','SELVA OSCURA · CO-296','§7.5'),
    ('CO-06A','G3','Respaldo equivalente','Ratificar literalmente por C25 y comuna.','ALAMOS · CO-012','§8.1'),
    ('CO-06B','G3','Respaldo inexistente','Incorporar la explicación topológica sin alterar respaldos de otras comunas.','FLOR DEL LLANO · CO-153 · C25-0770','§8.2'),
    ('CO-07','G3','Transferencias previas','Sustituir causal genérica cuando corresponda; agrupar por alcance y causal.','DIEGO PORTALES · CO-008 · C25-1200','§8.3'),
    ('CO-08','G3','Declaración histórica referencial','Precisar la causa sin deducir el H íntegro; preservar candidatos no acreditados.','MALLERMO · CO-010 · C25-7084','§8.4'),
    ('CO-09','G2','Sobrantes históricos','Inventariar y retirar sólo la cláusula exacta. Verificar ausencia previa sin escritura.','CRUCERO · C25-5157','§8.5'),
)
VARIANTES = (
    ('G3-A','Correspondencia','Divergencia autorizada de barra/paño con Dx., S/E, alimentador y alcance inequívocos.','§10'),
    ('G2-A','Correspondencia','Divergencia de barra/paño con identidad y cláusula histórica corroboradas.','§12.1'),
    ('G2-B','Correspondencia','Divergencia de nombre con Dx., S/E, barra, paño y cláusula inequívocos.','§12.2'),
    ('G1-A','Manual','Titularidad cuestionada. Evaluación LD dentro de la misma distribuidora y S/E.','§9.1'),
    ('G1-B','Insuficiente','Homonimia. La respuesta no acredita el alcance consultado y permanece visible.','§9.2'),
    ('G1-C','Seguimiento','LA OBRA pendiente; DESA/Litoral incorporadas en H1 preservan sus IDs.','§9.3'),
    ('G3-B','Manual','VILLA DULCE. Acreditación pendiente y respaldo histórico conservado.','§11.1'),
    ('G3-C','Manual','MAITENES. Conciliar la afectación declarada y el riesgo de duplicar potencia.','§11.2'),
)


def copiar_celda(src,dst):
    dst.value=src.value
    if src.has_style:
        dst.font=copy(src.font)
        dst.fill=copy(src.fill)
        dst.border=copy(src.border)
        dst.alignment=copy(src.alignment)
        dst.number_format=src.number_format
        dst.protection=copy(src.protection)
    if src.comment:
        dst.comment=copy(src.comment)


def literal(c,v):
    c.value=v
    if isinstance(v,str):
        c.data_type='s'


def pregunta(q):
    tipo,c=q['tipo'],q['comuna']
    if tipo=='Seguimiento documental':
        return q['motivo']
    temporal = q['temporalidad'] or 'vigencia no determinada'
    if tipo=='Afectación informada ausente':
        return f'Confirmar la afectación de {c} en el 25-F y precisar registros y magnitudes de esa afectación.'
    inicio = '' if 'expresamente referida al 25-F' in temporal else 'Confirmar si la cobertura habitual informada correspondía al 25-F. '
    return inicio+(
        f'Explicar por qué {c} no figura en cálculo o informar la afectación y sus antecedentes.' if tipo=='Faltante'
        else f'Explicar la presencia de {c} en el cálculo del 25-F y precisar si corresponde a cobertura excepcional.'
    )


def libro_consultas(origen,consolidado,plantilla,destino,trabajo):
    from warnings import catch_warnings, filterwarnings
    with catch_warnings():
        filterwarnings('ignore',message='Data Validation extension is not supported')
        wb0=load_workbook(origen)
        modelo=load_workbook(plantilla)
        cons=load_workbook(consolidado,read_only=True,data_only=True)
    wb=Workbook()
    habit=wb.active
    habit.title=HABITUAL
    q=wb.create_sheet(FORMULARIO)
    source=wb0['Listado habitual']
    índice=trabajo.diagnostico
    historial=defaultdict(list)
    for row in source.iter_rows(min_row=2,values_only=True):
        historial[row[1]].append(row)
    old_head=[c.value for c in source[1]]
    for i,c in enumerate(source[1],1):
        copiar_celda(c,habit.cell(1,i))
    for i,name in enumerate(('Versión / vigencia','Fundamento de interpretación','Reserva'),len(old_head)+1):
        copiar_celda(source[1][-1],habit.cell(1,i))
        habit.cell(1,i,name)
    i=2
    for dxq,rows in sorted(historial.items(),key=lambda p:p[1][0][3]):
        d=índice[dxq]
        if d['curso']==AUTO:
            if not d.get('H'):
                raise ValueError(f"Listado acreditado ausente para {d['ID consulta']}")
            criterios=('Corte H1 V8.2.1 verificado',d['fundamento H'],'')
            prev_h={str(row[10]).strip().lower() for row in rows if row[10]}
            datos=[]
            if prev_h!={trabajo.catalogo.get(com,com.upper()).lower() for com in d['H']}:
                datos.extend((row,('Histórico V8.2.1',row[13] or '', '')) for row in rows if row[10])
            base=list(rows[0])
            for com in d['H']:
                row=list(base)
                row[10]=trabajo.catalogo.get(com,com.upper())
                row[15]=' | '.join(x.upper() for x in d['H'])
                row[16]=' | '.join(x.upper() for x in d['C'])
                for n,k in ((17,'temporalidad'),(18,'fecha documental'),(19,'fuente temporal'),(20,'vigencia técnica')):
                    row[n]=d.get(k) or row[n]
                datos.append((row,criterios))
        else:
            datos=[]
            for row in rows:
                row=list(row)
                row[10]=None
                row[15]=None
                datos.append((row,('Reserva del H','Sin listado acreditado',d['motivo'])))
        for row,meta in datos:
            for j,v in enumerate([*row,*meta],1):
                if v is not None:
                    literal(habit.cell(i,j),v)
            i+=1
    for k,dim in source.column_dimensions.items():
        habit.column_dimensions[k].width=dim.width
    for k in ('V','W','X'):
        habit.column_dimensions[k].width=39
    habit.freeze_panes='E2'
    habit.auto_filter.ref=f'A1:X{i-1}'

    pref=modelo[G3_PLANTILLA]
    conf=modelo['Config']
    for line in pref.iter_rows(min_row=1,max_row=5,max_col=30):
        for c in line:
            copiar_celda(c,q[c.coordinate])
    for rng in pref.merged_cells.ranges:
        if rng.max_row<=5 and rng.max_col<=30:
            q.merge_cells(str(rng))
    for k,dim in pref.column_dimensions.items():
        for col in range(dim.min or 1,min(dim.max or 1,30)+1):
            q.column_dimensions[letra(col)].width=dim.width
    for n in range(1,6):
        if pref.row_dimensions[n].height is not None:
            q.row_dimensions[n].height=pref.row_dimensions[n].height
    for k,value in [('AE','ID común'),('AF','ID consulta')]:
        copiar_celda(pref['AD5'],q[k+'5'])
        q[k+'5'].value=value
        q.column_dimensions[k].width=20
    q['AE4']='Borradores de revisión. Conservar las claves. Ver instrucción de cada consulta en la nota de AC.'
    precargas={}
    for h,header in (('Comunas sin registro previo',2),('Comunas con registro previo',5)):
        s=cons[h]
        for row in s.iter_rows(min_row=header+1,values_only=True):
            if len(row)>=2 and isinstance(row[-1],str) and row[-1].startswith('CO-'):
                precargas[row[-1]]=(h,row)
    ubicaciones={}
    for y,entry in enumerate(sorted(trabajo.consultas.values(),key=lambda x:(x['Dx'],x['ID común'],x['ID consulta'])),6):
        id_=entry['ID consulta']
        dxq=entry['DXQ emitido'] or entry['DXQ antecedente']
        x=índice[dxq]
        h,row=precargas[x['ID consulta']]
        if 'con registro' in h:
            prec={k:row[i-1] for k,i in [('A',1),('B',2),('C',3),('D',4),('E',5),('J',10),('P',16),('Q',17),
                                      ('Z',26),('AA',27),('AB',28),('AC',29)]}
        else:
            prec={'A':row[5],'B':row[6],'C':row[7],'D':row[8],'E':row[9],'P':int(entry['Identidad']['ID Dx']),
                  'Q':row[2],'AA':lista(entry['H']),'AB':lista(entry['C']),
                  'J':entry['comuna'] or None,'AC':entry['comuna'] or 'Listado habitual pendiente'}
            tiempos={trabajo.filas[c].get('V') for c in x['C25 acreditados']}
            if len(tiempos)==1 and None not in tiempos:
                prec['Z']=from_excel(float(next(iter(tiempos))))
        for j in range(1,31):
            out=q.cell(y,j)
            copiar_celda(pref.cell(6,j),out)
            literal(out,prec.get(letra(j)))
        literal(q.cell(y,31),entry['ID común'])
        literal(q.cell(y,32),id_)
        q.cell(y,29).comment=Comment(pregunta(entry)+'\n'+entry['estado']+'.','Coordinador')
        ubicaciones[id_]=y
    q.auto_filter.ref=f'A5:AF{q.max_row}'
    q.freeze_panes='F6'
    for nombre,col,filas_,dest,campo in (
        ('COCausales','A',range(1,4),'Z','AD'),('COMecanismos','A',range(13,17),'AA','V'),
        ('COGeneración','C',range(13,16),'AB','W'),
    ):
        for j,n in enumerate(filas_,1):
            literal(habit[f'{dest}{j}'],conf[f'{col}{n}'].value)
        habit.column_dimensions[dest].hidden=True
        wb.defined_names.add(DefinedName(nombre,attr_text=f"'{HABITUAL}'!${dest}$1:${dest}${len(filas_)}"))
        dv=DataValidation(type='list',formula1=nombre,allow_blank=True,showErrorMessage=True,showInputMessage=True)
        q.add_data_validation(dv)
        dv.add(f'{campo}6:{campo}{max(q.max_row,6)}')
    for doc in (modelo,cons,wb0):
        doc.close()
    wb.save(destino)
    return ubicaciones


def catalogo_resumen(trabajo,plan):
    datos=defaultdict(lambda:defaultdict(set))
    for c,r in plan.items():
        for a in r['acciones']:
            cod=a['código']
            idx=[(cod,'Todos'),(cod,a['Dx'])]
            if cod.startswith('CO-'):
                idx += [('Total únicos','Todos'),('Total únicos',a['Dx'])]
            for j in idx:
                d=datos[j]
                if a.get('DXQ'):
                    if a['acción'] not in ('Reserva','Manual','Insuficiente','Pendiente'):
                        d['DXQ tratadas'].add(a['DXQ'])
                    elif a['acción']=='Reserva':
                        d['DXQ reservadas'].add(a['DXQ'])
                else:
                    d['DXI G2'].add(a['DXI'])
                    d['Diferencias G2'].add(a['Referencia'])
                if a['acción']=='Ratificación':
                    d['C25 con ratificación de alcance'].add(c)
                    if r['antes']==r['después']:
                        d['C25 ratificados sin escritura'].add(c)
                elif a['acción'] in ('Observación ya ausente','G1 ya ausente'):
                    d['C25 verificados sin observación'].add(c)
                if a['acción'] in ('Retiro G1','Retiro G2','Incorporación G1','Sustitución','Incorporación') and r['antes']!=r['después']:
                    d['C25 modificados'].add(c)
                if a['acción']=='Reserva':
                    d['C25 reservados'].add(c)
    for x in trabajo.diagnostico.values():
        for j in ((x['código'],'Todos'),(x['código'],x['Dx']),('Total únicos','Todos'),('Total únicos',x['Dx'])):
            d=datos[j]
            d['Consultas adicionales'].update(x.get('consultas adicionales',[]))
            if x['reservas']:
                d['DXQ reservadas'].add(x['DXQ'])
                d['C25 reservados'].update(c for c in x['reservas'] if c.startswith('C25-'))
    return [{'Casuística':c,'Dx':dx,**{k:len(s) for k,s in v.items()}} for (c,dx),v in sorted(datos.items())]


def texto_maestro(trabajo,plan):
    acciones=defaultdict(list)
    por_c=defaultdict(set)
    por_común=defaultdict(list)
    for x in trabajo.diagnostico.values():
        por_común[x['ID común']].append(x)
        for c in x['C25 acreditados']:
            por_c[c].add(x['ID común'])
    for c,reg in plan.items():
        for a in reg['acciones']:
            ids={a['ID común']} if a.get('ID común') else por_c[c]
            for j in ids:
                acciones[j].append((c,a,reg))
    por_caso={}
    for id_,dxqs in por_común.items():
        grupos=defaultdict(list)
        preguntas=sorted({q for x in dxqs for q in x.get('consultas adicionales',[])})
        for c,a,r in acciones[id_]:
            grupos[a['grupo'],a['código']].append((c,a,r))
        mensaje=[]
        cambios=set()
        ratif=set()
        res={c for x in dxqs for c in x['reservas'] if c.startswith('C25-')}
        for (grupo,cód),items in sorted(grupos.items()):
            destinos={c for c,a,r in items if r['antes']!=r['después'] and
                      a['acción'] in ('Retiro G1','Retiro G2','Sustitución','Incorporación','Incorporación G1')}
            rat={c for c,a,r in items if a['acción'] in ('Ratificación','Observación ya ausente','G1 ya ausente')}
            cambios |= destinos
            ratif |= rat
            corte='G2 histórico' if grupo=='G2' else grupo
            prefix=f'{corte} – {cód}' if cód.startswith('CO-') else cód
            rel=sorted({a['correspondencia'] for _,a,_ in items if a.get('correspondencia')})
            if rel:
                prefix+=' ('+', '.join(rel)+')'
            if grupo=='G1' and cód.startswith('CO-'):
                x=next(x for x in dxqs if x['código']==cód)
                parte=f"Listado habitual incorporado: {lista(x['H'])}. Cálculo: {lista(x['C']) or 'por acreditar'}."
                if x['E']:
                    parte+=f" Afectación declarada: {lista(x['E'])}."
                if destinos:
                    na = sum(r['después']=='NO APLICA' for c,a,r in items if c in destinos)
                    parte+=f' Se retira la observación G1 en destinos acreditados; {na} quedan con NO APLICA.'
                    if any(a.get('respaldo') for _,a,_ in items):
                        parte+=' Se incorpora el respaldo declarado de las diferencias acreditadas.'
            elif grupo in ('G2','G3') and cód.startswith('CO-'):
                comunas={a['comuna'] for _,a,_ in items if a.get('comuna')}
                acciones_={'CO-06A':'Ratificación literal del respaldo topológico existente','CO-06B':'Incorporación del respaldo topológico',
                           'CO-07':'Respaldo de transferencias previas','CO-08':'Respaldo de declaración histórica referencial o desactualizada',
                           'CO-09':'Retiro metodológico de la observación de sobrante, con preservación de los consumos'}[cód]
                parte=f'{acciones_} para {lista(comunas)}.'
            else:
                parte=' '.join(dict.fromkeys(x['motivo'] for x in dxqs if x['código']==cód))
                parte+=' Se conserva el comentario y el consumo.'
            if destinos or rat:
                parte+=f' {len(destinos)} C25 modificados; {len(rat-destinos)} verificados sin escritura.'
            mensaje.append(f'{prefix}: {parte}')
        sin_accion=[x for x in dxqs if not any(a.get('DXQ')==x['DXQ'] for _,a,_ in acciones[id_])]
        for x in sin_accion:
            mensaje.append(f"{x['código']} · {x['ID consulta']}: {x['motivo']}")
        for x in dxqs:
            if x['reservas']:
                msg='; '.join(f'{k} {v}' for k,v in sorted(x['reservas'].items()))
                mensaje.append(f"{x['ID consulta']} · Reserva: {msg}.")
        if preguntas:
            mensaje.append('Consultas o seguimientos: '+', '.join(preguntas)+'.')
        if len(grupos)>1 or res:
            mensaje.append(f'Balance de C25 únicos: {len(cambios)} modificados, {len(ratif-cambios)} sin escritura y {len(res)} reservados.')
        cursos={x['curso'] for x in dxqs}
        pendiente=any(x['recepción']=='Pendiente' or x['reservas'] or x['curso']!=AUTO for x in dxqs)
        curso=next(iter(cursos)) if len(cursos)==1 else 'Mixto'
        por_caso[id_]=(curso,'Pendiente' if pendiente else 'Trabajado','\n'.join(mensaje),preguntas)
    return por_caso


def catalogo_xml(resumen,trabajo):
    w=Workbook()
    s=w.active
    s.title=CATALOGO
    s.append(['Código','Grupo','Casuística','Condición, acción y exclusión','Ejemplo real','Encargo V3'])
    for r in REGLAS:
        s.append(r)
    s.append([])
    s.append(['Código','Tipo','Criterio','Encargo V3'])
    for r in VARIANTES:
        s.append(r)
    s.append([])
    s.append(['Conteos por perfil. DXQ del universo emitido; G2 por diferencia y DXI históricos; C25 deduplicados dentro de cada fila.'])
    s.append(['Los códigos pueden coexistir en una ficha. Total únicos deduplica. Las consultas adicionales incluyen seguimientos históricos.'])
    head=('Casuística','Dx','DXQ tratadas','DXQ reservadas','DXI G2','Diferencias G2','C25 modificados',
          'C25 ratificados sin escritura','C25 con ratificación de alcance',
          'C25 verificados sin observación','C25 reservados','Consultas adicionales')
    s.append(head)
    resumen_header=s.max_row
    for row in resumen:
        s.append([row.get(k,0) for k in head])
    s.append([])
    s.append(['Evidencia y búsquedas','Abrir el ZIP técnico junto al maestro; consultar el JSON por ID común, DXQ, G2 histórico o C25.'])
    enlace_row=s.max_row
    s.freeze_panes='C2'
    for col,width in enumerate((19,19,30,62,32,16,17,23,23,23,17,21),1):
        s.column_dimensions[letra(col)].width=width
    tmp=BytesIO()
    w.save(tmp)
    with ZipFile(tmp) as z:
        d=X.fromstring(z.read('xl/worksheets/sheet1.xml'))
    for n,row in filas(d).items():
        for c in row:
            c.set('s','1' if n in (1,13,resumen_header) else '6')
        if 2<=n<=11 or 14<=n<=21:
            row.set('ht','37')
            row.set('customHeight','1')
    links=X.Element(S+'hyperlinks')
    X.SubElement(links,S+'hyperlink',{'ref':f'B{enlace_row}',REL+'id':'rId1'})
    d.insert(d.index(d.find(S+'pageMargins')),links)
    return d


def relación(doc,t,target,externa=False):
    ns=X.QName(doc).namespace
    números=[int(x.get('Id')[3:]) for x in doc if re.fullmatch('rId[0-9]+',x.get('Id',''))]
    id_=f'rId{max(números,default=0)+1}'
    e=X.SubElement(doc,'{'+ns+'}Relationship',Id=id_,Type=REL.strip('{}')+'/'+t,Target=target)
    if externa:
        e.set('TargetMode','External')
    return id_


def maestro(ref,consol,canon,trabajo,plan,ubicaciones,resumen,out):
    por_caso=texto_maestro(trabajo,plan)
    with Libro(ref) as l:
        p=l.hojas['Comunas']
        sheet=l.parse(p)
        href=sheet.find(S+'hyperlinks')
        pr=relaciones(p)
        rel_sheet=l.parse(pr)
        rel_consulta=relación(rel_sheet,'hyperlink',NUEVAS,True)
        for n,r in filas(sheet).items():
            id_=l.valor(celdas(r)['A'])
            if n==1:
                continue
            curso,estado,resultado,preguntas=por_caso[id_]
            if len(resultado)>32767:
                raise ValueError(f'Resultado demasiado largo para {id_}')
            edición={'G':resultado}
            if curso!=PEND:
                edición['E']=curso
            actual=l.valor(celdas(r)['F'])
            if actual in ('Pendiente','Falta información'):
                edición['F']=estado
            cambio_en(r,edición)
            r.set('ht',str(min(409,max(32,15*(resultado.count('\n')+len(resultado)//48+1)))))
            r.set('customHeight','1')
            atrib={'ref':f'G{n}'}
            if preguntas:
                atrib.update({REL+'id':rel_consulta,'location':f"'{FORMULARIO}'!AF{ubicaciones[preguntas[0]]}"})
            else:
                atrib['location']=f"'{CATALOGO}'!A1"
            X.SubElement(href,S+'hyperlink',atrib)
        path_cat='xl/worksheets/sheet9.xml'
        if path_cat in l.partes or CATALOGO in l.hojas:
            raise ValueError('El maestro de referencia debe ser el cierre conciliado de H1')
        cat=catalogo_xml(resumen,trabajo)
        rel_workbook=l.parse('xl/_rels/workbook.xml.rels')
        id_=relación(rel_workbook,'worksheet','worksheets/sheet9.xml')
        wb=l.parse('xl/workbook.xml')
        sheets=wb.find(S+'sheets')
        X.SubElement(sheets,S+'sheet',{'name':CATALOGO,'sheetId':str(len(sheets)+1),REL+'id':id_})
        ct=l.parse('[Content_Types].xml')
        X.SubElement(ct,'{'+X.QName(ct).namespace+'}Override',PartName='/'+path_cat,
                     ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
        rel_cat=X.Element('{'+X.QName(rel_sheet).namespace+'}Relationships')
        assert relación(rel_cat,'hyperlink',EVIDENCIA,True)=='rId1'
        cambios={p:sheet,pr:rel_sheet,path_cat:cat,relaciones(path_cat):rel_cat,
                 'xl/workbook.xml':wb,'xl/_rels/workbook.xml.rels':rel_workbook,'[Content_Types].xml':ct}
        with ZipFile(out,'w',ZIP_DEFLATED,compresslevel=6) as z:
            for path in l.z.namelist():
                if path not in cambios:
                    z.writestr(path,l.z.read(path))
            for path,doc in cambios.items():
                z.writestr(path,bytes_xml(doc))
    return auditar_maestro(ref,out,consol,canon,por_caso,ubicaciones)


def auditar_maestro(ref,out,consol,canon,por_caso,ubicaciones):
    with Libro(ref) as a, Libro(out) as b:
        assert list(b.hojas)==[*a.hojas,CATALOGO]
        hoja=a.hojas['Comunas']
        excepción={hoja,relaciones(hoja),'[Content_Types].xml','xl/workbook.xml','xl/_rels/workbook.xml.rels'}
        assert all(a.z.read(p)==b.z.read(p) for p in a.partes-excepción)
        x,y=a.parse(hoja),b.parse(hoja)
        assert x.find(S+'dimension').attrib==y.find(S+'dimension').attrib
        assert all(X.tostring(x.find(S+k))==X.tostring(y.find(S+k)) for k in ('sheetProtection','dataValidations','autoFilter'))
        protected=['A','B','C','D','H','I','J','K','L']
        after=filas(y)
        for n,row in filas(x).items():
            ar,br=celdas(row),celdas(after[n])
            fields=ar.keys() if n==1 else protected
            assert set(ar)==set(br) and all(X.tostring(ar[k])==X.tostring(br[k]) for k in fields)
            if n>1:
                expected=por_caso[a.valor(ar['A'])][2]
                assert b.valor(br['G'])==expected
        original=[dict(i.attrib) for i in x.find(S+'hyperlinks')]
        links=[dict(i.attrib) for i in y.find(S+'hyperlinks')]
        assert links[:len(original)]==original
        for v in links[len(original):]:
            if REL+'id' in v:
                assert int(re.search(r'(\d+)$',v['location'])[1]) in ubicaciones.values()
    nav=verificar_navegacion(out,consol,canon)
    return {**nav,'resultados CO':len(por_caso),'columnas nuevas':0,'hoja adicional':CATALOGO}
