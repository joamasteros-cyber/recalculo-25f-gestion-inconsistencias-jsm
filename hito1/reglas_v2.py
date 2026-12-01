"""Diagnóstico V2 sobre alcances acreditados. Las propuestas quedan sin aplicar."""

import ast
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
import operator
import re

from openpyxl.utils.cell import column_index_from_string, get_column_letter
from openpyxl.utils.datetime import from_excel, to_excel

from .diagnostico import AUTO, INSUF, MANUAL, PENDIENTE, diagnosticar_fila, fecha, normalizar, numero, presente, sustantivo


UMBRALES = (5, 15, 30, 60, None)
REFERENCIA = 15
TOLERANCIA_SERIAL = Decimal('0.00000001')
BARRA = 'recuperacion con la disponibilidad de la barra'
LOCAL = 'generacion local'
TRASPASO = 'traspaso de carga'
OPERADORES = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def neutro(v):
    return normalizar(v) in ('', 'no aplica', 'no', 'na', 'n a') or numero(v) == 0


def dato_formula(hoja, fila, col, literal, buscar, pila=frozenset()):
    """Devuelve valor/estado. Solo permite aritmética y referencias de la misma fila."""
    if not isinstance(literal, str) or not literal.startswith('='):
        return literal, ''
    celda = f'{get_column_letter(col+1)}{fila}'
    es_fecha = col in hoja['columnas_fecha']
    def convertir(valor):
        return from_excel(float(valor)) if es_fecha else float(valor)
    try:
        cache = hoja.get('numéricos OOXML', {}).get(celda)
        if cache is not None and numero(cache) is not None:
            return convertir(cache), 'Caché OOXML'
        if col in pila or len(pila) >= 12 or len(literal) > 160:
            return None, 'Fórmula pendiente'
        expr = ast.parse(literal[1:].replace('$', '').strip(), mode='eval')
        def evaluar(nodo):
            if isinstance(nodo, ast.Constant) and type(nodo.value) in (int, float):
                return Decimal(str(nodo.value))
            if isinstance(nodo, ast.UnaryOp) and isinstance(nodo.op, (ast.UAdd, ast.USub)):
                signo = -1 if isinstance(nodo.op, ast.USub) else 1
                return signo * evaluar(nodo.operand)
            if isinstance(nodo, ast.BinOp) and type(nodo.op) in OPERADORES:
                return OPERADORES[type(nodo.op)](evaluar(nodo.left), evaluar(nodo.right))
            if isinstance(nodo, ast.Name) and (m := re.fullmatch(r'([A-Za-z]{1,3})([0-9]+)', nodo.id)):
                if int(m[2]) == fila:
                    i = column_index_from_string(m[1].upper()) - 1
                    v, _ = dato_formula(hoja, fila, i, buscar(i), buscar, pila | {col})
                    if dt := fecha(v):
                        return Decimal(str(to_excel(dt)))
                    if numero(v) is not None:
                        return Decimal(str(v).replace(',', '.'))
            raise ValueError('Expresión sin soporte')
        valor = evaluar(expr.body)
        if valor.is_finite() and abs(valor) < 1e7:
            return convertir(valor), 'Aritmética segura de la misma fila'
    except (InvalidOperation, ArithmeticError, OverflowError, TypeError, ValueError, SyntaxError):
        pass
    return None, 'Fórmula pendiente'


def alimentadores(tipo, v, cambio, catalogo, alertas, stz_interno=False):
    just = 23 if tipo == 'RE' else 25
    texto = ' '.join(normalizar(v(i)) for i in (4, 22, 23, just) if cambio(i))
    ausencia = bool(re.search(
        r'no (?:existe|posee|tiene|presenta|registra|hubo|hay|resulto|se reportan)|'
        r'sin (?:clientes|consumos|carga)|fuera de servicio|(?:estaba|se encontraba) transferid', texto))
    selector = cambio(just) and normalizar(v(just)) in catalogo.get(just, set())
    señales = any(cambio(i) and not neutro(v(i)) for i in (5, 6, 8, 11, 20))
    if (selector or ausencia) and not señales:
        if selector:
            return (MANUAL if alertas - {'Selector fuera del catálogo original'} else AUTO,
                    'Evaluar respaldo de ausencia en el alcance del paño', [], False, None, 'ALI-01')
        alertas.add('Justificación de ausencia fuera del selector')
        return MANUAL, 'Validar alcance y respaldo antes de proponer BR', [], False, None, 'ALI-02'
    estado, accion, faltas, real, minutos = diagnosticar_fila(
        tipo, '1', v, cambio, catalogo, alertas, stz_interno=stz_interno)
    if real and ausencia:
        alertas.add('Ausencia declarada y valores de afectación requieren conciliación')
        if estado == AUTO:
            estado = MANUAL
    regla = ('ALI-09' if estado == PENDIENTE else
             ('ALI-06' if tipo == 'LD' else 'ALI-04') if estado == INSUF else
             'ALI-03' if real and 'Renglón recibido sin alcance conciliado' not in alertas else
             'ALI-07' if 'Renglón recibido sin alcance conciliado' in alertas else
             'ALI-02' if estado == MANUAL else 'ALI-01')
    return estado, accion, faltas, real, minutos, regla


