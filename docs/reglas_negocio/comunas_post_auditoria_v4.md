# Prompt para Codex — Correcciones de H2.1 Comunas después de auditoría

> Corte histórico. Para nuevas ejecuciones de Comunas rige [V5](comunas_post_auditoria_v5.md). Consultar sus decisiones sobre CO-03, CO-04, reservas y AV antes de reproducir una variante.


## 0. Mandato y resultado esperado

Trabaja en el proyecto **recalculo-25f-gestion-inconsistencias**, repositorio:

https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias

Implementa las correcciones de H2.1 Comunas descritas en este encargo, regenera y valida los productos afectados y publica el resultado en **desarrollo** conforme al protocolo del proyecto. No te limites a entregar un plan, modificar documentación o declarar que las pruebas anteriores pasan.

El resultado debe permitir al usuario abrir los libros y comprobar directamente:

1. **03 Libro maestro de gestión.xlsx → hoja Comunas → columna G, Resultado automático:** en cada ficha, grupo y casuística seguidos por una explicación legible en prosa de lo realizado y lo pendiente.
2. **Casuísticas CO:** un índice sencillo que explique primero G1, G2 y G3 y después cada subcaso.
3. **02A BD Consolidado de trabajo.xlsx:** comentarios CO corregidos según las decisiones actuales, sin observaciones de sobrantes ni cláusulas genéricas Comentario CEN, conservando los respaldos válidos de faltas y mejorando su redacción cuando la fuente lo permita. La columna AV debe ofrecer una referencia visible, válida y tipada al origen de cada tratamiento; la casuística de BB no sustituye ese vínculo.
4. **Libro de nuevas consultas de Comunas.xlsx:** exactamente dos hojas, con una base habitual más sencilla y preguntas que puedan responderse de forma coherente.
5. **Una planilla adicional de registros propuestos:** datos recibidos completos y sus reservas de validación, preparada para decidir su incorporación posterior.
6. Evidencia de integridad, correspondencia por clave, repetición segura, publicación comprobada y continuidad actualizada.

**Esta ejecución no autoriza el merge a main, el cierre auditado de H2.1, altas efectivas de consumos, modificaciones eléctricas ni recálculo o exportación al motor oficial.** La siguiente etapa es una auditoría de aceptación del corte corregido.

Las modificaciones de libros y publicaciones de desarrollo necesarias para cumplir este encargo están solicitadas. Continúa con las partes independientes ante un bloqueo específico. Formula una pregunta sólo cuando falte una decisión de negocio imprescindible que no esté resuelta aquí o en la documentación vigente; no vuelvas a pedir aprobación por las decisiones expresas de este documento.

## 1. Contexto, autoridad y lectura inicial

### 1.1. Referencias comprobadas por la auditoría

| Referencia | Valor |
|---|---|
| Desarrollo auditado | 65c38f7127646215e3eae4125ee91592d2913790 |
| Main y H1 aprobado de referencia | 84c106d7eb311364ddf44ef4464e80efbfb737eb |
| Commit separado que regularizó seis archivos H1 | 12cb9961da652c9b0de28c33acd3180381c4710f |
| Especificación anterior | docs/reglas_negocio/comunas_tratamiento_automatico.md, correspondiente a V3 |
| SHA-256 de esa especificación V3 | 1a5c4ab2a46e4edd6e1d80b7082ead22f0f30744f2b96983d98c955b4a37d986 |
| Dictamen de auditoría | Implementación reproducible, pendiente de correcciones y de aceptación |

Estos SHA identifican antecedentes; **no son una orden de restablecer una rama antigua**. Comprueba el estado remoto y local actual, conserva los cambios concurrentes y distingue:

- H1 aprobado, referencia histórica inmutable.
- H2.1 auditado, punto de comparación.
- 02A y 03 comunes de desarrollo actualmente vigentes, que pueden contener trabajo posterior.

No regeneres los libros comunes ciegamente desde H1, ni sobrescribas aportes humanos o modificaciones de otros ejes.

### 1.2. Documentación obligatoria

Antes de implementar, lee:

- AGENTS.md.
- docs/PROTOCOLO_CONTINUIDAD_25F.md.
- **docs/CONTINUIDAD_NEGOCIO_25F.md**, memoria canónica.
- README.md, ESTADO.md, REGLAS.md, DECISIONES.md y DATOS.md en los apartados pertinentes.
- La especificación V3 completa y los contratos de 02A, del maestro y de incorporación de registros.
- hito2/comunas.py, comentarios_co.py, libros_co.py, ejecutar_comunas.py y sus dependencias relevantes.
- tests/test_h21_comunas.py, manifiestos/hito2-1-comunas.json y los productos y paquetes que referencia.

Si se adjuntan Auditoria_H2_1_Comunas_65c38f7.md y Evidencia_Auditoria_H2_1_65c38f7.zip, léelos y utiliza sus inventarios y reproducciones. Este prompt contiene los requisitos y ejemplos necesarios para comenzar; no declares bloqueado todo el trabajo si el anexo no está adjunto. Recupera las fuentes fijadas y reproduce los hallazgos pertinentes.

### 1.3. Sustituciones expresas de reglas anteriores

Este encargo incorpora decisiones posteriores del usuario. Actualiza las reglas vigentes y registra qué apartado anterior queda reemplazado:

| Tema | Regla vigente de este encargo |
|---|---|
| CO-08 | La declaración interna referencial/desactualizada se resuelve actualizando la base habitual y retirando esa explicación de inconsistencia del comentario de cálculo. |
| Sobrantes | No se declaran como inconsistencia en 02A, con o sin prefijo Comentario CEN. Se conserva la gestión interna y los consumos. |
| CEN residual | Revisar toda la columna CO, incluso NO APLICADO y filas fuera del plan previo. No conservar la observación genérica por una limitación del inventario histórico. |
| CO-06A y redacción | La ratificación conserva la causal; permite mejorar una redacción antigua genérica cuando exista una respuesta acreditada más completa. Si cambia el texto, existe escritura efectiva. |
| Redacción de todos los comentarios | Revisar íntegramente los textos vigentes del eje Comunas, incluidos los resultados de G: lenguaje claro, hechos precisos y respaldo identificable. La base habitual utilizada debe estar validada; no presentarla como «interpretada» ni convertir una deducción en una declaración literal de la distribuidora. |
| Nuevos registros | Se solicita una planilla adicional de propuestas. Prepararla no autoriza altas efectivas. |
| Maestro e índice | La explicación va en la propia columna G. El catálogo debe ser sencillo y comenzar definiendo G1/G2/G3. |
| AV y trazabilidad | Actualizar de forma controlada la proyección de gestión: CO real existente cuando hay ficha; referencia histórica o interna expresamente diferenciada cuando no hubo consulta. Versionar el contrato, sin inventar consultas ni alterar el canon H1. |

Conserva V3 como antecedente, mediante el historial y referencias del proyecto. No dejes dos instrucciones incompatibles presentadas como simultáneamente vigentes.

## 2. Productos y alcance de los cambios

Actualizar los productos comunes existentes, conservando sus nombres y ubicación operativa cuando corresponda:

| Producto | Trabajo requerido |
|---|---|
| 02A BD Consolidado de trabajo.xlsx | Corregir el campo original CO, sus cuatro metadatos y la proyección autorizada de referencias en AV, con un contrato de desarrollo versionado. |
| 03 Libro maestro de gestión.xlsx | Reparar publicación/navegación, actualizar Comunas!G y simplificar la hoja existente Casuísticas CO. |
| Libro de nuevas consultas de Comunas.xlsx | Simplificar Comunas habituales y corregir Consultas de comunas; exactamente esas dos hojas. |
| Planilla de registros propuestos para incorporación | Nuevo entregable expreso, usando los formatos y contratos existentes; propuestas y pendientes claramente identificados. |

El informe de ejecución, el manifiesto y el paquete técnico son evidencia de revisión. No crear otros libros operativos para auditoría, validación, manuales, candidatos duplicados o índices. No desarrollar H2.2 o H2.3 ni agregar anticipadamente sus hojas o columnas.

