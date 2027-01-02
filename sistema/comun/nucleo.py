"""Núcleo común: leer hojas, candado, colores y huella de la idea. Lo usan V1 (ideas.py) y V2 (registrar.py).
No sabe nada de producción: cómo se ve una pieza y quién la presenta se deciden en V2."""
import json,re,hashlib,sys,os
from datetime import datetime,timedelta
from types import SimpleNamespace as N
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import calendario as K
from marca import M,llano
APR=M["aprobador"];CUENTA=M.get("red_cuenta","");RED=M.red;HORA=M["red_hora"]
CAL=M['id_calendario'];BASE=M['id_base']
PLAN=['Fecha de publicación','ID idea','Hook','Mensaje','Dato aprobado','Fuente','Presentador','CTA','Caption propuesto','Advertencias','Decisión','Palabras del aprobador','Fecha de la decisión','ID decisión','Content ID','Estado','Nota']
IDEA=['ID idea','Hook','Mensaje','Dato aprobado','Fuente','CTA','Caption propuesto']   # lo que el responsable aprueba (DEC-004)
FIN_PANEL=40
PANEL='Aprobar semana';VALOR={'APROBADO':'🟢 APROBADO','RECHAZADO':'🔴 RECHAZADO','PENDIENTE':'🟡 PENDIENTE'}
HORIZONTE=14  # días hacia adelante
CANDADO='Candado de producción';MINUTOS=150
class Alto(Exception): pass
# Encabezados que cada marca puede haber escrito con sus palabras: «Palabras de Ana» se lee como «Palabras del aprobador».
ALIAS=[(r'Palabras de .+','Palabras del aprobador'),(r'Comentario de .+','Comentario del aprobador'),(r'Servicio de .+','Servicio'),(r'Objeción del .+','Objeción del cliente'),(r'Por qué le sirve al .+','Por qué le sirve al cliente'),(r'Guía \(.+\)','Guía'),(r'Solución con .+','Solución'),(r'Adaptación a tendencias','Actualidad')]
def nombre(c): return next((b for a,b in ALIAS if re.fullmatch(a,str(c))),c)
def nombres(v): return [[nombre(c) for c in v[0]]]+v[1:] if v else v
def leer(rutas,ahora):
    d={'ahora':ahora,'archivos':[]};x={};m={'Calendario':'calendario','Ejecuciones':'ejecuciones','Decisiones':'decisiones','Listas':'listas','Estado del proyecto':'proyecto'}
    for r in rutas:
        j=json.load(open(r,encoding='utf-8'));h=str(j.get('range','')).split('!')[0].strip("'")
        if h=='Listas' and 'Objetivo de campaña' in (j.get('values') or [[]])[0]: x[h]=j['values']      # la de la Base de ideas; la del Calendario se llama igual
        elif h in m: d[m[h]]=j
        elif h: x[h]=nombres(j.get('values',[]))
        elif 'id' in j or 'files' in j: d['archivos'].append(j)
        else: raise Alto('No reconozco '+r)
    e=K.Estado(d);e.leidas={h for h,k in m.items() if k in d};return e,x
def tabla(x,hoja,cols=None):
    if hoja not in x: raise Alto(f'Falta leer la pestaña {hoja}')
    v=x[hoja];h=v[0]
    if cols and h[:len(cols)]!=cols: raise Alto(f'Cambiaron los encabezados de {hoja}')
    return [{**{c:(f[i] if i<len(f) else '') for i,c in enumerate(h)},'_f':n} for n,f in enumerate(v[1:],2) if any(f)]
def hora(f): return str(f.get('Hora','')).strip() or HORA
def huella(v): return hashlib.sha256('\x1f'.join(str(x).strip() for x in v).encode()).hexdigest()[:16]
def ficha(f): return huella(['idea-v5']+[f[c] for c in IDEA])      # ni la fecha, ni el estilo, ni el personaje: eso puede cambiar sin tocar lo aprobado
def fila(x,idea):
    r=[f for f in tabla(x,'Plan semanal',PLAN) if f['ID idea']==idea]
    if len(r)!=1: raise Alto(f'{idea} aparece {len(r)} veces en Plan semanal')
    return r[0]
def prueba(i): return str(i).startswith('TEST-')
def marca(v):
    """Estado marcado en la hoja, sin importar el color ni las mayúsculas."""
    t=K.sin_tildes(str(v)).upper();h=[k for k in VALOR if k in t]
    return h[0] if len(h)==1 else ''
