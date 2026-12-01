"""Vista de ingeniería por inconsistencia y control de avance verificable."""

from collections import defaultdict
import json
import re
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
    '1': ('Barra','Paños consultados','Consulta realizada'), '2': ('Alimentador','Consulta realizada'),
    '3': ('Alimentador','Consulta realizada','Acción requerida'), '4': ('Barra','Consulta realizada'),
    '5': ('Punto suministro','Consulta realizada')}
LECTURA = {'AI':'hora de desconexión inicial','AJ':'disponibilidad de barra','AK':'normalización',
           'BO':'comentario de comunas','BP':'respaldo del mecanismo','BQ':'respaldo de generación',
           'BR':'comentario de alimentadores','BC':'comunas del cálculo','AD':'justificación de la Dx',
           'V':'normalización corregida','W':'mecanismo informado','Q':'disponibilidad informada'}
ACCIONES = {
    'MEC-01':'Incorporar respaldo de generación local','MEC-02':'Incorporar respaldo de traspaso',
    'MEC-03':'Aplicar normalización corregida','MEC-04':'Aplicar la normalización declarada en comentario',
    'MEC-05':'Igualar normalización a disponibilidad de barra',
    'MEC-06':'Conciliar disponibilidad de barra','MEC-07':'Revisar recuperación parcial',
    'MEC-08':'Conciliar episodios','MEC-09':'Conciliar atribución','MEC-10':'Adjudicar el grupo',
    'MEC-11':'Conciliar hora declarada','MEC-12':'Contrastar ratificación',
    'MEC-13':'Revisar propuesta','MEC-14':'Tratar grupo equivalente','MEC-15':'Obtener respaldo',
    'MEC-16':'Solicitar pronunciamiento','MEC-EXPL':'Aplicar normalización declarada para el consumo consultado',
    'MEC-INDEP':'Aplicar la acción independiente del cuestionamiento de disponibilidad',
    'MEC-SEG':'Verificar coincidencia de horas a un segundo',
    'MEC-BLOQUE':'Conciliar bloque y antecedentes de normalización'}


def lenguaje_negocio(texto):
    return re.sub(r'\b(?:'+'|'.join(LECTURA)+r')\b',lambda m:LECTURA[m[0]],texto)


def unir(elementos):
    return ' y '.join((', '.join(elementos[:-1]),elementos[-1])) if len(elementos)>1 else elementos[0]


