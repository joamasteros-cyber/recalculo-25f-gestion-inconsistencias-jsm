import csv
import json
from collections import Counter
from datetime import datetime
from os import environ
from pathlib import Path
from unittest import TestCase

from openpyxl import load_workbook

from hito1.comunas_v8 import interpretar_basal
from hito1.mecanismos_v8 import acreditar_cohorte, alegada
from hito1.motor_v6 import archivo_sha
from hito1.reportes import DEFINICIONES, matriz
from hito1.reglas_v2 import firma_accion


AUTO = 'Automático potencial'
MANUAL = 'Manual'


class InterpretacionV8(TestCase):
    def test_pronunciamiento_parcial_no_excluye_otras_comunas(self):
        self.assertIsNone(interpretar_basal('Alto Biobío;Santa Bárbara',
            'El 95 % de los clientes está en Alto Biobío', {'alto biobio', 'santa barbara'}))

    def test_disponibilidad_solo_con_clausula_y_episodio_acreditables(self):
        inicio = datetime(2025, 2, 25, 15, 16)
        cen = inicio.replace(hour=23, minute=31)
        texto = 'Se confirma horario de disponibiidad de la barra a las 20:25 horas'
        self.assertEqual(alegada(texto, inicio, cen), inicio.replace(hour=20, minute=25))
        self.assertIsNone(alegada(texto + '. Se normalizó a las 20:40.', inicio, cen))
        self.assertIsNone(alegada(texto, inicio, cen.replace(day=26)))

    def test_no_liberar_cobertura_parcial_del_instante(self):
        texto = ('Comentario CEN: 1- Empresa Distribuidora no se pronuncia respecto al Mecanismo de '
                 'Recuperación de los Consumos energizados antes de la Hora de Disponibilidad de la Barra.: '
                 'asociado al bloque 25-02-2025 21:27.')
        fila = {'W': '2025-02-25 21:27:00', 'V': '2025-02-25 21:29:00', 'AM': texto}
        bd = {'C25-A': fila, 'C25-B': fila}
        planes = [{'clasificación': AUTO, 'reserva': '', 'propuesta': {'Localizador': 'Original!1'},
                   'cambios autorizables': {'C25-A': {'AK': '2025-02-25 21:30:00', 'BP': 'NO APLICA'}}}]
        salida, motivo = acreditar_cohorte(bd, {'C25': list(bd), 'antes': texto, 'activos': ['C25-A']}, planes)
        self.assertIsNone(salida)
        self.assertIn('Cobertura del bloque parcial', motivo)
        planes[0]['cambios autorizables']['C25-B'] = planes[0]['cambios autorizables']['C25-A'].copy()
        completo, motivo = acreditar_cohorte(bd, {'C25': list(bd), 'antes': texto, 'activos': list(bd)}, planes)
        self.assertIsNone(motivo)
        self.assertEqual(completo['después'], 'NO APLICA')


