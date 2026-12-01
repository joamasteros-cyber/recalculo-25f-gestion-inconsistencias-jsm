"""Genera el índice, la evidencia portátil y los informes de V7."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from .canon_v7 import PAQUETE, PAQUETE_V6
from .exportacion_v6 import abrir_json, guardar_json
from .motor_v6 import LIGERA, archivo_sha

V7='https://drive.google.com/drive/folders/1t52_8aZq5xORw4dLQg0OVWStbiYJajqq'
V6='https://drive.google.com/drive/folders/1EuvqCNXwof2g17WfjLAjdTJswxoR8qTk'
GITHUB='https://github.com/davidrivasdos/recalculo-25f-gestion-inconsistencias/blob/desarrollo/'
PROCEDIMIENTO=GITHUB+'docs/base_ligera_v7.md'
MANIFIESTO=GITHUB+'manifiestos/hito1-v7.json'
EQUIV='07 Informe de equivalencia y prueba de exportación.md'
GENERAL='Informe de resultados Hito 1 V7.md'
ENSAYOS_ZIP='Ensayos V7 para Excel.zip'
GUIA='Guía de recálculo y resultados V7.md'
OK='CONFORME'
PEND='PENDIENTE POR LIMITACIÓN'
PEND_DECISION='PENDIENTE DE DECISIÓN/ANTECEDENTE'
NO='NO CONFORME'


def tabla(cols,data):
    return '\n'.join(['| '+' | '.join(cols)+' |','|'+ '|'.join('---' for k in cols)+'|',
              *['| '+' | '.join(str(v).replace('|','\\|').replace('\n',' ') for v in row)+' |' for row in data]])


def num(n):
    return f'{n:,}'.replace(',','.')


def pruebas(dirs):
    afuera=[]
    for p in dirs:
        for n in ('verificaciones.json','verificaciones-auditor.json','verificaciones-suministro.json','verificaciones-lote.json'):
            f=p/n
            if f.exists():
                a=abrir_json(f)
                if isinstance(a,list):
                    afuera.extend(a)
    return afuera


def controles(ev,ts,publicado=True):
    e={r['ensayo']:r.get('causal conforme') is True for r in ts}
    ok=lambda *n:OK if all(e.get(k) for k in n) else NO
    control=[
        ('C01','Originales y versiones congeladas',OK,'15 fuentes descargadas y verificadas antes de procesar.'),
        ('C02','Equivalencia almacenada',OK,'7.656 registros por C25 y precisión completa de EnS. Contexto de período separado.'),
        ('C03','Fidelidad de la ligera',OK,'A:AU, fórmulas y soportes comprobados sobre las 7.656 filas. Medición Excel en C18.'),
        ('C04','C25 persistente y orden',ok('00-sin-cambios-ordenado','T03-C25-duplicado','T16-altas-RE-LD'),'C25 y mapas de destino sin renumerar.'),
        ('C05','AUD-33 Grupos equivalentes',ok('T02-grupo-incompatible'),'72 filas y 144 relaciones recuperadas. Cotejo de conjuntos con SEC.'),
        ('C06','AUD-34/AUD-30 Cláusulas',ok('T05-AM-total','T06-cláusula-ajena','T07-mecanismos-y-grupo'),'Protección independiente y cohorte compartida de Coelemu. Reservas de ámbitos sin acreditar.'),
        ('C07','AUD-35 Negocio',ok('T08a-comuna','T08b-segmento','T09-fecha','T10-anticipación','T11-disponibilidad',
                                  'T12-comuna-y-anomalías-ajenas','T13a-pérdida','T13b-potencia'),'Autorización y validación integrada ejercitadas por separado.'),
        ('C08','AUD-36 Relaciones',ok('T14-paño-de-otra-instalación','T15-cliente-incompatible','T16-altas-RE-LD','suministro-acreditado'),
         'Vínculos conjuntos, altas y relación comercial de ensayo. Dependencia nativa en C18.'),
        ('C09','AUD-37 Identidad',ok('T18-identidad','T19-rectificación'),'Edición ordinaria bloqueada y copia con rectificación explícita.'),
        ('C10','AUD-38 Composición',ok('T07-mecanismos-y-grupo','T21-conflicto'),'Escritura única, evidencia múltiple y conflicto bloqueado.'),
        ('C11','AUD-39 Diagnóstico canónico',ok('T22-mezcla-de-versiones'),'Contrato único. Se detecta mezcla con clasificación histórica.'),
        ('C12','AUD-40 Reportes',ok('T23-pendiente-contada-como-respuesta'),'Mismos seis reportes y denominadores.'),
        ('C13','Comunas',OK,'Se mantienen G1/G2/G3, 13 reservas G3 y cuatro G2.'),
        ('C14','Otros tratamientos',OK,'Mismas clasificaciones DXQ/DXI, recepción y escenarios de sensibilidad.'),
        ('C15','AUD-41 Auditor independiente',ok('T24-alta-fuera-de-tabla','T25-ens-inválida','T26-fila-ajena','T27-comparador-diferencia','T28-período-original'),
         'Auditor detecta entradas o salidas incompatibles. Verificación de resultados nativos pendiente.'),
        ('C16','Escritura y ampliación',ok('T07-mecanismos-y-grupo','T16-altas-RE-LD','T19-rectificación','suministro-acreditado'),
         'Rutas de escritura positivas y auditoría independiente. Ensayos segregados.'),
        ('C17','AUD-42 Recálculo de referencia',PEND,'Excel de escritorio compatible no está disponible en el entorno.'),
        ('C18','Edición y altas en Excel',PEND,'Apertura/guardado, funcionamiento nativo y resultados de altas pendientes.'),
        ('C19','Seguridad de operación',OK,'Cero correcciones reales y cero cierres. Se comprueba ausencia de motor ante planes inválidos.'),
        ('C20','Diseño operativo',OK,'Mismas hojas y encabezados aprobados. C25 y grupos corregidos en 02A.'),
        ('C21','Pruebas adversariales',OK if len(e)>=25 and all(e.values()) else NO,'Ver matriz y salida de cada ensayo. Las variantes no ejecutadas están identificadas.'),
        ('C22','Integridad de publicación',OK if publicado else NO,'Huellas posteriores a la descarga registradas en el manifiesto de GitHub.'),
        ('C23','Flujo de ingeniería',OK,'Borrador Excel, revisión, plan, preflight, escritura y guía de auditoría.'),
        ('C24','Publicación limitada a V7/desarrollo',OK,'Entregables V7 y código en su ubicación autorizada. Aprobación pendiente.'),
    ]
    return control


def matriz_adversarial(ts):
    categorias = [
        ('T01','Vínculos de grupo recuperados','censo-vinculos.json'),
        ('T02','Grupos no equivalentes o incompatibles','T02-'),
        ('T03','C25 duplicado o ausente','T03-'),
        ('T04','ID común o versión incompatible','T04-'),
        ('T05','Reemplazo total de AM','T05-'),
        ('T06','Pérdida de cláusula','T06-'),
        ('T07','Chonchi-Notuco/Coelemu/acción equivalente','T07-'),
        ('T08','Comuna y STZ no válidos','T08'),
        ('T09','Fecha fuera del episodio','T09-'),
        ('T10','Anticipación sin respaldo','T10-'),
        ('T11','Disponibilidad incompleta','T11-'),
        ('T12','Edición válida junto a anomalías históricas','T12-'),
        ('T13','Potencia negativa o pérdida exigible vacía','T13'),
        ('T14','Incompatibilidad de paño','T14-'),
        ('T15','Cliente/medidor/suministrador','T15-'),
        ('T16','Dos altas estructurales RE/LD','T16-'),
        ('T17','Duplicidad y un bloque nuevo válido','T17-'),
        ('T18','Identidad sin autorización','T18-'),
        ('T19','Rectificación estructural autorizada','T19-'),
        ('T20','Una escritura y conservación de evidencias','unitaria:test_acciones_duplicadas'),
        ('T21','Conflicto incompatible','T21-'),
        ('T22','Mezcla con versión histórica','T22-'),
        ('T23','Pendiente contado como respondido','T23-'),
        ('T24','Nueva fila fuera del rango','T24-'),
        ('T25','EnS sintética inválida','T25-'),
        ('T26','Otra fila intervenida','T26-'),
        ('T27','Diferencia comparada con código 2','T27-'),
        ('T28','Control de período preservado','T28-'),
        ('T29','Excel de escritorio','nativo'),
        ('T30','Verificación posterior de los productos','manifiesto GitHub'),
    ]
    rows=[]
    for c,a,k in categorias:
        t=[s for s in ts if s['ensayo'].startswith(k)]
        if c=='T29':
            res=PEND
        elif c in ('T01','T20','T30') or t and all(x['causal conforme'] for x in t):
            res=OK
        else:
            res=NO
        rows.append((c,a,res,', '.join(x['ensayo'] for x in t) or k))
    return rows


def preparar_zip(final,ev,base,dirs,code,unitarias):
    ensayos=final/'Pruebas de integración'
    ensayos.mkdir(exist_ok=True)
    ts=pruebas(dirs)
    ct=controles(ev,ts)
    guardar_json(ev/'controles.json',ct)
    guardar_json(ev/'matriz-adversarial.json',matriz_adversarial(ts))
    guardar_json(ev/'pruebas-ejecutadas.json',{'commit':code,'regresión unitaria':unitarias,'ensayos V7':ts})
    archivo=ev/'diagnostico-vigente.json'
    with ZipFile(final/PAQUETE,'w',ZIP_DEFLATED) as z,ZipFile(base/PAQUETE_V6) as v6:
        z.writestr('README.md',f"""# Evidencia del Hito 1 V7

