"""Construye resultados vigentes a partir de evidencia, sin aplicar tratamientos."""
from collections import defaultdict
from datetime import timedelta
import re

from hito1.diagnostico import normalizar
from hito1.validacion_v7 import segmentos
from .comentarios_co import AUSENCIA, G1_CLAUSE, causal
from .comunas import identidad
from .ejecutar_comunas_v7_2 import CONFIRMACIÓN
from .fuentes_co_v7_3 import SIN_COMUNA, alcance, claves_habitual, normalizadas
from .revision_co_v7 import EXPLÍCITA, comuna, conjunto

TÍTULO = {
    'CO-01':'Listado habitual sin diferencias', 'CO-02':'Cobertura habitual adicional',
    'CO-03':'Afectación fuera de la cobertura habitual', 'CO-04':'Cobertura habitual y afectación distintas',
    'CO-05':'Diferencia sin justificar', 'CO-06A':'Ausencia justificada por topología',
    'CO-06B':'Justificación topológica incorporada', 'CO-07':'Transferencias anteriores al evento',
    'CO-08':'Rectificación de cobertura habitual', 'CO-09':'Comunas sobrantes identificadas internamente',
    'CO-10':'Ausencia histórica contradicha por el cálculo', 'CO-11':'Corrección de atribución territorial',
    'G1-A':'Titularidad y correspondencia de consumo', 'G1-B':'Respuesta insuficiente por identidad',
    'G1-C':'Acreditación de cobertura o correspondencia pendiente',
    'G3-B':'Propuesta de registro y correspondencia eléctrica', 'G3-C':'Propuesta de registro y solapamiento',
}
CASOS_TERRITORIALES = {
    'CO-965':('CALDERA se atribuyó erróneamente a este alimentador. El antecedente corregido corresponde a LA CALERA; la diferencia original no se mantiene.','CO-11'),
    'CO-964':('El antecedente propio de LA PALMILLA acredita la confusión entre CALDERA y LA CALERA; la diferencia original no se mantiene.','CO-11'),
    'CO-986':('Ingeniería invalidó la atribución histórica de PUCÓN y VILLARRICA a VOLCAN.','CO-11'),
    'CO-987':('Ingeniería invalidó la atribución histórica de PUCÓN y VILLARRICA a SAN JOSE DE MAIPO.','CO-11'),
}
ARCHIVOS = {
    'CO-945':'SAN PABLO pertenece al listado habitual aceptado por ingeniería para CUQUIMO.',
    'CO-954':'La atribución histórica de PUCÓN y VILLARRICA fue invalidada para SAN JOSE DE MAIPO.',
    'CO-955':'La atribución histórica de PUCÓN y VILLARRICA fue invalidada para VOLCAN.',
    'CO-957':'TREGUACO era una variante de TREHUACO, acreditada en H y C para COELEMU.',
    'CO-959':'El artículo se corrigió para esta identidad. La titularidad sigue pendiente en CO-255.',
    'CO-963':'LLAI LLAY en el antecedente histórico y LLAY LLAY en el cálculo designan la misma comuna.',
    'CO-964':'La observación de LA CALERA perdió fundamento por la corrección territorial acreditada.',
    'CO-965':'La observación de LA CALERA perdió fundamento por la corrección territorial acreditada.',
}
RELACIONADA = {
    'CO-945':'CO-847', 'CO-954':'CO-987', 'CO-955':'CO-986', 'CO-957':'CO-271',
    'CO-959':'CO-255', 'CO-255':'CO-959', 'CO-847':'CO-945', 'CO-271':'CO-957',
    'CO-986':'CO-955', 'CO-987':'CO-954',
}
ESPECIALES = {
    'CO-002':'Falta acreditar el pronunciamiento de CEC para el paño de LA OBRA.',
    'CO-054':'Los antecedentes de CGE dejan pendiente la titularidad de NINQUIHUE y la correspondencia del RE con los LD.',
    'CO-132':'Los antecedentes de CGE dejan pendiente la titularidad de LONCOCHE y la eventual correspondencia con HUISCAPI.',
    'CO-187':'La respuesta de CGE indica ARICA. Ese antecedente es insuficiente para acreditar cobertura del LD asociado a PANAMERICANA/FRONTERA/CERRILLOS.',
    'CO-209':'La respuesta se refiere a ANDALIÉN/CONCEPCIÓN. Falta acreditar que corresponda al LD de PUENTE ALTO (TEC)/CAMILO HENRÍQUEZ.',
    'CO-985':'El CO de CGE corresponde a otra distribuidora. No se acreditó una consulta original aplicable al coordinado 114 y paño 32851.',
}


