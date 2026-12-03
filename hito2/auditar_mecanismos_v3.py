"""Lectura adversarial de los resultados físicos, ajena al escritor."""

from collections import Counter
from decimal import Decimal

from hito1.diagnostico import normalizar
from hito1.exportacion_v6 import esquema_exportable, leer_bd, ORIGINALES
from hito1.motor_v6 import Libro, S, celdas, filas
from .base_comun import normalizar_xml
from .fuentes_mecanismos import LIGERA, MAESTRO
from .mecanismos import segundo
from .plan_mecanismos_v3 import NEUTRO, leer_base, perfil


def xml_celda(c):
    return normalizar_xml(c) if c is not None else None


def protegidos(a, b, editables):
    assert set(a.z.namelist())==set(b.z.namelist())
    for p in set(a.z.namelist())-set(editables):
        assert a.z.read(p)==b.z.read(p), p


def auditar_base(h21, v2, salida, decisiones, destinos, base, canon, datos):
    original, anterior, final = (leer_base(x/LIGERA) for x in (h21, v2, salida))
    assert list(original)==list(anterior)==list(final)
    delta = {'V2 a V3': Counter(), 'H2.1 a V3': Counter()}
    detalles = []
    for c, x in final.items():
        for k in ('W','AM','AN','BF','BG','BH','BI','BJ'):
            if x[k]!=anterior[c][k]:
                delta['V2 a V3'][k]+=1
            if x[k]!=original[c][k]:
                delta['H2.1 a V3'][k]+=1
            if k in ('W','AM','AN') and (x[k]!=original[c][k] or anterior[c][k]!=original[c][k]):
                detalles.append({'C25':c, 'campo':k, 'valores':perfil(k, original[c][k], anterior[c][k], x[k]),
                                 'CLAVE':base[c]['CLAVE'], 'atribución':destinos.get(c,{}).get('disposición V3')})
        assert x['W']==anterior[c]['W'] and x['U']==original[c]['U'] and x['V']==original[c]['V'], c
        w = original[c]['W'] if x['W']!=original[c]['W'] else None
        am = original[c]['AM'] if x['AM']!=original[c]['AM'] else None
        assert x['BI']==w and (w is None or isinstance(x['BI'],Decimal)) and x['BJ']==am, c
        assert x['AN']==NEUTRO and (not x['BH'] or (x['BH']=='APLICADO')==(w is not None or x['AM']!=original[c]['AM'])), c
        if x['AM']!=anterior[c]['AM']:
            assert anterior[c]['AM']!=original[c]['AM'] and anterior[c]['AM']!=NEUTRO and c in destinos, c
            assert not any(t in x['AM'] for t in ('C25-','DXQ-','M04','Disponibilidad informada','Bloque pendiente','Antecedente de cálculo','Recuperación parcial ajena')), c
        if x['W']!=original[c]['W']:
            assert x['W']>=x['V']
    assert delta['V2 a V3']['AN']==16 and delta['V2 a V3']['W']==0
    assert delta['H2.1 a V3']['AN']==0 and delta['H2.1 a V3']['W']==835
    assert sum(anterior[c]['AM']==NEUTRO and original[c]['AM']!=NEUTRO and final[c]['AM']==NEUTRO for c in final)==646

    with Libro(v2/LIGERA) as a, Libro(salida/LIGERA) as b:
        hoja, ruta_t, tabla=b.tabla('BD_Consolidado')
        p = b.hojas[hoja]
        protegidos(a,b,{p,ruta_t,'xl/styles.xml'})
        va, vb = (x.parse(p) for x in (a,b))
        assert vb.find(S+'dimension').get('ref')=='A1:BJ7660'
        assert tabla.get('ref')==tabla.find(S+'autoFilter').get('ref')=='A4:BJ7660'
        estilos=b.parse('xl/styles.xml')
        xfs=estilos.find(S+'cellXfs')
        formatos = {f.get('numFmtId'):f.get('formatCode') for f in estilos.find(S+'numFmts')}
        prev_styles=a.parse('xl/styles.xml')
        for tag in ('cellXfs','numFmts'):
            assert [normalizar_xml(x) for x in prev_styles.find(S+tag)]==[
                normalizar_xml(x) for x in estilos.find(S+tag)[:len(prev_styles.find(S+tag))]]
        fórmulas=0
        rows = filas(vb)
        for i,r in filas(va).items():
            before, after=celdas(r),celdas(rows[i])
            for k in before.keys() | after.keys():
                col=after.get(k)
                if k not in {'AM','AN','BF','BG','BH','BI','BJ'}:
                    assert xml_celda(before.get(k))==xml_celda(col), (i,k)
                if col is not None and col.find(S+'f') is not None and i>4:
                    fórmulas+=1
            if i>4 and b.valor(after.get('BI')) is not None:
                xf=xfs[int(after['BI'].get('s'))]
                assert after['BI'].get('t','n')=='n' and formatos[xf.get('numFmtId')]=='dd/mm hh:mm:ss', i
        assert fórmulas==122496
        esquema, motor, errores=leer_bd(b)
        assert not errores and len(esquema_exportable(esquema)[-1])==53
        assert len(motor)==7656 and all(not set(r.valores)&{'BB','BE','BF','BI','BJ'} for r in motor.values())
        assert 'W' in ORIGINALES and 'AM' in ORIGINALES

    por_id = {q['C25']:q for q in decisiones if q['C25']}
    def caso(c):
        q=por_id[c]
        return {'C25':c, 'consulta':q['ID consulta'], 'Dx':q['distribuidora V2'], 'fuentes':q['fuentes'],
                'valores':{k:perfil(k, original[c][k], anterior[c][k], final[c][k])
                           for k in ('U','V','W','AM','AN','BF','BG','BH','BI','BJ')}}
    m04a = {q['C25'] for q in decisiones if q['dictamen']['regla']=='M04a' and q['preparación']=='Preparada'}
    m03 = {q['C25'] for q in decisiones if q['dictamen']['regla']=='M03' and q['preparación']=='Preparada'
           and final[q['C25']]['W']!=original[q['C25']]['W']}
    assert len(m04a)==73 and len(m03)==307
    assert all(final[c]['V']==final[c]['W'] for c in m04a)
    assert {c for c in m04a if final[c]['AM']!=NEUTRO}=={'C25-7618',*(f'C25-{i}' for i in range(2334,2351))}
    assert all(final[f'C25-{i}']['AM']==original[f'C25-{i}']['AM'] for i in (*range(2334,2351),1544))
    assert all(final[c]['AM']==NEUTRO for c in ('C25-0570','C25-0773','C25-2921','C25-6720'))
    assert final['C25-7367']['BI']==original['C25-7367']['W'] and final['C25-7367']['BJ']==original['C25-7367']['AM']
    assert final['C25-1544']['BJ'] is None
    assert all((final[c]['BG'],final[c]['BH'],final[c]['BI'],final[c]['BJ'])
               ==('Manual','APLICADO',None,original[c]['AM']) for c in ('C25-2408','C25-2411'))
    assert final['C25-1518']['BH']=='NO APLICADO' and final['C25-1518']['BI'] is None and final['C25-1518']['BJ'] is None
    assert '23:00' in final['C25-2408']['AM'] and 'LOLOL' in final['C25-2408']['AM']
    assert 'HUASCO' in final['C25-1818']['AM'] and final['C25-1816']['AM']==anterior['C25-1816']['AM']
    coe='1- Generación local: asociado al bloque 25-02-2025 17:33:01. 2- Generación local: asociado al bloque 25-02-2025 17:35. 3- Generación local: asociado al bloque 25-02-2025 17:59:06.'
    assert {c for c in final if final[c]['AM']==coe}=={'C25-7614','C25-7618','C25-7620','C25-7626'}
    port = {c for c,r in base.items() if r['CLAVE']=='B21520002451'}
    assert len(port)==48 and sum(final[c]['AM']=='Traspaso de Carga.' for c in port)==14
    h = final['C25-6854']['AM']
    assert h==final['C25-6855']['AM'] and all(t in h for t in ('19:25:40','19:26','20:01','20:19','22:13','22:30','22:38','VILCUN','LAS HORTENCIAS'))
    assert h.count('23:00')==2
    santa = [c for c,r in base.items() if r['CLAVE']=='B24840002451']
    assert santa==[f'C25-{i}' for i in range(6706,6732)]
    assert [c for c in santa if final[c]['W']!=original[c]['W']]==['C25-6720']
    q = por_id['C25-6720']
    assert q['ID consulta']=='ME-0359-01' and (q['tipo'],q['paño'],q['barra'],q['coordinado'])==('LD','32851','2484','85')
    dq='DXQ-ef0ddf48-df7d-509b-82a4-322a0d33c1ca'
    assert q['DXQ']==dq
    plan=canon['planes por consulta']
    local = [p for p in plan if p.get('DXQ')==dq] if isinstance(plan,list) else plan[dq]
    if isinstance(local,list):
        assert len(local)==1
        local=local[0]
    assert local['alcances candidatos']==['C25-6720']
    assert local['cambios autorizables']=={'C25-6720':{'AK':'2025-02-25 23:00:00','BP':'NO APLICA'}}
    assert 'C25-6723' in local['otros registros protegidos']
    with Libro(datos/q['fuentes'][0]['archivo']) as l:
        row635=dict(l.stream('Consultas',fin=635))[635]
    assert row635.get('U') is None and row635['V']=='Recuperación con la disponibilidad de la barra'
    assert row635['X']=='Horario de recuperación Alim. Santa Olga 23:00 horas' and row635['H']=='SANTA OLGA'
    assert segundo(final['C25-6723']['W'])==segundo(final['C25-6720']['W'])
    chil=[q for q in decisiones if q['distribuidora V2'].casefold()=='chilquinta']
    assert len(chil)==len({q['C25'] for q in chil})==69
    clases = Counter()
    for q in chil:
        c=q['C25']
        relato=normalizar(q['fuentes'][0]['respuesta']['valores'][3] or '')
        clase=next((a for a in ('dos eventos de interrupcion','mas de un evento de interrupcion') if a in relato),
                   'M09' if q['dictamen']['regla']=='M09' else 'Ratificación incompatible')
        clases[clase]+=1
        assert all(final[c][k]==original[c][k]==anterior[c][k] for k in ('W','AM','AN'))
        assert final[c]['BH']=='NO APLICADO' and final[c]['BG']==('Automático' if clase=='M09' else 'Manual')
    assert clases=={'dos eventos de interrupcion':62,'mas de un evento de interrupcion':4,'Ratificación incompatible':2,'M09':1}
    return {'delta':delta,'detalle': detalles,'W y X':835,'V y U':7656,'fórmulas':fórmulas,
            'M03':len(m03),'M04a': [caso(c) for c in sorted(m04a)],'Santa Olga':[caso(c) if c in por_id else
                           {'C25':c,'valores': {k:perfil(k,original[c][k],anterior[c][k],final[c][k]) for k in ('U','V','W','AM','AN')}}
                           for c in santa],
            'puente Santa Olga':{'fila 635':row635,'canon':local,'consulta':'ME-0359-01'},
            'Chilquinta':{'clases':clases,'respuestas':[caso(q['C25']) for q in chil]}}