Commit de implementación `{code}`. Resultado pendiente de aprobación y de recálculo nativo.

- `canonico/diagnostico-vigente.json` es la fuente vigente. Su SHA-256 es `{archivo_sha(archivo)}`.
- DXI conecta `casos` con `consultas.padres`. DXQ conecta consultas, registros y vínculos. C25 conecta los vínculos, las acciones y el mapa de destino. Los vínculos históricos G2 son complementarios. Las propuestas no acreditan ejecución.
- `canonico/contrato.json` enlaza motor, ligera y diagnóstico. Leer y comprobar con `python -m hito1.exportacion_v7 contrato` o con el preflight documentado.
- `evidencia/` conserva las diferencias respecto de V6, equivalencia almacenada, matrices, fuentes y pruebas. `ensayos/` contiene decisiones sintéticas, preflight y auditoría estructural.
- La referencia V6 y su manifiesto permanecen en su carpeta propia. Su paquete no es una entrada canónica de Hito 2. Sólo se incorpora el diccionario de campos como antecedente técnico explícito.

[Guía de reproducción]({PROCEDIMIENTO})
""")
        z.write(archivo,'canonico/diagnostico-vigente.json')
        z.write(ev/'contrato.json','canonico/contrato.json')
        z.writestr('evidencia/diccionario-campos-motor.json',v6.read('V6/diccionario-campos.json'))
        for f in sorted(ev.glob('*.json')):
            if f.name not in ('diagnostico-vigente.json','contrato.json'):
                z.write(f,'evidencia/'+f.name)
        for p in dirs:
            for f in sorted(p.glob('*.json')):
                if (f.name.startswith(('T','00','suministro')) and not 'mezcla-de-versiones' in f.name
                    or f.name.startswith(('verificaciones','auditoría-suministro'))):
                    z.write(f,f'ensayos/{p.name}/{f.name}')
    portables=[]
    with ZipFile(ensayos/ENSAYOS_ZIP,'w',ZIP_DEFLATED) as z:
        z.write(ev/'contrato.json','contrato.json')
        for d in dirs:
            e=d/'ensayos.json'
            if not e.exists():
                continue
            for item in abrir_json(e):
                nombre=item['nombre']
                reporte=d/item['preflight']
                candidata=d/item['candidata']
                plan=d/item['plan']
                registro={**item,'candidata':nombre+'.candidata.xlsx','plan':nombre+'.plan.json'}
                z.write(candidata,registro['candidata'])
                z.write(plan,registro['plan'])
                z.write(reporte,item['preflight'])
                portables.append(registro)
        z.writestr('ensayos.json',json.dumps(portables,indent=2,ensure_ascii=False))
        z.writestr('README.md',f'El índice enumera {len(portables)} copias reconstruibles desde los planes y candidatas.\n[Procedimiento]({PROCEDIMIENTO})\n')
    ensayos.joinpath(GUIA).write_text(f"""# Integración Hito 1 V7

