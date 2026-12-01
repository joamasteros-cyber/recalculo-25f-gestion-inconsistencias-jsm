"""Interpretación de listados basales y evidencia separada de Comunas."""
from collections import Counter
from datetime import date
import re

import fitz

from .comunas_v5 import homologar, clave_diff, norm_comuna
from .diagnostico import normalizar
from .negocio_v8 import localizador

ENEL='03_respuestas_recibidas/Cartas/Enel/DE10197-26.pdf'
PATRONES=(
    ('Adición habitual explícita', r'adem.s de la comuna afectada al momento de la falla,\s*en topolog.a basal se afecta tambi.n a (.+)'),
    ('Exclusión habitual explícita',r'al momento de la falla se afect[oó] a (.+?),\s*comunas? que normalmente no pertenece[n]? a topolog.a basal'),
    ('Listado basal explícito',r'en topolog.a basal se afecta a (.+?),\s*pero al momento de la falla se afectaron? (.+)'),
)


def interpretar_basal(listado, comentario, catalogo):
    original, err=homologar(listado,catalogo)
    if err or not isinstance(comentario,str):
        return None
    evento=set(original)
    for tipo,patron in PATRONES:
        m=re.fullmatch(patron,comentario.strip().rstrip('.').strip(),re.I|re.S)
        if not m:
            continue
        nombradas,err=homologar(m[1],catalogo)
        if err:
            return {'reserva':'Nombre o separación basal sin homologación'}
        nuevas=set(nombradas)
        if tipo.startswith('Adición'):
            habitual=evento|nuevas
        elif tipo.startswith('Exclusión'):
            if not nuevas<=evento:
                return {'reserva':'La exclusión menciona una comuna ajena al listado declarado'}
            habitual=evento-nuevas
        else:
            e,err=homologar(m[2],catalogo)
            if err or set(e)!=evento:
                return {'reserva':'La lista de afectación del comentario diverge del listado recibido'}
            habitual=nuevas
        if not habitual:
            return {'reserva':'No se acredita un conjunto basal no vacío'}
        return {'tipo':tipo,'H':sorted(habitual),'evento declarado':sorted(evento)}
    return None


def carta_basal(f):
    with fitz.open(f.archivo(ENEL)) as doc:
        prim=doc[0].get_text()
        anexo=' '.join(doc[1].get_text().split())
    m=re.search(r'Santiago,\s*(\d{1,2}) de (\w+) de (\d{4})',prim,re.I)
    meses='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
    if not m or 'estado basal actual' not in anexo:
        raise ValueError('No se acredita el alcance temporal de la carta basal')
    fecha=date(int(m[3]),meses.index(m[2].lower())+1,int(m[1])).isoformat()
    return {'temporalidad':'Estado basal actual declarado por Enel','fecha documental':fecha,'fuente temporal':ENEL+' p. 2',
            'vigencia técnica':'No informada'}


