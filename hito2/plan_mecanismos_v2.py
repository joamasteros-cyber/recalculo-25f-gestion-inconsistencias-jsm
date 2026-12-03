"""Cotejo territorial y mapa físico ME sobre el expediente congelado de V1."""

from collections import defaultdict
import re

from hito1.diagnostico import normalizar
from .mecanismos import neutro
from .plan_mecanismos import REFERENCIA, digest

VERSION = 'H2.2-25F-ME-2'
INCIDENCIAS = {
    'B10120002451':('20:53',), 'B17600002451':('22:11',),
    'B22440002451':('06:35',), 'B22950002451':('22:00',),
    'B13390002451':('18:54',), 'B18340002451':('16:46','20:25','01:13'),
    'B18350002451':('16:39','17:32','22:37','22:56'),
    'B32610002451':('22:12',), 'B15890002451':('16:56',), 'B34250002451':('20:51',),
}


def alcance_material(r):
    """El ámbito es auxiliar. CLAVE y el identificador de bloque de V1 se conservan."""
    return {k:r.get(c) for k,c in (('consumo','E'),('paño','D'),('barra','G'),('coordinado','H'),
                                  ('tipo','I'),('cliente','J'),('comuna','Z'),
                                  ('evento','C'),('inicio','U'),('disponibilidad','V'),('normalización original','W'))}


def cotejar_cláusula(cláusula, clave, base, evidencia_horaria, decisiones):
    scope=cláusula['alcance buscado']
    portadores=cláusula['portadores']
    ref={c:alcance_material(base[c]) for c in scope}
    comunas={base[c]['Z'] for c in scope}
    soporte={}
    for c in cláusula['resueltos']:
        ids=cláusula['certificados'][c]
        pruebas=[q for q in decisiones[c] if q['ID consulta'] in ids and q['preparación']=='Preparada']
        if not pruebas or {q['ID consulta'] for q in pruebas}!=set(ids):
            raise ValueError(f'Certificado sin decisión propia {c} {clave}')
        w=evidencia_horaria.get((c,'W'))
        if w:
            soporte[c]={'efecto':'W almacenada de V1 cotejada','W':w['posterior'],'consultas':ids}
        elif any(q['dictamen']['mecanismo'] for q in pruebas):
            acciones=evidencia_horaria.get((c,'AM'))
            if not acciones or not all(q['dictamen']['mecanismo'] in acciones['posterior']['literal']
                                       for q in pruebas if q['dictamen']['mecanismo']):
                raise ValueError(f'Certificado de mecanismo sin respaldo material {c} {clave}')
            soporte[c]={'efecto':'Mecanismo propio cotejado en AM de V1','consultas':ids}
        else:
            raise ValueError(f'Certificado sin W ni mecanismo {c} {clave}')
    reserva=cláusula['reserva']
    normal=normalizar(cláusula['literal'])
    if len(comunas)>1 and not cláusula['observación pendiente'] and re.search(r'generacion|traspaso',normal):
        reserva='Delimitar la comuna y el consumidor respaldados en el registro del episodio. Se conserva el antecedente histórico.'
    elif len(comunas)>1 and not reserva and not soporte:
        reserva='Identificar en qué comunas y consumos sigue pendiente el pronunciamiento de este antecedente compartido.'
    motivo=('Cobertura parcial. Se acreditan sólo los C25 con efecto propio y se conserva el resto.'
            if soporte and set(soporte)!=set(scope) else 'Cobertura completa con efecto propio por C25.'
            if soporte else 'Se conserva el literal y su procedencia como antecedente histórico.')
    return {**cláusula,'reserva V1':cláusula['reserva'],'reserva':reserva,
            'portadores por ámbito':{c:alcance_material(base[c]) for c in portadores},
            'referentes candidatos':ref,'alcance de resolución acreditado':soporte,
            'comunas candidatas':sorted(comunas,key=str),'referencias temporales':[' '.join(m.groups()) for m in REFERENCIA.finditer(cláusula['literal'])],
            'fuente':'AM original de H2.1. Para la resolución se acreditan los certificados propios cotejados.',
            'fundamento':motivo}


