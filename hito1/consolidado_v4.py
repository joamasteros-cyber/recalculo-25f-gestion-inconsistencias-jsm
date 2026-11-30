"""Consolidación vertical en las ocho plantillas de emisión y un índice de excepciones."""

from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import PurePosixPath
import re
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree as X
from openpyxl.formula import Tokenizer
from openpyxl.styles.numbers import BUILTIN_FORMATS, is_date_format
from openpyxl.formula.translate import Translator
from openpyxl.utils.cell import get_column_letter, range_boundaries
import xlsxwriter

from .conciliacion_v4 import EXCLUIDO
from .diagnostico import PENDIENTE, indice_encabezados, presente
from .formularios import normalizar
from .inventario import inventariar
from .maestros import EJES
from .plantillas import (SS, Estilos, Libro, Montaje, TITULOS, agregar_ids, ancho,
                         celdas, contenido, filas_xml, nombre, raiz, tiene_valor)

EXCEPCIONES = 'Respuestas fuera de formato'
CAB_EXCEPCIONES = ('ID común', 'Dx', 'Eje', 'Antecedente recibido', 'Motivo')
DX_RECEPCION = {'EEC': 'EEC Colina', 'Enel': 'Enel Distribución', 'EEPA': 'EEPA', 'Socoepa': 'Socoepa'}
CAMPOS_ESPACIO = {
    'G1': {10, 11}, 'A3': set(range(21, 26)),
    'RE': {4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 20, 21, 22, 23, 24},
    'LD': {4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 18, 19, 20, 21, 22, 23, 24, 25, 26},
    'G3': {5, 6, 7, 8, 10, 11, 12, 13, 14, 20, 21, 22, 23, 24, 29},
}


@dataclass(frozen=True)
class Formulario:
    archivo: str
    hoja: str
    tipo: tuple
    empresa: str
    cabecera: int
    etiquetas: tuple


@dataclass(frozen=True)
class Fila:
    formulario: Formulario
    archivo: str
    hoja: str
    fila: int
    consultas: tuple
    emision: int
    estado: str
    columnas: tuple


