# Registro de decisiones

## Hito 1 V8.2 · Alcance de recepción y revisión

Se incorporan tres pronunciamientos sobre DXQ existentes. La precisión física DESA sigue como antecedente separado del ID emitido. Los siete hallazgos distinguen deficiencias sintéticas y novedades documentales. La aprobación de V8.2, la validación del catálogo ME y la ejecución de Hito 2 conservan sus decisiones posteriores. [Continuidad](docs/CONTINUIDAD_NEGOCIO_25F.md) · [Matriz y fuentes](manifiestos/hito1-v8-2.json)

## Hito 1 V8.1 · Condición para revisión

El encargo V8.1 conserva los resultados acreditados del corte real y resuelve los seis hallazgos de auditoría. Una reserva de contenido y una reserva exclusiva de destino tienen tratamientos distintos. Se preparan propuestas trazables y separadas de la aplicación de correcciones. La aprobación del cierre queda a cargo del usuario. [Reglas V8.1](docs/reglas_negocio/reglas_v8_1.md) · [Manifiesto V8.1](manifiestos/hito1-v8-1.json)


## Hito 1 V8 · Diagnóstico antes de la aplicación

El encargo del 1 de diciembre de 2026 actualiza el alcance de V7. Hito 1 cierra la interpretación, la clasificación, las correspondencias acreditadas y las tareas sustentadas de diagnóstico. Una reserva de ingeniería puede permanecer para revisión. La aplicación real, la campaña de exportación, el recálculo y la verificación del cierre pasan a Hito 2. La candidatura queda sujeta a auditoría independiente y aprobación expresa. [Reglas V8](docs/reglas_negocio/reglas_v8.md) · [Manifiesto V8](manifiestos/hito1-v8.json)


## Decisiones vigentes

### D-01 · Producto final y criterio de éxito

