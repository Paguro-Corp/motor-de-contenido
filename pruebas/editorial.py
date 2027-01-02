#!/usr/bin/env python3
"""Criterio editorial y universalidad, con marcas inventadas. Lo obligatorio detiene; lo creativo solo avisa. No se conecta a nada y no gasta."""
import json,os,subprocess,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hojas import *
n=ok=0;A='2027-01-04T09:00'
def ver(t,c,x=''):
    global n,ok
    n+=1;ok+=bool(c);print('OK ' if c else 'MAL',t,'' if c else str(x)[:700])
alto=lambda o,t='':'ALTO' in str(o) and t in str(o)
P=lambda m,l:m.corre('i','ideas.py','proponer',A,m.ideas(l))
m=Marca()
# Lo creativo avisa y deja pasar
o=P(m,[idea(Caption='Esta es una frase larguísima que sigue y sigue sin parar porque nadie la cortó a tiempo y termina cansando a cualquiera que la lea completa. Guárdalo para mañana temprano.')]);ver('Una frase larga avisa, no detiene',isinstance(o,dict) and 'frases de más' in str(o['avisos_creativos']),o)
o=P(m,[idea(**{'Idea general':'Tu flujo de caja en un cuaderno'})]);ver('Una palabra que el público no entiende avisa',isinstance(o,dict) and 'flujo de caja' in str(o['avisos_creativos']),o)
o=P(m,[idea(Enfoque='Carta abierta')]);ver('Un enfoque que no está en la lista entra: la lista abre, no limita',isinstance(o,dict) and 'enfoque nuevo' in str(o['avisos_creativos']),o)
o=P(m,[idea(Enfoque='',Territorio='')]);ver('Enfoque y tema pueden ir vacíos',isinstance(o,dict),o)
# Falsos positivos
o=P(m,[idea(**{'Idea general':'Cómo limpiar la cámara y los lentes sin rayarlos','Contexto':'Una tienda de cámaras, muñecos de personajes animados y recortes de papel'})]);ver('Hablar de cámaras, personajes o recortes no es pedir una forma de producir',isinstance(o,dict),o)
o=P(m,[idea(Contexto='Revisar la garantía del producto')]);ver('«Garantía» no se confunde con la palabra prohibida «garantizado»',isinstance(o,dict),o)
# IA
ver('Con protagonismo 1, una idea con IA se devuelve',alto(P(m,[idea(**{'Solución':'Pídele a ChatGPT la lista'})]),'IA'))
o=P(m,[idea(**{'Idea general':'Había una vez un día sin pedidos'})]);ver('«Día» o «había» no se confunden con IA',isinstance(o,dict),o)
t=Marca();t.pone('Parámetros','Protagonismo de la IA',1,6);o=P(t,[idea(**{'Solución':'Pídele a ChatGPT la lista'})]);ver('Una marca que sí habla de IA puede usarla',isinstance(o,dict),o)
txt=open(m.T+'/i/GUIA_IDEAS.md',encoding='utf-8').read()+open(m.T+'/i/ideas.py',encoding='utf-8').read();ver('Ninguna instrucción de ideas exige una solución con IA','Solución con IA' not in txt)
# CTA
ver('Una acción apagada se devuelve',alto(P(m,[idea(CTA='Escríbenos por WhatsApp',Caption='Escríbenos por WhatsApp')]),'no está activa'))
v=Marca();v.pone('Parámetros','Intención comercial',1,8);v.pone('CTA','comprar',6,'Sí');c=dict(CTA='Cómpralo en la tienda',Caption='Cómpralo en la tienda',**{'Objetivo de campaña':'Ventas'})
ver('Una acción activa sin enlace se devuelve',alto(P(v,[idea(**c)]),'necesita'));v.pone('CTA','comprar',5,'https://tienda.example.com');o=P(v,[idea(**c)]);ver('Con enlace e intención alta, entra',isinstance(o,dict),o)
# Puntaje
def punt(m,l,*x): return m.corre('i','ideas.py','puntuar',m.ideas(l),*x)
L=[idea(k) for k in range(1,7)];ver('Una evaluación donde todo saca lo mismo se devuelve',alto(punt(m,L),'no separa'),punt(m,L))
ver('Si de verdad son parejas, se acepta con motivo',isinstance(punt(m,L,'--plana','Son variantes de una misma idea'),dict))
buena=idea(1,**{'Notas':dict(gancho=9,dolor=9,utilidad=9,novedad=7,claridad=9,confianza=7,accion=8,oferta=5),'Evidencia':dict(gancho='¿Cuántos encargos se te olvidaron',dolor='anota en papelitos',utilidad='una fila por encargo',claridad='Un cuaderno, una fila por encargo',accion='Guárdalo para mañana temprano')})
media=idea(2,Notas=dict.fromkeys(NOTAS,5));mala=idea(3,Notas=dict.fromkeys(NOTAS,2));o=punt(m,[mala,buena,media]);r=[(z['id'][-2:],z['banda']) for z in o['orden']];ver('Separa excelente, regular y débil',r==[('01','Excelente'),('02','Regular'),('03','Débil')],r)
sin={**buena,'Evidencia':{}};o=punt(m,[sin]);ver('Un 9 sin una frase de la idea que lo demuestre cuenta como 7',o['orden'][0]['puntaje']<80 and len(o['orden'][0]['bajaron_a_7_por_falta_de_evidencia'])==5,o)
inv={**buena,'Evidencia':{k:'frase que no está en la idea' for k in NOTAS}};ver('Y la evidencia inventada tampoco vale',len(punt(m,[inv])['orden'][0]['bajaron_a_7_por_falta_de_evidencia'])==5)
g=dict(Notas=dict(gancho=10,dolor=6,utilidad=3,novedad=10,claridad=8,confianza=2,accion=3,oferta=1),Evidencia={k:'¿Cuántos encargos se te olvidaron' for k in NOTAS});w=dict(Notas=dict(gancho=6,dolor=9,utilidad=6,novedad=4,claridad=8,confianza=9,accion=9,oferta=9),Evidencia={k:'¿Cuántos encargos se te olvidaron' for k in NOTAS})
f=lambda ob:[z['id'][-2:] for z in punt(m,[idea(1,**g,**{'Objetivo de campaña':ob}),idea(2,**w,**{'Objetivo de campaña':ob})])['orden']]
d=lambda ob:{z['id'][-2:]:z['puntaje'] for z in punt(m,[idea(1,**g,**{'Objetivo de campaña':ob}),idea(2,**w,**{'Objetivo de campaña':ob})])['orden']}
ver('La idea llamativa pesa más para reconocimiento que para ventas',d('Reconocimiento')['01']-d('Ventas')['01']>=15,(d('Reconocimiento'),d('Ventas')));ver('Para ventas gana la que resuelve la duda de compra',f('Ventas')[0]=='02' and d('Ventas')['02']-d('Ventas')['01']>=25,d('Ventas'))
z=Marca();z.pone('Puntaje','Claridad',7,40);ver('Pesos que no suman 100 se detienen',alto(punt(z,[idea()]),'suman 100'))
o=m.corre('i','ideas.py','proponer',A,m.ideas([idea(Puntaje='99',**{'Fecha de publicación':'2027-01-06'})]));fila=next(c for c in o['escribir_en_este_orden'] if c['range'].startswith("'Ideas'!A"))['values'][0] if isinstance(o,dict) else [];ver('Nadie pone el puntaje a mano: lo calcula el sistema','99' not in fila and '69' in fila or '68' in fila or '67' in fila,o if not fila else fila[30])
# Evaluador separado
import os,json as J
L=[idea(k,Puntaje='95',Debilidad='ninguna') for k in range(1,7)];r=m.ideas(L);o=m.corre('i','ideas.py','ciegas',r,m.T+'/ev');z=J.load(open(m.T+'/ev/para_evaluar.json'));cl=J.load(open(m.T+'/ev/clave.json'))
ver('El evaluador no ve ID, puntaje, notas ni debilidad',not any(k in x for x in z for k in('ID','Puntaje','Notas','Evidencia','Debilidad','Fecha de publicación')) and 'IDEA-' not in J.dumps(z),z[0])
ver('Las recibe en otro orden',list(cl.values())!=[i['ID'] for i in L],cl)
J.dump([dict(codigo=c,Notas=dict.fromkeys(NOTAS,3+k),Evidencia={},Debilidad='floja') for k,c in enumerate(cl)][:5],open(m.T+'/ev/e.json','w'));ver('Si falta calificar una, se devuelve',alto(m.corre('i','ideas.py','juntar',r,m.T+'/ev',m.T+'/ev/e.json'),'no calificó'))
E=lambda f:J.dump([dict(codigo=c,Notas=dict.fromkeys(NOTAS,2+k),Evidencia={},Debilidad='floja',**f(k)) for k,c in enumerate(cl)],open(m.T+'/ev/e.json','w'));jun=lambda:m.corre('i','ideas.py','juntar',r,m.T+'/ev',m.T+'/ev/e.json')
E(lambda k:{});ver('Sin veredicto, la evaluación se devuelve',alto(jun(),'debe decir'))
E(lambda k:dict(Veredicto='Descartar'));ver('Un «floja» no alcanza: la debilidad debe servir para decidir',alto(jun(),'frase que sirva'))
HA=dict(Veredicto='Hacerla',Motivo='Le nombra algo que le pasó esta semana');DE=dict(Veredicto='Descartar');CO=dict(Veredicto='Corregir',Arreglo='Abrir con el cuaderno perdido y no con la pregunta')
_E=E;E=lambda f:_E(f) or J.dump([{**z,'Debilidad':'floja porque no muestra ningún negocio'} for z in J.load(open(m.T+'/ev/e.json'))],open(m.T+'/ev/e.json','w'))
E(lambda k:HA);ver('Un evaluador que haría todo no ayuda a escoger: se devuelve',alto(jun(),'no ayuda a escoger'))
E(lambda k:CO if k<2 else DE if k<4 else HA);o=m.corre('i','ideas.py','juntar',r,m.T+'/ev',m.T+'/ev/e.json');q=J.load(open(r));ver('Mandan las notas del evaluador y se ven las diferencias',all(i['Evaluada']=='aparte' and i['Debilidad'].startswith('floja') for i in q) and len(o['diferencias_de_3_o_mas'])>=1,o)
o=m.corre('i','ideas.py','puntuar',r);ver('Ordena por recomendación y dice por qué',[z['recomendacion'] for z in o['orden']]==['Hacerla','Hacerla','Corregir antes','Corregir antes','No hacerla','No hacerla'] and all(len(z['por_que'])>20 for z in o['orden']),o['orden'])
X=dict(Evaluada='aparte',Debilidad='No muestra a quién le pasa');F={'Fecha de publicación':'2027-01-06'};alta=dict.fromkeys(NOTAS,7);baja=dict.fromkeys(NOTAS,4)
o=P(m,[idea(Notas=baja,**X,**DE,**F)]);ver('«No hacerla» no recibe fecha',alto(o,'no la haría'),o)
o=P(m,[idea(Notas=baja,**X,**CO,**F)]);ver('Por corregir y con nota baja, tampoco: dice qué cambiar',alto(o,'Primero corregir') and 'cuaderno perdido' in o,o)
def rec(o): h=m.H['Ideas'][0];return next(c for c in o['escribir_en_este_orden'] if c['range'].startswith("'Ideas'!A"))['values'][0][h.index('Recomendación')]
o=P(m,[idea(Notas=dict.fromkeys(NOTAS,6),**X,**HA,**F)]);ver('«Hacerla» entra aunque el número quede corto: el puntaje no descarta solo',isinstance(o,dict) and rec(o).startswith('Hacerla. Le nombra'),o)
o=P(m,[idea(Notas=alta,**X,**DE,**F)]);ver('Si notas y veredicto se contradicen, decide la persona y se le dice',isinstance(o,dict) and rec(o).startswith('Revisar con calma'),o)
ver('La persona lo ve en Aprobar semana','Recomendación' in m.H['Aprobar semana'][7][14] and m.H['Aprobar semana'][6][14]=='Qué opina el evaluador')
o=m.corre('i','ideas.py','proponer',A,m.ideas([idea()]));ver('Una idea calificada por quien la escribió entra con aviso',any('evaluador' in a for v in o['avisos_creativos'].values() for a in v),o['avisos_creativos'])
h=Marca();cab=h.H['Ideas'][0];h.H['Ideas']=[cab]+[[{'ID':f'I{k}','Puntaje':str(50+5*k),'Estado':'🟢 APROBADO' if k>3 else '🟡 PENDIENTE'}.get(c,'') for c in cab] for k in range(7)]
h.H['Evaluación humana']=h.H['Evaluación humana'][:1]+[[f'I{k}','','Ana',str(9-k),'Sí','',''] for k in range(7)];o=h.corre('i','ideas.py','contrastar');ver('Detecta cuando el puntaje va al revés que las personas',o['acuerdo_de_orden']==-1 and 'No coinciden' in o['lectura'],o)
h.H['Evaluación humana']=h.H['Evaluación humana'][:4];ver('Con pocas notas humanas no concluye',h.corre('i','ideas.py','contrastar')['lectura']=='Faltan datos')
w=Marca();cab=w.H['Ideas'][0];T=lambda l:[cab]+[[x.get(c,'') for c in cab] for x in l]
w.H['Ideas']=T([{'ID':f'I{k}','Hook principal':f'h{k}','Puntaje':str(40+5*k),'Recomendación':'Hacerla. x' if k>6 else 'No hacerla. x','Estado':'🟢 APROBADO' if k>5 else '🟡 PENDIENTE'} for k in range(12)]);o=w.corre('i','ideas.py','contrastar')
ver('Sin rechazadas no mide aciertos: pendiente no es rechazada','Faltan datos' in o['aprobada_arriba_de_rechazada'] and o['sirve_para_decidir']=='Todavía no se sabe' and o['errores_que_mas_importan']['dijo_no_hacerla_y_se_aprobo']==1,o)
q=w.corre('i','ideas.py','referencias',w.T+'/ref');z=J.load(open(w.T+'/ref/referencias.json'));ver('Las pendientes no entran como ejemplos de lo que no gusta',q['no_le_gustaron']==0 and q['le_gustaron']==6 and q['aviso'],q)
w.H['Ideas']=T([{'ID':f'I{k}','Hook principal':f'h{k}','Puntaje':str(40+5*k),'Estado':'🟢 APROBADO' if k>5 else '🔴 RECHAZADO','Comentario del aprobador':'Muy genérica' if k==2 else ''} for k in range(12)]);o=w.corre('i','ideas.py','contrastar');ver('Con aprobadas y rechazadas dice si sirve para decidir',o['aprobada_arriba_de_rechazada'].startswith('100 ') and o['sirve_para_decidir'].startswith('Sí'),o)
w.corre('i','ideas.py','referencias',w.T+'/ref');z=J.load(open(w.T+'/ref/referencias.json'));ver('El evaluador aprende del criterio: primero lo que tiene comentario',z['no_le_gustaron'][0]['comentario']=='Muy genérica',z['no_le_gustaron'][:1])
a=idea(1,Notas=dict.fromkeys(NOTAS,6));b=idea(2,Notas=dict.fromkeys(NOTAS,6),**{'Idea general':'Dictarle los encargos a una IA evita que se pierdan'});o=punt(m,[a,b]);ver('Hablar de IA no suma ni resta puntos',o['orden'][0]['puntaje']==o['orden'][1]['puntaje'])
# Mezcla por ciclo
def ciclo(niv,noticias,total=10):
    q=Marca();q.pone('Parámetros','Actualidad',1,niv);q.pone('Variables','Editorial',0,'Editorial')
    for k in range(noticias): q.H['Investigación'][1+k][:3]=[f'INV-20270104-{k+1:02d}','2027-01-04','2026-12-28']
    q.H['Investigación'][9][:3]=['INV-20270104-09','2027-01-04','2026-05-01'];l=[]
    for k in range(1,total+1):
        x={'Fecha de publicación':f'2027-01-{4+k:02d}','Territorio':'ABCDE'[k%5]}
        if k<=noticias: x.update({'ID investigación':f'INV-20270104-{k:02d}','Vigencia':'2027-02-28'})
        elif k==9: x['ID investigación']='INV-20270104-09'
        elif k==10: x['Temporada']='Día de Reyes, 2027-01-06'
        l.append(idea(k,**x))
    return P(q,l)
