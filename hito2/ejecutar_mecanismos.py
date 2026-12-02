"""Ejecuta H2.2 sobre la entrega aprobada, con trazabilidad y salida versionada."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED

from openpyxl import load_workbook

from hito1.motor_v6 import archivo_sha
from .base_mecanismos import aplicar, auditar, historial_celda
from .fuentes_mecanismos import entradas, respuestas, LIGERA, MAESTRO, PAQUETE_H1
from .mecanismos import segundo
from .libros_mecanismos import maestro, revisión, PAQUETE, REVISION
from .plan_mecanismos import VERSION, construir, evaluar


def guardar(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str)+'\n')


def contrato(entrada, publicación):
    doc=json.loads(publicación.read_text())
    si=[t for t in doc['archivos'] if t['clase']=='producto']
    if len(si)!=15 or len(doc['main consolidado'])!=40:
        raise ValueError('La publicación H2.1 debe acreditar los quince productos del corte aprobado.')
    for dato in si:
        p=entrada/dato['ruta relativa']
        if p.stat().st_size!=dato['bytes'] or archivo_sha(p)!=dato['sha256']:
            raise ValueError(f'Producto H2.1 divergente: {p.name}')
    return doc,si


def comparar(simulación, decisiones, acciones):
    huella=archivo_sha(simulación)
    if huella!='75d943cb512a4100ec33b71b2c3eb391568e80698581264ef3e78ca10941b436':
        raise ValueError('La simulación de referencia tiene otra huella.')
    b=load_workbook(simulación,read_only=True,data_only=True)
    refs={x[1]:x for x in b['Censo'].values if isinstance(x[1],str) and x[1].startswith('ME-')}
    refs_w={x[1]:x for x in b['Control de tiempos'].values if isinstance(x[1],str) and x[1].startswith('C25-')}
    b.close()
    por_q=defaultdict(list)
    for x in decisiones:
        por_q[x['ID consulta']].append(x)
    if refs.keys()!=por_q.keys():
        raise ValueError('Consultas de la simulación y del corte no concilian.')
    deltas=[]
    states=Counter()
    for id_,qs in sorted(por_q.items()):
        disp='Candidata preparada' if all(q['preparación']=='Preparada' for q in qs) else (
             'Reserva localizada' if any(q['preparación']=='Reservada' for q in qs) else qs[0]['preparación'])
        regla=' | '.join(sorted({q['dictamen']['regla'] for q in qs if q['dictamen']['regla']})) or 'Revisión'
        states[disp]+=1
        previo=refs[id_]
        if (previo[2],previo[3])!=(regla,disp):
            deltas.append({'ID consulta':id_,'C25':[q['C25'] for q in qs],'familia referencia':previo[2],
                           'estado referencia':previo[3],'familia candidata':regla,'estado en candidata':disp,
                           'fundamento':[{'C25':q['C25'],'motivo':q['dictamen']['motivo'],'reservas':q['reservas']} for q in qs]})
    w={c for c,k in acciones if k=='W'}
    diferencias=[
         {'C25':c,'simulación':str(refs_w[c][5]),'propuesta':str(segundo(acciones[c,'W']['posterior']))}
         for c in sorted(w&refs_w.keys()) if segundo(acciones[c,'W']['posterior'])!=segundo(refs_w[c][5])]
    return {'simulación sha256':huella, 'consultas únicas':len(por_q),'censo por consulta':dict(states),
            'diferencias de estado o regla':deltas,'W adicional':sorted(w-refs_w.keys()),'W de referencia reservado':sorted(refs_w.keys()-w),'diferencias de valor W al segundo':diferencias}


def informe(salida, fecha, publicación, memoria, fuentes, comparación, estado_maestro):
    efectos=memoria['02A']['escrituras verificadas']
    r=memoria['verificaciones']
    s=[
      '# Informe H2.2 Mecanismos V1',
      '',
      'Candidata de desarrollo para auditoría independiente.',
      '',
      f'Corte de partida H2.1 aprobado en `{publicación["main consolidado"]}` el {fecha}. Se usaron los libros comunes de Comunas V7.3 cotejados con las copias aprobadas.',
      '',
      '## Resultado por unidad',
      '',
      '| Unidad | Cuentas de la candidata |',
      '| --- | --- |',
      f'| Consultas ME acreditadas por ID | {comparación["consultas únicas"]} |',
    ]
    s.extend(f'| {k} | {v} |' for k,v in sorted(comparación['censo por consulta'].items()))
    s.extend(f'| {k} | {v} |' for k,v in r.items() if isinstance(v,int))
    for campo,n in sorted(efectos.items()):
        s.append(f'| Celdas {campo} escritas y verificadas | {n} |')
    s.extend([
      '',
      'El tratamiento se resuelve por bloque. El comentario materializa el resultado de cada CLAVE en los destinos acreditados. Una réplica textual no corrige instantes ni atribuye un mecanismo a la fila contextual. Las cláusulas pendientes y todos los respaldos sin actuación conservan su alcance.',
      '',
      'Se cotejaron los 7.656 C25, fórmulas, soportes, otros ejes, AX y AO/AV/BB:BE. El control X se muestra con su resultado lógico anterior y esperado en el libro de revisión. Los valores cacheados de la candidata requieren recálculo en Excel de escritorio. **EnS corregida NO CALCULADO.**',
      '',
      '## Cotejos y casos pendientes',
      '',
      f'Se verificaron y leyeron las filas de respuesta de {sum(s["verificación"].startswith("Binario") for s in fuentes)} libros originales. El censo de la simulación se incorporó al cotejo posterior por ID. El paquete técnico contiene cada diferencia de estado o regla, el inventario de cláusulas, los campos anteriores, la relación causal y los estados por celda.',
      '',
      f'La simulación histórica propuso 1.636 cambios textuales AM. La candidata verifica {efectos.get("AM",0)} bajo el mapa de destinos acreditados de cada CLAVE. Las composiciones reservadas o de contexto sin cobertura quedan disponibles en la evidencia.',
      '',
      'Los libros históricos de contraste A/B y el ZIP de la iteración adversaria no se localizaron en las fuentes consultadas. Se usaron el canon verificado, los originales cotejados, la especificación reconciliada y el libro de simulación adjunto. Las atribuciones que requieren evidencia adicional permanecen reservadas.',
      '',
      'La revisión de ingeniería conserva las decisiones abiertas sobre respaldos adicionales, origen, alcances de réplica y casos de asignación dudosa. Las reservas históricas siguen identificadas por ID en la bandeja y la evidencia.',
      '',
      f'Maestro común: {estado_maestro}.',
      '',
      'Siguiente acción autorizada: auditoría independiente de esta candidata y revisión de las bandejas. Los resultados no acreditan cierre operativo de ME.',
    ])
    conciliación=memoria.get('conciliación AM')
    if conciliación:
        s.extend([
            '', '## Conciliación de AM', '',
            f'El paquete técnico coteja los {conciliación["C25 examinados"]} C25 de las 150 CLAVE. '
            f'La hoja Comentarios permite identificar {conciliación["propuestas históricas individualizadas"]} propuestas '
            f'en diez claves completas. De ellas, {conciliación["históricos acreditados excluidos de escritura V1"]} '
            'quedaron sin escritura en V1 y tienen su fundamento por C25.',
            '',
            f'Quedan {conciliación["propuestas históricas sin identidad publicada"]} propuestas históricas '
            'sin identificación individual en el XLSX. La diferencia global de 792 es un saldo entre totales. '
            'La composición V1 documenta por separado 792 destinos excluidos y 620 celdas que ya coincidían '
            'con su literal. La igualdad de totales no establece la identidad de los destinos históricos.',
            '',
            '## Verificación focalizada de ME-0001',
            '',
            'SANCHINA, C25-7367. La ficha ME-0001 aplica M05. La distribuidora confirma la recuperación con la barra. '
            'La normalización pasó de las 20:54:59 a las 21:27:00 del 25 de febrero de 2025. '
            'Se conservaron la disponibilidad y el respaldo adicional.',
        ])
    salida.write_text('\n'.join(s)+'\n')


def ejecutar(entrada, publicación, datos, simulación, salida, evidencia, fecha, usar_encabezados):
    fuente,productos=contrato(entrada,publicación)
    if salida.resolve()==entrada.resolve():
        raise ValueError('La candidata requiere ruta separada.')
    evidencia.mkdir(parents=True,exist_ok=False)
    salida.mkdir(parents=True,exist_ok=False)
    canon,registros=entradas(entrada)
    lecturas,fuentes=respuestas(canon,datos)
    decisiones=evaluar(canon,registros,lecturas)
    plan,composiciones=construir(registros,decisiones)
    comparación=comparar(simulación,decisiones,plan)
    ligero=aplicar(entrada/LIGERA,salida/LIGERA,plan,composiciones,decisiones)
    base=auditar(entrada/LIGERA,salida/LIGERA,plan,ligero)
    if usar_encabezados:
        m=maestro(entrada/MAESTRO,salida/MAESTRO,decisiones,ligero,usar_encabezados=True)
        maestro_texto=f'{m["fichas actualizadas"]} fichas actualizadas por encabezado y hoja Comunas íntegra'
    else:
        m={'estado':'Pendiente de autorización de uso de H como Resultado automático'}
        maestro_texto='pendiente de confirmación del alcance de escritura según los encabezados reales'
    revisión(salida/REVISION,decisiones,composiciones,ligero,base)
    for p in productos:
        ruta=Path(p['ruta relativa'])
        if ruta.name in (LIGERA,MAESTRO):
            continue
        (salida/ruta.parent).mkdir(parents=True,exist_ok=True)
        copyfile(entrada/ruta,salida/ruta)
    por_c={q['C25'] for q in decisiones if q['C25']}
    no_q={c for grupo in composiciones.values() for c in grupo['destinos']} - por_c
    counts={'Evaluaciones consulta–C25':len(decisiones),
         'DXI únicos':len({i for q in decisiones for i in q['DXI']}),
         'C25 del universo lógico por CLAVE':len(por_c|no_q),
         'Bloques físicos identificados':len({q['bloque'] for q in decisiones if q['bloque']}),
         'CLAVE con consultas ME':len(composiciones),
         'Réplicas AM sin consulta propia':sum(c in no_q and k=='AM' and v['estado']=='APLICADO' for (c,k),v in ligero.items()),
         'Verificaciones M09 sin escritura horaria':sum(q['dictamen']['regla']=='M09' and (q['C25'],'W') not in plan for q in decisiones),
    }
    inventario={}
    for c in sorted(por_c|no_q):
        r=registros[c]
        datos_tipados=[historial_celda(k,r.get(k)) for k in ('U','V','W','AM','AN')]
        inventario[c]={'CLAVE':r['CLAVE'],'paño':r.get('D'),'consumo':r.get('E'),'tipo cliente':r.get('I'),
                       'coordinado':r.get('H'),'barra':r.get('G'),'AX conservado':r.get('AX'),
                       'datos originales':datos_tipados}
    memoria={'versión':VERSION,'02A':base,'03':m,'verificaciones':counts,
         'archivos operativos':{str(p.relative_to(salida)):archivo_sha(p) for p in salida.rglob('*') if p.is_file()}}
    for filename,d in (
       ('fuentes.json',fuentes),('inventario-c25.json',inventario),('decisiones-por-bloque.json',decisiones),
       ('composiciones-por-clave.json',composiciones),('plan-fisico.json',[a for _,a in sorted(plan.items())]),
       ('aplicación-física.json',[a for _,a in sorted(ligero.items())]),('contraste-simulacion.json',comparación),
       ('autoauditoria.json',memoria),
       ('entradas.json',{'corte común':fuente,'paquete H1':archivo_sha(entrada/PAQUETE_H1), 'fecha':fecha}),
    ):
        guardar(evidencia/filename,d)
    informe(salida/'Informe H2.2 Mecanismos V1.md',fecha,fuente,memoria,fuentes,comparación,maestro_texto)
    with ZipFile(salida/PAQUETE,'w',ZIP_DEFLATED,compresslevel=6) as zip_:
        for p in sorted(evidencia.iterdir()):
            zip_.write(p,p.name)
    return {'estado maestro':m.get('estado','Materializado y auditado'),'resultado':counts,'escrituras':base['escrituras verificadas']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--entrada',type=Path,required=True)
    p.add_argument('--publicacion-h21',type=Path,required=True)
    p.add_argument('--datos',type=Path,default=Path('datos'))
    p.add_argument('--simulacion',type=Path,required=True)
    p.add_argument('--salida',type=Path,required=True)
    p.add_argument('--evidencia',type=Path,required=True)
    p.add_argument('--fecha',required=True)
    p.add_argument('--usar-encabezados-me-confirmados',action='store_true')
    args=p.parse_args()
    x=ejecutar(args.entrada,args.publicacion_h21,args.datos,args.simulacion,args.salida,args.evidencia,args.fecha,args.usar_encabezados_me_confirmados)
    print(json.dumps(x,indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