def preparar(libros, cotejos, maestro, renglones, registros, ids, padres, notas, enlaces=None):
    rutas = {p: l for l in libros for p in l['archivos']}
    emitidos = {(PurePosixPath(p).parts[1].rsplit(' - ',1)[-1], PurePosixPath(p).name): p
                for p in rutas if p.startswith('02_')}
    por_form = defaultdict(list)
    formas = {}
    for r in renglones.values():
        p = emitidos[r['oficio'], r['archivo']]
        k = p, r['hoja']
        if k not in formas:
            h = rutas[p]['hojas'][r['hoja']]
            cab, etiquetas, _ = h['encabezado']
            formas[k] = Formulario(p, r['hoja'], (r['eje'], h['tipo']), r['empresa'], cab, tuple(etiquetas))
        por_form[formas[k]].append(r)

    destinos = defaultdict(list)
    rastreo = []
    excepciones = {}
    por_consulta = defaultdict(list)
    for f, rs in por_form.items():
        for r in rs:
            por_consulta[r['id_consulta']].append((f, int(r['fila'])))
    r_por_fila = {(r['SHA-256'], r['Hoja'], r['Fila']):r for r in registros if r['Hoja'] != 'PDF'}
    respondidas = defaultdict(set)
    dx_epa = tuple(sorted({q for a in notas if a['archivo'].startswith('EEPA/') for q in a['consultas']}))

    def apartar(p, h, dx, eje, qs, motivo, n=None):
        qs = tuple(sorted(qs))
        key = p, h, motivo, qs
        if key not in excepciones:
            ref = 'EX-' + sha256(repr(key).encode()).hexdigest()[:9].upper()
            excepciones[key] = {'archivo':p,'hoja':h,'motivo':motivo,'referencia':ref,'Dx':dx,'eje':eje,
                                'DXQ':qs,'ID común':tuple(sorted({ids[d] for q in qs for d in padres[q]})),
                                'filas':[]}
        if n is not None:
            excepciones[key]['filas'].append(n)
        return excepciones[key]['referencia']

    for c in sorted(cotejos, key=lambda a:a['archivos'][0]):
        p = c['archivos'][0]
        if p == EXCLUIDO:
            raise ValueError('El anexo integral no puede entrar en el consolidado')
        libro = rutas[p]
        base = c['candidatos_de_libro']
        corresponden = {v['hoja recibida']:formas[base[0], n]
                        for n,v in c['hojas'].items() if v.get('hoja recibida') and (base[0], n) in formas}
        dx = PurePosixPath(p).parts[2]
        for h, datos in libro['hojas'].items():
            if datos['estado'] != 'visible' or normalizar(h) in ('instrucciones', 'config'):
                continue
            f = corresponden.get(h)
            encabezado = datos['encabezado']
            if not encabezado:
                for n, fila in datos['filas']:
                    if any(map(presente,fila)):
                        ref = apartar(p,h,DX_RECEPCION.get(dx,dx),'Antecedente complementario',(),
                                      'Hoja de respaldo sin encabezado de respuesta reconocido',n)
                        rastreo.append({'archivo':p,'hoja':h,'fila':n,'modalidad':'',
                                        'destino':'Respaldo sin estructura de respuesta','referencia':ref,
                                        'DXQ':(), 'ID común':()})
                continue
            actual = tuple(head.replace('energia interrumpida segun articulo 3 12 nt mwh',
                                        'enegia interrumpida segun articulo 3 12 nt mwh', 1)
                           if head == 'energia interrumpida segun articulo 3 12 nt mwh' else head
                           for head in encabezado[1])
            columnas = indice_encabezados(f.etiquetas, actual) if f else {}
            completas = bool(f) and set(columnas) == {i for i,x in enumerate(f.etiquetas) if x}
            eje = EJES[f.tipo[0]] if f else 'Antecedente complementario'
            if f:
                dx_vis = f.empresa
            else:
                dx_vis = DX_RECEPCION.get(dx, dx)
            extra = set(i for i,key in enumerate(actual) if key) - set(columnas.values())
            por_q = defaultdict(list)
            if f:
                for rr in por_form[f]:
                    por_q[rr['id_consulta']].append(int(rr['fila']))
            for n, fila in datos['filas']:
                if n <= encabezado[0] or not any(map(presente, fila)):
                    continue
                k = libro['SHA-256'], h, n
                rec = r_por_fila.get(k, {})
                qs = (rec['DXQ'],) if rec.get('DXQ') else tuple(filter(None,rec.get('Candidatos DXQ','').split(' | ')))
                es_epa = dx == 'EEPA' and f and f.tipo[0] == '1'
                usable = bool(qs) and completas and not es_epa
                extras = sorted(i for i in extra if i < len(fila) and presente(fila[i]))
                respuesta = rec.get('Clase', PENDIENTE) != PENDIENTE
                if f and not qs and not respuesta:
                    respuesta = any(i < len(fila) and presente(fila[i]) for i in
                                    (set(columnas[j] for j in CAMPOS_ESPACIO[f.tipo[1]] if j in columnas) | extra))
                estado, ref, motivos = 'Espacio de llenado', '', []
                if usable and (respuesta or extras):
                    posiciones = [n_ for q in qs for n_ in por_q[q]]
                    dxr = rec.get('DXR')
                    n_emitido = next((int(a['fila']) for a in por_form[f] if a['id_renglon_emitido'] == dxr),
                                     min(posiciones, default=f.cabecera + 1))
                    destinos[f.tipo].append(Fila(f,p,h,n,qs,n_emitido,'Recibida',tuple(columnas.items())))
                    for q in qs:
                        respondidas[q].add(f.tipo)
                    estado = 'Inconsistencia identificada'
                    if extras:
                        motivos.append('Campos adicionales fuera de la plantilla de emisión')
                elif respuesta or extras or (not f and any(map(presente, fila))):
                    if es_epa:
                        estado = 'Conciliación pendiente'
                        motivos.append('Formato y paños distintos de la consulta. Conciliar Costanera')
                        qs = dx_epa
                    elif not f or not completas:
                        estado = 'Fuera de formato'
                        motivos.append('Entrega sin correspondencia con el formulario emitido')
                    elif dx=='CEC' and f.tipo[0]=='1':
                        estado = 'Información adicional'
                        motivos.append('Paño fuera de la emisión de Alimentadores de CEC')
                    elif 'Paño distinto o adicional en barra consultada' in rec.get('Alertas', []):
                        estado = 'Información adicional'
                        motivos.append('Paño recibido distinto del consultado. Identidad pendiente de conciliación')
                    else:
                        estado = 'Conciliación pendiente'
                        motivos.append('Correspondencia con la consulta original pendiente de acreditar')
                if motivos:
                    ref = apartar(p,h,dx_vis,eje,qs,motivos[0],n)
                rastreo.append({'archivo':p,'hoja':h,'fila':n,'modalidad':TITULOS.get(f.tipo,'') if f else '',
                                'destino':estado,'referencia':ref,'DXQ':qs,'ID común':tuple(sorted({ids[d] for q in qs for d in padres[q]})),
                                'col. adicionales': [get_column_letter(i+1) for i in extras],
                                'identificación recuperada':rec.get('Evidencia de identificación V4','')})
    for a in notas:
        if not a['consultas']:
            continue
        q = a['consultas'][0]
        doc = next((p for p in (enlaces or rutas) if p.endswith(a['archivo'])), '03_respuestas_recibidas/Cartas/'+a['archivo'])
        apartar(doc,'PDF',maestro[q]['Distribuidora'],maestro[q]['Eje'],a['consultas'],
                a['acción'] + ('. Faltan Cpph y STZ' if a['archivo'].startswith('Codiner/') else ''),a['pagina'])

    for q, fuentes in sorted(por_consulta.items()):
        elegidas = {}
        for f, n in sorted(fuentes, key=lambda p:(p[0].archivo,p[0].hoja,p[1])):
            elegidas.setdefault(f.tipo,(f,n))
        for tipo,(f,n) in elegidas.items():
            if tipo not in respondidas[q]:
                c = tuple((i,i) for i,k in enumerate(f.etiquetas) if k)
                destinos[tipo].append(Fila(f,f.archivo,f.hoja,n,(q,),n,'Emisión sin fila de respuesta',c))
    return destinos, list(excepciones.values()), rastreo


