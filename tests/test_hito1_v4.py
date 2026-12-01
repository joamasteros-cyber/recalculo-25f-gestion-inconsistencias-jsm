from collections import Counter
from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lxml import etree as X

from hito1.conciliacion_v4 import EXCLUIDO, candidatos_editados
from hito1.consolidado_v4 import trasladar_formula
from hito1.diagnostico import INSUF, MANUAL, diagnosticar_fila, fecha, identidad
from hito1.identificadores import REGISTRO_V4
from hito1.inventario import inventariar
from hito1.plantillas import SS


class Hito1V4(unittest.TestCase):
    def test_excluye_integral_antes_de_abrirlo(self):
        with TemporaryDirectory() as d:
            raiz = Path(d)
            excluido = raiz/EXCLUIDO
            excluido.parent.mkdir(parents=True)
            excluido.write_bytes(b'Este contenido nunca se intenta leer como Excel')
            incluido = excluido.parent/'Enel_Mecanismos_de_Recuperacion.xlsx'
            incluido.write_bytes('archivo específico'.encode())
            fuentes, errores = inventariar(raiz,{EXCLUIDO})
            self.assertFalse(errores)
            self.assertEqual([x.localizador for x in fuentes],[incluido.relative_to(raiz).as_posix()])

    def test_alimentador_ajeno_se_concilia_antes_de_pedir_listado(self):
        v = {10:'N/A',11:'No corresponde a un alimentador de CGE'}
        alertas = set()
        salida = diagnosticar_fila('G1','2',v.get,v.__contains__,{},alertas)
        self.assertEqual(salida[:3],(MANUAL,'Conciliar atribución del alimentador',[]))
        self.assertIn('Atribución del alimentador cuestionada',alertas)
        v[11] = 'No corresponde a la comuna consultada'
        self.assertEqual(diagnosticar_fila('G1','2',v.get,v.__contains__,{},set())[0],INSUF)

    def test_recupera_solo_una_consulta_acreditada(self):
        emitida = [None]*25
        a = {0:483,1:'BA S/E DIEGO DE ALMAGRO 23KV',2:2476,3:'PA S/E DIEGO DE ALMAGRO E3',
             15:85,16:'CGE SA',24:'2025-02-25 16:10:00'}
        for i,v in a.items():
            emitida[i] = v
        entrada = {**a,4:'Inca de Oro',15:247}
        r = {'fila':'7','id_consulta':'DXQ-prueba'}
        opciones = [r]
        indice = {7:emitida}
        def evaluar():
            return candidatos_editados('RE','1','x/CGE_Alimentadores Resp.CGE.xlsx',entrada.get,
                                       opciones,indice,identidad,fecha)[0]
        self.assertEqual(evaluar(),[r])
        entrada[2] = 900
        self.assertEqual(evaluar(),[])
        entrada[2] = 2476
        opciones.append({'fila':'7','id_consulta':'DXQ-distinto'})
        self.assertEqual(evaluar(),[])

    def test_referencia_local_trasladada_y_formula_cruzada_con_cache(self):
        def celda(texto):
            c = X.Element(SS+'c',r='H7')
            X.SubElement(c,SS+'f').text = texto
            X.SubElement(c,SS+'v').text = '2.5'
            return c
        local = celda('(I7-G7)*24')
        self.assertEqual(trasladar_formula(local,'H123',{6:6,8:8}),'trasladada')
        self.assertEqual(local.findtext(SS+'f'),'(I123-G123)*24')
        self.assertEqual(local.findtext(SS+'v'),'2.5')
        riesgo = celda('SUM(I6:I8)')
        self.assertEqual(trasladar_formula(riesgo,'H123',{8:8}),'caché')
        self.assertIsNone(riesgo.find(SS+'f'))
        self.assertEqual(riesgo.findtext(SS+'v'),'2.5')

    def test_registro_v4_permanece_univoco_y_ordenado_por_eje(self):
        with REGISTRO_V4.open(encoding='utf-8',newline='') as f:
            filas=list(DictReader(f))
        self.assertEqual(Counter(a['tipo'] for a in filas),{'DXI':2227,'DXQ':2378})
        for c in ('histórico','V3','operativo'):
            self.assertEqual(len({a[c] for a in filas}),len(filas))
        for p, n, dig in [('AL',55,3),('CO',939,3),('ME',1135,4),('SE',5,3),('LD',93,3)]:
            self.assertEqual([a['operativo'] for a in filas if a['tipo']=='DXI' and a['operativo'].startswith(p+'-')],
                             [f'{p}-{i:0{dig}d}' for i in range(1,n+1)])
