#!/usr/bin/env python3
"""Los 21 puntos del diagnóstico de la 1.0, sobre las hojas plantilla. CERRADA: resuelta. AVISO: se decidió que oriente y no detenga. No se conecta a nada y no gasta."""
import hashlib,json,os,subprocess,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hojas import *
pend=0;k=0;A='2027-01-04T09:00'
def ver(t,ok,tipo='CERRADA'):
    global pend,k
    k+=1;pend+=not ok;print(f'{k:2d}',(tipo if ok else 'PENDIENTE').ljust(9),t)
a=Marca();b=Marca(color_principal='#004488',fuente_titulos='Poppins',visual_imagenes='Otra cosa',personaje_1_voz='OTRA',personaje_1='Teo',personaje_2='',duracion_max='50');h=lambda m:hashlib.sha256(open(m.T+'/e/paquetes/agente_ideas.zip','rb').read()).hexdigest()
ver('Cambiar colores, fuentes, fotos, voces, personajes y duración no cambia ni un byte del paquete de ideas',h(a)==h(b))
a.H['Investigación'][1][:3]=['INV-20270104-01','2027-01-04','2027-01-02']
pr=lambda m=a,**x:m.corre('i','ideas.py','proponer',A,m.ideas([idea(**x)]))
assert isinstance(pr(),dict),pr()
F={'Fecha de publicación':'2027-01-06'};alto=lambda o,t:'ALTO' in str(o) and t in str(o)
bajas=dict.fromkeys(NOTAS,1)
ver('Se devuelve una idea con fecha y 10 puntos de 100',alto(pr(Notas=bajas,**F),'10 puntos'))
ver('Se devuelve una idea con la vigencia vencida',alto(pr(Vigencia='2027-01-05',**F),'vigencia'))
ver('Se devuelve un enlace que no es un enlace',alto(pr(Enlace='no se'),'dirección web'))
ver('Se devuelve un perfil de cliente que no existe',alto(pr(**{'Perfil del ICP':'Marcianos'}),'no existe'))
ver('Se devuelve un objetivo que no está en Listas',alto(pr(**{'Objetivo de campaña':'Otra cosa'}),'Listas'))
ver('Se devuelve una palabra prohibida en el hook',alto(pr(**{'Hook principal':'Dinero fácil garantizado'}),'prohibidas'))
v=Marca();v.pone('CTA','comprar',6,'Sí');v.pone('CTA','comprar',5,'https://tienda.example.com');v.pone('Parámetros','Intención comercial',1,2)
c=dict(CTA='Cómpralo en la tienda',Caption='Cómpralo en la tienda')
ver('Se devuelve un CTA de venta con intención comercial 2 de 10',alto(pr(v,**c),'intención comercial'))
ver('Se devuelve un hallazgo de investigación que no existe',alto(pr(**{'ID investigación':'INV-20990101-01'}),'Investigación'))
ver('Se devuelve una idea que pide cómo verse',alto(pr(Contexto='Contarlo con un personaje en dibujos animados'),'producción'))
o=a.corre('i','ideas.py','proponer',A,a.ideas([idea(n,**{'Fecha de publicación':f'2027-01-{5+n:02d}'}) for n in range(1,6)]))
ver('Cinco ideas del mismo tema entran con aviso: la variedad es un criterio creativo',isinstance(o,dict) and any('comparten tema' in z for z in o['mezcla']['avisos']),'AVISO')
ver('El código mide la mezcla de actualidad, estacional y evergreen',isinstance(o,dict) and o['mezcla']['por_origen']=={'Evergreen':5} and o['mezcla']['actualidad']['meta']==4)
open(a.T+'/m/sonda.py','w',encoding='utf-8').write("""import json,registrar as X
p=json.load(open('ejemplo_plan.json',encoding='utf-8'));o=[]
for cta,ac in(('Síguenos','seguir'),('Dale like','like'),('Guárdalo para mañana','guardar'),('Mándaselo a un amigo','compartir'),('Cuéntanos en los comentarios','comentar'),('Escríbenos por WhatsApp','escribir'),('Compra en la tienda','comprar')):
    m=lambda z:[q for q in X.cambios({**p,'accion':z},{**{c:'' for c in list(X.PLAN)+['Estilo','Personaje']},'CTA':cta,'Estilo':p.get('estilo',X.V31)}) if 'CTA' in q]
    o.append([cta,not m(ac) and bool(m('seguir' if ac!='seguir' else 'like'))])
print('@@'+json.dumps(o))""")
q=subprocess.run([sys.executable,'sonda.py'],cwd=a.T+'/m',capture_output=True,text=True);assert '@@' in q.stdout,q.stderr
for c,ok in json.loads(q.stdout.split('@@')[1]): ver(f'Producción respeta el CTA «{c}» y detecta si se cambia',ok)
e=Marca(idioma='en',duracion_min='15',duracion_max='40');q=subprocess.run([sys.executable,'-c','import motor as X;print(X.M.idioma,X.DMIN,X.DMAX)'],cwd=e.T+'/m',capture_output=True,text=True).stdout.split()
ver('El idioma sale de Variables',q[:1]==['en'] and "language='es'" not in open(e.T+'/m/motor.py').read());ver('La duración sale de Variables',q[1:]==['15','40'])
print(f'{k-pend} de {k}');sys.exit(bool(pend))
