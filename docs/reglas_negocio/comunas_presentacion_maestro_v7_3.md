# Encargo V7.3 — Presentación del resultado automático de Comunas y cierre documental

**Proyecto:** Recálculo 25-F · EAF 089-2025 · interrupción 2451.
**Repositorio oficial:** https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias
**Rama:** `desarrollo`. **No fusionar a `main`.**
**Naturaleza:** regularización exclusivamente de presentación del maestro. No constituye una nueva etapa de desarrollo de reglas de negocio ni de modificación de la base de cálculo.

## 1. Mandato

La auditoría independiente de V7.2 verificó los 7.656 C25 del libro ligero, los controles de integridad y trazabilidad y la preservación de las correcciones auditadas en V7.1. El usuario aprueba una última mejora de presentación: la columna G, **Resultado automático**, de la hoja `Comunas` del `03 Libro maestro de gestión.xlsx` debe permitir a un ingeniero comprender, sin reconstruir la historia de versiones, cuál es la inconsistencia de cada caso, qué comunas se conocen como habituales, cuáles figuran en el cálculo, qué diferencia existe y qué se hizo para resolverla o preparar su gestión.

El texto actual mezcla resultados de negocio con comparaciones V5/V6/V7, conteos técnicos de escrituras, reservas antiguas y bloques acumulados. Sustituirlo por un resultado vigente, claro, completo y breve. Aplicar la mejora a **las 987 fichas CO**, incluidas las automáticas, las internas G2, las archivadas, las Manual y las Insuficiente. No limitarse a cinco ejemplos ni a las fichas modificadas en la última iteración.

Implementar el generador, ejecutarlo sobre el universo completo, comprobar el contenido efectivo de los libros, realizar contrapruebas y publicar V7.3. No entregar solamente una propuesta de formato.

## 2. Punto de partida y fuentes

| Referencia | Corte fijo |
| --- | --- |
| Desarrollo V7.2 publicado y auditado | `12658329f911933777e0f99d5afbddec12591bef` |
| Implementación V7.2 | `34f68d4d5e28e64ecb269e3b4c847c1360451194` |
| Desarrollo V7.1 auditado | `5ad6fdc4fa53f53b85d1b67b32c1d7add5d264f6` |
| V7 histórica | `61ace74a30047b3c0d6b2143cac28d336cb35bdb` |
| H1 aprobado en main | `84c106d7eb311364ddf44ef4464e80efbfb737eb` |
| Manifiesto vigente | `manifiestos/hito2-1-comunas-v7-2.json` |
| Catálogo vigente | `manifiestos/catalogo-comunas-v7-2.json` |
| Regla de presentación anterior | `docs/reglas_negocio/comunas_regularizacion_documental_v7_2.md` |
| Reglas de negocio vigentes | `docs/reglas_negocio/comunas_post_auditoria_v7_1.md` y las decisiones V7/V6 no sustituidas |
| Resultados Git | `resultados/hito2-1-comunas-v7-2/` |
| Drive V7.2 | https://drive.google.com/drive/folders/1a_gwp0hrBlzPiQKHy2D7zDhs_hJiFGVk |

Al iniciar, leer `AGENTS.md`, `docs/CONTINUIDAD_NEGOCIO_25F.md`, `docs/PROTOCOLO_CONTINUIDAD_25F.md`, `ESTADO.md`, `DECISIONES.md`, `REGLAS.md`, `DATOS.md` y las fuentes pertinentes. Verificar remoto de lectura y escritura, rama, HEAD publicado, cambios concurrentes y aportes humanos posteriores. Usar el checkout existente de la organización. No operar sobre el repositorio personal, no crear worktrees salvo solicitud y no forzar publicaciones. Si el corte real incorpora aportes posteriores, preservarlos y documentar el delta; no sobrescribir trabajo concurrente ni adaptar artificialmente la salida a un conteo histórico.

### 2.1. Binarios de partida

Recuperar los archivos exactos V7.2 de Git/Drive y comprobar sus huellas antes de intervenir. No usar una copia convertida a Google Sheets ni una copia viva que haya cambiado respecto del corte fijado.

| Archivo | ID Drive V7.2 | SHA-256 |
| --- | --- | --- |
| 01 Consolidado de respuestas.xlsx | `1Fl3hKMaZT9gl-HagImG4vjjzW-3lLJOh` | `37fde25294fa7f12c3fd3ac4cc66af8d019e6e949481bd219058694fb25c643c` |
| 02A BD Consolidado de trabajo.xlsx | `15W8UvzjLQPZn7OHmNkBkbvYbz_pHK0fi` | `911c60e4960b22d173038643146b064f2f89e0f1222726407eaae48788cd85e1` |
| 03 Libro maestro de gestión.xlsx | `1R9WEBfHT1UpSsTP-DsaA1xt6CBCiySBf` | `4c89b441e9b0e2154b24babfb7977ad54d614576276bf528b1c8acc9fc818d31` |
| Libro de nuevas consultas de Comunas.xlsx | `1756bclUrtPqgevmV70vawS6wvY-4meZo` | `d367cc6b14f55621b8c3c9c2d90cbce2bcb408b08aa716635c108b3e858d611b` |
| Planilla de registros propuestos para incorporación.xlsx | `1hbqw2Qk7EvKOeBD_JtBoHYEE-xlTG-YB` | `09b2a05f6ad62926c77e94cd29137c4a2f4335e30cb49bdfaf46389593cd6336` |
| Paquete técnico H2.1 Comunas.zip | `1zFfcMjqq0jxTFZLOdZcD4k2NB1raSy65` | `691699e76978cd0d4e1e5de7275dd774820114e97fb0f470f0ce013552b623e1` |
| Informe H2.1 Comunas V7.2.md | `16vga30aLFJ715i0RY5B9QmiVbf0W2Cjb` | `d4acce5b64d0dc7aa6582ffa3adada547e28b168865d22feacf45102ee184dc9` |

