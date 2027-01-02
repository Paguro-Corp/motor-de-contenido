#!/usr/bin/env python3
"""Motor de video. Uso: python3 motor.py ORDEN ... (ver GUIA.md)
 preparar                       instala dependencias y comprueba el equipo
 voces plan.json                textos exactos que se generan en ElevenLabs, uno por personaje
 preparada IDEA CONTENT-ID        copia las escenas y el plan ya listos de preparadas/IDEA, con su Content ID. Deja plan.json
 ensayo plan.json               tiempos calculados y voz en silencio, para armar y revisar las escenas SIN gastar créditos
 armar plan.json voz1.json ...  descarga las voces y calcula tiempos, subtítulos, música y efectos
 storyboard plan.json           guion y storyboard en texto, con los tiempos del ensayo. Deja salida/guion_y_storyboard.md. No gasta
 fotogramas [segundos ...]      hoja de imágenes para revisar (sin segundos: 3 por escena)
 render                         portada.jpg, maestro.mp4 y video.mp4 (unos 5 minutos)
 maestro | codificar            lo mismo que render, en dos tandas, si un equipo lento pasa de 10 minutos
 medir                          16 medidas de calidad de video.mp4
 cuadros                        solo la familia cuadros3d: escenas 3D a fotogramas. Va por tandas: repetir hasta que diga COMPLETO
 oir                            transcribe video.mp4 con un reconocedor independiente
Estilos: plan.estilo es el nombre de un módulo de modulos/. Cada uno trae su guía: modulos/<clave>/GUIA.md
"""
import json,os,re,subprocess,sys,wave,shutil,glob,unicodedata
R=os.path.dirname(os.path.abspath(__file__)); S=R+'/salida/'; sr=48000; VEL=1.1
sys.path.insert(0,R)
import modulos
from marca import M,clave
VOZ=M.voces;PRESENTA=[clave(q) for q in M.personajes] or ['narrador'];CLIENTE=clave(M.cliente);DMIN,DMAX=M.num('duracion_min'),M.num('duracion_max')
def gestos(k): return {os.path.basename(f)[len(k)+1:-5] for f in glob.glob(f'{R}/public/stickers/{k}_*.webp')}
GESTOS={k:gestos(k) for k in PRESENTA}
MOD=modulos.todos();BASE='Stickers hablando'
# Familias: «escenas» = plan.json con tipos de escena; «pieza» = componente de Remotion propio; «cuadros3d» = escenas 3D que se pasan a fotogramas.
# Un estilo nuevo es una carpeta en modulos/ con modulo.json, GUIA.md y, si es de familia «pieza», su entrada.jsx y su archivo de escenas.
def est(p=None):
    p=p or leer(R+'/src/data/reel.json');return p.get('estilo') or BASE
def mod(p=None):
    n=est(p)
    if n not in MOD: raise Alto(f'estilo desconocido: {n}. Disponibles: '+', '.join(MOD))
    return MOD[n]
def fam(p=None): return mod(p)['familia']
class Alto(Exception): pass
def sh(c,**k): return subprocess.run(c,cwd=R,capture_output=True,text=True,**k)
def norma(s): return re.sub(r'[^\w]','',unicodedata.normalize('NFC',s).lower())
def leer(f): return json.load(open(f,encoding='utf-8'))
def guardar(f,o):
    os.makedirs(os.path.dirname(f),exist_ok=True); json.dump(o,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)

def fichas(texto):
    """'[52 mil|cincuenta y dos mil], o' -> [('52 mil,', 4 palabras), ('o',1)] y el texto hablado."""
    out=[];habla=[]
    for m in re.finditer(r'\[([^|\]]+)\|([^\]]+)\](\S*)|(\S+)',texto):
        if m.group(1): v=(m.group(2)+m.group(3)); out.append((m.group(1)+m.group(3),len(v.split()))); habla.append(v)
        else: out.append((m.group(4),1)); habla.append(m.group(4))
    return out,' '.join(habla)
def leer_plan(f):
    """Los ejemplos dicen P1, P2 y CLIENTE para servir a cualquier marca: aquí toman el nombre real."""
    p=leer(f);d={'P1':PRESENTA[0],'P2':PRESENTA[-1],'CLIENTE':CLIENTE};p['avatar']=d.get(p['avatar'],p['avatar'])
    for q in p['frases']:
        if 'quien' in q: q['quien']=d.get(q['quien'],q['quien'])
    return p
def quien(p,f): return f.get('quien') or p['avatar']
def textos(p):
    d={}
    for f in p['frases']: d.setdefault(quien(p,f),[]).append(fichas(f['texto'])[1])
    return {k:((p.get('direccion','[energetic]')+' ') if k==p['avatar'] else '')+' '.join(v) for k,v in d.items()}
