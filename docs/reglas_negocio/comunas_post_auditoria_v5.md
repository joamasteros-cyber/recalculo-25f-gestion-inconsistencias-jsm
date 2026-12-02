# Encargo definitivo para Codex — H2.1 Comunas, V5

**Proyecto:** recálculo 25-F, EAF 089-2025, interrupción 2451.  
**Repositorio:** https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias  
**Rama de ejecución y publicación:** `desarrollo`.  
**Estado buscado:** candidata V5 corregida, ejecutada, reproducible y publicada para auditoría independiente; no aprobada ni fusionada a `main`.

## 0. Mandato y autoridad del encargo

Implementa y ejecuta las correcciones descritas aquí sobre el Hito 2.1. No entregues únicamente un diagnóstico, una propuesta, un catálogo de reglas o pruebas aisladas. El usuario necesita abrir los libros efectivamente modificados y comprobar que contienen información técnicamente útil, que las referencias corresponden y que la columna G del maestro explica las correcciones realizadas.

**La V4 no es conforme.** Aunque sus comprobaciones estructurales y sus pruebas informadas hayan pasado, perdió respaldos de afectación excepcional acreditados, confundió observaciones históricas con explicaciones técnicas e introdujo referencias genéricas en ID Comuna. No basta hacer desaparecer palabras de AO ni aumentar el número de celdas NO APLICA.

Este encargo V5 recoge las decisiones de negocio validadas por el usuario tras revisar ejemplos reales. **Prevalece sobre cualquier instrucción contradictoria de V3, V4, las pruebas antiguas y la documentación publicada.** Conserva todas las reglas anteriores compatibles: diez casuísticas, correspondencias especiales, restricciones de identidad y vigencia, tratamiento parcial, pendientes manuales, productos, preservación de aportes humanos, trazabilidad y continuidad. En particular, quedan expresamente reemplazadas las instrucciones V4 que ordenaban dejar CO-03 en NO APLICA, reducir CO-04 a la falta o rellenar AV con referencias internas/históricas que no sean un ID Comuna real. No trates los ejemplos antiguos incompatibles como pruebas de aceptación vigentes.

La autorización abarca implementar código, materializar los tratamientos acreditados de Comunas en la copia de desarrollo de 02A, actualizar los productos, ejecutar pruebas, versionar y publicar. **No autoriza** modificar `main`, fusionar PR, publicar como aprobado, sobrescribir históricos, enviar formularios, incorporar altas efectivas de consumo, resolver unilateralmente casos manuales, exportar al motor oficial, recalcular EnS oficial ni desarrollar ME o AL. El paso a `main` requiere una auditoría posterior y autorización expresa.

## 1. Punto de partida verificable

| Corte | Referencia |
|---|---|
| H1 V8.2.1 aprobado en main | `84c106d7eb311364ddf44ef4464e80efbfb737eb` |
| Regularización de los seis archivos de H1 en desarrollo | `12cb9961da652c9b0de28c33acd3180381c4710f` |
| H2.1 anterior a las correcciones V4 (en adelante V3) | `65c38f7127646215e3eae4125ee91592d2913790` |
| Implementación V4 | `b60a70ae250cb4164d3bc3c4df5c7a6410a1e6ad` |
| Entrega V4 auditada | `ce19b175be82f2a52428f223f47fa9e4e58b9838` |
| Manifiesto V3 | `manifiestos/hito2-1-comunas.json` |
| Manifiesto V4 | `manifiestos/hito2-1-comunas-v4.json` |
| 02A V3 SHA-256 | `3ba644da9d963e5fe36aa8e3f572c99447d934d9a286e84b79beb6e3a655710d` |
| 02A V4 SHA-256 | `f51209d589f981689b78bd1aa8585f24fc356d1698a091346295553a26f86f8b` |

Estos cortes son referencias históricas, no una instrucción de reset. Comprueba el HEAD remoto de ambas ramas y los archivos operativos vigentes, preserva cambios concurrentes y utiliza copias aisladas. Si hubo una intervención posterior, concilia por identificador y deja registrado el delta; no sobrescribas el trabajo ajeno. Recupera las versiones anteriores desde sus commits y verifica sus huellas. La regularización H1 no requiere reabrir su diagnóstico ni repetir las seis transferencias ya acreditadas.

### 1.1. Lectura obligatoria antes de implementar

Lee `AGENTS.md`, `docs/PROTOCOLO_CONTINUIDAD_25F.md`, **`docs/CONTINUIDAD_NEGOCIO_25F.md`**, `README.md`, `ESTADO.md`, `DECISIONES.md`, `REGLAS.md`, `DATOS.md`, las reglas de Comunas (`comunas_tratamiento_automatico.md`, `comunas_post_auditoria_v4.md`), los manifiestos y contratos de los cortes de referencia. Revisa la especificación funcional original V3 y el encargo V4 disponibles en el historial/repositorio. Identifica la ruta de ejecución real, no supongas que un script histórico es el vigente.

Revisa especialmente `hito2/comunas.py`, `hito2/comentarios_co.py`, `hito2/revision_co_v4.py`, `hito2/semantica_co_v4.py`, `hito2/base_co_v4.py`, `hito2/maestro_co_v4.py`, `hito2/entregables_co_v4.py`, `hito2/ejecutar_comunas_v4.py`, sus dependencias, pruebas y exportador/validadores de la ligera. Reutiliza el diseño existente; corrige la lógica que produce la regresión, no parches exclusivamente las celdas finales.

Si se adjunta `02_Evidencias_V5.zip`, léelo. Contiene el inventario de 1.038 comentarios sustituidos por NO APLICA y el detalle de 29 fichas Enel (187 C25). Los CSV son evidencia de auditoría, no entradas de producción ni instrucciones para copiar comentarios literalmente. Si no se adjunta, reproduce el cotejo a partir de los binarios/manifiestos fijados. El paquete técnico V4 contiene los planes, censos y datos de ejecución; la auditoría previa permanece en el historial y sus respaldos.

## 2. Hallazgos que motivan la V5

La auditoría del 02A publicado en Drive, cotejado contra su SHA V4 y la evidencia del corte anterior, identificó lo siguiente (cifras del corte auditado; recalcular ante cambios):

| Control | V3 | V4 |
|---|---:|---:|
| C25 totales | 7.656 | 7.656 |
| AO con comentario distinto de NO APLICA | 1.774 | 736 |
| Textos distintos de comentario | 323 | 129 |
| C25 Enel con comentarios | 208 | 14 |
| Textos distintos de Enel | 34 | 4 |

- **1.038 C25** pasaron de comentario a NO APLICA. No todas estas eliminaciones son incorrectas. El censo por casuística V3 es: 503 CO-08; 183 G2/CO-09 coexistente con CO-08; 187 CO-03; 150 sin casuística V3; 10 CO-09; 3 CO-01; 2 G1-C. No utilizar estas agrupaciones como decisión final: cotejar cada cláusula, alcance y fuente. En particular, el grupo de 187 CO-03 de Enel en 29 fichas perdió información de afectación excepcional.
- CO-04 perdió la explicación de las comunas excepcionalmente afectadas cuando se redujo a describir únicamente la falta (COPIHUES y casos equivalentes).
- La lógica V4 trata frases de respaldo de afectación excepcional como sobrantes a retirar (`SOBRANTE`, retiro de apéndices y retiro administrativo en `revision_co_v4.py`); comprueba el flujo exacto. Una prueba que exija cero ocurrencias de una palabra o etiqueta no distingue una observación histórica de una declaración técnica válida.
- Se introdujeron **3.779 referencias tipo Ficha CO, 180 tipo Gestión CO y 37 tipo G2 histórico** en la proyección AV V4. No corresponde usar la columna ID Comuna como contenedor genérico de trazabilidad. Las 180 requieren revisión sustantiva, no sólo cambiarles el formato.
- HELSBY conserva una reserva de identidad y, sin embargo, cinco filas recibieron un retiro administrativo y quedaron con tratamiento automático, APLICADO y NO APLICA. Revisar también todos los casos equivalentes manuales, insuficientes, pendientes, reservados y fuera del plan.
- Drive reutilizó la carpeta `1IuyBDuw3SSX9o-1Q3A-SS09QTldZiHRI` y los mismos IDs de 02A, 03, libro de consultas, paquete técnico e informe. La V3 quedó recuperable en Git, pero fue sobrescrita en su ubicación de Drive. Debe preservarse una carpeta separada por iteración.
- En V4 se informaron 86 pruebas aprobadas, cero fallidas y cero omitidas. Esos resultados no acreditan el cumplimiento del nuevo criterio. La revisión V4 independiente comprobó los 7.656 comentarios del archivo descargado; no repitió las 86 pruebas ni una auditoría integral de los otros libros. No presentar esas pruebas como verificación independiente ni repetir sus cifras sin ejecutarlas.