Para recuperar las decisiones de cada caso, utilizar el 01 compañero y los formularios/respuestas originales del alcance; las relaciones DXI/DXQ/DXR/C25 del canon H1; la base ligera V7.2; el listado habitual y las gestiones vigentes del libro complementario; y los paquetes técnicos V7, V7.1 y V7.2. En particular:

- V7: `censo-v7.json`, `CO-01-v7.json`, `CO-02-v7.json`, `CO-07-v7.json`, `CO-08-v7.json`, `históricos-v7.json`, `homologaciones-v7.json`, `identidad-pendiente-v7.json` y catálogos/relaciones pertinentes de los cortes anteriores.
- V7.1: `cambios-por-C25.json`, `consultas-retiradas.json`, `consultas-v7-1.json`, `registro-g2-v7-1.json`, `fichas-internas-v7-1.json`, `históricos-v7-1.json` y las fuentes de las decisiones territoriales.
- V7.2: `alcances-y-contadores-v7-2.json`, `preguntas-manuales-v7-2.json`, `pregunta-territorial-resuelta.json` y `cambios-documentales-v7-2.json`.

Usar los registros de evidencia como fuentes de trazabilidad y contrastarlos con los archivos efectivamente publicados. **No reconstruir el significado de una ficha solamente a partir de su antigua prosa G**, porque precisamente se quiere corregir su presentación y evitar arrastrar contenidos obsoletos. Si se adjunta `Auditoria_V7_2_C25.csv`, usarlo como apoyo independiente para comparar los C25, no como sustituto del canon ni como autorización para cambiar reglas. El encargo no depende de recibir ese adjunto.

## 3. Alcance cerrado: no modificar resultados de negocio

La nueva versión debe ser una transformación de presentación de G, no una reaplicación de reglas de Comunas. **02A V7.2, 01 compañero, libro complementario de consultas y planilla de propuestas deben conservarse byte por byte.** No abrir y guardar innecesariamente estos cuatro libros con una biblioteca de Excel. No modificar AO, AV, BB:BE, los comentarios de otros ejes, comunas físicas, identidad, potencia, tiempos, mecanismos, suministradores, fórmulas ni cachés. No actualizar consultas o H en esta iteración. Los cambios previos en H y consultas deben explicarse fielmente en G.

Preservar en el maestro las 2.275 fichas, todos los IDs, estados, tratamientos, columnas A:F y H:L, aportes humanos, comentarios, validaciones, hipervínculos y hojas de otros ejes. **Sólo se autoriza regenerar los valores G de las 987 fichas de `Comunas` y ajustar, si es necesario, su presentación de forma localizada para leerlos.** Mantener el diseño existente, encabezados, filtros, tablas, metadato `_xlnm._FilterDatabase` de Comunas, estilos y navegación. No agregar hojas ni columnas; no tocar otros ejes ni crear un nuevo maestro alternativo. No cambiar el catálogo de casuísticas salvo documentación externa de esta regla de presentación, sin modificar los significados vigentes.

Los siguientes son controles del corte, no objetivos que permitan inventar o forzar resultados:

| Unidad | Saldo V7.2 |
| --- | ---: |
| C25 | 7.656 |
| C25 con tratamiento CO | 4.007 |
| AO distintos de H1 | 3.934 |
| Fórmulas en las filas C25 | 122.496 |
| Fichas CO / total transversal | 987 / 2.275 |
| CO históricos / internos G2 / nuevos internos V7 | 857 / 127 / 3 |
| CO Automático/Trabajado | 975 |
| CO Manual/Pendiente | 10 |
| CO Insuficiente/Pendiente | 2 |
| DXQ CO históricas emitidas | 1.057 |
| Gestiones complementarias activas | 175 (125 sobrantes, 9 faltantes, 2 seguimientos, 39 solicitudes de listado) |
| Retiros archivados V7.1 | 8 |
| AO modificados respecto de V7.2 | 0 |

No ejecutar correcciones Manual, incorporar registros propuestos, despachar consultas, modificar el motor, recalcular EnS oficial, iniciar H2.2/H2.3 ni hacer merge. La energía corregida sigue **NO CALCULADO**. Si al reconstruir una ficha aparece una incompatibilidad material entre fuentes, casuística y AO vigente, identificarla con CO y C25, explicar qué evidencia falta y elevarla para decisión de ingeniería. No corregir silenciosamente la base, alterar la clasificación ni inventar una explicación para obtener conformidad. Entregar los demás textos correctamente reconstruidos y separar la observación de auditoría del resultado acreditado.

## 4. Nuevo contrato de presentación de G

Cada celda contendrá una única explicación vigente, organizada mediante saltos de línea. No usar Markdown, fórmulas, tablas incrustadas ni varios bloques históricos repetidos. Respetar la lengua y terminología del ingeniero. Modelo normal:

