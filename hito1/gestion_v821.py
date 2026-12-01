"""Vista de gestión AL, respaldo de ediciones y verificación de navegación."""
from collections import Counter, defaultdict
from pathlib import PurePosixPath
import re
from urllib.parse import unquote

from openpyxl import load_workbook

from .diagnostico import AUTO, MANUAL, PENDIENTE
from .maestros import EJES
from .reportes import CONSOLIDADO

PADRES=('AL-018','AL-019','AL-027','AL-029','AL-040','AL-045','AL-050')
HOJA_AMBITOS='Ámbitos AL'
PENDIENTE_VISIBLE='Pendiente de acreditar respuesta o alcance'
COLUMNAS_EDITABLES={'Estado','Resultado automático','Resultado manual','Responsable','Revisor','Revisión cruzada','Auditoría'}
ENVOLTURA=re.compile(r'^======\nID#doco\.[\w-]+\n[ \t]+\([^\n]+\)\n')


def indice_consolidado(archivo):
    ubicaciones={}
    por_consulta=defaultdict(list)
    libro=load_workbook(archivo,read_only=True)
    try:
        for hoja in libro:
            indices=None
            for n,fila in enumerate(hoja.values,1):
                if not indices:
                    if n>10:
                        break
                    if 'ID común' in fila:
                        indices=(fila.index('ID común'),fila.index('ID consulta') if 'ID consulta' in fila else None)
                    continue
                comun,consulta=(fila[i] if i is not None and i<len(fila) else None for i in indices)
                ids=tuple(x.strip() for x in str(comun or '').split('|') if x.strip())
                qs=tuple(x.strip() for x in str(consulta or '').split('|') if x.strip())
                if ids:
                    ubicaciones[hoja.title,n]=(ids,qs)
                for q in qs:
                    por_consulta[q].append((hoja.title,n))
    finally:
        libro.close()
    return ubicaciones,por_consulta


def construir_ambitos(canon, consolidado):
    ubicaciones,filas=indice_consolidado(consolidado)
    q={x['DXQ']:x for x in canon['consultas']}
    casos={x['ID común']:x for x in canon['casos']}
    preparacion={x['DXQ']:x for x in canon['preparación potencial por DXQ']}
    planes={}
    for p in canon['alimentadores V8']['propuestas parciales compartidas']:
        for x in p['componentes por consulta']:
            planes[x['DXQ']]=p
    ambitos=[]
    for padre in PADRES:
        caso=casos[padre]
        for dxq in caso['DXQ']:
            c=q[dxq]
            estado=c['Respuesta']
            idq=c['ID consulta']
            if estado not in (AUTO,MANUAL,PENDIENTE):
                raise ValueError(f'Clasificación no contemplada en la separación de {idq}')
            auto=estado==AUTO
            p=preparacion.get(dxq,{})
            if auto and p.get('estado')!='Acreditada en diagnóstico':
                raise ValueError(f'Preparación automática de {idq} sin acreditar')
            enlaces=[(h,n) for h,n in filas[idq] if padre in ubicaciones[h,n][0]]
            if not enlaces:
                raise ValueError(f'{idq} sin respaldo navegable en el consolidado')
            plan=planes.get(dxq,{})
            accion=p.get('motivo') or caso['Consulta realizada']
            if estado==PENDIENTE:
                accion=f'{PENDIENTE_VISIBLE} para el paño consultado. Conciliar la recepción antes de preparar un tratamiento.'
            ambitos.append({'Subíndice':padre+('-A' if auto else '-M'),'ID común':padre,
                'DXI':caso['DXI'],'DXQ':dxq,'ID consulta':idq,'Alcance':c['Consulta'],
                'Ramas esperadas':c['Tipos esperados'],'Ramas informadas':c['Tipos informados'],
                'Recepción':c['Recepción visible'],'Clasificación':estado,
                'Preparación':p.get('estado','Sin preparación automática'),
                'C25 de preparación':p.get('C25',''),'Tarea':accion,
                'Alertas':c['Alertas'],'Fuentes':c['Localizadores'],'Respaldo':list(enlaces[0]),
                'Plan compartido':{k:plan[k] for k in ('C25','campo','homólogo','componentes protegidos')} if plan else None})
    if len({r['Subíndice'] for r in ambitos})!=2*len(PADRES) or len({r['DXQ'] for r in ambitos})!=len(ambitos):
        raise ValueError('Correspondencia incompleta o duplicada en los subíndices')
    return sorted(ambitos,key=lambda x:(x['Subíndice'],x['ID consulta']))


