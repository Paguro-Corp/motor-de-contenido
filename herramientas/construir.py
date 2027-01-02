#!/usr/bin/env python3
"""Arma todo lo que necesita UNA marca, a partir de sus variables. No se conecta a nada y no gasta.
 construir.py MARCA.json [--identidad CARPETA] [--salida CARPETA] [--paquetes ID_IDEAS ID_PRODUCCION] [--tarea-produccion ID]
MARCA.json     lo escribe sistema/comun/marca.py actualizar, o una copia de marca/marca.ejemplo.json
--identidad    carpeta con stickers/<personaje>_<gesto>.webp o .png, logo y logo_dark. Sin ella se usa la de ejemplo
--paquetes     ID en Drive de los dos zip ya subidos: con ellos salen completos los textos de las tareas
Deja en entregas/<marca>/: paquetes/ (2 zip), publicador/, disparador/, tareas/, instrucciones_del_proyecto.md y resumen.json
"""
import argparse,glob,hashlib,json,os,re,shutil,sys,zipfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/sistema/comun')
import marca as MA
VER=open(R+'/VERSION').read().strip()
class Alto(Exception): pass
def rellenar(t,d,donde):
    f=set(re.findall(r'\{\{(\w+)\}\}',t))-set(d)
    if f: raise Alto(f'{donde}: no conozco {", ".join(sorted(f))}')
    return re.sub(r'\{\{(\w+)\}\}',lambda m:str(d[m[1]]),t)
def texto(a,b,d):
    os.makedirs(os.path.dirname(b),exist_ok=True);open(b,'w',encoding='utf-8').write(rellenar(open(a,encoding='utf-8').read(),d,os.path.relpath(a,R)))
