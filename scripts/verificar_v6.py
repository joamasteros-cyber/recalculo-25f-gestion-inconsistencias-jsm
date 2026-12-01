"""Pruebas puntuales de integración V6 con libros temporales y datos editados sintéticos."""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

from openpyxl import load_workbook

from hito1.exportacion_v6 import (
    ORIGINALES, abrir_json, cambio_en, clave, error_registro, escribir_copia,
    formula_canonica, guardar_json, leer_bd, precinto, preflight, valores_json,
)
from hito1.motor_v6 import (
    BD, CALCULADAS, IDS, Libro, SCHEMA, S, archivo_sha, bytes_xml, c25, celdas, filas,
    filtro_tabla, mover_fila, snapshot,
)


def reescribir(base,dest,piezas):
    with ZipFile(base) as a, ZipFile(dest,'w',ZIP_DEFLATED) as b:
        for n in a.namelist():
            b.writestr(n,piezas[n] if n in piezas else a.read(n))


def candidata(origen,destino,modificar):
    with Libro(origen) as w:
        hp=w.hojas[BD]
        _,tp,t=w.tabla('BD_Consolidado')
        h=w.parse(hp)
        modificar(w,h,t)
    reescribir(origen,destino,{hp:bytes_xml(h),tp:bytes_xml(t)})


def revisar_extraccion(motor,ref):
    cronometro=perf_counter()
    with Libro(motor) as m, Libro(ref) as l:
        rio=filas(m.parse(m.hojas[BD]))
        nuevo=filas(l.parse(l.hojas[BD]))
        columnas=Counter()
        celdas_formato=0
        for n in range(14,7670):
            r1=celdas(rio[n])
            r2=celdas(nuevo[n-9])
            assert l.valor(r2['BA'])==c25(n)
            for k in ORIGINALES:
                a=r1.get(k)
                b=r2.get(k)
                assert m.valor(a)==l.valor(b), (n,k,'valor')
                assert formula_canonica(a,n)==formula_canonica(b,n), (n,k,'fórmula')
                assert (a.get('s') if a is not None else None)==(b.get('s') if b is not None else None), (n,k,'estilo')
                celdas_formato+=1
            for k in ('AV','AW','AX','AY','AZ'):
                if l.valor(r2.get(k)):
                    columnas[k]+=1
        assert not any(x in l.hojas for x in ('Consolidado','Suministradores'))
        assert not any(x in n for n in l.partes for x in ('externalLinks','connections.xml','queryTables','pivot'))
        assert len(l.z.testzip() or '')==0
        _,_,t=l.tablas['BD_Consolidado']
        assert t.get('ref')=='A4:BA7660'
        tc=t.find(S+'tableColumns')
        assert len({e.get('id') for e in tc})==len(tc)==53
        assert tuple(e.get('name') for e in tc)[-6:]==IDS
        h=l.parse(l.hojas[BD])
        visibles=sum(5<=int(r.get('r'))<=7660 and r.get('hidden')!='1' for r in h.find(S+'sheetData'))
        assert visibles==7656
        assert not t.find(S+'autoFilter').findall(S+'filterColumn')
        assert h.find(S+'dataValidations') is not None
        assert h.find(S+'legacyDrawing') is not None
        assert [e.get('ref') for e in l.parse('xl/comments2.xml').iter(S+'comment')]==['F6568','P6568']
        # AR usa columnas completas. Las filas excluidas no cambian su valor para el evento.
        vals=snapshot(m,BD,{'D','G','AO','AQ','AR'})
        cuenta=lambda v:Counter(r.get('D') for r in v.values())
        pares=lambda v:Counter((r.get('D'),r.get('G')) for r in v.values())
        evento={n:vals[n] for n in range(14,7670)}
        tot=cuenta(vals)
        tot25=cuenta(evento)
        par=pares(vals)
        par25=pares(evento)
        assert all((tot[r['D']]==par[(r['D'],r['G'])])==(tot25[r['D']]==par25[(r['D'],r['G'])])
                   for r in evento.values())
        assert not ({vals[n].get('AO') for n in range(5,14)}&{r.get('AQ') for r in evento.values()})
        inicio=perf_counter()
        wm=load_workbook(motor,read_only=True)
        wm.close()
        lento=perf_counter()-inicio
        inicio=perf_counter()
        wl=load_workbook(ref,read_only=False)
        assert wl[BD]['BA5'].value=='C25-0014'
        assert wl[BD]['F6568'].comment is not None
        wl.close()
        rapido=perf_counter()-inicio
        return {'originales cotejadas':7656,'celdas/estilos cotejados por coordenada de origen':celdas_formato,
            'cobertura IDs':dict(columnas),'filas de evento visibles':visibles,'motor hojas':len(m.hojas),'ligera hojas':len(l.hojas),
            'motor partes':len(m.partes),'ligera partes':len(l.partes),'motor bytes':motor.stat().st_size,
            'ligera bytes':ref.stat().st_size,'motor segundos apertura metadatos Python':lento,
            'ligera segundos apertura íntegra Python':rapido,'segundos controles':perf_counter()-cronometro}


