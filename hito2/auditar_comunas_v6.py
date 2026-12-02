"""Comprueba V6 desde los originales y los libros guardados."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import unquote
from zipfile import ZipFile
import csv
import json
import re

from openpyxl import load_workbook

from hito1.canon_v821 import PAQUETE
from hito1.exportacion_v6 import guardar_json
from hito1.motor_v6 import LIGERA, Libro, S, celdas, filas
from hito1.reportes import CONSOLIDADO
from .auditar_comunas_v5 import leer_bd, verificar_g2
from .base_co_v4 import MAESTRO
from .base_co_v5 import leer_02a
from .base_co_v5 import cotejar_h1
from .entregables_co_v4 import PROPUESTAS
from .libros_co import EVIDENCIA, FORMULARIO, HABITUAL, NUEVAS

CEN = re.compile(r'Comentario CEN:\s*Empresa Distribuidora informa comunas adicionales a las declaradas por Alimentador:\s*[^.\r\n]+\.',re.I)
APROBADOS={**{f'C25-{n:04d}':'CO-010' for n in range(7086,7090)},
           **{f'C25-{n:04d}':'CO-011' for n in range(1975,1979)},
           'C25-0269':'CO-015','C25-0270':'CO-015','C25-0751':'CO-281'}
EXCLUIDOS={'C25-6320','C25-0165','C25-0452'}
RE_EMELCA='C25-6828'


def coincidencia_k(k):
    return ' '.join(re.sub(r'[^a-z0-9]+',' ',k.lower()).split())


def retirar_g2_independiente(texto):
    return (' '.join(CEN.sub('',texto).split()) or 'NO APLICA') if isinstance(texto,str) and CEN.search(texto) else texto


def verificar_av(id_, valor, previstos, existentes):
    ids=(valor.split(' | ') if valor else [])
    if ids!=sorted(set(ids)) or set(ids)!=previstos or not set(ids)<=set(existentes):
        raise ValueError(f'AV sin relación pertinente para {id_}: {valor!r}')
    return ids


def cotejar_excel(h1, v6):
    valid=cotejar_h1(h1,v6)
    cached={}
    for corte,path in (('H1',h1),('V6',v6)):
        with Libro(path) as l:
            doc=l.parse(l.hojas['BD Consolidado'])
            _,_,t=l.tabla('BD_Consolidado')
            cols=t.find(S+'tableColumns')
            assert len(set(k.get('id') for k in cols))==len(cols)
            assert len(set(k.get('name').casefold() for k in cols))==len(cols)
            header=celdas(filas(doc)[4])
            assert l.valor(header['BA'])==cols[52].get('name')=='ID registro'
            assert l.valor(header['AV'])==cols[47].get('name')=='ID Comunas'
            errores={k:0 for k in ('AQ','AT','AU')}
            fórmulas=errores.copy()
            for n,row in filas(doc).items():
                if n<=4:
                    continue
                row_cells=celdas(row)
                for k in errores:
                    if k in row_cells:
                        f=row_cells[k].find(S+'f')
                        fórmulas[k]+=f is not None
                        errores[k]+=row_cells[k].get('t')=='e' and l.valor(row_cells[k])=='#REF!'
            w=l.parse('xl/workbook.xml')
            cached[corte]={'error de referencia almacenado':errores,'celdas fórmula':fórmulas,
                           'rango tabla':t.get('ref'),'rango filtro':t.find(S+'autoFilter').get('ref'),
                           'hojas':len(l.hojas),'hojas ocultas':sum(s.get('state') in ('hidden','veryHidden') for s in w.find(S+'sheets'))}
    for k in ('error de referencia almacenado','celdas fórmula','hojas','hojas ocultas'):
        assert cached['V6'][k]==cached['H1'][k],k
    return {**valid,'inspección OOXML':cached,'validación en Excel nativo':'Pendiente'}


def cotejar_maestro(v5,v6,internos,man):
    a=load_workbook(v5/MAESTRO)
    b=load_workbook(v6/MAESTRO)
    q=load_workbook(v6/NUEVAS)
    prev=load_workbook(v5/NUEVAS)
    try:
        assert a.sheetnames==b.sheetnames
        assert q.sheetnames==prev.sheetnames==[HABITUAL,FORMULARIO]
        orig=a['Comunas']
        s=b['Comunas']
        assert s.max_column==orig.max_column and s.max_row==orig.max_row+len(internos)
        ids={}
        for row in s.iter_rows(min_row=2):
            ident=row[0].value
            assert re.fullmatch(r'CO-\d{3,}',ident) and ident not in ids
            ids[ident]=row[0].row
            assert row[6].value and row[6].hyperlink is None and row[6].alignment.wrap_text
            assert row[4].value in ('Automático','Manual','Insuficiente')
            if ident in man:
                assert row[4].value==man[ident]['curso'] and row[5].value!='Trabajado' and man[ident]['pregunta'] in row[6].value
        for n in range(1,orig.max_row+1):
            for j in (1,2,3,4,8,9,10,11,12):
                u,v=orig.cell(n,j),s.cell(n,j)
                assert u.value==v.value and u.hyperlink==v.hyperlink and (
                    (u.comment is None and v.comment is None) or u.comment.text==v.comment.text),u.coordinate
        with ZipFile(v5/MAESTRO) as z1, ZipFile(v6/MAESTRO) as z2:
            comparables=set(z1.namelist())&set(z2.namelist())
            difs={p for p in comparables if z1.read(p)!=z2.read(p)}
            assert len(difs)==3,difs
        ss=q[FORMULARIO]
        prevs=prev[FORMULARIO]
        for n in range(6,prevs.max_row+1):
            for c in list(range(1,31))+[32,34]:
                assert ss.cell(n,c).value==prevs.cell(n,c).value,(n,c)
        assert ss.auto_filter.ref==f'A5:AH{ss.max_row}'
        for x in internos:
            c=x['ID CO']
            row=s[ids[c]]
            assert ids[c]==x['fila maestro']
            assert 'No fue consultada' in row[3].value and row[4].value=='Automático'
            assert str(row[0].hyperlink.location)==f"'{FORMULARIO}'!AE{x['filas consulta'][0]}"
            assert PurePosixPath(unquote(row[0].hyperlink.target)).name==NUEVAS
            for n in x['filas consulta']:
                assert c in ss[f'AE{n}'].value.split(' | ') and ss[f'AH{n}'].value=='Sobrante'
                assert 'No fue consultada' in ss[f'AG{n}'].value
                if n>prevs.max_row:
                    assert ss[f'AF{n}'].value is None
        assert list(ids)==[f'CO-{n:03d}' for n in range(1,len(ids)+1)]
        return ids,{'fichas':len(ids),'originales preservadas':orig.max_row-1,'filas de consultas':ss.max_row-5,
                    'filas nuevas de consultas':ss.max_row-prevs.max_row,'partes 03 modificadas':sorted(difs)}
    finally:
        for w in (a,b,q,prev):
            w.close()


def auditar(h1,v5,v6,evidencia,adjunto):
    with ZipFile(h1/PAQUETE) as z:
        canon=json.loads(z.read('canonico/diagnostico-vigente.json'))
    with ZipFile(v5/EVIDENCIA) as z:
        datos=json.loads(z.read('casos-v5.json'))
    b1,b5,b6=(leer_02a(x/LIGERA) for x in (h1,v5,v6))
    raw=leer_bd(h1/LIGERA)
    assert len(raw)==len(b6)==7656 and b6.keys()==b5.keys()==b1.keys()==raw.keys()
    hst=datos['diferencias G2']
    cmp=verificar_g2(canon,hst,raw)
    assert not any(x['fuera de alcance'] or x['sin acreditar ni reservar'] for x in cmp)
    históricos={c:x['DXI'] for x in hst for c in x['C25 acreditados']}
    padres={raw[c]['clave']:dxi for c,dxi in históricos.items()}
    h1_g2={c for c,r in raw.items() if CEN.search(r['AO'] or '')}
    esperado=h1_g2|históricos.keys()
    internos=json.loads((evidencia/'casos-internos-g2-v6.json').read_text())
    corte={c:k for k in internos for c in k['C25']}
    assert set(corte)==esperado and sum(len(k['C25']) for k in internos)==len(esperado)
    assert len({r['DXI'] for r in internos})==len(internos)
    nuevas=defaultdict(set)
    for c in esperado:
        r=corte[c]
        assert tuple(raw[c]['clave']) in {tuple(coincidencia_k(k) for k in x) for x in r['claves']}
        if raw[c]['clave'] in padres:
            assert r['DXI']==padres[raw[c]['clave']]
        else:
            nuevas[r['DXI']].add(raw[c]['clave'])
    assert all(len(x)==1 for x in nuevas.values())
    assert sum(len(x)>1 for x in nuevas.values())==0

    manual=json.loads((evidencia/'preguntas-manuales-v6.json').read_text())
    ma,lib=cotejar_maestro(v5,v6,internos,manual['fichas'])
    w=load_workbook(v6/MAESTRO,read_only=True)
    try:
        catálogo=list(w['Casuísticas CO'].values)
        conteos=Counter(t for r in b6.values() for t in (r['BB'] or '').split(' | ') if t)
        assert any(x[0]=='Resultado' and x[2]==sum(bool(r['BB']) for r in b6.values()) for x in catálogo)
        assert all(x[2]==conteos[x[0]] for x in catálogo if x[1]=='C25 únicos con ese código')
    finally:
        w.close()
    restablecer={c:co for co,x in manual['fichas'].items() for c in x['destinos Manual']
                if co in ('CO-036','CO-378')}
    once=set(APROBADOS)
    cambios_ao=[]
    for c,r in b6.items():
        ids=set((b5[c]['AV'] or '').split(' | '))-{''}
        if c in esperado:
            ids.add(corte[c]['ID CO'])
        if c in once:
            ids.add(APROBADOS[c])
        if c in restablecer:
            assert restablecer[c]==b1[c]['AV'],c
            ids.add(restablecer[c])
        verificar_av(c,r['AV'],ids,ma)
        if r['BB']:
            assert ids and r['BC'] in ('Automático','Manual','Insuficiente')
            assert r['BE']==b1[c]['AO']
            assert r['BD']==('APLICADO' if r['AO']!=b1[c]['AO'] else 'NO APLICADO')
        else:
            assert all(r[k] is None for k in ('BC','BD','BE'))
        prior=b5[c]['AO']
        if c in once:
            assert r['AO']=='NO APLICA',c
        elif c==RE_EMELCA:
            assert r['AO']==b1[c]['AO'] and r['BC']=='Manual' and r['BD']=='NO APLICADO'
        else:
            assert r['AO']==retirar_g2_independiente(prior),c
        if c in EXCLUIDOS:
            assert r['AO']=='NO APLICA' and not r['AV'] and not r['BB'],c
        if r['AO']!=prior:
            cambios_ao.append(c)
        assert not CEN.search(r['AO'] or ''),c
    assert (v5/PROPUESTAS).read_bytes()==(v6/PROPUESTAS).read_bytes()
    assert (h1/CONSOLIDADO).read_bytes()==(v6/CONSOLIDADO).read_bytes()
    with adjunto.open(encoding='utf-8-sig',newline='') as f:
        filas_csv=list(csv.DictReader(f,delimiter=';'))
    conciliado=[]
    for x in filas_csv:
        c=x['C25']
        assert int(x['Fila'])==raw[c]['fila']
        for k,original in (('ID CO H1',b1[c]['AV']),('ID CO V5',b5[c]['AV']),('Casuística',b5[c]['BB']),
                           ('Tratamiento',b5[c]['BC']),('Aplicación',b5[c]['BD']),('AO H1',b1[c]['AO']),('AO V5',b5[c]['AO'])):
            assert x[k]==(original or ''),(c,k)
        conciliado.append({'observado':x,'V6':b6[c]})
    g3_especial={c for q in datos['diagnóstico por DXQ'].values() if q.get('correspondencia')=='G3-A'
                 for c in q['C25 acreditados'] if q['ID común'] in (b6[c]['AV'] or '').split(' | ')}
    assert len(g3_especial)==39
    s={'C25':len(b6),'cotejo CSV':len(conciliado),'históricos G2':len(históricos),'claves de observación BO':len({raw[c]['clave'] for c in h1_g2}),
       'observaciones BO':len(h1_g2),'alcance total G2':len(esperado),'C25 AO modificados V5':len(cambios_ao),
       'C25 G3-A conservados':len(g3_especial),'conservación fórmulas':cotejar_excel(h1/LIGERA,v6/LIGERA),
       'maestro y consultas':lib,
       'C25 sin AV V5':sum(bool(r['BB'] and not r['AV']) for r in b5.values()),
       'C25 sin AV V5 con BD aplicado':sum(bool(r['BB'] and not r['AV'] and r['BD']=='APLICADO') for r in b5.values()),
       'C25 con Pendiente BC V5':sum('Pendiente' in (r['BC'] or '') for r in b5.values()),
       'C25 sin AV V6':sum(bool(r['BB'] and not r['AV']) for r in b6.values()),
       'C25 con CEN V5':sum('Comentario CEN' in (r['AO'] or '') for r in b5.values()),
       'C25 con CEN V6':sum('Comentario CEN' in (r['AO'] or '') for r in b6.values()),
       'pérdidas AV H1 en V5 y resultado V6':{c:b6[c]['AV'] for c,r in b1.items() if r['AV'] and not b5[c]['AV']},
       'claves históricas G2':len(padres),'claves nuevas sin antecedente inventariado G2':len(nuevas),
       'casuísticas':dict(Counter(k for r in b6.values() for k in (r['BB'] or '').split(' | ') if k))}
    guardar_json(evidencia/'auditoría-v6.json',s)
    guardar_json(evidencia/'observaciones-v5-conciliadas-v6.json',conciliado)
    guardar_json(evidencia/'reconstrucción-claves-g2-v6.json',cmp)
    return s


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('h1','v5','v6','evidencia','adjunto'):
        p.add_argument('--'+k,required=True,type=Path)
    print(json.dumps(auditar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
