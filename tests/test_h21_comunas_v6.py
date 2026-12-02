"""Regresión V6 de casos internos, AV, curso, AO e integridad."""
from os import environ
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import SkipTest, TestCase
import json

from openpyxl import load_workbook

from hito1.motor_v6 import LIGERA
from hito2.auditar_comunas_v6 import cotejar_excel, retirar_g2_independiente, verificar_av
from hito2.base_co_v4 import MAESTRO
from hito2.base_co_v5 import leer_02a
from hito2.ejecutar_comunas_v6 import ejecutar
from hito2.libros_co import FORMULARIO, NUEVAS
from hito2.revision_co_v6 import internos_g2, observaciones, retirar
from scripts.verificar_reejecucion_comunas_v5 import APORTES, editar, equivalentes

H1=Path('resultados/hito1-v8-2-1')
V5=Path('resultados/hito2-1-comunas-v5')
CEN='Comentario CEN: Empresa Distribuidora informa comunas adicionales a las declaradas por Alimentador: LA CALERA, HIJUELAS.'
EXCEPCIONAL=('La Empresa Distribuidora informa que, si bien la comuna de LA CALERA no forma parte de la cobertura habitual '
             'del alimentador, esta resultó afectada durante el evento.')


class VariantesV6(TestCase):
    def test_sobrante_multicomuna_sin_dxq_ni_ficha(self):
        clave1={'H':'85','AG':'617','G':'200','D':'345','E':'PRUEBA'}
        a={c:{'AO':CEN} for c in ('C25-0001','C25-0002')}
        t=SimpleNamespace(filas={c:clave1 for c in a})
        can={'casos':[{'ID común':'CO-857','Eje código':'2'}],
             'comunas':{'trazas G1':[],'G3':[],'G2':[]}}
        ids={}
        r,obs=internos_g2(t,a,[],can,ids)
        self.assertEqual(1,len(r))
        self.assertEqual({'la calera','hijuelas'},set(r[0]['comunas']))
        self.assertEqual('CO-858',r[0]['ID CO'])
        self.assertEqual(set(a),set(obs))
        self.assertEqual(r,internos_g2(t,a,[],can,ids)[0])

    def test_independencia_g2_y_excepción_en_misma_cláusula_de_celda(self):
        mezclado=CEN+' '+EXCEPCIONAL
        self.assertEqual(EXCEPCIONAL,retirar(mezclado,{p for p,_ in observaciones(mezclado)}))
        self.assertEqual(EXCEPCIONAL,retirar_g2_independiente(mezclado))
        self.assertEqual('NO APLICA',retirar(CEN,{p for p,_ in observaciones(CEN)}))

    def test_rechazar_co_real_de_otro_alcance(self):
        maestro={'CO-858','CO-859'}
        for av in ('CO-859','CO-858 | CO-858','Gestión CO: C25-0001',None):
            with self.subTest(av=av),self.assertRaises(ValueError):
                verificar_av('C25-0001',av,{'CO-858'},maestro)
        self.assertEqual(['CO-858'],verificar_av('C25-0001','CO-858',{'CO-858'},maestro))


