"""Informe reproducible del diagnóstico de Hito 1 V5."""

from collections import Counter
from hashlib import sha256
from urllib.parse import quote

from .reportes import INFORME


def tabla(cab, filas):
    def mostrar(v):
        return (f'{v:.1%}'.replace('.',',') if isinstance(v,float) else str(v)).replace('|','\\|').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(cab)+' |','| '+' | '.join('---' for _ in cab)+' |',
                      *['| '+' | '.join(map(mostrar,x))+' |' for x in filas]])


def escribir(destino, ctx, productos, enlaces):
    trans=ctx['transiciones']
    por_eje={e:({'V4':Counter(x['V4'] for x in trans if x['Eje']==e),
                'V5':Counter(x['V5'] for x in trans if x['Eje']==e)}) for e in sorted({a['Eje'] for a in trans})}
    clases=('Automático potencial','Manual','Insuficiente','Sin respuesta')
    c=ctx['comunas']
    b=ctx['bloques']
    insuf=ctx['suficiencia']
    dx={r['ID común']:r for r in ctx['transiciones DXI']}
    relevantes=('CO-001','CO-005','CO-003','CO-054','CO-132','CO-187','CO-209','CO-255','CO-286',
                'CO-296','CO-408','CO-431','CO-799','CO-842','ME-0359','ME-0403','ME-0404','ME-0405',
                'ME-0406','ME-0578','ME-0579','ME-0653','ME-0726','ME-0838','ME-1060','ME-1061',
                'ME-1080','ME-1086','ME-1087','ME-1088','ME-1089','SE-001','SE-002','SE-004','SE-005','AL-010','AL-011',
                'AL-014','LD-053')
    casos_revision=[r for b_ in b['revisiones por barra'] for r in b_['casos']
                    if set(r['reglas V4']) & {'MEC-10','MEC-11','MEC-12'}]
    por_barra=Counter((r['Dx'],r['barra']) for r in casos_revision)
    dxg={r['ID común']:r for r in ctx['gestion']}
    fotos=('ME-1080','CO-296','CO-101','SE-005','AL-014')
    actividad={d:Counter(x['V5'] for x in trans if d in x['IDs común']) for d in relevantes}
    mult=[x for x in b['consultas'] if x['bloque emitido']]
    resumen=[
        '# Informe de resultados Hito 1 V5',
        f'EAF 089-2025 · interrupción 2451 · {ctx["fecha"]}. Motor `{ctx["commit"]}`. Publicado para auditoría.',
        'Se conservaron 2.378 consultas, 2.145 inconsistencias de gestión y el registro definitivo V4. El corte inicial registra 0 cierres. La base original se usa como referencia de diagnóstico. Las propuestas de cambio pertenecen al Hito 2.',
        '## Clasificación y factibilidad',
        tabla(('Eje','Consultadas','Versión',*clases),[(e,sum(p[v].values()),v,*(p[v][k] for k in clases))
               for e,p in por_eje.items() for v in ('V4','V5')]+[
               ('Total',len(trans),v,*(sum(x[v]==k for x in trans) for k in clases)) for v in ('V4','V5')]),
        tabla(('Eje','Potencial con alcance acreditado','Potencial bloqueado'),[
            (e,*(sum(q['Eje']==e and q['estado']==k for q in ctx['acreditación'])
                  for k in ('Acreditada en diagnóstico','Bloqueada'))) for e in por_eje]),
        'Los seis reportes conservan las unidades aprobadas. R1–R4 cuentan consultas, R5 cuenta consultas únicas por alerta y R6 cuenta registros con un mínimo aplicable faltante. La autorización registrada es una propuesta para preflight y el avance exige auditoría posterior.',
        '## Comunas',
        f'Se reconstruyeron los universos G1a/G1b/G2/G3 `{c["universos"]}`. Las intersecciones por ficha completa están en el paquete. G2 comprende {len(c["G2"])} diferencias y queda fuera de las consultas y del maestro. El tratamiento previsto conserva los consumos.',
        tabla(('Indicador','Total'),[
            ('Fichas G1',len(c['trazas G1'])),('Filas del listado habitual',len(c['G1'])),
            ('Fichas automáticas G1',sum(x['respuesta']=='Automático potencial' for x in c['trazas G1'])),
            ('Casos G3',len({x['DXI'] for x in c['G3']})),('Consultas G3',len(c['G3'])),
            ('Vínculo G3 pendiente',sum(not x['destinos acreditados'] for x in c['G3'])),
            *[(a,n) for a,n in sorted(Counter((x['Diferencia']+' · '+x['Antigüedad']) for x in c['diferencias']).items())]]),
        f'G1 trata la falta de listado. Las diferencias H–C y C–H se archivan separadamente. En G2 aparecen {sum(v for k,v in c["intersecciones"].items() if "G2" in k and "G3" in k)} fichas compartidas con G3. Se localizaron destinos de cálculo para {sum(bool(x["Registros acreditados"]) for x in c["G2"])} de las {len(c["G2"])} diferencias G2. En G3 se conserva cada causal y las reservas de ejecución.',
        tabla(('Ficha G1','Habituales homologadas','Presentes en cálculo','Nuevas diferencias'),[
            (x['ID común']+' '+x['Alimentador'],', '.join(x['H']),', '.join(x['C']),
             ', '.join(z['Diferencia']+' '+z['Comuna'] for z in c['diferencias'] if z['ID común']==x['ID común']))
             for x in c['trazas G1'] if x['ID común'] in {'CO-001','CO-005','CO-077','CO-201','CO-287','CO-292','CO-296','CO-298','CO-315','CO-408','CO-431','CO-704','CO-749'}]),
        tabla(('Ficha G3','Comuna','Causal literal','Clase'),[
            (g['ID común'],g['comuna consultada'],' · '.join(a['literal'] for a in g['causales']),g['respuesta'])
            for g in c['G3'] if g['ID común'] in {'CO-101','CO-286'}]),
        '## Mecanismos y sensibilidad',
        f'El inventario registra {len(b["inventario"])} registros del cálculo en fichas de las consultas. El comentario emitido menciona bloques en {len(mult)} consultas. Los conteos V4/V5 se muestran abajo. El paquete identifica cada campo autorizable y las cláusulas y filas protegidas.',
        tabla(('Clase','V4 en comentario multibloque','V5 en comentario multibloque'),
              [(v,sum(x['clase V4']==v for x in mult),sum(x['clase V5']==v for x in mult)) for v in clases]),
        f'Hay {len(casos_revision)} consultas V4 distintas de hora textual, ambigüedad o ratificación. {sum(n for n in por_barra.values() if n>1)} pertenecen a {sum(n>1 for n in por_barra.values())} barras con más de un caso. Las investigaciones de disponibilidad, atribución y episodios se conservan junto con estas agrupaciones.',
        f"Se revisaron {len(b['grupos'])} grupos ambiguos. {sum(a['equivalente'] for a in b['grupos'])} tienen equivalencia en los candidatos y {sum(not a['equivalente'] for a in b['grupos'])} mantienen reserva. El mapa contiene {len(b['autorización por registro'])} destinos únicos para preflight y verificación.",
        tabla(('ID consulta','C25','V4','V5','Regla V5','Reserva'),[
            (a['ID consulta'],', '.join(a['C25']),a['clase V4'],a['clase V5'],', '.join(a['reglas V5']),a['reserva'])
             for a in b['consultas'] if a['clase V4']!=a['clase V5']]),
        tabla(('Escenario','V4','V5','% de consultas','Variación EnS'),[
            (nom,v4,actual,pct,ens) for (nom,actual,pct,ens),v4 in zip(ctx['s1'],(575,625,752,765,861))]),
        'El umbral aplica a las igualaciones inferidas. Las normalizaciones explícitas y los respaldos acreditados se evalúan por consistencia y alcance. Cuestionar la disponibilidad abre una investigación separada. La hora vigente de barra se conserva. EnS figura como NO CALCULADO.',
        '## Casos reales de regresión',
        tabla(('ID V4','Caso','Tratamiento en V4','Tratamiento V5','Clasificación por consulta','Reserva'),[
            (d,dx[d]['Caso'],dx[d]['V4'],dx[d]['V5'],
             ', '.join(f'{k} {v}' for k,v in actividad[d].items()),dx[d]['Reserva']) for d in relevantes]),
        'En CHONCHI-NOTUCO, los seis registros consultados de las 20:40 proponen normalizar a las 20:57. Los respaldos de las 16:56:51 y 18:35:29 se protegen. PETEROA distingue 17 LD consultados y tres RE con generación local acreditada. COELEMU diferencia los consumos de Coelemu, Tomé y Trehuaco, conservando la generación de Trehuaco.',
        'En LuzLinares 622, los C25-6730 y 6731 concuerdan en RUT y en las tres horas del episodio. Difieren en comuna, medidor y la barra de la respuesta. El punto 122269 requiere cotejo y se controla la duplicación. La potencia de 0,07 MW es del medidor. La rama RE queda aprovechable con control de duplicidad.',
        'En LuzLinares 1090 las ramas RE y LD acreditan ausencia y la carta es ratificatoria. Coelcha 3638 requiere incorporar RE y conservar el respaldo documental LD. Coelcha 494 tiene incorporaciones RE y LD por resolver. Enel LD-053 confronta el E10 declarado y C10/3493 del cálculo. CGE San Bernardo conserva la rama RE y deja por conciliar si sus dos LD constituyen afectación. Licanco conserva sus brechas de Cpph y STZ. Costanera queda en gestión manual, con sus dos consultas pendientes de vinculación.',
        'La ficha y los localizadores por DXQ se encuentran en transiciones_V4_V5_DXQ.csv. Los comentarios, las acciones selectivas y el mapa de candidatos se describen en mecanismos_bloques.json y suficiencia.json.',
        '## Insuficientes y mixtos',
        tabla(('ID','Rama','Campo','Literal','Clase final','Siguiente acción'),[
            (', '.join(x['IDs común']),x['rama'],x['campo'],x['valor literal'],x['V5'],x['acción']) for x in insuf['mínimos']]),
        tabla(('Caso','Tratamiento V4','Tratamiento V5'),[(x['ID común'],x['V4'],x['V5']) for x in ctx['mixtos']]),
        '## Integridad y navegación',
        f'Se cotejaron {sum(x["recibidas"] for x in ctx["controles"])} filas recibidas y {sum(x["emitidas sin fila de respuesta"] for x in ctx["controles"])} referencias de emisión en ocho modalidades. La novena hoja conserva las excepciones. La copia de cálculo conserva {ctx["integridad"]["componentes intactos"]} partes internas idénticas y la totalidad de sus celdas ajenas a BV–BX.',
        tabla(('ID','Maestro','Consolidado','Base'),[
            (d, f"{ctx['navegación'][d][0]}!A{ctx['navegación'][d][1]}",
             ', '.join(f'{h}!{n}' for h,n in dxg[d]['Localizadores formulario'][:3]),
             ', '.join(f'Consolidado fila {n}' for n in dxg[d]['Filas cálculo'][:5]) or 'Sin fila propia acreditada')
            for d in fotos]),
        '## Incidencia de la versión V4',
        *[f'El consolidado revisado en Drive tiene {x["bytes recuperados"]} bytes y huella `{x["sha256 recuperado"]}`. El manifiesto registraba {x["bytes publicados"]} bytes y `{x["sha256 publicado"]}`. El paquete contiene el cotejo estructural y las huellas de los seis archivos restantes.' for x in ctx['incidencia V4'] if not x['coincide']],
        '## Entregables',
        '\n'.join(f'- [{a}]({enlaces.get(a,"<"+quote(a)+">")}) · SHA-256 `{sha256((destino/a).read_bytes()).hexdigest()}`' for a in productos)
    ]
    (destino/INFORME).write_text('\n\n'.join(resumen)+'\n',encoding='utf-8')
