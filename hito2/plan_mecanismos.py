"""Decisiones individuales, atribución de cláusulas y plan tipado por C25/campo."""

from collections import defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
import re

from hito1.diagnostico import normalizar
from .fuentes_mecanismos import evidencia
from .mecanismos import Dictamen, neutro, resolver, segundo

VERSION = 'H2.2-25F-ME-1'
REFERENCIA = re.compile(r'(?P<fecha>\d{2}[-/]\d{2}[-/]20\d\d)\s+(?P<hora>\d{1,2}:\d{2}(?::\d{2})?)')
ENUMERACION = re.compile(r'(?:^|\s)\d+[.)-]\s+')
MATERIAL_PENDIENTE = re.compile(r'no se pronuncia|falta identificar|se solicita.{0,70}(?:mecanismo|respaldo)')
RESERVAS_PREPARACION = {
    'ME-Q0001': 'Conciliar la cobertura del grupo LD y su cláusula compartida en Olivar.',
    'ME-Q0002': 'Conciliar la cobertura del grupo LD y su cláusula compartida en Olivar.',
    'ME-0431-01': 'Delimitar el alcance LD de la cláusula de las 23:00 en Paredones.',
    'ME-0434-01': 'Delimitar el alcance LD de la cláusula de las 23:00 en Paredones.',
    'ME-0299-01': 'Conciliar el comentario emitido y vigente y la cobertura de la generación anterior.',
}


def digest(x):
    return sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()


def efecto(dec):
    return dec.curso, dec.normalizacion, dec.mecanismo, dec.respaldo, dec.reserva_respaldo, dec.disponibilidad_alegada


def bloque(registro):
    # Identidad eléctrica e instantes originales. Los C25 conservan su evidencia propia.
    return digest([registro['CLAVE'],*(registro.get(k) for k in ('B','C','U','V','W','D','E','G','H','I','J'))])[:24]


def evaluar(canon, registros, respuestas):
    directos = defaultdict(set)
    acreditados = defaultdict(set)
    for x in canon['vínculos']:
        if x.get('estado vínculo') != 'Acreditado' or not x.get('referencia_C25'):
            continue
        if x.get('eje') == '3' and x.get('rol') == 'Registro potencialmente afectado':
            directos[x['id_consulta']].add(x['referencia_C25'])
        elif x.get('rol') == 'Grupo equivalente acreditado':
            acreditados[x['id_consulta']].add(x['referencia_C25'])
    grupos = {g['grupo']:g for g in canon['grupos']}
    salidas = []
    for consulta in sorted(canon['planes por consulta'],key=lambda q:q['ID consulta']):
        dxq = consulta['DXQ']
        ids = consulta['IDs común']
        candidatas = sorted(set(consulta['alcances candidatos']))
        fuentes = sorted(respuestas.get(dxq,[]),key=lambda f:f['respuesta'].origen)
        real = {x['respuesta'].origen:x for x in fuentes}
        grupo = grupos.get(consulta['grupo'])
        cobertura = (grupo and set(grupo['candidatos ordenados']) == set(candidatas) == acreditados[dxq]
             and len(grupo['DXQ']) == len(candidatas) == len(real) == grupo['filas de respuesta'])
        equivalencia = {}
        if cobertura:
            for c in candidatas:
                res = [resolver(registros[c],f['respuesta']) for f in real.values()]
                if res and all(q.curso == 'Automático' and efecto(q) == efecto(res[0]) for q in res):
                    equivalencia[c] = res[0]
            if len(equivalencia) != len(candidatas):
                equivalencia.clear()
        for c25 in candidatas or [None]:
            base = registros.get(c25,{})
            typed = [f for f in real.values() if normalizar(f['tipo'] or '') == normalizar(base.get('I') or '')]
            original = typed[0]['respuesta'] if len(typed) == 1 else None
            decisión = equivalencia.get(c25) or resolver(base,original)
            if len(typed)>1 and c25 not in equivalencia:
                contrapuestas=[resolver(base,f['respuesta']) for f in typed]
                if all(d.curso != 'Automático' for d in contrapuestas) and len({d.motivo for d in contrapuestas})==1:
                    decisión=contrapuestas[0]
            guardas = []
            if c25 not in directos[dxq] and c25 not in equivalencia:
                guardas.append('Acreditar correspondencia individual o equivalencia completa del grupo.')
            if base.get('subestación discrepante'):
                guardas.append('Conciliar la subestación derivada entre 02 y 02A.')
            if consulta['ID consulta'] in RESERVAS_PREPARACION:
                guardas.append(RESERVAS_PREPARACION[consulta['ID consulta']])
            if consulta['reserva']:
                guardas.append(consulta['reserva'])
            if len(typed) > 1 and c25 not in equivalencia:
                guardas.append('Conciliar las respuestas físicas y su asignación.')
            if guardas:
                preparación = 'Reservada'
            elif decisión.curso == 'Automático':
                preparación = 'Preparada'
            else:
                preparación = decisión.curso
            meta = [evidencia(f) for f in real.values()]
            entrada = {
                'C25':c25,'CLAVE':base.get('CLAVE'),'bloque':bloque(base) if c25 else None,
                'DXQ':dxq,'DXI':consulta['DXI'],'ID consulta':consulta['ID consulta'],'IDs ME':ids,
                'grupo':consulta['grupo'],'tipo':base.get('I'),'paño':base.get('D'),
                'consumo':base.get('E'),'coordinado':base.get('H'),'barra':base.get('G'),
                'inicio':base.get('U'),'disponibilidad':base.get('V'),'normalización':base.get('W'),
                'vigente AM':base.get('AM'),'vigente AN':base.get('AN'),
                'emitido':consulta['comentario emitido'],'fuentes':meta,'huella fuentes':digest(meta),
                'dictamen':asdict(decisión),'preparación':preparación,'reservas':guardas,
            }
            salidas.append(entrada)
    return salidas


