"""Ejecuta el Hito 1 V5 y genera sus productos y evidencias."""

import argparse
from collections import defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

from .base import editar_copia_v3, materializar_grupos, verificar_puente
from .comparacion import leer_v1, transiciones
from .diagnostico import consolidar, normalizar
from .empresas import cotejar_reuc
from .extraordinarios import cotejar_extraordinarios
from .maestros import cargar
from .identificadores import cargar_ids_v4
from .gestion_v3 import MAESTRO, preparar_gestion, escribir_gestion
from .conciliacion_v4 import EXCLUIDO
from .informe_v4 import abrir_referencia, verificar
from .informe_v5 import escribir as escribir_informe_v5
from .diagnostico_v5 import acreditar, diagnosticar, escribir_comunas, localizar_v4, transiciones_v4
from .consolidado_v4 import escribir_consolidado
from .preauditoria import PAQUETE, auditar, escribir_json
from .reportes import BASE, CONSOLIDADO, REPORTE, excel_reportes, matriz
from .sensibilidad import SENSIBILIDAD, analizar, escribir_sensibilidad


PAQUETE_TECNICO = '06 Paquete técnico Hito 1 V5.zip'
EXCEL = (CONSOLIDADO, BASE, MAESTRO, REPORTE, SENSIBILIDAD)
VERSION = "Hito 1 V5 · 30-11-2026"


def huella(ruta):
    return sha256(ruta.read_bytes()).hexdigest()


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


def comparar_v2(referencia, reporte, sensibilidad):
    if referencia is None:
        return 'El comparativo binario requiere la carpeta de referencia V2.'
    libro = load_workbook(referencia / REPORTE, read_only=True, data_only=True)
    try:
        filas = [list(libro[f'R{i}'].iter_rows(min_row=5,values_only=True)) for i in range(1,7)]
    finally:
        libro.close()
    detalle = load_workbook(referencia / SENSIBILIDAD,read_only=True,data_only=True)
    try:
        s1=list(detalle['S1 Escenarios'].iter_rows(min_row=2,max_row=6,values_only=True))
    finally:
        detalle.close()
    def igual(a,b):
        return len(a)==len(b) and all(
            all(x==y or isinstance(x,float) and isinstance(y,float) and abs(x-y)<1e-12
                for x,y in zip(row_a,row_b)) for row_a,row_b in zip(a,b))
    sin_diferencias = [i for i,(a,b) in enumerate(zip(filas,reporte),1) if igual(a,b)]
    if len(sin_diferencias)==6 and igual(s1,sensibilidad):
        return ('Las cifras de los seis reportes y los cinco escenarios coinciden con los Excel publicados de V2. '
                f'El reporte usado como referencia tiene SHA-256 `{huella(referencia / REPORTE)}`.')
    return f'Coincidencia con V2 en los reportes {sin_diferencias}. Sensibilidad idéntica: {igual(s1,sensibilidad)}. Consultar la conciliación técnica.'


