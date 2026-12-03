"""Materialización focalizada de la ligera y presentación de Mecanismos."""

from collections import defaultdict
from copy import deepcopy
from shutil import copyfile
from textwrap import wrap

from lxml import etree as X

from hito1.diagnostico import normalizar
from hito1.exportacion_v6 import AUX_ME_V3, cambio_en
from hito1.motor_v6 import Libro, S, bytes_xml, celdas, filas
from .base_comun import COLUMNAS, TABLA, reempaquetar
from .base_mecanismos import celda_estable, indexar, localizar
from .libros_mecanismos import ETIQUETAS
from .mecanismos import REGLAS, neutro, segundo
from .plan_mecanismos_v3 import NEUTRO

EXTENSIÓN = dict(zip(('BF','BG','BH','BI','BJ'), AUX_ME_V3))
FORMATO_HORA = 'dd/mm hh:mm:ss'
ESTILOS = 'xl/styles.xml'


def esquema(libro):
    hoja, ruta_t, tabla = libro.tabla(TABLA)
    if ':BJ' not in tabla.get('ref', ''):
        ruta_h, _, _, v2 = localizar(libro)
        if not v2:
            raise ValueError('Se requiere la extensión ME vigente')
        return ruta_h, ruta_t, tabla, False
    cols = tabla.find(S+'tableColumns')
    if ([c.get('name') for c in cols][52:] != ['ID registro', *COLUMNAS.values(), *EXTENSIÓN.values()]
            or len(cols) != 62 or cols.get('count') != '62'
            or tabla.get('ref') != 'A4:BJ7660'
            or tabla.find(S+'autoFilter').get('ref') != tabla.get('ref')):
        raise ValueError('Extensión ME V3 o filtro incompatibles')
    return libro.hojas[hoja], ruta_t, tabla, True


def ancho(doc, número, width):
    cols = doc.find(S+'cols')
    for i, col in enumerate(cols):
        a, b = map(int, (col.get('min'), col.get('max')))
        if a <= número <= b:
            col.set('min', str(número))
            col.set('max', str(número))
            if a < número:
                izq = deepcopy(col)
                izq.set('min', str(a))
                izq.set('max', str(número-1))
                cols.insert(i, izq)
                i += 1
            if número < b:
                der = deepcopy(col)
                der.set('min', str(número+1))
                der.set('max', str(b))
                cols.insert(i+1, der)
            col.attrib.pop('bestFit', None)
            col.set('width', str(width))
            col.set('customWidth', '1')
            return
    X.SubElement(cols, S+'col', min=str(número), max=str(número), width=str(width), customWidth='1')


def estilo(styles, origen, *, formato=None, ajuste=False):
    xfs = styles.find(S+'cellXfs')
    xf = deepcopy(xfs[int(origen)])
    if formato:
        fmts = styles.find(S+'numFmts')
        identificador = next((f.get('numFmtId') for f in fmts if f.get('formatCode') == formato), None)
        if identificador is None:
            identificador = str(1+max([163, *(int(f.get('numFmtId')) for f in fmts)]))
            X.SubElement(fmts, S+'numFmt', numFmtId=identificador, formatCode=formato)
            fmts.set('count', str(len(fmts)))
        xf.set('numFmtId', identificador)
        xf.set('applyNumberFormat', '1')
    if ajuste:
        align = xf.find(S+'alignment')
        if align is None:
            align = X.Element(S+'alignment')
            xf.insert(0, align)
        align.set('vertical', 'top')
        align.set('wrapText', '1')
        xf.set('applyAlignment', '1')
    for i, existente in enumerate(xfs):
        if X.tostring(existente, method='c14n') == X.tostring(xf, method='c14n'):
            return str(i)
    xfs.append(xf)
    xfs.set('count', str(len(xfs)))
    return str(len(xfs)-1)


