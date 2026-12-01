"""Escenarios contrafactuales para MEC-05, con universo y restantes controles constantes."""

from collections import defaultdict

import xlsxwriter

from .diagnostico import AUTO, MANUAL
from .reglas_v2 import UMBRALES
from .reportes import escribir_tabla, estilos


SENSIBILIDAD = '05 Análisis de sensibilidad mecanismos.xlsx'
NO_CALCULADO = 'NO CALCULADO'
RANGOS = ((5, 'Hasta 5'), (15, '>5–15'), (30, '>15–30'), (60, '>30–60'), (120, '>60–120'), (float('inf'), '>120'))


def analizar(maestro, registros, puente):
    datos = defaultdict(list)
    c25 = defaultdict(list)
    for r in registros:
        if (p := r.get('Propuesta A3')) and r.get('DXQ'):
            datos[r['DXQ']].append(p)
    for b in puente:
        if b['eje'] == '3' and b['referencia_C25'] and b['rol'] in ('Registro candidato', 'Registro potencialmente afectado'):
            c25[b['id_consulta']].append(b)
    casos = []
    grupos = defaultdict(list)
    for q in maestro:
        if q['Número eje'] != '3':
            continue
        id_ = q['DXQ']
        propuesta = q.get('Propuesta de grupo') or next(iter(datos[id_]), {})
        if propuesta and not q.get('Propuesta de grupo') and len(datos[id_]) > 1:
            vigente = [p for p in datos[id_] if p['clase'] == q['Respuesta']]
            propuesta = (vigente or datos[id_])[0]
        if not propuesta and c25[id_]:
            primero = c25[id_][0]
            propuesta = {k: primero[k] for k in ('AI', 'AJ', 'AK')}
            if propuesta['AJ'] and propuesta['AK']:
                propuesta['Anticipación minutos'] = (propuesta['AJ']-propuesta['AK']).total_seconds()/60
        fila = {
            'DXQ': id_, 'DXI': q['DXI'] or q.get('DXI candidatos', []), 'Distribuidora': q['Distribuidora'],
            'Grupo': q.get('Grupo A3', ''), 'C25': sorted({b['referencia_C25'] for b in c25[id_]}),
            'ID EnS': sorted({b['ID único EnS'] for b in c25[id_] if b['ID único EnS']}),
            'Regla decisiva': ' | '.join(q['Reglas']), 'Regla de propuesta': propuesta.get('regla', ''),
            'Clase V2': q['Respuesta'], **{k: propuesta.get(k) for k in (
                'AI', 'AJ', 'AK', 'Serial P', 'Serial Q', 'Serial R', 'V literal', 'W literal', 'X literal', 'Comentario literal', 'propuesta',
                'Anticipación minutos', 'Rectificación minutos', 'inferencia', 'acción')},
            'Motivo/reserva': q['Alertas'], 'Localizadores': q['Localizadores'],
        }
        casos.append(fila)
        grupos[fila['Grupo'] or id_].append(fila)
    s1 = []
    for limite in UMBRALES:
        nombre = 'Sin límite' if limite is None else f'{limite} min'
        for gg in grupos.values():
            # La aprobación de un grupo inferido se evalúa como una unidad indivisible.
            superar = limite is not None and any(
                i['Clase V2'] == AUTO and i['inferencia'] == 'inferida'
                and i['Anticipación minutos'] is not None and i['Anticipación minutos'] > limite for i in gg)
            for i in gg:
                i[nombre] = MANUAL if superar and i['Clase V2'] == AUTO else i['Clase V2']
        candidatos = sum(i[nombre] == AUTO for i in casos)
        s1.append((nombre, candidatos, candidatos / len(casos), NO_CALCULADO))
    assert [f[1] for f in s1] == sorted(f[1] for f in s1)
    assert s1[-1][1] == sum(i['Clase V2'] == AUTO for i in casos)

    base_minutos = {}
    propuestos = {}
    respaldo = set()
    for r in puente:
        n = r['referencia_C25']
        if r['eje'] != '3' or not n or r['rol'] != 'Registro de origen' or not r['AJ'] or not r['AK']:
            continue
        base_minutos[n] = (r['AJ']-r['AK']).total_seconds()/60
    for i in casos:
        if i['Clase V2'] != AUTO:
            continue
        for n in i['C25']:
            if i['inferencia'] == 'respaldo':
                respaldo.add(n)
            elif i['Rectificación minutos'] is not None:
                propuestos[n] = (i['Rectificación minutos'], i['inferencia'])
    s2 = {}
    for clave, vs in [('Anticipación original', base_minutos.values()),
                     ('Rectificación inferida', [m for m, i in propuestos.values() if i == 'inferida']),
                     ('Rectificación explícita', [m for m, i in propuestos.values() if i == 'explícita'])]:
        valores = list(vs)
        anterior = -float('inf')
        filas = []
        for techo, lab in RANGOS:
            filas.append((lab, sum(anterior < v <= techo for v in valores), NO_CALCULADO))
            anterior = techo
        s2[clave] = filas
    return s1, s2, casos, len(respaldo)


def escribir_sensibilidad(destino, s1, s2, casos, respaldos):
    with xlsxwriter.Workbook(destino) as w:
        fmt = estilos(w)
        h = escribir_tabla(w, 'S1 Escenarios', s1, fmt,
                           ('Umbral', 'Candidatos automáticos', '% automático', 'Variación estimada EnS (MWh)'))
        for i, r in enumerate(s1, 1):
            h.write(i, 2, r[2], fmt['pct'])
        h.write(8, 0, 'Universo: 1.135 DXQ. Solo cambia el máximo hipotético para igualaciones inferidas.')
        h.write(9, 0, f'Respaldos válidos sin ajuste horario: {respaldos} registros C25 únicos.')
        h.write(10, 0, 'EnS NO CALCULADO: falta recálculo íntegro validado y dependencias de la base.')
        for nombre, filas in s2.items():
            escribir_tabla(w, nombre, filas, fmt, ('Diferencia horaria', 'Registros', 'Variación estimada EnS (MWh)'))
        escribir_tabla(w, 'Casos DXQ', casos, fmt)
