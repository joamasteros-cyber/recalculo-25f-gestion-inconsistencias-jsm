"""Presentación para ingeniería y actualización focalizada del maestro común."""

from collections import Counter, defaultdict
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree as X
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, WB, REL, S, bytes_xml, celdas, filas, relaciones
from .base_comun import normalizar_xml
from .libros_co import relación
from .mecanismos import REGLAS, segundo

CATALOGO = 'Casuísticas ME'
REVISION = 'Libro de validación y gestión de Mecanismos.xlsx'
PAQUETE = 'Paquete técnico H2.2 Mecanismos.zip'
ETIQUETAS = {'E':'Acción requerida','F':'Tratamiento','G':'Estado','H':'Resultado automático','I':'Resultado manual'}


def hora(x):
    d=segundo(x)
    return d.strftime('%d-%m-%Y %H:%M:%S') if d else 'Sin dato acreditado'


def aplicada(campo, c25, historial):
    return historial.get((c25,campo),{}).get('estado') in ('APLICADO','REAPLICACIÓN SIN CAMBIO')


def linea_pendiente(q, historial):
    d=q['dictamen']
    pendientes = [*q['reservas'],d['reserva_respaldo']]
    if d['curso']!='Automático':
        pendientes.append(d['motivo'])
    pendientes.extend(x['motivo'] for campo in ('W','AM','AN') if (
        (x:=historial.get((q['C25'],campo),{})).get('estado')=='RESERVADA'))
    if q['preparación']=='Preparada' and d['normalizacion'] is not None and not aplicada('W',q['C25'],historial):
        pendientes.append('Comprobar la precondición de la corrección horaria.')
    if q['preparación']=='Preparada' and d['mecanismo'] and not aplicada('AM',q['C25'],historial):
        pendientes.append('Revisar la inclusión del mecanismo en el comentario conjunto.')
    return ' '.join(dict.fromkeys(x for x in pendientes if x))


def narrar(q, historial):
    d=q['dictamen']
    c=q['C25']
    regla=d['regla']
    titulo=f'{regla} — {REGLAS[regla]}' if regla else 'Revisión de Mecanismos'
    inicial=f'{hora(q["normalización"])}'
    final=hora(d['normalizacion']) if aplicada('W',c,historial) else inicial
    horario=(f'Normalización {inicial} → {final}. Se conservó disponibilidad.'
             if aplicada('W',c,historial) else f'Se conserva la normalización {inicial} y la disponibilidad.')
    textos=[]
    if d['mecanismo']:
        textos.append(('Respaldo incorporado en candidata: ' if aplicada('AM',c,historial)
                       else 'Respaldo evaluado para este bloque: ')+d['mecanismo']+'.')
    if aplicada('AM',c,historial):
        textos.append('Comentario conjunto de la CLAVE actualizado. El alcance y el texto completo están en el libro de validación.')
    else:
        textos.append('El comentario de esta fila conserva su literal.')
    if aplicada('AN',c,historial):
        textos.append('El respaldo adicional acreditado se incorporó sólo en este C25.')
    else:
        textos.append('Se conserva el respaldo adicional.')
    if d['disponibilidad_alegada']:
        textos.append(f'La disponibilidad informada {hora(d["disponibilidad_alegada"])} queda trazada para revisar.')
    pendiente=linea_pendiente(q,historial)
    if regla=='M05':
        respaldo='Confirmó la recuperación con la barra. La hora de disponibilidad en cálculo determina la corrección'
    elif d['normalizacion'] is not None:
        respaldo='Normalización informada en la respuesta: '+hora(d['normalizacion'])
    else:
        respaldo=d['mecanismo'] or 'Ver los literales recibidos en la evidencia'
    partes=[titulo,
        f'Caso: {q["consumo"] or "Alcance en revisión"} · {q["ID consulta"]}.',
        f'Bloque y alcance: {q["tipo"] or "Tipo por conciliar"} · {c or "C25 por conciliar"} · {q["CLAVE"] or "CLAVE por conciliar"}.',
        f'Datos en cálculo: inicio {hora(q["inicio"])} · disponibilidad {hora(q["disponibilidad"])} · normalización {inicial}.',
        f'Respuesta: {respaldo}.',
        f'Diferencia: {d["motivo"]}',
        f'Acción horaria: {horario}',
        'Acción sobre comentario y respaldo: '+' '.join(textos)]
    if pendiente:
        partes.append(f'Acción manual pendiente: {pendiente}')
    return '\n'.join(partes)


