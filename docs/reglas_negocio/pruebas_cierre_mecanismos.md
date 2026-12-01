# Pruebas previstas para el cierre de Mecanismos

| Caso | Preparación | Comprobación de la futura auditoría |
| --- | --- | --- |
| Rectificación con respaldo de otro bloque | Un registro requiere igualar normalización a disponibilidad y su comentario contiene evidencia válida de generación para otro bloque. Se identifican ambos bloques por clave y episodio. | La normalización del bloque autorizado coincide con la disponibilidad. Se conserva íntegra la cláusula de respaldo del otro bloque. La sustitución global del comentario da resultado Observado. |
| Comentario compuesto sin delimitación acreditada | La misma celda mezcla traspaso y recuperación con barra. El antecedente distingue dos acciones pero no permite adjudicar cada cláusula a un bloque. | La ejecución mantiene la reserva. Una modificación que elimina o reasigna una cláusula da resultado Observado y la auditoría conserva los literales. |
| Grupo con respuestas equivalentes | Dos registros indistinguibles tienen la misma propuesta y sus IDs individuales están ligados a los mismos candidatos. Uno de los registros tiene un respaldo válido anterior relativo a otro episodio. | La auditoría comprueba todos los destinos del grupo y la preservación de episodios ajenos. Una modificación en solo un candidato o la pérdida del respaldo deja el grupo Observado. |
| Comentario ya aplicado por ingeniería | La versión de trabajo mantiene el respaldo admisible con la hora requerida. La captura conserva la clave original y ambas versiones. | La auditoría puede verificar el cierre sin duplicar el comentario. Una segunda auditoría produce el mismo resultado y las huellas de las bases de trabajo se mantienen. |

Los escenarios incluyen negativos para pérdida de respaldo, aplicación sobre una clave distinta y alcance parcial. Las entradas serán copias de trabajo controladas y la salida será un informe independiente.