Conservar los campos originales de cálculo, fórmulas, tablas, hojas de soporte, identificadores físicos y comentarios de otros ejes. La actualización de AV descrita en §6.3 es una excepción explícita para relaciones de gestión acreditadas; no permite cambiar otros identificadores ni relaciones. El alcance permite editar CO, sus metadatos, esa proyección de AV, la gestión correspondiente y los productos expresamente indicados. Si una modificación técnica requiere tocar estructura de soporte, justificarla y comprobar que no cambia cálculos ni datos protegidos.

## 3. Maestro 03: explicación obligatoria en la columna G

### 3.1. Ubicación y contenido

En **hoja Comunas, columna G, encabezado Resultado automático**, cada ficha debe contener como valor visible:

- Grupo y código de casuística o caso especial.
- Qué informó la distribuidora y sobre qué comunas, cuando sea necesario para entender la decisión.
- Qué se incorporó, retiró, precisó, ratificó o conservó.
- Alcance en registros únicos, con los IDs necesarios para localizar una reserva o excepción.
- Pendientes y consultas asociadas.

La explicación no puede existir únicamente en una nota, un tooltip, el catálogo, un JSON o el destino de un enlace. No sirve mostrar #gid, una URL, un código aislado, «procesado» o «ver evidencia».

Para varios tratamientos, usar párrafos breves dentro de la misma celda y un balance de C25 únicos. No sumar dos acciones sobre el mismo C25 como dos registros modificados.

La prosa describe el tratamiento vigente y acreditado del caso. Los contadores de escrituras nuevas de cada ejecución van también al informe/manifiesto. Una segunda pasada sin cambios no debe borrar la explicación de una corrección anterior ni presentarla como una nueva escritura.

Aplicar ajuste de texto, alineación superior y altura suficiente para leer el contenido completo. Comprobar legibilidad en el archivo publicado; un valor correcto pero visualmente recortado no satisface la presentación solicitada.

Usar prosa de gestión comprensible: «se corrigieron tres registros», «se verificó el respaldo y se conservó el comentario», «queda pendiente confirmar el paño». Evitar frases mecánicas como «destinos acreditados», «retiro metodológico», «respaldo declarado de las diferencias acreditadas» o «verificados sin escritura» como única explicación. Los IDs y conteos pueden complementar la prosa, sin reemplazarla. Corregir también concordancia: un registro queda, un registro modificado, un registro verificado.

Los verbos deben reflejar lo efectivamente ejecutado o el tratamiento anterior que se conserva: incorporar, actualizar, confirmar, retirar, precisar y conservar no son intercambiables. Contrastar cada afirmación con el antes/después real de la base habitual y de AO. La columna G no debe afirmar que se incorporó un listado cuando sólo se verificó uno ya vigente.

Conservar las columnas existentes del maestro, los campos humanos y los estados válidos. No agregar una columna para trasladar la explicación fuera de G.

### 3.2. Ejemplos de estilo

Los siguientes textos son modelos para generar desde los resultados reales; no son resultados precargados ni autorizaciones para forzar cantidades.

**INDUSTRIAL, CO-001:**

> G1 – CO-01. Se incorporó a la base interna el listado habitual de CURICÓ y ROMERAL. Ambas comunas figuran en el cálculo, por lo que se retiró la observación por falta de listado. Los 6 registros asociados quedaron en NO APLICA. No se generaron consultas por diferencias de comunas.

En el corte auditado son seis registros. Si esta corrección ya estaba materializada, conservar esa información como antecedente vigente y acreditar su revisión; no contabilizar seis escrituras nuevas que no ocurrieron.

**CHALLAY, CO-083, después de corregir CO-08:**

> G3 – CO-08. Se actualizó la base interna para recoger que MOSTAZAL no correspondía a la cobertura efectiva informada de CHALLAY. Se retiró del comentario de cálculo la explicación basada en una declaración referencial o desactualizada. Los 4 registros asociados quedaron en NO APLICA, al no contener otro respaldo que conservar.

No afirmar que se actualizó la base interna si sólo se limpió 02A. Verificar ambas acciones.

**RED COIHUECO, CO-045, después de retirar PINTO residual:**

> G2 – CO-09 y G3 – CO-06B. Se retiró la observación por comunas adicionales y se conservó el respaldo recibido para la ausencia de CHILLÁN y CHILLÁN VIEJO por la configuración topológica de la red. El comentario de C25-0908 quedó sin la observación residual de PINTO. Se conservaron los consumos y el respaldo de las faltas.

Si el respaldo ya existía antes de esta corrección, decir «se conservó»; si se incorporó en la operación descrita, decir «se incorporó». Conservar la trazabilidad de la incorporación anterior.

**ROMERAL, CO-224, después de mejorar el comentario de TENO:**

> G3 – CO-06A. La distribuidora ratificó que TENO no resultó afectada por la configuración topológica de la red de distribución al momento del evento. Se precisó la redacción del respaldo existente para expresar esa conclusión y su causa. La mejora se aplicó a los registros acreditados del alimentador.

Añadir el número real de registros y cualquier reserva. Este es un respaldo previo ratificado con mejora editorial, no un respaldo inexistente CO-06B.

**Ratificación con texto ya completo:**

> G3 – CO-06A. La respuesta ratifica el respaldo de no afectación de [comuna] por la configuración topológica de la red al momento del evento. El comentario vigente ya recogía esa explicación, por lo que se conservó sin cambios. Se verificaron [N] registros.

Sustituir los marcadores por datos reales. No usar «sin cambios» si hubo limpieza de otra cláusula o mejora editorial.

**MAITENES, CO-285:**

> G3-C — Revisión manual. Chilquinta informó afectación en PUCHUNCAVÍ con 3 clientes y CPPH de 0 MW, repitiendo los 2,87 MW del registro existente de QUINTERO. Se prepararon los antecedentes y la propuesta para decidir si corresponde incorporar, rectificar o abrir el registro por comuna. La operación permanece pendiente para evitar duplicar potencia.

Si el caso recibió además una limpieza automática, explicarla por separado; la decisión manual continúa pendiente.

### 3.3. Reparar la divergencia de Drive

La auditoría comprobó:

- Maestro Git: 192.778 bytes, SHA-256 c28d9091dbd5cf597297796aed3a215decf06679f0601d66657e684d75e4c635.
- Maestro Drive divergente: 207.008 bytes, SHA-256 7e70918f9a5aaa80664b4933f42b0678eff497df2acf64568c40b21a44e38c93.
- 829 de los 857 resultados CO sustituidos por #gid=62134586.
- 2.196 destinos about:blank.
- La modificación de Drive es posterior al registro de publicación; causa y autor no acreditados.

Archivo observado:

https://drive.google.com/file/d/18b9i0pQQ08mzUitQpnyITjbcJ01So_-_/view

Descargar y preservar el estado actual antes de intervenir. Comparar con Git y con la versión común vigente; conciliar aportes humanos legítimos posteriores. Recuperar valores, navegación, notas y fórmulas pertinentes. No tratar cualquier diferencia posterior como basura que pueda descartarse.

Comprobar que G conserve su texto después de publicar y volver a descargar y, con las herramientas disponibles, después de abrir/guardar mediante el flujo de trabajo habitual. Si un hipervínculo en G provoca la degradación, **priorizar el valor explicativo como texto plano** y mantener acceso al catálogo mediante la navegación existente; no agregar otra columna.

No atribuir la transformación a Google Sheets o a una persona sin evidencia. Si no puedes probar una interacción real de apertura/guardado, identifica exactamente esa comprobación pendiente; no declares que se hizo.

## 4. Índice sencillo en Casuísticas CO

Actualizar la hoja existente, sin duplicarla. Mantener el orden relativo de las demás hojas. La primera vista debe explicar el negocio y permitir interpretar los códigos usados en G y 02A.

### 4.1. Primero explicar los tres grupos

| Grupo | Qué significa |
|---|---|
| G1 — Falta de listado habitual | No se tenía un listado válido de las comunas que normalmente abastece el alimentador. Se revisa el listado recibido, se actualiza la base interna y se gestionan las diferencias que aparezcan. |
| G2 — Comunas adicionales en el cálculo | En el cálculo aparecen comunas que no estaban en el listado habitual de referencia. Esa diferencia se conserva como antecedente interno; se retira la observación de sobrantes del comentario de cálculo y se mantienen los consumos. |
| G3 — Comunas faltantes consultadas | Una comuna declarada como habitual no aparece en el cálculo y se consultó a la distribuidora. Según la respuesta se conserva o incorpora un respaldo, se corrige una declaración interna o se mantiene una decisión pendiente. |

