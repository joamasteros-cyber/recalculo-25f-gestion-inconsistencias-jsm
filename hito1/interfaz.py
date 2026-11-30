"""Aplicación Streamlit local para ejecutar y revisar el Hito 1."""

import json
import os
from pathlib import Path

import pandas as pd
import streamlit as st

from hito1.diagnostico import AUTO, INSUF, MANUAL, PENDIENTE
from hito1.ejecutar import PAQUETE_TECNICO, ejecutar
from hito1.operativos import MAESTRO
from hito1.sensibilidad import SENSIBILIDAD
from hito1.reportes import BASE, CONSOLIDADO, DEFINICIONES, INFORME, REPORTE, matriz, porcentaje


def vista_porcentaje(valor):
    return f'{valor*100:.1f}'.rstrip('0').rstrip('.').replace('.', ',') + '%' if isinstance(valor, float) else valor


def main():
    st.set_page_config(page_title='Respuestas Dx · 25-F', layout='wide')
    st.title('Estado de respuestas Dx · 25-F')
    with st.sidebar:
        st.header('Procesamiento')
        fuente = st.text_input('Carpeta de antecedentes', value=os.getenv('HITO1_DATOS', ''))
        destino = st.text_input('Carpeta de resultados', value=os.getenv('HITO1_SALIDA', ''))
        anotaciones = st.text_input('Archivo adicional de anotaciones (opcional)')
        referencia = st.text_input('Consolidado V1 para comparar (opcional)')
        if st.button('Ejecutar Hito 1', type='primary', disabled=not (fuente and destino)):
            try:
                with st.spinner('Procesando antecedentes'):
                    ejecutar(Path(fuente), Path(destino), Path(destino) / 'evidencia',
                             anotaciones=Path(anotaciones) if anotaciones else None,
                             referencia_v1=Path(referencia) if referencia else None)
            except (OSError, ValueError) as error:
                st.error(str(error))
            else:
                st.success('Verificación completada')
        evidencia = Path(destino) / 'evidencia' / 'diagnostico.json' if destino else None
    if not evidencia or not evidencia.is_file():
        st.info('Selecciona las carpetas para procesar o abrir una ejecución existente.')
        return

    diagnostico = json.loads(evidencia.read_text(encoding='utf-8'))
    maestro, registros = diagnostico['maestro'], diagnostico['registros']
    filtro_d, filtro_e = st.columns(2)
    distribuidoras = sorted({r['Distribuidora'] for r in maestro + registros})
    ejes = sorted({r['Eje'] for r in maestro + registros})
    d = filtro_d.selectbox('Distribuidora', ['Todas', *distribuidoras])
    e = filtro_e.selectbox('Eje', ['Todos', *ejes])
    distribuidora = None if d == 'Todas' else d
    eje = None if e == 'Todos' else e
    m = [q for q in maestro if distribuidora in (None, q['Distribuidora']) and eje in (None, q['Eje'])]
    empresas = {q['Distribuidora'] for q in m if q['Respuesta'] != PENDIENTE}
    r = matriz(maestro, registros, distribuidora, eje)
    respondidas, auto, manual, insuf = r[2][-1][1:5]
    k = st.columns(5)
    k[0].metric('Empresas respondentes', f'{len(empresas)} de {len({q["Distribuidora"] for q in m})}')
    k[1].metric('Consultas respondidas', vista_porcentaje(porcentaje(respondidas, len(m))))
    k[2].metric(AUTO, vista_porcentaje(porcentaje(auto, respondidas)))
    k[3].metric(MANUAL, vista_porcentaje(porcentaje(manual, respondidas)))
    k[4].metric(INSUF, vista_porcentaje(porcentaje(insuf, respondidas)))
    st.caption('Denominador de procesabilidad: consultas con pronunciamiento acreditado. '
               'La recepción de antecedentes por empresa se registra en el informe.')

    nombres = [i[0] for i in DEFINICIONES]
    seleccionado = st.segmented_control('Reporte', nombres, default=nombres[2], label_visibility='collapsed')
    if seleccionado:
        i = nombres.index(seleccionado)
        encabezados = DEFINICIONES[i][1]
        filas = r[i]
        if i < 4:
            filas = [(*f[:-1], vista_porcentaje(f[-1])) for f in filas]
        cuadro = pd.DataFrame(filas, columns=encabezados)
        st.dataframe(cuadro, hide_index=True, width='stretch')
    with st.expander('Consultar detalle'):
        niveles = ['Consultas', 'Alertas', 'Brechas']
        nivel = st.radio('Detalle', niveles, horizontal=True)
        cols = ['Distribuidora', 'Eje', 'Consulta', 'Respuesta', 'Localizadores', 'Alertas']
        if nivel == 'Consultas':
            estado = st.selectbox('Respuesta', ['Todas', AUTO, MANUAL, INSUF, PENDIENTE])
            filas = [{c: q[c] for c in cols} for q in m if estado in ('Todas', q['Respuesta'])]
        elif nivel == 'Alertas':
            filas = [{'Distribuidora': q['Distribuidora'], 'Eje': q['Eje'], 'Alerta': a,
                      'Consulta': q['Consulta'], 'Localizadores': q['Localizadores']}
                     for q in m for a in q['Alertas']]
            filas.extend({'Distribuidora': x['Distribuidora'], 'Eje': x['Eje'], 'Alerta': a,
                          'Localizadores': f"{x['Archivo']} › {x['Hoja']}!{x['Fila']}"}
                         for x in registros if x['Eje'] == 'Información extraordinaria'
                         and distribuidora in (None, x['Distribuidora']) and eje in (None, x['Eje'])
                         for a in x['Alertas'])
        else:
            filas = [{'Distribuidora': x['Distribuidora'], 'Eje': x['Eje'], 'Tipo cliente': x['Tipo cliente'],
                      'Campo faltante': campo, 'Localizador': f"{x['Archivo']} › {x['Hoja']}!{x['Fila']}"}
                     for x in registros if x['Afectación real'] and distribuidora in (None, x['Distribuidora'])
                     and eje in (None, x['Eje']) for campo in x['Brechas']]
        st.dataframe(pd.DataFrame(filas), hide_index=True, width='stretch')
    with st.expander('Descargar productos'):
        for nombre in (CONSOLIDADO, BASE, MAESTRO, REPORTE, SENSIBILIDAD, INFORME, PAQUETE_TECNICO):
            ruta = Path(destino) / nombre
            if ruta.is_file():
                mime = {'md':'text/markdown', 'zip':'application/zip'}.get(ruta.suffix[1:], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                st.download_button(nombre, ruta.read_bytes(), file_name=nombre, mime=mime)


if __name__ == '__main__':
    main()