def ejecutar(datos, destino, evidencia, ocr='eng', anotaciones=None, codigo=None, enlaces=None, referencia_v1=None,
             referencia_v2=None, referencia_v3=None, enlaces_fuentes=None, referencia_v4=None, incidencia_v4=None):
    if not datos.is_dir() or destino.resolve().is_relative_to(datos.resolve()) or evidencia.resolve().is_relative_to(datos.resolve()):
        raise ValueError('La salida debe estar fuera de los antecedentes y los datos deben existir')
    if (destino / MAESTRO).exists():
        raise ValueError('El destino contiene un maestro. Usar una carpeta nueva para conservar la gestión humana.')
    destino.mkdir(parents=True, exist_ok=True)
    resumen = auditar(datos, evidencia, ocr, {EXCLUIDO})
    paquetes = list(datos.rglob(PAQUETE))
    if len(paquetes) != 1:
        raise ValueError(f'Se requiere un solo {PAQUETE}; preauditoría en {evidencia}')
    paquete = paquetes[0]
    tablas, unidades, consultas, renglones, ambiguas, controles = cargar(paquete.read_bytes())
    def leer(nombre):
        return json.loads((evidencia / nombre).read_text(encoding='utf-8'))
    libros, cotejos, documentos = map(leer, ('libros.json', 'cotejo.xlsx.json', 'documentos.json'))
    ids, padres, equivalencias = cargar_ids_v4(unidades, consultas, tablas['03'])
    base, = sorted((datos / '01_base_calculo').glob('Anexo 1_Planilla de Recálculo_SEC.xlsx'))
    catalogo = json.loads(Path(__file__).with_name('anotaciones.json').read_text(encoding='utf-8'))
    if anotaciones:
        catalogo.extend(json.loads(anotaciones.read_text(encoding='utf-8')))
    catalogo = [{**a, 'acción':'Conservar la carta y cotejar solo los formularios específicos de Enel'}
                if a['archivo']=='Enel/DE10197-26.pdf' else a for a in catalogo]
    huellas = {(Path(a).parts[1].rsplit(' - ', 1)[-1], Path(a).name): l['SHA-256']
               for l in libros if l['grupo'].startswith('02_') for a in l['archivos']}
    if sum(huellas.get((r['oficio'], r['archivo_emitido'])) == r['sha256_emitido'] for r in tablas['08']) != 44:
        raise ValueError('Divergencias en huellas de emisión')
    puente, mapa = verificar_puente(base, tablas['03'], consultas, unidades, renglones, libros, datos, revisar_alias=True)
    comunas = defaultdict(set)
    for b in puente:
        if b['materializado'] and b['eje'] == '2' and b['Comuna base']:
            comunas[b['id_consulta']].add(normalizar(b['Comuna base']))
    maestro, registros, campos, excepciones = consolidar(
        consultas, renglones, unidades, ambiguas, libros, cotejos, documentos, catalogo, comunas, tablas['07'])
    concordancia = cotejar_extraordinarios(base, registros, libros)
    for b in puente:
        b['ID común'] = ids.get(b['id_inconsistencia'], '')
        b['ID consulta'] = ids.get(b['id_consulta'], '')
    reuc = next(iter(sorted(datos.glob('04_antecedentes_complementarios/Reporte_SEC_*.xlsx'))), None)
    empresas = cotejar_reuc(reuc, consultas, libros)
    por_dxq = {q['DXQ']:q for q in maestro}
    casos, comprobaciones, filas_excel, rastreo, fuera_formato, formulas = escribir_consolidado(
        destino/CONSOLIDADO,datos,libros,cotejos,por_dxq,renglones,registros,ids,padres,catalogo,enlaces_fuentes or {})
    previas, comunales, bloques, suficiencia, por_consulta = diagnosticar(
        maestro,registros,unidades,consultas,puente,base,ids,padres,catalogo)
    materializar_grupos(maestro,puente,mapa)
    acreditacion = acreditar(maestro,puente,consultas,padres,ids)
    integridad = editar_copia_v3(base,destino/BASE,mapa,ids)
    ref_v4, huellas_v4 = localizar_v4(referencia_v4)
    if ref_v4:
        for nombre,rows in [('filas_consolidado.csv',filas_excel),('equivalencias.csv',equivalencias)]:
            assert sha256(csv_datos(rows).encode('utf-8-sig')).hexdigest()==huellas_v4[nombre]['sha256'], nombre
    nuevos = escribir_comunas(destino,comunales)
    gestion = preparar_gestion(unidades,consultas,maestro,registros,padres,ids,renglones,libros,puente,casos)
    navegacion = escribir_gestion(destino/MAESTRO,gestion)
    transiciones5, cambios_dxi, mixtos = transiciones_v4(
        maestro,gestion,previas,ref_v4,ids,padres,por_consulta,renglones)
    reportados = [rr for rr in registros if rr.get('DXQ') or rr.get('Candidatos DXQ')]
    excel_reportes(destino/REPORTE, maestro, reportados)
    r = matriz(maestro, reportados)
    s1, s2, casos_a3, respaldos = analizar(maestro, registros, puente)
    casos_a3 = [{'ID común':sorted(ids[d] for d in padres[a['DXQ']]),
                 'ID consulta':ids[a['DXQ']], **a} for a in casos_a3]
    escribir_sensibilidad(destino/SENSIBILIDAD, s1, s2, casos_a3, respaldos)
    t, _ = transiciones(maestro, leer_v1(referencia_v1))
    ejemplos = verificar(destino,gestion,casos,comprobaciones,ids,padres,puente,integridad,r,fuera_formato,rastreo,s1)
    comparacion = abrir_referencia(referencia_v3, maestro)
    escribir_json(evidencia/'diagnostico.json', {'maestro':maestro,'registros':reportados,
                  'destinatarios':resumen['destinatarios']})
    if not codigo:
        codigo = subprocess.run(['git','rev-parse','HEAD'], capture_output=True, text=True).stdout.strip() or 'sin commit'
    fecha = datetime.now(ZoneInfo('America/Santiago')).isoformat(timespec='seconds')
    metadata = {'versión': VERSION, 'fecha': fecha, 'motor': codigo, 'sha256 base': huella(base),
                'sha256 paquete de emisión': huella(paquete), 'sha256 V1': huella(referencia_v1) if referencia_v1 else '',
                'control': controles, 'cobertura': resumen, 'integridad base': integridad}
    adjuntos = {
        'inventario.csv': evidencia / 'inventario.csv', 'maestro_DXQ.csv': maestro,
        'registros.json': registros, 'campos_originales_y_recibidos.json': campos, 'puente_calculo.csv': puente,
        'navegacion.json': {'maestro por ID':navegacion,'formularios por DXQ':casos,'ejemplos':ejemplos},
        'equivalencias.csv':equivalencias,'gestion_por_inconsistencia.json':gestion,
        'cotejo_plantillas.csv':comprobaciones, 'comparacion_V3.csv':comparacion or [],
        'rastreo_filas_recibidas.csv':rastreo, 'filas_consolidado.csv':filas_excel, 'fuera_de_formato.json':fuera_formato,
        'formulas_traslado.json':formulas, 'exclusiones.json':{'archivos':resumen['excluidos']},
        'comparacion_V2.json':{'resumen':comparar_v2(referencia_v2,r,s1)},
        'transiciones_V4_V5_DXQ.csv':transiciones5,'transiciones_V4_V5_DXI.csv':cambios_dxi,
        'suficiencia.json':suficiencia,'mixtos.json':mixtos,'ejecucion_potencial.csv':acreditacion,
        'comunas_G1_G2_G3.json':comunales,'mecanismos_bloques.json':bloques,
        'incidencia_V4_consolidado.json':incidencia_v4 or [],
        'actuaciones_documentales.json': catalogo, 'documentos.json': documentos,
        'excepciones.json': [*resumen['excepciones'], *excepciones], 'transiciones_v1_v2.csv': t,
        'sensibilidad_A3.csv': casos_a3, 'REUC.csv': empresas, 'cotejo_extraordinarios.json': concordancia,
        'libros_originales_y_recibidos.json': evidencia/'libros.json', 'cotejo_formatos.json': evidencia/'cotejo.xlsx.json',
        **{f'maestros_origen/{id_}.csv': tabla_ for id_, tabla_ in tablas.items()},
    }
    empaquetar(destino/PAQUETE_TECNICO, metadata, adjuntos)
    contexto = {'gestion':gestion,'puente':puente,'reportes':r,'s1':s1,'ejemplos':ejemplos,
                'base':huella(base),'paquete':huella(paquete),'commit':codigo,'fecha':fecha,
                'integridad':integridad,'controles':comprobaciones,'rastreo':rastreo,'excepciones':fuera_formato,
                'equivalencias':equivalencias,'comparacion':comparacion,'acreditación':acreditacion,
                'transiciones':transiciones5,'transiciones DXI':cambios_dxi,'comunas':comunales,
                'bloques':bloques,'suficiencia':suficiencia,'mixtos':mixtos,'incidencia V4':incidencia_v4 or [],
                'navegación':navegacion,'casos':casos}
    escribir_informe_v5(destino,contexto,(*EXCEL,PAQUETE_TECNICO,*nuevos),enlaces or {})
    return maestro, registros, r


