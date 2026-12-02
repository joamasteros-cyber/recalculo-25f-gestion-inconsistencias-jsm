"""Evaluación H2.1 sobre las relaciones y los literales verificados en H1."""
from collections import defaultdict
import re

from hito1.comunas_v5 import ALIAS, clave_diff, norm_comuna
from hito1.comunas_v8 import carta_basal, interpretar_comentario_completo
from hito1.diagnostico import normalizar
from hito1.exportacion_v6 import valores_json
from hito1.negocio_v8 import Fuentes

from .comentarios_co import alcances, causal, componer_co, lista, municipios, preparar_g2, preparar_g3

AUTO = 'Automático'
MANUAL = 'Manual'
INSUF = 'Insuficiente'
PEND = 'Pendiente'
G3A = {
    'CO-048': ('3512','30605'), 'CO-079': ('3326','29260'), 'CO-080': ('3326','29259'),
    'CO-155': ('1018','4602'), 'CO-217': ('3187','30655'), 'CO-263': ('976','33424'),
    'CO-850': ('434','14133'),
}
G2A = {('ALEMANIA','temuco'): ('389','3512','30605','CO-048'),
       ('LLUTA','arica'): ('1924','3187','30655','CO-217')}
G2B = {('JULIO BUSCHMANN','puerto varas'): ('TREBOL SUR','509','1413','15335'),
       ('PURRANQUE CENTRO','puerto montt'): ('CRUCERO','521','1177','14247')}
EXCEPCIONES = {
    'CO-054-01':('G1-A',MANUAL,'Conciliar titularidad de NINQUIHUE y registros LD. Sólo evaluar RE de CGE en COCHARCAS.'),
    'CO-132-01':('G1-A',MANUAL,'Conciliar titularidad de LONCOCHE. Evaluar HUISCAPI como candidato CGE en la misma S/E.'),
    'CO-255-01':('G1-A',MANUAL,'Conciliar titularidad de CANADA. Sólo evaluar RE de CGE en SANTA RAQUEL.'),
    'CO-187-01':('G1-B',INSUF,'ARICA no responde por la ficha PANAMERICANA/FRONTERA/CERRILLOS. Revisar homonimia LD.'),
    'CO-209-01':('G1-B',INSUF,'S/E ANDALIEN/CONCEPCION no responde por PUENTE ALTO (TEC)/CAMILO HENRIQUEZ. Revisar homonimia LD.'),
    'CO-002-01':('G1-C',PEND,'Recuperar pronunciamiento de LA OBRA y conciliar la reserva de paño antes de actuar.'),
    'CO-282-01':('G3-B',MANUAL,'¿Basta el respaldo vigente de QUILPUE o corresponde recuperar una respuesta, complementarlo o evaluar afectación?'),
    'CO-285-01':('G3-C',MANUAL,'¿Incorporar, rectificar o abrir el RE de PUCHUNCAVI? Conciliar 2,87 MW, tres clientes y CPPH 0 sin duplicarlos.'),
}
CAMPOS_IDENTIDAD = ('ID Dx','Subestación','Barra','Paño','Alimentador')


def identidad(r):
    return tuple(str(r[k]) for k in CAMPOS_IDENTIDAD[:-1]) + (normalizar(r['Alimentador']),)


def contexto(r):
    return tuple(str(r.get(k)) for k in ('H','AG','G','D')) + (normalizar(r.get('E')),)


def componentes(s):
    return set(s.split(' | ')) if s else set()


def comparacion(h, e, c, ausencias, completo):
    return [
        (tipo,comuna,respaldada) for tipo,cs,f in (
            ('Faltante',h-c,lambda x: x in ausencias or completo and x not in e),
            ('Sobrante',c-h,lambda x: x in e),
            ('Afectación informada ausente',e-c,lambda x: False),
        ) for comuna in sorted(cs) if tipo != 'Faltante' or comuna not in e
        for respaldada in (f(comuna),)
    ]