def trasladar_formula(celda, destino, columnas):
    formula = celda.find(SS+'f')
    cache = celda.find(SS+'v')
    if formula is None:
        return 'literal'
    if formula.text and not formula.attrib and not re.search(r'\b(?:NOW|TODAY|RAND|RANDBETWEEN|CELL|INDIRECT|OFFSET)\s*\(',
                                                              formula.text,re.I):
        try:
            tokens = Tokenizer('='+formula.text).items
            fuente = celda.get('r')
            fila = int(re.search(r'\d+$',fuente)[0])
            refs = [t.value for t in tokens if t.type == 'OPERAND' and t.subtype == 'RANGE']
            def misma_fila(ref):
                if not re.fullmatch(r'[A-Z]{1,3}[1-9]\d*',ref,re.I):
                    return False
                col, n, _, _ = range_boundaries(ref.upper())
                return n == fila and columnas.get(col-1) == col-1
            if all(misma_fila(ref) for ref in refs) and re.sub(r'\d+$','',fuente) == re.sub(r'\d+$','',destino):
                formula.text = Translator('='+formula.text,origin=fuente).translate_formula(destino)[1:]
                return 'trasladada'
        except (ValueError, TypeError, SyntaxError, IndexError):
            pass
    celda.remove(formula)
    if cache is not None and cache.text is not None and celda.get('t') != 'str':
        return 'caché'
    if cache is not None and cache.text is not None:
        celda.set('t','inlineStr')
        X.SubElement(X.SubElement(celda,SS+'is'),SS+'t').text = cache.text
        celda.remove(cache)
        return 'caché'
    celda.attrib.pop('t',None)
    return 'sin caché'


def validaciones(hoja):
    for e in hoja.iter():
        if nombre(e) == 'dataValidation':
            pos = next((x for x in e if nombre(x) == 'sqref'),None)
            refs = e.get('sqref') if pos is None else pos.text
            yield e, [range_boundaries(s) for s in refs.split()] if refs else []


