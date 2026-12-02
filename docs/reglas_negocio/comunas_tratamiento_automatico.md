# Encargo Codex — Hito 2.1 Comunas | V3 definitiva | implementación y ejecución en desarrollo

> Corte histórico. Para nuevas ejecuciones de Comunas rige [V5](comunas_post_auditoria_v5.md). Consultar sus decisiones sobre CO-03, CO-04, reservas y AV antes de reproducir una variante.


> **Corte histórico V3.** En la candidata corregida rige [V4](comunas_post_auditoria_v4.md). Sustituye la redacción y sobrantes de §7.3 y §7.4, la ratificación sin mejora de §8.1, la cláusula referencial de §8.4 y la conservación previa de sobrantes de §8.5 y §12.2. También sustituye las partes incompatibles del contrato de productos, AV, maestro y consultas del apartado 0. La especificación V3 íntegra del corte auditado se conserva en Git en `65c38f7`.

**Encargo consolidado al 1 de diciembre de 2026.** Sustituye V1 y V2 del encargo H2.1. Es autocontenido: ejecutar esta versión, sin depender de recuperar el chat. Los acuerdos de trazabilidad en 02A y de catálogo en 03 se incorporan al contrato de entrega; las reglas funcionales, ejemplos y excepciones de los apartados 1–20 permanecen vigentes. En caso de conflicto sobre productos, estructura o estados, prevalece el apartado 0 de esta V3. No confundir este número de versión del encargo con una versión ya implementada de H2.1.

## 0. Contrato de entrega y arquitectura (obligatorio)

**Propósito:** ejecutar la automatización de Comunas sobre la línea base aprobada H1 V8.2.1, para que el usuario pueda revisar resultados directamente. El documento es autocontenido y conserva las casuísticas, condiciones, ejemplos y pruebas del encargo funcional previo. El cambio acordado es simplificar los productos operativos, no eliminar reglas ni evidencia.

### 0.1. Dos productos específicos y un libro transversal actualizado

| Archivo | Resultado exigido |
|---|---|
| `02A BD Consolidado de trabajo.xlsx` | Copia de desarrollo del libro existente con las modificaciones automáticas acreditadas de Comunas efectivamente escritas en su campo de comentarios y exactamente cuatro columnas auxiliares de trazabilidad CO, según 0.6. Mantener los demás campos y funcionalidades intactos. No generar otra base candidata o ligera como producto operativo. |
| `Libro de nuevas consultas de Comunas.xlsx` | Exactamente dos hojas: `Comunas habituales` y `Consultas de comunas`. |
| `03 Libro maestro de gestión.xlsx` | Actualización del maestro transversal existente: resultado automático detallado en las columnas existentes y una única hoja adicional `Casuísticas CO`, según 0.7. No añadir columnas al maestro. No cuenta como nuevo subproducto de Comunas. |

No generar nuevos libros operativos por casuística, inventario, tipo de diferencia, distribuidora, validación, manuales o plan. Los datos y controles necesarios para auditarlos se guardan como evidencia técnica (preferir formatos estructurados y un informe breve; agrupar en el paquete técnico o rutas ya utilizadas). Conservar evidencia completa y accesible. No eliminar productos históricos de H1.

### 0.2. Libro de nuevas consultas (dos hojas y nada más)

**Hoja `Comunas habituales`:** base de alimentadores y sus comunas habituales, conservando el universo válido del maestro anterior, incorporando listados acreditados y preservando versiones históricas/actuales y procedencia. Recuperar estructura, claves, homologaciones y granularidad del maestro vigente; no reconstruir H desde G3 ni inferir vigencia 25-F desde una cobertura actual. Incluir identificación de Dx., S/E, barra/paño y alimentador, cobertura H, vigencia/temporalidad, fuente y vínculo con consulta en la forma adecuada al maestro. Una ficha válida no requiere multiplicar filas por C25. No imponer arbitrariamente una nueva granularidad. Dejar reservas identificadas, no rellenarlas con inferencias.

**Hoja `Consultas de comunas`:** reunir en una sola tabla, con el formato de consulta original (campos, orden, identificación, precarga, selectores, validaciones, estilo e instrucciones pertinentes), todas las consultas de comunas que requieran pronunciamiento: faltantes, sobrantes, nuevas inconsistencias y pendientes históricas que corresponda mantener. No separar por clase ni por empresa. Si hay que distinguir tipo, vigencia o procedencia, reutilizar el campo pertinente del formato o conservar el detalle en evidencia técnica enlazada; no crear tres formularios ni una tercera hoja. No reconsultar diferencias respaldadas, ni reemitir G2 cerradas metodológicamente; conservar en evidencia el inventario completo y el motivo de no consultar. Conservar la clave de consulta pendiente equivalente y no generar una segunda; asignar claves nuevas determinísticas sólo a nuevos borradores. No confundir borrador con envío ni sumar al universo histórico. Si la pregunta exige confirmación temporal, incluirla. No colocar las nuevas observaciones pendientes de G1 en comentarios de 02A. Si el diseño original usa hojas auxiliares de configuración, adaptar sus validaciones a las dos hojas sin perder funcionalidad; si no es factible, informar la limitación concreta y no crear hojas extra sin autorización.

### 0.3. Escrituras en 02A y registro en 03

- Partir del 02A V8.2.1 aprobado (Drive ID `1tzOolif844xWgkZr-Ve80MivJfJBPIjb`, SHA-256 `ba0ef974280ee33454a78fa155a83cbb6a9ccb8b6d6b45da4866d86755d88d26`) y del 03 aprobado (ID `1Mj4wiGIPhCjZ2mtZ88FbTbdsVUmGo9lG`, SHA-256 `444b2d138057486308f9d53cb2b2e81ba73e2cc6129bdc314c7d1519fbe96c52`), o del corte común de desarrollo posterior efectivamente autorizado, cuya relación con H1 debe acreditarse. Para el maestro aplicar previamente la conciliación de 0.5: la copia actual de Drive no se presume idéntica a la de cierre. No tocar los originales. La copia resultante será la 02A común de desarrollo para la siguiente etapa. Leer el diccionario real, ubicar el campo `COMENTARIOS DISTRIBUIDORA SOBRE INCONSISTENCIA DE COMUNAS` y verificar el mapeo C25 con 02 y el canon. AO/BO son referencias históricas, no posiciones fijas.
- Elaborar el plan determinístico por C25/campo; componer todas las cláusulas compatibles en una sola escritura, registrar antes/después, literal, fuente, tratamiento y estados, incluidos retiros G2. Aplicar únicamente escrituras acreditadas a la copia 02A. Ratificar sin escritura si procede. Mantener reservas, manuales e insuficientes sin cambio indebido. No alterar identidad eléctrica, consumos, magnitudes, filas, horas, fórmulas, estructura/funcionalidad ni otros comentarios, salvo la extensión auxiliar explícitamente autorizada en 0.6. Comparar celda a celda y estructuralmente con el original, reconciliando las diferencias de los campos preexistentes con el plan y, por separado, las cuatro columnas de trazabilidad con la evidencia de ejecución. Verificar que la repetición no produzca nuevas escrituras, consultas o IDs. No inferir un efecto EnS de valores almacenados; el recálculo nativo y la exportación al motor oficial no se autorizan por este encargo.
- Aprovechar la arquitectura común de `hito1/exportacion_v7.py` y validadores; no crear un segundo exportador paralelo ni fabricar aprobaciones. Comprobar cómo se expresan las acciones G2 sin DXQ emitido: emplear identificadores históricos/DXI, cláusula, fuente y destino legítimos, preservando el control de evidencia. Si el contrato vigente requiere DXQ o no admite el nuevo esquema, documentar la incompatibilidad, mantener compatibilidad histórica y preparar el ajuste acotado y su prueba; no inventar DXQ ni debilitar aprobaciones. El plan de ensayo de 02A no es un plan de exportación operativa autorizado.
- En el `03 Libro maestro de gestión.xlsx` registrar para todo el universo CO el resultado efectivamente obtenido: tratado con escritura en candidata, ratificado sin escritura, tratado parcialmente, reserva, Manual, Insuficiente, pendiente de recepción, según corresponda, distinguiendo recepción y validación, aplicación oficial y cierre verificado. Enlazar las nuevas consultas y evidencia de la escritura o decisión; conservar la identidad DXI/DXQ/DXR/C25 y navegación. Mantener las 2.145 DXI y los demás ejes sin reclasificaciones por este trabajo, incluyendo subíndices AL. Reutilizar las columnas existentes, sin agregar, renombrar ni reordenar columnas. La única hoja adicional autorizada es `Casuísticas CO`, según 0.7. Registrar el resultado detallado en `Resultado automático`, según 0.8. Un padre con alcance pendiente no se declara íntegramente cerrado. Un tratamiento en copia puede estar ejecutado y verificado estructuralmente sin estar aprobado/aplicado al motor.
- Verificar hipervínculos en el 03 tras publicación. Evitar `about:blank`, conservar destinos hacia 01 y evidencia; si se requiere descargar libros juntos para navegación, documentar los requisitos de ubicación sin duplicar 01 como producto nuevo.

### 0.4. Condiciones de aceptación adicionales

La ejecución debe demostrar: (a) un delta real desde V8.2.1; (b) cambios en 02A exactamente iguales a las escrituras elegibles del plan; (c) ratificaciones y reservas sin escrituras falsas; (d) las dos hojas del libro con reconciliación del maestro H y las gestiones necesarias; (e) ningún caso pendiente ni consulta duplicada ocultos en el maestro; (f) integridad de otros ejes y fórmulas; (g) pruebas semánticas positivas/negativas, idempotencia y regresión del H1, con conteos y omisiones explícitas; (h) continuidad actualizada y resultados publicados en desarrollo. Si un control no cumple, corregir o identificar concretamente el bloqueo y no declarar conformidad. Añadir a estos controles los de trazabilidad de 02A, catálogo y resultado automático de 03 de 0.6–0.9. No se pide fusionar a main en esta ejecución.


### 0.5. Pendiente transversal de publicación H1 V8.2.1 (regularización separada)

El usuario solicita incorporar a este encargo la regularización de la publicación del Hito 1, sin reabrir su diagnóstico ni confundirla con la automatización de Comunas. La constatación del 1 de diciembre de 2026 mostró 11 productos en Drive y sólo cinco en `resultados/hito1-v8-2-1/` de GitHub (mismos cinco en main y desarrollo). El objetivo es que las copias de consulta corporativas de OneDrive, que extraen exclusivamente archivos versionados en Git, puedan mostrar los resultados completos. OneDrive no es fuente de entrada, no se modifica desde este encargo y no se sincroniza de vuelta a GitHub.

**Realizar primero un control acotado y preparar la regularización en desarrollo**, con un commit diferenciado del H2.1; si existe un trabajo concurrente, preservarlo. Registrar este pendiente al iniciar en ESTADO y CONTINUIDAD, e informar por separado su avance. No fusionar a main ni escribir sobre los archivos aprobados de Drive en esta ejecución. La regularización podrá consolidarse posteriormente con autorización expresa, de forma separable del H2.1. El H1 permanece cerrado metodológicamente.

1. Recuperar `manifiestos/hito1-v8-2-1.json` desde el corte aprobado, comprobar el estado actual de ambas ramas y comparar inventario real de Drive aprobado con GitHub, por ruta y SHA-256 (no sólo tamaño). Los seis productos faltantes observados, que deben incorporarse conservando sus rutas relativas bajo `resultados/hito1-v8-2-1/`, son:

   | Ruta relativa | SHA-256 de cierre |
   |---|---|
   | `02 Base de cálculo identificada.xlsx` | `d3af050b85218714791de7a5cebf03e46814c6eecc8232f68ee25be75b9d2e8b` |
   | `02A BD Consolidado de trabajo.xlsx` | `ba0ef974280ee33454a78fa155a83cbb6a9ccb8b6d6b45da4866d86755d88d26` |
   | `05 Análisis de sensibilidad mecanismos.xlsx` | `9a8e54706cf703b139b9818cc3ea7f3e466ac71f19ace39bc3412881483fc4d6` |
   | `Antecedentes comunas/01 Listado habitual consolidado.xlsx` | `c91f97c15918ec2a012d1b0e6bc13b2f1490b458a0a6e68ba63932bb686bfb2a` |
   | `Antecedentes comunas/02 Nuevas inconsistencias de comunas.xlsx` | `ddb121bb5ceee193576f4602e31d3e44a3cb7143ba310785210a3bf8f7eb4f5e` |
   | `Antecedentes comunas/03 Diferencias sobrantes históricas.xlsx` | `a16fd26603bb2b5acb25faa548adafb6e5a490b5b535e8043341791e155b8eb8` |

   Usar los IDs y ubicaciones exactas del manifiesto, no archivos homónimos de otro corte. Los seis suman 9.227.576 bytes. Si un archivo ya fue incorporado y su hash coincide, no duplicarlo. Si la copia vigente difiere, preservar y documentar ambas, recuperar el binario histórico exacto de fuentes verificadas si está disponible y no sustituir una versión aprobada por otra no acreditada.
