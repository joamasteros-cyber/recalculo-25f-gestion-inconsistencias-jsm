"""Genera y verifica la candidata acumulativa V3 desde el corte publicado."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile

from openpyxl import load_workbook

from hito1.motor_v6 import archivo_sha
from .auditar_mecanismos_v3 import auditar_base, auditar_maestro
from .contrapruebas_mecanismos_v3 import comprobar
from .ejecutar_mecanismos import guardar
from .ejecutar_mecanismos_v2 import REFERENCIAS
from .fuentes_mecanismos import LIGERA, MAESTRO, entradas, evidencia as fuente, respuestas
from .libros_mecanismos import PAQUETE, REVISION, tabla
from .libros_mecanismos_v3 import aplicar_ligera, aplicar_maestro, explicar
from .plan_mecanismos_v3 import leer_base, planificar

INFORME = 'Informe H2.2 Mecanismos V3.md'
BASE_V2 = '42acdca40121bcfe8f2c1110d2fd1b51a487c287'
ENCARGO_SHA = 'e32f5501be263f79f7ffacebabbcf28de77f7195bce9fa3627206226d95021b3'
H21 = {LIGERA:'911c60e4960b22d173038643146b064f2f89e0f1222726407eaae48788cd85e1',
       MAESTRO:'9637dff15bff79b6b90fd24d0b8a7b055b5f061613638f7a9fc884cc22619261'}


def cargar(f):
    return json.loads(f.read_bytes())


def texto_en(celda, valor):
    celda.value=valor
    if isinstance(valor,str):
        celda.data_type='s'


def revisión(origen, salida, explicaciones, composiciones, destinos, final, detalles):
    w=load_workbook(origen)
    for r in w['Casos'].iter_rows(min_row=2):
        x=explicaciones[r[1].value, r[2].value]
        texto_en(r[3], x)
    por_clave=defaultdict(list)
    for c,d in destinos.items():
        por_clave[d['CLAVE']].append((c,d))
    for r in w['Comentarios conjuntos'].iter_rows(min_row=2):
        k=r[0].value
        texto_en(r[2], composiciones[k]['texto'])
        r[3].value=sum(final[c]['AM']!=d['original H2.1'] for c,d in por_clave[k])
    for r in w['Expedientes'].iter_rows(min_row=2):
        c=r[1].value
        if c:
            x=final[c]
            texto_en(r[3], f"AM efectivo: {x['AM']}\nAN efectivo: {x['AN']}")
    for r in w['Bandeja'].iter_rows(min_row=2):
        c=r[2].value
        texto=explicaciones.get((r[1].value,c),'')
        if 'Seguimiento independiente:' in texto:
            texto_en(r[5], 'Seguimiento independiente')
    tabla(w.create_sheet('Cotejo anteriores'),
          ('C25','Campo','Tipo H2.1','H2.1 literal','Tipo V2','V2 literal','Tipo V3','V3 literal','Actuación'),
          ((x['C25'],x['campo'], *(t for v in x['valores'].values() for t in (v['tipo'],v['literal'])),
            'Restitución de AN' if x['campo']=='AN' else 'Corrección horaria acreditada' if x['campo']=='W'
            else 'Tipificación o conservación del comentario') for x in detalles),
          (16,10,12,67,12,67,12,67,40))
    tabla(w.create_sheet('Destinos AM'),
          ('CLAVE','C25','Disposición','Propuesta lógica','AM V3 efectivo','Escritura V2 a V3','Fundamento V2'),
          ((d['CLAVE'],c,d['disposición V3'],d['propuesta lógica V3'],d['AM V3 efectivo'],
            d['escritura V2 a V3'],d['fundamento']) for c,d in destinos.items()),
          (19,17,36,72,72,18,50))
    idx=w['Índice']
    for hoja in ('Cotejo anteriores','Destinos AM'):
        idx.append((hoja,'Cotejo literal y atribución por C25','Abrir hoja','V3'))
        idx.cell(idx.max_row,3).hyperlink=f"#{repr(hoja)}!A1"
    idx.auto_filter.ref=idx.dimensions
    w.save(salida)


def ejemplos(decisiones, explicaciones, composiciones, destinos, final):
    familias=defaultdict(dict)
    prioridad={'C25-7367','C25-7614','C25-6342','C25-6854','C25-1544','C25-0570','C25-0773',
               'C25-7618','C25-6720','C25-2921','C25-5837','C25-5845','C25-1818','C25-4787','C25-2408'}
    for q in sorted(decisiones,key=lambda q:(q['preparación']!='Preparada',q['C25'] not in prioridad,
                                            q['ID consulta'],q['C25'] or '')):
        c=q['C25']
        dx=q['distribuidora V2']
        k=q['dictamen']['regla']
        d=destinos.get(c,{})
        tipificaciones=[k] if k else []
        if q['grupo']:
            tipificaciones.append('T01')
        if any(c in x.get('portadores',[]) and not x.get('observación pendiente')
               for x in composiciones.get(q['CLAVE'],{}).get('inventario y actuaciones',[])):
            tipificaciones.append('T02')
        if c and 'T03' in (final[c]['BF'] or '') and final[c]['BH']=='APLICADO':
            tipificaciones.append('T03')
        for t in tipificaciones:
            familias[t].setdefault(dx,(q,explicaciones[q['ID consulta'],c],d))
    líneas=[]
    censo={}
    for regla in ('M01','M02','M03','M04a','M04b','M05','M06','M07','M08','M09','T01','T02','T03'):
        casos=familias[regla]
        líneas.extend((f'### {regla}', '', f'Distribuidoras con casos en el corte: {len(casos)}.', ''))
        censo[regla]={'distribuidoras': sorted(casos),'selección': []}
        for dx,(q,h,d) in list(casos.items())[:3]:
            c=q['C25']
            líneas.extend((f'**{dx} · {q["consumo"]} · {q["ID consulta"]} · {c or "sin atribución individual"}**',''))
            líneas.extend((f'Preparación: {q['preparación']}.', ''))
            if regla.startswith('T'):
                sustento={'T01':'La equivalencia por cobertura y efecto se verifica en el grupo. El expediente mantiene la atribución individual.',
                          'T02':'El antecedente histórico figura en el inventario y se coteja con su alcance en el paquete.',
                          'T03':'El comentario conjunto se atribuye por destino. La réplica conserva el tratamiento del bloque propio.'}[regla]
                líneas.extend((sustento,''))
            líneas.extend(('~~~text',h,'~~~',''))
            if c:
                líneas.extend((f'AM efectivo · {final[c]["AM"]}',f'AN efectivo · {final[c]["AN"]}',''))
            censo[regla]['selección'].append({'consulta':q['ID consulta'],'distribuidora':dx,'C25':c})
    líneas.extend(('### Contrastes focalizados', ''))
    for c in ('C25-0773','C25-2334','C25-7618','C25-2408','C25-2411','C25-1518',
              'C25-1817','C25-4743','C25-4652','C25-4668','C25-4742','C25-4745'):
        q=next(q for q in decisiones if q['C25']==c)
        líneas.extend((f'**{q["distribuidora V2"]} · {q["consumo"]} · {q["ID consulta"]} · {c}**','',
                       '~~~text',explicaciones[q['ID consulta'],c],'~~~',''))
    return '\n'.join(líneas),censo


def ejecutar(v2,h21,datos,manifiesto,encargo,salida,trabajo):
    inventario=cargar(manifiesto)
    referencias=datos/'05_adjuntos_encargos/Hito 2.2 Mecanismos/Referencias'
    assert archivo_sha(encargo)==ENCARGO_SHA
    for n,h in (H21|{n: h for n,h in REFERENCIAS.items()}).items():
        assert archivo_sha((h21 if n in H21 else referencias)/n)==h, n
    for x in inventario['productos']:
        p=v2/x['ruta relativa']
        assert archivo_sha(p)==x['sha256'] and p.stat().st_size==x['bytes'], p
    canon,base=entradas(h21)
    resp,fuentes=respuestas(canon,datos)
    with ZipFile(v2/PAQUETE) as z:
        e={n:json.loads(z.read(n+'.json')) for n in ('composiciones-v2','destinos-am-v2','decisiones-y-fuentes',
           'delta-h21-v2','autoauditoria','foco-234-destinos','atribucion-clausulas','censo-metadatos','regresion-14')}
        for n,h in REFERENCIAS.items():
            assert z.read('referencias/'+n)==(referencias/n).read_bytes()
    decisiones=e['decisiones-y-fuentes']
    assert len(fuentes)==9 and all(f['verificación'].startswith('Binario cotejado') for f in fuentes)
    for q in decisiones:
        actuales={f['respuesta'].origen:json.loads(json.dumps(fuente(f),default=str)) for f in resp.get(q['DXQ'],())}
        for f in q['fuentes']:
            assert actuales[f['respuesta']['origen']]==f,q['ID consulta']
    trabajo.mkdir(parents=True,exist_ok=True)
    salida.mkdir(parents=True,exist_ok=True)
    original,congelado=leer_base(h21/LIGERA),leer_base(v2/LIGERA)
    plan,composiciones,destinos,dependencias=planificar(original,congelado,e)
    guardar(trabajo/'punto-1-cotejo.json',{'base V2':BASE_V2,'v2':inventario,'h21':H21,'fuentes':fuentes})
    guardar(trabajo/'punto-2-plan.json',{'celdas':plan,'composiciones':composiciones,'destinos':destinos})
    cambios,conflictos=aplicar_ligera(v2/LIGERA,v2/LIGERA,salida/LIGERA,congelado,plan,destinos,dependencias)
    assert not conflictos
    final=leer_base(salida/LIGERA)
    for c,d in destinos.items():
        assert final[c]['AM']==d['AM V3 plan']
        d['AM V3 efectivo']=final[c]['AM']
        d['escritura V2 a V3']=congelado[c]['AM']!=final[c]['AM']
        d['efecto H2.1 a V3']=original[c]['AM']!=final[c]['AM']
        if d['escritura V2 a V3'] and not d['efecto H2.1 a V3']:
            d['disposición V3']='Retorno al literal original'
    explicaciones={}
    for q in decisiones:
        c=q['C25']
        explicaciones[q['ID consulta'],c]=explicar(q,original.get(c,{}),congelado.get(c,{}),final.get(c,{}),
                                                    destinos.get(c,{}),composiciones.get(q['CLAVE'],{}),conflictos)
    fichas,n=aplicar_maestro(v2/MAESTRO,v2/MAESTRO,salida/MAESTRO,decisiones,explicaciones)
    assert n==1135
    guardar(trabajo/'punto-3-libros.json',{'02A':archivo_sha(salida/LIGERA),'03':archivo_sha(salida/MAESTRO),
                                         'destinos actualizados':len(cambios),'fichas':n})
    audit=auditar_base(h21,v2,salida,decisiones,destinos,base,canon,datos)
    m=auditar_maestro(v2,salida,fichas)
    if m['Casos que exceden altura máxima']:
        raise ValueError(f"Fichas que exceden el alto de una fila: {m['Casos que exceden altura máxima']}")
    for x in e['regresion-14']:
        c=x['después']['BA']
        assert (final[c]['BG'],final[c]['BH'])==('Manual','APLICADO'),c
    assert Counter(x['destino V2'] for x in e['foco-234-destinos'])=={
        'Conservación justificada':228,'Reserva localizada':6}
    assert all(not destinos[x['C25']]['escritura V2 a V3'] for x in e['foco-234-destinos'])
    extras,ej=ejemplos(decisiones,explicaciones,composiciones,destinos,final)
    revisión(v2/REVISION,salida/REVISION,explicaciones,composiciones,destinos,final,audit['detalle'])
    for x in inventario['productos']:
        if x['tipo']=='Heredado exacto':
            p=Path(x['ruta relativa'])
            (salida/p.parent).mkdir(parents=True,exist_ok=True)
            copyfile(v2/p,salida/p)
    finales=Counter((d['escritura V2 a V3'],d['efecto H2.1 a V3']) for d in destinos.values())
    (salida/INFORME).write_text(f"""# H2.2 Mecanismos V3

