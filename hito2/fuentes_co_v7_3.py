"""Fija las fuentes de presentación por ficha, consulta y ámbito de cálculo."""
from collections import defaultdict
from contextlib import closing
from pathlib import Path
import json
import re

from openpyxl import load_workbook

from hito1.canon_v821 import PAQUETE
from hito1.diagnostico import normalizar
from hito1.motor_v6 import LIGERA, Libro, archivo_sha
from hito1.reportes import CONSOLIDADO
from .comunas import contexto
from .ejecutar_comunas_v7_1 import json_zip
from .ejecutar_comunas_v7_2 import verificar_binario
from .libros_co import EVIDENCIA, FORMULARIO, HABITUAL, NUEVAS
from .revision_co_v7 import comuna, conjunto, episodio

RAÍZ = Path('resultados')
ENTRADA = RAÍZ/'hito2-1-comunas-v7-2'
DATOS = Path('datos')
H1 = RAÍZ/'hito1-v8-2-1'
MANIFIESTO = Path('manifiestos/hito2-1-comunas-v7-2.json')
COLUMNAS = set('A B D E G H I U V Z AG AH AI BA AO AV BB BC BD BE'.split())
SIN_COMUNA = {'','n a','sin informacion','sin identificar','no informado','no aplica','n/a'}


def alcance(r):
    return contexto(r),episodio(r)


def normalizadas(valores):
    return sorted({n for z in valores if z and (n:=comuna(z)) not in SIN_COMUNA})


def leer_base(path):
    with Libro(path) as l:
        return {v['BA']:v for n,v in l.stream('BD Consolidado',cols=COLUMNAS) if n>=5}


def por_clave(bd):
    grupos = defaultdict(list)
    vinculadas = defaultdict(list)
    nombres_z = defaultdict(set)
    for c,r in bd.items():
        grupos[alcance(r)].append(c)
        if r.get('Z'):
            nombres_z[comuna(r['Z'])].add(str(r['Z']).upper())
        for co in (r.get('AV') or '').split(' | '):
            if co:
                vinculadas[co].append(c)
    return grupos,vinculadas,nombres_z


def por_co(filas, campo):
    ix = defaultdict(list)
    for r in filas:
        for co in str(r[campo] or '').split(' | '):
            if co:
                ix[co].append(r)
    return ix


def historial(corte, archivo):
    return json_zip(RAÍZ/f'hito2-1-comunas-{corte}'/EVIDENCIA,archivo)


def cotejar_fuentes(datos, diagnósticos, propuestas):
    """Coteja ubicaciones y literales contra las planillas originales, agrupando sus lecturas."""
    solicitudes = defaultdict(lambda: defaultdict(set))
    for q in diagnósticos:
        for f in q['fuentes']:
            ruta,loc = f['fuente'].split(' › ',1)
            hoja,n = loc.rsplit('!',1)
            solicitudes[ruta][hoja].add(int(n))
    for prop in propuestas:
        solicitudes[prop['ruta fuente']][prop['hoja']].add(prop['fila'])
    originales = {}
    hashes = {}
    for nombre,hojas in sorted(solicitudes.items()):
        ruta = datos/nombre
        hashes[nombre] = archivo_sha(ruta)
        with closing(load_workbook(ruta,read_only=True,data_only=True)) as w:
            for hoja,ns in hojas.items():
                for n,r in enumerate(w[hoja].iter_rows(min_row=min(ns),max_row=max(ns),values_only=True),min(ns)):
                    if n in ns:
                        originales[f'{nombre} › {hoja}!{n}'] = [x for x in r if x is not None]
    discrepancias = []
    for q in diagnósticos:
        for f in q['fuentes']:
            celdas = originales[f['fuente']]
            claves = {normalizar(x) for x in celdas}
            faltan = [f[k] for k in ('literal','comentario') if f.get(k) and normalizar(f[k]) not in claves]
            if faltan:
                discrepancias.append({'CO':q['ID común'],'consulta':q['ID consulta'],'fuente':f['fuente'],
                                      'literales no localizados':faltan})
    return originales,hashes,discrepancias


def consolidado(path):
    salida = {}
    with Libro(path) as libro:
        for hoja in libro.hojas:
            if hoja.lower() not in ('comunas sin registro previo','comunas con registro previo'):
                continue
            for n,r in libro.stream(hoja):
                ids = [x for x in r.values() if isinstance(x,str) and re.fullmatch(r'CO-\d{3}-\d{2}',x)]
                for id_ in ids:
                    if id_ in salida or id_.rsplit('-',1)[0] not in r.values():
                        raise ValueError(f'Localizador no inequívoco en el consolidado: {id_}')
                    salida[id_] = {'hoja':hoja,'fila':n,'H emitida':r.get('AA') if ' con ' in hoja else None,
                                   'literal 01':r.get('AD') if ' con ' in hoja else r.get('L'),
                                   'listado 01':r.get('K') if ' sin ' in hoja else None}
    return salida


def leer_complementario(path):
    with Libro(path) as w:
        h = [dict(r,fila=n) for n,r in w.stream(HABITUAL,cols=set('A C D E F G H K L N O P Q R S T U V W X Y AF'.split())) if n>=2]
        q = [dict(r,fila=n) for n,r in w.stream(FORMULARIO,cols=set('A C E P Q AA AB AC AD AE AF AG AH'.split())) if n>=6]
    return por_co(h,'K'),por_co(q,'AE')


