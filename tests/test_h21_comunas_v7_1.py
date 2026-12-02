"""Contrapruebas de regularización por identidad y conservación de aportes."""
from unittest import TestCase

from openpyxl import Workbook

from hito2.auditar_comunas_v7 import clave_of
from hito2.ejecutar_comunas_v7_1 import CASOS, FIJA, corregir_ao, grafía, retirar_alcance
from hito2.revision_co_v7 import comuna


class RegularizacionV71(TestCase):
    def test_mismo_pano_no_acredita_otro_alimentador_o_dx(self):
        caso = next(c for c in CASOS if c.co==('CO-955','CO-986'))
        fuente = dict(zip(('H','AG','G','D','E'),caso.clave),BA='C25-0017',A=2451,B='EAF 089-2025',U=1,V=2)
        for ajena in (dict(fuente,E='SAN JOSE DE MAIPO'),dict(fuente,H='93')):
            self.assertNotEqual(clave_of(fuente),clave_of(ajena))
            with self.assertRaisesRegex(ValueError,'Identidad'):
                corregir_ao(caso,ajena,None,{'san jose de maipo'})

    def test_grafias_inequivocas_y_comunas_distintas(self):
        self.assertEqual(grafía('LLAI LLAY y TREGUACO'),'LLAY LLAY y TREHUACO')
        self.assertNotEqual(comuna('FLORIDA'),comuna('LA FLORIDA'))
        self.assertNotEqual(comuna('CALDERA'),comuna('LA CALERA'))

    def test_retiro_parcial_preserva_gestion_y_respuesta(self):
        q = Workbook().active
        for k,v in {'AC':'TREGUACO y TOMÉ','AD':'Respuesta humana literal','AE':'CO-957',
                    'AF':'GC-PRUEBA','AH':'Sobrante'}.items():
            q[f'{k}6']=v
        registro,baja = retirar_alcance(q,q[6][:34],'trehuaco','Corrección de grafía acreditada.')
        self.assertFalse(baja)
        self.assertEqual(q['AC6'].value,'TOMÉ')
        self.assertEqual(q['AD6'].value,'Respuesta humana literal')
        self.assertEqual(q['AF6'].value,registro['GC'])
        self.assertEqual(registro['fila literal']['AC'],'TREGUACO y TOMÉ')

    def test_retiro_total_con_aporte_desactiva_sin_borrar(self):
        q = Workbook().active
        for k,v in {'AC':'LLAY LLAY','AD':'Observación humana','AE':'CO-963','AH':'Sobrante'}.items():
            q[f'{k}6']=v
        registro,baja = retirar_alcance(q,q[6][:34],'llay llay','Corrección aprobada.')
        self.assertFalse(baja)
        self.assertIsNone(q['AC6'].value)
        self.assertEqual(q['AD6'].value,registro['fila literal']['AD'])
        self.assertTrue(q['AH6'].value.startswith('Archivada'))

    def test_referencia_fija_y_destino_estable(self):
        self.assertTrue(FIJA.search('Libro de nuevas consultas, fila(s) 113.'))
        self.assertTrue(FIJA.search('Libro de nuevas consultas, fila(s) 113, 114 y 120.'))
        self.assertFalse(FIJA.search('Consultas de comunas, gestión CO-934 · GC-AF5D72D545.'))