## 3. Regla transversal de negocio: observación no es respaldo

**Retirar una observación de inconsistencia no equivale a eliminar una explicación técnica acreditada de la distribuidora.** El objetivo no es minimizar la cantidad de comentarios. AO debe contener los respaldos pertinentes que permitan comprender el cálculo: qué comuna resultó o no afectada, qué cobertura fue informada y qué circunstancia explica la diferencia. Los comentarios administrativos, los resultados de gestión, las decisiones internas y los pendientes van en el maestro, la base habitual y la evidencia/consultas, no como nuevas observaciones genéricas en AO.

Aplica esta distinción a **todas las distribuidoras, todas las fichas, todos los C25 y todos los textos coexistentes**, no sólo a Enel o a los casos de ejemplo. Distingue la procedencia y la semántica de cada cláusula, no su mera forma textual:

1. Una observación histórica de CEN porque una comuna aparece fuera de la declaración habitual (G2) no se mantiene como inconsistencia.
2. Un pronunciamiento explícito de la Dx. que explica la afectación excepcional de una comuna durante el evento (G1 CO-03) es respaldo técnico válido. **Debe mantenerse**, incluso si H no incluye dicha comuna y C sí.
3. Si la Dx. distingue expresamente la cobertura habitual de la afectación durante el evento (G1 CO-04), mantener ambos conjuntos cuando resulten pertinentes y estén acreditados. No recortar la explicación al faltante.
4. Un comentario que sólo indica una declaración interna anterior referencial/desactualizada (CO-08) se resuelve en la base habitual interna. Retirar esa cláusula de AO, conservando otras justificaciones válidas.
5. Un listado válido sin diferencias no requiere comentario. Una diferencia no respaldada no permite fabricar una explicación: resolver G1 si procede, conservar los respaldos válidos y generar/continuar su gestión paralela.
6. NO APLICA es el resultado **sólo cuando no queda ningún respaldo técnico pertinente que deba conservarse** y el tratamiento de la observación está acreditado. No lo uses como sustituto de una reserva ni como evidencia de cierre de ingeniería.

No reintroducir la observación «Comentario CEN: Empresa Distribuidora informa comunas adicionales...» bajo otra forma. En cambio, una frase descriptiva y atribuida a la Dx. sobre afectación excepcional debe permanecer. No hay un objetivo de cero menciones a comunas fuera de cobertura habitual. La prueba semántica debe aceptar la explicación técnica correcta, incluso cuando la comuna fue una sobrante respecto de H. Eliminar el prefijo Comentario CEN no es suficiente para tratar una observación; tampoco lo es borrar la celda entera.

### 3.1. Catálogo vigente de diez tratamientos

| Grupo y código | Condición | Acción de negocio | AO cuando corresponda |
|---|---|---|---|
| G1 – CO-01 | Listado habitual válido, sin diferencias materiales pendientes | Incorporar/confirmar H; retirar observación de falta de listado | NO APLICA si no quedan otros respaldos |
| G1 – CO-02 | El comentario añade comunas al listado habitual | Integrar la adición acreditada, conservar explicación de la diferencia respaldada y gestionar el resto | Respaldo claro de H/E acreditado, sin inferir ausencia de una comuna a partir de un E parcial |
| G1 – CO-03 | La Dx. acredita afectación excepcional de comuna fuera de H | Actualizar H conforme a lo declarado; conservar C y su respaldo | Explicar la afectación excepcional, no levantar observación de sobrante |
| G1 – CO-04 | La Dx. distingue habitual y afectación del evento | Registrar H y E por separado; resolver las diferencias respaldadas | Explicar ambos conjuntos de forma clara, sin redundancias |
| G1 – CO-05 | Listado válido con diferencias no respaldadas | Resolver falta de listado; preparar consultas necesarias por diferencia y vigencia | NO APLICA si no queda otro respaldo; preservar los respaldos parciales válidos |
| G3 – CO-06A | Respaldo topológico equivalente ya existente | Ratificar; mejorar la redacción antigua si la fuente acredita más precisión | Conservar causal, no afectación y momento del evento. Si cambia AO, registrar escritura |
| G3 – CO-06B | Respaldo topológico acreditado que no estaba incorporado | Incorporar respaldo específico | Explicar ausencia de la comuna por configuración topológica durante el evento |
| G3 – CO-07 | Transferencias de carga previas al evento | Sustituir/acreditar causal específica | Explicar no afectación y transferencias previas |
| G3 – CO-08 | Declaración histórica referencial/desactualizada | Rectificar específicamente la base habitual interna, preservando historia y vigencia | Retirar esa explicación interna; NO APLICA sólo si no queda otro respaldo |
| G2 – CO-09 | Observación histórica de comuna adicional | Retirar la observación acreditada; conservar antecedente, consumos y respaldo independiente | No queda la observación G2; mantener otras cláusulas válidas, incluidas las de G1 CO-03/04 o G3 |

G3-A y G2-A/B son reglas de correspondencia de destinos, **no nuevas causales**. Los casos especiales G1-A/B/C y G3-B/C mantienen sus cursos y limitaciones. Una misma celda puede reunir varios tratamientos. No reclasificar CO-03 como CO-09 por el hecho de que H y C difieran. No añadir G2 sin un antecedente real acreditado de G2; una acción editorial independiente no genera una nueva consulta ni cambia la casuística original.

### 3.2. Evidencia y alcance H/E/C

H = comunas habituales acreditadas, con identidad y vigencia; E = comunas cuya afectación durante el evento fue declarada; C = comunas presentes en los registros de cálculo acreditados. La comparación utiliza la base firme de H, no un supuesto «listado interpretado». Si no hay evidencia suficiente, mantener reserva y fuente en gestión, no inventar certeza.

Leer la respuesta completa: formulario, instrucciones, listado, causal, comentarios, cartas, anexos y datos de afectación. H y E no son intercambiables. H-C no prueba afectación omitida; C-H no prueba consumo errado; una E parcial permite reconocer afirmaciones positivas, pero no permite inferir no afectación por omisión. Acreditar el universo C completo antes de afirmar que falta un registro. Una afectación E-C explícita requiere gestión aunque H=C o la comuna no pertenezca a H. No atribuir exclusividad, causa, maniobra, transferencia o vigencia que la fuente no acredita. La cobertura actual de Enel no se transforma automáticamente en cobertura del 25-F. Una declaración específica por comuna no permite reconstruir H completo con C.

La resolución de G1 por recibir H válido es independiente de las diferencias nuevas. Conservar vínculos de consultas previas; no reconsultar lo respaldado, no emitir nuevas DXQ históricas ni introducir observaciones administrativas nuevas en AO. Una diferencia de cobertura puede seguir requiriendo gestión aunque no constituya una inconsistencia de cálculo.

## 4. Ejemplos reales validados por el usuario (controles obligatorios)

Los textos siguientes son modelos del contenido esperado, no instrucciones para copiar a casos sin revisar. Verificar fuente original, identidad, temporalidad, comunas y destinos acreditados; sólo una mejora lingüística equivalente que preserve todo el significado es admisible. Los conteos son del corte auditado. Extender la regla a todas las variantes materiales de cada grupo.

### 4.1. CENTENARIO — CO-380, G1 CO-03

Enel, S/E APOQUINDO; H = LAS CONDES; C = LAS CONDES, VITACURA. Respuesta: «Al momento de la falla se afectó a VITACURA, comuna que normalmente no pertenece a topología basal.» Fuente `Enel_Distribucion_Comunas.xlsx`, Comunas sin Registro Previo, fila 44. Ocho C25: 2639, 2640, 2651–2656 (prefijo C25-). V4 eliminó el respaldo en los ocho.

**AO objetivo:** «La Empresa Distribuidora informa que, si bien la comuna de VITACURA no forma parte de la cobertura habitual del alimentador, esta resultó afectada durante el evento.» Puede identificar el alimentador explícitamente. Actualizar/confirmar H sin añadir VITACURA a la cobertura habitual; conservar los consumos y el respaldo.

### 4.2. HUINGANAL — CO-508 y restantes CO-03

H = LO BARNECHEA; Enel informa afectación excepcional de VITACURA; cuatro C25 en el corte auditado. Restituir respaldo de la afectación conforme a la fuente. Aplicar lo mismo a LO PINTO CO-400 (COLINA, H=LAMPA, tres C25), BATUCO CO-408 (TIL TIL), y al resto de las 29 fichas inventariadas. **La instrucción V4 de dejar LO PINTO en NO APLICA queda reemplazada.** No llamar a la comuna «sobrante» como juicio sobre el cálculo.

### 4.3. COPIHUES — CO-716, G1 CO-04

