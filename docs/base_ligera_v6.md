# Operación de la base de trabajo 25-F

La entrada editable del evento EAF 089-2025, ID 2451, está en la hoja **BD Consolidado** de **02A BD Consolidado de trabajo.xlsx**. Usar Excel de escritorio y guardar los avances de ingeniería en copias de trabajo. Conservar el libro 02A de referencia y la planilla interna completa congelados. El libro 02 sigue disponible como referencia de la salida entregada a SEC.

## Identificar y editar

1. Buscar el ID común AL, CO, ME, SE o LD en el consolidado de respuestas, en las columnas AV–AZ de 02A y en el maestro. El C25 en BA identifica una fila de entrada. El DXQ corto identifica la pregunta en el consolidado. El paquete técnico conserva los roles de cada vínculo y las reservas.
2. El filtro de origen se limpia en 02A: las 7.656 filas quedan visibles al abrir. Filtrar u ordenar la tabla como unidad. Mantener todas las filas, los encabezados, fórmulas y seis columnas técnicas. Las columnas derivadas están protegidas mediante preflight y diferenciadas en el diccionario. Los dos comentarios encadenados originales se desplazan junto con su fila de origen.
3. Para un alta posterior, insertar la fila dentro de la tabla y propagar sus propias fórmulas. Reservar el primer C25 disponible con el responsable de consolidación. La referencia V6 reserva desde C25-7670 para futuras altas. El filtro opera sobre todo el universo. C25 en formato texto.
4. Documentar el nuevo dato, el ID común y su fuente. Para filas RE comprobar Cpph y el catálogo de punto. En LD comprobar medidor, cliente, barra de control, potencia y la relación de suministrador. Conservar el literal histórico `NO APLICA` de S únicamente cuando corresponda. Resolver los casos de identidad o potencia dudosos antes de preparar su aprobación.
5. Si falta un punto de control, un paño, un medidor o un cliente en los catálogos, registrar la necesidad de homologación en un plan de soporte. Para Puntos/BDIT/diccionarios se debe pasar por la revisión de ingeniería y la regeneración de una referencia versionada antes de exportar. El preflight identifica estas faltas. El plan de vínculo de suministrador admite una relación nueva cuando los catálogos existentes acreditan todas sus claves.

## Tablas y dependencias

| Hoja o tabla | Datos necesarios y modalidad |
|---|---|
| BD Consolidado | A:AU en posiciones originales. Las 16 fórmulas de cada fila continúan activas. A y AR trasladan referencias relativas. AK conserva la fórmula matricial por fila. Los IDs agregados se quedan en 02A y en el manifiesto técnico. |
| BD Interrupciones | A y P sustentan la búsqueda del identificador. P conserva el cómputo por secuencia de evento. M:O se materializan y dejan fuera las fórmulas de presentación de instalaciones. |
| Interrupciones | Tabla con DOCUMENTO, EVENTO y FUERZA MAYOR (SEC). Sus valores almacenados coinciden con A, B y K de BD Interrupciones. La instantánea es válida para el corte de referencia. Una revisión de fuerza mayor o episodio requiere regenerarla. El indicador I original de participación depende de Consolidado y queda en el motor. |
| BDIT | Instantáneas de Empresas, Subestaciones, Paños y Barras a partir de los catálogos originales. Se preservan las claves, las columnas consultadas y los nombres de tablas. La operación local emplea los datos guardados. |
| Puntos | Instantánea de A:O. Las fórmulas de A, B y H:O se materializan. N depende de Base Clientes, O de Base Redundancias y varios descriptores dependen de BDIT y Diccionario LT. AJ de la entrada requiere el RUT y el nombre de cliente. El control de altas requiere además el conjunto exacto medidor/barra/coordinado/tipo/RUT. |
| Diccionario LD / LT | Columnas originales de homologación. AE y AF utilizan D/B/C en LD y B/A/C en LT. |
| BD Suministradores | A/K/L/N mantienen su cálculo. M/O se dejan vacías en la copia ligera: pertenecen a la comprobación contra la salida del motor. Los valores N siguen disponibles para AU. |
| Diccionarios | F:I de Tabla229. Insumos F/G/H para el nombre y RUT del suministrador, con H materializada desde REUC. |

AR consulta D y G por columna completa. La exclusión de nueve filas históricas cambia el universo de la copia, pero la igualdad de conteos de AR se comprobó para las 7.656 filas, incluidos siete paños compartidos. AS conserva su COUNTIFS original y sus claves no coinciden con AO de los otros eventos. El ZIP técnico entrega el grafo, el inventario por columna, el diccionario de campos, los errores almacenados y el mapa por C25.

## Extracción, preflight y copia

Instalar `python -m pip install -r requirements-hito1.txt` en un entorno virtual. Obtener los insumos operativos de la carpeta autorizada. Descomprimir `puente_calculo.csv` del paquete técnico. Ejecutar desde el repositorio:

