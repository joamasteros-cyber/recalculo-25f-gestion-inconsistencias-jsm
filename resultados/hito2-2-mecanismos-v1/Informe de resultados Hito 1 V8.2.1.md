# Cierre del Hito 1 V8.2.1 · Recálculo 25-F

**EAF 089-2025, interrupción 2451. Corte del 1 de diciembre de 2026.** La entrega cierra el diagnóstico y la preparación de tratamientos. La aplicación al motor, el recálculo y la comprobación del cierre de las inconsistencias corresponden al Hito 2. La validación de ingeniería del catálogo ME permanece pendiente.

## Resultados

| Unidad | Corte V8.2.1 |
|---|---:|
| DXI únicos | 2.145, 55 de Alimentadores |
| DXQ emitidas | 2.378 |
| Respuestas acreditadas / pendientes | 2.372 / 6 |
| Automático potencial / Manual / Insuficiente | 1.960 / 409 / 3 |
| Preparaciones acreditadas / automáticos reservados | 1.942 / 18 |
| C25 / relaciones | 7.656 / 12.883 |
| Grupos / grupos con equivalencia acreditada | 45 / 36 |
| Aplicaciones al motor / cierres operativos | 0 / 0 |

EnS corregida **NO CALCULADO**. Los 18 automáticos reservados incluyen 13 consultas de Comunas y cinco de Mecanismos. Los cuatro alcances G2 adicionales conservan su tratamiento. La reproducción desde los insumos reales dio exactamente el canon y contrato de V8.2 antes de incorporar la vista auxiliar. El delta real por consulta es cero. Se preservan CHACA (DESA, CO-317-01), TERRAMAR y TUNQUÉN (Litoral, CO-834-01 y CO-835-01), los cuatro antecedentes originales y sus identificadores. La precisión del equipo 52E5 de CHACA conserva su tratamiento independiente.

## Hallazgos y controles

| Hallazgo | Corrección y evidencia |
|---|---|
| AL, subalimentación con «y sí» | C5 queda Manual y protegido. Los controles «pero sí» y «sin embargo» resultan equivalentes; se distingue otro paño o episodio. En el caso real de Macul se conserva el plan compartido C5–C7 sobre C25-7385 y se protegen C1–C4. |
| CO, negación del listado habitual | Negar el abastecimiento habitual de VITACURA deja la preparación en reserva y lleva el motivo al DXQ, la tarea y el DXI. La adición válida de LO BARNECHEA con una nota documental conserva su H y su preparación. |
| ME, fecha de disponibilidad | La fecha explícita del día 26 queda en el expediente y se reserva su atribución al evento del 25. Se comprobó la fecha a ambos lados de la hora. |
| ME, polaridad | «No existió» y «no hubo» conservan la hora citada y su negación. |
| ME, alcance de una rectificación | Una corrección de potencia deja válida la confirmación de disponibilidad. Descartar la hora sí la retracta. Se cotejaron las 43 declaraciones reales. |

El maestro tiene 14 subíndices para siete padres AL. Sus 22 consultas conservan 12 preparaciones automáticas, nueve Manual y un pendiente, AL-040-03. Este diseño reemplaza el borrador que convertía cada padre íntegramente en Manual. El cotejo del maestro de Drive igualó 18.617 celdas y nueve notas históricas y encontró cero ediciones humanas nuevas. Se restauraron 2.145 destinos de casos, incluidos 90 con pertenencia a grupo, y se verificaron 14 enlaces internos y 22 por consulta auxiliar. Para recorrerlos en Excel, extrae juntos el consolidado y el maestro incluidos en la carpeta `libros` del ZIP.

La suite registró **62 aprobadas, cero fallidas y cero omitidas**. Incluyó las referencias históricas recuperadas de V5, el censo opcional y controles V8 a V8.2. El preflight de lectura conservó los 7.656 originales, sin reordenamiento y con plan vacío. La mezcla de canon y contrato incompatibles se rechazó. El paquete contiene las pruebas, las comparaciones antes y después, el canon, el contrato y la matriz de aceptación. El manifiesto registra las dos descargas de comprobación y el PR acredita el estado de la consolidación. [Manifiesto](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/manifiestos/hito1-v8-2-1.json) · [PR #2](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/pull/2)

## Entrega y continuidad

La implementación corresponde a `25c5448b67cfabdd9d8033dedffa70dbbdf8806e`. El repositorio incluye las cuatro fuentes DESA/Litoral, el maestro, el consolidado, el reporte, el ZIP técnico y este informe. La reproducción completa requiere recuperar desde Drive el motor original, los soportes y paquetes históricos identificados en el manifiesto. [Desarrollo](https://drive.google.com/drive/folders/1JkjmZWsfq4cg_sq4H1S1dbKcRVGnNyJl) · [Copia aprobada](https://drive.google.com/drive/folders/1HkHurZFFdjWFGhnUm50wVF6GG1Ex0ZC2) · [Maestro de desarrollo](https://drive.google.com/file/d/1Qi4_NR92aPlRTgMZ176tzDX0AROGLago/view) · [Consolidado de desarrollo](https://drive.google.com/file/d/1ubPio8KoUP7s6uux0UEyFlO-6nvMQ8Mb/view)

Quedan registradas la extracción y el respaldo de comentarios AL, el reporte de información integrable con alertas de doble consideración y la evolución acotada de Comunas. El soporte AP y la validación del esquema para una aplicación efectiva siguen pendientes. El paso posterior requiere autorización y se retoma desde la memoria de negocio, con las 12 fichas de Mecanismos como insumo para el ingeniero. [Continuidad](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/docs/CONTINUIDAD_NEGOCIO_25F.md) · [Protocolo](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/docs/PROTOCOLO_CONTINUIDAD_25F.md)
