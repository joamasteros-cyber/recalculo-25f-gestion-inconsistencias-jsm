# Informe H2.1 Comunas V7.2

Candidata de cierre documental sobre V7.1 auditada, commit `5ad6fdc4fa53f53b85d1b67b32c1d7add5d264f6`. EAF 089-2025, interrupción 2451. La auditoría independiente de V7.1 confirmó las reglas aplicadas. V7.2 corrige la presentación y reúne sus dependencias de navegación. [Encargo](../../docs/reglas_negocio/comunas_regularizacion_documental_v7_2.md) · [Manifiesto](../../manifiestos/hito2-1-comunas-v7-2.json) · [Drive V7.2](https://drive.google.com/drive/folders/1a_gwp0hrBlzPiQKHy2D7zDhs_hJiFGVk)

| Hallazgo | Resultado | Evidencia y estado |
| --- | --- | --- |
| V71-01 · CANADA | G de CO-255 conserva una sola pregunta activa por titularidad y eventual asociación LD/RE de la misma instalación y empresa. La pregunta territorial quedó archivada como resuelta en V7.1. CO-959 conserva su G2 archivado y el enlace al C25 de origen. | G256 y G960 de Comunas, `preguntas-manuales-v7-2.json` y `pregunta-territorial-resuelta.json`. Cotejo estructural conforme. |
| V71-01 · Contadores | CO-036 = 1, CO-337 = 4 y CO-378 = 5 AO distintos de H1. Cotejo por C25 y pertenencia por ID CO en AV. Se corrigieron sólo los tres desfases detectados entre los 857 contadores vigentes. | `alcances-y-contadores-v7-2.json`, G37, G338 y G379. Los recuentos frente a V5 y V6 mantienen su versión. El alcance histórico G2 corresponde al retiro de una cláusula, una unidad distinta del saldo AO. |
| V71-02 · Confirmación | G de CO-255, CO-959 y la fila habitual de CANADA atribuyen a ingeniería la confirmación del artículo. La respuesta de CGE acredita su negativa de titularidad. El ámbito de Enel CO-788 y la reserva de H para CGE se conservan. | `Comunas sin Registro Previo!J6:L6` de la respuesta CGE, G1716 de Comunas habituales y leyenda de Casuísticas CO. |
| V71-03 · Entrega | El 01 de 416.711 bytes está co-localizado con 03, 02A y Consultas. Su SHA-256 es `37fde25294fa7f12c3fd3ac4cc66af8d019e6e949481bd219058694fb25c643c`. | 2.167 enlaces al 01 por ID, 90 de ellos a filas agrupadas. 119 a Consultas y 11 a 02A por ID CO/C25. También se cotejaron 19 enlaces internos y uno al paquete técnico. |
| V71-P01 · Filtro | `_xlnm._FilterDatabase` local de Comunas, `localSheetId=3`, pasó de `Comunas!$A$1:$L$858` a `Comunas!$A$1:$L$988`, que coincide con el `autoFilter` y cubre CO-987. | Se comparó `xl/workbook.xml` y sólo cambió la definición local obsoleta. El comportamiento del filtro requiere Excel de escritorio. |
| V71-P02 · Excel | Validación funcional en Excel de escritorio pendiente de aceptación del usuario. | Inspección de archivos y navegación relativa por ID conformes. Cotejo nativo pendiente. |

## Alcance verificado

- El 02A tiene SHA-256 `911c60e4960b22d173038643146b064f2f89e0f1222726407eaae48788cd85e1`, idéntico al V7.1 auditado. Conserva AO, AV, BB:BE, datos físicos, 7.656 C25, 122.496 fórmulas, nueve hojas y seis ocultas. Las propuestas VILLA DULCE y MAITENES conservan su binario.
- El maestro conserva 987 fichas CO y 2.275 transversales. E/F, H:L, aportes, fórmulas, enlaces y otros ejes se cotejaron en OOXML. Hay 975 Automático/Trabajado, diez Manual/Pendiente y dos Insuficiente/Pendiente. Los casos Manual e Insuficiente esperan intervención de ingeniería.
- El libro complementario conserva dos hojas y 175 gestiones, incluidas 125 de sobrantes, nueve de faltantes, dos seguimientos y 39 solicitudes de listado. La hoja del formulario y sus respuestas son idénticas. Se conservan los ocho retiros archivados y las 1.057 DXQ emitidas. El catálogo de IDs coincide con V7.1.
- Pasaron nueve contrapruebas V7.2 y cinco regresiones focalizadas V7.1. Corrida final con 14 aprobadas, cero fallidas y cero omitidas. La primera prueba con aportes identificó un rango local equivalente con comillas. El generador acepta ambas representaciones y conserva el metadato válido.
- Reproducir desde el mismo V7.1 produjo las mismas cinco planillas y registros de evidencia, byte por byte. Aplicar el generador sobre una salida V7.2 regularizada conservó sus cinco planillas sin nuevas escrituras. La contraprueba con una nota, un campo humano del maestro y una respuesta en Consultas conservó los tres aportes. Las suites históricas completas y Excel nativo quedaron fuera de la corrida.

## Aceptación funcional pendiente

Descarga el [02A H1 exacto](https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias/blob/12cb9961da652c9b0de28c33acd3180381c4710f/resultados/hito1-v8-2-1/02A%20BD%20Consolidado%20de%20trabajo.xlsx) y los [binarios V7.2](https://drive.google.com/drive/folders/1a_gwp0hrBlzPiQKHy2D7zDhs_hJiFGVk). Verifica las huellas del manifiesto y trabaja con copias descartables. Abre los dos 02A en Excel de escritorio, comprueba que no se solicita reparación y coteja AQ, AT, AU, encabezados AV/BA, hojas auxiliares y filtros. Fuerza recálculo completo con `Ctrl+Alt+F9`, guarda y reabre las copias. Comprueba las referencias y la lógica protegida.

Abre 03 junto a sus compañeros con sus nombres originales. Filtra hasta CO-987 y verifica la prosa de CANADA. Sigue CO-380 al 01 (hoja Comunas sin registro previo, fila 121), CO-934 a Consultas (AE99), CO-985 a 02A (C25-6729) y CO-959 al antecedente archivado (C25-4358). Registra la identidad en destino. EnS corregida **NO CALCULADO**.

## Antes y después

Los siguientes textos reproducen las celdas completas. Los alcances y AO cotejados por C25 están en el paquete técnico.

### CO-036 · G37

**V7.1**

> G1-C – Manual. La respuesta aporta cobertura para la ficha emitida. La identidad de los registros de cálculo sigue sin acreditarse y la observación no se resuelve en esos C25. Cobertura informada para la ficha emitida: MONTE PATRIA.
> 
> ¿La respuesta de MONTE PATRIA de la S/E 2163 puede aplicarse a C25-5855 de la S/E 578? ¿Qué antecedente concilia ambas identificaciones?
> 
> Fuentes cotejadas: Comunas sin Registro Previo!12.
> 
> Alcance vinculado de 1 C25. Frente a V5, 0 AO distintos y 1 sin escritura nueva. 0 AO difieren de H1 por correcciones vigentes que pueden incluir un G2 interno independiente.
> 
> G1-C. La empresa remitió cobertura para la S/E 2163. Puntos del 02A H1 registra la barra 1644 para S/E 578. Se precisa en AO que existe una respuesta y queda pendiente acreditar la correspondencia.
> 
> En V7 se comprobaron 1 C25 vinculados, con 1 AO distintos de V6 en ese alcance.

**V7.2**

> G1-C – Manual. La respuesta aporta cobertura para la ficha emitida. La identidad de los registros de cálculo sigue sin acreditarse y la observación no se resuelve en esos C25. Cobertura informada para la ficha emitida: MONTE PATRIA.
> 
> ¿La respuesta de MONTE PATRIA de la S/E 2163 puede aplicarse a C25-5855 de la S/E 578? ¿Qué antecedente concilia ambas identificaciones?
> 
> Fuentes cotejadas: Comunas sin Registro Previo!12.
> 
> Alcance vinculado de 1 C25. Frente a V5, 0 AO distintos y 1 sin escritura nueva. 1 AO difieren de H1 por correcciones vigentes que pueden incluir un G2 interno independiente.
> 
> G1-C. La empresa remitió cobertura para la S/E 2163. Puntos del 02A H1 registra la barra 1644 para S/E 578. Se precisa en AO que existe una respuesta y queda pendiente acreditar la correspondencia.
> 
> En V7 se comprobaron 1 C25 vinculados, con 1 AO distintos de V6 en ese alcance.

### CO-255 · G256

**V7.1**

> G1-A – Manual. Conciliar titularidad de CANADA. Sólo evaluar RE de CGE en SANTA RAQUEL.
> 
> ¿Qué antecedente acredita la titularidad de CANADA y permite identificar un RE de CGE en SANTA RAQUEL?
> 
> Fuentes cotejadas: Comunas sin Registro Previo!6.
> 
> Alcance vinculado de 3 C25. Frente a V5, 0 AO distintos y 3 sin escritura nueva. 3 AO difieren de H1 por correcciones vigentes que pueden incluir un G2 interno independiente.
> 
> ¿El antecedente territorial permite distinguir FLORIDA y LA FLORIDA para CANADA antes de su revisión de titularidad?
> 
> En V7 se comprobaron 3 C25 vinculados, con 0 AO distintos de V6 en ese alcance.
> 
> V7.1 §3.4. FLORIDA se interpreta como LA FLORIDA sólo en esta identidad. CGE negó la titularidad en CO-255-01, que sigue Manual. Sin lista de CGE acreditada ni transferencia de la respuesta Enel CO-788. C25 C25-4358, C25-4359, C25-4360. H del alcance: LA FLORIDA. C: LA FLORIDA. AO: NO APLICA Se retira el sobrante LA FLORIDA en CO-959.

**V7.2**

> Ingeniería confirmó que, exclusivamente para CANADA de CGE en SANTA RAQUEL, la referencia a FLORIDA correspondía a LA FLORIDA por una diferencia en el artículo. Se retiró la falsa ausencia de los tres C25 (C25-4358, C25-4359, C25-4360) y AO quedó en NO APLICA. La diferencia de sobrante de CO-959 quedó archivada en la evidencia V7.1. Alcance vinculado de 3 C25. 3 AO difieren de H1.
> 
> La titularidad sigue Manual/Pendiente por la respuesta de CO-255-01, CGE/CGE_Comunas Resp.CGE.xlsx, Comunas sin Registro Previo!6, K6 = N/A, L6 = «No corresponde a un alimentador de CGE». La respuesta de CGE no acredita un listado habitual. La respuesta de Enel CO-788 conserva su propio ámbito.
> 
> ¿Qué antecedente acredita la titularidad de CANADA y, si corresponde, la asociación del consumo LD al RE de CGE en SANTA RAQUEL, dentro de la misma instalación y empresa?

### CO-337 · G338

**V7.1**

> G1 – CO-01. La base habitual de EMELCA 52C4 registra CASABLANCA conforme a la respuesta. La comparación del universo de cálculo continúa pendiente.
> 
> Se conserva el listado CASABLANCA para los tres LD acreditados y se precisa el comentario del RE C25-6828.
> 
> ¿Qué comuna corresponde al RE con SIN INFORMACION y qué antecedente confirma su identidad frente a los tres LD de CASABLANCA?
> 
> Fuentes cotejadas: Comunas sin Registro Previo!3.
> 
> Alcance vinculado de 4 C25. Frente a V5, 1 AO distintos y 3 sin escritura nueva. 3 AO difieren de H1 por correcciones vigentes que pueden incluir un G2 interno independiente.
> 
> V7.1 §4.1. CO-337-01 acredita CASABLANCA. El RE mantiene Z SIN INFORMACION y requiere identificar su comuna. Los tres LD permanecen intactos. C25 C25-6828. H del alcance: CASABLANCA. C: CASABLANCA y SIN INFORMACION. AO: Comentario CEN: La Empresa Distribuidora informa que el alimentador abastece habitualmente la comuna de CASABLANCA. Sin embargo, no se encuentra identificada la comuna asociada al registro de consumo regulado, por lo que se requiere validar dicha información.

**V7.2**

> G1 – CO-01. La base habitual de EMELCA 52C4 registra CASABLANCA conforme a la respuesta. La comparación del universo de cálculo continúa pendiente.
> 
> Se conserva el listado CASABLANCA para los tres LD acreditados y se precisa el comentario del RE C25-6828.
> 
> ¿Qué comuna corresponde al RE con SIN INFORMACION y qué antecedente confirma su identidad frente a los tres LD de CASABLANCA?
> 
> Fuentes cotejadas: Comunas sin Registro Previo!3.
> 
> Alcance vinculado de 4 C25. Frente a V5, 1 AO distintos y 3 sin escritura nueva. 4 AO difieren de H1 por correcciones vigentes que pueden incluir un G2 interno independiente.
> 
> V7.1 §4.1. CO-337-01 acredita CASABLANCA. El RE mantiene Z SIN INFORMACION y requiere identificar su comuna. Los tres LD permanecen intactos. C25 C25-6828. H del alcance: CASABLANCA. C: CASABLANCA y SIN INFORMACION. AO: Comentario CEN: La Empresa Distribuidora informa que el alimentador abastece habitualmente la comuna de CASABLANCA. Sin embargo, no se encuentra identificada la comuna asociada al registro de consumo regulado, por lo que se requiere validar dicha información.

### CO-378 · G379

**V7.1**

> G1-C – Manual. La respuesta aporta cobertura para la ficha emitida. La identidad de los registros de cálculo sigue sin acreditarse y la observación no se resuelve en esos C25. Cobertura informada para la ficha emitida: LAS CONDES.
> 
> ¿Qué antecedente valida que el paño 33438 de la S/E 676 informada corresponde a los cinco C25 de la S/E 794?
> 
> Fuentes cotejadas: Comunas sin Registro Previo!422.
> 
> Alcance vinculado de 5 C25. Frente a V5, 0 AO distintos y 5 sin escritura nueva. 0 AO difieren de H1 por correcciones vigentes que pueden incluir un G2 interno independiente.
> 
> G1-C. La empresa remitió cobertura para la S/E 676. Puntos del 02A H1 registra la barra 1030 para S/E 794. Se precisa en AO que existe una respuesta y queda pendiente acreditar la correspondencia.
> 
> En V7 se comprobaron 5 C25 vinculados, con 5 AO distintos de V6 en ese alcance.

**V7.2**

> G1-C – Manual. La respuesta aporta cobertura para la ficha emitida. La identidad de los registros de cálculo sigue sin acreditarse y la observación no se resuelve en esos C25. Cobertura informada para la ficha emitida: LAS CONDES.
> 
> ¿Qué antecedente valida que el paño 33438 de la S/E 676 informada corresponde a los cinco C25 de la S/E 794?
> 
> Fuentes cotejadas: Comunas sin Registro Previo!422.
> 
> Alcance vinculado de 5 C25. Frente a V5, 0 AO distintos y 5 sin escritura nueva. 5 AO difieren de H1 por correcciones vigentes que pueden incluir un G2 interno independiente.
> 
> G1-C. La empresa remitió cobertura para la S/E 676. Puntos del 02A H1 registra la barra 1030 para S/E 794. Se precisa en AO que existe una respuesta y queda pendiente acreditar la correspondencia.
> 
> En V7 se comprobaron 5 C25 vinculados, con 5 AO distintos de V6 en ese alcance.

### CO-959 · G960

**V7.1**

> G2 – CO-09. Inconsistencia interna de comunas sobrantes (G2). No fue consultada a la Empresa Distribuidora en la solicitud original. Comunas: LA FLORIDA. Se retiró la observación histórica en 3 C25 respecto de H1, con 0 retiros nuevos frente a V5. Los 3 C25 restantes se verificaron sin reescritura G2 en esta pasada. Se conservan los consumos y las demás cláusulas. Fuente: 02 identificado, BO cotejado con AO H1. Gestión CO-959 archivada en el paquete técnico V7.1. El vínculo lleva al C25 de origen.
> 
> V7.1 §3.4. FLORIDA se interpreta como LA FLORIDA sólo en esta identidad. CGE negó la titularidad en CO-255-01, que sigue Manual. Sin lista de CGE acreditada ni transferencia de la respuesta Enel CO-788. C25 C25-4358, C25-4359, C25-4360. H del alcance: LA FLORIDA. C: LA FLORIDA. AO: NO APLICA Se retira el sobrante LA FLORIDA en CO-959.

**V7.2**

> Ingeniería confirmó que, exclusivamente para CANADA de CGE en SANTA RAQUEL, la referencia a FLORIDA correspondía a LA FLORIDA por una diferencia en el artículo. Se retiró la falsa ausencia de los tres C25 (C25-4358, C25-4359, C25-4360) y AO quedó en NO APLICA. La diferencia de sobrante de CO-959 quedó archivada en la evidencia V7.1. El vínculo conserva el antecedente del C25 de origen. La titularidad se concilia en CO-255.

### Comunas habituales · CANADA CGE · G1716

**V7.1**

> FLORIDA se interpreta como LA FLORIDA sólo en esta identidad. CGE negó la titularidad en CO-255-01, que sigue Manual. Sin lista de CGE acreditada ni transferencia de la respuesta Enel CO-788.

**V7.2**

> Ingeniería confirmó que, exclusivamente para CANADA de CGE en SANTA RAQUEL, la referencia a FLORIDA correspondía a LA FLORIDA por una diferencia en el artículo. La titularidad sigue en reserva por la respuesta CO-255-01. No hay listado habitual recibido de CGE. La cobertura de Enel CO-788 conserva su propio ámbito.
