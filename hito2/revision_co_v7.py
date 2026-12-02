"""Reglas incrementales V7 sobre decisiones y literales ya acreditados."""
from collections import Counter, defaultdict
import re

from hito1.comunas_v5 import clave_diff, norm_comuna
from hito1.diagnostico import normalizar
from hito1.validacion_v7 import segmentos
from .comentarios_co import AUSENCIA, causal, lista
from .comunas import contexto, identidad

FALSA = 'G3 – CO-10'
HISTÓRICA = 'G3 – Antecedente en revisión'
INTERNA = 'Antecedente interno de Comunas; no se ha acreditado una consulta original correspondiente a este registro.'
PEDIR_H = ('Favor informar el listado actualizado de comunas que abastece habitualmente el alimentador, '
           'considerando que la declaración anterior fue identificada como referencial o desactualizada. '
           'Precisar la cobertura que correspondía al evento del 25-02-2025.')
PRESENTACIÓN = {'llai llay':'llay llay','llayllay':'llay llay','treguaco':'trehuaco'}
TOPOLOGÍA = re.compile(r'dependiente de (?:la )?topolog(?:ia|ica)(?: de la configuracion)? (?:en|de) la red')
TRANSFERENCIA = re.compile(
    r'^La Empresa Distribuidora informa que (.+?) no result(?:ó afectada|aron afectadas) '
    r'debido a transferencias de carga hacia otros alimentadores antes del evento\.$', re.I)
EXPLÍCITA = re.compile(
    r'^Respecto de la ausencia de registros de (?:la comuna de|las comunas de) (.+?), la Empresa Distribuidora '
    r'informa que (?:esta|estas) comunas? no result(?:ó afectada|aron afectadas) (.+)\.$', re.I)
RATIFICACIÓN = re.compile(
    r'^La Empresa Distribuidora informa que (?:la comuna de|las comunas de) (.+?) '
    r'result(?:ó afectada|aron afectadas) durante el evento\.$', re.I)


def comuna(s):
    n=norm_comuna(s)
    return PRESENTACIÓN.get(n,n)


def conjunto(s):
    return {comuna(x) for x in re.split(r'[,;]+|\s+y\s+',str(s or ''),flags=re.I) if x.strip()}


def episodio(row):
    return (str(row['A']),row['B'],*(round(float(row[k])*86400) if row.get(k) is not None else None for k in ('U','V')))


def catálogos(filas, modelos, previo):
    z=Counter(r['Z'] for r in filas.values() if r.get('Z'))
    por_nombre=defaultdict(Counter)
    for nombre,n in z.items():
        por_nombre[comuna(nombre)][nombre]+=n
    nombres=dict(previo)
    for canon,ct in por_nombre.items():
        máximo=max(ct.values())
        elegibles=sorted(k for k,n in ct.items() if n==máximo)
        preferida=previo.get(canon)
        # En un empate sin grafía estable se conserva cada literal al reescribir.
        if len(elegibles)==1:
            nombres[canon]=elegibles[0]
        elif preferida in elegibles:
            nombres[canon]=preferida
        else:
            nombres.pop(canon,None)
    for orig,normal in PRESENTACIÓN.items():
        if normal in nombres:
            nombres[orig]=nombres[normal]
    variantes=defaultdict(set)
    for q in modelos:
        for x in q.get('respuestas',[]):
            for llave,_,literal,*_ in x.get('Datos alineados',[]):
                if literal and isinstance(literal,str) and any(
                    k in normalizar(llave) for k in ('listado de comunas','universo de comunas','comunas presentes','comuna consultada')):
                    for l in re.split(r'[,;]+|\s+y\s+',literal,flags=re.I):
                        if comuna(l) in por_nombre:
                            variantes[comuna(l)].add(l.strip())
    return nombres, {k:{'Z':dict(sorted(v.items())),'respuesta o cobertura':sorted(variantes[k]),
                        'grafía elegida':nombres.get(k),'empate sin grafía previa':k not in nombres}
                     for k,v in sorted(por_nombre.items())}


def formato_comunas(cs, nombres):
    cadena=lista(nombres.get(comuna(x),x.upper()) for x in cs)
    return ('la comuna de ' if len(cs)==1 else 'las comunas de ')+cadena