def hora_literal(texto, ai, aj):
    """Extrae una sola hora. Sin fecha literal exige un único día posible dentro del episodio."""
    horas = list(re.finditer(r'(?<!\d)([01]?\d|2[0-3]):([0-5]\d)(?::([0-5]\d))?(?!\d)', texto))
    claves = {(int(m[1]), int(m[2]), int(m[3] or 0)) for m in horas}
    if len(claves) != 1:
        return None
    h, m, segundo = next(iter(claves))
    fechas = set()
    for d in re.finditer(r'(\d{1,2})[-/](\d{1,2})[-/](20\d\d)', texto):
        try:
            fechas.add(datetime(int(d[3]), int(d[2]), int(d[1]), h, m, segundo))
        except ValueError:
            return None
    if len(fechas) == 1:
        return fechas.pop()
    if fechas or not ai or not aj:
        return None
    if ai.date() == aj.date():
        return aj.replace(hour=h, minute=m, second=segundo, microsecond=0)
    if aj.date() - ai.date() != timedelta(days=1):
        return None
    candidatos = [x.replace(hour=h, minute=m, second=segundo, microsecond=0) for x in (ai, aj)]
    posibles = [x for x in candidatos if ai <= x <= aj]
    return posibles[0] if len(posibles) == 1 else None


def igual_hora(a, b):
    return a is not None and b is not None and abs((a-b).total_seconds()) <= float(TOLERANCIA_SERIAL * 86400)