G1 no significa que falten consumos. G2 no significa que los consumos sean indebidos. G3 no permite suponer ausencia de afectación sin respaldo.

### 4.2. Después definir cada subcaso

Usar una tabla visible sencilla: **Código | Qué significa | Qué se hace | Ejemplo**. Agrupar visualmente por G1, G2 y G3, manteniendo los códigos existentes.

| Código | Qué significa | Qué se hace | Ejemplo |
|---|---|---|---|
| G1 – CO-01 | Listado recibido sin diferencias pendientes | Incorporar el listado y retirar la falta de listado; NO APLICA si no queda otra cláusula válida. | INDUSTRIAL |
| G1 – CO-02 | El comentario agrega comunas habituales | Integrar la adición y respaldar ausencias sólo cuando estén acreditadas; gestionar lo pendiente. | CAMILA |
| G1 – CO-03 | Una comuna no pertenece a la cobertura habitual | Corregir el listado, conservar consumos y gestionar internamente la afectación excepcional; no declarar sobrantes en 02A. | CENTENARIO |
| G1 – CO-04 | Cobertura habitual distinta de la afectación del evento | Separar ambas declaraciones y conservar en 02A los respaldos pertinentes de faltas. | W MARTINEZ |
| G1 – CO-05 | Listado válido con diferencias pendientes | Resolver la falta de listado y mantener consultas o decisiones pendientes en gestión. | SELVA OSCURA |
| G2 – CO-09 | Retiro de observación de sobrantes | Retirar esa cláusula, preservar consumos y otros respaldos y conservar el antecedente interno. | RED COIHUECO |
| G3 – CO-06A | Respaldo topológico previo ratificado | Conservarlo si está completo; mejorar su redacción cuando la respuesta acreditada permita precisar un texto genérico. | ALAMOS / ROMERAL |
| G3 – CO-06B | Respaldo topológico que faltaba incorporar | Incorporar la explicación recibida de la ausencia, preservando otras cláusulas válidas. | FLOR DEL LLANO |
| G3 – CO-07 | Transferencias anteriores al evento | Incorporar o precisar esa causal para las comunas y registros acreditados. | DIEGO PORTALES |
| G3 – CO-08 | Declaración interna referencial o desactualizada | Actualizar la base interna y retirar esa explicación del comentario de cálculo; NO APLICA si no queda otro respaldo válido. | CHALLAY / MALLERMO |

En una segunda tabla pequeña de la misma hoja, explicar los casos especiales:

| Código | Explicación sencilla |
|---|---|
| G1-A | La distribuidora cuestiona la titularidad o correspondencia del alimentador; revisión manual. |
| G1-B | Respuesta de un homónimo u otra instalación; información insuficiente para resolver esa ficha. |
| G1-C | Seguimiento documental o de identidad pendiente. |
| G2-A | Correspondencia acreditada pese a diferencia de barra o paño. |
| G2-B | Correspondencia acreditada pese a diferencia de nombre del alimentador. |
| G3-A | Correspondencia acreditada pese a diferencia de barra o paño, respetando alcance y grupos horarios. |
| G3-B | VILLA DULCE: revisar identidad y antecedentes antes de decidir sobre la ausencia o una incorporación. |
| G3-C | MAITENES: decidir alta, rectificación o apertura por comuna, evitando duplicidad. |

Explicar que **CO-06A no es G3-A**: el primero es un tratamiento del comentario; el segundo, una correspondencia de destinos. Tampoco confundir una casuística CO-01 con una ficha como CO-001 o CO-224.

Mantener un resumen cuantitativo compacto y la navegación a la evidencia. Los inventarios técnicos extensos y contadores por DXI/DXQ no deben dominar la primera vista; conservarlos en el paquete técnico o en una sección agrupada al final de la misma hoja. No agregar nuevas hojas de índice.

## 5. Comentarios de 02A: contenido vigente y redacción completa

### 5.1. Campo autorizado y criterios editoriales

Localizar por encabezado y contrato **COMENTARIOS DISTRIBUIDORA SOBRE INCONSISTENCIA DE COMUNAS**, en BD Consolidado de 02A. En el corte auditado corresponde a AO; comprobarlo, sin deducir posiciones en otros libros.

Este campo contiene el respaldo de negocio pertinente al cálculo. La explicación de la gestión, los códigos y los conteos van en el maestro y los metadatos; no introducirlos artificialmente en el texto de respaldo.

Redactar con claridad:

- Qué ocurrió con la comuna.
- La causa acreditada.
- El momento o alcance informado.
- La distribuidora como origen de la declaración.

No reducir una respuesta explícita de no afectación a «esta situación depende de la topología». No agregar «únicamente», exclusividad, causalidad, vigencia al 25-F o generalización a todos los grupos si la evidencia no lo acredita.

Agrupar comunas sólo cuando compartan causal, identidad y alcance. Mantener separadas las cláusulas con fundamentos distintos. Corregir puntuación y concordancia sin alterar nombres ni significado.

### 5.2. Caso CO-224 ROMERAL, TENO

Comentario observado:

> Respecto a la falta de la comuna TENO la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red.

Respuesta de la distribuidora:

> La comuna no resultó afectada debido a la configuración topológica de la red de distribución al momento del evento.

**Redacción objetivo aprobada por este encargo:**

> Respecto de la ausencia de registros de la comuna de TENO, la Empresa Distribuidora informa que esta comuna no resultó afectada debido a la configuración topológica de la red de distribución al momento del evento.

Aplicar esa precisión a los destinos acreditados de CO-224-01. En el corte auditado son siete: C25-0077, C25-0078, C25-0080, C25-0081, C25-0082, C25-0083 y C25-0084. Revalidar identidad y alcance antes de escribir.

Extender el criterio editorial a los respaldos equivalentes que tengan fuente suficiente. No realizar una sustitución global de frases sobre comentarios sin respaldo o con reservas.

**Ajuste de CO-06A:** conservar la clasificación de respaldo previo ratificado. Si el texto mejora, registrar una actualización editorial real y Aplicación CO = APLICADO. Si el texto ya expresa íntegramente el respaldo y no cambia otra cláusula, ratificar sin escritura. No cambiar artificialmente a CO-06B ni informar «cero escrituras» cuando sí cambió la redacción.

**Alcance global acreditado de la mejora topológica.** El censo contiene 443 C25 con una frase genérica sobre topología. El cotejo de fuentes permite precisar al menos una comuna en 375 C25: 354 CO-06A y 22 CO-06B, con uno compartido. Son 628 pares consulta–registro que omiten la no afectación expresamente declarada; en los 354 CO-06A también se pierde la referencia al momento del evento. Revalidar estas cifras y mejorar los alcances acreditados de ambos subcasos.

No aplicar esa redacción a los 443 registros como bloque. Hay 68 C25 sin un alcance topológico nuevamente acreditado —61 históricos, seis manuales y C25-7192, con un respaldo de RÍO NEGRO distinto de las transferencias acreditadas para otras comunas—. Además, 11 registros CO-271 dentro de los 375 agrupan NINHUE, QUIRIHUE y TREHUACO en la misma frase: la respuesta topológica acredita NINHUE y QUIRIHUE, pero no TREHUACO. Separar los alcances si se precisa la prosa y preservar/gestionar el antecedente que aún no tiene fuente suficiente. No extender la negativa de afectación ni la causal sólo porque las comunas compartan celda.

El inventario también debe conservar C25-7177–7182, cuyo literal histórico LLAI LLAY no fue homologado por el analizador actual. La falta de reconocimiento de un nombre no autoriza a omitir la fila del control ni a modificar su identidad sin respaldo.

### 5.3. CO-08: actualizar la declaración interna

La explicación de declaración histórica referencial/desactualizada deja de presentarse como inconsistencia en 02A.

Para cada alcance acreditado:

1. Recuperar la declaración histórica, la respuesta, la identidad y la vigencia aplicable.
2. Actualizar la base interna de comunas habituales en lo específicamente acreditado.
3. Retirar del comentario de cálculo la explicación referencial/desactualizada.
4. Preservar las otras cláusulas válidas.
5. Dejar NO APLICA sólo cuando no quede contenido válido que conservar.
6. Registrar fuente, antes/después y resultado en maestro y evidencia.