def transferencia(cs,nombres):
    alcance=formato_comunas(cs,nombres)
    afectación=('esta comuna no resultó afectada' if len(cs)==1 else 'estas comunas no resultaron afectadas')
    return (f'Respecto de la ausencia de registros de {alcance}, la Empresa Distribuidora informa que {afectación} '
            'debido a transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento.')


def censar_h(trabajo, rectificaciones, g3_v6, diagnósticos):
    por_id={q['ID consulta']:q for q in diagnósticos.values()}
    por_clave=defaultdict(list)
    vigentes=defaultdict(list)
    for q in diagnósticos.values():
        if q['curso']=='Automático' and q.get('H') and q['C25 acreditados']:
            vigentes[identidad(q['identidad'])].append(q)
    def acreditar(rect, cs):
        for c in cs:
            por_clave[identidad(rect['identidad']),episodio(trabajo.filas[c])].append((rect,c))
    for rc in rectificaciones:
        acreditar(rc,rc['C25'])
    for fila in g3_v6:
        if not fila['destino']:
            continue
        for id_ in fila['consultas']:
            q=por_id[id_]
            literales={v[1] for r in q['respuestas'] for v in r['Datos alineados']
                       if normalizar(v[0])=='universo de comunas declaradas' and v[1]}
            if len(literales)!=1:
                raise ValueError(f'Cobertura CO-08 no inequívoca: {id_}')
            h=next(iter(literales))
            acreditar({**q,'histórico literal':h,'comunas históricas':sorted(conjunto(h)),
                        'comuna rectificada':q['comuna consultada']},[fila['C25']])
    result=[]
    for (clave,ep),xs in sorted(por_clave.items(),key=lambda t:str(t[0])):
        q=xs[0][0]
        listas={tuple(sorted(map(comuna,x['comunas históricas']))) for x,_ in xs}
        h=set().union(*map(set,listas))
        elimina={comuna(r['comuna rectificada']) for r,_ in xs}
        c25=sorted({c for _,c in xs})
        confirmadas=[z for z in vigentes[clave] if any(episodio(trabajo.filas[c])==ep for c in z['C25 acreditados'])]
        nueva_h={comuna(c) for z in confirmadas for c in z['H']}
        disponible=(h-elimina)|nueva_h
        c_calc={comuna(r['Z']) for r in trabajo.filas.values() if
                episodio(r)==ep and contexto(r) in {contexto(trabajo.filas[c]) for c in c25} and r.get('Z')}
        result.append({'ID CO':q['ID común'],'identidad':clave,'Dx':q['Dx'],'Alimentador':q['Alimentador'],
                       'episodio':ep,'H original':sorted(h),'listas originales':[list(l) for l in sorted(listas)],
                       'rectificadas':sorted(elimina),'H resultado':sorted(disponible),'C':sorted(c_calc),'C25':c25,
                       'fuentes':[r['fuentes'] for r in {x['ID consulta']:x for x,_ in xs}.values()],
                       'consultas':sorted({x['ID consulta'] for x,_ in xs}),
                       'fuente listado vigente':[z['fuentes'] for z in confirmadas]})
    return result


def nuevas_coberturas(censo):
    grupos={}
    for x in censo:
        if x['H resultado']:
            continue
        # La misma declaración invalidada por el mismo conjunto de respuestas
        # permite una sola solicitud, dejando los episodios en el expediente.
        k=(x['identidad'],x['ID CO'],tuple(x['H original']),tuple(x['consultas']))
        g=grupos.setdefault(k,{**x,'episodios':[],'ID GC':clave_diff(x['ID CO'], 'vigencia habitual V7', repr(k)),
                               'pregunta':PEDIR_H})
        g['episodios'].append(x['episodio'])
        g['C25']=sorted(set(g['C25'])|set(x['C25']))
        g['C']=sorted(set(g['C'])|set(x['C']))
    return list(grupos.values())


def equivalencia_co02(q, adicional):
    declaraciones=q.get('fuentes',[])
    h,e,c=(set(map(comuna,q.get(k,[]))) for k in ('H','E','C'))
    patrón='en topologia basal se afecta tambien a'
    return (q.get('código')=='CO-02' and q['curso']=='Automático' and q.get('certeza C') and e and c==e and
            adicional in h-e and any(patrón in normalizar(f.get('comentario')) and
                                     'afectada al momento de la falla' in normalizar(f.get('comentario'))
                                     for f in declaraciones))