def subambito(r):
    return tuple(r.get(x) for x in ('B','C','G','H','D','E','I','U','V'))


def cláusulas_texto(texto):
    s = re.sub(r'^\s*Comentario CEN\s*:\s*','',texto,flags=re.I).strip()
    if not s:
        return ()
    if ENUMERACION.match(s):
        segmentos = ENUMERACION.split(s)
        return tuple(x.strip() for x in segmentos if x.strip())
    return (s,)


def inventariar(composición, registros, miembros):
    portadores = defaultdict(list)
    for c in miembros:
        x = registros[c].get('AM')
        if neutro(x):
            continue
        if not isinstance(x,str):
            portadores[(repr(x),'tipo incompatible',c)].append(c)
            continue
        encontrados=cláusulas_texto(x)
        if not encontrados:
            portadores[(x,'prefijo editorial',c)].append(c)
        for t in encontrados:
            ámbito = None if REFERENCIA.search(t) else digest(subambito(registros[c]))
            portadores[t,'literal',ámbito].append(c)
    alcances = defaultdict(list)
    for c in miembros:
        alcances[subambito(registros[c])].append(c)
    inventario=[]
    for (t,clase,_),origen in sorted(portadores.items(),key=lambda e:(e[0][0],e[1])):
        refs = [(m['fecha'].replace('/','-'),m['hora']) for m in REFERENCIA.finditer(t)]
        ámbito = sorted({c for p in origen for c in alcances[subambito(registros[p])]})
        identificados = []
        for fecha,hora in refs:
            n = len(hora.split(':'))
            hora = ':'.join(x.zfill(2) for x in hora.split(':'))
            candidatos = [(c,segundo(registros[c]['W'])) for c in ámbito]
            candidatos = [(c,d) for c,d in candidatos if d and d.strftime('%d-%m-%Y') == fecha
                        and d.strftime('%H:%M' if n == 2 else '%H:%M:%S') == hora]
            identificados.extend(candidatos)
        reserva = ''
        if refs:
            scope = sorted({c for c,_ in identificados})
            if len(refs)!=1 or len({n for _,n in identificados})!=1:
                reserva = 'Conciliar los instantes o el referente eléctrico de la cláusula.'
            if not reserva and len({subambito(registros[c]) for c in scope})>1:
                reserva = 'Confirmar cobertura entre los subámbitos coincidentes.'
        else:
            scope = sorted(origen)
            if clase!='literal' or len({subambito(registros[c]) for c in scope})>1:
                reserva = 'Conciliar el contenido o su alcance entre portadores.'
        pendiente = bool(MATERIAL_PENDIENTE.search(normalizar(t)))
        inventario.append({'id':digest([composición,t,origen]),'literal':t,'tipo':clase,
                           'portadores':origen,'ámbito candidato':ámbito,'alcance buscado':scope,
                           'reserva':reserva,'observación pendiente':pendiente})
    return inventario


