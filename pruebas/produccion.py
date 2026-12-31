"""Pruebas de la aprobación desde la hoja. No se conecta a nada ni gasta. python3 pruebas_v3.py"""
import json,os,subprocess,sys,tempfile,copy,re
import calendario as K, registrar as R
EX=R.EXTRA
CAB=['ID','Fecha','Idea general','Hook principal','Solución con IA','CTA','Caption','Presentador','Formato','Recursos visuales','Dato clave','Fuente','Vigencia','Estado','Enlace publicado','Fecha de publicación','Avance','Video final','Estilo','Personaje','Costo máximo','Enlace']
P,A,X='🟡 PENDIENTE','🟢 APROBADO','🔴 RECHAZADO'
def idea(i,e=P,fmt='Educational Motion',vig='2027-03-01'): return [i,'2026-12-24','Idea','Hook '+i,'IA','Síguenos','Cap. Síguenos','Luz',fmt,'','dato','fuente',vig,e,'','','','','','','','']
def plan(d,i,dec='Pendiente',**k):
    f=dict.fromkeys(R.PLAN+EX,'');f.update({'Fecha de publicación':d,'ID idea':i,'Hook':'Hook '+i,'Mensaje':'m','Presentador':'Luz','CTA':'Síguenos','Caption propuesto':'Cap. Síguenos','Decisión':dec,'Estado':'Propuesta','Estilo':'Stickers hablando','Personaje':'Luz','Asignación':'x'});f.update(k);return [f[c] for c in R.PLAN+EX]
class M:
    """Una copia en memoria de las hojas, que aplica lo que el script manda escribir."""
    prog="registrar.py"
    def __init__(s,todas=P,n=7):
        W=[f'2026-12-{d}' for d in(30,31)]+[f'2027-01-0{d}' for d in range(1,6)];s.ids=[f'IDEA-W{k}' for k in range(1,n+1)]
        s.h={'Ideas':[CAB]+[idea(i) for i in s.ids]+[idea('IDEA-OTRA1'),idea('IDEA-OTRA2')],
         'Plan semanal':[R.PLAN+EX]+[plan(W[k],i) for k,i in enumerate(s.ids)],
         'Aprobar semana':[['t'],[],['Semana','x'],['Última revisión',''],[],[],['ID idea','Fecha','Hook','Mensaje','Estado']]+[[i,'','','',todas] for i in s.ids],
         'Presupuesto':[['Concepto','Valor'],['Producción','Automática'],['ElevenLabs por video','1,000'],['ElevenLabs por mes','25,000'],['Magnific por video','150'],['Magnific por mes','4,500']],
         'Créditos':[['Fecha','ID producción','Servicio','Concepto','Créditos']],
         'Calendario':[K.COL,['TEST-0001-IG-01','TEST-0001','TEST']],'Ejecuciones':[K.EJ,['EJ-20261228-001']],'Decisiones':[K.DEC,['DEC-001','2026-12-28','regla','Nombre Apellido','','Vigente']],
         'Estado del proyecto':[['Grupo','Elemento','V'],['Interruptor','Publicación automática','ENCENDIDA'],['Contador','Próximo Content ID','DEMO-0003'],['Candado',R.CANDADO,'LIBRE','','','']],'Listas':[['x']]}
        for i in s.ids: s.poner(i,todas)
    def poner(s,i,v):
        for f in s.h['Aprobar semana'][7:]:
            if f[0]==i: f[4]=v
        for f in s.h['Ideas']:
            if f[0]==i: f[13]=v
    def corre(s,*a,aplica=True):
        d=tempfile.mkdtemp();rs=[]
        for n,v in s.h.items():
            r=f'{d}/{n}.json';json.dump({'range':f"'{n}'!A1:Z9",'values':v},open(r,'w'));rs.append(r)
        q=subprocess.run([sys.executable,s.prog,*a,*rs],capture_output=True,text=True)
        if q.returncode: return q.stdout.strip() or q.stderr
        o=json.loads(q.stdout) if q.stdout.lstrip().startswith('{') and q.stdout.rstrip().endswith('}') else q.stdout
        if aplica and isinstance(o,dict):
            for c in o.get('escribir_en_este_orden',[]): s.escribe(c)
        return o
    def escribe(s,c):
        n,r=c['range'].split('!');v=s.h[n.strip("'")];m=re.match(r'([A-Z]+)(\d+)',r);col=0
        for ch in m[1]: col=col*26+ord(ch)-64
        for k,f in enumerate(c['values']):
            y=int(m[2])-1+k
            while len(v)<=y: v.append([])
            while len(v[y])<col-1+len(f): v[y].append('')
            v[y][col-1:col-1+len(f)]=f
    def dec(s,i): return next((f[10] for f in s.h['Plan semanal'] if len(f)>10 and f[1]==i),None)
    def est(s,i): return next(f for f in s.h['Ideas'] if f[0]==i)
