"""Extracción de evidencia documental con procedencia por página."""

from io import BytesIO
import subprocess

import fitz


def extraer_pdf(datos, ocr='eng'):
    paginas = []
    with fitz.open(stream=BytesIO(datos), filetype='pdf') as documento:
        for i, pagina in enumerate(documento, 1):
            texto = pagina.get_text(sort=True).strip()
            modo = 'Texto PDF'
            if sum(c.isalpha() for c in texto) < 35:
                modo = 'OCR pendiente de revisión visual'
                if ocr:
                    try:
                        pixeles = pagina.get_pixmap(dpi=160, alpha=False)
                        resultado = subprocess.run(
                            ['tesseract', 'stdin', 'stdout', '-l', ocr],
                            input=pixeles.tobytes('png'), capture_output=True, timeout=40, check=True,
                        )
                        lectura = resultado.stdout.decode('utf-8', errors='replace').strip()
                        if lectura:
                            texto = lectura
                    except (OSError, subprocess.SubprocessError):
                        modo = 'OCR no disponible'
                else:
                    modo = 'OCR no ejecutado'
            paginas.append({'pagina': i, 'lectura': modo, 'texto': texto})
    return paginas