def construir(registros, decisiones):
    por_c = defaultdict(list)
    por_clave = defaultdict(list)
    vistas=set()
    for q in decisiones:
        huella=digest(q)
        if q['C25'] and huella not in vistas:
            por_c[q['C25']].append(q)
            vistas.add(huella)
    universo = {registros[c]['CLAVE'] for c in por_c}
    for c,r in registros.items():
        if r['CLAVE'] in universo:
            por_clave[r['CLAVE']].append(c)
    listos = {}
    for c,qs in por_c.items():
        viables = [q for q in qs if q['preparación']=='Preparada']
        efectos = {efecto(Dictamen(**q['dictamen'])) for q in viables}
        if len(efectos)==1 and len(viables)==len(qs):
            listos[c] = viables
        elif viables:
            for q in viables:
                q['preparación'] = 'Reservada'
                q['reservas'].append('Conciliar dictámenes concurrentes del C25 antes de escribir.')
    composiciones = {}
    acciones = {}
    for clave,miembros in sorted(por_clave.items()):
        miembros=sorted(miembros)

        def acción(c,campo,nuevo,registros_causales,dependencias=()):
            base = registros[c].get(campo)
            refs = sorted({q['ID consulta'] for q in registros_causales})
            if base == nuevo or not refs:
                return
            acciones[c,campo]={'C25':c,'campo':campo,'anterior':base,'posterior':nuevo,'CLAVE':clave,
                'consultas causales':refs,'bloques':sorted({q['bloque'] for q in registros_causales}),
                'IDs ME causales':sorted({m for q in registros_causales for m in q['IDs ME']}),
                'huellas de fuente':sorted({q['huella fuentes'] for q in registros_causales}),
                'dependencias':sorted(dependencias),'versión':VERSION}
        inventario = inventariar(clave,registros,miembros)
        activos = {c:listos[c] for c in miembros if c in listos}
        reservados = set()
        for l in inventario:
            if not l['reserva'] or not l['observación pendiente']:
                continue
            candidatos = l['alcance buscado'] or l['ámbito candidato']
            if l['reserva'] == 'Confirmar cobertura entre los subámbitos coincidentes.':
                # La observación compartida conserva lo pendiente. Cada alcance respondido
                # se acredita desde el literal de su propia consulta y la decisión individual.
                n = normalizar(l['literal'])
                l['cobertura independiente'] = [c for c in candidatos if c in activos and all(
                    any(n in normalizar(e) for e in q['emitido'] if isinstance(e,str)) for q in activos[c])]
                candidatos = set(candidatos)-set(l['cobertura independiente'])
            reservados.update(set(candidatos)&activos.keys())
        for c,qs in activos.items():
            d = qs[0]['dictamen']
            if c in reservados and (d['normalizacion'] is not None or d['mecanismo']):
                for q in qs:
                    q['preparación'] = 'Reservada'
                    q['reservas'].append('Conciliar una cláusula pendiente con el ámbito del bloque.')
                continue
            if d['normalizacion'] is not None:
                acción(c,'W',d['normalizacion'],qs)
            if d['respaldo']:
                acción(c,'AN',d['respaldo'],qs)
        activos = {c:qs for c,qs in activos.items() if qs[0]['preparación']=='Preparada'}
        mecanismos = {c:qs[0]['dictamen']['mecanismo'] for c,qs in activos.items() if qs[0]['dictamen']['mecanismo']}
        cert = {c for c in activos if (c,'W') in acciones or c in mecanismos}
        partes = []
        afectados=set()
        for l in inventario:
            scope=set(l['alcance buscado'])
            cubiertos = set(l.get('cobertura independiente', ())) if l['reserva'] else scope
            resueltos = cubiertos & cert if l['observación pendiente'] else set()
            l['resueltos'] = sorted(resueltos)
            l['certificados'] = {c: [q['ID consulta'] for q in activos[c]] for c in sorted(resueltos)}
            resto = scope - resueltos
            afectados.update(resueltos)
            if not resto and resueltos:
                continue
            contexto = ', '.join(sorted(resto or set(l['portadores'])))
            prefijo = 'Antecedente con alcance por conciliar' if l['reserva'] else 'Antecedente de cálculo'
            partes.append(f'{prefijo} ({contexto}) — {l["literal"]}')
        by = defaultdict(list)
        for c,m in mecanismos.items():
            r=registros[c]
            by[m,segundo(r['W']),r.get('E'),r.get('I')].append(c)
        for (m,hora,e,tipo),cs in sorted(by.items()):
            partes.append(f'{m}. Normalización {hora:%d-%m-%Y %H:%M:%S}. {e} ({tipo}, {", ".join(cs)}).')
        for c,qs in sorted(activos.items()):
            alegada=qs[0]['dictamen']['disponibilidad_alegada']
            if alegada:
                partes.append(f'Disponibilidad informada para {c} — {alegada:%d-%m-%Y %H:%M:%S}. Se conserva la disponibilidad en cálculo.')
            if qs[0]['dictamen']['regla']=='M08':
                partes.append(f'Recuperación parcial ajena a {c}. '+qs[0]['fuentes'][0]['respuesta']['valores'][3])
        pendientes = defaultdict(set)
        for c in miembros:
            for q in por_c.get(c,()):
                if q['preparación'] == 'Preparada':
                    continue
                motivo = ' '.join(q['reservas']) if q['reservas'] else q['dictamen']['motivo']
                pendientes[q['preparación'],motivo].add(c)
        for (estado,motivo),cs in sorted(pendientes.items()):
            alcance='Alcance candidato' if estado=='Reservada' else 'Bloque pendiente'
            partes.append(f'{alcance} ({", ".join(sorted(cs))}) — {motivo}')
        texto = '\n'.join(partes) or 'NO APLICA'
        modificadores = afectados | set(mecanismos) | {c for c,qs in activos.items() if
            qs[0]['dictamen']['disponibilidad_alegada'] or qs[0]['dictamen']['regla']=='M08'}
        causas = [q for c in sorted(modificadores) for q in activos[c]]
        cohortes={(subambito(registros[c]),registros[c].get('AM')) for c in modificadores}
        portadores_resueltos={p for l in inventario if l['resueltos'] for p in l['portadores']}
        deps = {c for c in cert if (c,'W') in acciones}
        destinos={}
        for c in miembros:
            r=registros[c]
            replica = c in portadores_resueltos or ((subambito(r),r.get('AM')) in cohortes and not neutro(r.get('AM')))
            materializar = (c in modificadores or replica) and len(texto)<=32767 and not (
                not neutro(r.get('AM')) and not isinstance(r.get('AM'),str))
            destinos[c]=('Bloque acreditado con efecto' if c in modificadores else 'Réplica de cohorte cotejada'
                         if replica else 'Sin acreditación de réplica fuera de su ámbito')
            if materializar:
                acción(c,'AM',texto,causas,[(p,'W') for p in deps])
            elif c in modificadores or replica:
                destinos[c] = 'Materialización reservada por tipo o extensión'
        composición={'CLAVE':clave,'inventario':inventario,'texto':texto,'destinos':destinos,
                     'versión':VERSION,'causas':sorted({q['ID consulta'] for q in causas})}
        composición['huella']=digest(composición)
        for c in miembros:
            if (c,'AM') in acciones:
                acciones[c,'AM']['huella composición']=composición['huella']
        composiciones[clave]=composición
    return acciones, composiciones
