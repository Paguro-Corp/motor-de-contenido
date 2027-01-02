"""Cuatro marcas inventadas y muy distintas pasan por el mismo motor: contexto, hojas, ideas, aprobación y storyboard. Sin tocar el código y sin gastar."""
import glob,hashlib,json,os,shutil,subprocess,sys,tempfile,zipfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/herramientas',R+'/pruebas']
import versiones as V,instalacion as IN
from hojas import Marca
ok=[0,0];A='2027-01-04T09:00'
def ver(n,c,x=''): ok[1]+=1;ok[0]+=bool(c);print(('OK  ' if c else 'MAL ')+n,'' if c else str(x)[:700])
def sello(): return hashlib.sha256(b''.join(open(f,'rb').read() for f in sorted(glob.glob(R+'/sistema/**/*.py',recursive=True)+glob.glob(R+'/sistema/**/*.md',recursive=True)))).hexdigest()
antes=sello();huellas={}
def carpeta(m,T,**k):
    shutil.rmtree(T+'/hojas',ignore_errors=True);os.makedirs(T+'/hojas')
    for n,(t,v) in enumerate(m.H.items()): json.dump({'range':f"'{t.replace('C:','')}'!A1:Z9",'values':v},open(f'{T}/hojas/{n:02d}.json','w'))
    json.dump({'Google Drive':'OK','Google Sheets':'OK',**k},open(T+'/conexiones.json','w'))
for f in sorted(glob.glob(R+'/pruebas/marcas/*.json')):
    c=json.load(open(f,encoding='utf-8'));n=c['variables']['marca_nombre'];T=tempfile.mkdtemp();o=IN.llenar(f,T);j=json.load(open(T+'/marca.json'));j.update(id_base='HOJA_DE_PRUEBA_1',id_calendario='HOJA_DE_PRUEBA_2')
    m=Marca(**j) if not j['personaje_1'] else None
    if not m:   # identidad propia: los gestos de ejemplo con el nombre del personaje
        ide=T+'/ide';shutil.copytree(R+'/marca/identidad.ejemplo',ide)
        for g in glob.glob(ide+'/stickers/luz_*'): shutil.copy(g,g.replace('luz_',j['personaje_1'].lower()+'_'))
        json.dump(j,open(T+'/m.json','w'));q=subprocess.run([sys.executable,R+'/herramientas/construir.py',T+'/m.json','--identidad',ide,'--salida',T+'/e'],capture_output=True,text=True);assert not q.returncode,q.stdout
        m=Marca();m.T=T;[zipfile.ZipFile(f'{T}/e/paquetes/{z}.zip').extractall(f'{T}/{d}') for z,d in(('agente_ideas','i'),('motor','m'))]
    else: ide=R+'/marca/identidad.ejemplo'
    W=json.load(open(T+'/escribir.json'));x={'base':{t:v for t,v in m.H.items() if t not in('C:Listas','Calendario','Ejecuciones','Decisiones','Estado del proyecto')},'calendario':{t.replace('C:',''):v for t,v in m.H.items() if t in('C:Listas','Calendario','Ejecuciones','Decisiones','Estado del proyecto')}}
    V.aplicar(x,dict(pestanas_nuevas=[],escribir_en_este_orden=W));m.H={**x['base'],**{('C:' if t=='Listas' else '')+t:v for t,v in x['calendario'].items()}}
    for g in m.H['Variables']:
        if g[2] in('id_base','id_calendario'): g[3]=j[g[2]]
    m.H['Presupuesto'][1][1]='Bloqueada';[m.H['Presupuesto'][q].__setitem__(1,'') for q in range(2,6)]
    todo=json.dumps([m.H[t] for t in('Variables','Público','Listas')],ensure_ascii=False);ver(f'{n}: no queda nada de la Marca Demo',not any(w in todo for w in('Marca Demo','Dueño ocupado','Don Carlos','negocios pequeños')))
    carpeta(m,T);r=IN.revisar(T,ide);ver(f'{n}: los pasos 1 a 6 quedan listos con solo el contexto',all(p['estado']=='Listo' for p in r['pasos'][:6]) and r['sigue'].startswith('Paso 7'),[p for p in r['pasos'][:6] if p['estado']!='Listo'])
    L=[]
    for i in c['ideas']:
        e=i.pop('_espera',None);i={**i,'Fecha de publicación':'2027-01-%02d'%(5+int(i['ID'][-2:]))}
        if e: q=m.corre('i','ideas.py','proponer',A,m.ideas([i]));ver(f"{n}: devuelve «{i['Hook principal'][:38]}…» por {e}",'ALTO' in str(q) and e in str(q),q)
        else: L.append(i)
    q=m.corre('i','ideas.py','proponer',A,m.ideas(L),escribe=True);ver(f'{n}: sus ideas entran, en pendiente y con recomendación',isinstance(q,dict) and len(q['registradas'])==len(L) and all('PENDIENTE' in h[31] and h[-1] for h in m.H['Ideas'][1:1+len(L)]),q)
    if not isinstance(q,dict): continue
    m.H['Aprobar semana'][7][4]=m.H['Ideas'][1][31]='🟢 APROBADO'
    q=m.corre('m','registrar.py','aprobaciones',A,escribe=True);a=m.corre('m','registrar.py','agenda',A);ver(f'{n}: lee el verde, y no produce porque está bloqueado',isinstance(q,dict) and len(q['aprobadas'])==1 and 'alto' in a and not a['producir'],(q,a))
    es=m.corre('m','registrar.py','estilos',A);ver(f'{n}: solo ofrece estilos que le sirven',isinstance(es,dict) and ('Stickers hablando' in es['evaluar_cada_idea_en'])==bool(j['personaje_1']),es)
    json.dump(dict(marca=n,actual=V.CENTRAL,versiones=[]),open(T+'/instalacion.json','w'));next(g for g in m.H['Estado del proyecto'] if g[1]=='Ideas diarias')[2]='Activa'
    carpeta(m,T);r=IN.revisar(T,ide);ver(f'{n}: instalación validada sin gastar, con la producción apagada a propósito',r['instalacion_validada_sin_gastar'] and r['pasos'][9]['estado']=='Apagado a propósito',r)
    m.H['Presupuesto'][1][1]='Automática';carpeta(m,T);r=IN.revisar(T,ide);ver(f'{n}: si alguien enciende sin terminar, avisa',r['pasos'][9]['estado'].startswith('ALTO'),r['pasos'][9])
    if c.get('guion'):
        json.dump(c['guion'],open(T+'/m/plan.json','w'));q=subprocess.run([sys.executable,'motor.py','storyboard','plan.json'],cwd=T+'/m',capture_output=True,text=True);s=open(T+'/m/salida/guion_y_storyboard.md',encoding='utf-8').read() if not q.returncode else ''
        ver(f'{n}: guion y storyboard sin generar voz ni video','## Storyboard' in s and s.count('\n| ')>=6 and c['guion']['cta'] in s,q.stdout+q.stderr)
    if not j['personaje_1']:
        q=subprocess.run(f"{sys.executable} motor.py preparada EJEMPLO-SIN-PERSONAJES {j['marca_prefijo']}-0009 && {sys.executable} motor.py storyboard plan.json",shell=True,cwd=m.T+'/m',capture_output=True,text=True);ver(f'{n}: ensaya un video sin personajes, sin voz ni gasto',not q.returncode and os.path.exists(m.T+'/m/salida/guion_y_storyboard.md'),q.stdout+q.stderr)
    for z in('i','m'):
        for g in glob.glob(f'{m.T}/{z}/**/*.py',recursive=True): huellas.setdefault(z+g.split(f'/{z}/',1)[1],set()).add(hashlib.sha256(open(g,'rb').read()).hexdigest())
