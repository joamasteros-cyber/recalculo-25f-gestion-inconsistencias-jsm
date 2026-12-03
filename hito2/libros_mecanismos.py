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
    if 'tareas V2' in q:
        return ' '.join(q['tareas V2'])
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
    if 'presentación V2' in q:
        return q['presentación V2']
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
    con_consulta={q['C25'] for q in decisiones}
    contextos=set()
    for clave,o in composiciones.items():
        for cláusula in o['inventario']:
            if cláusula['reserva'] and 'referentes candidatos' in cláusula:
                contextos.update((cláusula['reserva'],clave,c) for c in
                                 set(cláusula['alcance buscado']+cláusula['portadores'])-con_consulta)
    lista_bandeja=[(motivo,q['ID consulta'],q['C25'],q['CLAVE'],vaciar_respuesta(q),q['preparación'])
                  for motivo,q in sorted(pendientes,key=lambda a:(a[0],a[1]['ID consulta']))]
    lista_bandeja.extend((motivo,'Sin consulta propia',c,clave,
                          'Antecedente histórico en Comentarios conjuntos','Reserva de atribución')
                         for motivo,clave,c in sorted(contextos))
    tabla(b,('Causa y tarea','Consulta','C25','CLAVE','Pronunciamiento recibido','Estado'),
          lista_bandeja,(65,20,20,20,88,20))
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


