# Gestión y cierre de inconsistencias del recálculo 25-F

## H2.1 Comunas · Revisión V4 después de auditoría

El corte vigente de desarrollo aplica las decisiones del encargo V4 y conserva el corte V3 en el historial. La 02A, el 03, el libro de consultas y la planilla de propuestas requieren una auditoría de aceptación antes de consolidarse. Para reproducir, extraer los resultados V3 desde el commit `65c38f7` a una ruta separada y usar `python -m hito2.ejecutar_comunas_v4 --h1 … --v3 … --vigente … --datos … --destino … --evidencia …`. El directorio vigente contiene las copias controladas de 02A, 03 y el libro de consultas. Para abrir los vínculos relativos, conservar juntos los cuatro libros V4, el ZIP técnico y el consolidado 01 de H1. [Especificación V4](docs/reglas_negocio/comunas_post_auditoria_v4.md) · [Manifiesto V4](manifiestos/hito2-1-comunas-v4.json)

## Hito 2.1 Comunas · Ejecución en desarrollo

H2.1 utiliza la base aprobada H1 V8.2.1 para materializar comentarios de Comunas en la copia común 02A. El libro de consultas reúne el maestro habitual y los borradores, y el 03 común presenta el resultado por inconsistencia. H2.2 aborda Mecanismos, H2.3 aborda Alimentadores y la integración posterior verifica el efecto sobre el motor oficial. [Reglas V3](docs/reglas_negocio/comunas_tratamiento_automatico.md) · [Continuidad](docs/CONTINUIDAD_NEGOCIO_25F.md)

Desde la raíz del repositorio, instalar `requirements-hito1.txt` y ejecutar:

```sh
python -m hito2.ejecutar_comunas \
  --referencia resultados/hito1-v8-2-1 --datos datos \
  --destino /ruta/a/productos-h21 --evidencia /ruta/a/evidencia-h21
H21_PRODUCTOS=/ruta/a/productos-h21 H21_EVIDENCIA=/ruta/a/evidencia-h21 \
  python -m unittest discover -s tests -p 'test_h21_comunas.py' -v
```