Enel declara: «En topología basal se afecta a LA CISTERNA; LA GRANJA; SAN JOAQUIN, pero al momento de la falla se afectaron LA GRANJA; SAN JOAQUIN; SAN MIGUEL.» Cuatro C25 en el corte auditado. H y E son diferentes; C corresponde a LA GRANJA, SAN JOAQUÍN y SAN MIGUEL.

**AO objetivo:** «La Empresa Distribuidora informa que el alimentador abastece habitualmente las comunas de LA CISTERNA, LA GRANJA y SAN JOAQUÍN. Sin embargo, durante el evento resultaron afectadas las comunas de LA GRANJA, SAN JOAQUÍN y SAN MIGUEL.»

Explicar de una vez ambas diferencias; conservar SAN MIGUEL como afectación declarada, no como observación de sobrante. No agregar que hubo una maniobra o una transferencia si Enel no lo dijo. Extender a W MARTINEZ CO-435 y LO ENCALADA CO-766 con sus propios conjuntos y literales. Si una variante no acredita E exhaustiva, no deducir no afectación de lo no mencionado.

### 4.4. CAMILA — CO-338, G1 CO-02

Enel entrega listado VITACURA y comentario «Además de la comuna afectada al momento de la falla, en topología basal se afecta también a LO BARNECHEA». H = VITACURA y LO BARNECHEA; C = VITACURA; cuatro registros en la referencia. La respuesta sustenta la lectura contextual validada.

**AO objetivo:** «La Empresa Distribuidora informa que el alimentador abastece habitualmente las comunas de VITACURA y LO BARNECHEA, identificando a VITACURA como la comuna afectada durante el evento.» No añadir «únicamente» sin evidencia de exhaustividad. No extender esta conclusión a respuestas que declaran pendiente la revisión de otra comuna. Conservar el control sintético parcial de §9.

### 4.5. HIJUELAS — G2 CO-09, C25-4631

Comentario original: «Comentario CEN: Empresa Distribuidora informa comunas adicionales a las declaradas por Alimentador: LA CALERA.» Es una observación histórica de CEN, no una explicación positiva de la Dx. **AO objetivo: NO APLICA.** Mantener consumo y antecedente G2. No crear un CO ficticio. Ver §6 para AV.

### 4.6. RED COIHUECO — CO-045 y RED PINTO — CO-046

C25-0908 / C25-0909. Retirar las observaciones históricas correspondientes a PINTO o COIHUECO. Mantener la explicación topológica acreditada de CHILLÁN y CHILLÁN VIEJO. Modelo: «Respecto de la ausencia de registros de las comunas de CHILLÁN y CHILLÁN VIEJO, la Empresa Distribuidora informa que estas no resultaron afectadas debido a la configuración topológica de la red de distribución al momento del evento.»

Conservar ambas claves separadas aunque compartan identificadores eléctricos. En TREBOL SUR, retirar observaciones históricas pertinentes y conservar su antecedente interno; en CRUCERO, preservar el respaldo de RÍO NEGRO. No borrar respaldos independientes por coexistir con G2.

### 4.7. CHALLAY — CO-083, G3 CO-08

MOSTAZAL no correspondía a la cobertura efectiva, declaración anterior referencial/desactualizada. C25-0181–0184. **AO objetivo: NO APLICA**, si no hay otro respaldo. La acción efectiva debe modificar/registrar el antecedente habitual interno acreditado. No inferir una lista completa nueva desde C. Mantener trazabilidad de la corrección; las reservas de NANCUL siguen pendientes. En SANTA BLANCA y demás casos compuestos, retirar sólo la parte CO-08; los respaldos de transferencias o topología de otras comunas sobreviven. La auditoría anterior identificó 705 C25 con CO-08, 19 con otros respaldos coexistentes, y 247 consultas con acción de cobertura; verificar nuevamente, sin forzar esas cantidades.

### 4.8. ROMERAL — CO-224, G3 CO-06A

La Dx. declara: «La comuna no resultó afectada debido a la configuración topológica de la red de distribución al momento del evento.»

**AO objetivo:** «Respecto de la ausencia de registros de la comuna de TENO, la Empresa Distribuidora informa que esta no resultó afectada debido a la configuración topológica de la red de distribución al momento del evento.»

Siete destinos de referencia: C25-0077, 0078, 0080, 0081, 0082, 0083, 0084. Si el comentario V4 ya es completo y fiel, conservarlo, no reescribir por variar «esta»/«esta comuna». Si cambia una cláusula efectivamente, registrar la escritura. Extender a CO-06A y 06B según fuente. CO-271: NINHUE y QUIRIHUE acreditadas; no extender a TREHUACO. C25-7192: conservar el alcance de RÍO NEGRO sin atribuirle transferencias de otras comunas. Revisar también los antecedentes LLAI LLAY C25-7177–7182, sin eliminar ni homologar arbitrariamente.

### 4.9. SELVA OSCURA — CO-296, G1 CO-05

Codiner acredita H: CURACAUTÍN, ERCILLA, PERQUENCO, TRAIGUÉN, VICTORIA. C no contiene PERQUENCO. No hay respaldo de su ausencia. Resolver falta de listado, actualizar H y preparar gestión por PERQUENCO. **AO: NO APLICA** cuando no exista otro respaldo pertinente. No inventar ausencia de afectación ni agregar una nueva observación CEN en AO. Aplicar la misma lógica a otras diferencias sin respaldo.

### 4.10. Casos adicionales de control

CO-001 INDUSTRIAL: H y C CURICÓ/ROMERAL, seis C25; NO APLICA sin diferencia pendiente. CO-811 P TITANIUM: el antecedente antiguo considera LAS CONDES adicional y el listado acreditado la reconoce como habitual; eliminar contradicción administrativa, pero **conservar** el respaldo acreditado de afectación excepcional de PROVIDENCIA si corresponde al alcance. CO-153 FLOR DEL LLANO y CO-154 PORVENIR: respaldo específico de MAULE donde faltaba; CO-247 RED PELARCO: preservar TALCA al incorporar RÍO CLARO. CO-008 DIEGO PORTALES: CODEGUA/GRANEROS y transferencias previas, no causal genérica. CO-850 MANUEL MONTT: conservar horas, acreditar alcance y precisar respaldo sólo si la respuesta lo permite. No cambiar estados o identidad para que los casos coincidan con el ejemplo.

## 5. Reconstrucción del tratamiento y revisión editorial de AO

1. Trabaja por C25 y cláusula, con fuentes y su alcance. Recupera AO de H1, V3, V4 y de la candidata vigente. Reconstruye qué aportó cada respuesta y cada acción, incluyendo los respaldos históricos que no se deben perder. Compara contra los originales, no sólo contra los textos que generó la misma automatización.
2. Revisa **los 7.656 C25**, todos los comentarios y todas las variantes por distribuidora, identidad y cláusula. El inventario de 1.038 retiros es un control prioritario, no el universo completo. Incluye las celdas que V4 no eliminó pero empobreció, los 150 retiros sin casuística V3, los 180 Gestión CO, los manuales y las reservas. No impongas un número objetivo de NO APLICA o de textos.
3. Para cada respaldo esperado, registra literal fuente, localizador, comuna, polaridad de afectación, causal, temporalidad, H/E/C, identidad, C25 acreditados, casuística y acción. Define si se conserva, recupera, precisa, incorpora, retira como observación o queda pendiente. Toda eliminación de un respaldo anterior exige motivo específico; toda recuperación exige fuente. No aceptar el propio resultado V3 como prueba de que la declaración era válida.
4. Componer una única propuesta final por C25/campo. Mantener cláusulas independientes válidas, agrupar únicamente causas y alcances equivalentes, evitar duplicaciones, no extender una causal a otra comuna por compartir celda. Separar una gestión administrativa de un respaldo material. No tomar una eliminación por regex como prueba de que desapareció una inconsistencia.
5. En la copia de desarrollo **escribir los resultados acreditados** en el campo original `COMENTARIOS DISTRIBUIDORA SOBRE INCONSISTENCIA DE COMUNAS` (AO en 02A; comprobar encabezado y diccionario; BO en referencia 02/SEC). No crear un campo de comentario posterior. No editar el archivo 02 identificado ni el motor original. Conservar el comentario previo en BE y el historial intermedio en evidencia.
6. Releer la salida y contrastar cada texto con las fuentes, incluida cada expansión de la misma clave. Mantener una prosa natural, precisa, suficientemente completa y comprensible para SEC: qué ocurrió, causa cuando se conoce, momento/alcance y atribución correcta. No usar «interpretado», «se infiere», «se supone», «la respuesta sustenta la ausencia» como explicación vacía, ni prosa del proceso, IDs o conteos dentro del respaldo. No copiar frases confusas de V3 ni reducir las correctas de V4. La base de contraste debe estar acreditada; si no lo está, no resolver por sustitución de palabras. Evitar repetir listados y el mismo hecho varias veces; cuidar nombres, concordancia, singular/plural y puntuación.

