"""Inventario de binarios y lectura de adjuntos sin extraer ZIP al disco."""

from collections import defaultdict
from dataclasses import dataclass
from functools import cached_property
from hashlib import sha256
from io import BytesIO
from pathlib import PurePosixPath, PureWindowsPath
from zipfile import BadZipFile, ZipFile


@dataclass
class Fuente:
    localizador: str
    grupo: str
    extension: str
    datos: bytes

    @cached_property
    def hash(self):
        return sha256(self.datos).hexdigest()


def miembros_zip(datos, max_miembro=32 * 1024**2, max_total=128 * 1024**2):
    """Devuelve adjuntos y anomalías. Nunca usa rutas del ZIP en el disco."""
    adjuntos, errores = [], []
    try:
        with ZipFile(BytesIO(datos)) as libro:
            total = 0
            for entrada in libro.infolist():
                if entrada.is_dir():
                    continue
                nombre = entrada.filename
                ruta = PurePosixPath(nombre)
                if (ruta.is_absolute() or PureWindowsPath(nombre).drive
                        or '..' in ruta.parts or '\\' in nombre):
                    errores.append((nombre, 'Ruta insegura en ZIP'))
                    continue
                if entrada.file_size > max_miembro or total + entrada.file_size > max_total:
                    errores.append((nombre, 'Límite de descompresión del ZIP'))
                    continue
                total += entrada.file_size
                try:
                    adjuntos.append((nombre, libro.read(entrada)))
                except (ValueError, RuntimeError, OSError, BadZipFile, NotImplementedError) as exc:
                    errores.append((nombre, f'Adjunto ilegible ({type(exc).__name__})'))
    except (OSError, BadZipFile) as exc:
        errores.append(('', f'ZIP ilegible ({type(exc).__name__})'))
    return adjuntos, errores


def inventariar(raiz, excluir=()):
    fuentes, excepciones = [], []
    for ruta in sorted(raiz.rglob('*')):
        if not ruta.is_file() or ruta.is_symlink() or ruta.name.startswith(('~$', '.')):
            continue
        relativa = ruta.relative_to(raiz)
        if relativa.as_posix() in excluir:
            continue
        grupo = relativa.parts[0]
        try:
            datos = ruta.read_bytes()
        except OSError as exc:
            excepciones.append((relativa.as_posix(), f'Archivo ilegible ({type(exc).__name__})'))
            continue
        extension = ruta.suffix.casefold()
        fuentes.append(Fuente(relativa.as_posix(), grupo, extension, datos))
        if extension != '.zip':
            continue
        adjuntos, errores = miembros_zip(datos)
        for nombre, error in errores:
            excepciones.append((f'{relativa}!/{nombre}', error))
        for nombre, adjunto in adjuntos:
            fuentes.append(Fuente(
                f'{relativa}!/{nombre}', grupo, PurePosixPath(nombre).suffix.casefold(), adjunto
            ))
    return fuentes, excepciones


def agrupar_por_hash(fuentes):
    grupos = defaultdict(list)
    for fuente in fuentes:
        grupos[fuente.hash].append(fuente)
    return grupos
