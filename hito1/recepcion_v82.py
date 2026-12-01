"""Ingesta G1 incremental sobre una emisión y un puente verificados."""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from types import SimpleNamespace
from zipfile import ZipFile

import fitz
from lxml import etree
from openpyxl import load_workbook

from .comunas_v5 import diagnosticar_comunas, norm_comuna
from .comunas_v8 import interpretar_comentario_completo
from .diagnostico import AUTO, PENDIENTE, consolidar, normalizar
from .formularios import cotejar, leer, valor
from .maestros import cargar
from .plantillas import Libro, SS, celdas, filas_xml, raiz
from .preauditoria import PAQUETE

HOJA = 'Comunas sin Registro Previo'
DESTINO = 'Comunas sin registro previo'
OBSERVACION = 'Comentario CEN: Empresa Distribuidora no se pronuncia respecto a las Consultas referentes a las Comunas del Alimentador.'
ACCION = 'Proponer NO APLICA metodológico sólo para la observación de falta de listado habitual G1.'


def libro(raiz_datos, ruta):
    datos = (raiz_datos / ruta).read_bytes()
    hojas, catalogos = leer(SimpleNamespace(datos=datos))
    return {'hojas':hojas,'validaciones':catalogos,'grupo':Path(ruta).parts[0],
            'archivos':[ruta],'SHA-256':sha256(datos).hexdigest()}


def alcance_carta(nuevos, fuente, oficio):
    ruta=fuente['ruta']
    with fitz.open(nuevos/ruta) as pdf:
        paginas=[{'página':p.number+1,'texto extraído':p.get_text(),
                  'objetos gráficos':len(p.get_images())+len(p.get_drawings())} for p in pdf]
    numero=normalizar(oficio).removeprefix('de').strip()
    if not paginas or not any(re.search(r'\b'+re.escape(numero)+r'\b',normalizar(p['texto extraído'])) for p in paginas):
        raise ValueError(f'La carta no acredita el oficio emitido: {ruta}')
    return {'fuente':fuente,'oficio respondido':oficio,'páginas':paginas}


def diferencias_formulario(emitido, recibido):
    if emitido.keys()!=recibido.keys():
        raise ValueError('La respuesta cambia el inventario de hojas del formulario')
    tipo=emitido[HOJA]
    permitidas={j for j,k in enumerate(tipo['encabezado'][1]) if k in ('listado comunas','comentario distribuidora')}
    cambios=[]
    for h in emitido:
        a,b=[dict(lib[h]['filas']) for lib in (emitido,recibido)]
        if a.keys()!=b.keys() or emitido[h]['estado']!=recibido[h]['estado']:
            raise ValueError(f'La respuesta cambia las filas o la visibilidad de {h}')
        for n in a:
            for j in range(max(len(a[n]),len(b[n]))):
                previo,actual=valor(a[n],j),valor(b[n],j)
                if previo!=actual:
                    if h!=HOJA or n<=tipo['encabezado'][0] or j not in permitidas:
                        raise ValueError(f'Cambio fuera de los campos de respuesta {h}, fila {n}, columna {j+1}')
                    cambios.append({'hoja':h,'fila':n,'columna':j+1,'antes':previo,'recibido':actual})
    return cambios


