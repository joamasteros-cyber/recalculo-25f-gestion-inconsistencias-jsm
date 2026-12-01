"""Valida el estado integrado del evento contra evidencia congelada."""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import re

from openpyxl.utils.datetime import from_excel

from .diagnostico import normalizar as texto
from .exportacion_v6 import clave, valores_json
from .mecanismos_v5 import partes_bloque
from .motor_v6 import BD, Libro, snapshot

ID_ORIGINAL=('B','C','D','E','F','G','H','I','J')
RECTIFICABLES=frozenset(('D','E','F','G'))
MEC=frozenset(('W','AM','AN'))
NUMEROS=frozenset('C D F G H J K L M N O P Q R S U V W'.split())
POTENCIAS=frozenset(('P','Q','R','S','L','N'))
TEXTOS=frozenset('B E I T Y Z AA AB AL AM AN AO AP'.split())
GRUPO=('B','C','H','G')
CONSUMO=('B','C','F','H','I','J','U','W','Z')


def num(x):
    return isinstance(x,Decimal) and x.is_finite()


def al_segundo(x):
    return int((x*86400).to_integral_value(rounding=ROUND_HALF_UP)) if num(x) else None


def vigente(v):
    return tuple(al_segundo(v.get(k)) if k in ('U','W') else texto(v.get(k)) if k=='Z' else v.get(k) for k in CONSUMO)


def tupla(v,campos):
    return tuple(v.get(k) for k in campos)


def cortes(s):
    return [m.start() for m in re.finditer(r'(?<!\S)\d+[-.)]\s+',s)]


def segmentos(s):
    if not isinstance(s,str) or not s:
        return []
    ii=cortes(s)
    if ii:
        return [s[i:j].strip() for i,j in zip(ii,ii[1:]+[len(s)])]
    return [v.strip() for v in re.split(r'(?<=[.!?])\s+|\r?\n+',s) if v.strip()]


def reemplazos(antes,despues):
    """Alinea cláusulas numeradas por su etiqueta, conservando el prefijo no numerado."""
    if not isinstance(antes,str) or not isinstance(despues,str):
        return None
    ip,jp=cortes(antes),cortes(despues)
    if not ip or not jp or antes[:ip[0]].strip()!=despues[:jp[0]].strip():
        return None
    def mapa(s):
        return {re.match(r'\d+[-.)]',x)[0]:x for x in segmentos(s)}
    anterior,actual=mapa(antes),mapa(despues)
    if len(anterior)!=len(ip) or len(actual)!=len(jp):
        return None
    return {k:actual.get(k) for k in anterior.keys()|actual.keys() if anterior.get(k)!=actual.get(k)}


def componer_comentario(antes,variantes):
    acumulado={}
    arreglo={re.match(r'\d+[-.)]',s)[0]:s for s in segmentos(antes) if re.match(r'\d+[-.)]',s)}
    if not arreglo:
        return None
    for salida in variantes:
        dif=reemplazos(antes,salida)
        if dif is None or any(k in acumulado and acumulado[k]!=v for k,v in dif.items()):
            return None
        acumulado.update(dif)
    arreglo.update(acumulado)
    prefijo=antes[:cortes(antes)[0]]
    return (prefijo+' '.join(v for k,v in sorted(arreglo.items(),key=lambda p:int(p[0][:-1])) if v)).strip()


def horas_texto(texto_original,horas):
    return partes_bloque(texto_original,horas)