def fichas(decisiones,historial):
    por_id=defaultdict(list)
    for q in decisiones:
        for code in q['IDs ME']:
            por_id[code].append(q)
    salida={}
    for ident,qs in por_id.items():
        estado='Pendiente' if any(linea_pendiente(q,historial) for q in qs) else 'Trabajado'
        curso='Automático' if estado=='Trabajado' else (
            'Insuficiente' if all(q['preparación']=='Insuficiente' for q in qs) else 'Manual')
        textos=[]
        for q in qs:
            t=narrar(q,historial)
            if t not in textos:
                textos.append(t)
        salida[ident]=(curso,estado,'\n\n'.join(textos))
    return salida


def catálogo(decisiones):
    c=Counter(q['dictamen']['regla'] for q in decisiones if q['preparación']=='Preparada')
    w=Workbook()
    s=w.active
    s.append(('Casuística','Condición de aplicación','Evaluaciones preparadas','Estado de ingeniería'))
    for k,v in REGLAS.items():
        s.append((k,v,c[k],'Candidata para revisión independiente'))
    for k,v in (('T01','Equivalencia por cobertura y efecto'),('T02','Protección de cláusulas'),('T03','Composición y réplica por CLAVE')):
        s.append((k,v,None,'Condición transversal'))
    s.append(('Excel de escritorio','Prueba nativa y caché X pendientes',None,'EnS corregida NO CALCULADO'))
    for col,width in enumerate((19,68,28,44),1):
        s.column_dimensions[get_column_letter(col)].width=width
    s.freeze_panes='A2'
    s.auto_filter.ref=s.dimensions
    tmp=BytesIO()
    w.save(tmp)
    with ZipFile(tmp) as zip_:
        sheet=X.fromstring(zip_.read('xl/worksheets/sheet1.xml'))
    for n,r in filas(sheet).items():
        for c in r:
            c.set('s','1' if n==1 else '6')
    return bytes_xml(sheet)


