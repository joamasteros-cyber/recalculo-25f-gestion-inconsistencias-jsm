"""Contrapruebas focalizadas de presentación y entrega de Comunas."""
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from unittest import TestCase

from openpyxl import load_workbook
from openpyxl.comments import Comment

from hito2.auditar_comunas_v7_2 import validar_contador, validar_resultado_canada
from hito2.ejecutar_comunas_v7_2 import (
    CONFIRMACIÓN, CONSOLIDADO, INMUTABLES, LIGERA, MAESTRO, NUEVAS, PREGUNTA_RESUELTA,
    PROPUESTAS, TITULARIDAD, ámbitos, ejecutar, huellas, verificar_binario,
)
from hito2.libros_co import FORMULARIO

H1 = Path('resultados/hito1-v8-2-1')
V71 = Path('resultados/hito2-1-comunas-v7-1')


class RegularizaciónV72(TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.raíz = Path(tmp.name)
        cls.primera = cls.raíz/'primera'
        cls.evidencia = cls.raíz/'ev1'
        ejecutar(H1,V71,cls.primera,cls.evidencia)
        cls.alcance = ámbitos(H1,cls.primera)
        cls.huella = huellas(H1,V71)

    def g(self, co):
        w = load_workbook(self.primera/MAESTRO,read_only=True)
        try:
            return next(r[6] for r in w['Comunas'].values if r[0]==co)
        finally:
            w.close()

    def test_inyectar_pregunta_resuelta_a_pesar_de_titularidad_vigente(self):
        g = self.g('CO-255')+'\n\n'+PREGUNTA_RESUELTA
        self.assertIn(TITULARIDAD,g)
        with self.assertRaisesRegex(ValueError,'duda territorial resuelta'):
            validar_resultado_canada(g,TITULARIDAD)

    def test_conteo_obsoleto_rechazado_con_contraste_real_de_ao(self):
        for co,vigente,antiguo in (('CO-036',1,0),('CO-337',4,3),('CO-378',5,0)):
            g = self.g(co)
            verificar = self.alcance[co]
            self.assertEqual(verificar['AO distintos de H1'],vigente)
            validar_contador(co,g,verificar)
            with self.assertRaisesRegex(ValueError,'Contador de G incoherente'):
                validar_contador(co,g.replace(f'{vigente} AO difieren de H1',
                                             f'{antiguo} AO difieren de H1'),verificar)

    def test_resultado_duplicado_rechazado(self):
        with self.assertRaisesRegex(ValueError,'duplicado'):
            validar_resultado_canada(self.g('CO-255')+'\n\n'+CONFIRMACIÓN,TITULARIDAD)

    def test_titularidad_legítima_preservada_y_exigida(self):
        g = self.g('CO-255')
        validar_resultado_canada(g,TITULARIDAD)
        self.assertEqual(g.count(TITULARIDAD),1)
        with self.assertRaisesRegex(ValueError,'Manual legítima'):
            validar_resultado_canada(g.replace(TITULARIDAD,''),TITULARIDAD)

    def test_aportes_humanos_protegidos_en_la_regularización(self):
        origen = self.raíz/'con-aportes'
        destino = self.raíz/'regularizada-con-aportes'
        origen.mkdir()
        for nombre in INMUTABLES:
            copyfile(self.primera/nombre,origen/nombre)
        w = load_workbook(V71/MAESTRO)
        try:
            s = w['Comunas']
            n = next(r[0].row for r in s.iter_rows(min_row=2,max_col=1) if r[0].value=='CO-255')
            s[f'H{n}'] = 'Aporte humano de prueba'
            s[f'L{n}'].comment = Comment('Nota de prueba','Ingeniería')
            w.save(origen/MAESTRO)
        finally:
            w.close()
        q = load_workbook(V71/NUEVAS)
        try:
            q[FORMULARIO]['AD6'] = 'Respuesta de prueba'
            q.save(origen/NUEVAS)
        finally:
            q.close()
        ejecutar(H1,V71,destino,self.raíz/'ev-aportes',origen)
        m,q = (load_workbook(destino/name) for name in (MAESTRO,NUEVAS))
        try:
            self.assertEqual(m['Comunas'][f'H{n}'].value,'Aporte humano de prueba')
            self.assertEqual(m['Comunas'][f'L{n}'].comment.text,'Nota de prueba')
            self.assertEqual(q[FORMULARIO]['AD6'].value,'Respuesta de prueba')
            validar_resultado_canada(m['Comunas'][f'G{n}'].value,TITULARIDAD)
        finally:
            m.close()
            q.close()

    def test_01_ausente_y_huella_distinta(self):
        p = self.raíz/CONSOLIDADO
        with self.assertRaisesRegex(ValueError,'Falta el binario exacto'):
            verificar_binario(p,self.huella[CONSOLIDADO])
        p.write_bytes(b'XLSX simulado')
        with self.assertRaisesRegex(ValueError,'SHA-256 diverge'):
            verificar_binario(p,self.huella[CONSOLIDADO])

    def test_rechaza_mutaciones_de_02a_y_propuestas(self):
        for nombre in (LIGERA,PROPUESTAS):
            p = self.raíz/nombre
            p.write_bytes((self.primera/nombre).read_bytes()+b'X')
            with self.assertRaisesRegex(ValueError,'SHA-256 diverge'):
                verificar_binario(p,self.huella[nombre])

    def test_reproducción_desde_la_misma_referencia(self):
        destino,ev = self.raíz/'reproducción',self.raíz/'ev2'
        ejecutar(H1,V71,destino,ev)
        for carpeta in (destino,ev):
            a = self.primera if carpeta==destino else self.evidencia
            for p in carpeta.iterdir():
                self.assertEqual(p.read_bytes(),(a/p.name).read_bytes(),p.name)

    def test_segunda_aplicación_sobre_salida_regularizada(self):
        destino = self.raíz/'segunda-aplicación'
        salida = ejecutar(H1,V71,destino,self.raíz/'ev3',self.primera)
        self.assertEqual(salida['G modificadas'],[])
        for p in destino.iterdir():
            self.assertEqual(p.read_bytes(),(self.primera/p.name).read_bytes(),p.name)
