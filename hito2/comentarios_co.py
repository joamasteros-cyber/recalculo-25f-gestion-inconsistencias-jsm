"""Composición de alcances CO sobre las cláusulas originales de cada C25."""
from collections import defaultdict
import re

from hito1.comunas_v5 import homologar, norm_comuna
from hito1.diagnostico import normalizar
from hito1.validacion_v7 import segmentos

G1_CLAUSE = 'comentario cen empresa distribuidora no se pronuncia respecto a las consultas referentes a las comunas del alimentador'
ADICIONALES = re.compile(
    r'(Comentario CEN:\s*Empresa Distribuidora informa comunas adicionales a las declaradas por Alimentador:\s*)(.+?)([.]?)$',
    re.I,
)
AUSENCIA = re.compile(
    r'Respecto a la falta de (?:la comuna|las comunas) (.+?) la Empresa Distribuidora indica que (.+?)\.?$',
    re.I,
)
TOPOLOGIA = 'esta situación es dependiente de la configuración topológica de la red de distribución al momento del evento'
TRANSFERENCIA = 'no resultó afectada debido a transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento'
REFERENCIAL = 'no correspondía a su cobertura efectiva, debido a que la declaración anterior era referencial o se encontraba desactualizada'


def municipios(literal, catalogo):
    resultado, errores = homologar(literal, catalogo, guion=True)
    return set(resultado) if not errores else set()


def causal(texto):
    n = normalizar(texto)
    if re.search(r'\btransferencias? de carga\b.+\b(?:anterioridad|antes)\b', n):
        return 'CO-07'
    if 'referencial' in n and ('desactualizad' in n or 'cobertura efectiva' in n):
        return 'CO-08'
    if 'topolog' in n and (
        'no resulto afectada' in n or 'dependiente de la topologia en la red' in n
        or 'dependiente de la configuracion topologica' in n
    ):
        return 'topológica'
    return None


def lista(xs):
    nombres = sorted({x.upper() for x in xs})
    return ' y '.join(nombres) if len(nombres) <= 2 else ', '.join(nombres[:-1]) + ' y ' + nombres[-1]


def respaldo_g3(tipo, municipios_, catalogo):
    plural = len(municipios_) > 1
    nombres = ', '.join(catalogo.get(c, c.upper()) for c in sorted(municipios_))
    alcance = ('las comunas ' if plural else 'la comuna ') + nombres
    if tipo == 'CO-07':
        explicación = ('estas comunas no resultaron afectadas' if plural else 'esta comuna no resultó afectada')
        explicación += ' debido a transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento'
    elif tipo == 'CO-08':
        explicación = ('estas comunas, si bien habían sido declaradas anteriormente, no correspondían' if plural
                       else 'esta comuna, si bien había sido declarada anteriormente, no correspondía')
        explicación += ' a su cobertura efectiva, debido a que dicha declaración era referencial o se encontraba desactualizada'
    else:
        explicación = TOPOLOGIA
    return f'Respecto a la falta de {alcance} la Empresa Distribuidora indica que {explicación}.'


def partes(texto):
    return segmentos(texto) if normalizar(texto) != 'no aplica' else []


def alcances(texto, catalogo):
    for i, parte in enumerate(partes(texto)):
        adicional = ADICIONALES.fullmatch(parte)
        ausencia = AUSENCIA.fullmatch(parte)
        if adicional:
            yield i, parte, 'G2', municipios(adicional[2], catalogo)
        elif ausencia:
            yield i, parte, causal(ausencia[2]), municipios(ausencia[1], catalogo)
        elif normalizar(parte) == G1_CLAUSE:
            yield i, parte, 'G1', set()
        else:
            yield i, parte, None, set()