```text
G1 — CO-01: Listado habitual sin diferencias
Caso: MORZA — CEC (CO-005).
Comunas habituales: CHIMBARONGO y TENO.
Comunas en cálculo: CHIMBARONGO y TENO.
Diferencia: Ninguna.
Acción: Se actualizó el listado habitual y se retiró la observación original. Los seis registros asociados quedaron con comentario NO APLICA.
```

Si el caso requiere trabajo humano, separar claramente:

```text
Acción automática: [corrección realmente ejecutada, o sin cambio si corresponde].
Acción manual pendiente: [problema concreto y qué debe validar el ingeniero].
```

En fichas con varias casuísticas o alcances, indicar los códigos que realmente corresponden a la ficha y distinguir acciones por alcance, con prosa breve. No adjudicar todas las actuaciones de una fila C25 a cada CO que comparte AV. No separar ficticiamente una sola actuación en varias. No inventar un código para una ficha Manual G1-C u otra clasificación real que no tenga subcódigo CO-xx. Utilizar los nombres de casuísticas del catálogo vigente o títulos descriptivos fieles a él.

### 4.1. Contenido de cada campo

| Campo | Criterio obligatorio |
| --- | --- |
| Casuística | Grupo, código real cuando exista y descripción breve en lenguaje de negocio. Si hay coexistencia, distinguir la casuística propia de las relacionadas. |
| Caso | Alimentador o subalimentador, distribuidora e ID CO. Agregar S/E, barra, paño o episodio cuando sea necesario para distinguir identidades o entender la duda. |
| Comunas habituales (H) | Listado acreditado y vigente para ese ámbito. Cuando sólo exista antecedente histórico, parcial, rectificado o condicionado, decirlo explícitamente. Si no hay listado acreditado: «Listado habitual desconocido» o «Cobertura informada para la ficha emitida, pendiente de acreditar su correspondencia», según el caso. No confundir estas situaciones. |
| Comunas en cálculo (C) | Conjunto de comunas realmente presentes en los C25 del ámbito y episodio correspondiente, no el conjunto informado por la distribuidora. Separar RE/LD cuando incida en el resultado. Identificar una comuna física sin información como dato faltante, no como comuna real. |
| Diferencia | Indicar qué falta, qué sobra, qué se justifica, qué diferencia fue invalidada, o por qué no se puede comparar. Cuando corresponda, distinguir cobertura habitual de afectación declarada durante el evento. Mencionar el fundamento concreto de la respuesta. |
| Acción | Qué se realizó efectivamente en AO, la base habitual o las gestiones complementarias. Indicar si se retiró una observación, se mantuvo/actualizó un respaldo, se preparó una consulta, se archivó una diferencia, se verificó sin escritura o se preservó un comentario histórico. Mostrar el comentario final o resumirlo fielmente; citarlo literalmente si ayuda a distinguir la causal. |
| Acción manual pendiente | Sólo si existe una gestión humana vigente. Formular la pregunta o actividad concreta con la evidencia y el ID necesarios para resolverla. No presentar una pregunta ya resuelta como pendiente. |

Pautas:

- El texto debe responder, de manera explícita y en ese orden, **qué caso es, H, C, diferencia y acción**. Puede integrar la respuesta recibida en «Comunas habituales» o «Diferencia» cuando sea suficiente. No añadir una sección de fuentes extensa al cuerpo; basta el ID de consulta o gestión cuando sea útil. Los localizadores completos, literales, huellas y derivaciones quedan en evidencia.
- Si la diferencia se corrigió, explicar qué originó el problema y qué quedó vigente. Ejemplo: «La diferencia CALDERA/LA CALERA se debió a una atribución territorial errónea, confirmada para este caso», no simplemente «Ninguna» ocultando la causa del tratamiento.
- Distinguir `NO APLICA` en AO de «no existe diferencia de cobertura», «no hay afectación» y «caso cerrado». Un CO-05 o CO-08 puede tener AO = NO APLICA y una gestión complementaria legítima; CANADA puede tener AO = NO APLICA y titularidad Manual. Un respaldo válido de G3 puede tener AO con texto y tratamiento automático trabajado. No equiparar retiro de una observación con corrección de consumos, cierre operativo o recálculo.
- Cuando H sea desconocida o parcial, no completar H con C; no concluir H=C por ausencia de una lista. Diferenciar H anterior inválida, H vigente parcial y H completa acreditada. Un valor «SIN INFORMACION» no pertenece a un conjunto de comunas reales. No introducir nuevas denominaciones ni normalizaciones globales; usar el catálogo ya aprobado y conservar originales en evidencia.
- No atribuir a la distribuidora una confirmación de ingeniería. No inventar recepción, causa, respuesta, cobertura, afectación, titularidad ni datos nuevos. «No se acreditó una consulta original aplicable» no equivale a «la empresa no respondió». No usar «se interpreta» para decisiones ya confirmadas. No usar «únicamente» si la fuente no acredita exclusividad.
- Distinguir una gestión interna G2 no consultada originalmente de una DXQ emitida. Mantener IDs reales; identificar si una gestión GC está activa o fue archivada. No describir como enviada una consulta preparada. No presentar las 127 fichas G2 como 127 solicitudes nuevas a enviar; ocho diferencias fueron archivadas en V7.1 y su identificación persiste.
- Ante una ficha que incluya varios episodios, diferencias o comentarios finales, agrupar sólo los ámbitos homogéneos. Mostrar por bloque la H aplicable, C, diferencia y acción, sin mezclar datos. Una coincidencia por paño, barra, S/E, texto o nombre no basta para transferir una respuesta de otro alimentador/subalimentador. Si la ficha tiene distintos destinos o estados, explicar qué parte fue resuelta y qué parte no. No enumerar repetitivamente miles de IDs; conservar la relación exacta en evidencia. Incluir un C25 concreto cuando la tarea Manual lo necesite.
- Evitar «Frente a V5…», «en V7 se comprobó…», «AO difieren de H1», «sin escritura nueva», «0 AO», referencias a secciones de prompts, hashes, rutas de archivos, filas fijas de otros libros y recuentos acumulativos de iteraciones. Se permite decir, en lenguaje de negocio, «se corrigieron los seis registros asociados», sólo si la acción y la cantidad son verificables; un registro de contexto o una ratificación sin cambio no cuenta como corrección. No confundir alcance vinculado con escrituras efectivas.
- La prosa principal es para revisar ingeniería, no para auditar Git. Mantener el detalle histórico en evidencia técnica y documentos de continuidad. No borrar antecedentes históricos de los archivos anteriores.