Candidata para auditoría independiente. Su punto de partida es la V2 publicada en `{BASE_V2}`. Conserva la definición individual de los bloques y los destinos de réplica acreditados.

| Cotejo | Resultado |
| --- | --- |
| Normalización y disponibilidad | 835 W exactas de V2. U y V protegidas en 7.656 C25. Las 122.496 fórmulas y sus cachés se conservaron. |
| AM | {audit['delta']['V2 a V3']['AM']} cambios de presentación entre V2 y V3. {audit['delta']['H2.1 a V3']['AM']} diferencias netas frente a H2.1. Las 646 salidas neutras heredadas se conservaron. |
| AN | 16 restituciones a NO APLICA. El saldo frente a H2.1 queda en cero. Las respuestas íntegras siguen en los expedientes. |
| M04a y M04b | 73 normalizaciones coinciden con D en M04a. En 18 casos se preserva el mecanismo independiente. M04b afecta exclusivamente C25-6720. |
| Chilquinta | 66 casos multiepisodio y dos ratificaciones incompatibles quedan Manual. Un M09 verifica la igualdad al segundo. Ningún W, AM o AN cambió. |
| Maestro | 1.135 fichas ME explicadas. Las 987 fichas CO, campos humanos y navegación se conservaron. |

El libro de validación permite cotejar los literales H2.1, V2 y V3. El paquete técnico incluye las decisiones, guardas, fuentes, 150 composiciones, 2.256 destinos y los censos focalizados. Siguen vigentes las 35 reservas de consultas y las seis reservas de Isla Quinchao. Las discrepancias de disponibilidad se mantienen como antecedente para gestión independiente cuando el bloque propio tiene una actuación acreditada.