2. Conciliar específicamente `03 Libro maestro de gestión.xlsx`: el manifiesto y GitHub registraban 165.498 bytes y SHA-256 `444b2d138057486308f9d53cb2b2e81ba73e2cc6129bdc314c7d1519fbe96c52`; la consulta posterior al Drive aprobado (ID `1Mj4wiGIPhCjZ2mtZ88FbTbdsVUmGo9lG`) mostró 191.015 bytes y modificación `2026-12-01T20:36:17.152Z`. Es una divergencia detectada, no una causa demostrada. Descargar y preservar la copia divergente; cotejar con el binario de cierre fijado por hash, incluyendo valores, fórmulas, comentarios/notas, hojas, estructura, relaciones OOXML e hipervínculos, distinguiendo ediciones humanas de variaciones de serialización/navegación. No atribuir el cambio a una persona o plataforma sin evidencia. Verificar si reapareció `about:blank`; recuperar navegación en una copia de desarrollo y comprobarla después de publicar. Si hay aportes humanos legítimos, preservarlos íntegramente, identificar alcance y no incorporarlos como decisiones aprobadas sin respaldo. Si su conciliación requiere decisión del usuario, mantener ambas versiones y dejar reserva explícita; no avanzar en una escritura del maestro que pudiera perder esos aportes. Utilizar la referencia histórica verificada para controles H1 y una copia de desarrollo conciliada para H2.1 cuando sea seguro; si no, continuar sólo las partes independientes y declarar el bloqueo. No reemplazar silenciosamente el maestro aprobado en Drive.
3. Registrar la regularización en un manifiesto complementario o registro versionado enlazado al manifiesto original, conservando las huellas y la evidencia histórica del cierre. Incluir 11 rutas, hashes, IDs de Drive, rutas Git, resultado de cotejo y estado de la divergencia del maestro. Verificar los binarios versionados (incluido readback remoto por mecanismo disponible) y publicar en desarrollo los seis faltantes que se hayan acreditado. No regenerar datos históricos para hacerlos coincidir. No declarar paridad de main hasta que exista merge autorizado; no declarar paridad con Drive si existe una divergencia no resuelta. No es un cuarto producto operativo de H2.1.
4. Actualizar `AGENTS.md`, `DECISIONES.md`, `DATOS.md`, `ESTADO.md` y `docs/CONTINUIDAD_NEGOCIO_25F.md` según sus funciones: regla permanente de publicación completa de los **resultados operativos de cada hito** tanto en GitHub privado como en Drive, incluyendo 02A, 03 y el libro de gestión específico; publicar los resultados nuevos o modificados de H2.1 en desarrollo, preservar históricos y no duplicar indiscriminadamente fuentes ni productos intermedios. En cada cierre, conciliar el inventario de resultados vigentes y las huellas de ambas plataformas y llevar los cambios aprobados a main sólo con autorización. Excepciones por tamaño, naturaleza, restricciones corporativas o permisos deben individualizarse, justificarse y someterse a aprobación explícita, con ubicación e ID/hash y limitación de portabilidad documentados; no excluir resultados por criterio unilateral ni subir datos no autorizados. No extender la regla a todos los insumos pesados del motor ni crear una nueva infraestructura de sincronización. El script local Git → OneDrive ya existente no requiere cambios.
5. En la entrega final informar separadamente: faltantes incorporados (esperado seis si el corte sigue igual), inventario 11/11 en desarrollo si procede, estado de main, resultado de conciliación del maestro y decisión pendiente, y prueba de que los tres archivos operativos H2.1 se encuentran publicados en desarrollo y Drive con las mismas huellas o excepción explícita. No realizar el merge de regularización ni de H2.1 en esta ejecución. Si no es posible verificar o preservar una fuente, no ocultar la brecha ni declarar completa la publicación.

### 0.6. Trazabilidad por C25 en la planilla ligera 02A (cuatro columnas, regla transversal)

**Decisión del usuario:** además de ejecutar los comentarios de Comunas en la copia de desarrollo de `02A BD Consolidado de trabajo.xlsx`, hoja `BD Consolidado`, incorporar cuatro columnas de gestión que permitan filtrar directamente cada registro por casuística, tratamiento, aplicación y valor anterior. Esto no autoriza nuevas columnas en el maestro 03.

La documentación de la ligera V6/V7 establece A:AU como campos originales del motor, AV:AZ como vínculos técnicos por eje y BA como C25. Verificar físicamente el esquema del corte V8.2.1 y conservar las posiciones, títulos, tipos y contenido de todos esos campos salvo las escrituras autorizadas del comentario de Comunas. Agregar **al final, después de BA** (BB:BE si se confirma que están libres y no existe una extensión posterior autorizada), en este orden:

| Posición esperada | Encabezado exacto | Contenido |
|---|---|---|
| BB | `Casuística CO` | Grupo y código de la casuística acreditada, o de la excepción concreta identificada, por ejemplo `G1 – CO-05` o `G3 – CO-06A`. |
| BC | `Tratamiento CO` | `Automático`, `Manual`, `Insuficiente` o `Pendiente`, según el curso correspondiente al alcance de ese C25. No confundir una reserva de preparación automática con una reclasificación Manual. |
| BD | `Aplicación CO` | Exclusivamente `APLICADO` o `NO APLICADO` para registros del eje. Semántica binaria definida abajo. |
| BE | `Valor anterior CO` | Valor original íntegro del comentario de Comunas en la línea base del tratamiento, sin abreviar, normalizar ni sustituir por una explicación. |

No crear columna de valor posterior, comentario vigente ni equivalente: el valor vigente ya está en el campo original (AO en el esquema histórico de la ligera, a comprobar por diccionario). No crear otras columnas auxiliares, hojas de trazabilidad o libros operativos. Si la ubicación esperada no está libre, no desplazar campos existentes ni sobrescribir datos: verificar si ya existen las cuatro columnas; en caso de colisión real, reservar la operación afectada y documentar el conflicto para decisión. Extender de forma controlada el rango del filtro/tabla para que las cuatro columnas se ordenen y filtren junto con su C25; conservar formatos, nombres de tablas, validaciones, fórmulas, referencias y hojas de soporte. Mantener los valores como literales, sin interpretar comentarios como fórmulas. El contrato de compatibilidad y los validadores deberán aceptar exclusivamente esta extensión autorizada en el nuevo corte, preservando el comportamiento de los cortes anteriores y rechazando modificaciones ajenas. Estas columnas son metadatos de gestión, no campos del motor: nunca exportarlas a la planilla oficial.

**Semántica vinculante de `Aplicación CO`:**

- `APLICADO`: se materializó al menos una modificación efectiva del comentario CO en ese C25 de la copia de desarrollo, acreditada por el registro antes/después y el plan ejecutado. No significa aprobación de ingeniería, exportación al motor oficial ni cierre auditado.
- `NO APLICADO`: no existe una modificación efectiva materializada por el tratamiento CO en ese C25. Incluye ratificación exitosa sin escritura, observación ya ausente, Manual, Insuficiente, Pendiente o reserva sin escritura. No usar valores como «Ratificado», «Parcialmente aplicado», «En revisión» o «NO APLICA» en esta columna. El motivo va en el resultado del maestro y la evidencia, no en un tercer estado.
- Si el registro no presenta una inconsistencia o alcance CO acreditado, las cuatro celdas quedan realmente vacías. No rellenar con NO APLICA ni propagar una clasificación a filas que son sólo contexto, candidatas descartadas o de otro eje. Incorporar destinos G2 acreditados aunque no exista DXQ emitido, mediante la identidad histórica legítima.
- Cuando un C25 reúna varias casuísticas, registrar todos los códigos pertinentes, en orden estable, sin ocultar las pendientes. Usar los valores de tratamiento acordados; si coexisten cursos distintos, mostrar los correspondientes separados por ` | ` en el mismo orden de los códigos, conservando la asociación exacta por alcance en evidencia. No inventar una quinta categoría ni modificar las clasificaciones originales para simplificar una celda. `Aplicación CO` sigue siendo binaria: si hubo alguna escritura real, APLICADO; si no, NO APLICADO. La coexistencia de una acción aplicada y una reserva no supone cierre completo. Este es un criterio de presentación por C25, no una nueva clasificación de DXI/DXQ.
- Registrar el comentario anterior exacto también en los C25 de alcance CO que no cambian, incluida la ratificación. Conservar los vacíos reales y literales como NO APLICA tal como existen; si el original era vacío, el respaldo permanece vacío y la evidencia estructurada acredita que se capturó. No confundir ausencia de respaldo con valor anterior vacío. El valor anterior se fija antes de la primera intervención y **no se reemplaza por el comentario ya corregido al reejecutar**. En una segunda ejecución idempotente sobre la misma copia conservar APLICADO cuando la modificación previa se mantiene materializada y acreditada, aunque esa pasada no produzca otra escritura; contabilizar cero escrituras nuevas en la pasada. Mantener historia por ejecución y valores intermedios en evidencia técnica, sin añadir columnas. Si cambia una fuente o se revierte una intervención, no heredar indicadores sin verificar el estado vigente; registrar y conciliar el cambio.

Ejemplos ilustrativos (no resultados ni cantidades precargadas):

| Casuística CO | Tratamiento CO | Aplicación CO | Valor anterior CO |
|---|---|---|---|
| G1 – CO-01 | Automático | APLICADO | Comentario CEN: Falta listado habitual de comunas. |
| G3 – CO-06B | Automático | APLICADO | NO APLICA |
| G3 – CO-06A | Automático | NO APLICADO | Respaldo topológico existente (en la entrega: literal íntegro). |
| G2 – CO-09 | Automático | APLICADO | Observación de comuna sobrante y respaldo coexistente (literal íntegro). |
| G3-C | Manual | NO APLICADO | Comentario original íntegro. |

La asociación regla → DXI/DXQ o antecedente G2 → C25 → antes/después → resultado de escritura debe provenir de la ejecución real. No copiar automáticamente una clasificación de padre a todos los registros. No marcar APLICADO sólo porque existe un plan, una preparación, un listado habitual actualizado, un caso ratificado o una consulta adicional. Auditar la coherencia de la columna binaria con las escrituras materiales y distinguir cantidad de C25 únicos aplicados de número de acciones por cláusula, nuevas escrituras de la pasada y cierres verificados. Para H2.2/H2.3 documentar el mismo patrón por eje (sin crear sus columnas en esta ejecución).

### 0.7. Hoja de referencia metodológica `Casuísticas CO` en el maestro 03

**Única excepción al principio de no modificar la estructura del maestro:** agregar una sola hoja de referencia, `Casuísticas CO`, manteniendo intactas las hojas, orden relativo, columnas y funcionalidad de las hojas preexistentes. Si ya existe por una implementación autorizada, actualizarla en lugar de duplicarla. No crear hojas vacías de Mecanismos o Alimentadores; incorporar su catálogo cuando se desarrollen H2.2 y H2.3. Registrar esta convención en el protocolo de trabajo como diseño transversal. Mantener el estilo y la navegación del maestro.

La hoja será un índice legible de las reglas aplicadas, no un nuevo formulario de ingeniería. Usar la siguiente correspondencia de códigos, consistente con el catálogo funcional del apartado 6 y con los textos de 02A y `Resultado automático` del maestro:

