# Inventario de antecedentes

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

Las nuevas respuestas se incorporarán al repositorio mediante GitHub Desktop. El diseño deberá contemplar entregas incrementales e identificar archivos nuevos, modificados o correspondientes a nuevas versiones.

## Antecedentes complementarios

[`Reporte_SEC_20261127_144117.xlsx`](datos/04_antecedentes_complementarios/Reporte_SEC_20261127_144117.xlsx) contiene una hoja visible llamada `Datos REUC`. Se aportó como posible apoyo para homologar nombres de fantasía y denominaciones de empresas. Su cobertura y sus relaciones con las demás fuentes deben validarse durante la exploración.