def escribir_ambitos(libro, ambitos, fmt, texto):
    hoja=libro.add_worksheet(HOJA_AMBITOS)
    campos=('Subíndice','ID común','ID consulta','Alcance','Ramas','Recepción','Clasificación',
            'Preparación','C25 de preparación','Tarea','Fuente y alertas')
    hoja.write_row(0,0,campos,fmt['cab'])
    hoja.set_row(0,34)
    for i,ancho in enumerate((15,14,18,42,18,27,25,26,32,52,60)):
        hoja.set_column(i,i,ancho)
    primeros={}
    for n,r in enumerate(ambitos,1):
        primeros.setdefault(r['Subíndice'],n+1)
        a,b=r['Respaldo']
        ramas=' / '.join(r['Ramas esperadas'])
        clase=r['Clasificación'] if r['Clasificación']!=PENDIENTE else PENDIENTE_VISIBLE
        hoja.write_row(n,0,(r['Subíndice'],r['ID común'],r['ID consulta'],r['Alcance'],ramas,
            r['Recepción'],clase,r['Preparación'],r['C25 de preparación'],r['Tarea'],
            '\n'.join(r['Fuentes']+r['Alertas'])),texto)
        hoja.write_url(n,2,f"external:{CONSOLIDADO}#'{a}'!A{b}",fmt['link'],r['ID consulta'])
        hoja.set_row(n,92)
    hoja.freeze_panes(1,3)
    hoja.autofilter(0,0,len(ambitos),len(campos)-1)
    return primeros


def cambios_humanos(base, recibida):
    """Cotejar por ID y encabezado. Las diferencias de contenido no gestionable bloquean."""
    a=load_workbook(base)
    b=load_workbook(recibida)
    valores={}
    comentarios={}
    valores_iguales=0
    notas_historicas=0
    rotos=0
    try:
        if a.sheetnames!=b.sheetnames:
            raise ValueError('Cambió el inventario de hojas del maestro histórico')
        for nombre in a.sheetnames:
            aa,bb=a[nombre],b[nombre]
            casos=nombre in EJES.values()
            if casos:
                indices=[]
                for hoja in (aa,bb):
                    filas={fila[0].value:fila for fila in hoja.iter_rows(min_row=2) if fila[0].value}
                    if len(filas)!=sum(1 for row in hoja.iter_rows(min_row=2,max_col=1) if row[0].value):
                        raise ValueError(f'ID de fila duplicado en {nombre}')
                    indices.append(filas)
                if aa.max_column!=bb.max_column or indices[0].keys()!=indices[1].keys() or [x.value for x in aa[1]]!=[x.value for x in bb[1]]:
                    raise ValueError(f'Cambió la estructura de gestión de {nombre}')
                valores_iguales+=sum(c.value is not None for c in aa[1])
                pares=[(id_,indices[0][id_],indices[1][id_]) for id_ in indices[0]]
            else:
                if (aa.max_row,aa.max_column)!=(bb.max_row,bb.max_column):
                    raise ValueError(f'Cambió la dimensión de {nombre}')
                pares=[(None,x,y) for x,y in zip(aa.iter_rows(),bb.iter_rows())]
            for id_,x,y in pares:
                if casos and y[0].hyperlink and y[0].hyperlink.target=='about:blank':
                    rotos+=1
                for i,(c,d) in enumerate(zip(x,y),1):
                    clave=(id_,aa.cell(1,i).value)
                    mismo=c.value==d.value or (c.data_type==d.data_type=='f' and c.value.casefold()==d.value.casefold())
                    valores_iguales+=int(mismo and c.value is not None)
                    if not mismo:
                        if not casos or clave[1] not in COLUMNAS_EDITABLES:
                            raise ValueError(f'Conciliar edición fuera de los campos de gestión: {nombre}!{d.coordinate}')
                        valores[clave]=d.value
                    if d.comment:
                        texto=ENVOLTURA.sub('',d.comment.text)
                        if not casos:
                            if not c.comment or texto!=c.comment.text:
                                raise ValueError(f'Comentario ajeno a una identidad de gestión: {nombre}!{d.coordinate}')
                        elif not c.comment or texto!=c.comment.text:
                            comentarios[clave]={'texto':texto,'autor':d.comment.author}
                        else:
                            notas_historicas+=1
                    elif c.comment:
                        raise ValueError(f'Conciliar ausencia de una nota histórica: {nombre}!{d.coordinate}')
    finally:
        a.close()
        b.close()
    resumen={'celdas no vacías equivalentes':valores_iguales,'comentarios históricos equivalentes':notas_historicas,
        'enlaces about:blank observados':rotos,'valores humanos recuperados':len(valores),
        'comentarios humanos recuperados':len(comentarios)}
    return valores,comentarios,resumen