### 5.1. Reservas, manuales y limpieza administrativa

Una observación genérica de CEN no debe persistir después de un tratamiento automático que la resuelve. Sin embargo, el retiro de una cláusula administrativa no acredita por sí solo la respuesta, el destino ni el cierre. Si una observación histórica G2 puede retirarse por la regla metodológica independiente, registrar el antecedente real y preservar el resto; no convertir en automático un caso Manual/Insuficiente/Pendiente ni liberar su reserva. Si falta acreditación para intervenir, no escribir NO APLICA para simular resolución: mantener respaldo/observación necesaria hasta resolver su alcance, registrar explícitamente la excepción y la gestión pendiente; no presentarla como cierre ni ocultarla del censo. Trasladar la gestión pendiente fuera de AO cuando se acredite que el retiro es procedente y la trazabilidad está preservada. No inventar un ID de ficha para hacer desaparecer CEN.

Auditar explícitamente HELSBY (CO-378, cinco filas C25-4801–4805), NANCUL, LOS MOLLES, LA OBRA, VILLA DULCE, MAITENES, homonimias/titularidad G1 y candidatos fuera de clave. No eliminar consumos, horas, potencias ni cambiar identificación eléctrica. Preservar las 16 consultas con reservas residuales identificadas en V4, salvo nuevas acreditaciones comprobadas; no imponer la cifra ni arrastrar reservas ya resueltas con evidencia. Toda limpieza coexistente con una reserva debe estar separada en el maestro y el inventario. No confundir curso automático potencial con escritura efectiva, ni escritura con cierre.

## 6. ID Comuna en AV y trazabilidad en 02A

El propósito original de **AV — ID Comuna/ID Comunas** es identificar la ficha CO real asociada al registro. No es una columna de gestión general ni un campo para representar cualquier actuación con un enlace inventado.

### 6.1. Regla obligatoria y sustitución del contrato V4

- Si hay una ficha CO existente y relación acreditada, escribir el verdadero **ID común CO-xxx** tal como consta en maestro y canon. Ejemplo `CO-380`. Si hay varias fichas legítimas, conservar los IDs reales con el separador estable ya utilizado por el proyecto, verificando cada relación. No confundir ID común, ID consulta/DXQ, ID de casuística y C25. No reasignar IDs de origen por cambiar orden de filas.
- Eliminar los textos/referencias visibles `Gestión CO: C25-...`, `G2 histórico: GC-...`, etiquetas genéricas, IDs de gestión, fórmulas o enlaces cuyo texto no sea el ID real. **No sustituir una referencia ficticia por otra.** Si existe hipervínculo en AV, su texto visible debe ser el ID CO real y su destino una ficha realmente existente; si no es fiable, priorizar el texto literal correcto y la navegación del maestro. No escribir `#gid`, URLs ni códigos de navegación como valor del campo.
- Cuando un G2 histórico u otra gestión acreditada no tenga ficha CO real, **AV queda vacío**. No crear una consulta ni una ficha ficticia para llenar el vacío. Registrar en la evidencia la referencia original, C25, cláusula, motivo de ausencia de ID CO, fuente y acción; asegurar una ruta de consulta desde el maestro/catálogo. Un AV vacío sólo se acepta como excepción explícitamente conciliada en la evidencia, no como silencio. Si hay G2 coexistente con una ficha CO legítima, AV lleva los CO reales y la relación G2 se conserva fuera de AV.
- Revisar las 180 filas de Gestión CO una por una: determinar si existía realmente una ficha y una relación legítima no proyectada, si hay una acción histórica independiente acreditada o si la intervención carecía de respaldo/alcance. Restituir ID real cuando corresponda, dejar AV vacío justificado si no existe, y corregir AO, casuística, curso y estado si la intervención fue indebida. No borrar la evidencia de lo que V4 hizo ni convertir toda gestión en nueva consulta.
- En los 37 G2 exclusivos, verificar que la referencia GC es auténtica, conservarla en el detalle (no en AV) y dejar AV vacío cuando no exista CO. HIJUELAS C25-4631: GC-AF5D72D545, `G2_Comunas_Sobrantes!142`, D-522DAA2FF019, DXI-6e4cb239-8ab7-58ac-915a-b186ce9a293c; no inventar ficha CO. La excepción no implica que el tratamiento sea inválido.
- Preservar las correspondencias G3-A correctamente proyectadas desde V4: CO-048 (8 C25), CO-079 (7), CO-080 (4), CO-155 (5), CO-217 (10), CO-263 (1), CO-850 (4), total 39. Reacreditar fuente y alcance; no volver a dejar vacíos los IDs reales por retirar las referencias genéricas. Conservar sus reservas cuando corresponda.

Actualizar el contrato de la candidata y sus validadores para admitir únicamente las relaciones CO reales autorizadas y excepciones sin ID explicadas en evidencia. No conservar una prueba V4 que obligue a llenar AV con una referencia interna. Preservar AV legítimo y AW:BA íntegros. La proyección no cambia el canon original H1 ni el universo de consultas. Eliminar referencias incorrectas de AV no autoriza editar claves eléctricas. **Completar/corregir sólo AV no equivale a una escritura AO.**

### 6.2. Cuatro columnas adicionales ya acordadas (no agregar otras)

| Columna | Encabezado | Regla |
|---|---|---|
| BB | Casuística CO | Grupo y código(s) que realmente corresponden. |
| BC | Tratamiento CO | Automático, Manual, Insuficiente o Pendiente según alcance acreditado. Mantener asociación con cada casuística en evidencia cuando coexistan. |
| BD | Aplicación CO | Exclusivamente APLICADO / NO APLICADO en el ámbito CO. |
| BE | Valor anterior CO | Comentario íntegro anterior a la primera intervención, no el de V4 ni el de V5. |

No agregar «Comentario vigente» porque AO ya lo contiene. Fuera del ámbito CO, las cuatro celdas quedan vacías. Un AV vacío legítimo no impide documentar un tratamiento histórico real. Si existen varios tratamientos, mantener códigos y sus cursos asociados sin convertir una gestión manual pendiente en automático. APLICADO = escritura de AO efectiva, acreditada y vigente, incluida una reversión correctiva autorizada; NO APLICADO = no existe escritura acreditada por ese tratamiento, incluida ratificación sin cambios y reserva sin escritura. Una modificación de H o AV no equivale a una escritura AO. Si una actuación anterior fue revocada, conciliar su estado con evidencia; no heredar marcas que sólo respaldaban la actuación revocada. La reversión a un valor igual al H1 (CHALLAY) puede ser una escritura real en su pasada; conservar su historia y distinguir marca acumulada de diferencias finales versus H1. Si una celda reúne una acción aplicada y otra pendiente, BD sigue binaria; el maestro y la evidencia distinguen alcances, nunca se presume cierre de todo el caso.

Conservar BE desde el original histórico al repetir el proceso, incluso cuando AO haya vuelto al valor original. Registrar en el plan H1, V3, V4, antes inmediato de V5, final V5, acción y respaldo, más cada cambio de AV y metadato. Las celdas AV, BB:BE y AO deben ser coherentes entre sí, el maestro, la fuente y el manifiesto.

### 6.3. Acreditación de claves y expansión

Reconstruye destinos esperados de manera independiente desde formularios, respuestas, fuentes y universo completo de 02A, sin definir el universo esperado a partir del mismo plan generado. Verifica Dx., S/E, barra, paño, alimentador, episodio, alcance por comuna, grupo horario y relación C25. No extender por homonimia, semejanza de nombre, comuna física común o compartir barra/paño. Mantener G3-A y G2-A/B dentro de sus límites: la divergencia acreditada para tratar un comentario no autoriza cambiar identificación eléctrica. Un conjunto de varios C25 válidos no es ambigüedad por sí mismo. Acreditar el subconjunto válido aunque otro quede reservado.

Contrasta los controles de la auditoría anterior: 1.057 DXQ CO, 1.049 automáticas potenciales, 1.036 de clave estricta, 13 G3-A con 39 C25; 2.254 pares G3 consulta–C25 y 99 antecedentes G2 en 82 inconsistencias históricas. En el corte previo, cero destinos fuera de clave y cero omisiones sin reserva. Recalcular con V5. Incluir los C25 sin ID CO real. Mantener identidad y alcance de DESA/Litoral ya incorporados (CO-317-01, CO-834-01, CO-835-01, cuatro fuentes; CHACA conserva 23155, 52E5 como antecedente separado). No duplicar ingesta.

