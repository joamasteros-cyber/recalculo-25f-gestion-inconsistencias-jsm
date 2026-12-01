"""Aceptación del parche V8.1. Las contrapruebas nunca escriben archivos fuente."""
from collections import Counter
from copy import deepcopy
from datetime import datetime
import json
from os import environ
from pathlib import Path
from unittest import TestCase, SkipTest
from zipfile import ZipFile

from openpyxl import load_workbook

from hito1.alcance_al_v81 import componer_panos, destinos_parciales
from hito1.alimentadores_v8 import destino_nombre
from hito1.canon_v8 import integrar, proyeccion_destinos
from hito1.comunas_v5 import diagnosticar_comunas, norm_comuna
from hito1.diagnostico import AUTO, MANUAL, ORDEN, diagnosticar_fila, normalizar
from hito1.mecanismos_v8 import acreditar_cohorte, alegada, interpretar_disponibilidad
from hito1.motor_v6 import Libro, snapshot, BD, c25, archivo_sha
from hito1.negocio_v8 import Fuentes, Trabajo, literal, localizador, valor
from hito1.reglas_v2 import alimentadores as fila_al, firma_accion
from hito1.reportes import BASE, REPORTE, DEFINICIONES, matriz

BLOQUEADA = 'Bloqueada'
ACREDITADA = 'Acreditada en diagnóstico'
MACUL = ('AL-040-05','AL-040-06','AL-040-07')


class FechaYPolaridad(TestCase):
    def test_disponibilidad_respeta_negacion_y_fecha(self):
        inicio = datetime(2025,2,25,15,16)
        vigente = datetime(2025,2,25,23,31)
        base = 'Se confirma horario de disponibiidad de la barra a las 20:25 horas'
        self.assertEqual(alegada(base,inicio,vigente),datetime(2025,2,25,20,25))
        for texto in ('No se confirma horario de disponibiidad de la barra a las 20:25 horas',
                      'Se descarta la disponibiidad de la barra a las 20:25 horas'):
            x = interpretar_disponibilidad(texto,inicio,vigente)
            self.assertIsNone(x['alegada'])
            self.assertIn('negada o descartada',x['motivo'])
        x = interpretar_disponibilidad(base+' del 26-02-2025',inicio,vigente)
        self.assertIsNone(x['alegada'])
        self.assertEqual(x['instante declarado'],'2025-02-26 20:25:00')
        self.assertIn('episodio',x['motivo'])
        self.assertEqual(alegada('No hubo cambios previos. '+base+' del 25/02/2025',
                                inicio,vigente),datetime(2025,2,25,20,25))
        self.assertIsNone(alegada('Se confirma que no fue la disponibiidad de la barra a las 20:25 horas',
                                 inicio,vigente))


class FuenteSintetica:
    def __init__(self, fuente, cambios):
        self.fuente = fuente
        self.cambios = cambios

    def archivo(self, nombre):
        return self.fuente.archivo(nombre)

    def hoja(self, *args):
        return self.fuente.hoja(*args)

    def confirmar(self, r):
        k = localizador(r)
        if k in self.cambios:
            i, esperado = self.cambios[k]
            if literal(r,i) != esperado:
                raise ValueError(f'Copia sintética incoherente en {k}')
        else:
            self.fuente.confirmar(r)


