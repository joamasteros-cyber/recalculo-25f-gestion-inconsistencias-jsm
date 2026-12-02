# Encargo V7.2 — Regularización documental y entrega final de Comunas

**Proyecto:** Recálculo 25-F · EAF 089-2025 · interrupción 2451.
**Repositorio oficial:** `https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias`
**Rama de trabajo:** `desarrollo`. **No hacer merge a `main`.**
**Naturaleza:** corrección estrictamente acotada posterior a la auditoría independiente de V7.1. No es una nueva iteración de reglas de negocio ni de tratamiento de AO.

## 1. Mandato y referencias verificadas

La auditoría independiente V7.1 comprobó que las decisiones de ingeniería sobre Comunas quedaron correctamente implementadas. El usuario acepta realizar la última regularización de consistencia y entrega. Ejecutar las correcciones descritas en este encargo y entregar los productos efectivamente corregidos, no solamente un plan.

| Referencia | Identificación |
|---|---|
| Corte V7.1 auditado en `desarrollo` | `5ad6fdc4fa53f53b85d1b67b32c1d7add5d264f6` |
| Implementación V7.1 | `7199b11e6dc8f8b148f52d24329247297100543a` |
| V7 anterior a la regularización | `61ace74a30047b3c0d6b2143cac28d336cb35bdb` |
| H1 V8.2.1 aprobado en `main` | `84c106d7eb311364ddf44ef4464e80efbfb737eb` |
| Manifiesto V7.1 | `manifiestos/hito2-1-comunas-v7-1.json` |
| Reglas V7.1 | `docs/reglas_negocio/comunas_post_auditoria_v7_1.md` |
| Resultados Git V7.1 | `resultados/hito2-1-comunas-v7-1/` |
| Carpeta Drive V7.1 | https://drive.google.com/drive/folders/1za4vY0tO412gTxzDuRCbeaoGyi1naKYY |
| Registro persistente de IDs | `manifiestos/catalogo-comunas-v7-1.json` |

Leer `AGENTS.md`, `docs/CONTINUIDAD_NEGOCIO_25F.md`, `docs/PROTOCOLO_CONTINUIDAD_25F.md`, `ESTADO.md`, `DECISIONES.md`, `REGLAS.md`, `DATOS.md` y el manifiesto correspondiente. Recuperar el último `desarrollo` de la organización, verificar remoto de lectura/escritura, HEAD y cambios concurrentes. No operar sobre el repositorio personal histórico. Usar el checkout existente. Si hay cambios o aportes humanos posteriores al corte auditado, cotejarlos y preservarlos; no sustituirlos por una copia anterior ni forzar resultados. Informar cualquier divergencia material.

### Binarios de referencia

| Archivo | ID Drive | SHA-256 del corte auditado |
|---|---|---|
| `02A BD Consolidado de trabajo.xlsx` V7.1 | `19abIpUbK7KeNfOPaRS-1_P99HF80q72_` | `911c60e4960b22d173038643146b064f2f89e0f1222726407eaae48788cd85e1` |
| `03 Libro maestro de gestión.xlsx` V7.1 | `1ef07Vp6RW5muTODCaJYe5lpXkn0j1A2Z` | `3d5861d4cc873f6ca2be6169d1cc00617145be0ebc76c4a82f032897a0f5025d` |
| `Libro de nuevas consultas de Comunas.xlsx` V7.1 | `1d1GUSIVgpV87klWLwlofwmgY7utjG7I3` | `ad31082fe8d1b184c9d1a4a73696748b1f972da6f28c86822afd5725ef5cd20c` |
| `Planilla de registros propuestos para incorporación.xlsx` V7.1 | `1VxDUGMnSwZwFsDrCuKzqhSgfLWFEQWi9` | `09b2a05f6ad62926c77e94cd29137c4a2f4335e30cb49bdfaf46389593cd6336` |
| `Paquete técnico H2.1 Comunas.zip` V7.1 | `1xRhCJEGCUca3LNjanTLQmbm9DPd3Saat` | `e0cd8b5b8b65e279d32b44cd7e298e4727307e81501fabf7491dbc832d9e2424` |
| `01 Consolidado de respuestas.xlsx` exacto de H1, copia V7 | `1IDUjgQ2mPvn4Ek2KO95grnlhCsNS4UcT` | `37fde25294fa7f12c3fd3ac4cc66af8d019e6e949481bd219058694fb25c643c` |
| `02A BD Consolidado de trabajo.xlsx` H1 exacto | `1J367cAclivzskqAdnjbqL_G1bCbbCwph` (copia histórica de desarrollo) | `ba0ef974280ee33454a78fa155a83cbb6a9ccb8b6d6b45da4866d86755d88d26` |

