# Encargo V7.1 — Regularización final del tratamiento automático de Comunas

**Proyecto:** Recálculo 25-F, EAF 089-2025, interrupción 2451.
**Repositorio oficial:** `https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias`
**Rama:** `desarrollo`. **No fusionar a main.**
**Fecha de decisiones:** 2 de diciembre de 2026.

## 1. Mandato y punto de partida

Ejecutar los acuerdos de ingeniería adoptados después de la auditoría independiente de V7. Se trata de una regularización acotada de cierre, no de una nueva revisión general ni de un rediseño del automatismo. No reabrir casuísticas ya aprobadas; no intentar maximizar el número de automáticos ni eliminar indiscriminadamente comentarios antiguos. Los casos de intervención humana legítima permanecen para la etapa Manual.

- `desarrollo` oficial verificado: `850997ee293ac6b979c9ba793d2c039605ee4dd0` (regularización documental de la migración).
- Corte de productos V7: `61ace74a30047b3c0d6b2143cac28d336cb35bdb`.
- Implementación V7: `a6b04bc6b4d0b1f12e7203ef2403b60b6718aaf6`.
- `main` aprobado H1: `84c106d7eb311364ddf44ef4464e80efbfb737eb`.
- [Carpeta V7 Drive](https://drive.google.com/drive/folders/1t-k-txKPfDgJXg7552p99zUy_FMgYbtZ).
- `manifiestos/hito2-1-comunas-v7.json`, `manifiestos/catalogo-comunas-v7.json`, `docs/reglas_negocio/comunas_post_auditoria_v7.md`, `resultados/hito2-1-comunas-v7/`, paquete técnico V7, H1 y V6 como referencias.
- SHA-256 02A V7: `6680fe9239e83af3b8d8e975bb33db40529376e43096ba7598eeb5096951372d`; 03 V7: `8bde298c8df26167b75461aecf06cf880589871f78d3e3965fc1478d02f06817`; consultas V7: `35f48b8ed5f1e378639f38ec745560496d278b758153ca3c7f07ad0dee4e5df2`.

Lee AGENTS.md, continuidad, protocolo, estado, decisiones, reglas, datos y manifiestos pertinentes. Verifica origin de lectura/escritura, HEAD y aportes concurrentes. El repositorio personal anterior es respaldo histórico: no escribir en él. Preservar referencias históricas, usar la organización para enlaces operativos nuevos. Usa el checkout existente y copias separadas de los originales. No crear worktree. Verifica hashes antes de aplicar. Si el corte cambió, concilia y explica el delta; no descartar aportes humanos.

Universo inicial: 7.656 C25; 122.496 fórmulas en sus filas; 987 fichas CO (857 históricas, 127 G2 internos y 3 nuevos internos V7); 2.275 fichas totales; 1.057 DXQ CO emitidas; 183 gestiones en el libro complementario (133 sobrantes, 9 faltantes, 2 seguimientos, 39 solicitudes de listado habitual). En V7 existen 973 fichas Automático/Trabajado, 12 Manual/Pendiente y 2 Insuficiente/Pendiente. Estas cifras son controles de partida, no metas que deban imponerse al corte final.

## 2. Principios aprobados para históricos y homologaciones

1. El comentario histórico atribuido a una distribuidora en BO/AO H1 se admite como antecedente de partida si no hay evidencia concreta en contra. No generar una ficha, consulta, ni un Manual sólo por no contar con una ratificación reciente o por no disponer del listado habitual original. No inventar una respuesta nueva. Los 22 C25 conservados de los nueve grupos restantes del inventario V7 no deben intervenirse por esta sola razón.
2. Retirar únicamente la cláusula de ausencia o diferencia que pierda su fundamento por una corrección de ingeniería expresamente aprobada, una contradicción acreditada con C del mismo alcance, una homologación válida o una respuesta aplicable. Mantener toda otra cláusula técnica independiente. Si no queda ninguna, AO = `NO APLICA`.
3. La consulta y el listado habitual corresponden al **alimentador o subalimentador** de la empresa consultada. Compartir S/E, barra o paño no autoriza extender respuestas, coberturas, rectificaciones ni causales entre alimentadores/subalimentadores diferentes. Menos aún entre Dx distintas. Preservar las correspondencias específicas G3 de V6 expresamente aprobadas: identifican el destino del mismo antecedente por evidencia de identidad, comentario y episodio, no autorizan extrapolaciones por paño.
4. Separar equivalencia de grafía de corrección de atribución territorial. CALDERA y LA CALERA son comunas distintas; FLORIDA y LA FLORIDA también se mantienen distintas en general. Sólo el caso CANADA recibe la equivalencia contextual del artículo confirmada por ingeniería en §3.4. No cambiar Z ni identidad física de ningún consumo. Adoptar LLAY LLAY y TREHUACO en campos derivados, preservando los literales originales de fuentes y BE.
5. Toda actuación real necesita ID CO auténtico y pertinente en AV y maestro; una conservación sin nueva actuación no obliga a crear un ID. No renumerar ni borrar IDs históricos por cerrar o invalidar una diferencia. No crear DXQ ficticias.
6. Toda corrección tiene que propagarse coherentemente al 02A, 03, hoja Comunas habituales, hoja Consultas de comunas, registro persistente, evidencia y resumen, según afecte a cada producto. Retirar sólo el alcance de consultas activas que haya perdido su fundamento; mantener el antecedente, ID GC y motivo de retiro en evidencia. No borrar respuestas humanas ni duplicar consultas.

## 3. Decisiones específicas de ingeniería

### 3.1. ARTIFICIO y LA PALMILLA — error territorial CALDERA / LA CALERA

**ARTIFICIO, Chilquinta, CO-965, C25-4605 y C25-4606:** S/E 784, barra 1004, paño 6022; C = LA CALERA, NOGALES. En origen coexistían una supuesta ausencia de CALDERA y una observación G2 por LA CALERA sobrante. Ingeniería confirmó que hubo una confusión territorial y que la inconsistencia no aplica. No es una equivalencia global de comunas. Retirar la cláusula histórica de CALDERA, dejar `NO APLICA` si no queda otro respaldo, curso Automático y conservar CO-965. Actualizar G y retirar LA CALERA de la gestión activa G2 correspondiente; conservar registro histórico. Actualizar H sólo en el alcance de la rectificación acreditada: corregir la referencia errónea de CALDERA por LA CALERA si consta en la base habitual; no inventar un listado completo ni incorporar todas las comunas C como H. Si no se conoce el resto de H, indicar su alcance y fuente.

**LA PALMILLA, Chilquinta, CO-964, C25-4615, 4616, 4635, 4636:** S/E 784, barra 1004, paño 4554; C = LA CALERA, LA CRUZ. Se detectó independientemente el mismo par de cláusulas histórico (CALDERA faltante y LA CALERA sobrante). Aplicar el criterio aprobado de ARTIFICIO si el cotejo de estos literales y su ámbito confirma el patrón equivalente; no por compartir barra ni por extender una respuesta. Es la extensión transversal propuesta, no una confirmación independiente de una declaración nueva de Chilquinta. Si el original o el alcance difieren materialmente, informar y dejar Manual la duda concreta. Si se acredita, resultado `NO APLICA`, actualizar el listado habitual en lo pertinente, conservar CO-964 y retirar el alcance activo LA CALERA de su G2.

Buscar otros casos inequívocamente equivalentes en todo el universo (pares de ausencia y sobrante, misma identidad, fuentes, normalización contextual). No extender automáticamente una confusión territorial a otras parejas de comunas sólo por similitud de nombres o cercanía. Documentar los candidatos que no cumplan el criterio y sólo dejar Manual cuando haya duda material. **HIJUELAS CO-934, C25-4631:** la comuna física CALDERA existe en el cálculo. Preservar Z y la gestión específica, no equiparar ni retirar indiscriminadamente CALDERA y LA CALERA; no resolver esta posible rectificación de consumo en este encargo.

### 3.2. VOLCAN y SAN JOSE DE MAIPO — atribución territorial inválida confirmada

Ingeniería confirmó explícitamente que PUCÓN y VILLARRICA no tienen relación con estos alimentadores del Maipo. Es una corrección automática, no un asunto Manual pendiente.

| Alimentador | C25 | ID G2 existente | ID interno V7 |
|---|---|---|---|
| VOLCAN | C25-0017 | CO-955 | CO-986 |
| SAN JOSE DE MAIPO | C25-0019 | CO-954 | CO-987 |

CGE, S/E 203 CENTRAL QUELTEHUES, barra 8, paño 17588. C = SAN JOSE DE MAIPO. Retirar en ambos casos la cláusula histórica «Respecto a la falta de las comunas PUCON, VILLARRICA ... dependiente de la topología en la red». Resultado esperado AO `NO APLICA` en ambos si no quedan otros respaldos. Conservar ambos IDs por fila y todas las fichas; CO-986/987 pasan a Automático/Trabajado por esta actuación. CO-954/955 conservan trazabilidad de G2, pero la observación activa de SAN JOSE DE MAIPO como sobrante pierde su fundamento. Retirar sólo ese alcance de las consultas complementarias y registrar el motivo. Invalidar las referencias H incorrectas donde consten, sin presentar C como listado completo recibido. Aplicar la regla vigente de solicitar listado habitual si se acredita que toda H conocida quedó invalidada y no existe otra cobertura válida para esa identidad; no crear consultas nuevas por PUCÓN/VILLARRICA ni por el falso sobrante. Si no existe H documentada, no inventar que se recibió o se agotó una lista: declarar qué se conoce y evaluar el criterio de solicitud por identidad, sin fabricar datos. Registrar la confirmación de ingeniería como fuente, no una respuesta de CGE.

### 3.3. SAN PABLO y RIO BUENO — mantener históricos sin extrapolar

- SAN PABLO, LuzOsorno, CO-967, C25-5674/5675.
- RIO BUENO, Saesa, CO-942, C25-5681/5682/5683/5685.
- SAN ANTONIO CO-836 tiene su propia respuesta CO-08 sobre QUELLON y su solicitud de nuevo listado.

**Conservar los seis comentarios históricos sobre QUELLON y sus gestiones independientes sin modificación nueva ni Manual artificial.** La respuesta de SAN ANTONIO no se extiende a los otros alimentadores o subalimentadores, aunque tengan la misma barra/paño. Mantener H, AO y gestiones del caso SAN ANTONIO y su solicitud de listado. No usar la coincidencia de paño como regla de correspondencia.

### 3.4. CANADA — FLORIDA / LA FLORIDA: diferencia contextual de artículo

CGE, CO-255 + CO-959, C25-4358, 4359, 4360, S/E SANTA RAQUEL, barra 963, paño 4365. C = LA FLORIDA. El comentario histórico justifica ausencia de FLORIDA. Ingeniería confirma que **en este caso concreto** era sólo una diferencia del artículo, no una diferencia territorial real. Usar LA FLORIDA como denominación contextual para esta identidad. Retirar la falsa ausencia histórica al acreditar presencia de LA FLORIDA en C del mismo episodio; retirar el alcance correspondiente de sobrante G2 si era la misma falsa diferencia. AO `NO APLICA` si no queda otra cláusula válida. Conservar los IDs, registrar la corrección automática por cláusula, actualizar H y consultas derivadas coherentemente cuando exista antecedente aplicable. No declarar una respuesta nueva ni sustituir Z. No homologar globalmente FLORIDA y LA FLORIDA: son comunas distintas fuera de esta equivalencia contextual.

**Separar el problema de titularidad:** CGE respondió que CANADA no corresponde a un alimentador suyo. Esa gestión G1-A de CO-255 permanece Manual, con su pregunta y antecedentes; no reasignar a Enel, no aplicar su respuesta CO-788 a CGE y no cerrar la titularidad por corregir el artículo. En BC de una fila con actuación automática y decisión humana restante prevalece Manual; BD refleja corrección AO acumulada frente a H1. G debe explicar ambos hechos por separado. La equivalencia contextual no permite cerrar todas las gestiones de CANADA.

### 3.5. CUQUIMO — retirar RIO NEGRO y actualizar H

Saesa, CO-847 + CO-945, C25-7192; S/E 2208, barra 3244, paño 28294. H aceptada por ingeniería para este alcance: OSORNO, SAN JUAN DE LA COSTA y SAN PABLO. C del episodio: OSORNO. La respuesta G3 respalda transferencias previas para SAN JUAN DE LA COSTA y SAN PABLO. RIO NEGRO no integra el listado habitual aceptado y la observación histórica pierde su fundamento. Ingeniería autorizó la corrección del comentario y de la base habitual.

Retirar exclusivamente la cláusula histórica de RIO NEGRO. AO esperado:

> Respecto de la ausencia de registros de las comunas de SAN JUAN DE LA COSTA y SAN PABLO, la Empresa Distribuidora informa que estas comunas no resultaron afectadas debido a transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento.

Actualizar `Comunas habituales` para CUQUIMO con las tres comunas acreditadas y su fuente, vigencia/alcance y decisión de ingeniería; conservar historial de RIO NEGRO, sin afirmar que Saesa lo rectificó en una respuesta nueva. Conciliar G2 CO-945 (SAN PABLO figuraba como sobrante) y retirar sólo la diferencia activa invalidada por H aceptada. Si existe una diferencia independiente, conservarla. Conservar CO-847/945 y respaldo de transferencias.

**MAICOLPUE CO-946, C25-7193/7198 y TROSCO CO-871, C25-7195/7196/7197:** conservar las cinco cláusulas históricas de RIO NEGRO y sus gestiones propias. No extender el listado ni la causal de CUQUIMO a estos alimentadores/subalimentadores. No crear un Manual artificial.

### 3.6. Coherencia transversal de los 17 retiros previos CO-10

Preservar el retiro ya aplicado en V7 a COELEMU (11 C25) y LO CAMPO (6 C25). El comentario final de COELEMU conserva exclusivamente el respaldo acreditado NINHUE/QUIRIHUE; LO CAMPO permanece NO APLICA. Conciliar cada diferencia complementaria de G2:

- LO CAMPO CO-963: LLAY LLAY no es sobrante por la grafía LLAI LLAY. Retirar esa diferencia activa en Consultas de comunas y registrar la equivalencia.
- COELEMU CO-957: homologar TREGUACO a TREHUACO en campos derivados de H, maestro, catálogo, consultas y evidencia derivada. Conservar literal original de origen. Como TREHUACO está en H aceptada y C del mismo alcance, retirar la diferencia activa de sobrante que sólo deriva de esa grafía. Preservar otros sobrantes genuinos si existen en la ficha.

Revisar todos los G2 internos y otras gestiones afectadas por las homologaciones/rectificaciones aprobadas; no retirar los 127 G2 globalmente. No borrar el ID, la evidencia o una diferencia independiente. Explicar cada retiro por ID CO, GC, comuna, causa y fuente. No generar nueva consulta por una diferencia resuelta.

## 4. Regularizaciones pendientes de auditoría V7

### 4.1. EMELCA CO-337, C25-6828 (verificar identidad del RE)

La Dx sí remitió CASABLANCA, y tres LD de CASABLANCA se trataron correctamente. El problema real del RE es la comuna física SIN INFORMACION. Sustituir la frase inexacta de falta de pronunciamiento por:

> Comentario CEN: La Empresa Distribuidora informa que el alimentador abastece habitualmente la comuna de CASABLANCA. Sin embargo, no se encuentra identificada la comuna asociada al registro de consumo regulado, por lo que se requiere validar dicha información.

Conservar Manual, su ID y pregunta de ingeniería; no rellenar Z ni atribuir automáticamente CASABLANCA al RE. Si el C25 citado no corresponde al RE al verificar el binario, usar el C25 real y explicar la discrepancia. Mantener los tres LD intactos. No confundir precisión editorial con cierre de la inconsistencia.

### 4.2. Referencias del maestro

Las 127 fichas G2 contienen referencias textuales a filas antiguas del libro de consultas (desplazadas por las 14 bajas CO-02): HIJUELAS CO-934 decía fila 113 y V7 tiene fila 99, por ejemplo. Sustituir números fijos en G por referencias estables ID CO/GC y nombre del libro/hoja; mantener prosa explicativa y vínculos reales en el maestro. Actualizar enlaces según la nueva posición cuando se retiren filas. Para gestiones archivadas/retiradas, enlazar a antecedente persistente real o explicar su identificación, nunca apuntar a una consulta inexistente. Revisar todos los enlaces y referencias, no sólo los 127 afectados. Mantener H:K y aportes humanos.

### 4.3. AV exclusivamente ID Comunas en texto plano

En una captura del usuario se observó una copia antigua con `Gestión CO: C25-7177` y enlaces azules. V7 ya corregía ese problema: C25-7177 a 7182 tienen CO-963 y AO NO APLICA. No usar copias antiguas ni la captura como entrada. Garantizar en toda 02A V7.1: AV con sólo IDs CO auténticos existentes y pertinentes en maestro, o vacío cuando no hay actuación; múltiples IDs según convención vigente (` | `), ordenados y sin duplicación. **Cero hipervínculos AV, cero fórmulas HYPERLINK, cero etiquetas Gestión CO, GC, DXQ o C25 como sustitutos.** Texto plano normal, no formato de hipervínculo residual. No eliminar vínculos útiles de navegación del maestro. Cero gestiones con metadatos BB:BE sin AV legítimo.

## 5. Contrato de gestión, conservación y pruebas

- Mantener AO/AV y BB:BE como únicas celdas de datos intervenibles de 02A. BA = ID registro. Preservar campos eléctricos, Z, horas, potencias, suministradores y otros ejes; 7.656 C25, 122.496 fórmulas originales, nueve hojas (seis ocultas), tablas, relaciones, valores protegidos y soporte de H1. Mantener BB/BC/BD/BE con contrato V7. BE = AO H1 literal inmutable; BD APLICADO/NO APLICADO según modificación válida acumulada frente a H1, no por metadatos o una ratificación. Conservar la trazabilidad de actuaciones coexistentes (automáticas y Manual). No crear columnas ni libros operativos extra.
- Mantener IDs históricos (incluidos CO-985/986/987) y registro persistente, 1.057 DXQ emitidas intactas. Usar casuística estable de corrección histórica territorial/identidad si no encaja en catálogo existente; no confundir con CO-08 por respuesta ni CO-09 por G2. Describir naturaleza y decisión sin introducir reglas de negocio no autorizadas. Fichas nuevas sólo cuando exista gestión real sin ID pertinente, correlativas al final. BC/E nunca `Pendiente` como tratamiento; F sí puede estar Pendiente en Manual. Preservar insuficiencias de respuesta acordadas y preguntas concretas.
- Actualizar 03 (Comunas y Casuísticas CO y resúmenes existentes), 02A, ambas hojas de libro de nuevas consultas, registro CO/GC y evidencia. G debe explicar qué había, fuente/decisión, C/H, AO, retiros de consultas y Manual restante. Distinguir una consulta interna no enviada, una respuesta histórica y una actuación de ingeniería. Preservar dos propuestas cuantitativas VILLA DULCE/MAITENES y el 01 compañero; no efectuar altas, exportaciones, despacho de consultas, recálculo oficial ni modificar otros ejes. EnS corregida NO CALCULADO.
- Preservar los 47 CO-02, 187 CO-03 y 10 CO-04; 12 LuzParral NO APLICA; 280 homologaciones CO-07 (salvo retiro de cláusula independiente expresamente autorizado, sin pérdida causal); 39 solicitudes CO-08 V7 salvo cambios de alcance comprobados, 14 bajas CO-02, CO-05, correspondencias G3 V6 (11 tratamientos y 3 exclusiones) y 39 destinos G3-A, CO-09 sin CEN sobrante. Mantener los demás Manual legítimos, HELSBY y LOS MOLLES con observación veraz y SAN JAVIER NIRIVILO CO-985.
- Reconciliar por ID y comuna los 183 registros iniciales del libro de consultas: retiros de diferencias invalidadas, conservaciones parciales, nuevas solicitudes legítimas cuando H queda invalidada según regla V7, sin duplicados. No exigir un total final fijo. En las bajas parciales conservar los demás alcances y aportes humanos. Guardar registro de retirada con literal/fuente, identificación, razón y efecto. Mantener dos hojas exactamente.
- Autoauditoría adversarial: comparar directamente H1, V7 y V7.1 por C25 y cláusula, reconstruir identidades y fuentes independientemente del plan, censar todos los cambios y explicar cada excepción. Verificar los 40 históricos conservados de V7 (18 inicialmente seleccionados, 22 restantes no reabiertos), 2 casos QUELTEHUES y 3 CANADA que ya eran Manual, y los 17 retiros CO-10 previos. Comprobar que SAN PABLO/RIO BUENO/MAICOLPUE/TROSCO no se alteraron por extrapolación; ningún respaldo independiente se perdió. Probar variantes negativas: mismo paño distinto alimentador/Dx; FLORIDA vs LA FLORIDA fuera de CANADA; CALDERA realmente física en HIJUELAS; G2 con varias comunas, respuesta humana y retirada parcial; Manual coexistente de titularidad; cambio no autorizado de Z; reejecución sin renumeración/duplicación; error de referencia fija en G; hipervínculo prohibido en AV. Ejecutar pruebas focalizadas y regresiones pertinentes; informar aprobadas, fallidas, omitidas y no ejecutadas. No repetir todos los históricos sin necesidad.
- Excel: cotejar OOXML, fórmulas, cache, encabezados BA/AV y tablas, AQ/AT/AU sin #REF! almacenado. La aceptación real exige abrir copias H1/V7.1 en Excel de escritorio autorizado sin reparación, cotejar AQ/AT/AU/BA, filtros y hojas auxiliares, forzar recálculo completo, guardar/reabrir y comprobar el maestro con sus compañeros. Si no existe Excel nativo, declarar limitación y dejar procedimiento breve; no dar por acreditada funcionalidad ni aptitud para merge por mera inspección estructural.

## 6. Publicación, continuidad y entrega

Publicar en **nueva carpeta V7.1** de Drive y `resultados/hito2-1-comunas-v7-1/` del repositorio oficial en desarrollo. No sobrescribir V7 ni anteriores. Mantener los cuatro libros operativos, 01 inmutable como compañero, informe y paquete de evidencia. Si 01 se reutiliza en Git, registrar su ruta exacta y publicar junto al corte cuando corresponda. Cotejar descarga SHA-256 con binarios Git, tamaños, rutas e IDs. Registrar `manifiestos/hito2-1-comunas-v7-1.json` y catálogo persistente conforme al contrato existente. Actualizar AGENTS.md, REGLAS.md, DECISIONES.md, ESTADO.md, DATOS.md, README si corresponde, reglas de cierre y `docs/CONTINUIDAD_NEGOCIO_25F.md` durante la ejecución. No reescribir la historia. Dejar commit y punto de reanudación real.

Entregar informe breve y verificable, tabla por caso con IDs CO/GC/C25, Dx, alimentador, barra/paño, antecedente y fuente, H y C, AO V7→V7.1, cambio en maestro/consultas/H y qué sigue Manual. Mostrar ARTIFICIO, LA PALMILLA (cotejo explícito), ambos QUELTEHUES, CANADA (titularidad separada), CUQUIMO, los cuatro alimentadores no extrapolados, LO CAMPO, COELEMU y EMELCA. Incluir inventario de otros patrones encontrados y disposición; balance real de fichas, consultas, cambios y pruebas. Indicar qué requiere aprobación humana. No declarar cierre operativo oficial. El cierre del automatismo depende de auditoría independiente y validación funcional; **no hacer merge a main ni iniciar H2.2/H2.3**.
