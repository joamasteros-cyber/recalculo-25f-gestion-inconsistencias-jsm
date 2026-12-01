"""Contrastar declaraciones narrativas y componer observaciones de paños."""
from collections import defaultdict
import re
from unicodedata import normalize

from .diagnostico import normalizar
from .mecanismos_v5 import al_segundo, HORA
from .negocio_v8 import localizador, valor
from .motor_v6 import BD, LIGERA
from .reportes import BASE

FECHA = r'(?<!\d)(?:\d{4}-\d\d-\d\d|\d{1,2}[-/]\d{1,2}[-/]\d{4})(?!\d)'
PANO = r'\b(?:paño\s+(?:c\d+\s*)?|c\d+[, ]+)id\s*[:#]?\s*(\d+)\b|\bpaño\s+(?:c\d+\s+)?(\d{4,})\b'
HORA_RESTITUCION = r'\b(?:normaliz\w*|restablec\w*|recuper\w*)\b'
AFECTACION = (r'\b(?:[1-9][\d.,]*\s+(?:clientes?|consumos?|mw|mwh)\b[^;.!?]{0,72}\bafect\w*|'
              r'(?:subaliment\w*|clientes?|consumos?)\b[^;.!?]{0,72}\b(?:afectad\w*|'
              r'interrumpid\w*|desenergizad\w*|sin suministro)\b|'
              r'afect\w*\s+(?:(?:a|de)\s+)?(?:[1-9][\d.,]*\s+)?(?:clientes?|consumos?)\b)')
PARTE = r'C\d+ ID(?P<pano>\d+)'
OBSERVACION = re.compile(
    r'(?P<prefijo>Comentario CEN: Empresa Distribuidora no se pronuncia respecto a las pérdidas de consumo asociadas a los )'
    rf'(?P<partes>{PARTE}(?: y C\d+ ID\d+)*)\.'
)


def _sin_tildes(literal):
    return ''.join(c for c in normalize('NFD', literal.casefold()) if not '\u0300' <= c <= '\u036f')


CLAUSULA = re.compile(
    r';\s*|[,–—]\s*(?=(?:pero|aunque|sin embargo|mientras|en cambio|distint[ao] de)\b)'
    r'|\s+(?=(?:pero|aunque|sin embargo|mientras que|en cambio)\b)'
    r'|\s+(?:y|e)\s+(?=(?:s[ií]|adem[aá]s|tambi[eé]n)\b)', re.I
)
OTRO_EVENTO = re.compile(r'\b(?:otro|distinto) (?:episodio|evento|cliente|consumo)\b')
ESTE_EVENTO = re.compile(r'\b(?:este|actual|consultado) (?:episodio|evento)\b|\b(?:episodio|evento) (?:actual|consultado)\b')


def _declaraciones(r, integral):
    for etiqueta, precarga, literal, *_ in r['Datos alineados']:
        if not isinstance(literal, str) or literal == precarga:
            continue
        if not re.search(r'comentario|justificacion|observacion', normalizar(etiqueta)):
            continue
        for frase in re.split(r'(?<=[.!?])\s+|\n', literal):
            if normalizar(frase) not in ('', 'no aplica', 'sin observaciones'):
                if not integral:
                    yield etiqueta, literal, frase, False, set(), set()
                    continue
                ajeno = False
                paños = set()
                fechas = set()
                for tramo in CLAUSULA.split(frase):
                    paños = {a or b for a,b in re.findall(PANO,tramo,re.I)} or paños
                    fechas = set(re.findall(FECHA,tramo)) or fechas
                    norma = _sin_tildes(tramo)
                    if ESTE_EVENTO.search(norma):
                        ajeno = False
                    elif OTRO_EVENTO.search(norma):
                        ajeno = True
                    yield etiqueta, literal, tramo.strip(), ajeno, paños, fechas