| Código visible | Grupo | Casuística | Acción principal | Ejemplo de referencia |
|---|---|---|---|---|
| CO-01 | G1 | Listado habitual sin diferencias | Incorporar H y retirar G1. | INDUSTRIAL |
| CO-02 | G1 | Adición habitual mediante comentario | Incorporar H y respaldos acreditados. | CAMILA |
| CO-03 | G1 | Exclusión habitual mediante comentario | Diferenciar cobertura y afectación excepcional. | CENTENARIO |
| CO-04 | G1 | Diferenciación habitual/evento | Separar H/E y tratar diferencias acreditadas. | W MARTINEZ |
| CO-05 | G1 | Listado válido con diferencias no respaldadas | Resolver G1 y gestionar lo pendiente fuera de 02A. | SELVA OSCURA |
| CO-06A | G3 | Respaldo equivalente existente | Ratificar sin escritura. | ALAMOS |
| CO-06B | G3 | Respaldo inexistente | Incorporar respaldo preservando otras cláusulas. | FLOR DEL LLANO |
| CO-07 | G3 | Transferencias previas | Sustituir respaldo genérico por específico. | DIEGO PORTALES |
| CO-08 | G3 | Declaración referencial/desactualizada | Explicar diferencia histórica. | MALLERMO |
| CO-09 | G2 | Sobrantes históricos | Inventariar y retirar sólo observación acreditada. | CRUCERO |

Agregar a cada entrada una explicación breve de condiciones y exclusiones, referencia al apartado/regla versionada y ejemplo real identificable por ID común/DXQ/C25 cuando corresponda. Los ejemplos son referencias, no prueba de aplicación a toda variante. Conservar el sentido y las condiciones completas de los apartados 4–13; este índice no los reemplaza. Los códigos CO-06A/CO-06B corresponden a 06-A/06-B del catálogo original. No confundir estos códigos de regla con los identificadores de fichas CO-xxx: conservar todos los IDs existentes, rotular el código como casuística y no usarlo como identificador de consulta.

En la misma hoja, sección diferenciada de reglas de correspondencia G3-A, G2-A y G2-B, y excepciones G1-A, G1-B, G1-C, G3-B y G3-C (Manual, Insuficiente o seguimiento según decisión). No contabilizarlas como tratamientos automáticos adicionales. Distinguir explícitamente G3-A de la casuística CO-06A: una es una regla de acreditación de destinos, la otra es una acción de contenido. Registrar otras reservas acreditadas como tales, sin inventar reglas.

En la misma hoja, resumen cuantitativo real por casuística: consultas tratadas, C25 modificados, C25 ratificados sin escritura, reservas y nuevas consultas. Separar G2 histórico (DXI/diferencias, sin DXQ inventados) de consultas emitidas; usar denominadores declarados, diferenciar unidades de reserva y contar borradores nuevos aparte. Indicar si un C25 o DXQ pertenece a varias casuísticas: el total de únicos no es necesariamente la suma de filas. Calcular totales deduplicados y conciliar con 02A, 03, libro de consultas y evidencia. No precargar valores históricos como resultados actuales. Mantener índice compacto, legible, con enlaces de referencia o IDs que permitan localizar ejemplos sin perder las funcionalidades ya existentes. No añadir más hojas de resumen, inventario o manuales.

### 0.8. Contenido del campo existente `Resultado automático` del maestro 03

El resultado debe ser suficientemente descriptivo para revisión rápida por un ingeniero, sin abrir otros productos para entender el motivo principal. No agregar columnas al maestro. Reutilizar `Tratamiento`, `Estado` y `Resultado automático` de las hojas existentes según sus semánticas reales. Mantener `Resultado manual`, `Responsable`, `Revisor`, `Revisión cruzada` y `Auditoría` sin alterar aportes humanos ni marcar cierres por el automatismo. Conservar las 2.145 DXI, subíndices AL y filas de otros ejes; no modificar sus resultados. Verificar la estructura y estados ya implementados antes de usar cualquier literal nuevo; no rediseñar el flujo de estados.

Generar el texto a partir de los datos y escrituras reales, agrupado por tratamiento en la misma celda. Usar redacción concreta, autocontenida, concisa pero suficientemente informativa. Incluir, según corresponda:

1. Grupo y código de casuística (`G1 – CO-05`, `G3 – CO-06B`, etc.) y regla de correspondencia especial si aplica.
2. Comunas involucradas y fundamento verificable: qué declaró la Dx., qué se observó en cálculo, o qué criterio metodológico G2 se aplicó. No atribuir a la empresa información que provenga sólo del cálculo.
3. Acción ejecutada: listado incorporado, observación retirada, NO APLICA si procede, respaldo incorporado/sustituido, ratificación literal sin escritura o preservación por reserva. Explicar qué se corrigió, no sólo decir «procesado».
4. Cantidad real de C25 únicos modificados y de C25 ratificados sin escritura, con IDs cuando ayuden a revisar. Identificar destinos reservados y razón específica. Si hay acciones concurrentes en el mismo C25, balance deduplicado y evidencia por cláusula; no contar una escritura compuesta como dos celdas modificadas.
5. Consultas adicionales y sus IDs reales de borrador o consulta pendiente reutilizada, nuevas diferencias no respaldadas, gestiones manuales y lo que se preservó. Si no existe acción automática, explicarlo sin precargar conclusión de ingeniería ni afirmar que se aplicó una corrección.

Ejemplos de redacción, únicamente ilustrativos; sustituir las cantidades, IDs y hechos por resultados acreditados al ejecutar:

- INDUSTRIAL: `G1 – CO-01: Listado habitual CURICÓ y ROMERAL incorporado. Se retira la observación G1 y se establece NO APLICA en [N] C25, al no quedar otras cláusulas. Sin diferencias adicionales.`
- SELVA OSCURA: `G1 – CO-05: Listado habitual de cinco comunas incorporado; se retira la observación G1 en [N] registros. PERQUENCO no está respaldada; se prepara/reutiliza consulta [ID]. Se preservan consumos.`
- ALAMOS: `G3 – CO-06A: Se ratifica el respaldo topológico existente por IQUIQUE en [N] registros, sin escritura. Se conserva literalmente el comentario.`
- FLOR DEL LLANO: `G3 – CO-06B: Se incorpora respaldo topológico por MAULE en [N] C25 que tenían NO APLICA. [IDs comprobados].`
- DIEGO PORTALES: `G3 – CO-07: Se sustituye la causal genérica por transferencias previas para CODEGUA y GRANEROS; [N] C25 modificados.`
- ALEMANIA, si se acreditan ambos alcances: `G3 – CO-08 (G3-A): [respaldo por LA SERENA].` Salto de línea. `G2 – CO-09 (G2-A): [retiro de TEMUCO].` Salto de línea. `Balance: [N] C25 únicos modificados, [N] ratificados sin escritura y [N] reservados; [pendientes].`
- MAITENES: `G3-C – Manual: Afectación PUCHUNCAVÍ informada; requiere decisión de ingeniería sobre incorporación, rectificación o apertura y riesgo de duplicar potencia. Sin escritura automática; antecedentes [referencia].`

No trasladar los marcadores de ejemplo al resultado final. Para un caso con varias casuísticas, usar saltos de línea en la misma celda y balance de conjunto, evitando que se pierda la lectura por truncamiento. Ajustar el texto y, sólo si necesario para legibilidad, la altura de fila sin rediseñar la hoja. Conservar formato, protección y edición humana existentes. El estado de avance debe ser coherente con el alcance: una G1 tratada puede originar una nueva gestión sin quedar indebidamente pendiente por falta de listado; una ratificación exitosa no es escritura; una reserva de un alcance impide declarar cerrado el padre íntegro. No afirmar que el motor oficial se ha actualizado. Mantener evidencia técnica accesible por referencias trazables desde el maestro, usando los enlaces/campos existentes sin romper la navegación original. No sobrescribir hipervínculos de 01 ni crear nuevas columnas para enlaces.

### 0.9. Matriz de controles adicionales de V3

| Control obligatorio | Criterio de aceptación |
|---|---|
| Escritura real en 02A | Reconciliación exacta de cada celda CO modificada con el plan y el valor anterior; no sólo preparación. |
| Integridad de 02A | A:BA conservado salvo campo CO autorizado y ajustes técnicos de rango imprescindibles; cuatro columnas finales únicamente, C25 únicos intactos, fórmulas/soportes/identidad preservados, sin otras escrituras. |
| Aplicación binaria | APLICADO si y sólo si hay modificación CO materializada acreditada en ese C25; NO APLICADO sin escritura; cuatro vacíos para fuera de alcance. |
| Casos mixtos y ratificaciones | Todos los códigos y cursos por alcance visibles; ratificación sin escritura permanece NO APLICADO salvo otra escritura legítima del mismo C25. No falsos cierres. |
| Reejecución | Sin nuevas escrituras, IDs, consultas, columnas ni hojas duplicadas en segunda pasada idéntica; se preservan valores anteriores y marcas de aplicación acreditadas. |
| Compatibilidad del exportador | Los metadatos CO no se exportan como datos del motor; probar validación de nuevo esquema y rechazo de campos no autorizados, preservando validación histórica. No exigir ni ejecutar exportación oficial. |
| Maestro 03 | Cero columnas nuevas; sólo `Casuísticas CO` añadida; resultados automáticos detallados y conciliados con 02A y evidencia; campos humanos, otros ejes y navegación preservados. |
| Catálogo | Diez reglas, variantes, excepciones y resumen cuantitativo verificable; códigos consistentes y totales únicos no duplicados. |
| Libro de consultas | Exactamente dos hojas; cobertura histórica y actual trazable; faltantes, sobrantes y nuevas diferencias pendientes en formato común, sin duplicados ni envío. |
| Publicación | H1 regularizado separadamente en desarrollo; tres archivos operativos H2.1 publicados en GitHub/Drive, con hashes cotejados; main intacto. |

Implementar pruebas explícitas para cada control, incluidos ejemplos con valor anterior vacío, NO APLICA literal, C25 con varias casuísticas y una reserva, ratificación, G2 sin DXQ, fila fuera de alcance, conflicto de edición y reejecución. Auditar tanto primera pasada sobre la referencia como repetición sobre la salida de desarrollo. Si algún control no cumple, corregir o identificar el bloqueo exacto; no declarar la entrega aprobada. Registrar el criterio y su evidencia en manifiesto y continuidad.

---

## Especificación funcional detallada

## 1. Objetivo, autorización y alcance de esta ejecución
Implementa y ejecuta el automatismo del eje Comunas del recálculo 25-F, correspondiente a H2.1. Este encargo autoriza trabajar y publicar exclusivamente en `desarrollo`, crear los resultados de ensayo y actualizar la documentación de trabajo. No autoriza fusionar a `main`, sobreescribir el corte aprobado H1, enviar consultas a las Dx., aplicar cambios al motor oficial ni declarar un cierre operativo que no haya sido verificado. La revisión independiente de los resultados y la autorización de consolidación H2.1 serán posteriores.

La arquitectura del Hito 2, acordada con el usuario, se divide en H2.1 Comunas, H2.2 Mecanismos de recuperación y H2.3 Alimentadores, con integración y verificación consolidada. Este encargo sólo implementa H2.1; no implementa los otros ejes ni resuelve las evaluaciones manuales por cuenta propia. SE/LD no informados permanecen como pendientes transversales según corresponda.

La línea base aprobada es H1 V8.2.1, merge PR #2, `main` 84c106d7eb311364ddf44ef4464e80efbfb737eb; al cierre `desarrollo` 15285a4347c1c235bd2595c2cba4637073913a9b tenía el mismo árbol. Verifica los SHA actuales y la concurrencia antes de intervenir; no resetees, no pierdas avances ajenos ni regreses a V8.1. Si hay un avance incompatible, documenta y detén sólo la operación afectada. Manifiesto: `manifiestos/hito1-v8-2-1.json`. Carpeta aprobada: https://drive.google.com/drive/folders/1HkHurZFFdjWFGhnUm50wVF6GG1Ex0ZC2.

Objetivo: aprovechar los respaldos recibidos, ejecutar las modificaciones automáticas sustentadas sobre una copia de `02A BD Consolidado de trabajo.xlsx`, actualizar la base habitual de alimentadores y preparar consultas pendientes sin duplicar gestiones. Mantener siempre al día el `03 Libro maestro de gestión.xlsx`. Conservar los casos manuales y sus antecedentes, y generar evidencia técnica reproducible. No basta con volver a clasificar ni entregar un plan.

Separación de estados y etapas: escribir efectivamente los comentarios en la copia de desarrollo de 02A es procesamiento de la candidata, NO aplicación operativa aprobada sobre el corte oficial. Registrar ese estado de manera explícita. Una ratificación no es una escritura; una propuesta no es una aprobación; una consulta preparada no es una consulta enviada; un cierre metodológico G1/G2 no es cierre operativo verificado. El H1 permanece cerrado. No modificar los datos eléctricos o de cálculo, fórmulas o comentarios de otros ejes. Verificar el efecto estructural y dejar la exportación y recálculo nativo sujetos a la autorización posterior correspondiente.

