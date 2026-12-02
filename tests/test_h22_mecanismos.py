from copy import deepcopy
from datetime import datetime
from decimal import Decimal
from unittest import TestCase

from hito2.mecanismos import Respuesta, resolver, serial
from hito2.plan_mecanismos import cláusulas_texto, construir
from hito2.base_mecanismos import celda_estable, verificar_plan

BARRA = 'Recuperación con la disponibilidad de la barra'
GENERACIÓN = 'Generación Local'
TRASPASO = 'Traspaso de Carga'
ORIGEN = 'Generación Local Distribuidora'


def d(h, m=0, dia=25):
    return datetime(2025,2,dia,h,m)


def registro(**extras):
    return {'U':serial(d(15,16)),'V':serial(d(23,31)),'W':serial(d(20,25)),
            'I':'RE','E':'SANTA OLGA','D':'101','G':'2','H':'1','B':'EAF','C':0,
            'AM':None,'AN':None,'CLAVE':'B01230002451',**extras}


def fuente(v=None,w=None,x=None,y=None,z=None,dp=None):
    return Respuesta('sintética', (v,w,x,y,z), dp)


class SemánticaME(TestCase):
    def test_normalizacion_completa_y_prioridad(self):
        r=registro()
        self.assertEqual(resolver(r,fuente(w=BARRA,y='Se corrige horario a las 23:31.')).regla,'M04a')
        self.assertEqual(resolver(r,fuente(w=BARRA,y='Horario de recuperación Alim. Santa Olga 23:50 horas')).regla,'M04b')
        self.assertEqual(resolver(r,fuente(v=serial(d(23,31)),w=BARRA,
            y='Se corrige horario a las 23:31.')).regla,'M03')
        self.assertEqual(resolver(r,fuente(w=BARRA,y='Horario de recuperación Alim. Otro Sector 23:50 horas')).curso,'Manual')

    def test_negaciones_retractaciones_y_fecha_de_otro_episodio(self):
        for texto in ('No se corrige horario a las 23:31.',
                      'Se corrige horario a las 23:31. Se descarta esa hora.',
                      'Se corrige horario a las 23:31 del 26 de febrero de 2025.',
                      'El 26-02-2025 se corrige horario a las 23:31.',
                      'Se corrige horario a las 23:31 del 26-02.',
                      'Se corrige horario tentativamente a las 23:31.'):
            with self.subTest(texto=texto):
                self.assertEqual(resolver(registro(),fuente(w=BARRA,y=texto)).curso,'Manual')

    def test_correccion_estructurada_conversacion_horaria(self):
        r=registro(V=serial(d(0,52,26)))
        f=fuente(v=serial(d(1,4,26)),w=BARRA,y='La fecha y hora de normalización de consumo fue a las 01:04')
        self.assertEqual(resolver(r,f).regla,'M03')
        f=fuente(w=BARRA,y='La fecha y hora de normalización de consumo fue a las 01:04')
        self.assertEqual(resolver(r,f).curso,'Manual')
        f=fuente(v=serial(d(1,4,27)),w=BARRA)
        self.assertEqual(resolver(r,f).curso,'Manual')

    def test_m05_explicacion_tres_minutos(self):
        r=registro(W=serial(d(23,28)))
        f=fuente(w=BARRA,x='No Aplica',y='Recuperación se realiza conforme a disponibilidad de barra. Tiempo diferencia menor a 3 minutos por impactación tras confirmación.')
        self.assertEqual(resolver(r,f).regla,'M05')
        self.assertEqual(resolver(r,fuente(w=BARRA,x='No Aplica',y='NO',z='NO')).regla,'M05')
        self.assertEqual(resolver(r,fuente(w=BARRA,y='Se ratifica la normalización informada a las 23:28')).curso,'Manual')

    def test_mecanismo_negado_y_origen(self):
        for literal in ('Generador inoperativo','Generador nunca operó','Operación pendiente',
                        'Exclusivo para otro consumo','El generador no operó durante la interrupción'):
            with self.subTest(literal=literal):
                rule=resolver(registro(),fuente(w=GENERACIÓN,x=ORIGEN,z=literal))
                self.assertEqual(rule.curso,'Manual')
                self.assertFalse(rule.respaldo)
        self.assertEqual(resolver(registro(I='ld'),fuente(w=GENERACIÓN)).curso,'Insuficiente')
        self.assertEqual(resolver(registro(I='Desconocido'),fuente(w=GENERACIÓN)).curso,'Manual')
        self.assertEqual(resolver(registro(I='LD'),fuente(w=GENERACIÓN,x='Generación Local Tercero')).curso,'Manual')

    def test_m02_y_m07_conservan_dependencia_respaldo(self):
        donante='Traspaso completo desde el alimentador donante X para la totalidad del consumo'
        rule=resolver(registro(),fuente(w=TRASPASO,y='Se ejecutó traspaso de carga',z=donante))
        self.assertEqual(rule.regla,'M02')
        self.assertIn(donante,rule.respaldo)
        for texto in ('Operó generación local. La fecha y hora de disponibilidad de barra fue a las 22:39.',
                      'La fecha y hora de disponibilidad de barra fue a las 22:39. Operó generación local.'):
            r=resolver(registro(I='LD'),fuente(w=GENERACIÓN,x=ORIGEN,y=texto))
            self.assertEqual(r.regla,'M07')
            self.assertFalse(r.respaldo)
        r=resolver(registro(AN='Respaldo vigente'),fuente(w=TRASPASO,y='Se ejecutó traspaso de carga',z=donante))
        self.assertEqual(r.regla,'M02')
        self.assertTrue(r.reserva_respaldo)
        self.assertFalse(r.respaldo)

    def test_m06_no_modifica_disponibilidad(self):
        p=fuente(v=serial(d(23,50)),w=BARRA,dp=serial(d(23,44)))
        rule=resolver(registro(),p)
        self.assertEqual(rule.regla,'M06')
        self.assertEqual(rule.disponibilidad_alegada,d(23,44))
        p=fuente(v=serial(d(23,40)),w=BARRA,dp=serial(d(23,44)))
        self.assertEqual(resolver(registro(),p).curso,'Manual')

    def test_tipos_falsos_y_cero_material(self):
        for valor in (0,Decimal('0.0'),False,[],{},'-','=A1'):
            with self.subTest(valor=valor):
                r=registro(W=serial(d(23,31)),AN=valor)
                self.assertNotEqual(resolver(r,fuente(w=BARRA)).regla,'M09')
                r=registro(AN=valor)
                self.assertFalse(resolver(r,fuente(w=TRASPASO,z='Donante identificado')).respaldo)
        self.assertFalse(celda_estable(False,Decimal(0)))