T='2026-12-29T13:00';n=ok=0
def ver(t,c):
    global n,ok
    n+=1;ok+=bool(c);print('OK ' if c else 'MAL',t)
def alto(o,x=''): return 'ALTO' in str(o) and x in str(o)
def cal(est,i='IDEA-W1',**k):
    r=dict.fromkeys(K.COL,'');r.update({'Publication ID':'DEMO-0003-IG-01','Content ID':'DEMO-0003','Tipo de registro':'REAL','Fecha de publicación':'2026-12-30','Hora':'12:00','Estado':est,'Idea de origen':i,'Archivo multimedia':'https://drive.google.com/file/d/VIDEO/view'});r.update(k);return [r[c] for c in K.COL]
m=M();o=m.corre('aprobaciones',T);ver('Todo pendiente: no aprueba nada',o['cambios']==0 and all(m.dec(i)=='Pendiente' for i in m.ids))
ver('Avance: pendiente de aprobación',m.est('IDEA-W1')[16]=='🟡 Pendiente de aprobación')
ver('Sin aprobar, la agenda no produce',m.corre('agenda',T)['producir']==[])
m=M();m.poner('IDEA-W3',A);o=m.corre('aprobaciones',T);ver('Aprobar una sola aprueba solo esa',[a[1] for a in o['aprobadas']]==['IDEA-W3'] and [i for i in m.ids if m.dec(i)=='Aprobada']==['IDEA-W3'])
ver('Queda registrada con su celda',any('celda E10' in str(f) for f in m.h['Decisiones']))
ver('Avance: en cola',m.est('IDEA-W3')[16]=='⏳ En cola de producción')
ver('Se produce ya, sin esperar su fecha',[p['idea'] for p in m.corre('agenda',T)['producir']]==['IDEA-W3'])
o=m.corre('aprobaciones',T);ver('Repetir la lectura no duplica',o['cambios']==0 and sum(f[7:8]==['Aprobación de idea'] for f in m.h['Decisiones'])==1)
o=m.corre('asignar',T,'IDEA-W3');ver('Reserva número',o['content_id']=='DEMO-0003')
o=m.corre('asignar',T,'IDEA-W3');ver('Pedirlo otra vez no crea otro','Ya estaba' in o.get('nota',''))
m.corre('avance',T,'IDEA-W3','Control de calidad');ver('Avance: control de calidad',m.est('IDEA-W3')[16]=='🔍 Control de calidad')
m.poner('IDEA-W3',P);ver('Si quita el verde a mitad, no deja gastar',alto(m.corre('presupuesto',T,'IDEA-W3','PROD-X','400','100'),'ya no está en verde'))
ver('Ni seguir a control de calidad',alto(m.corre('avance',T,'IDEA-W3','Control de calidad')))
o=m.corre('aprobaciones',T);ver('Y queda retirada',o['retiradas']==['IDEA-W3'] and m.est('IDEA-W3')[16]=='🟡 Pendiente de aprobación')
m.poner('IDEA-W3',A);o=m.corre('aprobaciones',T);o2=m.corre('asignar',T,'IDEA-W3');ver('Volver a aprobar conserva su número y su avance',o2['content_id']=='DEMO-0003' and m.dec('IDEA-W3')=='Aprobada')
m=M(todas=A);m.corre('aprobaciones',T);ver('Las 7 marcadas: las 7, la más cercana primero',[p['idea'] for p in m.corre('agenda',T)['producir']]==m.ids)
m=M();m.poner('IDEA-W2',X);m.corre('aprobaciones',T);ver('Rechazada: no se hace',m.dec('IDEA-W2')=='Rechazada' and m.est('IDEA-W2')[16]=='🔴 No se hace')
m=M();m.poner('IDEA-W1',A);m.h['Ideas'][1][13]=P;o=m.corre('aprobaciones',T);ver('Colores distintos en las dos pestañas: vale el prudente y avisa',m.dec('IDEA-W1')=='Pendiente' and 'color distinto' in o['avisos'][0])
m=M(todas=A);m.corre('aprobaciones',T);m.h['Calendario'].append(cal('QUEUED'));m.h['Decisiones'].append(['DEC-099','','','Nombre Apellido','','Vigente','','Aprobación','DEMO-0003','DEMO-0003-IG-01']);m.poner('IDEA-W1',X);m.corre('aprobaciones',T)
ver('Rechazar algo en cola lo cancela y anula su permiso',m.h['Calendario'][2][10]=='CANCELLED' and any(f[0]=='DEC-099' and f[5].startswith('Retirada') for f in m.h['Decisiones']))
m=M(todas=A);m.corre('aprobaciones',T);m.h['Calendario'].append(cal('QUEUED'));m.corre('aprobaciones',T);ver('Avance: listo y programado, con el video',m.est('IDEA-W1')[16]=='🗓️ Listo y programado' and 'VIDEO' in m.est('IDEA-W1')[17])
m.h['Calendario'][2]=cal('PUBLISHED',**{'URL de publicación':'https://www.instagram.com/reel/x/'});m.corre('aprobaciones',T);ver('Avance: publicado, con el enlace de Instagram',m.est('IDEA-W1')[16]=='✅ Publicado' and 'reel' in m.est('IDEA-W1')[14])
m.poner('IDEA-W1',X);o=m.corre('aprobaciones',T);ver('Lo publicado no se toca y se avisa',m.h['Calendario'][2][10]=='PUBLISHED' and o['avisos'])
m=M();m.h['Calendario'].append(cal('PUBLISHED','IDEA-OTRA1'));m.poner('IDEA-OTRA1',A);o=m.corre('aprobaciones',T);ver('Una idea publicada no se repite',not o['aprobadas'] and o['avisos'])
m=M();m.poner('IDEA-OTRA1',A);o=m.corre('aprobaciones',T);ver('Una idea suelta toma la primera fecha libre, sin mirar estilos',o['aprobadas'][0][0]=='2027-01-06')
m=M();m.h['Ideas'].append(idea('IDEA-CAR',A,'Carrusel'));o=m.corre('aprobaciones',T);ver('Un carrusel suelto no se produce: pregunta',not o['aprobadas'] and 'Carrusel' in o['avisos'][0])
m=M(todas=A);o=m.corre('aprobaciones','2026-12-30T11:00');ver('Aprobada tarde: avisa, y el resto sí',len(o['aprobadas'])==6 and 'tarde' in m.est('IDEA-W1')[16])
m=M(todas=A);m.corre('aprobaciones',T);m.h['Plan semanal'][1][2]='Otro hook';ver('Si la ficha cambia después de aprobar, se detiene',any('cambió después' in str(d) for d in m.corre('agenda',T)['detenidas']))
m=M(todas=A);m.h['Presupuesto'][1][1]='Bloqueada';m.corre('aprobaciones',T);ver('Producción bloqueada: no produce',m.corre('agenda',T)['producir']==[])
m=M(todas=A);m.corre('aprobaciones',T);ver('Presupuesto: no pasa el tope por video',alto(m.corre('presupuesto',T,'IDEA-W1','PROD-X','1001','0'),'tope por video') and 'Dentro' in str(m.corre('presupuesto',T,'IDEA-W1','PROD-X','400','100')))
m.h['Créditos'].append(['2026-12-02','PROD-Y','ElevenLabs','v','24,900']);ver('Presupuesto: no pasa el tope del mes',alto(m.corre('presupuesto',T,'IDEA-W1','PROD-X','400','0'),'tope del mes'))
m=M();m.h['Ideas'].append(idea('TEST-IDEA-1',A));m.corre('aprobaciones',T);g=m.corre('agenda',T);ver('Una prueba es simulacro, nunca producción',g['simulacro']==['TEST-IDEA-1'] and g['producir']==[] and alto(m.corre('asignar',T,'TEST-IDEA-1')))
m=M();m.corre('candado',T,'tomar','corrida-uno');ver('Candado: la segunda corrida se detiene',alto(m.corre('candado',T,'tomar','corrida-dos')) and 'confirmado' in str(m.corre('candado',T,'confirmar','corrida-uno')) and alto(m.corre('candado',T,'soltar','corrida-dos')))
m.corre('candado','2026-12-29T16:00','tomar','corrida-dos');ver('Candado: uno viejo se vence','corrida-dos' in m.h['Estado del proyecto'][3][2])
m=M();json.dump([{'idea':'IDEA-W4','decision':'Aprobada','cita':'Apruebo la 4'}],open('/tmp/d.json','w'));o=m.corre('aprobar-ideas',T,'/tmp/d.json');ver('Aprobar por chat pone el verde en la pestaña de la semana',m.dec('IDEA-W4')=='Aprobada' and m.h['Aprobar semana'][10][4]==A)
m=M();m.poner('IDEA-W1','aprobado o rechazado');ver('Un texto raro no aprueba',m.corre('aprobaciones',T)['cambios']==0)
m=M();m.h['Aprobar semana'][6][4]='x';ver('Si alguien daña la pestaña, se detiene',alto(m.corre('aprobaciones',T)))
# Recorrido completo de una pieza hasta READY, con el plan de ejemplo y archivos de mentira
import shutil
d0=os.getcwd();w=tempfile.mkdtemp();[shutil.copy(f,w) for f in('registrar.py','marca.py','marca.json','nucleo.py','planificador.py','calendario.py','ejemplo_plan.json')];shutil.copytree('modulos',w+'/modulos');os.chdir(w);os.makedirs('salida')
open('salida/video.mp4','wb').write(b'v'*5000);open('salida/portada.jpg','wb').write(b'p'*900)
p=json.load(open('ejemplo_plan.json'));p.update({'avatar':'luz','id':'DEMO-0003','titulo':'T','produccion':'PROD-20261229-01','caption':'La misma lista escolar. Síguenos para más ideas de la temporada escolar. #Demo','cta':'Síguenos para más ideas de la temporada escolar','hashtags':'#Demo','fuente':'Sondeo de ejemplo','enlace':'https://x','version':'1'})
txt=' '.join(R.visibles(p));cif=' '.join(sorted(R.cifras(txt)));p['ejemplos']=p.get('ejemplos',[]);g=' '.join(re.sub(r'\[([^|\]]+)\|[^\]]+\]',r'\1',q['texto']) for q in p['frases'][:2])
m=M();f=m.h['Plan semanal'][1];f[2:9]=[g,'m',cif,'Sondeo de ejemplo','Luz',p['cta'],p['caption']];m.h['Listas']=[['a']*6,['','','Instagram','','@marca.demo','Conectada']]
m.poner('IDEA-W1',A);m.corre('aprobaciones',T);m.corre('asignar',T,'IDEA-W1');json.dump(p,open('plan.json','w'))
q=subprocess.run([sys.executable,'registrar.py','cambios','plan.json','IDEA-W1',(lambda r:(json.dump({'range':"'Plan semanal'!A1",'values':m.h['Plan semanal']},open(r,'w')),r)[1])(w+'/ps.json')],capture_output=True,text=True);ver('El número PROD ya no se confunde con una cifra: '+q.stdout.strip(),'Respeta' in q.stdout)
p2=copy.deepcopy(p);p2['escenas'][0]['titulo']='Vende 777 más';json.dump(p2,open('p2.json','w'));q=subprocess.run([sys.executable,'registrar.py','cambios','p2.json','IDEA-W1',w+'/ps.json'],capture_output=True,text=True);ver('Una cifra nueva de verdad sí lo detiene','777' in q.stdout)
def arch(i,t,mt,sz=None,pa='x'):
    r=f'{w}/a_{i}.json';json.dump({'id':i,'title':t,'mimeType':mt,'parentId':pa,'trashed':False,**({'fileSize':str(sz)} if sz else {})},open(r,'w'));return r