Las referencias de H1 se pueden recuperar desde el commit aprobado y las rutas versionadas. No usar como referencia canónica una copia viva que no coincida con la huella del corte. No intervenir ni reparar publicaciones históricas en este encargo. Las seis descargas V7.1 ya fueron contrastadas por la auditoría independiente; recuperar sólo los insumos necesarios y acreditar nuevamente sus huellas antes de escribir.

Si se adjunta `Auditoria_V7_1_Evidencias.zip`, usarlo como evidencia independiente, no como fuente de nuevas reglas. Este encargo contiene todos los hallazgos accionables y no depende de ese adjunto.

## 2. Alcance cerrado: resultados de negocio que no deben cambiar

**La planilla ligera 02A V7.1 se mantiene íntegramente, byte por byte.** No modificar AO, AV, BB:BE, fórmulas, datos físicos, cachés, formatos ni otros ejes. Tampoco regenerar 02A mediante una biblioteca de Excel que pueda alterar su estructura. Si hay cambios concurrentes legítimos en un corte posterior, preservarlos y documentarlos; para reproducir el corte V7.1 usar su binario exacto. La prueba nativa de Excel se realiza en copias descartables, no sobre los originales publicados.

Preservar el binario de las dos propuestas de incorporación (VILLA DULCE y MAITENES) y el 01 compañero exacto. No ejecutar altas de consumos, exportaciones, despachos de consultas, cambios de potencias, horarios, identidad, suministradores, correcciones manuales ni recálculo oficial. No iniciar H2.2/H2.3. EnS corregida = NO CALCULADO.

Controles del corte V7.1 que deben permanecer:

| Unidad | Resultado verificado |
|---|---:|
| C25 y fórmulas en sus filas | 7.656 / 122.496 |
| Hojas de 02A / ocultas | 9 / 6 |
| Fichas CO / total transversal del maestro | 987 / 2.275 |
| CO históricos / G2 internos V6 / nuevos internos V7 | 857 / 127 / 3 |
| DXQ CO históricas emitidas | 1.057 |
| CO Automático/Trabajado | 975 |
| CO Manual/Pendiente | 10 |
| CO Insuficiente/Pendiente | 2 |
| Gestiones complementarias activas | 175: 125 sobrantes, 9 faltantes, 2 seguimientos, 39 solicitudes de listado habitual |
| Cambios AO V7 a V7.1 | 13 |
| Gestiones retiradas V7 a V7.1 | 8 |

Los 13 C25 modificados en V7.1 son `C25-0017`, `C25-0019`, `C25-4358`, `C25-4359`, `C25-4360`, `C25-4605`, `C25-4606`, `C25-4615`, `C25-4616`, `C25-4635`, `C25-4636`, `C25-6828` y `C25-7192`. No agregar ni revertir modificaciones. Conservar el retiro archivado de las ocho diferencias de CO-945, CO-954, CO-955, CO-957, CO-959, CO-963, CO-964 y CO-965. No reactivar esas consultas. Conservar todos los CO/GC/DXQ/C25 auténticos y la trazabilidad de actuaciones coexistentes.

Mantener las decisiones ya auditadas de ARTIFICIO, LA PALMILLA, VOLCAN, SAN JOSE DE MAIPO, CANADA, CUQUIMO, EMELCA, LO CAMPO y COELEMU; y las conservaciones de SAN PABLO, RIO BUENO, SAN ANTONIO, MAICOLPUE, TROSCO e HIJUELAS. No extender respuestas entre alimentadores o subalimentadores por compartir paño, barra o subestación. No volver a discutir ni rediseñar las casuísticas G1/G2/G3 ni los 68 históricos. Preservar los 47 CO-02, 187 CO-03, diez CO-04, 44 CO-05, 12 LuzParral, 280 homologaciones CO-07 y 17 retiros CO-10, en su alcance vigente V7.1.

## 3. Correcciones obligatorias de la auditoría

