"""Lectura integral de la evidencia para las decisiones posteriores a la auditoría."""
from datetime import datetime
import re

from openpyxl.utils.datetime import to_excel


from hito1.diagnostico import normalizar
from .comentarios_co import municipios
from .comunas import Comunas, alcance_g3a, leer_g1

FECHA = r'\d{2}[-/]\d{2}[-/]\d{4}'
INSTANTE = FECHA + r'\s+\d{1,2}:\d{2}(?::\d{2})?'


def leer_listado(t,catalogo,carta):
    h,e,neg,completo,fund,meta,reserva=leer_g1(t,catalogo,carta)
    fuente=t['fuentes'][0] if len(t['fuentes'])==1 else {}
    texto=fuente.get('comentario') or ''
    if not isinstance(texto,str):
        return h,e,neg,completo,fund,meta,reserva
    positivo=set()
    negativo=set()
    for sección in re.split(r'[.;\n]+',texto):
        seccion=normalizar(sección.replace(",", " separadorcomaco ")).replace(" separadorcomaco ", ", ")
        m=re.fullmatch(r'(?:habitualmente abastecemos|abastecemos habitualmente) (.+)',seccion)
        if m:
            listado=municipios(m[1],catalogo)
            if listado:
                h=listado
                fund='Listado habitual explícito en comentario'
                completo=False
            else:
                reserva='El alcance del listado habitual explícito requiere homologación'
        n=re.search(r'\b(?:se descarta|no hubo) afectacion en (?:la comuna de |las comunas de )?(.+)$',seccion)
        a=re.search(r'\b(?:se confirma|confirmamos|se ratifica|se informa) afectacion(?: efectiva)? en (?:la comuna de |las comunas de )?(.+)$',seccion)
        b=re.search(r'\b(?:durante el evento|al momento de la falla) result[oó] afectad[ao] (?:tambien )?(?:la comuna(?: de)? )?(.+)$',seccion)
        if n:
            negativo |= municipios(n[1],catalogo)
        elif a or b:
            pertinente=municipios((a or b)[1],catalogo)
            if pertinente:
                positivo |= pertinente
            else:
                reserva='Afectación material declarada sin comuna inequívoca'
    # La lectura anterior capturaba el sustantivo dentro de una negación.
    e=(e-negativo)|positivo
    neg |= negativo
    if e&neg:
        reserva='Afirmación y negación de afectación para la misma comuna'
    elif reserva=='Afirmación y negación de afectación para la misma comuna':
        reserva=None
    for oración in (texto,):
        if re.search(r'\b(?:topol[oó]gica|configuraci[oó]n|cobertura)\b',oración,re.I) and re.search(
            r'\bvigentes?\b.*\bal 25[-/]02[-/]2025\b',oración,re.I
        ):
            meta={**meta,'temporalidad':'Cobertura expresamente referida al 25-F','vigencia técnica':'2025-02-25',
                  'fuente temporal':fuente.get('fuente')}
    return h,e,neg,completo,fund,meta,reserva


def comentarios(respuestas):
    return [v[2] for r in respuestas for v in r.get('Datos alineados',[])
            if isinstance(v[2],str) and normalizar(v[0]).startswith(('comentario','observacion'))]


def restringir(respuestas):
    textos=comentarios(respuestas)
    restricciones=[t for t in textos if re.search(r'\b(?:exclusivamente|solo|solamente|no les es aplicable|revision sigue pendiente)\b',normalizar(t))]
    if not restricciones:
        return True,[]
    horas=[]
    for t in restricciones:
        for sección in re.split(r'[.;\n]+',t):
            if not re.search(r'\b(?:aplica exclusivamente|solo aplica|aplica solo|aplica solamente)\b',normalizar(sección)):
                continue
            for h in re.findall(INSTANTE,sección):
                h=h.replace('/','-')
                horas.append(to_excel(datetime.strptime(h,'%d-%m-%Y %H:%M:%S' if h.count(':')==2 else '%d-%m-%Y %H:%M')))
    return False,horas


class ComunasV4(Comunas):
    leer_listado=staticmethod(leer_listado)

    def retractada(self,respuestas,comuna):
        for t in comentarios(respuestas):
            n=normalizar(t)
            retracta=re.search(r'\b(?:rectifica|retracta|revoca|no (?:es valido|aplica))\b',n)
            afectada=re.search(r'\b(?:si resulto afectad[ao]|respaldo de ausencia no es valido)\b',n)
            if retracta and afectada and re.search(r'\b'+re.escape(comuna)+r'\b',n):
                return True
        return False

    def alcance_especial(self,grupo,universo,declarados,comuna,respuestas):
        general,horas=restringir(respuestas)
        instantes={self.filas[c]['V'] for c in universo if self.filas[c].get('V') is not None
                   and any(abs(float(self.filas[c]['V'])-h)*86400<=1 for h in horas)}
        return alcance_g3a(grupo,universo,self.filas,declarados,comuna,general,instantes)