No deducir un listado completo H=C ni convertir una afirmación sobre una comuna en un nuevo listado exhaustivo. Si la ficha G3 no estaba representada en la base habitual, recuperar su antecedente histórico acreditado y registrar la actualización específica con sus límites; no perderla por limitar el escritor a las fichas G1. Conservar historia y procedencia, sin inventar vigencia.

La auditoría identificó 249 consultas CO-08, 247 con acciones, 705 C25 materializados y 1.122 acciones. Dos consultas NANCUL permanecen reservadas. **19 de los 705 C25 contienen otros respaldos válidos**; no sustituir sus celdas completas por NO APLICA.

Ejemplos:

- CHALLAY, CO-083-01: C25-0181–0184, MOSTAZAL; el texto anterior a H2.1 era NO APLICA.
- SANTA BLANCA, CO-090-01/02/03: C25-0834, CODEGUA/GRANEROS/MOSTAZAL.
- MOSTAZAL también aparece en respaldos de transferencias de otros alimentadores. Esas causales no se retiran por contener el mismo nombre.

### 5.4. Retirar sobrantes y CEN residual en todo el universo

El usuario exige que no permanezcan observaciones de sobrantes ni cláusulas genéricas Comentario CEN en el comentario CO después del tratamiento.

El punto de partida auditado contiene 315 C25 con CEN:

| Situación | C25 |
|---|---:|
| Automático, APLICADO | 110 |
| Automático, NO APLICADO | 14 |
| Manual o Pendiente, NO APLICADO | 5 |
| Fuera del plan anterior | 186 |

Rehacer el censo sobre la base vigente completa. Inventariar, clasificar y gestionar cada cláusula, incluso si no aparece entre las 99 diferencias G2 históricas. No inventar DXI/DXQ ni forzar una consulta nueva para representar un antecedente histórico.

No basta borrar el prefijo. Retirar el contenido de observación de sobrantes, manteniendo consumos y otros respaldos válidos. Revisar también CO-03 y CO-04: no reintroducir «comuna adicional» como observación de cálculo bajo otra redacción. El contexto de cobertura habitual frente al evento sigue disponible en la gestión interna.

Antes de retirar una observación de un manual, pendiente o registro fuera de plan, asegurar su trazabilidad y continuidad en el maestro o en el detalle enlazado correspondiente. Retirar una cláusula administrativa no acredita ausencia de afectación ni resuelve una decisión de ingeniería. Si coexiste limpieza automática con revisión manual, explicar ambas; el caso no pasa a cerrado.

Casos de aceptación:

- RED COIHUECO, C25-0908, AO899: retirar PINTO residual y conservar el respaldo de CHILLÁN/CHILLÁN VIEJO.
- RED PINTO, C25-0909, AO900: retirar COIHUECO residual y conservar su respaldo de CHILLÁN/CHILLÁN VIEJO.
- TREBOL SUR: actualizar la instrucción anterior que preservaba OSORNO como sobrante no inventariado, según la regla global actual, conservando su antecedente interno.
- CRUCERO: retirar la observación de sobrantes sin borrar el respaldo topológico de RÍO NEGRO.

Una excepción que no pueda resolverse sin perder una decisión o falsear un respaldo debe quedar identificada, con causa y gestión pendiente. Completar el resto y declarar que la condición global todavía no está cumplida; no ocultar el residual para obtener un conteo cero.

### 5.5. Revisión editorial íntegra y precisión respecto de la declaración

El usuario solicita expresamente revisar **todos los comentarios generados**, no sólo CO-224, CO-400, CO-716 o las filas que cambien de casuística. Recorrer el universo completo vigente de AO y los resultados de Comunas!G; incluir las preguntas y descripciones generadas de los dos entregables de gestión. Preservar los textos literales recibidos, el historial y Valor anterior CO.

La base de contraste debe contener comunas habituales acreditadas para una identidad y una versión determinadas. Antes de redactar, comprobar que la lista utilizada por el tratamiento coincide con esa base y que sus fuentes y límites temporales están documentados. No presentar una cobertura provisional como definitiva. Si un antecedente no permite fijar la cobertura o la afectación, conservar una reserva concreta en la gestión hasta resolverla; esa carencia no autoriza producir un respaldo de ausencia.

La auditoría del corte examinó 7.656 registros: 5.882 contienen NO APLICA y 1.774 contienen comentarios, distribuidos en 323 textos distintos. «El listado habitual interpretado» aparece en 197 registros de 32 fichas CO, todos marcados APLICADO: 187 CO-03 y 10 CO-04. Es un defecto de una plantilla repetida, no un detalle de dos celdas. Recalcular el inventario si el corte cambió.

Aplicar los siguientes criterios a cada variante y a su expansión por registro:

1. **Una afirmación verificable por frase.** Identificar qué informó la distribuidora, qué consta en la base habitual, qué consta en el cálculo y qué decisión de gestión se aplicó. No atribuir a la distribuidora una comparación o conclusión del proceso como si fuera una cita o declaración literal.
2. **Lenguaje claro.** No dejar en la prosa automática vigente «listado habitual interpretado», «se interpreta», «se infiere», «se supone» u otra fórmula que presente como provisional un hecho utilizado para resolver el caso. Tampoco sustituir esas palabras automáticamente por «declarado», «confirmado» o «acreditado»: primero verificar la evidencia que permite afirmarlo.
3. **Conclusión concreta para la falta.** Evitar «la respuesta sustenta la ausencia» o «esta situación depende de la topología» como explicación completa cuando la fuente permite expresar qué ocurrió y por qué. La redacción debe responder qué pasó con la comuna consultada y cuál es el respaldo recibido.
4. **Fidelidad.** Preservar la afirmación o negación de afectación, la causal, la comuna, el alimentador, el episodio y la temporalidad. «Topología basal» no equivale por sí sola a una declaración de cobertura histórica al 25-F. Una lista parcial de comunas afectadas no demuestra que las omitidas no hayan sido afectadas. No añadir exclusividad, maniobras, transferencias o causas técnicas no informadas.
5. **Contenido pertinente.** Retirar la observación de sobrantes completa, también la producida por CO-03/CO-04 sin prefijo CEN. Dejar el contraste de listados y las decisiones internas en la base habitual, G y la evidencia. Evitar repetir en AO tres listados de comunas para explicar una única falta.
6. **Lectura natural.** Una o dos frases por explicación homogénea; usar más sólo si hay causales o alcances distintos que deban conservarse. Corregir puntuación, concordancia y repeticiones. Mantener los nombres canónicos y la identidad; no crear nuevas homologaciones por razones de estilo.
7. **Caso pendiente expresado como pendiente.** Explicar exactamente qué información o decisión falta en G. Una limpieza editorial o administrativa no transforma una reserva en respaldo de no afectación ni cierra una consulta.

Examinar todas las variantes de texto y todas las relaciones fuente–salida; un muestreo o una búsqueda de la palabra «interpretado» no acredita una revisión íntegra. Agrupar variantes homogéneas para revisar plantillas, pero validar individualmente los datos y alcances que se insertan. Registrar en el paquete técnico, por consulta y C25, texto anterior, texto final, fuente/literal pertinente, tratamiento, fundamento de cada cambio y cualquier reserva. No crear un libro operativo extra para esta evidencia.

Actualizar juntos los generadores de comentarios, el texto del maestro, el catálogo, las reglas y sus ejemplos. Sustituir expresamente los ejemplos antiguos de V3 §7.3 y §7.4 que vuelven a generar «listado habitual interpretado» y observaciones de comunas adicionales. La documentación anterior no debe reintroducir la plantilla descartada.

### 5.6. Casos completos CO-400 y CO-716

**CO-400, LO PINTO, G1 – CO-03.** La fuente es Enel_Distribucion_Comunas.xlsx, Comunas sin Registro Previo!57. Contiene el listado COLINA;LAMPA y la precisión: «Al momento de la falla se afectó a COLINA, comuna que normalmente no pertenece a topología basal». La base habitual acreditada del caso contiene LAMPA; en el cálculo figuran COLINA y LAMPA. No afirmar que la cobertura basal actual declarada equivale a una vigencia histórica al 25-F no informada.

