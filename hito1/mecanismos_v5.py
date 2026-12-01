"""Diagnóstico de Mecanismos y autorización selectiva sobre la base de referencia."""

from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re

from .comunas_v5 import campo
from .diagnostico import AUTO, MANUAL, PENDIENTE, fecha, normalizar, sustantivo
from .reglas_v2 import BARRA, LOCAL, TRASPASO, firma_accion, hora_literal

CAMPOS = {'AI':34,'AJ':35,'AK':36,'BA':52,'BC':54,'BO':66,'BP':67,'BQ':68,'BR':69}
HORA = r'(?<!\d)(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?!\d)'
MENCION_AJ = re.compile(r'disponibi+lidad de (?:la )?barra|disponibi+lidad de la barra de mt|'
                       r'modificar columna q|normalizacion de la barra|barra (?:estaba )?disponible|barra sur de talca')
NORMALIZA = re.compile(r'corrig[ea] (?:el )?horario|horario de recuperacion (?:corresponde|alim)|'
                       r'fecha y hora de normalizacion (?:de )?(?:consumo|del consumo)|'
                       r'horario recuperacion de|normalizacion corregida')
BLOQUE = re.compile(r'asociado al bloque\s+(\d{2}[-/]\d{2}[-/]\d{4})\s+(\d{1,2}:\d{2}(?::\d{2})?)',re.I)
PEND = 'no se pronuncia respecto al mecanismo'
CAMBIOS_POSIBLES = {'AK','BP','BQ'}
ATRIBUCION = re.compile(r'id[ _]?(?:barra|pano)\s*[:=]\s*(\d+)',re.I)


def al_segundo(dato):
    d=fecha(dato)
    if d:
        return (d+timedelta(microseconds=500000)).replace(microsecond=0)
    if isinstance(dato,bool):
        return None
    try:
        numero=Decimal(str(dato))
        if numero.is_finite() and 60<numero<2958465:
            segundos=(numero*86400).to_integral_value(rounding=ROUND_HALF_UP)
            return datetime(1899,12,30)+timedelta(seconds=int(segundos))
    except (InvalidOperation,OverflowError,ValueError,TypeError):
        pass
    return None


def ficha_electrica(row):
    return tuple(row[i] for i in (5,14,20,12,18,15,17,34,35))


def c25(n):
    return f'C25-{n:04d}'


def misma_fecha_literal(texto, ai, aj):
    if not ai or not aj:
        return None
    if ai.date()!=aj.date() and not re.search(r'\d{1,2}[-/]\d{1,2}[-/]20\d\d', texto):
        return None
    return al_segundo(hora_literal(texto,ai,aj))


