"""Insumos, evidencia y trazabilidad de las decisiones de negocio V8."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from openpyxl import load_workbook

from .motor_v6 import archivo_sha
from .diagnostico import normalizar


def localizador(r):
    return f"{r['Archivo']} › {r['Hoja']}!{r['Fila']}"


def literal(r, i):
    campos = r.get('Datos alineados', [])
    return campos[i][2] if i < len(campos) else None


def valor(r, i):
    campos = r.get('Datos alineados', [])
    if i >= len(campos):
        return None
    campo = campos[i]
    return campo[3] if campo[3] is not None else campo[2]


def representar(v):
    if hasattr(v,'isoformat'):
        try:
            return v.isoformat(sep=' ')
        except TypeError:
            return v.isoformat()
    return v


class Fuentes:
    def __init__(self, ruta):
        self.ruta = Path(ruta)
        self.huella = {}
        self.comprobadas = set()
        self.celdas = 0

    def archivo(self, nombre):
        p = self.ruta/nombre
        if not p.resolve().is_relative_to(self.ruta.resolve()) or p.name == 'Anexo_EAF089-2025.V4.xlsx':
            raise ValueError(f'Fuente fuera del alcance: {nombre}')
        if nombre not in self.huella:
            self.huella[nombre] = archivo_sha(p)
        return p

    @lru_cache(maxsize=64)
    def hoja(self, nombre, hoja, valores=False):
        wb=load_workbook(self.archivo(nombre),read_only=True,data_only=valores)
        try:
            return [None, *[tuple(map(representar,r)) for r in wb[hoja].values]]
        finally:
            wb.close()

    @lru_cache(maxsize=64)
    def columnas(self, archivo, hoja, nombres):
        filas=self.hoja(archivo,hoja)
        n=set(nombres)
        candidata=max(filas[1:16],key=lambda r:len(n&{normalizar(x) for x in r}))
        posiciones={}
        for k,x in enumerate(candidata):
            posiciones.setdefault(normalizar(x),[]).append(k)
        if any(len(posiciones.get(x,[]))!=1 for x in nombres):
            raise ValueError(f'Encabezados no unívocos en {archivo} › {hoja}')
        return [posiciones[x][0] for x in nombres]

    def confirmar(self, r):
        file, hoja, n = r['Archivo'], r['Hoja'], r['Fila']
        self.archivo(file)
        coordenada=(file,hoja,n)
        if coordenada in self.comprobadas:
            return
        celdas=self.hoja(file,hoja)[n]
        alineados=r['Datos alineados']
        if self.huella[file]!=r['SHA-256']:
            raise ValueError(f'Huella de fuente distinta: {file}')
        columnas=range(len(alineados)) if r['Eje']=='Alimentadores' else self.columnas(file,hoja,tuple(
            normalizar(x[0]) for x in alineados
        ))
        for i,x in zip(columnas,alineados):
            original=celdas[i] if i<len(celdas) else None
            if original==x[2] or original in ('',None) and x[2] in ('',None):
                continue
            if isinstance(original,str) and original.startswith('='):
                original=self.hoja(file,hoja,True)[n][i]
                if original==x[2]:
                    continue
            raise ValueError(f'Literal incoherente en {localizador(r)} campo {i+1}: {original!r} frente a {x[2]!r}')
        self.comprobadas.add(coordenada)
        self.celdas+=len(alineados)


class Trabajo:
    def __init__(self,canon,bd,fuentes,version="V8.1", lectura_integral=False):
        self.canon=canon
        self.bd=bd
        self.fuentes=fuentes
        self.version=version
        self.lectura_integral=lectura_integral
        self.reservas_contenido={}
        self.q={x['DXQ']:x for x in canon['consultas']}
        self.casos={x['DXI']:x for x in canon['casos']}
        self.r=defaultdict(list)
        self.candidatas=defaultdict(list)
        for x in canon['respuesta literal y excepciones']:
            if x.get('Datos alineados'):
                self.r[x['DXQ']].append(x)
                for candidato in x.get('Candidatos DXQ','').split(' | '):
                    if candidato and candidato!=x['DXQ']:
                        self.candidatas[candidato].append(x)
        self.preparacion={x['DXQ']:x for x in canon['preparación potencial por DXQ']}
        self.transiciones=[]
        self.tareas=defaultdict(list)

    def registrar(self, q, regla, tarea, fuentes, c25=(), clase=None, preparación=None, alcance=None, candidatos=()):
        q = self.q[q] if isinstance(q,str) else q
        antes=q['Respuesta']
        p0=self.preparacion.get(q['DXQ'],{}).get('estado','—')
        if clase:
            q['Respuesta']=clase
        if preparación:
            self.preparacion[q['DXQ']]={'DXQ':q['DXQ'],'ID consulta':q['ID consulta'],'Eje':q['Eje'],
                 'Dx':q['Distribuidora'],'IDs común':' | '.join(self.casos[x]['ID común'] for x in q['padres']),
                 'estado':preparación,'modo':f'Propuesta {self.version}, sin aplicación','motivo':tarea,'C25':' | '.join(sorted(c25))}
        q['Reglas']=sorted(set(q.get('Reglas',[]))|{regla})
        e={'DXQ':q['DXQ'],'ID consulta':q['ID consulta'],'DXI':q['padres'],
           'ID común':[self.casos[x]['ID común'] for x in q['padres']],'Eje':q['Eje'],
           'V7':antes,'V8':q['Respuesta'],'preparación anterior':p0,'preparación V8':preparación or p0,
           'regla':regla,'motivo y tarea':tarea,'fuentes':list(dict.fromkeys(fuentes)),'C25':sorted(c25),
           'C25 candidatos o contexto':sorted(candidatos),'alcance':alcance}
        self.transiciones.append(e)
        return e

    def reservar_contenido(self,q,regla,motivo,fuentes,alcance):
        transicion=self.registrar(q,regla,motivo,fuentes,clase='Manual',alcance=alcance)
        self.preparacion.pop(q['DXQ'],None)
        transicion['preparación V8']='Bloqueada'
        self.reservas_contenido[q['DXQ']]={**transicion,'estado':'Bloqueada'}
        self.tarea(q,motivo)
        return transicion

    def tarea(self,q,texto):
        for c in q['padres']:
            if texto not in self.tareas[c]:
                self.tareas[c].append(texto)