- **Estado** — Definido por el usuario en el encargo del 27 de noviembre de 2026.
- **Contexto y fundamento** — Las solicitudes y evaluaciones permiten corregir la base de recálculo. El proyecto culmina con la aplicación de los tratamientos aceptados y la verificación de su efecto en las inconsistencias originales.
- **Decisión** — Entregar la planilla completa de recálculo 25-F en Excel descargable, con los antecedentes y conclusiones aceptados incorporados, los resultados recalculados y verificados y los pendientes identificables. Los demás productos apoyan la actualización, su seguimiento y su verificación.
- **Consecuencia** — La planilla debe poder regenerarse ante nuevas respuestas, reglas aprobadas o conclusiones de ingeniería. La verificación debe cubrir tanto el resultado del cálculo como el cierre de cada inconsistencia tratada.
- **Riesgo a controlar** — Una modificación de celdas o la presencia de valores almacenados puede confundirse con un recálculo ejecutado.
- **Referencias** — [Criterios del producto](README.md#producto-final-principal) y [principios P-01, P-08 y P-12 a P-14](REGLAS.md).

### D-02 · Alcance de la inicialización

- **Estado** — Indicado por el usuario en el encargo del 27 de noviembre de 2026.
- **Decisión** — Inicializar la rama, el inventario y la documentación. Aplazar la implementación de la actualización de la base hasta que esté disponible la versión completa con sus dependencias de cálculo.
- **Consecuencia** — El libro disponible sirve de referencia para identificar resultados e inconsistencias. La capacidad de reproducir el recálculo sigue pendiente de verificación.
- **Referencias** — [Estado y dependencias](ESTADO.md#avance-y-dependencias) e [inventario de la base](DATOS.md#base-de-cálculo).

### D-03 · Colaboración y control de versiones

- **Estado** — Establecido en el encargo de inicialización.
- **Decisión** — Validar el diseño y las reglas con el usuario durante la exploración. Mantener en GitHub los acuerdos, los cambios y los manifiestos de verificación. Aplicar D-08 para el almacenamiento de antecedentes y entregables. Publicar cambios incrementales directamente en `desarrollo` y reservar `main` para versiones aprobadas.
- **Referencia** — [Protocolo de trabajo](AGENTS.md).

### D-08 · Almacenamiento operativo y control de versiones

- **Estado** — Metodología definida en el encargo del 27 de noviembre de 2026. Habilitación de la carpeta corporativa y migración pendientes.
- **Contexto y fundamento** — Las respuestas, bases y planillas cambian durante la exploración y el recálculo. Mantener ese flujo en Drive evita duplicar archivos de trabajo y limita el crecimiento del repositorio. Mantener el código, las reglas y los manifiestos en GitHub permite identificar y revisar qué se ejecutó.
- **Decisión** — Usar Drive para los datos operativos y los entregables, y GitHub para el conocimiento formal, el historial y las versiones consolidadas. Incorporar al repositorio únicamente las entradas y salidas pertinentes a cada cierre cuando su tamaño y naturaleza lo permitan.
- **Consecuencia** — Los manifiestos fijan las versiones e identificadores usados y permiten verificar las transferencias por hash. Una versión con dependencias externas debe declararlas para que quien la reproduzca pueda localizar los mismos archivos.
- **Referencias** — [Fuentes e inventario](DATOS.md) y [consolidación de versiones](AGENTS.md#consolidación-de-versiones).

### D-09 · Ajustes aprobados de diagnóstico Hito 1 V2

- **Estado** — Vigente para el diagnóstico y las propuestas H1 V2, según encargo del 30 de noviembre de 2026.
- **Fundamento** — La auditoría de V1 separa respuestas estructuradas, completitud, volumen de trabajo manual y verificación de cierre. La ausencia opcional de LD en A1 no acredita una brecha. En A3, 15 minutos dimensiona la sensibilidad y las propuestas se condicionan a identidad, disponibilidad, episodio y equivalencia, sin un máximo de igualación aprobado.
- **Decisión** — Preservar DXI, DXQ y DXR, documentar el rol de cada enlace y separar el maestro de gestión de la base y la reportería. La verificación de incorporación de nuevos consumos y desaparición de la inconsistencia de su paño precede al cierre.
- **Referencias** — [Reglas V2](REGLAS.md) y [contrato de auditoría](docs/auditoria_hito1.md).

### D-10 · Libros operativos Hito 1 V3

La V3 separa formulario, identificación de cálculo y gestión. Las equivalencias al maestro auditado son persistentes. Se conserva la evaluación V2 por consulta, mientras que el avance futuro usa una fila por inconsistencia y requiere auditoría verificada. [Libros V3](docs/libros_operativos_v3.md)

## Propuestas y decisiones pendientes

| ID | Tema | Estado |
| --- | --- | --- |
| D-04 | Conservar una versión original inmutable y usar un registro externo de modificaciones | Propuesta de diseño pendiente de evaluación con el usuario. |
| D-05 | Elegir el mecanismo de incorporación, recálculo y verificación | Pendiente de revisar dependencias y restricciones del libro completo. |
| D-06 | Definir los formatos y validaciones de las planillas de trabajo manual | Pendiente de acordar las unidades de evaluación y los requisitos por eje. |
| D-07 | Definir la tecnología, alojamiento, actualización e indicadores del dashboard | Pendiente de validar las unidades, denominadores y fuentes de seguimiento. |

### D-11 · Consolidación transversal e identidad definitiva V4

Una hoja por modalidad y una bandeja de antecedentes fuera de formato. El registro V4 documenta la reasignación excepcional de correlativos por empresa e instalación y la equivalencia con V3. El anexo integral de Enel queda fuera del Hito 1. El avance oficial se registra a partir de la salida independiente de auditoría. [Diseño V4](docs/libros_operativos_v4.md)

### D-12 · Publicación de V5 para auditoría

V5 separa diagnóstico, reserva de ejecución y verificación de cierre. Conserva el diseño y el registro V4. La aprobación explícita es requisito de la preparación de la entrega corporativa y del Pull Request. [Reglas y cierre](docs/reglas_negocio/reglas_v5.md)

### D-13 · Base ligera y exportación V6

La edición del Hito 2 se realizará en una copia de BD Consolidado, separada de la referencia SEC. Las modificaciones se transferirán a una copia versionada del motor, con trazabilidad y verificación posterior al recálculo. La entrega V6 ingresa en auditoría. [Procedimiento](docs/base_ligera_v6.md)

### D-14 · Integridad y revisión de V7

El contrato enlaza el diagnóstico V7 con las referencias congeladas. En casos complejos se conserva el alcance de cada cláusula y se documenta la decisión de revisión. La V7 y sus ensayos se someten a auditoría independiente antes de aprobar el Hito 1. [Procedimiento](docs/base_ligera_v7.md).
