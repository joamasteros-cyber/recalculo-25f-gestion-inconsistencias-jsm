# Reglas de Mecanismos de recuperación

La versión vigente incorpora los ajustes de interpretación y recepción descritos en [V8.2](reglas_v8_2.md).

Hito 1 V2 · 30-11-2026

Fuente: encargo de auditoría y correcciones V2, §7, formularios A3 y paquete 07. Granularidad: registro o grupo auditado completo.

## MEC-01 · Generación local acreditada

Sin rectificación ni conflictos; origen LD válido cuando persiste la anticipación.
Tratamiento: Automático potencial. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Mantener AK y preservar el respaldo de generación en BP/BQ.
Evidencia de cierre: Cotejar episodio, AI/AJ/AK y respaldo antes/después por registro. Verificar BQ/BP preservando otros bloques.

## MEC-02 · Traspaso acreditado

Mecanismo estructurado sin rectificación ni conflicto de alcance.
Tratamiento: Automático potencial. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Mantener AK y proponer respaldo de traspaso.
Evidencia de cierre: Cotejar episodio, AI/AJ/AK y respaldo antes/después por registro. Verificar BQ/BP preservando otros bloques.

## MEC-03 · Rectificación V válida

Fecha completa, V ≥ AJ y AI, sin conflicto material. W puede estar vacío.
Tratamiento: Automático potencial. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Proponer AK = V y BP NO APLICA; preservar respaldo.
Evidencia de cierre: Cotejar episodio, AI/AJ/AK y respaldo antes/después por registro. Verificar BQ/BP preservando otros bloques.

## MEC-04 · Hora explícita de comentario

Hora de normalización inequívoca y coincidente con AJ, fecha/episodio comprobados.
Tratamiento: Automático potencial. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Proponer AK declarada y BP NO APLICA; archivar texto.
Evidencia de cierre: Cotejar episodio, AI/AJ/AK y respaldo antes/después por registro. Verificar BQ/BP preservando otros bloques.

## MEC-05 · Recuperación con barra

W válido; sin alteración de AJ, episodio o cobertura. Incluye notificación/digitación.
Tratamiento: Automático potencial. Sensibilidad 15 min; política sin máximo. Cruce serial: 1E-8 días.

Acción propuesta: Proponer AK = AJ y BP NO APLICA; conservar discrepancias.
Evidencia de cierre: Cotejar episodio, AI/AJ/AK y respaldo antes/después por registro. Verificar BQ/BP preservando otros bloques.

## MEC-06 · Disponibilidad cuestionada

Modificación de Q, hora de disponibilidad distinta o discrepancia técnica explícita.
Tratamiento: Manual. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Conciliar disponibilidad con CEN/DAOP.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-07 · Recuperación parcial

La respuesta solo acredita una parte de los consumos o del bloque consultado.
Tratamiento: Manual. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Separar y validar los alcances parciales.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-08 · Episodios múltiples

Evento diferente, primera/segunda recuperación o reinicio que cuestiona el episodio de AJ.
Tratamiento: Manual. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Conciliar episodio y disponibilidad.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-09 · Atribución dudosa

La identidad o adscripción del consumo, barra o alimentador no está acreditada.
Tratamiento: Manual. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Conciliar identidad y alcance.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-10 · Grupo sin equivalencia

Cobertura o equivalencia insuficiente; no inferir un enlace uno a uno por orden.
Tratamiento: Manual en alcance acreditado. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Conservar candidatos y resolver adjudicación.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-11 · Hora textual que requiere revisión

Fecha, hora o alcance no coincidente con AJ.
Tratamiento: Manual. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Conciliar hora y mecanismo.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-12 · Ratificación del alimentador

Se ratifica recuperación sin resolver la diferencia con AJ.
Tratamiento: Manual. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Cotejar disponibilidad y episodio.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-13 · Control de propuesta fallido

Secuencia inválida, precisión no cubierta o contradicción.
Tratamiento: Manual. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Resolver la excepción antes de proponer una modificación.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-14 · Grupo equivalente

Cobertura completa, acción equivalente y cotejo de cada asignación DXQ–C25 posible.
Tratamiento: Automático potencial. Sensibilidad 15 min; política sin máximo. Cruce serial: 1E-8 días.

Acción propuesta: Aplicar en futuro a todos los candidatos; conservar pertenencia.
Evidencia de cierre: Cotejar episodio, AI/AJ/AK y respaldo antes/después por registro. Verificar BQ/BP preservando otros bloques.

## MEC-15 · Anticipación sin respaldo mínimo

Falta sustento de AK < AJ u origen LD cuando exigible.
Tratamiento: Insuficiente. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Obtener respaldo; no inferir mecanismo.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

## MEC-16 · Consulta pendiente

Sin pronunciamiento acreditado.
Tratamiento: Sin respuesta. Cruce serial: 1E-8 días. Validar AI ≤ AK y episodio.

Acción propuesta: Solicitar pronunciamiento.
Evidencia de cierre: Conservar la inconsistencia y sus observaciones hasta verificar todos los alcances necesarios.

Los conteos por regla y empresa, las transiciones por DXQ y los casos reales se publican con la corrida. [Estado](../../ESTADO.md) · [Controles y cierre](../auditoria_hito1.md)

### Precedencia y regresión

Identidad y episodio preceden a la disponibilidad CEN, cobertura o conflictos; luego V, hora explícita en el comentario y mecanismo estructurado. Si persiste la anticipación, se exige respaldo y origen LD cuando procede. Para texto con hora sin fecha se exige un único día posible dentro del episodio del original.

- SAESA, Frontel y Enel V3. V válida ≥ AJ; W puede estar vacío y la referencia V3 no constituye conflicto.
- CGE Botalcura, Mercado, Peteroa y Coelemu. Hora explícita consistente con AJ. Independencia y Los Cristales ilustran notificación; Pampino y Coviefi, digitación.
- Estación y Santa Olga; Chilquinta Los Placeres/BARON; Mataquito Castilla; Frontel Q y Enel Quintero. Conflictos de hora, episodio, recuperación parcial, disponibilidad o atribución.
- La Gonzalina, ADASA, Acería y Pelluco. Verificar cobertura del grupo, misma acción y todos los candidatos contra B:T y campos de cálculo, sin asignar por orden.

[Análisis de sensibilidad](../sensibilidad_mecanismos.md)