def cli():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--datos', required=True, type=Path)
    p.add_argument('--salida', required=True, type=Path)
    p.add_argument('--evidencia', type=Path)
    p.add_argument('--ocr', default='eng')
    p.add_argument('--anotaciones', type=Path)
    p.add_argument('--referencia-v1', type=Path)
    p.add_argument('--referencia-v2', type=Path)
    p.add_argument('--referencia-v3', type=Path)
    p.add_argument('--enlaces-fuentes', type=Path)
    p.add_argument('--referencia-v4', type=Path)
    p.add_argument('--incidencia-v4', type=Path)
    p.add_argument('--codigo')
    args = p.parse_args()
    maestro, _, r = ejecutar(args.datos, args.salida, args.evidencia or args.salida/'evidencia',
                             args.ocr,args.anotaciones,args.codigo,
                             referencia_v1=args.referencia_v1,referencia_v2=args.referencia_v2,
                             referencia_v3=args.referencia_v3,
                             enlaces_fuentes=json.loads(args.enlaces_fuentes.read_text()) if args.enlaces_fuentes else None,
                             referencia_v4=args.referencia_v4,
                             incidencia_v4=json.loads(args.incidencia_v4.read_text()) if args.incidencia_v4 else None)
    print(f'{len(maestro)} consultas. {r[2][-1]}. Productos en {args.salida}')


if __name__ == '__main__':
    cli()
