"""Catálogo compartido por la documentación y los libros de gestión."""

from .reglas_v2 import REFERENCIA, TOLERANCIA_SERIAL


VERSION = 'Hito 1 V2 · 30-11-2026'
ESTADOS = {'Automático potencial': 'Pendiente de aplicación', 'Manual': 'Pendiente de revisión',
           'Insuficiente': 'Falta información', 'Sin respuesta': 'Pendiente de respuesta'}
RESPALDO = 'Evidencia aprobada para el paño y BR sin observación pendiente de ese alcance; preservar otros paños.'
INCORPORACION = ('Cotejar cada nuevo registro por DXQ, clave persistente, mínimos y episodio; controlar duplicados; '
                 'comprobar que desapareció la inconsistencia del paño; BR NO APLICA solo al regularizar todo el alcance.')
ABIERTA = 'Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.'
MEC_CIERRE = 'Cotejar episodio, AI/AJ/AK y respaldo antes/después por registro. Verificar BQ/BP preservando otros bloques.'

REGLAS = {
    'ALI-01': ('Selector válido de ausencia', 'Acreditar alcance y catálogo por destinatario; sin afectación incompatible.',
               'Automático potencial', 'Proponer respaldo específico en BR.', RESPALDO),
    'ALI-02': ('Ausencia fuera de selector', 'Justificación en texto u otro campo; no exigir datos de consumo inexistente.',
               'Manual', 'Interpretar alcance y validar respaldo.', RESPALDO),
    'ALI-03': ('Afectación real completa', 'Datos mínimos de RE/LD y alcance acreditados; plantilla y ausencia fuera.',
               'Manual', 'Incorporar en base futura y luego regularizar BR.', INCORPORACION),
    'ALI-04': ('Afectación con brecha', 'Falta un dato indispensable de la afectación; no contar espacios ni ceros de ausencia.',
               'Insuficiente', 'Solicitar o recuperar datos comprobables.', ABIERTA),
    'ALI-05': ('LD opcional', 'Solo A1; omitir LD por sí solo no bloquea respuesta ni aporta respaldo.',
               'Atributo de alcance', 'Conservar ramas efectivamente acreditadas.', ABIERTA),
    'ALI-06': ('Afectación LD incompleta', 'Exigir identidad y mínimos del consumo real; STZ NO APLICA instruido se gestiona internamente.',
               'Insuficiente', 'Recuperar los mínimos y verificar el suministro.', ABIERTA),
    'ALI-07': ('Identidad o alcance por conciliar', 'Paño adicional/distinto, desplazamiento, previamente informado o discrepancia.',
               'Manual', 'Conciliar versiones y episodios; evitar duplicados.', INCORPORACION),
    'ALI-08': ('Evidencia fuera de formulario', 'Solo certificar suficiencia y correspondencia de lo explícito en el documento.',
               'Manual o insuficiente', 'Estructurar tabla o carta y recuperar mínimos.', ABIERTA),
    'ALI-09': ('Consulta pendiente', 'Sin pronunciamiento sustentado de ese paño; distinguir recepción documental.',
               'Sin respuesta', 'Verificar eventuales entregas pendientes.', ABIERTA),
    'MEC-01': ('Generación local acreditada', 'Sin rectificación ni conflictos; origen LD válido cuando persiste la anticipación.',
               'Automático potencial', 'Mantener AK y preservar el respaldo de generación en BP/BQ.', MEC_CIERRE),
    'MEC-02': ('Traspaso acreditado', 'Mecanismo estructurado sin rectificación ni conflicto de alcance.',
               'Automático potencial', 'Mantener AK y proponer respaldo de traspaso.', MEC_CIERRE),
    'MEC-03': ('Rectificación V válida', 'Fecha completa, V ≥ AJ y AI, sin conflicto material. W puede estar vacío.',
               'Automático potencial', 'Proponer AK = V y BP NO APLICA; preservar respaldo.', MEC_CIERRE),
    'MEC-04': ('Hora explícita de comentario', 'Hora de normalización inequívoca y coincidente con AJ, fecha/episodio comprobados.',
               'Automático potencial', 'Proponer AK declarada y BP NO APLICA; archivar texto.', MEC_CIERRE),
    'MEC-05': ('Recuperación con barra', 'W válido; sin alteración de AJ, episodio o cobertura. Incluye notificación/digitación.',
               'Automático potencial', 'Proponer AK = AJ y BP NO APLICA; conservar discrepancias.', MEC_CIERRE),
    'MEC-06': ('Disponibilidad cuestionada', 'Modificación de Q, hora de disponibilidad distinta o discrepancia técnica explícita.',
               'Manual', 'Conciliar disponibilidad con CEN/DAOP.', ABIERTA),
    'MEC-07': ('Recuperación parcial', 'La respuesta solo acredita una parte de los consumos o del bloque consultado.',
               'Manual', 'Separar y validar los alcances parciales.', ABIERTA),
    'MEC-08': ('Episodios múltiples', 'Evento diferente, primera/segunda recuperación o reinicio que cuestiona el episodio de AJ.',
               'Manual', 'Conciliar episodio y disponibilidad.', ABIERTA),
    'MEC-09': ('Atribución dudosa', 'La identidad o adscripción del consumo, barra o alimentador no está acreditada.',
               'Manual', 'Conciliar identidad y alcance.', ABIERTA),
    'MEC-10': ('Grupo sin equivalencia', 'Cobertura o equivalencia insuficiente; no inferir un enlace uno a uno por orden.',
               'Manual en alcance acreditado', 'Conservar candidatos y resolver adjudicación.', ABIERTA),
    'MEC-11': ('Hora textual que requiere revisión', 'Fecha, hora o alcance no coincidente con AJ.', 'Manual', 'Conciliar hora y mecanismo.', ABIERTA),
    'MEC-12': ('Ratificación del alimentador', 'Se ratifica recuperación sin resolver la diferencia con AJ.',
               'Manual', 'Cotejar disponibilidad y episodio.', ABIERTA),
    'MEC-13': ('Control de propuesta fallido', 'Secuencia inválida, precisión no cubierta o contradicción.',
               'Manual', 'Resolver la excepción antes de proponer una modificación.', ABIERTA),
    'MEC-14': ('Grupo equivalente', 'Cobertura completa, acción equivalente y cotejo de cada asignación DXQ–C25 posible.',
               'Automático potencial', 'Aplicar en futuro a todos los candidatos; conservar pertenencia.', MEC_CIERRE),
    'MEC-15': ('Anticipación sin respaldo mínimo', 'Falta sustento de AK < AJ u origen LD cuando exigible.',
               'Insuficiente', 'Obtener respaldo; no inferir mecanismo.', ABIERTA),
    'MEC-16': ('Consulta pendiente', 'Sin pronunciamiento acreditado.', 'Sin respuesta', 'Solicitar pronunciamiento.', ABIERTA),
    'COM-G1': ('Cobertura habitual', 'G1a/G1b. Contrastar con BC y ficha; cobertura habitual separada de afectación del evento.',
               'Según diagnóstico', 'Validar diferencias y respaldo para BO.', 'Cotejar conjuntos y comentario en el alcance de la ficha.'),
    'COM-ATR': ('Atribución cuestionada', 'La Dx niega que el alimentador le pertenezca y no entrega su listado.',
                'Manual', 'Conciliar titularidad antes de solicitar cobertura habitual.',
                'Acreditar a qué Dx corresponde el alimentador y revisar el listado contra esa atribución.'),
    'COM-G3': ('Comuna faltante', 'Identidad completa, AD o incorporación manual; G2 histórico queda fuera.',
               'Según diagnóstico', 'Proponer respaldo en BO o incorporación comprobada.', 'Cotejar comuna, episodios y filas nuevas; preservar otras comunas.'),
    'SE-01': ('Instalación sin registro', 'Revisar ramas RE/LD, respaldo o afectaciones aportadas.',
              'Según diagnóstico', 'Validar ausencia o incorporar paños/consumos.', 'Acreditar exclusión o existencia y mínimos de filas nuevas.'),
    'LD-01': ('Suministro sin registro', 'Comparar punto de suministro y referencias, no solo RUT.',
              'Manual o insuficiente', 'Conciliar identidad y preparar incorporación o exclusión.', 'Verificar punto, completitud y episodio.'),
    'EXT-01': ('Entrega extraordinaria', 'Fuera de consultas históricas; comparar versiones y registros candidatos.',
               'Manual o insuficiente', 'Conciliar con base y expediente.', 'Verificar ausencia de duplicación e incorporación acreditada.'),
}


def parametros(regla):
    if regla in ('MEC-05', 'MEC-14'):
        return f'Sensibilidad {REFERENCIA} min; política sin máximo. Cruce serial: {TOLERANCIA_SERIAL} días.'
    if regla.startswith('MEC-'):
        return f'Cruce serial: {TOLERANCIA_SERIAL} días. Validar AI ≤ AK y episodio.'
    if regla.startswith('ALI-'):
        return 'RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.'
    return 'Consultar instrucciones emitidas y maestro auditado.'


def reglas_de(q):
    return q.get('Reglas') or [{
        'Comunas': 'COM-G3' if q.get('Subtipo') == 'G3' else 'COM-G1',
        'SE no informadas': 'SE-01', 'LD no informados': 'LD-01',
    }.get(q['Eje'], 'EXT-01')]
