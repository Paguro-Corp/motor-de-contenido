"""Un estilo nuevo entra sin tocar el código del motor: se crea, se comprueba y una marca lo puede usar."""
import glob,hashlib,json,os,shutil,subprocess,sys,tempfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T=tempfile.mkdtemp()+'/r';ok=[0,0]
def ver(n,c,x=''): ok[1]+=1;ok[0]+=bool(c);print(('OK  ' if c else 'MAL ')+n,'' if c else str(x)[:600])
shutil.copytree(R,T,ignore=shutil.ignore_patterns('.git','dist','node_modules','entregas','salida','__pycache__'))
def E(*a): q=subprocess.run([sys.executable,'herramientas/estilo.py',*a],cwd=T,capture_output=True,text=True);return (json.loads(q.stdout) if q.stdout.startswith('{') else q.stdout+q.stderr)
S=lambda:{f:hashlib.sha256(open(f,'rb').read()).hexdigest() for f in glob.glob(T+'/sistema/**/*.py',recursive=True)}
a=S()
for k in('stickers','kurzgesagt','vox'): r=E('comprobar',k);ver(f'El estilo {k} está completo',r['completo'],r)
ver('No pisa un estilo que ya existe','ALTO' in str(E('nuevo','vox','Otro')));r=E('nuevo','recortes','Recortes de prueba');ver('Crea un estilo de partida','creado' in r,r)
r=E('comprobar','recortes');ver('A medio hacer no pasa: pide llenar la guía y cambiar el kit',not r['completo'] and any('por llenar' in x for x in r['falta']) and any('idéntico' in x for x in r['falta']),r)
d=T+'/sistema/produccion'
for f in('modulos/recortes/modulo.json','modulos/recortes/GUIA.md'): t=open(f'{d}/{f}',encoding='utf-8').read().replace('CAMBIAR:','Se cuenta con figuras planas de un solo color, y');open(f'{d}/{f}','w',encoding='utf-8').write(t)
open(d+'/src/recortes/kit.jsx','a').write('\n// kit propio de prueba\n');r=E('comprobar','recortes');ver('Con guía, kit y ejemplo propios queda completo, y su ejemplo se ensaya',r['completo'],r)
ver('Entra como Experimento',E('fila','recortes')['Estilos'][1]=='Experimento')
q=subprocess.run([sys.executable,'-c',"""
import sys;sys.path.insert(0,'pruebas')
from hojas import *
m=Marca();m.H['Estilos'][4][:6]=['Recortes de prueba','Experimento','','','recortes','x'];A='2027-01-04T09:00'
m.corre('i','ideas.py','proponer',A,m.ideas([idea(1,**{'Fecha de publicación':'2027-01-06'})]),escribe=True);m.H['Ideas'][1][31]=m.H['Aprobar semana'][7][4]='🟢 APROBADO';m.corre('m','registrar.py','aprobaciones',A,escribe=True)
print('@@'+json.dumps(m.corre('m','registrar.py','estilos',A),ensure_ascii=False))"""],cwd=T,capture_output=True,text=True)
ver('Una marca lo ve como opción para sus ideas','Recortes de prueba' in q.stdout,q.stdout[-400:]+q.stderr[-400:]);ver('Ningún archivo de código del motor cambió',S()==a)
shutil.rmtree(os.path.dirname(T),ignore_errors=True);print(f'{ok[0]} de {ok[1]}');sys.exit(ok[0]!=ok[1])