def aplicar_ligera(referencia, vigente, salida, congelado, plan, destinos, dependencias):
    conflictos = {}
    cambios = {}
    with Libro(vigente) as l, Libro(referencia) as b:
        ruta_h, ruta_t, t, extendida = esquema(l)
        doc = l.parse(ruta_h)
        origen = indexar(b, b.parse(ruta_h))
        actual = indexar(l, doc)
        if list(actual) != list(origen) or list(actual) != list(congelado):
            raise ValueError('Universo de C25 modificado')
        styles = l.parse(ESTILOS)
        fechas = estilo(styles, 0, formato=FORMATO_HORA)
        ajuste = estilo(styles, 0, ajuste=True)
        def valor(c, k):
            return l.valor(celdas(actual[c]).get(k))
        # Las dependencias de composición usan el valor almacenado, incluso
        # cuando en pantalla dos seriales muestran el mismo instante.
        afectados = {c for c in actual if any(not celda_estable(valor(c,k), congelado[c][k]) for k in ('U','V','W'))}
        if not extendida:
            cols = t.find(S+'tableColumns')
            cols[-1].set('name', EXTENSIÓN['BI'])
            X.SubElement(cols, S+'tableColumn', id=str(1+max(int(x.get('id')) for x in cols)), name=EXTENSIÓN['BJ'])
            cols.set('count', str(len(cols)))
            t.set('ref', t.get('ref').replace(':BI', ':BJ'))
            t.find(S+'autoFilter').set('ref', t.get('ref'))
            cambio_en(filas(doc)[4], {k: EXTENSIÓN[k] for k in ('BI','BJ')})
            doc.find(S+'dimension').set('ref', 'A1:BJ7660')
            filtro = doc.find(S+'autoFilter')
            if filtro is not None:
                filtro.set('ref', filtro.get('ref').replace(':BI', ':BJ'))
            ancho(doc, 61, 25)
            ancho(doc, 62, 52)
        for c, fila in actual.items():
            meta = plan.get(c, {})
            if not meta and c not in afectados and all(celda_estable(valor(c,k), congelado[c][k])
                                                      for k in ('AM','AN',*EXTENSIÓN)):
                continue
            vs = {k: valor(c,k) for k in ('AM','AN',*EXTENSIÓN)}
            diferencia = [k for k, v in vs.items() if not celda_estable(v, congelado[c][k])
                          and not (extendida and k in meta and celda_estable(v, meta[k]))]
            destino = destinos.get(c, {})
            dependencia = (destino.get('alcance congelado')
                           and bool(afectados & dependencias[destino['CLAVE']]))
            if diferencia or dependencia or c in afectados:
                conflictos[c] = {'estado': 'Reserva localizada', 'celdas': diferencia,
                                 'dependencia horaria': bool(dependencia or c in afectados),
                                 'vigente': vs}
                continue
            delta = {k: v for k, v in meta.items() if not celda_estable(vs[k], v)}
            if delta:
                cambio_en(fila, delta)
                cambios[c] = delta
            for k, s in (('BI', fechas), ('BJ', ajuste)):
                if k in meta and meta[k] is not None:
                    celdas(fila)[k].set('s', s)
        if cambios or not extendida:
            reempaquetar(vigente, salida, {ruta_h: bytes_xml(doc), ruta_t: bytes_xml(t), ESTILOS: bytes_xml(styles)})
        else:
            copyfile(vigente, salida)
    return cambios, conflictos


def horas_v3(q, normalización):
    d = q['dictamen']
    datos = (q['inicio'], q['normalización'], q['disponibilidad'], normalización,
             d['disponibilidad_alegada'], *(f['respuesta']['valores'][0] for f in q['fuentes']))
    días = {x.date() for v in datos if (x := segundo(v))}
    formato = '%d/%m %H:%M:%S' if len(días)>1 else '%H:%M:%S'
    return lambda v: segundo(v).strftime(formato) if segundo(v) else 'sin dato acreditado'


