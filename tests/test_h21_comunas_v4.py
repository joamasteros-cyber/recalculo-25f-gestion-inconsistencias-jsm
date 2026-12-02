"""Regresiones de aceptación sobre campos reales modificados en copias."""
from collections import defaultdict
from copy import deepcopy
from os import environ
from pathlib import Path
from unittest import SkipTest, TestCase
from zipfile import ZipFile
import json

from hito1.canon_v821 import PAQUETE
from hito1.comunas_v5 import homologar, norm_comuna
from hito1.motor_v6 import LIGERA
from hito2.ejecutar_comunas_v4 import preparar_trabajo
from hito2.semantica_co_v4 import ComunasV4
from hito2.comentarios_co import municipios


class ContraejemplosV4(TestCase):
    @classmethod
    def setUpClass(cls):
        if not environ.get('H21_V4_EVIDENCIA'):
            raise SkipTest('Indicar H21_V4_EVIDENCIA para los controles del corte real')
        cls.ev=Path(environ['H21_V4_EVIDENCIA'])
        cls.ref=Path('resultados/hito1-v8-2-1')
        with ZipFile(cls.ref/PAQUETE) as z:
            cls.canon=json.loads(z.read('canonico/diagnostico-vigente.json'))
        cls.base,_=preparar_trabajo(cls.ref,Path('datos'),cls.canon)

    def copia(self,id_,grupo,texto):
        t=next(deepcopy(x) for x in self.canon['comunas']['trazas G1' if grupo=='G1' else 'G3'] if x['ID consulta']==id_)
        k=t['DXQ']
        obj=deepcopy(self.base)
        obj.canon={'comunas':{'trazas G1':[t] if grupo=='G1' else [],'G3':[t] if grupo=='G3' else [],'G2':[]}}
        r=obj.respuestas[k][0]
        if grupo=='G1':
            r['Datos alineados'][10][2]=texto
            t['fuentes'][0]['comentario']=texto
            h,_=homologar(t['fuentes'][0]['literal'],obj.catalogo,guion=True)
            t['H']=list(h)
        else:
            assert r['Datos alineados'][23][0].startswith('Comentarios adicionales')
            r['Datos alineados'][23][2]=texto
        plan=obj.ejecutar()
        return obj.diagnostico[k],plan,obj.consultas

    def test_camilia_desde_vitacura_literal(self):
        d,p,q=self.copia('CO-338-01','G1','Habitualmente abastecemos VITACURA y LO BARNECHEA. Confirmamos afectación en VITACURA; la revisión de LO BARNECHEA sigue pendiente.')
        self.assertEqual(set(d['H']),{'vitacura','lo barnechea'})
        self.assertEqual({r['comuna'] for r in q.values()},{'LO BARNECHEA'})
        self.assertTrue(all(x['después']=='NO APLICA' for x in p.values()))

    def test_rencka_en_afirmaciones_equivalentes(self):
        for texto in ('Se confirma afectación en RENCA.','Durante el evento resultó afectada también la comuna RENCA.'):
            d,p,q=self.copia('CO-594-01','G1',texto)
            self.assertEqual(d['E'],['renca'])
            self.assertIn('RENCA',{r['comuna'] for r in q.values()})

    def test_negación_no_se_duplica_como_afirmación(self):
        for texto in ('Se descarta afectación en LO BARNECHEA.','No hubo afectación en LO BARNECHEA.'):
            d,p,q=self.copia('CO-338-01','G1',texto)
            self.assertIn('lo barnechea',d['no afectación expresa'])
            self.assertNotIn('lo barnechea',d['E'])
            self.assertEqual(d['curso'],'Automático')

    def test_retractación_en_campo_existente(self):
        d,p,q=self.copia('CO-153-01','G3','Se rectifica la justificación seleccionada: la comuna MAULE sí resultó afectada durante el evento; el respaldo de ausencia no es válido.')
        self.assertEqual(d['curso'],'Manual')
        self.assertTrue(all(x['antes']==x['después'] for x in p.values()))

    def test_lluta_limitación_desde_respuesta(self):
        d,p,q=self.copia('CO-217-01','G3','El respaldo de ausencia de SAN JOSE DE MAIPO aplica exclusivamente a los registros de LLUTA con disponibilidad 25-02-2025 16:50. Para los registros con disponibilidad 26-02-2025 08:21 la revisión sigue pendiente; esta respuesta no les es aplicable.')
        excluidos={'C25-7146','C25-7150','C25-7152','C25-7153'}
        self.assertEqual(set(d['reservas']),excluidos)
        self.assertTrue(excluidos.isdisjoint(p))
        self.assertEqual(len(d['C25 acreditados']),6)

    def test_universo_editorial_y_ejemplos(self):
        plan=json.loads((self.ev/'plan-v4.json').read_text())['C25']
        censo=json.loads((self.ev/'censo-comentarios-v4.json').read_text())
        self.assertEqual(len(censo),7656)
        self.assertFalse(any(r['señales V4'][k] for r in censo.values() for k in ('CEN','CO-08 en AO','Sobrante','Interpretado')))
        self.assertEqual(censo['C25-2691']['texto V4'],'NO APLICA')
        self.assertIn('LA CISTERNA',censo['C25-4131']['texto V4'])
        self.assertNotIn('SAN MIGUEL',censo['C25-4131']['texto V4'])
        self.assertIn('no resultó afectada',censo['C25-0077']['texto V4'])
        self.assertIn('Comentario',censo['C25-0908']['texto V3'])
        self.assertIn('CHILL',censo['C25-0908']['texto V4'])
        self.assertEqual(plan['C25-0181']['histórico H1'],'NO APLICA')
        self.assertEqual(plan['C25-0181']['después'],'NO APLICA')
        self.assertEqual(plan['C25-0181']['BB:BE'][2],'APLICADO')
        self.assertEqual(plan['C25-1706']['AV nuevo'],'CO-850')
        self.assertEqual(plan['C25-4631']['AV nuevo'],'G2 histórico: GC-AF5D72D545')
        tre=censo['C25-7614']['texto V4'].split('. ')
        self.assertTrue(any('TREHUACO' in s and 'no result' not in s.lower() for s in tre))
        self.assertTrue(any('LLAI LLAY' in r['texto V4'] for c,r in censo.items() if c=='C25-7177'))

    def test_fuente_temporal_y_propuestas(self):
        d=json.loads((self.ev/'casos-v4.json').read_text())
        for x in d['diagnóstico por DXQ'].values():
            if x['ID consulta'] in ('CO-841-01','CO-842-01'):
                self.assertEqual(x['vigencia técnica'],'2025-02-25')
                self.assertIn('Luzparral',x['fuente temporal'])
        p=json.loads((self.ev/'propuestas-v4.json').read_text())
        self.assertEqual({r['fila'] for r in p['propuestas']},{6,7})
        self.assertEqual(p['altas aprobadas'],0)
        for r in p['propuestas']:
            if r['fila']==7:
                self.assertTrue(any(k.startswith('Cpph') and v==0 for k,v in r['datos íntegros'].items()))