### 4.2. Presentación visual

Conservar el formato actual del maestro: columna G, título `Resultado automático`, filtros, distribución de columnas, colores y estructura. Usar texto plano con saltos de línea, alineación superior y ajuste de texto. Evitar párrafos repetidos, separaciones excesivas y alturas desproporcionadas. Mantener la lectura dentro de la anchura existente; ajustar la altura de filas de Comunas únicamente si se necesita para que el texto sea legible. Si hubiera que alterar un estilo global, crear/aplicar el ajuste localizado sin cambiar celdas ajenas. No crear una ficha visual aparte, ni un nuevo libro, ni una columna por concepto. Mantener el ID CO y la navegación preexistente del maestro; la prohibición de hipervínculos de AV de 02A sigue intacta. Verificar que G sea texto visible, nunca un enlace `#gid`, `about:blank` o una fórmula. No incorporar formato enriquecido si ello compromete la integridad del libro.

## 5. Ejemplos de aceptación (casos reales del corte)

Los ejemplos siguientes muestran la presentación esperada. Reconstruir cada resultado desde fuentes y alcance efectivo: **no pegar textos de ejemplo sin verificar su contenido**. Los demás casos deben generarse con la misma estructura, incluyendo variaciones legítimas de cada casuística. Los nombres en mayúsculas deben seguir el catálogo vigente. Las acciones describen el resultado acumulado aprobado, no una escritura nueva de V7.3.

### 5.1. CO-01 — MORZA, CEC, CO-005

```text
G1 — CO-01: Listado habitual sin diferencias
Caso: MORZA — CEC (CO-005).
Comunas habituales: CHIMBARONGO y TENO, conforme a la respuesta recibida.
Comunas en cálculo: CHIMBARONGO y TENO.
Diferencia: Ninguna.
Acción: Se actualizó el listado habitual y se retiró la observación original de falta de pronunciamiento. Los seis registros asociados quedaron con comentario NO APLICA.
```

Verificar también LA LAGUNA y LOS QUENES, que aparecen en la revisión visual del usuario. No reutilizar el listado de MORZA en esos casos. En LuzParral CO-841/842, conservar la explicación literal en la evidencia/habituales y explicar que H=C permite retirar una ratificación redundante; no inventar diferencias.

### 5.2. CO-02 — CAMILA, Enel, CO-338

```text
G1 — CO-02: Cobertura habitual adicional
Caso: CAMILA — Enel (CO-338).
Comunas habituales: LO BARNECHEA y VITACURA.
Comunas en cálculo: VITACURA.
Diferencia: LO BARNECHEA pertenece a la cobertura habitual; la distribuidora identifica VITACURA como afectada durante el evento.
Acción: Se actualizó el listado habitual y se incorporó el respaldo de la distribuidora en los cuatro registros asociados, distinguiendo cobertura habitual y afectación. No se requiere una nueva consulta.
```

Conservar la decisión de los 47 AO y las 14 bajas CO-02 anteriores; no inventar una causal topológica ni negar explícitamente la afectación de otra comuna si no se declaró. CO-02 no es una falta sin justificar por defecto.

### 5.3. CO-03 — CENTENARIO, Enel, CO-380

```text
G1 — CO-03: Afectación fuera de la cobertura habitual
Caso: CENTENARIO — Enel (CO-380).
Comunas habituales: LAS CONDES.
Comunas en cálculo: LAS CONDES y VITACURA.
Diferencia: VITACURA no pertenece a la cobertura habitual, pero la distribuidora confirma que resultó afectada durante el evento.
Acción: Se actualizó el listado habitual y se conservó el respaldo de la afectación excepcional en el comentario de los ocho registros asociados. No se modifica la comuna física ni se trata VITACURA como una inconsistencia de sobrante por esa sola diferencia.
```

Preservar los 187 C25 CO-03; distinguir el respaldo técnico de la observación administrativa G2.

### 5.4. CO-04 — COPIHUES, Enel, CO-716

```text
G1 — CO-04: Cobertura habitual y afectación del evento distintas
Caso: COPIHUES — Enel (CO-716).
Comunas habituales: LA CISTERNA, LA GRANJA y SAN JOAQUIN.
Comunas en cálculo: LA GRANJA, SAN JOAQUIN y SAN MIGUEL.
Diferencia: La distribuidora informa LA CISTERNA en la cobertura habitual y SAN MIGUEL entre las comunas afectadas durante el evento. Distingue expresamente ambos conjuntos.
Acción: Se conservan los dos listados en la información de gestión y en el comentario de los cuatro registros. No se modifica la comuna física.
```

