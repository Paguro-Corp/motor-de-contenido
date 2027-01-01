"""Planificador de estilos de V2. Parte de la idea aprobada y le busca la forma: nunca al revés (DEC-004).
Recibe qué tan bien cuenta cada estilo cada idea (lo juzga V2 al leerla), y reparte según la distribución, los días preferidos, la variedad y los experimentos."""
from datetime import datetime,timedelta
import re
from marca import M
DIAS=['lunes','martes','miercoles','jueves','viernes','sabado','domingo']
HABITUAL={'Stickers hablando':(2,'lunes, jueves'),'Kurzgesagt':(3,'martes, viernes, domingo'),'Vox':(2,'miercoles, sabado')}
PERSONAJES=tuple(M.personajes) or ('Sin personaje',)
CERCA=2   # la distribución y los días solo escogen entre estilos que cuentan la idea casi igual de bien: hasta 2 puntos menos que el mejor
MINIMO=5  # por debajo de esto el estilo no representa la idea: es mejor no producirla que deformarla
class NoCabe(Exception): pass
def dia(d): return DIAS[datetime.strptime(d,'%Y-%m-%d').weekday()]
def distribucion(filas,mods,laboratorio,llano):
    """{estilo:{cupo,dias,prueba}} que hoy se puede usar. filas = pestaña Estilos; sin ella, la distribución habitual."""
    filas=filas or [{'Estilo':k,'Uso':'Habitual','Por semana':str(v[0]),'Días preferidos':v[1]} for k,v in HABITUAL.items()];r={};fuera=[]
    lab={llano(f.get('Estilo','')).strip() for f in laboratorio if 'APROBADO' in str(f.get('Decisión','')).upper()}
    for f in filas:
        n=f.get('Estilo','').strip();u=llano(f.get('Uso',''))
        if not n: continue
        if u not in('habitual','experimento'): fuera.append(f'{n}: {f.get("Uso") or "sin uso"}');continue
        if n not in mods: fuera.append(f'{n}: todavía no tiene módulo en el motor');continue
        if u=='experimento' and llano(n) not in lab: fuera.append(f'{n}: su muestra no está aprobada en Laboratorio');continue
        c=re.sub(r'\D','',str(f.get('Por semana','')));r[n]=dict(cupo=int(c or 0),dias={q for q in DIAS if q in llano(f.get('Días preferidos',''))},prueba=u=='experimento')
    return r,fuera
def sirve(m,a,f):
    """Requisitos objetivos del módulo, además del juicio de V2."""
    if not a.get('sirve'): return a.get('motivo') or 'V2 dice que no cuenta bien la idea'
    if isinstance(a.get('puntaje'),(int,float)) and 1<=a['puntaje']<MINIMO: return f"solo llega a {a['puntaje']} de 10"
    if 'cifra' in m['pide'] and not re.search(r'\d',str(f['Dato aprobado'])+str(f['Hook'])): return 'el estilo pide una cifra y la idea no la tiene'
    if 'fuente' in m['pide'] and not str(f['Fuente']).strip(): return 'el estilo pide una fuente y la idea no la tiene'
    return ''