def consulta_real(eje, campo, alcance, candidatas, nombres):
    if eje == '1':
        return 'Informar o justificar consumos ' + ('de los paños ' if len(nombres)>1 else 'del paño ') + unir(nombres) + '.'
    if eje == '2':
        if candidatas[0]['Subtipo'] == 'G3':
            return 'Informar afectación o justificar ausencia en ' + unir(alcance.split('; ')) + '.'
        return 'Informar el listado habitual de comunas abastecidas.'
    if eje == '3':
        return 'Respaldar la recuperación anterior a la disponibilidad de barra.'
    if eje == '4':
        return 'Informar o justificar ausencia de consumos afectados en la barra ' + campo + '.'
    return 'Informar la afectación del punto de suministro ' + campo + '.'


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
        def datos(i):
            rr = primer_renglon[i]
            hh = libros_datos[rr['oficio'], rr['archivo']][rr['hoja']]
            return hh, dict(hh['filas'])[int(rr['fila'])]
        o,fila = datos(qs[0])
        posicion={'1':1,'2':4 if o['tipo']=='G3' else 9,'3':8,'4':0,'5':24}[eje]
        campo=valor(fila,posicion)
        detalles=[r for i in qs for r in campos[i]]
        acciones = [x for x in detalles if eje!='3' and x.get('Acción independiente V5',True)]
        clase=tratamiento(candidatos,acciones)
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
        nombres = []
        if eje=='1':
            for q in qs:
                _, fila_q = datos(q)
                name = str(valor(fila_q,3) or '')
                m = re.search(r'(?:^|\s)([BCEQ]\d+)\s*$',name,re.I)
                nombres.append(m[1] if m else str(json.loads(consultas[q]['clave_consulta_al_corte'])[-1]))
            nombres = list(dict.fromkeys(nombres))
        consulta = consulta_real(eje,str(campo or ''),alcance,candidatos,nombres)
        clase_previa = clase
        bloqueo = ''
        if eje in ('1','2','3') and not asociaciones[d] and clase in ('Automático','Mixto'):
            bloqueo = 'Conciliar registros de cálculo antes de aplicar la corrección.'
            if eje=='3':
                alcance = bloqueo
            else:
                consulta += ' Conciliar registros de cálculo.'
            clase = MANUAL
        pendientes = sorted({q['Reserva de ejecución V5'] for q in candidatos
                             if q.get('Reserva de ejecución V5') and q['Respuesta']==AUTO})
        if pendientes:
            bloqueo = ' · '.join(pendientes)
            if clase=='Automático':
                clase = MANUAL
                if eje=='3':
                    alcance = 'Conciliar el alcance de cálculo y preservar los demás bloques'
                elif eje=='2' and 'Conciliar registros de cálculo' not in consulta:
                    consulta += ' Conciliar registros de cálculo.'
        if eje=='3' and reglas[0]=='MEC-INDEP':
            p = next((rr.get('Propuesta A3',{}) for rr in detalles if rr.get('Regla')=='MEC-INDEP'),{})
            if p:
                alcance = ('Incorporar respaldo solo del bloque consultado' if p['inferencia']=='respaldo'
                           else 'Aplicar normalización válida con ambas disponibilidades')
        if eje=='2' and 'COM-G1-RESERVA' in reglas:
            consulta += ' Conciliar identidad o listado recibido.'
        if eje=='2' and 'COM-ATR' in reglas:
            consulta += ' Conciliar titularidad del alimentador.'
        if eje in ('4','5') and 'SUF-CONCILIAR' in reglas:
            consulta += ' Conciliar identidad y evitar duplicar consumos.'
        if eje=='4' and 'SE-EXCLUSION' in reglas:
            consulta += ' Acreditar ausencia de afectación con los respaldos recibidos.'
        if eje=='1' and str(unidades[d]['empresa']).casefold()=='eepa' and clase=='Sin respuesta':
            clase = MANUAL
            bloqueo = 'Conciliar la planilla recibida con los paños consultados. Alcance por consulta sin acreditar.'
        links = list(dict.fromkeys((h,n) for q in qs for h,n in casos[q]))
        if bloqueo.startswith('Conciliar la planilla'):
            links.sort(key=lambda p:p[0]!='Respuestas fuera de formato')
        elif links:
            links.sort(key=lambda p:p[0]=='Respuestas fuera de formato')
        gestion.append({'DXI':d,'ID común':ids[d],'Eje código':eje,'Dx':unidades[d]['empresa'],'Campo':str(campo or ''),
                         'Alcance':alcance,'Consulta realizada':consulta,'Tratamiento':clase,
                         'Potencial previo a enlace':clase_previa,'Reserva de ejecución':bloqueo,'Estado':'Falta información' if clase==INSUF else 'Pendiente',
                         'DXQ':qs,'ID consultas':[ids[q] for q in qs],'Reglas':reglas,
                         'Localizadores formulario':links,
                         'Filas cálculo':sorted({r['fila verificada'] for r in asociaciones[d]}),
                         'Condiciones de cierre':{ids[q]:condicion(por_q[q],campos[q]) for q in qs}})
    return gestion


