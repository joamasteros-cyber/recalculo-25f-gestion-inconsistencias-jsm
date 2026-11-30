"""Ejecuta el Hito 1 V2 y genera sus productos y evidencias."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess
from urllib.parse import quote
from zipfile import ZIP_DEFLATED, ZipFile
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

from .base import editar_copia, materializar_grupos, verificar_puente
from .catalogo_v2 import VERSION, reglas_de
from .comparacion import leer_v1, transiciones
from .diagnostico import AUTO, EXTRA, INSUF, MANUAL, PENDIENTE, consolidar, normalizar
from .empresas import cotejar_reuc
from .extraordinarios import cotejar_extraordinarios
from .maestros import cargar
from .operativos import IDS, GESTION, MAESTRO, escribir_consolidado, escribir_maestro, ids
from .preauditoria import PAQUETE, auditar, escribir_json
from .reportes import BASE, CONSOLIDADO, DEFINICIONES, INFORME, REPORTE, excel_reportes, matriz
from .sensibilidad import SENSIBILIDAD, analizar, escribir_sensibilidad


PAQUETE_TECNICO = '06 Paquete técnico Hito 1 V2.zip'
EXCEL = (CONSOLIDADO, BASE, MAESTRO, REPORTE, SENSIBILIDAD)
V1 = 'https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/manifiestos/hito1-2026-11-30.json'


def huella(ruta):
    return sha256(ruta.read_bytes()).hexdigest()


def verificar_resultados(maestro, registros, r, destino, navegacion, c25):
    assert len(maestro) == len({q['DXQ'] for q in maestro}) == 2378
    assert len({a['Registro'] for a in registros}) == len(registros)
    assert all(not a.get('DXQ') for a in registros if a['Eje'] == EXTRA)
    assert r[0][-1][1:4] == r[1][-1][1:4]
    assert r[2][-1][1:5] == r[3][-1][1:5]
    assert r[0][-1][2] == r[2][-1][1] == sum(r[2][-1][2:5])
    for q in maestro:
        if q['Respuesta'] in (MANUAL, INSUF):
            assert q['Localizadores'], q['DXQ']
    abiertos = {}
    try:
        for archivo in EXCEL:
            abiertos[archivo] = load_workbook(destino / archivo, read_only=False, data_only=True)
        reporte, consolidado, gestion, hoja_base = (abiertos[x] for x in (REPORTE, CONSOLIDADO, MAESTRO, BASE))
        assert consolidado['Consultas'].max_row == 2379
        assert sum(gestion[h].max_row - 1 for h in GESTION) == 2378
        assert reporte.sheetnames == [f'R{i}' for i in range(1, 7)] + ['Datos auxiliares']
        assert reporte['Datos auxiliares'].sheet_state == 'hidden'
        for i, (titulo, headers) in enumerate(DEFINICIONES):
            hoja = reporte[f'R{i+1}']
            assert hoja['A1'].value == titulo and hoja.max_column == len(headers)
            assert tuple(c.value for c in hoja[4]) == headers
            vistas = list(hoja.iter_rows(min_row=5, values_only=True)) if r[i] else []
            assert len(vistas) == len(r[i])
            assert all(a == b or isinstance(a, float) and abs(a - b) < 1e-12
                       for aa, bb in zip(vistas, r[i]) for a, b in zip(aa, bb))
        assert abiertos[SENSIBILIDAD]['Casos DXQ'].max_row == 1136
        por_id = {q['DXQ']: q for q in maestro}
        for dxq, (gestion_h, gestion_f, oper_h, oper_f, base_celda) in navegacion.items():
            q = por_id[dxq]
            dxi = ids(q)[0]
            assert gestion[gestion_h][f'A{gestion_f}'].value == dxi
            assert gestion[gestion_h][f'B{gestion_f}'].value == dxq
            assert consolidado[oper_h][f'A{oper_f}'].value == dxi
            assert consolidado[oper_h][f'B{oper_f}'].value == dxq
            assert consolidado[oper_h][f'B{oper_f}'].hyperlink
            assert gestion[gestion_h][f'J{gestion_f}'].hyperlink
            if base_celda:
                actual = hoja_base['Consolidado'][base_celda].value
                assert set(dxi.split(' | ')) <= set(actual.split(' | '))
                assert gestion[gestion_h][f'K{gestion_f}'].hyperlink
            if q['Número eje'] in ('4', '5'):
                assert not base_celda
        for fila, por_eje in c25.items():
            for eje, valores in por_eje.items():
                assert valores, (fila, eje)
    finally:
        for libro in abiertos.values():
            libro.close()


def tabla(encabezados, filas):
    def texto(v):
        if isinstance(v, float):
            return f'{v:.1%}'.replace('.', ',')
        return str(v).replace('|', '\\|').replace('\n', ' ')
    return '\n'.join(['| ' + ' | '.join(encabezados) + ' |',
                      '| ' + ' | '.join('---' for _ in encabezados) + ' |',
                      *['| ' + ' | '.join(texto(v) for v in f) + ' |' for f in filas]])


def csv_datos(registros):
    if not registros:
        return ''
    out = StringIO(newline='')
    claves = list(dict.fromkeys(k for r in registros for k in r))
    writer = csv.DictWriter(out, claves, delimiter=';')
    writer.writeheader()
    writer.writerows({k: ' | '.join(map(str, v)) if isinstance(v, list) else v for k, v in r.items()}
                     for r in registros)
    return out.getvalue()


def empaquetar(ruta, meta, archivos):
    contenido = {}
    for nombre, obj in archivos.items():
        if isinstance(obj, Path):
            b = obj.read_bytes()
        elif nombre.endswith('.csv'):
            b = csv_datos(obj).encode('utf-8-sig')
        else:
            b = (json.dumps(obj, indent=2, default=str, ensure_ascii=False) + '\n').encode()
        contenido[nombre] = b
    meta['archivos'] = {n: {'sha256': sha256(b).hexdigest(), 'bytes': len(b)} for n, b in contenido.items()}
    with ZipFile(ruta, 'w', ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr('Manifiesto.json', json.dumps(meta, indent=2, ensure_ascii=False))
        for nombre, b in contenido.items():
            z.writestr(nombre, b)
    with ZipFile(ruta) as z:
        assert z.testzip() is None


def ejemplos(maestro, navegacion):
    criterios = [lambda q: q['Número eje'] == '1' and '26262' in q['Consulta'],
                 lambda q: q['Subtipo'] == 'G3' and 'LAS ROSAS' in q['Consulta'].upper(),
                 lambda q: q['Número eje'] == '3' and 'MEC-14' in q['Reglas'] and 'GONZALINA' in q['Consulta'].upper(),
                 lambda q: q['Número eje'] == '4' and q['Distribuidora'] == 'Enel Distribución']
    resultado = []
    for filtro in criterios:
        encontrados = [q for q in maestro if filtro(q)]
        if encontrados:
            resultado.append(next((q for q in encontrados if navegacion[q['DXQ']][-1]), encontrados[0]))
    return resultado


def escribir_informe(destino, contexto):
    m = contexto['maestro']
    r = contexto['reportes']
    s1 = contexto['s1']
    trans = contexto['transiciones']
    lineas = ['# Informe de resultados Hito 1 V2', '',
              f"Evento EAF 089-2025 / 2451. Corte {contexto['fecha']}. Motor [{contexto['commit']}](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/commit/{contexto['commit']}).",
              'Diagnóstico para revisión independiente. Se prepararon acciones y condiciones de cierre para H2 y H3.', '',
              '## Resultados', '', tabla(DEFINICIONES[1][1], r[1]), '', tabla(DEFINICIONES[2][1], r[2]), '']
    consultadas, respondidas = r[1][-1][1:3]
    auto = r[2][-1][2]
    lineas += [f'Automático potencial sobre el total consultado: {auto}/{consultadas} ({auto/consultadas:.1%}). '
               f'Consolidación informática automática: {sum(q["Modo de consolidación"] == "Automática" for q in m)} DXQ; '
               f'pendientes documentales sin pronunciamiento acreditado: {sum(q["Pendiente documental"] and q["Respuesta"] == PENDIENTE for q in m)}.',
               'R5 cuenta DXQ únicos por alerta y separa extraordinarios. R6 cuenta registros reales por campo, sin espacios ficticios ni STZ LD cuya instrucción original dice NO APLICA. '
               'Las seis tablas completas están en el reporte y en Streamlit.', '',
               '## Comparación con V1', '', f'[Manifiesto y huellas V1]({V1})', '',
               tabla(('Eje', 'V1', 'V2', 'DXQ'), [(*k, v) for k, v in sorted(contexto['matriz_transicion'].items())]), '',
               '### Los casos insuficientes de Alimentadores en V1', '',
               tabla(('DXQ', 'Caso', 'Motivo V1', 'Regla V2', 'V2', 'Brecha o alerta V2'), [
                   (x['DXQ'], x['Consulta'], x['Motivo V1'], ', '.join(x['Reglas V2']), x['V2'], ', '.join(x['Motivo V2']))
                   for x in trans if x['Eje'] == 'Alimentadores' and x['V1'] == INSUF]), '',
               'La transición individual de las 2.378 consultas, incluidos los 1.135 casos de Mecanismos, está en el paquete técnico. '
               'Las estimaciones previas de la revisión se trataron como hipótesis para contrastar. Las cifras de V2 se derivan de los datos y controles de esta corrida.', '',
               '### Reglas observadas por eje y empresa', '']
    conteo = Counter((q['Eje'], q['Distribuidora'], regla) for q in m for regla in reglas_de(q))
    decisivas = Counter(regla for q in m if q['Número eje'] == '3' and q['Respuesta'] == AUTO
                        for regla in q['Reglas'])
    lineas += ['Las propuestas automáticas de Mecanismos se explican por estos conteos de regla decisiva: '
               + ', '.join(f'{k}: {v}' for k, v in sorted(decisivas.items())) + '. '
               'MEC-14 identifica consultas de grupos equivalentes completos. '
               'Los restantes casos manuales conservan el motivo de exclusión y los literales en el detalle.',
               '', tabla(('Eje', 'Distribuidora', 'Regla', 'DXQ'), [(*k, v) for k, v in sorted(conteo.items())]), '',
               '## Sensibilidad de Mecanismos', '',
               tabla(('Umbral hipotético', 'Candidatos automáticos', '% de 1.135 DXQ', 'Variación EnS (MWh)'), s1), '',
               'Solo se restringen temporalmente las igualaciones inferidas de AK con AJ. Las rectificaciones explícitas y los respaldos quedan fijos. '
               'El escenario sin límite representa la política V2. El umbral de 15 minutos es de referencia. La tolerancia de serialización es 1e-8 días.',
               'EnS figura como NO CALCULADO. Se requiere el recálculo íntegro con sus fórmulas y dependencias; no se estimó como potencia por tiempo.',
               '', '## Navegación comprobada', '']
    for q in ejemplos(m, contexto['navegacion']):
        gh, gf, oh, of, celda = contexto['navegacion'][q['DXQ']]
        lineas += [f'- {q["Distribuidora"]}, {q["Consulta"]}. DXQ `{q["DXQ"]}`; DXI `{ids(q)[0]}`. '
                   f'Abrir maestro `{gh}!A{gf}`; pulsar Formulario para `{oh}!A{of}`. '
                   + (f'Base identificada conduce a `Consolidado!{celda}`.' if celda else
                      'La omisión une ambos libros operativos; falta una fila propia en la base actual.')]
    lineas += ['', 'Descargar los Excel a una misma carpeta para que funcionen los vínculos relativos. En la base se puede buscar el DXI para volver al índice de consultas del maestro. '
               'En Alimentadores el BR de origen puede residir en otro paño y nombrar el objetivo. En G3 las filas acreditadas son contexto de la ficha; el ID no adjudica un destino de edición.',
               '', '## Fuentes, integridad y reservas', '',
               f'- {contexto["inventario"]} entradas inventariadas, incluidos miembros ZIP. Se cotejaron 44 huellas de emisión y los maestros de 2.227 DXI, 2.378 DXQ y 3.007 DXR. Los 82 alcances G2 quedan en el histórico.',
               f'- Base SHA-256 `{contexto["base"]}`; paquete de emisión `{contexto["paquete"]}`; referencia V1 `{contexto["v1_sha"]}`.',
               f'- Se conservaron {contexto["integridad"]["componentes intactos"]} partes XLSX de forma binaria. En Consolidado, al retirar las celdas añadidas y revertir la dimensión, se recupera la misma estructura XML, incluidas celdas, fórmulas y cachés.',
               f'- {contexto["materializadas"]} relaciones materializadas. Los orígenes A1 sin alcance corroborado, las variantes G3 sin ficha completa y los grupos A3 no equivalentes conservan reserva en el puente.',
               f'- {len(contexto["excepciones"])} excepciones con localizador en el paquete técnico. Recepción EEPA por formato distinto conserva vínculo pendiente; la carta de Codiner acredita una afectación incompleta y su revisión manual.',
               '- Enel A1 declara 22 paños previamente informados. La versión V3 de contraste no está en el árbol operativo y la carta no enumera los 22 IDs. Se preservan V4, las entregas extraordinarias y las reservas por alcance.',
               '- La asignación individual de los pares A3 continúa abierta. Solo se materializaron conjuntos con cobertura y acciones equivalentes, comprobados contra todos los candidatos de la base.',
               '', '## Cierre futuro y repetición', '',
               'El maestro entrega las acciones y la evidencia requerida para el cierre. En Alimentadores, incorporar implica verificar nuevos consumos, identidad, mínimos y ausencia de duplicación, además de eliminar efectivamente la inconsistencia del paño y tratar BR. '
               'Una observación de otro paño se conserva. El padre DXI cierra cuando todos sus DXQ necesarios quedan verificados contra base y maestro. Los campos de gestión humana quedan en una copia de trabajo.',
               '', '`python -m hito1.ejecutar --datos /ruta/datos --salida /ruta/salida-nueva --referencia-v1 /ruta/consolidado-v1.xlsx`',
               '', 'Se reabrieron los cinco libros y se verificaron encabezados, conteos, cobertura y correspondencias de navegación. Los datos originales se conservaron y las modificaciones de cálculo quedan para hitos posteriores.',
               '', '## Entregables', '']
    for nombre in (*EXCEL, PAQUETE_TECNICO):
        enlace = contexto.get('enlaces', {}).get(nombre) or f'<{quote(nombre)}>'
        lineas.append(f'- [{nombre}]({enlace}) · SHA-256 `{huella(destino/nombre)}`')
    (destino/INFORME).write_text('\n'.join(lineas) + '\n', encoding='utf-8')


def ejecutar(datos, destino, evidencia, ocr='eng', anotaciones=None, codigo=None, enlaces=None, referencia_v1=None):
    if not datos.is_dir() or destino.resolve().is_relative_to(datos.resolve()) or evidencia.resolve().is_relative_to(datos.resolve()):
        raise ValueError('La salida debe estar fuera de los antecedentes y los datos deben existir')
    if (destino / MAESTRO).exists():
        raise ValueError('El destino contiene un maestro. Usar una carpeta nueva para conservar la gestión humana.')
    destino.mkdir(parents=True, exist_ok=True)
    resumen = auditar(datos, evidencia, ocr)
    paquetes = list(datos.rglob(PAQUETE))
    if len(paquetes) != 1:
        raise ValueError(f'Se requiere un solo {PAQUETE}; preauditoría en {evidencia}')
    paquete = paquetes[0]
    tablas, unidades, consultas, renglones, ambiguas, controles = cargar(paquete.read_bytes())
    def leer(nombre):
        return json.loads((evidencia / nombre).read_text(encoding='utf-8'))
    libros, cotejos, documentos = map(leer, ('libros.json', 'cotejo.xlsx.json', 'documentos.json'))
    base, = sorted((datos / '01_base_calculo').glob('Anexo 1_Planilla de Recálculo_SEC.xlsx'))
    catalogo = json.loads(Path(__file__).with_name('anotaciones.json').read_text(encoding='utf-8'))
    if anotaciones:
        catalogo.extend(json.loads(anotaciones.read_text(encoding='utf-8')))
    huellas = {(Path(a).parts[1].rsplit(' - ', 1)[-1], Path(a).name): l['SHA-256']
               for l in libros if l['grupo'].startswith('02_') for a in l['archivos']}
    if sum(huellas.get((r['oficio'], r['archivo_emitido'])) == r['sha256_emitido'] for r in tablas['08']) != 44:
        raise ValueError('Divergencias en huellas de emisión')
    puente, mapa = verificar_puente(base, tablas['03'], consultas, unidades, renglones, libros, datos)
    comunas = defaultdict(set)
    for b in puente:
        if b['materializado'] and b['eje'] == '2' and b['Comuna base']:
            comunas[b['id_consulta']].add(normalizar(b['Comuna base']))
    maestro, registros, campos, excepciones = consolidar(
        consultas, renglones, unidades, ambiguas, libros, cotejos, documentos, catalogo, comunas, tablas['07'])
    materializar_grupos(maestro, puente, mapa)
    concordancia = cotejar_extraordinarios(base, registros, libros)
    integridad = editar_copia(base, destino / BASE, mapa)
    reuc = next(iter(sorted(datos.glob('04_antecedentes_complementarios/Reporte_SEC_*.xlsx'))), None)
    empresas = cotejar_reuc(reuc, consultas, libros)
    lugares = escribir_consolidado(destino / CONSOLIDADO, maestro, registros, libros, renglones, catalogo)
    navegacion = escribir_maestro(destino / MAESTRO, maestro, registros, puente, lugares, integridad['columnas'])
    excel_reportes(destino / REPORTE, maestro, registros)
    r = matriz(maestro, registros)
    s1, s2, casos_a3, respaldos = analizar(maestro, registros, puente)
    escribir_sensibilidad(destino / SENSIBILIDAD, s1, s2, casos_a3, respaldos)
    t, mt = transiciones(maestro, leer_v1(referencia_v1))
    verificar_resultados(maestro, registros, r, destino, navegacion, mapa)
    escribir_json(evidencia / 'diagnostico.json', {'maestro': maestro, 'registros': registros,
                  'destinatarios': resumen['destinatarios']})
    if not codigo:
        codigo = subprocess.run(['git','rev-parse','HEAD'], capture_output=True, text=True).stdout.strip() or 'sin commit'
    fecha = datetime.now(ZoneInfo('America/Santiago')).isoformat(timespec='seconds')
    metadata = {'versión': VERSION, 'fecha': fecha, 'motor': codigo, 'sha256 base': huella(base),
                'sha256 paquete de emisión': huella(paquete), 'sha256 V1': huella(referencia_v1) if referencia_v1 else '',
                'control': controles, 'cobertura': resumen, 'integridad base': integridad}
    adjuntos = {
        'inventario.csv': evidencia / 'inventario.csv', 'maestro_DXQ.csv': maestro,
        'registros.json': registros, 'campos_originales_y_recibidos.json': campos, 'puente_calculo.csv': puente,
        'navegacion.json': navegacion, 'actuaciones_documentales.json': catalogo, 'documentos.json': documentos,
        'excepciones.json': [*resumen['excepciones'], *excepciones], 'transiciones_v1_v2.csv': t,
        'sensibilidad_A3.csv': casos_a3, 'REUC.csv': empresas, 'cotejo_extraordinarios.json': concordancia,
        'libros_originales_y_recibidos.json': evidencia/'libros.json', 'cotejo_formatos.json': evidencia/'cotejo.xlsx.json',
        **{f'maestros_origen/{id_}.csv': tabla_ for id_, tabla_ in tablas.items()},
    }
    empaquetar(destino/PAQUETE_TECNICO, metadata, adjuntos)
    contexto = {'maestro': maestro, 'registros': registros, 'reportes': r, 's1': s1, 'navegacion': navegacion,
                'base': huella(base), 'paquete': huella(paquete), 'commit': codigo, 'fecha': fecha,
                'v1_sha': metadata['sha256 V1'], 'inventario': resumen['archivos'], 'integridad': integridad,
                'transiciones': t, 'matriz_transicion': mt, 'excepciones': excepciones,
                'materializadas': sum(b['materializado'] for b in puente), 'enlaces': enlaces or {}}
    escribir_informe(destino, contexto)
    return maestro, registros, r


def cli():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--datos', required=True, type=Path)
    p.add_argument('--salida', required=True, type=Path)
    p.add_argument('--evidencia', type=Path)
    p.add_argument('--ocr', default='eng')
    p.add_argument('--anotaciones', type=Path)
    p.add_argument('--referencia-v1', type=Path)
    p.add_argument('--codigo')
    args = p.parse_args()
    maestro, _, r = ejecutar(args.datos, args.salida, args.evidencia or args.salida/'evidencia',
                             args.ocr, args.anotaciones, args.codigo, referencia_v1=args.referencia_v1)
    print(f'{len(maestro)} consultas. {r[2][-1]}. Productos en {args.salida}')


if __name__ == '__main__':
    cli()
