"""Consultas vigentes, base habitual y propuestas de registros para revisión."""
from collections import defaultdict
from copy import copy
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

from hito1.diagnostico import normalizar
from hito1.motor_v6 import archivo_sha
from .comunas import identidad
from .libros_co import FORMULARIO, HABITUAL, literal, pregunta

PROPUESTAS='Planilla de registros propuestos para incorporación.xlsx'
VISIBLES=('Distribuidora','Subestación','Alimentador','Comuna habitual','Vigencia de la cobertura',
          'Estado del listado','Observación relevante','Consulta / fuente')


def cabecera(s):
    for c in s[1]:
        c.font=Font(bold=True,color='FFFFFF')
        c.fill=PatternFill('solid',fgColor='265742')
        c.alignment=Alignment(wrap_text=True,vertical='center')
    s.row_dimensions[1].height=30


def habitual(w,ref,trabajo,rect):
    previo=ref[HABITUAL]
    if tuple(c.value for c in previo[1][:8])==VISIBLES:
        # La vista se vuelve a construir desde el histórico V3 inmutable.
        raise ValueError('La base habitual de referencia debe conservar el esquema histórico V3')
    w.remove(w[HABITUAL])
    h=w.create_sheet(HABITUAL,0)
    columnas=list(c.value for c in previo[1][:24])
    h.append([*VISIBLES,*columnas])
    por_dx=trabajo.diagnostico
    nombres={str(x.get('AG')):x['AH'] for x in trabajo.filas.values() if x.get('AG') and x.get('AH')}
    for row in previo.iter_rows(min_row=2,max_col=24,values_only=True):
        x=por_dx[row[1]]
        vigencia=row[17]
        if row[21]=='Corte H1 V8.2.1 verificado':
            vigencia=x.get('temporalidad') or vigencia
        estado=('Histórico' if str(row[21]).startswith('Histórico') else
                'En reserva' if str(row[21]).startswith('Reserva') else 'Acreditado')
        observación=row[23]
        if x['reservas']:
            observación=observación or 'Alcance de cálculo pendiente para esta ficha.'
        h.append([row[4],nombres.get(str(row[6]),str(row[6])),row[9],row[10],vigencia,estado,observación,
                  f'{row[3]} · {row[12] or "sin fuente vinculada"}',*row])
    # Por ficha + versión histórica, preservando las comunas de origen y
    # registrando cada exclusión como tal, sin inferir un nuevo H exhaustivo.
    por_ficha=defaultdict(list)
    for x in rect.values():
        por_ficha[x['ID común'],x['histórico literal']].append(x)
    for (co,origen),rs in sorted(por_ficha.items()):
        a=rs[0]
        idn=a['identidad']
        correcciones={z['comuna rectificada']:z for z in rs}
        for comuna in a['comunas históricas']:
            x=correcciones.get(comuna)
            fuente=' | '.join(y['fuente'] for y in x['fuentes']) if x else 'Formulario emitido, cobertura histórica'
            h.append([a['Dx'],nombres.get(idn['Subestación'],idn['Subestación']),a['Alimentador'],
                      trabajo.catalogo.get(comuna,comuna.upper()),'Declaración anterior','Histórico',
                      'La declaración original se conserva para auditoría.',co+' · '+fuente,
                      a['DXQ'],None,co,None,a['Dx'],idn['ID Dx'],idn['Subestación'],idn['Barra'],idn['Paño'],
                      a['Alimentador'],comuna,origen,fuente])
            if x:
                h.append([a['Dx'],nombres.get(idn['Subestación'],idn['Subestación']),a['Alimentador'],None,
                          x['vigencia'],'Rectificación CO-08',
                          f"{trabajo.catalogo.get(comuna,comuna.upper())} queda excluida de la declaración de cobertura efectiva para el alcance recibido.",
                          x['ID consulta']+' · '+fuente,
                          x['DXQ'],None,co,x['ID consulta'],a['Dx'],idn['ID Dx'],idn['Subestación'],idn['Barra'],idn['Paño'],
                          a['Alimentador'],comuna,origen,fuente])
    visibles=h.max_row
    for col in ('AH','AI','AJ'):
        old={'AH':'Z','AI':'AA','AJ':'AB'}[col]
        for i in range(1,5):
            v=previo[f'{old}{i}'].value
            if v is not None:
                h[f'{col}{i}']=v
    for name,col,length in (('COCausales','AH',3),('COMecanismos','AI',4),('COGeneración','AJ',3)):
        w.defined_names[name].attr_text=f"'{HABITUAL}'!${col}$1:${col}${length}"
    h.column_dimensions.group('I','AJ',hidden=True)
    for k,width in zip('ABCDEFGH',(21,30,26,23,47,24,55,62)):
        h.column_dimensions[k].width=width
    h.freeze_panes='D2'
    h.auto_filter.ref=f'A1:H{visibles}'
    cabecera(h)
    return visibles-1