def reagrupar_validaciones(hoja, fuentes):
    """Cada fila conserva la lista de su variante original en la columna correspondiente."""
    grupos = {}
    contenedores = {}
    for n, original, reglas in fuentes:
        for regla, zonas in reglas:
            cols = tuple((iz,de) for iz,arr,de,ab in zonas
                         if (arr or 1) <= original <= (ab or 1048576))
            if not cols:
                continue
            copia = deepcopy(regla)
            copia.attrib.pop('sqref',None)
            for att in tuple(copia.attrib):
                if att.endswith('}uid'):
                    del copia.attrib[att]
            ref = next((x for x in copia if nombre(x)=='sqref'),None)
            if ref is not None:
                ref.text = None
            key = (copia.tag, tuple(sorted(copia.attrib.items())),
                   tuple((x.tag,x.text,tuple(sorted(x.attrib.items()))) for x in copia.iterdescendants()))
            if key not in grupos:
                grupos[key] = (copia,defaultdict(list))
            for c in cols:
                grupos[key][1][c].append(n)
    for v,_ in list(validaciones(hoja)):
        p = v.getparent()
        contenedores[v.tag] = p
        p.remove(v)
    for key,(v,bloques) in grupos.items():
        refs = []
        for (iz,de), filas in sorted(bloques.items()):
            partes = []
            for n in sorted(set(filas)):
                if partes and partes[-1][1]+1 == n:
                    partes[-1][1] = n
                else:
                    partes.append([n,n])
            for a,b in partes:
                inicio,fin = f'{get_column_letter(iz)}{a}',f'{get_column_letter(de)}{b}'
                refs.append(inicio if inicio==fin else f'{inicio}:{fin}')
        ref = next((x for x in v if nombre(x)=='sqref'),None)
        if ref is not None:
            ref.text = ' '.join(refs)
            v.set('{http://schemas.microsoft.com/office/spreadsheetml/2014/revision}uid',
                  '{'+str(uuid5(NAMESPACE_URL,repr((key,refs)))).upper()+'}')
        else:
            v.set('sqref',' '.join(refs))
        p = contenedores.get(v.tag)
        if p is None:
            if v.tag == SS+'dataValidation':
                p = X.Element(SS+'dataValidations')
                orden = ('hyperlinks','printOptions','pageMargins','pageSetup','drawing','tableParts','extLst')
                i = next((i for i,x in enumerate(hoja) if nombre(x) in orden),len(hoja))
                hoja.insert(i,p)
            else:
                ext = hoja.find(SS+'extLst')
                if ext is None:
                    ext = X.SubElement(hoja,SS+'extLst')
                padre = X.SubElement(ext,SS+'ext',uri='{CCE6A557-97BC-4B89-ADB6-D9C93CAAB3DF}')
                p = X.SubElement(padre,v.tag+'s')
            contenedores[v.tag] = p
        p.append(v)
    for p in contenedores.values():
        if len(p):
            p.set('count',str(len(p)))
        else:
            parent = p.getparent()
            parent.remove(p)
            if nombre(parent) == 'ext' and not len(parent):
                parent.getparent().remove(parent)
    return len(grupos)