Controles históricos de correspondencia: MALLERMO C25-7084/7085 frente a candidatos PICHILEMU C25-7086–7089; LLUTA no invade BOCATOMA C25-0015 y respeta los dos grupos de horarios; MAESTRO PALOMO no invade LO MARTINEZ; ALEMANIA y CHORRILLOS excluyen homónimos; CODEGUA/INDURA separados; MANUEL MONTT no modifica disponibilidad; G2 TREBOL SUR/CRUCERO no cambia nombres/identidades ni consumos; CALDERA no equivale a LA CALERA. Auditar de nuevo la expansión de todos los respaldos recuperados de Enel y de otras Dx., incluyendo las filas que V4 dejó NO APLICA.

## 7. Libro maestro de gestión — resultado visible y catálogo sencillo

**03 Libro maestro de gestión.xlsx, hoja Comunas, columna G, encabezado Resultado automático.** No crear nuevas columnas ni hojas adicionales más allá de la hoja existente `Casuísticas CO`, que se actualizará sin duplicarla. Conservar los 2.145 DXI originales, el diseño, los demás ejes y los campos humanos. No agregar fichas o DXQ ficticias para los G2 históricos sin padre CO.

### 7.1. Contenido de G

Escribir **en la propia celda G como texto visible** el grupo/código y una explicación en prosa de la corrección real, no únicamente un código, vínculo, nota, #gid, URL ni conteo. Explicar qué informó la Dx., qué H se incorporó/confirmó/rectificó, qué comentario se incorporó, recuperó, precisó, ratificó o retiró, a qué comunas y registros alcanzó, y qué quedó pendiente. Incluir cantidad de C25 únicos modificados, verificados sin escritura, reservados y consultas adicionales cuando corresponda; no contar varias cláusulas sobre una fila como múltiples registros. Si coexisten G1/G2/G3, usar párrafos breves en la misma celda; mantener los cursos y las reservas independientes. No declarar una actualización de H que no se hizo ni una corrección aprobada que sólo está en desarrollo.

Modelos de presentación, a construir desde resultados reales y no precargar como afirmaciones de éxito:

- **CO-380 — G1 – CO-03:** Se confirma/incorpora a la base habitual de CENTENARIO la comuna de LAS CONDES, conforme a la evidencia. Se recupera el respaldo de la afectación excepcional de VITACURA durante el evento en los ocho registros asociados. Se conservan los consumos. (Elegir confirmar o incorporar según el delta real.)
- **CO-716 — G1 – CO-04:** Se actualiza o confirma la base habitual de COPIHUES con LA CISTERNA, LA GRANJA y SAN JOAQUÍN. Se incorpora una explicación conjunta de la cobertura habitual y la afectación de LA GRANJA, SAN JOAQUÍN y SAN MIGUEL durante el evento. Indicar los cuatro C25 sólo si se acreditó ese alcance y diferenciar escrituras de ratificaciones.
- **CO-338 — G1 – CO-02:** Se incorpora/confirmó el listado habitual VITACURA y LO BARNECHEA según la respuesta; se conserva la identificación de VITACURA como afectada durante el evento. Informar el alcance y si queda alguna gestión complementaria real.
- **CO-083 — G3 – CO-08:** Se rectifica el antecedente interno correspondiente a MOSTAZAL, que la Dx. indica que no pertenecía a la cobertura efectiva de CHALLAY. Se retira la explicación de declaración desactualizada de AO. Los registros sin otros respaldos quedan en NO APLICA. Indicar el número real y la acción acumulada; no contar como escritura nueva lo que permaneció correcto desde V4.
- **CO-045 — G2 – CO-09 / G3 – CO-06B:** Se retira la observación de PINTO y se conserva el respaldo de no afectación de CHILLÁN y CHILLÁN VIEJO por topología durante el evento. Indicar C25-0908 y preservar consumos.
- **CO-224 — G3 – CO-06A:** La Dx. ratificó que TENO no resultó afectada debido a la configuración topológica al momento del evento. Se conserva el comentario ya precisado (o se precisa si aún era genérico). Indicar cantidad real de registros y escrituras.
- **CO-378 — G1-C / reserva de identidad:** Indicar claramente el problema de identificación, qué gestión administrativa independiente se hizo si procede y que la correspondencia de los registros no está acreditada. No anunciar resolución ni convertir el caso en Automático.

Mantener `Tratamiento` y `Estado` en sus columnas existentes, conforme a los estados vigentes y a la ejecución comprobada; preservar Resultado manual (H), Responsable (I), Revisor (J), Revisión cruzada (K), Auditoría y otros aportes humanos. No fijar nuevos estados o conformidades sin aprobación. El resultado de G describe también las correcciones anteriores vigentes; no se vacía al reejecutar sin cambios. Asegurar ajuste de texto, alineación superior, ancho y altura legibles.

### 7.2. Casuísticas CO

Primero una tabla muy sencilla de los tres grupos:

| Grupo | Qué significa |
|---|---|
| G1 | No se disponía de un listado válido de comunas habitualmente abastecidas por el alimentador. Se incorpora/actualiza la base y se gestionan diferencias. |
| G2 | En el cálculo aparecen comunas fuera de la referencia habitual. No se levantan como inconsistencia por sí mismas; se conserva el respaldo de afectación excepcional si la Dx. lo aportó. |
| G3 | Una comuna declarada habitual no aparece en cálculo y fue consultada. Se respalda su ausencia, se rectifica la base habitual o se mantiene gestión pendiente, según la respuesta. |

Después, una tabla corta agrupada por G1/G2/G3: **Código | Qué significa | Qué se hace | Ejemplo**. Usar el catálogo de §3.1, con los diez tratamientos y sus ejemplos; incluir una sección corta de correspondencias G2-A/B y G3-A y casos manuales/insuficientes G1-A/B/C y G3-B/C. Explicar que CO-06A no equivale a G3-A y que una ficha CO-380 no es la casuística CO-03. Conservar un resumen cuantitativo compacto por casuística con unidad/denominador claro; no llenar la hoja de matrices de auditoría. Si hay casos G2 históricos sin ficha, enlazar su inventario real desde esta hoja, no crear nuevos padres en el maestro.

### 7.3. Navegación, publicación y trabajo humano

La V3 en Drive sufrió la sustitución de 829 de 857 resultados CO por #gid y 2.196 hipervínculos about:blank, sin causa atribuida. V4 restauró la prosa en G según su informe, pero el guardado mediante el flujo habitual Office/Drive no quedó probado. Cotejar el maestro vigente de Drive y Git; preservar las copias divergentes y reconciliar ediciones humanas por IDs. Priorizar G como texto plano legible y mantener navegación válida por los campos existentes. No volver a crear un enlace cuyo texto visible sustituya G. Comprobar en el archivo publicado descargado los 857 resultados CO (o delta acreditado), 2.145 enlaces de padres, grupos y subíndices AL, fórmulas y notas. No declarar que el flujo real de Office/Drive se probó si sólo se hizo un guardado con openpyxl; registrar exactamente la limitación y proporcionar copia verificable. No sobrescribir el archivo V4 para reparar una divergencia; publicar en V5.

## 8. Otros productos y alcance de las entregas

Mantener los cuatro libros operativos acordados, sin nuevas planillas de auditoría o validación redundantes:

| Producto | Resultado esperado |
|---|---|
| 02A BD Consolidado de trabajo.xlsx | AO corregido efectivamente, AV con IDs legítimos y BB:BE coherentes. |
| 03 Libro maestro de gestión.xlsx | G con resultado automático detallado, catálogo sencillo y aportes humanos preservados. |
| Libro de nuevas consultas de Comunas.xlsx | Exactamente dos hojas. |
| Planilla de registros propuestos para incorporación.xlsx | Datos completos de las propuestas recibidas, sin altas efectivas. |

El informe, manifiesto, código, pruebas y paquete técnico son evidencia. No crear nuevas planillas operativas, columnas de otros ejes ni rediseñar el maestro. Conservar `01 Consolidado de respuestas.xlsx`, `02 Base de cálculo identificada.xlsx`, reportes y demás antecedentes; actualizar sólo referencias/ubicaciones necesarias, sin modificar contenido de otros ejes. Si un enlace relativo requiere un libro compañero, asegurar que esté disponible junto al maestro mediante una copia binaria exacta del producto vigente, no generar un nuevo consolidado. Verificar navegación en la disposición entregada.

### 8.1. Libro de nuevas consultas: base habitual y preguntas

Hoja **Comunas habituales**: mantener la vista simplificada de ocho campos visibles: Distribuidora, Subestación, Alimentador, Comuna habitual, Vigencia de la cobertura, Estado del listado, Observación relevante, Consulta/fuente. Barra, paño, IDs, literales y soporte técnico permanecen disponibles en columnas agrupadas/ocultas, no se pierde su identidad. Conservar historia y versión por ficha/comuna; el corte V4 contiene 1.667 filas con historia/reservas/cobertura y 247 rectificaciones CO-08. Reconciliar deltas reales. No mezclar antecedentes históricos o exclusiones con cobertura vigente como si todos fueran comunas habituales; hacer legible qué conjunto H se usa y para qué vigencia. No reemplazar H por C ni actualizar vigencias sin evidencia.

