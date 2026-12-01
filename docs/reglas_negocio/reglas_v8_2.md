# Hito 1 V8.2 · Alcance de afirmaciones y recepción de Comunas

La V8.2 reproduce exactamente el canon y el contrato V8.1 con entradas históricas. Después incorpora las fuentes enumeradas en el manifiesto de entradas V8.2. El comando histórico `hito1.canon_v8` conserva la reproducción de V8.1. [Memoria de negocio](../CONTINUIDAD_NEGOCIO_25F.md) · [Entradas nuevas](../../manifiestos/fuentes-hito1-v8-2.json)

| Hallazgo | Regla y control |
|---|---|
| H1-V81-01 | Evaluar cada afirmación de afectación en su cláusula y para su paño, rama y episodio. Negar un alimentador directo permite una afirmación independiente de subalimentación. Una contradicción material deja Manual el alcance afectado y protege su componente en el comentario. |
| H1-V81-02 | Separar la normalización del episodio consultado de una cifra comparativa de otro episodio. Conservar ambos literales y resolver la compatibilidad con la hora estructurada y la disponibilidad. |
| H1-V81-03 | Leer todas las oraciones del expediente G1. Verificar cobertura basal, evento y las afirmaciones materiales coexistentes. Una nota documental puede permanecer en el literal sin afectar H. Propagar contradicción de contenido como Manual y una reserva de destino como preparación bloqueada de una respuesta suficiente. |
| H1-V81-04 | Distinguir confirmación, negación interna y retractación referida a la misma disponibilidad. Preservar hora citada y alcance. El caso sigue Manual y la hora negada no se registra como una disponibilidad afirmada. |
| H1-V81-05 | Comparar la fecha explícita, tanto numérica como con mes en palabras, con el episodio. Si es incompleta, no se interpreta o corresponde a otro episodio, reservar la atribución con su literal y fecha declarada. |
| H1-V81-06 | Verificar huellas de archivos y emisión, comparar todas las hojas y admitir cambios únicamente en campos de respuesta. Reutilizar cotejo, clasificador precursor y maestro DXR. Enlazar la carta por oficio y contrastar el DXQ con su puente y los datos de BD. |
| H1-V81-07 | En G1 admitir el guion rodeado por espacios cuando el conjunto completo se homologue de forma inequívoca. El nombre completo existente en catálogo conserva precedencia. Preservar el literal y la identidad del alimentador. |

**Preparación G1 del delta.** El listado íntegro y homologado H coincide con C para las tres consultas. El puente y la identidad eléctrica determinan cuatro registros de contexto ya existentes. Cada uno conserva exactamente la observación G1 en AO/BO. Se prepara un retiro de esa observación mediante NO APLICA metodológico. El comentario y la carta DESA conservan la diferencia entre el paño emitido y la conexión física aguas abajo como antecedente de ingeniería. TERRAMAR y TUNQUÉN mantienen DXQ distintos con sus enlaces históricos. El campo opcional de comentario Litoral queda vacío.

El registro de delta comprueba la igualdad de las relaciones, los grupos, los planes AL/ME, los C25 y las respuestas históricas. Sólo incorpora filas de recepción asociadas a los DXQ de los dos anexos. Las situaciones que divergen del alcance de esta transacción requieren conciliación antes de publicar. El consolidado actualiza únicamente las celdas vacías de la hoja G1 localizadas por ID de consulta. Conserva las demás partes OOXML. El maestro actualiza la tarea G1 y R1–R4 incorporan las tres respuestas. Los valores y columnas de R5–R6 se conservan. Base identificada, ligera, sensibilidad y los libros de diferencias e histórico G2 se copian con su procedencia binaria.

## Reproducir

Instalar las dependencias de `requirements-hito1.txt` en el entorno del proyecto. Descargar los productos V7, V8 y V8.1 con las rutas y huellas de sus manifiestos. Mantener los originales y el paquete de emisión auditada en `DATOS`. Situar los cuatro archivos nuevos bajo `NUEVOS/03_respuestas_recibidas/Cartas/`, con las rutas exactas del manifiesto. Guardar salidas y evidencias en directorios separados de las fuentes.

```sh
python -m hito1.canon_v82 \
  --base "$V7_PRODUCTOS" --datos "$DATOS" --motor "$MOTOR_ORIGINAL" \
  --sec "$SEC_ORIGINAL" --auditada "$V8_PRODUCTOS" --v81 "$V81_PRODUCTOS" \
  --nuevos "$NUEVOS" --fuentes manifiestos/fuentes-hito1-v8-2.json \
  --destino "$V82_PRODUCTOS" --evidencia "$V82_EVIDENCIA"

HITO1_V5_RESULTADOS="$REGRESION_V5" HITO1_V8_EVIDENCIA="$V8_EVIDENCIA" \
HITO1_V8_RESULTADOS="$V8_PRODUCTOS" HITO1_V8_CENSO="$CENSO_G1_V8" \
HITO1_V81_EVIDENCIA="$V81_EVIDENCIA" HITO1_V81_RESULTADOS="$V81_PRODUCTOS" \
HITO1_V81_V8="$V8_PRODUCTOS" HITO1_V81_V7="$CANON_V7" HITO1_V81_DATOS="$DATOS" \
HITO1_V81_MOTOR="$MOTOR_ORIGINAL" HITO1_V81_AUDITORIA="$AUDITORIA_POR_EJE_V8" \
HITO1_V82_EVIDENCIA="$V82_EVIDENCIA" HITO1_V82_RESULTADOS="$V82_PRODUCTOS" \
HITO1_V82_AUDITORIA="$AUDITORIA_V81/evidencia" python -m unittest discover -s tests -v

python -m hito1.exportacion_v7 preflight --motor "$MOTOR_ORIGINAL" \
  --referencia "$V82_PRODUCTOS/02A BD Consolidado de trabajo.xlsx" \
  --candidata "$V82_PRODUCTOS/02A BD Consolidado de trabajo.xlsx" \
  --canon "$V82_EVIDENCIA/diagnostico-vigente.json" --contrato "$V82_EVIDENCIA/contrato.json" \
  --informe "$V82_EVIDENCIA/preflight-lectura.json"
```

El preflight de sólo lectura comprueba el contrato, los C25 y una candidata idéntica con plan vacío. Repetirlo con el canon V8.1 y el contrato V8.2 debe rechazar la mezcla. Comparar el canon y contrato mediante SHA-256 y los libros regenerados por partes OOXML, con las fechas de guardado separadas. El plan operativo, la exportación aplicada y el recálculo nativo corresponden al Hito 2.