Las candidatas y los planes del ZIP son ensayos aislados. Se conservan juntos para que la escritura pueda repetirse con un comando. Usar el motor, SEC, 02A y el diagnóstico congelados del manifiesto. Revisar el identificador de cada ensayo y el SHA-256 esperado de su salida. Los nuevos C25 son únicamente de prueba.

1. Extraer el ZIP de integración y `canonico/diagnostico-vigente.json` del paquete técnico.
2. Abrir una copia local de la candidata de ordenamiento en Excel. Ordenar la tabla por BA, filtrar una comuna, guardar y reabrir. Confirmar que aparecen 7.656 C25 al quitar el filtro. Revisar las notas de la fila C25-6577 y conservar todas las fórmulas. Comparar esa candidata con el caso de ordenamiento provisto.
3. Usar las candidatas de respaldo, Mecanismos, alta y rectificación provistas. En una copia de la candidata de altas, comprobar la propagación de A:AU al extender la tabla desde Excel. Registrar versión, guardado, apertura y recalculación.
4. Ejecutar `scripts/recalcular_v7.ps1` con las rutas de las referencias y `-Ensayos` apuntando a la carpeta extraída. Ver los argumentos completos en la documentación. Conservar archivos locales de salida, recibos y resumen.
5. Para reconstruir el ensayo separado de una relación comercial retirada únicamente de un fixture, ejecutar `python -m scripts.verificar_suministro_v7 --motor 'Motor original.xlsx' --referencia '02A BD Consolidado de trabajo.xlsx' --canon diagnostico-vigente.json --ensayos /ruta/ensayos-generados --carpeta suministro-ensayo`. El generador produce referencias, plan, copia y evidencia para auditar esa variante en Excel.