def claves_ao(texto):
    """Devuelve las comunas de cada cláusula explícita de ausencia presente en AO."""
    for t in segmentos(texto):
        explícita = EXPLÍCITA.fullmatch(t)
        m = explícita or AUSENCIA.fullmatch(t)
        if m:
            tipo = causal(t)
            if explícita and 'configuracion topologica' in normalizar(t):
                tipo = 'topológica'
            yield tipo,conjunto(m[1]),t


def pertenece(ao,código,cs):
    clase = 'topológica' if código in ('CO-06A','CO-06B') else código
    return any(clase==k and set(cs)<=t for k,t,_ in claves_ao(ao))


def natural(nombres):
    return ', '.join(nombres[:-1])+' y '+nombres[-1] if len(nombres)>1 else ''.join(nombres)


def unir(frases):
    return ' '.join(dict.fromkeys(t for t in frases if t))


def códigos_ocurridos(f,co,cs):
    actos = defaultdict(list)
    for c in sorted(cs):
        for a in f.plan.get(c,{}).get('acciones',[]):
            if a.get('ID común')==co:
                actos[a['código']].append(dict(a,C25=c))
        for a in f.censo[c]['actuaciones V7']:
            if co in a['CO']:
                código = {'CO-01 redundante':'CO-01','CO-07 editorial':'CO-07','G3 – CO-10':'CO-10'}.get(a['tipo'])
                if código:
                    actos[código].append({**a,'acción':a['tipo'],'C25':c})
    for x in f.g3_extra[co]:
        if x['C25'] in cs:
            for común in x['comunas']:
                actos['CO-08'].append({'acción':'Correspondencia comprobada','C25':x['C25'],'comuna':común,
                                        'consultas':x['consultas'],'código':'CO-08'})
    return dict(actos)


def h_cubierta(f,co,clave,cs,qs):
    ref = RELACIONADA.get(co)
    atadas = [x for id_ in (co,ref) if id_ for x in f.habituales[id_] if claves_habitual(x)==clave]
    históricos = f.habitual_emitida(qs)
    if co in ('CO-255','CO-959'):
        return {'estado':'reserva','vigente':[],'histórica':['florida'],
                'texto':'No hay listado habitual acreditado de CGE. '+CONFIRMACIÓN,'fuentes':atadas}
    if co in ('CO-036','CO-378'):
        h = normalizadas(z for q in f.qs[co] for z in q.get('H',[]))
        return {'estado':'correspondencia pendiente','vigente':[],'informada':h,
                'texto':f'La distribuidora informó {natural(f.nombres_co(h))} para la S/E {f.qs[co][0]["identidad"]["Subestación"]}; '
                        f'su correspondencia con la S/E {clave[1]} del cálculo sigue pendiente.', 'fuentes':atadas}
    explícitas = normalizadas(x.get('D') for x in atadas if x.get('F')=='Listado aceptado por ingeniería')
    if explícitas:
        return {'estado':'aceptada por ingeniería','vigente':explícitas,'histórica':históricos,
                'texto':natural(f.nombres_co(explícitas))+', listado aceptado por ingeniería para el episodio.', 'fuentes':atadas}
    correspondencias = {x['C25'] for x in f.g3_extra[co] if tuple(x['clave real'])==clave and x['C25'] in cs}
    rects = [x for id_ in (co,ref) if id_ for x in f.rectificaciones[id_]
             if set(x['C25']) & (cs if tuple(x['identidad'])==clave else correspondencias)]
    if rects:
        previo = normalizadas(z for x in rects for z in x['H original'])
        actual = normalizadas(z for x in rects for z in x['H resultado'])
        descartadas = normalizadas(z for x in rects for z in x['rectificadas'])
        inicial = f'Referencia anterior: {natural(f.nombres_co(previo))}.'
        vigente = (f' El antecedente habitual rectificado conserva {natural(f.nombres_co(actual))}.' if actual
                   else ' Listado habitual vigente desconocido.')
        return {'estado':'rectificada' if actual else 'agotada','vigente':actual,'histórica':previo,
                'rectificadas':descartadas,'texto':inicial+vigente,'fuentes':rects}
    parcial = normalizadas(x.get('D') for x in atadas if x.get('F') in (
        'Cobertura parcial de origen corregida','Comuna habitual acreditada'))
    if parcial:
        origen = ['caldera'] if co in ('CO-964','CO-965') else ['llai llay'] if co=='CO-963' else []
        literal = natural([z.upper() for z in origen])
        explicación = f'Referencia histórica {literal} regularizada a ' if origen else 'Referencia parcial acreditada: '
        return {'estado':'parcial','vigente':parcial,'histórica':origen,
                'texto':explicación+natural(f.nombres_co(parcial))+'. Resto del listado desconocido.', 'fuentes':atadas}
    id_qs = {q['ID consulta'] for q in qs if q['curso']=='Automático'}
    vigente = normalizadas(x.get('D') for x in atadas if x.get('L') in id_qs and x.get('F')=='Acreditado')
    declarada = normalizadas(z for q in qs if q['curso']=='Automático' for z in q.get('H',[]))
    if vigente and vigente==declarada:
        return {'estado':'declarada','vigente':vigente,'texto':natural(f.nombres_co(vigente))+', conforme a la respuesta recibida.',
                'fuentes':atadas}
    if co in f.g2:
        otros = {j for c0 in cs for j in f.b[c0]['AV'].split(' | ') if j!=co}
        coincidentes = [q for j in sorted(otros) for q in f.consultas(j,cs)
                        if identidad(q['identidad'])==clave and q['curso']=='Automático' and q.get('H')]
        listas = {tuple(normalizadas(q['H'])) for q in coincidentes}
        if len(listas)==1:
            actual = list(next(iter(listas)))
            ids = sorted({q['ID consulta'] for q in coincidentes})
            hojas = [x for j in sorted(otros) for x in f.habituales[j]
                     if claves_habitual(x)==clave and x.get('F')=='Acreditado' and x.get('L') in ids]
            if normalizadas(x.get('D') for x in hojas)==actual:
                return {'estado':'declarada del ámbito','vigente':actual,'consultas':ids,'fuentes':hojas,
                        'texto':natural(f.nombres_co(actual))+f', listado acreditado para el mismo ámbito ({natural(ids)}).'}
    if históricos:
        return {'estado':'histórica','vigente':[],'histórica':históricos,
                'texto':natural(f.nombres_co(históricos))+' (antecedente habitual de la consulta).','fuentes':atadas}
    return {'estado':'desconocida','vigente':[],'texto':'Listado habitual desconocido.','fuentes':atadas}