Los apartados siguientes preservan las reglas de negocio y ejemplos de la especificación original, adaptados a los entregables simplificados. Las instrucciones de arquitectura y productos del apartado 0 prevalecen ante cualquier referencia histórica a libros separados o a propuestas sin ejecución sobre la copia 02A.
---
## 2. Proyecto, fuentes y línea base
### 2.1. Repositorio
Proyecto:
https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias
Determina dónde se encuentra el Hito 1 aprobado al ejecutar este encargo. Revisa las ramas pertinentes, incluido desarrollo, sin asumir que main continúa en un estado antiguo.
Registra:
- Commit y rama de partida.
- Versión aprobada del Hito 1.
- Manifiesto utilizado.
- Corte de respuestas.
- Archivos de entrada y sus huellas.
- Productos tomados como referencia.
Conserva los identificadores persistentes y los vínculos acreditados. No regeneres IDs por cambios en el orden de filas.
### 2.2. Documentación y código
Revisa, cuando existan, sus versiones vigentes:
- AGENTS.md
- README.md
- REGLAS.md
- DECISIONES.md
- ESTADO.md
- DATOS.md
- docs/CONTINUIDAD_NEGOCIO_25F.md
- docs/PROTOCOLO_CONTINUIDAD_25F.md
- docs/reglas_negocio/reglas_v8_2_1.md y manifiestos/hito1-v8-2-1.json
- Documentación de reglas de negocio de Comunas.
- docs/reglas_negocio/otros_ejes.md
- Documentos reglas_v5, reglas_v6, reglas_v7, reglas_v8, reglas_v8_1 y posteriores.
- Documentación de la base ligera.
- Manifiestos del corte aprobado.
- Código de clasificación, canon, preparación, validación, entrega y pruebas.
Entre los componentes históricos relevantes están:
- hito1/comunas_v5.py
- hito1/comunas_v8.py
- hito1/diagnostico.py
- hito1/diagnostico_v6.py
- hito1/canon_v7.py
- hito1/canon_v8.py
- hito1/validacion_v7.py
- hito1/negocio_v8.py
- hito1/entrega_v8.py
- hito1/canon_v821.py, hito1/gestion_v821.py, hito1/exportacion_v7.py y sus validadores/pruebas vigentes
Localiza sus sucesores si la implementación aprobada utiliza otros componentes.
### 2.3. Datos y antecedentes históricos
Carpeta de datos:
https://drive.google.com/drive/folders/1K3yargJqIjvLPnuXCSzXlVshoV13ht__
Carpeta histórica de resultados V8.1:
https://drive.google.com/drive/folders/1DyykYzqjJv1fIT8IpOx6dnd61aUbb6z-
Paquete de auditoría del universo original de formularios:
https://drive.google.com/file/d/11r5R2zeDRaLcR9ZXSJ6lyRvmblPzdCVo/view
Respaldos de construcción de formularios:
https://drive.google.com/drive/folders/1MB6SQ5i6c1q4w704jwbT5HRIrbitIXaR
Recupera del corte vigente:
- Formularios efectivamente enviados.
- Formularios respondidos.
- Cartas y anexos aplicables.
- Consolidado de respuestas.
- Base de cálculo identificada.
- BD Consolidado de trabajo.
- Maestro de gestión.
- Maestro habitual.
- Inventarios de diferencias.
- Planes y reservas existentes.
- Diccionario de campos.
No utilices un canon congelado que omita respuestas ya incorporadas al Hito 1 aprobado.
---
## 3. Unidades de análisis y estados
### 3.1. Identidad y trazabilidad
La identificación debe considerar, según corresponda:
- Distribuidora.
- Subestación.
- Barra o punto de control.
- Paño.
- Alimentador.
- Comuna.
- Evento o episodio.
- Consulta y procedencia.
Conserva DXI, DXQ, DXR, C25, ID común, ID consulta y localizadores de archivo, hoja y fila. Los nuevos borradores tienen claves persistentes propias y no se confunden con los DXQ históricos emitidos.
El número de fila de Excel no es un identificador persistente.
Distingue:
1.	Identificación del formulario enviado.
2.	Identificación de la respuesta.
3.	Identificación de los registros físicos del cálculo.
Una correspondencia admitida para localizar comentarios no autoriza a modificar la identificación eléctrica ni se convierte en una equivalencia general para otros ejes.
### 3.2. Estados independientes
Mantén separados:
Dimensión	Qué representa
Recepción	Existencia de documentación recibida.
Acreditación	Correspondencia de esa documentación con la consulta y su alcance.
Suficiencia	Capacidad del contenido para responder lo consultado.
Curso de tratamiento	Automático potencial, Manual, Insuficiente o pendiente, según corresponda.
Preparación	Existencia de una propuesta con contenido y destinos acreditados.
Acción	Escritura propuesta, ratificación sin escritura, preservación o reserva.
Aplicación	Modificación efectivamente ejecutada por el circuito autorizado.
Cierre	Resultado verificado según la etapa correspondiente.
Una respuesta recibida puede ser insuficiente o requerir evaluación manual.
Una consulta puede tener curso Manual y seguir pendiente de acreditar una respuesta, como VILLA DULCE.
Una respuesta con contenido automatizable puede conservar una reserva de destino.
No denomines indiscriminadamente «sin respuesta» a contradicciones, problemas de identidad, insuficiencias o decisiones manuales.
---
## 4. Interpretación de cobertura habitual, afectación y cálculo
Para cada ficha distingue:
H: comunas habituales
Comunas que la distribuidora declara como parte de la cobertura habitual o topología basal.
Registra si la declaración corresponde a:
- Cobertura vigente al 25-F.
- Cobertura actual.
- Otra vigencia expresamente informada.
- Temporalidad no determinada.
E: comunas afectadas durante el evento
Comunas cuya afectación durante el 25-F está afirmada inequívocamente por la distribuidora.
Distingue si la declaración es:
- Parcial.
- Completa para el alcance consultado.
- Expresa respecto de la no afectación de una comuna concreta.
C: comunas presentes en cálculo
Comunas de los registros acreditados de la ficha y del evento.
Antes de inferir que una comuna falta, comprueba que la selección de registros cubre el alcance completo que estás comparando. Tener vínculos individuales correctos no demuestra, por sí solo, que se recuperaron todos los registros pertinentes.
### 4.1. Leer la respuesta completa
Interpreta conjuntamente:
- Pregunta e instrucciones del formulario.
- Campos precargados.
- Listado de comunas.
- Causal seleccionada.
- Comentarios.
- Datos de afectación informados.
- Cartas y anexos aplicables.
- Registros de cálculo.
El campo «Listado Comunas» no representa necesariamente H en todas las respuestas. El comentario puede aclarar que ese listado refleja afectación del evento y que la cobertura habitual es otra.
No uses automáticamente el mismo listado como H y E.
No bases una decisión exclusivamente en una frase reconocida si otro campo contiene una negación, contradicción, retractación o afectación positiva relevante.
### 4.2. Comparaciones y evidencia necesaria
Comparación o conclusión	Condición
H−C: cobertura habitual no presente en cálculo	H y C acreditados, conservando la temporalidad de H. No demuestra por sí sola una afectación omitida.
C−H: comunas del cálculo ajenas a la cobertura habitual	H y C acreditados. No demuestra por sí sola que el consumo sea incorrecto.
E−C: afectación declarada ausente del cálculo	Basta una afirmación positiva inequívoca por comuna y un C completo para ese alcance. E puede ser parcial.
Inferir no afectación porque una comuna no aparece en E	Requiere E completa para ese alcance. La omisión en un listado parcial no acredita ausencia.
Respaldar ausencia mediante declaración expresa	Puede aceptarse por comuna aunque E no sea completa, si identidad, temporalidad y contenido son suficientes y no existen contradicciones.
La exhaustividad puede acreditarse mediante el conjunto de formulario, instrucciones, carta y respuesta. No exijas una palabra literal como «únicamente».
Tampoco deduzcas exhaustividad porque:
- Se menciona una sola comuna.
- E coincide con C.
- La frase se parece a un ejemplo positivo.
- El cálculo no contiene las otras comunas.
Incorporar un respaldo de ausencia y omitir una nueva consulta por esa ausencia deben exigir la misma suficiencia material.
Si la ausencia no está acreditada, quitar «únicamente» de la redacción no habilita la incorporación del respaldo.
### 4.3. Temporalidad y preguntas nuevas
Una declaración de topología actual no acredita automáticamente la cobertura del 25 de febrero de 2025.
Por ejemplo, la carta Enel DE10197-26, de 25 de noviembre de 2026, se refiere al estado basal actual. La fecha del documento no determina por sí sola la vigencia técnica de la topología.
Cuando una diferencia provenga de H actual frente a C del 25-F, prepara una consulta que permita:
1.	Confirmar si esa cobertura correspondía al 25-F.
2.	Si correspondía, explicar la ausencia o presencia observada.
No presentes como falta histórica demostrada lo que sólo es una diferencia respecto de cobertura actual.
Esto no impide actualizar el maestro, resolver la falta de listado G1 ni preparar el formulario.
---
## 5. Principios de tratamiento
G1: comunas sin registro previo
La inconsistencia original es la falta de un listado habitual.
Cuando la distribuidora entrega un listado habitual válido y correctamente asociado:
- Considera resuelta esa falta de listado.
- Retira exclusivamente la observación G1 correspondiente.
- Propón NO APLICA si no queda otra cláusula o respaldo que conservar.
- Actualiza el maestro habitual.
- Gestiona las diferencias nuevas en productos paralelos.
Si la respuesta también respalda alguna diferencia, incorpora ese respaldo y evita volver a consultarla.
Resolver G1 no significa que todas las diferencias H/C estén justificadas.
G3: comunas faltantes consultadas originalmente
Evalúa la respuesta por comuna y alcance.
Según corresponda:
- Ratifica sin escritura un respaldo equivalente.
- Incorpora un respaldo inexistente.
- Sustituye una causal genérica por la causal específica recibida.
- Conserva una reserva concreta.
- Deriva a evaluación manual cuando exista contradicción o afectación real que requiera decisión.
G2: comunas sobrantes históricas
Retira exclusivamente la observación histórica acreditada y conserva la diferencia en el inventario paralelo.
No elimines consumos ni cambies comunas físicas.
Las observaciones históricas G2 se consideran cerradas metodológicamente bajo el criterio acordado. Su conservación en un inventario no obliga a volver a consultarlas.
---
## 6. Diez tratamientos automáticos
Mantén este catálogo. La división 06-A/06-B completa diez tratamientos.
Código	Casuística	Acción principal
01	G1: listado habitual sin diferencias materiales	Resolver la falta de listado, actualizar H y dejar NO APLICA si no quedan otras cláusulas.
02	G1: adición habitual mediante comentario	Integrar la adición a H y respaldar sólo las diferencias cuya explicación esté acreditada.
03	G1: exclusión habitual mediante comentario	Separar cobertura habitual de afectación excepcional y respaldar la presencia adicional acreditada.
04	G1: declaración diferenciada de habitual y evento	Interpretar H y E por separado y tratar cada diferencia según su evidencia.
05	G1: listado válido con diferencias no respaldadas	Resolver la falta de listado y gestionar las diferencias en productos paralelos.
06-A	G3: respaldo topológico equivalente existente	Ratificar conservando literalmente el comentario, sin escritura artificial.
06-B	G3: respaldo topológico inexistente	Incorporar el respaldo específico y preservar otras cláusulas.
07	G3: transferencias anteriores al evento	Incorporar la causal específica, sustituyendo la explicación genérica cuando corresponda.
08	G3: declaración histórica referencial o desactualizada	Explicar la diferencia respecto de la declaración anterior, sin reconstruir un H completo.
09	G2: comunas sobrantes históricas	Inventariar la diferencia y retirar sólo la cláusula acreditada.
G3-A y G2-A/B, desarrolladas más adelante, son reglas de acreditación de destinos. No constituyen nuevas casuísticas de contenido.
---
## 7. Ejemplos y condiciones G1
### 7.1. Casuística 01: CEC — INDUSTRIAL, CO-001
Referencia:
- S/E CURICO.
- Listado recibido: CURICÓ Y ROMERAL.
- H: CURICO; ROMERAL.
- C: CURICO; ROMERAL.
- Seis registros asociados en la referencia histórica.
Acción:
- Retirar la observación por falta de listado.
- Dejar NO APLICA si no quedan otras cláusulas.
- Incorporar las dos comunas al maestro.
- No generar consultas por diferencias inexistentes.
- Conservar consumos.
No apliques esta salida completa si otro campo declara una afectación adicional ausente de C. H=C no permite ignorar E−C.
### 7.2. Casuística 02: Enel — CAMILA, CO-338
Referencia:
- S/E ALONSO DE CORDOVA.
- Listado: VITACURA.
- Comentario:
Además de la comuna afectada al momento de la falla, en topología basal se afecta también a LO BARNECHEA
Interpretación acordada:
- H: LO BARNECHEA; VITACURA.
- C: VITACURA.
- Diferencia: LO BARNECHEA.
- Cuatro registros asociados en la referencia histórica.
Conserva CAMILA como ejemplo positivo acordado, con su interpretación contextual. Recupera y documenta los antecedentes que la sustentan.
Comentario propuesto para ese alcance acreditado:
Respecto a la falta de la comuna LO BARNECHEA la Empresa Distribuidora indica que, en la topología habitual informada, el alimentador abastece las comunas de VITACURA y LO BARNECHEA, habiendo resultado afectada únicamente la comuna de VITACURA durante el evento.
El uso de «únicamente» depende de que la exclusividad esté acreditada por el contexto completo.
Para otras respuestas:
- Si se acredita sólo la adición a H, actualiza el maestro y resuelve la falta de listado.
- Incorpora respaldo de ausencia únicamente para las comunas cuya no afectación esté acreditada.
- Gestiona las diferencias restantes en paralelo.
Prueba negativa sintética:
Habitualmente abastecemos VITACURA y LO BARNECHEA. Confirmamos afectación en VITACURA; la revisión de LO BARNECHEA sigue pendiente.
Resultado esperado: H puede consolidarse y G1 puede resolverse por recepción de listado válido; la ausencia de LO BARNECHEA no queda respaldada y debe mantenerse su gestión paralela.
### 7.3. Casuística 03: Enel — CENTENARIO, CO-380
Referencia:
- S/E APOQUINDO.
- Listado: LAS CONDES;VITACURA.
- Comentario:
Al momento de la falla se afectó a VITACURA, comuna que normalmente no pertenece a topología basal.
Interpretación acordada:
- H: LAS CONDES.
- C: LAS CONDES; VITACURA.
- Comuna adicional: VITACURA.
- Ocho registros asociados en la referencia histórica.
Respalda la presencia excepcional de VITACURA y conserva sus consumos.
La redacción debe distinguir lo declarado por la distribuidora de lo observado en cálculo. Modelo:
Respecto a los consumos asociados a la comuna adicional VITACURA, la Empresa Distribuidora indica que esta comuna resultó afectada durante el evento y que no pertenece a la topología habitual del alimentador. El listado habitual interpretado corresponde a LAS CONDES. En el cálculo figuran consumos de LAS CONDES y VITACURA.
No atribuyas a la distribuidora una declaración sobre LAS CONDES durante el evento si esa afirmación proviene únicamente del cálculo.
Tampoco uses la afectación excepcional de VITACURA para respaldar automáticamente la ausencia de otra comuna habitual.
### 7.4. Casuística 04: Enel — W MARTINEZ, CO-435
Referencia:
- S/E CARRASCAL.
- Listado: QUINTA NORMAL;SANTIAGO.
- Comentario:
En topología basal se afecta a QUINTA NORMAL; RENCA, pero al momento de la falla se afectaron QUINTA NORMAL; SANTIAGO
Interpretación acordada:
- H: QUINTA NORMAL; RENCA.
- E: QUINTA NORMAL; SANTIAGO.
- C: QUINTA NORMAL; SANTIAGO.
- Faltante respecto de H: RENCA.
- Adicional respecto de H: SANTIAGO.
- Tres registros asociados.
Comentario acordado:
Respecto a la falta de la comuna RENCA y a los consumos asociados a la comuna adicional SANTIAGO la Empresa Distribuidora indica que, en topología habitual, el alimentador abastece las comunas de QUINTA NORMAL y RENCA; durante el evento resultaron afectadas las comunas de QUINTA NORMAL y SANTIAGO.
Conserva los consumos y evita consultas redundantes por esas diferencias respaldadas.
En variantes de esta casuística, evalúa cada diferencia. Una afectación positiva ausente de C debe detectarse aunque E sea parcial o la comuna no pertenezca a H.
### 7.5. Casuística 05: diferencias sin respaldo
Codiner — SELVA OSCURA 52C2, CO-296, S/E VICTORIA
- H: CURACAUTIN; ERCILLA; PERQUENCO; TRAIGUEN; VICTORIA.
- C: CURACAUTIN; ERCILLA; TRAIGUEN; VICTORIA.
- Diferencia no respaldada: PERQUENCO.
- Cuatro registros asociados en la referencia histórica.
Acción:
- Resolver la falta de listado G1.
- Actualizar el maestro con las cinco comunas.
- Preparar la consulta paralela por PERQUENCO, con el alcance temporal que corresponda.
- No agregar una nueva observación pendiente al comentario de cálculo.
Copelec — RECINTO, CO-305, S/E CIRUELITO
- H: COIHUECO; PINTO; SAN IGNACIO.
- C: CHILLAN; COIHUECO; PINTO; SAN IGNACIO.
- Adicional: CHILLAN.
- Cuatro registros asociados.
Acción:
- Resolver la falta de listado.
- Actualizar H.
- Conservar los consumos de CHILLAN.
- Inventariar la diferencia y preparar la gestión que corresponda conforme a la metodología.
Está expresamente descartado incorporar a la planilla nuevos textos como:
Comentario CEN: A partir del nuevo listado se identifica la falta de PERQUENCO y se requiere pronunciamiento.
Las diferencias nuevas no respaldadas se gestionan fuera del comentario de cálculo.
---
## 8. Ejemplos y condiciones G3 y G2
### 8.1. Casuística 06-A: ratificación sin escritura
Causal:
La comuna no resultó afectada debido a la configuración topológica de la red de distribución al momento del evento.
Ejemplo: CGE — ALAMOS, CO-012, S/E ALTO HOSPICIO.
- Históricas: ALTO HOSPICIO e IQUIQUE.
- C: ALTO HOSPICIO.
- Consultada: IQUIQUE.
- Nueve registros asociados en la referencia histórica.
- Comentario existente:
Respecto a la falta de la comuna IQUIQUE la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red.
Si la respuesta ratifica ese respaldo para la misma comuna y alcance:
- Mantén literalmente el comentario.
- Registra la ratificación y su fuente.
- No generes una sustitución por razones de estilo.
- No modifiques consumos.
### 8.2. Casuística 06-B: incorporación de respaldo inexistente
Aplica cuando la misma causal topológica está acreditada, pero el destino:
- Contiene NO APLICA.
- Carece del respaldo.
- Contiene un respaldo de otra comuna.
- Contiene una explicación que no acredita la ausencia consultada.
Modelo:
Respecto a la falta de la comuna [COMUNA] la Empresa Distribuidora indica que esta situación es dependiente de la configuración topológica de la red de distribución al momento del evento.
Ejemplos reales identificados para cotejar con la línea base aprobada:
Consulta	Caso	Destinos históricos	Situación identificada
CO-153-01	CGE — FLOR DEL LLANO; MAULE	C25-0770 y C25-0773	Comentario NO APLICA; requiere incorporar respaldo.
CO-154-01	CGE — PORVENIR; MAULE	C25-0771, C25-0772 y C25-0774	Comentario NO APLICA; requiere incorporar respaldo.
CO-247-01	CGE — RED PELARCO; RIO CLARO	C25-2361	Respaldo existente referido a TALCA; incorporar RIO CLARO preservando TALCA.
Localizadores históricos de respuesta:
- CGE_Comunas Resp.CGE.xlsx
- Hoja Comunas Con Registro Previo.
- Filas 73, 77 y 259, respectivamente.
Verifica los originales y el comentario vigente; no impongas el estado histórico si el corte aprobado ya contiene una modificación acreditada.
FLOR DEL LLANO y PORVENIR son alimentadores diferentes, aunque compartan otras dimensiones eléctricas.
La distinción 06-A/06-B se decide por C25 y cláusula. Una misma consulta puede ratificar ocho destinos e incorporar respaldo en un noveno. No fuerces una única acción de escritura para toda la consulta.
### 8.3. Casuística 07: transferencias anteriores al evento
Causal:
La comuna no resultó afectada debido a transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento.
Ejemplo: CGE — DIEGO PORTALES, CO-008, S/E ALAMEDA.
- Históricas: CODEGUA, GRANEROS y RANCAGUA.
- C: RANCAGUA.
- CO-008-01: CODEGUA.
- CO-008-02: GRANEROS.
- Ambas respuestas: transferencias previas.
- Destino histórico: C25-1200.
Sustituye el respaldo topológico genérico por:
Respecto a la falta de las comunas CODEGUA, GRANEROS la Empresa Distribuidora indica que estas comunas no resultaron afectadas debido a transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento.
Agrupa sólo comunas con causal y alcance equivalentes. Conserva otras cláusulas.
### 8.4. Casuística 08: declaración histórica referencial o desactualizada
Causal:
La comuna no correspondía a la cobertura efectiva del alimentador, debido a que la declaración anterior era referencial o se encontraba desactualizada.
Ejemplo: CGE — MALLERMO, CO-010, S/E ALCONES.
- Históricas: LA ESTRELLA, MARCHIHUE, PAREDONES y PICHILEMU.
- C de referencia: MARCHIHUE y PICHILEMU.
- CO-010-01: LA ESTRELLA.
- CO-010-02: PAREDONES.
Comentario propuesto:
Respecto a la falta de las comunas LA ESTRELLA, PAREDONES la Empresa Distribuidora indica que estas comunas, si bien habían sido declaradas anteriormente como parte de la cobertura del alimentador, no correspondían a su cobertura efectiva, debido a que dicha declaración era referencial o se encontraba desactualizada.
No deduzcas de esta respuesta que H completo equivale a las comunas presentes en cálculo.
Control específico de destinos:
- C25-7084 y C25-7085 estaban acreditados para MALLERMO.
- C25-7086 a C25-7089 figuraban como candidatos cuyo alimentador de cálculo era PICHILEMU.
No liberes los cuatro candidatos por compartir instalación o comentario. G3-A admite divergencias de barra/paño manteniendo el alimentador inequívoco; G2-B admite una divergencia de nombre para retirar G2. Esa excepción no se traslada automáticamente a este respaldo G3.
Prepara los dos destinos acreditados sin bloquearlos por la reserva de los restantes. Reevalúa los otros sólo con evidencia específica de identidad y alcance.
### 8.5. Casuística 09: retiro de observación histórica G2
Ejemplo de observación:
Comentario CEN: Empresa Distribuidora informa comunas adicionales a las declaradas por Alimentador: LA CALERA.
Acción:
1.	Acreditar diferencia, cláusula y destinos.
2.	Capturar la diferencia en el inventario.
3.	Retirar sólo la observación correspondiente.
4.	Preservar respaldos y observaciones ajenas.
5.	Dejar NO APLICA únicamente si no queda contenido que conservar.
6.	Si la observación ya no existe, registrar verificación sin escritura.
7.	Conservar todos los consumos.
Mantén los controles históricos relativos a:
- CALDERA frente a LA CALERA: no son equivalentes.
- HIJUELAS, CALERA y LA CRUZ, según el catálogo y alcance acreditados.
- Barra 1004.
- C25-5150, con observación ya ausente.
- C25-6320, identificado como contexto.
- Cláusulas inseparables.
- Diferencias entre la comuna física y la comuna mencionada en el comentario.
Un destino vacío no permite declarar que una observación está verificada como ausente.
---
## 9. Decisiones específicas sobre manuales e insuficientes
### 9.1. G1-A: titularidad cuestionada — Manual
Consulta	Dx. / S/E	Barra / paño	Alimentador	Comuna de referencia
CO-054-01	CGE / COCHARCAS	1055 / 31225	NINQUIHUE	SAN CARLOS
CO-132-01	CGE / LONCOCHE	214 / 1079	LONCOCHE	LONCOCHE
CO-255-01	CGE / SANTA RAQUEL	963 / 4365	CANADA	LA FLORIDA
Respuesta:
No corresponde a un alimentador de CGE
Mantener Manual. No cerrar automáticamente ni eliminar consumos.
La posible asociación incorrecta derivada de un tratamiento simplificado de LD es una hipótesis de investigación.
Prepara:
- Formulario, respuesta y comentario vigente.
- Registros LD y C25.
- Identificación eléctrica.
- Comunas, horas y magnitudes de cálculo.
- Alimentadores candidatos con RE de la misma distribuidora y subestación.
Ejemplo de candidato para revisión: LONCOCHE → HUISCAPI, dentro de CGE y S/E LONCOCHE. Verifica su existencia y compatibilidad; no es una reasignación aprobada.
Evalúa barra/punto, comunas, cobertura, desconexión, disponibilidad, normalización, mecanismos, estándares, potencias y EnS. No presentes como solución aceptable una reasignación que abra otra brecha.
Las respuestas de Copelec sobre NINQUIHUE, Codiner sobre LONCOCHE y Enel sobre CANADA sirven únicamente como contexto. No sustituyen el pronunciamiento de CGE ni autorizan mover clientes entre distribuidoras.
### 9.2. G1-B: homonimia — Insuficiente
Consulta	S/E CGE	Barra / paño	Alimentador	C	Respuesta
CO-187-01	PANAMERICANA	871 / 33225	FRONTERA	CERRILLOS	Listado: Arica; comentario vacío.
CO-209-01	PUENTE ALTO (TEC)	1065 / 30408	CAMILO HENRIQUEZ	PUENTE ALTO	Listado: Concepcion; comentario: S/E ANDALIEN.
Decisión expresa: Insuficiente. El contenido no corresponde a la ficha consultada.
- Conserva originales y literales.
- No homologues ARICA a CERRILLOS ni CONCEPCION a PUENTE ALTO.
- No incorpores esos listados a H de las fichas consultadas.
- No propongas un cierre nuevo con NO APLICA.
- Si ese valor ya existe, consérvalo sin atribuirle un cierre producido por esta respuesta.
- Prepara una actividad de revisión LD con las restricciones de G1-A cuando corresponda.
- No contabilices la consulta nuevamente como Manual por tener esa actividad asociada.
Las respuestas de Enel para FRONTERA y EEPA para CAMILO HENRIQUEZ no autorizan sustituir el pronunciamiento de CGE.
### 9.3. G1-C: seguimiento documental actualizado
Consulta	Dx. / S/E	Barra / paño	Alimentador
CO-002-01	CEC / CURICO	1450 / 16699	LA OBRA
CO-317-01	DESA / TAP OFF VITOR N°2 MOVIL	2607 / 23155	CHACA
CO-834-01	Litoral / CASABLANCA	994 / 4492	TERRAMAR
CO-835-01	Litoral / CASABLANCA	994 / 4492	TUNQUEN
En V8.1 estaban pendientes de acreditar. Posteriormente se recibieron y revisaron documentos originales de DESA y Litoral.
Al ejecutar este encargo, comprueba su incorporación al Hito 1 aprobado. No repitas la ingesta ni vuelvas a sumar tres respuestas si ya forman parte de la línea base.
Referencias:
- DESA_Comunas.xlsx y carta DE10276-26.pdf.
- Litoral_Comunas.xlsx y carta DE10261-26.pdf.
Antecedentes identificados:
- CHACA: ARICA; contexto C25-6808.
- TERRAMAR: ALGARROBO; contexto C25-4576.
- TUNQUEN: ALGARROBO y CASABLANCA; contexto C25-4577/C25-4578.
Controles:
- En CHACA, la precisión sobre una ubicación aguas abajo o 52E5 no autoriza sustituir automáticamente el ID 23155.
- No conviertas CAMARONES, mencionado como localización de la S/E, en una comuna abastecida sin respaldo.
- TERRAMAR y TUNQUEN siguen siendo fichas diferentes aunque compartan paño.
- El literal Algarrobo - Casablanca debe segmentarse cuando ambas denominaciones y el separador resulten inequívocos.
- Un comentario opcional vacío no genera insuficiencia.
- LA OBRA conserva el seguimiento y la verificación de la reserva de paño que corresponda al corte vigente.
Cuatro documentos, tres respuestas, tres consultas existentes y cuatro C25 de contexto son unidades diferentes.
---
## 10. G3-A: acreditación con divergencias de barra o paño
### 10.1. Regla
Se acepta el respaldo cuando se acredita la misma:
- Distribuidora.
- Subestación.
- Alimentador inequívocamente identificado.
- Consulta y alcance por comuna.
Puede diferir barra o paño entre formulario y cálculo.
Comprueba la correspondencia mediante evidencia compuesta: emisión, respuesta, comunas, cláusula, relaciones de origen, episodio y demás antecedentes pertinentes.
El comentario existente ayuda a localizar la cláusula, pero no prueba por sí solo la identidad.
Una diferencia horaria debe evaluarse por su materialidad para la causal. No obliga automáticamente a rechazar un respaldo de cobertura general ni autoriza cambiar horas.
Varios C25 válidos no constituyen ambigüedad. Una respuesta puede alcanzar uno o varios registros o grupos compatibles.
Mantén reserva sólo cuando existan alternativas de identidad o alcance que la evidencia no permita resolver, o cuando una cláusula no pueda segmentarse de forma segura.
Conserva el subconjunto acreditado sin bloquearlo por candidatos independientes no resueltos.
### 10.2. Siete fichas y trece consultas de referencia
Las flechas muestran identificación enviada/respondida → cálculo candidato. No son cambios eléctricos propuestos.
Ficha	Dx. / S/E / alimentador	Barra / paño enviados → cálculo	Comunas consultadas	DXQ / C25 candidatos	Tratamiento
CO-048	CGE / CHIVILCAN / ALEMANIA	150/647 → 3512/30605	LA SERENA	1 / 8	08
CO-079	CGE / GRANEROS / CODEGUA	1423/894 → 3326/29260	GRANEROS; RANCAGUA	2 / 7	07
CO-080	CGE / GRANEROS / INDURA	1423/33025 → 3326/29259	RANCAGUA	1 / 4	07
CO-155	CGE / MIRAFLORES / CHORRILLOS	1017/4602 → 1018/4602	VALPARAISO	1 / 5	08
CO-217	CGE / QUIANI / LLUTA	3187/17589 → 3187/30655	SAN JOSE DE MAIPO	1 / 10	08
CO-263	CGE / SANTA ROSA SUR / MAESTRO PALOMO	976/4385 → 976/33424	EL BOSQUE; LA FLORIDA; LA GRANJA; LA PINTANA; SAN BERNARDO; SAN RAMON	6 / 1	08
CO-850	Saesa / OSORNO / MANUEL MONTT	3188/14133 → 434/14133	RIO NEGRO	1 / 4	06-A
Referencia total: 7 fichas, 13 consultas y 39 C25 candidatos.
La revisión histórica identificó que las distribuidoras conservaron los identificadores enviados. Reproduce ese cotejo y no les atribuyas cambios que ya existían entre formulario y cálculo.
### 10.3. Controles específicos
ALEMANIA
- Excluir homónimos de S/E LAS COMPAÑIAS y MANSO DE VELASCO.
- Referencia: formulario C3 y cálculo C12, disponibilidad 21:42.
- Un antecedente de Mecanismos puede ayudar a identificar la instalación; no aporta la causal de Comunas.
- Componer con el retiro G2 de TEMUCO.
CODEGUA e INDURA
- Misma S/E GRANEROS, alimentadores distintos.
- Disponibilidad de referencia 23:04.
- CODEGUA: C contiene CODEGUA y MOSTAZAL; agrupar GRANEROS y RANCAGUA si comparten causal y alcance.
- INDURA: C contiene GRANEROS; no extender su respuesta a otros alimentadores.
CHORRILLOS
- Paño 4602 coincidente; barra divergente.
- C: VIÑA DEL MAR; consultada: VALPARAISO.
- Disponibilidad de referencia 20:44.
- Excluir homónimo de S/E CALAMA.
LLUTA
- El paño 17589 del formulario está asociado en cálculo a BOCATOMA, referencia C25-0015. No modificarlo.
- El candidato pertinente es LLUTA, QUIANI C7, ARICA.
- Se identificaron seis registros con disponibilidad 25-02-2025 16:50 y cuatro con 26-02-2025 08:21.
- Si la declaración de cobertura general alcanza ambos grupos, pueden prepararse los diez destinos conservando sus horas.
- Si sólo un grupo queda acreditado, preparar ese grupo y mantener la reserva específica del otro.
- Componer con G2 ARICA.
MAESTRO PALOMO
- Candidato de referencia: C25-4432, paño 33424, barra 976/BP4, PUENTE ALTO.
- El paño 4385 está asociado a LO MARTINEZ, barra 970/BP1. No modificar LO MARTINEZ.
- Las seis consultas recibieron la causal histórica desactualizada.
- Disponibilidad de referencia 23:00.
- La correspondencia no constituye equivalencia eléctrica entre ambos paños.
MANUEL MONTT
- Paño 14133 coincidente.
- Disponibilidad de formulario 23:16 frente a 17:07 del cálculo de referencia.
- C: OSORNO; consultada: RIO NEGRO.
- Si se acredita la aplicabilidad del respaldo recibido, ratificar conservando literalmente el comentario equivalente.
- No generar escritura ni modificar horas.
Estas reglas sólo habilitan el tratamiento del comentario de Comunas. Mantén intactos los datos eléctricos.
---
## 11. Dos casos G3 manuales con antecedentes completos
### 11.1. VILLA DULCE — CO-282-01
Curso: Manual, aunque siga pendiente acreditar respuesta.
Referencia:
- Chilquinta.
- S/E MIRAFLORES.
- Barra 1018; paño 4602, BP2/C2.
- Alimentador VILLA DULCE.
- Históricas: QUILPUE y VIÑA DEL MAR.
- C: VIÑA DEL MAR.
- Consultada: QUILPUE.
- Causal y datos recibidos vacíos/no acreditados.
- Disponibilidad de formulario: 25-02-2025 20:44.
Comentario vigente:
Respecto a la falta de la comuna QUILPUE la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red.
Registros de referencia, sujetos a cotejo:
- C25-4694: RE, 6,37 MWh.
- C25-4695: RE, 6,14 MWh.
- C25-4696: LD, 0,52 MWh.
- Total de referencia: 13,03 MWh.
Pregunta al ingeniero:
¿El respaldo existente y sus antecedentes permiten mantener el comentario o se requiere recuperar una respuesta, complementar el respaldo o evaluar una afectación faltante de QUILPUE?
No presentes el comentario previo como una ratificación nueva de Chilquinta. Conserva comentario y consumos sin cambios automáticos.
### 11.2. MAITENES — CO-285-01
Curso: Manual por afectación informada.
Referencia:
- Chilquinta.
- S/E QUINTERO.
- Barra 1030; paño 4658, BP2/C4.
- Históricas: PUCHUNCAVI y QUINTERO.
- C: QUINTERO.
- Consultada: PUCHUNCAVI.
Comparación que debe precargarse y cotejarse:
Campo	RE vigente de referencia	Respuesta recibida
Comuna	QUINTERO	PUCHUNCAVI
Tipo	RE	RE
Segmento zonal	C	C
Pérdida	2,87 MW	2,87 MW
CPPH	1,53 MW	0 MW
Clientes	7.513	3
Desconexión	25-02-2025 15:16	25-02-2025 15:16
Disponibilidad	25-02-2025 23:53	25-02-2025 23:53
Normalización	25-02-2025 23:53	25-02-2025 23:53
EnS	11,66 MWh, referencia a verificar	NO CALCULADO
Recupera también los LD existentes y todos sus C25.
Comentario vigente:
Respecto a la falta de la comuna PUCHUNCAVI la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red.
La respuesta informa afectación; dejar vacía la causal de ausencia corresponde a esa situación. CPPH 0 es un dato, no un vacío.
La repetición de 2,87 MW puede corresponder a una pérdida total repetida, apertura por comuna, rectificación o nueva afectación. No escojas una interpretación automáticamente.
Pregunta al ingeniero:
¿Corresponde incorporar un RE de PUCHUNCAVI, rectificar un registro existente, realizar una apertura por comuna o evitar una duplicación? ¿Cómo deben utilizarse los tres clientes y CPPH 0 sin duplicar potencia ni afectación?
No incorpores consumos ni retires automáticamente el respaldo existente. Señala expresamente la contradicción pendiente de resolver. La aplicación de la conclusión y su recálculo corresponden al circuito posterior.
---
## 12. Cuatro diferencias G2 con correspondencias específicas
### 12.1. G2-A: divergencias de barra/paño
Utiliza el criterio de G3-A:
Caso	Diferencia histórica	Identificación histórica → cálculo	G3 coexistente
CGE / CHIVILCAN / ALEMANIA	TEMUCO	150/647 → 3512/30605	CO-048
CGE / QUIANI / LLUTA	ARICA	3187/17589 → 3187/30655	CO-217
Acredita C25 y cláusulas. Retira exclusivamente la observación de sobrante y compón el resultado con G3.
ARICA y TEMUCO permanecen como comunas físicas de sus consumos y en el inventario.
### 12.2. G2-B: divergencia de nombre
Acepta la correspondencia cuando coincidan inequívocamente Dx., S/E, barra y paño, y estén acreditados cláusula y destinos:
Caso histórico → vigente	Identificación	Sobrante	Candidatos históricos
JULIO BUSCHMANN → TREBOL SUR	Saesa / BARRO BLANCO / 1413 / 15335	PUERTO VARAS	C25-5499 a C25-5504, seis LD
PURRANQUE CENTRO → CRUCERO	Saesa / PURRANQUE / 1177 / 14247	PUERTO MONTT	C25-5157, LD
Los seis LD de TREBOL SUR pueden ser seis destinos válidos del mismo alcance. Su pluralidad no genera una reserva por sí sola.
Para JULIO BUSCHMANN/TREBOL SUR, el comentario de referencia contiene OSORNO y PUERTO VARAS:
- Retira PUERTO VARAS dentro del alcance acreditado.
- Conserva OSORNO, salvo que su propia diferencia G2 tenga alcance acreditado y se inventaríe antes del retiro.
- Excluye homónimos de otra S/E.
Para PURRANQUE CENTRO/CRUCERO:
- Retira la observación adicional de PUERTO MONTT.
- Conserva el respaldo topológico de RIO NEGRO.
No cambies nombres, identificación eléctrica, comunas físicas ni consumos.
---
## 13. Composición de comentarios y tratamiento parcial
Trabaja por comuna y cláusula, pero produce una única propuesta final por C25 y campo.
Secuencia:
1.	Recuperar el comentario original íntegro.
2.	Identificar cláusulas y alcance.
3.	Reunir todas las propuestas acreditadas.
4.	Detectar incompatibilidades.
5.	Preservar componentes ajenos o pendientes.
6.	Agrupar sólo causales equivalentes con alcance compatible.
7.	Componer el comentario final.
8.	Registrar antes/después y fuentes.
Ejemplo parcial:
- H: A, B y C.
- C del cálculo: A.
- Respuesta respalda sólo la ausencia de B.
Resultado:
- Maestro: A, B y C.
- Comentario: respaldo de B.
- Gestión paralela: C.
- Sin nueva observación pendiente de C en la planilla.
- Sin volver a consultar B.
Si la cláusula pendiente corresponde a una G3 histórica, conserva su observación vigente. Si es una diferencia nueva derivada de G1, gestiona fuera del comentario.
No dejes prefijos, numeraciones o separadores huérfanos.
Al retirar todas las cláusulas pertinentes, utiliza NO APLICA sólo si no queda contenido válido.
Redacción
Los comentarios deben:
- Entenderse sin abrir el formulario original.
- Identificar la comuna y el motivo del respaldo.
- Mantener el estilo de la base.
- Distinguir declaración de la Dx. y contexto del cálculo.
- Respetar singular, plural y temporalidad.
- Evitar «también», «únicamente», «ambas» o «todas» sin evidencia.
- Preservar el sentido técnico.
Conserva por separado el literal recibido, la interpretación y el comentario propuesto.
Idempotencia
Una segunda ejecución sobre las mismas entradas no debe producir:
- Nuevas cláusulas.
- Nuevos IDs.
- Consultas duplicadas.
- Escrituras adicionales.
- Cambios por alterar el orden de procesamiento de las consultas.
---
## 14. Homologación, maestro y nuevas consultas
### 14.1. Homologación
Reutiliza el catálogo aprobado:
- Tildes y mayúsculas.
- Puntuación y espacios.
- Separadores inequívocos.
- Comas, punto y coma, barras, saltos de línea y conjunciones cuando corresponda.
- Guion cuando la segmentación esté acreditada, como en Litoral.
- Alias existentes: TIL TIL/TILTIL, Alto Biobío/Alto Bio Bio y San Vicente según el catálogo.
- Duplicados de una misma comuna.
No introduzcas alias arbitrarios ni segmentaciones ambiguas. Conserva literal y resultado.
Homologar comunas no resuelve la identidad del alimentador.
### 14.2. Maestro habitual
Debe conservar:
- Identificación completa.
- Comuna homologada.
- Listado y comentario originales.
- H interpretado.
- Fuente y consulta.
- Fundamento de interpretación.
- Temporalidad.
- Fecha documental.
- Vigencia técnica, si existe.
- Historial de versiones.
No reemplaces evidencia histórica por cobertura actual sin conservar sus diferencias.
No reconstruyas H completo desde una causal G3 particular.
### 14.3. Gestión de diferencias
Para cada ficha G1 válida:
1.	Reconstruye H, C y E cuando corresponda.
2.	Identifica diferencias por comuna.
3.	Determina cuáles están respaldadas.
4.	Revisa antecedentes G2/G3 y consultas anteriores.
5.	Identifica gestiones pendientes equivalentes.
6.	Prepara únicamente nuevas consultas necesarias.
Si existe una consulta equivalente pendiente, conserva su ID y relación; no crees otra.
Si existe respaldo suficiente, no vuelvas a consultar.
Si la diferencia es una afectación positiva E−C, no la omitas porque E sea parcial, H=C o la comuna esté fuera de H. Derívala al tratamiento pertinente sin crear consumos automáticamente.
### 14.4. Formularios
Reutiliza la metodología y formato originales:
- Granularidad.
- Columnas precargadas.
- Identificación.
- Selectores.
- Validaciones.
- Instrucciones.
- Reglas de completitud.
- Formato visual.
- Generación de claves.
Adapta la pregunta a la temporalidad acreditada.
Los formularios generados quedan como borradores preparados, en una única hoja de consultas del libro definido en el apartado 0, sin separación por tipo o distribuidora. No los contabilices como consultas históricas emitidas ni los envíes. Conserva el formato común original, incluyendo las validaciones aplicables; las diferencias de alcance se indican en el campo pertinente, no mediante hojas adicionales.
### 14.5. Inventario de sobrantes
Integra:
- Diferencias históricas G2.
- Diferencias nuevas de G1.
- Respaldo y estado.
- Identidad y C25.
- Temporalidad.
- Procedencia.
- Relaciones con consultas históricas.
- Reservas.
Distingue inventario de diferencias de bandeja de consultas nuevas. Conservar una diferencia no significa que deba volver a preguntarse. Mantén el inventario íntegro como evidencia técnica estructurada; en el libro operativo sólo aparecen las diferencias que requieren consulta o seguimiento de un pronunciamiento todavía pendiente. No generes un Excel de inventario adicional.
---
## 15. Plan de modificaciones y límites de actuación
Comprueba en el diccionario vigente el campo:
COMENTARIOS DISTRIBUIDORA SOBRE INCONSISTENCIA DE COMUNAS
Las referencias históricas son BO en Consolidado SEC y AO en la base ligera. No fijes posiciones sin verificar la estructura real.
El plan debe incluir:
- Consulta y casuística.
- C25 y campo.
- Identidad enviada, recibida y de cálculo.
- Regla de correspondencia.
- Evidencia y candidatos descartados.
- Comentario anterior íntegro.
- Comentario posterior íntegro.
- Cláusulas incorporadas, retiradas y preservadas.
- Literal y fuente.
- Justificación.
- Estado de recepción, curso y preparación.
- Acción o reserva.
Distingue:
- NO APLICA propuesto.
- Incorporación.
- Sustitución.
- Retiro parcial G2.
- Ratificación sin escritura.
- Preservación.
- Reserva.
- Manual sin escritura automática.
- Insuficiente.
- Seguimiento documental.
No modifiques automáticamente:
- Distribuidora, S/E, barra, paño o alimentador.
- Comuna física.
- Tipo de cliente.
- Clientes, potencias, horas o energías.
- Fórmulas.
- Comentarios de otros ejes.
- Altas o bajas de consumo.
Las propuestas manuales LD y MAITENES no autorizan cambios eléctricos.
Es obligatorio materializar los cambios acreditados en la copia de desarrollo de `02A BD Consolidado de trabajo.xlsx` (no crear una base ligera candidata separada). Identifica el corte, antes/después y el estado de revisión en el manifiesto y maestro. No presentes esa copia como base oficial aprobada. Aplica sólo el campo de comentarios de Comunas acreditado en el diccionario del 02A; no deduzcas que AO/BO son las posiciones actuales. Comprueba la correspondencia de C25 y la huella de los valores anteriores inmediatamente antes de escribir. Si un destino no coincide, no lo fuerces y registra la reserva. La misma base común será acumulativa en los siguientes subhitos. Además del campo original CO, la única extensión permitida son las cuatro columnas auxiliares descritas en 0.6; no cambiar campos de cálculo, exportar esos metadatos ni añadir una columna de comentario posterior.
---
## 16. Evidencias de revisión y casos de ingeniería (sin libros operativos adicionales)
### 16.1. Validación de automatismos
Conservar el objetivo metodológico del catálogo de diez tratamientos y las condiciones, exclusiones, ejemplos y correspondencias G3-A/G2-A/B. Generar evidencia técnica acotada y navegable (JSON/CSV, Markdown o formatos ya usados por el paquete técnico) que permita auditar un ejemplo real por distribuidora que presente cada casuística, más variantes materialmente distintas. Incluir respuesta original completa, comentario antes y después completo, acción exacta sobre 02A, maestro habitual y consultas, fuentes y decisión. Diferenciar ratificación sin escritura, pendiente, aprobación conceptual, implementación y validación de resultado. No inventar aprobaciones.
No crear ni publicar un nuevo libro de validación de automatismos. Su evidencia detallada se conserva para la auditoría posterior; el índice compacto y resumen cuantitativo se incorporan en la única hoja `Casuísticas CO` del maestro existente, conforme a 0.7. Las aprobaciones de ingeniería siguen separadas de la ejecución.

