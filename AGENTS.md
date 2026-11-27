# Protocolo de trabajo del proyecto 25-F

## Colaboración y aprobación

- ChatGPT acompaña la exploración de antecedentes, el análisis, la discusión de alternativas y el diseño de reglas con el usuario. Codex mantiene la documentación, implementa y verifica los acuerdos y publica los resultados autorizados. GitHub conserva los antecedentes y acuerdos para retomar el trabajo entre sesiones.
- Las reglas de negocio no se pueden modificar unilateralmente. Documentar las hipótesis y propuestas como pendientes. Si una regla resulta ambigua, informar sus efectos, conservar los criterios vigentes y registrar la decisión pendiente cuando afecte el resultado.
- Trabajar mediante cambios incrementales. Preservar los archivos originales y registrar la procedencia de las modificaciones. Mantener los antecedentes y los resultados en el repositorio privado y en entornos autorizados por el usuario.

## Ramas y publicación

- Trabajar en la rama permanente `desarrollo`, creada desde `main`. Recuperar la última versión publicada de `desarrollo` antes de implementar y comprobar los cambios concurrentes antes de publicar.
- Publicar los cambios incrementales directamente en `desarrollo`. Solicitar la revisión hacia `main` mediante un pull request cuando el usuario pida consolidar una versión. La modificación de `main` y la fusión de pull requests requieren autorización explícita.
- Conservar `desarrollo`, el historial y los cambios ajenos al encargo. Usar commits que agrupen cambios relacionados.

## Entregables y verificación

- Usar la [definición del producto principal](README.md#producto-final-principal) como referencia para la implementación y la aceptación. Verificar el cierre en la base y conservar la trazabilidad entre la inconsistencia original, sus respaldos, el tratamiento aprobado, su aplicación y la verificación.
- Mantener identificables los pendientes y preservar las fórmulas, hojas auxiliares, formatos, estructura y funcionalidad del libro. Verificar que el cálculo se ejecutó y que los resultados están actualizados. La edición de celdas mediante una biblioteca como `openpyxl` no ejecuta las fórmulas.
- Regenerar los entregables afectados cuando se implemente un cambio, verificar su consistencia y proporcionar los archivos solicitados con enlaces de descarga. Registrar las pruebas, los supuestos, las decisiones adoptadas y las limitaciones.

## Mantenimiento documental

Mantener esta documentación sincronizada con los cambios del proyecto, incluso cuando la tarea no mencione expresamente la documentación:

- Actualizar [README.md](README.md) si cambia el alcance, el funcionamiento o el uso.
- Actualizar [ESTADO.md](ESTADO.md) con avances, resultados, dependencias y pendientes.
- Registrar las reglas aprobadas en [REGLAS.md](REGLAS.md) y las decisiones relevantes y sus estados en [DECISIONES.md](DECISIONES.md).
- Actualizar [DATOS.md](DATOS.md) al incorporar fuentes o verificar relaciones, y este protocolo cuando cambie la forma de trabajo.