### 3.1. V71-01 — Resultado vigente de G: retirar la pregunta territorial resuelta de CANADA

**Localizador de referencia:** `03 Libro maestro de gestión.xlsx`, hoja `Comunas`, `G256`, CO-255; localizar por ID CO y verificar el C25, no por la fila fija. Afecta a C25-4358, C25-4359 y C25-4360. CGE, SANTA RAQUEL, S/E 724, barra 963, paño 4365, CANADA. Coexiste CO-959 (G2 interno).

En V7.1 AO ya está correctamente en `NO APLICA` en los tres C25 y la titularidad permanece Manual. Sin embargo, G y `preguntas-manuales-v7-1.json` conservan como pendiente:

> ¿El antecedente territorial permite distinguir FLORIDA y LA FLORIDA para CANADA antes de su revisión de titularidad?

Esa pregunta quedó resuelta por la confirmación del usuario de que **para esta identidad específica la diferencia correspondía sólo al artículo**. La respuesta original de CGE (CO-255-01; `CGE/CGE_Comunas Resp.CGE.xlsx`, `Comunas sin Registro Previo!6`, K6 = N/A, L6 = «No corresponde a un alimentador de CGE») acredita la negativa de titularidad, no un listado habitual ni la rectificación territorial. La confirmación del artículo es de ingeniería, no de CGE ni de Enel.

**Resultado esperado:** recomponer G de CO-255 con un único resultado actual, claro y operativo. Retirar la pregunta territorial del universo de pendientes y de cualquier tarea activa o pregunta Manual que la reproduzca. Conservar su antecedente histórico y documentar que fue resuelto por la decisión V7.1. No eliminar la pregunta de titularidad, ni posibles antecedentes de identidad/asociación de LD pertinentes a esa gestión. Mantener CO-255 `Manual/Pendiente`, CO-959 con su tratamiento automático ya ejecutado y su gestión G2 archivada. No alterar AO, Z, identidad de consumo, titularidad ni trasladar la respuesta de Enel CO-788.

Prosa orientadora, conservando los antecedentes de negocio pertinentes:

> Ingeniería confirmó que, para CANADA de CGE en SANTA RAQUEL, la referencia a FLORIDA correspondía a LA FLORIDA por una diferencia en el artículo. Se retiró la falsa ausencia y se archivó la observación de sobrante asociada; el comentario de Comunas de los tres C25 quedó en NO APLICA. La titularidad del alimentador continúa pendiente de conciliación, dado que CGE informó que CANADA no corresponde a un alimentador suyo. No se extendió la respuesta de Enel a estos registros.

La tarea Manual vigente debe preguntar por la acreditación de titularidad y, si corresponde, la asociación del consumo LD al RE de la misma instalación y empresa. No preguntar nuevamente si FLORIDA y LA FLORIDA eran distintas en este caso. No afirmar que las comunas son equivalentes globalmente.

Actualizar el registro de preguntas Manual vigente en el paquete técnico V7.2 y todos los productos actuales que lo consuman. En evidencia histórica se permite conservar la pregunta original marcada como **resuelta/reemplazada**, no como tarea activa.

### 3.2. V71-01 — Tres contadores de modificaciones de AO obsoletos en G

La auditoría reconstruyó los destinos y comparó directamente el AO vigente V7.1 con AO H1, por C25. Los valores almacenados en G conservan resúmenes anteriores que no representan el corte actual.

| CO | Alimentador | G de referencia | C25 del alcance | Cifra desactualizada | Cifra vigente frente a H1 |
|---|---|---|---|---:|---:|
| CO-036 | LOS MOLLES | G37 | C25-5855 | 0 | **1** |
| CO-337 | EMELCA 52C4 | G338 | C25-6828 a C25-6831 | 3 | **4** |
| CO-378 | HELSBY | G379 | C25-4801 a C25-4805 | 0 | **5** |

- LOS MOLLES: se precisó un AO al reconocer que sí se recibió cobertura MONTE PATRIA; continúa Manual porque falta acreditar la correspondencia entre las S/E 2163 y 578. No resolver la identidad ahora.
- EMELCA: tres LD ya se habían tratado en CASABLANCA y el cuarto cambio corresponde a la precisión editorial del RE C25-6828, cuya comuna física permanece SIN INFORMACION. La distribuidora sí respondió CASABLANCA. Mantener la pregunta Manual relativa al RE; no asignarle CASABLANCA por inferencia.
- HELSBY: cinco AO precisados porque existe respuesta de cobertura LAS CONDES; permanece Manual la correspondencia entre las S/E 676 y 794. No resolver la identidad ahora.