def asignar(registro, pendientes, existentes):
    if set(registro)-set(pendientes) or set(registro.values())&set(existentes) or len(set(registro.values()))!=len(registro):
        raise ValueError('Registro interno incompatible con la entrega')
    último=max(int(x[3:]) for x in [*existentes,*registro.values()])
    for clave in pendientes:
        if clave not in registro:
            último+=1
            registro[clave]=f'CO-{último:03d}'
    return registro


def titular_ids(g2, diagnóstico, clave, c, comunas):
    d=[q['ID común'] for q in diagnóstico if identidad(q['identidad'])==clave and c in q['C25 acreditados']]
    if d:
        return set(d)
    return {x['ID CO'] for x in g2 if c in x['C25'] and clave in map(tuple,x['claves'])
            and comunas<=set(map(comuna,x['comunas']))}


def ensamblar(trabajo,h1,v6,modelo,aux,registro,eléctrico):
    qd=modelo['diagnóstico por DXQ']
    qs=list(qd.values())
    por_clave=defaultdict(list)
    q_por_fila=defaultdict(list)
    for q in qs:
        por_clave[identidad(q['identidad'])].append(q)
        for c in q['C25 acreditados']:
            q_por_fila[c].append(q)
    poblaciones=defaultdict(list)
    for c,r in trabajo.filas.items():
        poblaciones[contexto(r),episodio(r)].append(c)
    mapa_h=censar_h(trabajo,aux['rectificaciones'],aux['G3 V6'],qd)
    catálogo,conteos=catálogos(trabajo.filas,qs,trabajo.catalogo)
    sjs='C25-6729'
    k_nir=contexto(trabajo.filas[sjs])
    clave_nir='sin consulta original/'+'/'.join(k_nir)
    nuevos={clave_nir:{'clave':k_nir,'C25':[sjs],'curso':'Manual','origen':INTERNA,'código':'G1-C',
                      'pregunta':'¿Qué solicitud o pronunciamiento acreditado corresponde al coordinado 114 y paño 32851, y qué cobertura puede aplicarse al evento?',
                      'fuentes':['02 identificado, BO; H1 AO y vínculos del canon','CO-166 pertenece al coordinado 85']}}
    manual=aux['manuales']['fichas']
    final={c:dict(r) for c,r in v6.items()}
    hist=[]
    acciones=defaultdict(list)
    decisiones=defaultdict(list)
    luz, transferencias=[],[]
    explicaciones={}
    pendientes_por_fila=defaultdict(set)
    for c,r in v6.items():
        base=trabajo.filas[c]
        k,ep=contexto(base),episodio(base)
        vecinos=poblaciones[k,ep]
        cálculo={comuna(trabajo.filas[j]['Z']) for j in vecinos if trabajo.filas[j].get('Z')}
        texto=r['AO']
        if not texto or texto=='NO APLICA':
            continue
        alo=[]
        edits=False
        for t in segmentos(texto):
            m=RATIFICACIÓN.fullmatch(t)
            ql=next((q for q in q_por_fila[c] if q['código']=='CO-01' and
                     conjunto(m[1])==cálculo==set(map(comuna,q.get('H',[])))==set(map(comuna,q.get('E',[])))),None) if m else None
            antigua=AUSENCIA.fullmatch(t)
            nueva=EXPLÍCITA.fullmatch(t)
            tra=TRANSFERENCIA.fullmatch(t)
            ng=bool(antigua and TOPOLOGÍA.search(normalizar(antigua[2])))
            relativa=conjunto((antigua or nueva or tra)[1]) if antigua or nueva or tra else set()
            if ql:
                luz.append({'C25':c,'ID CO':ql['ID común'],'H':ql['H'],'C':sorted(cálculo),
                            'fuentes':ql['fuentes'],'consulta':ql['ID consulta'],'AO V6':t})
                acciones[c].append({'tipo':'CO-01 redundante','CO':[ql['ID común']],'cláusula':t})
                edits=True
                continue
            if tra:
                after=transferencia(relativa,catálogo)
                tr_q=[q for q in q_por_fila[c] if q.get('comuna consultada') and comuna(q['comuna consultada']) in relativa
                      and any(causal(f['literal'])=='CO-07' for f in q.get('fuentes',[]))]
                comprobadas={comuna(q['comuna consultada']) for q in tr_q}
                if relativa!=comprobadas:
                    raise ValueError(f'Transferencia sin causa literal exacta: {c}, {relativa-comprobadas}')
                transferencias.append({'C25':c,'CO':sorted({q['ID común'] for q in tr_q}),'comunas':sorted(relativa),
                                      'consultas':[q['ID consulta'] for q in tr_q],
                                      'fuentes':[q['fuentes'] for q in tr_q],'antes':t,'después':after})
                acciones[c].append({'tipo':'CO-07 editorial','CO':transferencias[-1]['CO'],'cláusula':t})
                edits|=t!=after
                t_f=after
            else:
                t_f=t
            presentes=cálculo&relativa
            revisión=None
            rel_q=[q for q in por_clave[k] if q.get('comuna consultada') and
                   comuna(q['comuna consultada']) in relativa and c in q['C25 acreditados']]
            if antigua and presentes and ng:
                restantes=relativa-presentes
                t_f=(f"Respecto a la falta de {'la comuna' if len(restantes)==1 else 'las comunas'} "
                     f"{lista(catálogo.get(a,a.upper()) for a in restantes)} la Empresa Distribuidora indica que "
                     f"{antigua[2].rstrip('.')}." if restantes else None)
                ids=titular_ids(aux['G2 V6'],qs,k,c,presentes)
                if not ids:
                    clave='falsa ausencia/'+'/'.join((*k,*map(str,ep)))
                    x=nuevos.setdefault(clave,{'clave':k,'episodio':ep,'curso':'Automático','C25':[],
                                               'origen':INTERNA,'código':FALSA,'fuentes':['02 identificado BO y 02A C25']})
                    x['C25'].append(c)
                    pendientes_por_fila[c].add(clave)
                acciones[c].append({'tipo':FALSA,'CO':sorted(ids),'cláusula':t,'retiradas':sorted(presentes)})
                revisión='Retiro de ausencia contradicha por C del mismo ámbito y episodio'
                edits=True
            elif presentes and (nueva or tra):
                ids={q['ID común'] for q in rel_q}
                if not ids:
                    ids={q['ID común'] for q in q_por_fila[c] if q['grupo']=='G3'}
                if not ids:
                    raise ValueError(f'Contradicción propia sin ficha técnica: {c}')
                for co in sorted(ids):
                    decisiones[co].append({'C25':c,'comunas':sorted(presentes),'cláusula':t,
                        'pregunta':f"¿Qué antecedente concilia el respaldo explícito y el registro de {lista(presentes)} en este mismo episodio?",
                        'fuentes':[q['fuentes'] for q in rel_q]})
                revisión='Manual por contradicción entre respaldo explícito y cálculo'
            elif ng:
                ids=set((r['AV'] or '').split(' | '))
                if ids & manual.keys():
                    revisión='Manual vigente. Se preserva la cláusula para decidir su propio alcance.'
                    if 'CO-255' in ids and 'florida' in relativa:
                        decisiones['CO-255'].append({'C25':c,'comunas':sorted(relativa),'cláusula':t,
                            'pregunta':'¿El antecedente territorial permite distinguir FLORIDA y LA FLORIDA para CANADA antes de su revisión de titularidad?',
                            'fuentes':['02 identificado BO y Z H1. Respuesta CO-255-01.']})
                elif k[4] in ('volcan','san jose de maipo') and relativa=={'pucon','villarrica'}:
                    clave='atribución histórica/'+'/'.join((*k,*map(str,ep)))
                    x=nuevos.setdefault(clave,{'clave':k,'episodio':ep,'C25':[],'curso':'Manual','origen':INTERNA,
                                               'código':HISTÓRICA,'fuentes':['02 identificado BO y mismos literales para dos identidades diferentes'],
                                               'pregunta':'¿Qué antecedente acredita que la mención de PUCÓN y VILLARRICA corresponde a este conjunto de registros del MAIPO y no a otro alimentador?'})
                    x['C25'].append(c)
                    pendientes_por_fila[c].add(clave)
                    revisión='Manual: atribución territorial incierta. El G2 de la fila no acredita esta ausencia.'
                else:
                    revisión='Se conserva el literal histórico de BO. C del mismo ámbito no lo contradice y no hay respuesta aplicable que lo sustituya.'
            if ng or revisión:
                otros=[q for q in por_clave[k] if c in q['C25 acreditados']]
                prev_h={str(f[1]) for q in otros for r in q.get('respuestas',[]) for f in r['Datos alineados']
                        if normalizar(f[0])=='universo de comunas declaradas' and f[1]}
                hist.append({'C25':c,'AO H1':h1[c]['AO'],'AO V6':texto,'clave':k,'episodio':ep,
                             'AV V6':r['AV'],'C':sorted(cálculo),'destinos del alcance':vecinos,
                             'H acreditada':sorted({z for q in por_clave[k] if c in q['C25 acreditados'] for z in q.get('H',[])}),
                             'H histórica literal':sorted(prev_h),
                             'otras consultas de la misma identidad':[{ 'ID':q['ID consulta'],'fuentes':q['fuentes']}
                                                                     for q in otros if q not in rel_q],
                             'comunas de la cláusula':sorted(relativa),'cláusula':t,'cláusula final':t_f,'decisión':revisión,
                             'consultas y respuestas':[{'ID consulta':q['ID consulta'],'fuentes':q['fuentes'],
                                                       'respuesta alineada':q.get('respuestas',[])} for q in rel_q],
                             'genérico':ng,'fuente histórica':'02 identificado BO cotejado por C25 con H1'})
            if t_f:
                alo.append(t_f)
        if edits:
            final[c]['AO']=' '.join(alo) or 'NO APLICA'
    for c,d in eléctrico.items():
        co=d['ID CO']
        if 'no se pronuncia' not in normalizar(final[c]['AO']) or v6[c]['AV']!=co:
            raise ValueError(f'Observación original discrepante para {co}, {c}')
        final[c]['AO']='Comentario CEN: Se recibió información de cobertura habitual de la Empresa Distribuidora; no ha sido posible acreditar su correspondencia con el alimentador de los registros de cálculo.'
        acciones[c].append({'tipo':'Precisión editorial Manual','CO':[co],'subestaciones':d})
    asignar(registro,nuevos,{c for r in v6.values() for c in (r['AV'] or '').split(' | ') if c})
    final[sjs]['AO']='Comentario CEN: No se ha acreditado una consulta original de Comunas correspondiente a este registro.'
    pendientes_por_fila[sjs].add(clave_nir)
    for k,x in nuevos.items():
        x['ID CO']=registro[k]
        x['C25']=sorted(set(x['C25']))
    manuales_c25=defaultdict(set)
    for co, ds in decisiones.items():
        for x in ds:
            manuales_c25[x['C25']].add(co)
    for c,r in final.items():
        if r==v6[c] and not pendientes_por_fila[c] and not manuales_c25[c]:
            continue
        ids=set((r['AV'] or '').split(' | '))-{''}
        códigos=set((r['BB'] or '').split(' | '))-{''}
        for a in acciones[c]:
            if a['tipo']==FALSA:
                códigos.add(FALSA)
                ids.update(a['CO'])
        for clave in pendientes_por_fila[c]:
            x=nuevos[clave]
            ids.add(x['ID CO'])
            códigos.add(x['código'])
            if x['curso']=='Manual':
                manuales_c25[c].add(x['ID CO'])
        if manuales_c25[c]:
            r['BC']='Manual'
        elif not r['BC']:
            r['BC']='Automático'
        if not ids or not códigos:
            raise ValueError(f'Intervención sin CO acreditado: {c}')
        r.update(AV=' | '.join(sorted(ids)),BB=' | '.join(sorted(códigos)),BE=h1[c]['AO'],
                 BD='APLICADO' if r['AO']!=h1[c]['AO'] else 'NO APLICADO')
    for x in hist:
        c=x['C25']
        x.update({'AO V7':final[c]['AO'],'AV V7':final[c]['AV'],'curso V7':final[c]['BC']})
    return final, {'nuevos':nuevos,'manual adicional':decisiones,'electrico':eléctrico,'históricos':hist,
                  'homologaciones':conteos,'H':mapa_h,'nuevas coberturas':nuevas_coberturas(mapa_h),
                  'CO-01':luz,'CO-07':transferencias,'actuaciones':acciones}
