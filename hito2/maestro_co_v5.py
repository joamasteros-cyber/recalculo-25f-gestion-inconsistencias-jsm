"""Resultado automático visible por ficha y catálogo de Comunas V5."""
from collections import defaultdict

from .comunas import AUTO, MANUAL
from .revision_co_v5 import G3_VIGENTE, nombres


DEFINICIONES = (
    ('G1','Faltaba un listado habitual válido del alimentador.','Acreditar H y gestionar diferencias.','INDUSTRIAL'),
    ('G2','El cálculo contiene comunas fuera de la referencia habitual.','Conservar el respaldo técnico de afectación excepcional y retirar la observación acreditada.','RED COIHUECO'),
    ('G3','Una comuna declarada habitual no aparece en el cálculo y fue consultada.','Respaldar su ausencia, rectificar H o mantener la gestión pendiente.','ROMERAL'),
)
REGLAS_V5 = {
    'CO-02':'Integrar la adición habitual y conservar la afectación declarada. Gestionar diferencias sin respuesta.',
    'CO-03':'Mantener en AO la afectación excepcional acreditada, separada de la cobertura habitual.',
    'CO-04':'Conservar cobertura habitual y evento. Una afectación parcial no acredita ausencias.',
    'CO-06A':'Ratificar causal, no afectación y momento. Precisar si el texto histórico era genérico.',
    'CO-08':'Rectificar la cobertura acreditada y retirar de AO sólo esa explicación interna.',
    'CO-09':'Retirar la observación histórica acreditada. Conservar consumos y otros respaldos.',
}


