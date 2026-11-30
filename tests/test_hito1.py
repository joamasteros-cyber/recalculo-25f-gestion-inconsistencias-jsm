from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from openpyxl import Workbook, load_workbook

from hito1.base import COLUMNAS, editar_copia
from hito1.diagnostico import AUTO, INSUF, MANUAL, PENDIENTE, diagnosticar_fila, indice_encabezados
from hito1.inventario import Fuente, agrupar_por_hash, miembros_zip
from hito1.reportes import DEFINICIONES, excel_reportes, matriz


class InventarioTest(unittest.TestCase):
    def test_zip_y_duplicados(self):
        archivo = BytesIO()
        with ZipFile(archivo, 'w') as z:
            z.writestr('informe.pdf', b'ok')
            z.writestr('../escape', b'no')
        miembros, excepciones = miembros_zip(archivo.getvalue())
        self.assertEqual(miembros, [('informe.pdf', b'ok')])
        self.assertEqual(excepciones[0][0], '../escape')
        a = Fuente('carta.pdf', 'x', '.pdf', b'ok')
        b = Fuente('zip!/informe.pdf', 'x', '.pdf', b'ok')
        self.assertEqual(agrupar_por_hash([a, b])[a.hash], [a, b])


class CriteriosTest(unittest.TestCase):
    def evaluar(self, tipo, eje, valores, modificados=None, catalogos=None):
        return diagnosticar_fila(tipo, eje, valores.get, (modificados or valores).__contains__,
                                  catalogos or {}, set())

    def test_selector_ausencia_vs_texto_y_espacio(self):
        v = {23: 'Sin clientes afectados', 9: 'COMUNA A'}
        self.assertEqual(self.evaluar('RE', '1', v, {23}, {23: {'sin clientes afectados'}})[0], AUTO)
        self.assertEqual(self.evaluar('RE', '1', {4: 'No existe alimentador CGE'})[0], MANUAL)
        self.assertEqual(self.evaluar('RE', '1', {9: 'COMUNA A'})[0], PENDIENTE)

    def test_consumo_real_cero_y_comuna_ficticia(self):
        v = {0: 1, 2: 2, 4: 'ALIMENTADOR', 5: 0, 6: '2025-02-25 15:16',
             8: '2025-02-25 16:16', 9: 'COMUNA A', 10: 'A', 20: 0}
        r = self.evaluar('RE', '1', v)
        self.assertEqual(r[0], INSUF)
        self.assertEqual(r[2], ['Comuna real'])
        v[9] = 'RANCAGUA'
        self.assertEqual(self.evaluar('RE', '1', v)[0], MANUAL)

    def test_mecanismo_ld_origen_y_columna_corrida(self):
        m = {11: 'LD', 16: '2025-02-25 16:16', 17: '2025-02-25 16:14', 22: 'Generación Local'}
        self.assertEqual(self.evaluar('A3', '3', m, {22}, {22: {'generacion local'}})[2],
                         ['Origen de generación local'])
        self.assertEqual(indice_encabezados(('', 'documento', 'pano'), ('documento', 'pano')), {1: 0, 2: 1})

    def test_reportes_identidad_brechas_y_extras(self):
        m = [
            {'DXQ': 'q1', 'Distribuidora': 'CGE', 'Eje': 'Comunas', 'Respuesta': AUTO, 'Alertas': ['X', 'X']},
            {'DXQ': 'q2', 'Distribuidora': 'CGE', 'Eje': 'Comunas', 'Respuesta': PENDIENTE, 'Alertas': []},
            {'DXQ': 'q3', 'Distribuidora': 'CEC', 'Eje': 'Alimentadores', 'Respuesta': INSUF, 'Alertas': ['X']},
        ]
        r = [{'Registro': 'r1', 'Distribuidora': 'CEC', 'Eje': 'Alimentadores',
              'Afectación real': True, 'Brechas': ['Comuna', 'Comuna'], 'Tipo cliente': 'LD'}]
        r.append({'Registro': 'r2', 'Distribuidora': 'EEC Colina', 'Eje': 'Información extraordinaria',
                  'Afectación real': False, 'Brechas': ['Comuna'], 'Tipo cliente': 'RE', 'Alertas': ['Alerta']})
        t = matriz(m, r)
        self.assertEqual(t[0][-1][1:4], (3, 2, 1))
        self.assertEqual(t[2][-1], ('Total', 2, 1, 0, 1, 0.5))
        self.assertIn(('CGE', 'Comunas', 'X', 1), t[4])
        self.assertEqual(t[5], [('CEC', 'Alimentadores', 'LD', 'Comuna', 1)])
        self.assertEqual(matriz(m, r, 'EEC Colina')[2][-1][-1], 'NO APLICA')
        with tempfile.TemporaryDirectory() as tmp:
            x = Path(tmp) / 'test.xlsx'
            excel_reportes(x, m, r)
            libro = load_workbook(x)
            try:
                self.assertEqual(libro['Datos auxiliares'].sheet_state, 'hidden')
                for i, (nombre, encabezados) in enumerate(DEFINICIONES, 1):
                    hoja = libro[f'R{i}']
                    self.assertEqual(hoja['A1'].value, nombre)
                    self.assertEqual(tuple(c.value for c in hoja[4]), encabezados)
                    self.assertLessEqual(hoja.max_column, 6)
                    self.assertIsNotNone(hoja['A2'].hyperlink)
                self.assertIn('COUNTIFS', libro['R1']['B5'].value)
                self.assertEqual(len(libro['R1'].data_validations.dataValidation), 1)
            finally:
                libro.close()

    def test_copia_base_conserva_fórmulas(self):
        with tempfile.TemporaryDirectory() as tmp:
            original, destino = [Path(tmp) / n for n in ('a.xlsx', 'b.xlsx')]
            libro = Workbook()
            hoja = libro.active
            hoja.title = 'Consolidado'
            hoja['A4'] = 'cabecera'
            hoja['A5'] = '=1+1'
            libro.create_sheet('Otra')['A1'] = '=2+2'
            libro.save(original)
            integridad = editar_copia(original, destino, {5: {'3': {'DXI-b', 'DXI-a'}}})
            copia = load_workbook(destino)
            try:
                self.assertEqual(copia['Consolidado']['A5'].value, '=1+1')
                self.assertEqual(copia['Otra']['A1'].value, '=2+2')
                self.assertEqual(copia['Consolidado']['D5'].value, 'DXI-a | DXI-b')
                self.assertEqual([c.value for c in copia['Consolidado'][4]][1:], list(COLUMNAS.values()))
                self.assertEqual(integridad['celdas agregadas'], 4)
            finally:
                copia.close()


if __name__ == '__main__':
    unittest.main()
