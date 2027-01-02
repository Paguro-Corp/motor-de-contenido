#!/usr/bin/env python3
"""La hoja maestra: todas las instalaciones del motor en un solo lugar. No se conecta a nada: lee hojas guardadas y dice qué escribir.
 maestra.py alta FICHA.json RUTAS_MAESTRA                     fila nueva para una marca. FICHA: {"Marca o proyecto":"…","Responsable":"…","Proyecto de Claude":"https://…",...}
 maestra.py revisar "MARCA" CARPETA RUTAS_MAESTRA             pone al día una marca con lo que dicen sus propias hojas. CARPETA es la misma de instalacion.py revisar
 maestra.py resumen RUTAS_MAESTRA                             qué marcas hay, cuáles están atrasadas y qué está fallando
RUTAS_MAESTRA = respuestas guardadas de get_values de Proyectos, Conexiones, Pendientes e Historial
Solo escribe en la hoja maestra. Nunca en las hojas de una marca. Nunca guarda claves: una conexión es su estado y su fecha.
"""
import datetime,json,os,re,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/herramientas',R+'/sistema/comun']
import versiones as V
import marca as MA
class Alto(Exception): pass
PROYECTOS=['Marca o proyecto','Responsable','Cliente','Proyecto de Claude','Repositorio','Documentación','Base de ideas','Calendario Editorial','Versión instalada','Estado de implementación','Automatizaciones','Paso actual','Carpeta de Drive','Última actualización','Errores','Pendientes']
CONEXIONES=['Marca o proyecto','Servicio','Para qué','Estado','Nota, sin claves','Revisada']
PENDIENTES=['Fecha','Marca o proyecto','Tipo','Qué pasa','Quién lo resuelve','Para cuándo','Resuelto el','Cómo se resolvió']
HISTORIAL=['Fecha','Marca o proyecto','Versión anterior','Versión nueva','Qué se hizo','Quién']
ESTADOS=['Sin empezar','En instalación','Lista','En uso','En pausa','Con problemas','Fuera del motor'];AUTOMATIZACION=['Apagadas','Solo ideas','Ideas y producción','Todo encendido','Sin revisar'];CONEXION=['OK','Falta','Falla','No aplica','Sin revisar']
SERVICIOS={'Google Drive':'Archivos y paquetes','Google Sheets':'Hojas','ElevenLabs':'Voces','Magnific':'Imágenes','Supabase':'Copia temporal del video','Meta':'Publicar en Instagram','Apps Script':'Publicador'}
AYUDA=[['Qué es','Una fila por marca que usa el motor. Dice dónde está todo, qué versión tiene, cómo va y qué falta. No produce, no aprueba y no publica.'],['Quién manda','La hoja de cada marca es la verdad. Esta es un resumen: si no coinciden, vale la de la marca y se vuelve a revisar.'],['Sumar una marca','Dile a Claude: «Suma esta marca a la hoja maestra». Le pide los enlaces y crea la fila.'],['Ponerla al día','«Revisa todas mis marcas». Claude lee las hojas de cada una y actualiza versión, paso, automatizaciones, conexiones, errores y fecha.'],['Actualizar el motor','«¿Qué marcas están atrasadas?». Cada una se actualiza aparte, con copia y con su plan a la vista. Ver docs/VERSIONES.md.'],['Lo que escribes tú','Responsable, Cliente, Proyecto de Claude, Documentación, Estado de implementación si la pones En pausa, y la pestaña Pendientes.'],['Nunca aquí','Contraseñas, claves ni tokens. Una conexión se anota como OK, Falta o Falla, con la fecha en que se revisó.'],['Fuera del motor','Un proyecto con su propio sistema también puede tener fila. Así se ve que existe, sin tocarlo.']]
def leer(f): return json.load(open(f,encoding='utf-8'))
def hojas(rutas):
    x={}
    for r in rutas: j=leer(r);x[str(j.get('range','')).split('!')[0].strip("'")]=j.get('values') or [[]]
    for t,c in(('Proyectos',PROYECTOS),('Conexiones',CONEXIONES),('Pendientes',PENDIENTES),('Historial',HISTORIAL)):
        if t not in x: raise Alto(f'Falta leer la pestaña {t} de la hoja maestra')
        if x[t][0][:len(c)]!=c: raise Alto(f'Cambiaron los encabezados de {t}')
    return x