def revisar(v1, base, vigente, decisiones, efectos, auditoría):
    por_c=defaultdict(list)
    for q in sorted(decisiones,key=lambda x:(x['ID consulta'],x['C25'] or '')):
        if q['C25'] and q not in por_c[q['C25']]:
            por_c[q['C25']].append(q)
    por_clave={}
    mapa={}
    multi={x['id']:x for x in auditoría['multicomuna']}
    revisión_multi={}
    coexistencias=[]
    incidencias=[]
    for clave,conjunto in sorted(v1.items()):
        cláusulas=[cotejar_cláusula(l,clave,base,efectos,por_c) for l in conjunto['inventario']]
        for co in auditoría['coexistencias_sin_reserva']:
            if co['CLAVE']!=clave:
                continue
            match=[l for l in cláusulas if l['literal'] in (co['obs'],co['mecanismo'])
                   and set(l['alcance buscado'])==set(co['C25 comunes'])]
            if len(match)!=2 or any(l['resueltos'] for l in match):
                raise ValueError(f'Coexistencia divergente: {clave}')
            tarea='Cotejar los registros de maniobra por comuna y cliente. Determinar a qué alcance se refiere cada literal.'
            for l in match:
                l['reserva']=tarea
                l['coexistencia']=True
            coexistencias.append({'CLAVE':clave,'cláusulas':[l['id'] for l in match],'tarea':tarea})
        texto=conjunto['texto']
        for l in cláusulas:
            if l['id'] in multi:
                if sorted(l['alcance buscado'])!=sorted(multi[l['id']]['C25']):
                    raise ValueError(f'Divergencia con el censo independiente: {l["id"]}')
                revisión_multi[l['id']]={'CLAVE':clave,'C25':l['alcance buscado'],
                     'comunas':l['comunas candidatas'],'reserva':l['reserva'],'fundamento':l['fundamento'],
                     'acreditados':sorted(l['alcance de resolución acreditado'])}
            if l['reserva'] and not l['reserva V1'] and set(l['alcance buscado'])-set(l['resueltos']):
                sujetos=sorted(set(l['alcance buscado'])-set(l['resueltos']))
                previo=f'Antecedente de cálculo ({", ".join(sujetos)}) — {l["literal"]}'
                ámbitos=', '.join(f'{c} {base[c]["Z"]}' for c in sujetos)
                nuevo=f'Antecedentes con alcance por conciliar ({ámbitos}) — {l["literal"]}'
                texto=texto.replace(previo,nuevo,1)
        for hora in INCIDENCIAS.get(clave,()):
            menciones=[l for l in cláusulas if l['reserva'] and any(ref.split()[1][:5]==hora
                        for ref in l['referencias temporales'])]
            if not menciones:
                raise ValueError(f'Incidencia sin expediente de atribución: {clave} {hora}')
            incidencias.append({'CLAVE':clave,'hora de referencia':hora,'cláusulas':[l['id'] for l in menciones],
                                 'portadores':sorted({c for l in menciones for c in l['portadores']}),
                                 'tareas':sorted({l['reserva'] for l in menciones})})
        presentes={c for c in conjunto['destinos'] if (c,'AM') in efectos}
        for c,criterio in sorted(conjunto['destinos'].items()):
            old=vigente[c].get('AM')
            literal=base[c].get('AM')
            relacionadas=[l for l in cláusulas if c in l['portadores'] or c in l['alcance buscado']]
            retiros=[l for l in relacionadas if c in l['portadores'] and l['resueltos']]
            reservas=[l for l in relacionadas if l['reserva'] and c not in l['resueltos']]
            preparación=[{'consulta':q['ID consulta'],'preparación':q['preparación']} for q in por_c[c]]
            proposed=old
            if c in presentes or retiros and presentes:
                estado='Réplica pertinente' if c not in presentes or criterio=='Réplica de cohorte cotejada' else 'Efecto propio acreditado'
                causa=('El C25 contiene la copia original de una cláusula con resolución acreditada por C25.'
                       if retiros else 'Se conserva el destino acreditado por su efecto propio o la copia cotejada en V1.')
                proposed=texto
            elif reservas:
                estado='Reserva localizada'
                causa=' '.join(dict.fromkeys(l['reserva'] for l in reservas))
            elif neutro(literal):
                estado='Conservación justificada'
                causa=(f'El literal de {base[c]["E"]} ({base[c]["I"]}, {base[c]["Z"]}) no contiene una cláusula material '
                       'que retirar. La CLAVE compartida no habilita una réplica en ese consumo.')
            else:
                estado='Conservación justificada'
                tiempos=sorted({ref for l in relacionadas for ref in l['referencias temporales']})
                referencias=' Referencias del literal: '+', '.join(tiempos)+'.' if tiempos else ''
                propia=' Se mantiene la corrección W independiente de V1.' if (c,'W') in efectos else ''
                causa=(f'El literal de {base[c]["E"]} ({base[c]["I"]}, {base[c]["Z"]}) conserva sus cláusulas. '
                       'El cotejo no encontró una copia portadora de una cláusula resuelta para retirar.'
                       +referencias+propia)
            if len(proposed or '')>32767:
                estado='Reserva localizada'
                causa='El texto conjunto requiere un canal de materialización que respete el límite de Excel.'
                proposed=old
            mapa[c]={'CLAVE':clave,'C25':c,'ámbito':alcance_material(base[c]),'consulta propia':preparación,
                    'criterio V1':criterio,'destino V2':estado,'fundamento':causa,
                    'original H2.1':literal,'AM V1':old,'AM V2':proposed,'lógico V1':conjunto['texto'],'lógico V2':texto,
                    'cláusulas relacionadas':[l['id'] for l in relacionadas],
                    'cláusulas resueltas portadas':[l['id'] for l in retiros],
                    'reservas':[{'id':l['id'],'tarea':l['reserva']} for l in reservas],
                    'transición':'Conservación' if proposed==old else 'Actualización V2',
                    'escritura acumulada prevista':proposed!=literal}
        registro={**conjunto,'versión':VERSION,'huella composición V1':conjunto['huella'],
                  'inventario':cláusulas,'texto':texto,'destinos':{c:mapa[c]['destino V2'] for c in conjunto['destinos']}}
        registro.pop('huella')
        registro['huella']=digest(registro)
        por_clave[clave]=registro
    if len(revisión_multi)!=82 or len(incidencias)!=15 or len(coexistencias)!=5 or len(mapa)!=2256:
        raise ValueError('La revisión no cubre todos los alcances auditados')
    return por_clave,mapa,{'multicomuna':revisión_multi,'incidencias históricas':incidencias,'coexistencias':coexistencias}
