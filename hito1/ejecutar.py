"""Ejecuta el Hito 1 y genera los libros, el informe y datos para la interfaz."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from urllib.parse import quote
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

from .base import editar_copia, verificar_puente
from .diagnostico import AUTO, EXTRA, INSUF, MANUAL, PENDIENTE, consolidar, normalizar
from .empresas import cotejar_reuc
from .extraordinarios import cotejar_extraordinarios
from .maestros import cargar
from .preauditoria import PAQUETE, auditar, escribir_json
from .reportes import BASE, CONSOLIDADO, DEFINICIONES, INFORME, REPORTE, excel_consolidado, excel_reportes, matriz, porcentaje


def huella(ruta):
    return sha256(ruta.read_bytes()).hexdigest()


def verificar_resultados(maestro, registros, r, destino):
    assert len(maestro) == len({q['DXQ'] for q in maestro}) == 2378
    assert len({a['Registro'] for a in registros}) == len(registros)
    hay_antecedente = {a['DXQ'] for a in registros if a.get('DXQ') and a['Clase'] != PENDIENTE}
    for q in maestro:
        if q['Respuesta'] in (MANUAL, INSUF):
            assert q['Localizadores'] and (q['Alertas'] or q['DXQ'] in hay_antecedente), q['DXQ']
    assert all(not a.get('DXQ') for a in registros if a['Eje'] == EXTRA)
    assert r[0][-1][1:4] == r[1][-1][1:4]
    assert r[2][-1][1:5] == r[3][-1][1:5]
    assert r[0][-1][2] == r[2][-1][1] == sum(r[2][-1][2:5])
    assert len(r[4]) == len({r[:3] for r in r[4]})
    assert len(r[5]) == len({r[:4] for r in r[5]})
    for archivo in (CONSOLIDADO, BASE, REPORTE):
        libro = load_workbook(destino / archivo, read_only=True, data_only=True)
        try:
            if archivo == CONSOLIDADO:
                assert libro['Consultas'].max_row == 2379
                assert libro['Emisión física'].max_row == 3008
                assert libro['Unidades auditadas'].max_row == 2228
            elif archivo == REPORTE:
                assert libro.sheetnames == [f'R{i}' for i in range(1, 7)] + ['Datos auxiliares']
                assert libro['Datos auxiliares'].sheet_state == 'hidden'
                for i, (t, h) in enumerate(DEFINICIONES):
                    s = libro[f'R{i+1}']
                    assert s['A1'].value == t and s.max_column == len(h)
                    assert tuple(c.value for c in s[4]) == h
                    vistas = list(s.iter_rows(min_row=5, values_only=True))
                    assert len(vistas) == len(r[i])
                    assert all(a == b or isinstance(a, float) and abs(a - b) < 1e-12
                               for fila_a, fila_b in zip(vistas, r[i]) for a, b in zip(fila_a, fila_b))
            else:
                assert 'Consolidado' in libro.sheetnames
        finally:
            libro.close()


def tabla_markdown(encabezados, filas):
    def celda(v):
        if isinstance(v, float):
            return f'{v:.1%}'.replace('.', ',')
        return str(v).replace('|', '\\|').replace('\n', ' ')
    return '\n'.join(['| ' + ' | '.join(encabezados) + ' |',
                      '| ' + ' | '.join('---' for _ in encabezados) + ' |',
                      *['| ' + ' | '.join(celda(v) for v in fila) + ' |' for fila in filas]])


def informe(destino, resultados, resumen, maestro, registros, excepciones, puente, integridad, base, paquete,
            inventario, cruces, anotaciones, recepcion, codigo, rutas, lista_pendientes):
    respondidas, auto, manual, insuf = resultados[2][-1][1:5]
    def fmt_porcentaje(n, d):
        p = porcentaje(n, d)
        return f'{p:.1%}'.replace('.', ',') if isinstance(p, float) else p
    pendientes_documentales = sum(q['Pendiente documental'] and q['Respuesta'] == PENDIENTE for q in maestro)
    estados = Counter(q['Modo de consolidación'] for q in maestro)
    lineas = [
        '# Informe de resultados Hito 1',
        '',
        f"Evento EAF 089-2025, interrupción 2451. Ejecución {datetime.now(ZoneInfo('America/Santiago')).isoformat(timespec='seconds')}.",
        f'Código {codigo}. Diagnóstico H1 pendiente de revisión independiente y de aprobación técnica.',
        '',
        f'Recepción acreditada en **{respondidas} de 2.378** consultas de **{len({q["Distribuidora"] for q in maestro if q["Respuesta"] != PENDIENTE})} de 20** distribuidoras. '
        f'Automático potencial **{auto}** ({fmt_porcentaje(auto, respondidas)} de respondidas y {fmt_porcentaje(auto, 2378)} del universo), '
        f'manual **{manual}** e insuficiente **{insuf}**.',
        f'El motor puede consolidar informáticamente **{estados["Automática"]}** consultas con pronunciamiento. '
        f'**{pendientes_documentales}** pendientes tienen evidencia documental o identidad por conciliar. '
        'Ninguna modificación de cálculo fue aplicada en H1.',
        '',
        '## Entradas y cobertura',
        '',
        f'- Base operativa con 7.656 filas del evento. SHA-256 `{huella(base)}`. La huella difiere del oficial histórico del paquete (`c34e8905…`). '
        'Las asociaciones se cotejaron por atributos y roles en la copia efectiva.',
        f'- Paquete de auditoría SHA-256 `{huella(paquete)}`. Conserva 2.227 DXI, 2.378 DXQ, 3.007 DXR y 82 alcances G2 fuera del denominador.',
        f'- {cruces} de 44 Excel emitidos cotejados por hash. Se conservaron instrucciones, validaciones y localizadores por hoja.',
        f'- Recepción física {resumen["por grupo"].get("03_respuestas_recibidas", {})}. Expansión segura {resumen["por grupo expandido"].get("03_respuestas_recibidas", {})}. '
        f'Lectura de {resumen["libros por grupo"].get("03_respuestas_recibidas", 0)} binarios Excel y {resumen["pdf por grupo"].get("03_respuestas_recibidas", 0)} PDF únicos de recepción.',
        f'- Procedencias múltiples conservadas en {len(resumen["grupos con múltiples procedencias"])} grupos de hash. '
        f'Empresas con antecedentes de recepción {len(recepcion & {q["Distribuidora"] for q in maestro})} de 20.',
        f'- Extracción de páginas de emisión y recepción {resumen["páginas según extracción"]}. '
        'La hoja «Inventario documental» conserva el texto, la procedencia y la página. Las anotaciones son adjudicaciones puntuales.',
        f'- Inventario detallado de {len(inventario)} entradas con SHA-256 en el consolidado. Los adjuntos se identifican mediante `!/`.',
        '',
        '## Seis reportes',
        '',
    ]
    for i, ((nombre, encabezados), filas) in enumerate(zip(DEFINICIONES, resultados), 1):
        lineas.extend([f'### R{i} — {nombre}', '', tabla_markdown(encabezados, filas), ''])
    lineas.extend([
        'R1–R4 usan DXQ únicos. R5 cuenta consultas únicas por alerta y, en Información extraordinaria, registros independientes. '
        'R6 cuenta registros de afectación por campo y tipo de cliente. Los porcentajes con denominador cero se muestran como NO APLICA.',
        '',
        '## Cotejos y casuísticas',
        '',
        f'- {len(registros)} renglones conservados, incluidos retornos precargados y extraordinarios. '
        f'{len(excepciones)} localizadores en la bandeja de excepciones técnicas. El maestro histórico conserva las reservas adicionales.',
        '- CGE A1. El cotejo separa las justificaciones fuera del selector y las afectaciones nuevas. El paño 1172, San Martín, '
        'conserva «COMUNA A» como valor recibido y como brecha de comuna real en la respuesta RE.',
        '- CGE A2 G3. Las Rosas conserva Maule y Villa Alegre como dos DXQ y el puente conserva el BO anterior como contexto.',
        '- CEC A1. El BR de las filas de los paños 16699 y 16700 acredita el origen del alcance 16701 cuando lo identifica literalmente. '
        'Se conserva aparte el contexto de la barra 1450.',
        '- CGE A3. Se usaron encabezados para cotejar el desplazamiento de la columna inicial vacía. '
        'Los 45 pares del maestro conservan ambos candidatos y se excluyen de asociaciones individuales inferidas.',
        '- Enel A4. Barra 1121, con justificación en los selectores RE y LD, permanece como candidato de cierre administrativo en H2.',
        '- Enel V4, EEC Colina y entrega extraordinaria de Socoepa se mantienen fuera de R1–R4.',
        '',
        tabla_markdown(('Documento', 'Pág.', 'Alcance / dato', 'Acción'), [
            (a['archivo'], a['pagina'], a.get('dato', a['cita']), a['acción']) for a in anotaciones
        ]),
        '',
        'El informe concilia denominadores con los controles auditados. El prototipo exploratorio no se usó para fijar resultados de recepción ni de procesabilidad.',
        '',
        '## Base identificada y verificación',
        '',
        f'Se conservaron de forma binaria {integridad["componentes intactos"]} componentes del XLSX. '
        f'En `{integridad["parte"]}` quedaron intactos valores, fórmulas y cachés originales, verificados al retirar las nuevas celdas y revertir la dimensión. '
        f'Se añadieron {integridad["celdas agregadas"]} celdas de encabezado/identificación en {integridad["columnas"]}. '
        'Cuando una fila tiene varios IDs en una columna, se ordenan y separan con ` | `.',
        '',
        tabla_markdown(('Eje auditado', 'Relaciones materializadas', 'Filas únicas'), [
            (e, sum(r['eje'] == e and r['materializado'] for r in puente),
             len({r['fila verificada'] for r in puente if r['eje'] == e and r['materializado']})) for e in '123'
        ]),
        '',
        'Se reabrieron los tres XLSX con OpenPyXL. Se comprobaron los encabezados y las cifras guardadas de los seis reportes, '
        'los denominadores, la identidad de emisión, los estados con evidencia localizable y la exclusión de los casos extraordinarios.',
        '',
        '## Límites y decisiones para H2',
        '',
        '- Revisar alcance y suficiencia de las filas sin enlace, los casos A3 ambiguos y las discrepancias de expediente. '
        'Las cuatro páginas que requirieron OCR fueron revisadas visualmente en este corte; '
        'cualquier página de una entrega futura sin anotación queda pendiente.',
        '- Validar la pertinencia de respaldos y maniobras, casos de recuperación parcial, cambios de disponibilidad y horas, '
        'y las posibles diferencias pequeñas antes de aplicar criterios H2.',
        '- Conciliar consumos nuevos y versiones de entregas. La versión V3 referida por Enel no está en el corte operativo identificado.',
        '- Evaluar en H2 actualizaciones de BO/BP/BQ/BR, correspondencias de punto/balance y acreditación de nuevas filas. '
        'La edición de fórmulas y el recálculo quedan fuera de H1.',
        '',
        '- El informe EAF independiente y Enel V3 no se localizaron como archivos en el corte. '
        'El evento se verificó en el Consolidado, los maestros y los documentos disponibles. '
        'El extracto de EAF citado por Codiner quedó documentado sin sustituir la fuente completa.',
        *lista_pendientes,
        '',
        '## Repetición y manifiesto de salida',
        '',
        '`python -m hito1.ejecutar --datos /ruta/datos --salida /ruta/salida`. '
        'La aplicación acepta un archivo JSON adicional de anotaciones por documento, página y consulta. '
        'Los archivos de entrada se leen en modo de solo lectura y los productos se escriben fuera de la carpeta de antecedentes.',
        '',
    ])
    for nombre in (CONSOLIDADO, BASE, REPORTE):
        link = rutas.get(nombre) or f'<{quote(nombre)}>'
        lineas.append(f'- {nombre}. SHA-256 `{huella(destino / nombre)}`. [Abrir archivo]({link})')
    lineas.append('')
    (destino / INFORME).write_text('\n'.join(lineas), encoding='utf-8')


def ejecutar(datos, destino, evidencia, ocr='eng', anotaciones=None, codigo=None, enlaces=None):
    if not datos.is_dir() or destino.resolve().is_relative_to(datos.resolve()) or evidencia.resolve().is_relative_to(datos.resolve()):
        raise ValueError('La salida debe estar fuera de los antecedentes y los datos deben existir')
    destino.mkdir(parents=True, exist_ok=True)
    resumen = auditar(datos, evidencia, ocr)
    paquetes = list(datos.rglob(PAQUETE))
    if len(paquetes) != 1:
        raise ValueError(f'Se requiere un solo {PAQUETE}. La preauditoría permanece en {evidencia}')
    paquete = paquetes[0]
    tablas, unidades, consultas, renglones, ambiguas, _ = cargar(paquete.read_bytes())
    cargar_json = lambda nombre: json.loads((evidencia / nombre).read_text(encoding='utf-8'))
    libros, cotejos, documentos = map(cargar_json, ('libros.json', 'cotejo.xlsx.json', 'documentos.json'))
    base, = sorted((datos / '01_base_calculo').glob('Anexo 1_Planilla de Recálculo_SEC.xlsx'))
    catalogo = json.loads(Path(__file__).with_name('anotaciones.json').read_text(encoding='utf-8'))
    if anotaciones:
        catalogo.extend(json.loads(anotaciones.read_text(encoding='utf-8')))
    claves = {(r['oficio'], r['archivo']): r['SHA-256'] for r in (
        {'oficio': Path(a).parts[1].rsplit(' - ', 1)[-1], 'archivo': Path(a).name, 'SHA-256': l['SHA-256']}
        for l in libros if l['grupo'].startswith('02_') for a in l['archivos']
    )}
    cruces = sum(claves.get((r['oficio'], r['archivo_emitido'])) == r['sha256_emitido'] for r in tablas['08'])
    if cruces != 44:
        raise ValueError(f'Coinciden {cruces} de 44 originales con sus huellas auditadas')
    puente, mapa = verificar_puente(base, tablas['03'], consultas, unidades, renglones, libros, datos)
    comunas_base = defaultdict(set)
    for relación in puente:
        if relación['materializado'] and relación['eje'] == '2' and relación['Comuna base']:
            comunas_base[relación['id_consulta']].add(normalizar(relación['Comuna base']))
    maestro, registros, campos, excepciones = consolidar(
        consultas, renglones, unidades, ambiguas, libros, cotejos, documentos, catalogo, comunas_base,
    )
    with (evidencia / 'inventario.csv').open(encoding='utf-8-sig', newline='') as f:
        inventario = list(csv.DictReader(f, delimiter=';'))
    concordancia_extra = cotejar_extraordinarios(base, registros, libros)
    integridad = editar_copia(base, destino / BASE, mapa)
    reuc = next(iter(sorted(datos.glob('04_antecedentes_complementarios/Reporte_SEC_*.xlsx'))), None)
    empresas = cotejar_reuc(reuc, consultas, libros)
    excel_consolidado(destino / CONSOLIDADO, maestro, registros, campos, puente, tablas['05'],
                     [*resumen['excepciones'], *excepciones], documentos, catalogo, inventario, renglones, unidades, libros, empresas)
    excel_reportes(destino / REPORTE, maestro, registros)
    r = matriz(maestro, registros)
    verificar_resultados(maestro, registros, r, destino)
    escribir_json(evidencia / 'diagnostico.json', {'maestro': maestro, 'registros': registros,
                  'destinatarios': resumen['destinatarios']})
    if not codigo:
        codigo = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip() or 'indicar commit del motor'
    recepcion = {q['Distribuidora'] for q in maestro if q['Respuesta'] != PENDIENTE or q['Pendiente documental']}
    informe(destino, r, resumen, maestro, registros, excepciones, puente, integridad, base, paquete,
            inventario, cruces, catalogo, recepcion, codigo, enlaces or {},
            [f'- REUC: {sum(e["Cotejo REUC"] == "Coincidencia textual" for e in empresas)} coincidencias exactas '
             'por nombre o razón social. Las demás quedan indicadas en la hoja Identidad de empresas.',
             '', tabla_markdown(('Anexo extraordinario', 'Cotejo con la base', 'Registros'), concordancia_extra)])
    return maestro, registros, r


def cli():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--datos', required=True, type=Path)
    p.add_argument('--salida', required=True, type=Path)
    p.add_argument('--evidencia', type=Path)
    p.add_argument('--ocr', default='eng')
    p.add_argument('--anotaciones', type=Path)
    p.add_argument('--codigo')
    args = p.parse_args()
    maestro, _, r = ejecutar(args.datos, args.salida, args.evidencia or args.salida / 'evidencia', args.ocr,
                             args.anotaciones, args.codigo)
    print(f'{len(maestro)} consultas. {r[2][-1]}. Productos en {args.salida}')


if __name__ == '__main__':
    cli()
