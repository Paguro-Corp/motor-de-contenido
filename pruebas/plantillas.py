"""Recorrido sobre las hojas plantilla de verdad: llenar Variables, proponer una idea, aprobarla y dejarla con estilo. No se conecta a nada."""
import json,os,re,subprocess,sys,tempfile,zipfile,openpyxl
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T=tempfile.mkdtemp();n=ok=0
def ver(t,c,x=''):
    global n,ok
    n+=1;ok+=bool(c);print('OK ' if c else 'MAL',t,'' if c else str(x)[-900:])
H={}
for l in('Base_de_ideas','Calendario_Editorial'):
    w=openpyxl.load_workbook(f'{R}/plantillas/{l}.xlsx')
    for s in w: H[('C:' if l[0]=='C' and s.title=='Listas' else '')+s.title]=[['' if c.value is None else str(c.value) for c in f] for f in s.iter_rows()]
def rutas():
    d=tempfile.mkdtemp();r=[]
    for k,v in H.items():
        p=f'{d}/{len(r)}.json';json.dump({'range':f"'{k.replace('C:','')}'!A1:Z9",'values':v},open(p,'w'));r.append(p)
    return r
def corre(d,*a,escribe=True):
    q=subprocess.run([sys.executable,*a,*rutas()],cwd=f'{T}/{d}',capture_output=True,text=True)
    if q.returncode: return q.stdout+q.stderr
    o=json.loads(q.stdout)
    for c in (o.get('escribir_en_este_orden',[]) if escribe else []):
        h,g=c['range'].split('!');v=H[h.strip("'")];m=re.match(r'([A-Z]+)(\d+)',g);col=0
        for ch in m[1]: col=col*26+ord(ch)-64
        for k,f in enumerate(c['values']): v[int(m[2])-1+k][col-1:col-1+len(f)]=[str(x) for x in f]
    return o
subprocess.run([sys.executable,'herramientas/construir.py','marca/marca.ejemplo.json','--salida',T+'/e'],cwd=R,capture_output=True)
for z,d in(('agente_ideas','i'),('motor','m')): zipfile.ZipFile(f'{T}/e/paquetes/{z}.zip').extractall(f'{T}/{d}')
json.dump({'values':H['Variables']},open(T+'/v.json','w'))
for d in('i','m'): q=subprocess.run([sys.executable,'marca.py','actualizar',T+'/v.json'],cwd=f'{T}/{d}',capture_output=True,text=True);ver('Variables de la hoja a '+d,'al día' in q.stdout,q.stdout+q.stderr)
A='2027-01-04T09:00'
o=corre('i','ideas.py','huecos',A);ver('14 fechas libres',isinstance(o,dict) and len(o['huecos'])==14,o)
ver('Toma el candado',isinstance(corre('i','ideas.py','candado',A,'tomar','ideas-prueba-1'),dict))
idea={'ID':'IDEA-20270104-01','Idea general':'Muestra tres opciones','Hook principal':'¿Por qué te piden el precio y se van?','Tipo de hook':'Pregunta','CTA':'Síguenos para más ideas','Caption':'Muestra opciones. Síguenos para más ideas.','Objetivo de campaña':'Seguidores','Contexto':'La gente compara','Perfil del ICP':'Perfil 1','Notas':dict(gancho=8,dolor=8,utilidad=6,novedad=5,claridad=8,confianza=5,accion=7,oferta=5),'Evidencia':dict(gancho='¿Por qué te piden el precio',dolor='te piden el precio y se van',claridad='Muestra tres opciones'),'Dolor':'Piden precio y se van','Fecha de publicación':'2027-01-06'}
json.dump([idea],open(T+'/ideas.json','w'));o=corre('i','ideas.py','proponer',A,T+'/ideas.json');ver('Propone una idea en pendiente',isinstance(o,dict) and H['Aprobar semana'][7][0]==idea['ID'] and 'PENDIENTE' in H['Aprobar semana'][7][4],o)
H['Ideas'][1][31]='🟡 PENDIENTE';H['Aprobar semana'][7][4]='🟢 APROBADO';H['Ideas'][1][31]='🟢 APROBADO'
o=corre('m','registrar.py','aprobaciones',A);ver('Lee el verde y lo registra',isinstance(o,dict) and len(o['aprobadas'])==1,o)
o=corre('m','registrar.py','agenda',A,escribe=False);ver('Producción bloqueada de fábrica: no produce',isinstance(o,dict) and 'alto' in o and not o['producir'],o)
H['Presupuesto'][1][1]='Automática'
for f,v in((2,'1000'),(3,'25000'),(4,'150'),(5,'4500')): H['Presupuesto'][f][1]=v
o=corre('m','registrar.py','agenda',A,escribe=False);ver('Con topes, pide asignarle estilo',isinstance(o,dict) and len(o['por_asignar'])==1,o)
o=corre('m','registrar.py','estilos',A,escribe=False);ver('Ve los tres estilos',isinstance(o,dict) and len(o['evaluar_cada_idea_en'])==3,o)
json.dump({idea['ID']:{'estilos':{'Stickers hablando':{'sirve':True,'puntaje':9,'motivo':'conversación'},'Kurzgesagt':{'sirve':True,'puntaje':6,'motivo':'x'},'Vox':{'sirve':False,'motivo':'sin cifra'}}}},open(T+'/a.json','w'))
o=corre('m','registrar.py','planificar',A,T+'/a.json');ver('Asigna estilo y personaje',isinstance(o,dict) and o['asignadas'][0]['personaje'] in('Luz','Teo'),o)
o=corre('m','registrar.py','asignar',A,idea['ID']);ver('Numera con el prefijo de la marca',isinstance(o,dict) and o['content_id']=='DEMO-0001',o)
print(f'{ok} de {n}');sys.exit(ok!=n)
