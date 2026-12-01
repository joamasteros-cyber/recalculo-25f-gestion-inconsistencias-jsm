"""Mínimos condicionales y recuperación auditable de antecedentes internos."""

from collections import defaultdict
import json
import re

from .comunas_v5 import campo, localizar
from .diagnostico import AUTO, INSUF, MANUAL, PENDIENTE, fecha, normalizar, numero, sustantivo
from .mecanismos_v5 import al_segundo, c25


def ficha_consumo(r):
    return {'barra':r[18],'paño':r[15],'paño nombre':r[16],'alimentador':r[17],
            'Dx':r[20],'cliente':r[23],'nombre cliente':r[24],'comuna':r[54],
            'desconexión':r[34],'disponibilidad':r[35],'normalización':r[36],
            'potencia medidor':r[25],'pérdida':r[28],'ID medidor':r[71],'clave medidor':r[72]}


def id_num(x):
    a=numero(x)
    return str(int(a)) if a is not None and a.is_integer() else ''


def condiciones_v5(por_q, consultas, registros, filas_evento, notas, ids, padres, previas):
    por_barra = defaultdict(list)
    por_cliente = defaultdict(list)
    for n,b in filas_evento.items():
        por_barra[str(b[20]),str(b[18])].append((n,b))
        if b[22]=='LD':
            por_cliente[str(b[20]),str(b[23])].append((n,b))
    notas_por_q=defaultdict(list)
    for nota in notas:
        for q in nota['consultas']:
            notas_por_q[q].append(nota)
    salidas=[]
    minimos=[]
    for q,m in sorted(por_q.items()):
        eje=m['Número eje']
        if eje not in ('1','4','5'):
            continue
        h=consultas[q]
        dx=h['id_distribuidora']
        rs=registros[q]
        uids=sorted(ids[d] for d in padres[q])
        branches=[]
        notas_q=notas_por_q[q]
        prev=previas[q]
        updated=False
        for r in rs:
            clase=r['Clase']
            if clase==PENDIENTE:
                continue
            barra=id_num(campo(r,'id barra'))
            pano=id_num(campo(r,'id pano'))
            cliente=id_num(campo(r,'id cliente libre'))
            persona=campo(r,'cliente libre dx')
            punto=id_num(campo(r,'id punto de suministro'))
            alimento=campo(r,'alimentador') or campo(r,'nombre alimentador')
            pérdida=campo(r,'perdida de consumo')
            comuna=campo(r,'comunas afectadas')
            desconexion=al_segundo(campo(r,'hora de desconexion'))
            normalizacion=al_segundo(campo(r,'hora de normalizacion'))
            disponible=al_segundo(campo(r,'fecha y hora disponibilidad de la barra'))
            lugar=campo(r,'pano')
            campos_faltantes=list(r.get('Brechas',()))
            comprobados=[]
            propuesta=''
            if r['Afectación real'] or campos_faltantes:
                por_rut=por_cliente[dx,cliente] if cliente else []
                base_barra=por_barra[dx,barra] if barra else []
                def episodio(b):
                    return (desconexion is not None and normalizacion is not None
                            and al_segundo(b[34])==desconexion and al_segundo(b[36])==normalizacion)
                mismo_cliente=[(n,b) for n,b in por_rut if episodio(b)]
                mismo_pano=[(n,b) for n,b in base_barra if pano and str(b[15])==pano]
                mismo_nombre=[(n,b) for n,b in base_barra if alimento and normalizar(b[17])==normalizar(alimento)]
                comprobados=[{'C25':c25(n),**ficha_consumo(b)} for n,b in
                              dict(mismo_cliente+mismo_pano+mismo_nombre).items()]
                if (eje=='4' and r['Tipo cliente']=='LD' and campos_faltantes==['Pérdida de consumo']
                        and normalizar(pérdida)=='no aplica' and punto and
                        any(al_segundo(b[35])==disponible and normalizar(b[28])=='no aplica'
                            and normalizar(b[17]) in normalizar(alimento) for _,b in mismo_cliente)
                        and any('aguas abajo' in normalizar(n.get('cita','')) for n in notas_q)):
                    propuesta=('Conciliar subalimentador, medidores y punto de suministro con el mismo RUT y episodio. '
                               'Evitar duplicación. La potencia del medidor permanece distinta de la pérdida informada.')
                elif (eje=='5' and campos_faltantes==['ID paño'] and not pano and punto
                        and len({b[15] for n,b in mismo_nombre if episodio(b)})==1):
                    propuesta=('Homologar el paño declarado con la instalación candidata y comprobar suministro y episodio. '
                               'Los registros encontrados acreditan la ficha eléctrica como candidata, no el punto informado.')
                elif (eje=='1' and r['Tipo cliente']=='LD' and campos_faltantes and numero(pérdida)==0
                      and comuna and re.fullmatch(r'comuna [a-d]',normalizar(comuna)) and not punto
                      and cliente and persona and desconexion and normalizacion):
                    propuesta=('Conciliar si el cliente fue efectivamente afectado. Hay cliente y horas, pero pérdida cero y comuna '
                               'de plantilla. Conservar la rama RE acreditada; la suficiencia LD depende de confirmar afectación.')
                if propuesta:
                    r['Clase']=MANUAL
                    r['Acción']=propuesta
                    r['Brechas']=[]
                    r['Regla']='SUF-CONCILIAR'
                    r['Alertas']=sorted(set(r['Alertas'])|{'Antecedente interno o condición de afectación por conciliar'})
                    updated=True
                for faltante in campos_faltantes:
                    dominios={'Comuna real':comuna,'ID punto de suministro':campo(r,'id punto de suministro'),
                              'ID paño':campo(r,'id pano'),'Pérdida de consumo':pérdida,
                              'Cpph':campo(r,'cpph equivalente'),'Segmento de transmisión zonal':campo(r,'sistema de tx zonal')}
                    minimos.append({'DXQ':q,'ID consulta':ids[q],'IDs común':uids,'rama':r['Tipo cliente'],
                                     'registro':r['Registro'],'fuente':localizar(r),'campo':faltante,'valor literal':dominios.get(faltante),
                                     'V4':clase,'V5':r['Clase'],'vigente en R6':not bool(propuesta),
                                     'aplicabilidad':'Condicionada a conciliación' if propuesta else
                                     'Indispensable para el consumo efectivamente informado',
                                     'candidatos internos':comprobados,'acción':propuesta or
                                     'Recuperar el mínimo sin imputar por nombre, proximidad o coincidencia parcial'})
            if propuesta or campos_faltantes or prev['Respuesta']==INSUF or eje=='4':
                branches.append({'fuente':localizar(r),'rama':r['Tipo cliente'],'clase V4':clase,'clase V5':r['Clase'],
                                 'valor Pérdida':pérdida,'punto de suministro':punto,'barra respuesta':barra,
                                 'paño respuesta':lugar,'fecha inicio':desconexion,'disponibilidad':disponible,
                                 'normalización':normalizacion,'llaves y antecedentes':comprobados,
                                 'brechas vigentes':r['Brechas'],'acción':r['Acción']})
        buenas=[r for r in rs if r['Clase']!=PENDIENTE]
        clases={r['Clase'] for r in buenas}
        incorporacion=any(r['Afectación real'] and r['Clase'] in (MANUAL,INSUF) for r in buenas)
        if incorporacion:
            for r in buenas:
                if r['Clase']==AUTO and not r['Afectación real']:
                    r['Acción independiente V5']=False
                    if eje=='4':
                        r['Acción']='Conservar respaldo documental de la rama sin afectación'
        if (eje=='4' and clases=={AUTO} and {r['Tipo cliente'] for r in buenas}=={'RE','LD'}
                and not incorporacion and any('transferencias documentadas' in normalizar(a['alerta'])
                    and 'no se registraron consumos' in normalizar(a.get('cita','')) for a in notas_q)):
            m.update(Respuesta=AUTO,Reglas=['SE-EXCLUSION'],**{'Motivo V5':'Ambas ramas acreditan ausencia; carta ratificatoria'})
            updated=True
        elif updated and INSUF not in clases:
            m.update(Respuesta=MANUAL,Reglas=['SUF-CONCILIAR'],
                     **{'Motivo V5':'Conciliar la rama con antecedentes internos sin perder acciones aprovechables'})
        if updated:
            vigentes={f for r in buenas for f in r.get('Brechas',())}
            m['Alertas']=sorted({a for a in m['Alertas'] if not a.startswith('Falta o invalidez: ')
                                  or a.removeprefix('Falta o invalidez: ') in vigentes}
                                 |{a for r in buenas for a in r['Alertas'] if 'por conciliar' in a})
        if branches:
            salidas.append({'DXQ':q,'IDs común':uids,'ID consulta':ids[q],'previa':prev['Respuesta'],'V5':m['Respuesta'],
                            'reglas':m['Reglas'],'ramas':branches,
                            'documentos':[f"{n['archivo']}, p. {n['pagina']}" for n in notas_q]})
    return {'suficiencia':salidas,'mínimos':minimos}
