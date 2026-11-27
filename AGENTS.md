# Protocolo de trabajo del proyecto 25-F

## Colaboración y aprobación

- ChatGPT acompaña la exploración de antecedentes, el análisis, la discusión de alternativas y el diseño de reglas con el usuario. Codex mantiene la documentación, implementa y verifica los acuerdos y publica los resultados autorizados. GitHub versiona el código, las pruebas, la documentación, las reglas, las decisiones y los manifiestos. La carpeta operativa del proyecto en Google Drive es la fuente vigente de antecedentes y entregables. [Carpeta operativa](https://drive.google.com/drive/folders/1VuzlF6XmIWzEYa8DKqI62TDbj38xiW2I) · [Responsabilidades y ubicaciones](DATOS.md#ubicaciones-en-google-drive)
- Las reglas de negocio no se pueden modificar unilateralmente. Documentar las hipótesis y propuestas como pendientes. Si una regla resulta ambigua, informar sus efectos, conservar los criterios vigentes y registrar la decisión pendiente cuando afecte el resultado.
- Trabajar mediante cambios incrementales. Preservar los archivos originales y registrar la procedencia de las modificaciones. Usar entornos autorizados por el usuario y almacenar en Drive solo la información corporativa cuyo almacenamiento esté autorizado.

## Ramas y publicación

- Trabajar en la rama permanente `desarrollo`, creada desde `main`. Recuperar la última versión publicada de `desarrollo` antes de implementar y comprobar los cambios concurrentes antes de publicar.
- En cada iteración ordinaria, consultar solo los antecedentes vigentes necesarios en `datos/`, publicar los cambios de código y documentación directamente en `desarrollo` y generar o actualizar los entregables afectados en `resultados/desarrollo/`. Evitar duplicar resultados intermedios en GitHub y hacer sincronizaciones completas entre plataformas. Los cambios menores se publican sin pull request. [Antecedentes](https://drive.google.com/drive/folders/1K3yargJqIjvLPnuXCSzXlVshoV13ht__) · [Entregables de desarrollo](https://drive.google.com/drive/folders/103ImIYiBVGhmxXtwAS2HUzCPfizWyUZY)
- Al informar el resultado, indicar qué archivos cambiaron y dónde quedaron disponibles.
- Conservar `desarrollo`, el historial y los cambios ajenos al encargo. Usar commits que agrupen cambios relacionados.

## Consolidación de versiones

Cuando el usuario solicite cerrar una versión:

1. Identificar el commit de código, la versión de las reglas, los antecedentes efectivamente usados y los entregables definitivos.
2. Incorporar a GitHub las entradas y salidas necesarias para la portabilidad y reproducibilidad que puedan conservarse allí por su tamaño y naturaleza. Transferir únicamente archivos nuevos o modificados y comparar los hashes de origen y destino después de la transferencia. Para los archivos que deban permanecer en Drive, registrar ID, versión, ubicación y hash en GitHub e informar si la versión no queda autocontenida. [Gestión de archivos grandes](DATOS.md#archivos-grandes)
3. Registrar en un manifiesto la correspondencia entre código, reglas, antecedentes y entregables. Preparar un único pull request desde `desarrollo` hacia `main`. La fusión y cualquier modificación de `main` requieren autorización explícita.
4. Tras la aprobación confirmada, conservar la versión aprobada de los entregables en `resultados/aprobados/`, preservando los históricos. Declarar la consolidación completa solo después de resolver las operaciones pendientes y las discrepancias entre plataformas. [Entregables aprobados](https://drive.google.com/drive/folders/1xfGZ2nab1O8Lj8uOjrXjbFkcvprY6Y-p)

## Trazabilidad y eficiencia

- Para cada procesamiento relevante, versionar en GitHub un manifiesto estructurado y conciso con el ID y la fecha de ejecución, el commit de código y la versión de las reglas, las versiones de los antecedentes, los archivos generados, sus ubicaciones y enlaces, sus hashes, las verificaciones realizadas y el estado de aprobación. Registrar también los ID de Drive cuando correspondan. Usar el manifiesto como referencia y enlazarlo desde otros documentos cuando se necesite.
- Priorizar código determinístico y reutilizable para inventariar archivos, detectar altas y modificaciones, calcular y comparar hashes, comprobar integridad, generar manifiestos y transferir archivos. Limitar descargas, revisiones y transferencias al alcance de la tarea.
- Crear infraestructura adicional, servidores MCP, bases de datos o automatizaciones permanentes solo si la necesidad se justifica y se aprueba previamente.

## Entregables y verificación

- Usar la [definición del producto principal](README.md#producto-final-principal) como referencia para la implementación y la aceptación. Verificar el cierre en la base y conservar la trazabilidad entre la inconsistencia original, sus respaldos, el tratamiento aprobado, su aplicación y la verificación.
- Mantener identificables los pendientes y preservar las fórmulas, hojas auxiliares, formatos, estructura y funcionalidad del libro. Verificar que el cálculo se ejecutó y que los resultados están actualizados. La edición de celdas mediante una biblioteca como `openpyxl` no ejecuta las fórmulas.
- Cuando un cambio afecte entregables, regenerarlos en la ubicación operativa autorizada, verificar su consistencia y proporcionar enlaces de acceso o descarga. Registrar las pruebas, los supuestos, las decisiones adoptadas y las limitaciones.

## Mantenimiento documental

Mantener esta documentación sincronizada con los cambios del proyecto, incluso cuando la tarea no mencione expresamente la documentación:

- Actualizar [README.md](README.md) si cambia el alcance, el funcionamiento o el uso.
- Actualizar [ESTADO.md](ESTADO.md) con avances, resultados, dependencias y pendientes.
- Registrar las reglas aprobadas en [REGLAS.md](REGLAS.md) y las decisiones relevantes y sus estados en [DECISIONES.md](DECISIONES.md).
- Actualizar [DATOS.md](DATOS.md) al incorporar fuentes o verificar relaciones, y este protocolo cuando cambie la forma de trabajo.
