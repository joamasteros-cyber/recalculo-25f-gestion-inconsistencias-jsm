"""Cierra la candidata ME a partir del 02A y las trazas aprobadas para reanudación."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import json
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

from openpyxl import load_workbook

from hito1.motor_v6 import Libro, archivo_sha
from .base_mecanismos import auditar
from .ejecutar_mecanismos import contrato, guardar, informe
from .fuentes_mecanismos import LIGERA, MAESTRO
from .libros_mecanismos import maestro, revisión, PAQUETE, REVISION
from .plan_mecanismos import digest


def comentarios_02a(path):
    with Libro(path) as libro:
        return {r['BA']:r.get('AM') for n,r in libro.stream('BD Consolidado',cols={'BA','AM'}) if n>4}


def contraste_am(simulación, preparado, histórico, inventario, composiciones, decisiones, aplicación):
    b=load_workbook(simulación,read_only=True,data_only=True)
    try:
        total=next(int(r[2]) for r in b['Resumen'].values if r[1]=='Cambios AM del escenario')
        muestras={}
        muestra=None
        for r in b['Comentarios'].values:
            if r[0]=='x':
                muestra={'segmentos':[]}
                muestras[r[1]]=muestra
            if muestra is None:
                continue
            if r[1] in ('C25 de contexto','Destinos AM con cambio propuesto'):
                muestra[r[1]]=int(r[2])
            if r[1]=='Comentario conjunto' or str(r[1]).startswith('Continuación'):
                muestra['segmentos'].append(r[2])
    finally:
        b.close()
    previa=comentarios_02a(histórico)
    actual=comentarios_02a(preparado)
    if previa.keys()!=actual.keys():
        raise ValueError('Difieren los C25 entre la referencia de AM y la candidata')
    if any(previa[c]!=next(x['literal'] for x in r['datos originales'] if x['campo']=='AM') for c,r in inventario.items()):
        raise ValueError('El AM de base histórica difiere del inventario de la candidata')
    cambios={c for c in actual if actual[c]!=previa[c]}
    esperados={c for (c,k),a in aplicación.items() if k=='AM' and a['estado']=='APLICADO'}
    if cambios!=esperados or not cambios<=inventario.keys():
        raise ValueError('Las escrituras AM del binario no coinciden con su evidencia')
    alcance={}
    filas_por_clave={}
    for k,m in muestras.items():
        miembros=set(composiciones[k]['destinos'])
        salida='\n'.join(m['segmentos'])
        propuestos={c for c in miembros if previa[c]!=salida}
        if m['C25 de contexto']!=len(miembros) or m['Destinos AM con cambio propuesto']!=len(miembros) or miembros!=propuestos:
            raise ValueError(f'La muestra {k} no acredita una proyección exhaustiva por CLAVE')
        alcance.update({c:k for c in miembros})
        filas_por_clave[k]={'destinos simulados comprobados':len(miembros),
                            'escrituras V1':len(miembros&cambios),'excluidos V1':len(miembros-cambios),
                            'huella literal de simulación':digest(salida),'origen':'Simulación, hoja Comentarios'}
    casos=defaultdict(list)
    for q in decisiones:
        if q['C25']:
            casos[q['C25']].append(q)
    detalle=[]
    for c,r in sorted(inventario.items()):
        k=r['CLAVE']
        composición=composiciones[k]
        estado=composición['destinos'][c]
        q=casos[c]
        cláusulas=[l for l in composición['inventario'] if c in l['portadores'] or c in l['alcance buscado']]
        razones=list(dict.fromkeys(
            [f"{a['ID consulta']} · {m}" for a in q for m in a['reservas']] +
            [f"{a['ID consulta']} · {a['dictamen']['motivo']}" for a in q if a['dictamen']['curso']!='Automático'] +
            [l['reserva'] for l in cláusulas if l['reserva']]))
        if c in cambios:
            motivo=estado
            operación='Escritura comprobada'
        elif previa[c]==composición['texto']:
            motivo='El literal ya coincide con la composición V1. Se conserva la celda.'
            operación='Conservado sin delta'
        elif estado=='Materialización reservada por tipo o extensión':
            motivo='Se conserva el literal. El tipo o el tamaño impide la materialización.'
            operación='Excluido'
        elif q and (c,'W') in aplicación:
            motivo='Corrección horaria propia. Falta efecto de comentario acreditado para esta fila.'
            operación='Excluido'
        elif q and any(a['preparación']!='Preparada' for a in q):
            motivo='El caso propio sigue en revisión. Falta una acción textual acreditada o una réplica atribuible a este alcance.'
            operación='Excluido'
        else:
            motivo='La coincidencia en CLAVE no acredita una réplica en el subámbito de esta fila.'
            operación='Excluido'
        detalle.append({'C25':c,'CLAVE':k,'consumo':r['consumo'],'tipo cliente':r['tipo cliente'],'paño':r['paño'],
                        'AX conservado':r['AX conservado'],'consultas':[a['ID consulta'] for a in q],
                        'destino en simulación':'Acreditado por CLAVE completa' if c in alcance else 'Sin identidad de referencia individual',
                        'resultado V1':operación,'criterio del mapa V1':estado,'fundamento':motivo,
                        'detalle de reservas':razones,'cláusulas vinculadas':[l['id'] for l in cláusulas],
                        'AM original sha256':digest(previa[c]),'AM V1 sha256':digest(actual[c])})
    fuera=len(inventario)-len(alcance)
    no_individualizados=total-len(alcance)
    otros_v1=len(cambios-alcance.keys())
    # Los límites son de conjuntos. No identifican casos de la simulación sin su plan individual.
    intersección_min=len(cambios&alcance.keys())+max(0,no_individualizados+otros_v1-fuera)
    intersección_max=len(cambios&alcance.keys())+min(no_individualizados,otros_v1)
    resumen={'AM propuestos en simulación':total,'AM escritos V1':len(cambios),
             'diferencia aritmética':total-len(cambios),'C25 examinados':len(detalle),
             'CLAVE ejemplificadas con universo completo':len(muestras),
             'propuestas históricas individualizadas':len(alcance),
             'propuestas históricas sin identidad publicada':no_individualizados,
             'históricos acreditados excluidos de escritura V1':len(alcance.keys()-cambios),
             'históricos acreditados con escritura V1':len(alcance.keys()&cambios),
             'límites totales de exclusiones históricas posibles':[total-intersección_max,total-intersección_min],
             'récord V1 por resultado':dict(Counter(x['resultado V1'] for x in detalle)),
             'referencia AM cotejada sha256':archivo_sha(histórico),
             'criterio histórico':'Los ejemplos de Comentarios permiten individualizar sólo las claves con contexto completo y todos sus destinos propuestos. El total de Resumen de los otros destinos carece de enumeración individual. Las exclusiones V1 se documentan de manera exhaustiva.',
             'fundamento por CLAVE ejemplificada':filas_por_clave}
    return resumen,detalle


def guardar_contraste(ruta, resumen, detalle):
    guardar(ruta/'conciliacion-AM.json',{'resumen':resumen,'destinos':detalle})
    with (ruta/'conciliacion-AM.csv').open('w',encoding='utf-8-sig',newline='') as archivo:
        csv_out=csv.DictWriter(archivo,fieldnames=list(detalle[0]))
        csv_out.writeheader()
        for row in detalle:
            csv_out.writerow({k:' | '.join(v) if isinstance(v,list) else v for k,v in row.items()})


def liberar(preparado, trazas, entrega, publicación, checkpoint, simulación, histórico, salida, evidencia):
    pre=json.loads(checkpoint.read_bytes())
    corte,herencia=contrato(entrega,publicación)
    if corte['main consolidado']!=pre['main H2.1'] or archivo_sha(simulación)!=pre['simulación sha256']:
        raise ValueError('La reanudación debe respetar el corte aprobado y el libro de simulación fijado')
    for nombre,sha in pre['productos locales de ensayo'].items():
        if archivo_sha(preparado/nombre)!=sha:
            raise ValueError(f'Producto local divergente frente al punto de reanudación: {nombre}')
    with ZipFile(preparado/PAQUETE) as z:
        for nombre in z.namelist():
            if (trazas/nombre).read_bytes()!=z.read(nombre):
                raise ValueError(f'Traza local divergente: {nombre}')
    salida.mkdir(parents=True,exist_ok=False)
    evidencia.mkdir(parents=True,exist_ok=False)
    for f in trazas.glob('*.json'):
        shutil.copyfile(f,evidencia/f.name)
    def leer(nombre):
        return json.loads((evidencia/nombre).read_bytes())
    decisiones=leer('decisiones-por-bloque.json')
    aplicación={(x['C25'],x['campo']):x for x in leer('aplicación-física.json')}
    composiciones=leer('composiciones-por-clave.json')
    inventario=leer('inventario-c25.json')
    plan_físico={(x['C25'],x['campo']):x for x in leer('plan-fisico.json')}
    for (_,k),a in plan_físico.items():
        if k=='W':
            a['posterior']=Decimal(a['posterior'])
    fuentes=leer('fuentes.json')
    memoría=leer('autoauditoria.json')
    for p in herencia:
        ruta=Path(p['ruta relativa'])
        if ruta.name in (LIGERA,MAESTRO):
            continue
        (salida/ruta.parent).mkdir(parents=True,exist_ok=True)
        shutil.copyfile(entrega/ruta,salida/ruta)
    shutil.copyfile(preparado/LIGERA,salida/LIGERA)
    base=auditar(entrega/LIGERA,salida/LIGERA,plan_físico,aplicación)
    if base!=memoría['02A']:
        raise ValueError('El cotejo del 02A reutilizado difiere del ensayo fijado')
    m=maestro(entrega/MAESTRO,salida/MAESTRO,decisiones,aplicación,usar_encabezados=True)
    detalle=m.pop('cotejo por ficha')
    if m['fichas comprobadas']!=1135 or len(detalle)!=1135:
        raise ValueError('El universo de fichas ME difiere del corte fijado')
    me1=detalle['ME-0001']
    if not (me1['después']['F']=='Automático' and me1['después']['G']=='Trabajado'
            and 'C25-7367' in me1['después']['H'] and '20:54:59 → 25-02-2025 21:27:00' in me1['después']['H']):
        raise ValueError('ME-0001 difiere del resultado acreditado del ensayo')
    guardar(evidencia/'maestro-por-ficha.json',detalle)
    revisión(salida/REVISION,decisiones,composiciones,aplicación,base)
    resumen,detalle_am=contraste_am(simulación,salida/LIGERA,histórico,inventario,composiciones,decisiones,aplicación)
    guardar_contraste(evidencia,resumen,detalle_am)
    memoría['conciliación AM']=resumen
    memoría['03']={**m,'ficha ME-0001':me1,
                   'trato y estado':{f'{f} / {g}':n for (f,g),n in Counter((d['después']['F'],d['después']['G']) for d in detalle.values()).items()}}
    memoría['pruebas de reanudación']=pre['contrapruebas']
    memoría['archivos operativos']={str(p.relative_to(salida)):archivo_sha(p) for p in salida.rglob('*') if p.is_file()}
    guardar(evidencia/'autoauditoria.json',memoría)
    comparación=leer('contraste-simulacion.json')
    maestro_texto=f'{m["fichas comprobadas"]} fichas cotejadas. {m["fichas actualizadas"]} explicaciones escritas y {len(m["justificación de preservaciones"])} fichas preservadas con fundamento. Comunas conserva su contenido íntegro.'
    informe(salida/'Informe H2.2 Mecanismos V1.md',pre['fecha'],corte,memoría,fuentes,comparación,maestro_texto)
    with ZipFile(salida/PAQUETE,'w',ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(evidencia.iterdir()):
            z.write(p,p.name)
    return {'fichas':m['fichas comprobadas'],'explicaciones':m['fichas actualizadas'],
            'escrituras':base['escrituras verificadas'],'AM por resultado':resumen['récord V1 por resultado'],
            'propuestas históricas individualizadas':resumen['propuestas históricas individualizadas']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for nombre in ('preparado','trazas','entrega','publicación','checkpoint','simulación','histórico','salida','evidencia'):
        p.add_argument('--'+nombre,type=Path,required=True)
    print(json.dumps(liberar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
