"""Composición de AO por cláusula y proyección de relaciones CO acreditadas."""
from collections import defaultdict

from hito1.comunas_v5 import norm_comuna
from hito1.diagnostico import normalizar

from .comentarios_co import ADICIONALES, AUSENCIA, alcances, lista
from .comunas import AUTO, MANUAL, PEND, contexto
from .revision_co_v4 import texto_faltante, texto_topológico, texto_transferencias

G3_VIGENTE = {'Ratificación', 'Incorporación', 'Sustitución'}
ESQUEMA = 'H2.1-25F-CO-AV-V5'


def nombres(cs, catalogo):
    return lista(catalogo.get(c, c.upper()) for c in cs)


def comunas(cs, catalogo):
    artículo = 'la comuna de' if len(cs) == 1 else 'las comunas de'
    return f'{artículo} {nombres(cs, catalogo)}'


def respaldo_g1(q, respaldos, catalogo):
    """Redacta hechos acreditados sin inferir exclusividad de un E parcial."""
    h, e, c = (set(q[k]) for k in ('H', 'E', 'C'))
    intro = 'La Empresa Distribuidora informa que'
    if q['código'] == 'CO-03':
        excepcional = e & c - h
        if excepcional:
            verbo = 'forma parte' if len(excepcional) == 1 else 'forman parte'
            afectación = 'esta resultó afectada' if len(excepcional) == 1 else 'estas resultaron afectadas'
            return [f'{intro}, si bien {comunas(excepcional, catalogo)} no {verbo} de la cobertura habitual '
                    f'del alimentador, {afectación} durante el evento.']
    if (q['código'] == 'CO-04' and e and h != e) or (q['código'] == 'CO-02' and e):
        habitual = f'{intro} el alimentador abastece habitualmente {comunas(h, catalogo)}'
        # Las declaraciones que aún requieren un C completo se conservan en gestión.
        if not q['certeza C']:
            return []
        verbo = 'resultó afectada' if len(e) == 1 else 'resultaron afectadas'
        if q['código'] == 'CO-02':
            hecho = 'afectada' if len(e) == 1 else 'afectadas'
            return [f'{habitual}, identificando a {comunas(e, catalogo)} como {hecho} durante el evento.']
        return [f'{habitual}. Durante el evento {verbo} {comunas(e, catalogo)}.']
    inicial = [texto_faltante(q, a['comuna'], catalogo) for a in respaldos if a['tipo'] == 'Faltante']
    excepcional = {a['comuna'] for a in respaldos if a['tipo'] == 'Sobrante'}
    if excepcional:
        verbo = 'resultó afectada' if len(excepcional) == 1 else 'resultaron afectadas'
        inicial.append(f'{intro} {comunas(excepcional, catalogo)} {verbo} durante el evento, '
                       'fuera de la cobertura habitual del alimentador.')
    # La afirmación positiva se conserva incluso cuando hay diferencias en gestión.
    if e & c and not inicial:
        evento = e & c
        verbo = 'resultó afectada' if len(evento) == 1 else 'resultaron afectadas'
        inicial.append(f'{intro} {comunas(evento, catalogo)} {verbo} durante el evento.')
    return inicial


def restringir_identidad(trabajo):
    """Una respuesta válida puede acreditar H del formulario sin acreditar ningún C25."""
    for d in trabajo.diagnostico.values():
        if d['grupo'] == 'G1' and d['curso'] == AUTO and not d['C25 acreditados']:
            d.update(código='G1-C', curso=MANUAL,
                     motivo='La respuesta aporta cobertura para la ficha emitida. La identidad de los registros '
                            'de cálculo sigue sin acreditarse y la observación no se resuelve en esos C25.')


def relaciones_co(trabajo):
    destinos = defaultdict(set)
    reservas = defaultdict(list)
    for d in trabajo.diagnostico.values():
        for c in d['C25 acreditados']:
            destinos[c].add(d['ID común'])
        for c, motivo in d['reservas'].items():
            if c in trabajo.filas:
                reservas[c].append({'DXQ':d['DXQ'], 'DXI':d['DXI'], 'ID común':d['ID común'],
                                    'ID consulta':d['ID consulta'], 'curso':d['curso'], 'motivo':motivo,
                                    'fuentes':d['fuentes'], 'identidad':d['identidad']})
    return destinos, reservas


def validar_av(c, valor, relaciones):
    if valor is not None and (not isinstance(valor, str) or not valor or
                              valor != ' | '.join(sorted(set(valor.split(' | ')))) or
                              any(x not in relaciones.get(c, set()) for x in valor.split(' | '))):
        raise ValueError(f'AV fuera de las relaciones CO acreditadas para {c}: {valor!r}')


