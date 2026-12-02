"""Pruebas de decisiones V7 y de los libros realmente escritos."""
from os import environ
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import SkipTest, TestCase
from zipfile import ZipFile
import json

from openpyxl import load_workbook

from hito1.motor_v6 import LIGERA
from hito2.auditar_comunas_v6 import cotejar_excel
from hito2.base_co_v4 import MAESTRO
from hito2.base_co_v5 import leer_02a
from hito2.ejecutar_comunas_v7 import ejecutar
from hito2.fuentes_co_v7 import anexos
from hito2.libros_co import EVIDENCIA, FORMULARIO, NUEVAS
from hito2.libros_co_v7 import editar_consultas
from hito2.revision_co_v7 import comuna, censar_h, nuevas_coberturas
from scripts.verificar_reejecucion_comunas_v5 import APORTES, editar, equivalentes

H1=Path('resultados/hito1-v8-2-1')
V5=Path('resultados/hito2-1-comunas-v5')
V6=Path('resultados/hito2-1-comunas-v6')
REGLA=Path('docs/reglas_negocio/comunas_post_auditoria_v7.md')


class CasosSintéticosV7(TestCase):
    def test_grafías_inequívocas_y_distinciones(self):
        self.assertEqual(comuna('LLAI LLAY'),comuna('LLAYLLAY'))
        self.assertEqual(comuna('TREGUACO'),comuna('TREHUACO'))
        self.assertNotEqual(comuna('CALDERA'),comuna('LA CALERA'))
        self.assertNotEqual(comuna('FLORIDA'),comuna('LA FLORIDA'))

    def test_cobertura_vacía_aparente_y_distinto_episodio(self):
        identidad={'ID Dx':'85','Subestación':'25','Barra':'80','Paño':'21','Alimentador':'PRUEBA'}
        q={'ID común':'CO-020','ID consulta':'CO-020-01','Dx':'CGE','Alimentador':'PRUEBA',
           'identidad':identidad,'comunas históricas':['temuco'],'comuna rectificada':'temuco',
           'C25':['C25-1'],'fuentes':[]}
        r={'H':'85','AG':'25','G':'80','D':'21','E':'PRUEBA','A':2451,'B':'EAF 089-2025','U':46001,
           'V':46001.5,'Z':'PADRE LAS CASAS'}
        t=SimpleNamespace(filas={'C25-1':r,'C25-2':{**r,'V':46002}})
        vigente={'ID consulta':'CO-021-01','curso':'Automático','identidad':identidad,'H':['padre las casas'],'fuentes':[]}
        a=censar_h(t,[q],[],{'x':{**vigente,'C25 acreditados':['C25-1']}})
        self.assertFalse(nuevas_coberturas(a))
        b=censar_h(t,[q],[],{'x':{**vigente,'C25 acreditados':['C25-2']}})
        self.assertEqual(1,len(nuevas_coberturas(b)))
        self.assertEqual([],b[0]['H resultado'])


class ProductosV7(TestCase):
    @classmethod
    def setUpClass(cls):
        if not environ.get('H21_V7_PRODUCTOS') or not environ.get('H21_V7_EVIDENCIA'):
            raise SkipTest('Indique los productos y evidencia V7 de la ejecución')
        cls.out=Path(environ['H21_V7_PRODUCTOS'])
        cls.ev=Path(environ['H21_V7_EVIDENCIA'])
        cls.bd=leer_02a(cls.out/LIGERA)

    def test_historicos_y_respaldo_coexistente(self):
        c=self.bd['C25-7614']['AO']
        self.assertNotIn('TREHUACO',c)
        self.assertIn('no resultaron afectadas',c)
        self.assertIn('NINHUE y QUIRIHUE',c)
        for i in range(7177,7183):
            self.assertEqual('NO APLICA',self.bd[f'C25-{i}']['AO'])
        self.assertIn('RIO NEGRO',self.bd['C25-7192']['AO'])
        self.assertIn('transferencias de carga',self.bd['C25-7192']['AO'])
        self.assertIn('CALDERA',self.bd['C25-4615']['AO'])
        self.assertEqual('Manual',self.bd['C25-5543']['BC'])

    def test_manual_con_y_sin_respuesta(self):
        for c in ('C25-5855','C25-4801'):
            self.assertIn('Se recibió',self.bd[c]['AO'])
            self.assertEqual('Manual',self.bd[c]['BC'])
        self.assertEqual('CO-985',self.bd['C25-6729']['AV'])
        self.assertIn('No se ha acreditado una consulta',self.bd['C25-6729']['AO'])

    def test_censo_y_conciliación(self):
        e=json.loads((self.ev/'auditoría-v7.json').read_text())
        self.assertEqual(68,e['históricos'])
        self.assertEqual(17,len(e['falsas ausencias con presencia reconstruida desde H1']))
        self.assertEqual(187,e['CO-03 intactos'])
        self.assertEqual(280,e['transferencias'])
        self.assertEqual(14,e['consultas']['bajas'])
        self.assertEqual(127,e['consultas']['internas G2'])

    def test_co02_preserva_aporte_humano(self):
        with TemporaryDirectory() as tmp, ZipFile(V5/EVIDENCIA) as z:
            t=Path(tmp)
            w=load_workbook(V6/NUEVAS)
            w[FORMULARIO]['AD21']='Respuesta humana de prueba'
            w.save(t/'editado.xlsx')
            w.close()
            _,a=anexos(REGLA)
            m=json.loads(z.read('casos-v5.json'))['diagnóstico por DXQ']
            exp={'nuevas coberturas':[],'CO-01':[]}
            dec,_,_=editar_consultas(t/'editado.xlsx',V6/NUEVAS,t/'final.xlsx',a,m,exp,None)
            q=load_workbook(t/'final.xlsx')
            try:
                fila=next(row for row in q[FORMULARIO].values if row[31]=='GC-683B215B48')
                self.assertEqual('Respuesta humana de prueba',fila[29])
                self.assertTrue(dec[1]['acción'].startswith('Conservada'))
            finally:
                q.close()

    def test_rechazar_mutación_de_comuna_protegida(self):
        with TemporaryDirectory() as tmp:
            falso=Path(tmp)/'protección.xlsx'
            editar(self.out/LIGERA,falso,'BD Consolidado',5,{'Z':'VALOR DE PRUEBA'})
            with self.assertRaisesRegex(ValueError,'fuera de AO'):
                cotejar_excel(H1/LIGERA,falso)

    def test_reejecución_integral_y_trabajo_humano(self):
        with TemporaryDirectory() as tmp:
            t=Path(tmp)
            copia, salida, ev=(t/x for x in ('copia','salida','evidencia'))
            copia.mkdir()
            copyfile(self.out/LIGERA,copia/LIGERA)
            editar(self.out/MAESTRO,copia/MAESTRO,'Comunas',2,APORTES)
            w=load_workbook(self.out/NUEVAS)
            w[FORMULARIO]['AD6']='Aporte humano preservado'
            w.save(copia/NUEVAS)
            w.close()
            r=ejecutar(H1,V5,V6,copia,Path('datos'),salida,ev,self.ev/'registro-co-internos-v7.json')
            self.assertFalse(any(r['cambios en pasada'].values()))
            for name in (LIGERA,MAESTRO,NUEVAS):
                self.assertTrue(equivalentes(copia/name,salida/name),name)
            for name in ('registro-co-internos-v7.json','fichas-internas-v7.json','CO-02-v7.json','CO-08-v7.json'):
                self.assertEqual(json.loads((self.ev/name).read_text()),json.loads((ev/name).read_text()))
