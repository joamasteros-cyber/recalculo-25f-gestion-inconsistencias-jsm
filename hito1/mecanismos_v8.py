"""Lectura de disponibilidad alegada y composición de propuestas por bloque."""
from collections import defaultdict
from datetime import datetime
import re

import fitz

from .canon_v7 import acciones_brutas, agrupar_acciones
from .diagnostico import normalizar
from .mecanismos_v5 import al_segundo, partes_bloque, HORA
from .negocio_v8 import localizador
from .validacion_v7 import componer_comentario, reemplazos, tupla

AUTO='Automático potencial'
MANUAL='Manual'
FICHA=('B','C','D','G','H','E','I','J','U','V')
BORRADOR='Acreditada en diagnóstico'
CH_BOOK='03_respuestas_recibidas/Cartas/Chilquinta/Chilquinta_Mecanismos_de_Recuperacion.xlsx'
CH_PDF='03_respuestas_recibidas/Cartas/Chilquinta/DE10193-26.pdf'


def cotejar_propuesta(t,p):
    loc=p['propuesta'].get('Localizador')
    originales=[r for r in t.r[p['DXQ']]+t.candidatas[p['DXQ']] if localizador(r)==loc]
    if len(originales)==1:
        t.fuentes.confirmar(originales[0])
        return True
    return False


MESES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
FECHA_TEXTO=re.compile(r'\b(\d{1,2})\s+de\s+([a-záéíóúñ]+)(?:\s+de(?:l)?\s+(\d{4}))?',re.I)
RETRACTACION=re.compile(
    r'\b(?:se\s+(?:descarta|rectifica|retracta|desmiente|anula)|(?:fue|era)\s+(?:un\s+error|err[oó]ne[oa]))\b',re.I
)
ALCANCE_RETRACTACION=re.compile(
    r'\b(?:esa|esta|dicha|tal|la)\s+(?:hora(?!\s+de\s+(?:normaliz|recuper|desconex)\w*)|'
    r'confirmaci[oó]n|disponibi(?:lidad|idad))\b',re.I
)


def fechas_en_palabras(cola):
    fechas = list(FECHA_TEXTO.finditer(cola))
    resueltas = []
    for m in fechas:
        mes=m[2].lower().replace('setiembre','septiembre')
        try:
            fecha=datetime(int(m[3]),MESES.index(mes)+1,int(m[1])) if m[3] else None
        except ValueError:
            fecha=None
        resueltas.append(fecha)
    return [m[0] for m in fechas], resueltas


