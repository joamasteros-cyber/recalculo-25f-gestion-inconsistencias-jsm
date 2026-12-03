# Gestión y cierre de inconsistencias del recálculo 25-F

## H2.2 Mecanismos de Recuperación V3

Candidata en desarrollo para auditoría independiente. La entrega acumulativa reúne los 18 productos, índice y manifiesto. Para reproducirla desde V2 publicada y H2.1 aprobada, ejecutar `python -m hito2.ejecutar_mecanismos_v3 --help`. [Reglas V3](docs/reglas_negocio/mecanismos_hito2_2_v3.md) · [Índice](resultados/hito2-2-mecanismos-v3/INDICE.md) · [Carpeta V3](https://drive.google.com/drive/folders/19yMMNRUCB-rnVcGt06cg3ypReUVTny_3)

El desarrollo oficial se aloja en [davidrivasdos2/recalculo-25f-gestion-inconsistencias](https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias), rama `desarrollo`. Para retomar el proyecto, sigue la [guía de instalación](docs/INSTALACION_25F.md), la [skill de inicio](.agents/skills/inicio-recalculo-25f/SKILL.md) y el [punto de reanudación](docs/CONTINUIDAD_NEGOCIO_25F.md#estado-vigente-y-punto-de-reanudación).

## H2.2 Mecanismos de Recuperación V2

Candidata para auditoría independiente focalizada. Reúne los 18 productos, el índice y el manifiesto. Documenta las correcciones de tratamiento, atribución histórica, materialización y presentación. Para reproducir el corte ejecutar `python -m hito2.ejecutar_mecanismos_v2 --help` con la V1 sellada y el ZIP de auditoría. [Reglas V2](docs/reglas_negocio/mecanismos_hito2_2_v2.md) · [Índice](resultados/hito2-2-mecanismos-v2/INDICE.md) · [Carpeta V2](https://drive.google.com/drive/folders/1CGXjSZnIJWKp-Argt63BJXkt9ouJ4Or1)

## H2.2 Mecanismos de Recuperación V1

Candidata de `desarrollo` para auditoría independiente. Parte de Comunas V7.3 aprobada y conserva los trece productos heredados exactos. Reúne dos libros comunes actualizados, tres productos ME, el índice y el manifiesto. [Índice](resultados/hito2-2-mecanismos-v1/INDICE.md) · [Manifiesto](manifiestos/hito2-2-mecanismos-v1.json) · [Carpeta Drive](https://drive.google.com/drive/folders/1OiL12DPCxT4t1DPMJNGIfbpo4gkGA7b2)

El diagnóstico por bloque y la composición por CLAVE se pueden reproducir con `python -m hito2.ejecutar_mecanismos --help`. Con el 02A y las trazas del punto de reanudación, `python -m hito2.cerrar_mecanismos --help` recompone únicamente los productos de cierre y la evidencia. [Reglas y contrato](docs/reglas_negocio/mecanismos_hito2_2_v1.md)

## Cierre acumulativo de H2.1 Comunas V7.3

La candidata de consolidación reúne los siete productos de V7.3 y ocho referencias de Hito 1 V8.2.1 en su estructura de uso. Cada entrega sucesora hereda el conjunto de resultados, conserva las huellas de los productos que corresponda mantener y reúne las sustituciones autorizadas y los productos nuevos. La carpeta de cada corte contiene una pareja vigente 02A/03 y sus compañeros. [Índice de la entrega](resultados/hito2-1-comunas-v7-3-acumulado/INDICE.md) · [Manifiesto](manifiestos/hito2-1-comunas-v7-3-consolidado.json)

## H2.1 Comunas V7.3

El maestro presenta las 987 fichas desde el listado habitual, los registros del ámbito y su actuación acreditada. Los cuatro compañeros conservan el binario V7.2. El registro estructurado y la autoauditoría acompañan al maestro. [Informe](resultados/hito2-1-comunas-v7-3/Informe%20H2.1%20Comunas%20V7.3.md) · [Manifiesto](manifiestos/hito2-1-comunas-v7-3.json)

```sh
python -m hito2.ejecutar_comunas_v7_3 --destino /ruta/V73 --evidencia /ruta/evidencia
```

El procedimiento usa V7.2 por defecto y genera los cinco libros y la evidencia. Conserva los nombres de los compañeros al revisar los enlaces del maestro en Excel de escritorio.

## H2.1 Comunas V7.2

Candidata de cierre documental posterior a la auditoría independiente de V7.1. Se recompusieron cinco resultados del maestro y se incorporó el 01 exacto a la entrega. El 02A reutiliza el binario auditado V7.1. La aceptación funcional en Excel de escritorio sigue pendiente. [Informe](resultados/hito2-1-comunas-v7-2/Informe%20H2.1%20Comunas%20V7.2.md) · [Manifiesto](manifiestos/hito2-1-comunas-v7-2.json) · [Encargo](docs/reglas_negocio/comunas_regularizacion_documental_v7_2.md)

```sh
python -m hito2.ejecutar_comunas_v7_2 \
  --h1 resultados/hito1-v8-2-1 --v71 resultados/hito2-1-comunas-v7-1 \
  --destino /ruta/V72 --evidencia /ruta/evidencia
```

El comando genera las cinco planillas y la evidencia documental. La entrega incluye el informe y el paquete técnico. Mantén los nombres de los archivos y guarda el 01 junto a los demás libros para recorrer los enlaces relativos del maestro.

## H2.1 Comunas V7.1

Regularización posterior a la auditoría independiente de V7, sobre la candidata fijada en `61ace74`. Se corrigieron 13 AO y se retiraron ocho falsos sobrantes del libro complementario. Continúan pendientes la auditoría independiente del nuevo corte y la aceptación funcional en Excel de escritorio. [Encargo](docs/reglas_negocio/comunas_post_auditoria_v7_1.md) · [Informe](resultados/hito2-1-comunas-v7-1/Informe%20H2.1%20Comunas%20V7.1.md) · [Manifiesto](manifiestos/hito2-1-comunas-v7-1.json)

La ejecución incremental y su auditoría parten de los libros versionados. Desde la raíz del repositorio, usa una carpeta nueva para cada salida.

```sh
python -m hito2.ejecutar_comunas_v7_1 \
  --h1 resultados/hito1-v8-2-1 --v6 resultados/hito2-1-comunas-v6 \
  --v7 resultados/hito2-1-comunas-v7 --datos datos --destino /ruta/V71 --evidencia /ruta/evidencia
python -m hito2.auditar_comunas_v7_1 \
  --h1 resultados/hito1-v8-2-1 --v6 resultados/hito2-1-comunas-v6 \
  --v7 resultados/hito2-1-comunas-v7 --v71 /ruta/V71 --evidencia /ruta/evidencia
```

El consolidado 01 se reutiliza desde `resultados/hito1-v8-2-1/`. Para recorrer los hipervínculos externos en Excel, guarda una copia con el mismo nombre junto al maestro y los demás libros.

## H2.1 Comunas V7

Candidata del tratamiento automático para auditoría independiente. Conserva la correspondencia CO y los antecedentes para la futura revisión Manual. La verificación funcional en Excel de escritorio sigue pendiente. [Drive](https://drive.google.com/drive/folders/1t-k-txKPfDgJXg7552p99zUy_FMgYbtZ) · [Informe](resultados/hito2-1-comunas-v7/Informe%20H2.1%20Comunas%20V7.md) · [Reglas](docs/reglas_negocio/comunas_post_auditoria_v7.md) · [Manifiesto](manifiestos/hito2-1-comunas-v7.json)

Reproducir con las carpetas versionadas H1, V5 y V6. La copia `--vigente` puede ser V6 para la pasada inicial o V7 para comprobar idempotencia.

```sh
python -m hito2.ejecutar_comunas_v7 \
  --h1 resultados/hito1-v8-2-1 --v5 resultados/hito2-1-comunas-v5 \
  --v6 resultados/hito2-1-comunas-v6 --vigente resultados/hito2-1-comunas-v6 \
  --datos datos --destino /ruta/V7 --evidencia /ruta/evidencia --registro manifiestos/catalogo-comunas-v7.json
python -m hito2.auditar_comunas_v7 \
  --h1 resultados/hito1-v8-2-1 --v6 resultados/hito2-1-comunas-v6 \
  --v7 /ruta/V7 --regla docs/reglas_negocio/comunas_post_auditoria_v7.md --evidencia /ruta/evidencia
```

## H2.1 Comunas V6

Candidata de desarrollo para auditoría independiente y prueba de Excel de escritorio. Los G2 internos tienen ID CO persistente, el maestro remite a su antecedente en el libro de consultas y los casos Manual incluyen una pregunta de ingeniería. [Reglas](docs/reglas_negocio/comunas_post_auditoria_v6.md) · [Informe](resultados/hito2-1-comunas-v6/Informe%20H2.1%20Comunas%20V6.md) · [Drive V6](https://drive.google.com/drive/folders/1wdXcRHsqd8nwMKv1N7YjAJCG35AGTzWN) · [Manifiesto](manifiestos/hito2-1-comunas-v6.json)

Desde la raíz del repositorio, reproducir con los resultados H1 V8.2.1 y V5. La ruta `--vigente` acepta los tres libros operativos V5 conciliados o un corte V6 para la reejecución.

```sh
python -m hito2.ejecutar_comunas_v6 \
  --h1 resultados/hito1-v8-2-1 --v5 resultados/hito2-1-comunas-v5 \
  --vigente resultados/hito2-1-comunas-v5 --datos datos \
  --destino /ruta/V6 --evidencia /ruta/evidencia --registro manifiestos/catalogo-comunas-v6.json
python -m hito2.auditar_comunas_v6 \
  --h1 resultados/hito1-v8-2-1 --v5 resultados/hito2-1-comunas-v5 \
  --v6 /ruta/V6 --evidencia /ruta/evidencia --adjunto /ruta/Auditoria_V5_registros_observados.csv
```

## H2.1 Comunas V5 · Corte histórico

La candidata V5 utilizó Hito 1 V8.2.1. Se recompusieron los comentarios de Comunas por C25, preservando la evidencia técnica de la distribuidora. AV contiene los IDs CO acreditados. El maestro común conserva su navegación y su G visible. Los productos y sus pruebas corresponden a una entrega para auditoría independiente. [Reglas V5](docs/reglas_negocio/comunas_post_auditoria_v5.md) · [Carpeta V5](https://drive.google.com/drive/folders/1DpamSYRThGqu4tGTOBKO4j1qKxSQoBZd) · [Informe](resultados/hito2-1-comunas-v5/Informe%20H2.1%20Comunas%20V5.md) · [Manifiesto](manifiestos/hito2-1-comunas-v5.json)

Para reproducir, instalar `requirements-hito1.txt` y extraer los directorios de resultados de los cortes `65c38f7` y `ce19b175` por separado. Usar como vigente la copia V4 conciliada o ejecutar sobre la candidata V5 para la prueba de idempotencia.

```sh
python -m hito2.ejecutar_comunas_v5 \
  --h1 resultados/hito1-v8-2-1 --v3 /ruta/V3 --v4 /ruta/V4 \
  --vigente /ruta/V4 --datos datos --destino /ruta/V5 --evidencia /ruta/evidencia
python -m hito2.auditar_comunas_v5 \
  --h1 resultados/hito1-v8-2-1 --v3 /ruta/V3 --v4 /ruta/V4 \
  --v5 /ruta/V5 --datos datos --adjuntos /ruta/evidencias-descomprimidas --evidencia /ruta/evidencia
H21_V5_PRODUCTOS=/ruta/V5 H21_V5_EVIDENCIA=/ruta/evidencia \
  python -m unittest discover -s tests -p 'test_h21_comunas_v5.py' -v
```

Mantener juntos los libros V5, el ZIP técnico y la copia binaria del 01 de H1 incluida en Drive para abrir los vínculos relativos. Cada corte entregado a auditoría tiene su carpeta propia. [V3 recuperada](https://drive.google.com/drive/folders/1KKZItI-js5EWSrSPhozF9TkY_rOwacy4) · [V4 preservada](https://drive.google.com/drive/folders/1G0_I3nXC3pRtYY1aVhMiUSHdu-y7kO2X) · [Huellas e IDs de las instantáneas](manifiestos/recuperacion-comunas-v3-v4.json)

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

La migración del 2 de diciembre de 2026 conservó las ramas y su historial. El repositorio personal queda como respaldo de solo lectura y como referencia de publicaciones anteriores. Los SHA de migración constan en el [registro de decisiones](DECISIONES.md#migración-del-repositorio).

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
