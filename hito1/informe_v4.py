"""Verificaciones encadenadas de los libros y del informe ejecutivo V4."""

from collections import Counter, defaultdict
from csv import DictReader
from hashlib import sha256
from io import StringIO
from pathlib import Path
from urllib.parse import quote
from zipfile import ZipFile

from openpyxl import load_workbook
from openpyxl.utils.cell import column_index_from_string

from .conciliacion_v4 import EXCLUIDO
from .consolidado_v4 import EXCEPCIONES, CAB_EXCEPCIONES
from .gestion_v3 import CONTROL, MAESTRO, VISTAS
from .maestros import EJES
from .plantillas import TITULOS
from .reportes import BASE, CONSOLIDADO, DEFINICIONES, INFORME, REPORTE
from .sensibilidad import SENSIBILIDAD


def abrir_referencia(ruta, maestro):
    if ruta is None:
        return None
    actual={q['DXQ']:q for q in maestro}
    with ZipFile(ruta/'06 Paquete técnico Hito 1 V3.zip') as z:
        previo = {r['DXQ']:r for r in DictReader(StringIO(z.read('maestro_DXQ.csv').decode('utf-8-sig')),delimiter=';')}
    assert set(actual)==set(previo)
    return [{'DXQ':q,'empresa':a['Distribuidora'],'eje':a['Eje'],'consulta':a['Consulta'],
             'V3':previo[q]['Respuesta'],'V4':a['Respuesta'],'reglas':a['Reglas'],'alertas':a['Alertas']}
            for q,a in actual.items() if previo[q]['Respuesta']!=a['Respuesta']]


def verificar(destino, gestion, casos, controles, ids, padres, puente, integridad, reportes, excepciones, rastreo, s1):
    assert len(gestion)==len({g['ID común'] for g in gestion})==2145
    assert Counter(g['Eje código'] for g in gestion)==dict(zip(EJES,(55,857,1135,5,93)))
    assert len(casos)==2378
    assert all(r['archivo']!=EXCLUIDO for r in rastreo)
    assert all(r['ID común'] or r['referencia'] or r['destino']=='Espacio de llenado' for r in rastreo)
    assert len({(r['archivo'],r['hoja'],r['fila']) for r in rastreo})==len(rastreo)
    productos = (CONSOLIDADO,BASE,MAESTRO,REPORTE,SENSIBILIDAD)
    wb = {p:load_workbook(destino/p,data_only=True,read_only=True) for p in productos}
    base = defaultdict(list)
    try:
        master = wb[MAESTRO]
        assert master.sheetnames==['Resumen',*EJES.values(),'Reglas de negocio']
        assert list(master['Resumen'].values)[6]==('Total',2145,0,2145,0)
        mm = {}
        for e,name in EJES.items():
            filas = iter(master[name].values)
            assert next(filas)==('ID común','Dx',*VISTAS[e],'Tratamiento','Estado',*CONTROL)
            for n,c in enumerate(filas,2):
                assert c[-6:]==(None,None,None,None,'Pendiente','Pendiente')
                assert c[0] not in mm
                mm[c[0]]=(name,n)
        assert set(mm)=={g['ID común'] for g in gestion}
        c = wb[CONSOLIDADO]
        assert [h.title for h in c if h.sheet_state=='visible']==[*TITULOS.values(),EXCEPCIONES]
        assert tuple(next(c[EXCEPCIONES].values))==CAB_EXCEPCIONES
        loc = {}
        for a in controles:
            h = c[a['hoja']]
            col = column_index_from_string(a['primer ID'])
            filas = h.iter_rows(min_row=a['cabecera'],min_col=col,max_col=col+1,values_only=True)
            assert next(filas)==('ID común','ID consulta')
            for n,(d,q) in enumerate(filas,a['cabecera']+1):
                assert d and q
                loc[h.title,n] = (set(d.split(' | ')),set(q.split(' | ')))
        fuera = {(EXCEPCIONES,e['fila consolidado']):e for e in excepciones}
        for q, lugares in casos.items():
            assert lugares
            for h,n in lugares:
                if h==EXCEPCIONES:
                    assert q in fuera[h,n]['DXQ']
                else:
                    assert ids[q] in loc[h,n][1] and {ids[d] for d in padres[q]}<=loc[h,n][0]
        assert set(mm)==set().union(*(d for d,q in loc.values()))
        hc=wb[BASE]['Consolidado']
        assert next(hc.iter_rows(min_row=4,max_row=4,min_col=74,max_col=76,values_only=True))==(
            'ID Comunas','ID Alimentadores','ID Mecanismos')
        for n,fila in enumerate(hc.iter_rows(min_row=5,min_col=74,max_col=76,values_only=True),5):
            for letra,celda in zip(('BV','BW','BX'),fila):
                if celda is not None:
                    assert celda and celda!='NO APLICA'
                    for d in celda.split(' | '):
                        base[d].append(f'{letra}{n}')
        assert set(base)<set(mm)
        assert set(base)=={ids[p['id_inconsistencia']] for p in puente if p['materializado']}
        for i,(titulo,cabs) in enumerate(DEFINICIONES):
            h=wb[REPORTE][f'R{i+1}']
            assert h['A1'].value==titulo and tuple(c.value for c in h[4])==cabs
            datos=list(h.iter_rows(min_row=5,values_only=True))
            assert len(datos)==len(reportes[i])
            assert all(a==b or isinstance(a,float) and isinstance(b,float) and abs(a-b)<1e-12
                       for x,y in zip(datos,reportes[i]) for a,b in zip(x,y))
        assert len(s1)==5 and wb[SENSIBILIDAD]['Casos DXQ'].max_row==1136
    finally:
        for libro in wb.values():
            libro.close()
    ejemplos = []
    criterios = (
        lambda g:g['Eje código']=='1' and 'CIPRESES' in g['Campo'].upper() and len(g['DXQ'])>1,
        lambda g:g['Eje código']=='2' and 'ROSAS' in g['Campo'].upper() and len(g['DXQ'])>1 and bool(base[g['ID común']]),
        lambda g:g['Eje código']=='3' and g['Campo'].upper()=='TAMBILLOS' and g['Tratamiento']=='Automático',
        lambda g:g['Eje código']=='3' and g['Tratamiento']=='Manual' and 'MEC-07' in g['Reglas'] and bool(base[g['ID común']]),
        lambda g:g['Eje código']=='1' and g['Dx']=='EEPA',
    )
    for elegir in criterios:
        g=next(x for x in gestion if elegir(x))
        d=g['ID común']
        h,n=mm[d]
        ejemplos.append({'caso':g['Campo'],'ID común':d,'maestro':f'{h}!A{n}',
                         'consolidado':[f'{h}!{n}' for h,n in g['Localizadores formulario']],
                         'base':base[d], 'detalle':g['Consulta realizada']})
    return ejemplos


