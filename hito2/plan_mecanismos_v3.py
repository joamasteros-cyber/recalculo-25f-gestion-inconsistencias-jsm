"""Composición tipificada a partir de la atribución y el corte sellado de V2."""

from collections import Counter, defaultdict
from datetime import datetime

from hito1.motor_v6 import Libro
from .base_mecanismos import historial_celda
from .mecanismos import segundo

NEUTRO = 'NO APLICA'
TIPOS = {'M01': 'Generación local', 'M02': 'Traspaso de Carga', 'M07': 'Generación local'}
AN_AUTORIZADOS = {
    f'C25-{n:04}': 'Se realiza recuperacion por traspaso de carga.'
    for n in (6342, 6354, 6355, 6345, 6360, 6361, 6362, 6363, 6349, 6373, 6374, 6375, 6376, 6377)
}
AN_AUTORIZADOS.update({'C25-7614': 'Generador Coelemu', 'C25-7626': 'Generador Coelemu'})
CAMPOS = ('U', 'V', 'W', 'X', 'AM', 'AN', 'BF', 'BG', 'BH', 'BI', 'BJ')


def leer_base(path):
    with Libro(path) as libro:
        return {r['BA']: {k: r.get(k) for k in CAMPOS} for n, r in
                libro.stream('BD Consolidado', cols={'BA', *CAMPOS}) if n > 4}


def perfil(campo, original, v2, final):
    return {k: historial_celda(campo, v) for k, v in zip(('H2.1', 'V2', 'V3'), (original, v2, final))}


def tipo_histórico(literal):
    if literal.casefold().startswith('generación local'):
        return TIPOS['M01']
    if literal.casefold().startswith('traspaso de carga'):
        return TIPOS['M02']
    return None


def instante_histórico(cláusula, original):
    for literal in cláusula['referencias temporales']:
        fmt = '%d-%m-%Y %H:%M:%S' if len(literal) == 19 else '%d-%m-%Y %H:%M'
        return datetime.strptime(literal, fmt)
    return min((segundo(original[c]['W']) for c in cláusula['alcance buscado']), default=None)


def identificación_ámbito(ámbitos):
    return '; '.join(dict.fromkeys(' – '.join(str(x) for x in a if x) for a in ámbitos))


def composición(co, consultas, original, mapa):
    trazas = []
    vistas = []
    for h in co['inventario']:
        buscados = set(h['alcance buscado'])
        resueltos = set(h['resueltos'])
        if not resueltos <= buscados or any(not h['certificados'].get(c) for c in resueltos):
            raise ValueError(f"Resolución sin certificado {co['CLAVE']}/{h['id']}")
        remanente = buscados - resueltos
        conservar = not h['observación pendiente'] or not buscados or bool(remanente) or bool(h['reserva'])
        traza = {**h, 'alcance remanente V3': sorted(remanente),
                 'disposición V3': ('Reservada' if h['reserva'] else 'Conservada') if conservar else 'Resuelta'}
        trazas.append(traza)
        if conservar:
            literal = h['literal']
            ámbitos = h['referentes candidatos'] if remanente else h['portadores por ámbito']
            etiquetas = [(ámbitos[c]['tipo'], ámbitos[c]['consumo'], ámbitos[c]['comuna'])
                         for c in sorted(remanente or set(ámbitos)) if c in ámbitos]
            vistas.append({'texto': literal, 'tipo': tipo_histórico(literal),
                           'hora': instante_histórico(h, original), 'ámbitos': etiquetas,
                           'delimitar': bool(resueltos) or h['observación pendiente'] and not h['referencias temporales'],
                           'traza': traza})
    # Una misma acreditación puede provenir de varias consultas. La agrupación exige
    # el mismo destino y el bloque completo, no sólo el mismo texto o minuto.
    nuevos = {}
    for q in consultas:
        regla = q['dictamen']['regla']
        c = q['C25']
        if (regla not in TIPOS or q['preparación'] != 'Preparada' or q['ID consulta'] not in co['causas']
                or not q['dictamen']['mecanismo'] or not c):
            continue
        llave = (c, q['bloque'], regla)
        if llave in nuevos:
            nuevos[llave]['consultas'].append(q['ID consulta'])
            continue
        instante = segundo(original[c]['W'])
        hora = instante.strftime('%d-%m-%Y %H:%M:%S' if instante.second else '%d-%m-%Y %H:%M')
        tipo = TIPOS[regla]
        ámbito = mapa[c]['ámbito']
        traza = {'disposición V3': 'Incorporación acreditada en V2', 'C25': c,
                 'bloque': q['bloque'], 'regla': regla, 'mecanismo': q['dictamen']['mecanismo'],
                 'respaldo': q['dictamen']['respaldo'], 'consultas': [q['ID consulta']],
                 'ámbito': {**ámbito, 'tipo': q['tipo'], 'consumo': q['consumo']},
                 'normalización original': str(original[c]['W']), 'fuentes': q['fuentes']}
        nuevos[llave] = traza
        trazas.append(traza)
        vistas.append({'texto': f'{tipo}: asociado al bloque {hora}.', 'tipo': tipo, 'hora': instante,
                       'ámbitos': [(q['tipo'], q['consumo'], ámbito.get('comuna'))],
                       'delimitar': False, 'traza': traza})
    if not vistas:
        return NEUTRO, trazas
    tipos = {v['tipo'] for v in vistas}
    if len(tipos) == 1 and None not in tipos and (len(vistas) == 1 or tipos == {TIPOS['M02']}):
        if not any(v['traza'].get('reserva') for v in vistas):
            if not nuevos and len(vistas) == 1 and vistas[0]['texto'].endswith('.'):
                return vistas[0]['texto'], trazas
            return f"{next(iter(tipos))}.", trazas
    if len(vistas) == 1 and not vistas[0]['delimitar']:
        return vistas[0]['texto'], trazas
    vistas.sort(key=lambda v: (v['hora'] is None, v['hora'] or datetime.max, v['texto']))
    horas = Counter(v['hora'] for v in vistas if v['hora'] is not None)
    textos = Counter(v['texto'] for v in vistas)
    for v in vistas:
        alcance = identificación_ámbito(v['ámbitos'])
        delimitar = (v['delimitar'] or horas[v['hora']] > 1 or textos[v['texto']] > 1)
        v['traza']['texto V3'] = v['texto']
        if delimitar and alcance:
            v['traza']['texto V3'] += f' ({alcance}).'
    exhibidas = []
    for v in vistas:
        t = v['traza']['texto V3']
        if v['traza'].get('C25') and any(t == e[0] and e[1] for e in exhibidas):
            continue
        exhibidas.append((t, bool(v['traza'].get('C25'))))
    textos_nuevos = Counter(v['traza']['texto V3'] for v in vistas if v['traza'].get('C25'))
    salida = []
    for t, nuevo in exhibidas:
        if nuevo and textos_nuevos[t] > 1:
            t = t.rstrip('.') + f' para {textos_nuevos[t]} consumos.'
        salida.append(t)
    prefijo = 'Comentario CEN: ' if any(v['traza'].get('observación pendiente') for v in vistas) else ''
    return prefijo + ' '.join(f"{i}- {t}" for i, t in enumerate(salida, 1)), trazas


