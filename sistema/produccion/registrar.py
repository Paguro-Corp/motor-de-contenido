#!/usr/bin/env python3
"""V2, reglas de producción. No se conecta a nada: lee respuestas guardadas y dice qué escribir.
La idea aprobada manda. V2 le busca estilo y personaje con el planificador; nunca cambia la idea para que quepa en un estilo (DEC-004).
RUTAS = respuestas guardadas (_save_result_to_file) de get_values y de create_file de Drive, en cualquier orden.
 agenda AAAA-MM-DDTHH:MM RUTAS                      qué toca producir, qué falta asignar y qué está detenido
 candado AHORA tomar|confirmar|soltar CLAVE RUTAS   evita dos corridas a la vez. Sin candado no se escribe nada
 aprobaciones AHORA RUTAS                           lee los estados que el responsable marcó en la hoja y dice qué registrar
 aprobar-ideas AHORA decisiones.json RUTAS          registra la respuesta que el responsable dio en un chat
 estilos AHORA RUTAS                                estilos que se pueden usar hoy, con su cupo, y para qué sirve cada uno
 planificar AHORA aptitud.json RUTAS                asigna estilo y personaje a las ideas aprobadas que no los tienen
 asignar AHORA IDEA RUTAS                           reserva el Content ID
 presupuesto AHORA IDEA PROD letras magnific RUTAS  comprueba la aprobación y los topes ANTES de gastar
 avance AHORA IDEA ETAPA RUTAS                      anota «En producción» o «Control de calidad» y confirma que sigue aprobada
 cambios plan.json IDEA RUTAS                       compara la pieza con la idea aprobada
 paquete AHORA plan.json IDEA RUTAS                 carpeta, metadata y filas para el publicador, en 3 pasos
decisiones.json = [{"idea":"IDEA-...","decision":"Aprobada|Rechazada|Cambios","cita":"palabras exactas del responsable"}]
aptitud.json = {"IDEA-...":{"estilos":{"<cada estilo de la orden estilos>":{"sirve":true,"puntaje":8,"motivo":"por qué"}},"personaje":"","reasignar":false}}
"""
import sys
from nucleo import *
import modulos,planificador
C=CTA
from marca import clave
MOD=modulos.todos()
FORMATOS=('','Reel','Educational Motion')   # los que producción sabe hacer. Ver docs/FORMATOS.md para sumar otro
EXTRA=['Estilo','Personaje','Costo máximo','Hora','Asignación']   # columnas R a V de Plan semanal. Las llena V2
CONGELA=PLAN[:9]
V31='Stickers hablando'                              # así se leía un estilo vacío hasta la V3.1
ULTIMA=(22,0) # una pieza extra de hoy no sale después de esta hora
AV_CAL={'PUBLISHED':'✅ Publicado','PUBLISHING':'🗓️ Listo y programado','QUEUED':'🗓️ Listo y programado','READY':'🗓️ Listo y programado'}
AV_PLAN={'Por producir':'⏳ En cola de producción','En producción':'🎬 En producción','Control de calidad':'🔍 Control de calidad','Lista':'🗓️ Listo y programado','Reautorizar':'⚠️ Error: necesita tu respuesta','Fallida':'⚠️ Error en la producción'}
def estilo(f): return str(f.get('Estilo','')).strip()
def modulo(f):
    if estilo(f) not in MOD: raise Alto(f"{f['ID idea']}: no hay un módulo para el estilo «{estilo(f) or 'sin asignar'}»")
    return MOD[estilo(f)]
def margen(f): return MOD.get(estilo(f),{}).get('margen_min',120)   # minutos mínimos entre empezar a producir y la hora de salida
def asignada(f): return bool(str(f.get('Asignación','')).strip())
def _h(v): return huella(v)
def ficha_v31(f): return _h([f[c] for c in CONGELA[1:]]+[estilo(f) or V31])
def coincide(d,f):
    """La aprobación vale si la idea es la misma. Las de la V3.1 incluían estilo y personaje; las más viejas, la fecha: se comparan como se aprobaron."""
    if d['Huella aprobada'] in(ficha(f),ficha_v31(f)): return True
    if (estilo(f) or V31)!=V31: return False
    m=re.search(r'\d{4}-\d\d-\d\d',d['Destinos autorizados'])
    return any(d['Huella aprobada']==_h([x]+[f[c] for c in CONGELA[1:]]) for x in {f['Fecha de publicación'],m[0] if m else ''})
def autorizada(e,f):
    if f['Decisión']!='Aprobada': raise Alto(f"{f['ID idea']} no está aprobada (dice {f['Decisión'] or 'nada'}). No se produce ni se publica")
    d=[y for y in e.dec if y['ID']==f['ID decisión'] and y['Tipo']=='Aprobación de idea' and y['Estado']=='Vigente' and y['Quién']==APR and y['Aplica a']==f['ID idea']]
    if not d: raise Alto(f"No hay una aprobación vigente del responsable para {f['ID idea']} en Decisiones")
    if not any(coincide(y,f) for y in d): raise Alto(f"La ficha de {f['ID idea']} cambió después de aprobarse. Pedir autorización otra vez")
    return d[0]