def destino(enlace):
    m=re.fullmatch(r"(?:'([^']+)'|([^!]+))!A(\d+)",enlace.location or '') if enlace else None
    if not m or PurePosixPath(unquote(enlace.target or '')).name!=CONSOLIDADO:
        raise ValueError('Destino externo del maestro ausente o distinto del consolidado')
    return (m[1] or m[2],int(m[3]))


def verificar_navegacion(maestro, consolidado, canon):
    ubicaciones,_=indice_consolidado(consolidado)
    grupos={id_:g for g in canon['grupos'] for id_ in g['IDs común']}
    casos={x['ID común']:x for x in canon['casos']}
    ambitos={x['ID consulta']:x for x in canon['subíndices de gestión AL']}
    libro=load_workbook(maestro)
    vistos=set()
    por_grupo=0
    internos=0
    try:
        for nombre in EJES.values():
            hoja=libro[nombre]
            for fila in hoja.iter_rows(min_row=2):
                id_=fila[0].value
                if id_ not in casos or id_ in vistos:
                    raise ValueError(f'ID faltante o repetido en {nombre}!{fila[0].coordinate}')
                ids,qs=ubicaciones[destino(fila[0].hyperlink)]
                if id_ in grupos:
                    grupo=grupos[id_]
                    if not (set(ids)&set(grupo['IDs común']) and set(qs)&set(grupo['IDs consulta'])):
                        raise ValueError(f'{id_} no enlaza a un destino del grupo canónico')
                    por_grupo+=1
                elif id_ not in ids:
                    raise ValueError(f'{id_} enlaza a un caso distinto')
                vistos.add(id_)
                if id_ in PADRES:
                    for col,sufijo in ((14,'-A'),(15,'-M')):
                        c=hoja.cell(fila[0].row,col)
                        m=re.fullmatch(r"'Ámbitos AL'!A(\d+)",c.hyperlink.location or '') if c.hyperlink else None
                        if not m or libro[HOJA_AMBITOS].cell(int(m[1]),1).value!=id_+sufijo:
                            raise ValueError(f'{id_+sufijo} sin acceso desde su padre')
                        internos+=1
        vistos_aux=set()
        for fila in libro[HOJA_AMBITOS].iter_rows(min_row=2):
            sub,comun,q=(c.value for c in fila[:3])
            a=ambitos[q]
            ids,qs=ubicaciones[destino(fila[2].hyperlink)]
            if sub!=a['Subíndice'] or comun!=a['ID común'] or comun not in ids or q not in qs or q in vistos_aux:
                raise ValueError(f'Consulta auxiliar sin correspondencia: {q}')
            vistos_aux.add(q)
        if (vistos!=casos.keys() or vistos_aux!=ambitos.keys() or internos!=2*len(PADRES) or any(
            c.hyperlink and c.hyperlink.target=='about:blank' for h in libro for row in h for c in row
        )):
            raise ValueError('Navegación incompleta o enlaces about:blank')
    finally:
        libro.close()
    return {'enlaces de casos':len(vistos),'por pertenencia a grupo':por_grupo,'enlaces a subíndices':internos,
            'enlaces de consultas auxiliares':len(vistos_aux),'about:blank':0,
            'clases de consultas auxiliares':dict(Counter(a['Clasificación'] for a in ambitos.values()))}