o=ciclo(3,4)['mezcla'];ver('Ciclo con noticias: nivel 3 pide 4 de 14 y las cumple',o['actualidad']==dict(meta=4,hay=4,faltan=0) and o['por_origen']=={'Actualidad':4,'Evergreen':5,'Estacional':1},o)
o=ciclo(6,0)['mezcla'];ver('Ciclo sin noticias: lo dice, no inventa y no detiene',o['actualidad']==dict(meta=8,hay=0,faltan=8) and any('Solo con hallazgos reales' in z for z in o['avisos']),o)
o=ciclo(1,0)['mezcla'];ver('Nivel 1: no pide actualidad',o['actualidad']['meta']==0 and not any('actualidad' in z for z in o['avisos']),o)
q=Marca();q.H['Investigación'][1][:3]=['INV-20270104-01','2027-01-04','2026-05-01'];o=P(q,[idea(Origen='Actualidad',**{'ID investigación':'INV-20270104-01','Fecha de publicación':'2027-01-06'})]);ver('Un dato de mayo no pasa por noticia aunque la idea lo diga',o['mezcla']['por_origen']=={'Evergreen':1},o)
ver('Una evergreen y una noticia con las mismas notas sacan el mismo puntaje',len({z['puntaje'] for z in punt(m,[idea(1,Temporada=''),idea(2,Temporada='Día de Reyes, 2027-01-06')])['orden']})==1)
# Reserva
o=P(m,[idea(k) for k in range(1,7)]);ver('La sexta idea sin fecha se detiene: no crear lo que nadie va a usar',alto(o,'sin fecha'),o);o=P(m,[idea(k) for k in range(1,6)]+[{**idea(6),'ID':'IDEA-20270104-P06'}]);ver('Las que tú pides no cuentan',isinstance(o,dict),o)
# Exclusiones
x=Marca(temas_excluidos='loterías',fuentes_vetadas='rumores.example',fuentes_autorizadas='dane.gov.co');ver('Un tema excluido se devuelve',alto(P(x,[idea(Contexto='Las loterías de fin de año')]),'excluido'));ver('Una fuente vetada se devuelve',alto(P(x,[idea(Enlace='https://rumores.example/a')]),'vetada'));o=P(x,[idea(Enlace='https://otro.example.com/a')]);ver('Una fuente fuera de las preferidas entra con aviso',isinstance(o,dict) and 'preferidas' in str(o['avisos_creativos']),o)
# Marca sin personajes
s=Marca(personaje_1='',personaje_1_voz='',personaje_2='',personaje_2_voz='',personaje_cliente='',personaje_cliente_voz='',voz_narrador='VOZ_N')
w=idea(1,**{'Fecha de publicación':'2027-01-06','Dato clave':'3 de cada 10','Fuente':'Estudio de ejemplo','Enlace':'https://example.com/e','Caption':'Tres de cada diez. Guárdalo para mañana temprano. Fuente: Estudio de ejemplo'})
o=s.corre('i','ideas.py','proponer',A,s.ideas([w]),escribe=True);s.H['Ideas'][1][31]=s.H['Aprobar semana'][7][4]='🟢 APROBADO';o=s.corre('m','registrar.py','aprobaciones',A,escribe=True);e=s.corre('m','registrar.py','estilos',A);ver('Sin personajes: no ofrece el estilo que los necesita',isinstance(e,dict) and set(e['evaluar_cada_idea_en'])=={'Kurzgesagt','Vox'},e)
ap=lambda **k:json.dump({w['ID']:{'estilos':{a:{'sirve':True,'puntaje':b,'motivo':'x'} for a,b in k.items()}}},open(s.T+'/a.json','w'));ap(Kurzgesagt=6,Vox=8);o=s.corre('m','registrar.py','planificar',A,s.T+'/a.json');ver('Y asigna «Sin personaje»',isinstance(o,dict) and o['asignadas'][0]['personaje']=='Sin personaje',o)
ap(Kurzgesagt=3,Vox=4);o=s.corre('m','registrar.py','planificar',A,s.T+'/a.json');ver('Si ningún estilo llega a 5 de 10, pide decisión y no toca la idea',isinstance(o,dict) and not o['asignadas'] and 'solo llega a' in str(o['sin_estilo']),o)
q=subprocess.run([sys.executable,'-c',"import motor as X;p=X.leer('preparadas/EJEMPLO-VOX/plan.json');p=X.leer_plan('preparadas/EJEMPLO-VOX/plan.json');print(p['avatar'],list(X.textos(p)),X.VOZ)"],cwd=s.T+'/m',capture_output=True,text=True);ver('La voz la pone el narrador',"narrador ['narrador']" in q.stdout and 'VOZ_N' in q.stdout,q.stdout+q.stderr)
# La misma idea en tres estilos
G=json.load(open(R+'/pruebas/misma_idea.json',encoding='utf-8'));open(m.T+'/m/tres.py','w').write("""import json,sys,registrar as X
G=json.load(open(sys.argv[1],encoding='utf-8'));r=[]
for p in G['planes']:
    f={**{c:'' for c in list(X.PLAN)+X.EXTRA},**G['ficha'],'Estilo':p['estilo'],'Personaje':p.pop('_personaje')};r.append([p['estilo'],X.cambios(p,f),round(X.cobertura(p,f),2),X.ficha(f)])
print('@@'+json.dumps(r,ensure_ascii=False))""")
q=subprocess.run([sys.executable,'tres.py',R+'/pruebas/misma_idea.json'],cwd=m.T+'/m',capture_output=True,text=True);r=json.loads(q.stdout.split('@@')[1]) if '@@' in q.stdout else []
ver('La misma idea en tres estilos conserva hook, cifra, fuente y CTA',len(r)==4 and not any(z[1] for z in r[:3]),r or q.stderr);ver('Cuenta al menos la mitad del mensaje en los tres',len(r)==4 and min(z[2] for z in r[:3])>=.5,[z[2] for z in r]);ver('Lo que aprobaste tiene la misma huella en los tres',len({z[3] for z in r})==1);ver('Una cuarta versión que cambia cifra, hook y CTA se detecta',len(r)==4 and len(r[3][1])>=3,r[3:] )
print(f'{ok} de {n}');sys.exit(ok!=n)