def texto_c(f,universo,co):
    cs = normalizadas(f.b[c].get('Z') for c in universo)
    sin = [c for c in universo if comuna(f.b[c].get('Z')) in SIN_COMUNA]
    texto = natural(f.nombres_co(cs)) or 'Sin comuna identificada'
    if co=='CO-337':
        ld = [c for c in universo if f.b[c]['I']=='LD']
        if len(ld)!=3 or sin!=['C25-6828'] or f.b[sin[0]]['I']!='RE':
            raise ValueError('Identidad discordante del RE o LD de EMELCA')
        texto += ' en tres registros LD; el RE C25-6828 tiene comuna SIN INFORMACION'
    elif sin and cs:
        tipos = natural(sorted({f.b[c]['I'] for c in sin}))
        texto += f'. También hay {len(sin)} {"registro" if len(sin)==1 else "registros"} {tipos} con comuna sin identificar'
    return cs,sin,texto+'.'


def grupos_ao(f,cs):
    por_ao = defaultdict(list)
    for c in sorted(cs):
        por_ao[f.b[c].get('AO')].append(c)
    return [{'AO':texto,'C25':filas,'distintos de H1':[c for c in filas if texto!=f.h1[c].get('AO')]}
            for texto,filas in por_ao.items()]


def estado_comentarios(ao):
    vacíos = sum(len(x['C25']) for x in ao if x['AO']=='NO APLICA')
    texto = sum(len(x['C25']) for x in ao if x['AO'] and x['AO']!='NO APLICA')
    if vacíos and not texto and all(x['AO']=='NO APLICA' for x in ao):
        return 'Comentario vigente: NO APLICA.'
    if vacíos:
        return 'El comentario queda en NO APLICA en el alcance sin respaldo adicional; otros registros conservan observaciones.'
    if texto:
        return 'El comentario vigente conserva los respaldos aplicables.'
    return 'El alcance no tiene comentario vigente registrado.'


def historial_vigente(f,cs):
    out = []
    for c in sorted(cs):
        x = f.históricos.get(c)
        if x and x.get('cláusula final') and x['cláusula final'] in (f.b[c].get('AO') or ''):
            out.append(x)
    return out


