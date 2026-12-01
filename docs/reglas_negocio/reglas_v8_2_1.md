# Hito 1 V8.2.1 · Cierre del diagnóstico

V8.2.1 conserva los 2.378 DXQ, 2.145 DXI, 7.656 C25, 12.883 relaciones y 45 grupos del corte auditado. El cambio semántico se verifica mediante copias de ensayo y reproduce exactamente el canon real V8.2 desde sus fuentes antes de construir la vista auxiliar. [Memoria de negocio](../CONTINUIDAD_NEGOCIO_25F.md) · [Manifiesto](../../manifiestos/hito1-v8-2-1.json)

| Regla | Comportamiento verificado |
|---|---|
| AL, alcance de la negación | Una afirmación independiente de subalimentación afectada prevalece dentro de su propio paño, rama y episodio. Se evalúa con la misma regla si usa «pero sí», «y sí» o «sin embargo». Preservar el literal y el componente protegido. |
| CO, negación de cobertura habitual | Una negación de abastecimiento habitual de una comuna del listado provoca reserva de contenido en traza, DXQ, preparación y maestro. Una nota documental conserva su neutralidad. |
| ME, fecha de la afirmación | Atribuir fechas explícitas anteriores o posteriores a la hora al episodio que corresponda. Retener el instante declarado y reservar la relación con otro episodio. |
| ME, negación | «No existió» y «no hubo» niegan la disponibilidad citada. Ambos conservan hora literal y tarea Manual. |
| ME, referente | Evaluar el objeto de la rectificación. Rectificar potencia o normalización conserva una confirmación independiente de disponibilidad. Descartar esa disponibilidad revoca su afirmación. |
| AL, gestión diferenciada | Los siete padres especificados mantienen sus IDs, su fila de contexto y sus estados por DXQ. Se usa el sufijo auxiliar `-A` para automático y `-M` para Manual o recepción pendiente. La categoría agregada histórica Mixto conserva su significado estadístico. |

La vista Ámbitos AL reúne 14 subíndices y 22 consultas. AL-040-M contiene AL-040-03 como pendiente de acreditar respuesta o alcance. Las 12 preparaciones acreditadas se conservan. En Macul existe un único plan compartido AP/BR para C25-7385 que protege C1–C4. Completar una preparación parcial conserva las tareas pendientes del mismo padre.

En el maestro regenerado se conservan 2.145 enlaces de caso, incluidos los 90 con pertenencia a grupo. Se agregan 14 accesos internos y 22 enlaces por consulta. Para navegar, extraer o descargar el consolidado y el maestro con sus nombres originales a la misma carpeta y abrirlos en Excel. El paquete técnico contiene ese par. La evidencia de la incidencia conserva la copia histórica descargada con enlaces rotos, cuyos metadatos y huella se identifican por separado.

## Reproducción

1. Recuperar los productos y fuentes del corte V8.2 desde los manifiestos. Para el maestro histórico exacto usar la referencia binaria que preserva el paquete V8.2.1, junto con la copia alterada de Drive vigente al cotejo. Comprobar sus huellas.
2. Ejecutar `hito1.canon_v82` con las referencias V7/V8/V8.1 y las cuatro entradas DESA/Litoral. Para reproducir estrictamente el historial puede usarse el commit `9627e249356960bae1c15f2d2008ece1af866ed1`. La ejecución de V8.2.1 también comprueba que las correcciones semánticas dejan intacto el corte real V8.2. [Entradas y comando completo](reglas_v8_2.md#reproducir)
3. Construir el nuevo canon, contrato y maestro usando el directorio de evidencia reproducida y los binarios V8.2 verificados.

```bash
python -m hito1.canon_v821 \
  --referencia "$V82_PRODUCTOS" --reproducida "$V82_EVIDENCIA" \
  --maestro-vigente "$MAESTRO_DRIVE_COTEJADO" --motor "$MOTOR_ORIGINAL" \
  --destino "$V821_PRODUCTOS" --evidencia "$V821_EVIDENCIA"
```

4. Configurar las referencias de pruebas de [V8.2](reglas_v8_2.md#reproducir) y añadir `HITO1_V821_EVIDENCIA` y `HITO1_V821_RESULTADOS`. Copiar los resultados de reproducción del corte anterior a la evidencia de prueba. El paquete conserva las entradas sintéticas y los resultados antes/después. Ejecutar `python -m unittest discover -s tests -v`.
5. Ejecutar el preflight estructural de lectura con la ligera original como candidata y plan vacío. Usar el canon y contrato nuevos. Repetir con el canon V8.2 y el contrato V8.2.1 y comprobar el rechazo. [Comando y opciones](reglas_v8_2.md#reproducir)
6. Verificar el maestro junto al consolidado antes de publicar y después de descargar desarrollo y aprobados. Comparar SHA-256 con los del manifiesto.

La verificación de lectura acredita estructura y compatibilidad del contrato con los 7.656 originales. El soporte de las ediciones AP, la validación del esquema para ejecución real y la protección de los alcances de un plan aplicado requieren una comprobación específica en Hito 2. El cierre presente registra cero aplicaciones y cero cierres operativos. EnS corregida **NO CALCULADO**.