```bash
python -m hito1.exportacion_v6 extraer \
  --motor 'Planilla de Recálculo.xlsx' --puente puente_calculo.csv \
  --ligera '02A BD Consolidado de trabajo.xlsx' --contrato contrato.json \
  --dependencias dependencias.json

python -m hito1.auditoria_v6 dependencias \
  --ligera '02A BD Consolidado de trabajo.xlsx' --informe grafo-dependencias.json

python -m hito1.exportacion_v6 preflight \
  --motor 'Planilla de Recálculo.xlsx' --referencia '02A BD Consolidado de trabajo.xlsx' \
  --candidata '02A BD Consolidado candidata.xlsx' --contrato contrato.json \
  --plan plan-aprobado.json --informe preflight.json

python -m hito1.exportacion_v6 exportar \
  --motor 'Planilla de Recálculo.xlsx' --referencia '02A BD Consolidado de trabajo.xlsx' \
  --candidata '02A BD Consolidado candidata.xlsx' --contrato contrato.json \
  --plan plan-aprobado.json --informe exportacion.json --salida 'Motor en revisión.xlsx'
```

En una ida y vuelta sin cambios se omite `--plan`. Para una edición conservar el esquema `H1-25F-BD-1` y la propiedad `ligera_sha256`. En `ediciones` consignar `C25`, `campo`, `antes`, `después` y `evidencia`. Serializar números de Excel como cadenas decimales al registrar el plan. En AN, AO y AP declarar la cláusula original y la nueva. Registrar el texto que debe sobrevivir como `cláusulas protegidas`. Los respaldos comunes requieren una decisión con evidencia para cada C25. Dos autorizaciones distintas para un campo y C25 bloquean el plan. Las autorizaciones de ejes distintos sobre campos distintos conservan sus propios respaldos.

En `altas` registrar C25 consecutivo, `valores` literales de las columnas originales, `ID común` y `evidencia`. En `suministradores` registrar `clave` y `valores` B:J según diccionario, más `evidencia`. Para una nueva relación LD, validar el balance, que exista el suministrador en el diccionario y que coincida el punto de control. Los casos en los cuales una clave existente posee atribuciones incompatibles requieren conciliación previa. La salida se genera siempre desde el motor de huella esperada. Las altas se agregan en orden C25 a las parejas de tablas. La operación usa una ruta de salida nueva y el informe separa los valores propuestos de la ejecución.

## Pruebas y recálculo

```bash
python -m scripts.verificar_v6 --motor 'Planilla de Recálculo.xlsx' \
  --referencia '02A BD Consolidado de trabajo.xlsx' --contrato contrato.json \
  --puente puente_calculo.csv --salida ensayos-v6
python -m hito1.exportacion_v6 comparar --motor 'Planilla de Recálculo.xlsx' \
  --sec 'Anexo 1_Planilla de Recálculo_SEC.xlsx' --informe equivalencia.json
```

En Windows con Excel de escritorio Microsoft 365:

```powershell
.\scripts\recalcular_v6.ps1 -Motor 'Planilla de Recálculo.xlsx' `
  -Copia 'ensayos-v6\Motor ensayo sin cambios V6.xlsx' `
  -Sec 'Anexo 1_Planilla de Recálculo_SEC.xlsx' -Salida recalculo-v6
```

Ejecutar con los vínculos deshabilitados y las copias locales fuera de Drive. Revisar la compilación de Excel, las huellas y las diferencias por registro. El cotejo usa una tolerancia absoluta de 1e-10 en números de celda para representación decimal. El total, PC, STZ y episodio se agregan con Decimal. El periodo histórico permanece en sus valores originales. BG:BJ son salidas vinculadas al periodo de control según las fórmulas originales. BA es la EnS según las variables de evento.

Para verificar ediciones, altas y suministradores, recalcular además las copias de integración en Excel. Ejecutar, por ejemplo:

```bash
python -m hito1.auditoria_v6 verificar-nativo --motor 'Motor ensayo altas V6 recalculado.xlsx' \
  --preflight ensayos-v6/10-altas-RE-y-LD.json --informe ensayo-nativo-altas.json
```

La V6 se publica para auditoría con prueba estructural, cotejo almacenado e ida y vuelta binaria. El cálculo efectivo, el comportamiento de edición nativo y la salida de las altas después del recálculo requieren Excel compatible. El comando de auditoría evalúa las salidas de las copias después del recálculo.

## Reproducir diagnóstico y empaquetar

```bash
python -m hito1.ejecutar --datos /ruta/datos --salida diagnostico-v5 \
  --referencia-v4 '06 Paquete técnico Hito 1 V4.zip'
python -m hito1.diagnostico_v6 --origen diagnostico-v5 --motor 'Planilla de Recálculo.xlsx' \
  --destino resultados-v6 --evidencia evidencia-v6/diagnostico
python -m hito1.auditoria_v6 diccionario --motor 'Planilla de Recálculo.xlsx' \
  --informe evidencia-v6/diccionario-campos.json
```

Registrar las huellas del motor, de SEC, del puente y de las descargas desde Drive tras cada publicación. Para la regresión del repositorio, indicar el directorio de diagnóstico V5 con `HITO1_V5_RESULTADOS` y ejecutar `python -m unittest discover -s tests`.