def copiar_fila(estilos, tabla_estilos, fuente, modelo, columnas, fila_destino):
    formatos = {str(i):c for i,c in BUILTIN_FORMATS.items()}
    formatos.update({n.get('numFmtId'):n.get('formatCode') for n in tabla_estilos.getparent().iter(SS+'numFmt')})
    tabla_estilos = tabla_estilos.findall(SS+'xf')
    atributos = {k:v for k,v in modelo.attrib.items()
                 if k not in ('r','spans','hidden','collapsed','outlineLevel')}
    nueva = X.Element(SS+'row',r=str(fila_destino),attrib=atributos)
    raw = celdas(fuente)
    estampas = celdas(modelo)
    formulas = []
    for a,b in columnas.items():
        c = raw.get(b)
        if c is None or not tiene_valor(c):
            if a in estampas and estampas[a].get('s'):
                ref = get_column_letter(a+1)+str(fila_destino)
                X.SubElement(nueva,SS+'c',r=ref,s=estampas[a].get('s'))
            continue
        d = deepcopy(c)
        ref = get_column_letter(a+1)+str(fila_destino)
        resultado = trasladar_formula(d, ref, {v:k for k,v in columnas.items()})
        if resultado != 'literal':
            cache = c.find(SS+'v')
            formulas.append({'origen':c.get('r'),'destino':ref,'fórmula':c.find(SS+'f').text,
                              'atributos':dict(c.find(SS+'f').attrib),
                              'caché':cache.text if cache is not None else None,'tipo':c.get('t','n'),'tratamiento':resultado})
        d.set('r',ref)
        if a in estampas and estampas[a].get('s'):
            diseno = estampas[a].get('s')
            real = d.get('s',diseno)
            estilo = tabla_estilos[int(diseno)]
            cod_recepcion = tabla_estilos[int(real)].get('numFmtId','0')
            esperado = estilo.get('numFmtId','0')
            if d.get('t','n') == 'n' and is_date_format(formatos.get(cod_recepcion)) != is_date_format(formatos.get(esperado)):
                # Conservar el tipo visible cuando una Dx ingresó una fecha en un campo de otro tipo, o viceversa.
                clave = diseno,cod_recepcion
                if clave not in estilos:
                    nuevo = deepcopy(estilo)
                    nuevo.set('numFmtId',cod_recepcion)
                    nuevo.set('applyNumberFormat','1')
                    estilos[clave] = str(len(tabla_estilos))
                    estilo.getparent().append(nuevo)
                    estilo.getparent().set('count',str(len(tabla_estilos)+1))
                    tabla_estilos.append(nuevo)
                diseno = estilos[clave]
            d.set('s',diseno)
        valor_antes = contenido(c)
        valor_despues = contenido(d)
        if resultado == 'literal' and valor_antes != valor_despues:
            raise ValueError(f'Valor literal divergente en {ref}')
        nueva.append(d)
    return nueva, formulas


