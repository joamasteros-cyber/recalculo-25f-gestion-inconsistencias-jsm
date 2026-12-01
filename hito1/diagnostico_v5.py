"""Orquestación del diagnóstico V5 al margen de la reconstrucción física del Excel."""

from collections import Counter, defaultdict
from copy import deepcopy
from csv import DictReader
from io import StringIO
import json
from zipfile import ZipFile

from openpyxl import load_workbook
import xlsxwriter

from .comunas_v5 import ANTECEDENTES, diagnosticar_comunas
from .diagnostico import AUTO
from .maestros import EJES
from .mecanismos_v5 import diagnosticar_mecanismos
from .reportes import escribir_tabla, estilos
from .suficiencia_v5 import condiciones_v5

CARPETA_COMUNAS='Antecedentes comunas'


def leer_base(base):
    w=load_workbook(base,read_only=True,data_only=True)
    try:
        filas={n:r for n,r in enumerate(w['Consolidado'].values,1) if n>4}
    finally:
        w.close()
    return filas


def diagnosticar(maestro, registros, unidades, consultas, puente, base, ids, padres, notas):
    por_consulta = defaultdict(list)
    for r in registros:
        qs = [r['DXQ']] if r.get('DXQ') else r.get('Candidatos DXQ','').split(' | ')
        for q in filter(None, qs):
            por_consulta[q].append(r)
    por_dxq={q['DXQ']:q for q in maestro}
    previas={q:{k:deepcopy(v[k]) for k in ('Respuesta','Reglas','Alertas','Distribuidora','Eje')} for q,v in por_dxq.items()}
    filas=leer_base(base)
    evento={n:r for n,r in filas.items() if r[5]==2451 and r[6]=='EAF 089-2025'}
    comunas=diagnosticar_comunas(unidades,consultas,por_dxq,por_consulta,puente,filas,ids)
    mecanismos=diagnosticar_mecanismos(por_dxq,por_consulta,puente,evento,ids,padres,previas)
    suficiencia=condiciones_v5(por_dxq,consultas,por_consulta,evento,notas,ids,padres,previas)
    return previas,comunas,mecanismos,suficiencia,por_consulta


def acreditar(maestro, puente, consultas, padres, ids):
    por_q=defaultdict(list)
    por_d=defaultdict(list)
    for p in puente:
        if p['materializado']:
            por_q[p['id_consulta']].append(p)
            por_d[p['id_inconsistencia']].append(p)
    salidas=[]
    for q in maestro:
        dxq=q['DXQ']
        if q['Respuesta']!=AUTO:
            continue
        e=q['Número eje']
        motivo=q.get('Reserva de ejecución V5','')
        filas=por_q[dxq]
        if e=='1':
            paño=json.loads(consultas[dxq]['clave_consulta_al_corte'])[-1]
            filas=[r for d in padres[dxq] for r in por_d[d] if paño in r['Paños explícitos BR']]
            if not filas:
                motivo='Falta acreditar el registro de cálculo y la cláusula propios del paño consultado'
        elif e in ('2','3') and not filas and not motivo:
            motivo='La ficha consultada todavía no tiene vínculo materializado en cálculo'
        if motivo:
            q['Reserva de ejecución V5']=motivo
            q['Alertas']=sorted(set(q['Alertas'])|{motivo})
        salidas.append({'DXQ':dxq,'ID consulta':ids[dxq],'Eje':q['Eje'],'Dx':q['Distribuidora'],
                        'IDs común':sorted(ids[d] for d in padres[dxq]),
                        'estado':'Bloqueada' if motivo else 'Acreditada en diagnóstico',
                        'modo':'Exclusión documental' if e=='4' else 'Preflight de alcance y campos',
                        'motivo':motivo,'C25':sorted({r['referencia_C25'] for r in filas})})
    return salidas


def localizar_v4(path):
    if path is None:
        return None,{}
    with ZipFile(path) as z:
        manifest=json.loads(z.read('Manifiesto.json'))
        old={r['DXQ']:r for r in DictReader(StringIO(z.read('maestro_DXQ.csv').decode('utf-8-sig')),delimiter=';')}
        dx={g['DXI']:g for g in json.loads(z.read('gestion_por_inconsistencia.json'))}
        return (manifest,old,dx),{x:manifest['archivos'][x] for x in ('filas_consolidado.csv','equivalencias.csv')}


def transiciones_v4(maestro,gestion,previas,datos_v4,ids,padres,por_consulta,renglones):
    orig_q=defaultdict(list)
    for r in renglones.values():
        orig_q[r['id_consulta']].append(r['localizador'])
    dxq=[]
    if datos_v4:
        _,original, casos_v4=datos_v4
        assert set(original)==set(previas)
        assert all(original[q]['Respuesta']==v['Respuesta'] for q,v in previas.items()),'El corte reproducido discrepa de V4'
    else:
        casos_v4={}
    for q in maestro:
        id_=q['DXQ']
        a=previas[id_]
        dxq.append({'DXQ':id_,'ID consulta':ids[id_],'IDs común':sorted(ids[d] for d in padres[id_]),
                    'Distribuidora':q['Distribuidora'],'Eje':q['Eje'],'Consulta':q['Consulta'],
                    'V4':a['Respuesta'],'V5':q['Respuesta'],'Reglas V4':a['Reglas'],'Reglas V5':q['Reglas'],
                    'Motivo':q.get('Motivo V5') or q.get('Reserva de ejecución V5') or 'Condiciones reproducidas',
                    'Recepción':q['Localizadores'],'Emisión':orig_q[id_],
                    'Reserva':q.get('Reserva de ejecución V5','')})
    dxi=[]
    for g in gestion:
        old=casos_v4.get(g['DXI'],{})
        dxi.append({'DXI':g['DXI'],'ID común':g['ID común'],'Dx':g['Dx'],'Eje':EJES[g['Eje código']],
                    'Caso':g['Campo'],'V4':old.get('Tratamiento',''),'V5':g['Tratamiento'],
                    'DXQ':g['DXQ'],'Reglas V4':old.get('Reglas',[]),'Reglas V5':g['Reglas'],
                    'Reserva':g['Reserva de ejecución']})
    mixtos=[]
    for g in dxi:
        if 'Mixto' not in (g['V4'],g['V5']):
            continue
        filas=[{'registro':r['Registro'],'fuente':f"{r['Archivo']} › {r['Hoja']}!{r['Fila']}",
                'rama':r['Tipo cliente'],'clase':r['Clase'],'acción':r['Acción'],'brechas':r['Brechas'],
                'consumo':r['Afectación real'],'acción independiente':r.get('Acción independiente V5',True)}
               for q in g['DXQ'] for r in por_consulta[q] if r['Clase']!='Sin respuesta']
        mixtos.append({**g,'alcances':filas})
    return dxq,dxi,mixtos


def escribir_comunas(salida, datos):
    (salida/CARPETA_COMUNAS).mkdir(exist_ok=True)
    for archivo, clave, hoja in zip(ANTECEDENTES,('G1','diferencias','G2'),('Listado habitual','Diferencias G1','Histórico G2')):
        with xlsxwriter.Workbook(salida/CARPETA_COMUNAS/archivo, {'strings_to_formulas':False,'strings_to_urls':False}) as w:
            fmt=estilos(w)
            filas=datos[clave]
            if clave=='G2':
                filas=[{k:v for k,v in fila.items() if k!='Evidencia de cláusula'} for fila in filas]
            escribir_tabla(w,hoja,filas,fmt)
    return tuple(f'{CARPETA_COMUNAS}/{a}' for a in ANTECEDENTES)