def maestro(origen, salida, decisiones, historial, *, usar_encabezados=False):
    """La autorización del esquema real se recibe de forma explícita."""
    if not usar_encabezados:
        raise ValueError('Pendiente el alcance de escritura F:H en la hoja real de Mecanismos')
    por_caso=fichas(decisiones,historial)
    ejecutadas={}
    preservadas={}
    verificación={}
    with Libro(origen) as b:
        p=b.hojas['Mecanismos']
        if CATALOGO in b.hojas:
            raise ValueError('Ya existe un catálogo ME en la copia vigente')
        sheet=b.parse(p)
        rows=filas(sheet)
        if any(b.valor(celdas(rows[1]).get(c))!=k for c,k in ETIQUETAS.items()):
            raise ValueError('Los encabezados reales del maestro han cambiado')
        for n,r in rows.items():
            if n==1:
                continue
            cs=celdas(r)
            ident=b.valor(cs['A'])
            if not isinstance(ident,str) or not ident.startswith('ME-'):
                continue
            if ident in verificación:
                raise ValueError(f'Ficha de Mecanismos duplicada: {ident}')
            original={k:b.valor(cs.get(k)) for k in ('F','G','H')}
            verificación[ident]={'fila':n,'antes':original,'después':original}
            if ident not in por_caso:
                preservadas[ident]='Ficha sin decisión vinculada en el inventario.'
                continue
            ocupados=[k for k in ('H','I','J','K') if b.valor(cs.get(k)) not in (None,'')
                      or cs.get(k) is not None and cs[k].find(S+'f') is not None]
            for k in ('L','M'):
                if b.valor(cs.get(k)) not in (None,'','Pendiente') or (
                        cs.get(k) is not None and cs[k].find(S+'f') is not None):
                    ocupados.append(k)
            if ocupados:
                preservadas[ident]='Campos con aportes previos: '+', '.join(ocupados)+'.'
                continue
            curso,estado,mensaje=por_caso[ident]
            if len(mensaje)>32767:
                preservadas[ident]='La explicación íntegra excede la capacidad de la celda.'
                continue
            valores={'H':mensaje}
            previo=b.valor(cs.get('G'))
            if previo in ('Pendiente','Falta información',None):
                valores.update({'F':curso,'G':estado})
            valores={k:v for k,v in valores.items() if v!=original[k]}
            cambio_en(r,valores)
            r.set('ht',str(min(409,max(30,15*(mensaje.count('\n')+len(mensaje)//78+1)))))
            r.set('customHeight','1')
            ejecutadas[ident]=valores
            verificación[ident]['después']={**original,**valores}
        faltantes=por_caso.keys()-verificación.keys()
        if faltantes:
            raise ValueError(f'Decisiones sin ficha en el maestro aprobado: {sorted(faltantes)}')
        layout=sheet.find(S+'cols')
        if layout is not None:
            for col in layout:
                if col.get('min')==col.get('max')=='8':
                    col.set('width','84')
                    col.set('customWidth','1')
        ids={x.get('sheetId') for x in b.w.find(S+'sheets')}
        nuevo=max(map(int,ids))+1
        while f'xl/worksheets/sheet{nuevo}.xml' in b.partes:
            nuevo+=1
        cat=f'xl/worksheets/sheet{nuevo}.xml'
        relpath=relaciones(WB)
        rel=b.parse(relpath)
        rid=relación(rel,'worksheet',f'worksheets/sheet{nuevo}.xml')
        X.SubElement(b.w.find(S+'sheets'),S+'sheet',{'name':CATALOGO,'sheetId':str(nuevo),REL+'id':rid})
        content=b.parse('[Content_Types].xml')
        X.SubElement(content,'{'+X.QName(content).namespace+'}Override',
                     PartName='/'+cat,ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
        delta={p:bytes_xml(sheet),WB:bytes_xml(b.w),relpath:bytes_xml(rel),'[Content_Types].xml':bytes_xml(content)}
        with ZipFile(salida,'w',ZIP_DEFLATED,compresslevel=6) as out:
            for item in b.z.namelist():
                out.writestr(item,delta.get(item) if item in delta else b.z.read(item))
            out.writestr(cat,catálogo(decisiones))
    with Libro(origen) as a,Libro(salida) as b:
        assert set(b.hojas)-set(a.hojas)=={CATALOGO}
        assert all(a.z.read(z)==b.z.read(z) for z in a.partes-delta.keys())
        x=filas(a.parse(p))
        y=filas(b.parse(p))
        assert list(x)==list(y)
        for k,r in x.items():
            antes,después=celdas(r),celdas(y[k])
            ident=a.valor(antes.get('A'))
            permitidas=ejecutadas.get(ident,{})
            assert set(antes)<=set(después)
            for col,cell in después.items():
                if col in permitidas:
                    assert b.valor(cell)==permitidas[col]
                else:
                    assert col in antes and normalizar_xml(cell)==normalizar_xml(antes[col])
    return {'fichas comprobadas':len(verificación),'fichas actualizadas':len(ejecutadas),
            'fichas preservadas por aporte o cobertura':sorted(preservadas),'justificación de preservaciones':preservadas,
            'cotejo por ficha':verificación,
            'cambios autorizados':{i:sorted(v) for i,v in ejecutadas.items()},'hoja Comunas':'XML íntegro'}


def tabla(sheet,headers,rows,widths):
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
    for c in sheet[1]:
        c.fill=PatternFill('solid',fgColor='17355C')
        c.font=Font(color='FFFFFF',bold=True)
    for col,width in enumerate(widths,1):
        sheet.column_dimensions[get_column_letter(col)].width=width
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            if isinstance(cell.value,str):
                cell.data_type='s'
            cell.alignment=Alignment(vertical='top',wrap_text=True)
    sheet.freeze_panes='B2'
    sheet.auto_filter.ref=sheet.dimensions


def revisión(salida,decisiones,composiciones,historial,auditoría):
    w=Workbook()
    s=w.active
    s.title='Índice'
    filas=[(k,v,sum(q['dictamen']['regla']==k and q['preparación']=='Preparada' for q in decisiones),
            'Candidata para revisión independiente') for k,v in REGLAS.items()]
    filas += [('Manual','Revisar pendientes por causa.','Bandeja','Aportes humanos preservados'),
              ('Control X','Ver antes, después esperado y resultado original cacheado.','Control X','Pendiente de Excel de escritorio')]
    tabla(s,('Casuística','Contenido','Evaluaciones en candidata','Estado'),filas,(18,63,26,43))
    e=w.create_sheet('Casos')
    tabla(e,('Casuística','Consulta','C25','Resultado y dos acciones','Preparación'),
          ((q['dictamen']['regla'] or 'Revisión',q['ID consulta'],q['C25'],narrar(q,historial),q['preparación'])
           for q in sorted(decisiones,key=lambda q:(q['dictamen']['regla'],q['ID consulta'],q['C25'] or ''))),
          (16,23,20,95,22))
    for row in e.iter_rows(min_row=2):
        e.row_dimensions[row[0].row].height=min(409, max(48,15*(row[3].value.count('\n')+len(row[3].value)//92+1)))
    c=w.create_sheet('Comentarios conjuntos')
    tabla(c,('CLAVE','Literales de origen','Texto de composición','Escrituras verificadas','Pendientes de alcance'),
          ((k,'\n'.join(dict.fromkeys(x['literal'] for x in d['inventario'])),d['texto'],
            sum(aplicada('AM',p,historial) for p in d['destinos']),
            ' · '.join(dict.fromkeys(c['reserva'] for c in d['inventario'] if c['reserva'])))
           for k,d in composiciones.items()),(20,80,85,25,55))
    b=w.create_sheet('Bandeja')
    pendientes=[(linea_pendiente(q,historial),q) for q in decisiones if linea_pendiente(q,historial)]
    tabla(b,('Causa y tarea','Consulta','C25','CLAVE','Pronunciamiento recibido','Estado'),
          ((motivo,q['ID consulta'],q['C25'],q['CLAVE'],vaciar_respuesta(q),q['preparación'])
           for motivo,q in sorted(pendientes,key=lambda a:(a[0],a[1]['ID consulta']))),(65,20,20,20,88,20))
    d=w.create_sheet('Expedientes')
    tabla(d,('Consulta','C25','Comentario emitido','Mecanismo y respaldo vigentes','Fuente y cinco campos recibidos'),
          ((q['ID consulta'],q['C25'],'\n'.join(str(x) for x in q['emitido']),
            f'{literal_visible(q["vigente AM"])}\n{literal_visible(q["vigente AN"])}',vaciar_respuesta(q)) for q in decisiones),
          (20,18,62,65,85))
    t=w.create_sheet('Control X')
    tabla(t,('C25','X cacheado','X esperado antes','X esperado después','Estado'),
          ([x['C25'],x['X cache'],x['X esperado antes'],x['X esperado después'],'Pendiente de recálculo nativo']
           for x in auditoría['control X']),(22,24,24,24,42))
    w.save(salida)


def literal_visible(v):
    return '(Dx. no llena este campo)' if v is None or v=='' else str(v)


def vaciar_respuesta(q):
    traza=[]
    for f in q['fuentes']:
        texto=[]
        for col,v in zip('VWXYZ',f['respuesta']['valores']):
            texto.append(f"{col} · {literal_visible(v)}")
        traza.append(f['respuesta']['origen']+'\n'+'\n'.join(texto))
    return '\n\n'.join(traza)
