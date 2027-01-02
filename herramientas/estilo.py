#!/usr/bin/env python3
"""Sumar un estilo audiovisual sin tocar el motor. Un estilo es una carpeta en sistema/produccion/modulos/. No gasta créditos.
 estilo.py lista                                  los estilos que hay y para qué sirven
 estilo.py nuevo CLAVE "Nombre"                   crea el módulo, su guía, su kit y su ejemplo, copiados de un estilo que ya funciona, para cambiarlos
 estilo.py comprobar CLAVE                        dice si está completo: ficha, guía, archivos, ejemplo y nada de una marca real
 estilo.py fila CLAVE                             las filas que van en Estilos (como Experimento) y en Laboratorio de cada marca
"""
import glob,json,os,re,shutil,subprocess,sys,tempfile,zipfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));P=os.environ.get('MOTOR_PRODUCCION') or R+'/sistema/produccion'
class Alto(Exception): pass
CAMPOS=['clave','nombre','version','familia','entrada','pieza','archivo','personaje','fuente_en_caption','transicion','margen_min','fotos','ssim','cuenta_bien','no_sirve','pide']
MUESTRA='CAMBIAR:'
def leer(f): return json.load(open(f,encoding='utf-8'))
def todos(): return {os.path.basename(os.path.dirname(f)):leer(f) for f in sorted(glob.glob(P+'/modulos/*/modulo.json'))}
def nuevo(k,n):
    if not re.fullmatch(r'[a-z][a-z0-9]{2,19}',k): raise Alto('La clave va en minúsculas, sin tildes ni espacios, de 3 a 20 letras')
    T=todos()
    if k in T or os.path.exists(f'{P}/src/{k}'): raise Alto(f'Ya existe «{k}»')
    if n in [m['nombre'] for m in T.values()]: raise Alto(f'Ya hay un estilo llamado «{n}»')
    shutil.copytree(P+'/src/kurz',f'{P}/src/{k}',ignore=shutil.ignore_patterns('Pieza.jsx'));o=f'{P}/preparadas/EJEMPLO-{k.upper()}';shutil.copytree(P+'/preparadas/EJEMPLO-KURZGESAGT',o)
    p=leer(o+'/plan.json');p['estilo']=n;open(o+'/plan.json','w',encoding='utf-8').write(json.dumps(p,ensure_ascii=False,indent=1))
    d=f'{P}/modulos/{k}';os.makedirs(d);m={**T['kurzgesagt'],'clave':k,'nombre':n,'version':'0.1','entrada':f'src/{k}/entrada.jsx','pieza':f'src/{k}/Pieza.jsx','cuenta_bien':MUESTRA+' qué clase de idea cuenta bien este estilo.','no_sirve':MUESTRA+' qué idea quedaría mal contada.'}
    open(d+'/modulo.json','w',encoding='utf-8').write(json.dumps(m,ensure_ascii=False,indent=1)+'\n')
    open(d+'/GUIA.md','w',encoding='utf-8').write(f"""# {n}
{MUESTRA} en una frase, cómo se ve y qué lo hace distinto.
**Cómo se traduce una idea:** {MUESTRA} en qué se convierten el mensaje, el dolor y la solución.
**Prohibido:** {MUESTRA} lo que rompería el estilo.
**Control:** cada escena enseña una sola cosa, nada tapa el subtítulo y los textos se leen en un celular.
Motor: familia «pieza». `src/{k}/Pieza.jsx`, componentes de `src/{k}/kit.jsx`. Ejemplo: `preparadas/EJEMPLO-{k.upper()}`.
""")
    return dict(creado=[f'modulos/{k}/modulo.json',f'modulos/{k}/GUIA.md',f'src/{k}/kit.jsx',f'src/{k}/entrada.jsx',f'preparadas/EJEMPLO-{k.upper()}/'],sigue=f'Cambiar el kit y el ejemplo hasta que se vea propio, llenar lo que dice «{MUESTRA}», y correr: estilo.py comprobar {k}')