def planificar(original, v2, evidencia):
    comp = evidencia['composiciones-v2']
    mapa = evidencia['destinos-am-v2']
    decisiones = evidencia['decisiones-y-fuentes']
    registro_v2 = {(x['C25'], x['campo']): x for x in evidencia['delta-h21-v2']}
    assert len(original) == len(v2) == 7656 and list(original) == list(v2)
    assert len(comp) == 150 and len(mapa) == 2256 and len(decisiones) == 1225
    assert len({q['ID consulta'] for q in decisiones}) == 1135
    físico = {(c, k) for c in original for k in ('W', 'AM', 'AN') if original[c][k] != v2[c][k]}
    assert físico == registro_v2.keys()
    assert Counter(k for _, k in físico) == {'W': 835, 'AM': 844, 'AN': 16}
    for (c, k), t in registro_v2.items():
        assert t['anterior'] == historial_celda(k, original[c][k]), (c, k)
        assert t['posterior'] == historial_celda(k, v2[c][k]), (c, k)
    assert {c: v2[c]['AN'] for c, k in físico if k == 'AN'} == AN_AUTORIZADOS
    assert {x['AN'] for x in original.values()} == {NEUTRO}
    assert len(Counter(x['AM'] for x in original.values())) == 55
    assert all(original[c]['U'] == v2[c]['U'] and original[c]['V'] == v2[c]['V'] for c in original)

    por_clave = defaultdict(list)
    for q in decisiones:
        por_clave[q['CLAVE']].append(q)
    focal = {c for c, k in físico if k == 'AM' and v2[c]['AM'] != NEUTRO}
    claves = {mapa[c]['CLAVE'] for c in focal}
    assert len(focal) == 198 and len(claves) == 24
    salidas = {}
    destinos = {}
    dependencias = defaultdict(set)
    for clave, co in comp.items():
        texto, trazas = composición(co, por_clave[clave], original, mapa)
        salidas[clave] = {'texto': texto, 'inventario y actuaciones': trazas}
        for q in por_clave[clave]:
            if q['C25']:
                dependencias[clave].add(q['C25'])
        for c in co['destinos']:
            m = mapa[c]
            assert m['CLAVE'] == clave and m['original H2.1'] == original[c]['AM'] and m['AM V2'] == v2[c]['AM']
            destinos[c] = {**m, 'propuesta lógica V3': texto,
                           'AM V3 plan': texto if c in focal else v2[c]['AM'],
                           'alcance congelado': c in focal,
                           'disposición V3': ('Presentación de efecto acreditado V2' if c in focal else
                                               'NO APLICA protegido' if (c, 'AM') in físico else m['destino V2'])}
    assert destinos.keys() == mapa.keys()
    plan = {}
    for c, corte in v2.items():
        origen = original[c]
        amb = destinos.get(c, {}).get('AM V3 plan', corte['AM'])
        an = NEUTRO if c in AN_AUTORIZADOS else corte['AN']
        aplicada_w = (c, 'W') in físico
        aplicada_am = amb != origen['AM']
        if corte['BG'] or amb != corte['AM'] or an != corte['AN']:
            bf = corte['BF']
            if not aplicada_am and bf:
                bf = ' | '.join(t for t in bf.split(' | ') if not t.startswith('T03')) or None
            plan[c] = {'AM': amb, 'AN': an, 'BF': bf, 'BG': corte['BG'],
                       'BH': ('APLICADO' if aplicada_w or aplicada_am else 'NO APLICADO') if corte['BH'] else None,
                       'BI': origen['W'] if aplicada_w else None, 'BJ': origen['AM'] if aplicada_am else None}
    return plan, salidas, destinos, dependencias