def filas(x,t): return [(n,dict(zip(x[t][0],f+['']*(len(x[t][0])-len(f))))) for n,f in enumerate(x[t][1:],2) if any(f)]
def libre(x,t): return max([n for n,_ in filas(x,t)] or [1])+1
def secreto(o):
    m=[e for e in MA.errores({'x':json.dumps(o,ensure_ascii=False)}) if 'secreta' in e]
    if m: raise Alto('Hay una clave secreta en lo que se iba a guardar. Quitarla y revocarla')
def hoy(): return f'{datetime.date.today()}'
def escribe(t,g,v): return dict(range=f"'{t}'!{g}",values=v)
def salida(w,**k): secreto(w);return dict(**k,escribir_en_este_orden=w)
def una(x,marca):
    r=[(n,f) for n,f in filas(x,'Proyectos') if MA.llano(f['Marca o proyecto'])==MA.llano(marca)]
    if len(r)!=1: raise Alto(f'«{marca}» aparece {len(r)} veces en Proyectos')
    return r[0]
def alta(f,rutas):
    x=hojas(rutas);d=leer(f);n=str(d.get('Marca o proyecto','')).strip();mal=[k for k in d if k not in PROYECTOS]
    if not n: raise Alto('Falta «Marca o proyecto»')
    if mal: raise Alto('No hay columnas: '+', '.join(mal))
    if any(MA.llano(p['Marca o proyecto'])==MA.llano(n) for _,p in filas(x,'Proyectos')): raise Alto(f'«{n}» ya está en la hoja maestra')
    if not d.get('Responsable'): raise Alto('Falta «Responsable»: cada marca tiene una persona que responde por ella')
    for k,o in(('Estado de implementación',ESTADOS),('Automatizaciones',AUTOMATIZACION)):
        if d.get(k) and d[k] not in o: raise Alto(f'{k} va: '+', '.join(o))
    d={'Estado de implementación':'Sin empezar','Automatizaciones':'Apagadas','Última actualización':hoy(),**{k:v for k,v in d.items() if v}};q=libre(x,'Proyectos');c=libre(x,'Conexiones');fuera=d['Estado de implementación']=='Fuera del motor'
    w=[escribe('Proyectos',f'A{q}',[[d.get(k,'') for k in PROYECTOS]])]+([] if fuera else [escribe('Conexiones',f'A{c}',[[n,s,p,'Sin revisar','',''] for s,p in SERVICIOS.items()])])
    return salida(w+[escribe('Historial',f"A{libre(x,'Historial')}",[[hoy(),n,'',d.get('Versión instalada',''),'Alta en la hoja maestra','Claude']])],marca=n,fila=q)
