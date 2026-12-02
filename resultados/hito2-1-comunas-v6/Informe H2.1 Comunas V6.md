# H2.1 Comunas V6

Candidata para auditoría independiente del EAF 089-2025, interrupción 2451. Implementación `3f571041ff9817d2f6711b4998ae589cec39ad24` sobre V5 `f5576ae`. La línea aprobada de `main` es H1 V8.2.1 `84c106d7`. [Carpeta V6](https://drive.google.com/drive/folders/1wdXcRHsqd8nwMKv1N7YjAJCG35AGTzWN) · [Manifiesto](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/manifiestos/hito2-1-comunas-v6.json) · [Memoria de continuidad](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/docs/CONTINUIDAD_NEGOCIO_25F.md)

## Resultados

| Medida | Resultado V6 |
|---|---:|
| C25 del universo | 7.656 |
| Fichas CO anteriores / vigentes | 857 / 984 |
| G2 internos con ID adicional | 127 |
| DXI históricos G2 reutilizados / identidades G2 nuevas | 82 / 45 |
| Observaciones G2 en BO H1 / C25 con gestión G2 | 511 / 512 |
| Diferencias G2 por ficha y comuna | 164 |
| C25 con antecedente del inventario histórico de 99 diferencias | 272 |
| Cambios V5→V6 en AO / AV | 59 / 529 |
| AO con corrección vigente frente a H1 | 3.926 |
| DXQ históricas emitidas | 1.057 |
| Filas de trabajo en Consultas | 31 previas + 127 internas |

En 511 C25 se retiró una observación G2 frente a H1. En C25-5150 se ratificó que la observación no figuraba en AO. Frente a V5 hubo 47 retiros G2, 11 escrituras adicionales CO-08 y una reversión del RE EMELCA a su comentario original. Los 187 respaldos CO-03 Enel y las cláusulas de otros casos protegidos conservaron su texto. En total, 977 C25 contienen texto distinto de NO APLICA.

V5 registraba 237 actuaciones sin AV, 222 con BD aplicado entre ellas, y 64 C25 con Pendiente como curso. V6 individualiza todo el universo observado, restituye siete AV de H1, separa los candidatos excluidos y elimina Pendiente del tratamiento. Permanecen diez CEN G1 de pronunciamiento pendiente, incluido el RE de EMELCA. El paquete identifica los diez por C25. Las correcciones válidas vigentes se miden frente a H1. Dieciocho marcas V5 que ya mostraban AO idéntico a H1 se conciliaron sin contabilizarlas como aplicación vigente.

El mapa completo de los 127 CO contiene DXI, referencias GC, claves, comunas, C25 y números de fila en ambos libros. Por ejemplo, HIJUELAS C25-4631 tiene AV `CO-934`, maestro fila 935, consulta fila 113 y referencia GC-AF5D72D545, G2_Comunas_Sobrantes!142, ficha D-522DAA2FF019. Su AO permanece NO APLICA. En los casos con otros respaldos, el retiro G2 se puede comprobar por cláusula.

## Productos

| Archivo | Drive | GitHub |
|---|---|---|
| 02A BD Consolidado de trabajo.xlsx | [Abrir](https://drive.google.com/file/d/1n-l5kYJHt_LrrkJKtbqtdry6tRYGD-yC/view) | [Abrir](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/resultados/hito2-1-comunas-v6/02A%20BD%20Consolidado%20de%20trabajo.xlsx) |
| 03 Libro maestro de gestión.xlsx | [Abrir](https://drive.google.com/file/d/1rv6Kopl9CtlfVDnt-LMMeDAQcpUJYN8M/view) | [Abrir](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/resultados/hito2-1-comunas-v6/03%20Libro%20maestro%20de%20gesti%C3%B3n.xlsx) |
| Libro de nuevas consultas de Comunas.xlsx | [Abrir](https://drive.google.com/file/d/1kUEMGSB7quVYoAkHInadMQbd2x3gTxmD/view) | [Abrir](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/resultados/hito2-1-comunas-v6/Libro%20de%20nuevas%20consultas%20de%20Comunas.xlsx) |
| Planilla de registros propuestos para incorporación.xlsx | [Abrir](https://drive.google.com/file/d/1i_oA4ivizGVXlTne2KGSbgSwc6UcVKRX/view) | [Abrir](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/resultados/hito2-1-comunas-v6/Planilla%20de%20registros%20propuestos%20para%20incorporaci%C3%B3n.xlsx) |
| 01 Consolidado de respuestas.xlsx | [Abrir](https://drive.google.com/file/d/19jZSWqP7y4XH2Zpjt_03rOkWF3GNS0e5/view) | [Abrir](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/84c106d7/resultados/hito1-v8-2-1/01%20Consolidado%20de%20respuestas.xlsx) |

Para seguir los vínculos relativos del maestro, guardar copias de los libros y el ZIP técnico en el mismo directorio local.

## Correspondencias G3

| Origen | Ficha correcta | C25 | AO V5 → V6 y alcance |
|---|---|---|---|
| CO-010 | CO-010 | C25-7086, C25-7087, C25-7088, C25-7089 | Respecto a la falta de las comunas LA ESTRELLA, PAREDONES la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red. → NO APLICA. Consultas CO-010-01, CO-010-02. |
| CO-011 | CO-011 | C25-1975, C25-1976, C25-1977, C25-1978 | Respecto a la falta de las comunas LA ESTRELLA, PUMANQUE, SANTA CRUZ la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red. → NO APLICA. Consultas CO-011-02, CO-011-03, CO-011-01. |
| CO-016 | CO-015 | C25-0269, C25-0270 | Respecto a la falta de la comuna FLORIDA la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red. → NO APLICA. Consultas CO-015-01. |
| CO-281 | CO-281 | C25-0751 | Respecto a la falta de las comunas GORBEA, LONCOCHE la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red. → NO APLICA. Consultas CO-281-02, CO-281-01. |
| CO-047 | Excluido | C25-6320 | NO APLICA → NO APLICA. Consultas CO-047-01. |
| CO-083 | Excluido | C25-0165 | NO APLICA → NO APLICA. Consultas CO-083-01. |
| CO-219 | Excluido | C25-0452 | NO APLICA → NO APLICA. Consultas CO-219-03, CO-219-02, CO-219-01. |

CENTRAL y CHILLANCITO preservan sus nombres físicos. Los comentarios de transferencias de LONGOTOMA en destinos válidos se conservaron. La base habitual incorpora las rectificaciones faltantes de NANCUL y delimita el nuevo alcance de las demás consultas.

## Decisiones para conversar

| Ficha | Instalación y destino | Antecedente y actuación | Pregunta |
|---|---|---|---|
| CO-002 · Manual | CEC, LA OBRA, S/E 469, barra 1450, paño 16699. C25-5543, C25-5544. Comuna física CURICO. | CO-002-01 (pendiente). Recuperar pronunciamiento de LA OBRA y conciliar la reserva de paño antes de actuar. Gestión humana en G y antecedentes preservados. | ¿Qué pronunciamiento documentado de CEC corresponde al paño de LA OBRA y acredita su cobertura habitual? |
| CO-036 · Manual | CGE, LOS MOLLES, S/E 2163, barra 1644, paño 28928. C25-5855. Comuna física MONTE PATRIA. | CO-036-01 (acreditada). La respuesta aporta cobertura para la ficha emitida. La identidad de los registros de cálculo sigue sin acreditarse y la observación no se resuelve en esos C25. AO de origen conservado, vínculo H1 restituido. | ¿La respuesta de MONTE PATRIA de la S/E 2163 puede aplicarse a C25-5855 de la S/E 578? ¿Qué antecedente concilia ambas identificaciones? |
| CO-054 · Manual | CGE, NINQUIHUE, S/E 826, barra 1055, paño 31225. C25-4981, C25-4982. Comuna física SAN CARLOS. | CO-054-01 (acreditada). Conciliar titularidad de NINQUIHUE y registros LD. Sólo evaluar RE de CGE en COCHARCAS. Gestión humana en G y antecedentes preservados. | ¿Quién acredita la titularidad de NINQUIHUE y cuál candidato RE de CGE en COCHARCAS, si existe, corresponde a los LD? |
| CO-132 · Manual | CGE, LONCOCHE, S/E 472, barra 214, paño 1079. C25-0819. Comuna física LONCOCHE. | CO-132-01 (acreditada). Conciliar titularidad de LONCOCHE. Evaluar HUISCAPI como candidato CGE en la misma S/E. Gestión humana en G y antecedentes preservados. | ¿Quién acredita la titularidad de LONCOCHE y corresponde evaluar HUISCAPI para los LD en la misma S/E de CGE? |
| CO-187 · Insuficiente | CGE, FRONTERA, S/E 710, barra 871, paño 33225. C25-3799, C25-3800, C25-3801, C25-3802. Comuna física CERRILLOS. | CO-187-01 (acreditada). ARICA no responde por la ficha PANAMERICANA/FRONTERA/CERRILLOS. Revisar homonimia LD. Gestión humana en G y antecedentes preservados. | ¿Cuál es el titular y el respaldo de cobertura del LD en PANAMERICANA/FRONTERA/CERRILLOS frente a la respuesta de ARICA? |
| CO-209 · Insuficiente | CGE, CAMILO HENRIQUEZ, S/E 833, barra 1065, paño 30408. C25-5021. Comuna física PUENTE ALTO. | CO-209-01 (acreditada). S/E ANDALIEN/CONCEPCION no responde por PUENTE ALTO (TEC)/CAMILO HENRIQUEZ. Revisar homonimia LD. Gestión humana en G y antecedentes preservados. | ¿Qué instalación y respaldo corresponden al LD PUENTE ALTO (TEC)/CAMILO HENRÍQUEZ frente a la respuesta ANDALIÉN/CONCEPCIÓN? |
| CO-255 · Manual | CGE, CANADA, S/E 724, barra 963, paño 4365. C25-4358, C25-4359, C25-4360. Comuna física LA FLORIDA. | CO-255-01 (acreditada). Conciliar titularidad de CANADA. Sólo evaluar RE de CGE en SANTA RAQUEL. Gestión humana en G y antecedentes preservados. | ¿Qué antecedente acredita la titularidad de CANADA y permite identificar un RE de CGE en SANTA RAQUEL? |
| CO-282 · Manual | Chilquinta, VILLA DULCE, S/E 788, barra 1018, paño 4602. C25-4694, C25-4695, C25-4696. Comuna física VIÑA DEL MAR. | CO-282-01 (pendiente). ¿Basta el respaldo vigente de QUILPUE o corresponde recuperar una respuesta, complementarlo o evaluar afectación? Propuesta disponible con el paño recibido y posibles solapamientos. La decisión de consumo sigue abierta. | ¿La fila de QUILPUÉ corresponde al paño 4602 o al 23757 y se solapa con C25-4694? ¿Basta el respaldo vigente? |
| CO-285 · Manual | Chilquinta, MAITENES, S/E 794, barra 1030, paño 4658. C25-4806, C25-4808, C25-4809. Comuna física QUINTERO. | CO-285-01 (acreditada). ¿Incorporar, rectificar o abrir el RE de PUCHUNCAVI? Conciliar 2,87 MW, tres clientes y CPPH 0 sin duplicarlos. Propuesta disponible con el paño recibido y posibles solapamientos. La decisión de consumo sigue abierta. | ¿La propuesta de PUCHUNCAVÍ requiere alta, rectificación o apertura sin duplicar los 2,87 MW de C25-4806, conservando el CPPH informado de 0? |
| CO-337 · Manual | Emelca, EMELCA 52C4, S/E 777, barra 2775, paño 25729. C25-6828, C25-6829, C25-6830, C25-6831. Comuna física CASABLANCA, SIN INFORMACION. | CO-337-01 (acreditada). Listado habitual acreditado. Resolver la observación G1 y gestionar las diferencias con su propia evidencia. Cobertura CASABLANCA de tres LD preservada. RE con comuna física sin información y AO de origen. | ¿Qué comuna corresponde al RE con SIN INFORMACION y qué antecedente confirma su identidad frente a los tres LD de CASABLANCA? |
| CO-378 · Manual | Enel Distribución, HELSBY, S/E 676, barra 1030, paño 33438. C25-4801, C25-4802, C25-4803, C25-4804, C25-4805. Comuna física LAS CONDES. | CO-378-01 (acreditada). La respuesta aporta cobertura para la ficha emitida. La identidad de los registros de cálculo sigue sin acreditarse y la observación no se resuelve en esos C25. AO de origen conservado, vínculo H1 restituido. | ¿Qué antecedente valida que el paño 33438 de la S/E 676 informada corresponde a los cinco C25 de la S/E 794? |

**C25-6729, SAN JAVIER NIRIVILO, coordinado 114, S/E 1613, barra 2484 y paño 32851.** Se preservó el CEN G1 de H1. El canon carece de un vínculo DXI/DXQ para este C25. La ficha CO-166 corresponde a otra distribuidora. El antecedente quedó como Manual para discusión en la hoja Casuísticas CO, con AV y BB:BE vacíos. La ampliación aprobada de filas del maestro abarca G2. ¿Existe una solicitud o un pronunciamiento para este alimentador, empresa y paño que permita identificar el caso?

Los archivos de evidencia conservan las respuestas y fuentes por caso, el AO H1/V5/V6 y los hechos de cálculo. El balance operativo es cero altas, cero cierres y cero exportaciones al motor. EnS corregida **NO CALCULADO**.

## Matriz de aceptación

| Control | Resultado verificado o pendiente | Evidencia |
|---|---|---|
| G2 histórico completo | 511 observaciones BO originales y un C25 adicional de inventario ya sin observación. 99 diferencias de 82 DXI contrastadas. Se retiraron las 47 cláusulas CEN G2 aún presentes en V5, preservando lo coexistente. | auditoría-v6.json; reconstrucción-claves-g2-v6.json |
| Nuevos IDs y maestro | 127 fichas internas CO-858 a CO-984. Reutilizados 82 DXI históricos y 45 identidades persistentes nuevas. Se añadieron al final del maestro. | casos-internos-g2-v6.json; registro-co-g2-v6.json |
| Libro de consultas | Dos hojas con 31 registros previos y 127 inscripciones internas como Sobrante, para 158 filas. No hubo alcance duplicado con las seis filas previas de sobrantes. 1.057 DXQ históricas. | auditoría-v6.json; casos-internos-g2-v6.json |
| AV y BB:BE | Los 237 C25 de V5 sin AV y sus 222 BD aplicados se conciliaron. Se restablecieron los siete IDs de H1. Cero gestiones sin AV ni IDs ficticios. Los tres candidatos de contexto carecen de metadatos. | censo-v6.json; observaciones-v5-conciliadas-v6.json |
| G3 | Cotejados y confirmados 11 destinos y tres exclusiones. Conservados los 39 destinos G3-A. Se anotó el alcance CO-08 en cobertura interna. | correspondencias-g3-v6.json; auditoría-v6.json |
| Tratamiento y estado | Cero Pendiente como curso. Se revisaron los 64 C25. Nueve casos Manual y dos Insuficiente tienen pregunta en G. El antecedente G1 sin ficha se conserva en el catálogo. | preguntas-manuales-v6.json; 03 |
| Aplicación | 3.926 AO materializados distintos de H1. Una reversión pura se marca NO APLICADO. Se conserva BE original en toda actuación. | censo-v6.json; contrato-v6.json |
| AO | 59 cambios frente a V5: 47 retiros de cláusulas G2, 11 destinos CO-08 y una reversión para el RE de EMELCA. La auditoría comparó todo AO fuera de ese conjunto, incluidos 187 respaldos CO-03 Enel. | auditoría-v6.json; censo-v6.json |
| Integridad | 7.656 C25, 122.496 fórmulas de registros, 39 partes protegidas y relaciones OOXML exactas de H1. Una alteración provocada de paño se rechazó. | auditoría-v6.json; pruebas-v6.log |
| Funcionalidad | Pendiente de aceptación del usuario en Excel de escritorio. La tabla, encabezados y fórmulas se inspeccionaron por OOXML. | auditoría-v6.json; procedimiento en este informe |
| Maestro | 984 valores G visibles. Las 857 filas originales preservan los vínculos y aportes humanos. Los nuevos enlaces resuelven en sus filas del libro de consultas. | prosa-v6.json; auditoría-v6.json; 03 |
| Idempotencia | Segunda ejecución desde V6 con cero cambios por escribir. Mismo registro de IDs y G, mismas filas y alcances. Se preservaron aportes humanos insertados en copia. | pruebas-v6.log |
| Publicación | Carpeta V6 independiente. Huellas y verificación de descarga en el manifiesto. Las carpetas y cortes previos conservan sus referencias. | manifiestos/hito2-1-comunas-v6.json |

## Pruebas ejecutadas y validación funcional

Pasaron las 33 regresiones enfocadas V3–V5 en sus cortes. La ejecución inicial también incluyó tres variantes V6 y omitió la clase de productos V6 por falta de variables de ejecución. La ejecución dedicada posterior completó las ocho pruebas V6 sobre la candidata real, incluida la clase omitida. Se conservaron los aportes F2, H2, I2, J2 y K2 del maestro, la respuesta AD6 de consultas y todo el registro de IDs. Se verificaron 262 filas del CSV de auditoría contra las copias de H1 y V5.

La 02A se proyectó desde H1, conservando las relaciones originales. Las nueve hojas y sus seis ocultas coinciden. AQ, AT y AU conservan 7.656 fórmulas cada una y cero errores de referencia almacenados en ambos cortes. BA4 y la tabla identifican BA como ID registro. La tabla y el filtro de la candidata abarcan A4:BE7660. El entorno Linux carece de Excel nativo. **La validación funcional en Excel queda pendiente de aceptación del usuario.** La inspección OOXML no determina la causa de los síntomas observados.

1. Descarga los XLSX originales de H1 y V6 y guarda copias en un directorio de ensayo. Ábrelas en Excel de escritorio y registra si aparece un aviso de reparación. [02A H1](https://drive.google.com/file/d/1tzOolif844xWgkZr-Ve80MivJfJBPIjb/view)
2. En BD Consolidado verifica AV, BA y los encabezados BB:BE. Revisa AQ, AT y AU con los mismos C25 en ambas copias, antes y después de recalcular. En Excel para Windows, `Ctrl+Alt+F9` fuerza el recálculo de todos los libros abiertos. Comprueba los filtros y las hojas auxiliares.
3. Guarda y reabre las copias. Abre el maestro V6 desde el directorio de ensayo, comprueba la prosa de G y sigue los enlaces de CO-380 hacia el 01 y de CO-934 hacia la consulta interna. Registra cualquier error nuevo y su C25, columna y momento de aparición.

El siguiente paso es la auditoría independiente, la prueba de funcionalidad y la conversación sobre los casos Manual.
