#!/usr/bin/env python3
"""Busca datos de una marca real, claves, enlaces rotos y guiones largos en todo el repositorio."""
import glob,os,re,sys,zipfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));mal=[]
# Las palabras van partidas para que esta prueba no se encuentre a sí misma.
MARCAS=re.compile('|'.join(('pagu'+'rai','pagu'+'reo','sistema pagu'+'ro','jos'+'eph','clavi'+'jo','dan'+'na','jen'+'ny','er'+'mi\\b','@pagu'+'ro')),re.I)
CLAVES=re.compile(r'EAA[A-Za-z0-9]{20,}|sk[-_][A-Za-z0-9]{20,}|sb_secret_[A-Za-z0-9]{8,}|gh[pousr]_[A-Za-z0-9]{30,}|AIza[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY')
DRIVE=re.compile(r"""['"/ (]1[A-Za-z0-9_-]{32,43}['"/ )]|trig_[A-Za-z0-9]{12,}|\b1784\d{13}\b""")
def rev(n,t):
    if 'three.module' in n or 'package-lock' in n: return
    t=re.sub(r'[A-Za-z0-9+/=]{2000,}','',t)   # imágenes incrustadas en base64
    for q,x in(('marca real',MARCAS),('clave',CLAVES),('ID real',DRIVE)):
        for m in x.finditer(t): mal.append(f'{q} en {n}: {t[max(0,m.start()-25):m.end()+15]!r}')
    if n.endswith('.md') and '\u2014' in t: mal.append('guion largo en '+n)
    if n.endswith('.md'):
        for l in re.findall(r'\]\((?!http|#)([^)#]+)',t):
            if not os.path.exists(os.path.join(R,os.path.dirname(n),l)): mal.append(f'enlace roto en {n}: {l}')
for d,ds,fs in os.walk(R):
    ds[:]=[x for x in ds if x not in('.git','dist','entregas','node_modules','__pycache__','salida','bundle')]
    for f in fs:
        p=os.path.join(d,f);n=os.path.relpath(p,R);rev('nombre',' '+n)
        if f.endswith('.xlsx'):
            for i in zipfile.ZipFile(p).namelist(): rev(n+':'+i,zipfile.ZipFile(p).read(i).decode('utf-8','ignore'))
        elif not f.endswith(('.webp','.png','.jpg','.woff2','.mp3','.wav')): rev(n,open(p,encoding='utf-8').read())
for f in glob.glob(R+'/skills/*/SKILL.md'):
    c=open(f,encoding='utf-8').read();k=os.path.basename(os.path.dirname(f));m=re.match(r'---\nname: (\S+)\ndescription: (.+)\n---\n',c)
    if not m or m[1]!=k or len(m[2])>1024 or '{{' in c or re.search('[<>]',m[2]): mal.append('cabecera o marcadores mal en '+f)
import subprocess
q=subprocess.run(['git','-C',R,'status','--ignored','--porcelain'],capture_output=True,text=True)   # un archivo del motor que git no sube rompe la copia de los demás
for l in q.stdout.splitlines() if not q.returncode else []:
    f=l[3:].strip('"')
    if l.startswith('!!') and not re.search(r'__pycache__|node_modules|entregas|marca\.json$|\.env|salida|bundle|src/data|DS_Store',f): mal.append('git no sube '+f+': revisar .gitignore')
print('\n'.join('MAL '+x for x in mal) or 'Sin rastros');sys.exit(bool(mal))