En el corte auditado, los tres registros C25-2691, C25-2692 y C25-2702 contienen exclusivamente el comentario generado sobre COLINA como comuna adicional. Aplicar la regla vigente: retirar esa observación y dejar **NO APLICA** en AO, conservando los consumos y la base habitual correspondiente. Revalidar que no exista otra cláusula posterior que deba conservarse.

Ejemplo de resultado en G, condicionado a que las acciones se hayan ejecutado y verificado:

> G1 – CO-03. La base de comunas habituales de LO PINTO contiene LAMPA, conforme al listado y a la precisión recibida de Enel. Se retiró del comentario la observación relativa a COLINA y se conservaron los consumos de ambas comunas. Los tres registros asociados quedaron con NO APLICA en el comentario de comunas.

**CO-716, COPIHUES, G1 – CO-04.** La fuente es Enel_Distribucion_Comunas.xlsx, Comunas sin Registro Previo!329. Declara expresamente: «En topología basal se afecta a LA CISTERNA; LA GRANJA; SAN JOAQUIN, pero al momento de la falla se afectaron LA GRANJA; SAN JOAQUIN; SAN MIGUEL». Distingue dos conjuntos completos en ese contraste; no se trata de concluir no afectación a partir de cualquier lista parcial.

La cobertura basal incluye LA CISTERNA, LA GRANJA y SAN JOAQUÍN. La afectación informada para el evento y los registros del cálculo corresponden a LA GRANJA, SAN JOAQUÍN y SAN MIGUEL. El comentario debe conservar el respaldo pertinente de LA CISTERNA y retirar la observación de SAN MIGUEL como sobrante.

Redacción objetivo clara y fiel al alcance informado:

> Respecto de la ausencia de registros de LA CISTERNA, la Empresa Distribuidora informa que esta comuna forma parte de la topología basal del alimentador COPIHUES, pero no figura entre las comunas afectadas al momento de la falla, según el listado informado para ese evento.

No añadir una maniobra, transferencia ni causa operacional específica que la respuesta no declara. Mantener en la evidencia la justificación del carácter completo del contraste; si una fuente posterior limita ese alcance, reservar la conclusión y explicarlo.

En el corte auditado, aplicar a C25-4131, C25-4132, C25-4133 y C25-4136, después de revalidar su identidad y alcance. En G, explicar que se precisó el respaldo de LA CISTERNA, se retiró la observación de sobrante de SAN MIGUEL y se conservaron los consumos. No sustituir por NO APLICA las cuatro celdas completas, porque contienen el respaldo de una falta que debe permanecer.

La misma familia mixta incluye CO-435, W MARTINEZ (C25-2820, C25-2821 y C25-2829: conservar el respaldo de RENCA y retirar la observación de SANTIAGO) y CO-766, LO ENCALADA (C25-4276, C25-4277 y C25-4278: conservar el respaldo de SAN JOAQUÍN y retirar las observaciones de PROVIDENCIA y SANTIAGO). Revalidar sus fuentes y aplicar el mismo criterio de claridad y precisión. No dejar fuera estos casos por corregir únicamente los ejemplos señalados por el usuario.

Revisar expresamente **CO-811, P TITANIUM**, C25-4491, C25-4492 y C25-4493. El CEN histórico llama adicional a LAS CONDES mientras el nuevo texto la identifica como habitual y explica PROVIDENCIA como adicional. La composición es internamente incompatible. La limpieza vigente debe retirar ambas observaciones de sobrantes, con su antecedente conservado en gestión; corregir sólo la palabra «interpretado» dejaría la contradicción.

## 6. Trazabilidad acumulativa y reejecución segura

### 6.1. Cuatro metadatos CO de 02A

Mantener únicamente los cuatro campos autorizados:

- Casuística CO.
- Tratamiento CO.
- Aplicación CO.
- Valor anterior CO.

No crear una columna de comentario vigente o posterior. El comentario vigente está en el campo original.

**Valor anterior CO se conserva desde antes de la primera intervención.** No sustituirlo por el comentario de H2.1 ya corregido. Registrar en evidencia, para cada nueva operación, el original histórico, el valor inmediatamente anterior a esta corrección y el nuevo valor.

**Aplicación CO sigue siendo exclusivamente APLICADO o NO APLICADO:**

- APLICADO cuando existe una corrección materializada y acreditada para ese C25, incluida una limpieza, una mejora editorial o una reversión correctiva autorizada en esta revisión.
- NO APLICADO cuando no existe una escritura acreditada por ese tratamiento; incluye una ratificación sin cambios o una reserva sin escritura.
- Una actualización de la base habitual por sí sola no cuenta como escritura del comentario de 02A.
- En una segunda ejecución idéntica, conservar los indicadores acreditados y registrar cero escrituras nuevas.
- No calcular el indicador exclusivamente mediante AO final distinto de H1. CHALLAY puede volver al NO APLICA original por una nueva escritura correctiva: registrar esa reversión como aplicada en esta revisión, conservar el original y no borrar su historia.
- Tampoco heredar APLICADO cuando la evidencia o el alcance fueron revocados; conciliar el estado vigente y explicarlo.

Si existen varias casuísticas o cursos, conservar su asociación en evidencia y los valores permitidos separados de forma estable. No inventar un tercer valor de Aplicación CO. Una limpieza aplicada puede coexistir con una decisión manual pendiente.

### 6.2. Maestro vigente y aportes humanos

La auditoría reprodujo que el escritor regenera desde H1 y borra aportes posteriores, mientras su validador sigue pasando. También rechaza el maestro H2.1 como entrada por contener Casuísticas CO.

Corregir el flujo completo:

- Usar H1 para referencia histórica e integridad.
- Reconciliar el maestro común vigente por IDs estables antes de actualizar.
- Preservar Resultado manual, Responsable, Revisor, estados de revisión, notas humanas y otros ejes.
- Actualizar Casuísticas CO si ya existe, sin duplicarla ni asumir un sheet9 fijo.
- Conservar las consultas y respuestas humanas ya agregadas, sin regenerarlas desde una plantilla vacía.
- Comprobar cambios concurrentes antes de escribir/publicar.

Prueba obligatoria en una copia: asignar valores de prueba a H2, I2 y J2 de Comunas, Estado F2=Revisado y Revisión cruzada K2=Conforme. Ejecutar el flujo completo, no sólo el aplicador de 02A. Los cinco aportes deben conservarse y el validador debe detectar una pérdida si se provoca deliberadamente en una prueba negativa.

Repetir el flujo sobre su propia salida: cero modificaciones nuevas de datos, cero duplicados, mismos valores anteriores, indicadores, prosa vigente, reservas y aportes humanos. Distinguir diferencias de metadatos de archivo de cambios de negocio.

### 6.3. Corregir la desconexión entre AV, BB, BD y el comentario vigente

**Hallazgo adicional confirmado tras la observación del usuario:** 76 filas del corte auditado tienen Casuística CO en BB e ID Comunas vacío en AV. La columna AV no cambió respecto de H1.

| Origen del tratamiento | C25 | APLICADO | NO APLICADO |
|---|---:|---:|---:|
| G3-A con un ID CO existente y unívoco que no se trasladó a AV | 39 | 35 | 4 |
| G2 histórico sin una ficha CO existente acreditada | 37 | 36 | 1 |
| Total | 76 | 71 | 5 |

Los 39 con consulta existente corresponden a:

| ID común real | Alimentador | C25 únicos |
|---|---|---:|
| CO-048 | ALEMANIA | 8 |
| CO-079 | CODEGUA | 7 |
| CO-080 | INDURA | 4 |
| CO-155 | CHORRILLOS | 5 |
| CO-217 | LLUTA | 10 |
| CO-263 | MAESTRO PALOMO | 1 |
| CO-850 | MANUEL MONTT | 4 |

Ejemplos: C25-1706/1721/1722/1723 deben reflejar su relación acreditada con CO-850; C25-4432 con CO-263; C25-4687/4688/4690/4691/4692 con CO-155. Revalidar antes de proyectar, preservando IDs existentes legítimos.

**C25-4631, HIJUELAS**, seleccionado en la captura del usuario, procede de G2 histórico: referencia existente **GC-AF5D72D545**, origen G2_Comunas_Sobrantes!142, ficha D-522DAA2FF019, DXI-6e4cb239-8ab7-58ac-915a-b186ce9a293c. No tiene un CO-xxx del maestro que se pueda copiar. Su AO vigente es NO APLICA; no confundirlo con los diez casos siguientes.