def duración(a, b):
    segundos = int(abs((b-a).total_seconds()))
    m, s = divmod(segundos, 60)
    h, m = divmod(m, 60)
    return ' y '.join(p for p in (f'{h} h' if h else '', f'{m} min' if m else '', f'{s} s' if s else '') if p) or '0 s'


def respuesta_v3(q, hora, preparado):
    d = q['dictamen']
    respuestas = []
    campos = []
    for f in q['fuentes']:
        n, selector, origen, relato, detalle = f['respuesta']['valores']
        campos.append((n, selector, origen, relato, detalle))
        frases = []
        if not neutro(selector):
            if selector == 'Recuperación con la disponibilidad de la barra' and d['regla']=='M05' and preparado and neutro(n) and neutro(relato):
                frases.append('Informa que la recuperación se produjo con la disponibilidad de la barra. No informa una hora de normalización corregida')
            else:
                frases.append(f'Selección «{selector}»')
        if not neutro(n):
            frases.append(f'Normalización corregida informada a {hora(n)}' if segundo(n) else f'Hora consignada «{n}»')
        if not neutro(origen):
            frases.append(f'Origen declarado «{origen}»')
        if not neutro(relato):
            frases.append('«'+' '.join(str(relato).split())+'»')
        if not neutro(detalle):
            frases.append(f'Detalle del respaldo «{detalle}»')
        respuestas.append('. '.join(frases)+'.' if frases else 'Los cinco campos de respuesta están vacíos.')
    if not respuestas:
        respuestas.append('No hay un pronunciamiento vinculado inequívocamente al bloque.')
    if q['grupo'] and not preparado:
        respuestas.insert(0, 'Respuestas del grupo con asignación individual pendiente.')
    return ' '.join(dict.fromkeys(respuestas)), campos


