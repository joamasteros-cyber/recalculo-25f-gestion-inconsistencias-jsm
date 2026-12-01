"""Ensayos de auditoría sintética, incluyendo detección de salidas defectuosas."""
from argparse import ArgumentParser
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import subprocess
import sys

from hito1.auditoria_v7 import auditar, datos_resultados
from hito1.canon_v7 import grupos_acreditados, validar
from hito1.exportacion_v6 import abrir_json, cambio_en, guardar_json
from hito1.exportacion_v7 import preflight
from hito1.motor_v6 import BD, Libro, S, archivo_sha, bytes_xml, celdas, filas, filtro_tabla
from scripts.verificar_v6 import reescribir


def probar(motor,sec,ref,canon,ensayos,raiz):
    raiz.mkdir(exist_ok=False)
    informe=[]
    ultima=archivo_sha(motor)
    nombre='T16-altas-RE-LD'
    candidata=ensayos/'altas.xlsx'
    alta=ensayos/f'{nombre}.motor.xlsx'
    pre=abrir_json(ensayos/f'{nombre}.preflight.json')
    seguro=pre['filas destino']
    def caso(nombre,accion,texto):
        gaps=accion()
        assert any(texto.lower() in m.lower() for m in gaps),(nombre,texto,gaps[:10])
        informe.append({'ensayo':nombre,'causa esperada':texto,'causas observadas':gaps[:8],'causal conforme':True})
        assert archivo_sha(motor)==ultima
    with Libro(alta) as l:
        _,dest,t=l.tabla('Consolidado')
        filtro_tabla(t,'A4:BV7669')
        path=raiz/'T24-tabla-corta.xlsx'
        reescribir(alta,path,{dest:bytes_xml(t)})
    caso('T24-alta-fuera-de-tabla',lambda:[v['causa'] for v in auditar(motor,ref,candidata,path,pre)['diferencias incompatibles']],
         'fuera de tabla calculada')
    with Libro(alta) as l:
        h=l.hojas['Consolidado']
        w=l.parse(h)
        n=filas(w)[7670]
        c=celdas(n)['BA']
        c.set('t','e')
        from lxml import etree
        etree.SubElement(c,S+'v').text='#VALUE!'
        path=raiz/'T25-error-ens.xlsx'
        reescribir(alta,path,{h:bytes_xml(w)})
    def datos():
        with Libro(motor) as m,Libro(path) as a:
            gaps=[]
            datos_resultados(m,a,seguro,pre,gaps)
            return [v['causa'] for v in gaps]
    caso('T25-ens-inválida',datos,'EnS requerida vacía, negativa o no numérica')
    with Libro(alta) as l:
        h=l.hojas[BD]
        w=l.parse(h)
        cambio_en(filas(w)[5],{'E':'ENSAYO CAMPO NO AUTORIZADO'})
        path=raiz/'T26-fila-ajena.xlsx'
        reescribir(alta,path,{h:bytes_xml(w)})
    caso('T26-fila-ajena',lambda:[v['causa'] for v in auditar(motor,ref,candidata,path,pre)['diferencias incompatibles']],
         'Entrada ajena al evento')
    with Libro(sec) as l:
        h=l.hojas['Consolidado']
        w=l.parse(h)
        c=celdas(filas(w)[14])['BA']
        c.find(S+'v').text='123456'
        path=raiz/'SEC-ensayo-falla.xlsx'
        reescribir(sec,path,{h:bytes_xml(w)})
    for name,copia,estado in [('T27-comparador-diferencia',path,2),('T28-período-original',sec,0)]:
        salida=raiz/f'{name}.json'
        code=subprocess.run([sys.executable,'-m','hito1.auditoria_v7','comparar','--motor',str(motor),
            '--sec',str(copia),'--informe',str(salida)],capture_output=True)
        d=abrir_json(salida)
        assert code.returncode==estado,(name,d['dictamen'])
        informe.append({'ensayo':name,'causal conforme':True,'salida CLI':code.returncode,'dictamen':d['dictamen'],
            'período':d.get('periodo'),'diferencias':d.get('diferencias incompatibles',[])[:4]})
    ck=abrir_json(ensayos/'contrato.json')
    d=abrir_json(canon)
    g=next(x for x in d['grupos'] if x['acreditado V7'])
    planes=[deepcopy(p) for p in d['planes por consulta'] if p['DXQ'] in g['DXQ']]
    destino=g['candidatos ordenados'][0]
    k=next(iter(planes[0]['cambios autorizables'][destino]))
    planes[0]['cambios autorizables'][destino][k]='ENSAYO INCOMPATIBILIDAD'
    assert not grupos_acreditados({'planes':planes,'grupos':[g]})[0]['acreditado V7']
    informe.append({'ensayo':'T02-grupo-incompatible','causal conforme':True,'grupo':g['grupo']})
    q=next(x for x in d['consultas'] if x['ID consulta']=='AL-009-01')
    q['Respuesta']='Insuficiente'
    otro=raiz/'T22-mezcla-de-versiones.json'
    guardar_json(otro,d)
    r=preflight(motor,ref,ref,otro,ck,{})
    assert not r.aprobado and 'incompatibles' in r.prueba['bloqueos'][0]['causa']
    informe.append({'ensayo':'T22-mezcla-de-versiones','causal conforme':True,'detalle':r.prueba['bloqueos']})
    q=next(x for x in d['consultas'] if x['recepción']=='Pendiente')
    q['Respuesta']='Manual'
    try:
        validar(d)
    except ValueError as exc:
        assert 'recepción' in str(exc)
    else:
        raise AssertionError('Una consulta pendiente se contó como respondida')
    informe.append({'ensayo':'T23-pendiente-contada-como-respuesta','causal conforme':True})
    guardar_json(raiz/'verificaciones-auditor.json',informe)


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('motor','sec','referencia','canon','ensayos','carpeta'):
        p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    probar(a.motor,a.sec,a.referencia,a.canon,a.ensayos,a.carpeta)


if __name__=='__main__':
    main()