class ProductosV6(TestCase):
    @classmethod
    def setUpClass(cls):
        if not environ.get('H21_V6_PRODUCTOS') or not environ.get('H21_V6_EVIDENCIA'):
            raise SkipTest('Indicar los productos y evidencia V6 reales')
        cls.ruta=Path(environ['H21_V6_PRODUCTOS'])
        cls.ev=Path(environ['H21_V6_EVIDENCIA'])
        cls.bd=leer_02a(cls.ruta/LIGERA)

    def test_11_destinos_y_3_exclusiones(self):
        for c in ('C25-6320','C25-0165','C25-0452'):
            self.assertEqual('NO APLICA',self.bd[c]['AO'])
            self.assertIsNone(self.bd[c]['BB'])
        for c,co in (('C25-7086','CO-010'),('C25-1978','CO-011'),('C25-0270','CO-015'),('C25-0751','CO-281')):
            self.assertEqual(co,self.bd[c]['AV'])
            self.assertEqual('APLICADO',self.bd[c]['BD'])
            self.assertEqual('NO APLICA',self.bd[c]['AO'])
        d=json.loads((self.ev/'correspondencias-g3-v6.json').read_text())
        self.assertEqual(11,sum(bool(x['destino']) for x in d))
        self.assertEqual(3,sum(not x['destino'] for x in d))

    def test_manuales_cen_y_reversiones(self):
        for c,co in [('C25-5855','CO-036'),*((f'C25-{n}','CO-378') for n in range(4801,4806))]:
            self.assertEqual(self.bd[c]['AV'],co)
            self.assertEqual(self.bd[c]['BC'],'Manual')
            self.assertEqual(self.bd[c]['AO'],self.bd[c]['BE'])
            self.assertEqual(self.bd[c]['BD'],'NO APLICADO')
        self.assertEqual('Manual',self.bd['C25-6828']['BC'])
        self.assertEqual('Automático',self.bd['C25-6829']['BC'])
        self.assertIsNone(self.bd['C25-6729']['AV'])
        self.assertIn('no se pronuncia',self.bd['C25-6729']['AO'])

    def test_regresión_del_respaldo_técnico_y_g2_interno(self):
        antes=leer_02a(V5/LIGERA)
        for c in ('C25-2639','C25-2691','C25-4131','C25-2533','C25-0077','C25-7192','C25-0908'):
            self.assertEqual(antes[c]['AO'],self.bd[c]['AO'],c)
        g2=self.bd['C25-4631']
        self.assertEqual('NO APLICA',g2['AO'])
        self.assertTrue(g2['AV'].startswith('CO-'))
        self.assertEqual('Automático',g2['BC'])
        p=json.loads((self.ev/'casos-internos-g2-v6.json').read_text())
        ficha=next(x for x in p if 'C25-4631' in x['C25'])
        self.assertEqual(g2['AV'],ficha['ID CO'])
        self.assertIn('GC-AF5D72D545',{x['Referencia'] for x in ficha['referencias']})

    def test_integridad_rechaza_cambio_en_identidad_eléctrica(self):
        with TemporaryDirectory() as tmp:
            mal=Path(tmp)/'mal.xlsx'
            editar(self.ruta/LIGERA,mal,'BD Consolidado',5,{'D':999999})
            with self.assertRaisesRegex(ValueError,'fuera de AO'):
                cotejar_excel(H1/LIGERA,mal)

    def test_reejecución_con_aportes_y_reserva(self):
        with TemporaryDirectory() as tmp:
            t=Path(tmp)
            vivo,out,ev=(t/x for x in ('vigente','salida','evidencia'))
            vivo.mkdir()
            copyfile(self.ruta/LIGERA,vivo/LIGERA)
            editar(self.ruta/MAESTRO,vivo/MAESTRO,'Comunas',2,APORTES)
            w=load_workbook(self.ruta/NUEVAS)
            sa=w[FORMULARIO]
            sa['AD6']='Respuesta legítima de prueba'
            w.save(vivo/NUEVAS)
            w.close()
            r=ejecutar(H1,V5,vivo,Path('datos'),out,ev,self.ev/'registro-co-g2-v6.json')
            self.assertFalse(any(r['cambios en esta pasada'].values()))
            self.assertEqual(r['fichas G2'],len(json.loads((self.ev/'registro-co-g2-v6.json').read_text())))
            for k in ('registro-co-g2-v6.json','casos-internos-g2-v6.json','prosa-v6.json'):
                self.assertEqual(json.loads((self.ev/k).read_text()),json.loads((ev/k).read_text()))
            for n in (LIGERA,MAESTRO,NUEVAS):
                self.assertTrue(equivalentes(vivo/n,out/n),n)
