"""Ayuda para las pruebas: una marca inventada con las hojas plantilla de verdad, en memoria."""
import json,os,re,subprocess,sys,tempfile,zipfile,openpyxl
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def num(c):
    n=0
    for x in c: n=n*26+ord(x)-64
    return n
class Marca:
    def __init__(s,**cambios):
        s.T=tempfile.mkdtemp();m=json.load(open(R+'/marca/marca.ejemplo.json',encoding='utf-8'));m.update(cambios);s.m=m;json.dump(m,open(s.T+'/marca.json','w',encoding='utf-8'),ensure_ascii=False)
        q=subprocess.run([sys.executable,R+'/herramientas/construir.py',s.T+'/marca.json','--salida',s.T+'/e'],capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr
        for z,d in(('agente_ideas','i'),('motor','m')): zipfile.ZipFile(f'{s.T}/e/paquetes/{z}.zip').extractall(f'{s.T}/{d}')
        s.H={}
        for l in('Base_de_ideas','Calendario_Editorial'):
            w=openpyxl.load_workbook(f'{R}/plantillas/{l}.xlsx')
            for t in w:
                v=[['' if c.value is None else str(c.value) for c in f] for f in t.iter_rows()]
                s.H[('C:' if l[0]=='C' and t.title=='Listas' else '')+t.title]=v
        s.H['Presupuesto'][1][1]='Automática'
        for f,v in((2,'1000'),(3,'25000'),(4,'100'),(5,'4500')): s.H['Presupuesto'][f][1]=v
    def pone(s,hoja,clave,col,v):
        f=next(f for f in s.H[hoja] if f and f[0]==clave);f[col]=str(v)
    def rutas(s):
        d=tempfile.mkdtemp();r=[]
        for k,v in s.H.items(): p=f'{d}/{len(r)}.json';json.dump({'range':f"'{k.replace('C:','')}'!A1:Z9",'values':v},open(p,'w'));r.append(p)
        return r
    def corre(s,d,*a,escribe=False,crudo=False):
        a=list(a);q=subprocess.run([sys.executable,*a,*s.rutas()],cwd=f'{s.T}/{d}',capture_output=True,text=True)
        if q.returncode or crudo: return (q.stdout+q.stderr).strip()
        o=json.loads(q.stdout)
        for c in(o.get('escribir_en_este_orden',[]) if escribe else []):
            h,g=c['range'].split('!');v=s.H[h.strip("'")];m=re.match(r'([A-Z]+)(\d+)',g);col=num(m[1])
            for k,f in enumerate(c['values']): v[int(m[2])-1+k][col-1:col-1+len(f)]=[str(x) for x in f]
        return o
    def ideas(s,l): p=s.T+'/ideas.json';json.dump(l,open(p,'w',encoding='utf-8'),ensure_ascii=False);return p
NOTAS=dict(gancho=7,dolor=7,utilidad=7,novedad=6,claridad=7,confianza=6,accion=7,oferta=6)
def idea(n=1,**k):
    return {**{'ID':f'IDEA-20270104-{n:02d}','Idea general':'Anotar los encargos en un solo cuaderno evita que se pierdan','Hook principal':f'¿Cuántos encargos se te olvidaron esta semana, {chr(64+n)}?','Tipo de hook':'Pregunta','Contexto':'Atiende solo y anota en papelitos','CTA':'Guárdalo para mañana temprano','Caption':'Un cuaderno, una fila por encargo. Guárdalo para mañana temprano.','Objetivo de campaña':'Guardados','Perfil del ICP':'Dueño ocupado','Dolor':'Se le pierden pedidos','Territorio':'D. Consejos prácticos','Enfoque':'Educativo','Vigencia':'','Notas':dict(NOTAS),'Evidencia':{},'Fecha de publicación':''},**k}