I=lambda c:(c*25)
fs=[arch(I('v'),'07_video_v1.mp4','video/mp4',5000),arch(I('p'),'07_portada_v1.jpg','image/jpeg',900)]
o=m.corre('paquete',T,'plan.json','IDEA-W1',*fs);ver('Paquete 1 de 3',isinstance(o,dict) and o['paso']=='1 de 3')
fs+=[arch(I('d'),'2026-12-30','application/vnd.google-apps.folder'),arch(I('k'),'1200_Instagram_DEMO-0003','application/vnd.google-apps.folder',pa=I('d')),arch(I('c'),'caption_v1.txt','text/plain',len(p['caption'].encode()),I('k'))]
o=m.corre('paquete',T,'plan.json','IDEA-W1',*fs);ver('Paquete 2 de 3',isinstance(o,dict) and o['paso']=='2 de 3')
if not isinstance(o,dict): print(o)
fs+=[arch(I('m'),'metadata_v2.json','application/json',3000,I('k'))]
m.poner('IDEA-W1',P);ver('Sin verde no se programa',alto(m.corre('paquete',T,'plan.json','IDEA-W1',*fs),'verde'));m.poner('IDEA-W1',A)
o=m.corre('paquete',T,'plan.json','IDEA-W1',*fs)
if not isinstance(o,dict): print(o)
r=next((x for x in m.h['Calendario'] if x[0]=='DEMO-0003-IG-01'),None);ver('Paquete 3 de 3: READY para las 12:00',r and r[10]=='READY' and r[7:9]==['2026-12-30','12:00'])
m.corre('aprobaciones',T);ver('Y la hoja muestra Listo y programado con su video',m.est('IDEA-W1')[16]=='🗓️ Listo y programado' and I('v') in m.est('IDEA-W1')[17])
ver('No se vuelve a producir',m.corre('agenda',T)['producir']==[])


