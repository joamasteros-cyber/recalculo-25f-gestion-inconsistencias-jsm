"""Contrapruebas de significado, procedencia y conservación de la presentación."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase

from openpyxl import load_workbook
from openpyxl.comments import Comment

from hito2.auditar_comunas_v7_3 import campos_escritos, claves_independientes, verificar_ámbito, verificar_h
from hito2.base_co_v4 import MAESTRO
from hito2.ejecutar_comunas_v7_3 import presentar
from hito2.fuentes_co_v7_3 import ENTRADA, Fuentes


class PresentaciónV73(TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.dir = Path(tmp.name)
        cls.salida = cls.dir/'maestro.xlsx'
        cls.f = Fuentes()
        cls.registros,cls.gs,conflictos,cls.n = presentar(cls.f,ENTRADA/MAESTRO,cls.salida)
        cls.grupos,cls.vínculos = claves_independientes(cls.f)

    def g(self,co):
        return self.gs[co]['propuesto']

    def test_tres_listados_iguales_al_calculo_con_fuentes_propias(self):
        expected = {'CO-005':'CHIMBARONGO y TENO','CO-006':'TENO','CO-007':'ROMERAL y TENO'}
        for co,nombres in expected.items():
            texto = self.g(co)
            self.assertIn(f'Comunas habituales: {nombres}, conforme a la respuesta recibida.',texto)
            self.assertIn(f'Comunas en cálculo: {nombres}.',texto)
            self.assertIn('Diferencia: Ninguna',texto)

    def test_h_desconocida_o_parcial_con_c_presente(self):
        self.assertIn('Listado habitual desconocido',self.g('CO-934'))
        self.assertNotIn('Diferencia: Ninguna',self.g('CO-934'))
        self.assertIn('Resto del listado desconocido',self.g('CO-965'))
        a = deepcopy(self.registros['CO-934']['ámbitos'][0])
        a['H']['vigente'] = a['C']
        with self.assertRaisesRegex(ValueError,'vigencia insuficiente'):
            verificar_h(self.f,'CO-934',a,set(a['C25 vinculados']))

    def test_co02_preserva_respaldo_co05_conserva_pendiente(self):
        self.assertIn('LO BARNECHEA',self.g('CO-338'))
        self.assertIn('afectación durante el evento en VITACURA',self.g('CO-338'))
        self.assertNotIn('consulta complementaria',self.g('CO-338'))
        self.assertIn('NO APLICA',self.g('CO-296'))
        self.assertIn('GC-6F97BCD39F por PERQUENCO',self.g('CO-296'))

    def test_comunas_afectadas_fuera_de_habituales(self):
        for co,esperada in (('CO-380','vitacura'),('CO-716','san miguel')):
            a = self.registros[co]['ámbitos'][0]
            self.assertIn(esperada,set(a['E'])-set(a['H']['vigente']))
            self.assertNotEqual(self.g(co).splitlines()[2],self.g(co).splitlines()[3])

    def test_co08_agotada_y_rectificada_con_destino_acreditado(self):
        self.assertIn('Listado habitual vigente desconocido',self.g('CO-836'))
        self.assertIn('GC-63228E0286',self.g('CO-836'))
        self.assertIn('VILLARRICA',self.g('CO-281'))
        self.assertIn('Correspondencia acreditada con ANCUL',self.g('CO-281'))
        self.assertNotIn('solicitud de listado',self.g('CO-281'))

    def test_alimentadores_y_episodios_distintos_con_mismo_pano(self):
        self.assertIn('QUELLON',self.g('CO-967'))
        self.assertIn('QUELLON',self.g('CO-942'))
        self.assertNotIn('GC-63228E0286',self.g('CO-942'))
        self.assertNotIn('GC-63228E0286',self.g('CO-967'))
        a = {'H':99,'AG':1717,'G':1491,'D':15622,'E':'SAN PABLO','A':2451,
             'B':'EAF 089-2025','U':45713.5,'V':45713.8}
        grupos,_ = claves_independientes(SimpleNamespace(b={'x':a,'y':dict(a,V=45713.9),'z':dict(a,E='SAN ANTONIO')}))
        self.assertEqual(len(grupos),3)

    def test_coexistencia_de_actos_no_reasigna_diferencias(self):
        self.assertIn('transferencias',self.g('CO-847'))
        self.assertNotIn('transferencias',self.g('CO-945'))
        self.assertIn('archivó la diferencia interna CO-945',self.g('CO-945'))
        self.assertNotIn('respuesta de Saesa',self.g('CO-945'))
        self.assertIn('NINHUE y QUIRIHUE',self.g('CO-271'))
        self.assertIn('justificación de NINHUE y QUIRIHUE',self.g('CO-271'))
        self.assertNotIn('justificación de NINHUE',self.g('CO-957'))
        self.assertIn('CALDERA y LA CALERA son comunas distintas',self.g('CO-934'))

    def test_casos_manuales_e_insuficientes_preservados(self):
        self.assertEqual(sum(bool(r['pregunta vigente']) for r in self.registros.values()),12)
        co = self.g('CO-255')
        self.assertIn('No hay listado habitual acreditado de CGE',co)
        self.assertIn('la titularidad sigue pendiente',co)
        self.assertNotIn('antecedente territorial permite distinguir',co)
        self.assertIn('tres registros LD',self.g('CO-337'))
        self.assertIn('RE C25-6828',self.g('CO-337'))
        for ficha,lista in (('CO-036','MONTE PATRIA'),('CO-378','LAS CONDES')):
            self.assertIn('informó '+lista,self.g(ficha))
            self.assertIn('correspondencia',self.g(ficha))
        self.assertIn('3,38 MW, 4835 clientes y CPPH 1,35',self.g('CO-282'))
        self.assertIn('2,87 MW, 3 clientes y CPPH 0',self.g('CO-285'))
        self.assertIn('No se acreditó una consulta original aplicable',self.g('CO-985'))

    def test_detecta_texto_previo_y_mutaciones_semánticas(self):
        co = 'CO-296'
        g = self.g(co)
        a = self.registros[co]
        for alterado in (
            self.gs[co]['antes'],
            g.replace('PERQUENCO, TRAIGUEN','CALDERA, TRAIGUEN'),
            g.replace('PERQUENCO sin justificación acreditada','CALDERA sin justificación acreditada'),
            g.replace('Comentario vigente: NO APLICA','Comentario vigente: observación corregida'),
        ):
            self.assertNotEqual(alterado,g)
            with self.assertRaises(ValueError):
                campos_escritos(co,alterado,a,{'GC-6F97BCD39F'},set())
        co = 'CO-959'
        g = self.g(co)
        a = deepcopy(self.registros[co])
        frase = 'Se preparó la solicitud activa GC-90.'
        a['ámbitos'][0]['acción'] = frase
        g = g.rsplit('Acción: ',1)[0]+'Acción: '+frase
        with self.assertRaisesRegex(ValueError,'archivada'):
            campos_escritos(co,g,a,set(),{'GC-90'})

    def test_detecta_acción_en_un_ao_que_no_la_sustenta(self):
        co = 'CO-380'
        a = deepcopy(self.registros[co]['ámbitos'][0])
        k = tuple(a['identidad']),tuple(a['episodio'])
        a['acción'] += ' Comentario vigente: NO APLICA.'
        with self.assertRaisesRegex(ValueError,'atribuye NO APLICA'):
            verificar_ámbito(self.f,co,a,*k,self.grupos[k],self.vínculos[co,k])

    def test_reproducción_con_insumo_fijo_y_segunda_aplicación(self):
        repetido = self.dir/'repetido.xlsx'
        nueva = self.dir/'sin-cambios.xlsx'
        r,g,conflictos,n = presentar(self.f,ENTRADA/MAESTRO,repetido)
        self.assertEqual((n,len(conflictos)),(987,0))
        self.assertEqual(r,self.registros)
        self.assertEqual(g,self.gs)
        self.assertEqual(repetido.read_bytes(),self.salida.read_bytes())
        r,_,conflictos,n = presentar(self.f,self.salida,nueva)
        self.assertEqual((n,len(conflictos)),(0,0))
        self.assertEqual(r,self.registros)
        self.assertEqual(nueva.read_bytes(),self.salida.read_bytes())

    def test_aportes_humanos_h_l_y_g_se_preservan(self):
        vigente = self.dir/'vigente-aportes.xlsx'
        corregido = self.dir/'presentado-aportes.xlsx'
        w = load_workbook(ENTRADA/MAESTRO)
        try:
            s = w['Comunas']
            s['H6'] = 'Control de ingeniería'
            s['L6'].comment = Comment('Nota humana de prueba','Ingeniería')
            s['G7'] = s['G7'].value+'\n\nObservación de ingeniería no clasificada'
            w.save(vigente)
        finally:
            w.close()
        _,_,conflictos,n = presentar(self.f,vigente,corregido)
        self.assertEqual(n,986)
        self.assertIn('Observación de ingeniería no clasificada',conflictos['CO-006']['texto vigente preservado'])
        w = load_workbook(corregido)
        try:
            s = w['Comunas']
            self.assertEqual(s['H6'].value,'Control de ingeniería')
            self.assertEqual(s['L6'].comment.text,'Nota humana de prueba')
            self.assertEqual(s['G7'].value,conflictos['CO-006']['texto vigente preservado'])
        finally:
            w.close()