Hoja **Consultas de comunas**: única tabla común para faltantes, sobrantes, diferencias nuevas, afectaciones positivas omitidas y seguimientos históricos legítimos, con sus IDs, fuentes, identidad y pregunta adecuada. Conservar las mejoras V4 de preguntas/validaciones: los seis sobrantes CAJON/VILCUN, CAJON/TEMUCO, PERQUENCO/TRAIGUEN, S/E PILLANLELBUN/CUNCO, RECINTO/CHILLAN, HUALTE/TREHUACO no deben quedar obligados a una causal de falta; usar respuesta pertinente. Los 29 borradores y dos seguimientos (23 faltantes, seis sobrantes, dos seguimientos) son referencias, no un total fijo. Revisar si los respaldos recuperados evitan consultas innecesarias y si faltan consultas por diferencias todavía sin respaldo. No reconsultar afectaciones excepcionales ya explicadas, ni G2 históricos cerrados metodológicamente sólo porque siguen en el inventario. Mantener los IDs y respuestas humanas existentes; no enviar los formularios. No crear una tercera hoja.

### 8.2. Planilla de propuestas de registros nuevos

Mantener y validar la planilla de V4, usando el formato compatible con la incorporación posterior y los contratos vigentes; separar RE/LD cuando sea necesario, sin hojas accesorias. Inventariar la recepción completa y conservar los datos literales, campos homologados y pendientes, localizadores y comparaciones. En el corte auditado se revisaron 19 XLSX, 18 binarios distintos, 479 filas G3 y se detectaron dos propuestas de Chilquinta. No asumir que hay nuevos consumos aprobados.

| Dato | VILLA DULCE CO-282-01, fila 6 | MAITENES CO-285-01, fila 7 |
|---|---|---|
| Comuna informada | QUILPUÉ | PUCHUNCAVÍ |
| Tipo/segmento | RE / C | RE / C |
| Barra | 1018 | 1030 |
| Paño recibido / consultado | 23757 / 4602 | 4658 / 4658 |
| Clientes | 4.835 | 3 |
| Pérdida / CPPH | 3,38 / 1,35 MW | 2,87 / 0 MW |
| Desconexión | 25-02-2025 15:16 | 25-02-2025 15:16 |
| Disponibilidad | 25-02-2025 20:44 | 25-02-2025 23:53 |
| Normalización | 25-02-2025 22:23 | 25-02-2025 23:53 |
| Energías recibidas L/N | 9,6 / 0 MWh | 0 / 0 MWh |
| Reserva | Identidad 4602/23757 y posible duplicación de C25-4694 (VIÑA DEL MAR) | Posible duplicación de 2,87 MW de C25-4806 (QUINTERO); alta, rectificación o apertura por decidir |

Fuente: Chilquinta_Comunas.xlsx, Comunas Con Registro Previo. No inventar ID de cliente, C25 ni homologaciones. Preservar CPPH 0 y otros ceros. No automatizar altas ni bajas, no incorporar las propuestas a 02A y no recalcular EnS como si ya estuvieran incorporadas. Registrar en G que las propuestas están disponibles y requieren decisión. Mantener G1-A titularidad Manual, G1-B homonimia Insuficiente y sus antecedentes accesibles para revisión LD dentro de la misma distribuidora y subestación, sin mover clientes automáticamente ni abrir brechas. G3-B VILLA DULCE y G3-C MAITENES permanecen Manual; LA OBRA en seguimiento documental. No confundir existencia física de respuesta con acreditación de identidad.

## 9. Autoauditoría adversarial y criterios de aceptación

No te audites únicamente con las mismas funciones que generan la salida. Implementa una verificación independiente de contenido y relaciones: reconstruye los resultados esperados a partir de las respuestas originales y las reglas vigentes; coteja el Excel final por C25. El verificador debe poder detectar una eliminación de respaldo válida para la sintaxis y los conteos, pero incorrecta para el negocio. No utilices el plan producido como única fuente del resultado esperado. No reemplaces una auditoría por la afirmación de que las pruebas históricas pasan.

### 9.1. Matriz obligatoria de aceptación V5

| Control | Condición de aceptación |
|---|---|
| Recuperación de respaldo CO-03 | Para los 187 C25 y 29 fichas Enel identificados, conservar/recuperar el respaldo real de afectación excepcional, o justificar individualmente una discrepancia de identidad/alcance/fuente posterior. Incluir el resto de las Dx. y los casos que no aparezcan en ese inventario. |
| CO-04 completo | COPIHUES, W MARTINEZ y LO ENCALADA mantienen las declaraciones pertinentes de H y E. No se pierde la explicación del consumo excepcional. |
| CO-02 | CAMILA conserva la adición habitual y la afirmación de afectación acreditada; no inferir exclusividad sin respaldo. |
| CO-08 | Se mantiene la actualización específica de la base interna; no se reincorpora una explicación de declaración referencial/desactualizada en AO. Preservar las otras cláusulas válidas. |
| CO-09 | Se retira la observación histórica acreditada, no se eliminan consumos ni un respaldo independiente CO-03/04 o G3. |
| CO-06A/B y CO-07 | Conservar la causa precisa, la no afectación y alcance temporal acreditados; mejorar sólo donde sea necesario y no extender a comunas sin respaldo. |
| NO APLICA | Se justifica por fila y cláusula; ninguna pérdida de respaldo válido ni falsa resolución de una reserva. |
| Censo integral de comentarios | Conciliar H1/V3/V4/V5 por C25, cláusula, ficha, casuística y Dx. incluyendo cambios a NO APLICA, recuperaciones, modificaciones, preservaciones y reservas. Cero eliminaciones injustificadas. No fijar una cantidad objetivo de comentarios ni exigir cero palabras relativas a cobertura excepcional. |
| Redacción | Todos los textos AO y G revisados con fuente, claridad, precisión y gramática. Cero plantillas que presenten la base firme como «interpretada». No convertir inferencias en declaraciones de la Dx. |
| AV | Cero valores de Gestión CO, G2 histórico, identificadores inventados o enlaces con texto visible incorrecto. Cada ID escrito es una ficha real con relación acreditada. Inventario completo de excepciones sin ficha; los 39 vínculos G3-A correctos no se pierden. |
| 180 Gestión CO | Cada fila cuenta con diagnóstico de su acción y del ID real, inexistencia de ficha o reserva; AO y estados corregidos cuando corresponda. No basta limpiar AV. |
| 37 G2 exclusivos | Sus antecedentes históricos se mantienen accesibles y conciliados; AV vacío si no hay ficha CO auténtica. |
| Clave y expansión | Todos los destinos de cada clave y alcance están tratados o reservados con motivo. Cero escrituras fuera de destino. Control independiente de coincidencias y exclusiones. |
| BB:BE | Sólo los cuatro campos autorizados; Aplicación CO estrictamente binaria, metadatos coherentes con el tratamiento real; BE preserva el valor previo a la primera intervención. |
| Maestro G | Prosa visible en G en todas las fichas CO pertinentes, incluidos los casos con reserva; grupo/casuística y explicación de lo realmente ejecutado, estados y conteos conciliados. Sin reemplazo por navegación. |
| Catálogo | Explicación sencilla de G1/G2/G3, diez subcasos con las reglas V5 y correspondencias/casos especiales; ningún nuevo libro o columna del maestro para esta función. |
| Consultas | Dos hojas exactas; cobertura habitual vigente identificable con sus fuentes y temporalidad; consultas legítimas necesarias, sin duplicar ni borrar aportes humanos; forma de respuesta adecuada a cada tipo. |
| Propuestas | Los dos candidatos identificados conservan datos y ceros, evidencia de identidad/duplicidad y decisión pendiente. Altas = 0. |
| Preservación humana | Se concilian aportes manuales, responsables, revisiones, estados, respuestas y notas antes y después del proceso y de la publicación. |
| Integridad | 7.656 C25 en orden e identidad, 122.496 fórmulas en BD Consolidado (o delta autorizado explícitamente; este encargo no autoriza ninguno), cero cambios no autorizados a campos protegidos, consumos, horas, potencias, fórmulas y soportes. Otros ejes intactos. |
| Idempotencia | Segunda ejecución completa sobre su propia salida: cero escrituras nuevas de AO/AV/BB:BE, cero duplicados o pérdidas de prosa/reservas/aportes, mismos valores BE. |
| Publicación | Nueva carpeta V5 de Drive con IDs distintos de V4, todos los archivos de entrega cotejados con Git y hashes verificados. Históricos V3/V4 preservados o reconstruidos con sus huellas y limitaciones. |
| Continuidad | Reglas V5, decisiones reemplazadas y reanudación verificable registradas durante el trabajo y al cierre. `main` intacta. |