Para correr las regresiones H1 con los binarios históricos, seguir las variables y fuentes fijadas en [la reproducción V8.2.1](docs/reglas_negocio/reglas_v8_2_1.md#reproducción). Para abrir los hipervínculos relativos en Excel, descargar juntos los tres libros del corte y añadir a esa carpeta el [consolidado 01 histórico](https://drive.google.com/file/d/1j3jDuu5z0_4uOYbBGgDPYCJRni5wv3JK/view) y el ZIP técnico del mismo corte H2.1. Las referencias H1 conservan sus rutas. [Fuente operacional de publicaciones](DATOS.md)

## Para continuar el proyecto

Leer primero [AGENTS.md](AGENTS.md) y el [punto de reanudación de la memoria de negocio](docs/CONTINUIDAD_NEGOCIO_25F.md#estado-vigente-y-punto-de-reanudación). El [protocolo de continuidad](docs/PROTOCOLO_CONTINUIDAD_25F.md) define su mantenimiento.

El corte de cierre del diagnóstico es V8.2.1. Su reproducción usa el diagnóstico histórico comprobado y el maestro cotejado. El PR #2 registra la consolidación autorizada. [Reglas y comandos vigentes](docs/reglas_negocio/reglas_v8_2_1.md) · [Manifiesto](manifiestos/hito1-v8-2-1.json) · [PR #2](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/pull/2)


## Hito 1 V8.2 · Revisión de cierre

La V8.2 resuelve los siete hallazgos de la auditoría V8.1 e incorpora tres respuestas de Comunas de DESA y Litoral. La memoria permite retomar las decisiones, fuentes, casos, reservas y pasos pendientes desde el repositorio. [Continuidad de negocio](docs/CONTINUIDAD_NEGOCIO_25F.md) · [Reglas y reproducción](docs/reglas_negocio/reglas_v8_2.md) · [Entrega V8.2](https://drive.google.com/drive/folders/19n82EL9-z4gldVSQmYWdGlvvjJMrud9T) · [Manifiesto](manifiestos/hito1-v8-2.json)

## Hito 1 V8.1 · Corte histórico auditado

La V8.1 completa el plan parcial de Macul, contrasta la compatibilidad narrativa en Alimentadores, propaga las reservas de Comunas y ajusta la disponibilidad alegada y sus descriptores en Mecanismos. Conserva las clasificaciones, identificadores y seis reportes del corte real V8. [Reglas V8.1](docs/reglas_negocio/reglas_v8_1.md) · [Resultados V8.1](https://drive.google.com/drive/folders/1DyykYzqjJv1fIT8IpOx6dnd61aUbb6z-) · [Manifiesto V8.1](manifiestos/hito1-v8-1.json)


## Hito 1 V8 · Candidata a auditoría

V8 integra la auditoría de negocio de Alimentadores, Comunas y Mecanismos. Los seis reportes y el maestro se derivan del diagnóstico canónico. La base ligera conserva sus fórmulas, sus C25 y sus cuerpos de datos. Se documentan propuestas y reservas para revisión y la aplicación corresponde a Hito 2. [Reglas y reproducción](docs/reglas_negocio/reglas_v8.md) · [Entregables V8](https://drive.google.com/drive/folders/1FUdeU_KfEnTsE_g64Q7k45ET68rzKsTV) · [Manifiesto V8](manifiestos/hito1-v8.json)


Durante el recálculo de compensaciones asociado al evento 25-F se identificaron inconsistencias en la base de cálculo. Las solicitudes extraordinarias a las empresas distribuidoras buscan obtener la información faltante, las correcciones y los respaldos técnicos necesarios para resolverlas.

El proyecto gestionará la recepción de antecedentes, su evaluación, la aplicación de los tratamientos aceptados y la verificación del cierre de las inconsistencias originales.

## Producto final principal

El producto final principal será la **planilla completa de recálculo del evento 25-F**, disponible como archivo Excel descargable y actualizada con los antecedentes aceptados de las empresas distribuidoras, los resultados de los tratamientos automáticos y las conclusiones aceptadas de las evaluaciones manuales de los ingenieros.

La planilla deberá:

- Incorporar correctamente la información faltante y las correcciones aceptadas. Cuando corresponda, ratificar la información existente con el respaldo aceptado.
- Sustituir los comentarios de inconsistencia por los comentarios y respaldos aceptados cuando corresponda, conservando la trazabilidad del comentario original.
- Preservar las fórmulas, las hojas auxiliares, la estructura y las funcionalidades necesarias para el cálculo.
- Contener los resultados efectivamente recalculados y verificados.
- Mantener identificables las inconsistencias que sigan pendientes de resolución.
- Poder regenerarse a medida que se reciban nuevas respuestas, se aprueben nuevas reglas de negocio o se incorporen conclusiones de los ingenieros.

El criterio principal de éxito es el **cierre efectivo y verificable de las inconsistencias originales en la base de recálculo**. La recepción, consolidación y evaluación de respuestas son hitos intermedios. Los consolidados, las planillas de trabajo manual, las matrices de tratamiento, los scripts, los registros de trazabilidad y el dashboard son productos de apoyo para gestionar, aplicar y verificar la actualización de la planilla.

## Componentes funcionales previstos

| Componente | Alcance |
| --- | --- |
| A. Recepción y consolidación | Identificar el universo consultado, los formularios y registros esperados, y las respuestas recibidas y pendientes. Evaluar completitud, homologar empresas cuando corresponda y gestionar entregas sucesivas. |
| B. Evaluación, tratamiento y cierre | Evaluar la calidad y suficiencia de las respuestas, aplicar reglas aprobadas a los casos automatizables y preparar planillas de trabajo para los ingenieros. Validar sus conclusiones e incorporar automáticamente los tratamientos y las conclusiones aceptadas, con trazabilidad del cambio y verificación del cierre. |
| C. Reportería dinámica | Alimentar un dashboard con los resultados del procesamiento para seguir recepción, completitud, calidad, avance de ambos tratamientos, incorporación y cierre verificado por empresa y eje. |

Las planillas de trabajo deberán presentar al ingeniero la información original, la consulta, la respuesta y los respaldos pertinentes, y permitir registrar la decisión técnica con identificadores que vinculen el caso a los registros de cálculo. El sistema deberá recuperar y validar las conclusiones antes de aplicarlas, identificar las pendientes o contradictorias y evitar aplicaciones duplicadas o basadas en antecedentes desactualizados.

La trazabilidad deberá vincular la inconsistencia y el comentario originales con los registros afectados, la consulta, la respuesta, los respaldos, la regla o evaluación aplicada, la conclusión, el cambio realizado y la verificación del cierre. La reportería deberá mostrar por separado los tratamientos propuestos, los aplicados y los cierres verificados.

## Repositorio y forma de trabajo

- Google Drive es la fuente operativa de antecedentes y entregables. `datos/` conserva el inventario inicial versionado en GitHub. [Fuentes e inventario](DATOS.md)
- GitHub versiona el código, las pruebas, la documentación, las reglas, las decisiones y los manifiestos. La exploración, el diseño y la aprobación de reglas se realizan de forma iterativa con el usuario. Codex publica los cambios incrementales de código y documentación en `desarrollo` y actualiza los entregables afectados en la carpeta operativa de Drive.
- Cuando el usuario solicita cerrar una versión, un manifiesto vincula el código y las reglas con los antecedentes y entregables verificados. Un único pull request desde `desarrollo` lleva la versión a revisión hacia `main`. [Protocolo](AGENTS.md#consolidación-de-versiones)
- Los principios, las decisiones y el avance se registran en [REGLAS.md](REGLAS.md), [DECISIONES.md](DECISIONES.md) y [ESTADO.md](ESTADO.md).

## Reproducción histórica V5 y su interfaz

La interfaz Streamlit descrita aquí muestra el flujo histórico V5. La aplicación local inventaría los antecedentes, incorpora los maestros auditados, compara la emisión con la recepción y genera el diagnóstico V5, del que V6 conserva los formularios y añade la base ligera de entrada, trazabilidad y exportación. En una copia de la base agrega los identificadores con enlace verificado. El diagnóstico distingue la recepción, la consolidación informática y el potencial de resolución técnica. La continuidad de los análisis y el recálculo se abordan en los hitos posteriores.

```bash
python -m pip install -r requirements-hito1.txt
python -m hito1.ejecutar --datos /ruta/datos --salida /ruta/salida-v5 --referencia-v4 "/ruta/06 Paquete técnico Hito 1 V4.zip" --enlaces-fuentes /ruta/enlaces-drive.json
python -m streamlit run hito1/interfaz.py
python -m unittest discover -s tests -v
```

Usar una copia local autorizada del árbol operativo y un directorio nuevo por ejecución. La salida separa consolidado operativo, base identificada, maestro de gestión, seis reportes ejecutivos y sensibilidad. Guardar decisiones humanas en una copia de trabajo y descargar los Excel a la misma carpeta para seguir sus enlaces. Mantener el ZIP de auditoría y los nombres de las cuatro carpetas de fuentes. La interfaz incluye filtros por Distribuidora y Eje, el detalle de resultados y descarga. Para sumar pronunciamientos documentales comprobados sin cambiar código, pasar `--anotaciones ruta.json` o indicar ese archivo en la interfaz. Usar la estructura de `hito1/anotaciones.json` con página, cita, alcance, decisión, responsable y SHA-256. Tesseract es opcional para páginas escaneadas. Se puede elegir un idioma instalado con `--ocr` o deshabilitarlo con `--ocr ""`.

[Reglas y auditoría V5](docs/reglas_negocio/reglas_v5.md) · [Diseño operativo](docs/libros_operativos_v4.md) · [Reglas H1](REGLAS.md) · [Auditoría y navegación](docs/auditoria_hito1.md)

## Referencia histórica V6

Hito 1 V6 incorpora `02A BD Consolidado de trabajo.xlsx` como base de entrada editable. La planilla interna completa es el motor congelado y el libro 02 conserva la referencia SEC. El exportador valida las modificaciones por C25 en una nueva copia del motor. Las propuestas de diagnóstico y la revisión técnica de los casos se mantienen separadas de su ejecución y cierre. El recálculo efectivo se verificará en Excel compatible. [Uso y pruebas de la base ligera](docs/base_ligera_v6.md) · [Estado](ESTADO.md)

## Hito 1 V7

La V7 añade diagnóstico canónico, vínculos de Mecanismos por grupo, revisión de cambios por C25 y auditoría independiente de la exportación. [Operación y ensayo en Excel](docs/base_ligera_v7.md) · [Controles de negocio V7](docs/reglas_negocio/reglas_v7.md).
