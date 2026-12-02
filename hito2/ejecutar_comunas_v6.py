"""Ejecuta Comunas V6 sobre el corte V5 conciliado y la ligera H1 exacta."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile
import json

from hito1.canon_v7 import validar
from hito1.canon_v821 import PAQUETE, VERSION
from hito1.exportacion_v6 import guardar_json
from hito1.motor_v6 import LIGERA, archivo_sha
from hito1.reportes import CONSOLIDADO

from .base_co_v4 import MAESTRO
from .base_co_v5 import leer_02a
from .base_co_v6 import escribir_02a
from .ejecutar_comunas_v4 import preparar_trabajo
from .entregables_co_v4 import PROPUESTAS
from .libros_co import EVIDENCIA, NUEVAS
from .libros_co_v6 import escribir_consultas, escribir_maestro, prosa_fichas
from .revision_co_v6 import ESQUEMA, aplicar_plan, observaciones


def ejecutar(h1, v5, vigente, datos, destino, evidencia, registro=None):
    if destino.resolve() in {r.resolve() for r in (h1,v5,vigente)}:
        raise ValueError('La salida requiere una ruta nueva')
    destino.mkdir(parents=True,exist_ok=True)
    evidencia.mkdir(parents=True,exist_ok=True)
    with ZipFile(h1/PAQUETE) as z:
        canon=json.loads(z.read('canonico/diagnostico-vigente.json'))
    validar(canon,VERSION)
    with ZipFile(v5/EVIDENCIA) as z:
        modelo=json.loads(z.read('casos-v5.json'))
        h2v5=json.loads(z.read('resumen-v5.json'))
    t,cotejo=preparar_trabajo(h1,datos,canon)
    base,vieja,live=(leer_02a(x/LIGERA) for x in (h1,v5,vigente))
    if live.keys()!=base.keys() or vieja.keys()!=base.keys():
        raise ValueError('C25 no coinciden con el corte de origen')
    ids=json.loads(registro.read_text()) if registro and registro.exists() else {}
    plan,relación,g2,obs,g3,manual,excepciones=aplicar_plan(t,canon,base,vieja,modelo,ids)
    if live not in (vieja,plan):
        raise ValueError('Cambios concurrentes en 02A sin conciliar')
    previa=False
    if live==vieja:
        previa=archivo_sha(vigente/LIGERA)==archivo_sha(v5/LIGERA)
        if not previa:
            raise ValueError('La ligera vigente contiene diferencias estructurales fuera de este plan')
    integridad=escribir_02a(h1/LIGERA,destino/LIGERA,plan)
    form=escribir_consultas(vigente/NUEVAS,destino/NUEVAS,g2,t,modelo['diagnóstico por DXQ'],g3)
    prosa=prosa_fichas(modelo,plan,base,vieja,manual,g3,g2)
    maestros=escribir_maestro(vigente/MAESTRO,destino/MAESTRO,prosa,g2,manual,g3,t,excepciones,plan)
    for name in (CONSOLIDADO,PROPUESTAS):
        copyfile((v5 if (v5/name).exists() else h1)/name,destino/name)

    censo={c:{'H1':base[c],'V5':vieja[c],'V6':r,'IDs':relación[c],'G2 original':obs.get(c,[]),
              'diferencia V5 a V6':sorted(k for k in r if r[k]!=vieja[c][k]),
              'diferencia en esta pasada':sorted(k for k in r if r[k]!=live[c][k])} for c,r in plan.items()}
    g3_dest={p['C25'] for p in g3 if p['destino']}
    residuos={c:{'AO':r['AO'],'AV':r['AV'],'BC':r['BC']} for c,r in plan.items()
              if 'Comentario CEN' in str(r['AO'])}
    for x in manual.values():
        for c,y in x['filas'].items():
            y['AO V6']=plan[c]['AO']
            y['curso fila']=plan[c]['BC']
            y['aplicación V6']=plan[c]['BD']
    for co in manual:
        manual[co]['fila maestro']=maestros[co]
    validaciones_v5=h2v5['navegación']
    resumen={'contrato':ESQUEMA,'pasada sobre V5':previa,'C25':len(plan),'DXQ históricas':len(modelo['diagnóstico por DXQ']),
             'DXI históricos H1':len(canon['casos']),'fichas CO históricas':len(prosa)-len(g2),
             'fichas CO vigentes':len(prosa),'fichas G2':len(g2),'G2 DXI históricos reutilizados':sum(x['histórico'] for x in g2),
             'G2 diferencias históricas':len(modelo['diferencias G2']),'G2 observaciones BO originales':len(obs),
             'G2 C25 históricos':len({c for d in modelo['diferencias G2'] for c in d['C25 acreditados']}),
             'G2 C25 vinculados':sum(len(x['C25']) for x in g2),'G2 diferencias por caso y comuna':sum(len(x['comunas']) for x in g2),
             'G2 retiros AO V5 a V6':sum(bool(observaciones(r['AO'])) for r in vieja.values()),
             'G3 aprobados':len(g3_dest),'G3 excluidos':len(g3)-len(g3_dest),
             'cambios situación V5 a V6':{k:sum(k in x['diferencia V5 a V6'] for x in censo.values()) for k in plan[next(iter(plan))]},
             'cambios en esta pasada':{k:sum(k in x['diferencia en esta pasada'] for x in censo.values()) for k in plan[next(iter(plan))]},
             'AO diferentes de H1':sum(r['AO']!=base[c]['AO'] for c,r in plan.items()),
             'AO no aplica':sum(r['AO']=='NO APLICA' for r in plan.values()),
             'BD vigentes':dict(Counter(r['BD'] for r in plan.values() if r['BD'])),
             'BC por C25':dict(Counter(r['BC'] for r in plan.values() if r['BC'])),
             'CEN residuales':len(residuos),'manuales y de suficiencia insuficiente':len(manual),'C25 sin ficha para discusión':len(excepciones),
             'filas consultas total':form,'filas internas G2 nuevas':sum(
                  len(x['filas consulta'])-len(x['filas consulta preexistente reconciliada']) for x in g2),
             'filas consultas conciliadas':sum(len(x['filas consulta preexistente reconciliada']) for x in g2),
             'integridad H1':integridad,'paridad 02 BO':cotejo,'navegación histórica conocida':validaciones_v5,
             'Excel de escritorio':'validación funcional pendiente de aceptación del usuario',
             'altas efectivas':0,'cierres operativos':0,'exportaciones motor':0,'EnS corregida':'NO CALCULADO'}
    for nombre,data in {
        'resumen-v6.json':resumen,'censo-v6.json':censo,'registro-co-g2-v6.json':ids,
        'casos-internos-g2-v6.json':g2,'correspondencias-g3-v6.json':g3,'preguntas-manuales-v6.json':{
             'fichas':manual,'antecedentes sin ficha histórica':excepciones,'CEN residuales':residuos},
        'prosa-v6.json':prosa,'contrato-v6.json':{'esquema':ESQUEMA,'editable':['AO','AV','BB','BC','BD','BE'],
             'AO H1 aprobado':archivo_sha(h1/LIGERA),'AV':'Lista de CO reales proyectados por alcance',
             'BD':'APLICADO si hay corrección de negocio vigente en AO frente a H1','DXI canon histórico':len(canon['casos']),
             'nuevos DXI de gestión':sum(not x['histórico'] for x in g2),'exportación al motor autorizada':False}}.items():
        guardar_json(evidencia/nombre,data)
    return resumen


def main():
    p=ArgumentParser(description=__doc__)
    for arg in ('h1','v5','vigente','datos','destino','evidencia','registro'):
        p.add_argument('--'+arg,type=Path,required=arg!='registro')
    print(json.dumps(ejecutar(**vars(p.parse_args())),indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