def vigente(e,x,f):
    """La aprobación registrada sigue valiendo y el color sigue en verde."""
    d=autorizada(e,f);c,donde=color(x,f['ID idea'])
    if c!='APROBADO': raise Alto(f"{f['ID idea']} ya no está en verde ({donde}: {c}). Detener la pieza: no gastar, no programar")
    return d
def fija(e,x,f):
    """Aprobada antes de la DEC-004, viendo su estilo: ese estilo no se cambia sin preguntar."""
    return autorizada(e,f)['Huella aprobada']!=ficha(f)
def a_tiempo(e,f): return e.ahora+timedelta(minutes=margen(f))<=sale(f)
def otra_hora(e,f,ps):
    """Pieza extra de hoy aprobada tarde: la siguiente media hora posible, a 60 minutos o más de cualquier otra. '' si ya no cabe."""
    hoy=f'{e.ahora:%Y-%m-%d}'
    if f['Fecha de publicación']!=hoy or hora(f)==HORA: return ''   # la diaria sale a su hora o no sale
    t=e.ahora+timedelta(minutes=margen(f));t=t.replace(second=0,microsecond=0)+timedelta(minutes=(-t.minute)%30)
    oc=[sale(p) for p in ps if p is not f and p['Fecha de publicación']==hoy and p['Decisión'] not in('Rechazada','Retirada')]+[K.cuando(r) for r in e.cal if r['Tipo de registro']=='REAL' and r['Estado']!='CANCELLED' and r['Fecha de publicación']==hoy]
    while t.date()==e.ahora.date() and (t.hour,t.minute)<=ULTIMA:
        if all(abs((t-o).total_seconds())>=3600 for o in oc if o): return f'{t:%H:%M}'
        t+=timedelta(minutes=30)
    return ''
def agenda(ahora,rutas):
    e,x=leer(rutas,ahora);hoy=e.ahora.date();todas=tabla(x,'Plan semanal',PLAN);ps=[p for p in todas if not prueba(p['ID idea'])];pr=tabla(x,'Presupuesto');out={'por_asignar':[],'producir':[],'detenidas':[],'sin_idea_aprobada':[]}
    modo=next((p['Valor'] for p in pr if p['Concepto']=='Producción'),'')
    out['interruptor_publicacion']=e.interruptor();out['produccion']=modo
    for k in range(0,HORIZONTE+1):
        d=f'{hoy+timedelta(k):%Y-%m-%d}';f=sorted([p for p in ps if p['Fecha de publicación']==d and p['Decisión']=='Aprobada'],key=hora)
        if not f and k in(1,2,3): out['sin_idea_aprobada'].append(d)
        for p in f:
            if en_calendario(e,p['ID idea']): continue
            if k==0 and not a_tiempo(e,p) and p['Estado']=='Por producir': out['detenidas'].append([d,p['ID idea'],'Ya no alcanza para hoy']);continue
            try:
                vigente(e,x,p)
                if p['Estado'] in('Reautorizar','Fallida'): out['detenidas'].append([d,p['ID idea'],p['Estado'],p['Nota']])
                elif not asignada(p) and not fija(e,x,p): out['por_asignar'].append({'fecha':d,'idea':p['ID idea'],**{c:p[c] for c in('Hook','Mensaje','Dato aprobado','Fuente','CTA','Caption propuesto','Advertencias')}})
                else: modulo(p);out['producir'].append({'fecha':d,'hora':hora(p),'estilo':estilo(p),'personaje':p.get('Personaje') or p['Presentador'],'idea':p['ID idea'],'content_id':p['Content ID'],'estado':p['Estado']})
            except Alto as z: out['detenidas'].append([d,p['ID idea'],str(z)])
    if modo!='Automática': out['alto']=f'Producción dice «{modo}». No producir';out['producir']=[];out['por_asignar']=[]
    out['simulacro']=[p['ID idea'] for p in todas if prueba(p['ID idea']) and p['Decisión']=='Aprobada' and p['Estado']=='Por producir']
    out['pendientes_de_respuesta']=[[p['Fecha de publicación'],p['ID idea']] for p in ps if p['Decisión'] in('','Pendiente') and p['Fecha de publicación']>f'{hoy:%Y-%m-%d}']
    out['reales_de_hoy']=[{c:r[c] for c in('Publication ID','Estado','Publicado el','URL de publicación','Último error')} for r in e.cal if r['Fecha de publicación']==f'{hoy:%Y-%m-%d}' and r['Tipo de registro']=='REAL']
    out['atascadas']=[r['Publication ID'] for r in e.cal if r['Tipo de registro']=='REAL' and r['Estado'] in('FAILED','PUBLISHING','APPROVED','REVIEW')]
    print(json.dumps(out,ensure_ascii=False,indent=1))
