"""Preauditoría reproducible de las fuentes de Hito 1 antes del maestro auditado."""

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from zipfile import BadZipFile
from xml.etree.ElementTree import ParseError

from openpyxl.utils.exceptions import InvalidFileException

from .documentos import extraer_pdf
from .formularios import alcance, cotejar, empresa, leer, normalizar
from .inventario import agrupar_por_hash, inventariar


EMISION = '02_formularios_enviados'
RECEPCION = '03_respuestas_recibidas'
PAQUETE = '01 Unidades inconsistentes.zip'


def escribir_json(ruta, objeto):
    ruta.write_text(json.dumps(objeto, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf-8')


def auditar(datos, salida, ocr='eng', excluir=()):
    salida.mkdir(parents=True, exist_ok=True)
    fuentes, excepciones = inventariar(datos, excluir)
    binarios = agrupar_por_hash(fuentes)
    destinatarios = set()
    emitidos = defaultdict(list)
    manifiesto = []
    libros, documentos, cotejos = [], [], []
    for f in fuentes:
        manifiesto.append({
            'archivo': f.localizador, 'grupo': f.grupo, 'extensión': f.extension,
            'bytes': len(f.datos), 'SHA-256': f.hash, 'en ZIP': '!/' in f.localizador,
        })

    for grupo in (EMISION, RECEPCION):
        for huella, copias in sorted(binarios.items()):
            aplica = [f for f in copias if f.grupo == grupo]
            if not aplica:
                continue
            fuente = aplica[0]
            ubicaciones = [f.localizador for f in aplica]
            if fuente.extension == '.pdf':
                try:
                    paginas = extraer_pdf(fuente.datos, ocr=ocr)
                except (OSError, RuntimeError, ValueError) as exc:
                    excepciones.append((fuente.localizador, f'PDF ilegible ({type(exc).__name__})'))
                    continue
                documentos.append({
                    'SHA-256': huella, 'grupo': grupo, 'archivos': ubicaciones, 'paginas': paginas,
                    'adjudicación': 'Pendiente de pertinencia por consulta' if grupo == RECEPCION else 'Emisión',
                })
            if fuente.extension not in ('.xlsx', '.xlsm'):
                continue
            try:
                hojas, catalogos = leer(fuente)
            except (ValueError, OSError, KeyError, InvalidFileException, BadZipFile, ParseError) as exc:
                excepciones.append((fuente.localizador, f'Excel ilegible ({type(exc).__name__})'))
                continue
            libro = {'SHA-256': huella, 'grupo': grupo, 'archivos': ubicaciones,
                     'hojas': hojas, 'validaciones': catalogos}
            libros.append(libro)
            if grupo == EMISION:
                for copia in aplica:
                    destinatarios.add(empresa(copia, True))
                    emitidos[empresa(copia, True), alcance(copia.localizador)].append((copia.localizador, hojas))
                continue
            opciones = set()
            empresas = []
            for copia in aplica:
                nombre = empresa(copia)
                empresas.append(nombre)
                identificado = alcance(copia.localizador)
                if identificado:
                    opciones.add((nombre, identificado))
            candidatos = [(anexo, ruta, emitidas)
                          for nombre, anexo in sorted(opciones)
                          for ruta, emitidas in emitidos.get((nombre, anexo), [])]
            resultado = {'archivos': ubicaciones, 'SHA-256': huella, 'empresas': sorted(set(empresas)),
                         'candidatos_de_libro': [ruta for _, ruta, _ in candidatos], 'hojas': {}}
            if len(candidatos) != 1:
                resultado['estado'] = 'Libro sin correspondencia única con la emisión'
                cotejos.append(resultado)
                continue

            anexo, ruta, emitidas = candidatos[0]
            resultado['estado'] = 'Libro candidato por canal, empresa y tipo de anexo'
            resultado['anexo'] = anexo
            recibidas_por_tipo = defaultdict(list)
            for nombre, hoja in hojas.items():
                if hoja['tipo']:
                    recibidas_por_tipo[hoja['tipo']].append((nombre, hoja))
            for nombre, emitida in emitidas.items():
                tipo = emitida['tipo']
                if not tipo:
                    continue
                recibidas = recibidas_por_tipo.pop(tipo, [])
                if len(recibidas) != 1:
                    resultado['hojas'][nombre] = {
                        'alertas': ['Hoja original ausente o con varios candidatos'],
                        'candidatos': [nombre for nombre, _ in recibidas],
                    }
                    continue
                nombre_recibida, hoja = recibidas[0]
                resultado['hojas'][nombre] = {'hoja recibida': nombre_recibida, **cotejar(emitida, hoja, anexo)}
            resultado['hojas adicionales'] = [
                nombre for nombre, hoja in hojas.items()
                if nombre not in emitidas and normalizar(nombre) not in ('instrucciones', 'config')
            ]
            cotejos.append(resultado)

    paquete = [f.localizador for f in fuentes if Path(f.localizador).name == PAQUETE]
    resumen = {
        'excluidos': [r for r in sorted(excluir) if (datos / r).is_file()],
        'archivos': len(fuentes), 'binarios únicos': len(binarios),
        'por grupo': {g: dict(Counter(f.extension for f in fuentes if f.grupo == g and '!/' not in f.localizador))
                      for g in sorted({f.grupo for f in fuentes})},
        'por grupo expandido': {g: dict(Counter(f.extension for f in fuentes if f.grupo == g))
                               for g in sorted({f.grupo for f in fuentes})},
        'libros por grupo': dict(Counter(l['grupo'] for l in libros)),
        'pdf por grupo': dict(Counter(d['grupo'] for d in documentos)),
        'destinatarios': sorted(destinatarios),
        'páginas según extracción': dict(Counter(p['lectura'] for d in documentos for p in d['paginas'])),
        'cotejos por estado': dict(Counter(c['estado'] for c in cotejos)),
        'renglones cotejados por estado': dict(Counter(
            f['estado'] for c in cotejos for h in c['hojas'].values() for f in h.get('filas', [])
        )),
        'grupos con múltiples procedencias': [[f.localizador for f in archivos] for archivos in binarios.values()
                                               if len(archivos) > 1],
        'excepciones': excepciones, 'paquete auditado localizado': paquete,
    }
    if not paquete:
        resumen['bloqueo'] = f'Falta {PAQUETE}; sin maestro DXI/DXQ/DXR, derivados oficiales bloqueados'
    with (salida / 'inventario.csv').open('w', encoding='utf-8-sig', newline='') as handle:
        escritor = csv.DictWriter(handle, ['archivo', 'grupo', 'extensión', 'bytes', 'SHA-256', 'en ZIP'],
                                  delimiter=';')
        escritor.writeheader()
        escritor.writerows(manifiesto)
    for nombre, objeto in (
        ('preauditoria.json', resumen), ('libros.json', libros), ('documentos.json', documentos),
        ('cotejo.xlsx.json', cotejos),
    ):
        escribir_json(salida / nombre, objeto)
    return resumen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--datos', type=Path, required=True, help='Carpeta local con el árbol operativo datos/')
    parser.add_argument('--salida', type=Path, required=True, help='Directorio separado para los resultados')
    parser.add_argument('--ocr', default='eng', help='Idioma instalado de Tesseract o cadena vacía para desactivar')
    args = parser.parse_args()
    if not args.datos.is_dir() or args.salida.resolve().is_relative_to(args.datos.resolve()):
        parser.error('Seleccione una carpeta de datos existente y una salida fuera de los antecedentes.')
    resumen = auditar(args.datos, args.salida, args.ocr)
    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
