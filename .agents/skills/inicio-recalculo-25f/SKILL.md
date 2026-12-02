---
name: inicio-recalculo-25f
description: Preparar o reanudar una sesión del proyecto de recálculo 25-F. Usar al incorporar a otro ingeniero o agente, migrar un entorno o comprobar continuidad antes de trabajar en un corte del proyecto.
---

# Inicio del proyecto 25-F

Ejecuta este procedimiento desde la raíz de la copia de trabajo.

1. Lee [AGENTS.md](../../../AGENTS.md), el [protocolo](../../../docs/PROTOCOLO_CONTINUIDAD_25F.md) y la [memoria de continuidad](../../../docs/CONTINUIDAD_NEGOCIO_25F.md). Consulta [ESTADO.md](../../../ESTADO.md), [DECISIONES.md](../../../DECISIONES.md), [DATOS.md](../../../DATOS.md), las reglas y el manifiesto del corte aplicable.
2. Comprueba con Git las URLs de lectura y escritura de `origin`, la rama local, los cambios sin publicar y los SHA de `main` y `desarrollo` en el remoto oficial. Trabaja sobre `desarrollo` de la organización y conserva los cambios ajenos. Usa el repositorio personal sólo como referencia histórica.
3. Prepara o comprueba el entorno con la [guía de instalación](../../../docs/INSTALACION_25F.md). Registra versión de Python, resultado de `pip check` y prueba focalizada. Si el encargo incluye comprobar Drive, descarga un archivo del corte y calcula su SHA-256 antes de afirmar paridad. Para Comunas V7 utiliza el [manifiesto](../../../manifiestos/hito2-1-comunas-v7.json).
4. Identifica la última acción verificada, los límites, los bloqueos y el siguiente paso autorizado. Usa la evidencia persistida y evita repetir auditorías, publicaciones o aplicaciones ya comprobadas. La comprobación de arranque se limita al entorno y al acceso que se haya probado.
5. Actualiza la memoria cuando haya un cambio material. Al entregar un corte a auditoría o al aprobarlo, reúne los resultados heredados, las sustituciones autorizadas y los nuevos productos. Coteja el inventario y sus huellas en Git y Drive. Publica únicamente el alcance autorizado y comprueba el SHA remoto. La fusión a `main` requiere autorización explícita y el cumplimiento de las condiciones del corte.

El [punto de reanudación](../../../docs/CONTINUIDAD_NEGOCIO_25F.md#estado-vigente-y-punto-de-reanudación) identifica el corte vigente y guía la siguiente sesión.