def decisión(c25,r,regla):
    return {'C25':c25,'CLAVE':r['CLAVE'],'bloque':c25,'ID consulta':c25,'IDs ME':['ME-0011'],
            'preparación':'Preparada' if regla else 'Manual','reservas':[],'emitido':[r['AM']],
            'huella fuentes':'hechos comprobados',
            'dictamen':{'regla':'M05' if regla else '', 'curso':'Automático' if regla else 'Manual',
                        'motivo':'Fuente comprobada', 'normalizacion':r['V'] if regla else None,
                        'mecanismo':'','respaldo':'','reserva_respaldo':'','disponibilidad_alegada':None}}


class ComposiciónME(TestCase):
    def test_alcance_parcial_protege_pendiente_y_contexto(self):
        pendiente='Empresa Distribuidora no se pronuncia respecto al mecanismo: asociado al bloque 25-02-2025 20:25.'
        histórico='Generación local: asociado al bloque 25-02-2025 19:32.'
        original=f'Comentario CEN: 1- {pendiente} 2- {histórico}'
        self.assertEqual(cláusulas_texto(original),(pendiente,histórico))
        a=registro(AM=original)
        b=registro(AM=original,I='LD')
        c=registro(AM=original,W=serial(d(19,32)))
        qs=[decisión('A',a,True),decisión('B',b,False)]
        rs={'C':c,'B':b,'A':a}
        plan,cmp=construir(rs,deepcopy(qs))
        texto=cmp[a['CLAVE']]['texto']
        self.assertIn('Generación local',texto)
        self.assertIn('(B)',texto)
        self.assertIn(('A','W'),plan)
        self.assertNotIn(('B','W'),plan)
        self.assertNotIn(('C','W'),plan)
        self.assertIn(('C','AM'),plan)
        self.assertIn(('A','W'),plan['C','AM']['dependencias'])
        verificar_plan(plan,cmp,qs)
        self.assertEqual((plan,cmp),construir(dict(reversed(list(rs.items()))),list(reversed(deepcopy(qs)))))
        self.assertEqual((plan,cmp),construir(rs,deepcopy(qs+qs)))

    def test_rechazar_texto_fisico_que_no_corresponde_a_su_composicion(self):
        r=registro(AM='Comentario CEN: no se pronuncia respecto al mecanismo')
        qs=[decisión('A',r,True)]
        plan,cmp=construir({'A':r},qs)
        plan['A','AM']['posterior']='Texto no acreditado'
        with self.assertRaises(ValueError):
            verificar_plan(plan,cmp,qs)
