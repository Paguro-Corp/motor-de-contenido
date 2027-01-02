#!/usr/bin/env python3
"""Qué versión tiene cada marca, cómo subirla y cómo volver atrás. No se conecta a nada: lee archivos y dice qué escribir.
 versiones.py flota CARPETA                          tabla de todas las marcas: lee los instalacion.json que haya adentro
 versiones.py plan VERSION_INSTALADA RUTAS           qué agregar a las hojas para llegar a la versión central. Nunca borra ni pisa un dato
 versiones.py comprobar ANTES DESPUES                dos carpetas con las hojas guardadas: confirma que ningún dato de la marca cambió
 versiones.py anotar instalacion.json ENTREGA [ID_IDEAS ID_PRODUCCION]   suma la entrega nueva al historial de la marca y la deja como actual
 versiones.py volver instalacion.json VERSION        deja como actual una versión anterior y dice qué paquetes poner en las tareas
RUTAS = respuestas guardadas de get_values, de la Base de ideas y del Calendario
"""
import datetime,glob,json,os,re,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Alto(Exception): pass
CENTRAL=open(R+'/VERSION').read().strip()
def num(v):
    m=re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:-rc\.(\d+))?',str(v).strip())
    if not m: raise Alto(f'Versión no válida: {v}. Va como 1.1.0 o 1.1.0-rc.1')
    return tuple(map(int,m.groups()[:3]))+(int(m[4]) if m[4] else 999,)
def base(v): return num(v)[:3]
def leer(f): return json.load(open(f,encoding='utf-8'))
def guardar(f,o): open(f,'w',encoding='utf-8').write(json.dumps(o,ensure_ascii=False,indent=1)+'\n')
def letra(n):
    s=''
    while n: n,r=divmod(n-1,26);s=chr(65+r)+s
    return s
def estilos(): return {m['nombre']:m.get('version','1.0') for m in map(leer,sorted(glob.glob(R+'/sistema/produccion/modulos/*/modulo.json')))}
def estado(v):
    a,b=num(v),num(CENTRAL)
    return 'Al día' if a==b else 'Más nueva que la central: revisar' if a>b else 'Cambio mayor: hacer copia y pedir aprobación' if a[0]!=b[0] else 'Hay versión nueva, con cambios en las hojas' if a[:2]!=b[:2] else 'Hay un arreglo, sin cambios en las hojas'
def flota(c):
    r=[]
    for f in sorted(glob.glob(c+'/**/instalacion.json',recursive=True)):
        i=leer(f);r.append(dict(marca=i['marca'],instalada=i['actual'],central=CENTRAL,estado=estado(i['actual']),estilos_atrasados=[k for k,v in i['versiones'][-1].get('estilos',{}).items() if estilos().get(k) not in(None,v)],puede_volver_a=[x['version'] for x in i['versiones'] if x['version']!=i['actual']]))
    return r
def migraciones(desde):
    L=sorted((leer(f) for f in glob.glob(R+'/migraciones/*.json')),key=lambda m:base(m['a']));d=base(desde);r=[]
    for m in L:
        if base(m['a'])>d and base(m['a'])<=base(CENTRAL):
            if base(m['de'])!=d: raise Alto(f"Falta la migración entre {'.'.join(map(str,d))} y {m['de']}")
            r.append(m);d=base(m['a'])
    return r
def hojas(rutas):
    """{'base': {pestaña: filas}, 'calendario': {...}}. Las dos tienen una pestaña Listas: se distinguen por el encabezado."""
    x={'base':{},'calendario':{}}
    for r in rutas:
        j=leer(r);h=str(j.get('range','')).split('!')[0].strip("'");v=j.get('values') or [[]]
        cal=h in('Calendario','Ejecuciones','Decisiones','Estado del proyecto') or (h=='Listas' and 'Objetivo de campaña' not in v[0])
        x['calendario' if cal else 'base'][h]=v
    return x
_P={}
def plantilla(l):
    """Las hojas en blanco. Se leen una sola vez: abrir el archivo toma varios segundos."""
    if l not in _P: _P[l]=abrir_plantilla(l)
    return {t:[list(f) for f in v] for t,v in _P[l].items()}
def abrir_plantilla(l):
    import openpyxl
    w=openpyxl.load_workbook(R+'/plantillas/'+{'base':'Base_de_ideas','calendario':'Calendario_Editorial'}[l]+'.xlsx')
    return {t.title:[['' if c.value is None else str(c.value) for c in f] for f in t.iter_rows()] for t in w}
def columna(s):
    n=0
    for q in s: n=n*26+ord(q)-64
    return n