El cruce **BB informado + AV vacío + BD APLICADO + Comentario CEN en AO vigente** contiene diez registros:

- C25-0375 y C25-0377, COLLIPULLI CIUDAD: se retiró una comuna de MARIQUINA/TOLTEN y quedó la otra.
- C25-5499 a C25-5504, TREBOL SUR: se retiró PUERTO VARAS y quedó OSORNO.
- C25-5836 y C25-5839, DALCAHUE: se retiró una comuna de CURACO DE VELEZ/QUINCHAO y quedó la otra.

Son escrituras parciales reales; eso explica la marca APLICADO, pero no satisface el resultado completo ni la trazabilidad visible que solicita el usuario. Verificar AO actual, no confundirlo con el texto histórico conservado legítimamente en BE.

#### Proyección visible en AV

Implementar los siguientes tipos de referencia, de forma explícita y versionada:

1. **Ficha CO real:** conservar o completar el ID común CO-xxx existente, derivado de un vínculo acreditado con su consulta, respuesta y alcance. No copiar el ID de una fila vecina. Admitir varias fichas reales sólo cuando la relación lo justifique, sin duplicados y en orden estable.
2. **G2 histórico sin ficha CO:** mostrar en AV una etiqueta tipada que reutilice la referencia real, por ejemplo **G2 histórico: GC-AF5D72D545**, enlazada al detalle correspondiente en la misma hoja Casuísticas CO. No es una consulta emitida ni un nuevo ID común. Conservar GC, DXI histórico, C25, archivo/hoja/fila y criterio aplicado.
3. **Gestión interna sin CO ni GC existente:** sólo cuando una nueva limpieza metodológica esté acreditada y no exista referencia previa, usar **Gestión CO: C25-…**, reutilizando el C25 real y enlazando su fuente y actuación. No asignarle un GC vecino ni fabricar un DXI/DXQ. Si falta acreditar la actuación, mantener reserva explícita; no producir una etiqueta para encubrir falta de evidencia.

Cuando coexistan fichas CO y antecedentes G2, conservar los IDs CO legítimos y detallar el origen de cada acción; la presencia de una ficha CO no demuestra que la diferencia G2 haya sido consultada.

En Casuísticas CO, mantener el índice sencillo al comienzo. Añadir o actualizar una sección técnica agrupada al final para las referencias históricas e internas, accesible desde AV. Exponer qué antecedente existe, si hubo consulta, qué se hizo, qué C25 cubre y dónde está el respaldo. No crear una hoja o libro adicional ni inventar filas entre los padres del maestro.

BB conserva su significado de casuística. AV conserva un valor literal legible; usar relaciones de hipervínculo, sin sustituirlo por una fórmula HYPERLINK ni por un fragmento #gid.

#### Contrato y controles

El contrato anterior congelaba AV y autorizaba sólo AO y BB:BE; por eso el escritor H2.1 no trasladó los vínculos G3-A. **Este encargo amplía de forma acotada el dominio de AV como metadato de gestión.** No basta llenar celdas o desactivar su validación.

- Mantener el canon y los contratos históricos H1 intactos.
- Crear una proyección derivada de desarrollo y una nueva versión del contrato H2.1 que distingan CO real, G2 histórico y gestión interna.
- Autorizar cada modificación AV mediante un plan por C25 con valor anterior, nuevo valor, tipo, fuente, acreditación y destino de navegación.
- Comprobar las referencias contra sus objetos reales e identidad/alcance; una coincidencia de prefijo o un valor no vacío no bastan.
- Mantener protegidos AW:BA y los identificadores físicos. Los tipos GC/C25 no incrementan los conteos de padres o consultas.
- Actualizar lectores y validadores de esta versión para distinguir los tipos sin relajar controles históricos ni exportar metadatos al motor.
- Contabilizar por separado actualizaciones de vínculos AV y escrituras de comentarios AO. **Completar sólo AV no cambia NO APLICADO a APLICADO.**
- Segunda ejecución: mismas referencias y enlaces, sin duplicados ni nuevos cambios.

Condición de aceptación: toda fila con casuística o acción CO tiene una referencia visible válida al origen de su tratamiento. Toda ficha CO invocada existe; toda referencia histórica existe o, para gestión interna nueva, remite al C25 y a la actuación acreditada. Una reserva no se convierte en tratamiento aprobado por rellenar AV.

La cadena de control debe ser completa: **referencia visible → antecedente/consulta cuando exista → casuística → acción acreditada → comentario final → estado y pendientes**. No aprobar una fila sólo porque tenga un código y APLICADO.

## 7. Interpretación de respuestas y alcance de destinos

Corregir los fallos de aceptación desde el texto recibido hasta el plan, la base habitual, las consultas y la escritura. No limitar las pruebas a funciones auxiliares con el resultado esperado precargado.

### 7.1. CAMILA y lectura completa G1

En una copia de CO-338-01 conservar el listado literal VITACURA y usar:

> Habitualmente abastecemos VITACURA y LO BARNECHEA. Confirmamos afectación en VITACURA; la revisión de LO BARNECHEA sigue pendiente.

La interpretación debe reconocer ambas comunas habituales, conservar la gestión pendiente de LO BARNECHEA y no inventar un respaldo de no afectación. Se puede resolver la falta de listado sin resolver esa diferencia.

No precargar LO BARNECHEA en el conjunto H ni cambiar el listado literal para hacer pasar la prueba.

### 7.2. Afectación positiva y negaciones

Sobre una copia de LABBE, CO-594-01, ambos textos deben conservar la gestión de RENCA si no está en cálculo:

- Se confirma afectación en RENCA.
- Durante el evento resultó afectada también la comuna RENCA.

Los textos Se descarta afectación en LO BARNECHEA y No hubo afectación en LO BARNECHEA deben reconocer la negación sin inventar simultáneamente una afirmación positiva. Una declaración material que no pueda interpretarse con seguridad requiere reserva del alcance, no desaparición silenciosa.

### 7.3. Retractación G3

En una copia de FLOR DEL LLANO, CO-153-01, mantener el selector topológico y modificar el campo existente de comentarios con:

> Se rectifica la justificación seleccionada: la comuna MAULE sí resultó afectada durante el evento; el respaldo de ausencia no es válido.

No incorporar el respaldo retractado en C25-0770 y C25-0773. Leer los campos relevantes aunque su rótulo heredado sea Comentarios adicionales Mecanismo de Recuperación; no modificar por ello el eje ME.

### 7.4. LLUTA y grupos horarios

En una copia de CO-217-01:

> El respaldo de ausencia de SAN JOSE DE MAIPO aplica exclusivamente a los registros de LLUTA con disponibilidad 25-02-2025 16:50. Para los registros con disponibilidad 26-02-2025 08:21 la revisión sigue pendiente; esta respuesta no les es aplicable.

Los cuatro destinos C25-7146, C25-7150, C25-7152 y C25-7153 deben permanecer fuera del alcance acreditado por esa respuesta parcial. No llamar incondicionalmente al selector con alcance general.

Adaptar la prueba a la regla CO-08 actual: ya no se espera escribir una explicación referencial en 02A. Se exige respetar el alcance de la respuesta para cualquier actualización habitual o decisión que dependa de ella. Una limpieza metodológica independiente de CEN, si procede por otra regla, no convierte esos cuatro destinos en respaldados por la respuesta ni elimina su reserva.

La respuesta real auditada de LLUTA tenía alcance general y diez destinos válidos; identificar la variante como sintética, sin atribuirla a CGE.

### 7.5. Temporalidad real de LuzParral

CO-841-01 SAN CARLOS y CO-842-01 NIQUEN informan:

> Se ratifica afectación efectiva en las comunas de Ñiquén, Parral y San Carlos. La diferencia respecto de registros históricos obedece a la evolución y configuración topológica vigente de la red de distribución MT de Luzparral S.A. al 25-02-2025.

Conservar esa vigencia expresa y su fuente. Eliminar la dependencia de un límite arbitrario de 25 caracteres entre vigente y la fecha. No equiparar fecha documental con vigencia técnica ni cobertura actual con cobertura al evento.

### 7.6. Claves y expansión independientes

Rehacer el cotejo desde las fuentes y todas las filas reales de 02A, sin usar el plan H2 para definir los destinos esperados.

