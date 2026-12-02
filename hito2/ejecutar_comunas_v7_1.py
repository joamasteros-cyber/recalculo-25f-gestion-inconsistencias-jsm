"""Regularización localizada y reproducible de la candidata Comunas V7."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import copy
from dataclasses import dataclass
from pathlib import Path
from shutil import copyfile
from textwrap import wrap
from urllib.parse import unquote
from zipfile import ZipFile
import json
import re

from openpyxl import load_workbook

from hito1.canon_v821 import PAQUETE
from hito1.exportacion_v6 import cambio_en, guardar_json
from hito1.motor_v6 import LIGERA, Libro, S, REL, archivo_sha, bytes_xml, celdas, filas, relaciones
from hito1.reportes import CONSOLIDADO
from .auditar_comunas_v6 import CEN
from .auditar_comunas_v7 import LEGADO, clave_of
from .base_co_v4 import MAESTRO, empaquetar
from .base_co_v5 import leer_02a
from .comentarios_co import lista
from .entregables_co_v4 import PROPUESTAS
from .libros_co import CATALOGO, EVIDENCIA, FORMULARIO, HABITUAL, NUEVAS
from .libros_co_v7 import agregar_fila, actualizar_fórmula, limpiar_filas
from .revision_co_v7 import HISTÓRICA, comuna, conjunto

REGLA = Path('docs/reglas_negocio/comunas_post_auditoria_v7_1.md')
MANIFIESTO_V7 = Path('manifiestos/hito2-1-comunas-v7.json')
CO11 = 'CO-11'
FIJA = re.compile(r'Libro de nuevas consultas, fila\(s\) [\d, y]+\.')
VARIANTES = re.compile(r'\b(TREGUACO|LLAI LLAY|LLAYLLAY)\b', re.I)
EMELCA = ('Comentario CEN: La Empresa Distribuidora informa que el alimentador abastece habitualmente '
          'la comuna de CASABLANCA. Sin embargo, no se encuentra identificada la comuna asociada al '
          'registro de consumo regulado, por lo que se requiere validar dicha información.')


def ids(números):
    return tuple(f'C25-{n:04}' for n in números)


@dataclass(frozen=True)
class Caso:
    # Identidad de cálculo: Dx, S/E, barra, paño y alimentador.
    clave: tuple
    dx: str
    se: str
    c25: tuple
    co: tuple
    sección: str
    motivo: str
    falta: tuple = ()
    sobrante: str = ''
    habitual: tuple = ()
    manual: bool = False


CASOS = (
    Caso(('94','784','1004','6022','ARTIFICIO'), 'Chilquinta', 'S/E LA CALERA', ids((4605,4606)),
         ('CO-965',), '3.1', 'Ingeniería acreditó confusión territorial. LA CALERA es la referencia corregida del antecedente histórico de este alimentador.',
         ('caldera',), 'la calera', ('LA CALERA',)),
    Caso(('94','784','1004','4554','LA PALMILLA'), 'Chilquinta', 'S/E LA CALERA', ids((4615,4616,4635,4636)),
         ('CO-964',), '3.1', 'El cotejo independiente de BO y C reprodujo el par CALDERA faltante y LA CALERA sobrante en este alimentador y episodio. Se aplicó el criterio territorial aprobado.',
         ('caldera',), 'la calera', ('LA CALERA',)),
    Caso(('85','203','8','17588','VOLCAN'), 'CGE', 'S/E CENTRAL QUELTEHUES', ids((17,)),
         ('CO-955','CO-986'), '3.2', 'Ingeniería invalidó la atribución PUCÓN/VILLARRICA. H completa desconocida: BO es un antecedente, sin evidencia de una lista recibida ni de agotamiento de cobertura.',
         ('pucon','villarrica'), 'san jose de maipo'),
    Caso(('85','203','8','17588','SAN JOSE DE MAIPO'), 'CGE', 'S/E CENTRAL QUELTEHUES', ids((19,)),
         ('CO-954','CO-987'), '3.2', 'Ingeniería invalidó la atribución PUCÓN/VILLARRICA. H completa desconocida: BO es un antecedente, sin evidencia de una lista recibida ni de agotamiento de cobertura.',
         ('pucon','villarrica'), 'san jose de maipo'),
    Caso(('85','724','963','4365','CANADA'), 'CGE', 'S/E SANTA RAQUEL', ids((4358,4359,4360)),
         ('CO-255','CO-959'), '3.4', 'FLORIDA se interpreta como LA FLORIDA sólo en esta identidad. CGE negó la titularidad en CO-255-01, que sigue Manual. Sin lista de CGE acreditada ni transferencia de la respuesta Enel CO-788.',
         ('florida',), 'la florida', ('LA FLORIDA',), True),
    Caso(('116','2208','3244','28294','CUQUIMO'), 'Saesa', 'S/E LA MISION', ids((7192,)),
         ('CO-847','CO-945'), '3.5', 'Ingeniería aceptó H para CUQUIMO y excluyó RIO NEGRO. Se conserva literalmente el respaldo por transferencias para SAN JUAN DE LA COSTA y SAN PABLO.',
         ('rio negro',), 'san pablo', ('OSORNO','SAN JUAN DE LA COSTA','SAN PABLO')),
    Caso(('94','2215','3241','28464','LO CAMPO'), 'Chilquinta', 'S/E NUEVA PANQUEHUE', ids(range(7177,7183)),
         ('CO-963',), '3.6', 'La variante de BO corresponde a LLAY LLAY en C. Se conserva AO NO APLICA y se retira el falso sobrante.',
         ('llay llay',), 'llay llay', ('LLAY LLAY',)),
    Caso(('85','413','4551','15866','COELEMU'), 'CGE', 'S/E TOME', ids((7614,7615,7616,7617,7618,7619,7620,7621,7625,7626,7627)),
         ('CO-271','CO-957'), '3.6', 'La variante de BO corresponde a TREHUACO en H y C del mismo episodio. Se conserva el respaldo NINHUE/QUIRIHUE y la rectificación independiente de FLORIDA.',
         ('trehuaco',), 'trehuaco', ('TREHUACO',)),
    Caso(('109','777','2775','25729','EMELCA 52C4'), 'Emelca', 'S/E CASABLANCA', ids((6828,)),
         ('CO-337',), '4.1', 'CO-337-01 acredita CASABLANCA. El RE mantiene Z SIN INFORMACION y requiere identificar su comuna. Los tres LD permanecen intactos.',
         habitual=('CASABLANCA',), manual=True),
)
FUENTES = {
    'CO-255': ('CGE/CGE_Comunas Resp.CGE.xlsx','Comunas sin Registro Previo',(6,),('No corresponde a un alimentador de CGE',)),
    'CO-337': ('Emelca/Emelca_Comunas.xlsx','Comunas sin Registro Previo',(3,),('Casablanca',)),
    'CO-847': ('Saesa/Saesa_Comunas.xlsx','Comunas Con Registro Previo',(17,18),('OSORNO; SAN JUAN DE LA COSTA; SAN PABLO','transferencias de carga')),
    'CO-271': ('CGE/CGE_Comunas Resp.CGE.xlsx','Comunas Con Registro Previo',(453,),('COELEMU; TOME; TREHUACO',)),
}


def grafía(texto):
    return VARIANTES.sub(lambda m: comuna(m[0]).upper(), texto) if isinstance(texto,str) else texto


def json_zip(path, nombre):
    with ZipFile(path) as z:
        return json.loads(z.read(nombre))


def reconstruir(h1):
    mapa = json_zip(h1/PAQUETE, 'canonico/diagnostico-vigente.json')['mapa C25']
    with Libro(h1/LIGERA) as libro:
        base = {r['BA']:dict(r, fila=n) for n,r in libro.stream('BD Consolidado',
                cols=set('BA AO Z A B D E G H I U V AG'.split())) if n>4}
    por_fila = {n:c for c,n in mapa.items()}
    with Libro(h1/'02 Base de cálculo identificada.xlsx') as libro:
        bo = {por_fila[n]:r.get('BO') for n,r in libro.stream('Consolidado',cols={'BO'}) if n in por_fila}
    if len(base)!=7656 or bo!={c:r.get('AO') for c,r in base.items()}:
        raise ValueError('BO del 02 y AO de H1 no coinciden por C25')
    c_por = defaultdict(set)
    for r in base.values():
        c_por[clave_of(r)].add(comuna(r['Z']))
    return base,c_por


def fuentes(datos):
    refs = {}
    for co,(archivo,hoja,ns,patrones) in FUENTES.items():
        path = datos/'03_respuestas_recibidas'/'Cartas'/archivo
        with path.open('rb') as stream:
            w = load_workbook(stream,read_only=True)
            try:
                rs = [[str(c.value) for c in w[hoja][n] if c.value is not None] for n in ns]
            finally:
                w.close()
        if any(not all(p in ' '.join(r) for p in patrones) for r in rs):
            raise ValueError(f'Divergencia en la fuente documental {co}: {path}')
        refs[co] = {'ruta':str(path),'hoja':hoja,'filas':ns,'SHA-256':archivo_sha(path),'literales':rs}
    return refs


def corregir_ao(caso, original, actual, comunas):
    if tuple(str(original[k]) for k in ('H','AG','G','D','E')) != caso.clave:
        raise ValueError(f'Identidad de cálculo divergente: {original["BA"]}')
    if caso.co == ('CO-337',):
        if original['I']!='RE' or original['Z']!='SIN INFORMACION':
            raise ValueError('El registro citado no corresponde al RE sin comuna de EMELCA')
        return EMELCA
    falta = LEGADO.search(original['AO'])
    g2 = CEN.search(original['AO'])
    if not falta or not set(caso.falta)<=conjunto(falta[1]) or not g2 or caso.sobrante not in conjunto(
        g2[0].partition('Alimentador:')[2].rstrip('.')
    ):
        raise ValueError(f'Cláusulas BO no acreditadas para {original["BA"]}')
    if caso.clave[-1]=='CUQUIMO':
        if comunas!={'osorno'} or 'transferencias de carga' not in actual:
            raise ValueError('CUQUIMO sin respaldo independiente para preservar')
    elif caso.sobrante not in comunas:
        raise ValueError(f'La presencia física del sobrante debe acreditarse en {original["BA"]}')
    if caso.clave[-1] in ('LO CAMPO','COELEMU'):
        return actual
    vigente = LEGADO.search(actual)
    if vigente is None or conjunto(vigente[1])!=set(caso.falta):
        raise ValueError(f'Cláusula V7 inesperada para {original["BA"]}')
    return (actual[:vigente.start()]+actual[vigente.end():]).strip() or 'NO APLICA'


def preparar_02a(h1, v7, salida):
    base,c_por = reconstruir(h1)
    antes = leer_02a(v7/LIGERA)
    después = dict(antes)
    detalle = {}
    for caso in CASOS:
        for c in caso.c25:
            r,v = base[c],antes[c]
            cobertura = c_por[clave_of(r)]
            if v['AV']!=' | '.join(caso.co) or v['BE']!=r['AO']:
                raise ValueError(f'AV o BE de origen divergente en {c}')
            ao = corregir_ao(caso,r,v['AO'],cobertura)
            if ao!=v['AO']:
                códigos = set(v['BB'].split(' | '))-{HISTÓRICA}
                if caso.falta:
                    códigos.add(CO11)
                después[c] = dict(v, AO=ao, BB=' | '.join(sorted(códigos)),
                                  BC='Manual' if caso.manual else 'Automático',
                                  BD='APLICADO' if ao!=r['AO'] else 'NO APLICADO')
            detalle[c] = {'CO':caso.co,'Dx':caso.dx,'identidad':caso.clave,'episodio':clave_of(r)[5:],
                          'BO/AO H1 literal':r['AO'],'Z literal':r['Z'],'C':sorted(cobertura),
                          'H acreditada en el alcance':caso.habitual,'fuente decisión':f'Encargo V7.1 §{caso.sección}',
                          'decisión':caso.motivo,'V7':dict(sorted(v.items())),
                          'V7.1':dict(sorted(después[c].items()))}
    with Libro(v7/LIGERA) as libro:
        hoja = libro.hojas['BD Consolidado']
        doc = libro.parse(hoja)
        for n,row in filas(doc).items():
            if n>4:
                c = libro.valor(celdas(row)['BA'])
                cambio_en(row,{k:v for k,v in después[c].items() if v!=antes[c][k]})
        empaquetar(libro,salida/LIGERA,{hoja:bytes_xml(doc)})
    return base,después,detalle


def mapa_consultas(hoja):
    out = {}
    for r in hoja.iter_rows(min_row=6,max_col=34):
        k = r[31].value or r[30].value
        if not k or k in out:
            raise ValueError(f'Identificador repetido o ausente en la gestión {r[0].row}')
        out[k] = r
    return out


def retirar_alcance(hoja, fila, comuna_retirada, motivo):
    """Devuelve evidencia y si una fila sin aportes puede omitirse del formulario."""
    n = fila[0].row
    destino = hoja[f'AC{n}']
    originales = [c.strip() for c in re.split(r'[,;]+|\s+y\s+', destino.value, flags=re.I)]
    if comuna_retirada not in {comuna(c) for c in originales}:
        raise ValueError(f'La comuna a retirar no figura en {destino.coordinate}')
    restantes = [grafía(c) for c in originales if comuna(c)!=comuna_retirada]
    datos = {c.column_letter:c.value for c in fila if c.value is not None}
    notas = {c.column_letter:{'texto':c.comment.text,'autor':c.comment.author} for c in fila if c.comment}
    enlaces = {c.column_letter:{'target':c.hyperlink.target,'location':c.hyperlink.location}
               for c in fila if c.hyperlink}
    aporte = fila[29].value is not None or bool(notas) or bool(enlaces)
    registro = {'fila V7':n,'CO':fila[30].value,'GC':fila[31].value,'sobrante invalidado':comuna_retirada.upper(),
                'motivo':motivo,'fila literal':datos,'comentarios':notas,'enlaces':enlaces,'alcance restante':restantes}
    if restantes or aporte:
        destino.value = lista(restantes) if restantes else None
        nota = 'V7.1. '+motivo+' Alcance retirado: '+comuna_retirada.upper()+'.'
        hoja[f'AG{n}'] = f'{hoja[f"AG{n}"].value or ""} {nota}'.strip()
        if not restantes:
            hoja[f'AH{n}'] = 'Archivada — diferencia invalidada'
    return registro,not (restantes or aporte)


def escribir_consultas(origen, salida):
    w = load_workbook(origen)
    try:
        if w.sheetnames!=[HABITUAL,FORMULARIO]:
            raise ValueError('El libro de consultas perdió su contrato de hojas')
        h,q = w[HABITUAL],w[FORMULARIO]
        anteriores = mapa_consultas(q)
        mover = {row[0].row:k for k,row in anteriores.items()}
        bajas, retiros = set(),{}
        for caso in CASOS:
            dx,se,barra,paño,alim = caso.clave
            grupo = [row for row in anteriores.values() if set(str(row[30].value).split(' | '))&set(caso.co)
                     and row[33].value=='Sobrante']
            for row in grupo:
                if (str(row[15].value),str(row[0].value),str(row[2].value),row[4].value) != (dx,barra,paño,alim):
                    raise ValueError(f'Formulario G2 sin identidad exacta: {caso.co}')
                if caso.sobrante not in conjunto(row[28].value):
                    continue
                k = row[31].value or row[30].value
                registro,baja = retirar_alcance(q,row,caso.sobrante,caso.motivo)
                retiros[k] = dict(registro, identidad=caso.clave, C25=caso.c25, fuente=f'Encargo V7.1 §{caso.sección} y 02 BO/H1 AO')
                if baja:
                    bajas.add(row[0].row)
            if caso.sobrante and not any(r['identidad']==caso.clave for r in retiros.values()):
                raise ValueError(f'Falta diferencia sobrante V7 que conciliar: {caso.co}')
            fuente = f'Encargo V7.1 §{caso.sección} · 02 identificado/BO · '+', '.join(caso.c25)
            if caso.co[0] in FUENTES:
                f,hoja,ns,_ = FUENTES[caso.co[0]]
                fuente += f' · {f} › {hoja}!'+','.join(map(str,ns))
            if caso.co[0]=='CO-337':
                celda = next(r for r in h.iter_rows(min_row=2) if r[10].value=='CO-337' and r[3].value=='CASABLANCA')[6]
                celda.value = caso.motivo
                continue
            estado = 'Cobertura parcial de origen corregida'
            if caso.co[0]=='CO-847':
                estado = 'Listado aceptado por ingeniería'
            elif caso.co[0]=='CO-255':
                estado = 'Referencia histórica corregida — titularidad en reserva'
            elif not caso.habitual:
                estado = 'Atribución invalidada — H no documentada'
            elif caso.co[0]=='CO-271':
                estado = 'Comuna habitual acreditada'
            for municipio in caso.habitual or (None,):
                h.append([caso.dx,caso.se,alim,municipio,'Alcance del episodio del 25-02-2025',estado,
                          caso.motivo,fuente,None,None,caso.co[0],None,caso.dx,dx,se,barra,paño,alim,
                          municipio,None,fuente,estado])
                for j in range(1,9):
                    h.cell(h.max_row,j)._style = copy(h.cell(h.max_row-1,j)._style)
            # La cláusula literal sigue en BO/BE y en el paquete, separada de la cobertura derivada.
        for row in h.iter_rows(min_row=2):
            for j in (3,18,23):
                nuevo = grafía(row[j].value)
                if nuevo!=row[j].value:
                    row[j].value = nuevo
        for row in anteriores.values():
            if row[0].row not in bajas:
                for j in (26,27,28):
                    nuevo = grafía(row[j].value)
                    if nuevo!=row[j].value:
                        row[j].value = nuevo
        limpiar_filas(q,bajas)
        q.auto_filter.ref = f'A5:AH{q.max_row}'
        h.auto_filter.ref = f'A1:H{h.max_row}'
        finales = mapa_consultas(q)
        índice = {k:{'fila':r[0].row,'CO':str(r[30].value).split(' | '),'GC':r[31].value,'tipo':r[33].value}
                  for k,r in finales.items()}
        w.save(salida)
        return mover,índice,retiros
    finally:
        w.close()


def escribir_maestro(origen, salida, base, plan, anteriores, consultas, retiros, históricos_gc):
    casos = {co:caso for caso in CASOS for co in caso.co}
    with Libro(origen) as libro:
        hoja = libro.hojas['Comunas']
        rel = relaciones(hoja)
        doc, rr = libro.parse(hoja),libro.parse(rel)
        vínculos = {x.get('ref'):x for x in doc.find(S+'hyperlinks')}
        rid_base = next(x.get('Id') for x in rr if unquote(x.get('Target'))==LIGERA)
        targets = {x.get('Id'):unquote(x.get('Target')) for x in rr}
        estados = Counter()
        for n,row in filas(doc).items():
            if n==1:
                continue
            cs = celdas(row)
            co,e,f,g = (libro.valor(cs.get(k)) for k in 'AEFG')
            caso = casos.get(co)
            vínculo = vínculos.get(f'A{n}')
            referencia = ''
            if vínculo is not None and targets.get(vínculo.get(REL+'id'))==NUEVAS:
                match = re.fullmatch(r"'Consultas de comunas'!([A-Z]+)(\d+)", vínculo.get('location',''))
                if not match:
                    raise ValueError(f'Vínculo de consulta inesperado {co}')
                key = anteriores[int(match[2])]
                nuevo = consultas.get(key)
                if nuevo and not nuevo['tipo'].startswith('Archivada'):
                    if co not in nuevo['CO']:
                        raise ValueError(f'El enlace de consulta no lleva a {co}')
                    vínculo.set('location',f"'{FORMULARIO}'!{match[1]}{nuevo['fila']}")
                    gc = (nuevo['GC'],) if nuevo['GC'] else históricos_gc.get(co, ())
                    ref = " · ".join((co,*gc))
                    referencia = f'Libro de nuevas consultas de Comunas, hoja {FORMULARIO}, gestión {ref}.'
                else:
                    retiro = retiros[key]
                    vínculo.set(REL+'id',rid_base)
                    vínculo.set('location',f"'BD Consolidado'!BA{base[retiro['C25'][0]]['fila']}")
                    ref = f'{co} · {retiro["GC"]}' if retiro['GC'] else co
                    referencia = f'Gestión {ref} archivada en el paquete técnico V7.1. El vínculo lleva al C25 de origen.'
            texto = FIJA.sub(lambda _:referencia,grafía(g))
            if caso:
                if co in ('CO-986','CO-987'):
                    texto = 'CO-11. Antecedente interno de BO/H1 resuelto por la decisión de ingeniería V7.1.'
                    e,f = 'Automático','Trabajado'
                if co=='CO-337':
                    texto = texto.replace('Alcance de cálculo pendiente para esta ficha.',
                                          'El RE C25-6828 sigue pendiente de identificación de comuna.')
                    texto = texto.replace('y el comentario de origen para el RE C25-6828',
                                          'y se precisa el comentario del RE C25-6828')
                r = plan[caso.c25[0]]
                cs_c = sorted({comuna(x['Z']).upper() for x in base.values() if clave_of(x)==clave_of(base[caso.c25[0]])})
                h = lista(caso.habitual) if caso.habitual else 'Sin listado documentado'
                retiro = next((x for x in retiros.values() if x['identidad']==caso.clave), None)
                complemento = (f' Se retira el sobrante {retiro["sobrante invalidado"]} en {retiro["GC"] or retiro["CO"]}.'
                               if retiro else '')
                texto += (f'\n\nV7.1 §{caso.sección}. {caso.motivo} C25 {", ".join(caso.c25)}. '
                          f'H del alcance: {h}. C: {lista(cs_c)}. AO: {r["AO"]}{complemento}')
            if texto!=g or (e,f)!=(libro.valor(cs.get('E')),libro.valor(cs.get('F'))):
                cambio_en(row,{'G':texto,'E':e,'F':f})
                altura = min(409,15*(sum(max(1,len(wrap(x,width=57))) for x in texto.splitlines())+1))
                row.set('ht',str(altura))
                row.set('customHeight','1')
            estados[e,f] += 1
        cat = libro.parse(libro.hojas[CATALOGO])
        cf = filas(cat)
        conteos = Counter(x for r in plan.values() for x in (r['BB'] or '').split(' | ') if x)
        for n in range(27,37):
            nombre = libro.valor(celdas(cf[n])['A'])
            cambio_en(cf[n],{'C':conteos[nombre]})
        cambio_en(cf[39],{'B':'127 fichas G2 persistentes. Los enlaces llevan a la consulta vigente o al C25 con antecedente archivado.'})
        cambio_en(cf[44],{'B':'LLAY LLAY y TREHUACO. CALDERA y LA CALERA son distintas. El artículo en CANADA se corrige sólo en la identidad aprobada.'})
        for vals in (
            {'A':CO11,'B':'Corrección histórica territorial o de identidad aprobada',
             'C':conteos[CO11],'D':'Se retira sólo la cláusula invalidada. C25 únicos con ese código.'},
            {'A':'Diferencias complementarias retiradas','B':'Historial por CO/GC y comuna en paquete V7.1','C':len(retiros),'D':None},
            {'A':'Conciliación V7.1','B':'Gestiones activas del libro complementario',
             'C':sum(not r['tipo'].startswith('Archivada') for r in consultas.values()),'D':None},
        ):
            n = max(cf)+1
            cf[n] = agregar_fila(cat,cf[45],n,vals,48)
        cat.find(S+'dimension').set('ref',f'A1:D{max(cf)}')
        resumen = libro.parse(libro.hojas['Resumen'])
        actualizar_fórmula(filas(resumen)[13],'B','COUNTIF(Comunas!E:E,"Manual")',
                           sum(v for (e,_),v in estados.items() if e=='Manual'))
        empaquetar(libro,salida,{hoja:bytes_xml(doc),libro.hojas[CATALOGO]:bytes_xml(cat),
                                libro.hojas['Resumen']:bytes_xml(resumen)})
        return {f'{e}/{f}':n for (e,f),n in estados.items()}


def ejecutar(h1, v6, v7, datos, destino, evidencia):
    if destino.exists() or evidencia.exists() or destino.resolve()==evidencia.resolve():
        raise ValueError('Se requieren rutas nuevas para los productos y la evidencia')
    manifiesto = json.loads(MANIFIESTO_V7.read_text())['productos cotejados por descarga']
    for nombre,p in manifiesto.items():
        archivo = (h1 if nombre==CONSOLIDADO else v7)/nombre
        if archivo_sha(archivo)!=p['SHA-256']:
            raise ValueError(f'Entrada V7 divergente: {nombre}')
    refs = fuentes(datos)
    destino.mkdir(parents=True)
    evidencia.mkdir(parents=True)
    base,plan,detalle = preparar_02a(h1,v7,destino)
    antes,qs,retiros = escribir_consultas(v7/NUEVAS,destino/NUEVAS)
    g2 = json_zip(v6/EVIDENCIA,'casos-internos-g2-v6.json')
    históricos_gc = {x['ID CO']:tuple(sorted({r['Referencia'] for r in x['referencias']
                      if str(r.get('Referencia','')).startswith('GC-')})) for x in g2}
    estados = escribir_maestro(v7/MAESTRO,destino/MAESTRO,base,plan,antes,qs,retiros,históricos_gc)
    copyfile(v7/PROPUESTAS,destino/PROPUESTAS)
    internos = json_zip(v7/EVIDENCIA,'fichas-internas-v7.json')
    for x in internos.values():
        if x['ID CO'] in ('CO-986','CO-987'):
            x['pregunta histórica V7'] = x.pop('pregunta')
            x.update(curso='Automático', código=CO11, decisión='Atribución territorial invalidada por ingeniería V7.1 §3.2')
    registro = json_zip(v7/EVIDENCIA,'registro-co-internos-v7.json')
    for x in g2:
        co = x['ID CO']
        x['filas consulta V6'] = x.pop('filas consulta')
        x['alcance activo V7.1'] = [dict(z,gestión=k) for k,z in qs.items() if co in z['CO'] and z['tipo']=='Sobrante']
        x['retiros V7.1'] = [dict(z,gestión=k) for k,z in retiros.items() if co in z['CO'].split(' | ')]
        x['comunas literales V6'] = x.pop('comunas')
        x['comunas'] = sorted({comuna(z).upper() for z in x['comunas literales V6']})
    manual = json_zip(v7/EVIDENCIA,'preguntas-manuales-v7.json')
    for co in ('CO-986','CO-987'):
        manual.pop(co)
    for x in manual.values():
        x['AO V7.1'] = {c:plan[c]['AO'] for c in x.get('C25',[])}
    resumen = {'C25':len(plan), 'DXQ CO históricas':1057,'estados 03':estados,'G2 persistentes':len(g2),
               'consultas V7':len(antes),'consultas V7.1':len(qs),'retiros':len(retiros),
               'consultas por tipo':dict(Counter(x['tipo'] for x in qs.values())),
               'AO modificados':sum(x['V7']['AO']!=x['V7.1']['AO'] for x in detalle.values()),
               'altas operativas':0,'cierres operativos':0,'exportaciones':0,'EnS corregida':'NO CALCULADO'}
    for nombre,d in {
        'fuentes.json':refs,'cambios-por-C25.json':detalle,'consultas-retiradas.json':retiros,
        'consultas-v7-1.json':qs,'fichas-internas-v7-1.json':internos,'registro-co-internos-v7-1.json':registro,
        'registro-g2-v7-1.json':g2,'preguntas-manuales-v7-1.json':manual,'resumen-v7-1.json':resumen,
        'contrato-v7-1.json':{'esquema':'H2.1-25F-CO-AV-V7.1','editable':['AO','AV','BB','BC','BD','BE'],
          'base H1':archivo_sha(h1/LIGERA),'base V7':archivo_sha(v7/LIGERA),
          'AV':'ID CO existente y pertinente','BD':'Diferencia válida vigente frente a AO H1',
          'BE':'AO H1 literal','consulta histórica emitida':1057},
    }.items():
        guardar_json(evidencia/nombre,d)
    return resumen


def main():
    p = ArgumentParser(description=__doc__)
    for k in ('h1','v6','v7','datos','destino','evidencia'):
        p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(ejecutar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
