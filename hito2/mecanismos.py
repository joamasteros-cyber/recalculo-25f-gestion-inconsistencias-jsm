"""Dictamen de un bloque ME desde los datos del cálculo y la respuesta literal."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import re
import unicodedata

from hito1.diagnostico import normalizar
from hito1.mecanismos_v5 import al_segundo
from hito1.mecanismos_v8 import fechas_en_palabras

REGLAS = {
    'M01': 'Generación local acreditada',
    'M02': 'Traspaso de carga acreditado',
    'M03': 'Rectificación estructurada válida',
    'M04a': 'Normalización textual igual a la disponibilidad',
    'M04b': 'Normalización textual posterior a la disponibilidad',
    'M05': 'Recuperación confirmada con la barra',
    'M06': 'Rectificación compatible con ambas disponibilidades',
    'M07': 'Respaldo independiente de la disponibilidad discutida',
    'M08': 'Recuperación parcial ajena con alcance separado',
    'M09': 'Igualdad al segundo y verificación sin escritura',
}
BARRA = 'recuperacion con la disponibilidad de la barra'
GENERACION = 'generacion local'
TRASPASO = 'traspaso de carga'
ORIGEN = {'generacion local distribuidora', 'generacion local cliente libre'}
HORAS = re.compile(r'(?<!\d)([01]?\d|2[0-3]):([0-5]\d)(?::([0-5]\d))?(?!\d)')
FECHAS = re.compile(r'\b(?:(\d{1,2})[-/](\d{1,2})[-/](20\d\d)|(20\d\d)-(\d{2})-(\d{2}))\b')
NORMALIZACION = re.compile(r'(?:se |la )?corrig[ea] (?:el )?horario|'
    r'horario de recuperacion (?:corresponde|alim(?:entador)?\.?)|fecha y hora de normalizacion|'
    r'horario recuperacion de|normalizacion corregida|'
    r'horario (?:correcto|de normalizacion) (?:es|fue|corresponde)|'
    r'diferencia menor,? corresponde|se normalizo (?:a|con)|error en simulacion de maniobra corresponde')
DISPONIBILIDAD = re.compile(r'disponibi+lidad (?:de (?:la )?barra|barra)|normalizacion de la barra|barra (?:estaba |fue )disponible')
NEGACION = re.compile(r'\b(?:no (?:se |hubo |existio |contaron? |opera|oper[oó]|fue |corresponde|se ha )|'
    r'nunca|inoperativ[oa]|sin (?:generacion|traspaso|operacion|confirmacion)|'
    r'pendiente|se descarta|se retracta|se desmiente|se revoca|se deja sin efecto|'
    r'por confirmar|si se confirma|aun no|no es correcto|otro consumo|otra interrupcion)')
INCIERTO = re.compile(r'\b(?:podria|tentativ(?:[oa]|amente)|sin confirmar|eventualmente|posiblemente|supuest[oa]|no se confirma)\b')
PARCIAL = re.compile(r'\b(?:recuperacion|restablecimiento|normalizacion|reposicion) parcial\b|'
                     r'\b(?:solamente|exclusivamente|solo) (?:a |para )?(?:dicha|otra|otro)\b')
EPISODIO = re.compile(r'\b(?:segundo evento|dos eventos(?: de interrupcion)?|mas de un evento|'
                      r'primera normalizacion|otro episodio|primera interrupcion)\b')
DISPUTA = re.compile(r'\b(?:modificar columna q|disponibi+lidad[^.]{0,55}(?:incorrect|no correspond)|'
                      r'(?:no coincide|difiere)[^.]{0,45}disponibi+lidad)\b')


@dataclass(frozen=True)
class Respuesta:
    origen: str
    valores: tuple
    disponibilidad: object = None
    campos_previos: tuple = ()

    @property
    def texto(self):
        return ' | '.join(x for x in self.valores[3:] if isinstance(x, str) and not neutro(x))


@dataclass(frozen=True)
class Dictamen:
    regla: str
    curso: str
    motivo: str
    normalizacion: Decimal | None = None
    mecanismo: str = ''
    respaldo: str = ''
    disponibilidad_alegada: datetime | None = None
    reserva_respaldo: str = ''


def vacio(v):
    return v is None or isinstance(v, str) and not v.strip()


def neutro(v):
    return vacio(v) or isinstance(v, str) and normalizar(v) == 'no aplica'


def segundo(v):
    return None if isinstance(v, bool) else al_segundo(v)


def serial(dato):
    delta = dato - datetime(1899, 12, 30)
    return Decimal(delta.days) + (Decimal(delta.seconds) + Decimal(delta.microseconds) / 1_000_000) / 86400


def valor_corregido(literal, instante, disponibilidad, serial_disponibilidad):
    if instante == disponibilidad:
        return serial_disponibilidad
    return literal if isinstance(literal,Decimal) else serial(instante)


def hora_clausula(texto, inicio, disponibilidad):
    horas = {tuple(int(x or 0) for x in m.groups()) for m in HORAS.finditer(texto)}
    if len(horas) != 1:
        return None
    fechas = set()
    for m in FECHAS.finditer(texto):
        d, mes, y, yi, mesi, di = m.groups()
        try:
            fechas.add(datetime(int(y or yi), int(mes or mesi), int(d or di)).date())
        except ValueError:
            return None
    _, palabras = fechas_en_palabras(texto)
    if any(d is None for d in palabras):
        return None
    fechas.update(d.date() for d in palabras)
    if not fechas:
        if re.search(r'\b\d{1,2} de [a-z]+\b|\b\d{1,2}[-/]\d{1,2}\b', texto):
            return None
        if inicio.date() != disponibilidad.date():
            return None
        fechas.add(inicio.date())
    if len(fechas) != 1:
        return None
    h, m, s = horas.pop()
    return datetime.combine(fechas.pop(), inicio.time()).replace(hour=h, minute=m, second=s, microsecond=0)


def manual(motivo, *, insuficiente=False, alegada=None):
    return Dictamen('', 'Insuficiente' if insuficiente else 'Manual', motivo, disponibilidad_alegada=alegada)


def resolver(registro, respuesta):
    """Clasifica una observación del bloque, sin conocer los otros bloques de CLAVE."""
    i, d, n = (segundo(registro.get(col)) for col in ('U', 'V', 'W'))
    if not i or not d or not n or not i <= n or not i <= d:
        return manual('Comprobar los tres instantes y la secuencia del episodio.')
    if respuesta is None:
        return manual('Obtener un pronunciamiento vinculado al C25 y a su consulta.', insuficiente=True)
    v, w, x, y, z = respuesta.valores
    if not all(neutro(a) or isinstance(a, str) for a in (w, x, y, z)):
        return manual('Conciliar el tipo de los campos recibidos y su significado.')
    cliente = normalizar(registro.get('I')) if isinstance(registro.get('I'), str) else ''
    if cliente not in ('re', 'ld'):
        return manual('Acreditar el tipo de consumidor y el origen del respaldo cuando corresponda.')
    mecanismo = normalizar(w) if isinstance(w, str) else ''
    origen = normalizar(x) if isinstance(x, str) else ''
    local = mecanismo == GENERACION
    traspaso = mecanismo == TRASPASO
    texto = ''.join(c for c in unicodedata.normalize('NFKD', respuesta.texto.lower())
                    if not unicodedata.combining(c))
    hora_directa = segundo(v) if not neutro(v) else None
    if not neutro(v) and not hora_directa:
        return manual('Obtener la fecha y hora corregidas en un tipo válido.')
    if EPISODIO.search(texto):
        return manual('Conciliar a qué interrupción corresponden inicio, disponibilidad y recuperación.')
    if re.search(r'no coincide con la informacion|no corresponde a enel|'
                 r'corresponde a sociedad austral|cliente no fue informado|ratifica la normalizacion informada', texto):
        return manual('Conciliar el consumo consultado o la hora que la respuesta ratifica.')
    for campo, col in (('pano', 'D'), ('barra', 'G'), ('s/e', 'AG')):
        nombres = re.findall(r'\bid[_ ]?' + campo + r'\s*[:=]\s*(\d+)', texto)
        if nombres and any(x != str(registro.get(col)) for x in nombres):
            return manual('Conciliar el identificador eléctrico informado con el C25 antes de atribuir la respuesta.')
    clausulas = [c.strip() for c in re.split(r'(?<=[!?])\s+|(?<=\.)\s+(?=(?:se|la|el|no|posteriormente)\b)|[;|]', texto) if c.strip()]
    cambios_d = set()
    if respuesta.disponibilidad is not None:
        d_estruct = segundo(respuesta.disponibilidad)
        if not d_estruct or d_estruct < i:
            return manual('Comprobar la disponibilidad rectificada en el formulario.')
        cambios_d.add(d_estruct)
    textual = set()
    contradictoria = False
    for c in clausulas:
        n_mencionada = bool(NORMALIZACION.search(c))
        d_mencionada = bool(DISPONIBILIDAD.search(c)) and not ('normalizacion de consumo' in c or 'se normalizo con' in c)
        if d_mencionada and n_mencionada and 'normalizacion de la barra' in c:
            n_mencionada = False
        if not (d_mencionada or n_mencionada) or not HORAS.search(c):
            continue
        hora = hora_clausula(c, i, d)
        if not hora and n_mencionada and not d_mencionada and hora_directa and not FECHAS.search(c) and not fechas_en_palabras(c)[0]:
            grupos = {tuple(int(p or 0) for p in h.groups()) for h in HORAS.finditer(c)}
            if grupos == {(hora_directa.hour,hora_directa.minute,hora_directa.second)}:
                hora = hora_directa
        if not hora or NEGACION.search(c) or INCIERTO.search(c):
            contradictoria = True
            continue
        if d_mencionada:
            cambios_d.add(hora)
        else:
            textual.add(hora)
    if contradictoria or (textual or cambios_d) and re.search(
            r'\b(?:se descarta|se retracta|se desmiente|se revoca|se deja sin efecto)\b[^.]{0,35}\b(?:hora|horario|instante)\b', texto):
        return manual('Conciliar la afirmación, negación, retractación o fecha asociada al horario.')
    if len(textual) > 1 or len(cambios_d) > 1:
        return manual('Resolver los instantes incompatibles de la misma respuesta.')
    d_prima = next(iter(cambios_d), None)
    if d_prima == d:
        d_prima = None
    if d_prima is not None and (d_prima < i or d_prima.date() not in (i.date(), d.date(), n.date())):
        return manual('Confirmar el episodio de la disponibilidad alegada.', alegada=d_prima)
    if DISPUTA.search(texto) and not d_prima:
        return manual('Identificar la disponibilidad alegada y su episodio.')
    n_texto = next(iter(textual), None)
    if hora_directa and n_texto and hora_directa != n_texto:
        return manual('Conciliar la hora estructurada y la hora del comentario.', alegada=d_prima)
    if PARCIAL.search(texto):
        separada = ('no contaron con generacion local ni traspaso de carga' in texto
                    and 'confusion con el restablecimiento parcial de ' in texto)
        if separada and not d_prima and not (local or traspaso) and hora_directa and hora_directa >= max(i,d):
            return Dictamen('M08','Automático','El relato separa el consumo consultado y la recuperación parcial ajena.',
                            valor_corregido(v,hora_directa,d,registro['V']))
        return manual('Delimitar los clientes, el consumo y la duración de la recuperación parcial.', alegada=d_prima)
    if (local or traspaso) and (NEGACION.search(texto) or INCIERTO.search(texto)
                               or re.search(r'\b(?:no oper|fuera de servicio|sin operar|retirad[oa]|operacion no confirmada)', texto)):
        return manual('Acreditar operación efectiva y alcance del respaldo en este bloque.', alegada=d_prima)
    if local and cliente == 'ld' and origen not in ORIGEN:
        return manual('Acreditar el origen de la generación local del cliente libre.',
                      insuficiente=neutro(x), alegada=d_prima)
    if hora_directa:
        if hora_directa.date() not in (i.date(),d.date(),n.date()):
            return manual('Acreditar que la corrección informada pertenece al episodio.', alegada=d_prima)
        if hora_directa < max(i,d,d_prima or d) or (local or traspaso) and (not d_prima or hora_directa < n):
            return manual('Conciliar la normalización corregida, la disponibilidad y el respaldo informado.', alegada=d_prima)
        if NEGACION.search(texto) or INCIERTO.search(texto):
            return manual('Confirmar que el texto no contradice la hora corregida.', alegada=d_prima)
        return Dictamen('M06' if d_prima else 'M03','Automático',
                        'La normalización corregida es compatible con los antecedentes vigentes.',
                        valor_corregido(v,hora_directa,d,registro['V']), disponibilidad_alegada=d_prima)
    if n_texto:
        if (local or traspaso) or d_prima or n_texto < max(i,d) or n_texto.date() not in (i.date(),d.date()):
            return manual('Conciliar la fecha y el alcance de la recuperación mencionada.', alegada=d_prima)
        nombre = re.search(r'\b(?:recuperacion|normalizacion) (?:del )?alim(?:entador|\.)?\s+([^:;,]+)',texto)
        literal_alim=normalizar(str(registro.get('E','')))
        if nombre and literal_alim and not re.search(r'\b' + re.escape(literal_alim) + r'\b',nombre[1]):
            return manual('Verificar que la hora textual corresponde al alimentador consultado.')
        return Dictamen('M04a' if n_texto == d else 'M04b','Automático',
                        'Se identifica un instante de recuperación inequívoco en el comentario.',
                        registro['V'] if n_texto == d else serial(n_texto))
    if (local or traspaso) and i <= n < min(d, d_prima or d):
        if len(clausulas)>0 and not d_prima and any(HORAS.search(c) for c in clausulas):
            return manual('Conciliar el horario mencionado con el bloque del mecanismo.')
        detalle = '\n'.join(k for k in (y,z) if isinstance(k,str) and not neutro(k) and normalizar(k) != 'no')
        if d_prima:
            detalle = ''
        extra = registro.get('AN')
        reserva = ''
        if detalle and not neutro(extra):
            if isinstance(extra,str) and detalle in extra:
                detalle = ''
            else:
                reserva = 'Conciliar el respaldo adicional nuevo con el literal existente en AN.'
                detalle = ''
        respaldo = w + (' — '+x if isinstance(x,str) and origen in ORIGEN else '')
        return Dictamen('M07' if d_prima else 'M01' if local else 'M02','Automático',
                        'El mecanismo acredita este bloque y conserva sus instantes.',
                        mecanismo=respaldo,respaldo=detalle,disponibilidad_alegada=d_prima,reserva_respaldo=reserva)
    if n == d and mecanismo in ('',BARRA,'no aplica') and not d_prima and not NEGACION.search(texto):
        comentario=registro.get('AM')
        precisión = (isinstance(comentario,str) and 'ligeramente anterior' in normalizar(comentario)
                     and 'se solicita confirmar los instantes' in normalizar(comentario)
                     and 'horario informado corresponde al registro' in texto)
        if (neutro(comentario) or precisión) and neutro(registro.get('AN')):
            return Dictamen('M09','Automático','Se verifica igualdad al segundo. Se conservan los seriales y los respaldos.')
    if mecanismo == BARRA and i <= n < d and not d_prima and neutro(x):
        contextual = all(neutro(a) or isinstance(a,str) and normalizar(a) == 'no' for a in (y,z))
        afirma = re.search(r'recuperacion se realiza conforme a disponibilidad de barra|'
                           r'digitacion tras confirmacion|notificacion entre las partes|impactacion tras confirmacion',texto)
        if (contextual or afirma or cambios_d=={d}) and (contextual or not NEGACION.search(texto) and not INCIERTO.search(texto)) and not HORAS.search(texto):
            return Dictamen('M05','Automático','La respuesta confirma que el consumo se recuperó con la barra.',registro['V'])
    return manual('Conciliar la secuencia del bloque y precisar el fundamento de la recuperación.',
                  alegada=d_prima, insuficiente=all(neutro(j) for j in (v,w,y,z)))