Los desfases de LOS MOLLES y HELSBY ya existían en V7; EMELCA incorpora el cambio editorial de V7.1. Corregir los tres valores **a partir del cómputo efectivo**, no de una sustitución global de números.

**Regla transversal:** revisar los resultados G del eje Comunas y todos sus contadores que se presentan como vigentes, contrastándolos con los destinos acreditados y los binarios reales. Mantener separados: número de C25 distintos, cantidad de escrituras respecto de H1, delta frente al corte anterior, número de consultas y número de fichas; no sumar dos veces registros compartidos. Si un texto contiene cifras históricas válidas, conservarlas con su versión claramente identificada o trasladarlas a evidencia histórica. No reescribir 987 resultados por estilo: intervenir exclusivamente inconsistencias demostradas y documentar el alcance.

### 3.3. V71-02 — Lenguaje de confirmación, no de interpretación abierta

El literal «FLORIDA se interpreta como LA FLORIDA sólo en esta identidad» aparece en tres celdas del corte auditado:

| Producto | Localizador | Identificación |
|---|---|---|
| Maestro 03, `Comunas` | G256 | CO-255 |
| Maestro 03, `Comunas` | G960 | CO-959 |
| Libro de nuevas consultas, `Comunas habituales` | G1716 | CANADA CGE, SANTA RAQUEL |

Sustituir la descripción derivada por una expresión que indique que **ingeniería confirmó la diferencia del artículo exclusivamente para CANADA de CGE**, siguiendo la prosa de §3.1. La fila habitual debe seguir mostrando titularidad en reserva y su procedencia; no declarar lista habitual recibida de CGE ni incorporar una nueva cobertura sin respaldo. Mantener literales de las fuentes y decisiones históricas en sus registros originales.

Propagar esta precisión al catálogo, evidencia vigente y código generador que produzcan ese texto, donde corresponda. No efectuar reemplazos indiscriminados de la palabra «interpreta» sobre respuestas literales, documentos históricos u otras inferencias legítimas. El problema concreto es presentar como interpretación una decisión firme del usuario. No modificar AO: la auditoría comprobó que la frase no está en 02A.

### 3.4. Solucionar la causa en el generador, no sólo parchear tres celdas

Revisar `hito2/ejecutar_comunas_v7_1.py` y `hito2/auditar_comunas_v7_1.py` y pruebas pertinentes. La auditoría identificó que, en el corte auditado, el ejecutor reutiliza G anterior y concatena un resultado nuevo (aprox. líneas 342–359), conserva preguntas previas al reconstruir `preguntas-manuales-v7-1.json` (aprox. 423–427), y genera la frase «FLORIDA se interpreta...» (aprox. 74). El control de CANADA (auditor aprox. 181) sólo comprueba la presencia de «titularidad» y «CGE negó», pero permite coexistir la pregunta territorial obsoleta. Localizar por función y literal; los números de línea son orientativos.

Implementar un procedimiento focalizado y reproducible de regularización que parta de V7.1. Componer el resultado actual de G, preservando evidencia y marcando los antecedentes sustituidos. No añadir un tercer párrafo que vuelva a contradecir los anteriores. Incluir controles explícitos de pregunta resuelta ausente del seguimiento activo, prosa vigente sin duplicación, fuente y contador efectivo. Mantener los ejecutores/artefactos históricos reproducibles; si es necesario, crear una capa V7.2 pequeña que reutilice funciones existentes y no reconstruya los automatismos previos. No reescribir todo el libro ni todo el pipeline. Cotejar y preservar cualquier aporte humano, incluidas H:L, notas, comentarios y respuestas en el libro complementario. La reejecución no debe volver a anexar el mismo párrafo, renumerar IDs o descartar una edición humana.

## 4. V71-03 — Entrega completa y navegable: incorporar el 01 compañero

La carpeta V7.1 contiene seis archivos; falta `01 Consolidado de respuestas.xlsx`. La auditoría verificó 2.167 destinos del maestro que usan el nombre relativo de ese archivo. Los destinos corresponden a los IDs correctos, pero quien descarga la carpeta sola no dispone de la dependencia. También se verificaron 119 enlaces a consultas activas y 11 a 02A (ocho G2 archivados y tres casos internos V7).