def escribir_consolidado(destino, datos, libros, cotejos, maestro, renglones, registros, ids, padres, notas, enlaces):
    planes, casos_fuera, rastreo = preparar(libros,cotejos,maestro,renglones,registros,ids,padres,notas,enlaces)
    fuentes, _ = inventariar(datos, {EXCLUIDO})
    rutas = {f.localizador:f for f in fuentes}
    cargar = lru_cache(None)(lambda p:Libro(rutas[p]))
    montaje = Montaje()
    montaje.usados.clear()
    todas = {f.formulario for filas in planes.values() for f in filas}
    plantillas = {t: min((f for f in todas if f.tipo==t),
                         key=lambda f: (f.empresa!='CGE',f.archivo,f.hoja)) for t in TITULOS}
    for t,f in plantillas.items():
        titulo = montaje.registrar(cargar(f.archivo),f.hoja,TITULOS[t],f.archivo)
        assert titulo == TITULOS[t]
    # Sólo se trasplantan auxiliares referenciadas por las validaciones de cada plantilla empleada.
    config = {}
    for f in sorted(todas,key=lambda a:(a.archivo,a.hoja)):
        libro = cargar(f.archivo)
        sh = raiz(libro.zip,libro.hojas[f.hoja][0])
        referencias = {re.split('!', e.text)[0].strip("'")
                       for v,_ in validaciones(sh) for e in v.iter() if e.text and '!' in e.text}
        for n in sorted(referencias):
            if n not in libro.hojas:
                raise ValueError(f'No se encontró lista {n} en {f.archivo}')
            k = (libro,n)
            def literal(c):
                if c.get('t') == 's':
                    return ('texto', ''.join(t.text or '' for t in libro.cadenas[int(c.findtext(SS+'v'))].iter(SS+'t')))
                if c.get('t') == 'inlineStr':
                    return ('texto', ''.join(t.text or '' for t in c.iter(SS+'t')))
                return c.get('t','n'), contenido(c)
            firma = tuple((c.get('r'), literal(c)) for c in raiz(libro.zip,libro.hojas[n][0]).iter(SS+'c')
                          if tiene_valor(c))
            if firma not in config:
                config[firma] = montaje.registrar(libro,n,f'Listas {len(config)+1}',f.archivo,True)
            else:
                montaje.mapas[k] = config[firma]
    b = BytesIO()
    excepciones_por_q = defaultdict(list)
    with xlsxwriter.Workbook(b,{'strings_to_formulas':False,'strings_to_urls':False}) as w:
        for t in TITULOS.values():
            w.add_worksheet(t)
        h = w.add_worksheet(EXCEPCIONES)
        for _,_,tab,_,oculto in montaje.hojas[len(TITULOS):]:
            assert oculto
            w.add_worksheet(tab).hide()
        cab = w.add_format({'bold':True,'bg_color':'#14614B','font_color':'#FFFFFF','text_wrap':True})
        wrap = w.add_format({'text_wrap':True,'valign':'vcenter'})
        link = w.add_format({'font_color':'#075D50','underline':1,'text_wrap':True})
        h.write_row(0,0,CAB_EXCEPCIONES,cab)
        for c,a in enumerate((21,23,30,56,65)):
            h.set_column(c,c,a)
        h.freeze_panes(1,1)
        h.autofilter(0,0,len(casos_fuera),4)
        for i,e in enumerate(sorted(casos_fuera,key=lambda x:(normalizar(x['Dx']),x['eje'], x['archivo'],x['hoja'],x['motivo'])),1):
            ruta = e['archivo'].split('!/',1)[0]
            titulo_archivo = PurePosixPath(e['archivo']).name
            if e['hoja']=='PDF':
                titulo_archivo += ', p. ' + ', '.join(map(str,sorted(set(e['filas']))))
            elif e['filas']:
                titulo_archivo += f" · {e['hoja']} ({len(e['filas'])} filas)"
            h.write_row(i,0,(' | '.join(e['ID común']) or e['referencia'], e['Dx'],e['eje'],titulo_archivo,e['motivo']),wrap)
            h.set_row(i,44)
            if ruta in enlaces:
                h.write_url(i,3,enlaces[ruta],link,titulo_archivo)
            e['fila consolidado'] = i+1
            e['enlace fuente'] = enlaces.get(ruta,'')
            for q in e['DXQ']:
                excepciones_por_q[q].append((EXCEPCIONES,i+1))

    casos = defaultdict(list)
    controles = []
    inventario_filas = []
    formulas = []
    primer_libro = cargar(next(iter(plantillas.values())).archivo)
    with ZipFile(b) as scaffold:
        estilos = Estilos(raiz(scaffold,'xl/styles.xml'),primer_libro.tema)
        tablas_originales = primer_libro.estilos.find(SS+'tableStyles')
        if tablas_originales is not None:
            estilos.xml.find(SS+'tableStyles').attrib.update(tablas_originales.attrib)
        formatos = {}
        @lru_cache(None)
        def preparado(p,h):
            libro = cargar(p)
            sh = estilos.aplicar(raiz(libro.zip,libro.hojas[h][0]),libro)
            montaje.formulas(sh,libro)
            return sh, filas_xml(sh), list(validaciones(sh))
        cambios = {}
        for i,(libro,h,tab,_,oculto) in enumerate(montaje.hojas):
            nro = i+1+(i>=len(TITULOS))
            path = f'xl/worksheets/sheet{nro}.xml'
            base = deepcopy(preparado(libro.fuente.localizador,h)[0])
            if i != 0:
                for vista in base.iter(SS+'sheetView'):
                    vista.attrib.pop('tabSelected',None)
            if oculto:
                cambios[path] = X.tostring(base)
                continue
            t = next(t for t,n in TITULOS.items() if n==tab)
            p = plantillas[t]
            fin = max(i+1 for i,k in enumerate(p.etiquetas) if k)
            cab = p.cabecera
            original = filas_xml(base)
            data = base.find(SS+'sheetData')
            data[:] = [row for n,row in original.items() if n<=cab]
            ident = {}
            validar = []
            cont = Counter()
            for n,f in enumerate(sorted(planes[t],key=lambda f:(min(ids[q] for q in f.consultas),f.archivo,f.hoja,f.fila)),cab+1):
                ori = f.formulario
                assert p.etiquetas[:fin] == ori.etiquetas[:fin]
                _, modelos, val = preparado(ori.archivo,ori.hoja)
                _, origenes,_ = preparado(f.archivo,f.hoja)
                modelo = modelos.get(f.emision,modelos[cab+1])
                fila, memoria = copiar_fila(formatos,estilos.xml.find(SS+'cellXfs'),origenes[f.fila],modelo,dict(f.columnas),n)
                data.append(fila)
                validar.append((n,f.emision,val))
                dx = tuple(sorted({ids[d] for q in f.consultas for d in padres[q]}))
                qs = tuple(sorted(ids[q] for q in f.consultas))
                ident[n] = (' | '.join(dx),' | '.join(qs))
                for q in f.consultas:
                    casos[q].append((tab,n))
                cont[f.estado]+=1
                inventario_filas.append({'modalidad':tab,'fila de consolidado':n,'archivo':f.archivo,'hoja de origen':f.hoja,
                                         'renglón original':f.fila,'estado':f.estado,'ID común':dx,'ID consulta':qs})
                formulas.extend({'modalidad':tab,'archivo':f.archivo,'hoja':f.hoja,**x} for x in memoria)
            agregar_ids(base,cab,fin,ident)
            reglas = reagrupar_validaciones(base,validar)
            limite = cab+len(planes[t])
            ult = get_column_letter(fin+2)
            filtro = base.find(SS+'autoFilter')
            if filtro is not None:
                primera = re.match(r'[A-Z]+',filtro.get('ref'))[0]
                filtro.set('ref',f'{primera}{cab}:{ult}{limite}')
            assert all(ancho(base.find(SS+'cols'),j)==ancho(preparado(p.archivo,p.hoja)[0].find(SS+'cols'),j)
                       for j in range(1,fin+1))
            assert all(contenido(c)==contenido(celdas(filas_xml(base)[n])[j]) for n,row in original.items() if n<=cab
                       for j,c in celdas(row).items() if j<fin)
            montaje.copiar_recursos(libro,libro.hojas[h][0],path,h,estilos,limite)
            if h in libro.tablas:
                antigua = libro.tablas[h][0]
                recurso = montaje.activos[libro,antigua]
                tabla = X.fromstring(montaje.recursos[recurso])
                primera = re.match(r'[A-Z]+',tabla.get('ref'))[0]
                tabla.set('ref', f'{primera}{cab}:{ult}{limite}')
                fil = tabla.find(SS+'autoFilter')
                if fil is not None:
                    fil.set('ref',tabla.get('ref'))
                cols = tabla.find(SS+'tableColumns')
                siguiente = max(int(c.get('id')) for c in cols)+1
                for no,head in enumerate(('ID común','ID consulta'),siguiente):
                    X.SubElement(cols,SS+'tableColumn',id=str(no),name=head)
                cols.set('count',str(len(cols)))
                for nodo in list(tabla.iter(SS+'calculatedColumnFormula')):
                    nodo.getparent().remove(nodo)
                montaje.recursos[recurso] = X.tostring(tabla)
            cambios[path] = X.tostring(base)
            controles.append({'hoja':tab,'origen':p.archivo,'plantilla':p.hoja,'cabecera':cab,
                              'última original':get_column_letter(fin),'primer ID':get_column_letter(fin+1),
                              'filas':len(ident),'recibidas':cont['Recibida'],
                              'emitidas sin fila de respuesta':cont['Emisión sin fila de respuesta'],
                              'validaciones':reglas})
        cambios['xl/styles.xml'] = X.tostring(estilos.xml)
        cambios['xl/theme/theme1.xml'] = X.tostring(primer_libro.tema)
        tipos = raiz(scaffold,'[Content_Types].xml')
        ns = tipos.tag.split('}')[0]+'}'
        for ext,valor in montaje.defectos.items():
            if not any(e.get('Extension')==ext for e in tipos):
                X.SubElement(tipos,ns+'Default',Extension=ext,ContentType=valor)
        for k,v in montaje.tipos.items():
            X.SubElement(tipos,ns+'Override',PartName='/'+k,ContentType=v)
        cambios['[Content_Types].xml'] = X.tostring(tipos)
        with ZipFile(destino,'w',ZIP_DEFLATED) as z:
            for p in scaffold.namelist():
                z.writestr(p,cambios.get(p,scaffold.read(p)))
            for p,data in montaje.recursos.items():
                z.writestr(p,data)
    assert casos.keys()==maestro.keys()
    for q, refs in excepciones_por_q.items():
        assert q in casos
        casos[q] = refs + casos[q]
    return casos,controles,inventario_filas,rastreo,casos_fuera,formulas