def leer_g1(t, catalogo, carta):
    fuentes = t['fuentes']
    h = set(t['H'])
    comentario = fuentes[0].get('comentario') if len(fuentes)==1 else None
    original = fuentes[0].get('literal') if len(fuentes)==1 else None
    lectura = interpretar_comentario_completo(original, comentario, catalogo) or {}
    n = normalizar(comentario)
    fund = lectura.get('tipo','Listado habitual declarado en G1')
    meta = dict(carta) if any('/Enel/' in f['fuente'] for f in fuentes) else {
        'temporalidad':'Cobertura habitual declarada; vigencia histórica por confirmar',
        'vigencia técnica':'No informada',
    }
    # El patrón de exclusión reconoce la comuna afirmada, no todo el precargado.
    e = set(lectura.get('evento declarado',()))
    if fund.startswith('Exclusión'):
        e -= set(lectura['H'])
    elif not lectura:
        e = set()
    parcial = bool(re.search(r'\b(?:parcial|sigue pendiente|por confirmar|falta confirmar|en revision)\b',n))
    completo = not parcial and (
        fund.startswith('Listado basal explícito')
        or fund.startswith('Adición') and t['ID consulta']=='CO-338-01' and len(e)==1
    )
    ausencias = set()
    if comentario and not lectura:
        for frase in re.split(r'[.;\n]+',comentario):
            af = re.search(r'\b(?:se (?:ratifica|confirma|informa) )?afectaci[oó]n(?: efectiva)? en (?:las comunas de |la comuna de )?(.+)$', frase, re.I)
            neg = re.search(r'^(?:no hubo|se descarta) afectaci[oó]n en (?:las comunas de |la comuna de )?(.+)$', frase.strip(), re.I)
            if af and not re.search(r'\bno\b',normalizar(frase)):
                e |= municipios(af[1],catalogo)
            if neg:
                ausencias |= municipios(neg[1],catalogo)
        fecha = re.search(r'\b(?:vigente|vigentes|topol[oó]gica vigente).{0,25}(25[-/]02[-/]2025)\b',comentario,re.I)
        if fecha:
            meta.update({'temporalidad':'Cobertura expresamente referida al 25-F','vigencia técnica':'2025-02-25'})
    if lectura.get('H') and not lectura.get('reserva'):
        h = set(lectura['H'])
    if e & ausencias:
        lectura['reserva'] = 'Afirmación y negación de afectación para la misma comuna'
    return h, e, ausencias, completo, fund, meta, lectura.get('reserva')


def respaldo_g1(dif, h, e, c, particular):
    sentido, comuna, _ = dif
    nombre = comuna.upper()
    if sentido=='Faltante':
        de = f'Respecto a la falta de la comuna {nombre} la Empresa Distribuidora indica que el alimentador abastece habitualmente {lista(h)}.'
        if particular and e:
            return de[:-1]+f', habiendo resultado afectada únicamente la comuna de {lista(e)} durante el evento.'
        if e:
            return de+f' La respuesta identifica afectación de {lista(e)} al momento del evento y sustenta la ausencia de {nombre}.'
        return de+f' La respuesta indica expresamente que {nombre} no resultó afectada.'
    return (f'Respecto a los consumos asociados a la comuna adicional {nombre}, la Empresa Distribuidora indica que '
            'esta comuna resultó afectada durante el evento y está fuera de la cobertura habitual informada. '
            f'El listado habitual interpretado es {lista(h)}. En el cálculo figuran consumos de {lista(c)}.')


def alcance_g3a(permitidos, universo, bd, comunas, consultada, general, instantes=()):
    """Acredita conjuntos completos, por ficha o por disponibilidad expresa."""
    por_episodio = defaultdict(set)
    for c in universo:
        por_episodio[bd[c].get('V')].add(c)
    grupos = [universo] if general and permitidos==universo else [
        cs for instante,cs in por_episodio.items() if instante in instantes and cs<=permitidos
    ]
    aprobados=set()
    for cs in grupos:
        c_ = {norm_comuna(bd[x]['Z']) for x in cs}
        if c_==comunas and consultada not in c_:
            aprobados |= cs
    return aprobados


def evidencia_respuesta(traza, rs):
    return {'fuentes': traza.get('fuentes',traza.get('causales',[])),
            'respuestas':rs, 'identidad':{k:traza[k] for k in CAMPOS_IDENTIDAD},
            'carta':traza.get('carta y procedencia'), 'precisión separada':traza.get('precisión separada')}