def propuesta_respuesta(r, estado_base):
    p=r['Propuesta A3'].copy()
    ai, aj, ak=(al_segundo(estado_base[CAMPOS[k]]) for k in ('AI','AJ','AK'))
    if not all((ai,aj,ak)):
        return p
    literal=p['Comentario literal']
    txt=normalizar(literal)
    mecanismo=normalizar(p['W literal'])
    vv=al_segundo(p['V literal'])
    q_rec=al_segundo(campo(r,'fecha y hora disponibilidad barra'))
    q_orig=al_segundo(campo(r,'fecha y hora disponibilidad barra',1))
    menciona=bool(MENCION_AJ.search(txt))
    h_texto=misma_fecha_literal(literal,ai,aj)
    q_prop=q_rec if q_rec and q_orig and q_rec!=q_orig else h_texto if menciona else None
    disputa=bool(p['regla']=='MEC-06' or (q_prop and q_prop!=aj))
    p.update({'Disponibilidad informada':q_prop if disputa else None, 'Disponibilidad cuestionada':disputa})
    v_ambiguo=bool(menciona and len(set(re.findall(HORA,literal)))>1)
    if disputa and (v_ambiguo or q_prop is None or not ai<=q_prop):
        return p
    if disputa and q_rec and q_orig and q_rec!=q_orig and menciona and h_texto and h_texto!=q_rec:
        return p

    def asignar(regla, accion, destino=None, inferencia=''):
        return {**p,'regla':regla,'clase':AUTO,'acción':accion,'inferencia':inferencia,'propuesta':destino,'faltas':[],
                'Rectificación minutos':abs((destino-ak).total_seconds())/60 if destino else None}

    califica_respaldo=(mecanismo in (LOCAL,TRASPASO) and 'Selector fuera del catálogo original' not in r['Alertas']
        and (mecanismo!=LOCAL or r['Tipo cliente']!='LD' or normalizar(p['X literal']) in (
            'generacion local distribuidora','generacion local cliente libre','generacion local tercero')))
    if disputa and p['regla'] in ('MEC-06','MEC-03','MEC-11','MEC-13'):
        if vv and vv>=max(ai,aj,q_prop) and not (califica_respaldo and vv<ak):
            return asignar('MEC-INDEP','Proponer normalización explícita consistente con ambas disponibilidades',vv,'explícita')
        if califica_respaldo and ai<=ak<min(aj,q_prop) and not vv:
            return asignar('MEC-INDEP','Proponer respaldo del mecanismo sin modificar disponibilidad ni normalización',ak,'respaldo')
        return {**p,'clase':MANUAL,'regla':'MEC-06','acción':'Conciliar disponibilidad, episodio y alcance'}
    if p['regla'] in ('MEC-11','MEC-04') and not menciona and NORMALIZA.search(txt) and mecanismo not in (LOCAL,TRASPASO):
        if h_texto and h_texto>=max(ai,aj) and (not vv or vv==h_texto):
            return asignar('MEC-EXPL','Proponer normalización explícita del comentario',h_texto,'explícita')
    if p['regla']=='MEC-13' and ak==aj and not vv and mecanismo in (BARRA,'no aplica','') and not disputa:
        if all(normalizar(estado_base[CAMPOS[k]]) in ('no aplica','') for k in ('BP','BQ')):
            return asignar('MEC-SEG','Verificar igualdad a precisión de un segundo, sin escritura',ak,'verificación')
    if p['regla']=='MEC-07' and vv and vv>=max(ai,aj) and not disputa and mecanismo not in (LOCAL,TRASPASO):
        comuna=normalizar(estado_base[54])
        negativo=f'los consumos de la comuna de {comuna} no contaron con generacion local ni traspaso'
        if comuna and negativo in txt and re.search('parcial de .* comuna de (?!'+re.escape(comuna)+r'\b)\w+',txt):
            return asignar('MEC-EXPL','Proponer normalización de la comuna consultada; preservar recuperación parcial ajena',vv,'explícita')
    return p


def partes_bloque(literal, horas):
    if not literal:
        return []
    indices=list(re.finditer(r'(?<!\S)\d+[-.)]\s+',literal))
    if not indices:
        return []
    partes=[]
    for i,ini in enumerate(indices):
        fin=indices[i+1].start() if i+1<len(indices) else len(literal)
        segmento=literal[ini.start():fin]
        m=BLOQUE.search(segmento)
        candidatos=set()
        if m:
            fmt='%d-%m-%Y %H:%M:%S' if m[2].count(':')==2 else '%d-%m-%Y %H:%M'
            try:
                objetivo=datetime.strptime(f'{m[1].replace("/","-")} {m[2]}',fmt)
                candidatos={h for h in horas if (h if m[2].count(':')==2 else h.replace(second=0))==objetivo}
            except ValueError:
                pass
        partes.append({'inicio':ini.start(),'fin':fin,'literal':segmento,
                       'horas':sorted(candidatos),'pendiente':PEND in normalizar(segmento)})
    return partes


SOLICITUD_EMITIDA = re.compile(
    r'para la normalización del (\d{2}-\d{2}-\d{4} \d{2}:\d{2}:\d{2}) en (.+?), '
    r'falta identificar el mecanismo de recuperación\. se solicita a la distribuidora informar el mecanismo '
    r'aplicable a estos consumos\.',re.I)