class ResultadosV8(TestCase):
    @classmethod
    def setUpClass(cls):
        from unittest import SkipTest
        if not environ.get('HITO1_V8_EVIDENCIA'):
            raise SkipTest('Indicar HITO1_V8_EVIDENCIA y HITO1_V8_RESULTADOS de una corrida real')
        cls.evidencia = Path(environ['HITO1_V8_EVIDENCIA'])
        cls.resultados = Path(environ['HITO1_V8_RESULTADOS'])
        cls.c = json.loads((cls.evidencia / 'diagnostico-vigente.json').read_text())
        cls.s = json.loads((cls.evidencia / 'resumen.json').read_text())
        cls.q = {r['ID consulta']: r for r in cls.c['consultas']}
        cls.planes = {r['DXQ']: r for r in cls.c['planes por consulta']}

    def test_universos_y_denominadores(self):
        self.assertEqual(len(self.q), 2378)
        self.assertEqual(len({r['DXI'] for r in self.c['casos']}), 2145)
        self.assertEqual(len(self.c['mapa C25']), 7656)
        self.assertEqual(self.s['V8 por eje'][0][-1][1:4], [2378, 2369, 9])
        self.assertEqual(self.s['V8 por eje'][1][-1][1:5], [2369, 1957, 409, 3])
        self.assertEqual(self.s['V7 por eje'][0], self.s['V8 por eje'][0])
        self.assertEqual(self.s['literales cotejados'], 67556)
        self.assertEqual(self.s['filas cotejadas'], 2899)
        self.assertEqual(self.s['cierres aplicados'], 0)
        self.assertEqual(self.s['correcciones reales'], 0)
        pendientes = {q['ID consulta'] for q in self.q.values() if q['Recepción visible'].startswith('Pendiente')}
        self.assertEqual(pendientes, {'AL-014-01','AL-014-02','AL-037-01','AL-040-03',
            'CO-002-01','CO-282-01','CO-317-01','CO-834-01','CO-835-01'})

    def test_comunas_basales_y_censo_completo(self):
        co = self.c['comunas V8']
        casos = {r['ID consulta']: r for r in co['censo G1']}
        self.assertEqual(len(casos), 47)
        self.assertEqual(Counter(x['Diferencia'] for x in co['relaciones basales']), {'Faltante': 18, 'Sobrante': 35})
        self.assertEqual(len({k for r in casos.values() for k in r['C25 contexto']}), 244)
        self.assertEqual({r['fecha documental'] for r in casos.values()}, {'2026-11-25'})
        self.assertEqual({r['vigencia técnica'] for r in casos.values()}, {'No informada'})
        for k, habitual in {'CO-338-01': ['lo barnechea','vitacura'], 'CO-435-01': ['quinta normal','renca'],
                           'CO-380-01': ['las condes'], 'CO-766-01': ['nunoa','san joaquin']}.items():
            self.assertEqual(casos[k]['H V8'], habitual)
            self.assertEqual(self.q[k]['Respuesta'], AUTO)
        self.assertEqual(len(co['planes metodológicos G1']), 47)
        ruta = environ.get('HITO1_V8_CENSO')
        if ruta:
            with open(ruta, encoding='utf-8', newline='') as f:
                previa = {r['ID_consulta']:r for r in csv.DictReader(f)}
            self.assertEqual(casos.keys(), previa.keys())
            for k, r in casos.items():
                for campo, previo in [('H V8','H_declarado_integral'), ('C evento','C_evento'), ('C25 contexto','C25')]:
                    self.assertEqual(set(r[campo]), set(previa[k][previo].split(' | ')), (k,campo))

    def test_g2_g3_y_controles_de_comunas(self):
        co = self.c['comunas V8']['correcciones G2']
        discordantes = {x['C25'] for x in co if x['regla']=='CO-V8-02'}
        self.assertEqual(discordantes, {f'C25-{n}' for n in (4617,4618,4619,4620,4622,4623,4624,4625,4631,4634)})
        for r in co:
            if r['C25'] in discordantes:
                self.assertEqual((r['Comuna del registro'], r['Comuna literal de la observación']), ('CALDERA', 'LA CALERA'))
        self.assertEqual([x['C25'] for x in co if x['regla']=='CO-V8-03'], ['C25-5150'])
        self.assertEqual(len(self.c['reservas']['reservas_G2_V6']), 4)
        self.assertEqual(len(self.c['reservas']['reservas_G3_V6']), 13)
        self.assertEqual(len(self.c['comunas']['G2']), 99)
        self.assertNotEqual(self.q['CO-285-01']['Respuesta'], 'Insuficiente')
        for k in ('CO-054-01','CO-132-01','CO-255-01','CO-187-01','CO-209-01'):
            self.assertEqual(self.q[k]['Respuesta'], MANUAL)
        self.assertTrue(any(x['ID común']=='CO-828' and x['Comuna']=='SANTA BARBARA' for x in self.c['comunas']['G1']))

    def test_mecanismos_disponibilidad_y_carta(self):
        me = self.c['mecanismos V8']
        grupos = me['expedientes de disponibilidad']
        self.assertEqual({int(g[0]['barra']):len(g) for g in grupos}, {120:10,2457:20,2459:13})
        qs = {q['DXQ']:q for q in self.q.values()}
        self.assertEqual(len({r['DXQ'] for g in grupos for r in g}), 43)
        for g in grupos:
            for r in g:
                self.assertEqual(qs[r['DXQ']]['Respuesta'], MANUAL)
                self.assertIn('disponibiidad', r['literal'])
                self.assertTrue(r['fuente'].split('!')[-1].isdecimal())
                self.assertTrue(r['alegada'].endswith('22:38:00' if r['barra']=='2459' else '20:25:00'))
        self.assertEqual({r['fila'] for r in me['discordancias de fuentes']}, {14,19,20,21})
        self.assertEqual({x['ID consulta'] for x in me['Chilquinta']}, {f'ME-072{i}-01' for i in (2,3,4,5)})
        for x in me['Chilquinta']:
            self.assertEqual(x['V8'], MANUAL)
            self.assertTrue(any(f.endswith('p. 3') for f in x['fuentes']))

    def test_mecanismos_bloques_y_controles(self):
        me = self.c['mecanismos V8']
        self.assertEqual({c for x in me['reservas liberadas'] for c in x['C25']}, {
            f'C25-{n}' for n in (1250,1251,1252,2400,2401,2402,2403,2404,2405,5457,5458)})
        self.assertEqual(len(me['reservas restantes']), 5)
        self.assertEqual(len(me['descriptores']), 18)
        for r in me['descriptores']:
            nueva=self.planes[r['DXQ']]['propuesta']
            anterior={**nueva, 'acción':r['alcance']['descriptor V7']}
            del anterior['firma de agrupación V7']
            self.assertNotEqual(nueva['acción'], anterior['acción'])
            self.assertEqual(firma_accion(nueva), firma_accion(anterior))
        self.assertEqual(len(me['tres minutos']), 23)
        self.assertTrue(all(r['V8']==AUTO and r['alcance']['diferencia segundos']==180 for r in me['tres minutos']))
        pico = next(x for x in self.c['réplicas AM'] if 'C25-5457' in x['C25'])
        self.assertEqual(pico['contexto'], ['C25-5456'])
        self.assertIn('21:07.', pico['después'])
        self.assertEqual(pico['cláusulas'][1]['horas'], ['2025-02-25 21:07:07'])
        def plan(k):
            return self.planes[self.q[f'ME-{k}-01']['DXQ']]
        chonchi = plan('1085')
        self.assertEqual(chonchi['cambios autorizables'], {'C25-1544': {'AK': '2025-02-25 20:57:00'}})
        for h in ('16:56','18:35'):
            self.assertIn(h, chonchi['comentario vigente'][0])
        self.assertEqual(plan('0726')['cambios autorizables'], {'C25-4787': {}})
        for k in ('1074','0607','0755','1061'):
            self.assertEqual(plan(k)['clasificación'], MANUAL)
            self.assertEqual(plan(k)['cambios autorizables'], {})
        for k in ('1087','1060','0726'):
            self.assertEqual(plan(k)['clasificación'], AUTO)

    def test_alimentadores_candidatos_y_contraejemplos(self):
        al = self.c['alimentadores V8']
        self.assertEqual({r['ID consulta']:r['C25'] for r in al['propuestas AL']}, {
            'AL-012-01':['C25-7405'], 'AL-043-01':['C25-3874','C25-3875'],
            'AL-040-05':[], 'AL-040-06':[], 'AL-040-07':[]})
        self.assertTrue(all(x['V8']==AUTO for x in al['propuestas AL']))
        self.assertEqual({r['ID consulta'] for r in al['Cipreses']}, {'AL-003-01','AL-003-02','AL-003-03'})
        self.assertTrue(all(r['V8']==MANUAL and 'C25-5444' in r['C25 candidatos o contexto'] for r in al['Cipreses']))
        self.assertEqual(len(al['ramas RE']),18)
        self.assertEqual(sum(len(x['alcance']['filas']) for x in al['ramas RE']),72)
        self.assertEqual(self.s['AL DXI'], {'Automático':25,'Manual':21,'Mixto':7,'Insuficiente':2})
        self.assertEqual(next(r['Tratamiento'] for r in self.c['casos'] if r['ID común']=='AL-036'),MANUAL)
        diferencias = {x['ID consulta']:x['cotejo'] for x in al['ratificaciones y diferencias']}
        self.assertEqual(diferencias['AL-023-01']['C25-2712']['K clientes'], [1453, '7485'])
        self.assertEqual(diferencias['AL-045-01'], {'C25-7446':{}})
        for k in ('AL-004-01','AL-004-02','AL-040-01','AL-023-01','AL-045-01','AL-020-01'):
            self.assertEqual(self.q[k]['Respuesta'], MANUAL)
            self.assertTrue(any(x['ID consulta']==k for x in al['manuales con tarea ampliada']))
        self.assertEqual(al['discordancias identidad'][0]['punto suministro'], 3607367)

    def test_reportes_y_ligera(self):
        libro = load_workbook(self.resultados / '04 Reporte de estado de respuesta.xlsx', read_only=True, data_only=True)
        try:
            tablas = matriz(self.c['consultas'], self.c['respuestas para reportes'])
            for i, ((_, encabezados), filas) in enumerate(zip(DEFINICIONES, tablas), 1):
                valores = list(libro[f'R{i}'].values)
                self.assertEqual(tuple(valores[3]), encabezados)
                self.assertEqual(len(valores[4:]), len(filas))
                for obtenida, esperada in zip(valores[4:], filas):
                    for a,b in zip(obtenida, esperada):
                        if isinstance(b,float):
                            self.assertAlmostEqual(a,b)
                        else:
                            self.assertEqual(a,b)
        finally:
            libro.close()
        ligera = self.resultados / '02A BD Consolidado de trabajo.xlsx'
        self.assertEqual(archivo_sha(ligera), 'ba0ef974280ee33454a78fa155a83cbb6a9ccb8b6d6b45da4866d86755d88d26')
        self.assertFalse(any(self.s['integridad ligera'].values()))
        self.assertEqual(self.s['proyección']['relaciones'], {'CO':3741,'AL':1001,'ME':1189,'SE':0,'LD':0})

    def test_navegacion_entre_libros_con_identidad_comun(self):
        ejemplos = {
            '01 Consolidado de respuestas.xlsx': {
                'Alimentadores RE': {'Z37': 'AL-012', 'AA37': 'AL-012-01'},
                'Mecanismos de recuperación': {'AA1006': 'ME-1085', 'AB1006': 'ME-1085-01'}},
            '02A BD Consolidado de trabajo.xlsx': {
                'BD Consolidado': {'AW7396': 'AL-012', 'BA7396': 'C25-7405',
                                   'AX1535': 'ME-1085', 'BA1535': 'C25-1544'}},
            '03 Libro maestro de gestión.xlsx': {
                'Alimentadores': {'A13': 'AL-012', 'F13': 'Automático'},
                'Mecanismos': {'A1086': 'ME-1085', 'F1086': 'Automático'}}}
        for archivo, hojas in ejemplos.items():
            libro = load_workbook(self.resultados / archivo, read_only=True, data_only=True)
            try:
                for nombre, referencias in hojas.items():
                    for celda, esperado in referencias.items():
                        self.assertEqual(libro[nombre][celda].value, esperado, (archivo,nombre,celda))
            finally:
                libro.close()