def frase_gestiones(gestiones):
    if not gestiones:
        return ''
    mensajes = []
    for t in ('Faltante','Vigencia / listado habitual','Seguimiento documental','Sobrante'):
        rs = [r for r in gestiones if r.get('AH')==t]
        if not rs:
            continue
        if t=='Faltante':
            mensajes.extend(f'Se preparó la consulta complementaria {r["AF"]} por {r["AC"]}.' for r in rs)
        elif t=='Vigencia / listado habitual':
            mensajes.extend(f'Se preparó la solicitud de listado habitual actualizado {r["AF"]}.' for r in rs)
        elif t=='Seguimiento documental':
            mensajes.extend(f'Se mantiene el seguimiento documental {r.get("AF") or r["AE"]}.' for r in rs)
        else:
            gs = natural(sorted({r.get('AF') or r['AE'] for r in rs}))
            mensajes.append(f'Se conserva el registro complementario interno {gs}.')
    return unir(mensajes)


def acción_g1(f,qs,acts,h,c,ao,luz):
    q = next((x for x in qs if x['grupo']=='G1' and x['curso']=='Automático'),None)
    if not q:
        return [],[],[],[]
    código = q['código']
    rec = h['vigente']
    falta,exceso = set(rec)-set(c),set(c)-set(rec)
    e = normalizadas(q.get('E') or [])
    fmt = lambda s:natural(f.nombres_co(s))
    diferencias,acciones,hallazgos = [],[],[]
    if not rec:
        diferencias.append('Cobertura y cálculo no se pueden comparar con un listado habitual inequívoco para este ámbito.')
        hallazgos.append('La cobertura del diagnóstico G1 no pudo conciliarse con la hoja de Comunas habituales.')
    elif código=='CO-01' and not (falta or exceso):
        diferencias.append('Ninguna entre el listado habitual y el cálculo del alcance.')
        if e:
            diferencias.append(f'La respuesta también ratifica afectación en {fmt(e)}.')
    else:
        if falta:
            cola = ' sin justificación acreditada' if código=='CO-05' else ''
            diferencias.append(f'Comunas habituales ausentes del cálculo: {fmt(falta)}{cola}.')
        if exceso:
            diferencias.append(f'Comunas en cálculo fuera del listado habitual: {fmt(exceso)}.')
        if e:
            diferencias.append(f'La distribuidora informó afectación durante el evento en {fmt(e)}.')
    if código in ('CO-02','CO-03','CO-04'):
        grupos_texto = [x['AO'] for x in ao if x['AO'] and x['AO']!='NO APLICA']
        if not grupos_texto or any(not any(re.search(r'(?<!\w)'+re.escape(z)+r'(?!\w)',normalizar(t))
                                            for t in grupos_texto) for z in set(e)):
            hallazgos.append('El listado de afectación requiere cotejo editorial contra el respaldo de AO.')
            acciones.append('Se conserva el comentario vigente para revisión del respaldo de afectación.')
        else:
            acciones.append('Se registró el listado habitual y el comentario conserva el respaldo de afectación del evento.')
    elif luz:
        acciones.append('Se acreditó el listado habitual. Se retiró la ratificación redundante del comentario y se conserva la explicación de la distribuidora en Comunas habituales.')
    elif código=='CO-01' and 'sin informacion' in set(comuna(z) for z in (q.get('C') or [])):
        acciones.append('Se registró el listado habitual y se conservan las observaciones de identidad no resueltas.')
    else:
        propias = acts.get(código,[])
        operaciones = {x['acción'] for x in propias}
        acciones.append('Se registró el listado habitual.')
        if 'Retiro G1' in operaciones:
            retirados = {x['C25'] for x in propias if x['acción']=='Retiro G1'
                         and G1_CLAUSE in normalizar(f.h1[x['C25']].get('AO'))
                         and G1_CLAUSE not in normalizar(f.b[x['C25']].get('AO'))}
            if retirados:
                cantidad = f'{len(retirados)} registros asociados' if len(retirados)>1 else '1 registro asociado'
                acciones.append(f'Se retiró la observación original de falta de pronunciamiento en {cantidad}.')
        if 'G1 ya ausente' in operaciones:
            acciones.append('Se verificaron registros que ya carecían de esa observación.')
        acciones.append(estado_comentarios(ao))
    return [código],diferencias,acciones,hallazgos