def ajustar_consultas(w,trabajo):
    q=w[FORMULARIO]
    q['AC5']='Comuna o alcance consultado'
    q['AD5']='Respuesta o causal de ausencia, según la pregunta'
    q['AG5']='Pregunta'
    q['AH5']='Tipo de gestión'
    q['AC4']='Comuna o alcance. Responder lo indicado en la pregunta de esa fila.'
    q['AD4']='Faltantes: usar la causal cuando corresponda. Sobrantes, vigencia y seguimientos: responder en texto libre.'
    q['AE4']='Borradores para revisión. Conservar las claves de consulta.'
    q.column_dimensions['AG'].width=60
    q.column_dimensions['AH'].width=30
    defs={r[31].value for r in q.iter_rows(min_row=6,max_col=32) if r[31].value}
    if not set(trabajo.consultas)<=defs:
        raise ValueError('La consulta nueva requiere integrar la precarga antes de publicar')
    dv=next(d for d in q.data_validations.dataValidation if d.formula1=='COCausales')
    dv.sqref=''
    for n in range(6,q.max_row+1):
        id_=q[f'AF{n}'].value
        if id_ not in trabajo.consultas:
            continue
        x=trabajo.consultas[id_]
        texto=pregunta(x)
        if x['tipo']=='Sobrante':
            texto=texto.replace('cobertura excepcional','una situación excepcional de cobertura')
            texto+=' Si la cobertura no existía al 25-F, indiquen la vigencia y el antecedente disponible.'
        literal(q[f'AG{n}'],texto)
        literal(q[f'AH{n}'],x['tipo'])
        q[f'AG{n}'].alignment=Alignment(wrap_text=True,vertical='top')
        q.row_dimensions[n].height=max(q.row_dimensions[n].height or 0,60)
        if x['tipo']=='Faltante':
            dv.add(f'AD{n}')
    q.auto_filter.ref=f'A5:AH{q.max_row}'
    if len(defs)!=q.max_row-5:
        raise ValueError('Se encontraron consultas repetidas o claves vacías')
    return len(defs)


def consultas(vigente,referencia,out,trabajo,rect):
    w=load_workbook(vigente)
    ref=load_workbook(referencia)
    n=habitual(w,ref,trabajo,rect)
    q=ajustar_consultas(w,trabajo)
    assert w.sheetnames==[HABITUAL,FORMULARIO]
    w.save(out)
    ref.close()
    w.close()
    return {'filas habituales':n,'consultas':q,'rectificaciones CO-08':len(rect)}


def propuestas(datos,out,trabajo):
    """Copia los campos fuente íntegros y documenta su correspondencia de carga."""
    g3='Comunas Con Registro Previo'
    archivos=[]
    candidatas=[]
    for p in sorted((datos/'03_respuestas_recibidas').rglob('*.xlsx')):
        if 'comunas' not in p.name.lower() or p.name.startswith('~'):
            continue
        with p.open('rb') as f:
            w=load_workbook(f,read_only=True,data_only=True)
            if g3 in w.sheetnames:
                s=w[g3]
                rs=[tuple(r) for r in s.iter_rows(min_row=6,values_only=True) if r[0] is not None]
                encabezados=[c.value for c in s[5]][:30]
                for i,r in enumerate(s.iter_rows(min_row=6,values_only=True),6):
                    if isinstance(r[5],(int,float)) and r[6] is not None and r[8] is not None:
                        candidatas.append((p,i,encabezados,r[:30]))
                archivos.append({'archivo':str(p.relative_to(datos)),'sha256':archivo_sha(p),'filas G3':len(rs)})
            else:
                archivos.append({'archivo':str(p.relative_to(datos)),'sha256':archivo_sha(p),'filas G3':0})
            w.close()
    wb=Workbook()
    wb.remove(wb.active)
    casuísticas={('villa dulce','quilpue'):('CO-282-01',4602,'C25-4694','Pendiente de acreditar identidad 4602/23757. Comparar con el RE de VIÑA DEL MAR y decidir operación sin duplicar.'),
                ('maitenes','puchuncavi'):('CO-285-01',4658,'C25-4806','Recepción acreditada. Decidir incorporación, rectificación o apertura por comuna sin duplicar los 2,87 MW de QUINTERO.')}
    revisadas=[]
    for p,i,headers,r in candidatas:
        clave=(normalizar(r[4]),normalizar(r[9]))
        id_,paño,c25,motivo=casuísticas.get(clave,(None,None,None,'Conciliar identidad, consulta y posible duplicidad antes de proponer una operación.'))
        tipo=r[17]
        if tipo not in ('RE','LD'):
            tipo='Tipo pendiente'
        if tipo not in wb.sheetnames:
            s=wb.create_sheet(str(tipo))
            s.append(['Consulta o candidata','Estado de operación','Paño emitido','C25 vigente de comparación',
                      'Fuente XLSX','Hoja','Fila','Validaciones pendientes','ID de cliente RE para 02A',
                      'Barra medidor 02A','Documento / episodio','ID interrupción esperado','EnS de propuesta',*headers])
            cabecera(s)
            s.freeze_panes='E2'
        s=wb[tipo]
        b=trabajo.filas.get(c25,{})
        extra=' Cotejar evento, barras de control y medidor, paño, titularidad, catálogos y cliente RE. C25 definitivo pendiente.'
        fila=[id_,'Pendiente de decisión',paño,c25,str(p.relative_to(datos)),g3,i,motivo+extra,
              None,None,b.get('B'),int(b['A']) if b.get('A') else None,'NO CALCULADO',*r]
        s.append(fila)
        s.column_dimensions['H'].width=70
        s.column_dimensions['E'].width=55
        s.cell(s.max_row,8).alignment=Alignment(wrap_text=True,vertical='top')
        s.row_dimensions[s.max_row].height=64
        revisadas.append({'consulta':id_,'ruta fuente':str(p.relative_to(datos)),'hoja':g3,'fila':i,'datos íntegros':dict(zip(headers,r)),
                          'comparación C25':c25,'comparación':{k:str(v) if v is not None else None for k,v in b.items()},
                          'paño emitido':paño,'reserva':motivo})
    for s in wb:
        s.auto_filter.ref=s.dimensions
    if not wb.sheetnames:
        raise ValueError('El inventario no encontró propuestas con magnitudes y tiempos')
    wb.save(out)
    return {'archivos revisados':archivos,'propuestas':revisadas,'altas aprobadas':0}