def mecanismos(v, original, cambio, catalogo, alertas, localizador):
    ai, aj, ak = (fecha(original(i)) for i in (15, 16, 17))
    minutos = (aj-ak).total_seconds()/60 if aj and ak else None
    v_literal = v(21)
    v_fecha = fecha(v_literal)
    literal = ' | '.join(str(v(i)) for i in (24, 25) if presente(v(i)))
    texto = normalizar(literal)
    w = normalizar(v(22))
    tipo = normalizar(original(11) or v(11))
    resultado = dict.fromkeys(('regla', 'acción', 'propuesta', 'inferencia'), '')
    resultado.update({'AI': ai, 'AJ': aj, 'AK': ak, 'V literal': v_literal, 'W literal': v(22),
                      'X literal': v(23), 'Comentario literal': literal, 'Anticipación minutos': minutos,
                      'Localizador': localizador})
    def salida(regla, clase, acción, propuesta=None, inferencia='', faltas=()):
        resultado.update({'regla': regla, 'acción': acción, 'propuesta': propuesta, 'inferencia': inferencia,
                          'faltas': list(faltas), 'clase': clase})
        if propuesta and ak:
            resultado['Rectificación minutos'] = abs((propuesta - ak).total_seconds()/60)
        return resultado
    if not any(cambio(i) and sustantivo(v(i)) for i in range(21, 26)):
        return salida('MEC-16', PENDIENTE, 'Obtener pronunciamiento sobre el registro')
    bloqueos = (
        ('MEC-09', 'Conciliar identidad, instalación o atribución del consumo',
         bool(re.search(r'no coincide con la informacion entregada|cliente no fue informado|'
                        r'no corresponde a enel|corresponde a sociedad austral|cliente corresponde a id|'
                        r'alimentador fuera de servicio', texto))),
        ('MEC-07', 'Separar cobertura parcial y consumos respaldados',
         bool(re.search(r'recuperacion parcial|restablecimiento parcial|normalizacion parcial', texto))),
        ('MEC-08', 'Conciliar episodios con disponibilidad CEN',
         bool(re.search(r'segundo evento|dos eventos de interrupcion|mas de un evento|primera normalizacion', texto))),
        ('MEC-06', 'Conciliar disponibilidad de barra con CEN/DAOP',
         cambio(16) or bool(re.search(r'modificar columna q|barra sur de talca', texto))),
        ('MEC-12', 'Contrastar normalización del alimentador con AJ',
         bool(re.search(r'corresponde al horario de normalizacion del alimentador|'
                        r'ratifica la normalizacion informada', texto))),
    )
    for codigo, motivo, existe in bloqueos:
        if existe:
            alertas.add(motivo)
            return salida(codigo, MANUAL, motivo)
    if not all((ai, aj, ak)) or not ai <= ak < aj:
        return salida('MEC-13', MANUAL, 'Verificar episodio y secuencia AI ≤ AK < AJ')
    hora = hora_literal(literal, ai, aj)
    menciona_barra = bool(re.search(r'horario de disponibi+lidad de la barra|'
                     r'disponibi+lidad de la barra de mt|hora de disponibilidad de barra fue|'
                     r'barra (?:estaba )?disponible|normalizacion de la barra', texto))
    if menciona_barra and hora and not igual_hora(hora, aj):
        return salida('MEC-06', MANUAL, 'Disponibilidad textual difiere de AJ')
    if sustantivo(v_literal):
        if v_fecha and v_fecha >= aj and v_fecha >= ai:
            if w in (LOCAL, TRASPASO) or hora and not igual_hora(hora, v_fecha) and not menciona_barra:
                return salida('MEC-13', MANUAL, 'Rectificación y antecedentes incompatibles')
            return salida('MEC-03', AUTO, 'Proponer AK corregida; BP NO APLICA; preservar evidencia', v_fecha, 'explícita')
        if not v_fecha or v_fecha < ai:
            return salida('MEC-13', MANUAL, 'Fecha corregida inválida o anterior a AI')
        return salida('MEC-13' if w else 'MEC-15', MANUAL if w else INSUF,
                      'Rectificación aún anticipada; evaluar hora y respaldo',
                      faltas=() if w else ('Respaldo de anticipación',))
    if hora and not menciona_barra:
        explicita = bool(re.search(r'corrige horario|horario de recuperacion corresponde|'
                                  r'horario de recuperacion alim|fecha y hora de normalizacion|'
                                  r'horario recuperacion de|diferencia menor corresponde', texto))
        if explicita and igual_hora(hora, aj) and w not in (LOCAL, TRASPASO):
            return salida('MEC-04', AUTO, 'Proponer AK según comentario coincidente; BP NO APLICA', aj, 'explícita')
        return salida('MEC-11', MANUAL, 'Interpretar hora libre, fecha y alcance antes de proponer AK')
    if re.search(r'\d:\d\d', literal) and hora is None:
        return salida('MEC-13', MANUAL, 'La hora textual no identifica inequívocamente episodio y fecha')
    if w == LOCAL and tipo == 'ld' and normalizar(v(23)) not in {
            x for x in catalogo.get(23, set()) if x != 'no aplica'}:
        return salida('MEC-15', INSUF, 'Obtener origen verificable de generación local LD',
                      faltas=('Origen de generación local',))
    if w in (LOCAL, TRASPASO) and w in catalogo.get(22, set()):
        return salida('MEC-01' if w == LOCAL else 'MEC-02', AUTO,
                      'Preservar AK; proponer respaldo específico en BP/BQ', ak, 'respaldo')
    if w == BARRA and w in catalogo.get(22, set()):
        permitido = (not texto or texto in ('no', 'no aplica', 'no aplica no aplica', 'no no') or
                     menciona_barra and hora is not None and igual_hora(hora, aj) or
                     bool(re.search(r'digitacion tras confirmacion|notificacion entre las partes|'
                                    r'impactacion tras confirmacion', texto)))
        if not permitido:
            return salida('MEC-13', MANUAL, 'Revisar precisión no cubierta por una regla aprobada')
        if minutos > REFERENCIA:
            alertas.add('Igualación propuesta superior a 15 minutos')
        if 'digitacion' in texto and 'menor a 10' in texto and minutos >= 10:
            alertas.add('Digitación: diferencia declarada menor a 10 min discrepa del cálculo')
        return salida('MEC-05', AUTO, 'Proponer AK igual a AJ; BP NO APLICA', aj, 'inferida')
    if not sustantivo(v(22)):
        if texto and texto not in ('no', 'no aplica') and 'actualizado' not in texto:
            return salida('MEC-13', MANUAL, 'Revisar sustento y alcance del pronunciamiento')
        return salida('MEC-15', INSUF, 'Obtener respaldo para la anticipación',
                      faltas=('Mecanismo o respaldo de anticipación',))
    return salida('MEC-13', MANUAL, 'Revisar selector fuera del catálogo de emisión')


def firma_accion(m):
    # Los respaldos de mecanismo requieren el mismo origen y sustento, no similitud de texto.
    literal = (normalizar(m['X literal']), normalizar(m['Comentario literal'])) if m['inferencia'] == 'respaldo' else ()
    return m['inferencia'], m['propuesta'], m.get('firma de agrupación V7', m['acción']), literal