Comprobar también W MARTINEZ y LO ENCALADA. No perder una parte de la diferencia al sintetizarla.

### 5.5. CO-05 — SELVA OSCURA 52C2, Codiner, CO-296

```text
G1 — CO-05: Diferencia sin justificar
Caso: SELVA OSCURA 52C2 — Codiner (CO-296).
Comunas habituales: CURACAUTIN, ERCILLA, PERQUENCO, TRAIGUEN y VICTORIA.
Comunas en cálculo: CURACAUTIN, ERCILLA, TRAIGUEN y VICTORIA.
Diferencia: Falta PERQUENCO en el cálculo, sin justificación acreditada para esa ausencia.
Acción: Se actualizó el listado habitual y se retiró la observación original de los cuatro registros asociados (comentario NO APLICA). Se preparó una consulta complementaria por PERQUENCO.
```

Añadir el ID GC real localizado en el formulario vigente, si corresponde. No decir que fue enviada ni que la ausencia fue resuelta.

### 5.6. CO-06A/B — ROMERAL, CGE, CO-224, y variantes equivalentes

```text
G3 — [código CO-06A o CO-06B conforme al catálogo y alcance]: Ausencia justificada por topología
Caso: ROMERAL — CGE (CO-224).
Comunas habituales: CURICO, ROMERAL y TENO (antecedente habitual de la consulta).
Comunas en cálculo: CURICO y ROMERAL.
Diferencia: Falta TENO. La distribuidora informa que no resultó afectada debido a la configuración topológica de la red al momento del evento.
Acción: Se incorpora o conserva la justificación específica de TENO en el comentario de los registros acreditados.
```

El generador deberá escoger el código real, número de destinos y acción precisa (reescritura, ratificación o conservación) según la evidencia. La respuesta justifica la ausencia, no entrega necesariamente una nueva lista H. No usar el listado de C como una cobertura habitual rectificada. Probar al menos un caso CO-06A y uno CO-06B, además de textos mixtos con CO-08/CO-10.

### 5.7. CO-07 y corrección histórica coexistente — CUQUIMO, Saesa, CO-847

```text
G3 — CO-07: Transferencias de carga anteriores al evento
Caso: CUQUIMO — Saesa (CO-847; gestión interna relacionada CO-945).
Comunas habituales: OSORNO, SAN JUAN DE LA COSTA y SAN PABLO (listado aceptado por ingeniería, respaldado por los antecedentes de la consulta).
Comunas en cálculo: OSORNO.
Diferencia: Faltan SAN JUAN DE LA COSTA y SAN PABLO. Saesa justifica ambas ausencias por transferencias anteriores al evento. Se descartó la referencia histórica a RIO NEGRO.
Acción: Se conservó la justificación de transferencias en el comentario de C25-7192 y se regularizó el listado habitual. Se retiró únicamente la cláusula histórica incorrecta y se archivó la diferencia interna asociada.
```

El texto de CO-945 debe describir su propia gestión archivada, no copiar toda la ficha CO-847 como si la respuesta hubiera sido emitida para G2. No atribuir a Saesa un nuevo listado completo que no remitió. No transferir el resultado a MAICOLPUE ni TROSCO. Verificar también QUILAPAN y LONGOTOMA, incluida la causal anterior al evento, singular/plural y todas las comunas respaldadas.

### 5.8. CO-08 — SAN ANTONIO, LuzOsorno, CO-836

```text
G3 — CO-08: Rectificación de cobertura habitual
Caso: SAN ANTONIO — LuzOsorno (CO-836).
Comunas habituales: La referencia histórica era QUELLON; la distribuidora indicó que era referencial o desactualizada. Listado vigente desconocido.
Comunas en cálculo: SAN PABLO.
Diferencia: QUELLON fue descartada como cobertura válida; no corresponde mantener su supuesta ausencia. No se cuenta con un listado completo vigente.
Acción: Se rectificó la base habitual, se retiró la observación incorrecta (comentario NO APLICA) y se preparó la solicitud de listado actualizado GC-63228E0286.
```

Distinguir este caso de aquellos en que H rectificada no queda vacía, como NANCUL, y no hay nueva solicitud. Preservar los 39 borradores existentes. No trasladar la respuesta a SAN PABLO CO-967 ni RIO BUENO CO-942, aunque compartan paño.

### 5.9. CO-09 — HIJUELAS, Chilquinta, CO-934

```text
G2 — CO-09: Comunas sobrantes identificadas internamente
Caso: HIJUELAS — Chilquinta (CO-934).
Comunas habituales: [antecedente habitual acreditado, o listado desconocido si no existe respaldo suficiente].
Comunas en cálculo: CALDERA, HIJUELAS y LA CALERA.
Diferencia: La observación interna identificó CALDERA y LA CALERA como sobrantes; son comunas distintas. Esta inconsistencia no fue consultada originalmente a la distribuidora.
Acción: Se retiró la observación administrativa de sobrantes conforme al criterio G2, sin alterar los consumos ni la comuna física. Se conserva la gestión complementaria GC-AF5D72D545.
```

El generador no debe emitir el texto entre corchetes: determinar y declarar la condición real de H. Para C25-4631 conservar CALDERA y su antecedente de revisión; no declarar corregida la comuna física. Para los G2 archivados por error territorial o falsa diferencia, describir expresamente el motivo de archivo y no insinuar una consulta activa.