def contradicciones(filas, pano, ausencia, instante_evento, integral=False):
    """Interpretar afirmaciones materiales del mismo paño, rama e instante."""
    conflictos = []
    for r in filas:
        es_re = r['Tipo cliente'] == 'RE'
        estructurada = al_segundo(valor(r, 8))
        disponible = al_segundo(valor(r, 24 if es_re else 26))
        evento = al_segundo(valor(r, 6)) or instante_evento
        dias = {d.date() for d in (evento,estructurada) if d}
        for campo, literal, frase, fuera, paños, fechas_contexto in _declaraciones(r,integral):
            texto = _sin_tildes(frase)
            ids = {a or b for a,b in re.findall(PANO, frase, re.I)} or paños
            tipo = set()
            if re.search(r'\b(?:re|clientes? regulados?)\b', texto):
                tipo.add('RE')
            if re.search(r'\b(?:ld|clientes? libres?)\b', texto):
                tipo.add('LD')
            fechas = {d.date() for f in (re.findall(FECHA, frase) or fechas_contexto) if (d := al_segundo(f + ' 00:00:00'))}
            if (ids and str(pano) not in ids or tipo and r['Tipo cliente'] not in tipo
                or dias and fechas and not (dias&fechas)
                or fuera or not integral and OTRO_EVENTO.search(texto)):
                continue
            dato = {'fuente':localizador(r), 'campo':campo, 'literal':literal, 'afirmación':frase,
                    'paño':str(pano), 'rama':r['Tipo cliente']}
            ambiguo = len(ids)>1 or len(tipo)>1 or len(fechas)>1 or bool(re.search(
                r'\b(?:posible|sin identificar)\b|\b(?:otros|varios) paños\b', frase, re.I))
            if ausencia and re.search(AFECTACION, texto) and not re.search(
                r'\b(?:sin (?:clientes|consumos)|no (?:se )?(?:hubo|exist\w*|registr\w*|afect\w*|abastec\w*)|'
                r'no (?:fueron|resultaron) afectados)\b', texto):
                motivo = ('Conciliar el alcance ambiguo de una declaración de afectación frente al selector de ausencia.'
                          if ambiguo else 'Conciliar afectación o subalimentación declarada frente al selector de ausencia del paño.')
                conflictos.append({**dato,'motivo':motivo,'selector':valor(r,23 if es_re else 25)})
            if ausencia or not estructurada:
                continue
            afirmacion = re.search(HORA_RESTITUCION, texto)
            if not afirmacion:
                continue
            # Los valores citados como dato anterior no son una segunda hora final.
            cola = re.split(r'\b(?:en vez de|y no a las|se rectifica la hora)\b', texto[afirmacion.end():], maxsplit=1)[0]
            horas = set(re.findall(HORA, cola))
            if not horas:
                continue
            dia=next(iter(fechas)) if len(fechas)==1 else estructurada.date()
            declaradas = [al_segundo(f'{dia} {h if h[1]!=":" else "0"+h}') for h in sorted(horas)]
            if declaradas == [estructurada] and not ambiguo:
                continue
            if ambiguo or len(declaradas)!=1 or not declaradas[0]:
                motivo = 'Conciliar el alcance material de la hora narrativa antes de ratificar la normalización.'
            else:
                motivo = 'Conciliar normalización narrativa distinta de la hora estructurada antes de ratificar.'
                if disponible and declaradas[0]<disponible:
                    motivo += ' La normalización declarada se anticipa a la disponibilidad de barra.'
            if integral:
                dato['referencias narrativas']=[{'afirmación':f,'horas':re.findall(HORA,f),
                    'otro alcance mencionado':ajeno} for _,original,f,ajeno,_,_ in _declaraciones(r,True)
                    if original==literal and re.search(HORA,f)]
            conflictos.append({**dato,'motivo':motivo,'normalización estructurada':hora_texto(estructurada),
                'horas narrativas':[hora_texto(d) for d in declaradas], 'disponibilidad':hora_texto(disponible)})
    return conflictos


def hora_texto(dato):
    return dato.isoformat(sep=' ') if dato else None


def componer_panos(antes, panos):
    """Conservar el prefijo y las partes protegidas en el orden del original."""
    m = OBSERVACION.fullmatch(antes or '')
    if not m:
        return None
    partes = [(x['pano'],x[0]) for x in re.finditer(PARTE,m['partes'])]
    ids = {p for p,_ in partes}
    retirar = set(panos)
    if len(ids)!=len(partes) or not retirar or not retirar<ids:
        return None
    protegidos = [texto for p,texto in partes if p not in retirar]
    return {'antes':antes,'después':m['prefijo']+' y '.join(protegidos)+'.',
            'componentes retirables':[texto for p,texto in partes if p in retirar],
            'componentes protegidos':protegidos}


def destinos_parciales(t, candidatos, proyeccion):
    """Resolver por puente acreditado y acreditar un único plan por C25 y campo."""
    enlaces = defaultdict(list)
    for v in t.canon.get('vínculos', ()):
        if (v['estado vínculo']=='Acreditado' and v['rol']=='Registro de origen' and
            v['materializado'] in (True,'True') and v['referencia_C25']):
            enlaces[v['id_consulta']].append(v)
    grupos = defaultdict(dict)
    reservas = {}
    for q,pano,fuentes in candidatos:
        dxq = q['DXQ']
        vs = [v for v in enlaces[dxq] if v['id_inconsistencia'] in q['padres'] and
              pano in v['Paños explícitos BR'].split(' | ')]
        cs = {v['referencia_C25'] for v in vs}
        if len(cs)!=1:
            reservas[dxq] = 'Destino AP de la observación compartida sin C25 único acreditado.'
            continue
        c = next(iter(cs))
        ref = proyeccion.get(c)
        antes = t.bd.get(c,{}).get('AP')
        if not ref or not antes or any(v['BR']!=antes or v['ID común'] not in ref['AL'] for v in vs) or ref['AP']!=antes or ref['BR']!=antes:
            reservas[dxq] = 'Conciliar literal o alcance de AP con el puente, la ligera y la base identificada.'
            continue
        grupos[c][dxq] = {'DXQ':dxq, 'DXI':sorted({v['id_inconsistencia'] for v in vs}),
            'ID consulta':q['ID consulta'], 'IDs comunes':sorted({v['ID común'] for v in vs}), 'paño':pano,
            'fuentes de respuesta':sorted(set(fuentes))}
    planes = {}
    for c, por_dxq in sorted(grupos.items()):
        componentes = sorted(por_dxq.values(), key=lambda x: (int(x['paño']),x['DXQ']))
        partes = componer_panos(t.bd[c]['AP'], (x['paño'] for x in componentes))
        if partes is None:
            for dxq in por_dxq:
                reservas[dxq] = 'Conciliar los componentes AP de la observación compartida antes de preparar el texto parcial.'
            continue
        r = proyeccion[c]
        planes[c] = {'C25':c,'campo':'AP','estado':'Preparada en diagnóstico, sin aplicación',
            'fuente del destino':f"{LIGERA} › {BD}!AP{r['fila ligera']}",
            'identificación ligera':f"{BD}!AW{r['fila ligera']} / BA{r['fila ligera']}",
            'homólogo':f"{BASE} › Consolidado!BR{r['fila identificada']}",
            'componentes por consulta':componentes, **partes}
    return planes, reservas
