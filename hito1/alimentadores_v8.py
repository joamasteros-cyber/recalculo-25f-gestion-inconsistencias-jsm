"""Ratificación íntegra, independencia por paño y conciliaciones de Alimentadores."""
from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re

from .alcance_al_v81 import contradicciones, destinos_parciales
from .comunas_v5 import norm_comuna
from .diagnostico import normalizar
from .mecanismos_v5 import al_segundo
from .negocio_v8 import literal, valor, localizador

AUTO='Automático potencial'
MANUAL='Manual'
BORRADOR='Acreditada en diagnóstico'
AMBITO='Paño distinto o adicional en barra consultada'
AUSENCIA_PANO='no existe alimentador asociado a pano en consulta'
AUSENCIAS={AUSENCIA_PANO,'sin clientes libres en distribucion afectados','sin clientes afectados'}
MASA_RE={5:'S',11:'L',12:'M',13:'N',14:'O',20:'Q'}
COORD=('G','D','H')


def num(v):
    try:
        d=Decimal(str(v).replace(',','.'))
        return d if d.is_finite() else None
    except (ValueError,InvalidOperation):
        return None


def coincide(a,b):
    x,y=num(a),num(b)
    if x is not None and y is not None:
        return abs(x-y)<=Decimal('1e-12')*max(1,abs(x),abs(y))
    return normalizar(a)==normalizar(b)


def identidad(r):
    return tuple(num(valor(r,k)) for k in (0,2,15))


def causal(r):
    return normalizar(literal(r,23 if r['Tipo cliente']=='RE' else 25))


def amplitud(r):
    cs=(5,11,12,13,14,20,18,24) if r['Tipo cliente']=='LD' else (5,11,12,13,14,20,18)
    return (r['Afectación real'] or any(normalizar(literal(r,i)) not in ('','0','0 0','no aplica','sin informacion')
            for i in cs) or any(literal(r,i) is not None for i in (6,8)))


def ausencia(r, estricto=False):
    c=causal(r)
    return not amplitud(r) and c in ({AUSENCIA_PANO} if estricto else AUSENCIAS)


def coincidencias_re(r,esperada,base,cache=None):
    candidatas={}
    aplicables={**MASA_RE,4:'E',9:'Z',10:'AA',15:'H',17:'I',0:'G',2:'D'}
    def leido(i):
        x=valor(r,i)
        if isinstance(x,str) and x.startswith('=') and cache and cache[i] is not None:
            return cache[i]
        return x

    for c,v in base:
        if identidad(r)!=esperada or tuple(v[k] for k in COORD)!=esperada or v['I']!='RE':
            continue
        if not coincide(valor(r,4),v.get('E')) or norm_comuna(valor(r,9))!=norm_comuna(v.get('Z')):
            continue
        dif={}
        for i,k in aplicables.items():
            a,b=leido(i),(v['Q'] if v['Q'] not in (None,'') else v['R']) if k=='Q' else v.get(k)
            if (not coincide(a,b) if k!='Z' else norm_comuna(a)!=norm_comuna(b)):
                dif[k]=[a,b]
        for i,k in ((6,'U'),(8,'W'),(24,'V')):
            a,b=al_segundo(valor(r,i)),al_segundo(v.get(k))
            if not a or a!=b:
                dif[k]=[valor(r,i),v.get(k)]
        if all(al_segundo(v.get(k)) for k in ('U','V','W')):
            u,vb,w=(al_segundo(v[k]) for k in ('U','V','W'))
            dur=Decimal(str((w-u).total_seconds()))/Decimal(3600)
            dato=num(valor(r,7))
            if dato is None or dato.quantize(Decimal('.01'),ROUND_HALF_UP)!=dur.quantize(Decimal('.01'),ROUND_HALF_UP):
                dif['Tr derivado']=[dato,dur]
            if w<vb or w<u:
                dif['Cronología vigente']=[valor(r,8),valor(r,24)]
        if (leido(12) is None or v.get('K') is None or not coincide(leido(12),v['K'])):
            dif['K clientes']= [leido(12),v.get('K')]
        candidatas[c]=dif
    return candidatas