def revisión_cláusulas(trabajo, c, acciones, respaldos, reservas, cálculo, recíprocas):
    catalogo = trabajo.catalogo
    original = trabajo.filas[c]['CO']
    comprobadas = defaultdict(set)
    técnicos = defaultdict(set)
    for a in acciones:
        código = a['código']
        if a['grupo'] == 'G3' and a['acción'] in G3_VIGENTE:
            tipo = 'topológica' if código in ('CO-06A', 'CO-06B') else código
            técnicos[tipo].add(a['comuna'])
        if a['acción'] == 'Retiro G2':
            comprobadas[a['cláusula']].add(a.get('literal acreditado') or a['comuna'])
    listado = [a for a in acciones if a['grupo']=='G1' and a['curso']==AUTO
               and a['acción'] in ('Retiro G1','Incorporación G1','G1 ya ausente')]
    extras, salida, detalle = [], [], []
    for _, literal, tipo, cs in alcances(original, catalogo):
        vigentes = cs.copy()
        motivo = 'Cláusula de origen preservada. No se formula una confirmación nueva.'
        if tipo == 'G1':
            if any(a['acción'] == 'Retiro G1' and a['cláusula'] == literal for a in listado):
                vigentes = None
                motivo = 'Cobertura habitual acreditada para esta identidad mediante la respuesta G1.'
            else:
                motivo = 'Se conserva la observación G1 mientras no se acredite el listado con este alcance.'
        elif tipo == 'G2':
            aptas = comprobadas[literal].copy()
            if cs and not reservas:
                cobertura = set().union(*(set(trabajo.diagnostico[a['DXQ']]['H']) for a in listado))
                ausencias = técnicos['topológica'] | técnicos['CO-07']
                # BO se verifica por cada C25, incluso cuando la misma cláusula
                # figura en filas de otras comunas dentro de la misma ficha.
                aptas |= cs & (cálculo | cobertura | ausencias | recíprocas.get(literal,set()))
            autónomas = aptas - comprobadas[literal]
            if autónomas:
                extras.append({'grupo':'G2','código':'CO-09','curso':AUTO,'acción':'Retiro G2 de BO identificado',
                               'comunas':sorted(autónomas), 'cláusula':literal,
                               'Origen':'02 identificado/SEC BO cotejado por C25. Alcance verificado mediante '
                                        'la clave de cálculo, la cobertura o ausencia acreditada o la observación recíproca histórica.'})
            if aptas:
                vigentes -= aptas
                motivo = 'Se retira la observación histórica del alcance corroborado. El cálculo se conserva.'
            else:
                motivo = 'Alcance histórico incompleto. Se preserva la observación y su gestión queda pendiente.'
        elif tipo and cs:
            sustituidas = {a['comuna'] for a in acciones if a['acción']=='Sustitución' and a['cláusula']==literal}
            refrendadas = cs & técnicos[tipo]
            vigentes -= sustituidas | refrendadas
            if sustituidas:
                motivo = 'Causal anterior sustituida sólo en el alcance de la respuesta acreditada.'
            elif refrendadas:
                motivo = ('La respuesta acredita la rectificación de la cobertura interna.' if tipo=='CO-08'
                          else 'Respaldo técnico ratificado o precisado para las comunas acreditadas.')
        final = None
        if vigentes == cs:
            final = literal
        elif vigentes:
            if tipo == 'G2':
                m = ADICIONALES.fullmatch(literal)
                final = f'{m[1]}{nombres(vigentes, catalogo)}.'
            else:
                m = AUSENCIA.fullmatch(literal)
                sujeto = 'la comuna' if len(vigentes)==1 else 'las comunas'
                final = f'Respecto a la falta de {sujeto} {nombres(vigentes, catalogo)} la Empresa Distribuidora indica que {m[2]}.'
        if final:
            salida.append(final)
        detalle.append({'origen':'02 identificado/SEC BO y H1 AO','literal':literal,'clase':tipo,'comunas':sorted(cs),
                        'acción':'Preservar' if final==literal else 'Retiro parcial' if final else 'Retiro o sustitución',
                        'resultado':final,'motivo':motivo})
        if tipo in ('G1','G2') and final and (tipo=='G2' or not reservas and not listado):
            extras.append({'grupo':tipo,'código':'G1-C' if tipo=='G1' else 'CO-09','curso':PEND,'acción':'Reserva histórica',
                           'cláusula':final,'comunas':sorted(vigentes),
                           'motivo':motivo})
    if técnicos['topológica']:
        salida.append(texto_topológico(sorted(técnicos['topológica']), catalogo))
    if técnicos['CO-07']:
        salida.append(texto_transferencias(sorted(técnicos['CO-07']), catalogo))
    por_id = {a['DXQ'] for a in listado}
    por_id.update(a['DXQ'] for a in respaldos if a['DXQ'] in {x.get('DXQ') for x in acciones if x['curso']==AUTO})
    for dxq in sorted(por_id):
        q = trabajo.diagnostico[dxq]
        textos = respaldo_g1(q, [a for a in respaldos if a['DXQ']==dxq], catalogo)
        for t in textos:
            detalle.append({'origen':q['fuentes'],'literal':t,'clase':q['código'],'comunas':q['E'],
                            'acción':'Respaldo de la distribuidora','resultado':t,'motivo':'Declaración H/E contrastada con C.'})
        salida.extend(textos)
    if not detalle and not salida and not isinstance(original, str):
        return original, detalle, extras
    final = ' '.join(dict.fromkeys(salida)) or 'NO APLICA'
    if final == 'NO APLICA' and not acciones and not extras and original != 'NO APLICA':
        final = original
    return final, detalle, extras