def interpretar_disponibilidad(literal, inicio, vigente, integral=False):
    if not isinstance(literal,str):
        return None
    patron=r'disponibi(?:lidad|idad) de la barra a las ('+HORA+r')\s*horas?'
    m=re.search(patron,literal,re.I)
    if not m:
        return None
    # La polaridad pertenece a la afirmación de disponibilidad, no a frases anteriores.
    tramo=re.split(r'[.!?;]\s+|\n',literal[:m.start()])[-1].strip()
    negativa=re.search(r'\b(?:no\s+(?:se\s+)?(?:confirma|ratifica|acredita|fue|es|corresponde)|descarta|rechaza|niega)\b',tramo,re.I)
    cola=literal[m.end():]
    retractada=integral and RETRACTACION.search(cola) and ALCANCE_RETRACTACION.search(cola)
    negacion_interna=integral and re.search(
        r'\bno\s+(?:hubo|hab[ií]a|exist(?:[ií]a|i[oó])|se\s+registr[oó]|se\s+inform[oó])'
        r'(?:\s+(?:ninguna|una|la|plena|suficiente))*\s*$',tramo,re.I
    )
    positiva=re.search(r'\b(?:confirma|ratifica|acredita)\b',tramo,re.I)
    fechas=re.findall(r'(?<!\d)(?:\d{1,2}[-/]\d{1,2}[-/]\d{4}|\d{4}-\d\d-\d\d)(?!\d)',literal)
    dato={'literal':literal,'hora citada':m[1],'fechas explícitas':fechas,'alegada':None}
    if negativa or negacion_interna or retractada:
        if integral:
            dato['polaridad']='Retractada' if retractada else 'Negada'
        return {**dato,'motivo':'Afirmación de disponibilidad negada o descartada.'}
    if not positiva or len(set(re.findall(HORA,literal)))!=1 or not inicio or not vigente:
        return {**dato,'motivo':'Afirmación, hora o episodio de disponibilidad sin alcance único.'}
    fecha_sin_año=re.findall(r'\b(?:del|del día)\s+(\d{1,2}[-/]\d{1,2})(?![\d/-])',literal,re.I)
    if fecha_sin_año:
        return {**dato,'fechas explícitas':fechas+fecha_sin_año,
                'motivo':'Fecha explícita de disponibilidad sin año acreditado.'}
    fechas_parseadas={al_segundo(f+' 00:00:00') for f in fechas}
    if integral:
        fechadas, valores=fechas_en_palabras(tramo+' '+cola.split(';',1)[0])
        if fechadas:
            dato['fechas explícitas']=fechas+fechadas
            fechas_parseadas.update(valores)
        elif re.match(r'\s+(?:del?\b|en fecha\b)\s*(?:día\b\s*)?(?:\d|[a-z])',cola,re.I) and not fechas:
            dato['fechas explícitas']=[cola.strip()]
            fechas_parseadas.add(None)
    if len(fechas_parseadas)>1 or None in fechas_parseadas:
        return {**dato,'motivo':'Fecha explícita de disponibilidad ambigua o inválida.'}
    hh,mm,*ss=map(int,m[1].split(':'))
    if fechas_parseadas:
        instante=next(iter(fechas_parseadas)).replace(hour=hh,minute=mm,second=ss[0] if ss else 0)
        dato['instante declarado']=instante.isoformat(sep=' ')
    else:
        instante=vigente.replace(hour=hh,minute=mm,second=ss[0] if ss else 0)
    if instante.date()!=vigente.date() or inicio.date()!=vigente.date() and not fechas_parseadas or instante<inicio:
        return {**dato,'motivo':'Fecha u hora declarada sin correspondencia con el episodio acreditado.'}
    if instante==vigente:
        return {**dato,'motivo':'El instante declarado coincide con la disponibilidad vigente.'}
    return {**dato,'alegada':instante,'motivo':None}


def alegada(literal, inicio, vigente):
    dato=interpretar_disponibilidad(literal,inicio,vigente)
    return dato['alegada'] if dato else None


