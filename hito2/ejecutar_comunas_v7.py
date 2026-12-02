"""Aplica los acuerdos V7 partiendo de los archivos V6 conciliados."""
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
from .fuentes_co_v7 import anexos, subestaciones
from .libros_co import EVIDENCIA, NUEVAS
from .libros_co_v7 import construir_prosa, editar_consultas, escribir_maestro
from .revision_co_v7 import ensamblar

REGLA=Path('docs/reglas_negocio/comunas_post_auditoria_v7.md')


def cargar(paquete, nombre):
    return json.loads(paquete.read(nombre))


def ejecutar(h1,v5,v6,vigente,datos,destino,evidencia,registro=None,regla=REGLA):
    if destino.resolve() in {x.resolve() for x in (h1,v5,v6,vigente)}:
        raise ValueError('Se requiere una carpeta de salida independiente')
    destino.mkdir(parents=True,exist_ok=True)
    evidencia.mkdir(parents=True,exist_ok=True)
    with ZipFile(h1/PAQUETE) as z:
        canon=cargar(z,'canonico/diagnostico-vigente.json')
    validar(canon,VERSION)
    with ZipFile(v5/EVIDENCIA) as z:
        modelo=cargar(z,'casos-v5.json')
        rect=cargar(z,'plan-v5.json')['rectificaciones']
    with ZipFile(v6/EVIDENCIA) as z:
        aux={'rectificaciones':rect,'G3 V6':cargar(z,'correspondencias-g3-v6.json'),
             'manuales':cargar(z,'preguntas-manuales-v6.json'),'G2 V6':cargar(z,'casos-internos-g2-v6.json')}
        prosa=cargar(z,'prosa-v6.json')
    a,b=anexos(regla)
    base,original,actual=(leer_02a(x/LIGERA) for x in (h1,v6,vigente))
    t,_=preparar_trabajo(h1,datos,canon)
    eléct=subestaciones(h1,canon,modelo['diagnóstico por DXQ'],t)
    ids=json.loads(registro.read_text()) if registro and registro.exists() else {}
    plan,exp=ensamblar(t,base,original,modelo,aux,ids,eléct)
    if not (actual==original or actual==plan):
        raise ValueError('La vigente contiene ediciones de CO sin conciliar')
    gen={x['C25'] for x in exp['históricos'] if x['genérico']}
    if not a<=gen:
        raise ValueError('Históricos del anexo no conciliados: '+str(a-gen))
    integridad=escribir_02a(h1/LIGERA,destino/LIGERA,plan)
    cocons,g2,nconsultas=editar_consultas(vigente/NUEVAS,v6/NUEVAS,destino/NUEVAS,b,modelo['diagnóstico por DXQ'],exp,t)
    manual=aux['manuales']['fichas']
    texto=construir_prosa(prosa,exp,cocons,manual,plan,original)
    filas,estado,total=escribir_maestro(vigente/MAESTRO,destino/MAESTRO,exp,plan,texto,manual,g2)
    for name,src in ((CONSOLIDADO,h1),(PROPUESTAS,v6)):
        copyfile(src/name,destino/name)
    for x in exp['históricos']:
        x['fila maestro']={co:filas[co] for co in (x['AV V7'] or '').split(' | ') if co}
    censo={c:{'H1':base[c],'V6':original[c],'V7':r,
              'cambios':sorted(k for k,v in r.items() if v!=original[c][k]),
              'actuaciones V7':exp['actuaciones'].get(c,[])} for c,r in plan.items()}
    for x in exp['nuevos'].values():
        if x['curso']=='Manual':
            manual[x['ID CO']]=dict(x)
    for co,x in manual.items():
        x['fila maestro']=filas[co]
        x['AO V7']={c:plan[c]['AO'] for c in x.get('C25',[])}
    resumen={'C25':len(plan),'DXQ emitidas':len(modelo['diagnóstico por DXQ']),'CO históricos':857,
        'G2 internos preservados':len(g2),'nuevos CO internos':len(ids),'fichas CO vigentes':len(filas),
        'casos totales del maestro':total,'estados':estado,'consultas V7':nconsultas,
        'retiros CO-02':sum(x['acción'].startswith('Retirada') for x in cocons),'nuevas CO-08':len(exp['nuevas coberturas']),
        'grupos H por alcance y episodio':len(exp['H']),'CO-01 removidas':len(exp['CO-01']),'CO-07 homologadas':len(exp['CO-07']),
        'falsas ausencias':sum(any(a['tipo']=='G3 – CO-10' for a in aa) for aa in exp['actuaciones'].values()),
        'históricos inventariados':len(gen),'históricos adicionales':len(gen-a),
        'históricos por decisión':dict(Counter(x['decisión'] for x in exp['históricos'])),
        'AO distintos de H1':sum(v['AO']!=base[c]['AO'] for c,v in plan.items()),
        'AO con texto':sum(bool(v['AO'] and v['AO']!='NO APLICA') for v in plan.values()),
        'cambios V6→V7':{k:sum(v[k]!=original[c][k] for c,v in plan.items()) for k in ('AO','AV','BB','BC','BD','BE')},
        'cambios en pasada':{k:sum(v[k]!=actual[c][k] for c,v in plan.items()) for k in ('AO','AV','BB','BC','BD','BE')},
        'integridad':integridad,'Excel nativo':'Validación funcional en Excel pendiente de aceptación del usuario',
        'altas efectivas':0,'cierres operativos':0,'exportaciones':0,'EnS corregida':'NO CALCULADO'}
    evidencias={
      'resumen-v7.json':resumen,'censo-v7.json':censo,'registro-co-internos-v7.json':ids,'fichas-internas-v7.json':exp['nuevos'],
      'históricos-v7.json':exp['históricos'],'CO-01-v7.json':exp['CO-01'],'CO-02-v7.json':cocons,
      'CO-07-v7.json':exp['CO-07'],'CO-08-v7.json':{'censo H':exp['H'],'nuevas coberturas':exp['nuevas coberturas']},
      'homologaciones-v7.json':exp['homologaciones'],'identidad-pendiente-v7.json':eléct,'preguntas-manuales-v7.json':manual,
      'G2-enlaces-v7.json':g2,'contrato-v7.json':{
        'esquema':'H2.1-25F-CO-AV-V7','editable':['AO','AV','BB','BC','BD','BE'],
        'base H1':archivo_sha(h1/LIGERA),'corte V6':archivo_sha(v6/LIGERA),
        'BD':'Diferencia válida vigente frente a AO H1','AV':'ID CO existente y pertinente','consulta histórica emitida':1057}}
    for name,data in evidencias.items():
        guardar_json(evidencia/name,data)
    return resumen


def main():
    p=ArgumentParser(description=__doc__)
    for arg in ('h1','v5','v6','vigente','datos','destino','evidencia','registro'):
        p.add_argument('--'+arg,type=Path,required=arg!='registro')
    print(json.dumps(ejecutar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
