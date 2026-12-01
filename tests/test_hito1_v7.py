import unittest

from lxml import etree

from hito1.canon_v7 import agrupar_acciones
from hito1.exportacion_v6 import expandir_compartida
from hito1.motor_v6 import S
from hito1.validacion_v7 import componer_comentario


class PruebasV7(unittest.TestCase):
    def test_acciones_duplicadas_conservan_origen_y_orden(self):
        a={'C25':'C25-0101','campo':'W','antes':'45713','después':'45713.25',
           'alcance':{'grupo':'documentado'},'origen':{'DXQ':'Q1','reglas':['R']}}
        b={**a,'origen':{'DXQ':'Q2','reglas':['R']}}
        resultado=agrupar_acciones([a,b])
        self.assertEqual(resultado,agrupar_acciones([b,a,a]))
        self.assertEqual(2,len(resultado[0]['alternativas'][0]['orígenes']))
        self.assertEqual('Conflicto',agrupar_acciones([a,{**b,'después':'45714'}])[0]['estado'])

    def test_compone_dos_clausulas_sobre_la_misma_referencia(self):
        antes='Comentario CEN: 1- Pendiente A. 2- Pendiente B. 3- Generación histórica.'
        a='Comentario CEN: 1- Resuelto A. 2- Pendiente B. 3- Generación histórica.'
        b='Comentario CEN: 1- Pendiente A. 3- Generación histórica.'
        nuevo=componer_comentario(antes,[a,b])
        self.assertEqual('Comentario CEN: 1- Resuelto A. 3- Generación histórica.',nuevo)
        self.assertEqual(nuevo,componer_comentario(antes,[b,a,a]))
        self.assertIsNone(componer_comentario(antes,[a,a.replace('Resuelto A','Contradicho A')]))

    def test_una_formula_compartida_conserva_semantica_y_alcance(self):
        a=etree.Element(S+'c',r='A5')
        etree.SubElement(a,S+'f',t='shared',si='1',ref='A5:A6').text='B5+$D$2'
        b=etree.Element(S+'c',r='A6')
        etree.SubElement(b,S+'f',t='shared',si='1')
        d={}
        self.assertEqual(expandir_compartida(a,d).findtext(S+'f'),'B5+$D$2')
        self.assertEqual(expandir_compartida(b,d).findtext(S+'f'),'B6+$D$2')
        b.set('r','A7')
        with self.assertRaises(ValueError):
            expandir_compartida(b,d)