def celda(v,f,c): return str(v[f][c]) if f<len(v) and c<len(v[f]) else ''
def plan(desde,x):
    ms=migraciones(desde);esc=[];nue=[];mano=[];form=[];P={l:plantilla(l) for l in('base','calendario')}
    for m in ms:
        for l,ts in m['pestanas_nuevas'].items():
            nue+=[dict(libro=l,pestana=t,copiar_de='plantillas') for t in ts if t not in x[l]]
        for l,ts in m.get('nombres_nuevos',{}).items():
            for t,d in ts.items():
                for f,fila in enumerate(x[l].get(t,[])):
                    if fila and fila[0] in d: esc.append(dict(libro=l,range=f"'{t}'!A{f+1}",values=[[d[fila[0]]]],antes=fila[0]));fila[0]=d[fila[0]]
        for l,ts in m['columnas_al_final'].items():
            for t,cs in ts.items():
                if t not in x[l]: raise Alto(f'Falta leer la pestaña {t}')
                v=x[l][t];falta=[c for c in cs if c not in v[0]]
                while v[0] and v[0][-1]=='': v[0].pop()
                if falta:
                    n=len(v[0])
                    if any(celda(v,f,c) for f in range(1,len(v)) for c in range(n,n+len(falta))): raise Alto(f'{t}: hay datos sin encabezado en {letra(n+1)}. Moverlos antes de actualizar')
                    esc.append(dict(libro=l,range=f"'{t}'!{letra(n+1)}1",values=[falta]));v[0]+=falta
                    if t=='Listas':   # solo los objetivos que vienen de la plantilla; los propios de la marca se revisan a mano
                        q={f[0]:f[4] for f in P[l][t][1:] if f[0]}
                        for f in range(1,len(v)):
                            if celda(v,f,0) in q: esc.append(dict(libro=l,range=f"'{t}'!{letra(n+1)}{f+1}",values=[[q[v[f][0]]]]))
        for l,ts in m['filas_por_clave'].items():
            for t,k in ts.items():
                if t not in x[l]: raise Alto(f'Falta leer la pestaña {t}')
                v=x[l][t];ya={f[k] for f in v if len(f)>k and f[k]};nuevas=[f for f in P[l][t][1:] if len(f)>k and f[k] and f[k] not in ya and not (t=='Parámetros' and f[0] in('Agente','V1','V2','Código','Actualizado','Parámetro','Historial de cambios','Cuándo'))]
                if not nuevas: continue
                if t=='Parámetros':   # van justo debajo del último parámetro, en las filas vacías antes del historial
                    u=max(i for i,f in enumerate(v) if f and f[0] in {g[0] for g in P[l][t][7:16]})+1
                    if any(any(f) for f in v[u:u+len(nuevas)]):
                        mano.append(f"Parámetros: insertar {len(nuevas)} filas debajo de la {u}, para no pisar el historial: {', '.join(f[0] for f in nuevas)}");continue
                else: u=max(i for i,f in enumerate(v) if any(f))+1
                a=max(len([c for c in f if c]) and max(i for i,c in enumerate(f) if c)+1 for f in nuevas);esc.append(dict(libro=l,range=f"'{t}'!A{u+1}",values=[f[:a] for f in nuevas]))
        for l,ts in m.get('celdas_vacias',{}).items():   # un bloque nuevo de la plantilla, solo si ese lugar está vacío
            for t,g in ts.items():
                q=re.match(r'([A-Z]+)(\d+):([A-Z]+)(\d+)',g);a,b=columna(q[1]),columna(q[3]);f0,f1=int(q[2]),int(q[4]);v=x[l].get(t)
                if v is None: mano.append(f'{t}: no se leyó. Copiar {g} de la plantilla si está vacío');continue
                ya=[[celda(v,f-1,c-1) for c in range(a,b+1)] for f in range(f0,f1+1)];pl=[[celda(P[l][t],f-1,c-1) for c in range(a,b+1)] for f in range(f0,f1+1)]
                if any(any(f) for f in ya):
                    if [f[0] for f in ya[:1]]!=[f[0] for f in pl[:1]]: mano.append(f'{t}: {g} ya tiene datos de la marca. Poner ese bloque en otra columna, si se quiere')
                    continue
                form.append(dict(libro=l,range=f"'{t}'!{g}",values=pl))
        mano+=m.get('revisar_a_mano',[])
    for f,fila in enumerate(x['calendario'].get('Estado del proyecto',[])):
        if len(fila)>2 and fila[1]=='Versión instalada' and fila[2]!=CENTRAL: esc.append(dict(libro='calendario',range=f"'Estado del proyecto'!C{f+1}",values=[[CENTRAL]],antes=fila[2]))
    return dict(de=desde,a=CENTRAL,pasos=[f"{m['de']} a {m['a']}: {m['resumen']}" for m in ms],pestanas_nuevas=nue,escribir_en_este_orden=esc,formulas_despues=form,revisar_a_mano=mano,para_volver=[m['volver'] for m in ms])