def comentario_comparable(texto, contexto):
    """Retira del cotejo sólo anexos emitidos, con ficha y hora acreditadas en la base."""
    texto=re.sub(r'^Comentario CEN:\s*','',texto.strip(),flags=re.I)
    prefijos=list(re.finditer(r'(?<!\S)\d+[-.)]\s+',texto))
    if not prefijos:
        return normalizar(texto)
    esperado={(al_segundo(r[36]),normalizar(r[17])) for r in contexto}
    partes=[texto[:prefijos[0].start()]]
    for i,m in enumerate(prefijos):
        final=prefijos[i+1].start() if i+1<len(prefijos) else len(texto)
        s=texto[m.end():final].strip()
        a=SOLICITUD_EMITIDA.fullmatch(s)
        if a and (fecha(a[1]),normalizar(a[2])) in esperado:
            continue
        partes.append(s)
    return normalizar(' '.join(partes))


def plan_fila(row, p, contexto):
    bp,bq=(row[CAMPOS[k]] for k in ('BP','BQ'))
    destino=al_segundo(p.get('propuesta'))
    ak=al_segundo(row[36])
    aj=al_segundo(row[35])
    ai=al_segundo(row[34])
    if p['inferencia']=='verificación':
        return {},'' if ak==aj and normalizar(bp) in ('','no aplica') and normalizar(bq) in ('','no aplica') else 'Igualdad no verificable'
    if not all((ak,aj,ai,destino)) or destino<ai or (p['inferencia']!='respaldo' and destino<aj):
        return {},'Falta estado temporal acreditado o la propuesta deja una normalización anticipada'
    horas={al_segundo(f[36]) for f in contexto if al_segundo(f[36])}
    accion_respaldo=p['inferencia']=='respaldo'
    cambios={} if accion_respaldo else {'AK':destino}
    detalle_origen = p['X literal']
    respaldo = (str(detalle_origen) if sustantivo(detalle_origen) and normalizar(detalle_origen).startswith(LOCAL)
                else str(p['W literal'] or ''))
    detalle = p['Comentario literal']
    if accion_respaldo and (normalizar(p['W literal']) not in (LOCAL,TRASPASO) or not respaldo):
        return {},'Mecanismo estructurado sin respaldo trazable'
    if not isinstance(bp,(str,type(None))) or not isinstance(bq,(str,type(None))):
        return {},'Tipo inesperado en comentario histórico'
    partes=partes_bloque(bp,horas)
    if partes:
        objetivos=[a for a in partes if ak in a['horas']]
        if any(len(a['horas'])!=1 for a in partes) or len(objetivos)>1:
            return {},'El comentario contiene cláusulas cuya hora no distingue una correspondencia'
        if objetivos:
            a=objetivos[0]
            if not a['pendiente']:
                return {},'El bloque consultado ya tiene un respaldo histórico'
            inicio,fin=a['inicio'],a['fin']
            if accion_respaldo:
                reemplazo=f'{respaldo}: asociado al bloque {ak:%d-%m-%Y %H:%M:%S}.'
                etiqueta=re.match(r'\d+[-.)]\s+',a['literal'])[0]
                cambios['BP']=bp[:inicio]+etiqueta+reemplazo+(' ' if fin<len(bp) else '')+bp[fin:]
            else:
                restante=bp[:inicio]+bp[fin:]
                cambios['BP']=restante.strip() if len(partes)>1 else 'NO APLICA'
        elif accion_respaldo:
            cambios['BP']=bp.rstrip()+f' {len(partes)+1}- {respaldo}: asociado al bloque {ak:%d-%m-%Y %H:%M:%S}.'
    elif BLOQUE.search(bp or '') or (normalizar(bp) not in ('','no aplica') and PEND not in normalizar(bp)):
        return {},'Comentario no segmentable o respaldo histórico válido que podría afectarse'
    else:
        if accion_respaldo:
            cambios['BP']=respaldo
        elif PEND in normalizar(bp):
            cambios['BP']='NO APLICA'
    if accion_respaldo and sustantivo(detalle) and not MENCION_AJ.search(normalizar(detalle)):
        if normalizar(bq) in ('','no aplica'):
            cambios['BQ']=detalle
        elif detalle not in bq:
            return {},'Comentario adicional vigente requiere conciliación antes de agregar respaldo'
    return cambios,''


def preflight(antes, despues, autorizadas):
    """Contrasta snapshots en memoria. Sólo admite cambios exactamente previstos y acotados."""
    if set(antes)!=set(despues) or not set(autorizadas)<=set(antes):
        return False
    for n,original in antes.items():
        candidato=despues[n]
        cambios=autorizadas.get(n,{})
        if not set(cambios)<=CAMBIOS_POSIBLES or set(original)!=set(candidato) or not set(cambios)<=set(original):
            return False
        if any(candidato[k]!=cambios.get(k,v) for k,v in original.items()):
            return False
    return True


