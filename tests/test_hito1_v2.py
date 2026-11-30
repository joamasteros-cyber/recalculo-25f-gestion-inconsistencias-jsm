from datetime import datetime
import unittest

from hito1.diagnostico import AUTO, INSUF, MANUAL
from hito1.operativos import condicion
from hito1.reglas_v2 import BARRA, LOCAL, TRASPASO, alimentadores, dato_formula, firma_accion, mecanismos


class TestReglasV2(unittest.TestCase):
    def mec(self, respuesta, cambios=(), ak='2025-02-25 19:00:00'):
        orig = {11: 'LD', 15: '2025-02-25 15:16:00', 16: '2025-02-25 22:00:00', 17: ak}
        v = {**orig, **respuesta}
        return mecanismos(v.get, orig.get, lambda i: i in respuesta or i in cambios,
                          {22: {BARRA, LOCAL, TRASPASO}, 23: {'generacion local distribuidora'}}, set(), 'libro!6')

    def test_igualacion_sin_maximo(self):
        for nota in ('No aplica', 'Diferencia en la notificación entre las partes',
                     "Diferencia menor a 10 minutos por digitación tras confirmación"):
            m = self.mec({22:BARRA, 24:nota})
            self.assertEqual((m['clase'], m['regla'], m['Anticipación minutos']), (AUTO, 'MEC-05', 180))
            self.assertEqual(m['propuesta'], datetime(2025, 2, 25, 22))

    def test_rectificacion_explicita_y_referencia_v3(self):
        for w in ('', BARRA):
            m = self.mec({21:'2025-02-25 22:01:00', 22:w, 24:'Actualizado en Anexo EAF V3'})
            self.assertEqual((m['clase'], m['regla']), (AUTO, 'MEC-03'))
        m = self.mec({22:BARRA, 24:'Horario de recuperación corresponde a las 22:00 horas'})
        self.assertEqual(m['regla'], 'MEC-04')
        m = self.mec({22:BARRA, 24:'Horario de recuperación corresponde a las 22:03 horas'})
        self.assertEqual((m['clase'], m['regla']), (MANUAL, 'MEC-11'))

    def test_precedencia_conflictos_y_respaldo(self):
        self.assertEqual(self.mec({22:LOCAL,24:'Se solicita modificar columna Q'}, ak='2025-02-25 21:59:00')['regla'], 'MEC-06')
        self.assertEqual(self.mec({22:BARRA,21:'2025-02-25 22:00:00',24:'Hubo recuperación parcial'})['regla'], 'MEC-07')
        self.assertEqual(self.mec({22:BARRA,24:'El horario corresponde al segundo evento'})['regla'], 'MEC-08')
        self.assertEqual(self.mec({22:LOCAL})['clase'], INSUF)
        self.assertEqual(self.mec({22:LOCAL,23:'Generación local distribuidora'})['regla'], 'MEC-01')
        self.assertEqual(self.mec({22:TRASPASO})['regla'], 'MEC-02')

    def test_equivalencia_de_acciones_y_no_solo_texto(self):
        a = self.mec({22:BARRA, 24:'No aplica'})
        b = self.mec({22:BARRA, 24:'Diferencia en la notificación entre las partes'})
        c = self.mec({22:LOCAL, 23:'Generación local distribuidora'})
        self.assertEqual(firma_accion(a), firma_accion(b))
        self.assertNotEqual(firma_accion(a), firma_accion(c))

    def test_formula_cache_y_aritmetica_acotada(self):
        hoja = {'columnas_fecha':set(), 'numéricos OOXML':{'B6':'2.36'}}
        self.assertEqual(dato_formula(hoja, 6, 1, '=7.88-5.52', lambda _: None), (2.36, 'Caché OOXML'))
        hoja['numéricos OOXML'] = {}
        self.assertEqual(dato_formula(hoja, 6, 1, '=A6*2', {0:3}.get)[0], 6)
        self.assertEqual(dato_formula(hoja, 6, 1, '=A7*2', {0:3}.get)[0], None)
        self.assertEqual(dato_formula(hoja, 6, 1, '=SUM(A6)', {0:3}.get)[0], None)

    def test_alimentadores_ausencia_stz_y_cierre(self):
        v = {4:'Alimentador no posee clientes regulados', 5:0, 6:'-', 9:'COMUNA A'}
        self.assertEqual(alimentadores('RE', v.get, v.__contains__, {}, set())[0], MANUAL)
        v[23] = 'No existe alimentador'
        self.assertEqual(alimentadores('RE', v.get, v.__contains__, {23:{'no existe alimentador'}}, set())[0], AUTO)
        real = {0:1,2:2,4:'X',5:2,6:'2025-02-25 15:16:00',8:'2025-02-25 18:00:00',9:'COLINA',
                10:'No aplica',18:'123',19:'ACME',24:'654'}
        self.assertEqual(alimentadores('LD', real.get, real.__contains__, {}, set(), True)[2], [])
        del real[24]
        self.assertEqual(alimentadores('LD', real.get, real.__contains__, {}, set(), True)[2], ['ID punto de suministro'])
        q = {'Eje':'Alimentadores','Respuesta':MANUAL,'Reglas':['ALI-01','ALI-03']}
        texto = condicion(q,[{'Afectación real':True}])
        self.assertIn('desapareció la inconsistencia del paño', texto)
        self.assertIn('respaldo válido', texto)


if __name__ == '__main__':
    unittest.main()
