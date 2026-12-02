"""Cotejo adversarial independiente del plan de escritura, sobre los libros V7.1."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import ExitStack, closing
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZipFile
import json
import re

from openpyxl import load_workbook

from hito1.exportacion_v6 import guardar_json
from hito1.motor_v6 import LIGERA, Libro, S, celdas, filas
from hito1.reportes import CONSOLIDADO
from .auditar_comunas_v6 import CEN, cotejar_excel
from .auditar_comunas_v7 import LEGADO, NUEVA, ámbitos, términos
from .base_co_v4 import MAESTRO
from .base_co_v5 import leer_02a
from .entregables_co_v4 import PROPUESTAS
from .libros_co import CATALOGO, EVIDENCIA, FORMULARIO, HABITUAL, NUEVAS

VACÍOS = {17,19,4358,4359,4360,4605,4606,4615,4616,4635,4636}
INDEPENDIENTES = {4631,5674,5675,5681,5682,5683,5685,7193,7195,7196,7197,7198}
CO10 = {*range(7177,7183),*range(7614,7622),7625,7626,7627}
BAJAS = {'CO-945':'SAN PABLO','CO-954':'SAN JOSE DE MAIPO','CO-955':'SAN JOSE DE MAIPO',
         'CO-957':'TREGUACO','CO-959':'LA FLORIDA','CO-963':'LLAY LLAY','CO-964':'LA CALERA','CO-965':'LA CALERA'}
RE = 'C25-6828'


def número(c):
    return int(c[4:])


def examinar_base(h1, v7, v71):
    base,ant,fin = (leer_02a(p/LIGERA) for p in (h1,v7,v71))
    cambios = {c for c in fin if ant[c]!=fin[c]}
    assert {número(c) for c in cambios} == VACÍOS|{6828,7192}
    claves,físicas,_ = ámbitos(h1/LIGERA)
    assert claves['C25-5674'][:5] != claves['C25-5681'][:5]
    assert claves['C25-7192'][:5] != claves['C25-7193'][:5] != claves['C25-7195'][:5]
    assert 'caldera' in físicas[claves['C25-4631']]
    assert físicas[claves['C25-4358']]=={'la florida'}
    assert físicas[claves['C25-4605']]=={'la calera','nogales'}
    assert físicas[claves['C25-4615']]=={'la calera','la cruz'}
    assert claves['C25-0017'][:5] != claves['C25-0019'][:5]
    for c,r in fin.items():
        n = número(c)
        assert r['AV']==ant[c]['AV'] and r['BE']==ant[c]['BE'],c
        av = r['AV'].split(' | ') if r['AV'] else []
        assert av==sorted(set(av)) and all(re.fullmatch(r'CO-\d{3}',k) for k in av),c
        if any(r[k] is not None for k in ('BB','BC','BD','BE')):
            assert av and r['BE']==base[c]['AO'],c
            assert r['BD']==('APLICADO' if r['AO']!=base[c]['AO'] else 'NO APLICADO'),c
        if n in VACÍOS:
            assert ant[c]['AO']==LEGADO.search(ant[c]['AO'])[0] and r['AO']=='NO APLICA',c
            assert r['BC']==('Manual' if 4358<=n<=4360 else 'Automático'),c
        if n in INDEPENDIENTES|CO10:
            assert r==ant[c],c
        if n in CO10:
            if n<=7182:
                assert r['AO']=='NO APLICA' and r['AV']=='CO-963'
            else:
                # La fórmula de V7 también admite el literal ratificado que no es una transferencia.
                assert 'NINHUE y QUIRIHUE' in r['AO'] and 'TREHUACO' not in r['AO']
                assert 'FLORIDA' not in r['AO'] and not LEGADO.search(r['AO'])
    assert fin['C25-7192']['AO']==NUEVA.search(ant['C25-7192']['AO'])[0]
    assert términos(NUEVA.fullmatch(fin['C25-7192']['AO'])[1])=={'san juan de la costa','san pablo'}
    assert 'abastece habitualmente la comuna de CASABLANCA' in fin[RE]['AO']
    assert 'no se encuentra identificada' in fin[RE]['AO'] and fin[RE]['BC']=='Manual'
    with Libro(h1/LIGERA) as libro:
        em = {r['BA']:(r['I'],r['Z']) for n,r in libro.stream('BD Consolidado',cols={'BA','I','Z','E'})
              if n>4 and r.get('E')=='EMELCA 52C4'}
    assert em[RE]==('RE','SIN INFORMACION')
    ld = [c for c,valor in em.items() if valor==('LD','CASABLANCA') and claves[c]==claves[RE]]
    assert len(ld)==3 and all(ant[c]==fin[c] for c in ld),ld
    counts = Counter(x for r in fin.values() for x in (r['BB'] or '').split(' | ') if x)
    assert [counts[f'G1 – CO-0{i}'] for i in (2,3,4,5)]==[47,187,10,44]
    assert counts['G3 – CO-07']==280
    return base,ant,fin,claves,físicas,cambios,ld


def census(v7,fin,claves,físicas,cambios):
    with ZipFile(v7/EVIDENCIA) as z:
        históricos = json.loads(z.read('históricos-v7.json'))
        v7_ao = json.loads(z.read('censo-v7.json'))
        v7_retiros = json.loads(z.read('CO-01-v7.json'))
        v7_bajas = json.loads(z.read('CO-02-v7.json'))
    assert len(v7_retiros)==12 and all(fin[x['C25']]['AO']=='NO APLICA' for x in v7_retiros)
    assert sum(x['acción'].startswith('Retirada') for x in v7_bajas)==14
    assert len(históricos)==68 and sum(x['decisión'].startswith('Se conserva') for x in históricos)==40
    for x in históricos:
        c = x['C25']
        assert x['AO V7']==v7_ao[c]['V7']['AO'],c
        assert (fin[c]['AO']!=x['AO V7'])==(c in cambios),c
        x['AO V7.1'] = fin[c]['AO']
        x['disposición V7.1'] = 'Cláusula invalidada con acuerdo acreditado' if c in cambios else 'Se conserva V7'
    agrupados = defaultdict(list)
    for c,d in v7_ao.items():
        ao = d['H1']['AO'] or ''
        f,s = LEGADO.search(ao),CEN.search(ao)
        if f and s:
            ausentes = términos(f[1])
            sobrantes = términos(s[0].split('Alimentador:')[1][:-1])
            físico = físicas[claves[c]]
            pares = {frozenset((a,b)) for a in ausentes for b in sobrantes}
            if ausentes&sobrantes or frozenset(('florida','la florida')) in pares or frozenset(('caldera','la calera')) in pares:
                bloque = claves[c][:5],tuple(sorted(ausentes)),tuple(sorted(sobrantes))
                agrupados[bloque].append({'C25':c,'C':sorted(físico),'BO/AO H1':ao,
                                           'disposición':'Corrección V7.1' if c in cambios else
                                           'Se conserva el retiro CO-10 de V7' if número(c) in CO10 else
                                           'Sin acreditación de una diferencia invalidada por V7.1'})
    return históricos,[{'identidad':k[0],'faltantes BO':k[1],'sobrantes BO':k[2],'C25':v}
                        for k,v in sorted(agrupados.items())]


def índice(q):
    filas_id = {r[31].value or r[30].value:r for r in q[FORMULARIO].iter_rows(min_row=6,max_col=34)}
    assert len(filas_id)==q[FORMULARIO].max_row-5 and None not in filas_id
    return filas_id


def atributos(c):
    return (c.value, c.comment and (c.comment.text,c.comment.author),
            c.hyperlink and (c.hyperlink.target,c.hyperlink.location))


def examinar_consultas(x,y):
    assert x.sheetnames==y.sheetnames==[HABITUAL,FORMULARIO]
    antes,fin = índice(x),índice(y)
    assert set(antes)-set(fin)==BAJAS.keys() and not set(fin)-set(antes)
    for k in antes:
        if k in BAJAS:
            assert antes[k][28].value==BAJAS[k] and antes[k][33].value=='Sobrante'
            assert antes[k][29].value is None and not any(c.comment for c in antes[k])
        else:
            assert list(map(atributos,antes[k]))==list(map(atributos,fin[k])),k
    assert y[FORMULARIO].auto_filter.ref=='A5:AH180'
    assert Counter(row[33].value for row in fin.values())=={
        'Sobrante':125,'Faltante':9,'Seguimiento documental':2,'Vigencia / listado habitual':39}
    assert 'GC-63228E0286' in fin
    h = y[HABITUAL]
    for t in ('H','I','J','K','L','T','U','W'):
        assert [c.value for c in x[HABITUAL][t]]==[c.value for c in h[t]][:x[HABITUAL].max_row],t
    nuevas = list(h.iter_rows(min_row=x[HABITUAL].max_row+1,values_only=True))
    assert {r[3] for r in nuevas if r[2]=='CUQUIMO'}=={'OSORNO','SAN JUAN DE LA COSTA','SAN PABLO'}
    assert {r[2] for r in nuevas if r[3] is None}=={'VOLCAN','SAN JOSE DE MAIPO'}
    assert all(r[5]=='Referencia histórica corregida — titularidad en reserva' for r in nuevas if r[2]=='CANADA')
    assert 'RE mantiene Z SIN INFORMACION' in h['G153'].value
    assert all('TREGUACO' not in str(r[3]) for r in nuevas)
    assert not set('SAN PABLO|RIO BUENO|MAICOLPUE|TROSCO|SAN ANTONIO|HIJUELAS'.split('|'))&{r[2] for r in nuevas}
    return {'V7':len(antes),'V7.1':len(fin),'diferencias retiradas':len(BAJAS),'nuevas solicitudes':0}


def examinar_maestro(h1,v7,v71,fin):
    with ExitStack() as stack:
        def abrir(path, **kwargs):
            return stack.enter_context(closing(load_workbook(path, **kwargs)))
        a,b = (abrir(p/MAESTRO) for p in (v7,v71))
        q,q1 = (abrir(p/NUEVAS) for p in (v7,v71))
        verificación = examinar_consultas(q,q1)
        d = abrir(v71/MAESTRO,data_only=True,read_only=True)
        la = abrir(v71/LIGERA)
        con = abrir(h1/CONSOLIDADO)
        assert a.sheetnames==b.sheetnames
        a_co = {r[0].value:r for r in a['Comunas'].iter_rows(min_row=2)}
        b_co = {r[0].value:r for r in b['Comunas'].iter_rows(min_row=2)}
        assert list(a_co)==list(b_co)==[f'CO-{n:03}' for n in range(1,988)]
        assert all(set((r['AV'] or '').split(' | '))-{' '}<=b_co.keys() for r in fin.values() if r['AV'])
        for key,row in b_co.items():
            assert not re.search(r'Libro de nuevas consultas, fila\(s\)|\bfila\(s\) \d',row[6].value),key
            assert 'TREGUACO' not in row[6].value
            for i in (0,1,2,3,7,8,9,10,11):
                assert a_co[key][i].value==row[i].value,key
                if i!=0:
                    assert atributos(a_co[key][i])==atributos(row[i]),key
            if key not in ('CO-986','CO-987'):
                assert [x.value for x in a_co[key][4:6]]==[x.value for x in row[4:6]],key
        estados = Counter((r[4].value,r[5].value) for r in b_co.values())
        assert estados=={('Automático','Trabajado'):975,('Manual','Pendiente'):10,('Insuficiente','Pendiente'):2}
        assert 'titularidad' in b_co['CO-255'][6].value and 'CGE negó' in b_co['CO-255'][6].value
        assert '¿' in b_co['CO-337'][6].value and '¿' in b_co['CO-985'][6].value
        assert [d['Resumen'][k].value for k in ('B3','B7','B13','B14')]==[987,2275,10,2]
        assert not any(c.hyperlink or c.data_type=='f' or c.font.underline or
                       (c.font.color is not None and c.font.color.type=='theme' and c.font.color.theme==10)
                       for (c,) in la['BD Consolidado'].iter_rows(min_row=5,min_col=48,max_col=48) if c.value)
        archivos = {CONSOLIDADO:con,NUEVAS:q1,LIGERA:la,None:b}
        enlaces = 0
        for sheet in b:
            for row in sheet:
                for cell in row:
                    link = cell.hyperlink
                    if not link:
                        continue
                    enlaces += 1
                    archivo = unquote(link.target) if link.target else None
                    if archivo==EVIDENCIA:
                        assert sheet.title==CATALOGO and cell.coordinate=='D26'
                        continue
                    m = re.fullmatch(r"'?([^'!]+)'?!([A-Z]+\d+)",link.location or '')
                    assert m and archivo in archivos and m[1] in archivos[archivo].sheetnames,(sheet.title,cell.coordinate,link)
                    objetivo = archivos[archivo][m[1]]
                    destino = objetivo[m[2]].value
                    if archivo==CONSOLIDADO:
                        # Algunas plantillas comienzan en B y enlazan al inicio de la fila A.
                        assert any(x.value is not None for x in objetivo[objetivo[m[2]].row]),link
                    else:
                        assert destino is not None,(sheet.title,cell.coordinate,link)
                    if archivo==NUEVAS:
                        assert cell.value in destino.split(' | '),(cell.value,destino)
                    if archivo==LIGERA:
                        assert cell.value in fin[destino]['AV'].split(' | '),(cell.value,destino)
        verificación.update({'fichas CO':len(b_co),'fichas totales':2275,'enlaces maestro verificados':enlaces,
                             'automáticas':975,'manuales':10,'insuficientes':2})
    return verificación


def auditar(h1,v6,v7,v71,evidencia):
    base,antes,fin,claves,físicas,cambios,ld = examinar_base(h1,v7,v71)
    estructura = cotejar_excel(h1/LIGERA,v71/LIGERA)
    with Libro(v7/LIGERA) as a, Libro(v71/LIGERA) as b:
        hoja = a.hojas['BD Consolidado']
        assert a.partes==b.partes and all(a.z.read(p)==b.z.read(p) for p in a.partes-{hoja})
        xml = b.parse(hoja)
        assert all(x.find(S+'f') is None for n,r in filas(xml).items() if n>4 for k,x in celdas(r).items() if k=='AV')
        assert not any(re.fullmatch(r'AV\d+',x.get('ref','')) for x in xml.iter(S+'hyperlink'))
    corte = estructura['inspección OOXML'].pop('V6')
    estructura['inspección OOXML']['V7.1'] = corte
    assert corte['error de referencia almacenado']==dict.fromkeys(('AQ','AT','AU'),0)
    with ZipFile(v6/EVIDENCIA) as z:
        g3 = json.loads(z.read('correspondencias-g3-v6.json'))
    assert sum(bool(x['destino']) for x in g3)==11 and sum(not x['destino'] for x in g3)==3
    assert all(antes[x['C25']]==fin[x['C25']] for x in g3)
    assert (v7/PROPUESTAS).read_bytes()==(v71/PROPUESTAS).read_bytes()
    historial,patrones = census(v7,fin,claves,físicas,cambios)
    verificación = examinar_maestro(h1,v7,v71,fin)
    res = {'C25 auditados':len(base),'delta AO':sorted(cambios),'LD EMELCA intactos':ld,
           'conservaciones de V7':sum(x['disposición V7.1']=='Se conserva V7' for x in historial),
           'históricos auditados':len(historial),'estructural':estructura,**verificación}
    guardar_json(evidencia/'auditoría-v7-1.json',res)
    guardar_json(evidencia/'históricos-v7-1.json',historial)
    guardar_json(evidencia/'patrones-bo-v7-1.json',patrones)
    return res


def main():
    p = ArgumentParser(description=__doc__)
    for k in ('h1','v6','v7','v71','evidencia'):
        p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(auditar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
