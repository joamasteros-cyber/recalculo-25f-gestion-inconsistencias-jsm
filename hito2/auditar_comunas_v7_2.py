"""Verifica alcance, coherencia y navegación de los archivos V7.2 guardados."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack, closing
from pathlib import Path
from urllib.parse import unquote
import json
import re

from openpyxl import load_workbook

from hito1.exportacion_v6 import guardar_json
from hito1.motor_v6 import LIGERA, Libro, S, archivo_sha, bytes_xml, celdas, filas
from hito1.reportes import CONSOLIDADO
from .base_co_v4 import MAESTRO
from .ejecutar_comunas_v7_2 import (
    ALCANCE, CATÁLOGO_CANADA, CONFIRMACIÓN, CONTADOR, HABITUAL_CANADA, PREGUNTA_RESUELTA, TITULARIDAD,
    ámbitos, fila_canada, filtro_comunas, huellas, json_zip, verificar_binario,
)
from .libros_co import CATALOGO, EVIDENCIA, FORMULARIO, HABITUAL, NUEVAS

CONTADORES_VERIFICADOS = {'CO-036':1,'CO-337':4,'CO-378':5}
G_EDITADAS = {*CONTADORES_VERIFICADOS,'CO-255','CO-959'}
RANGO = re.compile(r"'?([^'!]+)'?!([A-Z]+\d+)")
OBSOLETA = re.compile(r'antecedente territorial permite distinguir|FLORIDA se interpreta como LA FLORIDA',re.I)


def validar_resultado_canada(texto, pregunta=None):
    if OBSOLETA.search(texto):
        raise ValueError('Persiste la duda territorial resuelta de CANADA')
    if texto.count(CONFIRMACIÓN)!=1:
        raise ValueError('Resultado territorial de CANADA ausente o duplicado')
    if pregunta is not None and (
        OBSOLETA.search(pregunta) or pregunta!=TITULARIDAD or texto.count(pregunta)!=1
        or 'titularidad sigue Manual/Pendiente' not in texto or 'No corresponde a un alimentador de CGE' not in texto
    ):
        raise ValueError('Falta la gestión Manual legítima de titularidad o su fuente')


def validar_contador(co, texto, alcance):
    a,c = ALCANCE.findall(texto),CONTADOR.findall(texto)
    if a!=[str(len(alcance['C25']))] or c!=[str(alcance['AO distintos de H1'])]:
        raise ValueError(f'Contador de G incoherente con AO H1/vigente: {co}')


def iguales_salvo(libro_a,libro_b,partes):
    if libro_a.partes!=libro_b.partes:
        raise ValueError('Se agregaron o quitaron partes del XLSX')
    diferentes = {p for p in libro_a.partes if libro_a.z.read(p)!=libro_b.z.read(p)}
    if diferentes!=set(partes):
        raise ValueError(f'Partes OOXML modificadas fuera del alcance: {sorted(diferentes)}')


def cotejar_celdas(a,b,coords):
    aa,bb = filas(a),filas(b)
    for n,k in coords:
        ca,cb = celdas(aa[n])[k],celdas(bb[n])[k]
        pa,pb = dict(ca.attrib),dict(cb.attrib)
        pa.pop('t',None)
        pb.pop('t',None)
        if pa!=pb or ca.find(S+'f') is not None or cb.find(S+'f') is not None:
            raise ValueError(f'Se cambió el estilo, tipo de fórmula o atributos protegidos en {k}{n}')
        aa[n].remove(ca)
        bb[n].remove(cb)
    if bytes_xml(a)!=bytes_xml(b):
        raise ValueError('Se modificó contenido protegido además de las celdas de presentación')


def maestro(v71,v72,alcances):
    with Libro(v71/MAESTRO) as a, Libro(v72/MAESTRO) as b:
        hoja,cat = (b.hojas[s] for s in ('Comunas',CATALOGO))
        iguales_salvo(a,b,{hoja,cat,'xl/workbook.xml'})
        s0,s1 = a.parse(hoja),b.parse(hoja)
        antiguas = filas(s0)
        actuales = filas(s1)
        ids = {}
        estados = Counter()
        presentes = 0
        for n,r in actuales.items():
            if n==1:
                continue
            cs = celdas(r)
            co,e,f,g = (b.valor(cs[k]) for k in 'AEFG')
            if co in ids:
                raise ValueError(f'ID duplicado: {co}')
            ids[co] = n
            estados[e,f] += 1
            if CONTADOR.search(g):
                validar_contador(co,g,alcances[co])
                presentes += 1
            if co in CONTADORES_VERIFICADOS and alcances[co]['AO distintos de H1']!=CONTADORES_VERIFICADOS[co]:
                raise ValueError(f'El alcance aplicado a {co} no es el auditado')
            if co in ('CO-255','CO-959'):
                validar_resultado_canada(g,TITULARIDAD if co=='CO-255' else None)
            if co in G_EDITADAS and a.valor(celdas(antiguas[n])["G"])==g:
                raise ValueError(f'Falta regularización de {co}')
        assert list(ids)==[f'CO-{i:03}' for i in range(1,988)]
        assert estados=={('Automático','Trabajado'):975,('Manual','Pendiente'):10,('Insuficiente','Pendiente'):2}
        assert presentes==857 and max(ids.values())==988
        cotejar_celdas(s0,s1,[(ids[co],'G') for co in G_EDITADAS])
        c0,c1 = a.parse(cat),b.parse(cat)
        n = next(n for n,r in filas(c1).items() if b.valor(celdas(r).get('A'))=='Equivalencias V7')
        assert b.valor(celdas(filas(c1)[n])['B'])==CATÁLOGO_CANADA
        cotejar_celdas(c0,c1,[(n,'B')])
        w0,w1 = (l.parse('xl/workbook.xml') for l in (a,b))
        rango = s1.find(S+'autoFilter').get('ref')
        f0,_ = filtro_comunas(w0,rango,ids['CO-987'])
        f1,esperado = filtro_comunas(w1,rango,ids['CO-987'])
        assert f1.text==esperado and f0.text=='Comunas!$A$1:$L$858'
        f0.text = esperado
        assert bytes_xml(w0)==bytes_xml(w1)
        resumen = dict(b.stream('Resumen',cols={'B'}))
        assert [resumen[n]['B'] for n in (3,7,13,14)]==[987,2275,10,2]
    return {'fichas CO':len(ids),'fichas totales':2275,'contadores vigentes revisados':presentes,
            'contadores corregidos':CONTADORES_VERIFICADOS,'nombre local de filtro':esperado,
            'G regularizadas':sorted(G_EDITADAS),'filtro probado en Excel de escritorio':False}


def consultas(v71,v72):
    with Libro(v71/NUEVAS) as a, Libro(v72/NUEVAS) as b:
        assert list(b.hojas)==[HABITUAL,FORMULARIO]
        ruta = b.hojas[HABITUAL]
        iguales_salvo(a,b,{ruta})
        h0,h1 = a.parse(ruta),b.parse(ruta)
        n,r = fila_canada(b,h1)
        assert b.valor(celdas(r)['G'])==HABITUAL_CANADA
        validar_resultado_canada(b.valor(celdas(r)['G']))
        cotejar_celdas(h0,h1,[(n,'G')])
        datos = [(r.get('AF') or r.get('AE'),r.get('AH')) for n,r in b.stream(FORMULARIO,cols={'AE','AF','AH'}) if n>=6]
        assert len(datos)==len({k for k,t in datos})==175
        assert Counter(t for k,t in datos)=={'Sobrante':125,'Faltante':9,'Seguimiento documental':2,'Vigencia / listado habitual':39}
        retiros = json_zip(v71/EVIDENCIA,'consultas-retiradas.json')
        assert len(retiros)==8 and not set(retiros)&{k for k,t in datos}
        return {'gestiones activas':len(datos),'retiros históricos':len(retiros),'celda habitual regularizada':f'G{n}'}


def enlaces(v72):
    candidatos = {CONSOLIDADO,LIGERA,NUEVAS,None,EVIDENCIA}
    destinos = Counter()
    agrupados = 0
    with ExitStack() as stack:
        def abrir(name):
            return stack.enter_context(closing(load_workbook(v72/name)))
        maestro,consolidado,consultas = (abrir(x) for x in (MAESTRO,CONSOLIDADO,NUEVAS))
        with Libro(v72/LIGERA) as libro:
            por_fila = {n:r for n,r in libro.stream('BD Consolidado',cols={'BA','AV'}) if n>4}
        for hoja in maestro:
            for row in hoja:
                for celda in row:
                    link = celda.hyperlink
                    if not link:
                        continue
                    destino = unquote(link.target) if link.target else None
                    match = RANGO.fullmatch(link.location or '')
                    assert destino in candidatos,(celda.coordinate,destino)
                    destinos[destino or 'Internos'] += 1
                    if destino==EVIDENCIA:
                        assert (v72/destino).is_file()
                        continue
                    assert match,(celda.coordinate,link.location)
                    sheet,coord = match.groups()
                    if destino==CONSOLIDADO:
                        objetivo = consolidado[sheet]
                        valores = {c.value for c in objetivo[objetivo[coord].row]}
                        if celda.value not in valores:
                            miembros = {i for v in valores if isinstance(v,str) for i in v.split(' | ') if ' | ' in v}
                            assert celda.value in miembros,(celda.value,sheet,coord)
                            agrupados += 1
                    elif destino==NUEVAS:
                        objetivo = consultas[sheet][coord]
                        assert celda.value in str(objetivo.value).split(' | '),(celda.value,sheet,coord)
                    elif destino==LIGERA:
                        assert sheet=='BD Consolidado' and coord.startswith('BA')
                        reg = por_fila[int(coord[2:])]
                        assert celda.value in str(reg['AV']).split(' | '),(celda.value,reg)
                    else:
                        assert maestro[sheet][coord].value is not None
    assert [destinos[x] for x in (CONSOLIDADO,NUEVAS,LIGERA)]==[2167,119,11]
    return {**destinos,"destinos agrupados dentro del 01":agrupados}


def auditar(h1,v71,v72,evidencia,datos):
    for nombre,sha in huellas(h1,v71).items():
        verificar_binario(v72/nombre,sha)
    alc = ámbitos(h1,v72)
    m = maestro(v71,v72,alc)
    c = consultas(v71,v72)
    activas = json.loads((evidencia/'preguntas-manuales-v7-2.json').read_text())
    previas = json_zip(v71/EVIDENCIA,'preguntas-manuales-v7-1.json')
    assert activas.keys()==previas.keys() and len(activas)==12
    assert all(activas[co]==previas[co] for co in activas if co!='CO-255')
    assert not OBSOLETA.search(json.dumps(activas['CO-255'],ensure_ascii=False))
    assert activas['CO-255']['pregunta']==TITULARIDAD
    assert activas['CO-255']['motivos']==previas['CO-255']['motivos']
    assert activas['CO-255']['consultas']==previas['CO-255']['consultas']
    resuelta = json.loads((evidencia/'pregunta-territorial-resuelta.json').read_text())
    assert resuelta['estado']=='Resuelta en V7.1' and resuelta['pregunta']==PREGUNTA_RESUELTA
    ruta = datos/'03_respuestas_recibidas/Cartas/CGE/CGE_Comunas Resp.CGE.xlsx'
    with closing(load_workbook(ruta,read_only=True)) as w:
        tabla = w['Comunas sin Registro Previo']
        assert (tabla['J6'].value,tabla['K6'].value,tabla['L6'].value)==(
            'CANADA','N/A','No corresponde a un alimentador de CGE')
    verificación = {
        **m,**c,'vínculos cotejados por destino':enlaces(v72),
        'fuente CGE':{'ruta':str(ruta),'hoja':'Comunas sin Registro Previo','celdas':'J6, K6, L6','SHA-256':archivo_sha(ruta)},
        '02A, 01 y propuestas':'Coincidencia byte por byte con sus cortes fijados',
        'C25':7656,'fórmulas en filas C25':122496,'AO modificados desde V7.1':0,
        'Excel':'Validación funcional en Excel de escritorio pendiente de aceptación del usuario',
    }
    guardar_json(evidencia/'auditoría-v7-2.json',verificación)
    return verificación




def main():
    p = ArgumentParser(description=__doc__)
    for k in ('h1','v71','v72','evidencia','datos'):
        p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(auditar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
