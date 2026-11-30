"""Conciliación incremental de gestión e índices del motor, sin ejecutar correcciones."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from io import StringIO
import json
from pathlib import Path
from shutil import copy2
from zipfile import ZipFile

from .exportacion_v6 import guardar_json
from .gestion_v3 import MAESTRO, escribir_gestion
from .motor_v6 import BD, CONCEPTOS, EVENTO, Libro, c25, snapshot
from .reportes import BASE, CONSOLIDADO, REPORTE, excel_reportes, matriz
from .sensibilidad import SENSIBILIDAD

PAQUETE_V5='06 Paquete técnico Hito 1 V5.zip'
PAQUETE_V6='06 Paquete técnico Hito 1 V6.zip'
PENDIENTES={
    'AL-014-01':('Conciliar planilla fuera de formato EEPA',30398,None),
    'AL-014-02':('Conciliar planilla fuera de formato EEPA',30400,None),
    'AL-037-01':('Homologar paño de Los Dominicos',25575,25574),
    'AL-040-03':('Homologar paño de Macul',26703,26708),
    'CO-002-01':('Conciliar identidad del paño de La Obra',16699,16701),
    'CO-282-01':('Conciliar identidad y evaluar incorporación de consumos',4602,23757),
    'CO-317-01':('Verificar recepción para Chaca',None,None),
    'CO-834-01':('Verificar recepción para Terramar',None,None),
    'CO-835-01':('Verificar recepción para Tunquén',None,None),
}
REVISION_AL={
    'AL-006-01':(1172,'Conservar la brecha de comuna RE. Investigar LD ESVAL mediante el C25-1137 y Puntos, con paño distinto.'),
    'AL-006-02':(1176,'La comuna de la plantilla RE no queda acreditada por un consumo de otro paño.'),
    'AL-009-01':(32956,'Conciliar manualmente la afectación LD de Viña El Principal y posible duplicidad con C25-0796; Puntos acredita la relación del candidato, con paño distinto.'),
    'AL-011-01':(7746,'Conservar la justificación aceptada y la brecha Cpph/STZ del registro adicional.'),
}
REGRESIONES=('SE-005','SE-004','SE-002','SE-001','LD-053','AL-010','CO-003','CO-799',
             'CO-054','CO-132','CO-255','CO-187','CO-209','CO-286')
MEC_EJEMPLOS=('CHONCHI-NOTUCO','PETEROA','COELEMU','PAMPINO','COVIEFI','VICHUQUÉN','TALTAL')
MEC_IDS={'ME-0403','ME-0404','ME-0405','ME-0406','ME-0578','ME-0579','ME-0986','ME-0653'}


def leer_csv(z,nombre):
    return list(csv.DictReader(StringIO(z.read(nombre).decode('utf-8-sig')),delimiter=';'))


def texto(x):
    return str(x or '').strip().upper()


def normalizar_paño(k):
    try:
        return int(k)
    except (ValueError,TypeError):
        return None


def info_bd(w):
    cols={'A','B','C','D','E','F','G','H','I','J','P','Q','R','S','U','V','W','Z','AA','AC','AG','AH','AJ','AN','AO','AP','AQ','AU'}
    bd={c25(i):r for i,r in snapshot(w,BD,cols).items() if r.get('B')==EVENTO and r.get('A')==2451}
    BDIT={r.get('Q'):{k:r.get(k) for k in ('Q','R','S','T','U')} for r in snapshot(w,'BDIT',{'Q','R','S','T','U'}).values() if isinstance(r.get('Q'),int) or str(r.get('Q','')).isdigit()}
    puntos=defaultdict(list)
    for r in snapshot(w,'Puntos',{'A','B','C','D','E','F','G','N'}).values():
        if r.get('G') is not None:
            puntos[(r.get('C'),r.get('D'),r.get('E'),r.get('F'),r.get('G'))].append(r)
    return bd,BDIT,puntos


def por_paño(bd,id_):
    return [n for n,r in bd.items() if r.get('D')==id_] if id_ is not None else []


def conciliar_comunas(base,bd):
    g2=[]
    g3=[]
    for r in base['G2']:
        if r['Registros acreditados']:
            continue
        candidatos=r['Referencias de origen'].split(' | ')
        registros={k:bd[k] for k in candidatos if k in bd}
        g2.append({**r,'campo entrada':'AO','candidatos internos':registros,
                   'paño literal en entrada':por_paño(bd,normalizar_paño(r['Paño'])),
                   'decisión':'Mantener reserva. Vincular la ficha histórica y su cláusula sobrante exacta antes de proponer un reemplazo.'})
    for r in base['G3']:
        if r['destinos acreditados'] or not r['reservas']:
            continue
        q={k:bd[k] for k in r['reservas'] if k in bd}
        g3.append({**r,'campo entrada':'AO','candidatos internos':q,
                   'paño literal en entrada':por_paño(bd,normalizar_paño(r['Paño'])),
                   'decisión':'Mantener reserva por identidad de ficha, cláusula o ámbito del alimentador; no extender a consumos de contexto.'})
    assert len(g2)==4 and len(g3)==13
    return g2,g3


def mecanismos(evidencia,bd):
    def llave(r):
        return tuple(r.get(k) for k in ('H','AG','G','D','C','I','Z','U','V','W'))
    repetidos=defaultdict(list)
    for k,v in bd.items():
        if v.get('AN') and texto(v['AN']) not in ('NO APLICA','N/A'):
            repetidos[v['AN']].append(k)
    planes=[]
    for p in evidencia['planes']:
        campos=p['cambios autorizables']
        candidatos=set(p['alcances candidatos'])
        exactos=set(campos)
        textos=[]
        for k in sorted(candidatos|exactos):
            r=bd.get(k,{})
            comentario=r.get('AN')
            otros=repetidos.get(comentario,[])
            homologos=[o for o in otros if llave(bd[o])==llave(r) and o!=k]
            textos.append({'C25':k,'identidad bloque':llave(r),'AN literal':comentario,
                           'copias misma identidad':homologos,'copias en bloques/identidades distintas':[
                               o for o in otros if o not in homologos and o!=k],
                           'alcance': 'destino propuesto' if k in exactos else 'candidato con reserva'})
        planes.append({'DXQ':p['DXQ'],'ID consulta':p['ID consulta'],'IDs común':p['IDs común'],
            'clasificación diagnóstico':p['clasificación'],'reserva':p['reserva'],
            'cambios propuestos':{k:{CONCEPTOS[c]:v for c,v in x.items() if c in CONCEPTOS} for k,x in campos.items()},
            'bloques protegidos':p['otros registros protegidos'],'copias de respaldo cotejadas':textos,
            'decisión AN':'Sin sincronización por igualdad literal. Requiere evidencia del mismo alcance de cláusula, sin extender cambios de datos.',
            'reglas':p['reglas']})
    ejemplos={}
    for nombre in MEC_EJEMPLOS:
        ejemplos[nombre]=[dict(x, entrada=bd.get(x['referencia'])) for x in evidencia['inventario']
                         if nombre in texto(x['alimentador']) or nombre.replace('É','E') in texto(x['alimentador']).replace('É','E')]
    ejemplos['casos reservados']=[p for p in planes if set(p['IDs común'])&MEC_IDS]
    return planes,ejemplos


def diagnostico(origen,motor,destino,evidencia):
    destino.mkdir(exist_ok=True)
    evidencia.mkdir(exist_ok=True)
    paquete=origen/PAQUETE_V5
    with ZipFile(paquete) as z, Libro(motor) as w:
        js=lambda nombre:json.loads(z.read(nombre))
        previas=leer_csv(z,'transiciones_V4_V5_DXQ.csv')
        reserva=[r for r in previas if r['V5']=='Sin respuesta']
        assert {r['ID consulta'] for r in reserva}==set(PENDIENTES)
        gestion=js('gestion_por_inconsistencia.json')
        dxi={r['ID común']:r for r in gestion}
        diag=json.loads((origen/'evidencia'/'diagnostico.json').read_text(encoding='utf-8'))
        maestro=diag['maestro']
        registros=diag['registros']
        bd,bdit,puntos=info_bd(w)
        revisiones=[]
        cambios=[]
        for r in reserva:
            q=r['ID consulta']
            accion,original,informado=PENDIENTES[q]
            tr=dxi[q.rsplit('-',1)[0]]
            if tr['Tratamiento']=='Sin respuesta':
                cambios.append({'nivel':'DXI','ID':tr['ID común'],'V5':'Sin respuesta','V6':'Manual','motivo':accion})
                tr['Tratamiento']='Manual'
            if accion not in tr['Consulta realizada']:
                tr['Consulta realizada']+=f' {accion}.'
            revisiones.append({'ID consulta':q,'DXQ':r['DXQ'],'recepción V6':'Pendiente','acción':accion,
                'emisión literal':r['Emisión'],'documentos/candidatos citados':r['Recepción'],
                'consultado BDIT':bdit.get(original),'alternativo BDIT':bdit.get(informado),
                'paño consultado en BD':por_paño(bd,original),'paño alternativo en BD':por_paño(bd,informado)})
        insuf=[]
        siempre_pendientes=[]
        for caso in js('suficiencia.json')['suficiencia']:
            q=caso['ID consulta']
            if q not in REVISION_AL:
                continue
            n,motivo=REVISION_AL[q]
            internas=[]
            for rama in caso['ramas']:
                copia={**rama,'verificación BD ligera':[]}
                for candidato in rama['llaves y antecedentes']:
                    c=candidato['C25']
                    raw=bd[c]
                    llave=tuple(raw.get(x) for x in ('F','G','H','I','J'))
                    copia['verificación BD ligera'].append({'C25':c,'BD':raw,'Puntos':puntos.get(llave,[])})
                internas.append(copia)
            registro=next(r for r in maestro if r['DXQ']==caso['DXQ'])
            posible=False
            if q=='AL-009-01':
                fila=bd.get('C25-0796',{})
                posible=(fila.get('J')==76320260 and fila.get('G')==208 and fila.get('D')!=n and
                         bool(puntos.get(tuple(fila.get(x) for x in ('F','G','H','I','J')))))
            if posible:
                registro['Respuesta']='Manual'
                cambios.append({'nivel':'DXQ','ID':q,'V5':'Insuficiente','V6':'Manual','motivo':motivo})
                tr=dxi['AL-009']
                assert tr['Tratamiento']=='Insuficiente'
                cambios.append({'nivel':'DXI','ID':'AL-009','V5':'Insuficiente','V6':'Manual','motivo':motivo})
                tr['Tratamiento']='Manual'
                tr['Estado']='Pendiente'
                for reg in registros:
                    if reg['DXQ']==caso['DXQ'] and reg['Tipo cliente']=='LD' and 'ID punto de suministro' in reg['Brechas']:
                        # El mínimo literal sigue faltando; la brecha es investigable, no imputada.
                        reg['Clase']='Manual'
                        reg['Acción']=motivo
            else:
                siempre_pendientes.append(q)
            tr=dxi[q.rsplit('-',1)[0]]
            tr['Consulta realizada']+=f' {motivo}'
            insuf.append({'ID consulta':q,'DXQ':caso['DXQ'],'tratamiento V6':registro['Respuesta'],'motivo':motivo,
                          'paño emitido en catálogo':bdit.get(n),'registros del paño emitido':por_paño(bd,n),'ramas':internas})
        assert len(insuf)==4 and len(siempre_pendientes)>=3
        g2,g3=conciliar_comunas(js('comunas_G1_G2_G3.json'),bd)
        planes,mec=mecanismos(js('mecanismos_bloques.json'),bd)
        reg=[{'ID común':k,'tratamiento':dxi[k]['Tratamiento'],'condiciones':dxi[k]['Condiciones de cierre'],
              'filas acreditadas':dxi[k]['Filas cálculo']} for k in REGRESIONES]
        v5={r['DXQ']:r for r in previas}
        dxq=[{'DXQ':r['DXQ'],'ID consulta':v5[r['DXQ']]['ID consulta'],'V5':v5[r['DXQ']]['V5'],'V6':r['Respuesta'],
              'recepción': 'Pendiente' if r['Respuesta']=='Sin respuesta' else 'Acreditada'} for r in maestro]
        assert Counter(r['V5'] for r in dxq)=={'Sin respuesta':9,'Automático potencial':1952,'Manual':413,'Insuficiente':4}
        diferencias=[r for r in dxq if r['V5']!=r['V6']]
        assert all(r['ID consulta']=='AL-009-01' for r in diferencias)
        for p in (CONSOLIDADO,BASE,SENSIBILIDAD):
            copy2(origen/p,destino/p)
        carpeta='Antecedentes comunas'
        (destino/carpeta).mkdir(exist_ok=True)
        for p in (origen/carpeta).glob('*.xlsx'):
            copy2(p,destino/carpeta/p.name)
        nav=escribir_gestion(destino/MAESTRO,gestion)
        excel_reportes(destino/REPORTE,maestro,registros,PAQUETE_V6)
        dict_e={
            'gestion_V6.json':gestion,'recepción_tratamiento_DXQ_V6.json':dxq,'transiciones_V5_V6.json':cambios,
            'pendientes_recepción_V6.json':revisiones,'suficiencia_V6.json':insuf,
            'reservas_G2_V6.json':g2,'reservas_G3_V6.json':g3,'regresiones_casos_V6.json':reg,
            'mecanismos_propuestas_BD_V6.json':planes,'mecanismos_casos_auditoría_V6.json':mec,
            'tablas_ejecutivas_V6.json':matriz(maestro,registros),'navegacion_maestro_V6.json':nav,
        }
        for nombre,obj in dict_e.items():
            guardar_json(evidencia/nombre,obj)
        print('Diagnóstico por DXQ',Counter(r['V6'] for r in dxq),'Gestión',Counter(r['Tratamiento'] for r in gestion))


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('origen','motor','destino','evidencia'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    diagnostico(args.origen,args.motor,args.destino,args.evidencia)


if __name__=='__main__':
    main()