La lectura OOXML verifica el ancho, negrita parcial y ajuste de H. La validación funcional en Excel de escritorio y el recálculo de X quedan pendientes. **EnS corregida NO CALCULADO.**

## Ejemplos por casuística

{extras}
""",encoding='utf-8')
    contrapruebas=comprobar(v2,salida,congelado,plan,destinos,dependencias,decisiones,explicaciones)
    datos_audit={'control base':audit,'control maestro':m,'ejemplos':ej,'fuentes originales':fuentes,
                 'censo físico de destinos':{str(k):v for k,v in finales.items()},
                 'Excel de escritorio':'Pendiente', 'EnS corregida':'NO CALCULADO'}
    archivos={'autoauditoria-v3':datos_audit,'contrapruebas-v3':contrapruebas,'cotejo-composiciones-v3':composiciones,'destinos-am-v3':destinos,
              'h21-55-literales-am':[{'literal':l,'C25':n} for l,n in Counter(x['AM'] for x in original.values()).items()],
              'restituciones-an':[x for x in audit['detalle'] if x['campo']=='AN'],
              'decisiones-y-fuentes':decisiones,'maestro-por-ficha-v3':fichas,
              'censo-metadatos-v3':{c:{k:v for k,v in x.items() if k in ('BF','BG','BH','BI','BJ')}
                                    for c,x in final.items() if x['BG']}}
    for n,x in archivos.items():
        guardar(trabajo/(n+'.json'),x)
    with ZipFile(salida/PAQUETE,'w',ZIP_DEFLATED,compresslevel=6) as z:
        for n in archivos:
            z.write(trabajo/(n+'.json'),n+'.json')
        for n in ('foco-234-destinos','atribucion-clausulas','delta-h21-v2','censo-metadatos','regresion-14'):
            z.writestr('v2/'+n+'.json',json.dumps(e[n],ensure_ascii=False,default=str))
        for n in REFERENCIAS:
            z.write(referencias/n,'referencias/'+n)
        z.write(encargo,'encargo/'+encargo.name)
        z.write(manifiesto,'v2/'+manifiesto.name)
    assert sum(p.is_file() for p in salida.rglob('*'))==18
    guardar(trabajo/'punto-4-pruebas.json',{'delta':audit['delta'],'maestro':m,'productos':18})
    return {'delta':audit['delta'],'maestro':m,'productos':18}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('v2','h21','datos','manifiesto','encargo','salida','trabajo'):
        p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(ejecutar(**vars(p.parse_args())),ensure_ascii=False))


if __name__=='__main__':
    main()