def aprobaciones(ahora,rutas):
    """Compara lo que el responsable marcó en la hoja con lo registrado. No decide nada por él."""
    e,x=leer(rutas,ahora)
    for n in('Calendario','Decisiones','Ejecuciones','Estado del proyecto'):   # leída y vacía es normal en una marca nueva
        if n not in e.leidas: raise Alto(f'Falta leer la pestaña {n}')
    h,ids=hoja_ideas(x);ps=tabla(x,'Plan semanal',PLAN);lista=panel(x);hoy=f'{e.ahora:%Y-%m-%d}'
    A,B,C,D=[],[],[],[];av=[];hecho={'aprobadas':[],'rechazadas':[],'retiradas':[]}
    en_plan={}
    for p in ps:
        if p['ID idea'] in en_plan: raise Alto(f"{p['ID idea']} está dos veces en Plan semanal")
        en_plan[p['ID idea']]=p
    for i in lista:
        if i not in en_plan: av.append(f'{i} está en {PANEL} pero no en Plan semanal: no se aprueba')
    def registrar(p,donde,f):
        i=p['ID idea'];t=prueba(i);z=next((y for y in e.dec if y['Tipo']=='Aprobación de idea' and y['Estado']=='Vigente' and y['Aplica a']==i and coincide(y,p)),None)
        if z: n=z['ID']
        else:
            c=e.fila_dec(**{'Decisión':(f'Aprobación SIMULADA de {i} para una prueba. No es del responsable' if t else f"Aprobó la idea {i}, «{p['Hook']}», marcando APROBADO en {donde}. Autoriza producir, programar y publicar sin otra aprobación si la pieza respeta la ficha (DEC-001)"),'Quién':'Claude (prueba)' if t else APR,'Aplica a':i,'Origen':f'Base de ideas, {donde}. Detectado {e.sello()}','Tipo':'Aprobación de idea','Huella aprobada':ficha(p),'Destinos autorizados':'Ninguno: prueba' if t else f"{RED} | {CUENTA} | {p['Fecha de publicación']} {hora(p)}",'Modo':'SIMULADA' if t else 'REAL'});n=c['valores'][0][0];B.append(conv(c))
        p.update({'Decisión':'Aprobada','Palabras del aprobador':f'Marcó {VALOR["APROBADO"]} en {donde}','Fecha de la decisión':e.sello(),'ID decisión':n,'Estado':'En producción' if p['Content ID'] else 'Por producir','Nota':''})
        hecho['aprobadas'].append([p['Fecha de publicación'],i,donde])
    def escribir(p): C.append(celda('Plan semanal',f"K{p['_f']}:Q{p['_f']}",[[p[c] for c in PLAN[10:]]]))
    for p in ps:
        i=p['ID idea'];f=ids.get(i,[])
        if len(f)!=1:
            if p['Fecha de publicación']>=hoy: av.append(f'{i} aparece {len(f)} veces en Ideas: no se toca')
            continue
        f=f[0];d=p['Decisión'];m,donde=color(x,i)
        if d=='Aprobada':
            if m=='APROBADO': continue
            r=en_calendario(e,i)
            if any(q['Estado'] in('PUBLISHED','PUBLISHING') for q in r):
                if m=='RECHAZADO': av.append(f'{i} ya se publicó o se está publicando: no se puede retirar desde aquí')
                continue
            for q in r:
                C.append(celda('Calendario',f"K{q['_f']}",[['CANCELLED']]));C.append(celda('Calendario',f"AD{q['_f']}",[['Ninguna. El responsable retiró la aprobación en la hoja']]))
                B.append(conv(e.fila_ej(**{'Tipo de registro':'REAL','Content ID':q['Content ID'],'Publication ID':q['Publication ID'],'Acción':f'Cancelada: El responsable retiró la aprobación de {i} en la hoja','Estado anterior':q['Estado'],'Estado nuevo':'CANCELLED'})));q['Estado']='CANCELLED'
            pubs={q['Publication ID'] for q in r}
            for y in e.dec:
                if y['Estado']=='Vigente' and (y['ID']==p['ID decisión'] or y['Tipo']=='Aprobación' and y['Publication ID'] in pubs): C.append(celda('Decisiones',f"F{y['_f']}",[[f'Retirada por el responsable en la hoja, {e.sello()}']]))
            p.update({'Decisión':'Retirada','Estado':'No producir','Nota':f'El responsable quitó la aprobación en la hoja, {e.sello()}'});escribir(p);hecho['retiradas'].append(i);continue
        if i in lista and (lista[i][1] or 'PENDIENTE')!=(marca(f['Estado']) or 'PENDIENTE'): av.append(f'{i} tiene un color distinto en Ideas y en {PANEL}: vale el más prudente. Marcarlo en {PANEL}')
        if m=='APROBADO':
            if not a_tiempo(e,p):
                h2=otra_hora(e,p,ps)
                if h2 and not en_calendario(e,i):
                    av.append(f"{i} se aprobó después de su hora límite: pasa de las {hora(p)} a las {h2} de hoy");p['Hora']=h2;C.append(celda('Plan semanal',f"U{p['_f']}",[[h2]]));registrar(p,donde,f);escribir(p);continue
                n='Aprobada tarde: su fecha ya pasó. Falta una fecha nueva'
                if p['Nota']!=n: p['Nota']=n;escribir(p);av.append(f'{i}: {n}')
                continue
            if en_calendario(e,i): av.append(f'{i} ya tiene una pieza en el Calendario: no se repite');continue
            registrar(p,donde,f);escribir(p)
        elif m=='RECHAZADO' and d not in('Rechazada','Retirada'):
            p.update({'Decisión':'Rechazada','Palabras del aprobador':f'Marcó {VALOR["RECHAZADO"]} en {donde}','Fecha de la decisión':e.sello(),'Estado':'No producir'});escribir(p);hecho['rechazadas'].append(i)
    # Ideas aprobadas una por una que no estaban en la semana: toman la primera fecha libre.
    ocupadas={p['Fecha de publicación'] for p in ps if not prueba(p['ID idea']) and p['Decisión'] not in('Rechazada','Retirada')}|{r['Fecha de publicación'] for r in e.cal if r['Tipo de registro']=='REAL' and r['Estado']!='CANCELLED'}
    ult=max([p['_f'] for p in ps] or [1])
    for i,fs in ids.items():
        if i in en_plan or not any(marca(f['Estado'])=='APROBADO' for f in fs): continue
        if len(fs)!=1: av.append(f'{i} está repetida en Ideas: no se toca');continue
        f=fs[0]
        if en_calendario(e,i): av.append(f'{i} ya tiene una pieza en el Calendario: no se repite');continue
        if f['Formato'] not in FORMATOS: av.append(f"{i} es {f['Formato']}: el publicador todavía no lo envía. El responsable decide si se adapta a video");continue
        k=1
        while f'{e.ahora+timedelta(k):%Y-%m-%d}' in ocupadas or k==1 and e.ahora.hour>=20: k+=1
        d=f'{e.ahora+timedelta(k):%Y-%m-%d}'
        if f['Vigencia'] and d>f['Vigencia']: av.append(f"{i} vence el {f['Vigencia']} y la primera fecha libre es {d}: El responsable decide");continue
        if not prueba(i): ocupadas.add(d)
        ult+=1;p=dict.fromkeys(PLAN+EXTRA,'');p.update({'Estilo':estilo(f),'Personaje':f.get('Personaje') or f['Presentador'],'Costo máximo':f.get('Costo máximo',''),'Hora':HORA,'_f':ult,'Fecha de publicación':d,'ID idea':i,'Hook':f['Hook principal'],'Mensaje':f"{f['Idea general']} {f['Solución']}".strip(),'Dato aprobado':f['Dato clave'],'Fuente':f['Fuente'],'Presentador':f['Presentador'],'CTA':f['CTA'],'Caption propuesto':f['Caption'],'Advertencias':f.get('Advertencias') or f['Recursos visuales']})
        registrar(p,f"Ideas, celda {K.letra(h.index('Estado')+1)}{f['_f']}",f);p['Nota']='Aprobada fuera de la semana: tomó la primera fecha libre';ps.append(p);en_plan[i]=p
        C.append(celda('Plan semanal',f'A{ult}:V{ult}',[[p[c] for c in PLAN+EXTRA]]))
    n=sum(map(len,hecho.values()))
    if n: B.append(conv(e.fila_ej(**{'Tipo de registro':'TEST' if all(prueba(a[1] if isinstance(a,list) else a) for v in hecho.values() for a in v) else 'REAL','Acción':'Se leyeron las decisiones de la hoja. '+'. '.join(f"{k.capitalize()}: {', '.join(a[1] if isinstance(a,list) else a for a in v)}" for k,v in hecho.items() if v),'Siguiente acción':'Producir lo aprobado' if hecho['aprobadas'] else ''})))
    for i,fs in ids.items():
        if len(fs)!=1: continue
        f=fs[0];p=en_plan.get(i);r=en_calendario(e,i);a=d=vid=ig=''
        if r:
            q=r[-1];d=q['Fecha de publicación'];vid=q['Archivo multimedia'];ig=q['URL de publicación'];a=AV_CAL.get(q['Estado'],'⚠️ Error: revisar en el Calendario')
        elif p:
            c=color(x,i)[0];d=p['Fecha de publicación'] if c!='RECHAZADO' else ''
            if p['Decisión']=='Aprobada': a=AV_PLAN.get(p['Estado'],p['Estado'])
            elif 'tarde' in p['Nota'] and c=='APROBADO': a='⚠️ Error: aprobada tarde, falta fecha'
            else: a='🔴 No se hace' if c=='RECHAZADO' else '🟡 Pendiente de aprobación'
        elif any(i in z for z in av): a='⚠️ Error: necesita tu respuesta'
        c1=h.index('Fecha de publicación')+1;L=K.letra
        if (f['Fecha de publicación'],f['Avance'],f['Video final'])!=(d,a,vid): D.append(celda('Ideas',f"{L(c1)}{f['_f']}:{L(c1+2)}{f['_f']}",[[d,a,vid]]))
        if ig and f['Enlace publicado']!=ig: D.append(en_ideas(h,f,'Enlace publicado',ig))
    D.append(celda(PANEL,'B4',[[e.sello()]]))
    salida(A+B+C+D,**hecho,avisos=av,cambios=n)
