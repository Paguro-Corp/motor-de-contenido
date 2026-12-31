"""Pruebas de V1. No se conecta a nada ni gasta. python3 pruebas_ideas.py"""
import json,os,subprocess,sys,tempfile,re,glob
import calendario as K, nucleo as C, ideas as V
P,A='🟡 PENDIENTE','🟢 APROBADO';T='2026-12-29T13:00';n=ok=0
IC=['ID','Fecha','Idea general','Hook principal','Solución con IA','CTA','Caption','Objetivo de campaña','Contexto','Perfil del ICP','Dolor','Presentador','Formato','Dato clave','Fuente','Enlace','Vigencia','Estado','Enlace publicado','Fecha de publicación','Avance','Video final','Estilo','Personaje','Costo máximo','Tipo de hook']
PC=C.PLAN+['Estilo','Personaje','Costo máximo','Hora']
def hojas():
    W=[f'2026-12-{d}' for d in(30,31)]+[f'2027-01-0{d}' for d in range(1,6)];ids=[f'IDEA-W{k}' for k in range(1,8)]
    fi=lambda i:[{'ID':i,'Hook principal':'Hook '+i,'Estado':P}.get(c,'') for c in IC];fp=lambda d,i:[{'Fecha de publicación':d,'ID idea':i,'Hook':'Hook '+i,'Decisión':'Pendiente'}.get(c,'') for c in PC]
    return {'Ideas':[IC]+[fi(i) for i in ids],'Plan semanal':[PC]+[fp(W[k],i) for k,i in enumerate(ids)],'Aprobar semana':[['t'],[],['c'],['u'],[],[],['ID idea','Fecha','Hook','Mensaje','Estado']]+[[i,'','','',P] for i in ids],
     'Presupuesto':[['Concepto','Valor'],['ElevenLabs por video','1,000'],['Magnific por video','150']],'Calendario':[K.COL,['TEST-0001-IG-01']],'Ejecuciones':[K.EJ,['EJ-20261228-001']],'Decisiones':[K.DEC,['DEC-001']],'Estado del proyecto':[['Grupo','Elemento','V'],['Candado',C.CANDADO,'LIBRE','','','']]}
def corre(h,*a):
    d=tempfile.mkdtemp();rs=[]
    for k,v in h.items(): r=f'{d}/{k}.json';json.dump({'range':f"'{k}'!A1:Z9",'values':v},open(r,'w'));rs.append(r)
    q=subprocess.run([sys.executable,'ideas.py',*a,*rs],capture_output=True,text=True)
    try: return json.loads(q.stdout)
    except ValueError: return q.stdout.strip() or q.stderr
def ver(t,c):
    global n,ok
    n+=1;ok+=bool(c);print('OK ' if c else 'MAL',t)
alto=lambda o,x='':'ALTO' in str(o) and x in str(o)
def nueva(**k): return {**{'ID':'IDEA-20261229-31','Idea general':'Mostrar tres productos en vez de todo el local','Hook principal':'De 100 ventas, 3 son así','CTA':'Síguenos y ya','Caption':'Hola. Síguenos y ya. Fuente: DANE.','Objetivo de campaña':'Seguidores','Contexto':'c','Perfil del ICP':'Fabricantes y talleres','Dolor':'d','Dato clave':'3 de 100','Fuente':'DANE','Enlace':'https://dane.gov.co','Fecha de publicación':'2027-01-06','Tipo de hook':'Dato'},**k}
def prop(x,h=None): json.dump([x],open('/tmp/_i.json','w'));return corre(h or hojas(),'proponer',T,'/tmp/_i.json')
aqui=os.path.dirname(os.path.abspath(__file__));tx={f:K.sin_tildes(open(os.path.join(aqui,f),encoding='utf-8').read()).lower() for f in('ideas.py','nucleo.py','calendario.py','GUIA_IDEAS.md') if os.path.exists(os.path.join(aqui,f))}
prohibidas=[bytes.fromhex(z).decode() for z in('737469636b6572','6b75727a6765736167','766f78','72656d6f74696f6e','70616775','726169','6b617261','6d6f74696f6e')]   # escritas en clave: este archivo viaja con V1
ver('El paquete de V1 no nombra ningún estilo, personaje ni motor',not [(f,w) for f,t in tx.items() for w in prohibidas if re.search(rf'\b{w}\b|\b{w}s\b',t)])
ver('Los huecos son solo fechas',corre(hojas(),'huecos',T)['huecos'][0]=='2027-01-06')
o=prop(nueva());ver('Una idea sin estilo ni personaje entra completa',o['registradas']==[['IDEA-20261229-31','2027-01-06']])
f=next(c for c in o['escribir_en_este_orden'] if 'Plan semanal' in c['range'])['values'][0];d=dict(zip(PC,f));ver('Y queda en PENDIENTE, con estilo y personaje vacíos para producción',d['Decisión']=='Pendiente' and d['Estilo']==d['Personaje']==d['Presentador']=='' and d['Costo máximo']=='1.000 ElevenLabs y 150 Magnific')
ver('Nunca escribe APROBADO',A not in json.dumps(o,ensure_ascii=False))
for c in V.DE_PRODUCCION: ver(f'Devuelve una idea que ya trae {c}',alto(prop(nueva(**{c:'algo'})),'lo decide producción'))
ver('Acepta cualquier día: no hay días por estilo',all(not alto(prop(nueva(**{'Fecha de publicación':f'2027-01-{q:02d}'}))) for q in range(6,13)))
ver('Una cifra pide fuente en el caption',alto(prop(nueva(Caption='Síguenos y ya')),'fuente'));ver('Y su enlace',alto(prop(nueva(Enlace='')),'Enlace'))
ver('Una idea sin cifras no necesita fuente',not alto(prop(nueva(**{'Hook principal':'¿Y si tu taller fuera la vitrina?','Dato clave':'','Fuente':'','Enlace':'','Caption':'Hola. Síguenos y ya.'}))))
ver('Pide objetivo, contexto y dolor',all(alto(prop(nueva(**{c:''})),c) for c in('Objetivo de campaña','Contexto','Dolor')))
ver('No repite hooks',alto(prop(nueva(**{'Hook principal':'Hook IDEA-W1'})),'ya existe'));ver('No pisa una fecha ocupada',alto(prop(nueva(**{'Fecha de publicación':'2027-01-05'})),'ya tiene idea'))
ver('El CTA va igual en el caption',alto(prop(nueva(CTA='Dale like')),'tal cual'))
h=hojas();h['Ideas'][1][IC.index('Estilo')]='UNESTILO';h['Ideas'][1][IC.index('Personaje')]='ALGUIEN';h['Parámetros']=[['Agente','R'],['V1','reglas de ideas'],['V2','reglas de escenas']];h['Reportes']=[['Fecha','Muestra','Para V1: idea y hook','Para V2: estilo, personaje y ejecución','Confianza'],['f','m','las preguntas rinden','UNESTILO rinde','Baja']]
o=corre(h,'memoria');ver('La memoria de V1 trae resultados y aprendizajes, sin estilos ni personajes',o['aprendizajes'][0]['Para V1: idea y hook'] and o['parametros']=='reglas de ideas' and not any(w in json.dumps(o,ensure_ascii=False) for w in('UNESTILO','ALGUIEN','escenas')))
print(f'{ok} de {n}');sys.exit(ok!=n)