class Comunas:
    leer_listado = staticmethod(leer_g1)

    def alcance_especial(self, grupo, universo, declarados, comuna, respuestas):
        return alcance_g3a(grupo,universo,self.filas,declarados,comuna,general=True)

    def retractada(self, respuestas, comuna):
        return False

    def __init__(self, canon, filas, fuentes, vinculos):
        self.canon = canon
        self.filas = filas
        self.fuentes = Fuentes(fuentes)
        self.vinculos = vinculos
        self.q = {q['DXQ']:q for q in canon['consultas'] if q['Eje']=='Comunas'}
        self.prep = {p['DXQ']:p for p in canon['preparación potencial por DXQ']}
        self.respuestas = defaultdict(list)
        self.por_ficha = defaultdict(set)
        self.acciones = defaultdict(list)
        self.diagnostico = {}
        self.g2 = []
        self.inventario = []
        self.consultas = {}
        self.carta = carta_basal(self.fuentes)
        for r in canon['respuesta literal y excepciones']:
            if r.get('DXQ') in self.q and r.get('Datos alineados'):
                self.fuentes.confirmar(r)
                self.respuestas[r['DXQ']].append(r)
        self.catalogo = {norm_comuna(r['Z']):str(r['Z']).strip().upper() for r in filas.values() if r.get('Z')}
        self.catalogo.update({norm_comuna(x['Comuna']):x['Comuna'].upper() for x in canon['comunas']['G2']})
        for t in canon['comunas']['trazas G1']:
            self.catalogo.update({x:x.upper() for x in t['H'] if x not in self.catalogo})
        for t in canon['comunas']['G3']:
            self.catalogo.setdefault(norm_comuna(t['comuna consultada']), t['comuna consultada'].upper())
        self.catalogo.update({v:v.upper() for v in ALIAS.values() if v not in self.catalogo})
        self.g3_indice = {(identidad(t),norm_comuna(t['comuna consultada'])):t for t in canon['comunas']['G3']}
        self.g2_indice = {(identidad(t),norm_comuna(t['Comuna'])):t for t in canon['comunas']['G2']}
        for c,r in filas.items():
            self.por_ficha[contexto(r)].add(c)

    def incluir(self, t, grupo, código, curso, destinos, reservas=None, **extra):
        q = self.q[t['DXQ']]
        x = {'grupo':grupo,'código':código,'curso':curso, 'DXQ':t['DXQ'],'ID consulta':t['ID consulta'],
             'DXI':t['DXI'],'ID común':t['ID común'],'Dx':t['Dx'],'Alimentador':t['Alimentador'],
             'recepción':q['recepción'],'curso H1':q['Respuesta'],
             'preparación H1':self.prep.get(t['DXQ'],{}).get('estado'),
             'C25 acreditados':sorted(destinos),'reservas':reservas or {},
             **evidencia_respuesta(t,self.respuestas[t['DXQ']]), **extra}
        x['vínculos canónicos'] = self.vinculos[t['DXQ']]
        x['filas de cálculo'] = {c:valores_json(self.filas[c]) for c in sorted(destinos)}
        self.diagnostico[t['DXQ']] = x
        return x

    def acción(self, ficha, c, tipo, **extra):
        movimiento = {k:ficha[k] for k in ('grupo','código','curso','Dx','Alimentador')}
        movimiento.update({k:ficha[k] for k in ('DXQ','DXI','ID consulta','ID común','Referencia','Origen') if k in ficha})
        self.acciones[c].append({**movimiento,'acción':tipo,**extra})

    def seguimiento(self, t, diferencia=None, datos=None, motivo=None):
        h = datos.get('H',[]) if datos else []
        c = datos.get('C',[]) if datos else []
        g,comm = diferencia[:2] if diferencia else ('Seguimiento documental','')
        historial = self.g3_indice.get((identidad(t),comm))
        if not diferencia or (historial and self.q[historial['DXQ']]['recepción']=='Pendiente'):
            existente = historial or t
            id_ = existente['ID consulta']
            dxq = existente['DXQ']
        else:
            id_ = clave_diff('H2.1-'+t['DXI'],g,comm)
            dxq = None
        registro = {'ID consulta':id_, 'DXQ emitido':dxq,'ID común':t['ID común'],'DXI':t['DXI'],
                    'DXQ antecedente':t['DXQ'],'Dx':t['Dx'],'Identidad':{k:t[k] for k in CAMPOS_IDENTIDAD},
                    'tipo':g,'comuna':comm.upper(),'H':sorted(h),'C':sorted(c),'certeza C':datos.get('certeza C') if datos else None,
                    'temporalidad':datos.get('temporalidad','') if datos else '',
                    'estado':'Seguimiento histórico' if dxq else 'Borrador preparado','motivo':motivo}
        if id_ in self.consultas and self.consultas[id_] != registro:
            prev = self.consultas[id_]
            if prev['DXQ emitido']!=dxq:
                raise ValueError(f'Colisión de clave de consulta {id_}')
            prev.setdefault('relaciones',[]).append(t['DXQ'])
        else:
            self.consultas[id_] = registro
        return id_

    def excepción(self, t, destinos, reservas):
        code, curso, motivo = EXCEPCIONES[t['ID consulta']]
        x = self.incluir(t,code[:2],code,curso,destinos,reservas,motivo=motivo)
        if code in ('G1-A','G1-B'):
            registro = min(destinos,default=None)
            opciones = [r for r in self.filas.values() if r.get('I')=='RE' and
                        (str(r.get('H')), str(r.get('AG')))==identidad(t)[:2]]
            x['LD alcance'] = {k:v for k,v in x['filas de cálculo'].items() if v.get('I')=='LD'}
            x['RE a evaluar en misma distribuidora y subestación'] = [
                valores_json(r) for r in opciones if normalizar(r.get('E'))!=identidad(t)[-1]]
            x['parámetros a cotejar'] = 'Barra, cobertura, comuna, horas, mecanismos, estándares, potencia y EnS de referencia; evitar nuevas brechas.'
            if registro:
                x['contexto'] = registro
        if self.q[t['DXQ']]['recepción']=='Pendiente':
            x['consultas adicionales'] = [self.seguimiento(t,motivo=motivo)]
        for c in destinos:
            self.acción(x,c,curso,motivo=motivo)
        return x

    def g1(self,t):
        q = self.q[t['DXQ']]
        origen = {f['C25'] for f in t['filas de cálculo']}
        identidad_q = identidad(t)
        destinos = origen & self.por_ficha[identidad_q]
        reservas = {c:'Identidad de cálculo fuera de la ficha emitida' for c in sorted(origen-destinos)}
        if t['ID consulta'] in EXCEPCIONES:
            return self.excepción(t,destinos,reservas)
        h,e,ausencias,completo,fund,meta,reserva = self.leer_listado(t,self.catalogo,self.carta)
        c = {norm_comuna(self.filas[i]['Z']) for i in destinos if self.filas[i].get('Z')}
        certeza_c = bool(destinos) and self.por_ficha[identidad_q]==destinos and c==set(t['C'])
        if q['Respuesta']!='Automático potencial' or not h or reserva:
            return self.incluir(t,'G1','G1-C',MANUAL,destinos,reservas,motivo=reserva or t['estado'])
        diferencias = comparacion(h,e,c,ausencias,completo) if certeza_c else []
        código = {'Adición habitual explícita':'CO-02','Exclusión habitual explícita':'CO-03',
                  'Listado basal explícito':'CO-04'}.get(fund,'CO-05' if diferencias else 'CO-01')
        x = self.incluir(t,'G1',código,AUTO,destinos,reservas,H=sorted(h),E=sorted(e),C=sorted(c),
                         **{'E exhaustiva':completo,'no afectación expresa':sorted(ausencias),'certeza C':certeza_c,
                            'fundamento H':fund,'comparaciones reservadas':[] if certeza_c else sorted((h|e)^c),
                            'motivo':'Listado habitual acreditado. Resolver la observación G1 y gestionar las diferencias con su propia evidencia.',
                            **meta})
        if not certeza_c:
            x['reservas']['conjunto'] = 'C incompleto o identidad discrepante; no concluir afectación faltante'
        x['consultas adicionales'] = []
        textos = []
        for tipo,comuna,respaldada in diferencias:
            hist_g2 = self.g2_indice.get((identidad_q,comuna)) if tipo=='Sobrante' else None
            hist_g3 = self.g3_indice.get((identidad_q,comuna)) if tipo!='Sobrante' else None
            tratado_g3 = bool(hist_g3 and any(a['acción'] in ('Ratificación','Incorporación','Sustitución')
                              for aa in self.acciones.values() for a in aa if a.get('DXQ')==hist_g3['DXQ']))
            motivo = 'Respaldo acreditado en G1' if respaldada else 'Requiere pronunciamiento'
            registro = {'DXQ':t['DXQ'],'DXI':t['DXI'],'ID consulta':t['ID consulta'],'tipo':tipo,'comuna':comuna,
                        'H':sorted(h),'E':sorted(e),'C':sorted(c),'temporalidad':x['temporalidad'],
                        'C25':sorted(destinos),'ficha':x['identidad'],'fuentes':x['fuentes']}
            if respaldada:
                textos.append(respaldo_g1((tipo,comuna,respaldada),h,e,c,t['ID consulta']=='CO-338-01'))
            elif hist_g2:
                motivo = 'G2 histórico cerrado metodológicamente'
                registro['G2 histórico']=hist_g2['Referencia']
            elif tratado_g3 and tipo=='Faltante':
                motivo = 'Ya respaldada por consulta G3 acreditada'
                registro['G3 histórico']=hist_g3['ID consulta']
            else:
                consulta = self.seguimiento(t,(tipo,comuna),x,motivo)
                registro['gestión']=consulta
                x['consultas adicionales'].append(consulta)
            self.inventario.append({**registro,'decisión':motivo})
        for id_ in sorted(destinos):
            r = self.filas[id_]
            coincidencias = [(i,part) for i,part,tipo,_ in alcances(r.get('CO'),self.catalogo) if tipo=='G1']
            respaldo = ' '.join(textos)
            if len(coincidencias)==1:
                self.acción(x,id_,'Retiro G1',**{'cláusula índice':coincidencias[0][0],'cláusula':coincidencias[0][1],
                                               'respaldo':respaldo})
            elif not coincidencias and isinstance(r.get('CO'),str) and r['CO'].strip() and 'no se pronuncia' not in normalizar(r['CO']):
                self.acción(x,id_,'Incorporación G1' if respaldo else 'G1 ya ausente',respaldo=respaldo)
            else:
                x['reservas'][id_] = 'Comentario G1 vacío, repetido o inseparable'
                self.acción(x,id_,'Reserva',motivo=x['reservas'][id_])
        return x

    def g3(self,t):
        q = self.q[t['DXQ']]
        origen = set(t['destinos acreditados'])
        pendientes = set(t['reservas'])
        k = identidad(t)
        c = norm_comuna(t['comuna consultada'])
        destinos = {x for x in origen if contexto(self.filas[x])==k}
        reservas = {x:'Candidato fuera de la identidad autorizada' for x in sorted((pendientes|origen)-destinos)}
        if t['ID consulta'] in EXCEPCIONES:
            return self.excepción(t,destinos,reservas)
        rs = self.respuestas[t['DXQ']]
        afirmación = any(r.get('Afectación real') for r in rs)
        causales = {causal(r['literal']) for r in t['causales'] if r['clase']=='Automático potencial'}
        aprobado = len(causales)==1 and None not in causales and q['recepción']=='Acreditada' and not afirmación and not self.retractada(rs,c)
        tipo = next(iter(causales)) if aprobado else None
        regla = None
        if tipo and t['ID común'] in G3A:
            barra,paño = G3A[t['ID común']]
            nueva = (k[0],k[1],barra,paño,k[-1])
            grupo = set(pendientes) & self.por_ficha[nueva]
            emite = self.vinculos[t['DXQ']]
            compuestos = {l['referencia_C25'] for l in emite if l.get('diferencias ficha G3')
                           and set(l['diferencias ficha G3'].split(' | ')) <= {'Barra','Paño'}}
            # El conjunto de cálculo precargado se contrasta con el alcance completo de la ficha.
            declarados = {norm_comuna(x.strip()) for r in rs for f in r['Datos alineados']
                          if normalizar(f[0])=='comunas presentes en el calculo' and f[1] is not None
                          for x in re.split(r'[;,/]',str(f[1]))}
            a = self.alcance_especial(grupo & compuestos,self.por_ficha[nueva],declarados,c,rs)
            if a:
                destinos |= a
                for x in a:
                    reservas.pop(x,None)
                regla = 'G3-A'
        código = 'CO-06A' if tipo=='topológica' else tipo or 'G3-B'
        x=self.incluir(t,'G3',código,AUTO if tipo else MANUAL,destinos,reservas,
                       **{'comuna consultada':c,'correspondencia':regla,'motivo':
                          'Causal y alcance acreditados' if tipo else 'Causal única suficiente sin afectación positiva pendiente de acreditar'})
        for id_ in sorted(destinos):
            operación, índice, clause = preparar_g3(self.filas[id_].get('CO'),c,tipo,self.catalogo) if tipo else (MANUAL,None,x['motivo'])
            cód = 'CO-06B' if tipo=='topológica' and operación=='Incorporación' else código
            if operación=='Reserva':
                x['reservas'][id_] = clause
            self.acción({**x,'código':cód},id_,operación,**{'cláusula índice':índice,'cláusula':clause,
                       'causal':tipo,'comuna':c,'correspondencia':regla})
        return x

    def g2_historico(self,t):
        k = identidad(t)
        c = norm_comuna(t['Comuna'])
        nombre=t['Alimentador']
        origen=componentes(t['Registros acreditados'])
        referencias=componentes(t['Referencias de origen'])
        destinos=origen & self.por_ficha[k]
        regla = 'G2 exacta'
        if clave := G2A.get((nombre,c)):
            sub,barra,paño,padre=clave
            confirmados={v for x in self.diagnostico.values() if x['ID común']==padre and x.get('correspondencia')=='G3-A'
                         for v in x['C25 acreditados']}
            destinos |= referencias & self.por_ficha[k[0],sub,barra,paño,k[-1]] & confirmados
            regla='G2-A'
        if clave := G2B.get((nombre,c)):
            nuevo,sub,barra,paño=clave
            assert (sub,barra,paño)==k[1:4]
            destinos |= referencias & self.por_ficha[k[0],sub,barra,paño,normalizar(nuevo)]
            regla='G2-B'
        x = {**t,'DXI':t['DXI histórico'],'grupo':'G2','código':'CO-09','curso':AUTO,
             'correspondencia':regla,'C25 acreditados':sorted(destinos),'C25 de contexto excluidos':[],
             'reservas':{}}
        for y in sorted(referencias-destinos):
            if y=='C25-6320' and t['Referencia']=='GC-E3BF569A21':
                x['C25 de contexto excluidos'].append(y)
            else:
                x['reservas'][y]='Destino no acreditado para esta diferencia'
        self.g2.append(x)
        for id_ in sorted(destinos):
            r=self.filas[id_]
            literal=t.get('Comuna literal de la observación')
            if norm_comuna(r['Z'])!=c or literal and r['G']!=1004:
                x['reservas'][id_]='Comuna física o barra no acreditada para el alcance histórico'
                self.acción(x,id_,'Reserva',motivo=x['reservas'][id_],comuna=c)
                continue
            operación, índice, clause = preparar_g2(r.get('CO'),c,self.catalogo,literal)
            if operación=='Reserva':
                x['reservas'][id_] = clause
            self.acción(x,id_,operación,**{'cláusula índice':índice,'cláusula':clause,
                       'comuna':c,'literal acreditado':norm_comuna(literal) if literal else None,
                       'correspondencia':regla,'identidad histórica':dict(zip(CAMPOS_IDENTIDAD,k))})
        return x

    def ejecutar(self):
        co=self.canon['comunas']
        for t in co['G3']:
            self.g3(t)
        for t in co['G2']:
            self.g2_historico(t)
        for t in co['trazas G1']:
            self.g1(t)
        plan={}
        for c,acciones in sorted(self.acciones.items()):
            antes=self.filas[c].get('CO')
            orden=sorted(acciones,key=lambda a:(a['grupo'],a['código'],a.get('DXQ',a.get('Referencia',''))))
            try:
                después=componer_co(antes,orden,self.catalogo)
            except ValueError as exc:
                después=antes
                for a in orden:
                    a.update({'acción original':a['acción'],'acción':'Reserva','motivo':str(exc)})
            plan[c]={'antes':antes,'después':después,'acciones':orden}
            for movimiento in orden:
                if movimiento['acción']=='Reserva':
                    dxq=movimiento.get('DXQ')
                    fuente=self.diagnostico[dxq] if dxq else next(x for x in self.g2 if x['Referencia']==movimiento['Referencia'])
                    fuente['reservas'].setdefault(c,movimiento.get('motivo') or movimiento.get('cláusula'))
        return plan
