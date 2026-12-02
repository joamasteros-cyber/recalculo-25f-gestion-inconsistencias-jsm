"""Revisión acumulativa de AO, coberturas y referencias de gestión del Hito 2.1."""
from collections import Counter, defaultdict
import re

from hito1.diagnostico import normalizar
from hito1.exportacion_v6 import valores_json
from hito1.validacion_v7 import segmentos

from .comentarios_co import AUSENCIA, causal, lista, municipios
from .comunas import AUTO, identidad

CEN = re.compile(r'^Comentario CEN\s*:',re.I)
SOBRANTE = re.compile(r'^Respecto a los consumos asociados a la comuna adicional\b',re.I)
APENDICE = re.compile(r'^(?:El listado habitual interpretado|En el cálculo figuran consumos|La respuesta identifica afectación).+',re.I)


def señal(texto):
    text=normalizar(texto)
    return {
        'CEN': 'comentario cen' in text,
        'CO-08 en AO': 'referencial' in text and 'desactualizada' in text,
        'Sobrante': 'comunas adicionales a las declaradas' in text or 'comuna adicional' in text,
        'Interpretado':'listado habitual interpretado' in text,
        'Topología genérica':'esta situacion es dependiente de la topologia' in text or
                              'esta situacion es dependiente de la configuracion topologica' in text,
    }


def texto_topológico(cs, catalogo):
    nombres=lista(catalogo.get(c,c) for c in cs)
    alcance=f'la comuna de {nombres}' if len(cs)==1 else f'las comunas de {nombres}'
    hecho='esta comuna no resultó afectada' if len(cs)==1 else 'estas comunas no resultaron afectadas'
    return (f'Respecto de la ausencia de registros de {alcance}, la Empresa Distribuidora informa que '
            f'{hecho} debido a la configuración topológica de la red de distribución al momento del evento.')


def texto_transferencias(cs,catalogo):
    nombres=lista(catalogo.get(c,c) for c in cs)
    verbo='no resultó afectada' if len(cs)==1 else 'no resultaron afectadas'
    return f'La Empresa Distribuidora informa que {nombres} {verbo} debido a transferencias de carga hacia otros alimentadores antes del evento.'


def texto_faltante(d,comuna,catalogo):
    nombre=catalogo.get(comuna,comuna.upper())
    circ=(f'Respecto de la ausencia de registros de {nombre}, la Empresa Distribuidora informa que esta comuna '
          f"forma parte de la topología basal del alimentador {d['Alimentador']}")
    if comuna in d['no afectación expresa']:
        return circ+' y que no resultó afectada durante el evento.'
    if d['E exhaustiva']:
        return circ+', pero no figura entre las comunas afectadas al momento de la falla, según el listado informado para ese evento.'
    raise ValueError('Falta respaldo para redactar ausencia')


def cambios_cobertura(trabajo,p):
    acumulado={}
    for c,y in p.items():
        for a in y['acciones']:
            if a['código']!='CO-08' or a['acción'] not in ('Incorporación','Sustitución','Ratificación'):
                continue
            d=trabajo.diagnostico[a['DXQ']]
            origen={str(v[1]) for r in d['respuestas'] for v in r['Datos alineados']
                    if normalizar(v[0])=='universo de comunas declaradas' and v[1]}
            if len(origen)!=1 or a['comuna'] not in municipios(next(iter(origen)),trabajo.catalogo):
                raise ValueError(f"Alcance CO-08 sin declaración histórica para {d['ID consulta']}")
            emite=next(iter(origen))
            k=d['DXQ'],a['comuna']
            x=acumulado.setdefault(k,{'DXQ':d['DXQ'],'ID común':d['ID común'],'ID consulta':d['ID consulta'],
                'Dx':d['Dx'],'Alimentador':d['Alimentador'],'identidad':d['identidad'],
                'histórico literal':emite,'comunas históricas':sorted(municipios(emite,trabajo.catalogo)),
                'comuna rectificada':a['comuna'],'vigencia':'Alcance de la respuesta del 25-F. Sin listado nuevo completo ni vigencia posterior inferida.',
                'fuentes':d['fuentes'],'C25':[],'reservas':d['reservas']})
            x['C25'].append(c)
    return acumulado


def revisar_literal(antes, id_, acciones, trabajo, faltas):
    ns=trabajo.catalogo
    por_tipo={c:{a['comuna'] for a in acciones if a['código'] in códigos and a['acción'] in
                ('Ratificación','Incorporación','Sustitución')}
              for c,códigos in (('topológica',('CO-06A','CO-06B')),('CO-07',('CO-07',)),('CO-08',('CO-08',)))}
    if not isinstance(antes,str) or normalizar(antes)=='no aplica':
        return antes,[],[],[]
    restos=[]
    retiros=[]
    histórico=[]
    fuentes_en_ao=set()
    for literal in segmentos(antes):
        n=normalizar(literal)
        if CEN.match(literal) or SOBRANTE.match(literal) or 'comunas adicionales a las declaradas' in n:
            retiros.append(literal)
            continue
        if APENDICE.match(literal):
            retiros.append(literal)
            continue
        m=AUSENCIA.fullmatch(literal)
        if not m:
            restos.append(literal)
            histórico.append({'literal':literal,'motivo':'Cláusula histórica sin patrón inequívoco'})
            continue
        tipo=causal(m[2])
        cs=municipios(m[1],ns)
        if tipo in por_tipo and cs&por_tipo[tipo]:
            quitar=cs&por_tipo[tipo]
            fuentes_en_ao.update((tipo,x) for x in quitar)
            retiros.append(literal)
            conservadas=cs-quitar
            if conservadas:
                sentido='la comuna ' if len(conservadas)==1 else 'las comunas '
                texto='Respecto a la falta de '+sentido+lista(ns.get(c,c) for c in conservadas)
                texto+=' la Empresa Distribuidora indica que '+m[2].rstrip('.')+'.'
                restos.append(texto)
                histórico.append({'literal':texto,'motivo':'Alcance previo sin nueva acreditación para esas comunas'})
        elif tipo is None and ('abastece habitualmente' in n or 'sustenta la ausencia' in n) and faltas:
            retiros.append(literal)
        else:
            restos.append(literal)
            histórico.append({'literal':literal,'motivo':'Respaldo previo preservado sin nueva atribución'})
    for tipo in ('CO-08','CO-07','topológica'):
        esperadas=por_tipo[tipo]
        comprobadas={c for t,c in fuentes_en_ao if t==tipo}
        if esperadas!=comprobadas:
            raise ValueError(f'{id_}: cláusulas {tipo} no concilian con alcance acreditado {sorted(esperadas-comprobadas)}')
    añadidos=[texto_faltante(d,com,ns) for d,com in faltas]
    if por_tipo['topológica']:
        añadidos.append(texto_topológico(por_tipo['topológica'],ns))
    if por_tipo['CO-07']:
        añadidos.append(texto_transferencias(por_tipo['CO-07'],ns))
    resultado=' '.join(dict.fromkeys([*restos,*añadidos])) or 'NO APLICA'
    return resultado,retiros,añadidos,histórico