def comunas(t, catalogo):
    d=t.canon['comunas']
    temporal=carta_basal(t.fuentes)
    anteriores=list(d['diferencias'])
    indices={(x['DXQ'],x['Diferencia'],norm_comuna(x['Comuna'])) for x in anteriores}
    censo=[]
    relaciones=[]
    plan=[]
    mejoras={}
    for tr in d['trazas G1']:
        q=t.q[tr['DXQ']]
        cambios=[]
        for f in tr['fuentes']:
            a=interpretar_basal(f['literal'],f['comentario'],catalogo)
            if a:
                rr=[r for r in t.r[tr['DXQ']] if localizador(r)==f['fuente']]
                if len(rr)!=1:
                    cambios.append((f,{'reserva':'Fuente no vinculada inequívocamente'}))
                else:
                    t.fuentes.confirmar(rr[0])
                    cambios.append((f,a))
        if not cambios:
            continue
        if len(cambios)!=1 or cambios[0][1].get('reserva') or len(tr['fuentes'])!=1:
            motivo='Conciliar el alcance conjunto de listado y comentario basal.'
            t.registrar(q,'CO-V8-01',motivo,[x[0]['fuente'] for x in cambios])
            t.tarea(q,motivo)
            continue
        f,a=cambios[0]
        H0=list(tr['H'])
        C=set(tr['C'])
        H=set(a['H'])
        if H==set(H0):
            continue
        metadatos=temporal if '/Enel/' in f['fuente'] else {'temporalidad':'Basal declarado','fecha documental':'','fuente temporal':'','vigencia técnica':'No informada'}
        c25=[x['C25'] for x in tr['filas de cálculo']]
        base={k:tr[k] for k in ('DXI','DXQ','ID común','ID consulta','Dx','ID Dx','Subestación','Barra','Paño','Alimentador')}
        entrada={**base,'H V7':H0,'H V8':a['H'],'C evento':sorted(C),'evento declarado':a['evento declarado'],
                 'tipo':a['tipo'],'Listado literal':f['literal'],'Comentario literal':f['comentario'],'Fuente':f['fuente'],
                 **metadatos,'C25 contexto':c25}
        censo.append(entrada)
        mejoras[tr['DXQ']]=entrada
        tr.update({'H anterior V7':H0,'H':a['H'],'intersección':sorted(C&H),
                   'Interpretación V8':entrada})
        for tipo,juntos in [('Faltante',H-C),('Sobrante',C-H)]:
            for comuna in sorted(juntos):
                previo=(tr['DXQ'],tipo,comuna) in indices
                row={**base,'Referencia':clave_diff(tr['DXI'],tipo,comuna),'Comuna':comuna.upper(),
                     'Diferencia':tipo,'Antigüedad':'Antecedente basal actual',
                     'H':' | '.join(sorted(H)).upper(),'C':' | '.join(sorted(C)).upper(),
                     'Reserva':'Contraste de conjuntos. Afectación del evento independiente.',
                     **metadatos,'Fuente':f['fuente'],'Duplicado histórico':previo}
                relaciones.append(row)
                if not previo:
                    d['diferencias'].append(row)
        motivos='H integra listado y comentario. Archivar contraste basal por separado. Mantener tratamiento metodológico G1.'
        t.registrar(q,'CO-V8-01',motivos,[f['fuente'],metadatos['fuente temporal']],candidatos=c25,alcance=a['tipo'])
        if q['Respuesta']=='Automático potencial':
            plan.append({'DXQ':q['DXQ'],'alcance':'Pronunciamiento G1 suficiente','propuesta':'NO APLICA metodológico en cláusula G1','C25 contexto':c25})
    plantilla={}
    otras=[]
    for row in d['G1']:
        if row['DXQ'] in mejoras:
            plantilla.setdefault(row['DXQ'],row)
        else:
            otras.append(row)
    for q,row in mejoras.items():
        for comuna in row['H V8']:
            otras.append({**plantilla[q],'Comuna':comuna.upper(),'Comentario literal':row['Comentario literal'],
                'Listado habitual interpretado':' | '.join(row['H V8']).upper(),'Evento de referencia':' | '.join(row['C evento']).upper(),
                **{k:row[k] for k in temporal}})
    d['G1']=sorted(otras,key=lambda r:(r['ID consulta'],r['Comuna']))
    g2=[]
    for r in d['G2']:
        destinos=r['Registros acreditados'].split(' | ') if r['Registros acreditados'] else []
        for c in destinos:
            b=t.bd[c]
            comentario=b.get('AO')
            if not isinstance(comentario,str):
                continue
            ant=normalizar(comentario)
            if ant=='no aplica' and all(normalizar(t.bd[x].get('AO'))=='no aplica' for x in destinos):
                r['Propuesta']='Cerrado metodológicamente; sin cambio necesario'
                r['Estado metodológico']='Observación ya ausente'
                g2.append({'Referencia':r['Referencia'],'C25':c,'AO':comentario,'regla':'CO-V8-03'})
                continue
            m=re.search(r'comunas adicionales a las declaradas por alimentador\s*:\s*([^.]*)',comentario,re.I)
            if not m or norm_comuna(b.get('Z'))!=norm_comuna(r['Comuna']):
                continue
            if normalizar(m[1])=='la calera' and norm_comuna(r['Comuna'])=='caldera':
                item={'Referencia':r['Referencia'],'C25':c,'AO':comentario,'Comuna del registro':b['Z'],
                      'Comuna literal de la observación':m[1].strip(),'Cláusula exacta':m[0], 'regla':'CO-V8-02'}
                g2.append(item)
                r.update({k:item[k] for k in ('Comuna del registro','Comuna literal de la observación','Cláusula exacta')})
                r['Estado metodológico']='Sobrante histórico. Conservar discordancia de comuna del registro.'
                r['Propuesta']='Retirar sólo la cláusula exacta de sobrante. Conservar consumos y observaciones restantes.'
    return {'censo G1':censo,'relaciones basales':relaciones,'planes metodológicos G1':plan,'correcciones G2':g2,
            'resumen G1':dict(Counter(x['tipo'] for x in censo))}
