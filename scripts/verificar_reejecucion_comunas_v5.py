"""Ejecuta de nuevo la candidata V5 con aportes humanos de prueba en copias."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import shutil

from lxml import etree
from openpyxl import load_workbook

from hito1.canon_v821 import PAQUETE
from hito1.exportacion_v6 import cambio_en, guardar_json
from hito1.motor_v6 import LIGERA, S, Libro, bytes_xml, filas
from hito1.reportes import CONSOLIDADO
from hito2.base_co_v4 import MAESTRO, empaquetar
from hito2.ejecutar_comunas_v5 import ejecutar
from hito2.entregables_co_v4 import PROPUESTAS
from hito2.libros_co import FORMULARIO, NUEVAS
from hito2.maestro_co_v4 import verificar_maestro

APORTES={'H':'Resultado manual de prueba','I':'Responsable de prueba','J':'Revisor de prueba',
         'F':'Revisado','K':'Conforme'}
RESPUESTA='Respuesta preservada en prueba de reejecución'


def editar(path,destino,hoja,n,datos):
    with Libro(path) as l:
        xml=l.hojas[hoja]
        d=l.parse(xml)
        cambio_en(filas(d)[n],datos)
        empaquetar(l,destino,{xml:bytes_xml(d)})


def vista_equivalente(primera,segunda):
    """Un panel inactivo serializa A1 de forma implícita o explícita."""
    def vista_con_defaults(parte):
        raíz=etree.fromstring(parte)
        for selección in raíz.findall(f'{S}sheetViews/{S}sheetView/{S}selection'):
            if selección.get('pane') in ('topRight','bottomLeft'):
                for k in ('activeCell','sqref'):
                    if selección.get(k)=='A1':
                        del selección.attrib[k]
        return etree.tostring(raíz,method='c14n')
    return vista_con_defaults(primera)==vista_con_defaults(segunda)


def equivalentes(p,q):
    with ZipFile(p) as a, ZipFile(q) as b:
        if set(a.namelist())!=set(b.namelist()):
            return False
        for k in a.namelist():
            if k=='docProps/core.xml':
                # La propiedad de modificación del archivo corresponde al ensayo.
                continue
            x,y=a.read(k),b.read(k)
            if x!=y and not (p.name==NUEVAS and k=='xl/worksheets/sheet1.xml' and vista_equivalente(x,y)):
                return False
    return True


def verificar(h1,v3,v4,v5,datos,evidencia):
    with TemporaryDirectory() as dir_:
        t=Path(dir_)
        entrada,salida,datos_2=(t/s for s in ('entrada','salida','evidencia'))
        entrada.mkdir()
        shutil.copyfile(v5/LIGERA,entrada/LIGERA)
        editar(v5/MAESTRO,entrada/MAESTRO,'Comunas',2,APORTES)
        w=load_workbook(v5/NUEVAS)
        w[FORMULARIO]['AD6']=RESPUESTA
        w.save(entrada/NUEVAS)
        w.close()
        r=ejecutar(h1,v3,v4,entrada,datos,salida,datos_2)
        assert all(n==0 for n in r['escrituras'].values()),r['escrituras']
        assert equivalentes(v5/LIGERA,salida/LIGERA)
        assert equivalentes(v5/PROPUESTAS,salida/PROPUESTAS)
        assert equivalentes(v5/CONSOLIDADO,salida/CONSOLIDADO)
        assert equivalentes(entrada/MAESTRO,salida/MAESTRO)
        assert equivalentes(entrada/NUEVAS,salida/NUEVAS)
        for k in ('plan-v5.json','casos-v5.json','censo-v5.json','orientación-av-v5.json','propuestas-v5.json'):
            assert json.loads((evidencia/k).read_text())==json.loads((datos_2/k).read_text()),k
        with (salida/MAESTRO).open('rb') as f:
            w=load_workbook(f)
            assert all(w['Comunas'][f'{k}2'].value==v for k,v in APORTES.items())
            assert w.sheetnames.count('Casuísticas CO')==1
            w.close()
        with (salida/NUEVAS).open('rb') as f:
            w=load_workbook(f)
            assert w[FORMULARIO]['AD6'].value==RESPUESTA
            w.close()
        mal=t/'Pérdida humana de prueba.xlsx'
        editar(salida/MAESTRO,mal,'Comunas',2,{'H':None})
        with ZipFile(h1/PAQUETE) as z:
            canon=json.loads(z.read('canonico/diagnostico-vigente.json'))
        prosa=json.loads((datos_2/'casos-v5.json').read_text())['prosa por ficha']
        try:
            verificar_maestro(entrada/MAESTRO,mal,salida/CONSOLIDADO,canon,prosa)
        except AssertionError:
            rechazado=True
        else:
            raise ValueError('No se detectó la eliminación de la contribución humana')
        prueba={'escrituras':r['escrituras'],'partes OOXML equivalentes':True,'evidencia de negocio equivalente':True,
                'aportes maestro':sorted(k+'2' for k in APORTES),'respuesta de consulta':'Consultas de comunas!AD6',
                'pérdida deliberada detectada':rechazado,
                'variaciones de serialización admitidas':'Fecha del paquete y selección A1 implícita o explícita de paneles inactivos'}
        guardar_json(evidencia/'reejecución-v5.json',prueba)
        return prueba


def main():
    p=ArgumentParser(description=__doc__)
    for arg in ('h1','v3','v4','v5','datos','evidencia'):
        p.add_argument('--'+arg,type=Path,required=True)
    print(json.dumps(verificar(**vars(p.parse_args())),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
