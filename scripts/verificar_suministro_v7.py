"""Ensayo de relación nueva con soporte independiente retirado sólo en una copia."""
from argparse import ArgumentParser
from pathlib import Path

from hito1.auditoria_v7 import auditar
from hito1.canon_v7 import cobertura_canon
from hito1.exportacion_v6 import abrir_json, cambio_en, clave, escribir_copia, guardar_json, leer_bd, valores_json
from hito1.exportacion_v7 import contrato_v7, preflight
from hito1.motor_v6 import Libro, archivo_sha, bytes_xml, extraer_ligera, filas, snapshot
from scripts.verificar_v6 import reescribir
from scripts.verificar_v7 import mkplan


def probar(motor,ref,canon,ensayos,carpeta):
    carpeta.mkdir(exist_ok=False)
    fuente=archivo_sha(motor)
    candidata=ensayos/'altas.xlsx'
    with Libro(candidata) as l:
        _,c,e=leer_bd(l)
        assert not e
        clave_ld=clave(c['C25-7671'].valores)
    with Libro(motor) as m:
        hallados=[(n,x) for n,x in snapshot(m,'BD Suministradores',set('ABCDEFGHIJN')).items() if x.get('A')==2451 and x.get('N')==clave_ld]
        assert len(hallados)==1
        n,r=hallados[0]
        h=m.hojas['BD Suministradores']
        data=m.parse(h)
        cambio_en(filas(data)[n],{k:None for k in 'ABCDEFGHIJKLMNO'})
        alternativas=[v['F'] for v in snapshot(m,'Diccionarios',{'F'}).values()
                       if isinstance(v.get('F'),str) and v['F']!=r['I'] and v['F'].strip()]
    fm=carpeta/'Motor con registro de suministro ausente-ENSAYO.xlsx'
    reescribir(motor,fm,{h:bytes_xml(data)})
    fc=carpeta/'canon-fixture.json'
    cd=abrir_json(canon)
    cd['motor']=archivo_sha(fm)
    cd['relaciones comerciales complementarias']=[valores_json(r)]
    guardar_json(fc,cd)
    fr=carpeta/'Ligera referencia-ENSAYO.xlsx'
    extraer_ligera(fm,fr,cobertura_canon(cd['vínculos']))
    # Se toma la candidata original y sólo se sincroniza su soporte con el fixture.
    with Libro(fr) as f,Libro(candidata) as a:
        h=a.hojas['BD Suministradores']
        indata=a.parse(h)
        an=filas(indata)[n]
        # El cambio elimina las celdas que sustentaban la relación; conserva índices compartidos de la candidata.
        cambio_en(an,{k:None for k in 'ABCDEFGHIJKLMNO'})
    fa=carpeta/'Ligera candidata-ENSAYO.xlsx'
    reescribir(candidata,fa,{h:bytes_xml(indata)})
    ct=contrato_v7(fm,fr,fc)
    guardar_json(carpeta/'contrato.json',ct)
    baseline=abrir_json(ensayos/'T16-altas-RE-LD.plan.json')
    sup=valores_json({k:r[k] for k in 'BCDEFGHIJ'})
    casos=[]
    for nombre,mod,causa in [('suministro-faltante',None,'Falta relación'),
                              ('suministro-no-acreditado',{**sup,'I':alternativas[0]},'referencia comercial independiente'),
                              ('suministro-participación-incompleta',{**sup,'J':'0.75'},'participaciones'),
                              ('suministro-acreditado',sup,None)]:
        agregar=[] if mod is None else [{'clave':clave_ld,'evidencia':'Registro exacto del soporte original conservado aparte','valores':mod}]
        pp=mkplan(ct,altas=baseline['altas'],suministradores=agregar)
        guardar_json(carpeta/f'{nombre}.plan.json',pp)
        res=preflight(fm,fr,fa,fc,ct,pp)
        e=[x['causa'] for x in res.prueba['bloqueos']]
        salida=carpeta/f'{nombre}.motor.xlsx'
        assert (causa is None)==res.aprobado,(nombre,e)
        if causa:
            assert any(causa.lower() in x.lower() for x in e),(nombre,e)
            assert not salida.exists()
        else:
            escribir_copia(fm,salida,res)
            a=auditar(fm,fr,fa,salida,res.prueba)
            assert a['dictamen']=='CONFORME',a['diferencias incompatibles'][:7]
            guardar_json(carpeta/'auditoría-suministro.json',a)
        guardar_json(carpeta/f'{nombre}.preflight.json',res.prueba)
        casos.append({'ensayo':nombre,'causa esperada':causa,'causas observadas':e,
                      'existe copia':salida.exists(),'causal conforme':True})
        print(nombre,e,flush=True)
    assert archivo_sha(motor)==fuente
    guardar_json(carpeta/'verificaciones-suministro.json',casos)


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('motor','referencia','canon','ensayos','carpeta'):
        p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    probar(a.motor,a.referencia,a.canon,a.ensayos,a.carpeta)


if __name__=='__main__':
    main()