def revisar_plan(p):
    mal=[]
    if p['avatar'] not in GESTOS: mal.append('avatar debe ser '+' o '.join(GESTOS))
    for i,f in enumerate(p['frases'],1):
        if quien(p,f) not in (CLIENTE,p['avatar']): mal.append(f'f{i}: solo habla el avatar o {CLIENTE}')
        if fam(p)=='escenas' and f.get('gesto') not in GESTOS.get(p['avatar'],()): mal.append(f"f{i}: gesto {f.get('gesto')} no existe para {p['avatar']}")
    if fam(p)!='escenas':
        for k in('accion','cta','caption','portada','pantalla')+(('fuente',) if mod(p)['fuente_en_caption'] else ()):
            if not p.get(k): mal.append(f'falta «{k}»')
        a=R+'/'+mod(p)['pieza']
        if not os.path.exists(a): mal.append(f'falta {a}')
        elif p['id'] not in open(a,encoding='utf-8').read(): mal.append(f"{a} es de otra pieza: escribir las escenas de {p['id']}")
        if mod(p)['fuente_en_caption'] and 'fuente' not in p.get('caption','').lower(): mal.append('en este estilo la fuente va también en el caption')
    elif p['escenas'][-1]['tipo']!='cierre': mal.append('la última escena debe ser cierre')
    if p['escenas'][0].get('desde')!='f1': mal.append('la primera escena empieza en f1')
    todo=json.dumps(p,ensure_ascii=False)
    if '—' in todo or '–' in todo: mal.append('hay guiones largos')
    for w in M.prohibidas:
        if w in todo.lower(): mal.append(f'palabra prohibida: {w}')
    for e in p['escenas']:
        for c in [e.get('src'),e.get('foto') if isinstance(e.get('foto'),str) else (e.get('foto') or {}).get('src')]:
            if c and not os.path.exists(R+'/public/'+c): mal.append(f"falta public/{c}")
    if mal: raise Alto('Plan con problemas:\n- '+'\n- '.join(mal))

def grupos(fs):
    """Corta una frase en subtítulos de hasta 4 palabras y 24 letras, sin dejar artículos colgando."""
    flojas={'el','la','los','las','un','una','de','del','a','al','y','o','en','que','con','por','para','tu','tus','su','se','te','le','lo','no','más','es','si','cada'}
    n=len(fs);best=[(0,[])]+[None]*n
    for j in range(1,n+1):
        for i in range(max(0,j-4),j):
            t=' '.join(fs[i:j])
            if best[i] is None or (len(t)>24 and j-i>1): continue
            c=abs(3-(j-i))+(3 if j<n and norma(fs[j-1]) in flojas else 0)+sum(4 for x in fs[i:j-1] if x[-1] in ',.;:?!')+(1.5 if j-i==1 and len(t)<6 else 0)
            if best[j] is None or best[i][0]+c<best[j][0]: best[j]=(best[i][0]+c,best[i][1]+[j-1])
    return set(best[n][1])