class CierreV81(TestCase):
    @classmethod
    def setUpClass(cls):
        if not environ.get('HITO1_V81_EVIDENCIA'):
            raise SkipTest('Indicar evidencia, referencias V7 y V8, datos, motor y resultados V8.1')
        cls.e = Path(environ['HITO1_V81_EVIDENCIA'])
        cls.productos = Path(environ['HITO1_V81_RESULTADOS'])
        cls.archivos8 = Path(environ['HITO1_V81_V8'])
        with ZipFile(cls.archivos8/'06 Paquete técnico Hito 1 V8.zip') as z:
            cls.v8 = json.loads(z.read('canonico/diagnostico-vigente.json'))
        cls.v7 = json.loads(Path(environ['HITO1_V81_V7']).read_text())
        cls.v81 = json.loads((cls.e/'diagnostico-vigente.json').read_text())
        cls.fuente = Fuentes(environ['HITO1_V81_DATOS'])
        cls.auditoria = Path(environ['HITO1_V81_AUDITORIA'])
        cls.proyeccion = proyeccion_destinos(cls.productos/'02A BD Consolidado de trabajo.xlsx',
                                            cls.productos/BASE)
        with Libro(environ['HITO1_V81_MOTOR']) as libro:
            cls.bd = {c25(n):v for n,v in snapshot(libro,BD).items() if v.get('A')==2451}
            cat = snapshot(libro,'BDIT',{'Q','R','BU'})
        cls.palos = {x['Q']:destino_nombre(x['R']) for x in cat.values() if x.get('Q') and x.get('R')}
        cls.comunas = {norm_comuna(x['BU']) for x in cat.values() if x.get('BU')}
        cls.ejecutados = {}

    @classmethod
    def tearDownClass(cls):
        (cls.e/'pruebas-negocio-v81.json').write_text(json.dumps(cls.ejecutados,ensure_ascii=False,
            default=str,indent=2)+'\n')

    def minimo(self, prefijo):
        qs = [q for q in self.v7['consultas'] if q['ID consulta'].startswith(prefijo)]
        ids = {q['DXQ'] for q in qs}
        padres = {d for q in qs for d in q['padres']}
        c = {'consultas':qs, 'casos':[x for x in self.v7['casos'] if x['DXI'] in padres],
            'vínculos':[v for v in self.v7['vínculos'] if v.get('id_consulta') in ids],
            'respuesta literal y excepciones':[r for r in self.v7['respuesta literal y excepciones'] if r['DXQ'] in ids],
            'respuestas para reportes':[r for r in self.v7['respuestas para reportes'] if r['DXQ'] in ids],
            'preparación potencial por DXQ':[r for r in self.v7['preparación potencial por DXQ'] if r['DXQ'] in ids],
            'planes por consulta':[], 'réplicas AM':[], 'acciones':[],
            'comunas':{'trazas G1':[],'G1':[],'G2':[],'diferencias':[]}}
        if prefijo.startswith('CO'):
            for k in ('trazas G1','G1'):
                c['comunas'][k] = [r for r in self.v7['comunas'][k] if r['DXQ'] in ids]
        return deepcopy(c)

    def ensayar_al(self, qid, comentario=None, indice=22, alterar_bd=None, integral=False):
        c = self.minimo(qid[:-2])
        q = next(q for q in c['consultas'] if q['ID consulta']==qid)
        filas = [r for r in c['respuesta literal y excepciones'] if r['DXQ']==q['DXQ'] and r.get('Datos alineados')]
        cambios = {}
        if comentario is not None:
            r = next(r for r in filas if r['Tipo cliente']=='RE')
            self.fuente.confirmar(r)
            r['Datos alineados'][indice][2:4] = [comentario,None]
            cambios[localizador(r)] = (indice,comentario)
            j = 23
            catalogo = {j:{normalizar(valor(r,j))}} if valor(r,j) else {}
            alertas = set(r['Alertas'])
            salida = fila_al('RE',lambda i:valor(r,i),
                lambda i:r['Datos alineados'][i][1]!=r['Datos alineados'][i][2],catalogo,alertas)
            r['Clase'],r['Acción'],r['Brechas'],r['Afectación real'],r['Anticipación minutos'],r['Regla'] = salida
            r['Alertas'] = sorted(alertas)
            q['Alertas'] = sorted(set(q['Alertas'])|alertas)
        previo = {'clase oficial V7':q['Respuesta'],'cálculo desde filas':max(
            (r['Clase'] for r in filas), key=ORDEN.get),
            'filas':[{k:r[k] for k in ('Registro','Fila','Clase','Regla','Afectación real')} for r in filas]}
        bd = dict(self.bd)
        if alterar_bd:
            alterar_bd(bd)
        t = Trabajo(c,bd,FuenteSintetica(self.fuente,cambios),lectura_integral=integral)
        _,_,al = integrar(t,self.comunas,self.palos,self.proyeccion)
        caso = t.casos[q['padres'][0]]
        return {'precursor':previo,'clase':q['Respuesta'],'preparación acreditable':t.preparacion.get(q['DXQ']),
                'reserva':t.reservas_contenido.get(q['DXQ']),
                'propuestas':[x for x in al['propuestas AL'] if x['DXQ']==q['DXQ']],
                'tratamiento DXI':caso['Tratamiento'],'tarea DXI':caso['Consulta realizada'],
                'plan compartido':al['propuestas parciales compartidas']}

    def test_al_contrapruebas_reales_en_copia(self):
        entradas = json.loads((self.auditoria/'alimentadores/contrapruebas.json').read_text())
        escenarios = []
        for x in entradas[2:4]:
            actual = self.ensayar_al(x['ID consulta plantilla'],x['mutacion']['literal'])
            self.assertEqual(actual['clase'],x['esperado'])
            self.assertEqual(actual['precursor']['clase oficial V7'],MANUAL)
            self.assertEqual(actual['precursor']['filas'][0]['Clase'],x['precursores'][0]['clase_fila_v2'])
            self.assertIsNone(actual['preparación acreditable'])
            self.assertEqual(actual['reserva']['estado'],BLOQUEADA)
            self.assertEqual(actual['propuestas'],[])
            self.assertIn('Conciliar',actual['tarea DXI'])
            escenarios.append({'caso':x['ensayo'],'entrada sintética':x['mutacion'],
                               'esperado':x['esperado'],'V8 auditada':x['obtenido'],'V8.1':actual})
        a,b = escenarios
        self.assertEqual(a['V8.1']['tratamiento DXI'],MANUAL)
        horas = a['V8.1']['reserva']['alcance'][0]
        self.assertEqual(horas['normalización estructurada'],'2025-02-25 21:50:00')
        self.assertIn('2025-02-25 21:40:00',horas['horas narrativas'])
        self.assertEqual(horas['disponibilidad'],'2025-02-25 21:43:00')
        self.assertEqual(b['V8.1']['tratamiento DXI'],'Mixto')
        self.assertIn('C5 ID26705',b['V8.1']['plan compartido'][0]['componentes protegidos'])
        self.ejecutados['AL-A/B'] = escenarios

    def test_al_compatibilidad_y_destinos_de_control(self):
        compat = ('La reposición y normalización del 25/02/2025 se confirma a las 21:50 h.',
                  'Para clientes libres la normalización fue a las 21:40.',
                  'El 26/02/2025 ocurrió otro episodio; se normalizó a las 21:40.',
                  'No aplica')
        for texto in compat:
            with self.subTest(texto=texto):
                self.assertEqual(self.ensayar_al('AL-012-01',texto)['clase'],AUTO)
        variantes = (
            ('AL-012-01','Para C4 ID26319 la hora de restablecimiento fue 21:40 en vez de 21:50.'),
            ('AL-040-05','El mismo paño ID26705 tenía 20 consumos interrumpidos.'),
            ('AL-040-05','En el evento del 25/02/2025 hay posible afectación de clientes de varios paños.'),
        )
        for qid,texto in variantes:
            with self.subTest(texto=texto):
                actual = self.ensayar_al(qid,texto)
                self.assertEqual(actual['clase'],MANUAL)
                self.assertIsNone(actual['preparación acreditable'])
        for qid,texto in (
            ('AL-040-05','En el paño ID26704 hubo 20 clientes afectados.'),
            ('AL-040-05','No hubo clientes afectados en el paño ID26705.'),
        ):
            with self.subTest(texto=texto):
                self.assertEqual(self.ensayar_al(qid,texto)['clase'],AUTO)
        self.assertEqual(self.ensayar_al('AL-043-01')['clase'],AUTO)
        cpph = self.ensayar_al('AL-012-01',0.201,indice=20)
        self.assertEqual(cpph['clase'],MANUAL)
        for qid,fila in (('AL-012-01',self.bd['C25-7405']),
                         ('AL-040-05',{**self.bd['C25-7387'],'D':self.bd['C25-7387']['D']+4})):
            with self.subTest(qid=qid):
                resultado=self.ensayar_al(qid,alterar_bd=lambda bd:bd.update({'C25-SINTETICO':fila}))
                self.assertEqual(resultado['clase'],MANUAL)
                self.assertIsNone(resultado['preparación acreditable'])
        self.ejecutados['AL controles']={'compatibles':len(compat)+3,'conflictos de alcance':len(variantes),
                                       'Cpph, duplicado y consumo del mismo paño':'Bloqueados'}

    def test_co_reservas_se_propagan_desde_el_precursor(self):
        entradas = json.loads((self.auditoria/'comunas/reservas_adversariales.json').read_text())
        resultados = []
        for i,x in enumerate(entradas):
            with self.subTest(prueba=x['prueba']):
                c = self.minimo('CO-338-01')
                q,r = c['consultas'][0],c['respuesta literal y excepciones'][0]
                self.fuente.confirmar(r)
                texto = x['comentario probado']
                j = next(i for i,v in enumerate(r['Datos alineados']) if v[0]=='Comentario Distribuidora')
                r['Datos alineados'][j][2:4] = [texto,None]
                dxq,dxi = q['DXQ'],q['DXI']
                basal = diagnosticar_fila('G1','2',{10:x['listado'],11:texto}.get,lambda i:i in (10,11),{},set())
                previo = {**q,'Respuesta':basal[0]}
                puentes = [v for v in c['vínculos'] if v.get('referencia_C25')]
                for v in puentes:
                    v['materializado'] = v['materializado'] in (True,'True')
                cat = {n:[None]*54+[co.upper()] for n,co in enumerate(sorted(self.comunas))}
                unidad = {dxi:{'eje':'2','subtipo':'G1a','empresa':'Enel Distribución',
                               'clave_natural_al_corte':json.dumps(['93','674','653','28268','CAMILA'])}}
                antecedente = diagnosticar_comunas(unidad,{dxq:{'id_inconsistencia_confirmada':dxi,
                    'clave_consulta_al_corte':'[]'}},{dxq:previo},{dxq:[r]},puentes,cat,{dxi:'CO-338',dxq:'CO-338-01'})
                c['comunas'] = antecedente
                q['Respuesta'] = previo['Respuesta']
                self.assertEqual(q['Respuesta'],AUTO)
                self.assertEqual(antecedente['trazas G1'][0]['H'],['vitacura'])
                t = Trabajo(c,{},FuenteSintetica(self.fuente,{localizador(r):(j,texto)}))
                co,_,_ = integrar(t,self.comunas,{}, {})
                caso = t.casos[dxi]
                if i:
                    motivo = x['retorno intérprete']['reserva']
                    self.assertEqual(q['Respuesta'],MANUAL)
                    self.assertEqual(caso['Tratamiento'],MANUAL)
                    self.assertEqual(t.reservas_contenido[dxq]['estado'],BLOQUEADA)
                    self.assertIn(motivo,caso['Consulta realizada'])
                    self.assertIn(motivo,antecedente['trazas G1'][0]['Reserva semántica']['motivos de contenido'])
                    self.assertNotIn(dxq,t.preparacion)
                    self.assertFalse(co['planes metodológicos G1'])
                    self.assertEqual(antecedente['trazas G1'][0]['H'],[])
                else:
                    self.assertEqual(q['Respuesta'],AUTO)
                    self.assertEqual(antecedente['trazas G1'][0]['H'],['lo barnechea','vitacura'])
                    self.assertEqual(t.preparacion[dxq]['estado'],ACREDITADA)
                resultados.append({'caso':x['prueba'],'comentario de prueba':texto,'esperado':x['retorno intérprete'],
                    'precursor':basal[0],'V8':x['después'],'V8.1':{'clase':q['Respuesta'],
                    'tratamiento DXI':caso['Tratamiento'],'traza':antecedente['trazas G1'][0],
                    'tarea':caso['Consulta realizada'],'reservas':co['reservas semánticas']}})
        self.ejecutados['CO-A/B/C/D'] = resultados

    def test_macul_determinista_y_reserva_por_literal_distinto(self):
        p, = self.v81['alimentadores V8']['propuestas parciales compartidas']
        self.assertEqual(p['C25'],'C25-7385')
        self.assertEqual(p['campo'],'AP')
        self.assertEqual(p['componentes retirables'],['C5 ID26705','C6 ID26706','C7 ID26707'])
        self.assertEqual(p['componentes protegidos'],['C1 ID26701','C2 ID26702','C3 ID26703','C4 ID26704'])
        c = self.minimo('AL-040-')
        t = Trabajo(c,self.bd,self.fuente)
        filas = [(t.q[x['DXQ']],x['paño'],x['fuentes de respuesta']) for x in p['componentes por consulta']]
        self.assertEqual(destinos_parciales(t,filas,self.proyeccion),({'C25-7385':p},{}))
        self.assertEqual(destinos_parciales(t,filas[::-1],self.proyeccion),({'C25-7385':p},{}))
        self.assertEqual(destinos_parciales(t,filas+filas,self.proyeccion),({'C25-7385':p},{}))
        self.assertIsNone(componer_panos(p['después'],('26705','26706','26707')))
        ref = {**self.proyeccion,'C25-7385':{**self.proyeccion['C25-7385'],'AP':p['después']}}
        planes,bloqueos = destinos_parciales(t,filas,ref)
        self.assertFalse(planes)
        self.assertEqual(set(bloqueos),{q['DXQ'] for q,_,_ in filas})
        self.assertTrue(all('literal' in p for p in bloqueos.values()))
        self.assertEqual(self.proyeccion['C25-7385']['AP'],p['antes'])
        self.assertEqual(self.proyeccion['C25-7385']['BR'],p['antes'])
        self.ejecutados['Macul'] = {'plan':p,'orden, repetición y literal divergente':'Conformes'}

    def test_mecanismos_descriptores_y_tres_contrapruebas(self):
        antes = {p['DXQ']:p for p in self.v8['planes por consulta']}
        despues = {p['DXQ']:p for p in self.v81['planes por consulta']}
        me = self.v81['mecanismos V8']
        self.assertEqual(len(me['descriptores de disponibilidad']),43)
        cambios = {x['DXQ'] for x in me['descriptores de disponibilidad']}
        self.assertEqual({k for k in antes if antes[k]!=despues[k]},cambios)
        for k in cambios:
            a,b = (p[k]['propuesta'] for p in (antes,despues))
            self.assertEqual(b['Descriptor histórico V8'],{x:a[x] for x in ('acción','regla')})
            self.assertIn('Conciliar disponibilidad',b['acción'])
            self.assertEqual(firma_accion(a),firma_accion(b))
            self.assertEqual(despues[k]['cambios autorizables'],{})
            self.assertEqual(despues[k]['alcances candidatos'],antes[k]['alcances candidatos'])
        self.assertEqual([len(x) for x in me['expedientes de disponibilidad']],[10,20,13])
        for k in ('reservas liberadas','reservas restantes','Chilquinta','tres minutos','discordancias de fuentes'):
            self.assertEqual(me[k],self.v8['mecanismos V8'][k])
        casos = json.loads((self.auditoria/'mecanismos/pruebas_adversariales_alegada.json').read_text())
        for x in casos:
            a=interpretar_disponibilidad(x['literal_sintetico'],datetime.fromisoformat(x['inicio_CEN']),
                                         datetime.fromisoformat(x['disponibilidad_CEN']))
            fecha=a.pop('alegada')
            x['V8.1']={'alegada':fecha.isoformat(sep=' ') if fecha else None,**a}
            self.assertEqual(x['V8.1']['alegada'],x['esperado_para_este_episodio'])
        self.ejecutados['ME disponibilidad sintética'] = casos

    def test_nueve_contrapruebas_de_bloques(self):
        rep = next(r for r in self.v81['réplicas AM'] if 'C25-1250' in r['C25'])
        ps = [p for p in self.v81['planes por consulta'] if set(p['cambios autorizables'])&set(rep['activos'])]
        def parcial(b,r,p):
            r['activos'].remove('C25-1251')
            for q in p:
                q['cambios autorizables'].pop('C25-1251',None)
        def hora_final(b,r,p):
            next(q for q in p if 'C25-1251' in q['cambios autorizables'])['cambios autorizables']['C25-1251']['AK']='2025-02-25 21:28:00'
        def anticipado(b,r,p):
            for q in p:
                for x in q['cambios autorizables'].values():
                    x['AK']='2025-02-25 21:26:59'
        casos = [parcial,
            lambda b,r,p:b['C25-1251'].update(W='2025-02-25 20:16:08'),
            lambda b,r,p:b['C25-1251'].update(C='2'),
            lambda b,r,p:b['C25-1251'].update(G='99999'),
            lambda b,r,p:b['C25-1251'].update(J='99999'),
            hora_final,anticipado,lambda b,r,p:p[0].update(reserva='Correspondencia aún pendiente'),
            lambda b,r,p:b['C25-1251'].update(AM='NO APLICA')]
        previo=json.loads((self.auditoria/'mecanismos/pruebas_adversariales_bloques.json').read_text())
        self.assertEqual(len(casos),len(previo))
        resultados=[]
        for mutar,x in zip(casos,previo):
            b,r,p = deepcopy(({c:self.bd[c] for c in rep['C25']},rep,ps))
            mutar(b,r,p)
            plan,motivo = acreditar_cohorte(b,r,p)
            self.assertIsNone(plan)
            self.assertEqual(motivo,x['causa'])
            resultados.append({'caso':x['caso'],'resultado':motivo})
        self.ejecutados['ME nueve bloques'] = resultados

    def test_continuidad_y_reporteria(self):
        for k in ('mapa C25','vínculos','grupos','vínculos históricos G2','respuesta literal y excepciones',
                  'rastro de filas recibidas','comunas','acciones','réplicas AM'):
            self.assertEqual(self.v8[k],self.v81[k])
        self.assertEqual({q['DXQ']:q['Respuesta'] for q in self.v8['consultas']},
                         {q['DXQ']:q['Respuesta'] for q in self.v81['consultas']})
        niveles={q['DXQ']:q['estado'] for q in self.v81['preparación potencial por DXQ']}
        self.assertEqual(niveles,{q['DXQ']:q['estado'] for q in self.v8['preparación potencial por DXQ']})
        self.assertEqual(Counter(niveles.values()),{ACREDITADA:1939,BLOQUEADA:18})
        for p in self.v81['preparación potencial por DXQ']:
            if p['ID consulta'] in MACUL:
                self.assertEqual(p['C25'],'C25-7385')
        self.assertEqual(len(self.v81['comunas V8']['censo G1']),47)
        self.assertEqual(len(self.v81['comunas']['diferencias']),68)
        self.assertFalse(self.v81['preparación no acreditada por contenido'])
        esperadas = {'AL-012-01','AL-043-01',*MACUL}
        self.assertEqual({q['ID consulta'] for q in self.v81['alimentadores V8']['propuestas AL']},esperadas)
        self.assertEqual({q['ID consulta'] for q in self.v81['alimentadores V8']['Cipreses']},
                         {'AL-003-01','AL-003-02','AL-003-03'})
        tablas = matriz(self.v81['consultas'],self.v81['respuestas para reportes'])
        self.assertEqual(tablas,matriz(self.v8['consultas'],self.v8['respuestas para reportes']))
        libro = load_workbook(self.productos/REPORTE,read_only=True,data_only=True)
        try:
            for i, ((_, encabezados), filas) in enumerate(zip(DEFINICIONES,tablas),1):
                valores = list(libro[f'R{i}'].values)
                self.assertEqual(valores[3],encabezados)
                self.assertEqual(len(valores[4:]),len(filas))
                for obtenida,esperada in zip(valores[4:],filas):
                    for a,b in zip(obtenida,esperada):
                        self.assertAlmostEqual(a,b) if isinstance(b,float) else self.assertEqual(a,b)
        finally:
            libro.close()
        ligeras=[self.productos/'02A BD Consolidado de trabajo.xlsx',self.archivos8/'02A BD Consolidado de trabajo.xlsx']
        self.assertEqual(archivo_sha(ligeras[0]),archivo_sha(ligeras[1]))