### 16.2. Casos manuales e insuficientes
El maestro de gestión es el punto de acceso único al estado y antecedentes de los casos manuales. Mantén los G1-A (tres Manual), G1-B (dos Insuficientes con posible actividad LD), G3-B (VILLA DULCE), G3-C (MAITENES) y seguimiento G1-C vigente. No crear libro manual separado ni una tercera hoja en el libro de consultas. Por caso enlazar al antecedente completo recuperable en evidencia técnica y, donde sea viable sin romper el diseño vigente, exponer en el maestro la pregunta concreta, pendiente y fundamento. Si hay varias consultas o destinos, preservar el detalle auxiliar y el estado parcial por consulta, no cerrar el padre prematuramente.
Conservar: pregunta original, identidad enviada y vigente, C25 y origen, H/E/C y comunas consultadas, respuesta campo a campo, cartas, comentarios completos, registros y magnitudes con unidades, alternativas, pregunta al ingeniero y estado real. Los antecedentes deben poder consultarse sin reconstruir manualmente el caso. Mantener las decisiones de ingeniería como pendientes; no precargar una conclusión técnica aprobada. No convertir una actividad manual en una nueva consulta a la Dx. salvo que el criterio de negocio y su alcance lo exijan.

### 16.3. Vacíos y ceros
En evidencia visual, un campo realmente vacío puede mostrarse como «(Dx. no llena este campo)» conservando el literal vacío en los datos. Distingue campo vacío, cero numérico, literal «No Aplica», acción propuesta NO APLICA e información efectivamente insuficiente.
---
## 17. Universos y conciliación de cantidades
Utiliza el corte aprobado como verdad operativa. En V8.2.1, el eje CO tiene 1.057 DXQ (578 G1 + 479 G3), 1.055 respuestas acreditadas, dos pendientes de recepción, 1.049 automáticas potenciales, seis Manual, cero Insuficiente y dos Sin respuesta en la clasificación previa; 1.036 preparaciones y 13 reservas. Verifica estas cifras sobre el canon, sin forzarlas. Genera un delta individualizado por DXQ y por DXI/C25/acción con justificación, y concilia estados independientes. La proyección posterior de este apartado (1.049/5/2/1) corresponde a las nuevas definiciones, no al estado previo; Villa Dulce puede tener curso Manual y recepción pendiente. Los G2 no pertenecen al universo de 1.057 DXQ. El universo transversal H1 consta de 2.145 DXI, 2.378 DXQ y 7.656 C25. Conserva identidades y denominadores; nuevas consultas en borrador se cuentan aparte. Las siguientes cifras son referencias históricas.
V8.1
- G1: 578 consultas.
- G3: 479 consultas.
- Total emitido: 1.057.
- Respuestas acreditadas: 1.052.
- Automático potencial: 1.046.
- Preparación acreditada: 1.033.
- Preparación bloqueada: 13.
- G2: 82 inconsistencias y 99 diferencias históricas, fuera de las 1.057 consultas.
Tras las decisiones descritas, y antes de incorporar DESA/Litoral, la proyección de curso era:
Curso	Cantidad
Automático potencial	1.046
Manual	5
Insuficiente	2
Pendiente de incorporar respuesta	4
Total	1.057
Los pendientes de recepción eran cinco porque VILLA DULCE tenía curso Manual sin respuesta acreditada.
Si se acreditan las tres respuestas DESA/Litoral, sin otros cambios:
- El universo histórico continúa en 1.057.
- Las respuestas acreditadas pasan a 1.055.
- Quedan dos pendientes de recepción: LA OBRA y VILLA DULCE.
Si además las tres cumplen los criterios automáticos, la proyección de curso es:
1.049 automáticas / 5 Manual / 2 Insuficientes / 1 pendiente.
Es una proyección condicionada. No fuerces esos resultados ni repitas el incremento si ya está incluido en el Hito 1 aprobado.
Otros controles:
- Las 13 G3 ya forman parte de las 1.046 automáticas potenciales: liberarlas aumenta preparación, no agrega trece automáticas.
- Los 39 C25 candidatos no equivalen necesariamente a 39 escrituras.
- Las cuatro reservas G2 no son cuatro consultas nuevas.
- Las excepciones históricas corresponden a 18 fichas y 24 consultas, más cuatro diferencias G2.
- Una consulta con varias casuísticas o destinos debe contarse una sola vez en el universo de consultas.
- Las actividades manuales asociadas a una respuesta Insuficiente no duplican su clasificación.
---
## 18. Pruebas y auditoría obligatorias
Implementa pruebas positivas y negativas que verifiquen comportamiento de negocio.
G1
- Igualdad H=C con diferencias ortográficas.
- Adición, exclusión y separación H/E.
- Listado válido con diferencias no respaldadas.
- Respaldo parcial por comuna.
- CAMILA como positivo contextual.
- Respuesta expresamente parcial que no acredita ausencia.
- E parcial con afectación positiva ausente de C.
- H=C con otra afectación declarada pendiente.
- Temporalidad actual frente al 25-F.
- Comentario contradictorio.
- Oraciones adicionales neutrales que no alteran indebidamente la clasificación.
- Negaciones que sí cambian el significado.
- Homonimias y titularidad.
- DESA/Litoral sin duplicación de ingesta o consultas.
- Guion inequívoco de Litoral.
- Campos opcionales vacíos.
G3
- 06-A conserva literalmente.
- 06-B incorpora en NO APLICA y preserva otras comunas.
- Una misma consulta con ratificaciones e incorporaciones en destinos diferentes.
- Causales 07 y 08 específicas.
- Comentario compartido con causales iguales y diferentes.
- Afectación informada que contradice ausencia.
- G3-A permite las divergencias autorizadas.
- Varios C25 legítimos no generan reserva por pluralidad.
- LLUTA: alcance general acreditado sobre diez registros y variante con reserva de un grupo.
- BOCATOMA y LO MARTINEZ permanecen intactos.
- MANUEL MONTT no modifica horas ni genera escritura artificial.
- MALLERMO no extiende G3 automáticamente a PICHILEMU.
- VILLA DULCE Manual sin ratificación inventada.
- MAITENES Manual, CPPH 0 conservado y sin duplicación automática.
G2
- Retiro único y parcial.
- Coexistencia con G3.
- Observación ya ausente.
- CALDERA frente a LA CALERA.
- Contexto frente a destino.
- Cláusula inseparable.
- ALEMANIA y LLUTA con composición.
- TREBOL SUR: seis LD válidos, conservación de OSORNO cuando no esté acreditado su retiro.
- CRUCERO: conservación de RIO NEGRO.
- Homónimo de otra S/E rechazado.
Integridad transversal
Comprueba:
- Una propuesta consolidada por C25/campo.
- IDs estables.
- Ninguna consulta duplicada.
- Independencia del orden de composición.
- Idempotencia.
- Comentarios completos y sin cláusulas perdidas.
- Ausencia de afirmaciones no sustentadas.
- Preservación de datos eléctricos, fórmulas y otros ejes.
- Coherencia entre canon, planes, libros y reportes.
- Separación de propuestas, aplicaciones y cierres.
- Regresiones pertinentes del Hito 1 aprobado.
La auditoría debe buscar falsos automáticos y oportunidades de automatización desaprovechadas. No se limita a confirmar que las cantidades coinciden. Añadir los ensayos específicos de 0.9 (metadatos de 02A, compatibilidad estructural, resultado automático y catálogo de 03), con reconciliación entre C25 únicos, acciones, DXI y DXQ. La prueba de reejecución debe preservar `Valor anterior CO` y `Aplicación CO` cuando la escritura histórica de desarrollo sigue acreditada.
---
## 19. Entrega, publicación y documentación
Los únicos productos operativos específicos son (1) el `02A BD Consolidado de trabajo.xlsx` de desarrollo, con el automatismo efectivamente materializado, y (2) el `Libro de nuevas consultas de Comunas.xlsx` de dos hojas. Actualizar también el `03 Libro maestro de gestión.xlsx` transversal, sin crear un maestro por eje, con el `Resultado automático` detallado y la única hoja nueva `Casuísticas CO`. El 02A incluirá las cuatro columnas auxiliares de 0.6; no duplicar el comentario vigente. No crear libros adicionales de validación, inventario, correspondencias, planes, bases candidatas o manuales. El informe técnico, el plan estructurado, matriz de correspondencia, inventarios, código, pruebas, manifiesto y evidencia de casos son respaldos técnicos, no productos operativos adicionales. Agrúpalos de manera reutilizable y localizable. No duplicar insumos que no cambiaron. No obligar al usuario a operar sobre evidencias técnicas para gestionar las consultas.