# ---------- V3.2: la idea manda y V2 le busca la forma ----------
import hashlib,planificador as PL,modulos
def pone(m,i,**k):
    for f in m.h['Plan semanal'][1:]:
        if f[1]==i:
            for c,v in k.items(): f[(R.PLAN+EX).index(c.replace('_',' '))]=v
def campo(m,i,c): return next(f[(R.PLAN+EX).index(c)] for f in m.h['Plan semanal'][1:] if f[1]==i)
def neutra(todas=A,n=7):
    m=M(todas=todas,n=n)
    for i in m.ids: pone(m,i,Estilo='',Personaje='',Presentador='',Asignación='',Dato_aprobado='3 de cada 10',Fuente='DANE')
    return m
def ap(s=8,k=8,v=8,**o): return {'estilos':{'Stickers hablando':{'sirve':s>0,'puntaje':max(s,1),'motivo':'s'},'Kurzgesagt':{'sirve':k>0,'puntaje':max(k,1),'motivo':'k'},'Vox':{'sirve':v>0,'puntaje':max(v,1),'motivo':'v'}},**o}
def planea(m,d,t=T): json.dump(d,open('/tmp/_a.json','w'));return m.corre('planificar',t,'/tmp/_a.json')
H='2026-12-30T'
m=neutra();m.corre('aprobaciones',T);g=m.corre('agenda',T)
ver('Lo aprobado sin estilo queda por asignar y no se produce todavía',len(g['por_asignar'])==7 and g['producir']==[])
ver('Sin estilo no se puede reservar número ni gastar',alto(m.corre('asignar',T,'IDEA-W1'),'planificar'))
antes={i:[campo(m,i,c) for c in('Hook','Mensaje','Dato aprobado','Fuente','CTA','Caption propuesto')] for i in m.ids}
o=planea(m,{i:ap() for i in m.ids});es=[campo(m,i,'Estilo') for i in m.ids]
ver('Con todo parejo respeta la distribución: 2 Stickers, 3 Kurzgesagt, 2 Vox',sorted(es)==sorted(['Stickers hablando']*2+['Kurzgesagt']*3+['Vox']*2))
ver('Y los días preferidos (miércoles 30 a martes 5)',es==['Vox','Stickers hablando','Kurzgesagt','Vox','Kurzgesagt','Stickers hablando','Kurzgesagt'])
pe=[campo(m,i,'Personaje') for i in m.ids];ver('Alterna los dos personajes',abs(pe.count('Luz')-pe.count('Teo'))<=1 and max(len(z.group()) for z in re.finditer(r'L+|T+',''.join(q[0] for q in pe)))<=2)
ver('Asignar estilo no toca la idea',antes=={i:[campo(m,i,c) for c in('Hook','Mensaje','Dato aprobado','Fuente','CTA','Caption propuesto')] for i in m.ids})
ver('Ni pide otra aprobación: pasa a producción',len(m.corre('agenda',T)['producir'])==7)
m=neutra();m.corre('aprobaciones',T);d={i:ap() for i in m.ids};d['IDEA-W1']=ap(s=9,k=7,v=0);o=planea(m,d)
ver('Si el estilo del día no cuenta bien la idea, reorganiza',campo(m,'IDEA-W1','Estilo')!='Vox' and o['asignadas'][0]['reorganizada']=='Vox')
ver('Y la distribución se acomoda en los demás días',[campo(m,i,'Estilo') for i in m.ids].count('Vox')>=1)
m=neutra(n=1);m.corre('aprobaciones',T);o=planea(m,{'IDEA-W1':ap(0,0,0)});ver('Si ninguno sirve no la deforma: pide decisión',campo(m,'IDEA-W1','Estado')=='Reautorizar' and campo(m,'IDEA-W1','Estilo')=='' and o['sin_estilo'])
m=neutra(n=1);pone(m,'IDEA-W1',Dato_aprobado='',Fuente='');m.corre('aprobaciones',T);planea(m,{'IDEA-W1':ap(5,5,10)});ver('Vox pide cifra y fuente aunque V2 le ponga 10',campo(m,'IDEA-W1','Estilo') in('Stickers hablando','Kurzgesagt'))
m=neutra(n=1);m.corre('aprobaciones',T);q=ap();del q['estilos']['Vox'];ver('V2 debe evaluar todos los estilos',alto(planea(m,{'IDEA-W1':q}),'falta evaluar Vox'))
m=neutra(todas=P,n=1);ver('No asigna estilo a una idea sin aprobar',alto(planea(m,{'IDEA-W1':ap()})))
m=neutra(n=1);m.corre('aprobaciones',T);planea(m,{'IDEA-W1':ap(k=0,v=0,personaje='Sin personaje')});ver('Stickers siempre lleva personaje',campo(m,'IDEA-W1','Personaje') in('Luz','Teo'))
m=neutra(n=1);m.corre('aprobaciones',T);planea(m,{'IDEA-W1':ap(s=0,v=0,personaje='Sin personaje')});ver('Kurzgesagt puede ir sin personaje y no reserva fotos',campo(m,'IDEA-W1','Personaje')=='Sin personaje' and campo(m,'IDEA-W1','Costo máximo').endswith('y 0 Magnific'))
m=neutra(n=1);m.corre('aprobaciones',T);planea(m,{'IDEA-W1':ap(s=0,v=0)});ver('Cambiar un estilo ya asignado exige decirlo',alto(planea(m,{'IDEA-W1':ap(k=0,v=0)}),'reasignar'))
planea(m,{'IDEA-W1':ap(k=0,v=0,reasignar=True)});ver('Y no pide otra vez el color',campo(m,'IDEA-W1','Estilo')=='Stickers hablando' and [p['idea'] for p in m.corre('agenda',T)['producir']]==['IDEA-W1'])
pone(m,'IDEA-W1',Mensaje='Otro mensaje');ver('Cambiar el mensaje sí lo pide',any('cambió después' in str(d) for d in m.corre('agenda',T)['detenidas']))
m=neutra(n=1);m.corre('aprobaciones',T);planea(m,{'IDEA-W1':ap(9,8,5)});ver('Ni el día ni el cupo ponen un estilo que la cuenta claramente peor',campo(m,'IDEA-W1','Estilo')!='Vox')
# aprobaciones de la V3.1: se aprobaron viendo el estilo
m=neutra(n=1);pone(m,'IDEA-W1',Estilo='Vox',Personaje='Teo',Presentador='Teo');m.corre('aprobaciones',T);f1=m.h['Plan semanal'][1]
for d in m.h['Decisiones']:
    if len(d)>11 and d[4]=='IDEA-W1': d[11]=hashlib.sha256('\x1f'.join([str(z).strip() for z in f1[1:9]]+['Vox']).encode()).hexdigest()[:16]