def usables(x):
    lab=tabla(x,'Laboratorio') if x.get('Laboratorio') else [];fi=tabla(x,'Estilos') if x.get('Estilos') else []
    d,fuera=planificador.distribucion(fi,MOD,lab,K.sin_tildes)
    if M.sin_personajes:
        for n in [n for n in d if MOD[n]['personaje']=='obligatorio']: del d[n];fuera.append(f'{n}: necesita un personaje y la marca no usa')
    if not d: raise Alto('No hay ningún estilo disponible: revisar la pestaña Estilos')
    return d,fuera
def estilos(ahora,rutas):
    e,x=leer(rutas,ahora);d,fuera=usables(x)
    print(json.dumps({'evaluar_cada_idea_en':{n:{'cuenta_bien':MOD[n]['cuenta_bien'],'no_sirve':MOD[n]['no_sirve'],'personaje':MOD[n]['personaje'],'por_semana':c['cupo'],'dias_preferidos':sorted(c['dias'],key=planificador.DIAS.index),**({'experimento':True} if c['prueba'] else {}),'guia':f"modulos/{MOD[n]['clave']}/GUIA.md"} for n,c in d.items()},'no_disponibles':fuera},ensure_ascii=False,indent=1))
def nivel(x,nombre,otro=5):
    for f in x.get('Parámetros',[]):
        if len(f)>1 and f[0]==nombre and str(f[1]).isdigit(): return min(10,max(1,int(f[1])))
    return otro