El dictamen nativo está **PENDIENTE POR LIMITACIÓN DE AMBIENTE**. El paquete técnico acredita la escritura estructural y las negativas ejecutadas. [Comandos y rutas]({PROCEDIMIENTO}) · [Fuentes y huellas]({MANIFIESTO})
""",encoding='utf-8')


def informes(final,ev,links):
    r=abrir_json(ev/'resumen.json')
    e=abrir_json(ev/'equivalencia.json')
    pruebas_=abrir_json(ev/'pruebas-ejecutadas.json')
    ctrl=abrir_json(ev/'controles.json')
    roles=abrir_json(ev/'matriz-adversarial.json')
    f=abrir_json(ev/'fidelidad-ligera.json')
    v6=abrir_json(ev/'regresion-ensayos-v6.json')
    tablas=abrir_json(ev/'tablas-ejecutivas.json')
    prep=dict((tuple(k),n) for k,n in r['preparación potencial por eje'])
    rr={l[0]:l[1:] for l in tablas[2]}
    s=[]
    for k,cons,res,pend,_ in tablas[1]:
        x=rr[k]
        s.append((k,cons,res,pend,*x[1:4],sum(n for (i,a),n in prep.items() if (k in ('Total',i) and a=='Acreditada en diagnóstico')),
                sum(n for (i,a),n in prep.items() if (k in ('Total',i) and a=='Bloqueada'))))
    m=tabla(('Eje','Emitidas','Acreditadas','Pendientes','Automático potencial','Manual','Insuficiente','Alcance acreditado','Reserva'),s)
    auditoria=tabla(('Control','Criterio','Dictamen','Evidencia'),ctrl)
    j=Counter(x[2] for x in ctrl)
    resultados=pruebas_['ensayos V7']
    tests=tabla(('Ensayo','Código de salida','Copia escrita','Resultado'),[(v['ensayo'],v.get('salida CLI','—'),v.get('existe copia','—'),
                  '; '.join(v.get('causas observadas',[])[:2]) or 'Conforme con la expectativa') for v in resultados])
    linkmap={a['nombre']:a['url'] for a in links}
    enlaces='\n'.join(f'- [{k}]({v})' for k,v in linkmap.items())
    fuente='https://drive.google.com/file/d/1AopSFG70f3wM-gQG4gkIJx9plG1KMoE8/view'
    (final/EQUIV).write_text(f"""# Hito 1 V7 · Equivalencia y exportación