### 5.10. CO-10 — LO CAMPO, Chilquinta, CO-963

```text
CO-10: Ausencia histórica contradicha por el cálculo (G2 relacionado)
Caso: LO CAMPO — Chilquinta (CO-963).
Comunas habituales: Referencia histórica parcial a LLAI LLAY, homologada a LLAY LLAY; no se acredita un listado completo.
Comunas en cálculo: CATEMU, LLAY LLAY y PANQUEHUE.
Diferencia: Se justificaba la falta de LLAI LLAY, pero la comuna LLAY LLAY sí figura en el cálculo del mismo ámbito y episodio.
Acción: Se retiró la falsa ausencia. Los seis registros quedaron con comentario NO APLICA. Se archivó la gestión de sobrante por la diferencia de grafía, conservando su ID y antecedente.
```

En COELEMU CO-271/CO-957, retirar de la explicación vigente la falsa ausencia de TREHUACO, conservar el respaldo de NINHUE y QUIRIHUE y la rectificación independiente de FLORIDA. El texto de cada ficha debe distinguir su contribución propia. No reactivar ninguna de las ocho diferencias archivadas.

### 5.11. CO-11 — ARTIFICIO, Chilquinta, CO-965

```text
CO-11: Corrección de atribución territorial (G2 relacionado)
Caso: ARTIFICIO — Chilquinta (CO-965).
Comunas habituales: Referencia histórica CALDERA corregida a LA CALERA por decisión de ingeniería; resto del listado desconocido.
Comunas en cálculo: LA CALERA y NOGALES.
Diferencia: La falsa ausencia de CALDERA y el falso sobrante LA CALERA se originaron en una confusión territorial de este caso, no en una equivalencia general de comunas.
Acción: Se retiró la observación de los dos registros (comentario NO APLICA), se regularizó la referencia habitual y se archivó la diferencia G2.
```

Verificar LA PALMILLA por su propia identidad; VOLCAN y SAN JOSE DE MAIPO por la invalidación expresa de PUCÓN/VILLARRICA, sin inventar una H completa; y CANADA por la confirmación contextual del artículo, sin perder su revisión Manual. CALDERA/LA CALERA y FLORIDA/LA FLORIDA no son alias generales.

### 5.12. Manual con acción parcial — EMELCA, CO-337

```text
G1 — CO-01: Listado recibido con revisión manual parcial
Caso: EMELCA 52C4 — Emelca (CO-337).
Comunas habituales: CASABLANCA, informada por la distribuidora.
Comunas en cálculo: CASABLANCA en tres registros LD; un registro RE tiene comuna SIN INFORMACION.
Diferencia: Falta identificar la comuna del consumo regulado, no el listado habitual del alimentador.
Acción automática: Se actualizó el listado habitual, los tres LD quedaron con comentario NO APLICA y se precisó el comentario del RE para reconocer la respuesta recibida.
Acción manual pendiente: Identificar la comuna del RE C25-6828, sin asignarla automáticamente a CASABLANCA.
```

### 5.13. Manual con otra diferencia resuelta — CANADA, CGE, CO-255

```text
G1-A — Manual: Titularidad y correspondencia de consumo; corrección territorial relacionada CO-11
Caso: CANADA — CGE, SANTA RAQUEL (CO-255; CO-959 relacionado).
Comunas habituales: No hay listado habitual acreditado de CGE. La referencia histórica a FLORIDA correspondía a LA FLORIDA, confirmado por ingeniería para este caso.
Comunas en cálculo: LA FLORIDA.
Diferencia: La diferencia del artículo quedó resuelta. CGE indica que CANADA no corresponde a un alimentador suyo; la titularidad sigue sin conciliarse.
Acción automática: Se retiró la falsa ausencia de los tres registros (comentario NO APLICA) y se archivó la diferencia de sobrante CO-959. No se trasladó la respuesta de Enel CO-788.
Acción manual pendiente: Acreditar la titularidad y, si corresponde, la asociación LD/RE dentro de la misma instalación y empresa.
```

No recuperar la pregunta territorial resuelta ni la frase «se interpreta». En LOS MOLLES y HELSBY, informar el listado recibido para la ficha emitida, pero no atribuirlo a los registros mientras no se acredite la correspondencia de S/E. Conservar la acción editorial y pregunta eléctrica específica. Para SAN JAVIER NIRIVILO, distinguir falta de consulta acreditada de falta de respuesta. Para VILLA DULCE y MAITENES, informar la propuesta cuantitativa, problema de identidad/duplicación y decisión humana pendiente sin afirmar que el consumo ya se incorporó. Para FRONTERA y CAMILO HENRIQUEZ, conservar la insuficiencia concreta y la acción humana requerida. Cubrir las 12 fichas Manual/Insuficiente del corte.

## 6. Implementación y trazabilidad