def explicar_v2(q, ámbito, destino, composición, efectos):
    """Presenta los hechos de la respuesta y distingue la réplica del dictamen propio."""
    from hito1.diagnostico import normalizar
    from .mecanismos import HORAS, neutro
    d=q['dictamen']
    regla=d['regla']
    preparado=q['preparación']=='Preparada'
    c=q['C25']
    razones=list(q['reservas'])
    antigua=q['normalización']
    w=efectos.get((c,'W'))
    an=efectos.get((c,'AN'))
    am=efectos.get((c,'AM'))
    d_alegada=d['disponibilidad_alegada']
    respuestas={}
    n_informadas=set()
    observaciones=[]
    for f in q['fuentes']:
        campos=f['respuesta']['valores']
        v,w_selector,x,y,z=campos
        partes=[]
        if not neutro(w_selector):
            partes.append('Seleccionó «'+str(w_selector)+'»')
        if not neutro(v):
            n=segundo(v)
            if n:
                n_informadas.add(n)
            partes.append('N′ '+(hora(v) if n else 'literal «'+str(v)+'»'))
        if not neutro(x):
            partes.append('Origen declarado «'+str(x)+'»')
        for etiqueta,literal in (('Relato',y),('Detalle del origen o respaldo',z)):
            if not neutro(literal):
                observaciones.append(str(literal))
                partes.append(f'{etiqueta} «{" ".join(str(literal).split())}»')
        respuestas.setdefault(tuple(partes),[]).append(f['respuesta']['origen'].split(' · ')[-1])
    recibidas=['; '.join(r) if r else 'Los cinco campos de alcance de la respuesta están vacíos.'
               for r in respuestas]
    if not recibidas:
        recibidas=['Falta vincular un pronunciamiento a este C25 y a la consulta original.']
    elif len(q['fuentes'])>1 and not preparado:
        recibidas.insert(0,'Los literales siguientes corresponden a las respuestas candidatas del grupo. Su asignación sigue pendiente.')
    if d_alegada:
        recibidas.append('Hora de disponibilidad mencionada en el expediente: '+hora(d_alegada)+'.')
    d_vigente=segundo(q['disponibilidad'])
    n_original=segundo(antigua)
    diferencia=d['motivo']
    tarea_alternativa=''
    relatos=normalizar(' '.join(observaciones))
    horas=sorted({m[0] for y in observaciones for m in HORAS.finditer(y)})
    if n_informadas and len(n_informadas)==1 and d_vigente:
        n=n_informadas.copy().pop()
        if n<d_vigente:
            diferencia=f'N′ {hora(n)} es anterior a D vigente {hora(d_vigente)} y no resuelve por sí sola la observación.'
            if d_alegada and segundo(d_alegada) and segundo(d_alegada)<n:
                diferencia+=f' N′ es posterior a la D′ alegada {hora(d_alegada)}.'
    if not preparado and regla=='M05':
        diferencia='El selector de barra está registrado. '+(' '.join(razones) or diferencia)
        if 'diez minutos' in normalizar(diferencia) and d_vigente and n_original:
            diferencia+=f' Entre N y D del cálculo transcurren {int((d_vigente-n_original).total_seconds()//60)} minutos completos.'
    elif w and regla=='M05':
        diferencia=f'N original {hora(antigua)} es anterior a D {hora(q["disponibilidad"])}. El selector y sus antecedentes acreditan N igual a D.'
    elif preparado and regla=='M06':
        diferencia=f'N′ {hora(d["normalizacion"])} es compatible con D {hora(q["disponibilidad"])} y D′ {hora(d_alegada)}. La controversia sobre D permanece pendiente.'
    elif preparado and regla=='M07':
        diferencia=f'N {hora(antigua)} es anterior a D y D′ {hora(d_alegada)}. El respaldo acreditado corresponde al consumo de este bloque.'
    elif w:
        diferencia=f'N original {hora(antigua)} es anterior a D. La corrección acreditada a {hora(w["posterior"]["literal"])} es compatible con D {hora(q["disponibilidad"])}.'
    if not preparado and not regla and not n_informadas:
        if 'interrupcion' in relatos and any(t in relatos for t in ('dos eventos','segundo evento','primera normalizacion')):
            diferencia='El relato distingue episodios de reposición. Falta acreditar que el inicio, la disponibilidad y la normalización correspondan al mismo episodio del C25.'
            tarea_alternativa='Cruzar por fecha y secuencia las desconexiones y reposiciones de la distribuidora con la disponibilidad en cálculo para identificar el episodio del C25.'
        elif 'barra' in relatos and horas and ('disponib' in relatos or 'recuperada barra' in relatos) and 'ratifica' not in relatos:
            diferencia=f'El relato menciona la barra a {" / ".join(horas)}. No queda acreditada una nueva hora de normalización del consumo frente a D {hora(q["disponibilidad"])}.'
            tarea_alternativa='Cotejar el registro de maniobras de la barra y localizar la normalización del consumo de este C25 en el mismo episodio.'
    if w:
        acción=f'W pasó de {hora(antigua)} a {hora(w["posterior"]["literal"])}. D se conserva.'
    elif regla=='M09' and preparado:
        acción='Se comprobó igualdad al segundo de N y D. Se conservan los seriales originales.'
    else:
        acción=f'Se conservan N {hora(antigua)} y D {hora(q["disponibilidad"])}.'
    notas=[]
    if am:
        propias=[l for l in composición.get('inventario',[]) if c in l['resueltos']]
        if propias:
            notas.append('Se retiró la observación de recuperación anterior a la disponibilidad para este C25. El comentario mantiene los antecedentes y pendientes de los demás alcances.')
        elif d['mecanismo'] and preparado:
            notas.append('El comentario incorpora el mecanismo acreditado para este alcance: '+d['mecanismo']+'.')
        else:
            notas.append('Se materializó el comentario conjunto de la CLAVE. Esta réplica no implica una corrección propia de horario ni acredita un mecanismo para el bloque.')
    elif not neutro(destino.get('AM V2',q['vigente AM'])):
        notas.append('Se conserva el literal de su alcance: «'+str(destino.get('AM V2',q['vigente AM']))+'».')
    else:
        notas.append('Se conserva el comentario vigente de este alcance.')
    if an:
        notas.append('AN incorpora sólo para este C25 «'+str(an['posterior']['literal'])+'».')
    else:
        notas.append('El respaldo adicional AN se conserva.')
    tareas=razones[:]
    if not preparado:
        if q['ID consulta']=='ME-1074-01':
            tareas.append(f'Validar con el registro de maniobras si la barra estuvo disponible a {hora(d_alegada)}. Determinar si esa evidencia habilita reconsiderar la N′ {hora(next(iter(n_informadas),None))}.')
        elif q['ID consulta']=='ME-1061-01':
            tareas.append('Delimitar qué clientes, cobertura, potencia y duración del grupo de 175 kW en Carrizal Bajo corresponden al C25 consultado.')
        elif not razones or d['curso']!='Automático':
            tareas.append(tarea_alternativa or d['motivo'])
    if preparado and d_alegada:
        tareas.append(f'Contrastar D′ {hora(d_alegada)} con D vigente {hora(q["disponibilidad"])} en los registros de maniobra de la barra. La acción ME acreditada es independiente.')
    if d['reserva_respaldo']:
        tareas.append(d['reserva_respaldo'])
    tareas.extend(r['tarea'] for r in destino.get('reservas',[]))
    tareas=list(dict.fromkeys(tareas))
    cab=(f'{regla} — {REGLAS[regla]}' if preparado and regla else
         'M05 — Selección de recuperación con barra pendiente de conciliación' if regla=='M05' else
         f'{regla} — Alcance reservado: {REGLAS[regla]}' if regla else 'Revisión de Mecanismos')
    ámbito_visible=' · '.join(str(ámbito[k]) for k in ('tipo','comuna','cliente') if ámbito.get(k) not in (None,''))
    salida=[cab,
            f'Caso: {q["distribuidora V2"]} · {q["consumo"] or "alcance por conciliar"} · {", ".join(q["IDs ME"])} · {q["ID consulta"]} · {c or "C25 por conciliar"}.',
            f'Bloque y alcance: {q["CLAVE"] or "CLAVE por conciliar"} · {ámbito_visible or "ámbito por conciliar"} · EAF 089-2025, interrupción 2451.',
            f'Datos en cálculo: inicio {hora(q["inicio"])}; disponibilidad {hora(q["disponibilidad"])}; normalización original {hora(antigua)}.',
            'Respuesta de la distribuidora: '+' | '.join(recibidas),
            'Diferencia: '+diferencia,
            'Acción horaria: '+acción,
            'Acción sobre comentario y respaldo: '+' '.join(notas)]
    if tareas:
        salida.append('Acción manual pendiente: '+' '.join(tareas))
    return '\n'.join(salida), tareas