def aplicar(x,p):
    """Ensaya el plan en memoria, para comprobarlo antes de tocar una hoja."""
    for n in p['pestanas_nuevas']: x[n['libro']][n['pestana']]=plantilla(n['libro'])[n['pestana']]
    for e in p['escribir_en_este_orden']+p.get('formulas_despues',[]):
        h,g=e['range'].split('!');v=x[e['libro']][h.strip("'")];m=re.match(r'([A-Z]+)(\d+)',g);c=0
        for q in m[1]: c=c*26+ord(q)-64
        for i,f in enumerate(e['values']):
            r=int(m[2])-1+i
            while len(v)<=r: v.append([])
            while len(v[r])<c-1+len(f): v[r].append('')
            v[r][c-1:c-1+len(f)]=f
    return x
def perdidos(a,d,p=None):
    """Celdas con datos que cambiaron. Los cambios de nombre previstos no cuentan."""
    ok={(e['libro'],e['range']) for e in (p or {}).get('escribir_en_este_orden',[]) if 'antes' in e};r=[]
    for l in a:
        for t,v in a[l].items():
            for f in range(len(v)):
                for c in range(len(v[f])):
                    s=str(v[f][c]);n=celda(d[l].get(t,[]),f,c)
                    if s and s!=n and (l,f"'{t}'!{letra(c+1)}{f+1}") not in ok: r.append(f"{t}!{letra(c+1)}{f+1}: «{s[:40]}» quedó en «{n[:40]}»")
    return r
def nueva(marca,sha_i,sha_p,ids=('','')): return dict(version=CENTRAL,fecha=f'{datetime.date.today()}',estilos=estilos(),paquetes=dict(ideas=dict(id=ids[0],sha256=sha_i),produccion=dict(id=ids[1],sha256=sha_p)))
def anotar(f,entrega,ids):
    r=leer(entrega+'/resumen.json');i=leer(f) if os.path.exists(f) else dict(marca=r['marca'],actual='',versiones=[])
    if i['marca']!=r['marca']: raise Alto(f"La entrega es de {r['marca']} y la instalación de {i['marca']}")
    n=nueva(r['marca'],r['sha_ideas'],r['sha_produccion'],ids or ('',''));i['versiones']=[x for x in i['versiones'] if x['version']!=n['version']]+[n];i['actual']=n['version'];guardar(f,i);return i
def volver(f,v):
    i=leer(f);x=next((x for x in i['versiones'] if x['version']==v),None)
    if not x: raise Alto(f"{i['marca']} no tiene guardada la {v}. Tiene: "+', '.join(y['version'] for y in i['versiones']))
    if not all(p['id'] for p in x['paquetes'].values()): raise Alto(f'La {v} no tiene anotados los ID de sus paquetes en Drive')
    i['actual']=v;guardar(f,i);return dict(marca=i['marca'],actual=v,poner_en_las_tareas=x['paquetes'],hojas='Se quedan como están: una versión anterior ignora lo que no conoce',despues='Cambiar Versión instalada en Estado del proyecto y correr una prueba TEST antes de seguir')
def main(a):
    if not a: return print(__doc__)
    o=a[0]
    if o=='flota': r=flota(a[1])
    elif o=='plan':
        num(a[1]);x=hojas(a[2:]);antes=json.loads(json.dumps(x));r=plan(a[1],x);q=perdidos(antes,aplicar(hojas(a[2:]),r),r)
        if q: raise Alto('El plan pisaría datos: '+'; '.join(q[:5]))
        r['comprobado']='Ensayado en memoria: ningún dato de la marca cambia'
    elif o=='comprobar':
        q=perdidos(hojas(glob.glob(a[1]+'/*')),hojas(glob.glob(a[2]+'/*')));r=dict(datos_cambiados=q,resultado='Ningún dato cambió' if not q else 'Revisar cada uno antes de seguir')
    elif o=='anotar': r=anotar(a[1],a[2],a[3:5])
    elif o=='volver': r=volver(a[1],a[2])
    else: raise Alto('Orden desconocida: '+o)
    print(json.dumps(r,ensure_ascii=False,indent=1))
if __name__=='__main__':
    try: main(sys.argv[1:])
    except Alto as z: print('ALTO:',z);sys.exit(2)
