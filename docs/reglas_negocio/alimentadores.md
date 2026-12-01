# Reglas de Alimentadores

La versión vigente incorpora los ajustes de interpretación y recepción descritos en [V8.2](reglas_v8_2.md).

Hito 1 V2 · 30-11-2026

Fuente: encargo de auditoría y correcciones V2, §6 y formularios A1 por destinatario. Granularidad: registro RE/LD y DXQ de paño. DXI padre barra–Dx.

## ALI-01 · Selector válido de ausencia

Acreditar alcance y catálogo por destinatario; sin afectación incompatible.
Tratamiento: Automático potencial. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Proponer respaldo específico en BR.
Evidencia de cierre: Evidencia aprobada para el paño y BR sin observación pendiente de ese alcance; preservar otros paños.

## ALI-02 · Ausencia fuera de selector

Justificación en texto u otro campo; no exigir datos de consumo inexistente.
Tratamiento: Manual. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Interpretar alcance y validar respaldo.
Evidencia de cierre: Evidencia aprobada para el paño y BR sin observación pendiente de ese alcance; preservar otros paños.

## ALI-03 · Afectación real completa

Datos mínimos de RE/LD y alcance acreditados; plantilla y ausencia fuera.
Tratamiento: Manual. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Incorporar en base futura y luego regularizar BR.
Evidencia de cierre: Cotejar cada nuevo registro por DXQ, clave persistente, mínimos y episodio; controlar duplicados; comprobar que desapareció la inconsistencia del paño; BR NO APLICA solo al regularizar todo el alcance.

## ALI-04 · Afectación con brecha

Falta un dato indispensable de la afectación; no contar espacios ni ceros de ausencia.
Tratamiento: Insuficiente. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Solicitar o recuperar datos comprobables.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## ALI-05 · LD opcional

Solo A1; omitir LD por sí solo no bloquea respuesta ni aporta respaldo.
Tratamiento: Atributo de alcance. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Conservar ramas efectivamente acreditadas.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## ALI-06 · Afectación LD incompleta

Exigir identidad y mínimos del consumo real; STZ NO APLICA instruido se gestiona internamente.
Tratamiento: Insuficiente. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Recuperar los mínimos y verificar el suministro.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## ALI-07 · Identidad o alcance por conciliar

Paño adicional/distinto, desplazamiento, previamente informado o discrepancia.
Tratamiento: Manual. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Conciliar versiones y episodios; evitar duplicados.
Evidencia de cierre: Cotejar cada nuevo registro por DXQ, clave persistente, mínimos y episodio; controlar duplicados; comprobar que desapareció la inconsistencia del paño; BR NO APLICA solo al regularizar todo el alcance.

## ALI-08 · Evidencia fuera de formulario

Solo certificar suficiencia y correspondencia de lo explícito en el documento.
Tratamiento: Manual o insuficiente. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Estructurar tabla o carta y recuperar mínimos.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## ALI-09 · Consulta pendiente

Sin pronunciamiento sustentado de ese paño; distinguir recepción documental.
Tratamiento: Sin respuesta. RE/LD; LD no declarado opcional en A1. Catálogo específico del destinatario.

Acción propuesta: Verificar eventuales entregas pendientes.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

Los conteos por regla y empresa, las transiciones por DXQ y los casos reales se publican con la corrida. [Estado](../../ESTADO.md) · [Controles y cierre](../auditoria_hito1.md)

### Pruebas reales de regresión

- Central Cipreses 26262/26263/26264 y Constitución 32789/32794. Texto de no afectación en Alimentador, con alcance manual.
- CGE 1172 y 1176. COMUNA A en afectación real. En 33348 y 32956, comprobar el punto LD realmente informado.
- CATAPILCO 32910, RECREO 1178 y FAENAS PANGUE 26319. LD no informado, sin bloqueo automático por rama.
- SONDA 30135 y LAS ENCINAS 3346. Separar cero de ausencia y fórmulas recuperables de mínimos faltantes.
- Tres Esquinas 29762, CEC 16701, Codiner 7746 y EEPA. Cotejar selector, instrucción STZ LD, tabla documental y correspondencia por paño.
- Gerónimo Méndez 26657 e Inca de Oro 2476. Se conservaron las filas candidatas con identidad discordante y el desplazamiento del primero, para revisión sin imputar datos.

El BR histórico de C25-5444 menciona B2/B3/B4 por nombre y C25-5048 menciona Frontel Licanco. La asociación del origen al DXI puede acreditarse sin suponer una correspondencia numérica de cada componente con un DXQ.
