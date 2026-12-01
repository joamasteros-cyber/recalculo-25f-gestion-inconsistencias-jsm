"""Integra varios ejes, rectificación, altas y alcance de comentarios en una copia."""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from hito1.auditoria_v7 import auditar
from hito1.exportacion_v6 import abrir_json, cambio_en, escribir_copia, guardar_json, leer_bd, normalizar
from hito1.exportacion_v7 import preflight
from hito1.motor_v6 import Libro, archivo_sha, filas
from scripts.verificar_v6 import agregar_candidata, candidata
from scripts.verificar_v7 import alta_plan, candidato_ediciones, edicion, mkplan


def probar(motor,referencia,canon,mecanismos,altas,dir_):
    dir_.mkdir(exist_ok=False)
    ct=abrir_json(altas/'contrato.json')
    cambios=[]
    p_alta=[]
    p_rect=[]
    for carpeta,n in ((mecanismos,'T07-mecanismos-y-grupo'),(mecanismos,'T12-comuna-y-anomalías-ajenas'),
                       (altas,'T19-rectificación'),(altas,'T16-altas-RE-LD')):
        p=abrir_json(carpeta/f'{n}.plan.json')
        cambios+=p.get('ediciones',[])
        p_alta+=p.get('altas',[])
        p_rect+=p.get('rectificaciones_identidad',[])
    p=mkplan(ct,cambios,altas=p_alta,rectificaciones_identidad=p_rect)
    with Libro(referencia) as l,Libro(altas/'altas.xlsx') as z:
        _,r,_=leer_bd(l)
        _,s,_=leer_bd(z)
    mods=defaultdict(dict)
    for e in cambios:
        mods[e['C25']][e['campo']]=normalizar(e['después'],e['campo'])
    for e in p_rect:
        mods[e['C25']].update({k:normalizar(v,k) for k,v in e['identidad después'].items() if v!=e['identidad antes'][k]})
    nuevas=[(r['C25-0014'].fila,c,{k:v for k,v in s[c].valores.items() if s[c].formulas[k] is None})
             for c in ('C25-7670','C25-7671')]
    def ejecutar(nombre,path,plan,causa=None):
        pp=dir_/f'{nombre}.plan.json'
        guardar_json(pp,plan)
        pre=preflight(motor,referencia,path,canon,ct,plan)
        out=dir_/f'{nombre}.motor.xlsx'
        informe=dir_/f'{nombre}.preflight.json'
        motivos=[x['causa'] for x in pre.prueba['bloqueos']]
        assert pre.aprobado==(causa is None),(nombre,motivos)
        if causa:
            assert any(causa.lower() in z.lower() for z in motivos),(nombre,motivos)
            assert not out.exists()
        else:
            escribir_copia(motor,out,pre)
            d=auditar(motor,referencia,path,out,pre.prueba)
            assert d['dictamen']=='CONFORME',d['diferencias incompatibles'][:10]
            guardar_json(dir_/f'{nombre}.auditoria.json',d)
            otra=dir_/'lote-repetido.xlsx'
            escribir_copia(motor,otra,pre)
            assert archivo_sha(out)==archivo_sha(otra)
            guardar_json(dir_/'ensayos.json',[{'nombre':nombre,'motor':out.name,'candidata':path.name,'preflight':informe.name,
                                             'plan':pp.name,'SHA-256':archivo_sha(out)}])
        guardar_json(informe,pre.prueba)
        print(nombre,motivos,flush=True)
        return {'ensayo':nombre,'causas observadas':motivos,'existe copia':out.exists(),'causal conforme':True}

    def construir(*args):
        _,h,_=args
        f=filas(h)
        for c,m in mods.items():
            cambio_en(f[r[c].fila],m)
        agregar_candidata(*args,nuevas)
    cand=dir_/'lote-integrado.xlsx'
    candidata(referencia,cand,construir)
    ver=[ejecutar('lote-integrado',cand,p)]
    p2=dir_/'réplica-parcial.xlsx'
    c='C25-7614'
    unico=[e for e in cambios if e['C25']==c and e['campo']=='AM']
    candidato_ediciones(referencia,p2,r,{c:{'AM':unico[0]['después']}})
    ver.append(ejecutar('réplica-partial',p2,mkplan(ct,unico),'versión integrada'))
    p3=dir_/'cláusula-o-tiempo-de-contexto.xlsx'
    valor=r['C25-7620'].valores['W']
    e=edicion('C25-7620','W',valor,valor+Decimal('0.001'),unico[0]['DXQ'][0])
    candidato_ediciones(referencia,p3,r,{'C25-7620':{'W':Decimal(e['después'])}})
    ver.append(ejecutar('tiempo-de-contexto',p3,mkplan(ct,[e]),'fuera del bloque'))
    p4=dir_/'paño-Chonchi-ajeno.xlsx'
    chis=r['C25-1544']
    nuevos={'D':Decimal(15866),'W':chis.valores['V']+Decimal('0.003'),'Y':'ENSAYO PAÑO CHONCHI'}
    candidata(referencia,p4,lambda *a:agregar_candidata(*a,[(chis.fila,'C25-7670',nuevos)]))
    ver.append(ejecutar('T14-Chonchi-paño-Coelemu',p4,mkplan(ct,altas=[alta_plan(chis,nuevos,'C25-7670')]),'relación eléctrica'))
    guardar_json(dir_/'verificaciones-lote.json',ver)


def main():
    p=ArgumentParser(description=__doc__)
    for n in ('motor','referencia','canon','mecanismos','altas','carpeta'):
        p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    probar(a.motor,a.referencia,a.canon,a.mecanismos,a.altas,a.carpeta)


if __name__=='__main__':
    main()