### 9.2. Pruebas positivas, negativas y de no regresión

Además de las pruebas reales por cada casuística y sus ejemplos de §4, ejecutar pruebas de extremo a extremo desde los campos de la respuesta recibida hasta AO, AV, base habitual, plan, consulta, maestro y evidencia. No precargar H, E, destinos ni la respuesta esperada para hacer pasar los ensayos. Los casos sintéticos se ejecutan en copias y no se incorporan al universo real.

- CO-03: una comuna fuera de H con afectación expresa y presente en C genera un respaldo que permanece; el mismo caso con comentario sólo de observación CEN y sin respaldo de la Dx. no permite atribuir afectación excepcional. Una prueba negativa debe fallar si la explicación expresa se reemplaza por NO APLICA, aunque no quede la palabra «sobrante» ni «interpretado». Si coexisten ambos tipos de cláusulas, sólo se retira la observación histórica. Probar también una Dx. distinta de Enel mediante una variante aislada. Si existe E positiva ausente de C, preparar su gestión sin inventar consumo.
- CO-04: un comentario que sólo menciona la falta no satisface una declaración que acredita ambos conjuntos; un texto con H/E completos que incluya la comuna excepcional sí. La variante E parcial no permite atribuir ausencia por omisión. Probar un caso con H=C y una afectación adicional ausente de C.
- CAMILA: conservar listado literal VITACURA y ensayar «Habitualmente abastecemos VITACURA y LO BARNECHEA. Confirmamos afectación en VITACURA; la revisión de LO BARNECHEA sigue pendiente.» Debe reconocer ambas comunas habituales, gestionar LO BARNECHEA y no fabricar respaldo de ausencia. Para el caso real, preservar el contenido validado de §4.4. No extrapolarlo a la variante parcial.
- LABBE CO-594-01: «Se confirma afectación en RENCA» y «Durante el evento resultó afectada también la comuna RENCA» deben conservar gestión si falta RENCA en C. «Se descarta afectación en LO BARNECHEA» y «No hubo afectación en LO BARNECHEA» mantienen polaridad negativa, sin introducir simultáneamente un positivo.
- FLOR DEL LLANO CO-153-01: mantener selector topológico y ensayar «Se rectifica la justificación seleccionada: la comuna MAULE sí resultó afectada durante el evento; el respaldo de ausencia no es válido.» No incorporar la ausencia retractada en C25-0770/0773. Leer todos los campos pertinentes incluso si el rótulo heredado menciona Mecanismo de Recuperación; no modificar ME.
- LLUTA CO-217-01: la variante «El respaldo de ausencia de SAN JOSE DE MAIPO aplica exclusivamente a los registros de LLUTA con disponibilidad 25-02-2025 16:50. Para los registros con disponibilidad 26-02-2025 08:21 la revisión sigue pendiente; esta respuesta no les es aplicable.» sólo acredita seis destinos; C25-7146/7150/7152/7153 quedan reservados. La respuesta real general conserva diez si la fuente lo acredita. CO-08 actualiza únicamente la cobertura/alcance acreditado; una limpieza independiente no elimina la reserva.
- LuzParral CO-841-01 y CO-842-01: preservar vigencia técnica al 25-02-2025 de la declaración «Se ratifica afectación efectiva en las comunas de Ñiquén, Parral y San Carlos. La diferencia respecto de registros históricos obedece a la evolución y configuración topológica vigente de la red de distribución MT de Luzparral S.A. al 25-02-2025.» No confundir fecha documental ni depender de una distancia arbitraria de caracteres.
- Coexistencia por cláusula: CO-08 + topología/transferencia, CO-09 + CO-03/04, CO-09 + CO-06B, respaldo ratificado y nuevo respaldo en distintos C25 de la misma consulta. Independencia del orden de las acciones. C25-7192 y CO-271 no extienden causal a RÍO NEGRO o TREHUACO sin fuente. Conservar respaldo existente cuando el nuevo sólo alcanza otras comunas.
- AV: prueba negativa que intente introducir `Gestión CO: C25-...`, `G2 histórico: GC-...`, un CO inexistente o un CO real de otra clave; el validador debe rechazarlos. Prueba positiva para G2 histórico sin ID CO con referencia legítima en evidencia y AV vacío. Prueba de G3-A con ID verdadero. Verificar que cambiar únicamente AV no marca APLICADO.
- Reservas: un G1-C con identidad no acreditada no se convierte en Automático por una limpieza independiente; no declara que la respuesta resolvió la falta de listado cuando no se acreditó su alcance. Prueba negativa con HELSBY. Verificar estado y texto G, no sólo AO.
- Integridad de la ligera: comparar por ID estable y posición todos los campos A:AU, AV:BA, fórmulas (incluidas matriciales), hojas auxiliares, tablas, filtros, valores y relaciones; excluir únicamente AO, cambios de AV expresamente acreditados y BB:BE. Comprobar que la tabla incluye las columnas de gestión sin alterar el cálculo ni exportarlas al motor. Rechazar un cambio no autorizado provocado en una copia. No debilitar el contrato para hacer pasar la prueba.
- Continuidad humana: en una copia de Comunas del maestro, incorporar aportes de prueba a H2/I2/J2, F2=Revisado y K2=Conforme y una respuesta en el libro de consultas (usar campo real, AD6 en la prueba anterior). Ejecutar el flujo completo; preservar los cinco aportes y la respuesta. El verificador debe detectar una pérdida deliberada. No regenerar ciegamente desde H1.
- Idempotencia: ejecutar el flujo completo una segunda vez en copia de la salida V5, con mismas entradas y sin nuevos acuerdos. Comparar todas las celdas y relaciones, los planes, IDs, prosa, reservas, catálogos y respuestas, no únicamente AO. Distinguir cambios de serialización ZIP de cambios de negocio. No contabilizar una acción histórica vigente como nueva escritura.

Ejecutar la suite histórica pertinente (las 86 pruebas informadas en V4 son una referencia) y las nuevas pruebas V5, adaptando las expectativas que quedaron expresamente reemplazadas. Documentar por qué cambia una expectativa; no desactivar ni omitir pruebas para ocultar regresiones. Si un fixture no está disponible, registrar qué falta, qué se ejecutó, qué no se ejecutó y su efecto. No presentar pruebas omitidas como aprobadas.

### 9.3. Evidencia para auditar la calidad, no sólo cantidades

En el paquete técnico conservar, con formato estructurado (CSV/JSON y/o informe, sin nuevos libros operativos):

1. Censo de AO por cada C25: H1, V3, V4 y V5, fuente, cláusulas y comunas afectadas, grupo/casuística, acción, justificación, estado de acreditación, AV y BB:BE antes/después. Conciliar todos los 7.656 registros, incluyendo los no modificados.
2. Inventario individual de los 1.038 retiros V4: resultado V5 y motivo de recuperación, conservación de NO APLICA u otra acción. Incluir comparación para los 29 casos Enel/187 C25, los CO-04 que no llegaron a NO APLICA pero perdieron contenido, y el resto de las Dx. No usar el inventario como límite del alcance.
3. Catálogo de textos finales distintos con casos, C25 y fuentes asociados, resultado de revisión editorial y material; identificar los respaldos históricos conservados sin nueva atribución, no presentarlos como confirmaciones nuevas.
4. Matriz de las 180 referencias Gestión CO y 37 G2 exclusivos, más las 39 correspondencias G3-A: antecedente real, resolución, ID válido o motivo de AV vacío, estado, acción y alcance. Censo de todos los demás AV/BB/BD/AO, no sólo estos conjuntos. Los registros pueden superponerse a otros controles; no sumar denominadores incompatibles.
5. Cotejo independiente por clave/alcance (destinos esperados, tratados, preservados y reservados; razones de exclusiones) y comparación estructural de la ligera.
6. Reconciliación de resultados G por ficha y catálogo, base habitual, consultas y propuestas. Distinguir escrituras reales, ratificaciones, gestiones administrativas, acciones acumuladas, cambios de esta pasada y pendientes. Incluir resultado de las pruebas de preservación humana, navegación, idempotencia y pruebas negativas.
7. Matriz requisito/hallazgo → cambio → prueba → resultado → evidencia exacta. Las cifras del informe deben proceder de los resultados ejecutados y conciliarse con los libros publicados.

Presentar un resumen por Dx. y casuística de número de fichas, consultas, C25 únicos, comentarios no vacíos y distintos, escrituras, recuperaciones, retiros justificados y reservas. Investigar toda reducción anormal de respaldos, no ocultarla mediante totales agregados. Un aumento de comentarios frente a V4 es esperable cuando se recuperan respaldos legítimos, pero no impongas artificialmente el total V3. Separar cantidades de consultas, casos, acciones de cláusula y filas. No declarar éxito si el conteo es correcto pero el significado del comentario no lo es.