def hoja_ideas(x):
    v=x.get('Ideas')
    if not v: raise Alto('Falta leer la pestaña Ideas')
    for c in('ID','Hook principal','Estado','Enlace publicado','Fecha de publicación','Avance','Video final'):
        if v[0].count(c)!=1: raise Alto(f'Cambiaron los encabezados de Ideas: {c}')
    d={}
    for f in tabla(x,'Ideas'): d.setdefault(f['ID'],[]).append(f)
    return v[0],d
def color(x,i):
    """Color vigente de una idea. La semana se marca en Aprobar semana; las demás, en Ideas."""
    lista=panel(x);h,ids=hoja_ideas(x);f=ids.get(i,[])
    if len(f)!=1: raise Alto(f'{i} aparece {len(f)} veces en Ideas')
    m=marca(f[0]['Estado']) or 'PENDIENTE'
    if i not in lista: return m,f"Ideas, celda {K.letra(h.index('Estado')+1)}{f[0]['_f']}"
    fila,p=lista[i];p=p or 'PENDIENTE'
    if p!=m: p='RECHAZADO' if 'RECHAZADO' in(p,m) else 'PENDIENTE'
    return p,f'{PANEL}, celda E{fila}'
def en_ideas(h,f,col,v): return celda('Ideas',f"{K.letra(h.index(col)+1)}{f['_f']}",[[v]])
def en_calendario(e,idea): return [r for r in e.cal if r['Idea de origen']==idea and r['Tipo de registro']=='REAL' and r['Estado']!='CANCELLED']
def sale(f): return datetime.fromisoformat(f"{f['Fecha de publicación']}T{hora(f)}")
def celda(hoja,rango,v): return {'spreadsheetId':CAL if hoja in('Calendario','Ejecuciones','Decisiones','Estado del proyecto') else BASE,'range':f"'{hoja}'!{rango}",'values':v}
def conv(c): h,r=c['rango'].split('!'); return celda(h.strip("'"),r,c['valores'])
def salida(cs,**k): print(json.dumps({**k,'escribir_en_este_orden':cs},ensure_ascii=False,indent=1))

def panel(x):
    """{idea: (fila, color)} de la semana que el responsable ve."""
    v=x.get(PANEL)
    if v is None: raise Alto(f'Falta leer la pestaña {PANEL}')
    g=lambda f,c:(v[f-1][c-1] if len(v)>=f and len(v[f-1])>=c else '')
    if g(7,1)!='ID idea' or g(7,5)!='Estado': raise Alto(f'Cambió la forma de la pestaña {PANEL}')
    ids=[g(f,1) for f in range(8,FIN_PANEL+1) if g(f,1)]
    if len(set(ids))!=len(ids): raise Alto(f'Hay ideas repetidas en {PANEL}')
    return {g(f,1):(f,marca(g(f,5))) for f in range(8,FIN_PANEL+1) if g(f,1)}
def candado(ahora,que,clave,rutas):
    e,x=leer(rutas,ahora);n=next((i for i,f in enumerate(e.proy,1) if len(f)>2 and f[1]==CANDADO),None)
    if not n: raise Alto(f'Falta la fila «{CANDADO}» en Estado del proyecto')
    v=e.proy[n-1][2];m=re.fullmatch(r'OCUPADO \| (\S+) \| hasta (\d{4}-\d\d-\d\d \d\d:\d\d)',v);mio=bool(m and m[1]==clave);vence=datetime.strptime(m[2],'%Y-%m-%d %H:%M') if m else None
    if not re.fullmatch(r'[\w-]{6,40}',clave): raise Alto('La clave lleva de 6 a 40 letras, números o guiones')
    if v!='LIBRE' and not m: raise Alto(f'El candado dice «{v}». Revisarlo antes de seguir')
    if que=='confirmar':
        if not mio or vence<=e.ahora: raise Alto(f'El candado no es de esta corrida: {v}. No escribir nada más')
        print('Candado confirmado.');return
    if que=='soltar':
        if not mio: raise Alto(f'El candado no es de esta corrida: {v}. No soltarlo')
        w='LIBRE'
    elif que=='tomar':
        if m and not mio and vence>e.ahora: raise Alto(f'Otra corrida está trabajando: {v}. Terminar aquí, sin error')
        w=f'OCUPADO | {clave} | hasta {e.ahora+timedelta(minutes=MINUTOS):%Y-%m-%d %H:%M}'
    else: raise Alto('Usar tomar, confirmar o soltar')
    salida([celda('Estado del proyecto',f'C{n}',[[w]]),celda('Estado del proyecto',f'F{n}',[[e.sello()]])],nota='Después de tomar: esperar 20 segundos, releer Estado del proyecto y ejecutar confirmar' if que=='tomar' else '')