def datos_motor(motor):
    with Libro(motor) as m:
        bdit=snapshot(m,'BDIT',{'Q','S','T','AC','AE','E','BU'})
        bd=snapshot(m,BD,{'A','B','C','D','E','F','G','H','I','J','U','V','W','Z','AA','AM','AN'})
        rel={(r.get('Q'),r.get('S')) for r in bdit.values() if num(r.get('Q')) and num(r.get('S'))}
        barras={(r.get('AC'),r.get('AE')) for r in bdit.values() if num(r.get('AC')) and num(r.get('AE'))}
        catalogo={texto(r.get('BU')) for r in bdit.values() if isinstance(r.get('BU'),str)}
        puntos={tupla(r,('C','D','E','F','G')) for r in snapshot(m,'Puntos',{'C','D','E','F','G','N'}).values()
                if r.get('N') not in (None,'NO ESTA')}
        sup=[r for r in snapshot(m,'BD Suministradores',set('ABCDEFGHIJN')).values() if r.get('A')==2451 and r.get('N')]
        return bd,rel,barras,catalogo,puntos,sup


class Reglas:
    def __init__(self,motor,canon,rectificaciones):
        self.rectificaciones=rectificaciones
        self.acciones={(a['C25'],a['campo']):a for a in canon['acciones']}
        self.q={e['DXQ']:e for e in canon['consultas']}
        self.ids={e['ID común']:set(e['DXQ']) for e in canon['casos']}
        self.replicas={c:x for x in canon.get('réplicas AM',[]) for c in x['C25']}
        self.vinculos=defaultdict(set)
        for r in canon['vínculos']:
            if r.get('referencia_C25') and r.get('id_consulta') and r.get('estado vínculo')=='Acreditado':
                self.vinculos[r['referencia_C25']].add(r['id_consulta'])
        self.comunas=defaultdict(set)
        self.comunas_alcance=defaultdict(set)
        self.revisiones=[]
        for r in canon['comunas']['G3']:
            for c in r['destinos acreditados']:
                for e in r['causales']:
                    if e['clase']=='Automático potencial' and e['literal'] and e['fuente']:
                        self.comunas[c,r['DXQ']].add(e['literal'].strip())
                        self.comunas_alcance[c,r['DXQ']].add(texto(r['comuna consultada']))
        for r in canon['comunas']['trazas G1']:
            if r['respuesta']=='Automático potencial':
                self.revisiones.append(r)
        bd,rel,barras,self.catalogo,self.puntos,suministros=datos_motor(motor)
        self.suministros=defaultdict(list)
        for v in suministros:
            self.suministros[v['N'],v.get('E')].append(v)
        self.referencias_suministro=defaultdict(set)
        for r in [*suministros,*canon.get('relaciones comerciales complementarias',[])]:
            k=r.get('N')
            if not k:
                continue
            self.referencias_suministro[k].add(tuple(valores_json({c:r.get(c)})[c] for c in 'BCDEFGHIJ'))
        self.electrica=defaultdict(set)
        self.barras=defaultdict(set)
        for p,s in rel:
            self.electrica[p].add(s)
        for b,s in barras:
            self.barras[b].add(s)
        evento={n:r for n,r in bd.items() if r.get('A')==2451}
        self.disponibilidades=defaultdict(set)
        self.conjunto=defaultdict(set)
        self.comunas_instalacion=defaultdict(set)
        self.segmentos=defaultdict(set)
        self.rangos=defaultdict(list)
        self.alimentadores=defaultdict(set)
        self.excepciones=set()
        for v in evento.values():
            ficha=tupla(v,('D','G','H'))
            self.alimentadores[ficha].add(texto(v.get('E')))
            self.comunas_instalacion[ficha].add(texto(v.get('Z')))
            self.segmentos[v.get('I')].add(texto(v.get('AA')))
            self.disponibilidades[tupla(v,GRUPO)].add(al_segundo(v.get('V')))
            self.rangos[v.get('C')].append(v)
            if not self.electrica.get(v.get('D'),set())&self.barras.get(v.get('G'),set()):
                self.excepciones.add(tupla(v,('D','F','G','H','I','J')))
            llave=tupla(v,('B','C','D','G','H','E'))
            if num(v.get('W')):
                self.conjunto[llave].add(from_excel(al_segundo(v['W'])/86400))
        self.ventanas={}
        for k,rs in self.rangos.items():
            ts=[r['U'] for r in rs if num(r.get('U'))]
            ws=[r['W'] for r in rs if num(r.get('W'))] + [r['V'] for r in rs if num(r.get('V')) and r['V']>0]
            if ts and ws:
                self.ventanas[k]=(int(min(ts)),int(max(max(ws),max(ts)))+1)

    def identidad_autorizable(self,c,k):
        return c in self.rectificaciones and k in RECTIFICABLES

    def accion_exacta(self,c,k,antes,despues,p):
        a=self.acciones.get((c,k))
        if not a or a['estado']!='Propuesta':
            return False
        v=a['alternativas'][0]
        qs={o['DXQ'] for o in v['orígenes']}
        solicitadas=set(p.get('DXQ',[]))
        if not solicitadas or not solicitadas<=qs or (v.get('alcance',{}).get('solo texto') and solicitadas!=qs) or v['antes']!=valores_json({k:antes})[k]:
            return False
        if k=='W':
            return al_segundo(despues)==al_segundo(Decimal(v['después'])) if num(despues) else False
        return despues==v['después']

    def validar_campo(self,c,k,e,n,p):
        antes,despues=e.valores[k],n.valores[k]
        if k in MEC:
            replica=self.replicas.get(c) if k=='AM' else None
            if replica and not replica['acreditado']:
                return 'Ámbito de comentario replicado reservado'
            if not self.accion_exacta(c,k,antes,despues,p):
                return 'Mecanismo, respaldo o tiempo fuera del bloque acreditado'
            if k in ('AM','AN') and isinstance(antes,str):
                fila=e.valores
                hs=self.conjunto[tupla(fila,('B','C','D','G','H','E'))]
                partes=horas_texto(antes,hs)
                propio=from_excel(al_segundo(fila['W'])/86400) if num(fila.get('W')) else None
                if partes and any(not (x['pendiente'] and (x['horas']==[propio] or (replica and replica['acreditado']))) and x['literal'].strip() not in str(despues) for x in partes):
                    return 'Se pierde una cláusula histórica o de otro bloque'
                if not partes and texto(antes) not in ('','no aplica') and 'no se pronuncia' not in texto(antes) and antes not in str(despues):
                    return 'Respaldo histórico sin segmentación acreditada'
        elif k in ('AO','AP'):
            if not self.validar_texto(c,k,antes,despues,p):
                return 'No se acredita el reemplazo de la cláusula o se pierden cláusulas ajenas'
        elif not self.identidad_autorizable(c,k):
            qs=set(p.get('DXQ',[])) & self.vinculos[c]
            ejes={self.q[q]['Número eje'] for q in qs}
            permitidos=({'3'} if k in ('U','V') else {'1','2','4','5'} if k=='Z' else {'1','4','5'})
            if not ejes&permitidos:
                return 'Edición fuera de las consultas acreditadas para este C25 y campo'
        return None

    def validar_texto(self,c,k,antes,despues,p):
        if not isinstance(antes,str) or not isinstance(despues,str):
            return False
        qs=set(p.get('DXQ',[]))
        if not qs:
            return False
        if k=='AO':
            for q in qs:
                for e in self.comunas[c,q]:
                    for s in segmentos(antes):
                        if any(nombre in texto(s) for nombre in self.comunas_alcance[c,q]) and antes.count(s)==1 and antes.replace(s,e,1)==despues:
                            return True
                for g in self.revisiones:
                    if g['DXQ']==q and q in self.vinculos[c]:
                        for s in segmentos(antes):
                            if 'listado' in texto(s) and ('habitual' in texto(s) or 'comuna' in texto(s)) and antes.count(s)==1 and antes.replace(s,'NO APLICA',1)==despues:
                                return True
        # AP y las cláusulas restantes requieren evidencia que identifique un destino y texto exactos.
        return False

    def validar_lote(self,antes,despues,resultado,plan,bloquear):
        mod=set(resultado.cambios)|set(resultado.altas)
        identidades=defaultdict(set)
        heredadas=defaultdict(set)
        for c,x in despues.items():
            identidades[vigente(x.valores)].add(c)
        for c,x in antes.items():
            heredadas[vigente(x.valores)].add(c)
        disponibilidad_cambiada=defaultdict(set)
        lote=defaultdict(set)
        for k,x in despues.items():
            lote[tupla(x.valores,GRUPO)].add(k)
        planes_alta={a.get('C25'):a for a in plan.get('altas',[])}
        for c in sorted(mod):
            v=despues[c].valores
            e=antes[c].valores if c in antes else {}
            alta=c not in antes
            rect=c in self.rectificaciones
            campos=set(resultado.altas.get(c,resultado.cambios.get(c,{})))
            grupo=tupla(v,GRUPO)
            ficha=tupla(v,('D','G','H'))
            nuevos=campos if not alta else (NUMEROS|TEXTOS)
            if alta:
                consultas=set(planes_alta.get(c,{}).get('DXQ',[]))
                for prefijo,crudo in zip(('CO','AL','ME','SE','LD'),despues[c].comunes):
                    if crudo not in (None,'') and (not isinstance(crudo,str) or any(
                        not i.startswith(prefijo+'-') or not self.ids.get(i,set()) & consultas for i in crudo.split(' | ')
                    )):
                        bloquear('ID común de alta sin caso y consulta acreditados',C25=c)
            for k in sorted(nuevos&NUMEROS):
                x=v.get(k)
                permite=(k=='S' and v.get('I')=='LD' and x=='NO APLICA')
                if x not in (None,'') and not permite and (not num(x) or k in ID_ORIGINAL and x!=x.to_integral_value()):
                    bloquear('Número inválido, fraccionario o no finito',C25=c,campo=k)
                if k in POTENCIAS and num(x) and x<0:
                    bloquear('Potencia o energía negativa',C25=c,campo=k)
            for k in sorted(nuevos&TEXTOS):
                if v.get(k) is not None and not isinstance(v.get(k),str):
                    bloquear('Campo de texto inválido',C25=c,campo=k)
            if alta or campos&{'S','P','Q','R'}:
                if v.get('I')=='RE' and (not num(v.get('S')) or not any(num(v.get(k)) for k in ('Q','R'))):
                    bloquear('Falta pérdida de consumo o Cpph requerido en RE',C25=c)
                if v.get('I')=='LD' and (not num(v.get('P')) or not (num(v.get('S')) or v.get('S')=='NO APLICA')):
                    bloquear('Falta potencia de medidor o estado de pérdida acreditado en LD',C25=c)
            if alta or 'AA' in campos:
                if texto(v.get('AA')) not in self.segmentos[v.get('I')]-{''}:
                    bloquear('Segmento zonal fuera del catálogo del tipo de cliente',C25=c,campo='AA')
            if alta or rect or 'Z' in campos:
                if texto(v.get('Z')) not in (self.catalogo&self.comunas_instalacion[ficha]):
                    bloquear('Comuna sin homologación conjunta para la instalación',C25=c,campo='Z')
            if alta or rect:
                if tupla(v,('F','G','H','I','J')) not in self.puntos:
                    bloquear('Puntos no acredita en conjunto medidor, barra, coordinado, cliente y tipo',C25=c)
                if v.get('I')=='LD':
                    sk=clave(v)
                    inicial=self.suministros[sk,v.get('G')]
                    nuevas=[r for k,r in resultado.suministros.items() if k==sk and r['E']==v.get('G')]
                    ns=inicial+nuevas
                    pesos=[r.get('J') for r in ns]
                    if not pesos or any(not num(v) or v<=0 for v in pesos) or abs(sum(pesos)-1)>Decimal('0.0000000001'):
                        bloquear('Relación o participaciones de suministro no acreditadas',C25=c)
                trans=tupla(v,('D','F','G','H','I','J'))
                if (not self.electrica.get(v.get('D'),set())&self.barras.get(v.get('G'),set()) and trans not in self.excepciones) or texto(v.get('E')) not in self.alimentadores[ficha]:
                    bloquear('Relación eléctrica paño/barra/alimentador/coordinado no acreditada',C25=c)
                if al_segundo(v.get('V')) not in self.disponibilidades[grupo]:
                    bloquear('Disponibilidad no acreditada para la barra y episodio de destino',C25=c,campo='V')
            if alta or rect or campos&{'U','V','W'}:
                t=tuple(al_segundo(v.get(k)) for k in ('U','V','W'))
                w=self.ventanas.get(v.get('C'))
                if None in t or w is None or any(not w[0]*86400<=d<w[1]*86400 for d in t) or t[0]>min(t[1:]):
                    bloquear('Cronología o fecha fuera del episodio acreditado',C25=c)
                elif t[2]<t[1] and (alta or rect or t[1]-t[2] > (max(0,(al_segundo(e.get('V')) or 0)-(al_segundo(e.get('W')) or 0)))):
                    if not self.acciones.get((c,'AM')) or not campos.intersection({'AM','AN'}):
                        bloquear('Normalización anticipada sin mecanismo de ese bloque',C25=c)
            if 'V' in campos and not alta:
                disponibilidad_cambiada[grupo].add(c)
            iguales=identidades[vigente(v)]
            coincidencia_legítima=(not alta and not rect and 'W' in campos and len(iguales)>1 and
                len({despues[x].valores['D'] for x in iguales})==len(iguales) and
                len({tupla(despues[x].valores,('K','M','P','Q','R','S')) for x in iguales})==len(iguales))
            if (alta or vigente(v)!=vigente(e)) and len(iguales)>1 and not (iguales<=heredadas[vigente(e)] and not alta) and not coincidencia_legítima:
                bloquear('Duplicidad física nueva, incluso bajo otra atribución',C25=c)
        revisadas=set()
        for c in sorted(resultado.cambios):
            rep=self.replicas.get(c)
            if not rep or not rep['acreditado'] or 'AM' not in resultado.cambios[c] or c in revisadas:
                continue
            revisadas.update(rep['C25'])
            if any(despues[x].valores['AM']!=rep['después'] or 'AM' not in resultado.cambios.get(x,{}) for x in rep['C25']):
                bloquear('Comentario común replicado requiere una versión integrada y autorización de todos sus destinos',C25=rep['C25'])
        for grupo,cambios in disponibilidad_cambiada.items():
            if (lote[grupo]&antes.keys())-cambios or len({al_segundo(despues[c].valores.get('V')) for c in lote[grupo]})!=1:
                bloquear('Disponibilidad compartida: alcance incompleto o valores divergentes',C25=sorted(cambios))
        for c,r in self.rectificaciones.items():
            self.revisar_rectificacion(c,r,antes,despues,resultado,bloquear)
        for k,r in resultado.suministros.items():
            evidencia=tuple(valores_json({c:r.get(c)})[c] for c in 'BCDEFGHIJ')
            if evidencia not in self.referencias_suministro[k]:
                bloquear('La relación de suministro propuesta carece de una referencia comercial independiente',clave=k)
            if r['J']!=1:
                bloquear('La única participación nueva no acredita el total de la relación',clave=k)

    def revisar_rectificacion(self,c,r,antes,despues,resultado,bloquear):
        if c not in antes or c not in despues or c not in resultado.cambios:
            bloquear('Rectificación sin consumo original conservado',C25=c)
            return
        e,v=antes[c].valores,despues[c].valores
        exacto=all(valores_json({k:x.get(k) for k in ID_ORIGINAL})==r.get(cl) for x,cl in ((e,'identidad antes'),(v,'identidad después')))
        campos=set(resultado.cambios[c])&set(ID_ORIGINAL)
        validos=(campos and campos<=RECTIFICABLES and exacto and
                 set(r.get('DXQ',[]))&self.vinculos[c] and c in r.get('lote C25',[]))
        if not validos:
            bloquear('Rectificación no acredita el mismo consumo, destino exacto o alcance de consulta',C25=c)
