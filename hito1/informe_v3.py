"""Comprobación de entregables y acta de resultados V3."""

from collections import Counter
from hashlib import sha256
from urllib.parse import quote

from openpyxl import load_workbook
from openpyxl.utils.cell import column_index_from_string

from .gestion_v3 import CONTROL, VISTAS, MAESTRO
from .maestros import EJES
from .reportes import BASE, CONSOLIDADO, DEFINICIONES, INFORME, REPORTE
from .sensibilidad import SENSIBILIDAD


def validar(destino, gestion, casos, controles, ids, padres, puentes, integridad, r):
    navegacion=[]
    assert len(gestion)==len({g['ID común'] for g in gestion})==2145
    assert Counter(g['Eje código'] for g in gestion)==dict(zip(EJES,(55,857,1135,5,93)))
    assert len(casos)==2378
    archivos=[CONSOLIDADO,BASE,MAESTRO,REPORTE,SENSIBILIDAD]
    wb={n:load_workbook(destino/n,read_only=True,data_only=True) for n in archivos}
    try:
        master=wb[MAESTRO]
        assert master.sheetnames==['Resumen',*EJES.values(),'Reglas de negocio']
        assert list(master['Resumen'].values)[-1]==('Total',2145,0,2145,0)
        gm={}
        for e, nombre in EJES.items():
            f=iter(master[nombre].values)
            assert next(f)==('ID común','Dx',*VISTAS[e],'Tratamiento','Estado',*CONTROL)
            for n,c in enumerate(f,2):
                assert c[6:10]==(None,None,None,None) and c[10:12]==('Pendiente','Pendiente')
                assert c[0] not in gm
                gm[c[0]]=(nombre,n)
        assert set(gm)=={g['ID común'] for g in gestion}
        form=wb[CONSOLIDADO]
        encontrados={}
        for hoja in controles:
            if 'primer ID' not in hoja:
                continue
            h=form[hoja['hoja']]
            col=column_index_from_string(hoja['primer ID'])
            filas=h.iter_rows(min_row=hoja['cabecera'],min_col=col,max_col=col+1,values_only=True)
            assert next(filas)==('ID común','ID consulta')
            for n,(d,q) in enumerate(filas,hoja['cabecera']+1):
                if not d:
                    continue
                encontrados[hoja['hoja'],n]=(set(d.split(' | ')),set(q.split(' | ')))
        assert all(ids[q] in encontrados[h,n][1] and {ids[d] for d in padres[q]}<=encontrados[h,n][0]
                   for q, ubicaciones in casos.items() for h,n in ubicaciones)

        hc=wb[BASE]['Consolidado']
        assert next(hc.iter_rows(min_row=4,max_row=4,min_col=74,max_col=76,values_only=True))==('ID Comunas','ID Alimentadores','ID Mecanismos')
        validos=set(gm)
        vistos=set()
        for fila in hc.iter_rows(min_row=5,min_col=74,max_col=76,values_only=True):
            for celda in fila:
                if celda:
                    vistos.update(celda.split(' | '))
        assert vistos<=validos
        assert vistos=={ids[p['id_inconsistencia']] for p in puentes if p['materializado']}
        rep=wb[REPORTE]
        for i,(titulo,cabs) in enumerate(DEFINICIONES):
            s=rep[f'R{i+1}']
            assert s['A1'].value==titulo and s.max_column==len(cabs) and tuple(c.value for c in s[4])==cabs
            obtenido=list(s.iter_rows(min_row=5,values_only=True))
            assert len(obtenido)==len(r[i])
            assert all(a==b or isinstance(a,float) and abs(a-b)<1e-12 for raw, data in zip(obtenido,r[i])
                       for a,b in zip(raw,data))
        assert wb[SENSIBILIDAD]['Casos DXQ'].max_row==1136
        for criterio in (lambda g:g['Eje código']=='1' and '26262' in g['Alcance'],
                         lambda g:g['Eje código']=='2' and 'ROSAS' in g['Campo'].upper() and ';' in g['Alcance'],
                         lambda g:g['Eje código']=='3' and g['Tratamiento']=='Automático' and 'MEC-14' not in g['Reglas'],
                         lambda g:g['Eje código']=='3' and g['Tratamiento']=='Manual' and g['Filas cálculo'],
                         lambda g:g['Eje código']=='3' and 'MEC-14' in g['Reglas'] and 'GONZALINA' in g['Campo'].upper(),
                         lambda g:g['Eje código']=='4' and g['Campo']=='1121'):
            g=next(x for x in gestion if criterio(x))
            d=g['ID común']
            b=g['Filas cálculo']
            if b:
                columna=integridad['columnas'][g['Eje código']]
                assert d in hc[f'{columna}{b[0]}'].value.split(' | ')
                calc=f'Consolidado!{columna}{b[0]}'
            else:
                calc='Sin fila propia acreditada'
            if 'MEC-14' in g['Reglas']:
                ubicaciones=sorted({(h,n) for q in g['DXQ'] for h,n in casos[q]})
                f='Conjunto ' + '; '.join(f'{h}!{n}' for h,n in ubicaciones)
                calc += '; conjunto en ' + ', '.join(columna+str(n) for n in b)
            else:
                f='; '.join(f'{ids[q]} en {casos[q][0][0]}!{casos[q][0][1]}' for q in g['DXQ'])
            navegacion.append([d,g['Campo'],f'{gm[d][0]}!{gm[d][1]}',f,calc])
    finally:
        for w in wb.values():w.close()
    return navegacion