def acción_g3(f,qs,acts,ao):
    grupos = defaultdict(set)
    ejemplos = defaultdict(list)
    reservas = set()
    por_consulta = {q['ID consulta']:q.get('comuna consultada') for q in qs}
    hallazgos = []
    for código in ('CO-06A','CO-06B','CO-07','CO-08'):
        for a in acts.get(código,[]):
            comuna_ = a.get('comuna')
            if a['acción']=='Reserva':
                común = comuna_ or por_consulta.get(a.get('ID consulta'))
                if común:
                    reservas.add((a['C25'],común))
                continue
            if not comuna_:
                continue
            grupos[código].add(comuna_)
            ejemplos[código].append(a)
    diferencias,acciones = [],[]
    for código,nombres in grupos.items():
        ns = natural(f.nombres_co(nombres))
        if código=='CO-08':
            diferencias.append(f'La distribuidora descartó {ns} por corresponder a un antecedente referencial o desactualizado.')
            persistentes = [x for x in ejemplos[código] if any(x['comuna'] in z for _,z,_ in claves_ao(f.b[x['C25']].get('AO')))]
            if persistentes:
                hallazgos.append(f'El AO conserva una cláusula para una comuna rectificada en {len(persistentes)} actuaciones; requiere cotejo de causal y alcance.')
                acciones.append('Se rectificó la referencia habitual. Se requiere cotejar las cláusulas remanentes de este alcance.')
            else:
                acciones.append(f'Se rectificó la referencia habitual y el comentario queda sin la observación invalidada sobre {ns}.')
                if all(x['AO']=='NO APLICA' for x in ao):
                    acciones.append('Comentario vigente: NO APLICA.')
            continue
        válidos = [a for a in ejemplos[código] if pertenece(f.b[a['C25']].get('AO'),código,[a['comuna']])]
        if len(válidos)!=len(ejemplos[código]):
            hallazgos.append(f'No se pudo aislar en AO el respaldo {código} en todos los destinos acreditados.')
        modo = 'transferencias de carga anteriores al evento' if código=='CO-07' else 'la configuración topológica de la red al momento del evento'
        diferencias.append(f'Ausencia de {ns}: la distribuidora la justifica por {modo}.')
        if válidos:
            verbos = {a['acción'] for a in válidos}
            incorporó = verbos&{'Sustitución','Incorporación','CO-07 editorial'}
            if código=='CO-07':
                acciones.append(f'El comentario conserva el respaldo de transferencias para {ns}.')
            elif incorporó:
                verbo = 'incorporó' if 'Incorporación' in verbos else 'precisó'
                acciones.append(f'Se {verbo} en el comentario la justificación de {ns}.')
            else:
                inicial = {t for a in válidos for k,z,t in claves_ao(f.h1[a['C25']].get('AO'))
                           if k=='topológica' and a['comuna'] in z}
                final = {t for a in válidos for k,z,t in claves_ao(f.b[a['C25']].get('AO'))
                         if k=='topológica' and a['comuna'] in z}
                observación = 'Se comprobó y se conservó' if inicial==final else 'Se ratificó y se precisó'
                acciones.append(f'{observación} en el comentario la justificación de {ns}.')
    reservas -= {(x['C25'],x['comuna']) for ps in ejemplos.values() for x in ps}
    comunas_reservadas = {z for _,z in reservas}
    if comunas_reservadas:
        diferencias.append('Queda alcance sin aplicar para '+natural(f.nombres_co(comunas_reservadas))+'.')
    # Algunas consultas de una ficha tienen un alcance propio sin acción en este episodio.
    propios = {q.get('comuna consultada') for q in qs if q.get('comuna consultada')}
    restantes = propios-set.union(set(),*grupos.values())-comunas_reservadas
    if restantes:
        diferencias.append('El alcance conserva como antecedente la consulta por '+natural(f.nombres_co(restantes))+'.')
    return list(grupos),diferencias,acciones,hallazgos