Comprobar identidad de distribuidora, S/E, barra, paño y alimentador, comuna consultada, episodio y grupos horarios. Mantener sólo las excepciones acreditadas G3-A/G2-A/B. No extender por nombre parecido, por comuna física o por compartir barra/paño.

El corte auditado dio 1.049 consultas automáticas, 1.036 con clave estricta y 13 G3-A sobre 39 C25, sin destinos ajenos ni omisiones de la misma clave. Se verificaron 2.254 pares consulta–C25 G3 y 99 antecedentes G2. Recalcular el control con los cambios actuales.

Mantener las reservas de NANCUL, LOS MOLLES y HELSBY mientras no exista evidencia nueva que acredite su identidad. No confundir 1.049 respuestas automáticas con 1.049 consultas aplicadas.

## 8. Libro de consultas y planilla de propuestas

### 8.1. Comunas habituales más sencilla

La hoja auditada tenía 974 filas, 578 identidades y 24 columnas visibles. Simplificar a ocho campos visibles:

1. Distribuidora.
2. Subestación.
3. Alimentador.
4. Comuna habitual.
5. Vigencia de la cobertura.
6. Estado del listado.
7. Observación relevante.
8. Consulta / fuente.

Conservar IDs, barra/paño, literales y metadatos necesarios agrupados u ocultos, con nombres legibles. Mantener la granularidad por identidad–versión–comuna y las reservas. No agrupar por nombre de alimentador ni completar coberturas desconocidas.

El corte tenía seis reservas y 13 filas históricas de seis fichas. Preservarlas salvo cambios acreditados. Las actualizaciones específicas de CO-08 pueden modificar el inventario; conciliarlas expresamente, sin conservar artificialmente las cifras anteriores.

Mantener los rangos auxiliares y nombres definidos de las validaciones de la otra hoja. No añadir una tercera hoja ni un libro habitual separado.

### 8.2. Consultas de comunas coherentes

Mantener una tabla común, con pregunta y respuesta adecuadas a faltantes, sobrantes, afectación informada y confirmación temporal. La pregunta específica debe resultar legible; no esconder el sentido de la consulta únicamente en una nota mientras el encabezado visible dice lo contrario.

Corregir las seis consultas de sobrantes observadas: CAJON/VILCUN, CAJON/TEMUCO, PERQUENCO/TRAIGUEN, S/E PILLANLELBUN/CUNCO, RECINTO/CHILLAN y HUALTE/TREHUACO.

No obligarlas a responder exclusivamente con causales de ausencia. Adaptar instrucciones, campos libres y validaciones dentro del formato común. Conservar IDs y respuestas humanas; distinguir una consulta nueva de un seguimiento existente. El corte tenía 31 filas, 29 borradores nuevos y dos seguimientos: son referencias de control, no un total que deba imponerse a la nueva salida.

Retirar la observación del comentario de cálculo no elimina automáticamente una consulta interna legítima sobre cobertura. No enviar consultas a las distribuidoras.

### 8.3. Nuevo entregable de registros propuestos

Generar la planilla adicional solicitada, usando las plantillas y el contrato de incorporación del proyecto. Preparar los datos compatibles con la futura carga, con los campos pendientes identificados. Conservar sólo las hojas necesarias que exija ese formato, distinguiendo RE/LD cuando corresponda; no crear hojas auxiliares por costumbre.

Inventariar las respuestas de Comunas recibidas. El corte auditado revisó 19 XLSX, 18 binarios distintos y 479 filas G3. Encontró dos filas con magnitudes y tiempos, ambas en Chilquinta_Comunas.xlsx, Comunas Con Registro Previo:

| Dato | VILLA DULCE, fila 6 | MAITENES, fila 7 |
|---|---|---|
| Consulta candidata/acreditada | CO-282-01 | CO-285-01 |
| Comuna | QUILPUE | PUCHUNCAVI |
| Tipo / segmento | RE / C | RE / C |
| Barra | 1018 | 1030 |
| Paño recibido | 23757 | 4658 |
| Paño consultado/base | 4602 | 4658 |
| Clientes | 4.835 | 3 |
| Pérdida | 3,38 MW | 2,87 MW |
| CPPH | 1,35 MW | 0 MW |
| Desconexión | 25-02-2025 15:16 | 25-02-2025 15:16 |
| Disponibilidad | 25-02-2025 20:44 | 25-02-2025 23:53 |
| Normalización | 25-02-2025 22:23 | 25-02-2025 23:53 |
| Energía recibida L / N | 9,6 / 0 MWh | 0 / 0 MWh |

**VILLA DULCE:** la respuesta existe físicamente, pero su identidad está pendiente de acreditar por 4602/23757. Sus magnitudes coinciden o redondean el RE C25-4694 de VIÑA DEL MAR. No asumir equivalencia de paños ni añadir una fila duplicada.

**MAITENES:** la respuesta está acreditada y repite 2,87 MW del RE C25-4806 de QUINTERO, con tres clientes y CPPH cero para PUCHUNCAVI. Debe decidirse incorporación, rectificación o apertura. Conservar los ceros.

En la planilla y su evidencia:

- Recuperar la fila recibida completa, su fuente exacta y el registro vigente de comparación.
- Diferenciar datos recibidos, homologados y pendientes.
- Identificar operación propuesta y estado; si la operación no está decidida, dejarla pendiente.
- No fabricar el ID de cliente RE desde No Aplica de un campo para cliente libre.
- Verificar documento/episodio, relaciones de barra medidor/control, cliente y catálogos según el contrato.
- No asignar C25 definitivos ni presentar las propuestas como filas ya incorporadas.
- Registrar la disponibilidad y pendiente del entregable en la columna G del maestro correspondiente.

No crear consumos a partir de una simple afirmación textual de afectación sin datos. No insertar estas propuestas en 02A ni recalcularlas como incorporadas. Una planilla de preparación no es una aprobación de ingeniería.

## 9. Verificación exigida

Las cifras de auditoría describen el corte anterior; no deben fijarse como salidas esperadas de las correcciones. Si la rama o las fuentes cambiaron, explicar el delta por identidad y unidad.

### 9.1. Matriz de aceptación