def comprimir(c,z):
    """Fechas fijas y orden fijo: los mismos archivos dan siempre la misma huella."""
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as s:
        for f in sorted(x for x in glob.glob(c+'/**/*',recursive=True) if os.path.isfile(x)):
            i=zipfile.ZipInfo(os.path.relpath(f,c),(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o644<<16;s.writestr(i,open(f,'rb').read())
    return hashlib.sha256(open(z,'rb').read()).hexdigest()
def identidad(de,a,M):
    os.makedirs(a+'/stickers',exist_ok=True);quiero=list(dict.fromkeys(MA.clave(x) for x in M.personajes+([M['personaje_cliente']] if M.get('personaje_cliente') else [])));falta=[]
    def pasar(f,b):
        if f.endswith('.webp'): return shutil.copy(f,b)
        from PIL import Image
        i=Image.open(f).convert('RGBA');i.thumbnail((900,900));i.save(b)
    for k in quiero:
        fs=[f for f in glob.glob(f'{de}/stickers/{k}_*') if f.endswith(('.webp','.png'))]
        if not any(os.path.basename(f).startswith(k+'_neutral.') for f in fs): falta.append(f'stickers/{k}_neutral')
        for f in fs: pasar(f,f"{a}/stickers/{os.path.splitext(os.path.basename(f))[0]}.webp")
    for n in('logo','logo_dark'):
        f=next((x for x in(f'{de}/{n}.webp',f'{de}/{n}.png') if os.path.isfile(x)),None)
        if f: pasar(f,f'{a}/{n}.webp')
        else: falta.append(n)
    if falta: raise Alto('A la identidad le falta: '+', '.join(falta)+'. Ver docs/IDENTIDAD.md')
    if os.path.isfile(de+'/musica.mp3'): os.makedirs(a+'/musica',exist_ok=True);shutil.copy(de+'/musica.mp3',a+'/musica/marca.mp3')
    if os.path.isdir(de+'/fotos'): shutil.copytree(de+'/fotos',a+'/fotos',dirs_exist_ok=True)
def derivados(M,paq,tarea,sha):
    d=dict(M);p=M.personajes;c=[MA.clave(x) for x in p]
    d.update(personajes=' y '.join(p) or 'Sin personajes',personajes_claves=' o '.join(c) or 'narrador',cliente=M.cliente,cliente_clave=MA.clave(M.cliente),alterna=(' y '.join(p)+' se alternan de forma pareja.') if len(p)>1 else (f'Presenta {p[0]}.' if p else 'La marca no usa personajes: narra una voz, sin nadie en pantalla.'),
      zip_ideas=paq[0] or 'PENDIENTE: subir agente_ideas.zip',zip_produccion=paq[1] or 'PENDIENTE: subir motor.zip',sha_ideas=sha[0],sha_produccion=sha[1],tarea_produccion=tarea or 'PENDIENTE: ID de la tarea Producción',version_motor=VER,
      hora_archivo=M['red_hora'].replace(':',''))
    for k,v in MA.DEFECTO.items(): d[k]=d.get(k) or v
    for k in MA.IDEAS+MA.PRODUCIR+MA.PUBLICAR+['marca_web','icp_2','icp_3','icp_excluido','campana','palabras_prohibidas','visual_referencias','identidad_carpeta','personaje_1','personaje_2','voz_narrador','id_carpeta_principal','geografia','temas_prioritarios','temas_excluidos','fuentes_autorizadas','fuentes_vetadas']: d[k]=d.get(k) or 'Por definir'
    return d
def main():
    a=argparse.ArgumentParser();a.add_argument('marca');a.add_argument('--identidad');a.add_argument('--salida');a.add_argument('--paquetes',nargs=2,default=['','']);a.add_argument('--tarea-produccion',default='');a=a.parse_args()
    M=MA.Marca(json.load(open(a.marca,encoding='utf-8')));mal=MA.errores(M)
    if mal: raise Alto('Variables con problemas:\n- '+'\n- '.join(mal))
    O=os.path.abspath(a.salida or f"{R}/entregas/{MA.clave(M['marca_nombre'])}");T=O+'/.tmp';shutil.rmtree(T,ignore_errors=True);os.makedirs(O+'/paquetes',exist_ok=True)
    d=derivados(M,['',''],'',['',''])
    com=R+'/sistema/comun/'
    for n in('ideas','produccion'):
        x=f'{T}/{n}';shutil.copytree(f'{R}/sistema/{n}',x,ignore=shutil.ignore_patterns('node_modules','salida','__pycache__','bundle','data','GUIA*.md'))
        for f in('marca.py','nucleo.py','calendario.py'): shutil.copy(com+f,x)
        json.dump(MA.para_ideas(M) if n=='ideas' else dict(M),open(x+'/marca.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
        for f in glob.glob(f'{R}/sistema/{n}/**/GUIA*.md',recursive=True):
            if 'node_modules' not in f: texto(f,f"{x}/{os.path.relpath(f,R+'/sistema/'+n)}",d)
        open(x+'/VERSION','w').write(VER+'\n')
    identidad(a.identidad or R+'/marca/identidad.ejemplo',T+'/produccion/public',M)
    sha=[comprimir(T+'/ideas',O+'/paquetes/agente_ideas.zip'),comprimir(T+'/produccion',O+'/paquetes/motor.zip')]
    d=derivados(M,a.paquetes,a.tarea_produccion,sha)
    for c in('publicador','disparador','tareas'):
        for f in glob.glob(f'{R}/{c}/*'): texto(f,f'{O}/{c}/{os.path.basename(f)}',d)
    texto(R+'/SYSTEM_PROMPT.md',O+'/instrucciones_del_proyecto.md',d);shutil.rmtree(T)
    pend=[k for k in MA.PRODUCIR+MA.PUBLICAR if not M.get(k)]+(['subir los 2 paquetes a Drive y repetir con --paquetes'] if not all(a.paquetes) else [])+([] if a.tarea_produccion else ['crear la tarea Producción y repetir con --tarea-produccion (solo para el Disparador)'])
    if M.get('redes') and MA.llano(M['redes']).strip()!='instagram': pend.append('el publicador solo envía a Instagram: las otras redes quedan por fuera')
    if not a.identidad: pend.append('identidad de relleno: cambiarla por la real antes de publicar')
    r=dict(marca=M['marca_nombre'],version=VER,sha_ideas=sha[0],sha_produccion=sha[1],pendiente=pend);json.dump(r,open(O+'/resumen.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('Listo:',O);print('Ideas     ',sha[0]);print('Producción',sha[1]);[print('PENDIENTE',p) for p in pend]
if __name__=='__main__':
    try: main()
    except Alto as z: print('ALTO:',z);sys.exit(2)