Publica en `resultados/desarrollo/` una carpeta identificable de Hito 2/H2.1 Comunas, con las copias de 02A y 03 y el libro de dos hojas, más evidencia técnica agrupada si corresponde. Reutiliza una carpeta vigente si ya existe y no colisiona; no sobrescribas H1 aprobado ni entregables ajenos. Identifica en el manifiesto qué 02A y 03 son el corte vigente de desarrollo común para la futura continuidad, no tres copias operativas independientes por eje. Los libros 01 y 02 se conservan como referencias; el 04 histórico no se presenta como reporte H2.1 actualizado si no se regeneró. No generar un nuevo libro de reportes de Comunas.

Ejecuta los controles antes y después de publicar; descarga y verifica huellas, tamaños, estructura, valores, fórmulas, navegación y enlaces relativos/estables en la medida correspondiente. No publiques datos corporativos en destinos no autorizados. Registra IDs de Drive, SHA-256, rutas, corte de fuentes y código, diferencias y pruebas en un manifiesto H2.1, junto con limitaciones, pendientes y evidencias. Usa GitHub para versionar código, pruebas, reglas, decisiones, documentación, manifiestos y evidencia portable pertinente siguiendo AGENTS.md. Según la regla de publicación de 0.5, publica también los tres archivos operativos de este corte (02A, libro de dos hojas y 03 actualizado) en GitHub desarrollo y Drive, con rutas y huellas equivalentes; identifica y justifica toda excepción autorizada. No hacer sincronizaciones masivas de todo el proyecto.