1. Construir un registro estructurado de presentación por ID CO, a partir de las fuentes vigentes y el catálogo persistente. Incluir el tipo de ficha, relaciones y roles de C25, identidad eléctrica/temporal, casuística propia y coexistente, estado H (completa/parcial/histórica/desconocida/reserva), H anterior y vigente cuando apliquen, C, afectación declarada E si corresponde, diferencia real, acción ejecutada, AO final por grupos de destino, GC activos/archivados y pregunta Manual vigente. Registrar localizadores, literales y huellas de fuentes. El registro es evidencia técnica, no una hoja nueva para el ingeniero.
2. Reconstruir por C25 y por cláusula el resultado que corresponde a cada ficha. No confundir el universo de contexto con el de aplicación. Para casos sin una respuesta original, vincular la decisión de ingeniería o el antecedente interno, sin crear DXQ. La relación debe poder recorrerse en ambos sentidos. Cuando haya varias casuísticas sobre la misma fila, verificar que la descripción no atribuya una actuación ajena a la ficha. La ausencia de una clave o un dato material debe quedar identificada; no fabricar una solución.
3. Generar G de forma determinística desde ese registro estructurado, utilizando el formato del §4. No basar la solución en sustituciones globales de cadenas «V5/V6» sobre G ni concatenar otro bloque al texto previo. Separar la generación de presentación de la lógica de aplicación a 02A. No ejecutar automáticamente el motor de Comunas como efecto secundario.
4. Comparar los textos generados contra los binarios y evidencia de origen. La comprobación debe considerar significado, alcance y acción, no sólo presencia de las palabras «Habituales», «Cálculo» y «Acción».
5. Escribir exclusivamente G y las propiedades de lectura permitidas. Preferir la técnica de modificación localizada OOXML ya usada por el proyecto si preserva mejor el archivo. Mantener las demás celdas y partes protegidas. No convertir valores visibles a enlaces o fórmulas. Conservar navegación relativa y co-localizar el 01 compañero exacto, 02A, maestro, consultas y paquete técnico. Si un enlace vigente apunta a un paquete histórico, preservar su destino lógico e incluir la evidencia necesaria o acreditar la referencia persistente, sin dejarlo roto por reemplazar el ZIP.

## 7. Autoauditoría y criterios de aceptación

Auditar la salida efectivamente escrita, no sólo los registros intermedios. Ejecutar verificadores independientes del renderizador cuando sea posible. Reutilizar las pruebas de regresión pertinentes sin reabrir innecesariamente todas las suites históricas.

| Control | Criterio |
| --- | --- |
| Universo | 987 ID CO únicos, 2.275 fichas totales, 987 G visibles con todos los campos aplicables; ni omisiones ni fichas nuevas. |
| Casuística | Cada explicación corresponde a su código/curso real; no se pierde una actuación coexistente ni se adjudica otra a la ficha. |
| H/C/E | Concordancia de conjuntos por identidad, rol y episodio; H desconocida no sustituida por C; distinción entre H y afectación declarada E; tratamiento correcto de SIN INFORMACION. |
| Diferencia | Enumeración o explicación de cada diferencia material real, histórica invalidada o legítimamente justificada, según fuentes. Sin contradicción entre diferencias y acción. |
| Acción | Concordancia con AO vigente y el registro de actuaciones aprobado; NO APLICA no se confunde con cierre total; ratificaciones y comentarios preservados se distinguen de cambios. |
| Consultas | 175 gestiones activas y ocho retiros preservados; referencias GC válidas, sin reactivar archivadas ni inventar envío/recepción. |
| Manual | Las diez Manual y dos Insuficiente quedan visibles con su pregunta vigente y antecedentes; ausencia de preguntas resueltas, particularmente CANADA. |
| Texto | No quedan bloques de historia técnica de versiones, contadores obsoletos, números de fila como clave, «se interpreta» para confirmaciones, repeticiones o enlaces en G. |
| 02A y compañeros | SHA-256 de 02A, 01, consultas y propuestas exactamente igual a V7.2. C25, fórmulas, AO, AV, BB:BE y demás campos sin cambios. |
| Maestro protegido | A:F, H:L, fórmulas, estados, aportes humanos, demás hojas, navegación, estructura y filtros iguales en contenido y semántica; registrar los únicos cambios de G y formato/altura autorizados. |
| Navegación | Comprobar por ID destinos relativos de enlaces, incluido CO-987 en rango de filtro, 01 junto al maestro, enlaces a consultas y C25 de casos internos/archivados y evidencia técnica. |
| Idempotencia | Reejecución desde el mismo corte produce el mismo contenido de G y registro estructurado; reejecutar sobre V7.3 no concatena bloques, modifica los archivos protegidos ni pierde aportes. |
| Aceptación funcional | Excel nativo únicamente si está disponible y autorizado. De lo contrario, mantener el bloqueo explícito y el procedimiento de aceptación en copias. |

Contrapruebas mínimas:

- H desconocida con C presente no se convierte en «sin diferencias»; H parcial no se presenta como listado completo.
- Un caso CO-02 mantiene su respaldo y no genera una consulta; CO-05 con AO NO APLICA mantiene una diferencia pendiente y su borrador; CO-08 con H agotada conserva la solicitud; CO-03 y CO-04 mantienen afectación declarada fuera de H.
- Dos alimentadores/subalimentadores en el mismo paño conservan H/C y respuestas separadas; un episodio diferente no se agrega artificialmente al conjunto C; dos IDs CO de una fila no adquieren la misma causal automáticamente.
- Una ficha G2 archivada conserva su ID y no remite a una consulta activa inexistente; una ficha G2 no consultada no se presenta como una respuesta de Dx.
- CANADA: H de CGE no acreditada, artículo resuelto, titularidad abierta; CO-255 y CO-959 distinguen acciones. EMELCA: tres LD NO APLICA, RE con observación vigente. HELSBY/LOS MOLLES: respuesta recibida y correspondencia pendiente. VILLA DULCE/MAITENES: propuestas no aplicadas. HIJUELAS: CALDERA distinta de LA CALERA.
- Un texto G con bloques de versiones previas se reemplaza, no se amplía. Si el verificador recibe una H inventada, una diferencia errónea, un GC archivado descrito como activo o una acción que contradice AO, debe detectarlo; no conformarse con revisar que los rótulos estén presentes.
- Ensayo en copia con un aporte humano nuevo en H:L y una nota/comentario legítimo: se preservan. Si hay un aporte humano real dentro de G que no pueda separarse automáticamente del resultado anterior, conservarlo en el registro con su procedencia y no destruirlo silenciosamente; señalar el caso y pedir resolución de presentación, sin modificar campos humanos.