def acreditar_cohorte(bd,rep,planes):
    C=set(rep['C25'])
    F={c:bd[c] for c in C}
    antes=rep['antes']
    if len({tupla(v,FICHA) for v in F.values()})!=1 or any(v.get('AM')!=antes for v in F.values()):
        return None,'Ficha eléctrica, episodio o comentario discordante'
    por_hora=defaultdict(set)
    for c,v in F.items():
        por_hora[al_segundo(v.get('W'))].add(c)
    if None in por_hora:
        return None,'Instante de normalización sin acreditar'
    partes=partes_bloque(antes,set(por_hora))
    if not partes or any(len(p['horas'])!=1 for p in partes) or {p['horas'][0] for p in partes}!=set(por_hora):
        literales=[p['literal'].strip() for p in partes if len(p['horas'])!=1]
        return None,{'motivo':'Cláusula sin instante único acreditado o cohorte incompleta','cláusulas':literales,
                     'instantes reales':sorted(d.isoformat(sep=' ') for d in por_hora)}
    map_label={re.match(r'\d+[-.)]',a['literal'])[0]:a for a in partes}
    cierre_unico=len(partes)==1 and normalizar(antes[:partes[0]['inicio']]) in ('','comentario cen')
    acciones=defaultdict(list)
    for p in planes:
        for c,campos in p['cambios autorizables'].items():
            if c in C and 'BP' in campos:
                acciones[c].append((p,campos))
    if set(acciones)!=set(rep['activos']):
        return None,'Conjunto de acciones incompleto'
    por_clausula=defaultdict(set)
    variantes=[]
    for c,act in acciones.items():
        if len({tuple(sorted(r.items())) for _,r in act})!=1 or any(
            p['reserva'] or p['clasificación']!=AUTO or not p['propuesta'].get('Localizador') for p,_ in act
        ):
            return None,'Acciones incompatibles o reservadas para una fila'
        campos=act[0][1]
        salida=campos['BP']
        if cierre_unico and normalizar(salida)=='no aplica':
            delta={next(iter(map_label)):None}
        else:
            delta=reemplazos(antes,salida)
        if not delta:
            return None,'Propuesta de cláusula irreproducible'
        momento=al_segundo(F[c]['W'])
        for k in delta:
            parte=map_label.get(k)
            if parte is None or not parte['pendiente'] or parte['horas'][0]!=momento:
                return None,'La propuesta interviene una cláusula de otro bloque'
            por_clausula[k].add(c)
        nueva=al_segundo(campos.get('AK'))
        if nueva and nueva<al_segundo(F[c]['V']):
            return None,'Propuesta de normalización sigue anticipada'
        variantes.append(salida)
    for k,cs in por_clausula.items():
        cobertura=por_hora[map_label[k]['horas'][0]]
        firmas={tuple(sorted(acciones[c][0][1].items())) for c in cs}
        if cs!=cobertura or len(firmas)!=1:
            return None,'Cobertura del bloque parcial o acciones incompatibles en ese instante'
    compuesto='NO APLICA' if cierre_unico and all(normalizar(v)=='no aplica' for v in variantes) else componer_comentario(antes,variantes)
    if compuesto is None or any(not p['pendiente'] and p['literal'].strip() not in compuesto for p in partes):
        return None,'Composición no única o pérdida de respaldo'
    if normalizar(compuesto) in ('','comentario cen'):
        compuesto='NO APLICA'
    return {**rep,'acreditado':True,'después':compuesto,'criterio V8':'Cláusula a bloque con uno o más C25 al segundo',
            'cláusulas':[{**p,'horas':[p['horas'][0].isoformat(sep=' ')],
                         'C25':sorted(por_hora[p['horas'][0]])} for p in partes]},None


def fuentes_chilquinta(f):
    with fitz.open(f.archivo(CH_PDF)) as p:
        pagina=p[2].get_text(sort=True)
    encabezado=re.compile(r's/e playa ancha, (primer|segundo|tercer) evento:',re.I)
    trozos=encabezado.split(pagina)
    carta={}
    for n,bloque in zip(trozos[1::2],trozos[2::2]):
        for x in re.finditer(r'S/E PLAYA ANCHA\s+([A-ZÁÉÍÓÚÑ ]+?)\s+(\d\d-\d\d-\d{4} \d\d:\d\d)\s+(\d\d-\d\d-\d{4} \d\d:\d\d)',bloque):
            carta[normalizar(x[1]),{'primer':1,'segundo':2,'tercer':3}[n.lower()]]=tuple(al_segundo(h) for h in x.groups()[1:])
    if len(carta)!=10:
        raise ValueError(f'Extracción incompleta de los episodios de Playa Ancha: {len(carta)}')
    e=[]
    ep=0
    for i,r in enumerate(f.hoja(CH_BOOK,'SE PLAYA ANCHA')[1:],1):
        if len(r)<5:
            continue
        if r[1]=='S/E':
            m=re.search(r'(\d)°',str(r[4]))
            if m:
                ep=int(m[1])
        k=(normalizar(r[2]),ep)
        if k not in carta or normalizar(r[1])!='s e playa ancha':
            continue
        x=tuple(al_segundo(v) for v in r[3:5])
        y=carta[k]
        if x!=y:
            e.append({'alimentador':k[0],'episodio':ep,'Excel':r[3:5],'fila':i,
                      'Carta':[d.isoformat(sep=' ') for d in y],'inicio posterior a disponibilidad':all(x) and x[0]>x[1]})
    return e


