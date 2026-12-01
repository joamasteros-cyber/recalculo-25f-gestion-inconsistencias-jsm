from collections import Counter
from copy import deepcopy
from csv import DictReader
from datetime import datetime, timedelta
from io import StringIO
import json
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

from openpyxl import load_workbook

from hito1.comunas_v5 import homologar
from hito1.mecanismos_v5 import al_segundo, comentario_comparable, misma_fecha_literal, partes_bloque, preflight
from hito1.plantillas import TITULOS


class PruebasV5(unittest.TestCase):
    def test_T01_T02_listado_completo_y_ambiguedad(self):
        cat={'curico','romeral','teno','chimbarongo','san jose de maipo','tiltil','san pedro de la paz'}
        self.assertEqual(homologar('ROMERAL y Curicó; ROMERAL',cat),(('curico','romeral'),()))
        self.assertEqual(homologar('Teno / Chimbarongo',cat),(('chimbarongo','teno'),()))
        self.assertEqual(homologar('TIL TIL; San José de Maipo',cat),(('san jose de maipo','tiltil'),()))
        self.assertEqual(homologar('SAN PEDRO DE LA PAZ',cat),(('san pedro de la paz',),()))
        self.assertTrue(homologar('TENO y valle incierto',cat)[1])

    def test_T11_preflight_protege_filas_campos_y_clausulas(self):
        antes={1544:{'AK':'20:40','BP':'16:56 válido; 18:35 válido','BO':'otra comuna'},
               1545:{'AK':'18:35','BP':'18:35 válido','BO':'otra comuna'}}
        plano={1544:{'AK':'20:57'}}
        despues=deepcopy(antes)
        despues[1544]['AK']='20:57'
        self.assertTrue(preflight(antes,despues,plano))
        for fila,col,nuevo in ((1544,'BP','NO APLICA'),(1544,'BO','NO APLICA'),(1545,'AK','20:57')):
            incorrecto=deepcopy(despues)
            incorrecto[fila][col]=nuevo
            self.assertFalse(preflight(antes,incorrecto,plano))
        self.assertFalse(preflight(antes,{1544:despues[1544]},plano))
        self.assertFalse(preflight(antes,despues,{1544:{'AJ':'20:53'}}))

    def test_T12_T13_temporal(self):
        d=datetime(2025,2,25,21,51)
        self.assertEqual(al_segundo(d-timedelta(microseconds=200)),d)
        self.assertEqual(al_segundo('45713.91041666666'), d)
        self.assertEqual(al_segundo('45713.91042824074'), d+timedelta(seconds=1))
        self.assertNotEqual(al_segundo(d-timedelta(seconds=1)),d)
        self.assertEqual(al_segundo(datetime(2025,2,25,23,59,59,900000)),datetime(2025,2,26))
        a=datetime(2025,2,25,15,16)
        b=datetime(2025,2,26,3,11)
        self.assertIsNone(misma_fecha_literal('normalización a 03:15',a,b))
        self.assertEqual(misma_fecha_literal('a 03:15 del 26-02-2025',a,b),datetime(2025,2,26,3,15))

    def test_T09_distingue_apendice_y_conflicto_del_comentario(self):
        d=datetime(2025,2,25,20,40)
        fila=[None]*37
        fila[17]='CHONCHI'
        fila[36]=d
        vigente='1- Generación local: asociado al bloque 25-02-2025 16:56.'
        apendice=(' 2- Para la normalización del 25-02-2025 20:40:00 en CHONCHI, falta identificar el mecanismo de '
                  'recuperación. Se solicita a la distribuidora informar el mecanismo aplicable a estos consumos.')
        self.assertEqual(comentario_comparable('Comentario CEN: '+vigente+apendice,[fila]),
                         comentario_comparable(vigente,[fila]))
        self.assertNotEqual(comentario_comparable(vigente.replace('16:56','16:57')+apendice,[fila]),
                            comentario_comparable(vigente,[fila]))

    def test_T11_no_confunde_bloques_del_mismo_minuto(self):
        b=datetime(2025,2,25,16,56,51)
        h={b,b.replace(second=15)}
        s='1- Generación local: asociado al bloque 25-02-2025 16:56.'
        self.assertEqual(len(partes_bloque(s,h)[0]['horas']),2)
        self.assertEqual(partes_bloque(s.replace('16:56','16:56:51'),h)[0]['horas'],[b])


