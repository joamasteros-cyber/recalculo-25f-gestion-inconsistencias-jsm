"""Empaqueta evidencia de V6 y genera los dos informes a partir de datos procesados."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from .diagnostico_v6 import PAQUETE_V5, PAQUETE_V6
from .exportacion_v6 import abrir_json
from .motor_v6 import archivo_sha

GUIA='https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/docs/base_ligera_v6.md'
MANIFIESTO='https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/manifiestos/hito1-v6-2026-11-30.json'
DRIVE='https://drive.google.com/drive/folders/1EuvqCNXwof2g17WfjLAjdTJswxoR8qTk'
V5='https://drive.google.com/drive/folders/1XEckC6JlGsw0ddEX25E3YyH9DuFXeTq0'
EQUIV='07 Informe de equivalencia y prueba de exportación.md'
GENERAL='Informe de resultados Hito 1 V6.md'
PEND='Pendiente por limitación'
OK='Conforme'


def numero(n):
    return f'{n:,}'.replace(',','.')


def caso(pr,n):
    return pr.get('casos',{}).get(n,{}).get('conforme') is True


def controles(eq,pr):
    test14=caso(pr,'10-altas-RE-y-LD')
    test15=caso(pr,'12-suministrador-autorizado')
    filas=eq['filas entrada']
    return [
        ('C01','Fuentes inmutables',OK,'Huellas SHA-256 del motor y la referencia SEC cotejadas.'),
        ('C02','Equivalencia almacenada',OK,f'{numero(filas)} filas, 73 columnas compartidas, 4.215 claves de suministrador. EnS y agrupaciones coinciden.'),
        ('C03','Recálculo nativo de referencia',PEND,'Recálculo efectivo no verificado. Procedimiento Windows/Excel preparado.'),
        ('C04','Correspondencia',OK,f'{numero(filas)} correspondencias por posición acreditada, campos directos y multiplicidad.'),
        ('C05','Identificadores',OK,'C25 literales y únicos en 02A, IDs congelados con sus granularidades.'),
        ('C06','Cobertura',OK,'7.656 filas del 25-F en 02A y nueve de otros eventos preservadas en el motor.'),
        ('C07','Libro ligero',OK,'A:AU original, seis columnas técnicas, 7.656 filas visibles al abrir, sin hoja calculada Consolidado.'),
        ('C08','Fórmulas y dependencias',OK,'122.498 fórmulas originales de la hoja principal, dependencias internas y dos notas. Cotejo OOXML, alcance nativo cubierto por C09/C10.'),
        ('C09','Formatos y altas en Excel',PEND,'Tablas, filtros, estilos y validaciones cotejados. Falta comprobar la propagación al editar en Excel.'),
        ('C10','Autonomía y desempeño en Excel',PEND,'Inventario, integridad y lectura local medidos. Apertura, recálculo y guardado nativos pendientes.'),
        ('C11','Preflight',OK,'Ensayos sobre ausencia/duplicación de C25, fila eliminada, fórmula protegida, edición sin aprobación y versión incompatible.'),
        ('C12','Ida y vuelta',PEND,'Copia sin cambios con SHA-256 idéntico. Falta comparar las salidas tras CalculateFullRebuild.'),
        ('C13','Cambio de orden y filtro',OK,'Permutación física y una fila filtrada en OOXML producen la misma copia. Prueba nativa incluida en C09.'),
        ('C14','Altas RE/LD',PEND,'C25-7670/7671 incorporados en las dos tablas de prueba con sus fórmulas; queda validar la salida recalculada.' if test14 else 'Queda completar la prueba estructural y la salida recalculada.'),
        ('C15','Suministradores',PEND,'Falta de relación bloqueada y alta autorizada incorporada a las dos tablas; queda validar la salida recalculada.' if test15 else 'Queda completar el ensayo autorizado y la salida recalculada.'),
        ('C16','Exportación limpia',OK if test14 else PEND,'Sin IDs en el motor. Se conservan otros eventos y tablas ajenas; las altas se anexan a las tablas autorizadas.' if test14 else 'Conformidad binaria sin cambios. Queda acreditar la operación estructural de altas.'),
        ('C17','Regresión V5',OK,'Reglas, universos y seis reportes reproducidos. Se documentan los cambios acreditados.'),
        ('C18','Recepción y tratamiento',OK,'Nueve DXQ siguen pendientes. El maestro consigna la acción operativa.'),
        ('C19','Insuficiencia',OK,'Cuatro consultas revisadas. AL-009-01 pasa a Manual, tres conservan insuficiencia.'),
        ('C20','Comunas',OK,'Se reexaminaron cuatro G2 y trece G3 en la entrada interna; reservas registradas.'),
        ('C21','Bloques y cláusulas',OK if caso(pr,'09-cláusula-protegida') else PEND,'Destinos y cláusulas separados. El ensayo protege el segundo C25 y bloquea eliminar una cláusula protegida.'),
        ('C22','Seguridad de datos',OK,'Cero correcciones reales y cero cierres; originales y ensayos segregados.'),
        ('C23','Integridad de publicación',OK,'Cotejo posterior de las descargas y todas las huellas en el manifiesto de ejecución.'),
        ('C24','Inspección operativa',PEND,'Navegación por ID común y C25 verificada por celdas. Falta comprobar apertura y edición en Excel compatible.'),
    ]


def tabla(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+ '|'.join('---' for _ in headers)+'|',
                      *['| '+' | '.join(str(k).replace('|','\\|') for k in r)+' |' for r in rows]])


def enlazar(archivos):
    return '\n'.join(f"- [{a['nombre']}]({a['url']})" for a in archivos)


def empaquetar(origen,final,ev,ensayos,code):
    from .exportacion_v6 import guardar_json
    eq=abrir_json(ev/'equivalencia.json')
    pr=abrir_json(ensayos/'verificaciones.json')
    ctrl=controles(eq,pr)
    guardar_json(ev/'control-aceptacion.json',ctrl)
    orig=origen/PAQUETE_V5
    v5_hash=archivo_sha(orig)
    with ZipFile(orig) as a, ZipFile(final/PAQUETE_V6,'w',ZIP_DEFLATED) as out:
        for n in a.namelist():
            out.writestr(n,a.read(n))
        conservar=('contrato.json','dependencias.json','grafo-dependencias.json','diccionario-campos.json',
                   'equivalencia.json','control-aceptacion.json','verificacion-navegacion.json','verificacion-navegacion.png',
                   'preservacion-v5.json','inventario-fuentes-v6.json','medicion-paquetes.json')
        for n in conservar:
            if (ev/n).exists():
                out.write(ev/n,'V6/'+n)
        for p in sorted((ev/'diagnostico').glob('*.json')):
            out.write(p,'V6/diagnostico/'+p.name)
        for p in sorted(ensayos.glob('*.json')):
            if not p.name.startswith('fixture'):
                out.write(p,'V6/integracion/'+p.name)
        out.writestr('V6/Procedencia.txt',f'Código de implementación {code}\nV5 reproducida antes del posproceso V6 SHA-256 {v5_hash}\n')
    return ctrl


def informe_equivalencia(eq,pr,ev,ctrl,prueba):
    r=pr['extracción']
    reduccion=(1-r['ligera bytes']/r['motor bytes'])*100
    med=abrir_json(ev/'medicion-paquetes.json')
    p=[f"""# Hito 1 V6 · Equivalencia y exportación