def aprobar(ahora,dec,rutas,margen=120):
    e,x=leer(rutas,ahora);cs=[];h,ids=hoja_ideas(x)
    for d in json.load(open(dec,encoding='utf-8')):
        f=fila(x,d['idea'])
        if d['decision'] not in('Aprobada','Rechazada','Cambios') or not d.get('cita','').strip(): raise Alto('Falta una decisión válida o las palabras exactas del responsable')
        if d['decision']=='Aprobada' and not e.ahora+timedelta(minutes=margen)<=sale(f): raise Alto(f"{d['idea']}: la fecha ya pasó o no alcanza el tiempo")
        i=''
        if d['decision']=='Aprobada':
            c=e.fila_dec(**{'Decisión':f"Aprobó la idea {d['idea']}, «{f['Hook']}»: «{d['cita']}». Autoriza producir, programar y publicar sin otra aprobación si la pieza respeta la ficha (DEC-001)",'Quién':APR,'Aplica a':d['idea'],'Origen':'Mensaje en el chat','Tipo':'Aprobación de idea','Huella aprobada':ficha(f),'Destinos autorizados':f"{RED} | {CUENTA} | {f['Fecha de publicación']} {hora(f)}",'Modo':'REAL'});i=c['valores'][0][0];cs.append(conv(c))
        if len(ids.get(d['idea'],[]))!=1: raise Alto(f"{d['idea']} no está una sola vez en Ideas")
        w=panel(x).get(d['idea']);cs.insert(0,(lambda v:celda(PANEL,f'E{w[0]}',[[v]]) if w else en_ideas(h,ids[d['idea']][0],'Estado',v))(VALOR[{'Aprobada':'APROBADO','Rechazada':'RECHAZADO','Cambios':'PENDIENTE'}[d['decision']]]))
        cs.append(celda('Plan semanal',f"K{f['_f']}:P{f['_f']}",[[d['decision'],d['cita'],e.sello(),i,'','Por producir' if i else 'No producir']]))
    salida(cs)

# ---- Llamados a la acción. Ideas y producción deben entender lo mismo por «guardar», «comprar» o «escribir».
# Manda la pestaña CTA de la marca. Sin ella (hojas de la 1.0) valen las acciones que no necesitan nada más.
# clave: (palabras que la delatan, intención comercial mínima, qué necesita)
CTA_BASE={'seguir':(r'siguenos|sigueme|sigue (la|esta|nuestra) cuenta|\bsigue\b',1,''),'like':(r'\blike\b|corazon|me gusta',1,''),'guardar':(r'\bguarda(lo|la|los|las|te)?\b',1,''),
 'compartir':(r'\bcompart\w+|manda(se)?lo a|mandaselo|enviaselo|pasaselo|etiqueta a',1,''),'comentar':(r'\bcoment\w+|cuentanos|dinos|dejanos tu',1,''),
 'visitar':(r'\bvisita\w*|entra a|pasa por|ven a|conoce (la|el|los|las|nuestr\w+)|enlace|\blink\b',4,'enlace o dirección'),'escribir':(r'escribenos|escribeme|hablanos|contactanos|whatsapp|mandanos un mensaje',6,'número o enlace de contacto'),
 'agendar':(r'\bagenda\w*|\breserva\w*|aparta tu|separa tu',6,'enlace o número para agendar'),'comprar':(r'\bcompra\w*|llevate|pidel[oa]|haz tu pedido|ordena',7,'enlace de compra o tienda')}
def _acciones(t):
    """Acciones que nombra un texto, en el orden en que aparecen."""
    t=llano(t);r=[(m.start(),k) for k,(p,_,_) in CTA_BASE.items() for m in [re.search(p,t)] if m];return [k for _,k in sorted(r)]
def _accion(f):
    """La que trae la ficha en «Acción del CTA»; si no, la primera que nombra el texto."""
    k=llano(f.get('Acción del CTA','')).strip()
    return k if k in CTA_BASE else (_acciones(f.get('CTA','')) or [''])[0]
def _catalogo(filas):
    """{acción: {minimo, necesita, dato, activo}} de la pestaña CTA."""
    if not filas: return {k:dict(minimo=m,necesita=n,dato='',activo=True) for k,(_,m,n) in CTA_BASE.items() if not n}
    r={}
    for f in filas:
        k=llano(f.get('Acción','')).strip()
        if k in CTA_BASE:
            d=str(f.get('Dato','')).strip();mi=str(f.get('Intención comercial mínima','')).strip();r[k]=dict(minimo=int(mi) if mi.isdigit() else CTA_BASE[k][1],necesita=str(f.get('Necesita','')).strip(),dato='' if llano(d) in('por definir','pendiente') else d,activo=llano(f.get('Activo','')).startswith('s'))
    return r
CTA=N(llano=llano,acciones=_acciones,accion=_accion,catalogo=_catalogo,BASE=CTA_BASE)
