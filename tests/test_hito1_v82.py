"""Aceptación integrada con copias lógicas y datos reales en universos separados."""
from collections import Counter
from copy import deepcopy
import json
from os import environ
from pathlib import Path
from unittest import SkipTest, TestCase

from openpyxl import load_workbook

import test_hito1_v81 as anterior
from hito1.canon_v82 import CONSERVADOS_82, validar_delta
from hito1.canon_v8 import integrar
from hito1.comunas_v5 import diagnosticar_comunas, homologar
from hito1.diagnostico import AUTO, MANUAL, diagnosticar_fila, normalizar
from hito1.mecanismos_v5 import propuesta_respuesta
from hito1.motor_v6 import archivo_sha
from hito1.negocio_v8 import Trabajo, localizador
from hito1.reglas_v2 import mecanismos as precursor_me
from hito1.reportes import CONSOLIDADO, DEFINICIONES, REPORTE, matriz


class CierreV82(TestCase):
    minimo=anterior.CierreV81.minimo
    ensayar_al=anterior.CierreV81.ensayar_al

    @classmethod
    def setUpClass(cls):
        if not environ.get('HITO1_V82_EVIDENCIA'):
            raise SkipTest('Indicar V8.2, el corte histórico y las evidencias independientes')
        anterior.CierreV81.setUpClass.__func__(cls)
        cls.v82e=Path(environ['HITO1_V82_EVIDENCIA'])
        cls.v82=cls.leer(cls.v82e/'diagnostico-vigente.json')
        cls.salida=Path(environ['HITO1_V82_RESULTADOS'])
        cls.independiente=Path(environ['HITO1_V82_AUDITORIA'])

    @classmethod
    def tearDownClass(cls):
        (cls.v82e/'pruebas-negocio-v82.json').write_text(json.dumps(cls.ejecutados,ensure_ascii=False,
            default=str,indent=2)+'\n')

    @staticmethod
    def leer(ruta):
        return json.loads(ruta.read_text())

    def test_al_negacion_y_eventos_con_controles_positivos(self):
        negativos={'AL-A encargo','AL-B encargo','AL-B variante consumo sin suministro',
            'AL-B negación limitada al alimentador directo','AL-A episodio actual contrastado con otro'}
        regresiones={'AL-B negación limitada al alimentador directo','AL-A episodio actual contrastado con otro'}
        resultados=[]
        for x in self.leer(self.independiente/'al_contrapruebas_independientes.json')['casos']:
            nombre=x['test']
            q=x['ID consulta plantilla']
            if not x['mutaciones'] and not nombre.startswith('Control real'):
                continue
            mut=next(iter(x['mutaciones']),{})
            valor=mut.get('literal_sintetico')
            idx=20 if isinstance(valor,float) else 22
            with self.subTest(nombre=nombre):
                v81=self.ensayar_al(q,valor,indice=idx)
                v82=self.ensayar_al(q,valor,indice=idx,integral=True)
                esperado=MANUAL if nombre in negativos or idx==20 else AUTO
                self.assertEqual(v82['clase'],esperado)
                self.assertEqual(v81['precursor'],v82['precursor'])
                if nombre in regresiones:
                    self.assertEqual(v81['clase'],AUTO)
                    self.assertIsNone(v82['preparación acreditable'])
                    self.assertFalse(v82['propuestas'])
                    self.assertEqual(v82['reserva']['estado'],'Bloqueada')
                    if q.endswith('040-05'):
                        self.assertEqual(v82['tratamiento DXI'],'Mixto')
                        plan,=v82['plan compartido']
                        self.assertIn('C5 ID26705',plan['componentes protegidos'])
                        self.assertEqual(plan['componentes retirables'],['C6 ID26706','C7 ID26707'])
                    else:
                        self.assertEqual(v82['tratamiento DXI'],MANUAL)
                        evidencia=v82['reserva']['alcance'][0]
                        self.assertEqual(evidencia['horas narrativas'],['2025-02-25 21:40:00'])
                        self.assertEqual([a['horas'] for a in evidencia['referencias narrativas']],[['21:40'],['21:50']])
                resultados.append({'caso':nombre,'entrada':mut,'esperado':esperado,'V8.1':v81,'V8.2':v82})
        for cuenta,texto in [('AL-012-01',''),('AL-012-01','NO APLICA')]:
            actual=self.ensayar_al(cuenta,texto,integral=True)
            self.assertEqual(actual['clase'],AUTO)
        for q,fila in [('AL-012-01',self.bd['C25-7405']),
                      ('AL-040-05',{**self.bd['C25-7387'],'D':self.bd['C25-7387']['D']+4})]:
            actual=self.ensayar_al(q,alterar_bd=lambda bd:bd.update({'C25-SINTETICO':fila}),integral=True)
            self.assertEqual(actual['clase'],MANUAL)
            self.assertIsNone(actual['preparación acreditable'])
        self.ejecutados['H1-V81-01 y 02']=resultados

    def ensayar_co(self,x,integral):
        c=self.minimo(x['semilla'])
        q,r=c['consultas'][0],c['respuesta literal y excepciones'][0]
        self.fuente.confirmar(r)
        col=next(i for i,a in enumerate(r['Datos alineados']) if a[0]=='Comentario Distribuidora')
        r['Datos alineados'][col][2:4]=[x['comentario'],None]
        qid,dxi=q['DXQ'],q['DXI']
        basal=diagnosticar_fila('G1','2',{10:x['listado'],11:x['comentario']}.get,lambda i:i in (10,11),{},set())
        previo={**q,'Respuesta':basal[0]}
        puentes=[{**p,'materializado':p['materializado'] in (True,'True')} for p in c['vínculos']]
        catalogo={i:[None]*54+[co.upper()] for i,co in enumerate(sorted(self.comunas))}
        unidad={dxi:{'eje':'2','subtipo':'G1a','empresa':'Enel Distribución',
                     'clave_natural_al_corte':json.dumps(['93','674','653','28268','CAMILA'])}}
        c['comunas']=diagnosticar_comunas(unidad,{qid:{'id_inconsistencia_confirmada':dxi,
            'clave_consulta_al_corte':'[]'}},{qid:previo},{qid:[r]},puentes,catalogo,{dxi:'CO-338',qid:'CO-338-01'})
        q['Respuesta']=previo['Respuesta']
        if x['esperado']=='destino':
            c['respuesta literal y excepciones'].append({**deepcopy(r),'Registro':'SINTÉTICO-REPETIDO'})
        t=Trabajo(c,{},anterior.FuenteSintetica(self.fuente,{localizador(r):(col,x['comentario'])}),lectura_integral=integral)
        co,_,_=integrar(t,self.comunas,{}, {})
        return {'precursor':basal[0],'clase':q['Respuesta'],'preparación':t.preparacion.get(qid),
                'reserva':t.reservas_contenido.get(qid),'DXI':t.casos[dxi]['Tratamiento'],
                'tarea':t.casos[dxi]['Consulta realizada'],'traza':c['comunas']['trazas G1'][0],
                'propuestas':co['planes metodológicos G1'],
                'clases para reporte':[r['Clase'] for r in c['respuestas para reportes']]}

    def test_co_comentario_completo_y_reserva_de_destino(self):
        casos=self.leer(self.independiente/'co_contrapruebas_independientes.json')
        positivo=casos[-1]
        casos.append({**positivo,'caso':'CO-segunda-afirmacion-material',
            'comentario':positivo['comentario']+' El alimentador no pertenece a la distribuidora.','esperado':'manual'})
        casos.append({**positivo,'caso':'CO-nota-en-otra-linea',
            'comentario':positivo['comentario'].replace('. Se adjunta','.\nSe adjunta')})
        casos.append({**positivo,'caso':'CO-cambio-de-linea-en-adicion',
            'comentario':positivo['comentario'].replace(' a LO BARNECHEA. ', ' a\nLO BARNECHEA\n')})
        r=[]
        for x in casos:
            with self.subTest(caso=x['caso']):
                a,b=(self.ensayar_co(x,integral) for integral in (False,True))
                self.assertEqual(a['precursor'],b['precursor'])
                if x['esperado']=='manual':
                    self.assertEqual((b['clase'],b['DXI'],b['preparación']),(MANUAL,MANUAL,None))
                    self.assertFalse(b['traza']['H'])
                    self.assertFalse(b['propuestas'])
                    self.assertIn(MANUAL,b['clases para reporte'])
                    motivo=b['reserva']['motivo y tarea']
                    self.assertIn(motivo,b['tarea'])
                elif x['esperado']=='destino':
                    self.assertEqual((b['clase'],b['preparación']['estado']),(AUTO,'Bloqueada'))
                    self.assertIsNone(b['reserva'])
                else:
                    self.assertEqual((b['clase'],b['preparación']['estado']),(AUTO,anterior.ACREDITADA))
                    self.assertEqual(b['traza']['H'],['lo barnechea','vitacura'])
                if x['caso'] in ('CO-A-oracion-complementaria','CO-C-oracion-complementaria'):
                    self.assertEqual(a['clase'],AUTO)
                if x['caso']=='CO-positivo-dos-oraciones':
                    self.assertEqual(a['clase'],MANUAL)
                r.append({'caso':x['caso'],'entrada sintética':x['comentario'],'esperado':x['esperado'],
                          'V8.1':a,'V8.2':b})
        self.ejecutados['H1-V81-03']=r

    def ensayar_me(self,x,integral):
        c=self.minimo(x['semilla'])
        q,r=c['consultas'][0],c['respuesta literal y excepciones'][0]
        self.fuente.confirmar(r)
        for i,v in ((23,x['comentario']),(24,None)):
            r['Datos alineados'][i][2:4]=[v,None]
        valores={i:a[2] for i,a in enumerate(r['Datos alineados'],1)}
        precarga={i:a[1] for i,a in enumerate(r['Datos alineados'],1)}
        cat={22:{normalizar(valores[22])},23:{'no aplica','generacion local distribuidora',
             'generacion local cliente libre','generacion local tercero'}}
        alertas=set()
        p=precursor_me(valores.get,precarga.get,lambda i:valores.get(i)!=precarga.get(i),cat,alertas,localizador(r))
        r.update({'Propuesta A3':p,'Alertas':sorted(alertas),'Clase':p['clase'],'Regla':p['regla'],'Acción':p['acción']})
        plan=deepcopy(next(z for z in self.v7['planes por consulta'] if z['DXQ']==q['DXQ']))
        b=self.bd[plan['alcances candidatos'][0]]
        estado=[None]*73
        for i,k in [(34,'U'),(35,'V'),(36,'W'),(54,'Z'),(67,'AM'),(68,'AN')]:
            estado[i]=b[k]
        pp=propuesta_respuesta(r,estado)
        plan.update({'propuesta':pp,'clasificación':pp['clase'],'reglas':[pp['regla']],'cambios autorizables':{}})
        q['Respuesta']=pp['clase']
        q['Reglas']=[pp['regla']]
        c['planes por consulta']=[plan]
        t=Trabajo(c,self.bd,anterior.FuenteSintetica(self.fuente,{localizador(r):(23,x['comentario'])}),
                  lectura_integral=integral)
        _,me,_=integrar(t,self.comunas,{}, {})
        return {'precursor v2':p['clase'],'precursor v5':pp['clase'],'clase':q['Respuesta'],'plan':plan['propuesta'],
                'cambios':plan['cambios autorizables'],'tarea':t.casos[q['padres'][0]]['Alcance'],
                'preparación':t.preparacion.get(q['DXQ']),'expedientes':me['expedientes de disponibilidad'],
                'reservas':me['reservas de disponibilidad'],'acciones':c['acciones']}

    def test_me_negaciones_retractaciones_fechas_y_confirmaciones(self):
        casos=self.leer(self.independiente/'me_contrapruebas_independientes.json')
        positivo=casos[0]
        casos.extend(({**positivo,'caso':'ME-palabras-episodio-vigente',
                       'comentario':positivo['comentario']+' del 25 de febrero de 2025.'},
                      {**positivo,'caso':'ME-palabras-incompleta','alegada_esperada':None,
                       'comentario':positivo['comentario']+' del 25 de febrero.'}))
        casos.append({**positivo,'caso':'ME-negacion-ajena-misma-oracion',
                      'comentario':'No hubo cambios previos, '+positivo['comentario']})
        r=[]
        for x in casos:
            with self.subTest(caso=x['caso']):
                a,b=(self.ensayar_me(x,integral) for integral in (False,True))
                self.assertEqual(a['plan'].get('Disponibilidad informada'),x['alegada_obtenida'])
                self.assertEqual(b['plan'].get('Disponibilidad informada'),x['alegada_esperada'])
                self.assertEqual(b['clase'],MANUAL)
                self.assertFalse(b['cambios'] or b['acciones'] or b['preparación'])
                if x['alegada_esperada'] is None:
                    self.assertFalse(b['expedientes'])
                    self.assertTrue(b['reservas'])
                    self.assertEqual(b['plan']['regla'],'ME-V8.2-DISP')
                    self.assertIn('20:25',b['plan']['Disponibilidad citada V8.2']['hora citada'])
                    self.assertIn('Conciliar',b['tarea'])
                else:
                    self.assertEqual(len(b['expedientes']),1)
                if x['caso'] in ('ME-fecha-en-palabras','ME-fecha-numerica-otro-dia'):
                    self.assertEqual(b['plan']['Disponibilidad citada V8.2']['instante declarado'],'2025-02-26 20:25:00')
                r.append({'caso':x['caso'],'entrada':x['comentario'],'esperado':x['alegada_esperada'],'V8.1':a,'V8.2':b})
        self.ejecutados['H1-V81-04 y 05']=r

    def test_ingesta_real_delta_comunas_ids_y_consolidado(self):
        c=self.v82
        nuevo=c['transiciones V8.1–V8.2']
        validar_delta(self.v81,c,nuevo)
        self.assertEqual({x['ID consulta']:(x['H'],x['C25 contexto']) for x in nuevo},{
            'CO-317-01':(['arica'],['C25-6808']),
            'CO-834-01':(['algarrobo'],['C25-4576']),
            'CO-835-01':(['algarrobo','casablanca'],['C25-4577','C25-4578'])})
        self.assertEqual(len(c['nuevas fuentes V8.2']),4)
        for x in nuevo:
            self.assertEqual(x['V8.2']['clase'],AUTO)
            self.assertEqual(x['V8.2']['preparación'],anterior.ACREDITADA)
            self.assertEqual(x['V8.2']['recepción'],'Acreditada')
            self.assertEqual(x['H'],x['C'])
            self.assertTrue(x['DXR'].startswith('DXR-'))
            self.assertTrue(all(p['después']=='NO APLICA' and not p['aplicada'] for p in x['plan']['cláusulas preparadas']))
        chaca=next(x for x in nuevo if x['ID consulta']=='CO-317-01')
        self.assertIn('52E5',chaca['comentario literal'])
        self.assertIn('23155',chaca['comentario literal'])
        self.assertEqual(self.bd['C25-6808']['D'],23155)
        w=load_workbook(self.salida/CONSOLIDADO,read_only=True)
        try:
            hoja=w['Comunas sin registro previo']
            celdas={f[13]:f[10:12] for f in hoja.values if len(f)>13 and f[13]}
            for r in nuevo:
                self.assertEqual(celdas[r['ID consulta']],(r['listado literal'],r['comentario literal']))
        finally:
            w.close()
        for literal in ('Algarrobo - Casablanca ','Algarrobo; Casablanca','Algarrobo y Casablanca'):
            self.assertEqual(homologar(literal,self.comunas,guion=True),(('algarrobo','casablanca'),()))
        self.assertTrue(homologar('Algarrobo - inexistente',self.comunas,guion=True)[1])
        self.assertEqual(homologar('Nombre - compuesto',{'nombre compuesto','nombre','compuesto'},guion=True),
                         (('nombre compuesto',),()))
        self.ejecutados['H1-V81-06 y 07']=nuevo

    def test_reportes_control_positivo_y_productos_conservados(self):
        c=self.v82
        v81=self.v81
        self.assertEqual(c['mecanismos V8'],v81['mecanismos V8'])
        self.assertEqual(c['alimentadores V8'],v81['alimentadores V8'])
        self.assertEqual(c['comunas V8']['censo G1'],v81['comunas V8']['censo G1'])
        self.assertEqual(len(c['comunas']['diferencias']),68)
        self.assertEqual(len(c['comunas V8']['planes metodológicos G1']),50)
        self.assertEqual(Counter(p['estado'] for p in c['preparación potencial por DXQ']),
                         {anterior.ACREDITADA:1942,'Bloqueada':18})
        a=matriz(v81['consultas'],v81['respuestas para reportes'])
        b=matriz(c['consultas'],c['respuestas para reportes'])
        self.assertEqual([i for i,(x,y) in enumerate(zip(a,b),1) if x!=y],[1,2,3,4])
        self.assertEqual(b[1][-1][1:4],(2378,2372,6))
        self.assertEqual(b[2][-1][1:5],(2372,1960,409,3))
        for n in CONSERVADOS_82:
            self.assertEqual(archivo_sha(self.salida/n),archivo_sha(self.productos/n))
        w=load_workbook(self.salida/REPORTE,read_only=True,data_only=True)
        try:
            for i,((_,cols),esperadas) in enumerate(zip(DEFINICIONES,b),1):
                filas=list(w[f'R{i}'].values)
                self.assertEqual(filas[3],cols)
                self.assertEqual(len(filas[4:]),len(esperadas))
                for real,esp in zip(filas[4:],esperadas):
                    for x,y in zip(real,esp):
                        if isinstance(y,float): self.assertAlmostEqual(x,y)
                        else: self.assertEqual(x,y)
        finally:
            w.close()
        self.ejecutados['regresión real']={'R1–R6':'Coinciden con canon','diferencias G1':68,
            'promociones AL':5,'interpretaciones CO históricas':47,'expedientes Manual ME':43,'liberaciones ME':11}