Actualiza README, ESTADO, REGLAS, DECISIONES y DATOS según corresponda. Versiona la especificación funcional en `docs/reglas_negocio/comunas_tratamiento_automatico.md` o ruta vigente equivalente, preservando las decisiones y ejemplos. Registra la división H2.1/H2.2/H2.3, la arquitectura de base común + maestro común y los dos productos operativos. Documenta las cuatro columnas auxiliares por eje de la ligera, la semántica binaria de aplicación, el respaldo original preservado, el uso de `Resultado automático` y el catálogo por eje dentro del maestro sin añadir columnas. Mantén los campos y hojas de H2.2/H2.3 como diseño futuro, no como trabajo implementado. Registra en AGENTS la obligación de preservar este esquema, actualizar el catálogo y la trazabilidad y conciliar resultados al ejecutar futuras automatizaciones, además de la regla de publicación de 0.5; actualiza el diccionario y el contrato de 02A conforme al alcance autorizado. Cumple AGENTS.md y el protocolo de continuidad: actualizar `docs/CONTINUIDAD_NEGOCIO_25F.md` al comenzar con el corte comprobado, durante decisiones/resultados materiales y antes de terminar; distinguir aprobado, implementado, verificado, publicado, aplicado y cierre. Incluir qué queda por validar, siguiente acción autorizada (auditoría/revisión del candidato), y referencias persistentes. Si no se pudo persistir, declararlo y entregar texto recuperable. No reescribir los fundamentos históricos ni marcar como aprobado lo que está en revisión.