def comprobar(k):
    T=todos();mal=[]
    if k not in T: raise Alto(f'No existe modulos/{k}/modulo.json')
    m=T[k];mal+=[f'modulo.json: falta «{c}»' for c in CAMPOS if c not in m]
    if mal: return dict(estilo=m.get('nombre',k),completo=False,falta=mal)
    if m['clave']!=k: mal.append('la clave no coincide con la carpeta')
    if m['familia'] not in('escenas','pieza','cuadros3d'): mal.append('familia: escenas, pieza o cuadros3d')
    if m['personaje'] not in('obligatorio','opcional'): mal.append('personaje: obligatorio u opcional')
    if not set(m['pide'])<={'cifra','fuente'}: mal.append('pide: solo cifra o fuente')
    if [x['nombre'] for x in T.values()].count(m['nombre'])>1: mal.append('hay otro estilo con ese nombre')
    if not os.path.isfile(f"{P}/{m['entrada']}"): mal.append('falta '+m['entrada'])
    g=f'{P}/modulos/{k}/GUIA.md';t=open(g,encoding='utf-8').read() if os.path.isfile(g) else ''
    if len(t.split())<40: mal.append('GUIA.md no existe o es muy corta')
    if MUESTRA in t+json.dumps(m,ensure_ascii=False): mal.append(f'quedan textos por llenar: «{MUESTRA}»')
    ej=[os.path.dirname(f) for f in glob.glob(P+'/preparadas/*/plan.json') if leer(f).get('estilo','Stickers hablando')==m['nombre']] if m['familia']!='escenas' else ['ejemplo_plan.json']
    if not ej: mal.append('falta un ejemplo en preparadas/')
    if k!='kurzgesagt' and m['familia']=='pieza':
        a,b=(open(f'{P}/src/{x}/kit.jsx',encoding='utf-8').read() if os.path.isfile(f'{P}/src/{x}/kit.jsx') else '' for x in('kurz',k))
        if a==b: mal.append('el kit es idéntico al de Kurzgesagt: todavía no es un estilo nuevo')
    if re.search(r'#[0-9a-fA-F]{6}.{0,40}(marca|logo) ',t): mal.append('la guía fija colores de una marca: los colores salen de Variables')
    for e in ej if m['familia']!='escenas' else []:
        if leer(e+'/plan.json').get('avatar')=='narrador': continue   # es para marcas sin personajes: lo prueba pruebas/marcas.py
        d=tempfile.mkdtemp();q=subprocess.run([sys.executable,R+'/herramientas/construir.py',R+'/marca/marca.ejemplo.json','--salida',d+'/e'],capture_output=True,text=True)
        if P==R+'/sistema/produccion' and not q.returncode:
            zipfile.ZipFile(d+'/e/paquetes/motor.zip').extractall(d+'/m');i=os.path.basename(e)
            for a in(['preparada',i,'DEMO-0009'],['storyboard','plan.json']):
                q=subprocess.run([sys.executable,'motor.py',*a],cwd=d+'/m',capture_output=True,text=True)
                if q.returncode: mal.append(f'{i}: '+(q.stdout+q.stderr).strip()[-200:]);break
        shutil.rmtree(d,ignore_errors=True)
    return dict(estilo=m['nombre'],completo=not mal,falta=mal,sigue='Mirarlo: motor.py preparada, ensayo y fotogramas. Después, una muestra con tu 🟢 en Laboratorio' if not mal else '')
def fila(k):
    m=todos().get(k)
    if not m: raise Alto('No existe ese estilo')
    return dict(Estilos=[m['nombre'],'Experimento','','',k,m['cuenta_bien'],'Entra como Experimento. Pasa a Habitual cuando su muestra esté en 🟢 en Laboratorio'],Laboratorio=['',m['nombre'],'Este estilo cuenta mejor: '+m['cuenta_bien'],'Pasa a Habitual','','🟡 PENDIENTE','','',''])
def main(a):
    if not a: return print(__doc__)
    if a[0]=='lista': o={m['nombre']:dict(clave=k,version=m['version'],cuenta_bien=m['cuenta_bien'],no_sirve=m['no_sirve'],personaje=m['personaje'],pide=m['pide']) for k,m in todos().items()}
    elif a[0]=='nuevo': o=nuevo(a[1],a[2])
    elif a[0]=='comprobar': o=comprobar(a[1])
    elif a[0]=='fila': o=fila(a[1])
    else: raise Alto('Orden desconocida: '+a[0])
    print(json.dumps(o,ensure_ascii=False,indent=1));return 0 if o.get('completo',True) else 1
if __name__=='__main__':
    try: sys.exit(main(sys.argv[1:]))
    except (Alto,IndexError) as z: print('ALTO:',z);sys.exit(2)