def repartir(ideas,fijas,apt,dist,mods,variedad=5):
    """ideas = filas por asignar; fijas = [(fecha,estilo,personaje)] ya puestas. Devuelve la mejor combinación completa.
    Manda la idea: un estilo que no la cuenta bien no entra aunque sea su día. Tampoco uno que la cuente claramente peor que otro. Después pesan el cupo semanal, el día preferido y no repetir seguidos."""
    ideas=sorted(ideas,key=lambda f:f['Fecha de publicación']);op={}
    for f in ideas:
        i=f['ID idea'];a=apt.get(i,{}).get('estilos',{});falta=[n for n in dist if n not in a]
        if falta: raise NoCabe(f'{i}: falta evaluar {", ".join(falta)}')
        no={n:sirve(mods[n],a[n],f) for n in dist};si=[n for n in dist if not no[n]]
        if not si: raise NoCabe(f'{i}: ningún estilo disponible la cuenta bien ({"; ".join(f"{n}: {m}" for n,m in no.items())}). No deformarla: avisar')
        for n in si:
            p=a[n].get('puntaje')
            if not isinstance(p,(int,float)) or not 1<=p<=10: raise NoCabe(f'{i}: el puntaje de {n} va de 1 a 10')
        hab=[n for n in si if not dist[n]['prueba']];mejor=max(a[n]['puntaje'] for n in hab or si);op[i]=[(n,a[n]['puntaje']) for n in si if a[n]['puntaje']>=mejor-CERCA]
    D=lambda s:datetime.strptime(s,'%Y-%m-%d');dias=sorted({f['Fecha de publicación'] for f in ideas});peso=variedad/2
    def nota(pl):
        t=0;U=dict(fijas_e);U.update({f['Fecha de publicación']:n for f,n in pl})
        for f,n in pl:
            d=f['Fecha de publicación'];t+=dict(op[f['ID idea']])[n]*1.5+(3 if dia(d) in dist[n]['dias'] else 0)
            for q in(-1,1): t-=peso*.5*(U.get(f'{D(d)+timedelta(q):%Y-%m-%d}')==n)
        sem={}
        for d,n in U.items(): s=D(d)-timedelta(D(d).weekday());sem.setdefault(s,{}).setdefault(n,0);sem[s][n]+=1
        for s in {D(d)-timedelta(D(d).weekday()) for d in dias}:
            for n,c in dist.items(): t-=2.5*max(0,sem.get(s,{}).get(n,0)-c['cupo'])+(100 if c['prueba'] and sem.get(s,{}).get(n,0)>c['cupo'] else 0)
        return t
    fijas_e={d:n for d,n,_ in fijas};haz=[[]]
    for f in ideas: haz=sorted((h+[(f,n)] for h in haz for n,_ in op[f['ID idea']]),key=nota,reverse=True)[:150]
    sem={}
    for d,n in [(f['Fecha de publicación'],n) for f,n in haz[0]]+list(fijas_e.items()): k=(D(d)-timedelta(D(d).weekday()),n);sem[k]=sem.get(k,0)+1
    pasa=[n for (_,n),c in sem.items() if n in dist and dist[n]['prueba'] and c>dist[n]['cupo']]
    if pasa: raise NoCabe(f'{pasa[0]} es un experimento y pasaría su cupo semanal: buscar otro estilo para una de las ideas')
    # Personaje: alternar, sin pasar el máximo de seguidas. «Sin personaje» solo si el estilo lo permite y V2 lo pide.
    maxi=1 if variedad>=7 else 2 if variedad>=4 else 3;P={d:p for d,_,p in fijas};r=[]
    for f,n in haz[0]:
        d=f['Fecha de publicación'];a=apt[f['ID idea']];q=a.get('personaje','')
        if q in('Sin personaje',' y '.join(PERSONAJES)) and mods[n]['personaje']=='opcional': p=q
        else:
            cu={z:sum(v==z for v in P.values()) for z in PERSONAJES}
            def seguidas(z):
                c=0
                for s in(-1,1):
                    t=D(d)+timedelta(s)
                    while P.get(f'{t:%Y-%m-%d}')==z: c+=1;t+=timedelta(s)
                return c
            p=min(PERSONAJES,key=lambda z:(seguidas(z)>=maxi,cu[z],seguidas(z)))
        P[d]=p;sc=dict(op[f['ID idea']])[n];hab=next((z for z,c in dist.items() if dia(d) in c['dias'] and not c['prueba']),'')
        r.append(dict(idea=f['ID idea'],fecha=d,estilo=n,personaje=p,puntaje=sc,reorganizada=hab if hab and hab!=n else '',motivo=a['estilos'][n].get('motivo','')))
    return r
