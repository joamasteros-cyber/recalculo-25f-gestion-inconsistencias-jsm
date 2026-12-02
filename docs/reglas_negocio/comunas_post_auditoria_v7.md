# Encargo V7 — Cierre del tratamiento automático de Comunas (Hito 2.1)

**Proyecto:** Recálculo 25-F · EAF 089-2025 · interrupción 2451.  
**Repositorio:** https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias  
**Rama:** `desarrollo`. **Entrega:** candidata V7 ejecutada, verificada y publicada para auditoría independiente. **No hacer merge a `main`.**

## 1. Mandato y alcance

Implementa y ejecuta las decisiones de ingeniería aprobadas el 2 de diciembre de 2026, descritas en este encargo. No entregues solamente un plan. V7 es una iteración **incremental, acotada y de cierre del tratamiento automático de Comunas**; no es un nuevo diseño del Hito 2.1.

La auditoría V6 y la revisión conjunta de los comentarios por casuística confirmaron que la mayor parte de los automatismos funciona correctamente. Preserva esos resultados. Las reglas de este documento prevalecen sobre instrucciones anteriores incompatibles, en particular la generación de consultas complementarias CO-02, la conservación de observaciones de ausencia contradichas por el cálculo y la falta de gestión cuando el listado habitual queda completamente inválido. No reabras decisiones ya aprobadas. No inventes otras reglas para aumentar el número de automáticos o reducir los comentarios.

El producto final de esta etapa debe quedar preparado para el flujo **automático → corrección manual de ingeniería → auditoría de las correcciones manuales**. Identificar un caso Manual legítimo no es un fallo del automatismo. Sí lo es dejar una actuación sin identificación, un pendiente artificial, una pregunta sin contexto o declarar resuelto un asunto que exige intervención humana.

No autoriza modificar `main`, aplicar cambios al motor oficial, calcular EnS oficial, despachar consultas, incorporar o eliminar consumos, modificar su identidad eléctrica, comuna física, potencias, horas, mecanismos, suministradores ni otros ejes. No autoriza ejecutar las decisiones de los casos Manual. Se permite reparar la estructura técnica del XLSX para recuperar su funcionalidad original sin cambiar su lógica de cálculo. Cualquier merge exige autorización separada.

## 2. Punto de partida y recuperación

| Referencia | Corte |
|---|---|
| H1 V8.2.1 aprobado en main | `84c106d7eb311364ddf44ef4464e80efbfb737eb` |
| V5 auditada | `f5576aec8cb00339653b04d81c9ac9fd4b92a615` |
| V6 publicada | `5d79744cdccec7a2ed91f87de49ec8192351b77b` |
| Implementación V6 | `3f571041ff9817d2f6711b4998ae589cec39ad24` |
| 02A H1 SHA-256 | `ba0ef974280ee33454a78fa155a83cbb6a9ccb8b6d6b45da4866d86755d88d26` |
| 02A V6 SHA-256 | `17d0ab5e369ae2c0cdebee07f051f3599b8d3fbca3c234a60aa443c1589a0bfb` |
| 03 V6 SHA-256 | `a479aabdfbc065c2bc74d2a510eb63801d42f29834d5be2e42b878daad7575d3` |
| Nuevas consultas V6 SHA-256 | `ed1e5f05dd944ca336cf80740a0cc9ffeaf12e0449376e35765002db935169c5` |
| Paquete técnico V6 SHA-256 | `a8b6567703d87655adfc1ddd3ceb542a09f891de0c1a1875289cee018f6ab611` |