def pcm(f):
    import numpy as np
    x=subprocess.run(['ffmpeg','-v','error','-i',f,'-af',f'atempo={VEL}','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(x,np.float32).copy()
def lufs(x):
    p=subprocess.run(['ffmpeg','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','ebur128','-f','null','-'],input=x.tobytes(),capture_output=True).stderr.decode()
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',p)[-1])
def nivel(x,o): return x*10**((o-lufs(x))/20)
def wav(f,x):
    import numpy as np
    os.makedirs(os.path.dirname(f),exist_ok=True);w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()

def generaciones(rutas):
    """Encuentra audio y palabras en las respuestas guardadas de creative_get_flow_run_status."""
    out=[]
    def ver(o):
        if isinstance(o,dict):
            if o.get('kind')=='audio' and o.get('words'): out.append(o)
            for v in o.values(): ver(v)
        elif isinstance(o,list):
            for v in o: ver(v)
    for f in rutas: ver(leer(f))
    return out

def preparada(idea,cid):
    o=R+'/preparadas/'+idea
    if not os.path.isdir(o): raise Alto(f'No hay nada preparado para {idea}: escribir el plan y las escenas')
    if not re.fullmatch(M['marca_prefijo']+r'-\d{4}',cid): raise Alto(f"El Content ID va como {M['marca_prefijo']}-0000")
    p=leer(o+'/plan.json');viejo=p['id'];P1=PRESENTA[0];P2=PRESENTA[-1];per=lambda t:t.replace('P1_',P1+'_').replace('P2_',P2+'_');p['avatar']={'P1':P1,'P2':P2}.get(p['avatar'],p['avatar']);m=mod(p);v=m['familia']=='cuadros3d'
    for a,b in((m['archivo'],'/'+m['pieza']),): open(R+b,'w',encoding='utf-8').write(per(open(o+'/'+a,encoding='utf-8').read().replace(viejo,cid)))
    if v:
        os.makedirs(R+'/vox/img',exist_ok=True)
        for f in glob.glob(o+'/img/*'): shutil.copy(f,R+'/vox/img/')
    p['id']=cid;guardar(R+'/plan.json',p);print('Listo: plan.json y escenas de',cid,'. Revisar la fuente hoy, y seguir con voces, cambios, presupuesto y armar.')
def ensayo(plan):
    """Tiempos por palabra calculados del texto (3,3 palabras por segundo) y voz en silencio. No usa ElevenLabs."""
    import numpy as np
    p=leer_plan(plan);revisar_plan(p);fr=[];t=.12
    for f in p['frases']:
        L=[]
        for w,n in fichas(f['texto'])[0]:
            d=.13*n+.033*len(w);L.append([w,t,t+d]);t+=d+.03+(.2 if w[-1] in ',;:' else 0)
        fr.append((quien(p,f),L));t+=.32
    dur=round(t+.8,3);x=(np.random.default_rng(1).normal(size=int(dur*sr))*.02).astype(np.float32);wav(R+'/public/voz.wav',x);tiempos(p,fr,dur);print('ENSAYO: voz de relleno. No publicar.')
def armar(plan,rutas):
    import numpy as np
    p=leer_plan(plan); revisar_plan(p); os.makedirs(S+'voz',exist_ok=True); gen=generaciones(rutas); tx=textos(p); W={};A={}
    for k,t in tx.items():
        obj=[norma(x) for x in t.split() if norma(x)]
        g=[x for x in gen if x['voice']['voice_id']==VOZ[k] and [norma(w['text']) for w in x['words'] if norma(w['text'])]==obj]
        if not g: raise Alto(f'No hay una voz de {k} con el texto exacto del plan. Generar el texto que da la orden voces.')
        g=g[-1]; f=S+f'voz/{k}.mp3'
        if not os.path.exists(f) or leer(S+f'voz/{k}.json')!=g['generation_id']:
            r=sh(['curl','-sfL','-m','90','-o',f,g.get('master_url') or g['url']])
            if r.returncode: r=sh(['curl','-sfL','-m','90','-o',f,g['url']])
            if r.returncode: raise Alto(f'No se pudo descargar la voz de {k}: {r.stderr}')
            guardar(S+f'voz/{k}.json',g['generation_id'])
        ws=[(w['start']/VEL,w['end']/VEL) for w in g['words'] if norma(w['text'])]
        if t.startswith('['): ws=ws[len([x for x in t[:t.index(']')+1].split() if norma(x)]):]
        W[k]=ws; A[k]=nivel(pcm(f),-16)
    # frases con sus palabras visibles
    pos={k:0 for k in tx}; fr=[]
    for f in p['frases']:
        k=quien(p,f); fs,_=fichas(f['texto']); L=[]
        for t,n in fs: L.append([t,W[k][pos[k]][0],W[k][pos[k]+n-1][1]]); pos[k]+=n
        fr.append((k,L))
    # tramos seguidos del mismo personaje; el corte busca el punto más silencioso
    def valle(x,a,b):
        a=max(0,a-.12);b=b+.2;v=int(.02*sr);i=int(a*sr);j=min(len(x)-v,int(b*sr))
        if j<=i: return a
        q=[(float((x[u:u+v]**2).sum()),u) for u in range(i,j,v//2)]; return min(q)[1]/sr+.01
    tr=[]
    for i,(k,L) in enumerate(fr):
        if tr and tr[-1][0]==k: tr[-1][2]=i
        else: tr.append([k,i,i])
    voz=[];t0=0;g=np.zeros(int(.13*sr),np.float32)
    for k,a,b in tr:
        x=A[k];ant=[i for i in range(a) if fr[i][0]==k];sig=[i for i in range(b+1,len(fr)) if fr[i][0]==k]
        ini=valle(x,fr[ant[-1]][1][-1][2],fr[a][1][0][1]) if ant else 0
        fin=valle(x,fr[b][1][-1][2],fr[sig[0]][1][0][1]) if sig else len(x)/sr
        s=x[int(ini*sr):int(fin*sr)].copy();n=int(.01*sr);s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n)
        for i in range(a,b+1):
            for w in fr[i][1]: w[1]=max(0,w[1]-ini+t0); w[2]=min(w[2],fin)-ini+t0
        voz+=[s,g]; t0+=(len(s)+len(g))/sr
    voz=np.concatenate(voz[:-1]+[np.zeros(int(1.0*sr),np.float32)]); dur=round(len(voz)/sr,3); wav(R+'/public/voz.wav',voz)
    tiempos(p,fr,dur)
def tiempos(p,fr,dur):
    caps=[]
    for k,L in fr:
        c=grupos([w[0] for w in L])
        for i,(t,s,e) in enumerate(L): caps.append(dict(text=(' ' if caps else '')+t,startMs=round(s*1000),endMs=round(e*1000),timestampMs=round((s+e)*500),confidence=None,pageBreakAfter=i in c))
    if fam(p)!='escenas':
        m=0
        for n,(k,L) in enumerate(fr,1):
            for _ in L: caps[m]['f']=n;m+=1
    guardar(R+'/src/data/captions.json',caps)
    def T(a):
        m=re.fullmatch(r'(?:f(\d+):)?(.+?)(?:#(\d+))?',a); fx,pal,n=m.group(1),m.group(2),int(m.group(3) or 1)
        L=fr[int(fx)-1][1] if fx else [w for _,l in fr for w in l]; h=[w[1] for w in L if norma(w[0])==norma(pal)]
        if len(h)<n: raise Alto(f'La palabra de ancla «{a}» no está en el guion')
        return round(h[n-1],3)
    def res(o):
        if isinstance(o,dict):
            o={k:res(v) for k,v in o.items()}
            if 'en' in o: o['t']=round(T(o['en'])+o.pop('mas',0),3)
            if 'tEscritoEn' in o: o['tEscrito']=T(o.pop('tEscritoEn'))
            return o
        return [res(x) for x in o] if isinstance(o,list) else o
    if fam(p)!='escenas':
        ini=lambda d:0 if d=='f1' else round(fr[int(d[1:])-1][1][0][1]-.04,3)
        esc=[{**e,'t0':ini(e['desde'])} for e in p['escenas']]
        for i,e in enumerate(esc): e['t1']=esc[i+1]['t0'] if i+1<len(esc) else dur
        V=dict(pop=.26,notification=.26,typing=.2,whoosh=.26,click=.45,papel=.34,golpe=.42,marcador=.36);sf=[dict(f=x['f'],t=max(0,round(T(x['en'])+x.get('mas',0),3)),vol=x.get('vol',V[x['f']]),dur=1.0) for x in p.get('sfx',[])]
        if mod(p)['transicion']: sf+=[dict(f=mod(p)['transicion'],t=round(e['t0']-.25,3),vol=.26,dur=.6) for e in esc[1:]]
        po=p['portada'];guardar(R+'/src/data/reel.json',dict(id=p['id'],estilo=est(p),letras=p.get('letras',''),avatar=p['avatar'],clave=[norma(c) for c in p.get('clave',[])],escenas=esc,portada={**po,'t':round(T(po['en'])+po.get('mas',0),2)},fuente=p.get('fuente',''),duracion=dur,sfx=sorted(sf,key=lambda x:x['t'])))
        if fam(p)=='cuadros3d': guardar(R+'/vox/tiempos.json',dict(caps=caps,escenas=esc,dur=dur));shutil.rmtree(R+'/vox/f',ignore_errors=True)
        sonido(dur,sum(map(ord,p['id'])));av=[]
        for e in esc:
            if e['t1']-e['t0']>7.5: av.append(f"la escena {e['tipo']} dura {e['t1']-e['t0']:.1f} s: que cambie algo dentro o partirla")
        if not DMIN<=dur<=DMAX: av.append(f'dura {dur} s; debe estar entre {DMIN} y {DMAX}')
        print(f'Listo: {dur} s, {len(esc)} escenas:',', '.join(f"{e['tipo']} {e['t0']:.1f} a {e['t1']:.1f}" for e in esc));[print('AVISO',a) for a in av] or print('Sin avisos.');return
    esc=[]
    for e in p['escenas']:
        e=res(e); e['t0']=0 if e['desde']=='f1' else round(fr[int(e['desde'][1:])-1][1][0][1]-.04,3)
        if 'enfasis' in e: e['enfasis']=T(e['enfasis'])
        esc.append(e)
    av=[]
    def ts(o):
        if isinstance(o,dict):
            if isinstance(o.get('t'),(int,float)): yield o['t'],o.get('son','pop')
            for v in o.values(): yield from ts(v)
        elif isinstance(o,list):
            for v in o: yield from ts(v)
    D=dict(pop=.4,notification=.6,typing=1.0,whoosh=.6,click=.3);V=dict(pop=.28,notification=.3,typing=.22,whoosh=.3,click=.5);sf=[]
    for i,e in enumerate(esc):
        e['t1']=esc[i+1]['t0'] if i+1<len(esc) else dur; h=sorted(ts(e))
        for t,_ in h:
            if not e['t0']-.6<=t<=e['t1']-.45: av.append(f"escena {i+1} ({e['tipo']}): algo aparece en {t:.1f} s y la escena va de {e['t0']:.1f} a {e['t1']:.1f}")
        q=[e['t0']]+[t for t,_ in h]+[e['t1']]
        if e['tipo']!='cierre' and max(b-a for a,b in zip(q,q[1:]))>3.6: av.append(f"escena {i+1} ({e['tipo']}): más de 3,6 s sin que nada cambie")
        if i: sf.append(dict(f='whoosh',t=round(e['t0']-.1,3)))
        u=-9
        for t,s in h:
            if t-u>.25: sf.append(dict(f=s,t=max(0,t)));u=t
    for x in sf: x.update(vol=V[x['f']],dur=D[x['f']])
    guardar(R+'/src/data/reel.json',dict(id=p['id'],avatar=p['avatar'],clave=[norma(c) for c in p.get('clave',[])],portada=p['portada'],escenas=esc,
      tramos=[[0 if i==0 else round(fr[i][1][0][1]-.03,3),999 if i==len(fr)-1 else round(fr[i+1][1][0][1]-.03,3),f['gesto']] for i,f in enumerate(p['frases'])],
      golpes=[e['enfasis'] for e in esc if 'enfasis' in e],fondos=[dict(tipo='cuadricula',t0=0,t1=esc[1]['t0']),dict(tipo='navy',t0=esc[1]['t0'],t1=esc[-1]['t0']),dict(tipo='cuadricula',t0=esc[-1]['t0'],t1=dur)],
      duracion=dur,volumenMusica=1.0,sfx=sf,prueba=bool(p.get('prueba'))))
    sonido(dur,sum(map(ord,p['id'])))
    if not DMIN<=dur<=DMAX: av.append(f'dura {dur} s; debe estar entre {DMIN} y {DMAX}')
    print(f'Listo: {dur} s, {len(esc)} escenas.'); [print('AVISO',a) for a in av] or print('Sin avisos.')

def sonido(dur,seed):
    """Música y efectos propios, hechos con código: no gastan créditos ni usan bibliotecas."""
    import numpy as np
    rng=np.random.default_rng(seed);N=int((dur+.2)*sr);m=np.zeros(N,np.float32);beat=60/[100,104,108][seed%3];tono=[0,2,-2,3][seed%4];f=lambda n:440*2**((n+tono-69)/12)
    def add(t,x):
        i=int(t*sr);j=min(N,i+len(x))
        if i<N: m[i:j]+=x[:j-i]
    ac=[[[57,60,64],[53,57,60],[48,52,55],[55,59,62]],[[48,52,55],[57,60,64],[53,57,60],[55,59,62]]][seed%2];bar=4*beat;t=0;k=0
    while t<dur:
        a=ac[k%4];tt=np.arange(int(bar*1.15*sr))/sr;env=np.minimum(tt/.35,1)*np.clip((bar*1.15-tt)/.5,0,1)
        add(t,sum(np.sin(2*np.pi*f(n+o)*tt+d)*v for n in a for o,v,d in((0,.045,0),(12,.014,1),(-12,.03,.5))).astype(np.float32)*env)
        for s in range(8):
            if s in(1,5): continue
            n=a[(s*2+k)%3]+12*(1+(s%4==3));td=np.arange(int(.5*sr))/sr
            add(t+s*beat/2,((np.sin(2*np.pi*f(n)*td)+.35*np.sin(8*np.pi*f(n)*td)*np.exp(-td*22))*np.exp(-td*8)*.085*np.minimum(td/.003,1)).astype(np.float32))
        for s in(0,2):
            td=np.arange(int(.25*sr))/sr;add(t+s*beat,(np.sin(2*np.pi*(52*td+3.6*(1-np.exp(-td*30))))*np.exp(-td*14)*.16).astype(np.float32))
        t+=bar;k+=1
    propia=R+'/public/musica/marca.mp3'
    if os.path.exists(propia):   # la base instrumental de la marca, en bucle con cruce de medio segundo
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',propia,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy();c=int(.5*sr);r=np.linspace(0,1,c,dtype=np.float32);y=x
        while len(y)<N: y=np.concatenate([y[:-c],y[-c:]*(1-r)+x[:c]*r,x[c:]])
        m=y[:N].copy()
    wav(R+'/public/musica/base.wav',nivel(m,-28))
    def ef(n,x):
        q=R+f'/public/sfx/{n}.wav';wav(q,x/np.max(np.abs(x))*.6);sh(['ffmpeg','-v','error','-y','-i',q,q[:-3]+'mp3'])
    rng=np.random.default_rng(2);td=np.arange(int(.35*sr))/sr
    ef('pop',np.sin(2*np.pi*(380*td+900*td**2))*np.exp(-td*28));ef('click',rng.normal(size=len(td))*np.exp(-td*220)+np.sin(2*np.pi*1400*td)*np.exp(-td*120))
    ef('notification',np.sin(2*np.pi*880*td)*np.exp(-td*14)+np.where(td>.11,np.sin(2*np.pi*1318*td)*np.exp(-(td-.11)*12),0))
    tw=np.arange(int(.5*sr))/sr;n=np.convolve(rng.normal(size=len(tw)),np.ones(24)/24,'same');ef('whoosh',n*np.sin(np.pi*tw/.5)**2)
    ty=np.zeros(sr)
    for q in np.arange(0,.95,.085):
        i=int((q+rng.uniform(0,.03))*sr);L=min(int(.03*sr),sr-i);ty[i:i+L]+=rng.normal(size=L)*np.exp(-np.arange(L)/sr*260)
    ef('typing',ty)
    if fam()=='cuadros3d':
        tp=np.arange(int(.32*sr))/sr;n=rng.normal(size=len(tp));n=n-np.convolve(n,np.ones(9)/9,'same');ef('papel',n*np.exp(-tp*16)*(1+.6*np.sin(2*np.pi*31*tp)))
        ef('golpe',np.sin(2*np.pi*(95*tp-60*tp**2))*np.exp(-tp*24)+.35*n*np.exp(-tp*70))
        n=np.convolve(rng.normal(size=len(tp)),np.ones(5)/5,'same');ef('marcador',n*np.sin(np.pi*np.minimum(tp/.3,1))**.6*(1+.4*np.sin(2*np.pi*58*tp)))

def rotulos(o):
    """Los textos que se ven en una escena del plan."""
    if isinstance(o,dict):
        for k,v in o.items():
            if k in('texto','titulo','linea','chico','grande') and isinstance(v,str): yield v
            elif isinstance(v,(dict,list)): yield from rotulos(v)
    elif isinstance(o,list):
        for v in o: yield from rotulos(v)
def storyboard(f):
    p=leer_plan(f);ensayo(f);r=leer(R+'/src/data/reel.json');caps=leer(R+'/src/data/captions.json');L=[f"# {p['id']}: {p.get('titulo','')}",'',f"Estilo: {est(p)}. Presenta: {p['avatar']}. Dura unos {r['duracion']:.0f} segundos. Tiempos calculados, sin voz real.",'','## Guion','',' '.join(fichas(q['texto'])[1] for q in p['frases']),'','## Storyboard','','| # | Segundos | Se oye | Se ve |','|---|---|---|---|']
    for n,(e,o) in enumerate(zip(r['escenas'],p['escenas']),1):
        oye=''.join(c['text'] for c in caps if e['t0']-.02<=c['startMs']/1000<e['t1']-.02).strip();ve=' · '.join(dict.fromkeys(rotulos(o)))
        L.append(f"| {n} | {e['t0']:.1f} a {e['t1']:.1f} | {oye} | {e['tipo'].replace('_',' ')}{': '+ve if ve else ''} |")
    if p.get('pantalla'): L+=['','**Textos en pantalla:** '+' · '.join(p['pantalla'])]
    L+=['','## Caption','',p.get('caption',''),'',f"**CTA:** {p.get('cta','')}"];os.makedirs(S,exist_ok=True);open(S+'guion_y_storyboard.md','w',encoding='utf-8').write('\n'.join(L)+'\n');print('Listo: salida/guion_y_storyboard.md')
def navegador():
    for n in('google-chrome','chromium','chromium-browser','chrome'):
        if shutil.which(n): return shutil.which(n)
    return None
def nav_op(): return [f'--browser-executable={navegador()}'] if navegador() else []
def corre(c):
    r=sh(c,env={**os.environ,'REMOTION_DISABLE_TELEMETRY':'1'})
    if r.returncode: raise Alto((r.stderr+r.stdout)[-1800:])
def identidad():
    """Pasa colores, fuentes y personajes de Variables a los estilos."""
    c=lambda k:M[k];guardar(R+'/src/data/marca.json',dict(colores=dict(base=c('color_oscuro'),azul=c('color_principal'),fucsia=c('color_acento'),rosa=c('color_acento_2'),naranja=c('color_acento_3')),titulos=M['fuente_titulos'],textos=M['fuente_textos'],pesosTitulos=pesos(M['fuente_titulos'],(700,800)),pesosTextos=pesos(M['fuente_textos'],(500,600,700)),cliente=dict(clave=CLIENTE,nombre=M.cliente),marca=M['marca_nombre']))
def pesos(n,quiero):
    return [w for w in quiero if os.path.exists(f"{R}/public/fonts/{clave(n).replace('_','-')}-latin-{w}-normal.woff2")]
def bundle(): identidad();corre(['npx','remotion','bundle',mod()['entrada'],'--out-dir=bundle','--log=error'])
def letras(h):
    """Con "letras": "marca" en plan.json, Vox escribe titulares y rótulos con la fuente de títulos de la marca."""
    if leer(R+'/src/data/reel.json').get('letras')!='marca': return h
    n=clave(M['fuente_titulos']).replace('_','-');w=max(pesos(M['fuente_titulos'],(600,700,800)) or [0]);f=f'{n}-latin-{w}-normal.woff2'
    if not w: raise Alto('No está la fuente de títulos de la marca: motor.py preparar')
    shutil.copy(f'{R}/public/fonts/{f}',R+'/vox/fonts/marca.woff2')
    return h.replace('<style>','<style>\n'+''.join("@font-face{font-family:'Marca';font-weight:%d;src:url(fonts/marca.woff2) format('woff2')}\n"%q for q in(400,500)),1).replace("black: '\"Archivo Black\"', serif: '\"Newsreader\"'","black: '\"Marca\"', serif: '\"Marca\"'")
def paginas():
    identidad();os.makedirs(R+'/vox/img',exist_ok=True)
    for f in glob.glob(R+'/public/stickers/*.webp')+glob.glob(R+'/public/logo*.webp'): shutil.copy(f,R+'/vox/img/')
    c=leer(R+'/src/data/marca.json')['colores'];h=letras(open(R+'/vox/kit_head.html',encoding='utf-8').read().rstrip()).replace('__ACENTO3__',c['naranja']).replace('__ACENTO__',c['fucsia']);cola="\n</script>\n</div>\n</body></html>\n";x=''.join('\n'+open(R+'/vox/'+f,encoding='utf-8').read().replace('__ACENTO3__',c['naranja']).replace('__ACENTO2__',c['rosa']).replace('__ACENTO__',c['fucsia']).replace('__PRINCIPAL__',c['azul']) for f in('utiles.js','graficas.js','pieza.js','arranque.js'))
    open(R+'/vox/vox.html','w',encoding='utf-8').write(h+x+cola);open(R+'/vox/borr.html','w',encoding='utf-8').write(h.replace('const W = 1080, H = 1920','const W = 540, H = 960').replace('<canvas id="c" width="1080" height="1920"','<canvas id="c" width="540" height="960"')+x+cola)
def shot(pag,sal,ts,tope=0):
    r=sh(['node','vox/shot.mjs',navegador() or '',pag,sal,ts,str(tope)])
    if r.returncode or 'ERR' in r.stdout: raise Alto((r.stdout+r.stderr)[-1800:])
    return r.stdout
def cuadros(tope=520):
    import time
    fin=time.time()+tope;paginas();os.makedirs(R+'/vox/f',exist_ok=True);r=leer(R+'/src/data/reel.json');fps=15
    for n,e in enumerate(r['escenas'],1):
        a,b=round(e['t0']*fps),round(e['t1']*fps)+(1 if n==len(r['escenas']) else 0);faltan=[i for i in range(a,b) if not os.path.exists(R+f'/vox/f/{i:05d}.jpg')]
        if not faltan: continue
        q=fin-time.time()
        if q<25: break
        print(f"escena {n} ({e['tipo']}):",shot(f"vox.html?e={e['tipo']}&a=6&b=10&d=16",'vox/f/%.jpg',f'{faltan[0]/fps}:{b/fps}:{fps}',q-15).strip().split(chr(10))[-1],flush=True)
    N=round(r['escenas'][-1]['t1']*fps);h=sum(os.path.exists(R+f'/vox/f/{i:05d}.jpg') for i in range(N));print(f'{h} de {N} cuadros.','COMPLETO' if h>=N else 'Repetir: motor.py cuadros');return h>=N
def fotogramas(seg):
    if fam()=='cuadros3d':
        paginas();r=leer(R+'/src/data/reel.json');shutil.rmtree(S+'fot',ignore_errors=True);os.makedirs(S+'fot');ts=[float(x) for x in seg];n=0
        for e in r['escenas']:
            q=[t for t in ts if e['t0']<=t<e['t1']] if ts else [round(e['t0']+(e['t1']-e['t0'])*k,2) for k in(.3,.62,.95)]
            if q: shot(f"borr.html?e={e['tipo']}&a=5&b=8&d=14&ss=1.5",S+f'fot/{n:02d}_%.jpg',','.join(map(str,q)));n+=1
        fs=sorted(glob.glob(S+'fot/*.jpg'));o=S+'revision_1.jpg';sh(['ffmpeg','-v','error','-y','-pattern_type','glob','-i',S+'fot/*.jpg','-vf',f'scale=330:-1,tile=6x{(len(fs)+5)//6}:padding=6','-frames:v','1',o]);print('Abrir con Read y mirar cada imagen:',o,sep='\n');return
    r=leer(R+'/src/data/reel.json'); ts=[float(x) for x in seg] or [0]+[round(e['t0']+(e['t1']-e['t0'])*q,2) for e in r['escenas'] for q in(.25,.6,.93)]
    bundle(); shutil.rmtree(S+'fot',ignore_errors=True); os.makedirs(S+'fot')
    r=sh(['node','stills.mjs',navegador() or '',*map(str,ts)])
    if r.returncode: raise Alto(r.stderr[-1500:])
    fs=sorted(glob.glob(S+'fot/*.jpeg'));hojas=[]
    for i in range(0,len(fs),12):
        l=S+'fot/l.txt';open(l,'w').write(''.join(f"file '{x}'\n" for x in fs[i:i+12]));o=S+f'revision_{i//12+1}.jpg'
        sh(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l,'-vf','tile=6x2','-frames:v','1',o]);hojas.append(o)
    print('Abrir con Read y mirar cada imagen:',*hojas,sep='\n')
def ff(*a): return sh(['ffmpeg','-hide_banner',*a]).stderr
def lev(f):
    o=ff('-i',f,'-af','ebur128=peak=true','-f','null','-');return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
def maestro():
    os.makedirs(S,exist_ok=True)
    for f in('maestro.mp4','video.mp4','portada.jpg'):
        if os.path.exists(S+f): os.remove(S+f)
    if fam()=='cuadros3d':
        if not cuadros(1): raise Alto('Faltan cuadros: repetir motor.py cuadros hasta que diga COMPLETO')
        x=sh(['ffmpeg','-v','error','-y','-framerate','15','-i','vox/f/%05d.jpg','-vf','fps=30','-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','public/vox_base.mp4'])
        if x.returncode: raise Alto(x.stderr)
        shutil.copy(R+f"/vox/f/{round(leer(R+'/src/data/reel.json')['portada']['t']*15):05d}.jpg",R+'/public/vox_portada.jpg')
    bundle()
    corre(['npx','remotion','still','bundle','Portada',S+'portada.jpg','--image-format=jpeg','--jpeg-quality=92','--log=error',*nav_op()])
    corre(['npx','remotion','render','bundle','Reel',S+'maestro.mp4',f'--concurrency={min(4,os.cpu_count() or 2)}','--image-format=jpeg','--jpeg-quality=95','--crf=16','--audio-codec=aac','--audio-bitrate=256k','--log=error','--timeout=180000',*nav_op()])
    print('Listo el maestro. Sigue: motor.py codificar')
def codificar():
    if not os.path.exists(S+'maestro.mp4'): raise Alto('Falta maestro.mp4: ejecutar motor.py maestro')
    d=leer(R+'/src/data/reel.json')['duracion'];I,_=lev(S+'maestro.mp4');af=f'volume={-13.7-I}dB,alimiter=limit=0.74:level=false:attack=3:release=60';kb=min(1100,int(6.2*8388.6/d-135));log=S+'paso'
    v=['-c:v','libx264','-preset','slow','-profile:v','high','-pix_fmt','yuv420p','-b:v',f'{kb}k','-maxrate','2500k','-bufsize','4000k','-passlogfile',log]
    ff('-y','-i',S+'maestro.mp4',*v,'-pass','1','-an','-f','null','/dev/null')
    ff('-y','-i',S+'maestro.mp4','-af',af,*v,'-pass','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-ar','48000','-b:a','128k','-movflags','+faststart',S+'video.mp4')
    if not os.path.exists(S+'video.mp4'): raise Alto('ffmpeg no dejó video.mp4')
    print('Listo:',S+'video.mp4',S+'portada.jpg')
def render(): maestro();codificar()
def medir():
    F,M=S+'video.mp4',S+'maestro.mp4';p=json.loads(sh(['ffprobe','-v','error','-show_streams','-show_format','-of','json',F]).stdout)
    v=[s for s in p['streams'] if s['codec_type']=='video'][0];a=[s for s in p['streams'] if s['codec_type']=='audio'][0];d=float(p['format']['duration']);mb=int(p['format']['size'])/1048576
    L,pk=lev(F);mus=lev(R+'/public/musica/base.wav')[0];voz=lev(R+'/public/voz.wav')[0]
    ss=float(re.findall(r'All:([\d.]+)',ff('-i',F,'-i',M,'-lavfi','ssim','-f','null','-'))[-1]);bl=len(re.findall('black_start',ff('-i',F,'-vf','blackdetect=d=0.03','-an','-f','null','-')))
    fz=len(re.findall('freeze_duration',ff('-i',F,'-vf','freezedetect=n=-60dB:d=2','-an','-f','null','-')))
    c=leer(R+'/src/data/captions.json');r=leer(R+'/src/data/reel.json');gap=sum((b['startMs']-x['endMs'])/1000>.8 for x,b in zip(c,c[1:]));ln=[];s=''
    for x in c:
        s+=x['text']
        if x['pageBreakAfter']: ln.append(s.strip());s=''
    Q=[('Tamaño',f"{v['width']}x{v['height']}",(v['width'],v['height'])==(1080,1920)),('Fotogramas por segundo',v['r_frame_rate'],v['r_frame_rate']=='30/1'),('Formato de color',v['pix_fmt'],v['pix_fmt']=='yuv420p'),('Audio',a['codec_name'],a['codec_name']=='aac'),
     ('Duración s',round(d,2),DMIN<=d<=DMAX),('Volumen LUFS',L,abs(L+14)<=.6),('Pico dBFS',pk,pk<-.5),('Música bajo la voz dB',round(voz-mus,1),11<=voz-mus<=13),('Peso MB',round(mb,2),mb<=6.6),('Parecido con el maestro',round(ss,4),ss>=mod()['ssim']),
     ('Fotogramas negros',bl,bl==0),('Congelados de más de 2 s',fz,fz==0),('Silencios de más de 0,8 s',gap,gap<=1),('Gestos',len({t[2] for t in r['tramos']}),len({t[2] for t in r['tramos']})>=3) if fam()=='escenas' else ('Escenas distintas',len(r['escenas']),len({e['tipo'] for e in r['escenas']})==len(r['escenas'])>=5),('Avatar',r['avatar'],r['avatar'] in GESTOS),('Subtítulo más largo',max(map(len,ln)),max(map(len,ln))<=30)]
    for n,x,ok in Q: print('OK ' if ok else 'MAL',n,x)
    guardar(S+'calidad.json',[[n,str(x),bool(ok)] for n,x,ok in Q]);b=sum(o for *_,o in Q);print(f'{b} de 16');return b==16
def oir():
    import importlib.util
    if not importlib.util.find_spec('sherpa_onnx'): sh([sys.executable,'-m','pip','install','--break-system-packages','-q','sherpa-onnx'])
    d='/tmp/asr/sherpa-onnx-whisper-small/small-'
    if not os.path.exists(d+'tokens.txt'):
        os.makedirs('/tmp/asr',exist_ok=True)
        r=sh('curl -sfL -m 280 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 | tar xj -C /tmp/asr',shell=True)
        if r.returncode: raise Alto('No se pudo bajar el reconocedor. Registrar que la voz quedó sin comprobar.')
    import sherpa_onnx,numpy as np,difflib
    rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language=M.idioma[:2],num_threads=2)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+'/public/voz.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    c=leer(R+'/src/data/captions.json');fin=[k['endMs']/1000 for k in c if k['text'].strip()[-1] in '.!?'];cor=[0]
    for i,t in enumerate(fin):
        if i+1==len(fin) or fin[i+1]-cor[-1]>24: cor.append(t+.12)
    tx=''
    for a,b in zip(cor,cor[1:]):
        s=rec.create_stream();s.accept_waveform(16000,x[int(a*16000):int(b*16000)]);rec.decode_stream(s);tx+=' '+s.result.text
    g=''.join(k['text'] for k in c);q=difflib.SequenceMatcher(None,norma(g),norma(tx),autojunk=False).ratio();print('Oído:',tx.strip());print('Guion:',g.strip());print(f"Parecido {q:.2f}",'OK' if q>=.88 else 'REVISAR: comparar palabra por palabra')
    A,B=[[w for w in map(norma,t.split()) if w] for t in(g,tx)]
    for op,i,j,k,l in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if op!='equal': print('  distinto:',' '.join(A[i:j]) or '(nada)','->',' '.join(B[k:l]) or '(nada)')
def fuentes():
    """Baja de Fontsource (Google Fonts, licencia libre) las fuentes de la marca que falten."""
    for k,qs in(('fuente_titulos',(700,800)),('fuente_textos',(500,600,700))):
        s=clave(M[k]).replace('_','-');f=lambda w:f'{R}/public/fonts/{s}-latin-{w}-normal.woff2'
        if any(os.path.exists(f(w)) for w in qs): continue
        r=sh(['npm','install','--no-save','--no-audit','--no-fund','--loglevel=error','@fontsource/'+s])
        if r.returncode: raise Alto(f'La fuente «{M[k]}» no está en Fontsource. Escoger una de fontsource.org o copiar sus archivos .woff2 a public/fonts con el nombre {os.path.basename(f(qs[0]))}')
        for w in qs:
            o=f'{R}/node_modules/@fontsource/{s}/files/{s}-latin-{w}-normal.woff2'
            if os.path.exists(o): os.makedirs(R+'/public/fonts',exist_ok=True);shutil.copy(o,f(w))
        if not any(os.path.exists(f(w)) for w in qs): raise Alto(f'La fuente «{M[k]}» no trae los grosores que usa el video: escoger otra')
def preparar():
    for b in('node','ffmpeg','ffprobe','curl'):
        if not shutil.which(b): raise Alto('Falta '+b)
    r=sh(['npm','install','--no-audit','--no-fund','--loglevel=error'])
    if r.returncode: raise Alto(r.stderr[-1500:])
    r=sh([sys.executable,'-c','import numpy'])
    if r.returncode: sh([sys.executable,'-m','pip','install','--break-system-packages','-q','numpy'])
    fuentes()
    print('Listo. Navegador:',navegador() or 'ninguno instalado: Remotion intentará bajar el suyo')
if __name__=='__main__':
    a=sys.argv[1:]
    try:
        if not a: print(__doc__)
        elif a[0]=='voces':
            p=leer_plan(a[1]);revisar_plan(p)
            for k,t in textos(p).items(): print(f'{k} | voice_id {VOZ[k]} | {len(t)} letras\n{t}\n')
        elif a[0]=='armar': armar(a[1],a[2:])
        elif a[0]=='preparada': preparada(a[1],a[2])
        elif a[0]=='ensayo': ensayo(a[1])
        elif a[0]=='storyboard': storyboard(a[1])
        elif a[0]=='cuadros': cuadros()
        elif a[0]=='fotogramas': fotogramas(a[1:])
        elif a[0]=='medir': sys.exit(0 if medir() else 1)
        else: {'preparar':preparar,'render':render,'maestro':maestro,'codificar':codificar,'oir':oir}[a[0]]()
    except Alto as x: print('ALTO:',x);sys.exit(2)
