# Metodología de diagnóstico y procesabilidad del Hito 1 V2

Vigencia 30 de noviembre de 2026. Fuente normativa de esta ejecución: encargo «Hito 1 V2: correcciones de auditoría, reglas de negocio y libros operativos», §§3–10. La V1 se conserva en su commit y manifiesto de ejecución. [V1](../manifiestos/hito1-2026-11-30.json)

El motor inventaría el corte operativo y deduplica por SHA-256 manteniendo el canal de cada copia. Coteja los 44 anexos emitidos con sus huellas auditadas, compara encabezados, datos precargados, fórmulas y selectores por destinatario, y distingue cambios de columnas de desplazamientos dentro de un renglón. Las cartas se conservan por documento, página, huella y cita. Una remisión administrativa y una entrega pendiente de enlace mantienen estados propios.

El DXI identifica la unidad física o técnica. El DXQ identifica la pregunta y el DXR un renglón original. El modelo conserva una fila ejecutiva por DXQ, evaluaciones por alcance y varios registros recibidos. Los 82 alcances G2 quedan en el maestro histórico; los archivos extraordinarios tienen ID de recepción y unidad distinta. Los candidatos inciertos conservan sus IDs auditados sin adjudicación por orden.

El diagnóstico separa recepción, suficiencia, consolidación, trabajo de ingeniería y acción futura. La precedencia de reporte por DXQ respondido es Insuficiente, Manual, Automático potencial. Si la suficiencia es incierta, corresponde revisión manual con causa. Una incorporación real completa es manual. Cuando coinciden aportes completos y brechas, la bandeja preserva las acciones de ambos. Las alternativas de tratamiento son propuestas de trabajo; el estado oficial de cierre exige verificación en otro hito.

R1–R4 cuentan 2.378 DXQ y solo el pronunciamiento acreditado entra en Respondidas. R3/R4 usan respondidas como denominador de procesabilidad. R5 cuenta consultas únicas por alerta, identificando por separado los registros extraordinarios. R6 cuenta registros reales por campo faltante. Los porcentajes con denominador cero son NO APLICA. Los seis reportes mantienen las mismas columnas en Excel y Streamlit.

## Fuentes de cada valor

Los mínimos de afectación distinguen datos precargados, recibidos y evidencias documentales. Un guion, NO APLICA, espacios de plantilla y cero se conservan como valores distintos. Cero puede ser válido en un registro real; con una justificación acreditada y sin otra señal de afectación, los ceros de plantilla no se convierten en consumos. COMUNA A–D no acredita una comuna real.

Las fórmulas se conservan en el detalle. Para las columnas de diagnóstico, se lee el caché numérico OOXML; si falta, se evalúa aritmética elemental con referencias de la misma fila (suma, resta, multiplicación y división, sin funciones, hojas externas ni macros). Se valida tipo y secuencia antes de aceptar un valor derivado. Una fórmula sin resultado fiable requiere revisión; no acredita ausencia del campo por sí sola. STZ LD se separa como tarea interna cuando el original dice NO APLICA. Cpph se exige a RE.

[Alimentadores](reglas_negocio/alimentadores.md) · [Mecanismos](reglas_negocio/mecanismos.md) · [Otros ejes](reglas_negocio/otros_ejes.md) · [Auditoría del cierre](auditoria_hito1.md)
