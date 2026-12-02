"""Controles de negocio, 02A, 03 y formulario del Hito 2.1."""
from copy import deepcopy
import json
from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import SkipTest, TestCase

from openpyxl import load_workbook

from hito1.exportacion_v7 import contrato_co_desarrollo, preflight_co_desarrollo
from hito1.motor_v6 import LIGERA, Libro, bytes_xml, celdas, filas
from hito2.base_comun import aplicar, reempaquetar, traza
from hito2.comentarios_co import componer_co, preparar_g2, preparar_g3
from hito2.comunas import AUTO, alcance_g3a, comparacion, leer_g1
from hito2.libros_co import FORMULARIO, HABITUAL, NUEVAS, pregunta


class Semantica(TestCase):
    catalogo={x:x.upper() for x in ('vitacura','lo barnechea','las condes','quinta normal','renca',
                                   'santiago','curico','romeral','puchuncavi','la calera','caldera','talca',
                                   'rio claro','coihueco','osorno','puerto varas','iquique','alto hospicio')}
    carta={'temporalidad':'Estado basal actual declarado por Enel','vigencia técnica':'No informada'}

    def g1(self, id_='CO-338-01', listado='VITACURA', comentario=None, h=None):
        r={'ID consulta':id_,'H':h or ['vitacura'],'fuentes':[
            {'literal':listado,'comentario':comentario,'fuente':'Cartas/Enel/Enel_Comunas.xlsx › Hoja!3'}]}
        return leer_g1(r,self.catalogo,self.carta)

    def test_g1_homologación_y_opcionales(self):
        h,e,aus,completo,fund,meta,res=self.g1(listado='CURICÓ Y ROMERAL',h=['curico','romeral'])
        self.assertEqual(h,{'curico','romeral'})
        self.assertFalse(comparacion(h,e,{'curico','romeral'},aus,completo))
        self.assertIsNone(res)
        self.assertEqual(meta['vigencia técnica'],'No informada')

    def test_g1_adición_exclusión_y_separación(self):
        h,e,aus,completo,_,_,res=self.g1(comentario=(
            'Además de la comuna afectada al momento de la falla, en topología basal se afecta también a LO BARNECHEA. Se adjunta respaldo.'))
        self.assertIsNone(res)
        self.assertEqual(comparacion(h,e,{'vitacura'},aus,completo),[('Faltante','lo barnechea',True)])
        h,e,aus,completo,_,_,res=self.g1(listado='LAS CONDES;VITACURA',comentario=(
            'Al momento de la falla se afectó a VITACURA, comuna que normalmente no pertenece a topología basal.'))
        self.assertEqual((h,e,completo),({'las condes'},{'vitacura'},False))
        self.assertEqual(comparacion(h,e,{'vitacura','las condes'},aus,completo),[('Sobrante','vitacura',True)])
        h,e,aus,completo,_,_,res=self.g1(listado='QUINTA NORMAL;SANTIAGO',comentario=(
            'En topología basal se afecta a QUINTA NORMAL; RENCA, pero al momento de la falla se afectaron QUINTA NORMAL; SANTIAGO.'))
        self.assertEqual(h,{'quinta normal','renca'})
        self.assertEqual(e,{'quinta normal','santiago'})
        self.assertEqual(comparacion(h,e,{'quinta normal','santiago'},aus,completo),
                         [('Faltante','renca',True),('Sobrante','santiago',True)])

    def test_g1_parcial_positiva_y_ausencia(self):
        h,e,aus,ok,_,_,res=self.g1(listado='VITACURA; LO BARNECHEA',h=['vitacura','lo barnechea'],
              comentario='Habitualmente abastecemos VITACURA y LO BARNECHEA. Confirmamos afectación en VITACURA; la revisión de LO BARNECHEA sigue pendiente.')
        self.assertFalse(ok)
        self.assertEqual(h,{'vitacura','lo barnechea'})
        self.assertEqual(comparacion(h,e,{'vitacura'},aus,ok),[('Faltante','lo barnechea',False)])
        self.assertEqual(comparacion({'vitacura'},{'renca'},{'vitacura'},set(),False),
                         [('Afectación informada ausente','renca',False)])
        self.assertEqual(comparacion({'vitacura','renca','santiago'},{'vitacura'},{'vitacura'},{'renca'},False),
                         [('Faltante','renca',True),('Faltante','santiago',False)])
        self.assertIn('Confirmar si',pregunta({'tipo':'Faltante','comuna':'RENCA','temporalidad':self.carta['temporalidad']}))

    def test_g1_negaciones_reales_y_notas(self):
        for n in ('VITACURA no pertenece al listado habitual.','VITACURA no se abastece habitualmente desde este alimentador.'):
            self.assertTrue(self.g1(comentario=n)[-1])
        self.assertIsNone(self.g1(comentario='Se adjunta respaldo.')[-1])

    def test_g3a_dos_grupos_y_reserva_parcial(self):
        bd={'C1':{'V':1,'Z':'ARICA'},'C2':{'V':1,'Z':'ARICA'},'C3':{'V':2,'Z':'ARICA'}}
        self.assertEqual(alcance_g3a(set(bd),set(bd),bd,{'arica'},'santiago',True),set(bd))
        self.assertEqual(alcance_g3a({'C1','C2'},set(bd),bd,{'arica'},'santiago',False,{1}),{'C1','C2'})
        self.assertFalse(alcance_g3a({'C1'},set(bd),bd,{'arica'},'santiago',False,{1}))
        self.assertFalse(alcance_g3a(set(bd),set(bd),bd,{'arica'},'arica',True))

    def test_g3_por_destino_conserva_literal(self):
        r='Respecto a la falta de la comuna TALCA la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red.'
        self.assertEqual(preparar_g3(r,'talca','topológica',self.catalogo),('Ratificación',None,r))
        for a in (r,'NO APLICA',None,''):
            op,idx,msg=preparar_g3(a,'rio claro','topológica',self.catalogo)
            self.assertEqual(op,'Incorporación')
            x=componer_co(a,[{'grupo':'G3','causal':'topológica','acción':op,'comuna':'rio claro'}],self.catalogo)
            self.assertIn('RIO CLARO',x)
            if a==r:
                self.assertTrue(x.startswith(r))

    def test_g3_07_y_08_protegen_otras_comunas_y_orden(self):
        r='Respecto a la falta de las comunas TALCA, RIO CLARO, SANTIAGO la Empresa Distribuidora indica que esta situación es dependiente de la topología en la red.'
        a=[{'grupo':'G3','causal':causa,'acción':'Sustitución','comuna':co,'cláusula índice':0}
           for causa,co in [('CO-07','talca'),('CO-08','rio claro')]]
        out=componer_co(r,a,self.catalogo)
        self.assertEqual(out,componer_co(r,a[::-1],self.catalogo))
        self.assertIn('SANTIAGO la Empresa',out)
        self.assertIn('transferencias',out)
        self.assertIn('desactualizada',out)

    def test_g2_límite_cláusula_y_alias(self):
        r='Comentario CEN: Empresa Distribuidora informa comunas adicionales a las declaradas por Alimentador: LA CALERA, OSORNO.'
        self.assertEqual(preparar_g2(r,'caldera',self.catalogo)[0],'Observación ya ausente')
        self.assertEqual(preparar_g2(r,'caldera',self.catalogo,'LA CALERA')[:2],('Retiro G2',0))
        x=componer_co(r,[{'grupo':'G2','acción':'Retiro G2','cláusula índice':0,
                          'comuna':'caldera','literal acreditado':'la calera'}],self.catalogo)
        self.assertTrue(x.endswith('OSORNO.'))
        self.assertEqual(preparar_g2(None,'osorno',self.catalogo)[0],'Reserva')
        self.assertEqual(preparar_g2('La comuna sobrante OSORNO y una causa inseparable.','osorno',self.catalogo)[0],'Reserva')

    def test_aplicación_binaria_valor_original_y_reserva_mixta(self):
        fila={'antes':None,'después':'nuevo','acciones':[
            {'grupo':'G2','código':'CO-09','curso':AUTO,'acción':'Reserva'},
            {'grupo':'G3','código':'CO-06B','curso':AUTO,'acción':'Incorporación'}]}
        self.assertEqual(traza(fila),('G2 – CO-09 | G3 – CO-06B','Automático | Automático','APLICADO',None))
        fila['antes']=fila['después']='NO APLICA'
        self.assertEqual(traza(fila)[2:],('NO APLICADO','NO APLICA'))


