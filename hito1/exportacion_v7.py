"""Preflight V7, borrador de cambios y escritura explícita de copias."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import re
from zipfile import BadZipFile

import xlsxwriter
from lxml.etree import XMLSyntaxError
from openpyxl import load_workbook

from .canon_v7 import VERSION, validar
from .exportacion_v6 import (
    ORIGINALES, Resultado, abrir_json, escribir_copia, guardar_json, leer_bd,
    preflight as preflight_v6, valores_json,
)
from .motor_v6 import Libro, SCHEMA, archivo_sha, c25, jvalor
from .validacion_v7 import ID_ORIGINAL, RECTIFICABLES, Reglas, componer_comentario

PLAN='H1-25F-PLAN-2'


def contrato_v7(motor,ref,canon,esquema=VERSION):
    if esquema not in (VERSION,'H1-25F-V8','H1-25F-V8.1','H1-25F-V8.2','H1-25F-V8.2.1'):
        raise ValueError('Esquema canónico no reconocido')
    return {'esquema':esquema,'motor_sha256':archivo_sha(motor),'ligera_sha256':archivo_sha(ref),
            'canon_sha256':archivo_sha(canon),'filas':{c25(n):n for n in range(14,7670)},'primera_alta':7670}


def origenes(lista):
    return sorted({str(r['evidencia']) for r in lista if r.get('evidencia')})


def componer(plan,reglas,cambio_previo=None):
    """Una escritura por campo y C25. Los conflictos quedan en el dictamen."""
    filas=defaultdict(list)
    for r in plan.get('ediciones',[]):
        c,k=r.get('C25'),r.get('campo')
        if not isinstance(c,str) or not re.fullmatch(r'C25-[0-9]{4,9}',c) or k not in ORIGINALES:
            raise ValueError('Edición con C25 o campo inválido')
        if not r.get('evidencia') or not r.get('DXQ'):
            raise ValueError('Edición sin consulta o evidencia verificable')
        filas[c,k].append(r)
    salida=[]
    for (c,k),aa in sorted(filas.items()):
        antes={r.get('antes') for r in aa}
        finales={r.get('después') for r in aa}
        qs=sorted({q for r in aa for q in r['DXQ']})
        if len(antes)!=1:
            raise ValueError(f'Antes incompatible en {c} {k}')
        base=next(iter(antes))
        if len(finales)>1:
            if k not in ('AM','AN','AO','AP') or not reglas:
                raise ValueError(f'Propuestas incompatibles en {c} {k}')
            if not all(reglas.accion_exacta(c,k,base,r['después'],r) for r in aa):
                raise ValueError(f'Conflicto o cláusula sin acción acreditada en {c} {k}')
            despues=componer_comentario(base,sorted(finales))
            if despues is None:
                raise ValueError(f'Cláusulas incompatibles en {c} {k}')
        else:
            despues=next(iter(finales))
        salida.append({'C25':c,'campo':k,'antes':base,'después':despues,'DXQ':qs,
                       'evidencia':' | '.join(origenes(aa)),
                       'reglas':sorted({regla for r in aa for regla in r.get('reglas',[])})})
    return salida


def resultado_bloqueado(motivo, esquema=VERSION):
    return Resultado({'esquema':esquema,'bloqueos':[{'causa':motivo}],'dictamen':'NO CONFORME'})


def preflight(motor,ref,candidata,canon_path,contrato,plan):
    esquema=contrato.get('esquema')
    if esquema not in (VERSION,'H1-25F-V8','H1-25F-V8.1','H1-25F-V8.2','H1-25F-V8.2.1') or contrato!=contrato_v7(motor,ref,canon_path,esquema):
        return resultado_bloqueado('Versión, huella o mapa de referencia incompatibles', esquema or VERSION)
    canon=abrir_json(canon_path)
    validar(canon,esquema)
    cambios=any(plan.get(x) for x in ('ediciones','altas','rectificaciones_identidad','suministradores'))
    if cambios and (plan.get('esquema')!=PLAN or any(plan.get(k)!=contrato[k] for k in ('ligera_sha256','canon_sha256')) or
                    not all(str(plan.get(k,'')).strip() for k in ('aprobado por','decisión','fecha de decisión'))):
        return resultado_bloqueado('Falta decisión de revisión o referencia exacta', esquema)
    if set(plan)-{'esquema','ligera_sha256','canon_sha256','aprobado por','decisión','fecha de decisión',
                 'ediciones','altas','rectificaciones_identidad','suministradores'}:
        return resultado_bloqueado('Campo de plan no reconocido')
    rect={}
    for entry in plan.get('rectificaciones_identidad',[]):
        c=entry['C25']
        if c in rect or not all(entry.get(k) for k in ('evidencia','DXQ','lote C25','identidad antes','identidad después')):
            return resultado_bloqueado('Rectificación incompleta, duplicada o sin respaldo')
        rect[c]=entry
    for c,r in rect.items():
        lote=set(r['lote C25'])
        if c not in lote or not lote<=rect.keys() or any(set(rect[j]['lote C25'])!=lote for j in lote):
            return resultado_bloqueado('Conjunto de rectificación incompleto o divergente')
    reglas=Reglas(motor,canon,rect) if cambios else None
    if canon['motor']!=contrato['motor_sha256']:
        return resultado_bloqueado('El motor no corresponde al diagnóstico canónico')
    pr= dict(plan)
    pr['ediciones']=componer(plan,reglas)
    for c,r in sorted(rect.items()):
        a,b=r['identidad antes'],r['identidad después']
        if set(a)!=set(ID_ORIGINAL) or set(b)!=set(a):
            return resultado_bloqueado('La rectificación requiere identidad completa antes y después')
        for k in a:
            if a[k]==b[k]:
                continue
            if k not in RECTIFICABLES or any(e['C25']==c and e['campo']==k for e in pr['ediciones']):
                return resultado_bloqueado('La rectificación intenta sustituir la identidad física o repite un campo')
            pr['ediciones'].append({'C25':c,'campo':k,'antes':a[k],'después':b[k],
                                    'DXQ':r['DXQ'],'evidencia':r['evidencia']})
    pr['esquema']=SCHEMA
    internos={**contrato,'esquema':SCHEMA}
    result=preflight_v6(motor,ref,candidata,internos,pr,reglas)
    result.prueba.update({'esquema':esquema,'canon_sha256':contrato['canon_sha256'],
        'dictamen':'CONFORME ESTRUCTURAL' if result.aprobado else 'NO CONFORME',
        'plan compuesto':pr['ediciones'],'rectificaciones':list(rect.values()),
        'decisión de revisión':{k:plan[k] for k in ('aprobado por','decisión','fecha de decisión') if k in plan}})
    return result


def contrato_co_desarrollo(ref, canon, plan):
    """Contrato estructural de la copia común H2.1; ajeno a la aprobación del motor."""
    from hito2.base_comun import CAMPO, COLUMNAS, ESQUEMA

    return {'esquema':ESQUEMA, 'base H1 sha256':archivo_sha(ref),
            'canon H1 sha256':archivo_sha(canon), 'plan de ensayo sha256':archivo_sha(plan),
            'campo editable':CAMPO, 'metadatos excluidos de exportación':COLUMNAS,
            'aplicación oficial autorizada':False}


def preflight_co_desarrollo(ref, candidata, canon, plan, contrato):
    from hito2.base_comun import auditar

    if contrato!=contrato_co_desarrollo(ref,canon,plan):
        return resultado_bloqueado('Referencias H2.1 incompatibles',contrato.get('esquema'))
    e=abrir_json(plan)
    if any(e.get(k)!=contrato[k] for k in ('esquema','base H1 sha256','canon H1 sha256')):
        return resultado_bloqueado('Plan de ensayo ajeno al corte',contrato['esquema'])
    try:
        prueba=auditar(ref,candidata,e['plan por C25'])
    except (ValueError,KeyError,BadZipFile,XMLSyntaxError) as error:
        return resultado_bloqueado(str(error),contrato['esquema'])
    return Resultado({**prueba,'dictamen':'CONFORME ESTRUCTURAL','bloqueos':[],
                      'aplicación oficial autorizada':False})


def borrador(ref,candidata,xlsx):
    with Libro(ref) as r,Libro(candidata) as c:
        _,a,_=leer_bd(r)
        _,b,errors=leer_bd(c)
    with xlsxwriter.Workbook(xlsx,{'strings_to_formulas':False}) as w:
        precinto=w.add_worksheet('Referencia')
        precinto.write_row(0,0,['SHA-256 referencia',archivo_sha(ref)])
        precinto.write_row(1,0,['SHA-256 candidata',archivo_sha(candidata)])
        sheet=w.add_worksheet('Diferencias para revisión')
        sheet.write_row(0,0,['C25','Tipo','Campo','Antes','Propuesto','DXQ','Evidencia','Decisión'])
        sheet.freeze_panes(1,2)
        sheet.set_column('A:C',17)
        sheet.set_column('D:H',32)
        n=1
        for k in sorted(a.keys()|b.keys()):
            if k not in b:
                sheet.write_row(n,0,[k,'Ausente'])
                n+=1
                continue
            for campo in ORIGINALES:
                nuevo=b[k]
                previo=a.get(k)
                x=previo.valores[campo] if previo else None
                if nuevo.formulas[campo] is None and x!=nuevo.valores[campo]:
                    sheet.write_row(n,0,[k,'Edición' if previo else 'Alta',campo,jvalor(x),jvalor(nuevo.valores[campo])])
                    n+=1
        sheet.autofilter(0,0,n-1,7)
        if errors:
            o=w.add_worksheet('Bloqueos de estructura')
            for i,e in enumerate(errors):
                o.write_row(i,0,[e.get('fila'),e.get('C25'),e['causa']])



def desde_revision(ref,candidata,revision,ct,revisor,decision,fecha):
    libro=load_workbook(revision,data_only=False,read_only=True)
    try:
        meta=libro['Referencia']
        if (meta['B1'].value,meta['B2'].value)!=(archivo_sha(ref),archivo_sha(candidata)):
            raise ValueError('La referencia o candidata cambió desde la revisión')
        ae={}
        for c,t,k,antes,propuesto,q,fuente,firma in libro['Diferencias para revisión'].iter_rows(min_row=2,values_only=True):
            if firma!='APROBADO':
                continue
            if (c,k) in ae or not all(isinstance(x,str) and x.strip() for x in (c,k,q,fuente)):
                raise ValueError('Aprobación duplicada, incompleta o no literal')
            ae[c,k]=(sorted(set(q.split(' | '))),fuente)
    finally:
        libro.close()
    with Libro(ref) as a, Libro(candidata) as b:
        _,ra,e1=leer_bd(a)
        _,rb,e2=leer_bd(b)
    if e1 or e2 or not ra.keys()<=rb.keys():
        raise ValueError('La revisión no autoriza identificadores eliminados o inválidos')
    plan={'esquema':PLAN,'ligera_sha256':ct['ligera_sha256'],'canon_sha256':ct['canon_sha256'],
          'aprobado por':revisor,'decisión':decision,'fecha de decisión':fecha,'ediciones':[],
          'altas':[],'rectificaciones_identidad':[]}
    for c,x in rb.items():
        previo=ra.get(c)
        cambios={k:v for k,v in x.valores.items() if x.formulas[k] is None and v!=(previo.valores[k] if previo else None)}
        indices={(c,k) for k in cambios}
        if not indices<=ae.keys():
            raise ValueError(f'Campos pendientes de aprobación {sorted(indices-ae.keys())}')
        if not previo:
            info=[ae.pop((c,k)) for k in cambios]
            plan['altas'].append({'C25':c,'valores':valores_json(cambios),'ID común':[s for s in x.comunes if s],
                'evidencia':' | '.join(sorted({y for _,y in info})),'DXQ':sorted({q for qs,_ in info for q in qs})})
            continue
        identidad=set(cambios)&set(ID_ORIGINAL)
        if identidad:
            info=[ae.pop((c,k)) for k in identidad]
            plan['rectificaciones_identidad'].append({'C25':c,'lote C25':[c],
                'identidad antes':valores_json({k:previo.valores[k] for k in ID_ORIGINAL}),
                'identidad después':valores_json({k:x.valores[k] for k in ID_ORIGINAL}),
                'DXQ':sorted({q for qs,_ in info for q in qs}),'evidencia':' | '.join(sorted({y for _,y in info}))})
        for k in sorted(set(cambios)-identidad):
            qs,fuente=ae.pop((c,k))
            plan['ediciones'].append({'C25':c,'campo':k,'antes':jvalor(previo.valores[k]),'después':jvalor(x.valores[k]),
                                      'DXQ':qs,'evidencia':fuente})
    if ae:
        raise ValueError('Aprobaciones sin cambio subyacente')
    return plan

def main():
    p=ArgumentParser(description=__doc__)
    subs=p.add_subparsers(dest='acción',required=True)
    for n,paths in (('contrato',('motor','referencia','canon','informe')),
                    ('borrador',('referencia','candidata','salida')),
                    ('plan-revisado',('referencia','candidata','revisión','contrato','informe')),
                    ('preflight',('motor','referencia','candidata','contrato','canon','informe')),
                    ('exportar',('motor','referencia','candidata','contrato','canon','informe','salida'))):
        t=subs.add_parser(n)
        for k in paths:
            t.add_argument('--'+k,type=Path,required=True)
        if n=='plan-revisado':
            for k in ('revisor','decisión','fecha'):
                t.add_argument('--'+k,required=True)
        if n in ('preflight','exportar'):
            t.add_argument('--plan',type=Path)
    a=p.parse_args()
    if a.acción=='contrato':
        canon=abrir_json(a.canon)
        esquema=canon.get('versión')
        contrato=contrato_v7(a.motor,a.referencia,a.canon,esquema)
        validar(canon,esquema)
        guardar_json(a.informe,contrato)
        return
    if a.acción=='borrador':
        if a.salida.exists():
            p.error('Usar ruta nueva')
        borrador(a.referencia,a.candidata,a.salida)
        return
    try:
        if a.acción=='plan-revisado':
            guardar_json(a.informe,desde_revision(a.referencia,a.candidata,a.revisión,abrir_json(a.contrato),a.revisor,a.decisión,a.fecha))
            return
        r=preflight(a.motor,a.referencia,a.candidata,a.canon,abrir_json(a.contrato),abrir_json(a.plan) if a.plan else {})
        if a.acción=='exportar' and r.aprobado:
            escribir_copia(a.motor,a.salida,r)
    except (ValueError,TypeError,KeyError,ArithmeticError,BadZipFile,XMLSyntaxError,OSError) as e:
        r=resultado_bloqueado(str(e))
    guardar_json(a.informe,r.prueba)
    if not r.aprobado:
        raise SystemExit(2)


if __name__=='__main__':
    main()