Publicar commits relacionados en `desarrollo`, con verificación de concurrencia y readback remoto. No hacer merge, no abrir PR de cierre ni modificar main en esta ejecución. No iniciar H2.2/H2.3. La solicitud posterior del usuario autorizará, cuando corresponda, consolidar H2.1 en main.
---
## 20. Criterios de aceptación y cierre del encargo
El trabajo debe permitir revisar directamente:
- Qué respondió la distribuidora.
- Cómo se interpretó.
- Qué diferencia se respalda.
- En qué C25 se propone actuar.
- Qué comentario quedaría.
- Qué se preserva.
- Qué queda pendiente y por qué.
No se acepta:
- Reproducir solamente el diagnóstico antiguo.
- Mantener reservas sólo porque existían en V8.1.
- Liberar destinos por homonimia.
- Confundir pluralidad de registros válidos con ambigüedad.
- Respaldar una ausencia no acreditada.
- Exigir E completa para reconocer una afectación positiva.
- Convertir cobertura actual en cobertura histórica sin evidencia.
- Atribuir a la Dx. afirmaciones provenientes únicamente del cálculo.
- Reconsultar diferencias respaldadas o duplicar consultas pendientes.
- Agregar nuevas observaciones pendientes de G1 a la planilla.
- Retirar cláusulas ajenas.
- Reescribir respaldos equivalentes sin necesidad.
- Cambiar identificación eléctrica o consumos.
- Usar respuestas de otra Dx. para cerrar los G1 de CGE.
- Automatizar VILLA DULCE o MAITENES contra las decisiones acordadas.
- Entregar manuales sin antecedentes completos.
- Confundir preparación con aplicación o cierre.
Al terminar, informa:
1.	Línea base utilizada.
2.	Cambios implementados respecto de ella.
3.	Resultados por casuística y distribuidora.
4.	Escrituras efectivamente ejecutadas en 02A y ratificaciones sin escritura: C25 únicos, acciones por cláusula y estado de aplicación; comprobación de los valores anteriores y de la reejecución.
5.	Reservas liberadas y reservas residuales concretas.
6.	Consultas nuevas preparadas y duplicados evitados.
7.	Casos manuales e insuficientes con antecedentes completos.
8.	Pruebas ejecutadas y resultados.
9.	Ubicación de los productos.
10.	Qué queda pendiente para validación de ingeniería y aplicación operativa.
11. Resultados del nuevo catálogo Casuísticas CO, calidad del campo Resultado automático, controles de los cuatro campos de trazabilidad y preservación de campos humanos y otros ejes.
12. Regularización H1: archivos faltantes incorporados, conciliación del maestro, inventario y hashes de ambas plataformas, diferencias no resueltas, commit independiente y estado de main.
13. Matriz de aceptación con control, evidencia, resultado y limitaciones; enlaces a los tres productos y al punto de reanudación publicado.
Ejecuta la implementación y materializa el automatismo en los tres archivos de entrega (dos productos específicos, 02A y libro de consultas, más 03 existente actualizado). No te limites a otro plan ni a una clasificación diagnóstica. Informa los resultados reales de la ejecución, SHA de desarrollo, estado de main, enlaces y verificaciones. No fusiones a main; deja todo listo para la revisión independiente.
El propósito es resolver correctamente la falta de información original, aprovechar los respaldos recibidos, conservar la integridad del cálculo y concentrar la revisión humana en las decisiones que realmente la requieren.
