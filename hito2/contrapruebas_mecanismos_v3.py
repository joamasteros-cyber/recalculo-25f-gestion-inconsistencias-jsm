"""Ejercicios de concurrencia e idempotencia sobre copias descartables."""

from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from hito1.exportacion_v6 import cambio_en
from hito1.motor_v6 import Libro, archivo_sha, bytes_xml, celdas, filas
from .base_comun import reempaquetar
from .base_mecanismos import indexar
from .fuentes_mecanismos import LIGERA, MAESTRO
from .libros_mecanismos_v3 import aplicar_ligera, aplicar_maestro
from .plan_mecanismos_v3 import leer_base


def comprobar(v2, salida, congelado, plan, destinos, dependencias, decisiones, explicaciones):
    with TemporaryDirectory() as root:
        tmp=Path(root)
        en=tmp/'entrada.xlsx'
        out=tmp/'salida.xlsx'
        valores={
            'C25-7614':{'AN':'Aporte humano AN'},
            'C25-6854':{'AM':'Aporte humano AM'},
            'C25-1544':{'BI':'Aporte humano BI'},
            'C25-6342':{'BJ':'Aporte humano BJ'},
            'C25-7618':{'W':congelado['C25-7618']['W']+Decimal('0.0000000001')},
        }
        with Libro(v2/LIGERA) as l:
            ruta=l.hojas['BD Consolidado']
            doc=l.parse(ruta)
            registros=indexar(l,doc)
            for c,v in valores.items():
                cambio_en(registros[c],v)
            reempaquetar(v2/LIGERA,en,{ruta:bytes_xml(doc)})
        ediciones, reservas=aplicar_ligera(v2/LIGERA,en,out,congelado,plan,destinos,dependencias)
        valores_guardados=leer_base(out)
        assert set(valores)<=reservas.keys()
        assert {'C25-7614','C25-7618','C25-7620','C25-7626'}<=reservas.keys()
        assert all(valores_guardados[c][k]==v for c,x in valores.items() for k,v in x.items())
        assert all(c not in ediciones for c in reservas)
        assert valores_guardados['C25-7367']['BI']==plan['C25-7367']['BI']

        ed, r=aplicar_ligera(v2/LIGERA,salida/LIGERA,out,congelado,plan,destinos,dependencias)
        assert not ed and not r and archivo_sha(out)==archivo_sha(salida/LIGERA)
        with Libro(v2/MAESTRO) as l:
            ruta=l.hojas['Mecanismos']
            doc=l.parse(ruta)
            assert l.valor(celdas(filas(doc)[2])['A'])=='ME-0001'
            cambio_en(filas(doc)[2],{'H':'Aporte posterior del ingeniero'})
            reempaquetar(v2/MAESTRO,en,{ruta:bytes_xml(doc)})
        fichas,n=aplicar_maestro(v2/MAESTRO,en,out,decisiones,explicaciones)
        assert n==1134 and fichas['ME-0001']['estado']=='Preservada'
        assert fichas['ME-0001']['H']=='Aporte posterior del ingeniero'
        _,n=aplicar_maestro(v2/MAESTRO,salida/MAESTRO,out,decisiones,explicaciones)
        assert n==0 and archivo_sha(out)==archivo_sha(salida/MAESTRO)
    return {'concurrencia 02A':reservas,'concurrencia 03':fichas['ME-0001'],
            'segunda aplicación':{'02A':0,'03':0},'comparación SHA de la reejecución':'Idéntica'}