Referencias:
- `manifiestos/hito2-1-comunas-v6.json`, `manifiestos/catalogo-comunas-v6.json`, `manifiestos/hito1-v8-2-1.json`, `manifiestos/recuperacion-comunas-v3-v4.json`.
- `resultados/hito2-1-comunas-v6/`, `docs/reglas_negocio/comunas_post_auditoria_v6.md`.
- [Carpeta V6](https://drive.google.com/drive/folders/1wdXcRHsqd8nwMKv1N7YjAJCG35AGTzWN), [V5](https://drive.google.com/drive/folders/1DpamSYRThGqu4tGTOBKO4j1qKxSQoBZd), [02A H1](https://drive.google.com/file/d/1tzOolif844xWgkZr-Ve80MivJfJBPIjb/view).
- Paquete V6: `censo-v6.json`, `casos-internos-g2-v6.json`, `registro-co-g2-v6.json`, `preguntas-manuales-v6.json`, `correspondencias-g3-v6.json`, `reconstrucción-claves-g2-v6.json`, `prosa-v6.json`, `auditoría-v6.json`, manifiesto y pruebas. El paquete V5 y el canon H1 contienen las fuentes y respuestas necesarias para verificar la semántica de los casos.

Al iniciar, lee `AGENTS.md`, `docs/CONTINUIDAD_NEGOCIO_25F.md`, `docs/PROTOCOLO_CONTINUIDAD_25F.md`, `ESTADO.md`, `DECISIONES.md`, `REGLAS.md`, `DATOS.md` y las reglas pertinentes. Comprueba rama, HEAD remoto, integridad de los insumos, cambios locales y aportes humanos posteriores al corte. Si existe trabajo concurrente, no lo sobrescribas. Reutiliza los módulos V6 y dependencias pertinentes (`hito2/revision_co_v6.py`, `libros_co_v6.py`, `base_co_v6.py`, `ejecutar_comunas_v6.py`, `auditar_comunas_v6.py`). Usa el checkout existente; no crees worktree salvo autorización. No reconstruyas innecesariamente V3–V6.

Usa scripts determinísticos y verificadores independientes, con checkpoints y commits intermedios coherentes en desarrollo. Actualiza continuidad durante la ejecución. Trabaja sobre copias y separa entradas, salidas y evidencias. No sacrifiques integridad para ahorrar uso; evita repetir pruebas históricas sin necesidad. Si falta un insumo material, registra el bloqueo y entrega lo acreditado sin inventar hechos.

### 2.1. Controles de partida reproducibles

- 7.656 registros C25, 122.496 fórmulas en sus filas, nueve hojas originales en 02A (seis ocultas).
- 857 fichas CO históricas, 1.057 DXQ emitidas; 127 fichas G2 internas V6 (CO-858 a CO-984), total 984 CO y 2.272 fichas del maestro incluyendo otros ejes. No equiparar esos universos.
- 158 filas de gestión en `Consultas de comunas` (31 previas + 127 G2 internas). 977 C25 con texto distinto de NO APLICA, 3.926 AO distintos de H1. Son referencias del corte, no metas a imponer.
- V6: cero tratamientos `Pendiente`, cero actuaciones CO sin AV en el alcance registrado; diez CEN G1 residuales, uno de ellos (SAN JAVIER NIRIVILO) sin ficha CO y fuera del seguimiento principal. 973 fichas Automático/Trabajado, nueve Manual/Pendiente y dos Insuficiente/Pendiente.
- 187 C25 CO-03 en 29 fichas Enel; 47 C25 CO-02 en 15 fichas; 10 C25 CO-04 en tres fichas; 280 C25 CO-07; 716 C25 CO-08; 512 C25 CO-09. Las casuísticas se superponen.
- 68 C25 con el literal histórico «dependiente de la topología en la red» (23 claves de alimentador): 50 Automático, nueve Manual, nueve sin AV ni tratamiento CO. Inventario exacto en Anexo A. Verificar por fila y cláusula, no por cantidad de textos únicos.

Estas cifras se contrastaron con los binarios V6 y/o su manifiesto. Si el corte real difiere, explicar el delta y conservar los nuevos aportes; no adaptar artificialmente la salida para cumplir un número.

## 3. Acuerdos de negocio definitivos (diez puntos)

### 3.1. CO-01 — LuzParral: retirar ratificación redundante cuando H y C coinciden

Fichas CO-841 (SAN CARLOS) y CO-842 (ÑIQUÉN), seis C25 por ficha. Se recibió el listado PARRAL, SAN CARLOS y ÑIQUÉN, coincidente con el cálculo. La respuesta declara afectación efectiva de las tres comunas y explica que la diferencia respecto de registros históricos obedece a la evolución y configuración topológica de la red MT de LuzParral al 25-02-2025.

AO V6: «La Empresa Distribuidora informa que las comunas de PARRAL, SAN CARLOS y ÑIQUEN resultaron afectadas durante el evento.»

**AO V7 esperado: `NO APLICA` en los doce C25**, previa constatación de H = C en el mismo alcance. Conservar la explicación literal y su fuente en la base habitual/evidencia, y explicar en G del maestro que se recibió el listado válido, se actualizó H, se comprobó coincidencia y se retiró la ratificación redundante. No eliminar otra cláusula independiente. Aplicar esta decisión a otros CO-01 inequívocamente equivalentes si existen; no a una afectación excepcional CO-03 ni a declaraciones H/E distintas CO-02/04. EMELCA Manual no se resuelve por esta regla.

### 3.2. CO-02 — Enel: la distinción H/E es suficiente; no volver a consultar

Decisión A aprobada por ingeniería. La respuesta «Además de la comuna afectada al momento de la falla, en topología basal se afecta también a ...» permite considerar explicada la diferencia entre las comunas declaradas afectadas y las adicionales de la cobertura habitual. No exige una segunda consulta sólo para que ratifiquen esa diferencia. No inventar una causa topológica específica, no agregar «únicamente» ni afirmar expresamente una no afectación no declarada.

Ejemplo aprobado CAMILA (CO-338, C25-2533): H = LO BARNECHEA y VITACURA; C = VITACURA. Conservar el comentario:

> La Empresa Distribuidora informa que el alimentador abastece habitualmente las comunas de LO BARNECHEA y VITACURA, identificando a la comuna de VITACURA como afectada durante el evento.

YUNGAY (CO-370): H = CONCHALI, INDEPENDENCIA y RENCA; C = CONCHALI y RENCA. GOYCOLEA (CO-493): H = EL BOSQUE y LA CISTERNA; C = LA CISTERNA. La misma regla aplica cuando el contexto íntegro y la fuente confirmen equivalencia semántica y el alcance C25 esté acreditado.

**Preservar los 47 comentarios de las 15 fichas** (salvo homologación tipográfica justificada, sin cambio semántico). No generar consulta por CAMILA. Retirar de la hoja de nuevas consultas las 14 filas equivalentes de Anexo B; antes, verificar por cada ID que se trata del faltante adicional ya explicado y que no contiene otra diferencia independiente ni una respuesta humana nueva. Si existe otra gestión válida en la misma fila, separar sólo el alcance resuelto y conservarla; si hay respuesta humana, no destruirla. Registrar el retiro, razón, fuente, ID histórico GC y alcance en evidencia y en G del maestro. Actualizar G para que no remita a consultas retiradas. No renumerar GC ni alterar las 1.057 DXQ históricas. No alterar las consultas CO-05 u otras diferencias genuinas. Si algún caso no es semánticamente equivalente, conservar su gestión legítima y documentar la diferencia, no forzar la baja para llegar a 14.

### 3.3. CO-07 — Homologación editorial de las transferencias previas

Para las cláusulas de transferencia de carga acreditadas, adoptar la misma introducción que CO-06A/B:

- Singular: «Respecto de la ausencia de registros de la comuna de [COMUNA], la Empresa Distribuidora informa que esta comuna no resultó afectada debido a transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento.»
- Plural: «Respecto de la ausencia de registros de las comunas de [COMUNAS], la Empresa Distribuidora informa que estas comunas no resultaron afectadas debido a transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento.»

Ejemplos: QUILAPÁN CO-105, SAN VICENTE; LONGOTOMA CO-219, CABILDO, LOS VILOS y PETORCA; MALALHUE CO-851, LOS LAGOS. Revisar los 280 destinos CO-07 V6 y las cláusulas acreditadas que correspondan. Conservar exactamente el conjunto de comunas, atribución y alcance de cada causal. No aplicar una sustitución global que cambie otra cláusula, agregue comunas o confunda una transferencia previa con un mecanismo de recuperación durante el evento. En textos mixtos preservar cada respaldo independiente. Mantener el tratamiento y la identificación existentes; la mejora es editorial.

### 3.4. CO-08 — Si la rectificación agota la cobertura habitual, pedir un listado válido

Cuando una respuesta acredita que una comuna histórica era referencial o desactualizada, rectificar H en la base interna, no los consumos. Retirar exclusivamente su explicación de AO. `NO APLICA` si no quedan otras cláusulas pertinentes.

**Nueva regla:** después de integrar todas las respuestas válidas de una misma identidad y alcance, si el conjunto habitual acreditado restante queda vacío, el antecedente que levantó la inconsistencia ya no es válido. Crear una gestión complementaria para solicitar el listado completo actualizado. No interpretar un vacío como cobertura cero ni usar C como sustituto automático de H. Si existe otro listado válido acreditado para la misma identidad, conciliar primero; no reconsultar si el vacío era aparente. No mezclar episodios o instalaciones.

Ejemplo SAN ANTONIO, CO-836, LuzOsorno: H histórico QUELLON, C SAN PABLO, respuesta que QUELLON correspondía a declaración desactualizada, sin listado válido restante. AO permanece NO APLICA salvo otra cláusula válida.

Pregunta sugerida: «Favor informar el listado actualizado de comunas que abastece habitualmente el alimentador, considerando que la declaración anterior fue identificada como referencial o desactualizada. Precisar la cobertura que correspondía al evento del 25-02-2025.»

Usar el formato existente del libro de nuevas consultas (gestión de vigencia/listado habitual; respuesta en texto libre y no una causal de faltante ni petición ficticia de MW). Identificar empresa, instalación/barra/paño/alimentador, H histórico, H rectificado vacío, C, fuente de rectificación, ID CO y un ID de gestión GC persistente. Una pregunta por identidad/alcance necesario, no por C25. Mantener historial de H, vigencia, fuente y rectificación en `Comunas habituales`; representar claramente que se desconoce el listado vigente. No usar «SIN INFORMACION» como comuna. En G explicar resolución de la inconsistencia original y la gestión complementaria aún no enviada. Revisa transversalmente las rectificaciones V6, incluidas las adicionales de la revisión histórica, y entrega el censo de H antes/después, con y sin nueva consulta. No fijar de antemano un total de nuevas preguntas.

### 3.5. Homologación de denominaciones: una sola grafía de uso predominante

Construir un catálogo de comparación reproducible y persistente a partir de las denominaciones de la columna Z (Comunas) de los 7.656 C25 H1/V6, valores de las respuestas y coberturas. Para variantes **inequívocamente equivalentes**, usar la grafía más frecuente en la planilla de cálculo; registrar los conteos, la selección y la evidencia de equivalencia. Si hay empate, preferir la grafía ya vigente en el catálogo del proyecto, siempre que esté acreditada; si persiste una ambigüedad real, dejar para decisión Manual. No aplicar distancia de edición o equivalencia fonética indiscriminada.

- LLAYLLAY / LLAY LLAY / LLAI LLAY: misma comuna; adoptar la denominación predominante. En el binario V6 cotejado, Z contiene LLAY LLAY (16 C25).
- TREGUACO / TREHUACO: misma comuna; adoptar la predominante. En V6, TREHUACO (10 C25).
- Tildes, espacios, mayúsculas y otros errores tipográficos inequívocos: normalizar para comparar, utilizar la grafía representativa en las salidas de gestión y los comentarios que se reescriban.
- **CALDERA y LA CALERA son comunas distintas.** Nunca fusionarlas ni retirar una observación alegando equivalencia. HIJUELAS es un ejemplo que requiere preservar la distinción y sus fuentes.
- FLORIDA / LA FLORIDA: no homologar globalmente. Distinguir mediante contexto territorial acreditado; pueden ser comunas diferentes. CANADA requiere revisar esa correspondencia y su gestión de titularidad. No corregir unilateralmente.

Preservar Z y todos los campos originales de cálculo; la homologación opera sobre comparación y representación derivada en AO, G y los libros de gestión. Conservar los literales originales de respuestas, observaciones históricas y BE. No reescribir respaldos aprobados sólo para aplicar cosmética general. Registrar qué variantes se reconocen, las que se mantienen distintas y las que requieren Manual.

### 3.6. Retirar observaciones de ausencia contradichas por el cálculo del mismo ámbito

Si una cláusula histórica afirma la falta de una comuna y se acredita que la comuna está presente en el cálculo **del mismo alcance eléctrico y temporal**, la observación carece de fundamento. Retirar exclusivamente ese alcance de la cláusula. Para una frase multicommuna, restar las comunas que realmente están presentes y conservar las demás que sigan siendo válidas. Si no queda ninguna cláusula válida, AO = NO APLICA. No reemplazar una causal por otra sin fuente.

Reconstruir la clave desde el canon y la base de cálculo: distribuidora, instalación/subestación, barra, paño, alimentador/consumo, evento y episodio (inicio/disponibilidad y el alcance horario de la consulta); usar sólo las correspondencias eléctricas ya aprobadas o acreditadas inequívocamente. Respetar el alcance RE/LD cuando corresponda. No exigir el mismo nombre de LD cuando una correspondencia aprobada demuestra su identidad; no usar sólo S/E o sólo paño, ni buscar la comuna en otro episodio, otra empresa o un alimentador vecino. Usar las equivalencias de §3.5. Presencia en una fila de otro ámbito no autoriza el retiro. Si se contradice un respaldo explícito y vigente, y no una simple observación histórica obsoleta, documentar la divergencia para Manual en lugar de descartar una respuesta técnica.

**COELEMU CO-271 + CO-957, C25-7614 y los otros diez del grupo indicado en Anexo A**: C contiene COELEMU, TOME, TREHUACO; FLORIDA fue rectificada, NINHUE y QUIRIHUE tienen respuesta de no afectación. Verificar los once episodios/destinos. Retirar la frase histórica de falta de TREHUACO donde se acredita su presencia en el mismo alcance.

AO V7 esperado en los destinos acreditados:

> Respecto de la ausencia de registros de las comunas de NINHUE y QUIRIHUE, la Empresa Distribuidora informa que estas comunas no resultaron afectadas debido a la configuración topológica de la red de distribución al momento del evento.

No reintroducir FLORIDA ni eliminar el respaldo NINHUE/QUIRIHUE.

**LO CAMPO CO-963, C25-7177 a C25-7182:** verificar la falsa falta de LLAI LLAY frente a LLAY LLAY presente en C del mismo episodio. Retirar sólo la cláusula contradictoria; NO APLICA donde no quede otra válida. No cambiar la comuna física.

Para identificar la actuación de retiro de una falsa ausencia histórica, reutiliza un ID CO realmente correspondiente si existe; de no existir, crea una ficha interna al final conforme a §4. Catalogar explícitamente esta nueva naturaleza de corrección (nombre claro como «Ausencia histórica contradicha por cálculo» y un código estable no colisionante). No disfrazarla de CO-08 (rectificación de H por respuesta) ni de CO-09 (sobrante G2). El código técnico exacto no está prescrito: documentarlo, no introducir una nueva regla de negocio. Si coexiste otro tratamiento, mantener ambos sin duplicaciones.

### 3.7. Censar y resolver los 68 comentarios históricos de topología genérica

Revisar exhaustivamente los C25 del Anexo A, agrupando por identidad y episodio, y buscar todas las variantes equivalentes del literal histórico en el universo completo (incluidos los comentarios mixtos). El inventario de 68 es un punto de partida verificable, no una orden de eliminar 68 comentarios. Revisar cada cláusula, no sólo la etiqueta BB de la fila. Para cada comuna mencionada reconstruir H conocido antes de la consulta, C del alcance correspondiente, consulta realmente emitida (si existe), respuesta literal y fuente, rectificación posterior, estado de la identidad y comentario original H1/V6. Clasificar el resultado con estas reglas, en este orden lógico:

| Situación comprobada | Acción |
|---|---|
| Falsa ausencia histórica contradicha por C del mismo alcance, incluida grafía equivalente | Automático: aplicar §3.6. |
| Respuesta acreditada que resuelve o rectifica exactamente la ausencia | Automático: aplicar la casuística vigente correspondiente; no volver a consultar lo resuelto. |
| Respaldo histórico técnicamente válido y no contradictorio, sin necesidad real de nueva actuación | Conservar el texto y su procedencia. No inventar ratificación, ficha ni trabajo artificial. Si ya existe gestión CO, mantener la trazabilidad. |
| Inconsistencia real no resuelta, identidad dudosa, antecedente insuficiente o contradicción que exige ingeniería | Manual: vincular a ficha CO pertinente, aportar antecedente, pregunta concreta y alternativas para discusión. |
| Cláusula fuera del alcance de una ficha G2 o G3 que coexiste en la fila | Resolver por su propia identidad y naturaleza; el ID G2 de la fila no acredita por sí solo la ausencia G3. |

Atención especial: nueve C25 sin ID CO en cuatro claves (SECTOR MARIANO-LA UNION, CHUYACA, EMOS MALLOCO y CON CON). Buscar primero en el canon y las respuestas, no suponer que nunca se consultó. Si hay ficha válida, recuperarla. Si se verifica una inconsistencia real que requiere gestión y no tiene ficha, crear un CO interno al final, con origen explícito y curso Manual o Automático según la actuación acreditada. Si el comentario es un respaldo válido que no requiere intervención, conservarlo y dejar constancia técnica; no generar un caso artificial. Esto no contradice la regla de cero actuaciones sin CO: una fila sin actuación no necesita metadatos ficticios.

Revisar por separado las coexistencias con G2, especialmente ARTIFICIO, LA PALMILLA, CRUCERO, SAN PABLO, RIO BUENO, PUERTO OCTAY, CUQUIMO, CANADA y los demás grupos del Anexo A. En ARTIFICIO/LA PALMILLA no confundir CALDERA con LA CALERA; en CANADA mantener titularidad Manual. En CUQUIMO no extender una causal de transferencias a RIO NEGRO sin evidencia específica. En SAN PABLO/RIO BUENO no extender una rectificación de QUELLON de un alimentador a otro sólo por cercanía geográfica o texto repetido. Los casos VILLA DULCE y MAITENES pertenecen al tratamiento Manual de nuevos consumos; conservar sus propuestas y antecedentes, sin sustituir todavía sus comentarios por una conclusión de afectación no conciliada.

El informe debe contabilizar los 68 C25 y las cláusulas revisadas, incluyendo todos los adicionales detectados, con balance separado de retiros, reescrituras acreditadas, preservaciones y Manual. Mostrar para cada grupo por qué la acción procede. No exigir cero apariciones del literal histórico, sino cero casos omitidos o tratamientos incompatibles con estas decisiones. Si queda un texto histórico, explicar la razón exacta y si existe o no una gestión Manual asociada.

### 3.8. HELSBY y LOS MOLLES: comprobar identidad, no confundir respuesta con aplicación

- HELSBY CO-378, Enel, C25-4801 a C25-4805: S/E emitida 676 frente a derivada 794; barra 1030, paño 33438, comuna LAS CONDES; listado recibido LAS CONDES, coincide con topología basal.
- LOS MOLLES CO-036, CGE, C25-5855: S/E emitida 2163 frente a derivada 578; barra 1644, paño 28928, comuna MONTE PATRIA; listado recibido MONTE PATRIA.

Consultar fuentes autorizadas del catálogo eléctrico, identificación de paños y barras, canon, base identificada 02 y antecedentes de H1; no acreditar correspondencia sólo porque nombre, paño o comuna coincidan. Explicar la divergencia real de subestación y el alcance de los registros con evidencia reproducible. Si se confirma inequívocamente la correspondencia y el listado recibido coincide con C, resolver conforme CO-01, actualizar H y AO = NO APLICA salvo otras cláusulas. Si no se acredita, conservar el CO, curso Manual, estado de seguimiento abierto y pregunta de ingeniería concreta. No cambiar la identidad eléctrica de la fila.

En el segundo escenario, **corregir la afirmación inexacta de falta de pronunciamiento** en AO, pues existe una respuesta. Usar prosa factual del tipo «Comentario CEN: Se recibió información de cobertura habitual de la Empresa Distribuidora; no ha sido posible acreditar su correspondencia con el alimentador de los registros de cálculo.» Ajustar singular/plural y alcance según los hechos acreditados. No atribuir a la empresa la divergencia si no está demostrada, no inventar que la respuesta es inválida y no incorporar su listado como cobertura del C25 sin correspondencia. Registrar en G y evidencia el detalle de IDs de subestación, fuentes, cotejo y decisión pendiente. Una precisión editorial de una observación Manual no equivale a resolver la inconsistencia.

### 3.9. SAN JAVIER NIRIVILO: ficha interna Manual al final

C25-6729, coordinado 114, S/E 1613 NIRIVILO, barra 2484, paño 32851, alimentador SAN JAVIER NIRIVILO, comuna SAN JAVIER. En V6 conserva el CEN G1 de falta de pronunciamiento pero quedó sin ficha principal. El canon no acreditó una relación DXI/DXQ para esa fila y CO-166 corresponde a otra distribuidora.

Crear un ID CO interno persistente, siguiente a los vigentes (desde CO-985, previa comprobación del registro persistente), al final de la hoja Comunas. No reutilizar CO-166 ni inventar DXQ, ID de consulta emitida, recepción o respuesta. Declarar «Antecedente interno de Comunas; no se ha acreditado una consulta original correspondiente a este registro». Mantener Manual y NO APLICADO si sólo se identifica la gestión y no existe una corrección de AO. Conservar literalmente la observación histórica como antecedente (BE) y ajustar, si corresponde, sólo la afirmación no demostrada de que la distribuidora no respondió: distinguir ausencia de consulta acreditada de ausencia de respuesta a una consulta que sí fue emitida. Si se modifica editorialmente AO, reflejar el cambio real en BD y explicar que sigue Manual. La pregunta de ingeniería es si existe una solicitud/pronunciamiento aplicable a esta empresa, instalación y paño, y cómo acreditar su cobertura. Registrar fuentes, C25 y vínculo efectivo maestro↔02A. Si aparece una ficha histórica inequívocamente aplicable al revisar las fuentes, documentar esa evidencia y no duplicar la identidad; en ningún caso dejar el asunto fuera de la hoja principal.

### 3.10. Integridad, funcionalidad y cierre del seguimiento

Actualizar los resúmenes del maestro y todas las referencias que dependan del número de fichas. Los 857 CO originales y las 1.057 DXQ emitidas siguen siendo universos históricos inmutables; las 984 fichas CO V6 y los 2.272 casos totales son el punto de partida vigente antes de las altas internas V7. Contar dinámicamente las fichas adicionales reales; no fijar el total final por anticipado ni sumar una respuesta por cada caso interno. Mantener visibles las diferencias entre respuesta acreditada, tratamiento automático trabajado, corrección aplicada en desarrollo, nueva consulta sin despachar y caso Manual abierto.

La comprobación funcional en Excel nativo sigue siendo un bloqueo de aprobación: véase §6. No declarar el archivo operativo sólo porque las fórmulas se conservan en XML.

## 4. Contrato transversal de trazabilidad y gestión

### 4.1. Identidades y columnas de 02A

Conservar `AV` = ID Comunas, `BA` = ID registro (C25), `BB` = Casuística CO, `BC` = Tratamiento CO, `BD` = Aplicación CO, `BE` = Valor anterior CO. No añadir columnas. Toda actuación de Comunas, automática o manual, debe corresponder a uno o más IDs CO auténticos y pertinentes presentes en el maestro. Usar la convención vigente de IDs múltiples, ordenados y sin repetición. No generar IDs genéricos de gestión ni usar C25/GC/DXQ como sustitutos de CO en AV. No borrar un ID válido sólo porque su aplicación quede reservada; una asociación demostrada incorrecta se excluye y se documenta, preservando otros vínculos independientes.

Conservar los 127 IDs G2 V6 (CO-858 a CO-984) y su mapeo persistente. Para nuevos casos reales sin ficha, usar IDs correlativos posteriores a los vigentes, orden determinístico y registro persistente de clave/ID. No renumerar casos anteriores, ni generar un CO por fila o por mera aparición de un literal. Mantener el origen de la ficha: emitida históricamente, interna no consultada o sin consulta original acreditada, según corresponda. Separar casos y consultas; una nueva gestión complementaria no implica necesariamente una nueva ficha. No inventar recepciones.

Mantener BC con clases Automático, Manual e Insuficiente (esta última sólo para los casos de insuficiencia de respuesta ya definidos, con acción humana visible). `Pendiente` es un estado de seguimiento del maestro, nunca un tipo de tratamiento. Si una fila reúne actuaciones automáticas y manuales, reflejar su curso Manual cuando exige decisión restante, identificando cada actuación y su alcance en evidencia y G. No esconder decisiones Manual bajo un estado Trabajado. No crear un Manual por un candidato excluido que no presenta una inconsistencia real.

BD binaria APLICADO/NO APLICADO en el ámbito CO, según corrección válida de AO vigente frente a H1; no marcar por modificación exclusiva de AV, H, catálogo o maestro, por ratificación literal o por mera reversión de una escritura errónea. BE debe conservar el AO original H1 íntegro e inmutable, no el comentario V6 ni una versión normalizada. En evidencia separar delta V6→V7, corrección acumulada H1→V7, mejora editorial, ratificación sin escritura y gestión Manual. APLICADO no significa cierre operativo ni validación de consumo. Filas fuera de la gestión CO conservan campos BB:BE vacíos salvo actuación independiente acreditada. Preservar íntegramente otros ejes.

### 4.2. Maestro 03: un único instrumento de gestión

Mantener diseño, columnas y hojas existentes. Incorporar las nuevas fichas al final de `Comunas`, con enlaces reales a sus fuentes o antecedentes internos. En E/F mantener tratamiento y estado coherentes. G (Resultado automático) debe contener prosa visible que explique, por ficha, qué información existía, qué se recibió, qué comunas están en C, qué cambió en AO o H, qué consultas adicionales se retiraron o agregaron, alcance de los C25 y qué queda para decisión humana. Evitar texto mecánico, identificadores de navegación como sustituto de prosa, o afirmar que una gestión no enviada fue respondida.

Si existe Manual, G debe proporcionar la pregunta concreta para conversar, la evidencia, identidad, fuentes, alcance C25 y acción automática parcial si existió. Actualizar G de todas las fichas afectadas, incluidas las de CO-02 cuyas consultas se retiren, CO-08 con H inválido, CO-07 reescritas y las nuevas correcciones históricas. No dejar G con un enlace a fila eliminada o referencias a gestiones vigentes inexistentes. Conservar los campos humanos H:K y demás datos de seguimiento, aportes y respuestas introducidos por usuarios; no reiniciar estados manualmente modificados sin conciliar su significado. Reconstruir y verificar destinos de hipervínculos cuando cambien números de fila.

Actualizar `Casuísticas CO` con la regla nueva de falsa ausencia, homologaciones, criterios y casos internos, sin crear una hoja adicional. Mantener las diez casuísticas automáticas, cinco especiales y tres variantes de correspondencia ya vigentes, sin alterar las reglas protegidas. Si se añade un código descriptivo para una actuación nueva aprobada, explicar su diferencia de CO-08/09. Actualizar `Resumen`, encabezados, fórmulas/rangos y denominadores de gestión para que coincidan con las fichas reales, sin confundir las nuevas internas con las emitidas. No cambiar otros ejes salvo el resumen transversal y referencias legítimas.

### 4.3. Libro de nuevas consultas

Conservar exactamente las dos hojas existentes: `Comunas habituales` y `Consultas de comunas`, con formatos, claves, campos visibles, filtros, validaciones y campos de respuesta humana vigentes. Retirar únicamente los alcances CO-02 resueltos de Anexo B. Mantener trazabilidad de los borradores retirados en el paquete técnico y G, no dejarlos como preguntas activas. Conservar los 127 G2 internos y sus IDs como sobrantes no consultados originalmente; retirar una observación CEN G2 de AO no significa que se haya ratificado la afectación ni que se deban borrar los sobrantes del libro complementario. Mantener todas las demás consultas legítimas, incorporando las nuevas solicitudes de cobertura habitual de §3.4 y gestiones complementarias que se deriven estrictamente de reglas aprobadas. No despachar. No duplicar gestiones por identidad/comuna/episodio. Reconciliar IDs, enlaces y numeración estable de las gestiones GC; conservar aportes humanos y su procedencia.

## 5. Regresiones de negocio y casos Manual que se preservan

No reabrir las casuísticas ya aprobadas ni regenerar sus textos si no son afectados por §3. Conservar:

| Casuística | Invariante |
|---|---|
| CO-01 | Listado válido, H=C: retirar observación original de falta de listado. |
| CO-02 | Conservar 47 respaldos positivos y cobertura habitual; aplicar nueva decisión sobre reconsultas. |
| CO-03 | 187 C25/29 fichas Enel con respaldo de afectación excepcional fuera de H, incluyendo CENTENARIO CO-380, LO PINTO CO-400, HUINGANAL CO-508 y los demás. No confundir con sobrantes históricos G2. |
| CO-04 | COPIHUES CO-716, W MARTINEZ CO-435, LO ENCALADA CO-766: preservar cobertura habitual y afectación explícita del evento, 10 C25. |
| CO-05 | SELVA OSCURA CO-296, YUNGAY CO-298 y CARTAGENA CO-287, entre otros: conservar nuevas consultas por diferencias genuinas sin justificar y AO = NO APLICA si no hay otro respaldo. |
| CO-06A/B | ROMERAL, LAS ROSAS, FLOR DEL LLANO, PORVENIR, LICANCO y equivalentes: preservar justificación topológica acreditada, comuna y momento exactos. |
| CO-07 | Preservar causal de transferencias previas; sólo homologar redacción. |
| CO-08 | Preservar rectificaciones internas, historial y cláusulas coexistentes; nueva consulta sólo cuando H quede sin cobertura válida acreditada. |
| CO-09 | Cero observaciones CEN de sobrantes en AO, conservar los IDs internos y consultas complementarias G2, no borrar respaldos positivos o de ausencia. HIJUELAS CO-934 y RED COIHUECO CO-903/CO-045, por ejemplo. |

Preservar las correspondencias G3 de V6: MALLERMO CO-010 (C25-7086 a 7089), PICHILEMU CO-011 (C25-1975 a 1978), CHILLANCITO/CENTRAL CO-015 (C25-0269/0270), NANCUL CO-281 (C25-0751); sus once tratamientos acreditados. Los tres candidatos de contexto PUERTO C25-6320, CHALLAY C25-0165 y LONGOTOMA C25-0452 quedan excluidos de gestión artificial. Conservar los 39 destinos G3-A históricos y las variantes G2-A/B ya acreditadas, las fuentes DESA/Litoral, y las restricciones horarias de LLUTA.

Mantener para conversación con ingeniería, sin resolución unilateral:

| ID | Gestión restante |
|---|---|
| CO-002 LA OBRA | Falta pronunciamiento acreditado; conciliar paño. |
| CO-036 LOS MOLLES / CO-378 HELSBY | Resolver sólo si la evidencia permite la correspondencia §3.8; si no, Manual. |
| CO-054 NINQUIHUE, CO-132 LONCOCHE, CO-255 CANADA | Titularidad/asociación LD, respetar restricciones de empresa e instalación. |
| CO-187 FRONTERA, CO-209 CAMILO HENRIQUEZ | Insuficiencia por homonimia; gestión de ingeniería Manual, sin homologar instalaciones. |
| CO-337 EMELCA 52C4 | RE con comuna SIN INFORMACION sigue Manual, conservar los tres LD CASABLANCA ya tratados. No inventar comuna física. |
| CO-282 VILLA DULCE | Preservar propuesta QUILPUE: 4.835 clientes, 3,38 MW, CPPH 1,35 MW; paños 4602/23757 y posible duplicidad con C25-4694. |
| CO-285 MAITENES | Preservar propuesta PUCHUNCAVI: tres clientes, 2,87 MW, CPPH 0 válido; conciliar C25-4806 y posible apertura/rectificación/duplicidad. |
| SAN JAVIER NIRIVILO y nuevos Manual reales | Ficha pertinente al final cuando corresponda, pregunta y antecedentes según §3 y §4. |

No efectuar altas ni rectificaciones de potencia. No reemplazar todavía los comentarios de VILLA DULCE y MAITENES por una conclusión de afectación: su comentario definitivo depende de la decisión manual sobre incorporación/apertura/rectificación y de la auditoría posterior. No generar otros productos operativos para la gestión Manual.

## 6. Planilla ligera: aceptación funcional, no sólo conservación estructural

El usuario observó #REF! en AQ (IDENTIFICADOR SUMINISTRADOR), AT y AU, y un encabezado BA incorrecto al abrir versiones anteriores. V6 reconstruyó 02A a partir de H1 y verificó integridad OOXML; no pudo demostrar funcionamiento en Excel nativo. Mantener esta distinción. No asumir que V7 resuelve por sí sola el problema.

- Partir de la 02A V6 verificada y de la referencia estructural exacta H1. Preservar nueve hojas, seis ocultas, tablas, nombres definidos, relaciones, hojas soporte, fórmulas y valores originales protegidos, estilos, validaciones y lógica. Sólo celdas de datos AO, AV y BB:BE pueden cambiar por el plan CO. Reparaciones estructurales estrictamente necesarias, documentadas y sin cambio de lógica.
- Cotejar por C25 el universo de 7.656 registros y las 122.496 fórmulas en sus filas, y las partes protegidas de H1. Inspeccionar tablas, autofiltro (A4:BE7660 en V6), nombres e IDs de columnas, BA4 = ID registro, referencias estructuradas y matriciales, cadenas, cachés, nombres definidos, vínculos internos y relaciones. No materializar fórmulas como valores para ocultar errores.
- Prueba de aceptación real: abrir copias de los XLSX originales H1 y V7 en Excel de escritorio autorizado, sin aviso de reparación; comparar AQ/AT/AU, BA, filtros, hojas soporte y resultados antes/después de recálculo completo (en Windows Ctrl+Alt+F9), guardar/reabrir copias y verificar nuevamente. Abrir el maestro junto con sus libros compañeros, comprobar G y navegar enlaces antiguos y nuevos. Cero errores de referencia nuevos respecto de H1 y lógica intacta. Si H1 también falla, aislar y documentar la causa sin atribuir unilateralmente la regresión. No convertir previamente a Google Sheets ni confundir recálculo de fórmulas en una copia con el recálculo oficial de EnS.
- Si el entorno cloud no dispone de Excel nativo, **no fingir la prueba ni gastar créditos intentando acceder a software inexistente**. Completar las verificaciones estructurales, dejar una instrucción breve para que el usuario realice la comprobación H1/V7, registrar «Validación funcional en Excel pendiente de aceptación del usuario» y no declarar aptitud para merge. Los valores cacheados, openpyxl o un motor alternativo no prueban equivalencia con Excel nativo.

## 7. Pruebas focalizadas y autoauditoría adversarial

Implementar el plan y auditar el resultado realmente escrito en las copias finales. Reconstruir de fuentes originales las claves, comunas, respuestas y cláusulas afectadas; no limitarse a comparar el plan consigo mismo. Usar los anexos como universos mínimos a cotejar. Ejecutar regresiones pertinentes de las versiones anteriores y pruebas de V7 sobre productos reales, con variantes negativas. Actualizar únicamente pruebas cuyo criterio fue sustituido expresamente por esta decisión. No ocultar tests omitidos, fallidos o no ejecutados. No imponer un número arbitrario de pruebas; el criterio es la cobertura de los riesgos siguientes.

| Control | Criterio de aceptación |
|---|---|
| CO-01 LuzParral | 12 destinos concordantes H=C con NO APLICA; fuente y explicación preservadas en gestión interna. |
| CO-02 | 15 fichas verificadas, 47 AO preservados semánticamente; retiro de 14 gestiones equivalentes sin pérdida de otras consultas/ediciones humanas; CAMILA sin nueva consulta. |
| CO-07 | Los 280 destinos V6 revisados; redacción homologada por cláusula, conjuntos de comunas y causal previa intactos. |
| CO-08 | Censo de H rectificada, con lista agotada/no agotada y justificación; nuevas consultas únicas para H realmente inválida, sin sustituir H por C. |
| Equivalencias | Conteos de grafías desde Z; elección LLAY LLAY y TREHUACO si se confirman predominantes; CALDERA ≠ LA CALERA, FLORIDA ≠ LA FLORIDA sin evidencia; Z intacta. |
| Falsas ausencias | COELEMU y LO CAMPO cotejados por ámbito y episodio; retirar sólo la cláusula contradictoria, preservar respaldos válidos; aplicar transversalmente. |
| Históricos | Conciliación de los 68 C25, 23 claves y variantes adicionales. Toda cláusula tiene decisión y respaldo. Los nueve sin CO se resuelven o registran conforme a su naturaleza real, sin fabricar casos. |
| Manual | SAN JAVIER NIRIVILO representado en maestro; HELSBY/LOS MOLLES acreditados o Manual con observación veraz; los demás Manual legítimos conservados y explicados. |
| Trazabilidad | Cero actuaciones sin ID CO real y pertinente; 857 históricos y 127 G2 internos de V6 preservados; altas internas correlativas y persistentes; cero DXQ nuevas ficticias, 1.057 históricas intactas. |
| Estados | Cero `Pendiente` como tratamiento; F y E/G coherentes con BB:BE/AV; Manual abierto visible; BD coherente con escritura válida frente a H1; BE original. |
| AO | Censo de 7.656 comentarios, cero CEN por sobrantes, 187 respaldos CO-03 y demás casuísticas protegidas preservados; ningún cambio fuera del plan autorizado; CEN restantes veraces y explicados. |
| Consultas | Dos hojas; delta 158 → total real conciliado, distinguir bajas CO-02, altas por listado inválido, otras gestiones legítimas y 127 internos G2; sin duplicados ni vínculos rotos. |
| Maestro | Resumen coincide con fichas reales, prosa G visible, enlaces a destinos reales, aportes humanos conservados, denominadores históricos y vigentes separados. |
| Integridad | 7.656 C25, 122.496 fórmulas, hojas soporte, identidad y otros ejes intactos. Rechazar alteración provocada de campo protegido. |
| Funcionalidad | Prueba Excel nativa o bloqueo explícito conforme a §6. |
| Idempotencia | Segunda ejecución desde V7 conserva IDs, decisiones, textos, G, BE y aportes humanos; no duplica consultas ni casos, cero cambios nuevos injustificados. |
| Publicación | V7 independiente, V6/históricos intactos, hashes Git/Drive, continuidad y manifiesto actualizados; main no modificado. |

Variantes negativas mínimas: una comuna presente sólo en otro episodio o paño no habilita el retiro; una cláusula multicommuna pierde únicamente la comuna acreditada presente; una causal válida coexistente permanece; equivalencia tipográfica no fusiona comunas distintas; H vacío aparente se concilia con otra respuesta válida antes de reconsultar; una consulta CO-02 con otra diferencia independiente o aporte humano no se pierde; un respaldo explícito y contradictorio queda Manual en vez de inventar una causal; una ficha G2 no se utiliza como única evidencia de la ausencia G3; una respuesta recibida sin identidad acreditada no se clasifica como no respondida; una ficha interna sin consulta no aumenta DXQ emitidas; un cambio de Z/paño, hora o fórmula se rechaza; una repetición de la ejecución no renumera IDs ni borra aportes humanos.

Antes de publicar, hacer una revisión adversarial específica: buscar cambios AO sin fuente, comentarios que contradigan C, pérdida de causales coexistentes, reconsultas indebidas, sobreextensión temporal, casos Manual ocultos, IDs perdidos, enlaces rotos, resúmenes obsoletos y regresiones de formato. Corregir lo comprobado dentro del alcance aprobado, volver a ejecutar y dejar evidencia de las comprobaciones. Toda brecha de negocio no decidida va a conversación con el usuario, no a una regla unilateral.

## 8. Entregables, publicación y continuidad

Mantener los cuatro libros operativos, sin añadir otros:

1. `02A BD Consolidado de trabajo.xlsx`.
2. `03 Libro maestro de gestión.xlsx`.
3. `Libro de nuevas consultas de Comunas.xlsx`, dos hojas.
4. `Planilla de registros propuestos para incorporación.xlsx`, dos propuestas preservadas, cero altas.

Mantener `01 Consolidado de respuestas.xlsx` como compañero de navegación y referencia inmutable (reutilizar la versión Git exacta de H1). Entregar informe V7 y paquete técnico con plan/censo por C25, mapeo CO/GC, fuentes, homologaciones, casos revisados, preguntas Manual, pruebas y evidencia de integridad. Los inventarios técnicos no son nuevos libros operativos. No crear artefactos innecesarios.

Publicar en nueva carpeta **V7** de Google Drive bajo el espacio de resultados de desarrollo del Hito 2.1, y ruta `resultados/hito2-1-comunas-v7/` de GitHub en `desarrollo`. No sobrescribir V3/V4/V5/V6 ni sus IDs Drive. Verificar por descarga y huellas SHA-256 la equivalencia con Git, registrar IDs, tamaños, rutas y hashes en `manifiestos/hito2-1-comunas-v7.json`, así como el registro persistente de IDs nuevos. Conservar los antecedentes y aportes humanos legítimos.

Actualizar `AGENTS.md`, `REGLAS.md`, `DECISIONES.md`, `ESTADO.md`, `DATOS.md`, `docs/CONTINUIDAD_NEGOCIO_25F.md` y `docs/reglas_negocio/comunas_post_auditoria_v7.md` (o nombre equivalente coherente), incluyendo los diez acuerdos y las reglas sustituidas. No sobreescribir memoria histórica; añadir la nueva decisión y su vigencia. Publicar checkpoints de trabajo coherentes si la tarea es extensa. Dejar un punto de reanudación verificable con commit, artefactos, pruebas, bloqueos y siguiente acción autorizada.

## 9. Informe de entrega para la última auditoría independiente

Entregar un informe **legible y verificable**, no una simple lista de tests aprobados:

- Resumen del delta V6→V7 y H1→V7, con denominadores separados (fichas, DXQ históricas, C25, cláusulas y consultas complementarias), cambios AO/AV/BB:BE, número de altas internas y estados del maestro.
- Tabla de los diez acuerdos con resultado, evidencia, excepciones y enlaces. Balance de las 14 consultas CO-02 por ID GC, de los 12 registros LuzParral, de los 280 CO-07 y de las H inválidas CO-08 con preguntas nuevas y su alcance.
- Censo de los 68 históricos y cualquier variante adicional: C25, ID CO, clave y episodio, H, C, pregunta/respuesta si existe, fuente, AO original H1/V6/final V7 y motivo concreto por cláusula. Resumen por tipo de acción. Informar cuántos quedaron Manual y cuáles se conservaron como respaldo sin nueva gestión.
- Para homologaciones, tabla de grafías originales, frecuencia Z, equivalencia acreditada, forma elegida, casos intervenidos y diferencias no homologadas. Para HELSBY y LOS MOLLES, resultado de la comprobación eléctrica y fuente exacta, sin suplir evidencia faltante.
- **Revisión de comentarios por casuística:** para las casuísticas modificadas, mostrar hasta tres casos reales representativos (priorizar distintas Dx si existen) con CO, ID consulta cuando exista, C25, instalación, barra, paño, cobertura antes de consultar, respuesta literal, H resultante, C del alcance, datos cuantitativos nuevos sí/no, AO V6 y AO V7. Incluir COELEMU, LO CAMPO, LuzParral, CAMILA, SAN ANTONIO y los otros ejemplos aprobados. Para las no modificadas, basta el control de preservación integral y un ejemplo representativo. No inventar ejemplos ni afirmar que se recibieron nuevos consumos cuando sólo se recibió listado/justificación.
- Sección de **decisiones Manual que debemos conversar**, con ID, C25, antecedentes, respuesta recibida o ausencia acreditada, problema, acción ya ejecutada, lo que falta y pregunta concreta de ingeniería. Mantener separadas las dos propuestas cuantitativas y las nuevas consultas sin enviar. No confundir cierre del automatismo con cierre de las gestiones manuales.
- Matriz de aceptación, pruebas ejecutadas realmente y resultado, límites de Excel nativo y procedimiento de verificación. Enlaces a carpeta V7, manifiesto y commit final. Cero altas efectivas, cero exportaciones al motor, cero cierres operativos oficiales; EnS corregida = NO CALCULADO.

La candidata queda disponible para auditoría independiente y validación de Excel por el usuario. **No hagas merge a main, no inicies H2.2/H2.3 ni ejecutes las correcciones manuales.** La autorización de consolidación se otorgará después de revisar esta entrega.

---

## Anexo A — Inventario reproducido de 68 C25 con topología genérica en V6

Extraído directamente de `02A BD Consolidado de trabajo.xlsx` V6, SHA-256 `17d0ab5e369ae2c0cdebee07f051f3599b8d3fbca3c234a60aa443c1589a0bfb`, buscando el literal «dependiente de la topología en la red» en AO. Agrupación por Dx/S/E/barra/paño/alimentador, **no implica equivalencia de episodios**: deben analizarse por separado. El CO listado es el existente en AV V6, no una atribución automática de la cláusula histórica a esa ficha. En filas con múltiples IDs conservar todos los legítimos.

| Dx | Alimentador | Barra / paño | CO V6 | C25 a revisar (sufijo del ID C25-) |
|---|---|---|---|---|
| Chilquinta | LA PALMILLA | 1004 / 4554 | CO-964 | 4615, 4616, 4635, 4636 |
| Chilquinta | ARTIFICIO | 1004 / 6022 | CO-965 | 4605, 4606 |
| Chilquinta | VILLA DULCE | 1018 / 4602 | CO-282 | 4694, 4695, 4696 |
| Chilquinta | LO CAMPO | 3241 / 28464 | CO-963 | 7177, 7178, 7179, 7180, 7181, 7182 |
| Chilquinta | MAITENES | 1030 / 4658 | CO-285 | 4806, 4808, 4809 |
| LuzOsorno | SAN PABLO | 1491 / 15622 | CO-967 | 5674, 5675 |
| CGE | SAN JOSE DE MAIPO | 8 / 17588 | CO-954 | 0019 |
| CGE | VOLCAN | 8 / 17588 | CO-955 | 0017 |
| CGE | EMOS MALLOCO | 848 / 3910 | Sin CO | 3672 |
| CGE | CANADA | 963 / 4365 | CO-255 + CO-959 | 4358, 4359, 4360 |
| CGE | COELEMU | 4551 / 15866 | CO-271 + CO-957 | 7614, 7615, 7616, 7617, 7618, 7619, 7620, 7621, 7625, 7626, 7627 |
| Saesa | CON CON | 1413 / 15333 | Sin CO | 5493, 5496, 5497, 5498 |
| Saesa | CUQUIMO | 3244 / 28294 | CO-847 + CO-945 | 7192 |
| Saesa | MAICOLPUE | 3244 / 28294 | CO-946 | 7193, 7198 |
| Saesa | TROSCO | 3244 / 28294 | CO-871 | 7195, 7196, 7197 |
| Saesa | SECTOR MARIANO-LA UNION | 420 / 14024 | Sin CO | 1611 |
| Saesa | LOS NEGROS-SAESA | 427 / 14073 | CO-947 | 1642, 1643 |
| Saesa | RIO BUENO | 1491 / 15622 | CO-942 | 5681, 5682, 5683, 5685 |
| Saesa | CHUYACA | 434 / 14123 | Sin CO | 1702, 1714, 1715 |
| Saesa | PICHIL-CANCURA | 1556 / 16423 | CO-943 | 5785, 5787, 5788, 5789 |
| Saesa | PUERTO OCTAY | 1556 / 16424 | CO-944 | 5786, 5790, 5791 |
| Saesa | CRUCERO | 1177 / 14247 | CO-875 | 5157 |
| Saesa | PURRANQUE CENTRO | 1177 / 14247 | CO-951 | 5156, 5158, 5159 |

Total: 68 C25 únicos, 23 claves, 50 Automático, nueve Manual, nueve sin CO. Reproducir mediante lectura de los binarios y revisar también variantes del literal fuera de este inventario.

## Anexo B — 15 fichas CO-02 y 14 gestiones complementarias por conciliar

Verificado directamente en `Libro de nuevas consultas de Comunas.xlsx` V6 (hoja `Consultas de comunas`). Las filas son referencias del corte V6; usar el ID GC estable como clave, no el número de fila después de las modificaciones. Todas las gestiones listadas tienen tipo Faltante en V6. Confirmar la fuente y equivalencia semántica antes de retirar el alcance.

| CO | Alimentador | Comuna habitual adicional | ID GC V6 | Fila V6 |
|---|---|---|---|---:|
| CO-338 | CAMILA | LO BARNECHEA | No existe; no crear | — |
| CO-370 | YUNGAY | INDEPENDENCIA | GC-683B215B48 | 21 |
| CO-490 | CORPORACION | PUENTE ALTO | GC-9076238A8D | 22 |
| CO-493 | GOYCOLEA | EL BOSQUE | GC-62A7B63DB7 | 23 |
| CO-506 | MONASTERIO | VITACURA | GC-56410AE579 | 24 |
| CO-514 | GRECIA | NUNOA | GC-67BE900B21 | 25 |
| CO-555 | QUILI_BUS1 | PUDAHUEL | GC-BF1BCD5314 | 26 |
| CO-562 | COYHAIQUE | MAIPU | GC-245757E3E0 | 27 |
| CO-625 | C_CARO | LO ESPEJO | GC-3416A137D0 | 28 |
| CO-639 | CASAVIEJA | QUILICURA | GC-80339CB34F | 29 |
| CO-657 | QUILICURA | CONCHALI | GC-62DE376B05 | 30 |
| CO-674 | J_CRISTOBAL | INDEPENDENCIA | GC-F80A47D7D2 | 31 |
| CO-711 | JUAN_S_BACH | NUNOA | GC-B372018B54 | 33 |
| CO-734 | PAJARITOS | MAIPU | GC-2A1EE05879 | 34 |
| CO-803 | HELVECIA | PROVIDENCIA | GC-E524596F8C | 36 |

**Fin del encargo V7.**
