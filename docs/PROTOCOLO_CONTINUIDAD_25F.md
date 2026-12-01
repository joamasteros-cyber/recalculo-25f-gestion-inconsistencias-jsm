# Protocolo de continuidad del proyecto 25-F

## 1. Propósito y ubicación

Este protocolo establece cómo conservar el conocimiento necesario para continuar el proyecto cuando cambie la persona o IA que trabaja en él, se abra otro chat o se interrumpa una sesión.

La memoria principal es [CONTINUIDAD_NEGOCIO_25F.md](CONTINUIDAD_NEGOCIO_25F.md). Su ruta es única: `docs/CONTINUIDAD_NEGOCIO_25F.md`. No crear otra memoria paralela llamada `continuidad.md` con información divergente. Este protocolo se activa mediante las instrucciones de [AGENTS.md](../AGENTS.md).

La memoria debe permitir identificar qué se intenta lograr, por qué se adoptaron las reglas, qué se decidió, qué existe realmente, qué fue verificado y cuál es la siguiente acción autorizada. Su mantenimiento forma parte del trabajo ordinario del proyecto, aunque el usuario no lo repita en cada encargo.

## 2. Función de cada documento

| Documento | Responsabilidad |
| --- | --- |
| `AGENTS.md` | Instrucciones permanentes de trabajo, lectura y actualización obligatorias. |
| `docs/PROTOCOLO_CONTINUIDAD_25F.md` | Procedimiento de mantenimiento, reanudación y comprobación de la memoria. |
| `docs/CONTINUIDAD_NEGOCIO_25F.md` | Contexto de negocio, fundamentos, decisiones, casos, estado comprobado y punto de reanudación. |
| `REGLAS.md` y reglas de versión | Criterios de negocio aprobados, alcance y controles correspondientes. |
| `DECISIONES.md` | Decisiones y propuestas, responsable de la aprobación cuando conste, fundamento, estado y sustituciones. |
| `ESTADO.md` | Resumen ejecutivo del avance vigente, límites y pendientes. |
| `DATOS.md` y manifiestos | Fuentes, versiones, IDs, ubicaciones, hashes y relación entre entradas y productos. |
| Pruebas e informes | Evidencia de lo que se ejecutó y sus resultados o limitaciones. |

La continuidad enlaza estas fuentes y explica su relación. Debe conservar suficiente contenido de negocio para entenderlas sin el chat original. Los inventarios extensos y logs pueden permanecer en sus archivos de origen, con referencias estables.

La instrucción explícita más reciente del usuario se incorpora con su alcance y fecha. Si contradice una propuesta anterior, se marca la sustitución. Si un texto de continuidad contradice un artefacto, se registra la discrepancia y se verifica: no se cambia el artefacto para acomodarlo a la narración.

## 3. Inicio y reanudación de una sesión

Antes de decidir, implementar o auditar:

1. Leer `AGENTS.md`, este protocolo y la memoria de continuidad. Dar prioridad a su resumen vigente y último punto de reanudación; consultar los capítulos y fuentes del alcance de la tarea. En el primer ingreso al proyecto, comprender también sus fundamentos, unidades, hitos y decisiones históricas relevantes.
2. Comprobar rama, HEAD, estado de `main`, cambios locales y PR de trabajo. Comparar las referencias reales con las anotadas. No asumir que una referencia del último chat sigue siendo la más reciente.
3. Identificar la última acción verificada y persistida, las operaciones en curso y el siguiente paso autorizado. No repetir una carga, aplicación o publicación sólo porque el chat no recuerde su resultado.
4. Separar los pendientes de negocio, implementación, verificación, acceso y publicación. Continuar el trabajo independiente ya autorizado mientras se aclara un bloqueo que afecta sólo a una parte.
5. Si faltan documentos o enlaces, recuperar las fuentes disponibles y registrar lo que falta. Formular una pregunta sólo si una decisión imprescindible no puede resolverse con la evidencia y las instrucciones vigentes.

No hace falta releer todo el repositorio en cada turno. La lectura debe alcanzar lo necesario para que una nueva decisión no contradiga acuerdos o datos persistidos.

## 4. Cuándo actualizar

Actualizar la memoria al producirse un cambio material:

- Decisión o corrección explícita del usuario; criterio aprobado, descartado o reemplazado.
- Fuente nueva, respuesta recibida, nueva versión de un archivo o cambio de alcance.
- Implementación terminada, resultado de prueba, hallazgo o limitación de cobertura.
- Cambio de clasificación, universo, relación, preparación, tarea, aplicación o cierre.
- Publicación de un producto, cambio de ubicación, incidente de integridad o recuperación.
- Bloqueo, resolución de una dependencia o modificación del siguiente paso.
- Cierre de una unidad de trabajo, entrega, pausa prevista o consolidación de versión.