ver('Una aprobación de la V3.1 sigue valiendo y conserva su estilo',[p['estilo'] for p in m.corre('agenda',T)['producir']]==['Vox'] and alto(planea(m,{'IDEA-W1':ap()}),'pide otra vez su color'))
m=neutra(n=1);pone(m,'IDEA-W1',Estilo='Stickers hablando',Presentador='Luz');m.corre('aprobaciones',T);f1=m.h['Plan semanal'][1]
for d in m.h['Decisiones']:
    if len(d)>11 and d[4]=='IDEA-W1': d[11]=hashlib.sha256('\x1f'.join(str(z).strip() for z in f1[:9]).encode()).hexdigest()[:16]
f1[0]='2027-01-04';ver('Y una más vieja también, aunque cambie de fecha',not m.corre('agenda',T)['detenidas'])
# estilos como módulos y laboratorio
ES=[['Estilo','Uso','Por semana','Días preferidos'],['Stickers hablando','Habitual','2','lunes, jueves'],['Kurzgesagt','Habitual','3','martes, viernes, domingo'],['Vox','Pausado','2','miércoles, sábado'],['Muñecos de palitos','Experimento','1','']]
m=neutra(n=1);m.h['Estilos']=ES;m.h['Laboratorio']=[['Semana','Estilo','Decisión'],['2027-01-04','Muñecos de palitos',P]];m.corre('aprobaciones',T);o=m.corre('estilos',T,aplica=False)
ver('La pestaña Estilos manda: pausado no se usa, y sin módulo tampoco',set(o['evaluar_cada_idea_en'])=={'Stickers hablando','Kurzgesagt'} and len(o['no_disponibles'])==2)
MD={**modulos.todos(),'Muñecos de palitos':{**modulos.todos()['Kurzgesagt'],'nombre':'Muñecos de palitos'}};fi=[dict(zip(ES[0],z)) for z in ES[1:]]
ver('Un experimento entra solo con su muestra aprobada','Muñecos de palitos' not in PL.distribucion(fi,MD,[{'Estilo':'Muñecos de palitos','Decisión':P}],K.sin_tildes)[0] and 'Muñecos de palitos' in PL.distribucion(fi,MD,[{'Estilo':'Muñecos de palitos','Decisión':A}],K.sin_tildes)[0])
di=PL.distribucion(fi,MD,[{'Estilo':'Muñecos de palitos','Decisión':A}],K.sin_tildes)[0]
fs=[{'ID idea':f'I{k}','Fecha de publicación':f'2027-01-{4+k:02d}','Dato aprobado':'','Hook':'h','Fuente':''} for k in range(7)];ex={f'I{k}':{'estilos':{n:{'sirve':True,'puntaje':10 if 'Mu' in n else 6} for n in di}} for k in range(7)}
r=PL.repartir(fs,[],ex,di,MD);ver('Y nunca pasa su cupo semanal, aunque puntúe más alto',sum(q['estilo']=='Muñecos de palitos' for q in r)==1)
def corridas(nv):
    r=PL.repartir(fs,[],{f'I{k}':{'estilos':{n:{'sirve':True,'puntaje':8 if n=='Kurzgesagt' else 6} for n in di if 'Mu' not in n}} for k in range(7)},{n:c for n,c in di.items() if 'Mu' not in n},MD,nv);return [q['estilo'] for q in r]