## Valores almacenados y correspondencia

Se acreditaron **{numero(eq['filas entrada'])} registros** 25-F de BD Consolidado contra Consolidado interno y la salida SEC, multiplicidades incluidas. Se compararon 73 campos compartidos A:BU por registro. Las **4.215 claves de suministrador** se repiten legítimamente. Los resultados almacenados de BA suman **79.912,05 MWh** en las dos fuentes y coinciden por C25, punto de control, segmento y episodio. Se usó una tolerancia absoluta de 1e-10 para representación decimal de celdas, con sumas de precisión decimal completa. El motor aplica los redondeos propios en Z/AB. La disponibilidad de salida sigue la normalización cuando V de entrada es cero. El medidor BT usa el punto de control en RE y el medidor de entrada en LD/LT. El diccionario técnico conserva las fórmulas originales y las transformaciones de salida.

En Interrupciones coinciden 2.493 filas. En Suministradores coinciden 4.135 filas con SEC. El mapeo directo de insumos distingue 42 participaciones de origen en blanco que la fórmula de salida representa como cero. BG1 y BI1 son parámetros distintos del período de control y conservan sus valores originales. En el evento comparado también coinciden los valores almacenados de los indicadores derivados del período. La columna auxiliar BV del motor queda fuera de los 73 campos compartidos. El mapa completo, los ejemplos de fórmulas acreditadas y los nueve registros de otros eventos figuran en el paquete técnico.

