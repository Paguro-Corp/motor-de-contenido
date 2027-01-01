#!/usr/bin/env python3
"""Brechas de la 1.0 que la 1.1 debe cerrar. No es parte de la regresión: mientras digan PENDIENTE, la función no existe.
No se conecta a nada y no gasta. python3 pruebas/brechas_v1_1.py"""
import json,os,re,subprocess,sys,tempfile,types,zipfile,hashlib
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T=tempfile.mkdtemp();pend=0
def ver(t,ok,nota=''):
    global pend
    pend+=not ok;print('CERRADA  ' if ok else 'PENDIENTE',t,('| '+nota) if nota else '')
def construir(cambios,n):
    m=json.load(open(R+'/marca/marca.ejemplo.json',encoding='utf-8'));m.update(cambios);f=f'{T}/{n}.json';json.dump(m,open(f,'w',encoding='utf-8'),ensure_ascii=False)
    r=subprocess.run([sys.executable,R+'/herramientas/construir.py',f,'--salida',f'{T}/{n}'],capture_output=True,text=True);assert r.returncode==0,r.stdout
    return f'{T}/{n}/paquetes/'
h=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()
a=construir({},'a');b=construir({'color_principal':'#004488','fuente_titulos':'Poppins','visual_imagenes':'Otra cosa','personaje_1_voz':'OTRA_VOZ'},'b')
ver('Cambiar colores, fuentes, fotos y voces no cambia ni un byte del paquete de ideas',h(a+'agente_ideas.zip')==h(b+'agente_ideas.zip'));assert h(a+'motor.zip')!=h(b+'motor.zip')
I,V=T+'/i',T+'/v';zipfile.ZipFile(a+'agente_ideas.zip').extractall(I);zipfile.ZipFile(a+'motor.zip').extractall(V)
s=open(R+'/pruebas/ideas.py',encoding='utf-8').read();s=re.sub(r"(?m)^(ver\(|for c in V|o=prop|f=next|h=hojas\(\);h|o=corre|print\(f).*$",'',s);open(I+'/base.py','w',encoding='utf-8').write(s)
CASOS=[('una idea con fecha y 10 puntos de 100',{'Puntaje':'10'}),('una idea con la vigencia vencida',{'Vigencia':'2024-01-01'}),('un enlace que no es un enlace',{'Enlace':'no se'}),('un perfil de cliente que no existe',{'Perfil del ICP':'Marcianos'}),('un objetivo que no está en Listas',{'Objetivo de campaña':'Otra cosa'}),('una palabra prohibida en el hook',{'Hook principal':'Dinero fácil garantizado','Dato clave':''}),('un CTA de venta con intención comercial 2 de 10',{'CTA':'Compra ya','Caption':'Compra ya. Fuente: DANE.'}),('un hallazgo de investigación que no existe',{'ID investigación':'INV-20990101-01'}),('una idea que pide cómo verse en el contexto',{'Contexto':'Hacerlo con el personaje Luz en dibujos animados'})]
open(I+'/sonda.py','w',encoding='utf-8').write("import json,sys\nfrom base import *\nr=[]\nfor t,x in json.load(open(sys.argv[1],encoding='utf-8')): r.append([t,isinstance(prop(nueva(**x)),dict)])\nz=[nueva(**{'ID':f'IDEA-20261229-{40+k}','Hook principal':f'De 100 ventas, caso {k}','Fecha de publicación':f'2027-01-{6+k:02d}','Territorio':'A'}) for k in range(5)]\njson.dump(z,open('/tmp/_i.json','w'));r.append(['cinco ideas del mismo tema en una corrida',isinstance(corre(hojas(),'proponer',T,'/tmp/_i.json'),dict)])\nprint('@@'+json.dumps([isinstance(prop(nueva()),dict),r]))\n")
json.dump(CASOS,open(T+'/c.json','w',encoding='utf-8'),ensure_ascii=False)
q=subprocess.run([sys.executable,'sonda.py',T+'/c.json'],cwd=I,capture_output=True,text=True);assert '@@' in q.stdout,q.stderr
normal,r=json.loads(q.stdout.split('@@')[1]);assert normal,'La idea correcta debe entrar'
for t,entra in r: ver('Se devuelve '+t,not entra)
g=open(I+'/GUIA_IDEAS.md',encoding='utf-8').read()+open(I+'/ideas.py',encoding='utf-8').read()
ver('El código mide la mezcla de actualidad y contenido atemporal','atemporal' in g.lower())
open(V+'/sonda.py','w',encoding='utf-8').write("""import json,sys
import registrar as X
p=json.load(open('ejemplo_plan.json',encoding='utf-8'));o=[]
for cta,ac in(('Síguenos','seguir'),('Dale like','like'),('Guárdalo para mañana','guardar'),('Mándaselo a un amigo','compartir'),('Cuéntanos en los comentarios','comentar'),('Escríbenos por WhatsApp','whatsapp'),('Compra en la tienda','comprar')):
    q={**p,'accion':ac};f={**{c:'' for c in list(X.PLAN)+list(X.CONGELA)+['Estilo','Personaje']},'CTA':cta,'Estilo':p.get('estilo',X.V31)};o.append([cta,'cambió la acción del CTA' not in X.cambios(q,f)])
print('@@'+json.dumps(o))
""")
q=subprocess.run([sys.executable,'sonda.py'],cwd=V,capture_output=True,text=True);assert '@@' in q.stdout,q.stderr
for c,ok in json.loads(q.stdout.split('@@')[1]): ver(f'Producción respeta el CTA «{c}»',ok)
t=open(V+'/motor.py',encoding='utf-8').read()
ver('El idioma sale de Variables',"language='es'" not in t);ver('La duración sale de Variables o del formato','26<=dur<=62' not in t)
print(pend,'pendientes')