def localizar_base(t):
    result=defaultdict(list)
    por_barra=defaultdict(list)
    for c,v in t.bd.items():
        f=tuple(v.get(k) for k in COORD)
        result[f].append((c,v))
        por_barra[f[0],f[2]].append((c,v))
    return result,por_barra


def clausula_por_pano(texto,p):
    if not isinstance(texto,str) or 'no se pronuncia respecto a las perdidas de consumo' not in normalizar(texto):
        return None
    if set(re.findall(r'\bID\s*(\d+)\b',texto,re.I))=={str(p)}:
        return texto
    return None


def alimentadores(t,palos,proyeccion=None):
    base,barra=localizar_base(t)
    qplan=[]
    candidatos_parciales=[]
    reservas_narrativas=[]
    evento=min((d for r in t.bd.values() if (d:=al_segundo(r.get('U')))), default=None)
    ramos=[]
    ratifica=[]
    cipreses=[]
    tareas=[]
    reporte_r={r['Registro']:r for r in t.canon['respuestas para reportes']}
    por_pano=defaultdict(list)
    filas_marcadas=[r for r in t.canon['respuesta literal y excepciones']
                    if r.get('Datos alineados') and r['Eje']=='Alimentadores']
    for r in filas_marcadas:
        por_pano[identidad(r)].append(r)
    q_caso=defaultdict(list)
    for q in t.q.values():
        if q['Eje']!='Alimentadores':
            continue
        for dx in q['padres']:
            q_caso[dx].append(q)
        if q['Respuesta']!=MANUAL:
            continue
        rr=t.r[q['DXQ']]
        if not rr:
            continue
        mm=re.search(r'Paño (\d+) en barra (\d+)',q['Consulta'])
        coord={identidad(r)[2] for r in rr if identidad(r)[2] is not None}
        if not mm or len(coord)!=1:
            continue
        llave=Decimal(mm[2]),Decimal(mm[1]),next(iter(coord))
        ajustadas=[r for r in rr if identidad(r)==llave]
        candidat=base[llave]
        ramas={k:[r for r in ajustadas if r['Tipo cliente']==k] for k in ('RE','LD')}
        loc=[localizador(r) for r in rr]
        for r in rr:
            t.fuentes.confirmar(r)
        real_re=[r for r in ramas['RE'] if r['Afectación real']]
        real_ld=[r for r in ramas['LD'] if r['Afectación real']]
        conciliadas={}
        for r in real_re:
            cache=t.fuentes.hoja(r['Archivo'],r['Hoja'],True)[r['Fila']] if any(isinstance(x[2],str) and x[2].startswith('=') for x in r['Datos alineados']) else None
            match=coincidencias_re(r,llave,candidat,cache)
            if match:
                ratifica.append({'DXQ':q['DXQ'],'ID consulta':q['ID consulta'],'fuente':localizador(r),'registro':r['Registro'],'cotejo':match})
            # Una coincidencia junto a otra candidata del mismo consumo no es una identidad única.
            if len(match)==1 and not next(iter(match.values())):
                conciliadas[r['Registro']]=next(iter(match))
        c_re=set(conciliadas.values())
        if ajustadas and len(ajustadas)==len(rr) and real_re and len(c_re)==len(real_re)==len(conciliadas) and (
            set(c for c,v in candidat if v['I']=='RE')==c_re and all(v['I']=='RE' for c,v in candidat)
            and ramas['LD'] and all(ausencia(r) or (not amplitud(r) and r['Clase']=='Sin respuesta' and not causal(r)) for r in ramas['LD'])
            and not real_ld and not q['Alertas']
            and all(clausula_por_pano(t.bd[c].get('AP'),llave[1]) for c in c_re)
        ):
            divergencias=contradicciones(ajustadas,llave[1],False,evento,t.lectura_integral)
            if divergencias:
                motivo=' '.join(dict.fromkeys(x['motivo'] for x in divergencias))
                reservas_narrativas.append(t.reservar_contenido(q,'AL-V8.1-02',motivo,loc,divergencias))
                continue
            motivo='Ratificar consumos existentes en todos los alcances aplicables. Preparar retiro de la observación específica del paño, sin alta.'
            qplan.append(t.registrar(q,'AL-V8-01',motivo,loc,c_re,AUTO,BORRADOR,
                {'paño':str(llave[1]),'episodios':sorted({str(t.bd[c]['C']) for c in c_re}),
                 'cláusulas AP':{c:t.bd[c]['AP'] for c in sorted(c_re)},'registros recibidos':conciliadas}))
            t.tarea(q,motivo)
            for r in real_re:
                if r['Registro'] in reporte_r:
                    reporte_r[r['Registro']]['Clase']=AUTO
                    reporte_r[r['Registro']]['Interpretación V8']='Ratificación íntegra de un consumo de entrada existente'
            continue
        if c_re and len(c_re)==len(real_re)==len(conciliadas) and (real_ld or any(
            amplitud(r) or not ausencia(r) for r in ramas['LD']
        )):
            motivo='Conservar los consumos RE ratificados. Conciliar la rama LD antes de preparar el cierre del paño.'
            tareas.append(t.registrar(q,'AL-V8-01',motivo,loc,c_re,alcance={
                'RE ratificados':conciliadas,'LD por conciliar':[localizador(r) for r in ramas['LD']]}))
            t.tarea(q,motivo)
        if not candidat and q['Alertas']==[AMBITO] and len(rr)==len(ajustadas) and llave[1] in palos and (
            all(ramas.values()) and all(ausencia(r,estricto=True) for r in ajustadas)
            and all(ausencia(r,estricto=True) for r in por_pano[llave])
        ):
            objetivo=palos[llave[1]]
            # Descarta un renglón con el mismo nombre de paño y un identificador distinto,
            # aunque no haya quedado enlazado a la consulta.
            discordante=[r for r in filas_marcadas if identidad(r)[0]==llave[0] and identidad(r)[2]==llave[2]
                        and identidad(r)[1]!=llave[1] and destino_nombre(literal(r,3))==objetivo]
            if not discordante:
                # Cotejar todas las filas con esta identidad, incluidas las filas auxiliares
                # cuyo selector ya fue contrastado. Las de otro paño conservan su alcance.
                relacionadas=list({localizador(r):r for r in [*ajustadas,*por_pano[llave]]}.values())
                for r in relacionadas:
                    t.fuentes.confirmar(r)
                divergencias=contradicciones(relacionadas,llave[1],True,evento,t.lectura_integral)
                if divergencias:
                    motivo=' '.join(dict.fromkeys(x['motivo'] for x in divergencias))
                    reservas_narrativas.append(t.reservar_contenido(q,'AL-V8.1-03',motivo,
                        [x['fuente'] for x in divergencias],divergencias))
                    continue
                candidatos_parciales.append((q,str(llave[1]),loc))
                continue
        if all(ramas.values()) and not candidat and all(not amplitud(r) and re.fullmatch(
            r'no existe alimentador [a-z0-9]+',normalizar(literal(r,4))) for r in ajustadas):
            familias=[(c,v) for c,v in barra[llave[0],llave[2]] if 'no se pronuncia' in normalizar(v.get('AP'))]
            anclas=[c for c,v in familias if v.get('AP') and 'paño' in v['AP'].lower()]
            motivo='Conciliar el alcance de la negación fuera de selector y su relación con los consumos de otro paño. Acreditar si existe subalimentación antes del cierre.'
            cipreses.append(t.registrar(q,'AL-V8-03',motivo,loc,candidatos=anclas,
                alcance={'paño consultado':str(llave[1]),'paños de contexto':sorted({str(t.bd[c]['D']) for c in anclas}),
                         'ramas':['RE','LD'],'ausencia física de la clave acreditada':True}))
            t.tarea(q,motivo)
        orientadas=[r for r in ramas['RE'] if normalizar(literal(r,22))=='alimentador no posee clientes regulados' and not amplitud(r)]
        if orientadas and not real_re:
            motivo='Conservar la declaración de ausencia RE. Conciliar sólo LD, identidad, duplicidad o cronología según el alcance de la consulta.'
            ramos.append(t.registrar(q,'AL-V8-04',motivo,[localizador(r) for r in orientadas],
                                     alcance={'rama':'RE','filas':[r['Fila'] for r in orientadas]}))
            t.tarea(q,motivo)
        if candidat and any(ausencia(r) or not amplitud(r) and normalizar(literal(r,4))=='sin clientes afectados' for r in ajustadas):
            if not any(r['Afectación real'] for r in ajustadas):
                vlist=[c for c,_ in candidat]
                pinto=', '.join(sorted({str(v['E']) for c,v in candidat}))
                motivo=f"Conciliar la declaración de ausencia con {pinto} en el mismo paño {llave[1]} ({' / '.join(vlist)})."
                tareas.append(t.registrar(q,'AL-V8-05',motivo,loc,vlist))
                t.tarea(q,motivo)
        diffs=[a for x in ratifica if x['DXQ']==q['DXQ'] for a in x['cotejo'].values() if a]
        if diffs and any(set(d)&{'K clientes','M','Q','S','L'} for d in diffs):
            motivo='Conciliar diferencias materiales de clientes, potencia o energía frente a BD Consolidado pese a la identidad del alcance.'
            tareas.append(t.registrar(q,'AL-V8-05',motivo,loc,[c for c,v in candidat],alcance=diffs))
            t.tarea(q,motivo)
        temp=[r for r in real_ld if 'recuperacion con la disponibilidad de la barra' in normalizar(valor(r,21))
              and al_segundo(valor(r,8)) and al_segundo(valor(r,26)) and al_segundo(valor(r,8))<al_segundo(valor(r,26))]
        if temp:
            motivo='Conciliar la normalización anticipada respecto de la disponibilidad declarada y el mecanismo de recuperación con barra.'
            tareas.append(t.registrar(q,'AL-V8-05',motivo,[localizador(r) for r in temp],alcance=[
                {'fila':r['Fila'],'normalización':valor(r,8),'disponibilidad':valor(r,26)} for r in temp]))
            t.tarea(q,motivo)
    parciales, pendientes=destinos_parciales(t,candidatos_parciales,proyeccion or {})
    por_dxq={x['DXQ']:p for p in parciales.values() for x in p['componentes por consulta']}
    for q,pano,loc in candidatos_parciales:
        p=por_dxq.get(q['DXQ'])
        if p:
            motivo=f"Preparar retiro del paño {pano} de la observación compartida en {p['C25']}/AP. Conservar los restantes."
            qplan.append(t.registrar(q,'AL-V8.1-01',motivo,loc,[p['C25']],AUTO,BORRADOR,
                {'paño':pano,'campo':'AP','plan compartido':p['C25']+'/AP','altas':0}))
        else:
            motivo=pendientes[q['DXQ']]
            qplan.append(t.registrar(q,'AL-V8.1-01',motivo,loc,clase=AUTO,preparación='Bloqueada',
                alcance={'paño':pano,'campo':'AP'}))
        q['Alertas']=[a for a in q['Alertas'] if a!=AMBITO]
        if not p:
            t.tarea(q,motivo)
    for p in parciales.values():
        retirar=', '.join(p['componentes retirables'])
        proteger=', '.join(p['componentes protegidos'])
        motivo=f"Preparar en {p['C25']}/AP el retiro de {retirar}. Conservar {proteger}."
        for componente in p['componentes por consulta']:
            t.tarea(t.q[componente['DXQ']],motivo)
    agregados=[]
    for dx,qs in q_caso.items():
        b=t.casos[dx]
        anterior=b['Tratamiento']
        nuevo=anterior
        if any(x['DXQ'] in {q['DXQ'] for q in qs} for x in qplan):
            clases={q['Respuesta'] for q in qs}
            nuevo='Automático' if clases=={AUTO} else 'Mixto'
        elif any(q['DXQ'] in t.reservas_contenido for q in qs):
            nuevo='Mixto' if any(q['Respuesta']==AUTO for q in qs) else MANUAL
        if len(qs)==1 and anterior=='Mixto' and qs[0]['Respuesta']==MANUAL:
            rr=t.r[qs[0]['DXQ']]
            # Ausencia LD justificada y un RE de otro paño, sin acción automática en el DXQ.
            if rr and all(r['Tipo cliente']=='LD' and ausencia(r) for r in rr):
                nuevo=MANUAL
                candidatos=[r for r in filas_marcadas if r['Tipo cliente']=='RE' and r['Afectación real'] and
                            any(recepcion_contexto(r,k) for k in qs[0]['Localizadores'])]
                motivo='Revisar atribución del paño RE. La justificación LD sólo acredita ausencia y no genera una acción independiente.'
                refs=[localizador(r) for r in rr+candidatos]
                t.registrar(qs[0],'AL-V8-05',motivo,refs,alcance={'RE por conciliar':refs[len(rr):]})
                t.tarea(qs[0],motivo)
        if anterior!=nuevo:
            b['Tratamiento']=nuevo
            b['Potencial previo a enlace']=nuevo
            agregados.append({'DXI':dx,'ID común':b['ID común'],'V7':anterior,'V8':nuevo,'DXQ':b['DXQ']})
    # Identidad discordante en formularios de una misma barra: preservar el par literal.
    errores_identidad=[]
    por_ficha=defaultdict(list)
    for q in t.q.values():
        if q['Eje']=='Alimentadores':
            n=re.search(r'Paño (\d+) en barra (\d+)',q['Consulta'])
            if n:
                por_ficha[(num(n[2]),num(n[1]))].append(q)
    for r in filas_marcadas:
        bar,p,dx=identidad(r)
        escrito=destino_nombre(literal(r,3))
        if not r['Afectación real'] or p not in palos or not escrito or escrito==palos[p]:
            continue
        candidatas=[k for k,v in palos.items() if v==escrito and (bar,k) in por_ficha]
        if not candidatas or (bar,p) not in por_ficha:
            continue
        item={'fuente':localizador(r),'paño literal':str(p),'nombre literal':literal(r,3),
              'paños candidatos por nombre':[str(x) for x in candidatas],'alimentador':literal(r,4),
              'punto suministro':literal(r,24) if r['Tipo cliente']=='LD' else None}
        errores_identidad.append(item)
        for k in [p,*candidatas]:
            for q in por_ficha[bar,k]:
                if q['Distribuidora']==r['Distribuidora'] and q['Respuesta']==MANUAL:
                    motivo=f"Conciliar identidad entre paño {p} y {', '.join(map(str,candidatas))}: {literal(r,4)}. Conservar el ID y nombre literales como evidencia."
                    t.registrar(q,'AL-V8-02',motivo,[item['fuente']],alcance=item)
                    t.tarea(q,motivo)
    return {'propuestas AL':qplan,'ramas RE':ramos,'ratificaciones y diferencias':ratifica,'Cipreses':cipreses,
            'manuales con tarea ampliada':tareas,'cambios DXI':agregados,'discordancias identidad':errores_identidad,
            'propuestas parciales compartidas':list(parciales.values()),'reservas narrativas':reservas_narrativas}


def recepcion_contexto(r,loc):
    return loc.startswith(localizador(r)+' ')


def destino_nombre(v):
    s=normalizar(v)
    return re.sub(r'^pa (?=s e )','',s)