def g2_y_territorio(f,co,cs,c,acts,h):
    códigos,diferencias,acciones = [],[],[]
    interno = f.g2.get(co)
    if interno:
        códigos.append('CO-09')
        retirado = f.retiros.get(co)
        if retirado and set(retirado['C25'])&cs:
            diferencias.append(f'El supuesto sobrante {retirado["sobrante invalidado"]} quedó invalidado. {ARCHIVOS[co]}')
            acciones.append(f'Se archivó la diferencia interna {co}; se conserva su antecedente.')
        elif not retirado:
            ref = natural(f.nombres_co(interno['comunas']))
            diferencias.append(f'La observación interna identifica {ref} como {"sobrante" if len(interno["comunas"])==1 else "sobrantes"}. No fue consultada originalmente a la distribuidora.')
            if co=='CO-934':
                diferencias.append('CALDERA y LA CALERA son comunas distintas; CALDERA figura como comuna física, incluido C25-4631.')
            acciones.append('El comentario vigente ya no contiene la observación administrativa G2; se conservan los consumos y los respaldos independientes.')
    if co in CASOS_TERRITORIALES and any(c0 in f.altas for c0 in cs):
        descripción,código = CASOS_TERRITORIALES[co]
        códigos.append(código)
        diferencias.insert(0,descripción)
        acciones.insert(0,'Se retiró del comentario la ausencia histórica invalidada; AO quedó en NO APLICA.')
        if co in ('CO-965','CO-964'):
            acciones.insert(1,'Se regularizó la referencia habitual a LA CALERA en el ámbito acreditado.')
        else:
            acciones.append(f'Se archivó el falso sobrante en la ficha interna {RELACIONADA[co]}.')
    if 'CO-10' in acts:
        lista_retiros = normalizadas(z for a in acts['CO-10'] for z in a['retiradas'])
        if not set(lista_retiros)<=set(c):
            raise ValueError(f'La equivalencia histórica no está presente en C para {co}')
        códigos.append('CO-10')
        diferencia = f'La ausencia histórica de {natural(f.nombres_co(lista_retiros))} quedó contradicha por el cálculo del mismo ámbito y episodio.'
        diferencias.append(diferencia)
        acciones.append('Se retiró sólo esa cláusula histórica; se conservó cualquier respaldo independiente.')
        if co=='CO-963':
            acciones.append('Comentario vigente: NO APLICA.')
    if co=='CO-847' and h["estado"]=="aceptada por ingeniería" and 'CO-07' in acts:
        diferencias.append('Ingeniería excluyó RIO NEGRO del antecedente histórico de CUQUIMO.')
        acciones.append('Se regularizó el listado habitual y se retiró la cláusula de RIO NEGRO en C25-7192. Se archivó la diferencia interna CO-945.')
    return códigos,diferencias,acciones


def manual(f,co,cs):
    x = f.pendientes.get(co)
    if not x:
        return [],[],[]
    if co=='CO-255':
        return ['G1-A','CO-11'],[
            'La diferencia del artículo quedó resuelta. CGE indica que CANADA no corresponde a un alimentador suyo; la titularidad sigue pendiente.'
        ],['Se retiró la falsa ausencia y los tres C25 quedaron en NO APLICA; se archivó el sobrante en CO-959. La respuesta de Enel CO-788 conserva su ámbito propio.']
    if co=='CO-337':
        return ['CO-01'],['La comuna física del RE sigue sin identificar. La distribuidora sí informó CASABLANCA.'],[
            'Se actualizó el listado habitual. Los tres LD quedaron con comentario NO APLICA y se precisó el AO del RE para reconocer la respuesta recibida.'
        ]
    if co in ('CO-036','CO-378'):
        return ['G1-C'],['La diferencia de S/E impide atribuir el listado recibido al ámbito de cálculo.'],[
            'Se precisó el comentario para reconocer la respuesta y se mantuvo pendiente la correspondencia eléctrica.'
        ]
    if co in ('CO-282','CO-285'):
        id_q = f'{co}-01'
        p = f.propuestas[id_q]['datos íntegros']
        comuna_p = p['Comunas \nAfectadas']
        potencia = str(p['Pérdida de consumo\n[MW]']).replace('.',',')
        usuarios = p['N° Clientes Afectados sin considerar demoras en la recuperación de servicio']
        cpph = str(p['Cpph equivalente\n [MW]']).replace('.',',')
        cabeza = f'Propuesta por {comuna_p}: {potencia} MW, {usuarios} clientes y CPPH {cpph}, paño {p["ID Paño"]}.'
        motivo = 'Conciliar su identidad con el paño 4602 y C25-4694.' if co=='CO-282' else 'Conciliar la potencia ya registrada en C25-4806 para evitar duplicación.'
        return ['G3-B' if co=='CO-282' else 'G3-C'],[cabeza+' '+motivo],['Se conserva la propuesta para decisión de ingeniería. El registro propuesto sigue pendiente de incorporación.']
    códigos = [q['código'] for q in f.qs[co]] or [f.internos[co]['código']]
    return códigos,[ESPECIALES[co]],['Se conserva el antecedente del caso y su reserva para revisión de ingeniería.']