def escribir_gestion(destino, gestion, ambitos=(), ediciones=None):
    nav = {}
    with xlsxwriter.Workbook(destino, {'strings_to_formulas':False}) as libro:
        fmt = estilos(libro)
        cab = fmt['cab']
        cab_control = libro.add_format({'bold':True,'text_wrap':True,'bg_color':'#F8E8BF','font_color':'#4C3B17'})
        texto = libro.add_format({'text_wrap':True,'valign':'vcenter'})
        editable = libro.add_format({'text_wrap':True,'valign':'vcenter','bg_color':'#FFF8E6','locked':False})
        generado = libro.add_format({'text_wrap':True,'valign':'vcenter','bg_color':'#E6EEEA','locked':True})
        estado = libro.add_format({'text_wrap':True,'valign':'vcenter','locked':False})
        resumen = libro.add_worksheet('Resumen')
        resumen.write_row(0,0,('Eje','Casos','Verificados','Pendientes','% avance'),cab)
        resumen.set_column(0,0,28)
        resumen.set_column(1,4,14)
        resumen.freeze_panes(1,0)
        if ambitos:
            from .gestion_v821 import HOJA_AMBITOS, PADRES, escribir_ambitos
            primeros=escribir_ambitos(libro,ambitos,fmt,texto)
        valores,comentarios=ediciones or ({},{})
        for i,(eje,nombre) in enumerate(EJES.items(),1):
            filas = [r for r in gestion if r['Eje código']==eje]
            h = libro.add_worksheet(nombre)
            principales = ('ID común','Dx',*VISTAS[eje],'Tratamiento','Estado')
            inicio = len(principales)
            h.write_row(0,0,principales,cab)
            h.write_row(0,inicio,CONTROL,cab_control)
            h.set_row(0,32)
            anchos = dict(zip(principales,(15,21,37,41,44,20,19)))
            anchos.update({'Consulta realizada':57,'Paños consultados':23,'Acción requerida':49,
                           'Tratamiento':17,'Estado':19})
            for c,columna in enumerate(principales):
                h.set_column(c,c,anchos[columna])
            h.set_column(inicio,inicio+len(CONTROL)-1,22,None,{'level':1})
            h.freeze_panes(1,2)
            ultimo=inicio+len(CONTROL)-1
            if ambitos and eje=='1':
                h.write_row(0,ultimo+1,('Ámbito automático','Ámbito manual o pendiente'),cab)
                h.set_column(ultimo+1,ultimo+2,27)
                ultimo+=2
            h.autofilter(0,0,len(filas),ultimo)
            for f,r in enumerate(filas,1):
                consulta = r['Consulta realizada']
                campos = {'1': (r['Alcance'],consulta),'3':(consulta,r['Alcance'])}.get(eje,(consulta,))
                dato = [r['ID común'],r['Dx'],r['Campo'],*campos,r['Tratamiento']]
                h.write_row(f,0,dato,texto)
                h.write(f,inicio-1,r['Estado'],estado)
                h.set_row(f,max(23,14*max((len(wrap(str(v),width=46)) for v in campos),default=1)+6))
                if r['Localizadores formulario']:
                    hoja,n = r['Localizadores formulario'][0]
                    h.write_url(f,0,f"external:{CONSOLIDADO}#'{hoja}'!A{n}",fmt['link'],r['ID común'])
                if r['Reserva de ejecución']:
                    h.write_comment(f,inicio-2,r['Reserva de ejecución'])
                h.write_blank(f,inicio,None,generado)
                for col in range(inicio+1,inicio+4):
                    h.write_blank(f,col,None,editable)
                h.write(f,inicio+4,'Pendiente',editable)
                h.write(f,inicio+5,'Pendiente',generado)
                id_=r['ID común']
                if ambitos and eje=='1' and id_ in PADRES:
                    for j,sufijo in enumerate(('-A','-M')):
                        etiqueta=id_+sufijo
                        h.write_url(f,ultimo-1+j,f"internal:'{HOJA_AMBITOS}'!A{primeros[etiqueta]}",fmt['link'],etiqueta)
                for col,cabecera in enumerate((*principales,*CONTROL)):
                    clave=(id_,cabecera)
                    if clave in valores:
                        formato=estado if cabecera=='Estado' else generado if col in (inicio,inicio+5) else editable
                        h.write(f,col,valores[clave],formato)
                    if clave in comentarios:
                        dato=comentarios[clave]
                        h.write_comment(f,col,dato['texto'],{'author':dato['autor'] or 'Revisión'})
                nav[id_] = (nombre,f+1)
            if filas:
                h.data_validation(1,inicio-1,len(filas),inicio-1,
                                  {'validate':'list','source':['Pendiente','Falta información','Trabajado','Revisado']})
                h.data_validation(1,inicio+4,len(filas),inicio+4,
                                  {'validate':'list','source':['Pendiente','Conforme','Observado','No aplica']})
            h.protect('', {'autofilter':True,'sort':True})
            resumen.write_url(i,0,f"internal:'{nombre}'!A1",fmt['link'],nombre)
            resumen.write_number(i,1,len(filas))
            resumen.write_number(i,2,0)
            resumen.write_formula(i,3,f'=B{i+1}-C{i+1}',None,len(filas))
            resumen.write_formula(i,4,f'=IF(B{i+1}=0,0,C{i+1}/B{i+1})',fmt['pct'],0)
        ultima = len(EJES)+1
        resumen.write(ultima,0,'Total',fmt['total'])
        for c,l in enumerate('BCD',1):
            resumen.write_formula(ultima,c,f'=SUM({l}2:{l}{ultima})',fmt['total'],len(gestion) if c in (1,3) else 0)
        resumen.write_formula(ultima,4,f'=IF(B{ultima+1}=0,0,C{ultima+1}/B{ultima+1})',fmt['total_pct'],0)
        resumen.write(ultima+2,0,'Cierres según auditoría independiente. V4 registra el corte inicial.')
        resumen.protect()
        reglas = libro.add_worksheet('Reglas de negocio')
        reglas.write_row(0,0,('Regla','Condición','Acción','Tratamiento'),cab)
        for c,a in enumerate((16,68,61,26)):
            reglas.set_column(c,c,a)
        reglas.freeze_panes(1,0)
        reglas.autofilter(0,0,len(REGLAS),3)
        for i,(k,(_,cond,clase,accion,_)) in enumerate(REGLAS.items(),1):
            cond, accion = lenguaje_negocio(cond), lenguaje_negocio(accion)
            reglas.write_row(i,0,(k,cond,accion,clase),texto)
            reglas.set_row(i,max(30,15*max(len(wrap(cond,width=60)),len(wrap(accion,width=53)))+5))
        reglas.write(len(REGLAS)+2,0,'15 minutos es un umbral de sensibilidad. La política de Mecanismos admite igualaciones sin un máximo temporal.')
    return nav