seg=lambda l:sum(a==b for a,b in zip(l,l[1:]));ver('El nivel de diversidad audiovisual cambia el reparto',seg(corridas(10))<seg(corridas(1)))
# extras del mismo día
def dos(h1,h2=None,e2=None):
    m=neutra(todas=P,n=2);pone(m,'IDEA-W1',Hora=h1);pone(m,'IDEA-W2',Hora=h2 or '21:00');m.h['Plan semanal'][2][0]='2026-12-30';return m
m=dos('19:00','21:00');m.poner('IDEA-W1',A);m.poner('IDEA-W2',A);o=m.corre('aprobaciones',H+'16:00');ver('Dos extras del mismo día se aprueban',len(o['aprobadas'])==2 and any('2026-12-30 21:00' in str(f) for f in m.h['Decisiones']))
m=dos('19:00','21:00');m.poner('IDEA-W1',A);o=m.corre('aprobaciones',H+'17:40');ver('Extra aprobada tarde: siguiente hora libre',campo(m,'IDEA-W1','Hora')=='20:00' and len(o['aprobadas'])==1)
m=dos('21:00','21:00');m.poner('IDEA-W1',A);o=m.corre('aprobaciones',H+'20:40');ver('Muy tarde: no sale de madrugada y avisa',not o['aprobadas'] and 'tarde' in str(o['avisos']))
m=neutra(n=1);m.corre('aprobaciones',T);planea(m,{'IDEA-W1':ap(s=0,v=0)});ver('El costo máximo del estilo manda',alto(m.corre('presupuesto',T,'IDEA-W1','PROD-X','400','50'),'tope por video'))
f={**dict.fromkeys(R.PLAN+EX,''),'Hook':'De 100 ventas 3','CTA':'Síguenos','Personaje':'Luz','Fuente':'DANE','Dato aprobado':'3 de 100','Estilo':'Vox'}
b={'id':'P','estilo':'Vox','avatar':'luz','accion':'seguir','frases':[{'texto':'De 100 ventas 3'}],'cta':'Síguenos','caption':'Síguenos. Fuente: DANE','fuente':'DANE'}
ver('La misma idea pasa la revisión en los tres estilos',all(R.cambios({**b,'estilo':n},{**f,'Estilo':n})==[] for n in modulos.todos()))
ver('Una cifra nueva se detiene','cifras' in str(R.cambios({**b,'frases':[{'texto':'De 100 ventas 3 y 77 más'}]},f)));ver('Producir en otro estilo que el asignado se detiene','estilo' in str(R.cambios({**b,'estilo':'Kurzgesagt'},f)))
ver('Sin personaje, cualquiera de las dos voces sirve',R.cambios({**b,'avatar':'teo'},{**f,'Personaje':'Sin personaje'})==[])
print(f'{ok} de {n}');sys.exit(ok!=n)