def abreviar_localizadores(ubicaciones):
    hojas = defaultdict(set)
    for loc in ubicaciones:
        h,n = loc.rsplit('!',1)
        hojas[h].add(int(n))
    salidas = []
    for h,numeros in hojas.items():
        grupos = []
        for n in sorted(numeros):
            if grupos and n==grupos[-1][1]+1:
                grupos[-1][1] = n
            else:
                grupos.append([n,n])
        salidas.append(h+'!'+', '.join(str(a) if a==b else f'{a}–{b}' for a,b in grupos))
    return ' · '.join(salidas)


def escribir(destino, ctx, productos, enlaces):
    def tabla(cabs, filas):
        def como_texto(v):
            return (f'{v:.1%}'.replace('.',',') if isinstance(v,float) else str(v)).replace('|','\\|')
        return '\n'.join(['| '+' | '.join(cabs)+' |','| '+' | '.join('---' for _ in cabs)+' |',
                          *['| '+' | '.join(map(como_texto,f))+' |' for f in filas]])
    def huella(p):
        return sha256(p.read_bytes()).hexdigest()
    via=ctx['rastreo']
    grupos=Counter(r['destino'] for r in via)
    casos=ctx['gestion']
    hist=ctx['equivalencias']
    mov=Counter(x['tipo'] for x in hist if x['V3']!=x['operativo'])
    bloqueadas=[g for g in casos if g['Reserva de ejecución'].startswith('Conciliar registros')]
    base={r['id_inconsistencia'] for r in ctx['puente'] if r['materializado']}
    cambios=ctx['comparacion']
    por_q = {q:g for g in casos for q in g['DXQ']}
    recuperadas=[r for r in via if r.get('identificación recuperada')]
    secciones=[
        '# Informe de resultados Hito 1 V4',
        f'EAF 089-2025 · interrupción 2451. Corte {ctx["fecha"]}. Motor `{ctx["commit"]}`.',
        f'El maestro reúne **{len(casos):,} inconsistencias** y el universo ejecutivo comprende **2.378 consultas**. El corte inicial acredita **0 cierres**. Los antecedentes fuera de formato y adicionales se identifican en el consolidado y en el paquete técnico.',
        '## Consolidación y fidelidad',
        tabla(('Modalidad','Filas recibidas','Filas de emisión sin respuesta en plantilla','Validaciones'),[
            (a['hoja'],a['recibidas'],a['emitidas sin fila de respuesta'],a['validaciones']) for a in ctx['controles']]),
        f'El consolidado tiene nueve hojas operativas visibles. La novena contiene {len(ctx["excepciones"])} referencias a planillas, cartas y respaldos. Solo se conservan hojas auxiliares ocultas que suministran listas de los formularios.',
        tabla(('Destino de la fila recibida','Filas físicas'),sorted(grupos.items())),
        'La posición de las columnas y los encabezados proviene de los formularios originales. Las listas se conservan por variante. Las columnas adicionales de recepción se localizan en las fuentes identificadas. Se conservaron los seriales, guiones, ceros y los identificadores editados.',
        f'Se recuperaron {len(recuperadas)} filas antes carentes de ID en la V3. Los registros adicionales de CEC y las diferencias de paño de Enel se conservan con referencias técnicas. Los renglones de respaldo sin encabezado reconocido se listan por separado y pueden incluir títulos o notas.',
        tabla(('ID V4','Fila recibida','Fundamento'), [(' | '.join(r['ID común']),
              f"{Path(r['archivo']).name}!{r['fila']}",r['identificación recuperada']) for r in recuperadas]),
        '## Identificación y reservas',
        f'El registro permanente conserva {len(hist):,} equivalencias históricas con V3 y V4. Cambiaron {mov["DXI"]:,} identificadores de inconsistencia y {mov["DXQ"]:,} de consulta. La aplicación reutiliza el registro congelado.',
        tabla(('Eje','En maestro','Con vínculo en cálculo'),[(nom,sum(g['Eje código']==e for g in casos),
            sum(g['Eje código']==e and g['DXI'] in base for g in casos)) for e,nom in EJES.items()]),
        f'BV, BW y BX conservan sus funciones. Las 7 reservas de Comunas comparan la ficha completa de emisión con las filas de contexto. La variante de barra o paño quedó sin homologación acreditada. Se mantienen las reservas de Mecanismos. El maestro indica conciliación para {len(bloqueadas)} casos con potencial de automatización y ejecución bloqueada.',
        tabla(('ID V4','Caso','Reserva'),[(g['ID común'],g['Campo'],g['Reserva de ejecución']) for g in bloqueadas]),
        '## Clasificación y seis reportes',
        f'El archivo integral `{Path(EXCLUIDO).name}` se registra como disponible y se excluye antes de la lectura. Los formularios específicos de Enel siguen en el procesamiento.',
        'R1 y R2 usan consultas emitidas. R3 y R4 usan consultas con pronunciamiento acreditado. R5 agrupa DXQ únicos por alerta. R6 cuenta registros vinculados por campo faltante.',
        tabla(DEFINICIONES[1][1],ctx['reportes'][1]),
        tabla(DEFINICIONES[2][1],ctx['reportes'][2]),
        tabla(('Reporte','Renglones de datos'),[(d[0],len(r)) for d,r in zip(DEFINICIONES,ctx['reportes'])]),
        'Las brechas con registros vinculados que figuran en R6 son las siguientes.',
        tabla(DEFINICIONES[5][1],ctx['reportes'][5]),
        'EEPA queda Manual en gestión por conciliación. Los dos alcances de Costanera conservan la condición de pronunciamiento individual pendiente. Codiner permanece Insuficiente por las brechas de Cpph y STZ, con revisión manual de la carta.',
        ('Se cotejó la clase DXQ con V3 para el universo completo. Las diferencias figuran en la tabla siguiente.'
         if cambios is not None else 'La comparación por DXQ requiere indicar la carpeta de referencia V3.'),
    ]
    if cambios:
        secciones.append(tabla(('ID V4','Empresa','Caso','V3','V4','Evidencia'),
                                [(por_q[c['DXQ']]['ID común'],c['empresa'],por_q[c['DXQ']]['Campo'],
                                  c['V3'],c['V4'],', '.join(c['alertas'])) for c in cambios]))
    secciones += [
        '## Navegación y controles',
        'Descargar los tres libros en una misma carpeta para seguir los vínculos relativos. En la base se puede filtrar el mismo ID.',
        tabla(('ID V4','Caso','Maestro','Consolidado','Base'),[(a['ID común'],a['caso'],a['maestro'],
              abreviar_localizadores(a['consolidado']),', '.join(a['base']) or 'Sin fila propia acreditada')
              for a in ctx['ejemplos']]),
        f'La comparación de la base preservó {ctx["integridad"]["componentes intactos"]} componentes internos byte por byte. Se revisaron los valores, fórmulas, comentarios históricos, celdas realmente vacías y filtros. Huella de la base de origen `{ctx["base"]}`.',
        '## Sensibilidad de Mecanismos',
        tabla(('Umbral','Candidatos automáticos','% de consultas','Variación EnS'),ctx['s1']),
        'Los 15 minutos corresponden al escenario de sensibilidad. La variación de EnS se calculará en un hito posterior con el libro de recálculo completo.',
        '## Entregables',
        '\n'.join(f'- [{a}]({enlaces.get(a,"<"+quote(a)+">")}) · SHA-256 `{huella(destino/a)}`' for a in productos)
    ]
    (destino/INFORME).write_text('\n\n'.join(secciones)+'\n',encoding='utf-8')