def preparar_g3(texto, comuna, tipo, catalogo):
    if texto is not None and not isinstance(texto, str):
        return 'Reserva', None, 'Comentario previo de tipo incompatible'
    coincidencias = [(i, parte, presente) for i, parte, presente, cs in alcances(texto, catalogo)
                    if comuna in cs and presente != 'G2']
    if len(coincidencias) > 1:
        return 'Reserva', None, 'Más de una cláusula responde por la misma comuna'
    if coincidencias:
        i, parte, presente = coincidencias[0]
        if tipo == presente:
            return 'Ratificación', None, parte
        if presente != 'topológica':
            return 'Reserva', None, 'Causal vigente materialmente distinta de la informada'
        return 'Sustitución', i, parte
    patrón = r'(?<!\w)' + re.escape(comuna) + r'(?!\w)'
    if any(re.search(patrón, normalizar(t)) and tipo_ not in ('G2','G1')
           for _, t, tipo_, cs in alcances(texto, catalogo) if not cs):
        return 'Reserva', None, 'Cláusula de alcance no separable para la comuna'
    return 'Incorporación', None, ''


def preparar_g2(texto, comuna, catalogo, literal_acreditado=None):
    if not isinstance(texto, str) or not texto.strip():
        return 'Reserva', None, 'Comentario vacío o de tipo incompatible'
    target = norm_comuna(literal_acreditado or comuna)
    encontrados = [(i, t) for i, t, tipo, cs in alcances(texto, catalogo) if tipo == 'G2' and target in cs]
    if len(encontrados) == 1:
        return 'Retiro G2', encontrados[0][0], encontrados[0][1]
    if len(encontrados) > 1 or re.search(r'adicional(?:es)?|sobrante(?:s)?', normalizar(texto)) and any(
        tipo == 'G2' and not cs or tipo is None and re.search(r'adicional(?:es)?|sobrante(?:s)?', normalizar(t))
        for _, t, tipo, cs in alcances(texto, catalogo)
    ):
        return 'Reserva', None, 'Cláusula G2 inseparable o repetida'
    return 'Observación ya ausente', None, texto


def componer_co(antes, acciones, catalogo):
    originales = partes(antes)
    cambios = defaultdict(list)
    agregados = defaultdict(set)
    otras = set()
    for a in acciones:
        if a['acción'] in ('Retiro G1','Retiro G2','Sustitución'):
            cambios[a['cláusula índice']].append(a)
        if a['acción'] in ('Sustitución','Incorporación') and a['grupo'] == 'G3':
            agregados[a['causal']].add(a['comuna'])
        elif a['grupo'] == 'G1' and a.get('respaldo'):
            otras.add(a['respaldo'])
    if not (cambios or agregados or otras):
        return antes
    preservadas = []
    for i,t in enumerate(originales):
        items = cambios.get(i, [])
        if not items:
            preservadas.append(t)
            continue
        modos = {a['acción'] for a in items}
        if len(modos) != 1:
            raise ValueError('Causales incompatibles sobre una cláusula')
        modo = next(iter(modos))
        if modo == 'Retiro G1':
            continue
        match = ADICIONALES.fullmatch(t) if modo == 'Retiro G2' else AUSENCIA.fullmatch(t)
        if not match:
            raise ValueError('No se encontró la cláusula exacta')
        resto = municipios(match[2 if modo == 'Retiro G2' else 1],catalogo) - {
            a.get('literal acreditado') or a['comuna'] for a in items
        }
        if resto:
            nombres = ', '.join(catalogo.get(x,x.upper()) for x in sorted(resto))
            if modo == 'Retiro G2':
                preservadas.append(match[1] + nombres + match[3])
            else:
                inicio = 'Respecto a la falta de la comuna ' if len(resto)==1 else 'Respecto a la falta de las comunas '
                preservadas.append(inicio + nombres + ' la Empresa Distribuidora indica que ' + match[2].rstrip('.') + '.')
    for tipo,cs in sorted(agregados.items()):
        preservadas.append(respaldo_g3(tipo, cs, catalogo))
    preservadas.extend(t for t in sorted(otras) if t not in preservadas)
    return ' '.join(preservadas) or 'NO APLICA'