def planificar(ahora,arch,rutas):
    """La idea ya está aprobada: aquí solo se decide con qué estilo y quién la presenta. La ficha no se toca."""
    e,x=leer(rutas,ahora);apt=json.load(open(arch,encoding='utf-8'));d,fuera=usables(x);h,ids=hoja_ideas(x);cs=[];av=[];P={p['Concepto']:p['Valor'] for p in tabla(x,'Presupuesto')}
    if 'Asignación' not in x['Plan semanal'][0]: raise Alto('Falta la columna Asignación en Plan semanal')
    ps=[p for p in tabla(x,'Plan semanal',PLAN) if not prueba(p['ID idea']) and p['Decisión']=='Aprobada'];por=[];resto=[]
    for p in ps:
        i=p['ID idea'];pide=i in apt
        if pide:
            vigente(e,x,p)
            if en_calendario(e,i): raise Alto(f'{i} ya tiene su pieza programada: no se reasigna')
            if fija(e,x,p): raise Alto(f'{i} se aprobó con el estilo {estilo(p)}: cambiarlo pide otra vez su color')
            if asignada(p) and not apt[i].get('reasignar'): raise Alto(f'{i} ya tiene estilo asignado. Para cambiarlo: «reasignar»: true y el motivo')
            por.append(p)
        elif estilo(p) and (asignada(p) or p['Content ID'] or en_calendario(e,i)): resto.append((p['Fecha de publicación'],estilo(p),p.get('Personaje') or p['Presentador']))
    otra=set(apt)-{p['ID idea'] for p in por}
    if otra: raise Alto(f"No están aprobadas en Plan semanal: {', '.join(sorted(otra))}")
    buenas=[];sin=[]
    for p in por:
        try: planificador.repartir([p],[],apt,d,MOD);buenas.append(p)
        except planificador.NoCabe as z:
            if 'ningún estilo' not in str(z): raise Alto(str(z))
            sin.append([p['ID idea'],str(z)]);cs.append(celda('Plan semanal',f"P{p['_f']}:Q{p['_f']}",[['Reautorizar',str(z)]]))
    try: pl=planificador.repartir(buenas,resto,apt,d,MOD,nivel(x,'Diversidad audiovisual')) if buenas else []
    except planificador.NoCabe as z: raise Alto(str(z))
    n=lambda s:str(P.get(s,'')).replace(',','.')
    for q in pl:
        p=next(z for z in buenas if z['ID idea']==q['idea']);m=MOD[q['estilo']];co=f"{n('ElevenLabs por video')} ElevenLabs y {min(int(num(P.get('Magnific por video',0))),50*m['fotos'])} Magnific"
        nota=f"{e.sello()} | {q['estilo']} {q['puntaje']}/10. {q['motivo']}"+(f" Ese día suele ir {q['reorganizada']}." if q['reorganizada'] else '')
        cs+=[celda('Plan semanal',f"G{p['_f']}",[[q['personaje']]]),celda('Plan semanal',f"R{p['_f']}:T{p['_f']}",[[q['estilo'],q['personaje'],co]]),celda('Plan semanal',f"V{p['_f']}",[[nota]])]
        f=ids[p['ID idea']][0]
        for c,v in(('Estilo',q['estilo']),('Personaje',q['personaje']),('Costo máximo',co)):
            if c in h: cs.append(en_ideas(h,f,c,v))
    if pl: cs.append(conv(e.fila_ej(**{'Tipo de registro':'REAL','Acción':'V2 asignó estilo y personaje: '+'; '.join(f"{q['idea']} {q['estilo']} con {q['personaje']}" for q in pl),'Siguiente acción':'Producir'})))
    salida(cs,asignadas=pl,sin_estilo=sin,no_disponibles=fuera)
