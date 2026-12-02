# Encargo V6 — H2.1 Comunas: cierre de trazabilidad, gestión y funcionalidad

**Proyecto:** Recálculo 25-F · EAF 089-2025 · interrupción 2451.  
**Repositorio:** https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias  
**Rama:** `desarrollo`. **Resultado:** nueva candidata V6 ejecutada y publicada para auditoría independiente. No hacer merge a `main`.

## 1. Mandato, alcance y decisiones vigentes

Implementa y ejecuta este encargo correctivo, no entregues solamente un plan. La V5 recuperó respaldos técnicos valiosos, especialmente de Enel, y publicó carpetas separadas, pero no es conforme en la trazabilidad de los casos, el curso de tratamiento, la coherencia del maestro, el retiro de observaciones históricas G2 y la funcionalidad de la ligera observada por el usuario en Excel.

**La V6 es incremental.** No reconstruyas innecesariamente todo H2.1 ni rediseñes reglas que ya funcionan. Conserva las reglas anteriores compatibles, sus ejemplos, correspondencias, pruebas y productos. Este encargo reemplaza expresamente las instrucciones anteriores de dejar G2 sin ID CO, mantener G2 en reserva por no encontrar una consulta, usar Pendiente como tratamiento, bloquear los LD específicamente acreditados por discrepancias de nombre y contabilizar una mera reversión de una escritura errónea como corrección válida. Actualiza las reglas y pruebas afectadas; no cambies otras decisiones de negocio unilateralmente.

El usuario aprobó: (a) formalizar los G2 no consultados como casos internos CO adicionales, agregados al final del maestro y de la numeración; (b) su tratamiento documental de retiro de la observación histórica, inclusión en el libro de nuevas consultas como sobrantes y preservación de los respaldos válidos; (c) las correspondencias G3 específicas de la sección 5; (d) derivar a Manual todo caso no resoluble con las reglas autorizadas. **Toda decisión de negocio no definida debe quedar para conversación con el usuario**, con sus antecedentes y pregunta concreta. Una reserva técnica no es una autorización para crear otra categoría de tratamiento.

No autoriza modificar `main`, sobrescribir versiones auditadas, enviar consultas, efectuar altas de consumo, reasignar clientes o instalaciones, cambiar potencias/horas/fórmulas de cálculo, resolver unilateralmente casos de ingeniería, exportar al motor oficial, recalcular la EnS oficial ni desarrollar los otros ejes. Se permite reparar la estructura técnica del libro para conservar su funcionalidad original, sin cambiar su lógica de negocio. El merge y cualquier aplicación operativa posterior requieren autorización separada.

## 2. Corte de partida, recuperación y eficiencia

| Referencia | Corte |
|---|---|
| H1 V8.2.1 aprobado `main` | `84c106d7eb311364ddf44ef4464e80efbfb737eb` |
| H2.1 V3 | `65c38f7127646215e3eae4125ee91592d2913790` |
| H2.1 V4 | `ce19b175be82f2a52428f223f47fa9e4e58b9838` |
| H2.1 V5 auditada `desarrollo` | `f5576aec8cb00339653b04d81c9ac9fd4b92a615` |
| Implementación V5 | `56f892736593b4f8524e305c422a4fadd8030210` |
| 02A H1 SHA-256 | `ba0ef974280ee33454a78fa155a83cbb6a9ccb8b6d6b45da4866d86755d88d26` |
| 02A V5 SHA-256 | `4fa88ec74ac8cd79b7b0ed168aebd35426d0eec5bbfcc4199d5a2c5212d19aa7` |
| Paquete técnico V5 SHA-256 | `9c37f861d365fb5a1be81ed365c9a9ad4c49c0deb35f75a4ef95bda91a8d015d` |

