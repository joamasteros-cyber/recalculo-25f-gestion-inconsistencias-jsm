"""Compone la presentación V7.2 a partir del corte de negocio auditado V7.1."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile
import json
import re

from hito1.exportacion_v6 import cambio_en, guardar_json
from hito1.motor_v6 import LIGERA, Libro, S, archivo_sha, bytes_xml, celdas, filas
from hito1.reportes import CONSOLIDADO
from .base_co_v4 import MAESTRO
from .base_co_v5 import leer_02a
from .ejecutar_comunas_v7_1 import json_zip
from .entregables_co_v4 import PROPUESTAS
from .libros_co import CATALOGO, EVIDENCIA, HABITUAL, NUEVAS


MANIFIESTO = Path('manifiestos/hito2-1-comunas-v7-1.json')
H1_SHA = 'ba0ef974280ee33454a78fa155a83cbb6a9ccb8b6d6b45da4866d86755d88d26'
INMUTABLES = (CONSOLIDADO, LIGERA, PROPUESTAS)
FICHAS_CANADA = ('CO-255','CO-959')
C25_CANADA = {'C25-4358','C25-4359','C25-4360'}
PREGUNTA_RESUELTA = ('¿El antecedente territorial permite distinguir FLORIDA y LA FLORIDA '
                    'para CANADA antes de su revisión de titularidad?')
TITULARIDAD = ('¿Qué antecedente acredita la titularidad de CANADA y, si corresponde, la asociación del '
               'consumo LD al RE de CGE en SANTA RAQUEL, dentro de la misma instalación y empresa?')
CONFIRMACIÓN = ('Ingeniería confirmó que, exclusivamente para CANADA de CGE en SANTA RAQUEL, '
                'la referencia a FLORIDA correspondía a LA FLORIDA por una diferencia en el artículo.')
FUENTE_CGE = ('CO-255-01, CGE/CGE_Comunas Resp.CGE.xlsx, Comunas sin Registro Previo!6, '
              'K6 = N/A, L6 = «No corresponde a un alimentador de CGE».')
HABITUAL_CANADA = (CONFIRMACIÓN + ' La titularidad sigue en reserva por la respuesta CO-255-01. '
                  'No hay listado habitual recibido de CGE. La cobertura de Enel CO-788 conserva su propio ámbito.')
CATÁLOGO_CANADA = ('LLAY LLAY y TREHUACO. CALDERA y LA CALERA son distintas. '+CONFIRMACIÓN)
CONTADOR = re.compile(r'\b(\d+) AO difieren de H1\b')
ALCANCE = re.compile(r'\bAlcance vinculado de (\d+) C25\.')


def verificar_binario(path, sha):
    if not path.is_file() or archivo_sha(path)!=sha:
        raise ValueError(f'Falta el binario exacto o su SHA-256 diverge: {path.name}')


def huellas(h1,v71):
    m = json.loads(MANIFIESTO.read_text())
    productos = m['productos cotejados por descarga']
    verificar_binario(h1/LIGERA,H1_SHA)
    sha01 = m['01 compañero']['SHA-256']
    verificar_binario(h1/CONSOLIDADO,sha01)
    for nombre in (LIGERA,MAESTRO,NUEVAS,PROPUESTAS,EVIDENCIA):
        verificar_binario(v71/nombre,productos[nombre]['SHA-256'])
    return {CONSOLIDADO:sha01, **{k:productos[k]['SHA-256'] for k in (LIGERA,PROPUESTAS)}}


def ámbitos(h1,v71):
    original,vigente = (leer_02a(p/LIGERA) for p in (h1,v71))
    if original.keys()!=vigente.keys() or len(vigente)!=7656:
        raise ValueError('Universo C25 divergente respecto de H1')
    destinos = defaultdict(set)
    for c,r in vigente.items():
        for co in (r['AV'] or '').split(' | '):
            if co:
                destinos[co].add(c)
    for co in FICHAS_CANADA:
        if destinos[co]!=C25_CANADA or any(vigente[c]['AO']!='NO APLICA' for c in C25_CANADA):
            raise ValueError(f'Alcance de CANADA divergente para {co}')
    return {co:{'C25':sorted(cs),'AO distintos de H1':sum(vigente[c]['AO']!=original[c]['AO'] for c in cs)}
            for co,cs in destinos.items()}


def resultado_canada(co, alcance):
    cs = ', '.join(alcance['C25'])
    efecto = (f'Se retiró la falsa ausencia de los tres C25 ({cs}) y AO quedó en NO APLICA. '
              'La diferencia de sobrante de CO-959 quedó archivada en la evidencia V7.1.')
    if co=='CO-959':
        return (f'{CONFIRMACIÓN} {efecto} El vínculo conserva el antecedente del C25 de origen. '
                'La titularidad se concilia en CO-255.')
    recuento = f'Alcance vinculado de {len(alcance["C25"])} C25. {alcance["AO distintos de H1"]} AO difieren de H1.'
    return (f'{CONFIRMACIÓN} {efecto} {recuento}\n\n'
            f'La titularidad sigue Manual/Pendiente por la respuesta de {FUENTE_CGE} '
            'La respuesta de CGE no acredita un listado habitual. La respuesta de Enel CO-788 conserva su propio ámbito.'
            f'\n\n{TITULARIDAD}')


def texto_actual(anterior, actual, nuevo, referencia):
    """Concilia contenido generado y conserva anotaciones posteriores separadas."""
    for conocido in (nuevo,anterior):
        if actual==conocido or actual.startswith(conocido+'\n\n'):
            return nuevo+actual[len(conocido):]
    raise ValueError(f'Resultado vigente divergente en {referencia}. Conciliar la edición antes de continuar.')


def cambiar_contadores(texto, alcance):
    texto = ALCANCE.sub(f'Alcance vinculado de {len(alcance["C25"])} C25.',texto)
    return CONTADOR.sub(f'{alcance["AO distintos de H1"]} AO difieren de H1',texto)


def filtro_comunas(workbook, filtro, último):
    hojas = [x.get('name') for x in workbook.find(S+'sheets')]
    nombres = [n for n in workbook.find(S+'definedNames')
               if n.get('localSheetId')==str(hojas.index('Comunas')) and n.get('name')=='_xlnm._FilterDatabase']
    if len(nombres)!=1 or filtro!=f'A1:L{último}':
        raise ValueError('El nombre local y el filtro de Comunas requieren conciliación')
    artefacto = nombres[0]
    esperado = f'Comunas!$A$1:$L${último}'
    normalizado = artefacto.text.replace("'Comunas'!",'Comunas!',1)
    if normalizado not in ('Comunas!$A$1:$L$858',esperado):
        raise ValueError(f'Rango local inesperado: {artefacto.text}')
    return artefacto,artefacto.text if normalizado==esperado else esperado


def escritura(libro,destino,partes):
    if not partes:
        copyfile(libro.z.filename,destino)
        return
    with ZipFile(destino,'w') as salida:
        for info in libro.z.infolist():
            nombre = info.filename
            salida.writestr(info,partes[nombre] if nombre in partes else libro.z.read(nombre))


def revisar_maestro(referencia, actual, salida, alcances):
    cambios,partes = {},{}
    with Libro(referencia) as congelado, Libro(actual) as l:
        hoja = l.hojas['Comunas']
        doc = l.parse(hoja)
        actuales = filas(doc)
        original = {congelado.valor(celdas(r)['A']):congelado.valor(celdas(r)['G'])
                    for n,r in filas(congelado.parse(congelado.hojas['Comunas'])).items() if n>1}
        ids = [l.valor(celdas(r)['A']) for n,r in actuales.items() if n>1]
        if ids!=list(original):
            raise ValueError('Identificadores del maestro divergentes')
        for n,co in zip((i for i in actuales if i>1),ids,strict=True):
            row = actuales[n]
            anterior = original[co]
            vigente = l.valor(celdas(row)['G'])
            if co in FICHAS_CANADA:
                nuevo = texto_actual(anterior,vigente,resultado_canada(co,alcances[co]),co)
            else:
                nuevo = cambiar_contadores(vigente,alcances[co]) if CONTADOR.search(vigente) else vigente
            if nuevo!=vigente:
                cambio_en(row,{'G':nuevo})
                cambios[co] = {'celda':f'G{n}','antes':vigente,'después':nuevo,'alcance':alcances[co]}
        if cambios:
            partes[hoja] = bytes_xml(doc)
        ruta_cat = l.hojas[CATALOGO]
        cat = l.parse(ruta_cat)
        row = next(r for r in filas(cat).values() if l.valor(celdas(r).get('A'))=='Equivalencias V7')
        previo = l.valor(celdas(row)['B'])
        anterior = 'LLAY LLAY y TREHUACO. CALDERA y LA CALERA son distintas. El artículo en CANADA se corrige sólo en la identidad aprobada.'
        leyenda = texto_actual(anterior,previo,CATÁLOGO_CANADA,CATALOGO)
        if leyenda!=previo:
            cambio_en(row,{'B':leyenda})
            partes[ruta_cat] = bytes_xml(cat)
        wb = l.parse('xl/workbook.xml')
        nombre,esperado = filtro_comunas(wb,doc.find(S+'autoFilter').get('ref'),max(actuales))
        antes = nombre.text
        if antes!=esperado:
            nombre.text = esperado
            partes['xl/workbook.xml'] = bytes_xml(wb)
        escritura(l,salida,partes)
    return {'G':cambios,'catálogo':{'antes':previo,'después':leyenda},'filtro':{'antes':antes,'después':esperado}}


def fila_canada(libro,doc):
    candidatas = []
    for n,r in filas(doc).items():
        cs = celdas(r)
        v = tuple(libro.valor(cs.get(k)) for k in ('K','N','O','P','Q','R','F'))
        if v==('CO-255','85','724','963','4365','CANADA','Referencia histórica corregida — titularidad en reserva'):
            candidatas.append((n,r))
    if len(candidatas)!=1:
        raise ValueError('La fila habitual derivada de CANADA no es inequívoca')
    return candidatas[0]


def revisar_consultas(referencia,actual,salida):
    with Libro(referencia) as a, Libro(actual) as l:
        ruta = l.hojas[HABITUAL]
        doc = l.parse(ruta)
        n,row = fila_canada(l,doc)
        _,ref = fila_canada(a,a.parse(a.hojas[HABITUAL]))
        antes = l.valor(celdas(row)['G'])
        nuevo = texto_actual(a.valor(celdas(ref)['G']),antes,HABITUAL_CANADA,HABITUAL)
        partes = {}
        if nuevo!=antes:
            cambio_en(row,{'G':nuevo})
            partes[ruta] = bytes_xml(doc)
        escritura(l,salida,partes)
    return {'celda':f'G{n}','antes':antes,'después':nuevo}


def preguntas(paquete):
    activas = json_zip(paquete,'preguntas-manuales-v7-1.json')
    co = activas['CO-255']
    anterior = co.pop('pregunta adicional V7')
    if anterior!=PREGUNTA_RESUELTA:
        raise ValueError('La pregunta territorial original diverge de la decisión aprobada')
    histórico = co.pop('evidencia V7')
    co['pregunta'] = TITULARIDAD
    archivo = {'ID CO':'CO-255','estado':'Resuelta en V7.1','pregunta':anterior,
               'fuente de resolución':'Confirmación de ingeniería, encargo V7.1 §3.4',
               'resultado':CONFIRMACIÓN,'evidencia histórica V7':histórico}
    return activas,archivo


def ejecutar(h1,v71,destino,evidencia,vigente=None):
    if destino.exists() or evidencia.exists() or destino.resolve()==evidencia.resolve():
        raise ValueError('Se requieren directorios nuevos para productos y evidencia')
    huellas_fijas = huellas(h1,v71)
    if vigente is not None:
        for nombre,sha in huellas_fijas.items():
            verificar_binario(vigente/nombre,sha)
    entrada = vigente or v71
    alcance = ámbitos(h1,v71)
    activas,resuelta = preguntas(v71/EVIDENCIA)
    destino.mkdir(parents=True)
    evidencia.mkdir(parents=True)
    m = revisar_maestro(v71/MAESTRO,entrada/MAESTRO,destino/MAESTRO,alcance)
    q = revisar_consultas(v71/NUEVAS,entrada/NUEVAS,destino/NUEVAS)
    for nombre in INMUTABLES:
        copyfile((h1 if nombre==CONSOLIDADO else v71)/nombre,destino/nombre)
    for nombre,dato in {
        'cambios-documentales-v7-2.json':{'maestro':m,'consultas':q},
        'alcances-y-contadores-v7-2.json':alcance,
        'preguntas-manuales-v7-2.json':activas,'pregunta-territorial-resuelta.json':resuelta,
        'contrato-v7-2.json':{'esquema':'H2.1-25F-CO-DOC-V7.2','binarios inmutables SHA-256':huellas_fijas,
                             'registro persistente':'manifiestos/catalogo-comunas-v7-1.json',
                             'retiros históricos':'Paquete V7.1, consultas-retiradas.json'},
    }.items():
        guardar_json(evidencia/nombre,dato)
    return {'G modificadas':list(m['G']),'filtro':m['filtro'],'Comunas habituales':q['celda']}


def main():
    p = ArgumentParser(description=__doc__)
    for k in ('h1','v71','destino','evidencia','vigente'):
        p.add_argument('--'+k,type=Path,required=k!='vigente')
    print(json.dumps(ejecutar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