def asignar(ahora,idea,rutas):
    e,x=leer(rutas,ahora);f=fila(x,idea);vigente(e,x,f)
    if not asignada(f) and not fija(e,x,f): raise Alto(f'{idea} no tiene estilo asignado: ejecutar primero planificar')
    modulo(f)
    if f['Content ID']: print(json.dumps({'content_id':f['Content ID'],'nota':'Ya estaba asignado: retomar con la orden recuperar de calendario.py. No repetir generaciones pagadas'},ensure_ascii=False));return
    o=K.o_nuevo(e,N(idea=idea));salida([conv(c) for c in o['cambios']]+[celda('Plan semanal',f"O{f['_f']}:P{f['_f']}",[[o['content_id'],'En producción']])],content_id=o['content_id'],carpeta=f"02_Produccion/{o['content_id']}_[tema]",publicar=f['Fecha de publicación'],hora=hora(f),estilo=estilo(f),ficha={c:f[c] for c in CONGELA+['Advertencias']})
def avance(ahora,idea,etapa,rutas):
    e,x=leer(rutas,ahora)
    if etapa not in('En producción','Control de calidad'): raise Alto('La etapa es «En producción» o «Control de calidad»')
    f=fila(x,idea);vigente(e,x,f);h,ids=hoja_ideas(x)
    if not f['Content ID']: raise Alto('Primero asignar el Content ID')
    salida([celda('Plan semanal',f"P{f['_f']}",[[etapa]]),en_ideas(h,ids[idea][0],'Avance',AV_PLAN[etapa])],nota='Sigue aprobada')
def num(s): 
    try: return float(str(s).replace(',','').strip() or 0)
    except ValueError: return 0
def presupuesto(ahora,idea,prod,letras,mg,rutas):
    e,x=leer(rutas,ahora);fi=fila(x,idea);vigente(e,x,fi);P={p['Concepto']:p['Valor'] for p in tabla(x,'Presupuesto')};C=tabla(x,'Créditos');mes=ahora[:7];mal=[];r={}
    for s,nuevo in(('ElevenLabs',num(letras)),('Magnific',num(mg))):
        a=P.get(f'{s} por video','');z=re.search(r'([\d.]+) '+s,str(fi.get('Costo máximo','')));a=a if a=='' or not z else min(num(a),float(z[1].replace('.','')));b=P.get(f'{s} por mes','')
        if a=='' or b=='': raise Alto(f'Falta un tope de {s}')
        ya=sum(num(c['Créditos']) for c in C if c['Servicio']==s and c['ID producción']==prod);m=sum(num(c['Créditos']) for c in C if c['Servicio']==s and str(c['Fecha'])[:7]==mes)
        r[s]=dict(maximo_de_este_gasto=nuevo,ya_en_esta_pieza=ya,tope_video=num(a),gastado_en_el_mes=m,tope_mes=num(b))
        if ya+nuevo>num(a): mal.append(f'{s}: {ya+nuevo:.0f} pasa el tope por video de {num(a):.0f}')
        if m+nuevo>num(b): mal.append(f'{s}: {m+nuevo:.0f} pasa el tope del mes de {num(b):.0f}')
    print(json.dumps(r,ensure_ascii=False,indent=1))
    if mal: raise Alto('No gastar. '+'; '.join(mal)+'. Solo el responsable puede subir un tope')
    print('Dentro de los topes.')
def leer_x(rutas):
    x={}
    for r in rutas:
        j=json.load(open(r,encoding='utf-8'));h=str(j.get('range','')).split('!')[0].strip("'")
        if h: x[h]=nombres(j.get('values',[]))
    return x
def visibles(o,k=''):
    if isinstance(o,dict):
        for a,b in o.items():
            if a not in('hora','paso','desde','en','mas','src','foto','son','tipo','gesto','enfasis','tEscritoEn','id','clave','ejemplos','enlace','nota','accion','produccion','version') or isinstance(b,(dict,list)) and a not in('clave','ejemplos'): yield from visibles(b,a)
    elif isinstance(o,list):
        for b in o: yield from visibles(b,k)
    elif isinstance(o,str): yield re.sub(r'\[([^|\]]+)\|[^\]]+\]',r'\1',o)