**Incluir en la nueva entrega V7.2 el 01 compañero exacto, con su nombre original, junto a 03 y los demás libros operativos**, para que la descarga de esa carpeta funcione sin tener que reconstruir enlaces ni buscar otro corte.

- Origen Git: `resultados/hito1-v8-2-1/01 Consolidado de respuestas.xlsx`, commit aprobado H1 o su contenido exacto conservado en desarrollo.
- Origen Drive verificado: https://drive.google.com/file/d/1IDUjgQ2mPvn4Ek2KO95grnlhCsDS4UcT/view (V7).
- Tamaño: 416.711 bytes. SHA-256: `37fde25294fa7f12c3fd3ac4cc66af8d019e6e949481bd219058694fb25c643c`.

Se solicita la copia binaria inmutable de este archivo existente, sin convertirlo, editarlo, moverlo o sustituir el original. Dejarlo co-localizado tanto en la carpeta V7.2 de Drive como en la carpeta de resultados V7.2 en Git, para facilitar también la descarga estática y las copias de OneDrive. No modificar permisos ni compartir datos con destinatarios nuevos. Mantener las carpetas y archivos V7/V7.1/H1 intactos. No usar enlaces absolutos a rutas locales de una persona ni apuntar a otros cortes mediante enlaces frágiles.

En V7.1 la copia quedó pendiente por rechazo de la revisión automática. Si la herramienta exige autorización específica o vuelve a rechazar la operación, respetar el control: informar la acción concreta bloqueada, el mensaje de error y qué parte quedó sin publicar. No eludir restricciones, no declarar completa una carpeta que carece del 01. Dejar instrucciones exactas para que el usuario pueda realizar una copia autorizada y verificarla. Una entrega parcial no equivale a cierre de la publicación.

Mantener los enlaces existentes del maestro cuando ya son correctos. Comprobar que los destinos relativos del 01, 02A y Consultas resuelven localmente con los nombres exactos y que el ID de destino corresponde al caso, incluyendo las relaciones agrupadas. Cero `about:blank`, destinos inexistentes o consultas archivadas que apunten a una consulta activa ajena. AV de 02A continúa en texto plano con IDs CO auténticos, sin hipervínculos ni etiquetas genéricas; conservar la navegación útil del maestro.

## 5. V71-P01 y V71-P02 — Aceptación funcional de Excel

La auditoría comprobó integridad de fórmulas y estructura guardada, no su comportamiento nativo. No declarar resuelto un #REF! o una navegación defectuosa sólo por inspeccionar XML, leer cachés o abrir con openpyxl.

### 5.1. Filtro de Comunas del maestro

Observación técnica **preexistente**, no una regresión nueva V7.1: la hoja `Comunas` tiene `autoFilter` en `A1:L988`, pero el nombre reservado local `_xlnm._FilterDatabase` apunta a `A1:L858`. Revisar el ámbito de ese nombre definido y la tabla/rango real. Si se confirma que se trata de un metadato obsoleto del mismo filtro, conciliarlo con el rango vigente de las 987 fichas, sin alterar celdas ni filtros de otros ejes. Documentar exactamente qué se cambió y por qué, y comprobar que el último caso CO-987 queda cubierto. Si no se acredita necesidad o seguridad de la reparación, no tocarlo y consignar el punto para la prueba de escritorio. No afirmar que causaba un fallo funcional no observado.

### 5.2. Prueba de escritorio — sólo si existe Excel nativo autorizado

Usar copias descargadas con huella acreditada de H1 y V7.2, nunca los binarios publicados originales. Abrir 02A de ambas versiones sin aviso de reparación; cotejar AQ, AT, AU y encabezados AV/BA, hojas auxiliares y filtros. Forzar recálculo completo (`Ctrl+Alt+F9` en Excel Windows), guardar y reabrir las copias; verificar que no aparecen errores de referencia nuevos, ni diferencias de lógica protegida. Abrir 03 junto a 01, 02A y Consultas; comprobar filtrado de la última ficha, prosa G y navegación real de ejemplos históricos, activos y archivados (CO-380 hacia 01, CO-934 hacia Consultas, CO-985 hacia 02A y CO-959 hacia el antecedente del caso archivado), comprobando la identidad en destino.

