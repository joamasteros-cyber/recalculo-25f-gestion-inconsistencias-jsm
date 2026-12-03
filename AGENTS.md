# Protocolo de trabajo del proyecto 25-F

## Colaboración y aprobación

- ChatGPT acompaña la exploración de antecedentes, el análisis, la discusión de alternativas y el diseño de reglas con el usuario. Codex mantiene la documentación, implementa y verifica los acuerdos y publica los resultados autorizados. GitHub versiona el código, las pruebas, la documentación, las reglas, las decisiones y los manifiestos. La carpeta operativa del proyecto en Google Drive es la fuente vigente de antecedentes y entregables. [Carpeta operativa](https://drive.google.com/drive/folders/1VuzlF6XmIWzEYa8DKqI62TDbj38xiW2I) · [Responsabilidades y ubicaciones](DATOS.md#ubicaciones-en-google-drive)
- Las reglas de negocio no se pueden modificar unilateralmente. Documentar las hipótesis y propuestas como pendientes. Si una regla resulta ambigua, informar sus efectos, conservar los criterios vigentes y registrar la decisión pendiente cuando afecte el resultado.
- Trabajar mediante cambios incrementales. Preservar los archivos originales y registrar la procedencia de las modificaciones. Usar entornos autorizados por el usuario y almacenar en Drive solo la información corporativa cuyo almacenamiento esté autorizado.

## Ramas y publicación

- Desde el 2 de diciembre de 2026, usar el [repositorio oficial de la organización](https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias) como remoto `origin` para desarrollo y publicación. El [repositorio personal](https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias) es respaldo histórico de solo lectura. Conservar sus referencias en los registros de publicaciones y decisiones anteriores.
- Trabajar en la rama permanente `desarrollo`, creada desde `main`. Recuperar la última versión publicada de `desarrollo` antes de implementar y comprobar los cambios concurrentes antes de publicar.
- En cada iteración ordinaria, consultar solo los antecedentes vigentes necesarios en `datos/`, publicar los cambios de código y documentación directamente en `desarrollo` y generar o actualizar los entregables afectados en `resultados/desarrollo/`. Evitar duplicar resultados intermedios en GitHub y hacer sincronizaciones completas entre plataformas. Los cambios menores se publican sin pull request. [Antecedentes](https://drive.google.com/drive/folders/1K3yargJqIjvLPnuXCSzXlVshoV13ht__) · [Entregables de desarrollo](https://drive.google.com/drive/folders/103ImIYiBVGhmxXtwAS2HUzCPfizWyUZY)
- Al informar el resultado, indicar qué archivos cambiaron y dónde quedaron disponibles.
- Publicar cada iteración enviada a revisión o auditoría en una carpeta de Drive independiente y conservar los IDs de archivos previos. Verificar por descarga su paridad con Git. [Ubicaciones](DATOS.md#corte-candidato-h21-comunas-v73)
- Conservar `desarrollo`, el historial y los cambios ajenos al encargo. Usar commits que agrupen cambios relacionados.

## Consolidación de versiones

Cuando el usuario solicite cerrar una versión:

1. Identificar el commit de código, la versión de las reglas, los antecedentes efectivamente usados y los entregables definitivos.
2. Incorporar a GitHub las entradas y salidas necesarias para la portabilidad y reproducibilidad que puedan conservarse allí por su tamaño y naturaleza. Transferir únicamente archivos nuevos o modificados y comparar los hashes de origen y destino después de la transferencia. Para los archivos que deban permanecer en Drive, registrar ID, versión, ubicación y hash en GitHub e informar si la versión no queda autocontenida. [Gestión de archivos grandes](DATOS.md#archivos-grandes)
3. Reunir en cada entrega a auditoría o aprobada todos los productos de resultado del corte precedente, incluidas las subcarpetas y los compañeros de navegación. Conservar los heredados por SHA-256, sustituir sólo los productos autorizados y agregar los nuevos. Mantener una única pareja 02A/03 por corte. Publicar el mismo inventario en el GitHub privado y en Drive con índice, manifiesto, procedencia, IDs y comprobación por descarga. Preservar las entregas históricas y documentar las excepciones autorizadas con motivo, ubicación y huella. OneDrive sólo consume los archivos versionados en Git.
4. Registrar en un manifiesto la correspondencia entre código, reglas, antecedentes y entregables. Preparar un único pull request desde `desarrollo` hacia `main`. La fusión y cualquier modificación de `main` requieren autorización explícita.
5. Tras la aprobación confirmada, conservar la versión aprobada de los entregables en `resultados/aprobados/`, preservando los históricos. Declarar la consolidación completa solo después de resolver las operaciones pendientes y las discrepancias entre plataformas. [Entregables aprobados](https://drive.google.com/drive/folders/1xfGZ2nab1O8Lj8uOjrXjbFkcvprY6Y-p)

## Desarrollo de automatismos por eje

- Mantener 02A y 03 como libros comunes de desarrollo. Tras cada eje, cotejar por C25, conservar el valor anterior y publicar la versión operativa con el libro de gestión específico y la evidencia.
- Conservar las columnas auxiliares al final de 02A según el contrato del eje. Comunas conserva cuatro en BB:BE. Mecanismos V3 usa cinco en BF:BJ, con BI para la normalización anterior numérica y BJ para el comentario original íntegro. El preflight excluye de la proyección al motor las extensiones de gestión reconocidas.
- Conservar las columnas y hojas de gestión del maestro 03. Localizar Tratamiento, Estado y Resultado automático por los encabezados reales de la hoja de cada eje. Actualizar sólo los campos autorizados y agregar sólo el catálogo del eje que se desarrolla. Preservar otros ejes, aportes humanos y navegación.
- Preservar en los libros comunes los aportes humanos y las extensiones posteriores. Cotejar la copia vigente antes de aplicar y comprobar el flujo completo sobre su salida. Usar la prosa visible en Resultado automático y la proyección de IDs CO reales en AV según el contrato V7, con casos internos persistentes y alcance de C25 comprobado.
- Conciliar las escrituras, verificaciones sin escritura, reservas, consultas y cierres por sus distintas unidades. Un producto de ensayo requiere su posterior revisión. [Reglas H2.1 V7.1](docs/reglas_negocio/comunas_post_auditoria_v7_1.md)

## Continuidad obligatoria del proyecto

- `docs/CONTINUIDAD_NEGOCIO_25F.md` es la memoria principal de negocio y el punto de entrada obligatorio para retomar el proyecto.
- Al iniciar o reanudar una sesión, lee este archivo de instrucciones, la continuidad y `docs/PROTOCOLO_CONTINUIDAD_25F.md` antes de decidir o implementar.
- Usa la [skill de inicio](.agents/skills/inicio-recalculo-25f/SKILL.md) y la [guía de instalación](docs/INSTALACION_25F.md) para preparar y verificar una sesión reproducible.
- Comprueba la rama, los commits publicados y los cambios locales frente al último punto de reanudación; consulta las fuentes vigentes del alcance.
- Retoma desde la última acción verificada y persistida, distinguiendo lo terminado, lo pendiente y el siguiente paso autorizado.
- Actualiza la continuidad cuando cambien materialmente decisiones, reglas, fuentes, implementación, verificaciones, productos, publicación o bloqueos.
- Registra las decisiones cuando se adoptan y los resultados cuando se verifican; no esperes al final del chat para guardar todo el avance.
- Mantén al comienzo un resumen vigente con etapa, corte, referencias comprobadas, último resultado, pendientes y siguiente acción concreta.
- Distingue propuesto, aprobado, implementado, verificado, publicado, aplicado y cierre verificado; un estado no acredita los demás.
- Conserva el fundamento y alcance de las decisiones, las casuísticas relevantes y los criterios que fueron reemplazados, enlazando su sucesor.
- Vincula cada decisión y resultado con instrucciones, fuentes, reglas, archivos, evidencias o registros persistentes; no inventes aprobaciones.
- Preserva DXI, DXQ, DXR, C25 y sus relaciones; identifica los subíndices de gestión como auxiliares, conserva la definición de cada unidad y denominador, y documenta los cambios autorizados de universo.
- Registra los SHA de código y los IDs/hashes de productos realmente comprobados, sin exigir que un documento contenga el hash de su propio commit.
- Añade una entrada breve de bitácora por cambio material: fecha, cambio, fundamento, evidencia, estados y consecuencia para el siguiente paso.
- Conserva la memoria de negocio existente; una actualización no puede reemplazarla por un resumen que elimine acuerdos, ejemplos o motivos relevantes.
- Antes de terminar una unidad de trabajo o realizar una entrega, deja un punto de reanudación con lo hecho, lo pendiente, los bloqueos y la siguiente acción.
- Antes de una consolidación, comprueba la coherencia entre continuidad, estado, reglas, decisiones, manifiesto y productos del corte.
- Antes de guardar, relee las versiones actuales y preserva los aportes concurrentes mediante cambios localizados y revisión del diff.
- Comprueba que la actualización quedó guardada y, cuando corresponda al encargo, publicada; informa su referencia real.
- Si no puedes persistirla, indica qué quedó sin guardar y entrega el texto recuperable; no declares que la memoria está actualizada.
- Una sesión sin cambios materiales no requiere un commit vacío. Este protocolo no autoriza aplicaciones al motor ni fusiones futuras a `main`.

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
- Mantener la [memoria de continuidad](docs/CONTINUIDAD_NEGOCIO_25F.md) siguiendo el [protocolo obligatorio](docs/PROTOCOLO_CONTINUIDAD_25F.md).
- Actualizar [DATOS.md](DATOS.md) al incorporar fuentes o verificar relaciones, y este protocolo cuando cambie la forma de trabajo.