def reconstruir_ámbito(f,co,key,cs):
    clave,ep = key
    universo = f.grupos[key]
    qs = f.consultas(co,cs)
    acts = códigos_ocurridos(f,co,cs)
    q_ids = {q['ID consulta'] for q in qs}
    if co in f.pendientes:
        # Los C25 de la reserva tienen una relación documentada incluso sin correspondencia de aplicación.
        qs = qs or f.qs[co]
    h = h_cubierta(f,co,clave,cs,qs)
    c,sin,c_texto = texto_c(f,universo,co)
    ao = grupos_ao(f,cs)
    historial = historial_vigente(f,cs)
    gestiones = [
        r for r in f.gestiones[co]
        if (str(r.get('P')),str(r.get('A')),str(r.get('C')),normalizar(r.get('E')))==(clave[0],clave[2],clave[3],clave[4])
        and (r.get('AH')!='Vigencia / listado habitual' or any(
            x['ID GC']==r.get('AF') and set(x['C25'])&cs for x in f.coberturas[co]))
    ]
    if co in f.pendientes:
        códigos,delta,acción = manual(f,co,cs)
        alertas = []
    else:
        códigos,delta,acción,alertas = acción_g1(
            f,qs,acts,h,c,ao,any(x['acción']=='CO-01 redundante' for x in acts.get('CO-01',[]))
        )
    códigos3,d3,a3,v3 = acción_g3(f,qs,acts,ao)
    códigos2,d2,a2 = g2_y_territorio(f,co,cs,c,acts,h)
    códigos = list(dict.fromkeys((*códigos,*códigos3,*códigos2)))
    if not códigos:
        códigos = list(dict.fromkeys(q['código'] for q in (qs or f.qs[co])))
        alertas.append('El ámbito está vinculado en AV pero carece de una acción propia acreditada para esta ficha.')
    if not códigos:
        raise ValueError(f'Casuística desconocida en {co}')
    ret = [r for r in f.co02[co] if r['acción'].startswith('Retirada') and set(r['C25'])&cs]
    if ret:
        ids = natural(sorted({r['GC'] for r in ret if r['GC']}))
        a3.append(f'Se archivó el borrador redundante {ids} al acreditarse la distinción entre cobertura habitual y afectación.')
    hs = normalizadas(z for x in historial for z in x['comunas de la cláusula'])
    nota_histórica = ''
    restantes = []
    if códigos3 and co not in f.pendientes:
        referencia = h.get('histórica',[]) if h['estado']=='histórica' else h['vigente']
        propias = {a.get('comuna') for registros in acts.values() for a in registros}
        restantes = sorted(set(referencia)-set(c)-propias-set(hs))
        if restantes:
            delta.append(f'En este ámbito tampoco figura {natural(f.nombres_co(restantes))} de la referencia habitual. '
                         'Esa diferencia queda fuera de la actuación acreditada en esta ficha.')
    if hs:
        ns = natural(f.nombres_co(hs))
        nota_histórica = f'Se conserva el antecedente histórico de ausencia de {ns} para su propio ámbito.'
    gestión = frase_gestiones(gestiones)
    if co=='CO-934' and 'GC-AF5D72D545' not in gestión:
        gestión += ' Se mantiene el antecedente histórico GC-AF5D72D545.'
    final = unir([*acción,*a3,*a2,nota_histórica,gestión])
    diff = unir([*delta,*d3,*d2])
    if not diff:
        diff = 'La evidencia del ámbito no permite establecer una diferencia de cobertura adicional.'
    return {
        'identidad':clave,'episodio':ep,'C25 vinculados':sorted(cs),'C25 de contexto':list(universo),
        'cálculo':{c0:{'Z':f.b[c0].get('Z'),'tipo cliente':f.b[c0].get('I')} for c0 in universo},
        'C':c,'sin comuna':sin,'H':h,'E':normalizadas(z for q in qs for z in q.get('E',[])),
        'C texto':c_texto,'diferencia':diff,'acción':final or estado_comentarios(ao),
        'casuísticas':códigos,'AO final':ao,'actuaciones':acts,'habitual emitida':f.habitual_emitida(qs),
        'DXQ propios':[q['DXQ'] for q in qs],'consultas propias':sorted(q_ids),
        'correspondencias específicas':[x for x in f.g3_extra[co] if x['C25'] in cs],
        'CO coexistentes':sorted({j for c0 in cs for j in f.b[c0]['AV'].split(' | ') if j!=co}),
        'gestiones activas':gestiones,'bajas CO-02':ret,'antecedentes históricos':historial,
        'diferencias fuera de la actuación':restantes,
        'observaciones':[{'CO':co,'C25':sorted(cs),'motivo':t} for t in (*alertas,*v3)],
    }