def explicar(q, original, v2, final, destino, composición, conflictos):
    c = q['C25']
    d = q['dictamen']
    regla = d['regla']
    propio = q['preparación']=='Preparada' and c not in conflictos
    n, barra, aplicado = (segundo(v) for v in (q['normalización'], q['disponibilidad'], final.get('W')))
    hora = horas_v3(q, final.get('W'))
    respuesta, campos = respuesta_v3(q, hora, propio)
    relatos = normalizar(' '.join(str(p[3] or '') for p in campos))
    if q['ID consulta']=='ME-1061-01' and '175 kw' in relatos and 'carrizal bajo' in relatos:
        respuesta = ('Seleccionó recuperación con la barra. Informa normalización total el 26/02 a las 03:15 '
                     'y recuperación parcial de Carrizal Bajo (Huasco) el 25/02 a las 17:11 con un generador '
                     'de 175 kW de la distribuidora, limitado a esa localidad. Detalle íntegro en Expedientes.')
    n_dichas = {segundo(p[0]) for p in campos if segundo(p[0])}
    n_dicha = next(iter(n_dichas)) if len(n_dichas)==1 else None
    d_dicha = d['disponibilidad_alegada']
    diferente = bool(n and barra and n<barra)
    dif = f'La normalización registrada antecede en {duración(n,barra)} a la disponibilidad.' if diferente else d['motivo']
    if propio:
        if regla in ('M01','M02','M07'):
            med = 'generación local' if regla in ('M01','M07') else 'traspaso de carga'
            dif = f'El respaldo de {med} explica la recuperación de este bloque antes de la disponibilidad.'
        elif regla in ('M03','M04b','M06','M08') and aplicado:
            condición = 'coincide al segundo con' if aplicado==barra else 'es posterior a'
            dif += f' La normalización acreditada {condición} la disponibilidad en cálculo.'
            if regla=='M04b':
                dif += ' La hora del comentario corresponde exclusivamente al bloque LD C25-6720.'
            if regla=='M06' and d_dicha:
                dif += f' También es compatible con la disponibilidad alegada a {hora(d_dicha)}.'
            if regla=='M08':
                dif += ' La hora anterior corresponde a una recuperación parcial ajena en Carrizal Bajo, Huasco.'
        elif regla=='M04a':
            dif += ' La normalización informada coincide con la disponibilidad.'
        elif regla=='M09':
            dif = 'Normalización y disponibilidad coinciden al segundo. La verificación no genera escritura.'
    elif 'segundo evento' in relatos and 'primero' in relatos and n and barra:
        dif = f'Según la distribuidora, la normalización de {hora(n)} corresponde al primer evento y la disponibilidad de {hora(barra)} al segundo. Falta conciliar qué horas corresponden al bloque.'
    elif n_dicha and barra and n_dicha<barra:
        dif = f'La normalización informada a {hora(n_dicha)} aún antecede en {duración(n_dicha,barra)} a la disponibilidad en cálculo.'
    elif q['grupo'] and not propio:
        dif += ' La identificación del consumo debe verificarse dentro de la consulta agrupada.'
    if q['ID consulta']=='ME-1061-01' and '175 kw' in relatos:
        dif = 'La primera hora corresponde a cobertura parcial. Falta acreditar qué parte del consumo consultado se recuperó con ese grupo y por cuánto tiempo.'
    if d_dicha and not propio:
        dif += f' Se alega disponibilidad a {hora(d_dicha)}.'
    if c in conflictos:
        dif += ' Hay una edición posterior preservada en la ligera. Se reserva su efecto dependiente.'
    if c in ('C25-2408','C25-2411') and not propio:
        dif += ' El selector de barra no acredita el alcance LD del bloque de las 23:00.'
    movió_w = final.get('W') != original.get('W')
    am = final.get('AM')
    movió_am = am != original.get('AM')
    retiradas = [h for h in composición.get('inventario y actuaciones', []) if c in h.get('resueltos', [])]
    material = am not in (None, '', NEUTRO)
    if am==NEUTRO:
        acción_am = ('Se retira la observación de este bloque. ' if movió_am and retiradas else
                     'El alegato de disponibilidad se conserva en el expediente. ' if d_dicha and v2.get('AM')!=am else '')
        acción_am += 'Resultado: NO APLICA.'
    elif am in (None, ''):
        acción_am = 'Se conserva la celda sin comentario.'
    elif am in ('Traspaso de Carga.', 'Generación local.'):
        acción_am = am
    elif movió_am:
        if propio and regla in ('M01','M02','M07'):
            acción_am = 'Se incorpora el mecanismo acreditado para este bloque y se conservan las otras cláusulas vigentes.'
        elif propio and retiradas:
            acción_am = 'Se retira la observación resuelta de este bloque y se conservan las cláusulas materiales independientes.'
        else:
            acción_am = 'Se conserva el alcance pendiente en el comentario conjunto. La réplica no acredita la resolución de este bloque.'
        if c in ('C25-2408','C25-2411'):
            acción_am += ' Continúa pendiente el bloque LD de las 23:00.'
    else:
        acción_am = 'Se conserva el comentario original.'
        if regla=='M03' and c=='C25-1544':
            acción_am += ' Contiene los respaldos de generación de los bloques de las 16:56 y 18:35.'
        elif propio and regla=='M04a' and material:
            acción_am += ' El respaldo pertenece a otros bloques y no acredita un mecanismo propio.'
        elif not propio and material:
            acción_am += ' La observación de cálculo sigue pendiente pese al pronunciamiento recibido.'
    tareas = list(dict.fromkeys(q['tareas V2']))
    if c in conflictos:
        tareas.append('Conciliar la edición vigente con el antecedente congelado antes de aplicar cambios.')
    if not propio and not tareas:
        tareas.append(d['motivo'])
    if propio and d_dicha and not any('D′' in t for t in tareas):
        tareas.append(f'Cotejar la disponibilidad informada a {hora(d_dicha)} con los registros de maniobra. Se conserva la disponibilidad en cálculo.')
    if propio and regla=='M08':
        tareas.append('Conciliar clientes, potencia y duración de la recuperación parcial en Carrizal Bajo con los bloques de Huasco pendientes.')
    if regla=='M04b' and propio:
        acción_w = f'{hora(n)} → {hora(aplicado)}, sólo en C25-6720.'
    elif movió_w and n and aplicado:
        acción_w = f'{hora(n)} → {hora(aplicado)}.'
    else:
        acción_w = f'Se mantiene {hora(n)}.' if n else 'Se conservan los valores vigentes.'
    for r in destino.get('reservas', []):
        if r.get('tarea') and r['tarea'] not in tareas:
            tareas.append(r['tarea'])
    cab = f'{regla} — {REGLAS[regla]}' if regla else 'Revisión de Mecanismos'
    if not propio and regla=='M05':
        cab = 'M05 — Selección de recuperación con barra pendiente de conciliación'
    elif not propio and regla:
        cab = f'{regla} — Alcance reservado'
    lines = [cab, '', f'Normalización en cálculo: {hora(n)}.', f'Disponibilidad de barra: {hora(barra)}.',
             '', 'Respuesta Dx: '+respuesta, '', 'Diferencia: '+dif, '',
             'Acción correctiva:' if propio else 'Acción automática:',
             '• Normalización: '+acción_w, '• Comentario de mecanismo: '+acción_am]
    if v2.get('AN') != final.get('AN'):
        lines.append('• Respaldo adicional: NO APLICA. El detalle recibido se conserva en el expediente.')
    if tareas:
        lines.extend(('', ('Seguimiento independiente: ' if propio else 'Acción manual pendiente: ')+' '.join(dict.fromkeys(tareas))))
    return '\n'.join(lines)


