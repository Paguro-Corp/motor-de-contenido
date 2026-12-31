import json,os,subprocess,sys,tempfile,shutil
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T=tempfile.mkdtemp();shutil.copy(R+'/sistema/comun/marca.py',T);E=json.load(open(R+'/marca/marca.ejemplo.json',encoding='utf-8'));n=ok=0
def ver(t,c):
    global n,ok
    n+=1;ok+=bool(c);print('OK ' if c else 'MAL',t)
def hoja(**k):
    d={**E,**k};json.dump({'range':"Variables!A1:G80",'values':[['Grupo','Variable','Clave','Valor','Cómo llenarla','Quién la usa','Obligatoria']]+[['','',a,b] for a,b in d.items()]},open(T+'/r.json','w'))
    q=subprocess.run([sys.executable,'marca.py','actualizar','r.json'],cwd=T,capture_output=True,text=True);return q.stdout+q.stderr
ver('Lee la tabla de la hoja','al día' in hoja())
ver('Un cambio de tono o color entra solo','al día' in hoja(tono='Otro tono',color_acento='#112233') and json.load(open(T+'/marca.json'))['tono']=='Otro tono')
ver('Cambiar la cuenta exige reconstruir','red_cuenta' in hoja(red_cuenta='@otra.cuenta') and json.load(open(T+'/marca.json'))['red_cuenta']=='@marca.demo')
ver('Cambiar quién aprueba exige reconstruir','aprobador' in hoja(aprobador='Otra Persona'))
ver('«Por definir» cuenta como vacío','falta tono' in hoja(tono='Por definir'))
ver('Un color mal escrito se detiene','color_acento' in hoja(color_acento='rojo'))
ver('Una hora mal escrita se detiene','red_hora' in hoja(red_hora='12 pm'))
ver('Una clave secreta en la hoja se detiene','clave secreta' in hoja(ig_id='EAA'+'x'*40))
ver('Un prefijo reservado se detiene','ya lo usa' in hoja(marca_prefijo='TEST'))
hoja();q=subprocess.run([sys.executable,'marca.py','comprobar','completo'],cwd=T,capture_output=True,text=True).stdout;ver('Antes de producir avisa lo que sigue con relleno','red_cuenta todavía' in q and 'personaje_1_voz todavía' in q)
print(f'{ok} de {n}');sys.exit(ok!=n)
