"""Cotejo de lectura de las fuentes de Comunas y de los libros V5."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import json
import re
import unicodedata
from zipfile import ZipFile

from openpyxl import load_workbook

from hito1.canon_v821 import PAQUETE
from hito1.motor_v6 import LIGERA

G3_ESPECIAL = {'CO-048': ('3512','30605'), 'CO-079': ('3326','29260'), 'CO-080': ('3326','29259'),
               'CO-155': ('1018','4602'), 'CO-217': ('3187','30655'), 'CO-263': ('976','33424'),
               'CO-850': ('434','14133')}
PARTES = re.compile(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ])')
ETAPAS = ('H1','V3','V4','V5')


def normal(v):
    if v is None:
        return ''
    if isinstance(v,(int,float)) and float(v).is_integer():
        return str(int(v))
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD',str(v).lower()) if not unicodedata.combining(c)).split())


def municipio(v):
    n=normal(v).strip(' .')
    if n=='til til':
        return 'tiltil'
    return n


def nombres(texto):
    return {municipio(x) for x in re.split(r'[,;]|\s+y\s+',str(texto or '')) if municipio(x)}


def contiene(texto, cs):
    n=municipio(texto).replace('til til','tiltil')
    return all(re.search(r'(?<!\w)'+re.escape(x)+r'(?!\w)',n) for x in cs)


def clave_campo(valor):
    return ' '.join(re.sub(r'[^a-z0-9]+',' ',normal(valor)).split())


def clave(t):
    return tuple(clave_campo(t[k]) for k in ('ID Dx','Subestación','Barra','Paño','Alimentador'))


def leer_bd(p):
    out={}
    with p.open('rb') as stream:
        w=load_workbook(stream,read_only=True,data_only=True)
        s=w['BD Consolidado']
        for i,r in enumerate(s.iter_rows(min_row=5,max_col=57,values_only=True),5):
            c=r[52]
            if not c:
                continue
            if c in out:
                raise ValueError(f'C25 repetido {c}')
            out[c]={'fila':i,'clave':tuple(clave_campo(r[x]) for x in (7,32,6,3,4)),
                    'C':municipio(r[25]),'disponibilidad':str(r[21]),
                    'AO':r[40],'AV':r[47],'BE':r[56],'BD':r[55]}
        w.close()
    return out


def campos_xlsx(datos,respuestas):
    hojas, huellas={},{}
    auditoría=[]
    result=defaultdict(list)
    for r in respuestas:
        ruta=datos/r['Archivo']
        k=ruta,r['Hoja']
        if k not in hojas:
            if ruta not in huellas:
                huellas[ruta]=sha256(ruta.read_bytes()).hexdigest()
            with ruta.open('rb') as f:
                w=load_workbook(f,read_only=True,data_only=True)
                hojas[k]=list(w[r['Hoja']].values)
                w.close()
        filas=hojas[k]
        columnas={normal(f[0]) for f in r['Datos alineados']}
        n=max(range(min(10,int(r['Fila'])-1)),key=lambda i:len(columnas & {normal(x) for x in filas[i]}))
        cab={normal(v):i for i,v in enumerate(filas[n]) if v is not None}
        renglón=filas[int(r['Fila'])-1]
        crudo={label:renglón[cab[label]] for label in columnas if label in cab}
        errores=[f[0] for f in r['Datos alineados']
                 if normal(f[0]) not in crudo or normal(crudo[normal(f[0])])!=normal(f[2])]
        auditoría.append({'DXQ':r['DXQ'],'archivo':r['Archivo'],'hoja':r['Hoja'],'fila':r['Fila'],
                          'sha256':huellas[ruta],'sha coincide':huellas[ruta]==r['SHA-256'],
                          'diferencias':errores})
        result[r['DXQ']].append(crudo)
    return result,auditoría


def lectura_g1(r):
    lista=next((v for k,v in r.items() if 'listado' in k and 'comuna' in k and v),None)
    comentario=next((v for k,v in r.items() if 'comentario' in k and 'distribuidora' in k and v),None)
    n=normal(comentario)
    excl=re.search(r'(?:al momento de la falla|durante el evento) se afecto a (.+?), comuna que normalmente no pertenece a topologia basal',n)
    if excl:
        e=nombres(excl[1])
        return 'CO-03',nombres(lista)-e,e,comentario
    conjuntos=re.search(r'en topologia basal se afecta a (.+?), pero al momento de la falla se afectaron? (.+)',n)
    if conjuntos:
        return 'CO-04',nombres(conjuntos[1]),nombres(conjuntos[2]),comentario
    adición=re.search(r'ademas de la comuna afectada al momento de la falla, en topologia basal se afecta tambien a (.+)',n)
    if adición:
        return 'CO-02',nombres(lista)|nombres(adición[1]),nombres(lista),comentario
    return None,nombres(lista),set(),comentario


def afirmadas(texto):
    """Aísla la frase de evento. Mencionar una comuna en H no prueba su afectación."""
    return [p for p in PARTES.split(str(texto or '')) if ('durante el evento' in normal(p)
            and ('resulto afectada' in normal(p) or 'resultaron afectadas' in normal(p)
                 or 'como afectada' in normal(p) or 'como afectadas' in normal(p))
            and 'no resulto afectada' not in normal(p) and 'no resultaron afectadas' not in normal(p))]


def verificar_diagnósticos(canon, fuentes, b1, b5, diagnóstico):
    por_clave=defaultdict(set)
    for c,r in b1.items():
        por_clave[r['clave']].add(c)
    esperados=defaultdict(set)
    casos, textos_g3, textos_g1=[],[],[]
    for grupo in ('trazas G1','G3'):
        for t in canon['comunas'][grupo]:
            dxq=t['DXQ']
            q=diagnóstico[dxq]
            k=clave(t)
            candidatos=por_clave[k].copy()
            reservas=set(q['reservas'])
            if grupo=='G3':
                candidatos &= set(t['destinos acreditados'])
                if t['ID común'] in G3_ESPECIAL:
                    barra,paño=G3_ESPECIAL[t['ID común']]
                    especial=por_clave[k[:2]+(barra,paño,k[4])] & set(t['reservas'])
                    candidatos |= especial
            else:
                candidatos &= {r['C25'] for r in t['filas de cálculo']}
            emitidos=set(q['C25 acreditados'])
            casos.append({'DXQ':dxq,'ID consulta':t['ID consulta'],'clave':k,
                          'esperados':sorted(candidatos),'acreditados':sorted(emitidos),'reservas':q['reservas'],
                          'fuera de alcance':sorted(emitidos-candidatos),'sin acreditar ni reservar':sorted(candidatos-emitidos-reservas),
                          'grupos horarios':dict(Counter(b1[c]['disponibilidad'] for c in candidatos))})
            for c in candidatos:
                esperados[c].add(t['ID común'])
            if grupo=='G3' and q['curso']=='Automático':
                comuna=municipio(t['comuna consultada'])
                literales=[normal(v) for fila in fuentes[dxq] for k,v in fila.items() if 'justificacion' in k or 'causal' in k]
                causal=' '.join(literales)
                if not causal.strip():
                    causal=' '.join(normal(x['literal']) for x in t['causales'])
                for c in sorted(candidatos-reservas):
                    ao=b5[c]['AO']
                    partes=PARTES.split(str(ao or ''))
                    if 'referencial' in causal and 'desactualizada' in causal:
                        ok=not any(contiene(p,{comuna}) and ('referencial' in normal(p) or 'respecto a la falta' in normal(p)) for p in partes)
                        regla='CO-08'
                    elif 'transferencia' in causal:
                        ok=any(contiene(p,{comuna}) and 'transferencia' in normal(p) and 'no result' in normal(p) and 'antes del evento' in normal(p) for p in partes)
                        regla='CO-07'
                    else:
                        ok=any(contiene(p,{comuna}) and 'topolog' in normal(p) and 'no result' in normal(p) and 'momento del evento' in normal(p) for p in partes)
                        regla='CO-06A/B'
                    textos_g3.append({'C25':c,'DXQ':dxq,'ID consulta':t['ID consulta'],'comuna':comuna,
                                      'causal original':causal,'AO':ao,'regla':regla,'conforme':ok})
            if grupo=='trazas G1':
                for fila in fuentes[dxq]:
                    regla,h,e,literal=lectura_g1(fila)
                    if not regla or q['curso']!='Automático':
                        continue
                    for c in sorted(candidatos-reservas):
                        ao=b5[c]['AO']
                        frases=afirmadas(ao)
                        ok=any(contiene(p,e) for p in frases)
                        if regla=='CO-03':
                            ok=ok and any('no forma' in normal(p) and 'cobertura habitual' in normal(p) and contiene(p,e) for p in frases)
                        else:
                            ok=ok and 'habitualmente' in normal(ao) and contiene(ao,h)
                        textos_g1.append({'C25':c,'DXQ':dxq,'ID consulta':t['ID consulta'],'AO':ao,'regla':regla,
                                          'H':sorted(h),'E':sorted(e),'C':sorted({b1[k]['C'] for k in candidatos}),
                                          'respuesta original':literal,'conforme':ok})
    return esperados,casos,textos_g1,textos_g3


def verificar_g2(canon, diagnósticos, base):
    real={x['Referencia']:x for x in diagnósticos}
    g2=[]
    for t in canon['comunas']['G2']:
        ref=t['Referencia']
        k=clave(t)
        nombre,comuna=k[-1],municipio(t['Comuna'])
        pool=set(re.findall(r'C25-\d+',t['Referencias de origen']))
        if (nombre,comuna)==('alemania','temuco'):
            k=k[:2]+('3512','30605',k[-1])
        if (nombre,comuna)==('lluta','arica'):
            k=k[:2]+('3187','30655',k[-1])
        if (nombre,comuna)==('julio buschmann','puerto varas'):
            k=k[:4]+('trebol sur',)
        if (nombre,comuna)==('purranque centro','puerto montt'):
            k=k[:4]+('crucero',)
        válidas={c for c in pool if base[c]['clave']==k}
        observadas=set(real[ref]['C25 acreditados'])
        g2.append({'referencia':ref,'origen':t['Origen'],'DXI':t['DXI histórico'],'clave':k,
                   'esperados':sorted(válidas),'acreditados':sorted(observadas),
                   'fuera de alcance':sorted(observadas-válidas),'sin acreditar ni reservar':
                       sorted(válidas-observadas-set(real[ref]['reservas']))})
    return g2


def registros_csv(p, separador=';'):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter=separador))


def comentario(x):
    return bool(x and normal(x)!='no aplica')


def auditar(h1,v3,v4,v5,datos,adjuntos,evidencia):
    with ZipFile(h1/PAQUETE) as z:
        canon=json.loads(z.read('canonico/diagnostico-vigente.json'))
    d=json.loads((evidencia/'casos-v5.json').read_text())
    diag=d['diagnóstico por DXQ']
    b1,b3,b4,b5=map(leer_bd,(h1/LIGERA,v3/LIGERA,v4/LIGERA,v5/LIGERA))
    if not b1.keys()==b3.keys()==b4.keys()==b5.keys():
        raise ValueError('Universos C25 distintos')
    recibidas=[r for r in canon['respuesta literal y excepciones'] if r.get('DXQ') in diag and r.get('Datos alineados')]
    fuentes,fuentes_chk=campos_xlsx(datos,recibidas)
    co,claves,g1,g3=verificar_diagnósticos(canon,fuentes,b1,b5,diag)
    g2=verificar_g2(canon,d['diferencias G2'],b1)
    av_dif={c:{'observado':r['AV'],'esperado':sorted(co[c])} for c,r in b5.items()
            if set(r['AV'].split(' | ') if r['AV'] else ())!=co[c]}
    base_1038=registros_csv(adjuntos/'Revision_V4_AO_1038_comentarios_retirados.csv')
    retiradas={c for c in b1 if comentario(b3[c]['AO']) and not comentario(b4[c]['AO'])}
    enel=registros_csv(adjuntos/'Revision_V4_Enel_29_casos.csv')
    cohortes={c for r in enel for c in r['C25 afectados'].split(' | ')}
    coincidencias={r['C25'] for r in g1 if r['regla']=='CO-03' and r['conforme']}
    plan=json.loads((evidencia/'plan-v5.json').read_text())['C25']
    cens=json.loads((evidencia/'censo-v5.json').read_text())
    revisados={r['C25'] for r in base_1038}
    falta_apoyo=[]
    grupos=defaultdict(list)
    catálogo=defaultdict(list)
    for c,r in b5.items():
        p=cens[c]
        if p['V5']['AO']!=r['AO'] or (r['BE'] is not None and r['BE']!=b1[c]['AO']):
            falta_apoyo.append(c)
        dx=r['clave'][0]
        acciones=plan.get(c,{}).get('acciones',[])
        códigos={x['código'] for x in acciones}
        grupos[dx,'Todos'].append(c)
        for k in códigos:
            grupos[dx,k].append(c)
        if comentario(r['AO']):
            catálogo[r['AO']].append(c)
    métricas=[]
    for (dx,k),cs in sorted(grupos.items()):
        fichas={a['ID común'] for c in cs for a in plan.get(c,{}).get('acciones',[]) if a.get('ID común') and
                (k=='Todos' or a['código']==k)}
        dq={a['DXQ'] for c in cs for a in plan.get(c,{}).get('acciones',[]) if a.get('DXQ') and
            (k=='Todos' or a['código']==k)}
        vistos=[b5[c]['AO'] for c in cs if comentario(b5[c]['AO'])]
        métricas.append({'ID Dx':dx,'casuística':k,'C25':len(cs),'fichas':len(fichas),'DXQ':len(dq),
                         'comentarios':len(vistos),'distintos':len(set(vistos)),
                         'escrituras':sum(b4[c]['AO']!=b5[c]['AO'] for c in cs),
                         'recuperaciones frente a V4':sum(not comentario(b4[c]['AO']) and comentario(b5[c]['AO']) for c in cs),
                         'retiros frente a V4':sum(comentario(b4[c]['AO']) and not comentario(b5[c]['AO']) for c in cs),
                         'reservas':sum(bool(cens[c]['reservas'] or cens[c]['reserva editorial']) for c in cs)})
    resultados={
        'C25':len(b5),'fuentes releídas':len(fuentes_chk),'archivos de recepción':len({r['archivo'] for r in fuentes_chk}),
        'fuentes divergentes':sum(bool(r['diferencias']) or not r['sha coincide'] for r in fuentes_chk),
        'DXQ':len(claves),'clave fuera de alcance':sum(bool(r['fuera de alcance']) for r in claves),
        'clave sin acreditar ni reservar':sum(bool(r['sin acreditar ni reservar']) for r in claves),
        'G3 pares':len(g3),'G3 pares sin prueba semántica':sum(not r['conforme'] for r in g3),
        'G2 referencias':len(g2),'G2 fuera de alcance':sum(bool(r['fuera de alcance']) for r in g2),
        'G2 sin acreditar ni reservar':sum(bool(r['sin acreditar ni reservar']) for r in g2),
        'AV divergencias':len(av_dif),'censo o BE divergentes':len(falta_apoyo),
        'retiros V4 reproducidos':len(retiradas),'identidad inventario 1038':retiradas==revisados,
        'casos Enel':len(enel),'C25 Enel inventario':len(cohortes),'C25 Enel corroborados':len(cohortes&coincidencias),
        'filas G1 sin prueba semántica':sum(not r['conforme'] for r in g1),
        'comentarios por corte':{k:sum(comentario(r['AO']) for r in v.values()) for k,v in zip(ETAPAS,(b1,b3,b4,b5))},
        'distintos por corte':{k:len({r['AO'] for r in v.values() if comentario(r['AO'])}) for k,v in zip(ETAPAS,(b1,b3,b4,b5))}}
    salidas={'cotejo-independiente-v5.json':{'resumen':resultados,'fuentes':fuentes_chk,'claves CO':claves,'claves G2':g2,
              'AV divergencias':av_dif,'pares G1':g1,'pares G3':g3,'censo o BE divergentes':falta_apoyo},
             'retiros-v4-reconciliados.json':{c:cens[c] for c in sorted(retiradas|revisados)},
             'textos-finales-v5.json':{t:[{'C25':c,'actuaciones':cens[c]['actuaciones'],
                  'cláusulas':cens[c]['cláusulas']} for c in cs] for t,cs in sorted(catálogo.items())},
             'resultados-por-distribuidora-v5.json':métricas}
    for nombre,dato in salidas.items():
        (evidencia/nombre).write_text(json.dumps(dato,ensure_ascii=False,indent=2,default=str)+'\n')
    return resultados


def main():
    p=ArgumentParser(description=__doc__)
    for arg in ('h1','v3','v4','v5','datos','adjuntos','evidencia'):
        p.add_argument('--'+arg,type=Path,required=True)
    print(json.dumps(auditar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