def actualizar(q, p, reserva=''):
    q['Respuesta']=p['clase']
    q['Reglas']=[p['regla']]
    q['Motivo V5']=reserva or p['acción']
    q['Modo de consolidación']='Automática' if p['clase']==AUTO else 'Manual'
    if reserva:
        q['Alertas']=sorted(set(q['Alertas'])|{reserva})


def diagnosticar_mecanismos(por_q, registros, puente, filas_evento, ids, padres, previas):
    destinos = defaultdict(list)
    grupos = defaultdict(set)
    familia = defaultdict(dict)
    otras_horas = defaultdict(dict)
    otros_destinos = defaultdict(list)
    ens = {}
    candidatos_base = defaultdict(list)
    for n,r in filas_evento.items():
        k=ficha_electrica(r)
        familia[k][n]=r
        otras_horas[k[:7]][n]=r
        otros_destinos[str(r[18])].append((n,r))
    for p in puente:
        if p.get('ID único EnS') and p.get('fila verificada'):
            ens.setdefault(p['fila verificada'],set()).add(p['ID único EnS'])
        if p['eje']!='3' or not p['id_consulta'] or not p['fila verificada']:
            continue
        q=p['id_consulta']
        if p['rol'] in ('Registro de origen','Registro candidato','Registro potencialmente afectado'):
            candidatos_base[q].append(p)
        if p['materializado'] or p['candidato cotejado']:
            destinos[q].append(p['fila verificada'])
    for q in por_q.values():
        if q.get('Grupo A3'):
            grupos[q['Grupo A3']].add(q['DXQ'])
    propuestas = {}
    brutas = defaultdict(list)
    por_fila = {}
    for id_,q in por_q.items():
        if q['Número eje']!='3':
            continue
        ns=sorted(set(destinos[id_]))
        for r in registros[id_]:
            p=r.get('Propuesta A3')
            if not p:
                continue
            key=r['Registro']
            if key not in por_fila:
                p=propuesta_respuesta(r,filas_evento[ns[0]]) if ns else p.copy()
                por_fila[key]=p
                r['Propuesta A3']=p
                r['Regla']=p['regla']
                r['Clase']=p['clase']
                r['Acción']=p['acción']
            brutas[id_].append((r,por_fila[key]))
        if len(brutas[id_])==1 and not q.get('Grupo A3'):
            p=brutas[id_][0][1]
            old=previas[id_]
            if p['clase']==AUTO or (old['Respuesta']==AUTO and p['clase']!=AUTO):
                actualizar(q,p)
            propuestas[id_]=p
    auditoria_grupos = []
    for grupo,qs in grupos.items():
        físicas={r['Registro']:p for q in qs for r,p in brutas[q]}
        sets={tuple(sorted(set(destinos[q]))) for q in qs}
        equiv=(len(físicas)==len(qs) and len(sets)==1 and len(next(iter(sets)))==len(qs)
               and all(p['clase']==AUTO for p in físicas.values())
               and len({firma_accion(p) for p in físicas.values()})==1)
        auditoria_grupos.append({'grupo':grupo,'DXQ':sorted(qs),'IDs consulta':sorted(ids[q] for q in qs),
                                 'candidatos ordenados':[c25(x) for x in sorted({n for q in qs for n in destinos[q]})],
                                 'filas de respuesta':len(físicas),'equivalente':equiv,
                                 'motivo':'Acción y cobertura equivalentes' if equiv else
                                 'La acción, la cobertura o las reservas de los candidatos no son equivalentes'})
        for q in sorted(qs):
            if equiv:
                p=next(iter(físicas.values()))
                actualizar(por_q[q], {**p,'regla':'MEC-14'})
                por_q[q]['Propuesta de grupo']=p
                propuestas[q]=p
            elif por_q[q]['Respuesta']==AUTO:
                actualizar(por_q[q],{'clase':MANUAL,'regla':'MEC-10','acción':'Conciliar el grupo de candidatos'})
                por_q[q].pop('Propuesta de grupo',None)

    consultas_a3 = {}
    inventario = {}
    revisiones = defaultdict(list)
    planes = {}
    bloqueos = {}
    for id_,q in por_q.items():
        if q['Número eje']!='3':
            continue
        ns=sorted(set(destinos[id_]))
        if not ns:
            ns_hist=sorted({p['fila verificada'] for p in candidatos_base[id_]})
        else:
            ns_hist=ns
        prim=filas_evento[ns_hist[0]] if ns_hist else None
        p=propuestas.get(id_) or (brutas[id_][0][1] if brutas[id_] else {})
        evidencia=brutas[id_]
        emitido=sorted({str(campo(r,'comentario cen mecanismo',1) or '') for r,_ in evidencia})
        c_vig=sorted({str(filas_evento[n][CAMPOS['BP']] or '') for n in ns_hist})
        multi_emitido=any(BLOQUE.search(t) for t in emitido)
        multi_base=any(BLOQUE.search(t) for t in c_vig)
        ramas={ficha_electrica(filas_evento[n]) for n in ns_hist}
        contextos={n:r for f in sorted(ramas,key=str) for n,r in otras_horas[f[:7]].items()}
        cotejo_emitido={comentario_comparable(t,contextos.values()) for t in emitido}
        cotejo_vigente={comentario_comparable(t,contextos.values()) for t in c_vig}
        diferencia_comentario = cotejo_emitido!=cotejo_vigente
        auto=q['Respuesta']==AUTO
        reserva=''
        modelo={}
        if auto and (not ns or not p or p.get('clase')!=AUTO):
            reserva='Alcance del cálculo pendiente de acreditar'
        elif auto:
            if len(ramas)>1:
                reserva='Los candidatos comprenden fichas o episodios materialmente diferentes'
            elif (multi_emitido or multi_base) and (
                'menor a 10' in normalizar(p.get('Comentario literal')) and
                (p.get('Rectificación minutos') or 0)>=10 and
                not p.get('V literal')):
                reserva='El comentario menor a diez minutos contradice el cambio inferido en un contexto multibloque'
                actualizar(q,{**p,'clase':MANUAL,'regla':'MEC-BLOQUE','acción':reserva},reserva)
            elif (multi_emitido or multi_base) and emitido and diferencia_comentario:
                reserva='Diferencia entre comentario emitido y vigente; conciliar antes de ejecutar'
            if not reserva:
                for n in ns:
                    r=filas_evento[n]
                    cambio,motivo=plan_fila(r,p,familia[ficha_electrica(r)].values())
                    if motivo:
                        reserva=motivo
                        modelo.clear()
                        break
                    modelo[n]=cambio
                if reserva and 'comentario contiene cláusulas' in reserva and not p.get('V literal'):
                    actualizar(q,{**p,'clase':MANUAL,'regla':'MEC-BLOQUE','acción':reserva},reserva)
        q['Reserva de ejecución V5']=reserva
        if reserva:
            bloqueos[id_]=reserva
            q['Alertas']=sorted(set(q['Alertas'])|{reserva})
        for n,r in contextos.items():
            registro={'referencia':c25(n),'clave base':r[0],'ID EnS auditados':sorted(ens.get(n,())),
                      'Dx':r[20],'subestación':r[12],'barra':r[18],
                      'paño':r[15],'alimentador':r[17],'episodio':r[14],'tipo':r[22],'cliente':r[23],
                      'comuna':r[54],'desconexión':r[34],'disponibilidad':r[35],'normalización':r[36],
                      'BP':r[67],'BQ':r[68],'DXQ de alcance':set()}
            inventario.setdefault(n,registro)
            if n in ns_hist:
                inventario[n]['DXQ de alcance'].add(id_)
        planes[id_]={'DXI':sorted(padres[id_]),'IDs común':sorted(ids[d] for d in padres[id_]),
                     'ID consulta':ids[id_],'DXQ':id_,'grupo':q.get('Grupo A3') or '',
                     'clasificación':q['Respuesta'],'reglas':q['Reglas'],'reserva':reserva,
                     'propuesta':p,'alcances candidatos':[c25(n) for n in ns_hist],
                     'cambios autorizables':{c25(n):changes for n,changes in modelo.items()},
                     'otros registros protegidos':[c25(n) for n in sorted(set(contextos)-set(modelo))],
                     'protección general':'Toda fila ajena y todo campo fuera de la lista; proteger otras cláusulas, comunas y consumos',
                     'comentario emitido':emitido,'comentario vigente':c_vig,'variante multibloque V4':multi_emitido,
                     'diferencia material del comentario':diferencia_comentario,
                     'campos sensibles protegidos':{c25(n):sorted(set(CAMPOS)-set(cambios)) for n,cambios in modelo.items()},
                     'nota de estado':'Propuesta sin aplicar. Preflight futuro contra la huella de referencia'}
        fila = prim or tuple([None]*73)
        consultas_a3[id_]={'DXQ':id_,'ID consulta':ids[id_],'IDs común':sorted(ids[d] for d in padres[id_]),
                           'Dx':q['Distribuidora'],'barra':fila[18],'SE':fila[12],'paño':fila[15],
                           'alimentador':fila[17],'clase V4':previas[id_]['Respuesta'],'clase V5':q['Respuesta'],
                           'reglas V4':previas[id_]['Reglas'],'reglas V5':q['Reglas'],'bloque emitido':multi_emitido,
                           'bloque vigente':multi_base,'ficha con varias normalizaciones':len({f[36] for f in contextos.values()})>1,
                           'evidencia':q['Localizadores'],'C25':[c25(n) for n in ns_hist],'reserva':reserva}
        if prim and (p.get('Disponibilidad cuestionada') or set(previas[id_]['Reglas'])&{'MEC-06','MEC-09','MEC-10','MEC-11','MEC-12','MEC-08'}):
            ad=p.get('Comentario literal','')
            etiquetas = {'MEC-06':'Disponibilidad','MEC-09':'Atribución','MEC-10':'Correspondencia ambigua',
                         'MEC-11':'Hora textual','MEC-12':'Ratificación','MEC-08':'Episodios'}
            cat=sorted({etiquetas[x] for x in previas[id_]['Reglas'] if x in etiquetas})
            anclas=ATRIBUCION.findall(ad)
            destino_literal=re.search(r'id[ _]?barra\s*[:=]\s*(\d+)',ad,re.I)
            paño_literal=re.search(r'id[ _]?pano\s*[:=]\s*(\d+)',ad,re.I)
            destinos_alegados=[{'C25':c25(n),'Dx':r[20],'paño':r[15],'nombre paño':r[16],
                                'barra':r[18],'subestación':r[12],'cliente':r[23],'tipo':r[22],
                                'mismo cliente y Dx':r[23]==prim[23] and r[20]==prim[20]}
                               for n,r in otros_destinos[destino_literal[1] if destino_literal else '']
                               if not paño_literal or str(r[15])==paño_literal[1]]
            revisiones[tuple(prim[i] for i in (20,12,18))].append({
                **consultas_a3[id_],'causales':cat,'vigente':prim[35],'informada':p.get('Disponibilidad informada'),
                'comentario':ad,'acción independiente':p.get('acción','') if q['Respuesta']==AUTO else '',
                'acción dependiente':q['Respuesta']==MANUAL,'anclas eléctricas alegadas':anclas,
                'destinos alegados contrastados':destinos_alegados})
    # Cuando una propuesta grupal aparece en varias consultas, el mapa futuro conserva la fila una sola vez.
    autorizables={}
    for q,p in sorted(planes.items()):
        for c,cambios in p['cambios autorizables'].items():
            base=autorizables.setdefault(c,{'cambios':cambios,'DXQ':[]})
            if base['cambios']!=cambios:
                raise ValueError(f'Dos propuestas incompatibles para la misma fila {c}')
            base['DXQ'].append(q)
    for r in inventario.values():
        r['DXQ de alcance']=sorted(r['DXQ de alcance'])
    return {'inventario':list(inventario.values()),'planes':list(planes.values()),'consultas':list(consultas_a3.values()),
            'grupos':auditoria_grupos,'revisiones por barra':[{'ID Dx':k[0],'SE':k[1],'barra':k[2],'casos':rs} for k,rs in revisiones.items()],
            'autorización por registro':autorizables,'bloqueos':bloqueos}