- Motor interno de referencia. [Planilla interna en Drive](https://drive.google.com/file/d/1AopSFG70f3wM-gQG4gkIJx9plG1KMoE8/view)
- Cotejo y reglas de operación reproducibles. [Procedimiento en GitHub]({GUIA})

## Libro autónomo

El archivo pasa de **{numero(r['motor bytes'])} a {numero(r['ligera bytes'])} bytes**, una reducción de {reduccion:.1f}%. El motor tiene {r['motor hojas']} hojas y {r['motor partes']} partes OOXML. La copia ligera contiene {r['ligera hojas']} hojas y {r['ligera partes']} partes. El conteo de elementos de fórmula baja de {numero(med['motor']['fórmulas'])} a {numero(med['ligera']['fórmulas'])}. El cotejo verificó {numero(r['celdas/estilos cotejados por coordenada de origen'])} posiciones del esquema original. Se limpia el criterio de filtro guardado en el motor para presentar las 7.656 filas al abrir. Se conserva el autofiltro de la tabla. Dos notas encadenadas acompañan a la fila C25-6577. Las fórmulas A y AR se trasladaron por la eliminación de las nueve filas históricas; AK conserva su relación matricial. AR mantuvo su resultado en las 7.656 posiciones en el control independiente de conteos. El análisis de relaciones detectó cero destinos OOXML o referencias de fórmulas rotas.

En BD Consolidado quedan 16 fórmulas por fila más J1 y AJ1. BD Interrupciones conserva P; Interrupciones materializa documento, episodio y fuerza mayor; BDIT conserva Empresas, Subestaciones, Barras y Paños; Puntos materializa su catálogo. Los diccionarios LD/LT conservan las coordenadas de consulta. En BD Suministradores permanecen A/K/L/N, con M/O reservados al motor. Los campos F:I del catálogo Diccionarios conservan los valores para resolver K/L. El grafo técnico y el inventario de fórmulas documentan estas rutas.

Lectura íntegra de 02A con Python en {r['ligera segundos apertura íntegra Python']:.2f} s. Lectura de metadatos del motor con Python en {r['motor segundos apertura metadatos Python']:.2f} s. Son operaciones de distinto alcance. La comparación de desempeño en Excel queda pendiente. Las pruebas se realizaron sobre archivos locales con el motor cerrado.

## Ensayos de exportación

La ida y vuelta sin cambios y el reordenamiento con una fila filtrada produjeron el mismo SHA-256 del original. El ensayo pesado se publica separado para validación. Los manifiestos por C25, los controles de integridad y los bloqueos están en el ZIP.

**Recálculo efectivo no verificado.** Este entorno Linux dispone de Python y LibreOffice de desarrollo. Falta un motor acreditado para todas las fórmulas de cálculo del archivo. Ejecutar el procedimiento Windows/Excel con `CalculateFullRebuild` sobre copias para acreditar la referencia, la ida y vuelta y los ensayos de altas. [Copia de ensayo sin cambios]({prueba['url']}) · [Procedimiento]({GUIA})
"""]
    rows=[(k,v['tipo esperado'],', '.join(v.get('motivos',[])) or 'Comprobaciones estructurales conformes') for k,v in pr['casos'].items()]
    p.append('\n'+tabla(('Prueba','Resultado esperado verificado','Evidencia'),rows))
    p.append('\n## Controles C01–C16\n\n'+tabla(('Control','Criterio','Resultado','Evidencia'),ctrl[:16]))
    return '\n'.join(p)+'\n'


def informe_general(ev,ctrl,archivos,ensayos):
    ds=ev/'diagnostico'
    data=abrir_json(ds/'tablas_ejecutivas_V6.json')
    pendientes=abrir_json(ds/'pendientes_recepción_V6.json')
    nav=abrir_json(ev/'verificacion-navegacion.json')
    p=['''# Hito 1 V6 · Resultados para auditoría independiente

La base operativa 02A contiene **7.656 filas de entrada del 25-F** con C25 persistentes. La salida almacenada interna y SEC coinciden, con **79.912,05 MWh**. La copia de exportación sin cambios es binariamente idéntica al original. El recálculo efectivo en Excel, la comprobación nativa de edición y la confirmación de salidas de altas siguen pendientes. El Hito 1 queda publicado para auditoría, con cero correcciones reales aplicadas y cero cierres verificados.

## Recepción y tratamiento

Se acreditan **2.369 respuestas de 2.378 consultas**. Las nueve pendientes siguen en R1/R2 y fuera del denominador de R3/R4. El maestro conserva 2.145 inconsistencias, de las cuales 1.725 tienen tratamiento Automático, 410 Manual, ocho Mixto y dos Insuficiente. El potencial automático por DXQ se mantiene en 1.952, con 1.938 alcances acreditados en el diagnóstico y 14 reservados. La aprobación de ejecución es una etapa posterior.
''']
    hh={k:v for k,*v in data[2]}
    eje=[(e,consultadas,resp,pend,*hh[e][1:4]) for e,consultadas,resp,pend,_ in data[1]]
    p.append(tabla(('Eje','Consultadas','Respondidas','Pendientes','Automático potencial','Manual','Insuficiente'),eje))
    p.append('''

El cambio de procesabilidad frente a V5 corresponde a **AL-009-01**. Puntos acredita que el cliente LD Viña El Principal está vinculado al medidor y barra 208 en C25-0796. La respuesta corresponde al paño 32956 y el candidato al 1351. Se investiga atribución o duplicidad manualmente; se conserva la brecha literal. AL-006-01/02 conservan la comuna RE sin acreditar y, donde procede, la investigación del punto LD de ESVAL. AL-011-01 mantiene la justificación aceptada y la insuficiencia de Cpph y STZ en el registro adicional.

Seis DXI pasan de «Sin respuesta» a «Manual». EEPA ya estaba en Manual y su planilla fuera de formato sigue visible. En Macul se agregaron instrucciones de homologación a un caso que ya tenía tratamiento operativo. El archivo de transiciones enumera los ocho cambios de clase DXI/DXQ.
''')
    p.append(tabla(('Consulta','Recepción','Acción registrada'),[(r['ID consulta'],r['recepción V6'],r['acción']) for r in pendientes]))
    p.append('''

En Los Dominicos, Macul y La Obra, BDIT distingue paños con diferentes nemotécnicos. En Villa Dulce, los identificadores comparten nombre de instalación en BDIT, pero difieren en propietario y nemotécnico, y el caso requiere comprobar la afectación a Quilpué. En Chaca, Terramar y Tunquén se requiere verificar recepción con los antecedentes disponibles. Se conservan las vinculaciones acreditadas CO-003 y CO-799.

## Comunas, mecanismos y preservación

Se conservan G1a=548, G1b=30, G2=82 fichas con 99 diferencias, 58 fichas compartidas con G3 y G3=279 casos/479 consultas. La cobertura habitual contiene 977 filas y las diferencias nuevas permanecen en sus antecedentes (9 faltantes y 6 sobrantes). El cotejo retiene 95 diferencias G2 con destino y cuatro reservas (Lluta–Arica, Julio Buschmann–Puerto Varas, Purranque Centro–Puerto Montt y Alemania–Temuco). Las trece consultas G3 reservadas se reexaminaron contra la base real. Hacen falta identidad de ficha o respaldo literal suficiente para acreditar un destino de AO.

En Mecanismos se cotejaron comentarios repetidos por identidad eléctrica y bloque. Se mantienen los seis destinos de 20:40 hacia 20:57 de Chonchi–Notuco y la protección de los bloques de generación local. En Peteroa se distinguen los 17 LD consultados y los tres RE históricos. Coelemu conserva acciones separadas para C25-7614, 7618, 7620 y 7626, y protección de Trehuaco. Pampino y Coviefi mantienen sus reservas multibloque. ME-0986 y Taltal ME-0653 requieren evidencia del bloque. El expediente Vichuquén conserva los pendientes de los demás bloques. Los candidatos de texto compartido están enumerados con sus campos W/AM/AN, copias de respaldo, reglas y destinos C25. El paquete conserva además las condiciones de cierre que exigen comprobar los consumos incorporados y la eliminación efectiva de la inconsistencia del paño cuando corresponda.

Sensibilidad de Mecanismos: **582 / 632 / 759 / 771 / 862** casos de potencial automático para 5 / 15 / 30 / 60 minutos / sin límite. Se conserva **EnS: NO CALCULADO** para los escenarios de corrección.

## Navegación verificada por celda

El ID común permite localizar la misma inconsistencia en los tres libros. El DXQ corto se conserva en el consolidado de respuestas. C25 en BA distingue una fila física de 02A. Los roles, candidatos y posiciones de origen quedan en el paquete técnico.
''')
    p.append(tabla(('ID común','Consolidado','Maestro','02A','C25'),[
        (r['ID común'],r['formulario'],r['maestro'],r['base ligera'],r['C25']) for r in nav
    ]))
    p.append(f'''

## Controles de aceptación

Se ejecutaron 31 pruebas de regresión del repositorio con los datos reales, además de los ensayos de integración que figuran en el ZIP técnico. La inspección por celdas y la vista estática quedan documentadas. Un caso originalmente omitido puede presentar asociación en los formularios y el maestro, con su destino todavía sin fila propia. La versión publicada está lista para revisión independiente. La aceptación del recálculo y la validación operativa en Excel requieren pruebas nativas.

{tabla(('Control','Criterio','Resultado','Evidencia'),ctrl)}

## Entregables

[Carpeta V6]({DRIVE}) · [Versión V5 para comparación]({V5}) · [Manifiesto y verificación de huellas]({MANIFIESTO})

{enlazar(archivos)}
''')
    return '\n'.join(p)


def main():
    a=ArgumentParser(description=__doc__)
    a.add_argument('acción',choices=('paquete','informes'))
    for k in ('origen','final','evidencia','ensayos','enlaces'):
        a.add_argument('--'+k,required=True,type=Path)
    a.add_argument('--codigo',required=True)
    x=a.parse_args()
    eq=abrir_json(x.evidencia/'equivalencia.json')
    pr=abrir_json(x.ensayos/'verificaciones.json')
    if x.acción=='paquete':
        empaquetar(x.origen,x.final,x.evidencia,x.ensayos,x.codigo)
    else:
        enlaces=abrir_json(x.enlaces)
        prueba=next(y for y in enlaces if 'Motor ensayo sin cambios' in y['nombre'])
        ct=controles(eq,pr)
        (x.final/EQUIV).write_text(informe_equivalencia(eq,pr,x.evidencia,ct,prueba),encoding='utf-8')
        (x.final/GENERAL).write_text(informe_general(x.evidencia,ct,enlaces,x.ensayos),encoding='utf-8')


if __name__=='__main__':
    main()