def claves_habitual(r):
    return tuple(str(r.get(k)) for k in 'NOPQ')+(normalizar(r.get('R')),)


class Fuentes:
    def __init__(self,v72=ENTRADA,datos=DATOS):
        m = json.loads(MANIFIESTO.read_text())['productos cotejados por descarga']
        for nombre,x in m.items():
            verificar_binario(v72/nombre,x['SHA-256'])
        self.v72 = v72
        self.b = leer_base(v72/LIGERA)
        self.h1 = leer_base(H1/LIGERA)
        if len(self.b)!=7656 or self.b.keys()!=self.h1.keys():
            raise ValueError('Universo C25 divergente del corte aprobado')
        self.grupos,self.vínculos,self.nombres = por_clave(self.b)
        base = historial('v5','casos-v5.json')['diagnóstico por DXQ']
        self.qs = defaultdict(list)
        self.emitidas = consolidado(v72/CONSOLIDADO)
        canon = json_zip(H1/PAQUETE,'canonico/diagnostico-vigente.json')
        canónicas = {q['DXQ']:q for q in canon['consultas'] if q.get('Número eje')=='2'}
        for dxq,q in sorted(base.items(),key=lambda x:x[1]['ID consulta']):
            qc = canónicas[dxq]
            if qc['ID consulta']!=q['ID consulta'] or q['ID consulta'] not in self.emitidas or not q['DXI'] in qc['padres']:
                raise ValueError(f'Identidad de consulta divergente: {dxq}')
            self.qs[q['ID común']].append(q)
        if set(self.emitidas)!={q['ID consulta'] for q in base.values()} or len(base)!=1057:
            raise ValueError('Universo DXQ distinto en canon, evidencia o en el consolidado')
        self.propuestas = {p['consulta']:p for p in historial('v5','propuestas-v5.json')['propuestas']}
        self.originales,self.hashes,self.hallazgos = cotejar_fuentes(datos,base.values(),self.propuestas.values())
        self.plan = historial('v5','plan-v5.json')['C25']
        self.censo = historial('v7','censo-v7.json')
        self.altas = historial('v7-1','cambios-por-C25.json')
        self.pendientes = json_zip(v72/EVIDENCIA,'preguntas-manuales-v7-2.json')
        self.resuelta = json_zip(v72/EVIDENCIA,'pregunta-territorial-resuelta.json')
        self.retiros = historial('v7-1','consultas-retiradas.json')
        self.g2 = {x['ID CO']:x for x in historial('v7-1','registro-g2-v7-1.json')}
        self.internos = {x['ID CO']:x for x in historial('v7-1','fichas-internas-v7-1.json').values()}
        self.históricos = {x['C25']:x for x in historial('v7-1','históricos-v7-1.json')}
        self.rectificaciones = por_co(historial('v7','CO-08-v7.json')['censo H'],'ID CO')
        self.coberturas = por_co(historial('v7','CO-08-v7.json')['nuevas coberturas'],'ID CO')
        self.co02 = por_co(historial('v7','CO-02-v7.json'),'CO')
        self.g3_extra = por_co(historial('v6','correspondencias-g3-v6.json'),'destino')
        self.habituales,self.gestiones = leer_complementario(v72/NUEVAS)
        self.motivos = defaultdict(list)
        for x in self.hallazgos:
            self.motivos[x['CO']].append(x)
        self.gestiones_por_id = {r.get('AF') or r['AE']:r for rs in self.gestiones.values() for r in rs}
        if len(self.gestiones_por_id)!=175 or len(self.retiros)!=8 or self.retiros.keys()&self.gestiones_por_id.keys():
            raise ValueError('Cambió el inventario de gestiones complementarias')

    def nombres_co(self,cs):
        # La normalización se usa para comparar. La presentación conserva el nombre físico o aprobado.
        preferidos = {'llay llay':'LLAY LLAY','trehuaco':'TREHUACO','niquen':'ÑIQUEN',
                     'vina del mar':'VIÑA DEL MAR'}
        return [preferidos.get(c, next(iter(self.nombres[c])) if len(self.nombres[c])==1 else c.upper())
                for c in normalizadas(cs)]

    def consultas(self,co,cs):
        extras = {j for x in self.g3_extra[co] if x['C25'] in cs for j in x['consultas']}
        return [q for q in self.qs[co] if set(q['C25 acreditados'])&cs or q['ID consulta'] in extras]

    def habitual_emitida(self,qs):
        return normalizadas(c for q in qs for c in conjunto(self.emitidas[q['ID consulta']]['H emitida']))

    def fuente_detalle(self,q):
        return {
            'DXI':q['DXI'],'DXQ':q['DXQ'],'ID consulta':q['ID consulta'],'clasificación':q['código'],
            'recepción':q['recepción'],'identidad emitida':q['identidad'],'emisión y consolidado':self.emitidas[q['ID consulta']],
            'respuestas':[dict(f,**{'SHA-256':self.hashes[f['fuente'].split(' › ',1)[0]]}) for f in q['fuentes']],
            'relaciones canónicas':[{k:x.get(k) for k in ('referencia_C25','rol','estado vínculo','verificación')}
                                    for x in q['vínculos canónicos']],
            'C25 acreditados':q['C25 acreditados'],'reservas':q['reservas'],
        }