Referencias de publicación:
- `manifiestos/hito1-v8-2-1.json`, `manifiestos/publicacion-hito1-v8-2-1.json`.
- `manifiestos/hito2-1-comunas-v5.json`, `manifiestos/recuperacion-comunas-v3-v4.json`.
- `resultados/hito2-1-comunas-v5/`.
- [Carpeta V5 Drive](https://drive.google.com/drive/folders/1DpamSYRThGqu4tGTOBKO4j1qKxSQoBZd), [V3](https://drive.google.com/drive/folders/1KKZItI-js5EWSrSPhozF9TkY_rOwacy4), [V4](https://drive.google.com/drive/folders/1G0_I3nXC3pRtYY1aVhMiUSHdu-y7kO2X).
- Paquete técnico V5: `plan-v5.json`, `censo-v5.json`, `casos-v5.json`, `orientación-av-v5.json`, `cotejo-independiente-v5.json`, `textos-finales-v5.json`, pruebas y manifiesto interno.
- Si se adjunta `Auditoria_V5_registros_observados.csv`, úsalo como inventario de revisión, no como fuente original ni lista exhaustiva. Los hechos deben reproducirse desde el corte real y sus antecedentes.

Lee primero `AGENTS.md`, `docs/CONTINUIDAD_NEGOCIO_25F.md`, `docs/PROTOCOLO_CONTINUIDAD_25F.md`, `DECISIONES.md`, `ESTADO.md`, `REGLAS.md`, `DATOS.md`, reglas CO y manifiestos vigentes. Revisa los módulos `hito2/revision_co_v5.py`, `maestro_co_v5.py`, `base_co_v5.py`, `ejecutar_comunas_v5.py`, `auditar_comunas_v5.py` y dependencias históricas pertinentes. La especificación V5 está en `docs/reglas_negocio/comunas_post_auditoria_v5.md` y en el paquete. No vuelvas automáticamente a main o a V3. Comprueba HEAD remoto, huellas y aportes humanos desde V5; concilia cambios concurrentes antes de escribir. Usa copias aisladas.

El usuario quiere evitar otra iteración costosa e improductiva: usa scripts determinísticos, no repitas auditorías históricas sin necesidad, guarda avances verificables mediante commits intermedios autorizados y actualiza la continuidad durante el proceso. Prioriza pruebas focalizadas durante la implementación y regresiones pertinentes antes de publicar. No sacrifiques integridad o pruebas por ahorrar uso.

## 3. Hallazgos de V5 que deben quedar reconciliados

| Control | Observado en V5 |
|---|---:|
| C25 originales | 7.656 |
| Fichas CO originales | 857 |
| Consultas CO históricamente emitidas | 1.057 |
| Respuestas CO acreditadas / pendientes de recepción | 1.055 / 2 |
| C25 con casuística BB y AV vacío | 237 |
| De los anteriores, BD = APLICADO | 222 |
| C25 cuyo AV original no vacío de H1 quedó vacío en V5 | 7 |
| C25 cuyo curso BC contiene Pendiente | 64 |
| De ellos, BD = APLICADO / AV vacío | 50 / 48 |
| C25 con CEN residual en AO | 56 |
| De ellos, observación G2 de comuna adicional / falta de pronunciamiento G1 | 47 / 9 |
| G2 históricos inventariados por V5 | 99 diferencias en 82 DXI históricos |
| C25 únicos acreditados en esos 99 antecedentes G2 | 272 |
| C25 de H1 con literal de observación histórica de comunas adicionales | 511 (126 claves de cálculo distintas) |
| C25 con texto distinto de NO APLICA: V3 / V4 / V5 | 1.774 / 736 / 1.018 |
| Recuperación de CO-03 Enel | 187 C25 en 29 fichas |

Son denominadores diferentes, con superposiciones. No sumarlos ni imponer que el total de nuevos IDs sea 82, 126, 180, 237 o 511. El censo de las cláusulas originales muestra que el universo de G2 a gestionar **no necesariamente se agota en los 99 antecedentes históricos ya inventariados**. Reconstruye el alcance y explica la diferencia. No deduzcas una nueva ficha por cada fila, por cada literal ni por cada ocurrencia de una comuna. Las cifras se deben reproducir antes de reportar; si cambió el corte, explica el delta.

El maestro V5 tiene 839 fichas Automático/Trabajado, 8 Automático/Pendiente, 8 Manual/Pendiente y 2 Insuficiente/Pendiente. Pendiente es un estado de seguimiento, no un curso de tratamiento. Algunas fichas Trabajado aún tienen alcances sin resolver. Reconciliar ambos libros.

## 4. G2: regla definitiva de negocio e incorporación al universo de gestión

### 4.1. Acción sobre el comentario de cálculo

Una observación CEN de comuna sobrante (G2, CO-09) proviene de nuestra comparación interna con la declaración habitual. **No se levanta como inconsistencia en el comentario de cálculo.** No hace falta una respuesta de la distribuidora ni demostrar que el sobrante constituye un consumo erróneo para retirar esa observación administrativa. Precisamente es una inconsistencia interna que no salió a consulta originalmente.

- Retirar la cláusula histórica de sobrante de AO, aunque la fila no tuviera una consulta CO emitida o el inventario anterior no hubiera cubierto ese C25. La fuente para esta actuación documental es la observación interna original y su contexto de cálculo, no una respuesta inventada.
- Si no queda ningún otro respaldo o cláusula legítima que conservar, dejar `NO APLICA`. Si coexiste una justificación de falta G3, una explicación técnica acreditada G1, otra cláusula válida o una cuestión sin resolver que deba conservarse, retirar sólo el sobrante histórico. Componer el resultado por C25/campo una única vez.
- **No borrar una explicación de la Dx. sobre afectación excepcional CO-03 o la declaración H/E CO-04 por parecerse a un sobrante.** No cambiar los consumos ni las comunas físicas. No reabrir CO-08 ni fabricar respuestas.
- Revisar todos los C25, especialmente los 47 con G2 residual, incluidos C25-1596, C25-4304, C25-5074, C25-5499 a 5504, C25-6539/6540. No dejar como Manual estos casos sólo por no contar con una consulta original, por faltar el vínculo de un catálogo antiguo o por tratarse de una cláusula multicommuna. Si existe una ambigüedad real de segmentación o atribución que impide separar una observación de un respaldo técnico, conservar éste, declarar Manual con evidencia y pregunta concreta. No eliminar a ciegas texto válido para alcanzar una cifra de cero.
- No eliminar por esta regla los 9 CEN G1 relativos a falta de pronunciamiento. Cuando se acredita un listado válido y su destino, retirar G1 según CO-01 a CO-05. Si no existe respuesta válida o el alcance sigue sin acreditarse, conservar la cuestión no resuelta, asociarla a un caso Manual y no declarar una respuesta inexistente. Inventariar y justificar individualmente todo CEN residual; no agregar observaciones genéricas nuevas en AO.

### 4.2. Nuevos IDs CO reales, agregados al final

**El ID Comuna identifica un caso de gestión; no exige que haya existido una consulta externa.** Esta es la nueva definición autorizada. No conservar la regla V5 que dejaba los G2 exclusivos con AV vacío.

1. Recupera los DXI históricos G2, referencias GC, ficha/clave, comunas, C25 y observaciones originales (AO H1, BO 02, inventario G2, antecedentes). Contrasta el universo completo de cláusulas G2, incluidas las que quedaron fuera de dicho inventario. Reutiliza el DXI histórico persistente si existe. Para una inconsistencia interna realmente no registrada, crea una identidad persistente con el mismo criterio de casos del proyecto, basada en el antecedente y su alcance, no en la fila. No inventes una consulta ni una respuesta para obtener un ID.
2. Asigna a cada caso G2 interno distinto que no tenga ID CO propio un **ID Comuna adicional de la misma serie CO**. En el corte actual los existentes son CO-001 a CO-857; comienza después del máximo real comprobado (CO-858 si no hubo cambios concurrentes). Mantén un registro versionado y determinístico `DXI/referencia de origen → ID CO → clave/alcance → C25 → comunas`, reutilizable en futuras iteraciones. Agrupa por caso e identidad, no por C25 o por cada comuna repetida. No fusionar casos por homonimia. Cuando exista G2 coexistente con G1/G3, conserva el ID original y agrega el nuevo ID G2 si es una inconsistencia independiente. No dupliques un G2 que ya tenga un ID CO propio.
3. **Añade las filas nuevas al final de la hoja Comunas del Libro Maestro de Gestión**, después de los 857 casos originales, sin renumerar, reordenar ni eliminar los originales. Usa la estructura y las columnas existentes, mantén formatos, filtros, navegación, controles y funciones. En `Consulta realizada` (columna D) indica expresamente: «Inconsistencia interna de comunas sobrantes (G2). No fue consultada a la Empresa Distribuidora en la solicitud original.» En E, Automático cuando el retiro proceda; F según la gestión realmente ejecutada; G, grupo/casuística, comunas, procedencia interna, retiro realizado en AO, número de C25, conservación de consumos/respaldos y referencia al libro de nuevas consultas. No precargar firma, responsable ni auditoría ficticia. El vínculo del ID debe llevar a un antecedente verdadero y accesible, no a una fila de respuesta inexistente en 01. Los campos humanos de los casos nuevos quedan editables y sin aprobaciones inventadas.
4. Proyecta en AV de cada C25 intervenido los **IDs CO reales y pertinentes**, incluidos los nuevos IDs internos G2. Si coexisten varios, usa el separador vigente ` | `, en orden estable y sin duplicados. Cada ID debe existir en el maestro. No escribir `Gestión CO: C25-...`, `G2 histórico: GC-...`, URL o #gid como ID. Las referencias GC se conservan en evidencia, no reemplazan al CO. AV se entrega como texto literal. C25-4631, HIJUELAS, debe contar con su ID CO interno real y rastreable a GC-AF5D72D545 / `G2_Comunas_Sobrantes!142` / ficha D-522DAA2FF019; el AO debe seguir NO APLICA.
5. En `Libro de nuevas consultas de Comunas.xlsx`, hoja existente `Consultas de comunas`, incorpora los G2 internos como **sobrantes**, con el ID CO correspondiente, las comunas y la indicación de que no se consultaron originalmente. Mantén un formato común y claro; usa los campos vigentes para identificación, origen/observación y estado, sin generar otro libro o una tercera hoja. No confundir inventario/gestión interna o borrador de consulta con emisión real. Evitar duplicados de los sobrantes que ya figuren, vincular el registro existente al nuevo ID cuando corresponda. Si un caso ya tiene respaldo suficiente, mostrar la condición sin crear una consulta redundante. No enviar consultas ni contabilizar las filas como DXQ históricas emitidas; su eventual envío es una decisión posterior.
6. Reconciliar el universo en maestro, resumen, manifestación de casos, evidencia, libro de consultas y 02A. Preservar los 2.145 DXI originales de H1 y las 857 fichas CO originales como corte histórico; informar por separado los nuevos casos internos incorporados y el total vigente de gestión. **Las 1.057 DXQ históricas no aumentan por registrar G2 internos.** Distinguir diferencias por comuna, fichas/DXI, C25, borradores y consultas realmente emitidas. No modificar el canon histórico aprobado: versiona la ampliación de gestión y su contrato vigente.

Ejemplo de G, sujeto a resultados reales: «G2 – CO-09. Inconsistencia interna de comuna sobrante LA CALERA, no consultada a la distribuidora. Se retira la observación histórica del comentario de comunas en el registro C25-4631; queda NO APLICA. Se conservan los consumos y se registra el sobrante en el libro de nuevas consultas.»

## 5. Resolución de las reservas G3 revisadas y acordadas

Las siguientes correspondencias fueron revisadas por caso y aceptadas por el usuario para este encargo. Antes de ejecutar, vuelve a cotejar los antecedentes originales y el corte vigente, sin ampliar su alcance. Se autorizan cambios de comentario/gestión e identificación CO, **no de identidad eléctrica**.

| Caso | C25 revisados | Acción aprobada si el cotejo confirma los antecedentes |
|---|---|---|
| CO-010 MALLERMO, CGE/ALCONES, barra 3152, paño 26438 | C25-7086 a C25-7089 | LD con nombre PICHILEMU, mismo alcance eléctrico y comentario consultado sobre LA ESTRELLA/PAREDONES. Acreditar para CO-010, aplicar CO-08: retirar sólo esa cláusula; NO APLICA si no queda otra. Preservar los C25-7084/7085 ya tratados. |
| CO-011 PICHILEMU, CGE/ALCONES, barra 552, paño 26440 | C25-1975 a C25-1978 | LD con nombre MALLERMO, mismo alcance eléctrico y comentario sobre LA ESTRELLA/PUMANQUE/SANTA CRUZ. Acreditar para CO-011 y aplicar CO-08. Conservar otros destinos legítimos. |
| CO-016 CHILLANCITO / CO-015 CENTRAL, CGE/ANDALIÉN, barra 139 | C25-0269 y C25-0270 | No son destinos de PENCO del paño 32585 de CO-016. Pertenecen al paño 494 y contienen la cláusula FLORIDA, consultada en CO-015. Acreditar CO-015, aplicar CO-08 para FLORIDA; retirar reserva incorrecta CO-016. No cambiar el nombre CHILLANCITO ni otros campos eléctricos. |
| CO-047 PUERTO, CHINCHORRO | C25-6320 | Candidato de contexto: paño 21970 frente al consultado 21974, episodio 26-02 09:04, AO H1 NO APLICA. Excluir de CO-047; no modificar AO ni asignar CO-047. Conservar otros casos reales que pudieran corresponder independientemente. |
| CO-083 CHALLAY, HOSPITAL | C25-0165 | Candidato de contexto: paño 33030 frente a 919, AO H1 NO APLICA. Excluir de CO-083 sin escritura ni atribución falsa. |
| CO-219 LONGOTOMA, QUINQUIMO | C25-0452 | Candidato de contexto: paño 1441 frente a 1440, AO H1 NO APLICA. Excluir de CO-219. Mantener respaldo de transferencias de CABILDO/LOS VILOS/PETORCA en destinos válidos. |
| CO-281 NANCUL, CGE/VILLARRICA, barra 203, paño 1707/E4 | C25-0751 | Diferencia ANCUL / ?ANCUL / NANCUL; mismo alcance eléctrico y cláusula GORBEA/LONCOCHE; AV de H1 CO-281. Restituir CO-281 y aplicar CO-08. No modificar el nombre físico ANCUL. |

Resultado de referencia: 14 C25 examinados, 11 tratamientos acreditables y 3 candidatos de contexto excluibles. No forzar cifras si aparece evidencia contradictoria: conservar el alcance real como Manual y explicarlo. Los 13 DXQ que compartían esas reservas no equivalen a 13 C25 ni a nuevas consultas. Actualizar la base habitual para las exclusiones CO-08 con su vigencia y fuente; no reconstruir H completo a partir de C.

**Regla transversal de correspondencia:** para el comentario CO de un LD se admite discrepancia de nombre si Dx, S/E, barra, paño, episodio y cláusula/comuna consultada acreditan inequívocamente su correspondencia; comprobar identidad del alimentador consultado mediante la evidencia compuesta, sin transferir el tratamiento a homónimos, a otros paños o a otra consulta. La discrepancia ortográfica ANCUL se acepta por su evidencia concreta, no por coincidencia difusa general. Mantener controles de MALLERMO/PICHILEMU, CENTRAL/CHILLANCITO, G3-A, LLUTA/BOCATOMA, MAESTRO PALOMO/LO MARTÍNEZ, y límites de alcance horario. Las nuevas coincidencias de naturaleza distinta a la aprobada se presentan para decisión, no se liberan unilateralmente.

## 6. Manual significa gestión humana, no una categoría nueva

### 6.1. Estados y campos existentes

- `02A` conserva las cuatro columnas BB:BE (no agregar ninguna): BB grupo/casuística, BC curso, BD aplicación binaria, BE valor original íntegro H1. En BC usar `Automático` o `Manual` según corresponda. No usar `Pendiente` como tratamiento, ni variantes de texto tales como «Automático | Pendiente», ni cadenas redundantes de códigos o tratamientos. Conservar la clasificación `Insuficiente` sólo para las respuestas que ya fueron expresamente definidas así (CO-187 y CO-209), con gestión manual concreta en el maestro; no crear nuevas clases sin acuerdo. Distingue recepción, suficiencia y curso en la evidencia. Si quedan acciones manuales y automáticas coexistentes, el tratamiento agregado del registro o ficha es Manual mientras falte decisión, con los alcances automáticos efectivamente ejecutados identificados en G y en el plan. No convertir una actuación válida parcial en una falsa resolución total. BB identifica códigos distintos sin repetir CO-09 por cada comuna.
- `03`, E = tratamiento según la clasificación acordada; F = **estado de avance** según su catálogo existente. `Pendiente` puede aparecer como estado F para trabajo humano que falta, no en el campo de tratamiento E ni BC. Un caso automático ya ejecutado o ratificado en su alcance completo puede figurar Trabajado (no equivale a cierre auditado); el caso con gestión manual restante debe reflejarlo en E/F/G. No sobrescribir estados humanos legítimos sin conciliación ni fabricar aprobación/revisión.
- BD es estrictamente `APLICADO` / `NO APLICADO` dentro del ámbito CO. `APLICADO` acredita una corrección válida vigente materializada en AO respecto de la referencia H1, no un cambio de AV, de H, de metadatos, una ratificación sin escritura, ni la mera reversión de una escritura errónea de V4/V5. Si AO volvió al original H1 y no queda una corrección de negocio efectivamente materializada en el comentario, `NO APLICADO`; la rectificación de H o el retiro de una intervención errónea se explica en G/evidencia. Si hay corrección independiente válida y otra acción Manual en una fila, BD puede ser APLICADO respecto de la corrección real, pero BC es Manual y G explica el alcance restante. Registrar por separado los deltas H1→V6 y V5→V6, incluidos reversiones y mejoras. BE conserva el original exacto H1 ante cualquier reejecución, incluido vacío real.
- Ningún C25 con actuación CO (BB/BC/BD/BE que acrediten gestión) debe quedar sin un ID CO real en AV que exista en el maestro. Un candidato de contexto excluido no recibe metadatos ficticios ni tratamiento Manual por una consulta que no le correspondía; conserva otros IDs/actuaciones independientes si existen. Fuera de ámbito CO, las cuatro columnas quedan vacías. No borrar el ID original válido por faltar acreditación de aplicación. Revisar las 237 filas auditadas y las 7 pérdidas de H1, así como todo el universo. No crear IDs ficticios para ocultar una relación incorrecta.

### 6.2. Manuales que no se resolverán unilateralmente

Conservar/restaurar las referencias de los siguientes casos y presentar la pregunta técnica en el maestro G y la evidencia, sin generar otro libro operativo. No transformar un candidato excluido en nuevo caso manual sin una inconsistencia real. Si faltan otros casos tras aplicar las reglas aprobadas, Manual con idéntico criterio.

| Caso | Antecedente a conservar y gestión de ingeniería |
|---|---|
| CO-036 LOS MOLLES | C25-5855, AV original CO-036; S/E emitida 2163 frente a calculada 578. Barra 1644, paño 28928, MONTE PATRIA. Mantener Manual y CO-036 hasta validar la correspondencia; no declarar la respuesta como tratamiento acreditado sobre el C25 sólo por coincidencia de otros campos. |
| CO-378 HELSBY | C25-4801 a 4805, AV original CO-378; S/E emitida 676 frente a calculada 794, barra 1030, paño 33438, LAS CONDES. Mantener Manual y CO-378; no marcar APLICADO por revertir la eliminación indebida del CEN de H1. |
| CO-337 EMELCA 52C4 | H CASABLANCA; un RE con comuna SIN INFORMACION y tres LD CASABLANCA según corte revisado. Validar listado/identidad y tratar únicamente lo acreditado. La comuna física faltante requiere gestión Manual y explicación; no inventar comuna, no confundir SIN INFORMACION con una comuna real. |
| CO-002 LA OBRA | Falta acreditar pronunciamiento y conciliar paño. Cambiar curso Pendiente a Manual. Mantener seguimiento documental real y no afirmar respuesta nueva. |
| CO-054, CO-132, CO-255 | Titularidad G1-A: Manual. Conservar antecedentes de candidatos LD y restricciones de misma distribuidora y subestación. No reasignar. |
| CO-187, CO-209 | Respuestas G1-B expresamente insuficientes por homonimia; conservar esa suficiencia y una actividad de revisión manual, sin homologar ni cerrar. |
| CO-282 VILLA DULCE, CO-285 MAITENES | Manual. Preservar los dos registros propuestos, CPPH 0 válido, diferencias de paño y posibles duplicidades. No efectuar altas ni rectificar consumos. |

Para cualquier Manual, dejar visible **qué falta decidir, por qué, qué registros y fuentes están implicados y qué alternativa se puede revisar**. El estado no sustituye la explicación. No esconder decisiones de negocio sin resolver detrás de «reserva histórica» o «Pendiente». No eliminar un respaldo existente únicamente porque falte una nueva ratificación. Preservar literalmente lo que siga siendo pertinente o deba analizarse, sin atribuirlo a una respuesta nueva.

## 7. Maestro 03: coherencia de toda actuación y explicación en G

Mantén el diseño y columnas existentes. La única ampliación de filas es la incorporación de casos G2 internos acreditados al final de Comunas, no nuevas hojas de gestión ni rediseño de columnas. Actualiza la hoja existente `Casuísticas CO`: primero definición breve de G1, G2, G3; luego subcasos CO-01…CO-09 (06A/B), variantes de correspondencia y manuales. Explicar G2 interno no consultado y las nuevas correspondencias, sin complicar el índice.

La columna G `Resultado automático` de **cada caso, incluidos los nuevos G2**, contiene texto visible, claro, generado desde la actuación real. Iniciar con grupo/casuística; describir en prosa qué se hizo, comunas, fuente, destino, cantidad de C25 únicos con escritura/ratificación, si hubo actualización de H, y referencia a gestión complementaria. Para Manual, indicar acción automática parcial si existió y pregunta de ingeniería restante. Para G2 interno, declarar que no fue consultado en la emisión original. No usar texto #gid, identificadores de navegación, enlaces como sustituto de prosa, frases genéricas ni simples conteos. Conservar H:K y demás campos humanos, comentarios, validaciones y enlaces legítimos; no regenerar ciegamente desde H1. Los enlaces a casos nuevos deben resolver en los productos reales (por ejemplo a la fila del libro de consultas con el antecedente interno), no apuntar a una respuesta inventada.

Conciliar por ID todos los C25 tratados con el maestro, no sólo aquellos que tenían CO en H1. Detectar fichas Trabajado que aún requieran decisión manual. Comparar E/F/G y evidencia con BC/BD/BB/AV de cada destino, y distinguir una consulta histórica acreditada de una actuación interna. Mantener hipervínculos fiables, prosa visible al abrir y guardar, y las contribuciones humanas. Actualizar los resúmenes existentes y sus denominadores para que incluyan los nuevos casos internos sin confundirlos con respuestas. No crear libros operativos de pendientes: la gestión está en el maestro y la evidencia técnica.

## 8. Regresión obligatoria: proteger lo que V5 corrigió

La distinción transversal es **observación histórica CEN ≠ respaldo técnico Dx**. Conserva en todas las distribuidoras las reglas validadas en V5, no restaures la eliminación masiva de V4:

| Control | Resultado requerido |
|---|---|
| CO-01 | Listado habitual válido sin diferencias: resolver G1 y NO APLICA si no queda otra cláusula. |
| CO-02 CAMILA CO-338 | H VITACURA/LO BARNECHEA y afirmación de afectación de VITACURA, sin inventar exclusividad; diferencia no respaldada queda para gestión. |
| CO-03 CENTENARIO CO-380, HUINGANAL CO-508, LO PINTO CO-400 y todos los equivalentes | Preservar los 187 C25 de las 29 fichas de Enel con respaldo de afectación excepcional; aplicar el criterio a cualquier Dx. No convertir respaldo en observación de sobrante. |
| CO-04 COPIHUES CO-716, W MARTINEZ CO-435, LO ENCALADA CO-766 | Explicar conjuntos habitual y afectado durante el evento, cuando acreditados; no truncar la declaración. |
| CO-05 SELVA OSCURA | Actualizar H y resolver G1; consultar PERQUENCO sin inventar no afectación. |
| CO-06A/B ROMERAL TENO, FLOR DEL LLANO, PORVENIR, RED PELARCO | Preservar/precisar respaldo de no afectación por topología y su temporalidad; no extender causal a otra comuna sin fuente. Ratificación literal sin escritura si ya es suficiente. |
| CO-07 | Conservar transferencias de carga previas al evento con alcance exacto. |
| CO-08 | Rectificar únicamente cobertura interna acreditada, retirar su explicación de AO, preservar cualquier respaldo coexistente. |
| CO-09 RED COIHUECO/RED PINTO y demás | Retirar exclusivamente el sobrante histórico; preservar CHILLÁN/CHILLÁN VIEJO y otras justificaciones válidas. |

Revisa todas las variantes de comentarios nuevos o modificados por V6, y concilia el censo completo de 7.656 AO. No aceptar una reducción de textos sólo por desaparición de palabras. No emplear expresiones «interpretado», «la respuesta identifica ... y sustenta» o prosa mecánica cuando se puede exponer fielmente lo declarado. No inventar afirmaciones de afectación ni fechas. Preservar valores originales, vigencia, fuentes DESA/Litoral y los 39 C25 G3-A previamente acreditados. No aumentar consultas artificialmente.

## 9. Bloqueo técnico: la ligera debe funcionar de verdad

El usuario abrió V5 y observó `#REF!` en AQ (IDENTIFICADOR SUMINISTRADOR), AT (¿Se requiere en el reporte?) y AU (¿esta en suministradores?), además de un encabezado BA que se visualizaba como otro ID LD. La comparación binaria local independiente de H1 y V5 descargados (huellas coincidentes) encontró las nueve hojas originales, igual visibilidad (seis ocultas), mismas fórmulas originales y valores almacenados, sin #REF! almacenados en los registros inspeccionados. Los únicos componentes OOXML distintos fueron `xl/tables/table2.xml`, `xl/worksheets/sheet3.xml` y `xl/worksheets/_rels/sheet3.xml.rels`; BA4 y su nombre de tabla son `ID registro` en los binarios, aunque la captura del usuario no lo muestra así. Esto **no acredita** que Excel pueda abrir y recalcular la candidata. No atribuir la causa a Excel/Drive ni a un componente concreto sin prueba.

- Tomar como patrón técnico el binario H1 02A exacto del manifiesto, incluido BD Consolidado con columnas A:AU y seis auxiliares AV:BA, las nueve hojas, tablas, relaciones, nombres definidos, estilos, tipos y fórmulas (122.496 en los registros C25). H1 tiene tabla `BD_Consolidado` A4:BA7660; V5 A4:BE7660. Reproducir la candidata a partir de una copia estructuralmente fiel de H1 o corregir el escritor de V5 con una estrategia equivalente verificada, aplicando el plan CO consolidado de V6 y conciliando ediciones humanas legítimas de la versión vigente. No sobrescribir el original ni resetear ramas. No reconstruir hojas soporte desde tablas de valores ni materializar fórmulas para ocultar errores.
- Inspeccionar las partes modificadas, nombres y rangos de tabla/autofiltro, encabezados y su unicidad, identificadores de columnas de tabla, fórmulas estructuradas y matriciales, relaciones, nombres definidos, referencias internas, cadenas y cachés, hojas ocultas y vínculos. BA debe mostrar `ID registro`, AV `ID Comunas`, BB:BE los cuatro encabezados aprobados. Conservar las posiciones y valores/fórmulas de los campos protegidos A:AU salvo AO, AW:BA, y las hojas de soporte. El alcance autorizado para celdas de datos es AO, AV, BB:BE; las reparaciones de estructura no pueden alterar la lógica de cálculo.
- Aislar el fallo con copias de prueba si procede: H1 exacta; H1 con sólo AO/AV modificadas; extensión BB:BE y tabla; candidata V6. Comprobar si la divergencia aparece al abrir la descarga original XLSX, durante conversión/guardado en Drive/Sheets o al recalcular en Excel. Si H1 también falla, documentar que el problema no está acreditado como regresión y aislar la causa. No pedir una revisión histórica completa sin necesidad.
- **Prueba funcional de aceptación:** abrir H1 y V6 como copias XLSX originales en Excel de escritorio autorizado, sin reparación de archivo; verificar encabezados, navegación, filtros, hojas auxiliares y resultados de fórmulas, especialmente AQ/AT/AU antes y después de un recálculo en copia y de guardar/reabrir. Comparar errores y resultados con H1; cero errores de referencia nuevos, fórmulas y lógica intactas. No se trata del recálculo oficial ni de certificar EnS. Verifica también la prosa G y vínculos del maestro en el flujo habitual de Office/Drive.
- Si el entorno cloud carece de Excel nativo, no fingir que ejecutó esta prueba, no usar sólo openpyxl/valores cacheados ni un motor alternativo como equivalencia. Entregar los demás resultados verificados y una instrucción corta reproducible para que el usuario abra las copias de H1/V6 y compruebe AQ/AT/AU, BA y el maestro. Registrar **validación funcional pendiente de aceptación del usuario** (estado de la entrega, no tratamiento CO). No declarar V6 apta para merge hasta acreditar esta prueba. No gastar recursos intentando acceder a software inexistente ni alterar fórmulas sin aprobación.

## 10. Entregables, publicación y continuidad

Publicar los productos operativos vigentes, preservando los cuatro libros de V5: `02A BD Consolidado de trabajo.xlsx`, `03 Libro maestro de gestión.xlsx`, `Libro de nuevas consultas de Comunas.xlsx` (exactamente dos hojas: Comunas habituales / Consultas de comunas), `Planilla de registros propuestos para incorporación.xlsx` (dos propuestas, cero altas). Mantener 01 consolidado de respuestas como archivo compañero para navegación, sin inventar respuestas ni modificar su universo histórico. Si ya está versionado por huella, reutilizarlo en Git con referencia exacta y publicar junto a los libros cuando haga falta. No crear otros libros operativos. El plan, registro de IDs, inventarios, pruebas y preguntas de revisión quedan en el paquete técnico y documentación.

Nueva carpeta independiente **V6** en Drive y ruta versionada `resultados/hito2-1-comunas-v6/` en GitHub `desarrollo`. Preservar V3/V4/V5, sus manifiestos y productos. No sobrescribir archivos o IDs de Drive anteriores. Publicar todos los resultados operativos autorizados, verificar descarga y hashes Git/Drive, manifiesto y enlaces. Conservación de históricos, no reabrir H1. Usar nueva ruta de salida, no editar originales en Drive.

Actualizar `AGENTS.md`, `REGLAS.md`, `DECISIONES.md`, `ESTADO.md`, `DATOS.md`, la regla CO correspondiente (`docs/reglas_negocio/comunas_post_auditoria_v6.md` o sucesor claro), contratos y **`docs/CONTINUIDAD_NEGOCIO_25F.md` durante la ejecución**. Registrar expresamente las decisiones sustituidas: IDs CO internos adicionales, G2 no consultado, diferencia entre tratamiento y estado, correspondencias G3 aprobadas y verificación funcional. Preservar fundamentos y ejemplos de V5. Dejar punto de reanudación por avance publicado, commit real y estado de las pruebas. No declarar aprobación ni cierre operativo de H2.1.

## 11. Pruebas focalizadas y matriz de aceptación

Ejecutar y documentar en copias aisladas, con entradas reales y variantes negativas. El verificador debe ser independiente del plan generado en cuanto al universo de casos, claves, C25 y cláusulas; no limitarse a cotejar un resultado consigo mismo. Actualizar las pruebas obsoletas que exigían AV vacío en G2 o Pendiente como curso, dejando evidencia de qué decisión cambió. No retirar pruebas de integridad o regresión para hacer pasar el resultado.

| Control | Resultado exigido |
|---|---|
| G2 histórico completo | Censo de las observaciones originales y actuales, 99 diferencias/82 DXI de partida y demás antecedentes no cubiertos; toda cláusula inequívoca de sobrante retirada, incluso sin consulta original. Coexistencias protegidas; excepciones Manual sólo por impedimento material documentado. |
| Nuevos IDs y maestro | Todos los casos internos adicionales con ID CO auténtico, correlativo posterior a los existentes, fila al final, indicación explícita de inconsistencia interna no consultada, G en prosa, fuente y C25. IDs históricos originales preservados; sin duplicados. |
| Libro de consultas | Dos hojas; G2 internos identificados como sobrantes no consultados originalmente. Conciliar nuevos, históricos, ya respaldados y borradores; cero duplicaciones; 1.057 DXQ emitidas históricas intactas. |
| AV/BB:BE | Todo C25 con gestión real tiene CO(s) auténtico(s) y correspondencia con maestro. Reconciliar los 237 sin AV, 222 aplicados y 7 IDs originales perdidos. Candidatos incorrectos sin tratamiento ficticio. Cero IDs genéricos. |
| G3 | Comprobar los 14 C25: 11 tratamientos y 3 exclusiones conforme a evidencia; relación y comentario por consulta; no invadir otros alimentadores/paños/episodios. G3-A previamente válidos conservados. |
| Tratamiento y estado | Cero `Pendiente` en BC/E como clase de tratamiento. Reconciliar los 64 C25; lo irresoluble Manual, con pregunta visible y vínculo real. Mantener la suficiencia histórica de los dos G1-B expresamente acordados. Estados F sólo según avance real; no dejar una ficha con necesidad manual oculta bajo Trabajado. |
| Aplicación | BD sólo APLICADO/NO APLICADO en alcance CO; no marcar por AV/H/metadatos, mera reversión errónea o ratificación. Comparación H1→V6 y V5→V6, coherencia por C25 y por ficha. BE original conservado. |
| AO | Mantener respaldos V5 de Enel y demás Dx; cero pérdidas injustificadas; G2 no se confunde con CO-03/04; todo CEN residual se individualiza y se explica. |
| Integridad | 7.656 C25, 122.496 fórmulas de filas y soportes originales, campos protegidos y otros ejes intactos. Rechazar cambio de identidad eléctrica provocado. |
| Funcionalidad | Prueba real de apertura/recálculo/guardado de copia en Excel según §9, o declarar explícitamente el bloqueo y entregar instrucción de validación. No afirmar que los #REF fueron resueltos sólo por cotejo XML. |
| Maestro | G visible, todos los IDs resuelven, ninguna gestión queda sólo en evidencia inaccesible, sin #gid sustituyendo prosa, navegación y trabajo humano preservados. |
| Idempotencia | Reejecución sobre V6: no crear nuevos IDs para los mismos casos, cero nuevas escrituras injustificadas, cero duplicados de consultas, conservación de BE y aportes humanos, resultados conciliados. |
| Publicación | Carpeta V6 independiente, Git/Drive equivalentes por hash, V5 intacta, manifiesto y continuidad coherentes, main intacta. |

Variantes negativas mínimas: un G2 histórico sin DXQ debe obtener ID interno y tratarse, no quedar Pendiente; una cláusula CEN G2 junto a respaldo de afectación excepcional debe perder sólo CEN; G2 con varias comunas en un mismo C25 no multiplica el caso/acción; una relación con CO real pero no pertinente se rechaza; un caso con identidad sin resolver conserva su ID y curso Manual sin escribir un respaldo nuevo; un candidato de contexto NO APLICA no recibe gestión artificial; una variante de LLUTA con alcance horario restringido no invade el otro grupo; un cambio a AO revertido exactamente a H1 no se cuenta como corrección vigente; una segunda ejecución no renumera G2 ni borra decisiones humanas. Ejecutar regresiones pertinentes de V5 y anteriores, distinguiendo las pruebas históricas, las ejecutadas sobre V6, las fallidas, omitidas y no ejecutadas. No imponer un número arbitrario de tests ni afirmar que pasó una prueba omitida.

## 12. Informe de entrega y asuntos que debemos conversar

Entrega un informe corto, legible y verificable, con enlaces a carpeta V6, manifiesto y commits reales. Incluye:

1. Delta V5→V6 y H1→V6: número de IDs G2 internos nuevos, DXI históricos reutilizados, diferencias por comuna, C25 intervenidos/ratificados y excluidos, total de fichas del maestro, consultas históricas y nuevos registros del libro de consultas (sin confundir denominadores).
2. Mapa reproducible de los nuevos CO y sus filas del maestro/libro de consultas; conciliación exhaustiva de los 237 AV vacíos, los 7 IDs perdidos, 64 C25 con curso Pendiente y 56 CEN residuales. Identificar qué desapareció legítimamente, qué se trató, qué se excluyó y qué quedó Manual.
3. Resultado individual de las siete fichas G3 y de CENTRAL CO-015; 11 tratamientos/3 exclusiones esperados sujetos al cotejo. Comentarios anteriores y posteriores, C25 y referencias.
4. **Sección de decisiones que requieren conversación con el usuario:** por cada caso Manual real, ID CO, distribuidora, instalación, paño/alimentador, comunas, pregunta y respuesta/ausencia, C25 afectados, qué se ejecutó y qué no, evidencia y pregunta concreta para decidir. Agrupar por tipo de problema sin perder el detalle. Debe estar respaldado por E/F/G del maestro. No resolver esos casos unilateralmente ni etiquetarlos sólo Pendiente. Los casos manuales legítimos no impiden por sí solos cerrar el desarrollo del automatismo, pero no se pueden ocultar ni contar como resueltos.
5. Comparación de los respaldos técnicos que se conservan y de los CEN que se retiran, matriz de aceptación, pruebas realmente ejecutadas y límites de la prueba funcional de Excel/Drive. Cero cambios operativos oficiales; EnS corregida NO CALCULADO.
6. Punto de reanudación verificable en continuidad. Si el límite de uso se aproxima, publicar un checkpoint coherente con lo verificado y lo que falta, sin presentar una entrega parcial como final.

**No realizar merge a main.** La entrega queda para auditoría independiente y conversación de los Manual; la aprobación dependerá también de comprobar que la planilla ligera funciona efectivamente en Excel.