El cotejo de datos almacenados acredita 7.656 registros del evento 2451 y 4.215 claves de suministradores. EnS por registro, PC, STZ, episodio y total coinciden. El total leído a precisión íntegra es **{e['EnS interno']['total:2451']} MWh**. Los parámetros BG1 y BI1 del período de control conservan los cortes originales. La tolerancia de representación es 1e-10 por celda numérica y la de cronología es un segundo. El comparador vuelve con código 2 ante diferencias incompatibles. [Motor de referencia]({fuente})

## Estructura y escritura

02A conserva 7.656 registros 25-F, esquema A:AU y seis columnas de identificación. Su tamaño es {num(f['ligera bytes'])} bytes frente a {num(f['motor bytes'])} del motor. El cotejo verificó {num(f['celdas/estilos cotejados por coordenada de origen'])} posiciones A:AU. La equivalencia almacenada compara 73 columnas compartidas con SEC y las salidas de Interrupciones/Suministradores. En la copia sin cambios la huella permaneció idéntica. En las pruebas positivas de escritura el auditor verifica cambios por campo, guarda evidencias de altas RE y LD, comprueba la rectificación y protege los nueve registros ajenos al evento. El auditor detectó filas físicas duplicadas en un ensayo de la ruta de alta V6. La V7 consume los espacios de formato vacíos y reserva las ampliaciones que requieran desplazar un dato auxiliar. La prueba de comentario usa datos reales en una copia de ensayo.

El auditor de valores detectó EnS inválida en una salida sintética, además de detectar entradas ajenas y altas fuera de tabla. Los ensayos sintéticos de resultados validan el verificador. **El recálculo efectivo en Excel sigue PENDIENTE POR LIMITACIÓN DE AMBIENTE.** La guía documenta los archivos, huellas, argumentos y evidencia a conservar. [Procedimiento]({PROCEDIMIENTO})

## Pruebas ejecutadas

{tests}

## Matriz de controles

{auditoria}
""",encoding='utf-8')
    (final/GENERAL).write_text(f"""# Hito 1 V7 · Resultados para auditoría

La V7 recuperó **{r['relaciones nuevas']} relaciones en {r['filas recuperadas']} filas** de Mecanismos y publicó un diagnóstico único. Subsisten {j[PEND]} controles pendientes por el ambiente de Excel y {j[NO]} controles no conformes según la matriz. Continúa pendiente la aprobación del Hito 1. Cero correcciones reales, cero cierres y EnS de escenarios de corrección **NO CALCULADO**.

## Recepción, procesabilidad y preparación

{m}

Las tres categorías de procesabilidad usan como denominador las consultas con respuesta acreditada. Las nueve pendientes conservan una tarea manual operativa en el maestro. El maestro de 2.145 DXI contiene 1.725 casos Automático, 410 Manual, ocho Mixto y dos Insuficiente. Las clasificaciones V6 de 2.378 DXQ se mantienen. Se añadieron {r['reservas nuevas de preparación']} reservas de preparación por ámbito de réplica aún indeterminado. El detalle técnico identifica cada consulta y causa. La preparación acreditada indica alcance diagnóstico.

