"""Vista de ingeniería por inconsistencia y control de avance verificable."""

from collections import defaultdict
import json
from pathlib import PurePosixPath
from textwrap import wrap

import xlsxwriter

from .catalogo_v2 import REGLAS, reglas_de
from .diagnostico import AUTO, INSUF, MANUAL, PENDIENTE
from .operativos import MAESTRO, condicion
from .reportes import CONSOLIDADO, estilos
from .maestros import EJES
from .formularios import valor


CONTROL = ('Resultado automático','Resultado manual','Responsable','Revisor','Revisión cruzada','Auditoría')
VISTAS = {
    '1': ('Barra','Paños consultados'), '2': ('Alimentador','Alcance consultado'),
    '3': ('Alimentador','Acción requerida'), '4': ('Barra','Acción requerida'),
    '5': ('Punto suministro','Acción requerida')}
ACCIONES = {
    'MEC-01':'Incorporar respaldo de generación local','MEC-02':'Incorporar respaldo de traspaso',
    'MEC-03':'Aplicar AK corregida','MEC-04':'Aplicar AK del comentario','MEC-05':'Igualar AK a AJ',
    'MEC-06':'Conciliar disponibilidad','MEC-07':'Revisar recuperación parcial',
    'MEC-08':'Conciliar episodios','MEC-09':'Conciliar atribución','MEC-10':'Adjudicar el grupo',
    'MEC-11':'Conciliar hora declarada','MEC-12':'Contrastar ratificación',
    'MEC-13':'Revisar propuesta','MEC-14':'Tratar grupo equivalente','MEC-15':'Obtener respaldo',
    'MEC-16':'Solicitar pronunciamiento'}


def tratamiento(qs, filas):
    estados={q['Respuesta'] for q in qs}
    if estados=={PENDIENTE}:
        return 'Sin respuesta'
    if INSUF in estados:
        return INSUF
    clases=estados|{r['Clase'] for r in filas}
    if AUTO in clases and clases & {MANUAL,PENDIENTE}:
        return 'Mixto'
    return 'Automático' if estados=={AUTO} else MANUAL


def preparar_gestion(unidades, consultas, maestro, registros, padres, ids, renglones, libros, puente, casos):
    conjuntos=defaultdict(list)
    por_q={q['DXQ']:q for q in maestro}
    libros_datos={(PurePosixPath(a).parts[1].rsplit(' - ',1)[-1],PurePosixPath(a).name):l['hojas']
                  for l in libros if l['grupo'].startswith('02_') for a in l['archivos']}
    primer_renglon={}
    campos=defaultdict(list)
    for r in renglones.values():
        primer_renglon.setdefault(r['id_consulta'],r)
    for q, pp in padres.items():
        for d in pp:
            conjuntos[d].append(q)
    for r in registros:
        q=r.get('DXQ')
        if q and r['Clase']!=PENDIENTE:
            campos[q].append(r)
    asociaciones=defaultdict(list)
    for p in puente:
        if p['materializado']:
            asociaciones[p['id_inconsistencia']].append(p)
    gestion=[]
    for d in sorted(conjuntos,key=ids.get):
        qs=sorted(conjuntos[d],key=ids.get)
        candidatos=[por_q[i] for i in qs]
        eje=unidades[d]['eje']
        r=primer_renglon[qs[0]]
        o=libros_datos[r['oficio'],r['archivo']][r['hoja']]
        fila=dict(o['filas'])[int(r['fila'])]
        posicion={'1':1,'2':4 if o['tipo']=='G3' else 9,'3':8,'4':0,'5':24}[eje]
        campo=valor(fila,posicion)
        detalles=[r for i in qs for r in campos[i]]
        clase=tratamiento(candidatos,detalles)
        reglas=list(dict.fromkeys(k for q in candidatos for k in reglas_de(q)))
        if eje=='1':
            alcance='; '.join(sorted({str(json.loads(consultas[q]['clave_consulta_al_corte'])[-1]) for q in qs}))
        elif eje=='2':
            alcance=('; '.join(sorted({str(json.loads(consultas[q]['clave_consulta_al_corte'])[-1]) for q in qs}))
                     if o['tipo']=='G3' else 'Listado habitual')
        elif eje=='3':
            regla=reglas[0]
            if regla=='MEC-14' and candidatos[0].get('Propuesta de grupo'):
                regla=candidatos[0]['Propuesta de grupo']['regla']
            alcance=ACCIONES.get(regla,'Revisar antecedentes')
        elif clase==INSUF:
            alcance='Obtener antecedentes faltantes'
        elif clase=='Sin respuesta':
            alcance='Solicitar pronunciamiento'
        elif eje=='4' and clase=='Automático':
            alcance='Registrar respaldo de ausencia'
        else:
            alcance='Incorporar o conciliar consumos' if eje=='4' else 'Incorporar o conciliar suministro'
        gestion.append({'DXI':d,'ID común':ids[d],'Eje código':eje,'Dx':unidades[d]['empresa'],'Campo':str(campo or ''),
                         'Alcance':alcance,'Tratamiento':clase,'Estado':'Falta información' if clase==INSUF else 'Pendiente',
                         'DXQ':qs,'ID consultas':[ids[q] for q in qs],'Reglas':reglas,
                         'Localizadores formulario':sorted({(h,n) for q in qs for h,n in casos[q]}),
                         'Filas cálculo':sorted({r['fila verificada'] for r in asociaciones[d]}),
                         'Condiciones de cierre':{ids[q]:condicion(por_q[q],campos[q]) for q in qs}})
    return gestion


