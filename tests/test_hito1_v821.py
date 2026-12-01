"""Regresiones de significado y cierre del corte V8.2.1."""
from collections import Counter
import json
from os import environ
from pathlib import Path
from unittest import SkipTest, TestCase

from openpyxl import load_workbook

import test_hito1_v82 as anterior
from hito1.diagnostico import AUTO, MANUAL, PENDIENTE
from hito1.gestion_v3 import MAESTRO
from hito1.gestion_v821 import PADRES, verificar_navegacion
from hito1.reportes import CONSOLIDADO, DEFINICIONES, REPORTE, matriz


class CierreV821(TestCase):
    minimo=anterior.CierreV82.minimo
    ensayar_al=anterior.CierreV82.ensayar_al
    ensayar_co=anterior.CierreV82.ensayar_co
    ensayar_me=anterior.CierreV82.ensayar_me
    leer=staticmethod(anterior.CierreV82.leer)

    @classmethod
    def setUpClass(cls):
        if not environ.get('HITO1_V821_EVIDENCIA'):
            raise SkipTest('Indicar la evidencia y los productos de cierre V8.2.1')
        anterior.CierreV82.setUpClass.__func__(cls)
        cls.evc=Path(environ['HITO1_V821_EVIDENCIA'])
        cls.productos_cierre=Path(environ['HITO1_V821_RESULTADOS'])
        cls.c=cls.leer(cls.evc/'diagnostico-vigente.json')

    @classmethod
    def tearDownClass(cls):
        (cls.evc/'pruebas-cierre-v821.json').write_text(json.dumps(cls.ejecutados,ensure_ascii=False,indent=2,default=str)+'\n')

    def test_al_negacion_y_afirmacion_independiente(self):
        base='No existe alimentador directo asociado al paño C5 ID26705{c} abastece un subalimentador con 20 clientes regulados afectados en este evento.'
        trazas=[]
        for union in (', pero sí',' y sí',', sin embargo',' y además'):
            texto=base.format(c=union)
            r=self.ensayar_al('AL-040-05',texto,integral=True)
            self.assertEqual(r['clase'],MANUAL)
            self.assertIsNone(r['preparación acreditable'])
            self.assertFalse(r['propuestas'])
            self.assertEqual(r['tratamiento DXI'],'Mixto')
            self.assertEqual(r['plan compartido'][0]['componentes retirables'],['C6 ID26706','C7 ID26707'])
            self.assertIn('C5 ID26705',r['plan compartido'][0]['componentes protegidos'])
            trazas.append({'entrada':texto,'resultado':r})
        for texto in ('No hubo clientes afectados en el paño C5 ID26705.',
                      base.format(c=' y sí').replace('C5 ID26705','C4 ID26704'),
                      'En el evento del 26/02/2025 hubo 20 clientes afectados en el paño C5 ID26705.',
                      ''):
            r=self.ensayar_al('AL-040-05',texto,integral=True)
            self.assertEqual(r['clase'],AUTO)
            self.assertTrue(r['preparación acreditable'])
            trazas.append({'control':texto,'resultado':r})
        self.ejecutados['AL']=trazas

    def test_co_negacion_habitual_propaga_reserva(self):
        trazas=[]
        for texto in ('VITACURA no pertenece al listado habitual.',
                      'VITACURA no se abastece habitualmente desde este alimentador.',
                      'Normalmente no se suministra energía a VITACURA desde este alimentador.'):
            r=self.ensayar_co({'semilla':'CO-338-01','listado':'VITACURA','comentario':texto,'esperado':'manual'},True)
            self.assertEqual((r['precursor'],r['clase'],r['DXI']),(AUTO,MANUAL,MANUAL))
            self.assertFalse(r['traza']['H'] or r['preparación'] or r['propuestas'])
            self.assertIn('habitual',r['tarea'])
            self.assertIn(MANUAL,r['clases para reporte'])
            self.assertEqual(r['reserva']['estado'],'Bloqueada')
            trazas.append({'entrada':texto,'resultado':r})
        for texto,h in [('Se adjunta respaldo.',['vitacura']),
            ('Además de la comuna afectada al momento de la falla, en topología basal se afecta también a LO BARNECHEA. Se adjunta respaldo.',
             ['lo barnechea','vitacura'])]:
            r=self.ensayar_co({'semilla':'CO-338-01','listado':'VITACURA','comentario':texto,'esperado':'auto'},True)
            self.assertEqual(r['clase'],AUTO)
            self.assertEqual(r['traza']['H'],h)
            self.assertEqual(r['preparación']['estado'],'Acreditada en diagnóstico')
            trazas.append({'control':texto,'resultado':r})
        self.ejecutados['CO']=trazas

    def test_me_fecha_polaridad_y_referente_en_expediente(self):
        esperado={'ME-82-FECHA-ANTERIOR':None,'ME-82-NEGACION-EXISTIO':None,
                  'ME-82-RECTIFICACION-AJENA':'2025-02-25 20:25:00',
                  'CONTROL-FECHA-POSTERIOR':None,'CONTROL-NO-HUBO':None,'CONTROL-RETRACTACION-MISMA-HORA':None}
        entradas=self.leer(self.evc/'antes-me.json')
        trazas=[]
        for x in entradas:
            nombre=x['caso']
            texto=x['obtenido']['literal']
            r=self.ensayar_me({'semilla':'ME-0440-01','comentario':texto},True)
            self.assertEqual(r['plan'].get('Disponibilidad informada'),esperado[nombre])
            self.assertEqual(r['clase'],MANUAL)
            self.assertFalse(r['acciones'] or r['preparación'] or r['cambios'])
            self.assertIn('Conciliar',r['tarea'])
            if esperado[nombre] is None:
                evidencia=r['plan']['Disponibilidad citada V8.2']
                self.assertEqual(evidencia['hora citada'],'20:25')
                if 'FECHA' in nombre:
                    self.assertEqual(evidencia['instante declarado'],'2025-02-26 20:25:00')
                elif 'NEGACION' in nombre or 'HUBO' in nombre:
                    self.assertEqual(evidencia['polaridad'],'Negada')
                else:
                    self.assertEqual(evidencia['polaridad'],'Retractada')
            else:
                self.assertEqual(len(r['expedientes']),1)
                self.assertFalse(r['reservas'])
            trazas.append({'caso':nombre,'entrada':texto,'resultado':r})
        self.ejecutados['ME']=trazas

    def test_canon_subindices_navegacion_y_seis_reportes(self):
        ref=self.v82
        self.assertEqual({k:k1 for k,k1 in self.c.items()
            if k not in ('versión','referencia V8.2','subíndices de gestión AL')},
            {k:k1 for k,k1 in ref.items() if k!='versión'})
        ambitos=self.c['subíndices de gestión AL']
        ids={x['DXQ']:x for x in self.c['consultas']}
        casos={r['ID común']:r for r in self.c['casos']}
        esperados={q for i in PADRES for q in casos[i]['DXQ']}
        self.assertEqual({x['DXQ'] for x in ambitos},esperados)
        self.assertEqual(len(ambitos),22)
        self.assertEqual(len({x['Subíndice'] for x in ambitos}),14)
        self.assertEqual(Counter(x['Clasificación'] for x in ambitos),{AUTO:12,MANUAL:9,PENDIENTE:1})
        for x in ambitos:
            self.assertEqual(ids[x['DXQ']]['Respuesta'],x['Clasificación'])
            if x['Clasificación']==AUTO:
                self.assertEqual(x['Preparación'],'Acreditada en diagnóstico')
        pendiente,=[x for x in ambitos if x['Clasificación']==PENDIENTE]
        self.assertEqual((pendiente['ID consulta'],pendiente['Subíndice']),('AL-040-03','AL-040-M'))
        self.assertEqual(Counter(x['Tratamiento'] for x in self.c['casos'] if x['Eje código']=='1')['Insuficiente'],2)
        nav=verificar_navegacion(self.productos_cierre/MAESTRO,self.productos_cierre/CONSOLIDADO,self.c)
        self.assertEqual((nav['enlaces de casos'],nav['enlaces de consultas auxiliares'],nav['enlaces a subíndices'],nav['about:blank']),
                        (2145,22,14,0))
        esperado=matriz(self.c['consultas'],self.c['respuestas para reportes'])
        r=load_workbook(self.productos_cierre/REPORTE,read_only=True,data_only=True)
        try:
            for i,((_,cols),filas) in enumerate(zip(DEFINICIONES,esperado),1):
                valores=list(r[f'R{i}'].values)
                self.assertEqual(valores[3],cols)
                self.assertEqual(len(valores[4:]),len(filas))
                for a,b in zip(valores[4:],filas):
                    for x,y in zip(a,b):
                        if isinstance(y,float): self.assertAlmostEqual(x,y)
                        else: self.assertEqual(x,y)
        finally:
            r.close()
        self.ejecutados['reconciliación']={'navegación':nav,'reportes':'R1–R6 conformes','subíndices':14,'DXQ':22}
