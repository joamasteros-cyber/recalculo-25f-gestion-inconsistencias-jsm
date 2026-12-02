"""Cotejo de G materializada y de los ámbitos que la sustentan."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from textwrap import wrap
import json
import re

from hito1.diagnostico import normalizar
from hito1.exportacion_v6 import guardar_json
from hito1.motor_v6 import LIGERA, Libro, S, archivo_sha, celdas, filas
from .auditar_comunas_v7_2 import cotejar_celdas, enlaces, iguales_salvo
from .base_co_v4 import MAESTRO
from .ejecutar_comunas_v7_2 import PREGUNTA_RESUELTA, verificar_binario
from .ejecutar_comunas_v7_3 import COMPAÑEROS
from .fuentes_co_v7_3 import DATOS, ENTRADA, Fuentes, normalizadas
from .revision_co_v7 import TRANSFERENCIA, conjunto

REZAGOS = re.compile(r'(?i)\b(?:V[4-7](?:\.\d+)?|H1|SHA-256|about:blank|#gid|sin escritura nueva)\b|se interpreta')
GC = re.compile(r'\bGC-[0-9A-Z]+\b')
BASE = ('Caso','Comunas habituales','Comunas en cálculo','Diferencia')


def fail_si(condición,mensaje):
    if condición:
        raise ValueError(mensaje)


def campos_escritos(co,g,r,ids_activos,ids_archivados):
    líneas = g.splitlines()
    manual = r['pregunta vigente']
    esperadas = (
        *BASE,'Acción automática' if manual else 'Acción',
        *(('Acción manual pendiente',) if manual else ()),
    )
    fail_si(tuple(t.partition(': ')[0] for t in líneas[1:])!=esperadas,
            f'{co}: el orden o la estructura de G no es válido')
    fail_si(not líneas[0] or REZAGOS.search(g) or PREGUNTA_RESUELTA in g or len(líneas)!=len(set(líneas)),
            f'{co}: G contiene duplicación o historial de versiones')
    fail_si(co not in líneas[1],f'{co}: la ficha no aparece en Caso')
    for código in {z for a in r['ámbitos'] for z in a['casuísticas']}:
        fail_si(código not in líneas[0],f'{co}: el encabezado pierde la casuística {código}')
    for campo,linea in zip(('H','C texto','diferencia','acción'),líneas[2:6],strict=True):
        valores = {a['H']['texto'] if campo=='H' else a[campo] for a in r['ámbitos']}
        cuerpo = linea.partition(': ')[2]
        actuales = [re.sub(r'^Ámbito \d+: ','',v) for v in cuerpo.split(' | ')]
        fail_si(set(actuales)!=valores,f'{co}: {campo} de G contradice el alcance reconstruido')
    if manual:
        fail_si(líneas[-1].partition(': ')[2]!=manual,f'{co}: no figura la pregunta Manual vigente')
    activos_incluidos = set(GC.findall(líneas[5]))-{'GC-AF5D72D545'}-ids_archivados
    fail_si(activos_incluidos-ids_activos,f'{co}: G cita una gestión ajena o inexistente')
    for id_ in GC.findall(líneas[5]):
        if id_ in ids_archivados:
            fail_si(any(id_ in t and ('preparó' in t or 'solicitud activa' in t) for t in líneas[5].split('. ')),
                    f'{co}: una gestión archivada figura como activa')


def verificar_h(f,co,a,cs):
    h = a['H']
    estado = h['estado']
    valores = h['vigente']
    if estado in ('desconocida','agotada','histórica','reserva','correspondencia pendiente'):
        fail_si(bool(valores) or 'Ninguna entre' in a['diferencia'],
                f'{co}: H sin vigencia insuficiente para afirmar igualdad')
    if estado in ('declarada','declarada del ámbito','parcial','aceptada por ingeniería'):
        fail_si(valores!=normalizadas(x.get('D') for x in h['fuentes'] if x.get('F') in (
            'Acreditado','Cobertura parcial de origen corregida','Comuna habitual acreditada',
            'Listado aceptado por ingeniería')),
            f'{co}: H no coincide con las filas acreditadas')
    if estado in ('rectificada','agotada'):
        fail_si(valores!=normalizadas(z for x in h['fuentes'] for z in x['H resultado'])
                or any(not set(x['C25'])&cs or not set(x['rectificadas'])<=set(x['H original']) for x in h['fuentes']),
                f'{co}: la rectificación no corresponde a su C25 ni al listado histórico')
    if estado=='histórica':
        emitida = a['habitual emitida']
        fail_si(h['histórica']!=emitida,f'{co}: H histórica diverge de la consulta emitida')
    if 'Ninguna entre' in a['diferencia']:
        fail_si(not valores or set(valores)!=set(a['C']),f'{co}: igualdad H=C sin respaldo')
    if co in ('CO-036','CO-378','CO-255','CO-959'):
        fail_si(bool(valores),f'{co}: una referencia con reserva se presentó como H vigente')


def verificar_ámbito(f,co,a,clave,ep,universo,vinculados):
    cs = set(a['C25 vinculados'])
    fail_si(not cs or cs!=vinculados or set(a['C25 de contexto'])!=universo,f'{co}: mezcla de roles o ámbitos C25')
    fail_si(tuple(a['identidad'])!=clave or tuple(a['episodio'])!=ep,f'{co}: identidad o episodio divergente')
    calculadas = normalizadas(f.b[c].get('Z') for c in universo)
    fail_si(a['C']!=calculadas,f'{co}: C no coincide con los valores físicos de su episodio')
    fail_si(a['E']!=normalizadas(z for q in f.qs[co] if q['DXQ'] in a['DXQ propios'] for z in q.get('E',[])),
            f'{co}: la afectación declarada diverge de la consulta propia')
    ao = {c:x['AO'] for x in a['AO final'] for c in x['C25']}
    fail_si(ao!={c:f.b[c].get('AO') for c in cs},f'{co}: el comentario almacenado contradice la acción')
    verificar_h(f,co,a,cs)
    if 'Comentario vigente: NO APLICA.' in a['acción'] or 'AO quedó en NO APLICA.' in a['acción']:
        fail_si(set(ao.values())!={'NO APLICA'},f'{co}: G atribuye NO APLICA a un comentario con respaldo')
    for código,actos in a['actuaciones'].items():
        for x in actos:
            c = x['C25']
            fail_si(c not in cs,f'{co}: acto aplicado a un C25 ajeno')
            if código in ('CO-06A','CO-06B','CO-07') and x['acción']!='Reserva':
                anterior = TRANSFERENCIA.fullmatch(x['cláusula']) if x['acción']=='CO-07 editorial' else None
                nombres = conjunto(anterior[1]) if anterior else {x.get('comuna')}
                texto = normalizar(ao[c])
                causal = 'transferencias de carga' if código=='CO-07' else 'topolog'
                fail_si(None in nombres or set(calculadas)&nombres or causal not in texto
                        or any(not re.search(r'(?<!\w)'+re.escape(z)+r'(?!\w)',texto) for z in nombres),
                        f'{co}: el respaldo {código} no coincide con AO y C de {c}')
            if código=='CO-10':
                fail_si(not set(x['retiradas'])<=set(calculadas),f'{co}: una ausencia retirada sigue fuera de C')
            if x.get('ID común'):
                fail_si(x['ID común']!=co,f'{co}: el acto se atribuyó a otro ID')
    return {x.get('AF') or x['AE'] for x in a['gestiones activas']}


def claves_independientes(f):
    grupos,vínculos = defaultdict(set),defaultdict(set)
    for c,r in f.b.items():
        clave = tuple(str(r[k]) for k in ('H','AG','G','D'))+(normalizar(r['E']),)
        ep = (str(r['A']),r['B'],round(float(r['U'])*86400),round(float(r['V'])*86400))
        k = clave,ep
        grupos[k].add(c)
        for co in (r.get('AV') or '').split(' | '):
            if co:
                vínculos[co,k].add(c)
    return grupos,vínculos


def auditar(v72,v73,evidencia,datos=DATOS):
    f = Fuentes(v72,datos)
    for nombre in COMPAÑEROS:
        verificar_binario(v73/nombre,archivo_sha(v72/nombre))
    registros = json.loads((evidencia/'registro-presentación-v7-3.json').read_text())
    agrupados,vinculados = claves_independientes(f)
    inventario = set()
    emitidas = set()
    manuales = set()
    c25_tratados = set()
    estados = Counter()
    cuenta = 0
    with Libro(v72/MAESTRO) as a, Libro(v73/MAESTRO) as b:
        ruta = b.hojas['Comunas']
        iguales_salvo(a,b,{ruta})
        antes,final = a.parse(ruta),b.parse(ruta)
        iniciales,finales = filas(antes),filas(final)
        assert list(iniciales)==list(finales)==list(range(1,989))
        assert final.find(S+'autoFilter').get('ref')=='A1:L988'
        for n,row in finales.items():
            if n==1:
                continue
            c = celdas(row)
            co = b.valor(c['A'])
            r = registros[co]
            estados[b.valor(c['E']),b.valor(c['F'])] += 1
            assert (r['curso'],r['estado'])==(b.valor(c['E']),b.valor(c['F']))
            texto = b.valor(c['G'])
            previo = a.valor(celdas(iniciales[n])['G'])
            altura = float(row.get('ht','15'))
            líneas = sum(max(1,len(wrap(l,width=56))) for l in texto.splitlines())
            fail_si(not 15*líneas<=altura<=409,f'{co}: altura guardada insuficiente para el texto')
            fail_si(c['G'].find(S+'f') is not None or c['G'].get('t') not in ('inlineStr','s') or texto==previo,
                    f'{co}: G no es prosa nueva visible')
            for p in (iniciales[n],row):
                p.attrib.pop('ht',None)
                p.attrib.pop('customHeight',None)
            scope_ids = set()
            for ámbito in r['ámbitos']:
                k = tuple(ámbito['identidad']),tuple(ámbito['episodio'])
                fail_si(k in scope_ids,f'{co}: ámbito duplicado')
                scope_ids.add(k)
                ids = verificar_ámbito(f,co,ámbito,*k,agrupados[k],vinculados[co,k])
                fail_si(ids-f.gestiones_por_id.keys(),f'{co}: referencia a una gestión inactiva')
                inventario.update(ids)
                cuenta+=1
                c25_tratados.update(ámbito['C25 vinculados'])
            if r['pregunta vigente']:
                manuales.add(co)
                assert f.pendientes[co]['pregunta']==r['pregunta vigente']
            ids_activos = {x.get('AF') or x['AE'] for x in f.gestiones[co]}
            ids_archivados = set(f.retiros) | {x['GC'] for x in f.co02[co] if x['GC'] and x['acción'].startswith('Retirada')}
            campos_escritos(co,texto,r,ids_activos,ids_archivados)
            emitidas.update(q['ID consulta'] for q in r['fuentes consultas'])
        assert len(registros)==987 and len(c25_tratados)==4007
        assert set(f.vínculos)==set(registros)
        assert set(f.pendientes)==manuales and len(manuales)==12
        assert estados=={('Automático','Trabajado'):975,('Manual','Pendiente'):10,('Insuficiente','Pendiente'):2}
        assert len(inventario)==175 and inventario==set(f.gestiones_por_id)
        assert len(emitidas)==1057 and emitidas==set(f.emitidas)
        cotejar_celdas(antes,final,[(n,'G') for n in range(2,989)])
    distintos = sum(r.get('AO')!=f.h1[c].get('AO') for c,r in f.b.items())
    assert distintos==3934
    resultado = {'G conformes':len(registros),'C25 verificados':len(f.b),'C25 con tratamiento CO':len(c25_tratados),
                 'AO distintos de H1 sin cambios respecto de V7.2':distintos,'ámbitos por ficha cotejados':cuenta,
                 'CO':987,'fichas transversales':2275,'casos Manual/Insuficiente':sorted(manuales),
                 'DXQ CO históricas':len(emitidas),'respuestas originales por SHA-256':len(f.hashes),
                 'observaciones fuentes':f.hallazgos,'gestiones activas':len(inventario),'retiros archivados':len(f.retiros),
                 'vínculos':enlaces(v73),'02A y compañeros':'Cuatro binarios exactos V7.2',
                 'Excel':'Validación funcional en Excel de escritorio pendiente de aceptación del usuario'}
    guardar_json(evidencia/'auditoría-v7-3.json',resultado)
    return resultado


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--v72',type=Path,default=ENTRADA)
    p.add_argument('--datos',type=Path,default=DATOS)
    for k in ('v73','evidencia'):
        p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(auditar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
