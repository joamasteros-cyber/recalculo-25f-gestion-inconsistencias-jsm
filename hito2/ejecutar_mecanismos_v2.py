"""Genera H2.2 V2 desde los binarios y certificados exactos de la candidata V1."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED

from hito1.motor_v6 import Libro, archivo_sha
from .auditar_mecanismos_v2 import verificar_base, verificar_maestro
from .base_mecanismos import aplicar_v2, tratamiento_individual
from .fuentes_mecanismos import entradas, respuestas, evidencia, LIGERA, MAESTRO
from .ejecutar_mecanismos import guardar
from .libros_mecanismos import explicar_v2, maestro_v2, revisión, REVISION, PAQUETE
from .plan_mecanismos_v2 import revisar

AUDITORIA_SHA = '77532f474014de551da3e084e5c6c01f26e1bf199de6f69e03ebae812b4c6fc7'
REFERENCIAS = {
    'Validacion_casuisticas_mecanismos_25F_esteban (2)(1).xlsx':'33fadbb24152fe70f1933e29907253f0e468ab846fc9656859db60eeaa7c4357',
    'Libro_validacion_automatismos_mecanismos_25F(1).xlsx':'d330652d81e7923d11b7ed0edd348d757da6841c2af1b7c52ccac7e1b066fcac',
}
INFORME = 'Informe H2.2 Mecanismos V2.md'


def cargar(path):
    return json.loads(path.read_bytes())


def matriz_independiente(audit, mapa):
    with audit.open(encoding='utf-8-sig',newline='') as f:
        filas=list(csv.DictReader(f))
    if len(filas)!=2256 or {x['C25'] for x in filas}!=mapa.keys():
        raise ValueError('Censo independiente fuera del universo operativo')
    claves={row['CLAVE'] for row in filas if row['AM modificado']=='True'}
    for row in filas:
        c=row['C25']
        item=mapa[c]
        for col,key in (('AM original','original H2.1'),('AM final','AM V1'),('AM compuesto','lógico V1')):
            literal=item[key]
            if row[col]!=('' if literal is None else str(literal)):
                raise ValueError(f'Divergencia en censo independiente {c}/{col}')
        excluida=row['AM igual compuesto']=='False'
        item['foco 23 claves']=excluida and row['CLAVE'] in claves
        item['material en foco']='NO APLICA' if str(item['AM V1']).upper()=='NO APLICA' else 'Material'
    foco=[x for x in mapa.values() if x['foco 23 claves']]
    assert len(foco)==234 and len({x['CLAVE'] for x in foco})==23
    assert Counter(x['material en foco'] for x in foco)=={'Material':51,'NO APLICA':183}
    return foco


def ejecutar(v1, h21, datos, manifiesto, auditoría, zip_auditoría, encargo, referencias, salida, trabajo):
    if archivo_sha(zip_auditoría)!=AUDITORIA_SHA:
        raise ValueError('El ZIP independiente no coincide con el encargo')
    inv=cargar(manifiesto)
    for p in inv['productos']:
        f=v1/p['ruta relativa']
        if archivo_sha(f)!=p['sha256'] or f.stat().st_size!=p['bytes']:
            raise ValueError(f'Fuente V1 divergente: {f.name}')
    for n,h in REFERENCIAS.items():
        if archivo_sha(referencias/n)!=h:
            raise ValueError(f'Referencia histórica divergente: {n}')
    canon,base=entradas(h21)
    with Libro(v1/LIGERA) as b:
        vigente={r['BA']:r for n,r in b.stream('BD Consolidado',cols={'BA','W','AM','AN'}) if n>4}
    resp,fuentes=respuestas(canon,datos)
    dxs={x['DXQ']:x['Distribuidora'] for x in canon['consultas']}
    with ZipFile(v1/PAQUETE) as f:
        cargados={n:json.loads(f.read(n+'.json')) for n in
                  ('decisiones-por-bloque','plan-fisico','aplicación-física','composiciones-por-clave','autoauditoria')}
    decisiones=cargados['decisiones-por-bloque']
    acciones={(e['C25'],e['campo']):e for e in cargados['plan-fisico']}
    efectos={(e['C25'],e['campo']):e for e in cargados['aplicación-física']}
    # JSON canónico convierte Decimal a texto igual que el expediente V1.
    for q in decisiones:
        actuales={f['respuesta'].origen:evidencia(f) for f in resp.get(q['DXQ'],())}
        for x in q['fuentes']:
            actual=json.loads(json.dumps(actuales[x['respuesta']['origen']],ensure_ascii=False,default=str))
            assert actual==x,(q['ID consulta'],x['respuesta']['origen'])
    with (auditoría/'Delta_celdas_1695.csv').open(encoding='utf-8-sig',newline='') as f:
        celdas=list(csv.DictReader(f))
    assert len(celdas)==1695 and {(x['C25'],x['Campo']) for x in celdas}==efectos.keys()
    sem=cargar(auditoría/'semantica.json')
    comp,mapa,revisión_cláusulas=revisar(cargados['composiciones-por-clave'],base,vigente,decisiones,efectos,sem)
    foco=matriz_independiente(auditoría/'Cotejo_AM_2256.csv',mapa)
    salida.mkdir(parents=True,exist_ok=False)
    trabajo.mkdir(parents=True,exist_ok=False)
    registro,acumulado=aplicar_v2(v1/LIGERA,v1/LIGERA,salida/LIGERA,mapa,comp,decisiones,efectos,acciones)
    for c,m in mapa.items():
        if registro.get(c,{}).get('estado')=='Reserva localizada':
            raise ValueError(f'Reserva técnica imprevista en el corte exacto: {c}')
        m['aplicación AM V2']='APLICADO' if (c,'AM') in acumulado else 'NO APLICADO'
    for q in decisiones:
        c=q['C25']
        q['distribuidora V2']=dxs[q['DXQ']]
        m=mapa.get(c,{})
        texto,tareas=explicar_v2(q,m.get('ámbito',{}),m,comp.get(q['CLAVE'],{}),acumulado)
        q['presentación V2']=texto
        q['tareas V2']=tareas
    maestro=maestro_v2(v1/MAESTRO,v1/MAESTRO,salida/MAESTRO,decisiones)
    lectura_base,delta,desde_h21=verificar_base(h21,v1,salida,acumulado,registro)
    lectura_maestro=verificar_maestro(v1,salida,maestro)
    censo_meta={}
    propios={}
    for q in decisiones:
        propios.setdefault(q['C25'],[]).append(q)
    con_conflicto={x[0] for x in cargar(auditoría/'metadata_conflicts.json')}
    prueba_conflictos=[]
    with Libro(v1/LIGERA) as a,Libro(salida/LIGERA) as b:
        original={r['BA']:r for n,r in a.stream('BD Consolidado',cols={'BA','BF','BG','BH','BI','AX'}) if n>4}
        nuevo={r['BA']:r for n,r in b.stream('BD Consolidado',cols={'BA','BF','BG','BH','BI','AX'}) if n>4}
        for c,v in nuevo.items():
            if not v.get('BG'):
                continue
            qs=propios.get(c,[])
            assert v['BG']==tratamiento_individual(qs)
            censo_meta[c]={'antes':original[c],'después':v,'consultas':[q['ID consulta'] for q in qs],
                         'dictámenes':[q['dictamen']['regla'] for q in qs],'decisión de aplicación':mapa.get(c,{}).get('fundamento')}
            if c in con_conflicto:
                assert v['BG']=='Manual' and v['BH']=='APLICADO' and v['BI']==original[c]['BI']
                prueba_conflictos.append(censo_meta[c])
    assert len(prueba_conflictos)==14
    for e in inv['productos']:
        if e['tipo']=='Heredado exacto de H2.1':
            p=Path(e['ruta relativa'])
            assert archivo_sha(h21/p)==e['sha256']
            (salida/p.parent).mkdir(parents=True,exist_ok=True)
            copyfile(v1/p,salida/p)
    auditoría_v2={'V1':'3828bddebc5d1bcc691837101260b1d8cb71d969','02A':lectura_base,'03':lectura_maestro,
                'delta V1 a V2':dict(Counter(x['campo'] for x in delta)),
                'censo 234':dict(Counter(x['destino V2'] for x in foco)),
                'censo 234 por literal':{t:dict(Counter(x['destino V2'] for x in foco if x['material en foco']==t))
                                         for t in ('Material','NO APLICA')},
                'total C25':2256,'CLAVE':150,'evaluaciones consulta–C25':len(decisiones),
                'A/B':REFERENCIAS,'entorno y pruebas':[],'fuentes de respuesta':fuentes,
                'Excel de escritorio':'Validación funcional en Excel de escritorio pendiente',
                'EnS corregida':'NO CALCULADO'}
    revisión(salida/REVISION,decisiones,comp,acumulado,cargados['autoauditoria']['02A'])
    contenido={
        'delta-v1-v2':delta,'delta-h21-v2':desde_h21,'censo-metadatos':censo_meta,'regresion-14':prueba_conflictos,
        'atribucion-clausulas':revisión_cláusulas,'composiciones-v2':comp,'destinos-am-v2':mapa,
        'foco-234-destinos':foco,'maestro-por-ficha':maestro,'decisiones-y-fuentes':decisiones,'autoauditoria':auditoría_v2}
    for nombre,data in contenido.items():
        guardar(trabajo/(nombre+'.json'),data)
    resumen=(f'`{auditoría_v2["delta V1 a V2"]}`')
    (salida/INFORME).write_text(f"""# H2.2 Mecanismos V2