def altura(texto):
    return 15 * sum(max(1,len(wrap(línea, 73))) for línea in texto.split('\n')) + 7


def rico(celda, texto):
    inline = celda.find(S+'is')
    inline.remove(inline.find(S+'t'))
    for i, línea in enumerate(texto.split('\n')):
        if i:
            línea = '\n'+línea
        etiqueta, separador, resto = línea.partition(':')
        if etiqueta.strip().lstrip('• ') not in {
            'Normalización en cálculo','Disponibilidad de barra','Respuesta Dx','Diferencia',
            'Acción correctiva','Acción automática','Normalización','Comentario de mecanismo',
            'Respaldo adicional','Seguimiento independiente','Acción manual pendiente','Detalle por bloque',
        }:
            separador = ''
        partes = [(línea, True)] if i==0 or ' — ' in línea and not separador else (
                 [(etiqueta+separador, True), (resto, False)] if separador else [(línea, False)])
        for cadena, negrita in partes:
            if not cadena:
                continue
            run = X.SubElement(inline, S+'r')
            if negrita:
                X.SubElement(X.SubElement(run, S+'rPr'), S+'b')
            t = X.SubElement(run, S+'t', {'{http://www.w3.org/XML/1998/namespace}space':'preserve'})
            t.text = cadena


def agrupar(qs, explicaciones):
    textos = list(dict.fromkeys(explicaciones[(q['ID consulta'],q['C25'])] for q in qs))
    if len(textos)==1:
        return textos[0]
    candidatos = []
    for texto in textos:
        relativos = [q for q in qs if explicaciones[(q['ID consulta'],q['C25'])]==texto]
        ids = ', '.join(sorted({q['C25'] or q['ID consulta'] for q in relativos}))
        candidatos.append((ids, texto))
    completo = '\n\n'.join(f'{ids} · {texto}' for ids, texto in candidatos)
    if altura(completo)<=409:
        return completo
    ids = ', '.join(sorted({q['ID consulta'] for q in qs}))
    # Presentación agrupada de hechos, acciones y tareas. Cada evaluación
    # conserva en Casos su respuesta y explicación completas.
    por_línea = defaultdict(list)
    for bloque, texto in candidatos:
        for linea in texto.split('\n')[1:]:
            if linea.strip():
                por_línea[linea].append(bloque)
    síntesis = [' / '.join(dict.fromkeys(t.splitlines()[0] for t in textos)), '']
    for línea, bloques in por_línea.items():
        if len(bloques)==len(candidatos):
            síntesis.append(línea)
        elif not línea.startswith('Respuesta Dx:'):
            síntesis.append(f'{línea} [{", ".join(dict.fromkeys(bloques))}]')
    resumen = ' '.join(dict.fromkeys(l.split('Respuesta Dx: ',1)[-1] for l in por_línea if l.startswith('Respuesta Dx:')))
    línea_respuesta = 'Respuesta Dx: '+resumen
    síntesis.insert(4, línea_respuesta)
    if altura('\n'.join(síntesis))>380:
        síntesis[4] = 'Respuesta Dx: '+ ' '.join(f'{t[0]}: {t[1]}' for t in
            ((b, next(l.split(': ',1)[-1].split('. ')[0] for l in s.splitlines() if l.startswith('Respuesta Dx:')))
             for b,s in candidatos))
    síntesis.extend(('', f'Detalle por bloque: libro de validación, hoja Casos, {ids}.'))
    return '\n'.join(síntesis)