def explicaciones(trabajo, plan):
    fichas=defaultdict(list)
    por_ficha=defaultdict(dict)
    for q in trabajo.diagnostico.values():
        fichas[q['ID común']].append(q)
    for c, p in plan.items():
        ids={a['ID común'] for a in p['acciones'] if a.get('ID común')}
        ids.update(p['AV nuevo'].split(' | ') if p['AV nuevo'] else ())
        for id_ in ids:
            por_ficha[id_][c]=p
    prosa, tratamientos={},{}
    for ficha, qs in fichas.items():
        líneas=[]
        ps=por_ficha[ficha]
        ns=trabajo.catalogo
        for q in sorted(qs,key=lambda x:x['ID consulta']):
            código=q['código']
            if q['grupo']=='G1' and q['curso']==AUTO:
                h=nombres(q['H'],ns)
                e=nombres(q['E'],ns)
                texto=f"La base habitual de {q['Alimentador']} registra {h} conforme a la respuesta."
                if e:
                    texto+=f' La empresa informó afectación de {e} durante el evento.'
                if código=='CO-03' and set(q['E'])-set(q['H']):
                    excepcionales=nombres(set(q['E'])-set(q['H']),ns)
                    recuperados={c for c in q['C25 acreditados'] if c in ps and
                                 ps[c]['antes']['AO']=='NO APLICA' and ps[c]['después']['AO']!='NO APLICA'}
                    if recuperados:
                        texto+=f' Se recupera en {len(recuperados)} C25 el respaldo de afectación excepcional de {excepcionales}.'
                    else:
                        texto+=f' Se conserva el respaldo de afectación excepcional de {excepcionales}.'
                elif código=='CO-04':
                    texto+=' AO recoge la cobertura habitual y la afectación informada.'
                elif código=='CO-02' and e:
                    texto+=' AO conserva ambas declaraciones con su alcance.'
                if not q['certeza C']:
                    texto+=' La comparación del universo de cálculo continúa pendiente.'
                líneas.append(f'G1 – {código}. {texto}')
            elif q['curso']!=AUTO:
                detalle=q['motivo']
                if q.get('H'):
                    detalle+=f" Cobertura informada para la ficha emitida: {nombres(q['H'],ns)}."
                if código=='G3-B' and q['ID consulta']=='CO-282-01':
                    detalle='Está disponible la propuesta para QUILPUÉ. Se deben conciliar los paños 4602 y 23757 y el posible solapamiento con C25-4694.'
                if código=='G3-C':
                    detalle='Está disponible la propuesta para PUCHUNCAVÍ: tres clientes y CPPH de 0 MW. Se debe conciliar la pérdida de 2,87 MW con C25-4806 antes de decidir.'
                líneas.append(f"{código} – {q['curso']}. {detalle}")
        reglas=defaultdict(lambda:defaultdict(set))
        for c,p in ps.items():
            for a in p['acciones']:
                if a['grupo']=='G3' and a.get('ID común')==ficha and a['acción'] in G3_VIGENTE:
                    reglas[a['código']][a['comuna']].add(c)
        frases={
            'CO-06A':'Se conserva la no afectación de {nombres} por configuración topológica durante el evento; se precisa donde la respuesta lo permite.',
            'CO-06B':'AO incorpora la no afectación de {nombres} por la configuración topológica durante el evento.',
            'CO-07':'AO recoge la no afectación de {nombres} por transferencias de carga previas al evento.',
            'CO-08':'La base interna registra la rectificación histórica de {nombres}. Su explicación interna se retira de AO y se conservan las otras causales.',
        }
        for regla, dest in sorted(reglas.items()):
            for scope in sorted({tuple(sorted(cs)) for cs in dest.values()}):
                comunas={k for k,v in dest.items() if tuple(sorted(v))==scope}
                frases_c=frases[regla].format(nombres=nombres(comunas,ns))
                líneas.append(f'G3 – {regla}. {frases_c} Alcance: {len(scope)} C25.')
        g2=defaultdict(set)
        for c,p in ps.items():
            for a in p['acciones']:
                if a['acción']=='Retiro G2':
                    g2[a.get('literal acreditado') or a['comuna']].add(c)
                elif a['acción']=='Retiro G2 de BO identificado':
                    for co in a['comunas']:
                        g2[co].add(c)
        if g2:
            líneas.append(f'G2 – CO-09. Se retira la observación histórica de {nombres(g2,ns)} en '
                          f'{len(set.union(*g2.values()))} C25. Los consumos y los respaldos independientes se conservan.')
        reservados={c for q in qs for c in q['reservas'] if c in trabajo.filas}
        pendientes={c for c,p in ps.items() if any(a['acción']=='Reserva histórica' for a in p['acciones'])}
        if reservados or pendientes:
            ids=sorted(reservados|pendientes)
            lista=', '.join(ids[:6])
            sufijo=' y los demás identificados en la evidencia' if len(ids)>6 else ''
            líneas.append(f'Reserva de identidad, alcance o respaldo histórico en {len(ids)} C25 ({lista}{sufijo}). '
                          'AO preserva los antecedentes que siguen pendientes.')
        if not líneas:
            códigos=', '.join(sorted({q['código'] for q in qs}))
            líneas.append(f'{códigos}. Respuesta y antecedentes registrados. Queda pendiente el destino de cálculo.')
        if ps:
            escritos={c for c,p in ps.items() if p['antes']['AO']!=p['después']['AO']}
            verificados={c for c,p in ps.items() if any(a['curso']==AUTO and a['acción'] not in ('Reserva','Reserva histórica')
                         for a in p['acciones'])}-(escritos|reservados|pendientes)
            vigentes=sum(p['después']['BD']=='APLICADO' for p in ps.values())
            líneas.append(f'Balance de {len(ps)} C25 únicos: {len(escritos)} con escritura en V5, '
                          f'{len(verificados)} verificados sin escritura y {vigentes} con intervención acumulada vigente.')
        consultas=sorted({i for q in qs for i in q.get('consultas adicionales',[])})
        if consultas:
            líneas.append(f'Consultas y seguimientos ({len(consultas)}): '+', '.join(consultas)+'.')
        prosa[ficha]='\n\n'.join(líneas)
        if all(q['curso']==MANUAL and q['grupo']=='G1' and not q['C25 acreditados'] for q in qs):
            tratamientos[ficha]='Manual'
    return prosa, tratamientos