def escribir_gestion(destino, gestion):
    nav={}
    with xlsxwriter.Workbook(destino,{'strings_to_formulas':False}) as libro:
        fmt=estilos(libro)
        cab=fmt['cab']
        c_control=libro.add_format({'bold':True,'text_wrap':True,'bg_color':'#F8E8BF','font_color':'#4C3B17'})
        texto=libro.add_format({'text_wrap':True,'valign':'vcenter'})
        control=libro.add_format({'text_wrap':True,'valign':'vcenter','bg_color':'#FFF8E6'})
        resumen=libro.add_worksheet('Resumen')
        resumen.write_row(0,0,('Eje','Casos','Verificados','Pendientes','% avance'),cab)
        resumen.set_column(0,0,28);resumen.set_column(1,4,14)
        resumen.freeze_panes(1,0)
        for i,(eje,nombre) in enumerate(EJES.items(),1):
            filas=[r for r in gestion if r['Eje código']==eje]
            h=libro.add_worksheet(nombre)
            h.write_row(0,0,('ID común','Dx',*VISTAS[eje],'Tratamiento','Estado'),cab)
            h.write_row(0,6,CONTROL,c_control)
            h.set_row(0,28)
            h.set_column(0,0,15);h.set_column(1,1,20);h.set_column(2,2,36);h.set_column(3,3,46)
            h.set_column(4,5,19)
            h.set_column(6,11,22,None,{'level':1})
            h.freeze_panes(1,1)
            h.autofilter(0,0,len(filas),11)
            for f,r in enumerate(filas,1):
                dato=[r['ID común'],r['Dx'],r['Campo'],r['Alcance'],r['Tratamiento'],r['Estado']]
                h.write_row(f,0,dato,texto)
                h.set_row(f,max(21,15*len(wrap(r['Alcance'],width=41))+5))
                if r['Localizadores formulario']:
                    hoja,n=r['Localizadores formulario'][0]
                    h.write_url(f,0,f"external:{CONSOLIDADO}#'{hoja}'!A{n}",fmt['link'],r['ID común'])
                for col in range(6,10):
                    h.write_blank(f,col,None,control)
                h.write_row(f,10,('Pendiente','Pendiente'),control)
                nav[r['ID común']]=(nombre,f+1)
            if filas:
                h.data_validation(1,5,len(filas),5,{'validate':'list','source':['Pendiente','Falta información','Trabajado','Revisado']})
                h.data_validation(1,10,len(filas),10,{'validate':'list','source':['Pendiente','Conforme','Observado','No aplica']})
                h.data_validation(1,11,len(filas),11,{'validate':'list','source':['Pendiente','Observado','Verificado']})
            resumen.write_url(i,0,f"internal:'{nombre}'!A1",fmt['link'],nombre)
            resumen.write_number(i,1,len(filas))
            resumen.write_formula(i,2,f'=COUNTIF(\'{nombre}\'!L2:L{len(filas)+1},"Verificado")',None,0)
            resumen.write_formula(i,3,f'=B{i+1}-C{i+1}',None,len(filas))
            resumen.write_formula(i,4,f'=IF(B{i+1}=0,0,C{i+1}/B{i+1})',fmt['pct'],0)
        ultima=len(EJES)+1
        resumen.write(ultima,0,'Total',fmt['total'])
        for c,l in enumerate('BCD',1):
            resumen.write_formula(ultima,c,f'=SUM({l}2:{l}{ultima})',fmt['total'],len(gestion) if c in (1,3) else 0)
        resumen.write_formula(ultima,4,f'=IF(B{ultima+1}=0,0,C{ultima+1}/B{ultima+1})',fmt['total_pct'],0)
        reglas=libro.add_worksheet('Reglas de negocio')
        reglas.write_row(0,0,('Regla','Condición','Acción','Tratamiento'),cab)
        reglas.set_column(0,0,15);reglas.set_column(1,1,65);reglas.set_column(2,2,58);reglas.set_column(3,3,26)
        reglas.freeze_panes(1,0);reglas.autofilter(0,0,len(REGLAS),3)
        for i,(k,(_,cond,clase,accion,_)) in enumerate(REGLAS.items(),1):
            reglas.write_row(i,0,(k,cond,accion,clase),texto)
            reglas.set_row(i,max(30,15*len(wrap(cond,width=60))+5))
        reglas.write(len(REGLAS)+2,0,'15 minutos: umbral de sensibilidad. La política de Mecanismos admite igualaciones sin un máximo temporal.')
    return nav
