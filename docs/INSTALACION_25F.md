# Instalación y comprobación de arranque del proyecto 25-F

Se verificó el entorno con Git y Python 3.12.14 en Linux x86_64. Para clonar o publicar usa una identidad de GitHub con los permisos correspondientes sobre el repositorio de la organización. Para descargar antecedentes o productos usa tu cuenta autorizada de Drive.

## Recuperar el repositorio y la rama

Para una copia nueva, ejecuta desde el directorio de trabajo que alojará el repositorio.

```sh
git clone --branch desarrollo https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias.git
cd recalculo-25f-gestion-inconsistencias
git remote -v
git status -sb
git rev-parse HEAD
git ls-remote origin refs/heads/main refs/heads/desarrollo
```

En una copia existente, comprueba que las URLs de lectura y escritura de `origin` apuntan a la organización antes de operar. Si `origin` apunta al respaldo histórico, actualiza la URL de esa copia con `git remote set-url origin https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias.git` y vuelve a comprobar `git remote -v`. Si existe una URL de escritura explícita, alinéala también con `git remote set-url --push origin https://github.com/davidrivasdos2/recalculo-25f-gestion-inconsistencias.git`. Conserva los cambios locales y compara el HEAD con el remoto y con la [memoria](CONTINUIDAD_NEGOCIO_25F.md#estado-vigente-y-punto-de-reanudación). Los SHA registrados en la [decisión de migración](../DECISIONES.md#migración-del-repositorio) identifican los cortes iniciales.

## Crear y verificar el entorno de Python

Ejecuta los comandos desde la raíz del repositorio. En Linux x86_64, el archivo de restricciones reproduce las versiones directas y transitivas de la instalación verificada. En otros sistemas, usa los rangos de `requirements-hito1.txt` y ejecuta las mismas comprobaciones con el intérprete de tu entorno. En Windows, crea el entorno con `py -3.12 -m venv ..\.venv-recalculo-25f` y usa `..\.venv-recalculo-25f\Scripts\python.exe` en los comandos.

```sh
python3.12 -m venv ../.venv-recalculo-25f
../.venv-recalculo-25f/bin/python --version
../.venv-recalculo-25f/bin/python -m pip install -r requirements-hito1.txt -c constraints-python312-linux.txt
../.venv-recalculo-25f/bin/python -m pip check
../.venv-recalculo-25f/bin/python -B -m unittest -v tests.test_h21_comunas_v7.CasosSintéticosV7
```

El resultado esperado es `No broken requirements found.` y dos pruebas aprobadas sin omisiones. Estas pruebas ejercitan grafías y cobertura por episodio con datos sintéticos. La aceptación funcional de los libros requiere la prueba en copias con Excel de escritorio.

## Verificar una descarga de Comunas V7

Descarga la planilla mediante su enlace de Drive en el [manifiesto V7](../manifiestos/hito2-1-comunas-v7.json) y guarda el archivo original fuera del repositorio. Calcula el SHA-256 del archivo descargado y coteja su tamaño y huella con la entrada correspondiente del manifiesto. En Linux usa `sha256sum "/ruta/Planilla de registros propuestos para incorporación.xlsx"`. En Windows usa `Get-FileHash -Algorithm SHA256 -LiteralPath "C:\ruta\Planilla de registros propuestos para incorporación.xlsx"`. El [registro de la comprobación](../DATOS.md#corte-operativo-h21-comunas-v7) identifica el producto y su copia Git.

La [skill de inicio](../.agents/skills/inicio-recalculo-25f/SKILL.md) usa este procedimiento y remite al punto de reanudación para continuar el trabajo autorizado.
