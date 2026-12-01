"""Listado habitual, diferencias históricas y respaldo de una comuna consultada."""

from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import json
import re

from .diagnostico import AUTO, INSUF, MANUAL, PENDIENTE, normalizar, sustantivo


ANTECEDENTES = (
    '01 Listado habitual consolidado.xlsx',
    '02 Nuevas inconsistencias de comunas.xlsx',
    '03 Diferencias sobrantes históricas.xlsx',
)
ALIAS = {'til til':'tiltil', 'alto biobio':'alto bio bio', 'san vicente de tagua tagua':'san vicente'}
HOMONIMOS = {
    'CO-187': 'Contrastar FRONTERA de Panamericana/Cerrillos con el homónimo de Arica',
    'CO-209': 'Contrastar CAMILO HENRÍQUEZ de Puente Alto con la subestación Andalién y Concepción',
}
CAUSAL_REFERENCIAL = normalizar(
    'La comuna no correspondía a la cobertura efectiva del alimentador, '
    'debido a que la declaración anterior era referencial o se encontraba desactualizada.'
)


def norm_comuna(s):
    n = normalizar(s)
    return ALIAS.get(n,n)


def ficha(u):
    k = json.loads(u['clave_natural_al_corte'])
    return tuple(str(x) for x in k[:4]) + (normalizar(k[4]),)


def g2_comunas(u):
    return tuple(x.strip() for x in u['descripcion'].split(': comunas adicionales ',1)[1].split(','))


def localizar(r):
    return f"{r['Archivo']} › {r['Hoja']}!{r['Fila']}"


def campo(r, prefijo, indice=2):
    return next((x[indice] for x in r.get('Datos alineados',[])
                 if normalizar(x[0]).startswith(prefijo)),None)


def clave_diff(id_, direccion, comuna):
    return 'GC-'+sha256(f'{id_}|{direccion}|{comuna}'.encode()).hexdigest()[:10].upper()


def homologar(literal, catalogo, guion=False):
    if not sustantivo(literal):
        return (), ('Listado ausente',)
    n = norm_comuna(literal)
    if n in catalogo:
        return (n,), ()
    @lru_cache(None)
    def separar(p):
        p = p.strip()
        if norm_comuna(p) in catalogo:
            return {(norm_comuna(p),)}
        opciones = set()
        delimitador = r'[;,/\n]|\s+(?:y|e)\s+'
        if guion:
            delimitador += r'|\s+[-–—]\s+'
        for m in re.finditer(delimitador,p,re.I):
            if not p[:m.start()].strip() or not p[m.end():].strip():
                continue
            for a in separar(p[:m.start()]):
                for b in separar(p[m.end():]):
                    opciones.add(a+b)
        return opciones
    grupos = {tuple(sorted(set(g))) for g in separar(str(literal).strip())}
    if len(grupos) != 1:
        return (), ('Listado parcial o término sin homologación inequívoca',)
    return grupos.pop(), ()


