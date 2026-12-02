"""Verificaciones adversariales sobre los XLSX V7 materializados."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import unquote
import json
import re

from openpyxl import load_workbook

from hito1.exportacion_v6 import guardar_json
from hito1.motor_v6 import LIGERA, Libro
from hito1.reportes import CONSOLIDADO
from .auditar_comunas_v6 import cotejar_excel
from .base_co_v4 import MAESTRO
from .base_co_v5 import leer_02a
from .entregables_co_v4 import PROPUESTAS
from .fuentes_co_v7 import anexos
from .libros_co import FORMULARIO, HABITUAL, NUEVAS
from .revision_co_v7 import comuna

SEP=re.compile(r'(?<=\.)\s+')
LEGADO=re.compile(r'Respecto a la falta de (?:la comuna|las comunas) (.+?) la Empresa Distribuidora indica que '
                  r'esta situación es dependiente de la topología en la red\.',re.I)
NUEVA=re.compile(r'Respecto de la ausencia de registros de (?:la comuna de|las comunas de) (.+?), la Empresa Distribuidora informa que .+?'
                 r'transferencias de carga hacia otros alimentadores realizadas con anterioridad al evento\.',re.I)
ANTERIOR=re.compile(r'La Empresa Distribuidora informa que (.+?) no result.+?transferencias de carga hacia otros alimentadores antes del evento\.',re.I)


def términos(v):
    return {comuna(x) for x in re.split(r'\s+y\s+|,',v)}


def clave_of(datos):
    def cadena(v):
        return ' '.join(str(v).lower().replace('-',' ').split())
    return tuple(cadena(datos[k]) for k in ('H','AG','G','D','E','A','B','U','V'))


def ámbitos(h1):
    por_id={}
    con=defaultdict(set)
    con_ids=defaultdict(set)
    with Libro(h1) as l:
        for n,r in l.stream('BD Consolidado',cols=set('A B D E G H U V Z AG BA'.split())):
            if n<=4:
                continue
            k=clave_of(r)
            por_id[r['BA']]=k
            con[k].add(comuna(r['Z']))
            con_ids[k].add(r['BA'])
    return por_id,con,con_ids


def formularios(v6,v7,post,altas,g2):
    l1=load_workbook(v6/NUEVAS)
    l2=load_workbook(v7/NUEVAS)
    try:
        assert l1.sheetnames==l2.sheetnames==[HABITUAL,FORMULARIO]
        x,y=l1[FORMULARIO],l2[FORMULARIO]
        def index(s):
            o={}
            for r in s.iter_rows(min_row=6):
                id_=r[31].value or r[30].value
                assert id_ and id_ not in o,(s.title,id_)
                o[id_]=r
            return o
        x0,x1=index(x),index(y)
        bajas={r['GC'] for r in post if r['acción'].startswith('Retirada')}
        a={r['ID GC'] for r in altas}
        assert set(x1)==set(x0)-bajas|a
        for id_,orig in x0.items():
            if id_ not in bajas:
                assert [(c.value,c.comment.text if c.comment else None) for c in orig]==[
                    (c.value,c.comment.text if c.comment else None) for c in x1[id_]],id_
        for n in a:
            rr=x1[n]
            assert rr[33].value=='Vigencia / listado habitual' and rr[29].value is None
            assert all(rr[29].coordinate not in d.sqref for d in y.data_validations.dataValidation)
        assert all(x1[k][0].row==n for k,n in g2.items())
        assert y.auto_filter.ref==f'A5:AH{y.max_row}'
        old,new=l1[HABITUAL],l2[HABITUAL]
        assert new.max_row==old.max_row+len(altas)
        assert sum(r[5]=='Listado vigente desconocido' and r[3] is None for r in new.values)==len(altas)
        return {'bajas':len(bajas),'altas':len(a),'final':len(x1),'internas G2':len(g2)}
    finally:
        l1.close()
        l2.close()


def maestro(v6,v7,b7,g2,internos):
    a=load_workbook(v6/MAESTRO)
    b=load_workbook(v7/MAESTRO)
    d=load_workbook(v7/MAESTRO,data_only=True,read_only=True)
    try:
        assert a.sheetnames==b.sheetnames
        x,y=a['Comunas'],b['Comunas']
        idx={r[0].value:r for r in y.iter_rows(min_row=2)}
        assert list(idx)==[f'CO-{i:03d}' for i in range(1,len(idx)+1)]
        assert y.max_column==x.max_column and y.max_row==x.max_row+len(internos)
        for i in range(2,x.max_row+1):
            for j in (1,2,3,4,8,9,10,11,12):
                p,s=x.cell(i,j),y.cell(i,j)
                assert p.value==s.value and (p.comment.text if p.comment else None)==(s.comment.text if s.comment else None),(i,j)
            antes,después=x.cell(i,1),y.cell(i,1)
            if antes.value not in g2:
                assert antes.hyperlink==después.hyperlink
        for k,n in g2.items():
            assert idx[k][0].hyperlink.location==f"'{FORMULARIO}'!AE{n}"
        for k in internos.values():
            r=idx[k['ID CO']]
            assert r[4].value==k['curso']
            if k['curso']=='Manual':
                assert r[5].value=='Pendiente' and k['pregunta'] in r[6].value
            loc=r[0].hyperlink
            assert PurePosixPath(unquote(loc.target)).name==LIGERA
            coincidencia=re.fullmatch(r"'BD Consolidado'!BA(\d+)",loc.location)
            assert coincidencia and list(b7)[int(coincidencia[1])-5]==k['C25'][0]
        assert all(r[6].value and not r[6].hyperlink and r[4].value!='Pendiente' and
                   (r[4].value not in ('Manual','Insuficiente') or r[5].value!='Trabajado')
                   for r in idx.values())
        total=sum(b[s].max_row-1 for s in ('Alimentadores','Comunas','Mecanismos','SE no informadas','LD no informados'))
        assert d['Resumen']['B3'].value==len(idx) and d['Resumen']['B7'].value==total
        return set(idx), {'CO':len(idx),'transversal':total,'rangos válidos':True}
    finally:
        a.close()
        b.close()
        d.close()


def auditar(h1,v6,v7,regla,evidencia):
    a,anexo=anexos(regla)
    b1,b6,b7=(leer_02a(p/LIGERA) for p in (h1,v6,v7))
    prot=cotejar_excel(h1/LIGERA,v7/LIGERA)
    keys,pool,dest=ámbitos(h1/LIGERA)
    cargar=lambda f:json.loads((evidencia/f).read_text())
    previo=cargar('censo-v7.json')
    g2=cargar('G2-enlaces-v7.json')
    intern=cargar('fichas-internas-v7.json')
    mapa_h=cargar('CO-08-v7.json')
    h_exp=cargar('históricos-v7.json')
    p01={x['C25'] for x in cargar('CO-01-v7.json')}
    p02=cargar('CO-02-v7.json')
    assert [x['GC'] for x in p02]==[x['GC'] for x in anexo]
    q=formularios(v6,v7,p02,mapa_h['nuevas coberturas'],g2)
    fichas,m=maestro(v6,v7,b7,g2,intern)
    esperado={c for c,v in b6.items() if LEGADO.search(v['AO'] or '')}
    assert a==esperado=={x['C25'] for x in h_exp if x['genérico']}
    assert len({keys[c][:5] for c in esperado})==23
    tocados=set()
    casos_tr=0
    removidas=set()
    for c,r in b7.items():
        viejo=b6[c]
        orig=b1[c]
        assert r==previo[c]['V7'] and orig==previo[c]['H1'] and viejo==previo[c]['V6'],c
        ids=(r['AV'] or '').split(' | ') if r['AV'] else []
        ids0=(viejo['AV'] or '').split(' | ') if viejo['AV'] else []
        assert ids==sorted(set(ids)) and set(ids0)<=set(ids)<=fichas,c
        if r['BB']:
            assert ids and r['BE']==orig['AO']
            assert r['BD']==('APLICADO' if r['AO']!=orig['AO'] else 'NO APLICADO')
        assert 'Pendiente' not in (r['BC'] or '') and 'informa comunas adicionales' not in (r['AO'] or '')
        assert all(co in g2 or int(co[3:])<858 or any(x['ID CO']==co and c in x['C25'] for x in intern.values()) for co in ids)
        t,t0=r['AO'] or '',viejo['AO'] or ''
        if viejo['BB'] and any(k in viejo['BB'] for k in ('CO-02','CO-03','CO-04')):
            assert t==t0,c
        tr=ANTERIOR.search(t0)
        if tr:
            nuevo=NUEVA.search(t)
            assert nuevo and términos(tr[1])==términos(nuevo[1]),c
            t=NUEVA.sub('',t).strip()
            t0=ANTERIOR.sub('',t0).strip()
            tocados.add(c)
            casos_tr+=1
        ml=LEGADO.search(t0)
        if ml:
            pres=términos(ml[1])&pool[keys[c]]
            if pres:
                removidas.add(c)
                rx=LEGADO.search(t)
                assert (términos(rx[1]) if rx else set())==términos(ml[1])-pres,c
                sobrante=LEGADO.sub('',t0).strip()
                a_t=('' if t=='NO APLICA' else LEGADO.sub('',t)).strip()
                assert sobrante==a_t,c
                tocados.add(c)
                continue
            assert ml[0] in t,c
        if c in p01:
            assert r['AO']=='NO APLICA' and len(pool[keys[c]])==3,c
            tocados.add(c)
        elif c in {'C25-6729','C25-5855',*(f'C25-{i}' for i in range(4801,4806))}:
            assert r['BC']=='Manual' and 'no se pronuncia' not in t and r['BD']=='APLICADO',c
            tocados.add(c)
        else:
            assert t==t0,c
    assert len(p01)==12 and casos_tr==280
    assert {f'C25-{i}' for i in (7614,7615,7616,7617,7618,7619,7620,7621,7625,7626,7627,*range(7177,7183))}==removidas
    assert tocados=={c for c,r in b7.items() if r['AO']!=b6[c]['AO']}
    assert (h1/CONSOLIDADO).read_bytes()==(v7/CONSOLIDADO).read_bytes()
    assert (v6/PROPUESTAS).read_bytes()==(v7/PROPUESTAS).read_bytes()
    for h in mapa_h['nuevas coberturas']:
        assert not h['H resultado'] and set(h['H original'])<=set(h['rectificadas'])
    for c in ('C25-6320','C25-0165','C25-0452'):
        assert b7[c]==b6[c] and b7[c]['AV'] is None
    res={'estructural':prot,'históricos':len(esperado),'claves':len({keys[c][:5] for c in esperado}),
        'falsas ausencias con presencia reconstruida desde H1':sorted(removidas),
        'C25 AO cotejados':len(b7),'cambios AO acreditados':len(tocados),'transferencias':casos_tr,
        'CO-03 intactos':sum('CO-03' in (r['BB'] or '') for r in b7.values()),
        'consultas':q,'maestro':m,'prueba funcional Excel nativo':'Pendiente'}
    guardar_json(evidencia/'auditoría-v7.json',res)
    return res


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('h1','v6','v7','regla','evidencia'):
        p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(auditar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