def cifras(t): return {re.sub(r'[.,]+$','',c) for c in re.findall(r'\d[\d.,]*',t)}
def accion(p): return p.get('accion') or p['escenas'][-1]['accion']
def cambios(p,f):
    """Diferencias que obligan a pedir otra autorización."""
    mal=[];ap=' '.join(str(f[c]) for c in CONGELA);ej=set(map(str,p.get('ejemplos',[])))
    n=[c for c in cifras(' '.join(visibles(p)))-cifras(ap)-ej if not(c.isdigit() and int(c)<=10)]
    if n: mal.append('cifras que no estaban en la ficha: '+', '.join(sorted(n)))
    q=f.get('Personaje') or f['Presentador']
    if q in M.personajes and p['avatar']!=clave(q): mal.append(f"el personaje asignado es {q} y el plan dice {p['avatar']}")
    if p.get('estilo',V31)!=(estilo(f) or V31): mal.append(f"el estilo asignado es {estilo(f)} y el plan dice {p.get('estilo',V31)}")
    ac=C.llano(accion(p));pide=C.accion(f)
    if not pide: mal.append('no se entiende qué acción pide el CTA aprobado: llenar «Acción del CTA» en Plan semanal')
    elif ac!=pide: mal.append(f'cambió la acción del CTA: la idea pide {pide} y el plan dice {ac}')
    g=re.sub(r'\[([^|\]]+)\|[^\]]+\]',r'\1',' '.join(q['texto'] for q in p['frases'][:3]));h=set(re.findall(r'\w+',K.sin_tildes(f['Hook'])));u=set(re.findall(r'\w+',K.sin_tildes(g)))
    if h and len(h&u)/len(h)<.6: mal.append('el arranque ya no es el hook aprobado')
    if ej and 'ejemplo' not in json.dumps([p.get('escenas'),p.get('pantalla')],ensure_ascii=False).lower(): mal.append('hay cifras de ejemplo sin el aviso en pantalla')
    if f['Fuente'].strip() and not p.get('fuente'): mal.append('falta la fuente')
    if MOD.get(estilo(f),{}).get('fuente_en_caption') and 'fuente' not in K.sin_tildes(p.get('caption','')): mal.append('en este estilo la fuente también va en el caption')
    if '—' in json.dumps(p,ensure_ascii=False): mal.append('hay un guion largo')
    return mal
def cobertura(p,f):
    """Qué parte de las palabras con contenido del mensaje aprobado se oye o se ve en la pieza. Es una pista para revisar, no una condena."""
    w=lambda t:{z[:5] for z in re.findall(r'[a-z0-9ñ]{4,}',K.sin_tildes(t).lower())}-{'para','como','este','esta','pero','porqu','cuand','donde','todos','tiene','puede','desde','entre','sobre'}
    a=w(f['Mensaje']);return 1 if not a else len(a&w(' '.join(visibles(p))+' '+' '.join(q['texto'] for q in p['frases'])))/len(a)