def planificar(trabajo, reconstruido, h1, v3, v4, previo):
    restringir_identidad(trabajo)
    relaciones, reservas = relaciones_co(trabajo)
    respaldos = defaultdict(list)
    for a in trabajo.inventario:
        if a['decisión'] == 'Respaldo acreditado en G1':
            for c in a['C25']:
                respaldos[c].append(a)
    plan = {}
    censo = {}
    históricos = defaultdict(list)
    g2 = {r['Referencia']:r for r in trabajo.g2}
    cálculo = {}
    for k, cs in trabajo.por_ficha.items():
        cálculo[k] = {norm_comuna(trabajo.filas[c]['Z']) for c in cs}
    # Una observación multicommuna repetida literalmente en un par de
    # alimentadores exige la constancia G2 de cada integrante del par.
    recíprocas = defaultdict(set)
    for r in trabajo.g2:
        for ob in r['Evidencia de cláusula']:
            c = ob['C25']
            if c not in r['C25 acreditados']:
                continue
            k = contexto(trabajo.filas[c])
            física = norm_comuna(trabajo.filas[c]['Z'])
            if física != norm_comuna(r['Comuna']):
                continue
            for _, literal, tipo, cs in alcances(ob['BO literal'],trabajo.catalogo):
                if tipo=='G2' and len(cs)>1 and física in cs:
                    recíprocas[k[:4],literal].add(física)
    for c in sorted(h1):
        acciones = list(reconstruido.get(c, {}).get('acciones', []))
        original, anterior = h1[c]['AO'], v4[c]['AO']
        clave = contexto(trabajo.filas[c])
        corroboradas = {literal:cs for _,literal,tipo,_ in alcances(original,trabajo.catalogo)
                        if tipo=='G2' and len(cs := recíprocas.get((clave[:4],literal),set()))>1}
        final, clausulado, nuevas = revisión_cláusulas(
            trabajo,c,acciones,respaldos[c],reservas[c],cálculo[clave],corroboradas)
        acciones.extend(nuevas)
        for r in reservas[c]:
            acciones.append({**r,'código':trabajo.diagnostico[r['DXQ']]['código'],
                             'grupo':trabajo.diagnostico[r['DXQ']]['grupo'],'acción':'Reserva',
                             'curso':PEND if r['curso']==AUTO else r['curso']})
        legitimas = relaciones[c]
        av = ' | '.join(sorted(legitimas)) or None
        validar_av(c,av,relaciones)
        referencias = sorted({a['Referencia'] for a in acciones if a.get('Referencia')})
        for gc in referencias:
            históricos[gc].append(c)
        if nuevas:
            históricos[c].append(c)
        motivos_av = ('Relación acreditada en el universo de la ficha' if av else
                      'Antecedente histórico acreditado sin ficha CO' if referencias else
                      'Trámite histórico o alcance sin ficha CO acreditada' if acciones or v4[c]['AV'] else
                      'Sin ficha CO pertinente')
        cursos = sorted({(f"{a['grupo']} – {a['código']}" if a['código'].startswith('CO-') else a['código'],a['curso'])
                         for a in acciones if a['código'] and a['curso']})
        cambio_v5 = final != anterior
        # La marca acumulada exige un cambio acreditado del texto. Un retiro
        # de una explicación intermedia CO-08 también puede devolver el AO a H1.
        co08 = any(a['código']=='CO-08' and a['acción'] in G3_VIGENTE for a in acciones)
        previa = previo.get(c, {})
        co08_intermedio = co08 and v3[c]['AO']!=final and previa.get('BB:BE',[None]*4)[2]=='APLICADO'
        aplicado = cambio_v5 or final != original or co08_intermedio
        meta = [*(' | '.join(a) for a in zip(*cursos)), 'APLICADO' if aplicado else 'NO APLICADO', original] if cursos else [None]*4
        if cambio_v5 and not cursos:
            raise ValueError(f'Cambio sin actuación acreditada en {c}')
        nuevo = {'AO':final,'AV':av,**dict(zip(('BB','BC','BD','BE'),meta))}
        if acciones or any(v4[c].get(k)!=v for k,v in nuevo.items()):
            plan[c] = {'antes':v4[c],'después':nuevo,'AV nuevo':av,'acciones':acciones,'cláusulas':clausulado,
                       'motivo AV':motivos_av,'referencias históricas':[g2[gc] for gc in referencias],
                       'reservas':reservas[c],'BB:BE':meta,'histórico H1':original}
        censo[c] = {'H1':h1[c], 'V3':v3[c], 'V4':v4[c],'V5':nuevo,
                    'comuna física':trabajo.filas[c]['Z'],'clave':contexto(trabajo.filas[c]),
                    'cláusulas':clausulado,'actuaciones':[(a['código'],a['acción'],a.get('DXQ'),a.get('Referencia')) for a in acciones],
                    'AV':motivos_av,'reservas':reservas[c],
                    'reserva editorial':any(a['acción']=='Reserva histórica' for a in acciones)}
    return plan, censo, relaciones, históricos