def aplicar_maestro(referencia, vigente, salida, decisiones, explicaciones):
    por_id = defaultdict(list)
    for q in decisiones:
        for ident in q['IDs ME']:
            por_id[ident].append(q)
    registros = {}
    ediciones = 0
    with Libro(referencia) as b, Libro(vigente) as l:
        ruta = l.hojas['Mecanismos']
        if b.hojas != l.hojas:
            raise ValueError('Se alteraron las hojas del maestro')
        doc = l.parse(ruta)
        originales = filas(b.parse(ruta))
        actual = filas(doc)
        if list(originales)!=list(actual) or any(l.valor(celdas(actual[1]).get(c))!=k for c,k in ETIQUETAS.items()):
            raise ValueError('Se alteraron los encabezados de Mecanismos')
        styles = l.parse(ESTILOS)
        estilo_h = {}
        ancho(doc, 8, 75)
        for n, fila in actual.items():
            if n==1:
                continue
            c = celdas(fila)
            antes = celdas(originales[n])
            id_ = l.valor(c.get('A'))
            if id_ != b.valor(antes.get('A')) or id_ not in por_id or id_ in registros:
                raise ValueError(f'Ficha fuera del universo ME: {id_}')
            nuevo = agrupar(por_id[id_], explicaciones)
            cambios_humanos = [k for k in 'EFGHIJKLM' if l.valor(c.get(k))!=b.valor(antes.get(k))
                               and not (k=='H' and l.valor(c.get(k))==nuevo)]
            if cambios_humanos:
                registros[id_] = {'fila': n, 'estado': 'Preservada', 'campos': cambios_humanos, 'H': l.valor(c.get('H'))}
                continue
            if len(nuevo)>32767:
                raise ValueError(f'La explicación excede la capacidad de H: {id_}')
            alto = altura(nuevo)
            if alto>409:
                alto = 409
            if l.valor(c.get('H'))!=nuevo:
                anterior = c.get('H')
                formato = anterior.get('s','0') if anterior is not None else '0'
                if formato not in estilo_h:
                    estilo_h[formato] = estilo(styles, formato, ajuste=True)
                cambio_en(fila, {'H': nuevo})
                celda = celdas(fila)['H']
                rico(celda, nuevo)
                celda.set('s', estilo_h[formato])
                fila.set('ht', str(alto))
                fila.set('customHeight', '1')
                ediciones += 1
            registros[id_] = {'fila': n,'estado': 'Explicada', 'H': nuevo, 'altura': alto,
                              'líneas estimadas': (altura(nuevo)-7)//15}
        if set(registros)!=set(por_id):
            raise ValueError('Fichas ME sin explicación o justificación')
        if ediciones:
            reempaquetar(vigente, salida, {ruta: bytes_xml(doc), ESTILOS: bytes_xml(styles)})
        else:
            copyfile(vigente, salida)
    return registros, ediciones