Si no existe Excel de escritorio en el entorno, no instalar ni intentar sustituirlo por otro motor sólo para aparentar aceptación. Registrar **«Validación funcional en Excel de escritorio pendiente de aceptación del usuario»**, entregar procedimiento breve con enlaces a los binarios exactos y mantener el corte como candidata. La prueba estructural conforme no acredita recálculo nativo. El recálculo de fórmulas en una copia no es recálculo oficial de EnS.

## 6. Matriz de aceptación y autoauditoría adversarial

Auditar directamente los productos finales guardados y no limitarse a validar el texto del informe ni el plan de escritura. Ejecutar pruebas focalizadas y regresiones pertinentes al cambio; no repetir indiscriminadamente las suites históricas ni reconstruir el universo de respuestas. La auditoría anterior ejecutó 31 controles independientes conformes de base y cinco pruebas focalizadas aisladas; Codex registró 16 pruebas V7.1 aprobadas. No apropiarse de esas ejecuciones como pruebas nuevas de V7.2.

| Control | Aceptación exigida |
|---|---|
| 02A y propuestas | Huellas idénticas a los binarios V7.1; mismos 7.656 C25, mismas 122.496 fórmulas y todos los demás campos. Cero cambios de AO. |
| CANADA | AO sigue NO APLICA, CO-255 sigue Manual/Pendiente por titularidad; cero pregunta territorial ya resuelta presentada como pendiente en G o registro activo; historial marcado resuelto. CO-959 y sus vínculos preservados. |
| Contadores G | CO-036 = 1; CO-337 = 4; CO-378 = 5, cotejados por C25 frente a H1. Los demás contadores que se presentan como vigentes son coherentes con sus alcances; diferencias históricas rotuladas. |
| Redacción | Tres localizadores de CANADA corregidos y toda representación vigente concordante; fuente de la confirmación = ingeniería, sin inventar una respuesta ni homologación global. |
| Maestro | 987 fichas CO y 2.275 totales, E/F y estados sin modificaciones de negocio; H:L, aportes humanos y demás ejes intactos; G como prosa visible, referencias por ID, no números de fila como identidad. |
| Consultas | Exactamente dos hojas; 175 gestiones activas, mismas filas y valores de respuesta, sin reactivar las ocho retiradas. Sólo la precisión documental necesaria en Comunas habituales. |
| Navegación | 01 exacto junto al resto, vínculos relativos comprobados por ID; conservar enlaces válidos y resolver cualquier destino demostrado roto. No introducir vínculos en AV. |
| Filtro maestro | Inspección y, si procede, reparación localizada documentada del nombre reservado de Comunas; no declarar prueba nativa inexistente. |
| Persistencia | Reejecución reproducible y sin duplicar prosa, preguntas, IDs, consultas ni borrar aportes; evidencia y código corresponden a los libros finales. |
| Publicación | Carpeta nueva V7.2, todos los archivos necesarios, huellas de Drive y Git verificadas por descarga/readback; corte V7.1 e históricos intactos. `main` sin modificación. |
| Excel | Aceptación funcional real acreditada o bloqueo explícito y procedimiento; sin merge hasta decisión posterior. |

Contrapruebas mínimas: (a) insertar la pregunta territorial antigua en una copia de G y comprobar que el verificador detecta el pendiente obsoleto incluso cuando el texto contiene «titularidad»; (b) alterar uno de los tres contadores y exigir detección por comparación real; (c) duplicar la prosa vigente y comprobar rechazo o detección; (d) comprobar que una duda de titularidad legítima no se elimina al retirar la pregunta territorial; (e) conservar una edición humana de prueba en campos protegidos y una respuesta de consulta; (f) detectar compañero 01 ausente o con huella incorrecta; (g) rechazar cualquier cambio de 02A o propuestas fuera del alcance; (h) comprobar segunda ejecución sin cambios nuevos injustificados. Distinguir prueba desde el mismo insumo congelado de prueba sobre una salida ya generada o editada: no denominarlas indistintamente idempotencia. Usar copias o ensayos sintéticos separados y no introducir sus datos en los entregables.