def mecanismos(t):
    ps=t.canon['planes por consulta']
    contestadas=defaultdict(list)
    descriptores=[]
    descriptores_disponibilidad=[]
    reservas_disponibilidad=[]
    descriptivas=[]
    manuales=[]
    discordancias=fuentes_chilquinta(t.fuentes)
    por_ali=defaultdict(list)
    for x in discordancias:
        por_ali[x['alimentador']].append(x)
    for p in ps:
        propon=p['propuesta']
        comentario=propon.get('Comentario literal') or ''
        q=t.q[p['DXQ']]
        cs=p['alcances candidatos']
        if p['clasificación']==MANUAL and cs:
            c=cs[0]
            v=t.bd[c]
            interpretacion=interpretar_disponibilidad(comentario,al_segundo(v.get('U')),al_segundo(v.get('V')),t.lectura_integral)
            fecha=interpretacion['alegada'] if interpretacion else None
            homogénea=len({tupla(t.bd[k],('B','C','G','H','U','V')) for k in cs})==1
            if fecha and homogénea and cotejar_propuesta(t,p):
                actual=al_segundo(v['V']).isoformat(sep=' ')
                dato={'DXQ':p['DXQ'],'ID común':p['IDs común'],'C25':cs if len(cs)>1 else c,'alcance':'Grupo no asignado individualmente' if len(cs)>1 else 'Registro acreditado',
                      'literal':comentario,'barra':str(v['G']),
                      'episodio':str(v['C']),'inicio':propon['AI'],'CEN':actual,'alegada':fecha.isoformat(sep=' '),
                      'fuente':propon['Localizador'],'reservas concomitantes':p['reserva'],'alertas V7':q['Alertas']}
                contestadas[tuple(dato[k] for k in ('barra','episodio','inicio','CEN','alegada'))].append(dato)
                propon.update({'Disponibilidad cuestionada':True,'Disponibilidad informada':dato['alegada'],'Disponibilidad V8':dato})
                tarea=f"Conciliar disponibilidad y episodio de barra {dato['barra']}: CEN {actual[11:16]}, Dx {dato['alegada'][11:16]}."
                anterior={k:propon[k] for k in ('acción','regla')}
                propon.setdefault('firma de agrupación V7',anterior['acción'])
                propon['Descriptor histórico V8']=anterior
                propon['acción']=tarea
                propon['regla']='ME-V8-01'
                p['reglas']=['ME-V8-01' if k=='MEC-11' else k for k in p['reglas']]
                q['Reglas']=[k for k in q['Reglas'] if k!='MEC-11']
                for dx in q['padres']:
                    caso=t.casos[dx]
                    if caso['Alcance']=='Conciliar hora declarada':
                        caso['Alcance']=''
                    caso['Reglas']=['ME-V8-01' if k=='MEC-11' else k for k in caso['Reglas']]
                t.tarea(q,tarea)
                e=t.registrar(q,'ME-V8-01',tarea,[dato['fuente']],cs if len(cs)==1 else (),alcance=dato,
                              candidatos=cs if len(cs)>1 else ())
                descriptores_disponibilidad.append({'DXQ':q['DXQ'],'ID consulta':q['ID consulta'],
                    'V8':anterior,'V8.1':{'acción':tarea,'regla':propon['regla']},'traza':e})
            elif interpretacion and not fecha and cotejar_propuesta(t,p):
                motivo=interpretacion['motivo']
                regla='ME-V8.2-DISP' if t.lectura_integral else 'ME-V8.1-05'
                reservas_disponibilidad.append(t.registrar(q,regla,motivo,[propon['Localizador']],
                    alcance=interpretacion,candidatos=cs))
                if t.lectura_integral:
                    anterior={k:propon[k] for k in ('acción','regla')}
                    propon.setdefault('firma de agrupación V7',anterior['acción'])
                    propon['Descriptor histórico V8']=anterior
                    propon['acción']=motivo + ' Conciliar el pronunciamiento de disponibilidad y su episodio.'
                    propon['regla']='ME-V8.2-DISP'
                    propon['Disponibilidad citada V8.2']=interpretacion
                    propon.pop('Disponibilidad informada',None)
                    propon.pop('Disponibilidad V8',None)
                    p['reglas']=[k for k in p['reglas'] if k!='MEC-11']+['ME-V8.2-DISP']
                    q['Reglas']=[k for k in q['Reglas'] if k!='MEC-11']
                    for dx in q['padres']:
                        caso=t.casos[dx]
                        if caso['Alcance']=='Conciliar hora declarada':
                            caso['Alcance']=''
                        caso['Reglas']=['ME-V8.2-DISP' if k=='MEC-11' else k for k in caso['Reglas']]
                    t.tarea(q,propon['acción'])
                else:
                    t.tarea(q,motivo)
            if propon.get('Localizador','').startswith(CH_BOOK+' ›') and normalizar(v.get('E')) in por_ali:
                ramas=por_ali[normalizar(v['E'])]
                # Cruce por nombre y fechas del episodio, tanto en la carta como en el Excel.
                vi=al_segundo(v.get('U'))
                vd=al_segundo(v.get('V'))
                contexto='mas de un evento' in normalizar(comentario)
                elige=[r for r in ramas if vd and ((vd==al_segundo(r['Carta'][1]) and
                    vi in [al_segundo(r['Carta'][0]),al_segundo(r['Excel'][0])]) or
                    (contexto and vd.date()==al_segundo(r['Carta'][1]).date()))]
                if elige and cotejar_propuesta(t,p):
                    fs=[CH_BOOK+f" › SE PLAYA ANCHA!D{r['fila']}:E{r['fila']}" for r in elige]+[CH_PDF+' p. 3']
                    motivo='Conciliar Excel SE PLAYA ANCHA y carta DE10193-26 p. 3 para '+str(v['E'])+' en los episodios '+', '.join(str(r['episodio']) for r in elige)+'.'
                    manuales.append(t.registrar(q,'ME-V8-05',motivo,fs,cs,alcance=elige))
                    t.tarea(q,motivo)
        if p['clasificación']!=AUTO:
            continue
        ant=p.get('comentario vigente',[])
        if 'bp no aplica' in normalizar(propon.get('acción')) and p['cambios autorizables'] and any(
            re.search(r'generacion|traspaso',normalizar(t.bd[c].get('AM'))) and
            re.search(r'generacion|traspaso',normalizar(a.get('BP',t.bd[c].get('AM'))))
            for c,a in p['cambios autorizables'].items()
        ):
            cambio=any('BP' in a for a in p['cambios autorizables'].values())
            anterior=propon['acción']
            nuevo=('Proponer normalización y retiro sólo de la cláusula pendiente. Preservar respaldos materiales.' if cambio
                   else 'Proponer normalización corregida. Preservar el comentario y los respaldos materiales.')
            propon['firma de agrupación V7']=anterior
            propon['acción']=nuevo
            descriptores.append(t.registrar(q,'ME-V8-04',nuevo,[propon['Localizador']],p['cambios autorizables'],
                                             alcance={'descriptor V7':anterior,'comentarios originales':ant}))
        h0,h1=map(al_segundo,(propon.get('AK'),propon.get('AJ')))
        if (h0 and h1 and (h1-h0).total_seconds()==180 and propon.get('regla')=='MEC-05'
            and re.search(r'menor a (?:3|tres) minutos',normalizar(comentario))
            and 'recuperacion se realiza conforme a disponibilidad de barra' in normalizar(comentario)
            and cotejar_propuesta(t,p)):
            dato={'diferencia segundos':180,'inicio de bloque':h0.isoformat(sep=' '),'disponibilidad':h1.isoformat(sep=' '),
                  'literal':comentario,'consecuencia':'Observación descriptiva. Mantener MEC-05.'}
            propon['Observación descriptiva V8']=dato
            descriptivas.append(t.registrar(q,'ME-V8-06',dato['consecuencia'],[propon['Localizador']],cs,alcance=dato))
    resueltas=[]
    reservas=[]
    nuevas={}
    por_c=defaultdict(list)
    for p in ps:
        for c,k in p['cambios autorizables'].items():
            if 'BP' in k:
                por_c[c].append(p)
    for rep in t.canon['réplicas AM']:
        if rep['acreditado']:
            continue
        planes={p['DXQ']:p for c in rep['activos'] for p in por_c[c]}
        nuevo,reserva=acreditar_cohorte(t.bd,rep,list(planes.values()))
        if nuevo is None or not all(cotejar_propuesta(t,p) for p in planes.values()):
            for p in planes.values():
                reservas.append({'DXQ':p['DXQ'],'ID consulta':p['ID consulta'],'C25':sorted(set(rep['C25'])),
                                 'reserva':reserva or 'Fuente sin correspondencia exacta','comentario':rep['antes']})
            continue
        rep.update(nuevo)
        for p in planes.values():
            q=t.q[p['DXQ']]
            fs=[p['propuesta']['Localizador']]
            escrito='Acreditar cobertura de la cláusula por instante y C25. Proponer comentario compuesto de toda la cohorte.'
            t.registrar(q,'ME-V8-02',escrito,fs,p['cambios autorizables'],preparación=BORRADOR,alcance=nuevo,candidatos=nuevo['contexto'])
            p['composición de bloque V8']={k:nuevo[k] for k in ('C25','contexto','antes','después','cláusulas')}
            resueltas.append({'DXQ':q['DXQ'],'ID consulta':q['ID consulta'],'C25':sorted(p['cambios autorizables']),
                              'cohorte':nuevo['C25'],'fuentes':fs})
        reemplazos_am=[]
        orig=list(acciones_brutas({'planes':list(planes.values())},t.bd))
        for c in nuevo['C25']:
            for a in orig:
                if a['campo']=='AM' and a['C25'] in nuevo['activos']:
                    reemplazos_am.append({**a,'C25':c,'antes':nuevo['antes'],'después':nuevo['después'],
                      'alcance':{'réplica C25':nuevo['C25'],'C25':c,'solo texto':c in nuevo['contexto']}})
        nuevas.update({(a['C25'],a['campo']):a for a in agrupar_acciones(reemplazos_am)})
    existentes={(a['C25'],a['campo']):a for a in t.canon['acciones']}
    existentes.update(nuevas)
    t.canon['acciones']=[a for _,a in sorted(existentes.items())]
    explicitadas={r['DXQ'] for r in reservas}
    for x in t.preparacion.values():
        if x['Eje']=='Mecanismos' and x['estado']=='Bloqueada' and x['DXQ'] not in explicitadas:
            reservas.append({'DXQ':x['DXQ'],'ID consulta':x['ID consulta'],'reserva':x['motivo'],'C25':x['C25']})
    return {'expedientes de disponibilidad':list(contestadas.values()),'Chilquinta':manuales,
            'discordancias de fuentes':discordancias,'descriptores':descriptores,'tres minutos':descriptivas,
            'reservas liberadas':resueltas,'reservas restantes':reservas,
            'descriptores de disponibilidad':descriptores_disponibilidad,
            'reservas de disponibilidad':reservas_disponibilidad}