def paquete(ahora,plan,idea,rutas):
    e,x=leer(rutas,ahora);p=json.load(open(plan,encoding='utf-8'));f=fila(x,idea);d=vigente(e,x,f);m=cambios(p,f)
    if m: raise Alto('No respeta la idea aprobada: '+'; '.join(m)+'. Corregir la pieza. Si la idea no se puede contar sin cambiarla, poner Estado «Reautorizar» en Plan semanal y pedir autorización')
    if f['Content ID']!=p['id']: raise Alto('El Content ID del plan no es el de Plan semanal')
    if not e.ahora+timedelta(minutes=12)<sale(f): raise Alto('Ya es tarde para esa fecha')
    A=e.archivos;b=lambda t:next((i for i,a in A.items() if re.fullmatch(t,a.get('title',''))),None)
    dia=f['Fecha de publicación'];hh=hora(f);pk=b(f"{hh.replace(':','')}_{RED}_{p['id']}");v=b(r'07_video_v\d+\.mp4');po=b(r'07_portada_v\d+\.jpg');ca=b(r'caption_v1\.txt');mt=b(r'metadata_v2\.json');fd=b(re.escape(dia))
    if not(v and po): raise Alto('Faltan las respuestas guardadas de create_file de 07_video_vN.mp4 y 07_portada_vN.jpg')
    u=lambda i:f'https://drive.google.com/file/d/{i}/view'
    for i in(v,po):
        l='salida/'+('video.mp4' if i==v else 'portada.jpg');n=os.path.getsize(os.path.join(os.path.dirname(os.path.abspath(__file__)),l))
        if int(A[i]['fileSize'])!=n: raise Alto(f"{A[i]['title']} mide distinto en Drive que {l}: subirlo otra vez")
    if not(pk and ca and fd):
        open('caption_v1.txt','w',encoding='utf-8').write(p['caption'].strip());r={'Fecha de publicación':dia,'Hora':hh,'Plataforma':RED,'Content ID':p['id']}
        print(json.dumps({'paso':'1 de 3','carpeta':K.carpeta(r),'subir_en_esa_carpeta':'caption_v1.txt','repetir':'agregando las respuestas guardadas de la carpeta del día, la carpeta del paquete y caption_v1.txt'},ensure_ascii=False,indent=1));return
    if A[pk].get('parentId')!=fd: raise Alto('La carpeta del paquete no está dentro de la del día')
    if p['cta'] not in p['caption']: raise Alto('El CTA debe estar tal cual en el caption')
    json.dump({'Content ID':p['id'],'Título':p['titulo'],'Idea de origen':idea,'ID producción':p['produccion'],'Campaña':M.get('campana') or 'Reconocimiento de marca','Objetivo':next((q.get('Objetivo de campaña','') for q in hoja_ideas(x)[1].get(idea,[]) if isinstance(q,dict)),'') or ('Likes' if accion(p)=='like' else 'Seguidores'),'Guía interactiva':'No lleva','Archivo multimedia':u(v),'Portada':u(po),'CTA':p['cta'],'Hashtags':p['hashtags']},open('datos.json','w'),ensure_ascii=False)
    o=K.o_programar(e,N(desde_pub=None,datos='datos.json',caption='caption_v1.txt',plataforma=RED,formato='Reel',cuenta=CUENTA,fecha=dia,hora=hh,carpeta=pk,caption_id=ca,metadata_id='x'*25,repetir=False));P=o['publicacion'];r=e.pub(P)
    a=K.o_aprobar(e,N(pub=P,modo='REAL',cita='-'));y=a['drive'][0]
    if not mt:
        c=y['contenido'];c['change_note']='Primera versión del paquete';c['approval']['basis']=f"Aprobación de la idea {idea} ({d['ID']}) según DEC-001. El responsable no revisó la pieza final"
        json.dump(c,open('metadata_v2.json','w',encoding='utf-8'),ensure_ascii=False,indent=2);print(json.dumps({'paso':'2 de 3','subir_en_la_carpeta_del_paquete':'metadata_v2.json','ahora_usado':ahora,'repetir':'con el mismo AHORA y agregando la respuesta guardada de metadata_v2.json'},ensure_ascii=False,indent=1));return
    if json.load(open('metadata_v2.json',encoding='utf-8'))['approval']['approved_at']!=e.sello(): raise Alto('Usar el mismo AHORA del paso 2')
    r['Metadata vigente']=u(mt);q=K.o_validar(e,N(pub=P,no_publicada=False))
    if not q['lista']: raise Alto('Validación: '+'; '.join(z['revision']+': '+z['detalle'] for z in q['revisiones'] if not z['ok']))
    cs=[c for c in o['cambios']+a['cambios']+q['cambios'] if c['hoja']!='Calendario']
    for c in cs:
        w=c['valores'][0]
        if c['hoja']=='Decisiones': w[2]=f"Autorizada por la aprobación de la idea {idea} ({d['ID']}), según la regla DEC-001. El responsable no revisó la pieza final. Idea: «{f['Hook']}»";w[6]='Regla DEC-001'
        elif 'Aprobación final' in w[7]: w[7]=f"Autorizada por la idea aprobada {idea} ({d['ID']}). Versión {p.get('version','1')}"
    salida([conv(c) for c in cs]+[celda('Plan semanal',f"P{f['_f']}",[['Lista']]),celda('Calendario',f"A{r['_f']}:AP{r['_f']}",[[r[c] for c in K.COL]])],paso='3 de 3',validacion=r['Validación'],nota='La fila del Calendario va de última: al escribirla, el publicador la toma.')
if __name__=='__main__':
    a=sys.argv[1:]
    try:
        if not a: print(__doc__)
        elif a[0]=='agenda': agenda(a[1],a[2:])
        elif a[0]=='candado': candado(a[1],a[2],a[3],a[4:])
        elif a[0]=='aprobaciones': aprobaciones(a[1],a[2:])
        elif a[0]=='aprobar-ideas': aprobar(a[1],a[2],a[3:])
        elif a[0]=='asignar': asignar(a[1],a[2],a[3:])
        elif a[0]=='presupuesto': presupuesto(a[1],a[2],a[3],a[4],a[5],a[6:])
        elif a[0]=='estilos': estilos(a[1],a[2:])
        elif a[0]=='planificar': planificar(a[1],a[2],a[3:])
        elif a[0]=='avance': avance(a[1],a[2],a[3],a[4:])
        elif a[0]=='cambios':
            P=json.load(open(a[1],encoding='utf-8'));F=fila(leer_x(a[3:]),a[2]);m=cambios(P,F);z=cobertura(P,F)
            if z<.5: print(f'AVISO: en la pieza solo está el {z:.0%} de las palabras del mensaje aprobado. Releer la idea y confirmar que se cuenta completa.')
            print('No respeta la idea aprobada: '+'; '.join(m) if m else 'Respeta la idea aprobada.');sys.exit(2 if m else 0)
        elif a[0]=='paquete': paquete(a[1],a[2],a[3],a[4:])
        else: print(__doc__)
    except (Alto,K.Alto) as z: print('ALTO:',z);sys.exit(2)
