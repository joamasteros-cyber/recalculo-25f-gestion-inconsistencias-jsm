"""Ejecutar H2.1 en copias separadas y producir evidencia reproducible."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from io import BytesIO
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from openpyxl import load_workbook

from hito1.canon_v821 import PAQUETE, VERSION
from hito1.canon_v7 import validar
from hito1.exportacion_v6 import guardar_json
from hito1.exportacion_v7 import contrato_co_desarrollo, preflight_co_desarrollo
from hito1.gestion_v3 import MAESTRO
from hito1.motor_v6 import LIGERA, archivo_sha
from hito1.reportes import CONSOLIDADO

from .base_comun import CAMPO, ESQUEMA, aplicar, cotejar_identificada, registros
from .comunas import AUTO, Comunas, G3A
from .libros_co import FORMULARIO, HABITUAL, NUEVAS, catalogo_resumen, libro_consultas, maestro

IDENTIFICADA = '02 Base de cálculo identificada.xlsx'
LISTADO = 'Antecedentes comunas/01 Listado habitual consolidado.xlsx'
MANIFIESTO = 'manifiestos/hito1-v8-2-1.json'


def cotejar_emision(trabajo):
    ficha_g3={'ID Barra':0,'Barra':1,'ID Paño':2,'Paño':3,'Alimentador':4,'ID Coordinado':15,
              'Coordinado':16,'Universo de comunas declaradas':26,'Comunas presentes en el cálculo':27,
              'Comunas faltantes':28}
    for x in trabajo.diagnostico.values():
        id_,q=x['ID común'],trabajo.q[x['DXQ']]
        if id_ not in G3A and x['curso']==AUTO:
            continue
        emisión=list(trabajo.fuentes.ruta.glob(f"02_formularios_enviados/*{q['Oficio']}/{q['Archivo emitido']}"))
        if len(emisión)!=1:
            raise ValueError(f"No se encuentra emisión inequívoca para {x['ID consulta']}")
        doc=str(emisión[0].relative_to(trabajo.fuentes.ruta))
        if x['grupo']=='G3':
            h='Comunas Con Registro Previo'
            campos=ficha_g3
            filtro={0:int(x['identidad']['Barra']),2:int(x['identidad']['Paño']),
                    4:x['Alimentador'].casefold(),15:int(x['identidad']['ID Dx']),
                    28:x['comuna consultada'].upper() if x.get('comuna consultada') else q['Consulta'].split(' · ')[-1].split(':')[0]}
        else:
            h='Comunas sin Registro Previo'
            campos={'Empresa Distribuidora':2,'ID Subestación':3,'Subestación':4,'ID Barra':5,'Barra':6,
                    'ID Paño':7,'Paño':8,'Alimentador':9}
            filtro={3:int(x['identidad']['Subestación']),5:int(x['identidad']['Barra']),
                    7:int(x['identidad']['Paño']),9:x['Alimentador'].casefold()}
        from hito1.diagnostico import normalizar
        filas=trabajo.fuentes.hoja(doc,h)
        candidatas=[(n,r) for n,r in enumerate(filas) if r and all(
            len(r)>pos and normalizar(r[pos])==normalizar(v) for pos,v in filtro.items())]
        if len(candidatas)!=1:
            raise ValueError(f"Emisión ausente o ambigua para {x['ID consulta']}: {len(candidatas)}")
        n,r=candidatas[0]
        x['emisión']={'archivo':doc,'hoja':h,'fila':n,'sha256':trabajo.fuentes.huella[doc],
                      'pregunta':q['Consulta'],'formulario íntegro':r,'campos identidad':{k:r[v] for k,v in campos.items()}}
        if id_ in G3A:
            compare={'id barra':0,'id pano':2,'alimentador':4,'id coordinado':15,
                     'comunas faltantes':28,'comunas presentes en el calculo':27}
            for rs in x['respuestas']:
                for f,_,rec,_,_ in rs['Datos alineados']:
                    k=normalizar(f)
                    if k in compare and normalizar(rec)!=normalizar(r[compare[k]]):
                        raise ValueError(f"Identidad cambió entre emisión y recepción: {x['ID consulta']}, {f}")


def resumen_ejecución(canon,trabajo,plan,base,rep,maestro,form,mapa):
    es_edit=lambda a:a['acción'] in ('Retiro G1','Retiro G2','Sustitución','Incorporación','Incorporación G1')
    es_sin=lambda a:a['acción'] in ('Ratificación','Observación ya ausente','G1 ya ausente')
    writes={c for c,x in plan.items() if x['antes']!=x['después']}
    rati={c for c,x in plan.items() if any(a['acción']=='Ratificación' for a in x['acciones'])}-writes
    scope={c for c,x in plan.items() if any(es_sin(a) for a in x['acciones'])}-writes
    cert=[x for x in trabajo.diagnostico.values() if any(
        x['DXQ']==a.get('DXQ') and (es_edit(a) or es_sin(a)) for r in plan.values() for a in r['acciones'])]
    return {
      'esquema':ESQUEMA,'línea base':VERSION,
      'universos H1':{'DXI':len(canon['casos']),'DXQ':len(canon['consultas']),'C25':len(canon['mapa C25'])},
      'consultas CO':len(trabajo.q),'recepción':dict(Counter(x['recepción'] for x in trabajo.diagnostico.values())),
      'curso H1':dict(Counter(x['curso H1'] for x in trabajo.diagnostico.values())),
      'curso H2.1':dict(Counter(x['curso'] for x in trabajo.diagnostico.values())),
      'DXQ con tratamiento acreditado en algún C25':len(cert),
      'DXQ con reservas residuales':{x['ID consulta']:x['reservas'] for x in trabajo.diagnostico.values() if x['reservas']},
      'G3-A liberadas':sorted(x['ID consulta'] for x in trabajo.diagnostico.values() if x.get('correspondencia')=='G3-A' and not x['reservas']),
      'G3-A C25 únicos':len({c for x in trabajo.diagnostico.values() if x.get('correspondencia')=='G3-A' for c in x['C25 acreditados']}),
      'G2 diferencias':len(trabajo.g2),'G2 DXI':len({x['DXI'] for x in trabajo.g2}),
      'G2 reservas':{x['Referencia']:x['reservas'] for x in trabajo.g2 if x['reservas']},
      'C25 marcados':len(plan),'C25 únicos con escritura':len(writes),'C25 únicos ratificados sin escritura':len(rati),
      'C25 únicos con verificación sin escritura':len(scope),
      'acciones de cláusula':sum(es_edit(a) for x in plan.values() for a in x['acciones']),
      'nuevas consultas':sum(x['DXQ emitido'] is None for x in trabajo.consultas.values()),
      'consultas históricas conservadas':sorted(x['ID consulta'] for x in trabajo.consultas.values() if x['DXQ emitido']),
      'inventario H/C/E':dict(Counter(x['decisión'] for x in trabajo.inventario)),
      'fuentes cotejadas':{'archivos':len(trabajo.fuentes.huella),'filas recibidas':len(trabajo.fuentes.comprobadas),
                            'campos de respuesta':trabajo.fuentes.celdas},
      'primera pasada':base,'segunda pasada':rep,'maestro':maestro,'formulario':form,'mapeo 02/02A':mapa,
      'aplicaciones motor oficial':0,'cierres operativos':0,'EnS corregida':'NO CALCULADO',
    }


def auditar_formulario(path,trabajo):
    with open(path,'rb') as f:
        w=load_workbook(f)
        assert w.sheetnames==[HABITUAL,FORMULARIO]
        h,q=(w[n] for n in w.sheetnames)
        actuales=defaultdict(set)
        for row in h.iter_rows(min_row=2,max_col=24,values_only=True):
            if row[21]=='Corte H1 V8.2.1 verificado':
                from hito1.comunas_v5 import norm_comuna
                actuales[row[1]].add(norm_comuna(row[10]))
        esperado={x['DXQ']:set(x['H']) for x in trabajo.diagnostico.values()
                   if x['grupo']=='G1' and x['curso']==AUTO}
        assert actuales==esperado
        ids=[r[31] for r in q.iter_rows(min_row=6,max_col=32,values_only=True)]
        assert len(ids)==len(set(ids)) and set(ids)==set(trabajo.consultas)
        dv={str(x.sqref).rstrip('0123456789').split(':')[0][:-1]:x.formula1 for x in q.data_validations.dataValidation}
        assert len(dv)==3 and all(p in w.defined_names for p in dv.values())
        assert all(q[f'AC{i}'].comment is not None for i in range(6,q.max_row+1))
        w.close()
    return {'hojas':[HABITUAL,FORMULARIO],'consultas únicas':len(ids),'listados G1 acreditados':len(esperado),
            'filas de listado acreditado':sum(len(v) for v in esperado.values()),'selectores adaptados':sorted(dv.values())}


def ejecutar(referencia, datos, destino, evidencia):
    manifiesto=json.loads(Path(MANIFIESTO).read_text())
    productos={p['nombre']:p['sha256'] for p in manifiesto['productos']}
    entrada=(LIGERA,MAESTRO,PAQUETE,CONSOLIDADO,IDENTIFICADA,LISTADO)
    for n in entrada:
        if archivo_sha(referencia/n)!=productos[n]:
            raise ValueError(f'Binario H1 no acreditado: {n}')
    if destino.resolve()==referencia.resolve() or evidencia.resolve()==referencia.resolve():
        raise ValueError('No se puede escribir en la referencia H1')
    destino.mkdir(parents=True,exist_ok=True)
    evidencia.mkdir(parents=True,exist_ok=True)
    canon_path=evidencia/'canon-referencia.json'
    with ZipFile(referencia/PAQUETE) as z:
        canon_path.write_bytes(z.read('canonico/diagnostico-vigente.json'))
    if archivo_sha(canon_path)!=manifiesto['canon y contrato']['canon sha256']:
        raise ValueError('Canon no acreditado por el manifiesto H1')
    canon=json.loads(canon_path.read_text())
    validar(canon,VERSION)
    vínculos=defaultdict(list)
    for r in canon['vínculos']:
        if r.get('eje')=='2' and r.get('id_consulta'):
            vínculos[r['id_consulta']].append(r)
    bd,campo=registros(referencia/LIGERA,canon)
    mapa=cotejar_identificada(referencia/IDENTIFICADA,canon,bd)
    trabajo=Comunas(canon,bd,datos,vínculos)
    p=trabajo.ejecutar()
    cruces=mapa['divergencias de subestación derivada [02A, 02]']
    if any(p[c]['antes']!=p[c]['después'] for c in p.keys()&cruces.keys()):
        raise ValueError('Escritura CO con subestación divergente entre 02 y 02A')
    cotejar_emision(trabajo)
    resumen=catalogo_resumen(trabajo,p)
    plan=evidencia/'plan-co.json'
    guardar_json(plan,{'esquema':ESQUEMA,'campo':{campo:CAMPO},'canon H1 sha256':archivo_sha(canon_path),
                       'base H1 sha256':archivo_sha(referencia/LIGERA),'plan por C25':p})
    ct=contrato_co_desarrollo(referencia/LIGERA,canon_path,plan)
    guardar_json(evidencia/'contrato-co.json',ct)
    primera=aplicar(referencia/LIGERA,referencia/LIGERA,destino/LIGERA,p)
    with TemporaryDirectory() as tmp:
        rep=aplicar(referencia/LIGERA,destino/LIGERA,Path(tmp)/LIGERA,p)
        assert archivo_sha(destino/LIGERA)==archivo_sha(Path(tmp)/LIGERA)
    pre=preflight_co_desarrollo(referencia/LIGERA,destino/LIGERA,canon_path,plan,ct)
    assert pre.aprobado,pre.prueba
    guardar_json(evidencia/'preflight-co.json',pre.prueba)
    plantilla=next(datos.glob('02_formularios_enviados/CGE - DE07672-26/CGE_Comunas.xlsx'))
    ubicaciones=libro_consultas(referencia/LISTADO,referencia/CONSOLIDADO,plantilla,destino/NUEVAS,trabajo)
    report=auditar_formulario(destino/NUEVAS,trabajo)
    ma=maestro(referencia/MAESTRO,referencia/CONSOLIDADO,canon,trabajo,p,ubicaciones,resumen,destino/MAESTRO)
    guardar_json(evidencia/'resultados-por-casuística.json',resumen)
    guardar_json(evidencia/'detalle-co.json',{'diagnóstico por DXQ':trabajo.diagnostico,'G2':trabajo.g2,
                  'inventario H/C/E':trabajo.inventario,'consultas':trabajo.consultas,'fuentes':trabajo.fuentes.huella,
                  'localizadores de borradores':ubicaciones})
    ver=resumen_ejecución(canon,trabajo,p,primera,rep,ma,report,mapa)
    guardar_json(evidencia/'resumen-co.json',ver)
    return ver


def main():
    p=ArgumentParser(description=__doc__)
    for argumento in ('referencia','datos','destino','evidencia'):
        p.add_argument('--'+argumento,required=True,type=Path)
    resumen=ejecutar(**vars(p.parse_args()))
    print(json.dumps(resumen,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