ver('El código es idéntico en todas las marcas',huellas and all(len(h)==1 for h in huellas.values()),[k for k,h in huellas.items() if len(h)>1]);ver('Y el motor central no cambió',sello()==antes)
import openpyxl
T=tempfile.mkdtemp();IN.llenar(R+'/pruebas/marcas/floristeria.json',T);w=openpyxl.load_workbook(T+'/Base_de_ideas.xlsx');ver('Las hojas salen llenas, listas para subir',w['Variables']['D2'].value=='Flores Clarita' and w['Público']['B9'].value.startswith('Se le olvidan') and w['CTA']['G2'].value=='No' and w['Estilos']['B2'].value=='Pausado' and str(w['Aprobar semana']['O8'].value).startswith('='),[w['Público']['B9'].value,w['CTA']['G2'].value])
r=IN.revisar(T,R+'/marca/identidad.ejemplo');ver('Se puede revisar antes de crear nada en Google',r['paso_actual']=='6 de 10',r['sigue'])
q=IN.ids(T,['id_base='+'x'*30]);ver('Dice en qué celda va cada ID',q['escribir_en_la_base'][0]['range'].startswith("'Variables'!D") and len(q['faltan'])==4,q)
# contextos mal hechos
def mal(t,**k):
    c=json.load(open(R+'/pruebas/marcas/floristeria.json',encoding='utf-8'));f=tempfile.mkdtemp()+'/c.json'
    for a,b in k.items(): c[a]={**c.get(a,{}),**b} if isinstance(b,dict) else b
    json.dump(c,open(f,'w'))
    try: IN.llenar(f,os.path.dirname(f)+'/s');ver(t,False,'lo aceptó')
    except IN.Alto as z: ver(t,True);return str(z)
mal('Una acción sin su enlace se devuelve',cta={'comprar':True});mal('Un perfil sin dolores se devuelve',publico=[{'Nombre corto':'x','Situación':'y','Deseos':'z'}]);mal('Un estilo con personajes en una marca sin ellos se devuelve',estilos={'Stickers hablando':'Habitual'});mal('Una clave secreta se devuelve',variables={'marca_web':'sk-'+'a'*30});mal('Un parámetro fuera de rango se devuelve',parametros={'Actualidad':14});mal('Dejar textos de la Marca Demo se devuelve',variables={'objetivo':IN.ejemplo()['objetivo']})
print(f'{ok[0]} de {ok[1]}');sys.exit(ok[0]!=ok[1])