def plan_revision(trabajo,p,pre,base,h1):
    """Parte de los literales V3 verificados y del nuevo diagnóstico trazable."""
    por_q=trabajo.diagnostico
    ids={c['ID común'] for c in trabajo.canon['casos'] if c['Eje código']=='2'}
    faltas=defaultdict(list)
    for x in trabajo.inventario:
        if x['tipo']=='Faltante' and x['decisión']=='Respaldo acreditado en G1':
            for c in x['C25']:
                faltas[c].append((por_q[x['DXQ']],x['comuna']))
    revisión={}
    censo={}
    históricos=defaultdict(list)
    for c,r in sorted(base.items()):
        anterior=r['CO']
        viejo=pre.get(c,{'antes':h1[c]['CO'],'después':h1[c]['CO'],'acciones':[]})
        if anterior!=viejo['después']:
            raise ValueError(f'Comentario vigente divergente fuera del corte acreditado: {c}')
        a=list(p.get(c,{}).get('acciones',[]))
        final,retiros,añadidos,reservas=revisar_literal(anterior,c,a,trabajo,faltas[c])
        s0=señal(anterior)
        s1=señal(final)
        if any(s1[k] for k in ('CEN','Sobrante','Interpretado','CO-08 en AO')):
            raise ValueError(f'Observación residual sin conciliar en {c}: {final}')
        # Cada fila y variante se inventaría, también las que no pertenecían al plan.
        censo[c]={'texto V3':anterior,'texto V4':final,'señales V3':s0,'señales V4':s1,
                  'alcances previos preservados':reservas,'fuentes por consulta':sorted({x['DXQ'] for x in a if x.get('DXQ')})}
        av=r.get('AV')
        if av and not set(av.split(' | '))<=ids:
            raise ValueError(f'AV de origen no reconocido en {c}: {av}')
        co=sorted(set(av.split(' | ') if av else ())|{x['ID común'] for x in a if x.get('ID común')})
        gc=sorted({x['Referencia'] for x in a if x.get('Referencia')})
        residual=s0['CEN'] or s0['Sobrante']
        if not (a or viejo['acciones'] or residual or final!=anterior):
            continue
        if residual:
            tipo='G1' if s0['CEN'] and not s0['Sobrante'] and 'no se pronuncia' in normalizar(anterior) else 'G2'
            código='G1-C' if tipo=='G1' else 'CO-09'
            a.append({'grupo':tipo,'código':código,'curso':AUTO,'acción':'Retiro administrativo V4',
                      'texto administrativo':[t for t in retiros if CEN.match(t) or SOBRANTE.match(t)],
                      'fuente':'02A del corte auditado, comentario original por C25',
                      'coexistencia humana':'Se mantienen los cursos y pendientes de la consulta'})
        if co:
            nueva_av=' | '.join(co)
            tipo='Ficha CO'
            objetivo=co[0]
        elif gc:
            nueva_av=' | '.join('G2 histórico: '+k for k in gc)
            tipo='G2 histórico'
            objetivo=gc[0]
        else:
            if not residual:
                raise ValueError(f'Tratamiento sin referencia acreditada: {c}')
            nueva_av='Gestión CO: '+c
            tipo='Gestión CO'
            objetivo=c
        for k in gc:
            históricos[k].append(c)
        if tipo=='Gestión CO':
            históricos[c].append(c)
        aplicado=final!=anterior or viejo['antes']!=viejo['después'] and bool(a)
        cursos=sorted({(f"{x['grupo']} – {x['código']}" if x['código'].startswith('CO-') else x['código'],x['curso'])
                       for x in a})
        if not cursos:
            raise ValueError(f'Tratamiento previo sin acreditación vigente: {c}')
        meta=[*(' | '.join(v) for v in zip(*cursos)), 'APLICADO' if aplicado else 'NO APLICADO',viejo['antes']]
        revisión[c]={'histórico H1':viejo['antes'],'antes':anterior,'después':final,'AV anterior':av,'AV nuevo':nueva_av,
                     'tipo AV':tipo,'destino AV':objetivo,'referencias históricas':gc,'BB:BE':meta,
                     'acciones':a,'cláusulas retiradas':retiros,'cláusulas incorporadas':añadidos,
                     'reservas editoriales':reservas,'ficha cálculo':valores_json({k:r.get(k) for k in ('D','E','G','H','AG','Z','V')})}
    return revisión,censo,históricos