def revisar(marca,d,rutas):
    import instalacion as IN
    x=hojas(rutas);n,f=una(x,marca)
    if f['Estado de implementación']=='Fuera del motor': raise Alto(f'«{marca}» está fuera del motor: no se revisa ni se toca')
    r=IN.revisar(d)
    if MA.llano(r['marca'])!=MA.llano(marca): raise Alto(f"Las hojas son de «{r['marca']}», no de «{marca}»")
    H=V.hojas([d+'/hojas/'+z for z in sorted(os.listdir(d+'/hojas'))]);ep=H['calendario'].get('Estado del proyecto') or [];v=lambda k:next((str(z[2]) for z in ep if len(z)>2 and z[1]==k),'');prod=next((str(z[1]) for z in H['base'].get('Presupuesto') or [] if len(z)>1 and z[0]=='Producción'),'Bloqueada')
    act=lambda k:v(k) not in('','Sin crear','Pausada','Sin instalar');err=[]
    for t in('Ideas diarias','Producción','Publicador de Instagram'):
        if re.search('error|falla',v(t),re.I): err.append(f'{t}: {v(t)[:80]}')
    cal=H['calendario'].get('Calendario') or [[]]
    if 'Estado' in cal[0]: z=sum(len(g)>cal[0].index('Estado') and g[cal[0].index('Estado')]=='FAILED' for g in cal[1:]);err+=[f'{z} publicaciones fallidas'] if z else []
    err+=[p['estado'] for p in r['pasos'] if p['estado'].startswith('ALTO')]
    auto='Todo encendido' if v('Publicación automática')=='ENCENDIDA' and prod!='Bloqueada' else 'Ideas y producción' if prod!='Bloqueada' and act('Producción') else 'Solo ideas' if act('Ideas diarias') else 'Apagadas'
    ver=v('Versión instalada') or (r['version'] if r['version']!='sin anotar' else '');est=f['Estado de implementación'];nuevo='En pausa' if est=='En pausa' else 'Con problemas' if err else 'En uso' if auto in('Ideas y producción','Todo encendido') else 'Lista' if r['instalacion_validada_sin_gastar'] else 'En instalación'
    pen=[r['sigue']]+([V.estado(ver)+f' ({V.CENTRAL})'] if ver and V.estado(ver)!='Al día' else [])+[f"{f2['Tipo']}: {f2['Qué pasa']}" for _,f2 in filas(x,'Pendientes') if f2['Marca o proyecto']==f['Marca o proyecto'] and not f2['Resuelto el']][:3]
    w=[escribe('Proyectos',f'I{n}:L{n}',[[ver,nuevo,auto,r['paso_actual']]]),escribe('Proyectos',f'N{n}:P{n}',[[hoy(),'. '.join(err),'. '.join(pen)]])]
    cx=leer(d+'/conexiones.json') if os.path.exists(d+'/conexiones.json') else {};ya={c['Servicio']:m for m,c in filas(x,'Conexiones') if c['Marca o proyecto']==f['Marca o proyecto']}
    for s,e in cx.items():
        if e not in CONEXION: raise Alto(f'Conexión {s}: va '+', '.join(CONEXION))
        if s in ya: w.append(escribe('Conexiones',f'D{ya[s]}',[[e]]));w.append(escribe('Conexiones',f'F{ya[s]}',[[hoy()]]))
    if ver!=f['Versión instalada']: w.append(escribe('Historial',f"A{libre(x,'Historial')}",[[hoy(),f['Marca o proyecto'],f['Versión instalada'],ver,'Cambió la versión instalada','Claude']]))
    return salida(w,marca=f['Marca o proyecto'],version=ver,estado=nuevo,automatizaciones=auto,errores=err,sigue=r['sigue'])
def resumen(rutas):
    x=hojas(rutas);r=[]
    for _,f in filas(x,'Proyectos'):
        v=f['Versión instalada'];fuera=f['Estado de implementación']=='Fuera del motor'
        try: e='Tiene su propio sistema' if fuera else V.estado(v) if v else 'Sin instalar'
        except V.Alto: e='Versión sin reconocer'
        fe=MA.re.fullmatch(r'\d{4}-\d\d-\d\d',f['Última actualización']);dias=(datetime.date.today()-datetime.date.fromisoformat(f['Última actualización'])).days if fe else None
        r.append(dict(marca=f['Marca o proyecto'],responsable=f['Responsable'],estado=f['Estado de implementación'],automatizaciones=f['Automatizaciones'],version=v,motor=e,errores=f['Errores'],pendientes=f['Pendientes'],**({'aviso':f'hace {dias} días que no se revisa'} if dias is not None and dias>14 and not fuera else {})))
    fa=[f"{c['Marca o proyecto']}: {c['Servicio']}" for _,c in filas(x,'Conexiones') if c['Estado']=='Falla']
    return dict(version_central=V.CENTRAL,marcas=len(r),atrasadas=[z['marca'] for z in r if 'versión nueva' in z['motor'] or 'arreglo' in z['motor'] or 'Cambio mayor' in z['motor']],con_errores=[z['marca'] for z in r if z['errores']],conexiones_caidas=fa,detalle=r)
def main(a):
    if not a: return print(__doc__)
    if a[0]=='alta': o=alta(a[1],a[2:])
    elif a[0]=='revisar': o=revisar(a[1],a[2],a[3:])
    elif a[0]=='resumen': o=resumen(a[1:])
    else: raise Alto('Orden desconocida: '+a[0])
    print(json.dumps(o,ensure_ascii=False,indent=1))
if __name__=='__main__':
    try: main(sys.argv[1:])
    except Exception as z:
        if type(z).__name__ not in('Alto','Falta','FileNotFoundError'): raise
        print('ALTO:',z);sys.exit(2)