@unittest.skipUnless(os.environ.get('HITO1_V5_RESULTADOS'),'Requiere el procesamiento real V5')
class RegresionRealV5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raiz=Path(os.environ['HITO1_V5_RESULTADOS'])
        with ZipFile(cls.raiz/'06 Paquete técnico Hito 1 V5.zip') as z:
            cls.com=json.loads(z.read('comunas_G1_G2_G3.json'))
            cls.mec=json.loads(z.read('mecanismos_bloques.json'))
            cls.suf=json.loads(z.read('suficiencia.json'))
            cls.g={a['ID común']:a for a in json.loads(z.read('gestion_por_inconsistencia.json'))}
            cls.planes={i:p for p in cls.mec['planes'] for i in p['IDs común']}
            cls.mixtos=json.loads(z.read('mixtos.json'))
            cls.dup=json.loads(z.read('exclusiones.json'))
            cls.trans=list(DictReader(StringIO(z.read('transiciones_V4_V5_DXQ.csv').decode('utf-8-sig')),delimiter=';'))
            cls.ejec=list(DictReader(StringIO(z.read('ejecucion_potencial.csv').decode('utf-8-sig')),delimiter=';'))

    def estado(self,id_,tipo):
        self.assertEqual(self.g[id_]['Tratamiento'],tipo,id_)

    def test_T01_T02_T03_T04_listado_y_universos(self):
        self.assertEqual(self.com['universos'],{'G1a':548,'G1b':30,'G2':82,'G3':279})
        self.assertEqual(len(self.com['G2']),99)
        self.assertEqual(sum('G2' in k and 'G3' in k and v or 0 for k,v in self.com['intersecciones'].items()),58)
        self.assertTrue(all('Retirar solo' in r['Propuesta'] for r in self.com['G2']))
        G={r['ID común']:r for r in self.com['trazas G1']}
        self.assertEqual(G['CO-001']['H'],['curico','romeral'])
        self.assertEqual(G['CO-005']['H'],['chimbarongo','teno'])
        self.assertIn('tiltil',G['CO-431']['H'])
        for id_ in ('CO-001','CO-005','CO-003','CO-799','CO-842','CO-296'):
            self.estado(id_,'Automático')
        for id_ in ('CO-054','CO-132','CO-255','CO-187','CO-209'):
            self.estado(id_,'Manual')
        self.assertTrue(any(x['ID común']=='CO-296' and x['Comuna']=='PERQUENCO' and x['Diferencia']=='Faltante'
                            for x in self.com['diferencias']))

    def test_T05_T06_causales_por_comuna_y_reserva(self):
        ros=[g for g in self.com['G3'] if g['ID común']=='CO-101']
        self.assertEqual({r['comuna consultada'] for r in ros},{'MAULE','VILLA ALEGRE'})
        self.assertTrue(all(r['causales'] for r in ros))
        self.estado('CO-286','Automático')
        reservas={'CO-048','CO-079','CO-080','CO-155','CO-217','CO-263','CO-850'}
        for c in reservas:
            self.estado(c,'Manual')
            self.assertTrue(any(r['IDs común']==c and r['estado']=='Bloqueada' for r in self.ejec))

    def test_T07_T08_T12_T13_T14_regresion_mecanismos(self):
        for id_ in ('ME-1086','ME-1087','ME-1088','ME-1089','ME-0838','ME-0359','ME-0726','ME-1060'):
            self.assertEqual(self.planes[id_]['clasificación'],'Automático potencial',id_)
        for id_ in ('ME-1061','ME-0653'):
            self.estado(id_,'Manual')
        for c25 in ('C25-1518','C25-1570'):
            p=next(x for x in self.mec['planes'] if c25 in x['alcances candidatos'])
            self.assertEqual(p['clasificación'],'Manual')
        self.assertFalse(self.planes['ME-0726']['cambios autorizables'].get('C25-4787'))
        self.assertTrue(all('AJ' not in r['cambios'] for r in self.mec['autorización por registro'].values()))

    def test_T09_T10_T15_bloques_y_grupos(self):
        flags=[a for a in self.mec['consultas'] if a['bloque emitido']]
        self.assertEqual(len(flags),111)
        self.assertEqual(sum(a['clase V4']=='Automático potencial' for a in flags),78)
        for id_ in ('ME-0403','ME-0404','ME-0405','ME-0406','ME-0578','ME-0579'):
            self.estado(id_,'Manual')
            self.assertIn('diez minutos',self.planes[id_]['reserva'])
        for c in ('C25-1545','C25-1546','C25-2331','C25-2332','C25-2333','C25-7620'):
            self.assertNotIn(c,self.mec['autorización por registro'])
        self.assertEqual(len([r for r in self.mec['inventario'] if r['alimentador']=='CHONCHI-NOTUCO'
                              and r['DXQ de alcance']]),6)
        for c in ('C25-7614','C25-7618','C25-7626'):
            accion=self.mec['autorización por registro'][c]['cambios']
            if 'BP' in accion:
                self.assertIn('17:35',accion['BP'])
        self.assertEqual(len([r for r in self.mec['inventario'] if r['alimentador']=='PETEROA'
                              and r['tipo']=='LD' and r['DXQ de alcance']]),17)
        self.assertGreater(sum(g['equivalente'] for g in self.mec['grupos']),0)
        self.assertGreater(sum(not g['equivalente'] for g in self.mec['grupos']),0)

    def test_T16_T17_T18_suficiencia(self):
        for id_ in ('SE-005','SE-002','SE-001','LD-053','AL-010','AL-014'):
            self.estado(id_,'Manual')
        self.estado('SE-004','Automático')
        self.estado('AL-011','Insuficiente')
        filas622=next(f for f in self.suf['suficiencia'] if f['IDs común']==['SE-005'])['ramas']
        ld=next(r for r in filas622 if r['rama']=='LD')
        self.assertEqual(ld['punto de suministro'],'122269')
        self.assertTrue({'C25-6730','C25-6731'}<={p['C25'] for p in ld['llaves y antecedentes']})
        self.assertTrue(all(p['pérdida']=='NO APLICA' for p in ld['llaves y antecedentes'] if p['C25'] in ('C25-6730','C25-6731')))
        self.assertTrue(all(not r['vigente en R6'] for r in self.suf['mínimos']
                            if set(r['IDs común'])&{'AL-010','LD-053','SE-005'}))
        conservar={'AL-018','AL-019','AL-023','AL-027','AL-029','AL-036','AL-040','AL-043','AL-045','AL-050','SE-002','SE-004'}
        self.assertTrue(conservar<={r['ID común'] for r in self.mixtos})

    def test_T19_T20_T21_integridad_del_producto(self):
        self.assertEqual(len(self.g),2145)
        self.assertEqual(len(self.trans),2378)
        self.assertTrue(any(a.endswith('Anexo_EAF089-2025.V4.xlsx') for a in self.dup['archivos']))
        m=load_workbook(self.raiz/'03 Libro maestro de gestión.xlsx')
        try:
            self.assertTrue(all(m['Resumen'].cell(i,3).value==0 for i in range(2,7)))
            for h in m.worksheets[1:6]:
                self.assertTrue(h.protection.sheet)
                self.assertEqual(h.cell(2,h.max_column).value,'Pendiente')
                self.assertTrue(all(c.value is None for c in list(h.rows)[1][-6:-2]))
        finally:
            m.close()
        c=load_workbook(self.raiz/'01 Consolidado de respuestas.xlsx',read_only=True)
        try:
            self.assertEqual([h.title for h in c if h.sheet_state=='visible'],[*TITULOS.values(),'Respuestas fuera de formato'])
        finally:
            c.close()