Registrar las decisiones cuando ocurren y los resultados cuando se comprueban. No posponer toda la actualización hasta el fin de un chat. Tras una fase larga, dejar un punto recuperable antes de comenzar la siguiente.

Una sesión exclusivamente de lectura que no produzca un cambio material no exige un commit vacío. Si el usuario pide no modificar archivos, respetarlo y entregar, cuando corresponda, el texto de continuidad pendiente de incorporar.

## 5. Estados que deben mantenerse separados

Una decisión y su ejecución pueden tener estados distintos. Usar campos separados cuando sea necesario:

- **Propuesto:** alternativa aún no aprobada.
- **Aprobado:** decisión autorizada para un alcance concreto.
- **Implementado:** existe código, configuración o documento que materializa la decisión.
- **Verificado:** se ejecutó un control identificado y se obtuvo el resultado registrado.
- **Publicado:** se comprobó la disponibilidad de la versión en el destino indicado.
- **Aplicado:** se ejecutó un cambio sobre la base operativa mediante el procedimiento autorizado.
- **Cierre verificado:** se comprobó el efecto exigido sobre la inconsistencia original.
- **Pendiente, bloqueado o reemplazado:** conservar el motivo, dependencia o decisión sucesora.

Aprobación de una regla no acredita implementación. Preparación de un tratamiento no acredita aplicación. Publicación de un Excel no acredita recálculo. Fusión de código no acredita cierre operativo. No inferir una aprobación de ingeniería de un mensaje del asistente o de la entrega de un libro para revisión.

## 6. Estructura de la memoria principal

Conservar los fundamentos, casuísticas, ejemplos y trazabilidad ya documentados. No sustituir el documento existente por un resumen corto. Organizarlo en dos niveles:

### 6.1. Inicio: estado vigente y punto de reanudación

Mantener un bloque compacto al comienzo, suficiente para orientar la siguiente sesión. Debe incluir:

| Campo | Contenido obligatorio |
| --- | --- |
| Última actualización | Fecha y hora conocidas, con zona `America/Santiago`; no inventar una hora no registrada. |
| Objetivo y etapa | Resultado buscado, Hito actual, versión y frontera con el trabajo posterior. |
| Corte comprobado | Rama y SHA de código realmente revisado; versión de reglas, canon/contrato y manifiesto. |
| Último resultado | Qué terminó y cómo se verificó. |
| Estado de entrega | Productos, ubicaciones y publicación efectivamente comprobada; PR o registro persistente para consultar su estado. |
| Decisiones vigentes | Últimas decisiones relevantes, su fuente y su estado de implementación. |
| Pendientes y bloqueos | Qué falta, motivo, dependencia y responsable sólo si está identificado. |
| Siguiente acción | Acción concreta, insumos, salida esperada y criterio para darla por terminada. |
| Límites | Qué permanece sin aprobar, sin aplicar o sin verificar. |
| Trabajo en curso | Copias o ramas usadas, operaciones pendientes y referencias necesarias para evitar repetirlas. |

Usar el SHA de una implementación o corte ya existente. Un documento no necesita contener el hash del mismo commit que lo crea. Para el resultado posterior de un merge, enlazar el PR o un registro de publicación verificable y comunicar el SHA real una vez conocido.

### 6.2. Cuerpo: conocimiento de negocio y transiciones

Conservar capítulos sobre propósito, unidades y claves, reglas por eje, razones de las decisiones, casos representativos, hipótesis descartadas, auditorías, fuentes y ruta de trabajo.

Mantener una bitácora breve de cambios materiales. Cada entrada debe permitir comprender qué se modificó y por qué. Marcar expresamente los criterios reemplazados y enlazar su sucesor. No presentar como vigentes dos decisiones incompatibles.

Si el historial crece demasiado, trasladar únicamente el detalle histórico a un archivo versionado y enlazarlo desde la memoria. Conservar en ella los fundamentos y acuerdos necesarios para actuar correctamente. No hacer una depuración que borre las razones de las decisiones.

## 7. Plantillas

### Punto de reanudación

```markdown
## Estado vigente y punto de reanudación

- Actualizado: <fecha/hora conocidas, America/Santiago>.
- Objetivo / etapa / versión: <resultado y alcance>.
- Código comprobado: <rama, SHA existente, PR>.
- Reglas y datos: <versión, manifiesto, canon/contrato, fuentes>.
- Último resultado verificado: <acción + evidencia + límites>.
- Decisiones vigentes: <decisión, procedencia, implementación>.
- Productos y publicación: <enlaces persistentes y estado comprobado>.
- Pendientes / bloqueos: <asunto, motivo y dependencia>.
- Siguiente acción autorizada: <acción, entrada, salida y aceptación>.
- Trabajo en curso: <referencias recuperables o ninguno>.
- No aplicado / no verificado: <límites relevantes>.
```