## 10. Publicación por iteración, GitHub y Drive

**Regla permanente nueva:** cada iteración que se entrega a revisión/auditoría debe contar con una carpeta independiente de resultados en Drive. No sobrescribir los productos de una iteración que se está revisando o ya fue auditada. La regla aplica a H2.1, H2.2, H2.3 y los siguientes desarrollos, sin alterar retroactivamente los históricos aprobados. GitHub mantiene el código, pruebas, decisiones, manifiestos y entregables versionados; Drive conserva los productos operativos y antecedentes autorizados. OneDrive refleja los archivos de GitHub mediante el actualizador existente; no requiere modificar ese script.

### 10.1. Carpeta nueva de V5 (obligatorio)

Dentro de `resultados/desarrollo/` (carpeta operativa conocida ID `103ImIYiBVGhmxXtwAS2HUzCPfizWyUZY`) localizar `Hito 2.1 Comunas` ID `1IuyBDuw3SSX9o-1Q3A-SS09QTldZiHRI`. Crear carpetas separadas de iteración; no reutilizar los IDs de archivos anteriores para la V5:

```
resultados/desarrollo/
└── Hito 2.1 Comunas/
    ├── V3/     # instantánea recuperada del corte 65c38f7
    ├── V4/     # instantánea de ce19b175, con su evidencia
    └── V5/     # nueva entrega, IDs propios
```

La carpeta V5 debe ser visible y contener los cuatro libros operativos, informe de resultados, paquete técnico/manifiesto según el protocolo, y sólo las dependencias de navegación necesarias. Usar nombres inequívocos y rutas coherentes. Antes de publicar, preservar los archivos V4 en su ubicación existente; no borrar ni mover los originales de Drive si eso rompe enlaces operativos. Conservar una instantánea en V4 de los binarios exactos de Git/Drive con sus hashes; si existe una divergencia o un aporte humano posterior, conservarlo y documentar su diferencia. Recuperar V3 desde el commit fijado y sus manifiestos, cotejar los binarios y copiar a V3 sin sobrescribir nada; si algún archivo histórico no puede recuperarse, registrar con precisión cuál y por qué. Si no resulta seguro mover las ubicaciones existentes, dejar la carpeta antigua intacta y enlazar sus instantáneas desde la documentación. **No condicionar la creación de la nueva carpeta V5 a que sea posible recuperar absolutamente todo el histórico.**

Antes de escribir, comprobar permisos, ubicaciones e IDs. Conservar las referencias históricas en los manifiestos originales; añadir un registro de recuperación con nuevas ubicaciones, versión, ID y hash, sin reescribir el pasado como si los archivos hubieran estado siempre allí. Fijar los hashes de V5 una vez terminada su publicación. No emplear el mismo ID Drive para V4 y V5 ni afirmar que una carpeta nueva existe si no se creó y verificó realmente.

### 10.2. Publicación en desarrollo

Publicar los archivos operativos, código, pruebas, documentación y evidencia de V5 en `desarrollo`, en las rutas correspondientes del proyecto (usar convención existente; preservar el histórico por commit y dejar inequívoca la ruta del corte vigente en README, ESTADO y manifiesto). Transferir únicamente los archivos nuevos o modificados y conservar los históricos. Todos los productos operativos deben quedar disponibles en GitHub y Drive, salvo excepción autorizada expresamente por tamaño/naturaleza. La regularización H1 permanece conservada. No usar una excepción genérica para excluir 02A o 03.

Verificar por descarga y SHA-256 la paridad de los productos operativos finales entre GitHub y la nueva carpeta Drive; cotejar también valores, fórmulas, navegación y nombres. No usar hashes de copias locales anteriores como prueba de publicación. Si se observa reserialización o divergencia, conciliar/preservar y declarar el estado real; una excepción requiere justificación y autorización, no se da por aprobada automáticamente. Comprobar concurrencia y SHA de las ramas antes/después. La publicación en desarrollo no equivale a autorización de merge. No publicar como aprobado ni modificar `main`.

## 11. Documentación permanente y continuidad obligatoria

Registrar la regla transversal de no confundir observación administrativa y respaldo técnico, los diez tratamientos vigentes, la semántica H/E/C, el alcance y la diferencia entre aplicación, ratificación y cierre. Actualizar `REGLAS.md`, el documento detallado de Comunas, las pruebas y ejemplos que quedaron reemplazados. Crear una especificación versionada V5 o actualizar el índice de reglas con referencia inequívoca; conservar V3/V4 como históricos, marcando sus instrucciones contradictorias como reemplazadas. No dejar dos criterios incompatibles como vigentes. Registrar las decisiones expresas en `DECISIONES.md` (incluyendo que CO-03/04 deben conservar explicación, AV sólo admite ID CO real y carpeta por iteración); incorporar el protocolo de publicación por iteración en `AGENTS.md`, README y DATOS según corresponda. Mantener `ESTADO.md` coherente con el resultado real.

**Actualizar `docs/CONTINUIDAD_NEGOCIO_25F.md` durante el desarrollo, en cada cambio material y antes de la entrega.** No esperar al final de un chat, no crear un segundo continuidad.md y no reducir el contenido existente a un resumen. Preservar el conocimiento de negocio, ejemplos, motivos, historia de decisiones y evidencias. Al inicio debe quedar un punto de reanudación que permita a otra IA o integrante del equipo retomar sin este chat:

- Corte H1 aprobado y corte V4 auditado, referencias verificadas, versión V5 y cambios concurrentes.
- Qué quedó reemplazado de V4, qué se mantuvo y qué se aplicó en 02A; el porqué de conservar los respaldos CO-03/04 y de no introducir claves artificiales en AV.
- Resultados, fuentes, hashes, ruta del código, pruebas, manifiesto, carpeta nueva de Drive y antecedentes históricos reconstruidos; diferencias de publicación y navegación si existen.
- Estado de las reservas, manuales, propuestas de altas, cobertura y consultas. Diferenciar aprobado conceptualmente, implementado, verificado, publicado, aplicado en desarrollo y cierre operativo verificado.
- Última acción comprobada, limitaciones, siguiente paso autorizado: auditoría independiente de la candidata V5. H2.2, H2.3, exportación al motor y recálculo quedan fuera del encargo.

Registrar bitácora incremental. Persistir y verificar que el documento quedó guardado/publicado, no sólo redactado en la respuesta. Mantener el protocolo vigente; si no se puede persistir una parte, indicar el impedimento y entregar texto recuperable. No inventar aprobaciones ni atribuciones de incidentes.

## 12. Entrega final y condiciones de cierre del encargo

Entrega un informe ejecutivo concreto, con vínculos directos a los cuatro libros en la **nueva carpeta V5 de Google Drive** y a sus correspondientes archivos en GitHub desarrollo. Identifica el SHA de implementación y el SHA publicado, el manifiesto y el estado real de `main`. Entrega la matriz de cumplimiento de §9, el resumen de resultados por Dx./casuística, ejemplos H1/V3/V4/V5, inventario de recuperaciones y retiros, AV legítimos/excepciones, estados de las 180 gestiones revisadas, 37 históricos y 39 vínculos G3-A, casos pendientes, resultados de pruebas realmente ejecutadas y limitaciones. Adjunta evidencia suficiente para reproducir el resultado de cada control.

Explicitar dónde quedan `V3`, `V4` y `V5` en Drive y cómo se recuperan sus versiones en Git. Si el flujo habitual de Excel/Drive no pudo verificarse, indicar esta limitación; no atribuir el incidente del maestro a ninguna herramienta o persona sin evidencia. Informar qué no se ejecutó y por qué. Los archivos deben permitir al usuario revisar sin abrir múltiples libros auxiliares: 02A y G del maestro son los centros de revisión; catálogo y evidencia dan soporte.

El resultado esperado de la V5 no es un récord de NO APLICA ni un resultado sin reservas por construcción. Es **un comentario necesario, claro y fiel a la declaración, aplicado en su clave correcta, con el ID Comuna auténtico cuando existe, con su acción explicada en G y con un historial recuperable**. No declarar H2.1 aprobado o listo para merge mientras haya hallazgos bloqueantes. Si se encuentra un impedimento, completar el trabajo independiente que sea posible, delimitar la reserva y conservarla visible. No sustituir una decisión de ingeniería pendiente por una solución inventada.

**Termina con la candidata publicada en `desarrollo` para auditoría independiente. Cero altas efectivas, cero exportaciones/aplicaciones al motor oficial, cero cierres operativos atribuidos a esta ejecución y EnS corregida NO CALCULADO. No fusionar a `main`.**