def orden(_,h,t):
    rr=filas(h)
    s=h.find(S+'sheetData')
    a,b=rr[5],rr[15]
    i,j=s.index(a),s.index(b)
    s.remove(a)
    s.remove(b)
    mover_fila(b,5)
    mover_fila(a,15)
    s.insert(i,b)
    s.insert(j,a)
    rr[16].set('hidden','1')
    t.find(S+'autoFilter').set('ref','A4:BA7660')


def agregar_candidata(_,h,t,elements):
    rr=filas(h)
    for i,(origen,k,campos) in enumerate(elements,7661):
        row=deepcopy(rr[origen])
        mover_fila(row,i)
        cambio_en(row,{'BA':k,**campos})
        for c in ('AV','AW','AX','AY','AZ'):
            e=celdas(row).get(c)
            if e is not None:
                row.remove(e)
        h.find(S+'sheetData').append(row)
    filtro_tabla(t,f'A4:BA{7660+len(elements)}')


def probar(motor,ref,contrato,puente,dir_):
    dir_.mkdir(exist_ok=False)
    ct=abrir_json(contrato)
    report={'extracción':revisar_extraccion(motor,ref),'casos':{}}
    casos=report['casos']

    def dry(nombre, path, exitoso, plan=None, m=motor, a=ref, c=ct):
        inicio=perf_counter()
        f=preflight(m,a,path,c,plan or {})
        print(nombre,f.aprobado,f.prueba['bloqueos'][:2],flush=True)
        assert exitoso==f.aprobado,(nombre,f.prueba['bloqueos'][:12])
        guardar_json(dir_/f'{nombre}.json',f.prueba)
        casos[nombre]={'conforme':True,'tipo esperado':'apto' if exitoso else 'bloqueado',
                       'segundos':perf_counter()-inicio,'motivos':[b['causa'] for b in f.prueba['bloqueos']][:5]}
        return f

    clean=dry('00-sin-cambios',ref,True)
    original_copia=dir_/'Motor ensayo sin cambios V6.xlsx'
    escribir_copia(motor,original_copia,clean)
    assert archivo_sha(motor)==archivo_sha(original_copia)
    casos['00-sin-cambios']['SHA-256 idéntico']=clean.prueba['salida_sha256']
    p=dir_/'ordenado.xlsx'
    candidata(ref,p,orden)
    reordered=dry('01-reordenado-y-filtrado',p,True)
    escribir_copia(motor,dir_/'Motor ensayo reordenado V6.xlsx',reordered)
    assert reordered.prueba['salida_sha256']==clean.prueba['salida_sha256']
    for nombre,editar in (
        ('02-id-duplicado',lambda h:cambio_en(filas(h)[5],{'BA':'C25-0024'})),
        ('03-id-ausente',lambda h:cambio_en(filas(h)[5],{'BA':None})),
        ('04-fila-eliminada',lambda h:h.find(S+'sheetData').remove(filas(h)[5])),
        ('05-formula-protegida',lambda h:setattr(celdas(filas(h)[5])['AR'].find(S+'f'),'text','1')),
        ('06-sin-aprobación',lambda h:cambio_en(filas(h)[5],{'AP':'ENSAYO'})),
    ):
        p=dir_/f'{nombre}.xlsx'
        candidata(ref,p,lambda _,h,t:editar(h))
        dry(nombre,p,False)
    dry('07-versión-incompatible',ref,False,c={**ct,'esquema':'V0'})
    with Libro(ref) as w:
        _,datos,_=leer_bd(w)
        grupos=Counter(x.valores['AQ'] for x in datos.values())
        con_comentario=next((i,x) for i,x in datos.items() if grupos[x.valores['AQ']]>1
                           and isinstance(x.valores['AO'],str) and '. ' in x.valores['AO']
                           and x.valores['W']>=x.valores['U'] and x.valores['V']>=x.valores['U'])
        key, a=con_comentario
        igual=next((j,y) for j,y in datos.items() if y is not a and y.valores['AQ']==a.valores['AQ'])
        primera,resto=a.valores['AO'].split('. ',1)
        assert primera and resto
        ensayo='ENSAYO SINTÉTICO V6'
        comentario=ensayo+'. '+resto
        nueva_hora=a.valores['W']+Decimal('0.00069444444')
        ediciones=[
            {'C25':key,'campo':'W','antes':str(a.valores['W']),'después':str(nueva_hora),'evidencia':'Prueba sintética aislada'},
            {'C25':key,'campo':'AO','antes':a.valores['AO'],'después':comentario,'cláusula original':primera,
             'cláusula nueva':ensayo,'cláusulas protegidas':[resto],'evidencia':'Prueba sintética aislada'},
        ]
        plan={'esquema':SCHEMA,'ligera_sha256':archivo_sha(ref),'ediciones':ediciones}
        p=dir_/'edición-sintética.xlsx'
        candidata(ref,p,lambda _,h,t:cambio_en(filas(h)[a.fila],{'W':nueva_hora,'AO':comentario}))
        saldo=dry('08-cláusula-y-tiempo-en-un-C25',p,True,plan)
        edited=dir_/'Motor ensayo edición V6.xlsx'
        escribir_copia(motor,edited,saldo)
        with Libro(edited) as out:
            rows=dict(out.stream(BD,cols={'W','AO','AQ'}))
            assert rows[int(key[4:])]['AO']==comentario
            assert rows[int(key[4:])]['W']==nueva_hora
            assert rows[int(igual[0][4:])]['AO']==igual[1].valores['AO']
            assert rows[int(igual[0][4:])]['AQ']==a.valores['AQ']
        casos['08-cláusula-y-tiempo-en-un-C25'].update({'destino':key,'par no editado':igual[0]})
        borrar={**plan,'ediciones':[ediciones[0],{**ediciones[1],'cláusulas protegidas':[resto,primera]}]}
        dry('09-cláusula-protegida',p,False,borrar)

        puntos={(r.get('C'),r.get('D'),r.get('E'),r.get('F'),r.get('G')) for r in snapshot(w,'Puntos',{'C','D','E','F','G','N'}).values() if r.get('N') not in (None,'NO ESTA')}
        bdits=snapshot(w,'BDIT',{'Q','AC','E'}).values()
        pvalid={x:{r.get(x) for r in bdits} for x in ('Q','AC','E')}
        supplies=snapshot(w,'BD Suministradores',{'A','B','C','D','E','F','G','H','I','J','N'})
        valido_ld={r.get('N') for r in supplies.values() if r.get('A')==2451}
        balance={(r.get('D'),r.get('B')) for r in snapshot(w,'Diccionario LD',{'B','D'}).values()}
        dic={r.get('F') for r in snapshot(w,'Diccionarios',{'F'}).values()}
        elegidos={}
        for id_c,x in datos.items():
            v=x.valores
            typ=v['I']
            if typ in elegidos or typ not in ('RE','LD') or error_registro(v,True,set()):
                continue
            if not all(v[k] in pvalid[cc] for k,cc in (('D','Q'),('G','AC'),('H','E'))):
                continue
            if tuple(v[k] for k in ('F','G','H','I','J')) not in puntos:
                continue
            if typ=='LD':
                key_ld=clave(v)
                encontrados=[(n,r) for n,r in supplies.items() if r.get('A')==2451 and r.get('N')==key_ld]
                if len(encontrados)!=1 or key_ld not in valido_ld:
                    continue
                np,sup=encontrados[0]
                if (sup['D'],sup['C']) not in balance or sup['I'] not in dic or sup['E']!=v['G'] or not isinstance(sup['J'],Decimal) or not(0<sup['J']<=1):
                    continue
            elegidos[typ]=(id_c,x)
            if len(elegidos)==2:
                break
        assert set(elegidos)=={'RE','LD'}
        rows=[]
        autorizadas=[]
        for typ,idx in (('RE',7670),('LD',7671)):
            template=elegidos[typ][1]
            campos={'W':template.valores['W']+Decimal('0.00263657407'),'Y':ensayo}
            rows.append((template.fila,c25(idx),campos))
            v={k:x for k,x in template.valores.items() if k not in CALCULADAS and x is not None}
            v.update(campos)
            autorizadas.append({'C25':c25(idx),'valores':valores_json(v),'ID común':[],'evidencia':ensayo})
        p=dir_/'altas-sintéticas.xlsx'
        candidata(ref,p,lambda *args:agregar_candidata(*args,rows))
        pl={'esquema':SCHEMA,'ligera_sha256':archivo_sha(ref),'altas':autorizadas}
        res=dry('10-altas-RE-y-LD',p,True,pl)
        added=dir_/'Motor ensayo altas V6.xlsx'
        escribir_copia(motor,added,res)
        verify_append(added,2,0)
        repetida=dir_/'Motor ensayo altas repetidas V6.xlsx'
        escribir_copia(motor,repetida,res)
        assert archivo_sha(added)==archivo_sha(repetida)
        # Inyector de ensayo: simula catálogo con un proveedor ausente, conservando las coordenadas.
        with Libro(motor) as m:
            h=m.hojas['BD Suministradores']
            sheet=m.parse(h)
            cambio_en(filas(sheet)[np],{k:None for k in 'ABCDEFGHIJKLMNO'})
        falso=dir_/'fixture motor sin proveedor.xlsx'
        reescribir(motor,falso,{h:bytes_xml(sheet)})
        riff=dir_/'fixture ligera sin proveedor.xlsx'
        contract=dir_/'fixture contrato.json'
        precinto(falso,riff,puente,contract,dir_/'fixture dependencias.json')
        pr=dir_/'fixture alta sin proveedor.xlsx'
        candidata(riff,pr,lambda *args:agregar_candidata(*args,rows))
        test_plan={**pl,'ligera_sha256':archivo_sha(riff)}
        test_contract=abrir_json(contract)
        blocked=dry('11-suministrador-faltante',pr,False,test_plan,m=falso,a=riff,c=test_contract)
        assert 'Falta relación de suministrador aprobada' in [r['causa'] for r in blocked.prueba['bloqueos']]
        test_plan['suministradores']=[{'clave':key_ld,'valores':valores_json({k:sup[k] for k in 'BCDEFGHIJ'}),
                                     'evidencia':'Relación de referencia retirada del catálogo sintético y autorizada para la prueba'}]
        res=dry('12-suministrador-autorizado',pr,True,test_plan,m=falso,a=riff,c=test_contract)
        new=dir_/'Motor ensayo alta de suministrador V6.xlsx'
        escribir_copia(falso,new,res)
        verify_append(new,2,1)
    guardar_json(dir_/'verificaciones.json',report)


def verify_append(p,cant,sup):
    with Libro(p) as w:
        for name,last in (('BD_Consolidado',7669+cant),('Consolidado',7669+cant),
                          ('BD_Suministradores',4139+sup),('Suministradores',4139+sup)):
            h,_,t=w.tablas[name]
            assert t.get('ref').endswith(str(last))
            assert t.find(S+'autoFilter').get('ref')==t.get('ref')
            assert last in dict(w.stream(h,fin=last,cols={'A','B','W'}))
        assert all(r.get('B')!='EAF 089-2025' for n,r in w.stream(BD,13,{'B'}) if n>=5)


def main():
    parser=ArgumentParser(description=__doc__)
    for arg in ('motor','referencia','contrato','puente','salida'):
        parser.add_argument('--'+arg,required=True,type=Path)
    a=parser.parse_args()
    probar(a.motor,a.referencia,a.contrato,a.puente,a.salida)


if __name__=='__main__':
    main()