Registrar pruebas realmente ejecutadas, aprobadas, fallidas, omitidas y no ejecutadas; no declarar una verificación funcional nativa si no se realizó. La auditoría previa verificó 7.656 filas y la preservación de los tratamientos del corte, pero no constituye una nueva lectura exhaustiva de todas las fuentes originales. En V7.3 verificar las fuentes necesarias para cada explicación, sin inferir que los conteos previos demuestran semántica. Si el cotejo revela un problema material, registrarlo separadamente con evidencia y propuesta, sin resolverlo unilateralmente.

## 8. Entrega, publicación y continuidad

Publicar una nueva carpeta `V7.3` bajo los resultados de desarrollo de Hito 2.1 en Drive y `resultados/hito2-1-comunas-v7-3/` en Git. Preservar V7.2 y todas las carpetas anteriores con sus IDs. Se autoriza copiar a la nueva carpeta privada del mismo proyecto los cuatro libros inmutables (01, 02A, Consultas, Propuestas) para mantener una entrega autocontenida y navegación relativa; no mover, modificar ni cambiar permisos de sus originales. Si una copia requiere autorización adicional o falla, registrar la limitación y no eludirla. Verificar las huellas por descarga y su paridad con Git.

Mantener los siete archivos de la entrega:

- `01 Consolidado de respuestas.xlsx` (copia exacta).
- `02A BD Consolidado de trabajo.xlsx` (copia exacta).
- `03 Libro maestro de gestión.xlsx` (G de Comunas regularizada).
- `Libro de nuevas consultas de Comunas.xlsx` (copia exacta).
- `Planilla de registros propuestos para incorporación.xlsx` (copia exacta).
- `Informe H2.1 Comunas V7.3.md`.
- `Paquete técnico H2.1 Comunas.zip`, con el registro estructurado de las 987 fichas, localizadores y censo por ID/C25, comparación G antes/después, controles de integridad y navegación, pruebas y evidencia histórica necesaria para los enlaces del maestro. Conservar referencias a paquetes históricos, los ocho retiros y las preguntas Manual vigentes. No crear un libro operativo adicional.

El informe debe contener un resumen ejecutivo del resultado, universo y estados conservados; muestras reales de cada casuística (hasta tres por casuística si hay variantes materiales, priorizando distintas Dx), con el texto G completo y el respaldo correspondiente; revisión específica de las 12 fichas que requieren intervención humana; resultados de la comparación de los cuatro binarios inmutables, navegación, estructura del maestro y prueba de idempotencia; cualquier hallazgo no resuelto y su alcance. Mostrar el formato nuevo como realmente queda en las celdas, no sólo como maqueta.

Crear `manifiestos/hito2-1-comunas-v7-3.json` con corte de entrada, implementación, productos, IDs, rutas, hashes, tamaño, pruebas y estado de aprobación. Conservar el catálogo de IDs de V7.2; si se versiona una referencia V7.3, debe conservar exactamente las identidades y relaciones de negocio. Versionar este encargo, el generador y las pruebas. Actualizar `AGENTS.md`, `ESTADO.md`, `DECISIONES.md`, `REGLAS.md`, `DATOS.md` y `docs/CONTINUIDAD_NEGOCIO_25F.md` en lo pertinente a la nueva regla de presentación, preservando decisiones históricas. Registrar el cambio en el punto de reanudación durante la ejecución. No modificar documentos de reglas de otros ejes. Revisar diff, concurrencia, rama y remoto antes de publicar. Publicar únicamente en `desarrollo` y verificar la publicación.

### Aceptación de Excel y siguiente paso

La aceptación funcional nativa sigue pendiente del usuario. Descargar copias exactas de H1 y V7.3, abrir en Excel de escritorio, comprobar apertura sin reparación, AQ/AT/AU/BA, filtros, hojas soporte, recálculo completo `Ctrl+Alt+F9`, guardado y reapertura. Abrir el maestro junto a sus compañeros con nombres originales, filtrar hasta CO-987, comprobar visualmente la lectura de G y navegar casos históricos, G2 activos, internos/archivados. No guardar esas copias sobre los productos publicados. La edición mediante una biblioteca Python o la inspección XML no sustituye esta comprobación.

Al terminar, informar el commit real, carpeta Drive, las cinco planillas y evidencia, cuántas G se generaron, los controles efectivos, las limitaciones y el siguiente paso. El resultado queda como **candidata V7.3 para cotejo focalizado y aceptación funcional**. No declarar cierre aprobado ni autorizar por sí mismo el paso a Mecanismos de Recuperación. La decisión de consolidar en `main` y avanzar al siguiente eje corresponde al usuario.

**Fin del encargo V7.3.**
