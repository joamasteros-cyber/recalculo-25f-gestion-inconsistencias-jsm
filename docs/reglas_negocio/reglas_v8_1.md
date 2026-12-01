# Hito 1 V8.1 · Correcciones de cierre

La V8.1 corrige la preparación y la interpretación identificadas en la auditoría del corte `775e0f0ada8b07bfb0df36ae9be021061ec29ece`. Los estados reales de las 2.378 consultas se conservan. La aplicación al cálculo, la evaluación de la exportación y el recálculo se reservan para Hito 2. [Reglas de origen V8](reglas_v8.md) · [Manifiesto V8.1](../../manifiestos/hito1-v8-1.json)

| Hallazgo | Regla vigente y control |
| --- | --- |
| H1-V8-01 | La observación parcial de Alimentadores se prepara por C25 y campo. Exige vínculo materializado y acreditado entre DXQ, DXI, registro y paño, igualdad de AP en motor y ligera y su homólogo BR en la base identificada. El preparador retira sólo componentes acreditados y conserva texto y orden de los protegidos. Ante literal divergente, destino múltiple o estructura incompatible, la preparación queda bloqueada. |
| H1-V8-02 | Una ratificación exige concordancia de las declaraciones narrativas efectivas con las magnitudes y la cronología pertinentes. Si una hora de normalización para la misma rama y episodio difiere, conservar hora estructurada, hora narrativa, disponibilidad y localizador. Se concilia el conflicto o se encauza una rectificación sustentada por la regla de corrección que corresponda. En AL-A, 21:40 se anticipa a 21:43 y no se prepara ratificación. |
| H1-V8-03 | La causal de catálogo de ausencia no basta frente a una declaración material de afectación o subalimentación del mismo paño y episodio. Conservar literal, selector, alcance acreditado y motivo. Una afirmación compatible, un campo no aplicable y otra rama o episodio inequívocos conservan su alcance. Si la contradicción es material y el alcance no es único, conciliar sin preparar el cierre. Las anotaciones documentales del precursor siguen formando parte de las alertas y del tratamiento. |
| H1-V8-04 | Una reserva de contenido G1 deja la consulta Manual, el habitual sin acreditar y el motivo visible en la traza, tarea y agregado. Retirar la preparación automática heredada y publicar el bloqueo de contenido por separado. Una reserva exclusivamente de destino conserva el potencial automático de una respuesta suficiente y bloquea su preparación. Mixto requiere otra actuación automática independiente. |
| H1-V8-05 | La errata «disponibiidad» se admite como disponibilidad. La polaridad se determina en su afirmación, y la fecha explícita se contrasta con el episodio. Una negación o descarte no confirma una hora. Una fecha incompatible o incompleta queda en la evidencia y exige conciliación. |
| H1-V8-06 | Los 43 planes de disponibilidad muestran su causal, barra, hora CEN, hora declarada y conciliación. El descriptor previo se guarda como histórico y su firma de agrupación permanece estable. Las reservas concomitantes y las correspondencias de grupo conservan su alcance. |

Para cada propuesta compartida consta un solo comentario físico. El plan de Macul en `C25-7385/AP` retira C5–C7 y conserva C1–C4. Un cambio de orden y una repetición del mismo conjunto dan el mismo plan. Una salida ya preparada no puede reutilizarse como un literal de entrada acreditado. El campo operativo conserva el original.

Las pruebas negativas AL, CO y ME usan copias lógicas del corte. Se ejercitan los clasificadores precursores AL y CO y la integración que alimenta el canon y el maestro. En las fuentes reales se mantienen las cinco promociones AL, las 47 interpretaciones basales, las 43 disponibilidades manuales, las once liberaciones ME y las cinco reservas de preparación restantes de ME.

## Reproducción

Descargar el paquete del encargo, V7, los productos V8 acreditados, el motor y la referencia SEC. Mantener el árbol relativo de los originales. El manifiesto registra las huellas de entrada. Las reproducciones del defecto V8 se ejecutan en el corte `775e0f0` usando copias de los scripts adjuntos con sus rutas adaptadas. Los resultados de pruebas se guardan fuera de las fuentes.

```sh
python -m hito1.canon_v8 \
  --base "$V7_PRODUCTOS" --datos "$DATOS" --motor "$MOTOR_ORIGINAL" --sec "$SEC_ORIGINAL" \
  --manifiesto manifiestos/hito1-v7.json --auditada "$V8_PRODUCTOS" \
  --manifiesto-auditado manifiestos/hito1-v8.json --destino "$V81_PRODUCTOS" --evidencia "$V81_EVIDENCIA"

HITO1_V5_RESULTADOS="$REGRESION_V5" HITO1_V8_EVIDENCIA="$V8_EVIDENCIA" \
HITO1_V8_RESULTADOS="$V8_PRODUCTOS" HITO1_V8_CENSO="$CENSO_G1_V8" \
HITO1_V81_EVIDENCIA="$V81_EVIDENCIA" HITO1_V81_RESULTADOS="$V81_PRODUCTOS" \
HITO1_V81_V8="$V8_PRODUCTOS" HITO1_V81_V7="$CANON_V7" HITO1_V81_DATOS="$DATOS" \
HITO1_V81_MOTOR="$MOTOR_ORIGINAL" HITO1_V81_AUDITORIA="$AUDITORIA_POR_EJE" \
python -m unittest discover -s tests -v

python -m hito1.exportacion_v7 preflight --motor "$MOTOR_ORIGINAL" \
  --referencia "$V81_PRODUCTOS/02A BD Consolidado de trabajo.xlsx" \
  --candidata "$V81_PRODUCTOS/02A BD Consolidado de trabajo.xlsx" \
  --contrato "$V81_EVIDENCIA/contrato.json" --canon "$V81_EVIDENCIA/diagnostico-vigente.json" \
  --informe "$V81_EVIDENCIA/preflight-lectura.json"
```

La misma lectura con el canon V8 y el contrato V8.1 debe rechazar la combinación. El paquete técnico reúne resultados, transiciones, matriz y cotejos. La base ligera y otros seis libros conservan los binarios V8. Se regenera el maestro por las tareas de Macul y Mecanismos. R1–R6 conservan valores, forma y fórmulas, y se regenera su libro para actualizar la referencia del paquete técnico. Las tablas de reglas base conservan sus nombres históricos dentro del esquema único V8.1.
