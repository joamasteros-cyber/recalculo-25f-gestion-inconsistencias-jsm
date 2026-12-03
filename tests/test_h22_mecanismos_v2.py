from unittest import TestCase

from hito2.base_mecanismos import historial_celda, metadatos_me
from hito2.libros_mecanismos import explicar_v2
from hito2.plan_mecanismos_v2 import cotejar_cláusula


class AuditoríaMEV2(TestCase):
    def setUp(self):
        self.man={'C25':'C25-2408','CLAVE':'B06330002451','ID consulta':'ME-0431-01',
          'IDs ME':['ME-0431'],'consumo':'PAREDONES','distribuidora V2':'CGE','preparación':'Reservada',
          'reservas':['Conciliar el alcance LD.'],'vigente AM':'NO APLICA',
          'inicio':'2025-02-25 15:16:00','disponibilidad':'2025-02-25 23:17:00','normalización':'2025-02-25 23:00:00',
          'dictamen':{'regla':'M05','curso':'Automático','motivo':'Recuperación con barra',
                      'disponibilidad_alegada':None,'mecanismo':'','reserva_respaldo':''},
          'fuentes':[{'respuesta':{'valores':[None,'Recuperación con la disponibilidad de la barra',None,
                    'Se mantiene el horario declarado para este cliente.',None],'origen':'Consultas!A1'}}]}

    def test_réplica_preserva_manual_y_anterior(self):
        primero=historial_celda('AM','NO APLICA')
        r=metadatos_me([self.man],[{'anterior':primero}],True)
        self.assertEqual(r[:3],('M05 | T03 · Réplica contextual','Manual','APLICADO'))
        self.assertIn('"literal":"NO APLICA"',r[3])
        self.assertEqual(metadatos_me([],[{'anterior':primero}],True)[:3],
                         ('T03 · Réplica contextual','Automático','APLICADO'))

    def test_información_indispensable_y_sin_escritura(self):
        q={**self.man,'preparación':'Insuficiente'}
        self.assertEqual(metadatos_me([q],[])[:3],('M05','Insuficiente','NO APLICADO'))

    def test_generación_histórica_multicomuna_reservada(self):
        l={'alcance buscado':['A','B'],'portadores':['A','B'],'resueltos':[],'certificados':{},
           'reserva':'','literal':'Generación local: 25-02-2025 20:00.',
           'observación pendiente':False}
        r=cotejar_cláusula(l,'X',{'A':{'Z':'COMUNA 1'},'B':{'Z':'COMUNA 2'}},{},{})
        self.assertTrue(r['reserva'])
        self.assertEqual(r['literal'],l['literal'])
        self.assertEqual(r['alcance de resolución acreditado'],{})
        self.assertEqual(r['comunas candidatas'],['COMUNA 1','COMUNA 2'])

    def test_cobertura_multicomuna_confirmada_por_celda(self):
        l={'alcance buscado':['A','B'],'portadores':['C','B'],'resueltos':['A','B'],
           'certificados':{'A':['Q1'],'B':['Q2']},'reserva':'',
           'literal':'Falta un pronunciamiento.','observación pendiente':True}
        fuente={c:{'Z':c} for c in 'ABC'}
        w={(c,'W'):{'posterior':historial_celda('W','hora de prueba')} for c in 'AB'}
        decisiones={'A':[{'ID consulta':'Q1','preparación':'Preparada'}],
                    'B':[{'ID consulta':'Q2','preparación':'Preparada'}]}
        r=cotejar_cláusula(l,'X',fuente,w,decisiones)
        self.assertFalse(r['reserva'])
        self.assertEqual(set(r['alcance de resolución acreditado']),{'A','B'})
        self.assertNotIn('C',r['alcance de resolución acreditado'])

    def test_selector_y_relato_no_se_convierten_en_confirmación(self):
        q=self.man
        r,t=explicar_v2(q,{'tipo':'LD','comuna':'PAREDONES'},{},{},
                        {(q['C25'],'AM'):{'estado':'APLICADO'}})
        self.assertIn('Seleccionó',r)
        self.assertIn('Se mantiene el horario declarado',r)
        self.assertIn('Se conservan N',r)
        self.assertNotIn('Confirma',r)
        self.assertIn('Conciliar el alcance LD.',t)

    def test_quinchen_muestra_horas_y_conserva_W(self):
        q={**self.man,'ID consulta':'ME-1074-01','C25':'C25-1518','preparación':'Manual','reservas':[],
           'disponibilidad':'2025-02-25 20:53:00','normalización':'2025-02-25 20:26:00'}
        q['dictamen']={**q['dictamen'],'regla':'','curso':'Manual','disponibilidad_alegada':'2025-02-25 20:33:00'}
        q['fuentes']=[{'respuesta':{'valores':['2025-02-25 20:42:00',None,None,None,None],'origen':'Consultas!A1'}}]
        r,t=explicar_v2(q,{}, {},{}, {})
        self.assertTrue(all(h in r for h in ('20:53:00','20:26:00','20:42:00','20:33:00')))
        self.assertIn('anterior a D vigente',r)
        self.assertIn('registro de maniobras',t[0])
