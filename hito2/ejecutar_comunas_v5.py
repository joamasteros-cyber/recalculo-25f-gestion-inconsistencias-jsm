"""Ejecuta Comunas V5 con el canon H1, los cortes históricos y la copia vigente."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json
import shutil

from hito1.canon_v7 import validar
from hito1.canon_v821 import PAQUETE, VERSION
from hito1.exportacion_v6 import guardar_json
from hito1.motor_v6 import LIGERA, archivo_sha
from hito1.reportes import CONSOLIDADO

from .base_co_v4 import MAESTRO
from .base_co_v5 import auditar, escribir, leer_02a
from .ejecutar_comunas import cotejar_emision
from .ejecutar_comunas_v4 import comparación_consultas, preparar_trabajo
from .entregables_co_v4 import PROPUESTAS, consultas, propuestas
from .libros_co import NUEVAS
from .maestro_co_v4 import escribir_maestro, verificar_maestro
from .maestro_co_v5 import explicaciones
from .revision_co_v4 import cambios_cobertura
from .revision_co_v5 import ESQUEMA, planificar

PAQUETE_CO='Paquete técnico H2.1 Comunas.zip'


def ejecutar(h1, v3, v4, vigente, datos, destino, evidencia):
    if destino.resolve() in {r.resolve() for r in (h1,v3,v4,vigente)}:
        raise ValueError('Destino de ejecución debe quedar separado de las entradas')
    for ruta in (destino,evidencia):
        ruta.mkdir(parents=True,exist_ok=True)
    with ZipFile(h1/PAQUETE) as z:
        canon=json.loads(z.read('canonico/diagnostico-vigente.json'))
    validar(canon,VERSION)
    with ZipFile(v4/PAQUETE_CO) as z:
        p4=json.loads(z.read('plan-v4.json'))['C25']
    t,cotejo=preparar_trabajo(h1,datos,canon)
    modelo=t.ejecutar()
    cotejar_emision(t)
    cobertura=cambios_cobertura(t,modelo)
    b1,b3,b4,ba=(leer_02a(x/LIGERA) for x in (h1,v3,v4,vigente))
    for b in (b3,b4,ba):
        if b.keys()!=b1.keys():
            raise ValueError('Universos C25 incompatibles')
    plan,censo,relaciones,históricos=planificar(t,modelo,b1,b3,b4,p4)
    if ba!=b4 and any(ba[c]!=x['V5'] for c,x in censo.items()):
        raise ValueError('Edición concurrente de AO, AV o BB:BE. Conciliar antes de escribir.')
    cambios={c:{**p,'antes':ba[c]} for c,p in plan.items()}
    escritura=escribir(vigente/LIGERA,destino/LIGERA,cambios,relaciones)
    integridad=auditar(vigente/LIGERA,destino/LIGERA,cambios,relaciones)
    destinos,prosa=escribir_maestro(vigente/MAESTRO,destino/MAESTRO,t,plan,históricos,version=5)
    navegación=verificar_maestro(vigente/MAESTRO,destino/MAESTRO,h1/CONSOLIDADO,canon,prosa,explicaciones(t,plan)[1])
    vistas=consultas(vigente/NUEVAS,v3/NUEVAS,destino/NUEVAS,t,cobertura)
    tipos=comparación_consultas(vigente/NUEVAS,destino/NUEVAS)
    nuevas=propuestas(datos,destino/PROPUESTAS,t)
    for p in nuevas['propuestas']:
        p['datos íntegros']={k:v.isoformat() if hasattr(v,'isoformat') else v for k,v in p['datos íntegros'].items()}
    shutil.copyfile(h1/CONSOLIDADO,destino/CONSOLIDADO)
    moved=[c for c,x in censo.items() if x['V4']['AO']!=x['V5']['AO']]
    c25at=lambda q:{c for d in t.diagnostico.values() if q(d) for c in d['C25 acreditados']}
    resumen={'contrato':ESQUEMA,'entradas':{'H1':archivo_sha(h1/LIGERA),'V3':archivo_sha(v3/LIGERA),'V4':archivo_sha(v4/LIGERA)},
             'escrituras':escritura,'integridad':integridad,'navegación':navegación,'prosa G':len(prosa),
             'aplicaciones AO vigentes':sum(p['V5']['BD']=='APLICADO' for p in censo.values()),
             'registros con AV':sum(bool(p['V5']['AV']) for p in censo.values()),
             'V4 Gestión CO':sum(p['tipo AV']=='Gestión CO' for p in p4.values()),
             'V4 G2 exclusivo':sum(p['tipo AV']=='G2 histórico' for p in p4.values()),
             'V5 G3-A C25':len(c25at(lambda q:q.get('correspondencia')=='G3-A')),
             'casos G2':len(t.g2),'G2 DXI':len({p['DXI'] for p in t.g2}),
             'DXQ':len(t.diagnostico),'curso':dict(Counter(p['curso'] for p in t.diagnostico.values())),
             'reservas DXQ':sum(bool(p['reservas']) for p in t.diagnostico.values()),
             'reservas editoriales C25':sum(x['reserva editorial'] for x in censo.values()),
             'cobertura CO-08':len(cobertura),'consultas y habituales':vistas,'tipos de consultas':tipos,
             'propuestas':len(nuevas['propuestas']),'cotejo 02':cotejo,
             'altas':0,'exportaciones al motor':0,'cierres operativos':0,'EnS corregida':'NO CALCULADO'}
    guardar_json(evidencia/'plan-v5.json',{'C25':plan,'destinos maestro':destinos,'rectificaciones':list(cobertura.values())})
    guardar_json(evidencia/'censo-v5.json',censo)
    guardar_json(evidencia/'casos-v5.json',{'diagnóstico por DXQ':t.diagnostico,'diferencias G2':t.g2,
              'consultas':t.consultas,'inventario H/E/C':t.inventario,'prosa por ficha':prosa})
    guardar_json(evidencia/'orientación-av-v5.json',{
        'gestiones V4':{c:plan[c] for c,r in p4.items() if r['tipo AV']=='Gestión CO'},
        'G2 exclusivos V4':{c:plan[c] for c,r in p4.items() if r['tipo AV']=='G2 histórico'},
        'G3-A':{c:plan[c] for c in sorted(c25at(lambda q:q.get('correspondencia')=='G3-A'))},
        'depuración AO V5 (frente a V4)':moved})
    guardar_json(evidencia/'propuestas-v5.json',nuevas)
    guardar_json(evidencia/'resumen-v5.json',resumen)
    return resumen


def main():
    p=ArgumentParser(description=__doc__)
    for opción in ('h1','v3','v4','vigente','datos','destino','evidencia'):
        p.add_argument('--'+opción,type=Path,required=True)
    print(json.dumps(ejecutar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