def incorporar(canon, datos, nuevos, fuentes, bd, catalogo):
    paquetes=list(datos.rglob(PAQUETE))
    if len(paquetes)!=1:
        raise ValueError('Se requiere la emisión auditada única')
    tablas,unidades,consultas,renglones,_,_=cargar(paquetes[0].read_bytes())
    por_q={q['DXQ']:q for q in canon['consultas']}
    por_caso={x['DXI']:x for x in canon['casos']}
    trazas={t['DXQ']:t for t in canon['comunas']['trazas G1']}
    docs={}
    rutas={}
    for f in fuentes:
        ruta=Path(f['ruta'])
        if not (nuevos/ruta).resolve().is_relative_to(nuevos.resolve()) or not ruta.is_relative_to('03_respuestas_recibidas/Cartas'):
            raise ValueError(f'Ruta de nueva respuesta fuera de alcance: {ruta}')
        if sha256((nuevos/ruta).read_bytes()).hexdigest()!=f['sha256']:
            raise ValueError(f'Huella de nueva respuesta divergente: {ruta}')
        clave=(ruta.parent,ruta.suffix.lower())
        if clave in rutas:
            raise ValueError(f'Más de un archivo autorizado del mismo tipo en {ruta.parent}')
        rutas[clave]=f
    relaciones=defaultdict(list)
    for v in canon['vínculos']:
        if v['id_consulta'] in trazas and v['materializado'] in (True,'True') and v['estado vínculo']=='Acreditado':
            relaciones[v['id_consulta']].append({**v,'materializado':True})
    cambios=[]
    escritos=[]
    for (carpeta,tipo),f in sorted(rutas.items()):
        if tipo!='.xlsx':
            continue
        r_emitidos={k:r for k,r in renglones.items() if r['archivo']==Path(f['ruta']).name and
                    normalizar(r['empresa'])==normalizar(carpeta.name) and r['eje']=='2' and r['hoja']==HOJA}
        oficios={r['oficio'] for r in r_emitidos.values()}
        if len(oficios)!=1:
            raise ValueError(f'Respuesta sin emisión unívoca: {f["ruta"]}')
        oficio=next(iter(oficios))
        huellas={(x['oficio'],x['archivo_emitido']):x['sha256_emitido'] for x in tablas['08']}
        fuente_emitida=str(Path('02_formularios_enviados')/f'{carpeta.name} - {oficio}'/Path(f['ruta']).name)
        a,b=libro(datos,fuente_emitida),libro(nuevos,f['ruta'])
        if a['SHA-256']!=huellas[oficio,Path(f['ruta']).name]:
            raise ValueError(f'Transacción sobre una emisión de otra versión: {fuente_emitida}')
        dc=diferencias_formulario(a['hojas'],b['hojas'])
        estructura=cotejar(a['hojas'][HOJA],b['hojas'][HOJA],'A2')
        if estructura['alertas'] or estructura['renglones_sin_candidato_de_retorno']:
            raise ValueError(f'Cotejo de emisión ambiguo: {f["ruta"]}')
        estructura['hoja recibida']=HOJA
        carta=alcance_carta(nuevos,rutas[carpeta,'.pdf'],oficio)
        docs[f['ruta']]={'emitido':fuente_emitida,'SHA-256 emisión':a['SHA-256'],
                         'hojas recibidas':list(b['hojas']),'cambios de celdas':dc,'respaldo documental':carta}
        qs={r['id_consulta']:consultas[r['id_consulta']] for r in r_emitidos.values()}
        us={q['id_inconsistencia_confirmada']:unidades[q['id_inconsistencia_confirmada']] for q in qs.values()}
        puente=[p for q in qs for p in relaciones[q]]
        comunidades={q:{norm_comuna(p['Comuna base']) for p in relaciones[q]} for q in qs}
        pre,rs,_,errores=consolidar(qs,r_emitidos,us,set(),[a,b],
            [{'SHA-256':b['SHA-256'],'candidatos_de_libro':[fuente_emitida],
              'anexo':'A2','hojas':{HOJA:estructura}}],[],[],comunidades)
        if errores or {r['DXQ'] for r in rs}!=qs.keys() or len(rs)!=len(qs) or any(
              not r['DXR'] or r['Clase']==PENDIENTE or por_q[r['DXQ']]['Respuesta']!=PENDIENTE for r in rs):
            raise ValueError(f'Respuestas duplicadas, sin DXR o fuera del delta autorizado: {f["ruta"]}')
        pre={x['DXQ']:x for x in pre}
        estados={k:v['Respuesta'] for k,v in pre.items()}
        ids={q:por_q[q]['ID consulta'] for q in qs}|{d:por_caso[d]['ID común'] for d in us}
        index=defaultdict(list)
        for r in rs:
            index[r['DXQ']].append(r)
        nombres={i:[None]*54+[n.upper()] for i,n in enumerate(sorted(catalogo))}
        diag=diagnosticar_comunas(us,qs,pre,index,puente,nombres,ids,guion=True)
        if diag['diferencias']:
            raise ValueError('La nueva recepción difiere de la cobertura auditada. Revisar antes de acreditar el delta.')
        for tr in diag['trazas G1']:
            k=tr['DXQ']
            q=por_q[k]
            caso=por_caso[tr['DXI']]
            r=index[k][0]
            fuente=tr['fuentes'][0]
            interpretacion=interpretar_comentario_completo(fuente['literal'],fuente['comentario'],catalogo)
            if interpretacion and (interpretacion.get('reserva') or interpretacion['H']!=tr['H']):
                raise ValueError(f'La nueva respuesta exige conciliar interpretación: {q["ID consulta"]}')
            destinos={p['referencia_C25']:p for p in relaciones[k]}
            if caso['DXQ']!=[k] or not destinos or tr['C']!=tr['H'] or tr['respuesta']!=AUTO:
                raise ValueError(f'El alcance acreditado no sostiene el cierre metodológico: {q["ID consulta"]}')
            for c,p in destinos.items():
                v=bd[c]
                electrica=(p['Comuna base'],tr['ID Dx'],tr['Subestación'],tr['Barra'],tr['Paño'],tr['Alimentador'])
                if tuple(map(normalizar,electrica))!=tuple(normalizar(v[i]) for i in ('Z','H','AG','G','D','E')) or v['AO']!=OBSERVACION or p['BO']!=OBSERVACION:
                    raise ValueError(f'Identidad o cláusula de cálculo no acreditada en {c}')
            pre[k]['Alertas']=[x for x in pre[k]['Alertas'] if x!='Contrastar diferencia comunal con base']
            r['Alertas']=pre[k]['Alertas']
            anterior={'recepción':q['recepción'],'clase':q['Respuesta'],'preparación':None,'tarea':caso['Consulta realizada']}
            regla='CO-V8.2-G1'
            q.update({key:pre[k][key] for key in ('Respuesta','Alertas','Tipos informados','Localizadores','Modo de consolidación','Reglas')})
            q.update({'recepción':'Acreditada','Recepción visible':'Acreditada'})
            q['Localizadores'].extend(f"{carta['fuente']['ruta']} p. {p['página']}" for p in carta['páginas'])
            q['Reglas'].append(regla)
            # La precisión física permanece en su propio alcance y no sustituye la clave emitida.
            precision=' Conserva la precisión topológica del comentario y carta para revisión separada.' if fuente['comentario'] else ''
            tarea=f"Listado habitual acreditado para {tr['Alimentador']}. {ACCION}{precision}"
            caso.update({'Consulta realizada':tarea,'Tratamiento':'Automático','Potencial previo a enlace':'Automático',
                         'Reglas':q['Reglas'],'Condiciones de cierre':{q['ID consulta']:ACCION}})
            canon['respuesta literal y excepciones'].append(r)
            canon['respuestas para reportes'].append(r)
            canon['rastro de filas recibidas'].append({'archivo':r['Archivo'],'hoja':r['Hoja'],'fila':str(r['Fila']),
                'modalidad':DESTINO,'destino':'Inconsistencia identificada','referencia':'',
                'DXQ':str((k,)),'ID común':str((caso['ID común'],)),'col. adicionales':'','identificación recuperada':''})
            vieja=trazas[k]
            tr['filas de cálculo']=vieja['filas de cálculo']
            tr['identidades históricas relacionadas']=vieja['identidades históricas relacionadas']
            tr['carta y procedencia']={'fuente':carta['fuente'],'páginas':len(carta['páginas'])}
            tr['precisión separada']=fuente['comentario']
            vieja.update(tr)
            plan={'DXQ':k,'alcance':'Pronunciamiento G1 suficiente en ficha existente','propuesta':ACCION,
                  'C25 contexto':sorted(destinos),'cláusulas preparadas':[
                    {'C25':c,'campo':'AO','antes':OBSERVACION,'después':'NO APLICA','aplicada':False}
                    for c in sorted(destinos)],
                  'fuentes':q['Localizadores']}
            canon['comunas V8']['planes metodológicos G1'].append(plan)
            prep={'DXQ':k,'ID consulta':q['ID consulta'],'Eje':q['Eje'],'Dx':q['Distribuidora'],'IDs común':caso['ID común'],
                  'estado':'Acreditada en diagnóstico','modo':'Propuesta V8.2, sin aplicación','motivo':tarea,
                  'C25':' | '.join(sorted(destinos))}
            canon['preparación potencial por DXQ'].append(prep)
            cambios.append({'DXQ':k,'DXR':r['DXR'],'DXI':tr['DXI'],'ID común':caso['ID común'],'ID consulta':q['ID consulta'],
                            'fuentes':q['Localizadores'],'precursor':estados[k],'V8.1':anterior,
                            'V8.2':{'recepción':q['recepción'],'clase':q['Respuesta'],'preparación':prep['estado'],'tarea':tarea},
                            'H':tr['H'],'C':tr['C'],'listado literal':fuente['literal'],'comentario literal':fuente['comentario'],
                            'C25 contexto':sorted(destinos),'plan':plan})
            escritos.append((caso['ID común'],q['ID consulta'],fuente['literal'],fuente['comentario']))
        canon['comunas']['G1']=[x for x in canon['comunas']['G1'] if x['DXQ'] not in qs]+diag['G1']
    canon['comunas']['G1'].sort(key=lambda x:(x['ID consulta'],x['Comuna']))
    return cambios,escritos,docs