class EjecucionReal(TestCase):
    @classmethod
    def setUpClass(cls):
        if not environ.get('H21_EVIDENCIA'):
            raise SkipTest('Indicar H21_EVIDENCIA y H21_PRODUCTOS para los ensayos integrados')
        cls.ev=Path(environ['H21_EVIDENCIA'])
        cls.final=Path(environ['H21_PRODUCTOS'])
        cls.ref=Path('resultados/hito1-v8-2-1')
        cls.det=json.loads((cls.ev/'detalle-co.json').read_text())
        cls.dx={x['ID consulta']:x for x in cls.det['diagnóstico por DXQ'].values()}
        cls.plan=json.loads((cls.ev/'plan-co.json').read_text())['plan por C25']
        cls.s=json.loads((cls.ev/'resumen-co.json').read_text())

    def test_universo_delta_y_desalitoral(self):
        self.assertEqual(len(self.dx),1057)
        self.assertEqual(self.s['recepción'],{'Acreditada':1055,'Pendiente':2})
        self.assertEqual(self.s['curso H2.1'],{'Automático':1049,'Manual':5,'Insuficiente':2,'Pendiente':1})
        for q,expected in [('CO-317-01',{'arica'}),('CO-834-01',{'algarrobo'}),('CO-835-01',{'algarrobo','casablanca'})]:
            d=self.dx[q]
            self.assertEqual(set(d['H']),expected)
            self.assertFalse(d['consultas adicionales'])
        self.assertEqual(self.dx['CO-317-01']['identidad']['Paño'],'23155')
        self.assertIn('52E5',self.dx['CO-317-01']['precisión separada'])
        self.assertEqual(self.dx['CO-834-01']['C25 acreditados'],['C25-4576'])

    def test_casuísticas_g1_y_nueva_gestión(self):
        for q,code in [('CO-001-01','CO-01'),('CO-338-01','CO-02'),('CO-380-01','CO-03'),
                       ('CO-435-01','CO-04'),('CO-296-01','CO-05'),('CO-305-01','CO-05')]:
            self.assertEqual(self.dx[q]['código'],code)
        self.assertIn('únicamente la comuna de VITACURA',self.plan['C25-2533']['después'])
        self.assertIn('figuran consumos de LAS CONDES y VITACURA',self.plan['C25-2639']['después'])
        self.assertIn('PERQUENCO',{q['comuna'] for q in self.det['consultas'].values()})
        self.assertNotIn('PERQUENCO',self.plan['C25-0548']['después'])

    def test_cge_alamos_flor_porvenir_y_red_pelarco(self):
        q=self.dx['CO-012-01']
        for c in q['C25 acreditados']:
            self.assertTrue(any(a['código']=='CO-06A' and a['acción']=='Ratificación' for a in self.plan[c]['acciones']))
        for c in ('C25-0770','C25-0773','C25-0771','C25-0772','C25-0774'):
            self.assertEqual(self.plan[c]['antes'],'NO APLICA')
            self.assertIn('MAULE',self.plan[c]['después'])
        p=self.plan['C25-2361']
        self.assertTrue(p['después'].startswith(p['antes']))
        self.assertIn('RIO CLARO',p['después'])
        self.assertEqual(self.plan['C25-1200']['después'].count('transferencias'),1)

    def test_g3a_alcances_y_homónimos(self):
        self.assertEqual(len(self.s['G3-A liberadas']),13)
        self.assertEqual(self.s['G3-A C25 únicos'],39)
        self.assertEqual(len(self.dx['CO-217-01']['C25 acreditados']),10)
        self.assertNotIn('C25-0015',self.plan)
        self.assertEqual(self.dx['CO-263-03']['C25 acreditados'],['C25-4432'])
        self.assertNotIn('C25-7086',self.dx['CO-010-01']['C25 acreditados'])
        self.assertIn('C25-7086',self.dx['CO-010-01']['reservas'])
        for c in self.dx['CO-850-01']['C25 acreditados']:
            actions=[a for a in self.plan[c]['acciones'] if a['código']=='CO-06A']
            self.assertTrue(actions and all(a['acción']=='Ratificación' for a in actions))

    def test_composición_g2_e_identidad_histórica(self):
        for a,municipio in [('C25-7299','TEMUCO'),('C25-7145','ARICA')]:
            f=self.plan[a]
            self.assertNotIn(municipio,f['después'])
            self.assertIn('referencial',f['después'])
            g2=next(a for a in f['acciones'] if a['grupo']=='G2')
            self.assertNotIn('DXQ',g2)
            self.assertTrue(g2['DXI'] and g2['Referencia'])
        for n in range(5499,5505):
            self.assertTrue(self.plan[f'C25-{n}']['después'].endswith('OSORNO.'))
        self.assertIn('RIO NEGRO',self.plan['C25-5157']['después'])
        self.assertEqual(self.plan['C25-5150']['antes'],self.plan['C25-5150']['después'])
        self.assertNotIn('C25-6320',self.plan)

    def test_manuales_e_insuficientes_no_escriben(self):
        for id_ in ('CO-054-01','CO-132-01','CO-255-01','CO-187-01','CO-209-01','CO-282-01','CO-285-01'):
            x=self.dx[id_]
            self.assertTrue(x['emisión']['formulario íntegro'])
            for c in x['C25 acreditados']:
                self.assertEqual(self.plan[c]['antes'],self.plan[c]['después'])
        v=self.dx['CO-282-01']
        self.assertEqual((v['curso'],v['recepción']),('Manual','Pendiente'))
        m=self.dx['CO-285-01']
        self.assertTrue(any(f[2]==0 for rr in m['respuestas'] for f in rr['Datos alineados'] if f[0].startswith('Cpph')))
        self.assertEqual(len(m['C25 acreditados']),3)

    def test_los_tres_libros_y_la_reejecución(self):
        self.assertEqual(self.s['primera pasada']['escrituras nuevas'],sum(x['antes']!=x['después'] for x in self.plan.values()))
        self.assertEqual(self.s['segunda pasada']['escrituras nuevas'],0)
        self.assertEqual(self.s['segunda pasada']['marcas conservadas'],self.s['C25 únicos con escritura'])
        self.assertEqual(self.s['maestro']['enlaces de casos'],2145)
        self.assertEqual(self.s['maestro']['columnas nuevas'],0)
        self.assertEqual(self.s['maestro']['hoja adicional'],'Casuísticas CO')
        w=load_workbook(self.final/NUEVAS)
        self.assertEqual(w.sheetnames,[HABITUAL,FORMULARIO])
        self.assertEqual(len(w[FORMULARIO].data_validations.dataValidation),3)
        self.assertEqual(w[FORMULARIO].max_row-5,self.s['formulario']['consultas únicas'])
        w.close()

    def test_preflight_contrato_alteración_y_conflicto(self):
        canon=self.ev/'canon-referencia.json'
        plan=self.ev/'plan-co.json'
        ref,f=self.ref/LIGERA,self.final/LIGERA
        ct=contrato_co_desarrollo(ref,canon,plan)
        self.assertTrue(preflight_co_desarrollo(ref,f,canon,plan,ct).aprobado)
        self.assertFalse(preflight_co_desarrollo(ref,f,canon,plan,{**ct,'esquema':'incompatible'}).aprobado)
        with TemporaryDirectory() as t, Libro(f) as l:
            w=l.hojas['BD Consolidado']
            doc=l.parse(w)
            filas(doc)[5].append(deepcopy(celdas(filas(doc)[5])['BA']))
            tmp=Path(t)/'alterada.xlsx'
            reempaquetar(f,tmp,{w:bytes_xml(doc)})
            self.assertFalse(preflight_co_desarrollo(ref,tmp,canon,plan,ct).aprobado)
            with self.assertRaises(ValueError):
                aplicar(ref,tmp,Path(t)/'reescrita.xlsx',self.plan)
