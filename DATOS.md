# Fuentes e inventario de antecedentes

## Responsabilidad de cada plataforma

| Plataforma | Responsabilidad |
| --- | --- |
| Google Drive | Fuente operativa vigente para explorar y procesar datos. Aloja antecedentes originales, formularios enviados, respuestas recibidas, bases de cálculo, planillas de trabajo manual, resultados preliminares, bases de recálculo actualizadas y entregables aprobados. |
| GitHub | Fuente de referencia para el código, las pruebas, la documentación, las reglas de negocio, las decisiones, el historial de implementaciones y los manifiestos. Conserva los antecedentes y entregables de versiones consolidadas cuando su tamaño y naturaleza lo permiten. |

La carpeta definitiva del proyecto en Google Drive y la autorización para almacenar información corporativa están pendientes de confirmación. Hasta confirmarlas, los antecedentes ya incorporados a `datos/` siguen disponibles en GitHub y la migración permanece pendiente. [Estado de la integración](ESTADO.md#integración-con-google-drive)

## Inventario inicial en GitHub

Inventario verificado el 27 de noviembre de 2026 en los cuatro directorios de `datos/`. Los archivos ZIP se contabilizaron como archivos individuales.

| Directorio | XLSX | PDF | ZIP | Total | Bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| [`01_base_calculo/`](datos/01_base_calculo/) | 1 | 0 | 0 | 1 | 4.935.143 |
| [`02_formularios_enviados/`](datos/02_formularios_enviados/) | 44 | 41 | 0 | 85 | 23.583.868 |
| [`03_respuestas_recibidas/`](datos/03_respuestas_recibidas/) | 45 | 23 | 4 | 72 | 14.534.211 |
| [`04_antecedentes_complementarios/`](datos/04_antecedentes_complementarios/) | 1 | 0 | 0 | 1 | 182.928 |
| **Total** | **91** | **64** | **4** | **159** | **43.236.150** |

Las cantidades verificadas coinciden con el inventario preliminar, tanto por formato como por directorio.

## Base de cálculo

[`Anexo 1_Planilla de Recálculo_SEC.xlsx`](datos/01_base_calculo/Anexo%201_Planilla%20de%20Rec%C3%A1lculo_SEC.xlsx) es la versión disponible para consultar los resultados y las inconsistencias identificadas. El libro tiene cinco hojas visibles, `Interrupciones`, `Consolidado`, `Suministradores`, `Resumen` y `Estándares`. La inspección del archivo confirmó la presencia de fórmulas en las tres primeras hojas. Su alcance y sus dependencias quedan pendientes de revisión.

Está pendiente de incorporación la **versión completa de cálculo** con las hojas auxiliares, datos y fórmulas requeridos para reproducir íntegramente el recálculo. Esa versión se requiere para implementar y verificar la actualización del libro que constituirá el producto final. [Definición del producto](README.md#producto-final-principal)

## Formularios enviados y respuestas recibidas

Los formularios enviados se organizan por distribuidora y, cuando corresponde, por referencia de correspondencia. Las respuestas se agrupan en `Cartas/` (61 archivos) y `Correos/` (11 archivos), con subcarpetas por distribuidora. Estos totales describen archivos. El cumplimiento, la completitud y la validez se determinarán a partir de los formularios, consultas y registros que correspondan.

La correspondencia entre nombre de fantasía, razón social, empresa que responde y entidad asociada en la base de cálculo queda por validar. También quedan pendientes las claves y la cardinalidad entre formularios, respuestas, inconsistencias y registros de cálculo, así como la vigencia de las nuevas entregas.

Una vez habilitada la carpeta definitiva, las nuevas respuestas se incorporarán a Google Drive. En cada entrega incremental se identificarán los archivos nuevos, modificados o correspondientes a nuevas versiones. El manifiesto de procesamiento registrará las versiones efectivamente utilizadas.

## Antecedentes complementarios

[`Reporte_SEC_20261127_144117.xlsx`](datos/04_antecedentes_complementarios/Reporte_SEC_20261127_144117.xlsx) contiene una hoja visible llamada `Datos REUC`. Se aportó como posible apoyo para homologar nombres de fantasía y denominaciones de empresas. Su cobertura y sus relaciones con las demás fuentes deben validarse durante la exploración.

## Archivos grandes

Antes de incorporar entradas o salidas de una versión consolidada a GitHub, comprobar los límites técnicos y el efecto sobre el tamaño del repositorio. Conservar en Google Drive los archivos que excedan esos límites o produzcan un crecimiento desproporcionado. Registrar en el manifiesto de GitHub su ID, versión, ubicación y hash, e indicar en el cierre si esas dependencias impiden reproducir la versión únicamente con los archivos de GitHub. [Protocolo de consolidación](AGENTS.md#consolidación-de-versiones)