def consolidado_incremental(origen, destino, escritos):
    # El montaje conserva validaciones extendidas, recursos, fórmulas y resto de hojas.
    datos=origen.read_bytes()
    w=load_workbook(BytesIO(datos),read_only=True)
    try:
        hoja=w[DESTINO]
        por_id=defaultdict(list)
        for n,r in enumerate(hoja.values,1):
            if len(r)>=14 and r[13]:
                por_id[r[13]].append((n,r))
    finally:
        w.close()
    xml=Libro(SimpleNamespace(datos=datos))
    try:
        parte=xml.hojas[DESTINO][0]
        arbol=raiz(xml.zip,parte)
        filas=filas_xml(arbol)
        for comun,q,listado,comentario in escritos:
            (n,datos_fila),=por_id[q]
            if datos_fila[12]!=comun or any(datos_fila[i] is not None for i in (10,11)):
                raise ValueError(f'El consolidado ya contiene respuesta o identidad divergente: {q}')
            fila=filas[n]
            por_col=celdas(fila)
            for i,valor_recibido in ((10,listado),(11,comentario)):
                if valor_recibido is None:
                    continue
                celda=por_col.get(i)
                if celda is None:
                    celda=etree.Element(SS+'c',r=f'{chr(65+i)}{n}',s=por_col[9].get('s'))
                    por_col[12].addprevious(celda)
                celda.set('t','inlineStr')
                t=etree.SubElement(etree.SubElement(celda,SS+'is'),SS+'t')
                t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
                t.text=valor_recibido
            if comentario:
                fila.set('ht','85')
                fila.set('customHeight','1')
        with ZipFile(destino,'w') as z:
            for a in xml.zip.infolist():
                z.writestr(a,etree.tostring(arbol) if a.filename==parte else xml.zip.read(a.filename))
    finally:
        xml.zip.close()
