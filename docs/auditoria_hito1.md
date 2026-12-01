# Navegación y contrato de auditoría futura

El Hito 1 V2 prepara diagnósticos y condiciones de cierre. El estado inicial de la gestión es Pendiente de aplicación, Pendiente de revisión, Falta información o Pendiente de respuesta. La base de referencia conserva sus datos originales y agrega tres columnas DXI. Los enlaces relativos desde el maestro llevan al formulario operativo y al C25 acreditado, manteniendo en el puente el rol. El DXQ del formulario devuelve a la fila correspondiente del maestro. Los tres libros descargados deben quedar en la misma carpeta.

En A1 se materializa el DXI del BR de origen acreditado por barra–Dx y literal histórico. Si BR nombra varios paños, el puente conserva su texto y el paño acreditado, con reserva de atribución cuando solo hay nombre. En G3 se coteja la ficha Dx/S/E/barra/paño/alimentador con el alcance del maestro y se identifica el contexto, no una fila a editar. En A3 se cotejan atributos y fechas; un conjunto equivalente puede mostrar ambos DXI en cada candidato, separados por ` | `. A4 y A5 carecen de fila propia en esta etapa.

## Evidencia a cotejar en el cierre

| Caso | Control de cierre |
|---|---|
| Ausencia estructurada A1 | Respaldo aprobado y alcance correcto; se eliminó la falta de pronunciamiento de ese paño; otros comentarios conservados. |
| Nuevos consumos A1 | Filas efectivamente incorporadas, claves persistentes, concordancia con la respuesta aprobada, mínimos y episodio; ausencia de duplicados; eliminación de la inconsistencia del paño. BR NO APLICA solo después de verificar todo el alcance. |
| A1 mixto | Cotejar tanto incorporación de las filas como respaldo de los alcances justificados. |
| A1 parcial o insuficiente | Preservar la observación abierta y su evidencia; ausencia opcional de LD por sí sola no bloquea cierre. |
| Padre A1 | Verificar todos los DXQ necesarios de la barra–Dx. Una acción en un paño no cierra el padre. |
| Comunas | Cotejar ficha, comuna y alcance; filas nuevas efectivamente incorporadas, cuando corresponda, antes de regularizar BO. |
| Mecanismos | Comparar AI/AJ/AK y respaldo antes/después, validar episodio y grupo, preservar otros bloques. |
| SE/LD sin registro | Confirmar ausencia respaldada o incorporación por instalación/punto, mínimos y episodio; evitar duplicados. |

Guardar decisiones de ingenieros en un maestro de trabajo separado. La CLI y la UI requieren una carpeta nueva si el destino contiene un maestro. La auditoría posterior debe leer la pareja base/maestro versionada, confirmar acciones efectivas y revisión cruzada, conservar original y evidencia, y permitir reabrir un caso si se modifica después. El recálculo integral y la verificación de EnS son adicionales al cierre por consulta.

## Controles que pueden repetirse

`python -m unittest discover -s tests -v` incluye aritmética acotada, mínimos, catálogos, precedencias, mezclar acciones, escenarios sin máximo y equivalencia. La CLI vuelve a abrir todos los Excel, confirma los encabezados ejecutivos y las cifras contra su maestro, comprueba las referencias relativas y la identidad de las celdas de base. La edición verifica XML y componentes ZIP, incluidas fórmulas y cachés. El informe de corrida documenta el cotejo visual, ejemplos reales y verificaciones de publicación.

[Metodología de diagnóstico](metodologia_procesabilidad.md)
