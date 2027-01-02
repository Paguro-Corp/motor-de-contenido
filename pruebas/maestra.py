"""La hoja maestra con tres marcas: una atrasada, una con errores y una que tiene su propio sistema."""
import json,os,sys,tempfile,openpyxl
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/herramientas',R+'/pruebas']
import importlib.util as U
sp=U.spec_from_file_location('HM',R+'/herramientas/maestra.py');MM=U.module_from_spec(sp);sp.loader.exec_module(MM)
import versiones as V
from hojas import Marca,num
ok=[0,0]
def ver(n,c,x=''): ok[1]+=1;ok[0]+=bool(c);print(('OK  ' if c else 'MAL ')+n,'' if c else str(x)[:600])
def alto(f,t):
    try: f();return False
    except Exception as z: return type(z).__name__ in('Alto','Falta') and t in str(z)
w=openpyxl.load_workbook(R+'/plantillas/Hoja_Maestra.xlsx');X={t.title:[['' if c.value is None else str(c.value) for c in f] for f in t.iter_rows()] for t in w}
def rutas():
    d=tempfile.mkdtemp();r=[]
    for t,v in X.items(): json.dump({'range':f"'{t}'!A1:Z9",'values':v},open(f'{d}/{t}.json','w'));r.append(f'{d}/{t}.json')
    return r
def escribe(o):
    for e in o['escribir_en_este_orden']:
        t,g=e['range'].split('!');t=t.strip("'");m=MM.re.match(r'([A-Z]+)(\d+)',g);c=num(m[1])
        for k,f in enumerate(e['values']): X[t][int(m[2])-1+k][c-1:c-1+len(f)]=[str(z) for z in f]
def ficha(**k): f=tempfile.mktemp();json.dump({MM.PROYECTOS[0]:'Flores Clarita','Responsable':'Ana Ejemplo',**k},open(f,'w'));return f
pide=['Marca o proyecto','Responsable','Proyecto de Claude','Repositorio','Documentación','Base de ideas','Carpeta de Drive','Versión instalada','Estado de implementación','Automatizaciones','Última actualización','Errores','Pendientes'];ver('La plantilla tiene todo lo que hay que centralizar',set(pide)<=set(X['Proyectos'][0]) and 'Conexiones' in X)
escribe(MM.alta(ficha(**{'Versión instalada':'1.0.0'}),rutas()));ver('El alta crea su fila, sus conexiones y su historia',X['Proyectos'][1][0]=='Flores Clarita' and X['Conexiones'][7][1]=='Apps Script' and X['Historial'][1][3]=='1.0.0')
ver('No repite una marca',alto(lambda:MM.alta(ficha(),rutas()),'ya está'));ver('Pide un responsable',alto(lambda:MM.alta(ficha(**{'Marca o proyecto':'B','Responsable':''}),rutas()),'Responsable'));ver('No guarda claves',alto(lambda:MM.alta(ficha(**{'Marca o proyecto':'B','Documentación':'sk-'+'a'*30}),rutas()),'clave secreta'))
escribe(MM.alta(ficha(**{'Marca o proyecto':'Marca Propia','Estado de implementación':'Fuera del motor'}),rutas()));ver('Un proyecto con su propio sistema se ve y no se toca',X['Conexiones'][8][0]=='' and alto(lambda:MM.revisar('Marca Propia','/tmp',rutas()),'fuera del motor'))
o=MM.resumen(rutas());ver('Dice quién está atrasado',o['atrasadas']==['Flores Clarita'] and o['detalle'][1]['motor']=='Tiene su propio sistema',o)
# revisar con las hojas de la marca
m=Marca(marca_nombre='Flores Clarita');T=tempfile.mkdtemp();os.makedirs(T+'/hojas')
def deja():
    for n,(t,v) in enumerate(m.H.items()): json.dump({'range':f"'{t.replace('C:','')}'!A1:Z9",'values':v},open(f'{T}/hojas/{n:02d}.json','w'))
def est(k,v): next(f for f in m.H['Estado del proyecto'] if f[1]==k)[2]=v
next(f for f in m.H['Variables'] if f[2]=='marca_nombre')[3]='Flores Clarita';json.dump(m.m,open(T+'/marca.json','w'));json.dump({'Google Drive':'OK','ElevenLabs':'Falta'},open(T+'/conexiones.json','w'));m.H['Presupuesto'][1][1]='Bloqueada';est('Ideas diarias','Activa');deja();antes=json.dumps(m.H)
o=MM.revisar('Flores Clarita',T,rutas());escribe(o);f=dict(zip(X['Proyectos'][0],X['Proyectos'][1]));ver('Trae la versión y las automatizaciones de la hoja de la marca',f['Versión instalada']==V.CENTRAL and f['Automatizaciones']=='Solo ideas' and f['Estado de implementación']=='En instalación' and f['Última actualización'],f)
ver('Anota conexiones y el cambio de versión',X['Conexiones'][1][3]=='OK' and X['Conexiones'][3][3]=='Falta' and X['Historial'][3][2:4]==['1.0.0',V.CENTRAL],X['Historial'][:5]);ver('Conserva lo que escribió la persona',f['Responsable']=='Ana Ejemplo');ver('Nunca escribe en las hojas de la marca',json.dumps(m.H)==antes and all(e['range'].split('!')[0].strip("'") in X for e in o['escribir_en_este_orden']))
m.H['Presupuesto'][1][1]='Automática';est('Publicación automática','ENCENDIDA');est('Publicador de Instagram','Error: token vencido');deja();o=MM.revisar('Flores Clarita',T,rutas());escribe(o);ver('Los errores saltan a la vista',o['estado']=='Con problemas' and 'token vencido' in X['Proyectos'][1][14] and MM.resumen(rutas())['con_errores']==['Flores Clarita'],o)
X['Proyectos'].append([]);X['Proyectos'][3][:2]=['Otra','Ana'];ver('No mezcla las hojas de dos marcas',alto(lambda:MM.revisar('Otra',T,rutas()),'no de'))
print(f'{ok[0]} de {ok[1]}');sys.exit(ok[0]!=ok[1])