Informar resultados efectivamente ejecutados, fallidos, omitidos y no ejecutados. Corregir defectos comprobados dentro de este alcance y volver a verificar. Si surge una duda nueva de negocio, documentarla separadamente, no adoptar una regla unilateral ni reabrir las casuísticas aprobadas.

## 7. Publicación y continuidad

Usar una nueva carpeta **V7.2** de Drive dentro del espacio de resultados de desarrollo de Hito 2.1, y `resultados/hito2-1-comunas-v7-2/` en el repositorio oficial. No sobrescribir ni cambiar los IDs de V7.1 ni de cortes históricos.

La entrega debe contener, con sus nombres exactos:

1. `01 Consolidado de respuestas.xlsx` — compañero binario inmutable.
2. `02A BD Consolidado de trabajo.xlsx` — binario V7.1 exacto.
3. `03 Libro maestro de gestión.xlsx` — regularizado.
4. `Libro de nuevas consultas de Comunas.xlsx` — precisión documental localizada.
5. `Planilla de registros propuestos para incorporación.xlsx` — binario V7.1 exacto.
6. `Informe H2.1 Comunas V7.2.md` — breve informe de regularización.
7. `Paquete técnico H2.1 Comunas.zip` — evidencia de cambios, fuentes, consultas archivadas, preguntas vigentes, pruebas, controles y huellas; conservar vínculo a la evidencia histórica en vez de duplicarla innecesariamente.

No crear otros libros operativos ni nuevas hojas. El 01 no constituye un nuevo libro de gestión: es una dependencia existente indispensable para navegar. Publicar cambios de código y documentación exclusivamente en `desarrollo`. Verificar permisos y concurrencia antes de publicar; no usar push forzado. Conciliar tamaño, SHA-256 e identificadores de archivos efectivamente descargados y cotejados con Git. Registrar `manifiestos/hito2-1-comunas-v7-2.json` (o nombre equivalente coherente), el corte de reglas, el catálogo persistente y las ubicaciones de los productos. Preservar el registro de IDs y el estado de consultas archivadas sin renumerarlos. No modificar los manifiestos anteriores para hacerlos parecer nuevos.

Actualizar de forma localizada `AGENTS.md`, `REGLAS.md`, `DECISIONES.md`, `ESTADO.md`, `DATOS.md`, `README.md` si corresponde y `docs/CONTINUIDAD_NEGOCIO_25F.md`. Registrar la regularización de la presentación/entrega, no una nueva regla de Comunas ni una aprobación de merge. Conservar las decisiones anteriores, el motivo de las correcciones y la evidencia del estado vigente. No atribuir al usuario una aceptación de Excel todavía no realizada. Guardar y comprobar el punto de reanudación, con SHA remoto, enlaces reales, pruebas, bloqueos y siguiente acción autorizada. Si falla alguna publicación, especificar qué falta y no declarar entrega completa.

## 8. Informe final para revisión independiente

Entregar un resumen breve, suficiente para cerrar esta regularización sin volver a auditar todo el eje:

- Tabla de hallazgos V71-01, V71-02, V71-03, V71-P01 y V71-P02: acción, resultado, evidencia, estado y limitación.
- Antes/después completo de G de CO-255, CO-959, CO-036, CO-337 y CO-378, identificando pregunta vigente, contador y motivo; y la precisión en Comunas habituales de CANADA. Identificar por ID cualquier otro caso corregido por incoherencia real.
- Prueba de ausencia de modificaciones de AO/AV/BB:BE y de los datos físicos, preservación de 987 CO, 175 gestiones, ocho retiros y dos propuestas. No volver a presentar el tratamiento automático como un desarrollo nuevo.
- Comprobación de navegación y disponibilidad del 01 junto a los libros; estado de la revisión del filtro y de Excel nativo. Enlaces a carpeta V7.2, manifiesto, productos y commit publicado.
- Distinguir las diez fichas Manual y dos Insuficiente legítimas (etapa de intervención de ingeniería) de estos pendientes de regularización. No resolverlas ahora ni crear nuevas consultas.

**Objetivo de término:** disponer de una candidata de cierre documental completa, coherente y reproducible, lista para el último cotejo focalizado y la aceptación funcional. No hacer merge a `main`, ni iniciar el siguiente eje, ni declarar cierre operativo de las inconsistencias. El usuario autorizará separadamente la consolidación y el siguiente desarrollo.

**Fin del encargo.**