def auditar_maestro(v2, salida, fichas):
    with Libro(v2/MAESTRO) as a, Libro(salida/MAESTRO) as b:
        ruta=b.hojas['Mecanismos']
        protegidos(a,b,{ruta,'xl/styles.xml'})
        x,y=a.parse(ruta),b.parse(ruta)
        def anchos(doc):
            return {i:c.get('width') for c in doc.find(S+'cols')
                    for i in range(int(c.get('min')),int(c.get('max'))+1)}
        assert anchos(y)=={**anchos(x),8:'75'}
        for k in ('autoFilter','hyperlinks','sheetViews','sheetProtection'):
            assert xml_celda(x.find(S+k))==xml_celda(y.find(S+k)), k
        ys=filas(y)
        estilos=b.parse('xl/styles.xml').find(S+'cellXfs')
        for i,r in filas(x).items():
            av,bv=celdas(r),celdas(ys[i])
            for k in set(av)|set(bv):
                if i==1 or k!='H':
                    assert xml_celda(av.get(k))==xml_celda(bv.get(k)), (i,k)
            if i==1:
                continue
            h=bv['H']
            ident=b.valor(bv['A'])
            texto=b.valor(h)
            assert texto==fichas[ident]['H']
            assert all(z in texto for z in ('Normalización en cálculo:', 'Disponibilidad de barra:', 'Respuesta Dx:', 'Diferencia:', 'Acción')), ident
            assert h.find('.//'+S+'rPr/'+S+'b') is not None, ident
            align=estilos[int(h.get('s'))].find(S+'alignment')
            assert align.get('vertical')=='top' and align.get('wrapText')=='1'
            assert int(ys[i].get('ht'))<=409
    assert len(fichas)==1135
    assert 'Resultado: NO APLICA.' in fichas['ME-0001']['H'] and '32 min y 1 s' in fichas['ME-0001']['H']
    assert '11 min' in fichas['ME-1074']['H'] and 'Acción manual pendiente' in fichas['ME-1074']['H']
    assert 'Seguimiento independiente' in fichas['ME-0838']['H'] and 'Resultado: NO APLICA.' in fichas['ME-0838']['H']
    return {'Fichas ME':len(fichas),'Fichas CO protegidas':987,
            'Altura máxima':max(x['altura'] for x in fichas.values()),
            'Casos que exceden altura máxima': [i for i,x in fichas.items() if x['líneas estimadas']>26]}
