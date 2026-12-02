"""Aceptación V5 con los cortes de referencia y variantes en memoria."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import SkipTest, TestCase
from zipfile import ZipFile
import json

from openpyxl import load_workbook

from hito1.canon_v821 import PAQUETE
from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import LIGERA, Libro, bytes_xml, filas
from hito2.base_co_v4 import MAESTRO, empaquetar
from hito2.base_co_v5 import auditar as integridad, leer_02a
from hito2.auditar_comunas_v5 import afirmadas
from hito2.ejecutar_comunas_v4 import preparar_trabajo
from hito2.libros_co import FORMULARIO, HABITUAL, NUEVAS
from hito2.revision_co_v5 import revisión_cláusulas, validar_av

H1=Path('resultados/hito1-v8-2-1')
V4=Path('resultados/hito2-1-comunas')


@lru_cache
def insumos():
    with ZipFile(H1/PAQUETE) as z:
        canon=json.loads(z.read('canonico/diagnostico-vigente.json'))
    return canon, preparar_trabajo(H1,Path('datos'),canon)[0]


def variar(id_, grupo, comentario, listado=None, otra_dx=False):
    canon, trabajo=insumos()
    base=deepcopy(trabajo)
    familia='trazas G1' if grupo=='G1' else 'G3'
    t=deepcopy(next(t for t in canon['comunas'][familia] if t['ID consulta']==id_))
    dxq=t['DXQ']
    base.canon={**canon,'comunas':{'trazas G1':[],'G3':[],'G2':[],familia:[t]}}
    respuesta=base.respuestas[dxq][0]
    alineado=next(x for x in respuesta['Datos alineados'] if x[0].startswith('Comentario'))
    alineado[2]=comentario
    if grupo=='G1':
        fuente=t['fuentes'][0]
        fuente['comentario']=comentario
        if listado is not None:
            fuente['literal']=listado
            t['H']=[v.lower() for v in listado.split(';')]
            next(x for x in respuesta['Datos alineados'] if 'Listado' in x[0])[2]=listado
        if otra_dx:
            t['Dx']='Variante aislada de otra distribuidora'
            fuente['fuente']='Copia de prueba › Comunas sin Registro Previo!22'
    plan=base.ejecutar()
    d=base.diagnostico[dxq]
    filas_finales={}
    for c,meta in plan.items():
        resp=[a for a in base.inventario if c in a['C25'] and a['decisión']=='Respaldo acreditado en G1']
        filas_finales[c]=revisión_cláusulas(base,c,meta['acciones'],resp,d['reservas'],set(d.get('C',[])),{})[0]
    return d, base.consultas, filas_finales


class VariantesFuenteV5(TestCase):
    def test_excepcional_positiva_y_negativo_editorial(self):
        texto='Al momento de la falla se afectó a VITACURA, comuna que normalmente no pertenece a topología basal.'
        d, q, ao=variar('CO-380-01','G1',texto,otra_dx=True)
        self.assertEqual(d['H'],['las condes'])
        self.assertEqual(d['E'],['vitacura'])
        self.assertEqual(len(ao),8)
        self.assertTrue(all('VITACURA' in t and afirmadas(t) for t in ao.values()))
        self.assertFalse(afirmadas('NO APLICA'))
        d, q, ao=variar('CO-380-01','G1','')
        self.assertTrue(all(not afirmadas(t) for t in ao.values()))

    def test_dos_conjuntos_y_una_comuna_ausente(self):
        literal='En topología basal se afecta a VITACURA, pero al momento de la falla se afectaron VITACURA; RENCA.'
        d,q,ao=variar('CO-338-01','G1',literal,listado='VITACURA;RENCA')
        self.assertEqual(d['H'],d['C'])
        self.assertTrue(any(x['comuna']=='RENCA' and x['tipo']=='Afectación informada ausente' for x in q.values()))
        self.assertTrue(all('RENCA' in ' '.join(afirmadas(t)) for t in ao.values()))
        self.assertTrue(all('habitualmente' in t for t in ao.values()))

    def test_camilia_parcial(self):
        d,q,ao=variar('CO-338-01','G1','Habitualmente abastecemos VITACURA y LO BARNECHEA. '
                     'Confirmamos afectación en VITACURA; la revisión de LO BARNECHEA sigue pendiente.')
        self.assertEqual(set(d['H']),{'vitacura','lo barnechea'})
        self.assertFalse(d['E exhaustiva'])
        self.assertEqual({x['comuna'] for x in q.values()},{'LO BARNECHEA'})
        self.assertTrue(all('VITACURA' in ' '.join(afirmadas(t)) for t in ao.values()))
        self.assertTrue(all('no resultó afectada' not in t and 'únicamente' not in t for t in ao.values()))

    def test_retractación_y_alcance_horario(self):
        d,_,ao=variar('CO-153-01','G3','Se rectifica la justificación seleccionada: la comuna MAULE sí resultó '
                     'afectada durante el evento; el respaldo de ausencia no es válido.')
        self.assertEqual(d['curso'],'Manual')
        self.assertTrue(all('no resultó afectada' not in ao[c] for c in ('C25-0770','C25-0773')))
        d,_,ao=variar('CO-217-01','G3','El respaldo de ausencia de SAN JOSE DE MAIPO aplica exclusivamente a los '
                     'registros de LLUTA con disponibilidad 25-02-2025 16:50. Para los registros con disponibilidad '
                     '26-02-2025 08:21 la revisión sigue pendiente; esta respuesta no les es aplicable.')
        self.assertEqual(len(d['C25 acreditados']),6)
        self.assertEqual(set(d['reservas']),{'C25-7146','C25-7150','C25-7152','C25-7153'})
        self.assertTrue(set(d['reservas']).isdisjoint(ao))

    def test_validación_av_pertenencia_formato_y_ausencia(self):
        relaciones={'C25-1':{'CO-380'},'C25-2':{'CO-217'}}
        for incorrecto in ('Gestión CO: C25-1','G2 histórico: GC-11','CO-385','CO-217','CO-380 | CO-380'):
            with self.subTest(incorrecto=incorrecto), self.assertRaises(ValueError):
                validar_av('C25-1',incorrecto,relaciones)
        validar_av('C25-1','CO-380',relaciones)
        validar_av('C25-2','CO-217',relaciones)
        validar_av('C25-4631',None,relaciones)


class CortesV5(TestCase):
    @classmethod
    def setUpClass(cls):
        if not environ.get('H21_V5_PRODUCTOS') or not environ.get('H21_V5_EVIDENCIA'):
            raise SkipTest('Indicar productos y evidencia de ejecución de Comunas V5')
        cls.productos=Path(environ['H21_V5_PRODUCTOS'])
        cls.ev=Path(environ['H21_V5_EVIDENCIA'])
        cls.censo=json.loads((cls.ev/'censo-v5.json').read_text())
        cls.plan=json.loads((cls.ev/'plan-v5.json').read_text())['C25']
        cls.bd=leer_02a(cls.productos/LIGERA)

    def test_C25_coexistencias_y_reserva(self):
        self.assertEqual(self.bd['C25-4631']['AO'],'NO APLICA')
        self.assertIsNone(self.bd['C25-4631']['AV'])
        self.assertEqual(self.plan['C25-4631']['referencias históricas'][0]['Referencia'],'GC-AF5D72D545')
        self.assertIn('SAN MIGUEL', self.bd['C25-4131']['AO'])
        for c in ('C25-0908','C25-0909'):
            self.assertNotIn('Comentario CEN',self.bd[c]['AO'])
            self.assertIn('CHILLAN VIEJO',self.bd[c]['AO'])
        self.assertIn('RIO NEGRO',self.bd['C25-7192']['AO'])
        self.assertNotIn('RIO NEGRO',self.bd['C25-7192']['AO'].split('La Empresa Distribuidora informa que ')[-1])
        self.assertIn('LLAI LLAY',self.bd['C25-7177']['AO'])
        for n in range(4801,4806):
            x=self.bd[f'C25-{n}']
            self.assertEqual(x['BC'],'Manual')
            self.assertIn('no se pronuncia',x['AO'])
            self.assertIsNone(x['AV'])
        self.assertEqual(self.bd['C25-0181']['AO'],'NO APLICA')
        self.assertEqual(self.bd['C25-0181']['BE'],'NO APLICA')
        self.assertEqual(self.bd['C25-1706']['AV'],'CO-850')

    def test_auditor_independiente_y_retiros(self):
        o=json.loads((self.ev/'cotejo-independiente-v5.json').read_text())['resumen']
        self.assertEqual(o['C25 Enel corroborados'],187)
        self.assertEqual(o['C25 Enel inventario'],187)
        self.assertTrue(o['identidad inventario 1038'])
        for k in ('AV divergencias','clave fuera de alcance','G3 pares sin prueba semántica','censo o BE divergentes'):
            self.assertEqual(o[k],0,k)

    def test_integridad_negativa(self):
        correctas={c:set(r['AV'].split(' | ')) for c,r in self.bd.items() if r['AV']}
        with TemporaryDirectory() as tmp, Libro(self.productos/LIGERA) as l:
            h=l.hojas['BD Consolidado']
            x=l.parse(h)
            cambio_en(filas(x)[5],{'D':999999})
            salida=Path(tmp)/'negativo.xlsx'
            empaquetar(l,salida,{h:bytes_xml(x)})
            with self.assertRaisesRegex(ValueError,'protegidas'):
                integridad(V4/LIGERA,salida,self.plan,correctas)

    def test_libro_maestro_y_consultas(self):
        m=load_workbook(self.productos/MAESTRO)
        s=m['Comunas']
        fs={r[0].value:r for r in s.iter_rows(min_row=2)}
        self.assertEqual(len(fs),857)
        self.assertTrue(all(not r[6].hyperlink and r[6].alignment.wrap_text for r in fs.values()))
        self.assertIn('8 C25',fs['CO-380'][6].value)
        self.assertIn('respaldo de afectación excepcional de VITACURA',fs['CO-380'][6].value)
        self.assertEqual(fs['CO-378'][4].value,'Manual')
        self.assertIn('pendiente',fs['CO-378'][6].value.lower())
        m.close()
        m=load_workbook(self.productos/NUEVAS)
        self.assertEqual(m.sheetnames,[HABITUAL,FORMULARIO])
        c=Counter(r[33] for r in m[FORMULARIO].iter_rows(min_row=6,max_col=34,values_only=True))
        self.assertEqual(c,{'Faltante':23,'Sobrante':6,'Seguimiento documental':2})
        m.close()
