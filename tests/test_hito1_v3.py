from collections import Counter
from csv import DictReader
from io import BytesIO
import unittest

from lxml import etree as X
import xlsxwriter

from hito1.diagnostico import AUTO, INSUF, MANUAL, PENDIENTE
from hito1.gestion_v3 import tratamiento
from hito1.identificadores import REGISTRO
from hito1.inventario import Fuente
from hito1.plantillas import (Libro, Estilos, Montaje, SS, agregar_ids, celdas,
                             filas_xml, overlay, raiz)


def fuente_xlsx(respuesta):
    buf = BytesIO()
    with xlsxwriter.Workbook(buf) as w:
        h = w.add_worksheet('Consultas')
        h.set_column('Q:Q', 23)
        h.write('Q5', 'Disponibilidad')
        h.write('R5', 'Normalización')
        h.write('Z5', 'Comentario')
        h.write('R6', 'Dato precargado')
        h.data_validation('Q6', {'validate':'list', 'source':['Uno','Dos']})
        if respuesta:
            h.write_formula('Q6','=2+3',None,5)
            h.write_blank('R6', None, w.add_format({'bg_color':'#e1e1e1'}))
            h.write('Z6','-')
    return Libro(Fuente('archivo.xlsx','prueba','.xlsx',buf.getvalue()))


class OperacionV3(unittest.TestCase):
    def test_preserva_coordenadas_blanco_formula_y_cache(self):
        original=fuente_xlsx(False)
        recibido=fuente_xlsx(True)
        m=Montaje()
        m.registrar(original,'Consultas','Mecanismos','prueba')
        estilos=Estilos(X.fromstring('<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"/>'),
                        original.tema)
        hoja=estilos.aplicar(raiz(original.zip,original.hojas['Consultas'][0]),original)
        resp=raiz(recibido.zip,recibido.hojas['Consultas'][0])
        fin,valores,formulas=overlay(m,hoja,resp,original,'Consultas',recibido,'Consultas',{16:16,17:17,25:25},5,estilos)
        self.assertEqual((fin,valores,formulas),(6,2,1))
        agregar_ids(hoja,5,26,{6:('ME-0001','ME-0001-01')})
        fila=celdas(filas_xml(hoja)[6])
        self.assertEqual(fila[16].find(SS+'f').text,'2+3')
        self.assertEqual(fila[16].find(SS+'v').text,'5')
        self.assertEqual(len(fila[17]),0)
        self.assertEqual(fila[25].find('.//'+SS+'t').text,'-')
        self.assertEqual(fila[26].get('r'),'AA6')
        self.assertEqual(hoja.find('.//'+SS+'dataValidation').get('sqref'),'Q6')
        self.assertEqual(hoja.find(SS+'cols')[0].get('width'),'23.7109375')

    def test_tratamiento_por_padre(self):
        def clases(*valores):
            return [{'Respuesta':v} for v in valores]
        self.assertEqual(tratamiento(clases(AUTO,MANUAL),[]),'Mixto')
        self.assertEqual(tratamiento(clases(MANUAL),[{'Clase':AUTO}]),'Mixto')
        self.assertEqual(tratamiento(clases(AUTO,INSUF),[]),INSUF)
        self.assertEqual(tratamiento(clases(PENDIENTE),[]),'Sin respuesta')

    def test_registro_versionado_sin_colisiones(self):
        with REGISTRO.open(encoding='utf-8',newline='') as f:
            filas=list(DictReader(f))
        self.assertEqual(Counter(r['tipo'] for r in filas),{'DXI':2227,'DXQ':2378})
        self.assertEqual(len({r['operativo'] for r in filas}),4605)
        self.assertEqual(len({r['histórico'] for r in filas}),4605)


if __name__=='__main__':
    unittest.main()