def reconstruir(f,co,dx,alimentador,tratamiento,estado):
    por_ámbito=defaultdict(set)
    for c in f.vínculos[co]:
        por_ámbito[alcance(f.b[c])].add(c)
    ámbitos=[reconstruir_ámbito(f,co,k,cs) for k,cs in sorted(por_ámbito.items(),key=lambda item:str(item[0]))]
    if str(dx).isdigit():
        nombres = sorted({f.b[c]['AI'] for c in f.vínculos[co] if f.b[c].get('AI')})
        dx = natural(nombres) or str(dx)
    literal = alimentador
    emitidos = sorted({q['identidad']['Alimentador'] for q in f.qs[co]})
    if '?' in alimentador and len(emitidos)==1:
        alimentador = emitidos[0]
    return {'ID CO':co,'Dx':dx,'alimentador':alimentador,'alimentador maestro literal':literal,
            'curso':tratamiento,'estado':estado,'ámbitos':ámbitos,
            'fuentes consultas':[f.fuente_detalle(q) for q in f.qs[co]],
            'registro interno G2':f.g2.get(co),'registro interno adjunto':f.internos.get(co),
            'decisiones acreditadas':{c:f.altas[c] for c in f.vínculos[co] if c in f.altas},
            'propuesta':f.propuestas.get(f'{co}-01'),'gestión archivada':f.retiros.get(co),
            'pregunta vigente':f.pendientes.get(co,{}).get('pregunta'),
            'pregunta resuelta':f.resuelta if co=='CO-255' else None,
            'dudas de fuente':f.motivos[co],
            'ficha relacionada':RELACIONADA.get(co)}


def título(código):
    if código.startswith(('G1-','G3-')):
        return f'{código}: {TÍTULO[código]}'
    grupo = 'G1' if código in ('CO-01','CO-02','CO-03','CO-04','CO-05') else 'G2' if código=='CO-09' else 'G3'
    return f'{grupo} — {código}: {TÍTULO[código]}' if código not in ('CO-10','CO-11') else f'{código}: {TÍTULO[código]}'


def hora(x):
    return str(timedelta(seconds=x%86400)) if isinstance(x,int) else 'sin hora de referencia'


def renderizar(r):
    bloques = defaultdict(list)
    for a in r['ámbitos']:
        identidad = tuple(a['identidad'])
        claves = (identidad,a['H']['texto'],a['C texto'],a['diferencia'],a['acción'])
        bloques[claves].append(a['episodio'])
    codes = list(dict.fromkeys(c for a in r['ámbitos'] for c in a['casuísticas']))
    if r['ID CO'] in ('CO-963','CO-964','CO-965'):
        codes.sort(key=lambda c:c=='CO-09')
    if r['ID CO']=='CO-337':
        entrada = 'G1 — CO-01: Listado recibido con revisión manual parcial'
    else:
        entrada = ' · '.join(título(k) for k in codes)
    caso = f'{r["alimentador"]} — {r["Dx"]} ({r["ID CO"]})'
    if r['ficha relacionada']:
        caso += f'; ficha relacionada {r["ficha relacionada"]}'
    correspondencias = sorted({a['identidad'][-1].upper() for a in r['ámbitos'] if a['correspondencias específicas']})
    if correspondencias:
        caso += f'. Correspondencia acreditada con {natural(correspondencias)} en el cálculo'
    líneas = [entrada,'Caso: '+caso+'.']
    labels = ['Comunas habituales','Comunas en cálculo','Diferencia',
              'Acción automática' if r['pregunta vigente'] else 'Acción']
    nombres=[]
    for n,(k,eps) in enumerate(bloques.items(),1):
        id_,*datos = k
        texto = (f'Ámbito {n} ({id_[4].upper()}, S/E {id_[1]}, barra {id_[2]}, paño {id_[3]}; '
                 f'{natural(sorted({hora(ep[2])+"–"+hora(ep[3]) for ep in eps}))})')
        nombres.append(texto)
    if len(bloques)==1:
        líneas.extend(f'{label}: {v}' for label,v in zip(labels,next(iter(bloques))[1:],strict=True))
    else:
        líneas[1]+=' '+ '; '.join(nombres)+'.'
        campos = list(zip(*(k[1:] for k in bloques),strict=True))
        for label,vs in zip(labels,campos,strict=True):
            if len(set(vs))==1:
                líneas.append(f'{label}: {vs[0]}')
            else:
                prefijos = [f'Ámbito {n}' for n in range(1,len(vs)+1)]
                líneas.append(f'{label}: '+' | '.join(f'{p}: {v}' for p,v in zip(prefijos,vs,strict=True)))
    if r['pregunta vigente']:
        líneas.append('Acción manual pendiente: '+r['pregunta vigente'])
    return '\n'.join(líneas)