def agrupar_presentaciones(decisiones):
    textos=list(dict.fromkeys(q['presentación V2'] for q in decisiones))
    if len(textos)<=1:
        return textos[0]
    títulos=[]
    campos=defaultdict(lambda:defaultdict(set))
    for q in decisiones:
        título,*líneas=q['presentación V2'].split('\n')
        títulos.append(título)
        for línea in líneas:
            etiqueta,_,texto=línea.partition(': ')
            campos[etiqueta][texto].add(q['C25'] or 'C25 por conciliar')
    resultado=[' / '.join(dict.fromkeys(títulos))]
    for etiqueta,v in campos.items():
        alternativas=[]
        for texto,casos in v.items():
            marca=', '.join(sorted(casos))
            alternativas.append(f'{texto} [{marca}]' if len(v)>1 and etiqueta!='Caso' else texto)
        resultado.append(etiqueta+': '+' | '.join(alternativas))
    if sum(len(r) for r in resultado)>2000:
        ids=', '.join(sorted({q['ID consulta'] for q in decisiones}))
        resultado.append(f'Consulta por bloque: libro de validación, hojas Casos y Expedientes, {ids}.')
    return '\n'.join(resultado)


def maestro_v2(referencia, vigente, salida, decisiones):
    """Actualiza H sobre V1 y preserva una edición posterior por ficha."""
    por_id=defaultdict(list)
    for q in decisiones:
        for ident in q['IDs ME']:
            por_id[ident].append(q)
    registros={}
    with Libro(referencia) as b, Libro(vigente) as l:
        if CATALOGO not in l.hojas or b.hojas!=l.hojas:
            raise ValueError('El maestro V1 requiere sus hojas y el catálogo ME vigente')
        ruta=l.hojas['Mecanismos']
        doc=l.parse(ruta)
        originales=filas(b.parse(ruta))
        actual=filas(doc)
        if list(originales)!=list(actual) or any(l.valor(celdas(actual[1]).get(c))!=k for c,k in ETIQUETAS.items()):
            raise ValueError('Se alteró el esquema del maestro')
        for n,fila in actual.items():
            if n==1:
                continue
            c=celdas(fila)
            p=celdas(originales[n])
            ident=l.valor(c.get('A'))
            if ident!=b.valor(p.get('A')) or ident in registros or ident not in por_id:
                raise ValueError(f'Ficha fuera del corte {ident}')
            nuevo=agrupar_presentaciones(por_id[ident])
            if len(nuevo)>32767:
                raise ValueError(f'La explicación íntegra de {ident} no cabe en H')
            antes={k:b.valor(p.get(k)) for k in 'FGH'}
            visto={k:l.valor(c.get(k)) for k in 'FGH'}
            aportes=[k for k in 'FGH' if visto[k]!=antes[k] and not (k=='H' and visto[k]==nuevo)]
            aportes.extend(k for k in 'IJKLM' if l.valor(c.get(k))!=b.valor(p.get(k)))
            if aportes:
                registros[ident]={'fila':n,'antes':antes,'después':visto,'estado':'Preservada',
                                   'motivo':'Aportes posteriores en '+', '.join(aportes)}
                continue
            if visto['H']!=nuevo:
                cambio_en(fila,{'H':nuevo})
                fila.set('ht',str(min(409,max(30,15*(nuevo.count('\n')+len(nuevo)//76+1)))))
                fila.set('customHeight','1')
            registros[ident]={'fila':n,'antes':antes,'después':{**visto,'H':nuevo},'estado':'Explicada'}
        if set(por_id)!=set(registros):
            raise ValueError('El universo ME no coincide con las explicaciones')
        with ZipFile(salida,'w',ZIP_DEFLATED,compresslevel=6) as z:
            for parte in l.z.namelist():
                z.writestr(parte,bytes_xml(doc) if parte==ruta else l.z.read(parte))
    return registros
