"""Una marca con la 1.0 y datos propios sube a la versión central, no pierde nada y puede volver."""
import json,os,shutil,subprocess,sys,tempfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/herramientas',R+'/pruebas']
import versiones as V
from hojas import Marca,idea
ok=[0,0]
def ver(n,c,x=''):
    ok[1]+=1;ok[0]+=bool(c);print(('OK  ' if c else 'MAL ')+n,'' if c else str(x)[:400])
def copia(x): return json.loads(json.dumps(x))
H=json.load(open(R+'/pruebas/hojas_1_0.json',encoding='utf-8'));b,c=H['base'],H['calendario']
# datos de la marca
next(f for f in b['Variables'] if len(f)>2 and f[2]=='marca_nombre')[3]='Marca Real'
b['Variables'].append(['Propias','Dato que agregó la marca','nota_propia','No tocar'])
n=len(b['Ideas'][0]);b['Ideas']+=[[f'IDEA-20261220-{k:02d}','2026-12-20',f'Idea vieja {k}',f'Hook viejo {k}']+['x']*(n-4) for k in range(1,6)]
b['Listas'][1][0]='Objetivo propio';b['Parámetros'][7][1]='9'
c['Calendario'].append(['PUB-1','DEMO-0001']);c['Decisiones'].append(['DEC-040','2026-12-20','Decisión de la marca'])
x=copia(H);p=V.plan('1.0.0',x);d=V.aplicar(copia(H),p)
ver('La actualización no cambia ningún dato de la marca',not V.perdidos(H,d,p),V.perdidos(H,d,p))
ver('Las ideas viejas siguen completas y en su fila',[f[:n] for f in d['base']['Ideas'][1:6]]==H['base']['Ideas'][1:6])
ver('Agrega las tres pestañas y las columnas al final',{'Público','CTA','Puntaje'}<=set(d['base']) and d['base']['Ideas'][0][-8:][0]=='Origen' and d['base']['Ideas'][0][-1]=='Recomendación' and d['base']['Ideas'][0][:n]==H['base']['Ideas'][0][:n])
ver('Un objetivo propio no recibe puntaje inventado: se avisa',not(len(d['base']['Listas'][1])>4 and d['base']['Listas'][1][4]) and any('propio' in m for m in p['revisar_a_mano']))
ver('El nivel que puso la marca se conserva',d['base']['Parámetros'][7][1]=='9')
v={f[2]:f[3] if len(f)>3 else '' for f in d['base']['Variables'] if len(f)>2}
ver('Variables conserva lo propio y suma lo nuevo',v['marca_nombre']=='Marca Real' and v['nota_propia']=='No tocar' and v.get('puntaje_minimo')=='65')
ver('La columna del evaluador llega a Aprobar semana sin tocar las demás',d['base']['Aprobar semana'][6][14]=='Qué opina el evaluador' and 'Recomendación' in d['base']['Aprobar semana'][7][14] and d['base']['Aprobar semana'][6][:14]==H['base']['Aprobar semana'][6])
z=copia(H);z['base']['Aprobar semana'][6]+=['Notas de la marca'];pz=V.plan('1.0.0',z);ver('Si la marca ya usaba esa columna, no se pisa',not pz['formulas_despues'] and any('ya tiene datos' in a for a in pz['revisar_a_mano']),pz['revisar_a_mano'])
ver('Queda escrita la versión instalada',any(len(f)>2 and f[1]=='Versión instalada' and f[2]==V.CENTRAL for f in d['calendario']['Estado del proyecto']))
q=V.plan(V.CENTRAL,copia(d));ver('Repetir la actualización no hace nada',not q['escribir_en_este_orden'] and not q['formulas_despues'] and not q['pestanas_nuevas'],q)
y=copia(H);y['base']['Ideas'][3]+=['dato suelto']
try: V.plan('1.0.0',y);ver('Un dato sin encabezado detiene la actualización',False)
except V.Alto as z: ver('Un dato sin encabezado detiene la actualización','sin encabezado' in str(z))
# el motor trabaja con las hojas ya actualizadas
def corre(m,x,*a):
    m.H={('C:' if l=='calendario' and t=='Listas' else '')+t:[[str(z) for z in f] for f in h] for l in x for t,h in x[l].items()};return m.corre('i',*a)
m=Marca();d['base']['Listas'][1]=['Reconocimiento']+d['base']['Listas'][1][1:4]+['Reconocimiento']
for t in('Variables',): d['base'][t]=d['base'][t]
r=corre(m,d,'ideas.py','huecos','2027-01-02T09:00');ver('El motor nuevo lee las hojas actualizadas',isinstance(r,dict) and len(r['huecos'])==14,r)
r=corre(m,d,'ideas.py','puntuar',m.ideas([{**idea(1),'Perfil del ICP':'Perfil 1'}]));ver('Y puede puntuar con las pestañas nuevas',isinstance(r,dict),r)
# volver: el motor 1.0 sobre las hojas 1.1 (necesita git y la rama version-1.0)
g=subprocess.run(['git','-C',R,'rev-parse','-q','--verify','version-1.0'],capture_output=True,text=True)
if g.returncode==0:
    T=tempfile.mkdtemp();subprocess.run(f'git -C {R} archive version-1.0 | tar x -C {T}',shell=True,check=True)
    subprocess.run([sys.executable,T+'/herramientas/construir.py',T+'/marca/marca.ejemplo.json','--salida',T+'/e'],capture_output=True,check=True);shutil.unpack_archive(T+'/e/paquetes/agente_ideas.zip',T+'/i');m.T=T
    r=corre(m,d,'ideas.py','huecos','2027-01-02T09:00');ver('Volver atrás: el motor 1.0 trabaja con las hojas ya actualizadas',isinstance(r,dict) and len(r['huecos'])==14,r);shutil.rmtree(T)
else: print('--  Volver atrás con el motor 1.0: no se probó, falta la rama version-1.0')
# registro por marca
T=tempfile.mkdtemp();f=T+'/instalacion.json';json.dump(dict(marca='Marca Real',actual='1.0.0',versiones=[dict(version='1.0.0',fecha='2026-12-31',estilos={'Vox':'1.0'},paquetes=dict(ideas=dict(id='A1',sha256='a'),produccion=dict(id='B1',sha256='b')))]),open(f,'w'))
ver('La flota dice qué marca está atrasada',V.flota(T)[0]['estado'].startswith('Hay versión nueva') and V.flota(T)[0]['estilos_atrasados']==['Vox'],V.flota(T))
os.makedirs(T+'/e');json.dump(dict(marca='Marca Real',sha_ideas='c',sha_produccion='d'),open(T+'/e/resumen.json','w'));V.anotar(f,T+'/e',['A2','B2'])
ver('Anotar la entrega deja historial',V.flota(T)[0]['estado']=='Al día' and V.flota(T)[0]['puede_volver_a']==['1.0.0'])
w=V.volver(f,'1.0.0');ver('Volver dice qué paquetes poner',w['poner_en_las_tareas']['ideas']['id']=='A1' and V.leer(f)['actual']=='1.0.0')
json.dump(dict(marca='Otra',sha_ideas='c',sha_produccion='d'),open(T+'/e/resumen.json','w'))
try: V.anotar(f,T+'/e',None);ver('No mezcla entregas de dos marcas',False)
except V.Alto: ver('No mezcla entregas de dos marcas',True)
print(f'{ok[0]} de {ok[1]}');sys.exit(ok[0]!=ok[1])