def diagnosticar_comunas(unidades, consultas, por_q, registros, puente, filas, ids, guion=False):
    grupos = defaultdict(dict)
    for d,u in unidades.items():
        if u['eje']=='2':
            grupos[u['subtipo']][d]=u
    historico = {}
    for t,us in grupos.items():
        for d,u in us.items():
            historico.setdefault(ficha(u),defaultdict(set))[t].add(d)
    por_caso = defaultdict(list)
    por_consulta = defaultdict(list)
    for p in puente:
        if p['eje']=='2':
            por_caso[p['id_inconsistencia']].append(p)
            por_consulta[p['id_consulta']].append(p)
    nombres = {norm_comuna(r[54]):str(r[54]).strip().upper() for r in filas.values()
               if r[54] and re.fullmatch(r'[A-Za-zÁÉÍÓÚÜÑáéíóúüñ .-]+',str(r[54]).strip())
               and norm_comuna(r[54]) not in ('no aplica','sin informacion','sin comuna')}
    for u in grupos['G2'].values():
        for c in g2_comunas(u):
            nombres.setdefault(norm_comuna(c),c)
    for q in consultas.values():
        if q['id_inconsistencia_confirmada'] in grupos['G3']:
            c=json.loads(q['clave_consulta_al_corte'])[-1]
            nombres.setdefault(norm_comuna(c),c)
    # La base SEC completa aporta nombres de los cinco cortes del libro.
    nombres.update({x:x.upper() for x in ALIAS.values() if x not in nombres})
    respuesta = []
    difs = []
    sobrantes = []
    g3 = []
    internos = []
    def claves_usadas(k):
        h=historico[k]
        return {' | '.join(sorted(ids[d] for d in ds)) for ds in h.values()}

    for q,a in sorted(consultas.items()):
        d = a['id_inconsistencia_confirmada']
        subtipo = unidades[d]['subtipo'] if d else ''
        if subtipo not in ('G1a','G1b','G3'):
            continue
        u = unidades[d]
        k = ficha(u)
        m = por_q[q]
        common = {'DXI':d,'DXQ':q,'ID común':ids[d],'ID consulta':ids[q],'Dx':u['empresa'],
                  'ID Dx':k[0],'Subestación':k[1],'Barra':k[2],'Paño':k[3],'Alimentador':json.loads(u['clave_natural_al_corte'])[4]}
        rs = registros[q]
        if subtipo == 'G3':
            c = json.loads(a['clave_consulta_al_corte'])[-1]
            evidencias = []
            for r in rs:
                causal = campo(r,'justificacion distribuidora')
                alcance = campo(r,'comunas faltantes')
                p = campo(r,'comunas afectadas')
                if (not r['Afectación real'] and norm_comuna(alcance)==norm_comuna(c)
                        and (not sustantivo(p) or norm_comuna(p)==norm_comuna(c))
                        and normalizar(causal)==CAUSAL_REFERENCIAL and r['Clase']!=PENDIENTE):
                    r['Clase'] = AUTO
                    r['Regla'] = 'COM-G3-CAUSAL'
                    r['Acción'] = 'Proponer respaldo de ausencia específico de la comuna'
                if sustantivo(causal):
                    evidencias.append({'literal':causal,'fuente':localizar(r),'clase':r['Clase']})
            if evidencias and any(r['Regla']=='COM-G3-CAUSAL' for r in rs):
                if rs and all(r['Clase'] in (AUTO,PENDIENTE) for r in rs):
                    m.update(Respuesta=AUTO,Reglas=['COM-G3-CAUSAL'])
            g3.append({**common,'comuna consultada':c,'respuesta':m['Respuesta'],'causales':evidencias,
                       'destinos acreditados':sorted({p['referencia_C25'] for p in por_consulta[q] if p['materializado']}),
                       'reservas':sorted({p['referencia_C25'] for p in por_consulta[q]
                                          if p['referencia_C25'] and not p['materializado']})})
            continue

        c = {norm_comuna(p['Comuna base']) for p in por_consulta[q] if p['materializado']
             and norm_comuna(p['Comuna base']) in nombres}
        evidencia = [{'literal':campo(r,'listado comunas'),'comentario':campo(r,'comentario distribuidora'),
                      'fuente':localizar(r)} for r in rs if r['Hoja']!='PDF']
        con_listado = [e for e in evidencia if sustantivo(e['literal'])]
        traducidas = [homologar(e['literal'],nombres,guion) for e in con_listado]
        colecciones = {x for x,err in traducidas if not err}
        h = set(next(iter(colecciones))) if len(colecciones)==1 and all(not e for _,e in traducidas) else set()
        reserva = HOMONIMOS.get(ids[d],'')
        if 'Atribución del alimentador cuestionada' in m['Alertas']:
            reserva = 'La Dx niega su atribución; la ficha tiene antecedentes en el cálculo'
        elif not c and con_listado:
            reserva = 'Ficha sin conjunto de cálculo acreditado'
        elif len(colecciones)>1:
            reserva = 'Listados distintos para la misma ficha en las respuestas'
        elif con_listado and not h and not reserva:
            reserva = 'Listado pendiente de interpretación o homologación inequívoca'
        if h and not reserva:
            nueva = AUTO
            regla = 'COM-G1-LISTADO'
        elif reserva:
            nueva = MANUAL
            regla = 'COM-ATR' if 'Atribución del alimentador cuestionada' in m['Alertas'] else 'COM-G1-RESERVA'
        elif m['Respuesta']!=PENDIENTE:
            nueva, regla = INSUF,'COM-G1-FALTA'
        else:
            nueva, regla = PENDIENTE,'COM-G1'
        m.update(Respuesta=nueva,Reglas=[regla])
        if nueva==AUTO and h!=c:
            m['Alertas'] = sorted(set(m['Alertas'])|{'Diferencia de cobertura habitual archivada por separado'})
        for r in rs:
            if r['Hoja']!='PDF' and r['Clase']!=PENDIENTE:
                r['Clase'],r['Regla']=nueva,regla
                if nueva==INSUF:
                    r['Brechas']=['Listado habitual de comunas']
        stat = 'Listado homologado' if h and not reserva else reserva or ('Sin pronunciamiento' if nueva==PENDIENTE else 'Listado faltante')
        for comun in sorted(h) or ['']:
            respuesta.append({**common,'Comuna':nombres.get(comun,''),'Listado literal':' | '.join(str(e['literal']) for e in con_listado),
                              'Fuente':' | '.join(e['fuente'] for e in evidencia),
                              'Resultado':stat})
        internos.append({**common,'respuesta':nueva,'estado':stat,'fuentes':evidencia,'H':sorted(h),'C':sorted(c),
                         'intersección':sorted(h&c),'identidades históricas relacionadas':sorted(claves_usadas(k)),
                         'filas de cálculo':[{'C25':p['referencia_C25'],'comuna':p['Comuna base'],
                                              'comentario vigente':p['BO']} for p in por_consulta[q] if p['materializado']],
                         'condición futura':'Retirar únicamente la observación de falta de listado tras validar ficha y listado' if nueva==AUTO else reserva})
        if h and not reserva:
            conocidas_g2 = {norm_comuna(c_) for id_ in historico[k].get('G2',()) for c_ in g2_comunas(unidades[id_])}
            conocidas_g3 = {norm_comuna(json.loads(x['clave_consulta_al_corte'])[-1]) for x in consultas.values()
                              if x['id_inconsistencia_confirmada'] in historico[k].get('G3',())}
            for sentido, cs, conocidas in [('Faltante',h-c,conocidas_g3),('Sobrante',c-h,conocidas_g2)]:
                for cc in sorted(cs):
                    difs.append({**common,'Referencia':clave_diff(ids[d],sentido,cc),'Comuna':nombres[cc],'Diferencia':sentido,
                                 'Antigüedad':'Histórica consultada G3' if cc in conocidas and sentido=='Faltante' else
                                 'Histórica G2' if cc in conocidas else 'Nueva',
                                 'H':' | '.join(nombres[x] for x in sorted(h)),'C':' | '.join(nombres[x] for x in sorted(c)),
                                 'Reserva':'Cobertura habitual. La afectación del evento queda por acreditar'})

    for d,u in sorted(grupos['G2'].items()):
        k=ficha(u)
        for c in g2_comunas(u):
            destino=[p for p in por_caso[d] if p['rol']=='Registro de origen' and norm_comuna(p['Comuna base'])==norm_comuna(c)]
            acreditados=[]
            for p in destino:
                b=filas.get(p['fila verificada'])
                if b and tuple(str(b[i]) for i in (20,12,18,15))+(normalizar(b[17]),)==k:
                    acreditados.append(p['referencia_C25'])
            sobrantes.append({'Referencia':clave_diff(d,'G2',norm_comuna(c)),'DXI histórico':d,'Dx':u['empresa'],
                              'ID Dx':k[0],'Subestación':k[1],'Barra':k[2],'Paño':k[3],'Alimentador':k[-1].upper(),
                              'Comuna':c,'G3 coexistente':' | '.join(sorted(ids[x] for x in historico[k].get('G3',()))),
                              'Origen':u['antecedentes'],'Registros acreditados':' | '.join(sorted(acreditados)),
                              'Referencias de origen':' | '.join(sorted({p['referencia_C25'] for p in destino})),
                              'Propuesta':'Retirar solo la observación de este sobrante y preservar todo consumo y observación coexistente',
                              'Reserva':'' if acreditados else 'Conciliar destino y cláusula antes de ejecutar',
                              'Evidencia de cláusula':[{'C25':p['referencia_C25'],'BO literal':p['BO'],
                                                       'alcance a preservar':'Consumos y cualquier otra cláusula'} for p in destino]})
    combinaciones = Counter('/'.join(sorted(t for t,casos in tipos.items() if casos)) for tipos in historico.values())
    return {'G1':respuesta,'diferencias':difs,'G2':sobrantes,'G3':g3,'trazas G1':internos,
            'universos':{k:len(v) for k,v in grupos.items()},'intersecciones':dict(sorted(combinaciones.items()))}