| Control | Condición de aceptación |
|---|---|
| Maestro G | Todas las fichas CO tienen grupo/casuística y prosa visible coherente con acciones y pendientes; cero #gid, about:blank, placeholders o códigos aislados como resultado. |
| Maestro publicado | Descarga real conserva prosa, navegación, fórmulas y aportes humanos; prueba de uso o limitación exacta declarada. |
| Catálogo | Define G1/G2/G3 y todos los subcasos usados; distingue correspondencia, causal e ID de ficha; no duplica hojas. |
| Redacción TENO | Fuente y causal preservadas, texto completo aplicado a los siete destinos si el corte sigue igual, sin ampliar a otras claves. |
| Revisión editorial íntegra | Inventario y revisión de todas las variantes vigentes de AO y G, con fuente y alcance; claridad, concordancia y ausencia de conclusiones no respaldadas. No basta una búsqueda de palabras ni una muestra. |
| Base habitual firme | Cada comparación usa la versión acreditada de la base; los datos insuficientes quedan reservados en gestión. Cero redacciones que disfracen una inferencia de declaración literal de la distribuidora. |
| CO-400 | Retirar el comentario de sobrante completo en los tres C25 si el alcance sigue igual; NO APLICA sin borrar consumos ni la gestión de la cobertura. |
| CO-716 | Conservar un respaldo claro de LA CISTERNA en los cuatro C25; retirar la observación de SAN MIGUEL y la repetición de listados, sin inventar una causal. |
| CO-06A editorial | Si mejora el texto, escritura y APLICADO reales; si ya está completo, ratificación sin escritura; segunda pasada idéntica sin nuevas modificaciones. |
| Topología por comuna | Precisar la no afectación y momento del evento sólo donde la fuente lo acredita, incluyendo CO-06B. CO-271 no extiende el respaldo de NINHUE/QUIRIHUE a TREHUACO; C25-7192 no atribuye transferencias a RÍO NEGRO por otras comunas de su misma celda. |
| CEN y sobrantes | Censo antes/después de toda la columna; ningún residual oculto ni reintroducido por CO-03/04; pendientes conservados fuera del comentario de cálculo. |
| CO-08 | Actualización interna acreditada y retiro de la explicación referencial; conservación de otros respaldos y de reservas de identidad/alcance. |
| Reversión CHALLAY | Retorno a NO APLICA registrado como corrección efectiva; Valor anterior original conservado e historial intermedio completo. |
| AV con ficha real | Los 39 vínculos G3-A se proyectan al CO existente cuando el corte y acreditación siguen iguales; cero fichas o consultas inventadas. |
| AV histórico/interno | Los 37 G2 exclusivos muestran referencia histórica real tipada; nuevos alcances usan sólo referencias internas acreditadas, sin mezclarlas con consultas emitidas. |
| Coherencia AV/BB/BD/AO | Los diez cruces identificados quedan tratados y rastreables; se censan todos los demás, comprobando comentario vigente y no sólo APLICADO. |
| Contrato de AV | Cambios por lista acreditada y versión de desarrollo; H1 y AW:BA intactos; modificar sólo AV no infla las escrituras de comentario. |
| Claves y expansión | Sin destinos ajenos ni omisiones no justificadas de la misma clave; excepciones y grupos horarios comprobados desde fuentes. |
| CAMILA | La negativa literal reconoce LO BARNECHEA y conserva su gestión pendiente desde el texto real de entrada. |
| RENCA y negaciones | Afirmaciones materiales equivalentes y negaciones interpretadas sin pérdida ni contradicción inventada. |
| Retractación G3 | No se escribe una ausencia expresamente retractada. |
| LLUTA parcial | Los cuatro destinos excluidos no quedan acreditados por la respuesta parcial; limpieza independiente no borra la reserva. |
| LuzParral | Vigencia explícita al 25-02-2025 conservada con fuente. |
| Consultas | Se puede responder correctamente un ejemplo de cada tipo; exactamente dos hojas y sin duplicados. |
| Habituales | Vista sencilla, identidades e historia conservadas y deltas CO-08 conciliados. |
| Propuestas | Datos íntegros y ceros preservados, identidad/duplicidad pendientes visibles, sin altas automáticas ni IDs ficticios. |
| Continuidad humana | Se conservan los cinco aportes de prueba y el catálogo/consultas al ejecutar el flujo completo sobre su salida. |
| Integridad | Ningún cambio no autorizado en valores, identificadores, fórmulas, otros ejes y soportes. |
| Publicación | Todos los productos nuevos/modificados inventariados y comprobados en Git desarrollo y Drive con sus huellas. |

### 9.2. Integridad y pruebas

El corte anterior conservó 7.656 C25 y 122.496 fórmulas en BD Consolidado; tenía 3.407 comentarios modificados, 403 NO APLICADO dentro del plan y 3.846 filas fuera de plan. En esta revisión la limpieza, las reversiones y las mejoras editoriales cambiarán contadores.

Comprobar por C25 y campo todos los valores protegidos y las fórmulas. Excluir de la igualdad sólo las modificaciones AO y AV expresamente acreditadas en sus planes y los cuatro metadatos CO autorizados; no convertir la excepción AV en un permiso general de cambios. Mantener cualquier extensión posterior autorizada de otro eje; no truncar un libro vigente para devolverlo al esquema de H2.1.

Ejecutar las pruebas aplicables del proyecto y las nuevas pruebas sustantivas que cubren estos fallos. No hacer pasar pruebas precargando H, E o el alcance que deberían inferirse; no desactivar controles para reproducir el resultado generado.

Informar pruebas ejecutadas, fallidas y omitidas y sus causas. Las 17 pruebas H2.1 anteriores pasaban pese a los defectos. La auditoría ejecutó 49 métodos disponibles y dejó explícitas omisiones históricas; no reutilizar sin ejecutar la cifra de 79 conformes del informe anterior.

Separar fuentes reales de variantes sintéticas. No incorporar textos sintéticos a los resultados operativos ni atribuirlos a las empresas.

## 10. Publicación, documentación y continuidad

### 10.1. Desarrollo y Drive

Publicar sólo los productos nuevos o modificados del alcance, en las rutas de desarrollo del proyecto. Conservar los históricos, los aprobados H1 y el trabajo concurrente.

La carpeta H2.1 observada fue:

https://drive.google.com/drive/folders/1IuyBDuw3SSX9o-1Q3A-SS09QTldZiHRI

Comprobar sus IDs y vigencia en DATOS/manifiestos antes de escribir. Mantener los enlaces operativos cuando sea seguro. Preservar la copia divergente del maestro dentro de la evidencia del incidente.

Verificar los archivos realmente publicados mediante descarga y cotejo. Si el flujo de edición reserializa legítimamente un XLSX, comprobar valores, fórmulas y navegación y fijar la versión distribuida que corresponda; no declarar paridad usando únicamente el hash del archivo local anterior. Las versiones finales distribuidas en Git y Drive deben coincidir por SHA-256, o tener una excepción explícitamente autorizada y documentada; dos huellas distintas no acreditan paridad por el solo hecho de estar registradas.

La regularización de los seis archivos H1 ya estaba realizada en el commit indicado. Confirmarla de forma acotada y conservarla; no repetirla ni reabrir el diagnóstico H1.

No modificar main, no fusionar ni aprobar un PR, no publicar el corte como aprobado y no cambiar el script Git → OneDrive. No enviar correos ni consultas a terceros.

### 10.2. Memoria principal obligatoria

Actualizar **docs/CONTINUIDAD_NEGOCIO_25F.md** durante el trabajo y antes de la entrega. Esa es la memoria canónica; no crear un segundo continuidad.md divergente.

Registrar:

- Decisiones nuevas: CO-08, retirada global de sobrantes/CEN, mejora editorial CO-06A, prosa en G, catálogo sencillo, proyección tipada de AV y planilla de propuestas.
- Reglas anteriores reemplazadas y su sucesor.
- Incidente del maestro Drive y evidencia de recuperación.
- Rama y revisión comprobadas, fuentes, reglas, manifiesto y productos.
- Cambios implementados, pruebas realmente ejecutadas y publicación comprobada.
- Reservas, manuales y propuestas de registros sin aprobación.
- Punto de reanudación independiente del chat y siguiente paso: auditoría de aceptación del corte corregido.

Conservar fundamentos e historia; no reemplazar la memoria por un resumen que elimine decisiones previas. Actualizar también reglas, decisiones, estado, datos, README y AGENTS cuando su contenido deba reflejar los cambios.

No presentar publicación como aprobación, ni aplicación de comentario como cierre de la inconsistencia. No inventar una aprobación de ingeniería. Si algo no puede persistirse, informar exactamente qué falta y entregar el contenido recuperable.

## 11. Entrega final de Codex

Entregar:

1. Resumen ejecutivo del resultado correctivo y de lo que aún queda pendiente.
2. Commit real de desarrollo, versión de reglas y manifiesto.
3. Enlaces a 02A, 03, libro de consultas y planilla de propuestas efectivamente publicados.
4. Tabla hallazgo o decisión → cambio implementado → prueba ejecutada → resultado → evidencia.
5. Censos antes/después de CEN, CO-08, mejoras editoriales y trazabilidad AV/BB/BD/AO, con ejemplos completos antes/después de INDUSTRIAL, CHALLAY, RED COIHUECO/RED PINTO, ROMERAL/TENO, MANUEL MONTT, HIJUELAS y los diez cruces con CEN residual.
6. Evidencia de columna G visible y catálogo legible; capturas sólo si realmente se obtuvieron.
7. Resultado de reejecución completa y conservación de trabajo humano.
8. Conteos separados de acciones, registros únicos, nuevas escrituras de la pasada, correcciones vigentes, ratificaciones, reservas y consultas; no sumarlos como un único universo.
9. Estado de propuestas VILLA DULCE y MAITENES y cualquier nuevo antecedente acreditado.
10. Referencia al punto de reanudación actualizado.

La revisión escéptica descartó el supuesto defecto de «37 fichas G2 omitidas»: los DXI históricos no pertenecían a los padres del maestro. No inventar fichas o DXQ para corregirlo. Mejorar la navegación hacia su detalle desde el catálogo.

Si queda un bloqueo de datos, acceso, conciliación o publicación, delimitarlo y terminar las partes independientes. No declarar H2.1 cerrado ni listo para main mientras permanezcan los controles de aceptación pendientes.
