# Hito 1 V7 · Revisar, exportar y auditar BD Consolidado

La entrada de trabajo está en `02A BD Consolidado de trabajo.xlsx`. El original interno se abre siempre como fuente de referencia. Guardar los cambios en una copia de 02A y conservar la versión publicada como referencia. Usar el autofiltro, ordenar la tabla como unidad y conservar todos los registros. BA identifica cada consumo físico. AV–AZ conectan los casos con el consolidado de respuestas y el maestro. Para un alta reservar un C25 nuevo desde C25-7670 y extender la tabla con sus fórmulas.

Al editar, conservar las columnas de cálculo y las hojas de soporte. Las relaciones nuevas requieren una versión acreditada de catálogos y del diagnóstico. El motor tiene filas auxiliares después de la tabla. Antes de ampliar, el escritor verifica esas coordenadas. Consume espacios de formato vacíos y detiene la operación si la expansión ocuparía datos auxiliares existentes. Una futura ampliación que llegue a esos datos requiere una decisión documentada sobre su reubicación y las referencias del motor.

## Trabajo de ingeniería

1. Editar la copia de 02A. Registrar los casos y las decisiones de ingeniería en el maestro según el procedimiento del proyecto.
2. Generar un Excel de diferencias. En la hoja de revisión anotar los DXQ de la decisión, con separador ` | ` si hay varios, y la evidencia concreta por cada cambio. Marcar APROBADO solo tras revisar el alcance y cotejar la fuente. Una rectificación identifica la misma fila física y declara su identidad completa. Para un lote coordinado, el responsable registra el conjunto completo en el plan de ejecución.
3. Generar el plan desde el Excel revisado. Los dos SHA-256 de la hoja de referencia impiden reaprovechar la revisión después de cambiar la candidata. La individualización del responsable documenta la decisión operativa. El flujo presupone custodia de la revisión y del contrato publicado.
4. Ejecutar preflight, revisar el dictamen y sus causales. Las aprobaciones documentadas también deben superar las reglas de negocio. Una ejecución bloqueada devuelve código 2.
5. Exportar a una ruta nueva. Ejecutar por separado la auditoría de la copia y luego la validación nativa de los resultados. Conservar planes, JSON, fuentes y huellas. La revisión posterior distingue propuestas, escritura, recálculo y cierre.

```bash
python -m pip install -r requirements-hito1.txt
python -m hito1.exportacion_v7 borrador \
  --referencia '02A BD Consolidado de trabajo.xlsx' --candidata candidata.xlsx --salida revision.xlsx

python -m hito1.exportacion_v7 plan-revisado \
  --referencia '02A BD Consolidado de trabajo.xlsx' --candidata candidata.xlsx \
  --revisión revision.xlsx --contrato contrato.json --informe plan.json \
  --revisor 'Nombre registrado' --decisión 'Referencia de la decisión' --fecha AAAA-MM-DD

python -m hito1.exportacion_v7 preflight --motor 'Motor original.xlsx' \
  --referencia '02A BD Consolidado de trabajo.xlsx' --candidata candidata.xlsx \
  --canon diagnostico-vigente.json --contrato contrato.json --plan plan.json --informe preflight.json

python -m hito1.exportacion_v7 exportar --motor 'Motor original.xlsx' \
  --referencia '02A BD Consolidado de trabajo.xlsx' --candidata candidata.xlsx \
  --canon diagnostico-vigente.json --contrato contrato.json --plan plan.json \
  --informe exportacion.json --salida 'Motor ensayo.xlsx'

python -m hito1.auditoria_v7 auditar --motor 'Motor original.xlsx' \
  --referencia '02A BD Consolidado de trabajo.xlsx' --candidata candidata.xlsx \
  --copia 'Motor ensayo.xlsx' --preflight exportacion.json --informe auditoria.json
```

El plan `H1-25F-PLAN-2` usa las huellas del diagnóstico y la ligera. En ediciones conserva consulta, decisión, valor anterior/propuesto y referencias. En altas conserva literales y alcance del nuevo C25. En rectificaciones detalla identidad antes/después y lote. Cambiar el paño, el alimentador o las barras exige validar la relación conjunta y conservar evento, segmento, cliente y coordinado. Si una decisión de ingeniería necesita cambiar la identidad física de esos conceptos, queda para revisión según una regla aprobada. Las relaciones comerciales nuevas deben estar acreditadas exactamente por una fuente independiente del plan. La validación de participaciones usa una tolerancia absoluta de 1e-10 para la representación de la suma. La alta de una única nueva relación exige participación completa. Relaciones comerciales nuevas con varias participaciones requieren un modelo y soporte acreditados explícitamente.

## Evidencia y pruebas

El ZIP V7 contiene `canonico/diagnostico-vigente.json`, contrato, fuentes, informes, evidencia de pruebas y el diccionario original de campos. El universo G2 permanece auxiliar. Los antecedentes V6 se conservan por referencia. Para reprocesar V7, usar insumos autorizados congelados y una carpeta provisoria limpia:

```bash
python -m hito1.ejecutar --datos /ruta/datos --salida reproducido-v5 \
  --referencia-v4 '06 Paquete técnico Hito 1 V4.zip'
python -m hito1.canon_v7 --base /ruta/V6 --motor 'Motor original.xlsx' \
  --carpeta productos/ --evidencia evidencia/ \
  --diagnostico-reproducido reproducido-v5/evidencia/diagnostico.json

python -m scripts.verificar_v7 --motor 'Motor original.xlsx' \
  --referencia '02A BD Consolidado de trabajo.xlsx' --canon diagnostico-vigente.json \
  --carpeta ensayos-generados
```

El comparador de referencia devuelve código 2 cuando hay diferencias incompatibles, y registra aparte las dependencias del período de control. La auditoría estructural verifica filas, fórmulas, cardinalidad, campos y huellas de la copia. Para acreditar recálculo exigir `--exigir-nativo` y aportar el recibo y la copia recalculada. La comparación semántica expande fórmulas compartidas OOXML y verifica sus anclas/rangos. Variantes legítimas de serialización de Excel aún requieren contraste de escritorio.

## Recálculo nativo

Extraer el ZIP de integración a una ruta nueva. Descargar por separado las referencias de motor y SEC con las huellas del manifiesto. Usar Windows con Excel de escritorio compatible, archivos locales y vínculos externos deshabilitados. El script crea copias, invoca `CalculateFullRebuild`, conserva fecha, compilación y tiempos, y llama al auditor con códigos de salida. El informe de integración describe las pruebas que requieren abrir, editar, ordenar y guardar la ligera en Excel.

```powershell
.\scripts\recalcular_v7.ps1 -Motor 'Motor original.xlsx' -Sec 'SEC original.xlsx' `
  -Ligera '02A BD Consolidado de trabajo.xlsx' -Canon diagnostico-vigente.json `
  -Ensayos .\ensayos -Salida .\resultados-nativos-v7
```

Entregar la carpeta de JSON, el resumen, las huellas y las copias recalculadas necesarias para revisión independiente. La ejecución estructural documentada en V7 permite preparar el ensayo. La conformidad nativa requiere las salidas obtenidas en Excel.