def huella(p):
    return sha256(p.read_bytes()).hexdigest()


def escribir(destino, contexto, tablas, paquete):
    puentes=contexto['puentes']
    ids=contexto['ids']
    gestion=contexto['gestion']
    con_base={r['id_inconsistencia'] for r in puentes if r['materializado']}
    tablas=tuple(tablas)
    def t(enc, rows):
        def valor(v):
            return (f'{v:.1%}'.replace('.',',') if isinstance(v,float) else str(v)).replace('|','\\|')
        return '\n'.join(['| '+' | '.join(enc)+' |','| '+' | '.join('---' for _ in enc)+' |',*[
            '| '+' | '.join(valor(v) for v in row)+' |' for row in rows]])
    def head(titulo):
        return ['',f'## {titulo}','']
    rep=contexto['reportes']
    lineas=['# Informe de resultados Hito 1 V3','',
        f'EAF 089-2025, interrupción 2451. Corte {contexto["fecha"]}. Motor `{contexto["commit"]}`.','',
        f'Se procesaron {contexto["inventario"]} entradas, incluidos miembros ZIP. Se cotejaron los SHA-256 de los 44 formularios emitidos. El maestro contiene 2.145 inconsistencias. Los reportes conservan 2.378 consultas. La auditoría inicial verifica cero cierres.',
        *head('Clasificación ejecutiva y comparación'),
        t(DEFINICIONES[2][1],rep[2]),'',
        contexto['comparacion'],
        'La gestión agrega el diagnóstico por inconsistencia e identifica tratamientos mixtos. Los campos de resultado, responsable y revisor parten vacíos. Los campos de revisión cruzada y auditoría parten en Pendiente.',
        '',t(('Eje','Casos','Automático','Manual','Mixto','Insuficiente','Sin respuesta'),[
            (nom,len(g),*(sum(y['Tratamiento']==c for y in g) for c in ('Automático','Manual','Mixto','Insuficiente','Sin respuesta')))
            for eje,nom,g in [(e,n,[g for g in gestion if g['Eje código']==e]) for e,n in EJES.items()]]),
        *head('Formato de los formularios y conservación de los datos'),
        'Se reunieron hojas OOXML de los formularios por emisor. El índice separa emisión original, recepción en plantilla y anexos literales. La separación por empresa mantiene instrucciones, formatos y listas diferenciados. Los IDs se escriben a la derecha de los campos originales.',
        'Cada fila compatible conserva su número, blancos, guiones, ceros, comentarios y fórmulas. Las referencias a hojas de listas y tablas se adaptaron a sus nombres únicos. Los campos que no admiten una transferencia fiel se consultan en anexos literales o evidencias documentales. Los originales y las fórmulas con caché quedan localizables en el paquete.',
        f"El cotejo por celda comprobó {sum(c.get('valores cotejados',0) for c in contexto['controles']):,} valores de recepción y {sum(c.get('fórmulas cotejadas',0) for c in contexto['controles']):,} fórmulas incluidas sus cachés. Las hojas de datos conservan {sum(c.get('validaciones',0) for c in contexto['controles']):,} reglas de validación.",
        '',t(('Modo','Hojas de datos'),Counter(c['modo'] for c in contexto['controles']).items()),
        *head('Base identificada y excepciones de cobertura'),
        f"BV, BW y BX contenían {sum(contexto['integridad']['residuos sin contenido'].values())} celdas vacías de estilo residual. BU era la última columna efectiva de la tabla. Se añadió ID Comunas en BV, ID Alimentadores en BW e ID Mecanismos en BX. El autofiltro de la tabla se amplió a {contexto['integridad']['filtro']}.",
        f"Se preservaron {contexto['integridad']['componentes intactos']} componentes internos byte por byte. Se cotejaron las celdas, valores, fórmulas y cachés fuera de BV–BX, las hojas y las relaciones. Los casos SE y LD quedan en gestión con trazabilidad para una futura incorporación.",
        '',t(('Eje','Casos en maestro','IDs en cálculo','Pendientes de enlace'),[
            (EJES[e], len(g), sum(x['DXI'] in con_base for x in g),
             '; '.join(x['ID común'] for x in g if x['DXI'] not in con_base) if e in '123' else 'Omisiones sin fila propia')
            for e,g in ((e,[g for g in gestion if g['Eje código']==e]) for e in EJES)]),
        '', 'La traza auditada de C25-0751 admite NANCUL/ANCUL como variante de nombre con cuatro identificadores eléctricos iguales. Las otras reservas de Comunas presentan diferencias de barra o paño. Los pares de Mecanismos sin equivalencia se conservan separados y se mantienen en la bandeja técnica. Los grupos equivalentes muestran el conjunto de IDs en cada candidato, sin adjudicación individual.',
        *head('Navegación verificada'),
        'Descargar los tres libros en una misma carpeta. El ID en el maestro enlaza al formulario. Buscar el mismo ID en la base identificada o filtrar su columna.',
        '',t(('ID común','Caso','Maestro','Consolidado','Base'),contexto['navegacion']),
        *head('Sensibilidad de Mecanismos'),
        t(('Escenario','Candidatos automáticos','% de consultas','Variación EnS'),contexto['s1']),'',
        'El umbral de 15 minutos conserva su función de sensibilidad. EnS figura como NO CALCULADO hasta reproducir el cálculo completo.',
        *head('Repetición y evidencias'),
        'El paquete contiene equivalencias, celdas originales y recibidas, localizadores, relaciones, reglas y condiciones de cierre. Las evidencias de R5 se recuperan en maestro_DXQ.csv, y las de R6 en registros.json.',
        '', '`python -m hito1.ejecutar --datos /ruta/datos --salida /ruta/ejecucion-v3 --referencia-v1 /ruta/consolidado-v1.xlsx --referencia-v2 /ruta/carpeta-v2`',
        '',f'Huellas SHA-256 de la base `{contexto["base"]}` y del paquete de emisión `{contexto["paquete"]}`.',
        'Se abrieron los cinco archivos con OpenPyXL. Se verificaron las columnas, las ubicaciones de las consultas, el índice, los reportes y los casos de navegación que figuran arriba.',
        *head('Entregables')]
    for n in (*tablas,paquete):
        url=contexto.get('enlaces',{}).get(n,f'<{quote(n)}>')
        lineas.append(f'- [{n}]({url}) · SHA-256 `{huella(destino/n)}`')
    (destino/INFORME).write_text('\n'.join(lineas)+'\n',encoding='utf-8')