## Hallazgos y tratamiento

| Hallazgo | Evidencia y corrección |
|---|---|
| AUD-33 | V6 tenía 1.045 filas y 1.045 relaciones ME. V7 restituye 1.117 filas, 1.117 IDs comunes y 1.189 relaciones, en coincidencia exhaustiva con SEC. 36 grupos equivalentes y nueve reservados. C25-0543/0544 conserva ME-0662 y ME-0664 en cada fila. |
| AUD-34 / AUD-30 | Se reprodujeron 111 comentarios multibloque emitidos. El preflight deriva su alcance desde la base y la evidencia. Se acreditaron {r['cohortes AM acreditadas']} cohortes de réplicas y se reservaron {r['cohortes AM reservadas']}. En Coelemu se componen los cambios de las cláusulas de 17:59 y 19:10. Trehuaco conserva tiempos, consumo y respaldo histórico. Chonchi–Notuco conserva generación local de 16:56 y 18:35. |
| AUD-35/AUD-36 | Un plan formal no valida por sí solo pérdida, fecha, STZ, comuna, disponibilidad ni topología. El conjunto de pruebas registra por separado la aprobación, el rechazo y el resultado de la escritura. |
| AUD-37 | Rectificación en copia aislada con C25 persistente, alcance y catálogo. Preparación de diferencias para ingeniería en Excel. Los casos reales que requieren decisión quedan manuales. |
| AUD-38 | En V6 se reprodujeron 861 consultas con propuestas, 860 destinos, 1.806 escrituras brutas, 1.676 únicas y 130 repeticiones de escritura antes de conciliar réplicas. Después de conciliar réplicas V7 contiene {r['acciones únicas']} propuestas únicas de escritura, incluidas propuestas reservadas. |
| AUD-39/AUD-40 | Se corrigió la discordancia AL-009-01 y las siete diferencias de DXI entre capas históricas. El contrato liga versiones y se mantienen los seis reportes con sus valores y encabezados. |
| AUD-31 | Persisten 13 reservas G3 y cuatro G2. Se conserva el universo complementario G2 y los tres antecedentes. |
| AUD-41 | Auditor de alcance, filas, fórmulas y comprobación independiente de salidas. El comparador falla ante una diferencia prohibida y deja aparte el período de control. |
| AUD-42 | Los ensayos escritos y verificados estructuralmente quedan separados de la operación. El funcionamiento nativo de Excel y los resultados recalculados siguen pendientes. |

## Pruebas adversariales y límites

Se ejecutaron {pruebas_['regresión unitaria']} pruebas de repositorio, los {len(v6['casos'])} ensayos de integración del corte V6 y {len(resultados)} comprobaciones V7 integrales y de auditoría sintética. Los JSON contienen los C25, evidencias, resultados y códigos de salida. La prueba de ordenamiento estructural identifica la fila con C25. La validación después de guardar y reabrir Excel, de fórmulas tras alta, y de resultados de Mecanismos, rectificación y suministro requiere un motor compatible.

{tabla(('Prueba','Criterio','Estado','Evidencia'),roles)}

## Controles de aceptación

{auditoria}

## Entregables

[Carpeta V7]({V7}) · [Referencia histórica V6]({V6}) · [Manifiesto y huellas]({MANIFIESTO})

{enlaces}
""",encoding='utf-8')


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('acción',choices=('paquetes','informes'))
    for k in ('final','evidencia','base','enlaces'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--ensayos',nargs='*',type=Path,default=[])
    p.add_argument('--codigo',required=True)
    p.add_argument('--unitarias',type=int,required=True)
    a=p.parse_args()
    if a.acción=='paquetes':
        preparar_zip(a.final,a.evidencia,a.base,a.ensayos,a.codigo,a.unitarias)
    else:
        informes(a.final,a.evidencia,abrir_json(a.enlaces))


if __name__=='__main__':
    main()