### Entrada de bitácora

```markdown
### <fecha> — <decisión o avance material>

- Cambio: <qué cambió>.
- Motivo y alcance: <por qué, qué incluye y qué deja pendiente>.
- Procedencia: <instrucción del usuario, fuente o evidencia verificable>.
- Estado de decisión: <propuesto, aprobado o reemplazado>.
- Estado de ejecución: <pendiente, implementado, verificado, publicado...>.
- Referencias: <IDs afectados, regla, archivo, SHA, prueba o manifiesto>.
- Reemplaza: <criterio anterior, si corresponde>.
- Consecuencia: <qué permite hacer y cuál es el siguiente paso>.
```

No dejar marcadores de plantilla en el resumen vigente final. Si una referencia no existe, indicar explícitamente qué falta y cómo recuperarla.

Si no existe una siguiente acción autorizada, indicarlo expresamente. Puede registrarse una propuesta para la siguiente sesión, identificada como pendiente de decisión; el punto de reanudación no crea por sí mismo una autorización.

## 8. Fuentes y trazabilidad

Conservar los identificadores DXI, DXQ, DXR, C25 y los ID comunes. Los subíndices de gestión son referencias auxiliares; no crean automáticamente nuevas inconsistencias o registros.

Para una conclusión basada en una respuesta, registrar archivo, versión o huella, hoja/fila o página, literal pertinente y relación con el caso. Separar el texto recibido, su interpretación y el tratamiento propuesto.

Para una decisión conversada, registrar la instrucción en lenguaje fiel y la fecha/contexto conocidos. Enlazar un chat o exportación sólo si se dispone de una referencia válida. Si no hay enlace estable, conservar el contenido suficiente en `DECISIONES.md` y enlazar ese registro. No inventar citas, autorías, aprobaciones o URLs.

Para productos, usar ID y URL persistente, versión y hash comprobado cuando corresponda. No guardar enlaces de descarga temporales, credenciales o tokens en los documentos.

Los conteos deben identificar su unidad: DXI, DXQ, filas físicas, subíndices, preparaciones o cierres. Explicar un delta, en lugar de forzar el número anterior.

## 9. Guardado, concurrencia y comprobación

Antes de guardar o publicar, releer los archivos que pudieron cambiar, comprobar la rama y conservar aportes concurrentes. Usar cambios localizados y revisar el diff. No sobrescribir toda la memoria desde una copia antigua.

Antes de finalizar una unidad de trabajo:

1. Comprobar que el resumen vigente refleja el trabajo real y que la bitácora registra el cambio material.
2. Cotejarlo con `ESTADO.md`, reglas, decisiones y manifiestos afectados.
3. Revisar rutas, enlaces y referencias críticas. Una ruta temporal sólo puede constar como apoyo provisional, con su situación explícita.
4. Guardar y, cuando esté autorizado y corresponda al encargo, publicar los documentos en `desarrollo`.
5. Comprobar la persistencia e indicar al usuario dónde quedó el punto de reanudación.

La fusión a `main` conserva el requisito de autorización expresa del proyecto. Este protocolo no concede autorización general para fusiones futuras.

Si falla la persistencia, informar qué no se guardó y entregar un bloque o archivo recuperable con lo realizado y el siguiente paso. No afirmar que un documento fue actualizado, publicado o fusionado sin comprobarlo.

## 10. Prueba de reanudación y aceptación

Antes de una entrega relevante, revisar la memoria sin depender del chat y contestar:

1. ¿Cuál es el objetivo actual y qué parte del proyecto queda fuera del encargo?
2. ¿Qué decisiones rigen y cuáles fueron reemplazadas?
3. ¿Cuál es el último código y producto comprobado, y dónde está su evidencia?
4. ¿Qué falta por decidir, implementar, verificar, publicar o aplicar?
5. ¿Cuál es el siguiente paso concreto autorizado y cómo se comprobará?

Si alguna respuesta depende únicamente del chat, completar el documento con esa información. No hace falta crear infraestructura nueva ni una suite de tests que sólo compruebe la presencia de palabras.

Este procedimiento conserva lo que se registra y verifica. La actualización se ejecuta durante las sesiones de trabajo; no presupone un servicio que escriba en segundo plano ni la recuperación automática de conversaciones que no llegaron a persistirse.
