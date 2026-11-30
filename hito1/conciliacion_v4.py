"""Acreditación puntual de correspondencias editadas y reservas de V4."""

from .formularios import normalizar, valor


EXCLUIDO = '03_respuestas_recibidas/Cartas/Enel/Anexo_EAF089-2025.V4.xlsx'


def candidatos_editados(tipo, eje, ruta, d, emitidos, indice, identidad, fecha):
    """Las equivalencias probadas se limitan al formulario, sus anclas y el cambio observado."""
    caso = ruta.rsplit('/', 1)[-1]
    motivo = ''
    candidatos = []
    for r in emitidos:
        f = indice[int(r['fila'])]
        igual = lambda *cols: all(identidad(valor(f, i)) == identidad(d(i)) for i in cols)
        if (eje == '1' and tipo == 'RE' and caso == 'CGE_Alimentadores Resp.CGE.xlsx'
                and igual(0, 1, 2, 3, 24)
                and normalizar(d(4)) in ('inca de oro', 'geronimo mendez')):
            if identidad(d(2)) == '2476' and normalizar(d(16)) == normalizar(valor(f, 16)):
                motivo = 'Inca de Oro: barra, paño, nombres eléctricos, razón social y disponibilidad cotejados'
            elif identidad(d(2)) == '26657' and normalizar(d(15)) == normalizar(valor(f, 16)) and igual(24):
                motivo = 'Gerónimo Méndez: barra, paño, nombres eléctricos y disponibilidad coinciden; razón social desplazada'
            else:
                continue
        elif tipo == 'G1' and igual(1, 2, 3, 4, 5, 6, 7, 8):
            nombre_original, recibido = valor(f, 9), d(9)
            if (caso == 'Anexo_Luzparral_Comunas.xlsx'
                    and normalizar(nombre_original) == normalizar(recibido) == 'niquen'):
                motivo = 'Ñiquén: variante ortográfica con la ficha y la empresa completas'
            elif (caso == 'Enel_Distribucion_Comunas.xlsx' and normalizar(nombre_original) == '11septiembre'
                  and fecha(recibido) and (fecha(recibido).month, fecha(recibido).day) == (9, 11)):
                motivo = 'Enel 11SEPTIEMBRE: nombre convertido a fecha; evento, empresa, subestación, barra y paño iguales'
            elif (caso == 'CEC_Comunas.xlsx' and normalizar(nombre_original) == 'la obra zapallar'
                  and normalizar(recibido) == 'zapallar'):
                motivo = 'CEC Zapallar: nombre abreviado de ficha compuesta; evento, empresa, subestación, barra y paño iguales'
            else:
                continue
        else:
            continue
        candidatos.append(r)
    if len({r['id_consulta'] for r in candidatos}) != 1:
        return [], ''
    return candidatos, motivo