Candidata de desarrollo para auditoría independiente. Punto de partida V1, `3828bddebc5d1bcc691837101260b1d8cb71d969`.

| Hallazgo | Corrección y comprobación |
| --- | --- |
| MEV1-01 | Catorce casos propios pasan de Automático a Manual en BG. Conservan la aplicación contextual y su anterior tipado. |
| MEV1-02 | Se revisaron 82 cláusulas multicomuna, las ocho generaciones históricas, cinco coexistencias y las 15 incidencias históricas. Las coberturas acreditadas conservan su efecto, incluidos Picoltué y Paredones RE. |
| MEV1-03 | Se revisaron 150 CLAVE y 2.256 C25. Los 234 casos de las 23 claves mixtas tienen motivo individual, incluidos 51 materiales y 183 NO APLICA. Delta físico V1→V2 {resumen}. |
| MEV1-04 | Se explicaron las 1.135 fichas por respuesta, diferencia, acciones y tareas de ingeniería. Los expedientes conservan los cinco campos originales, sus tipos y localizadores. |

El 02A conserva los valores almacenados de las 835 correcciones W y los 16 respaldos AN, los 7.656 C25 y las 122.496 fórmulas. Se cotejaron las 987 fichas de Comunas, la navegación y los campos humanos del maestro. El paquete técnico incluye los anteriores, los certificados y las dos referencias A/B exactas. La simulación individualiza 142 de sus 1.636 propuestas AM. Las otras 1.494 continúan sin identificación publicada.

El control X presenta el caché guardado y el valor esperado. **Validación funcional en Excel de escritorio pendiente. EnS corregida NO CALCULADO.**
""")
    with ZipFile(salida/PAQUETE,'w',ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(trabajo.glob('*.json')):
            z.write(p,p.name)
        for n in REFERENCIAS:
            z.write(referencias/n,'referencias/'+n)
        z.write(zip_auditoría,'auditoria-independiente-v1/'+zip_auditoría.name)
        z.write(encargo,'encargo/'+encargo.name)
    assert sum(p.is_file() for p in salida.rglob('*'))==18
    return auditoría_v2


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('v1','h21','datos','manifiesto','auditoría','zip_auditoría','encargo','referencias','salida','trabajo'):
        p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(ejecutar(**vars(p.parse_args())),ensure_ascii=False,indent=2,default=str))


if __name__=='__main__':
    main()
