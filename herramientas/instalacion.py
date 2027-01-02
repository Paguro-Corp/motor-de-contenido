#!/usr/bin/env python3
"""Instalar una marca en 10 pasos, comprobar cada uno y no gastar nada en el camino. No se conecta a nada: lee archivos y dice qué escribir.
 instalacion.py partidas                                  los puntos de partida: dar a conocer, enseñar, hacer comunidad, vender
 instalacion.py llenar CONTEXTO.json CARPETA              valida el contexto de la marca y deja marca.json y las dos hojas ya llenas, listas para subir a Drive
 instalacion.py ids CARPETA clave=ID ...                  anota en marca.json los ID de las hojas y carpetas ya creadas, y dice en qué celdas van
 instalacion.py revisar CARPETA [--identidad CARPETA]     en qué paso va, qué falta y qué sigue. CARPETA trae marca.json, las hojas guardadas (hojas/) y, si existen, instalacion.json y conexiones.json
CONTEXTO.json: {"punto_de_partida":"Vender","variables":{...},"publico":[{"Nombre corto":"…","Dolores":"…"}],"cta":{"guardar":true,"escribir":"https://…"},"parametros":{...},"territorios":[...],"servicios":[...],"objetivos":{"Nombre propio":"Ventas"},"estilos":{"Vox":"Pausado"}}
Hay ejemplos completos en pruebas/marcas/. conexiones.json: {"Google Drive":"OK","Google Sheets":"OK","ElevenLabs":"Falta",...}
"""
import glob,json,os,re,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/sistema/comun',R+'/herramientas']
import marca as MA
import versiones as V
class Alto(Exception): pass
PASOS=['Contexto de la empresa','Cliente ideal y oferta','Estrategia de contenido','Parámetros editoriales','Identidad visual','Estilos','Herramientas','Primeras ideas','Aprobación','Producción y publicación']
CONTEXTO=['marca_nombre','marca_prefijo','marca_descripcion','marca_zona','aprobador'];OFERTA=['marca_oferta','icp_1'];ESTRATEGIA=['objetivo','investigacion_temas','cta','ideas_cantidad'];VOZ=['tono','prohibido']
VISUAL=['color_oscuro','color_principal','color_acento','color_acento_2','color_acento_3','fuente_titulos','fuente_textos','visual_imagenes']
GENERALES=('marca_zona','ideas_cantidad','cta','fuente_titulos','fuente_textos')   # valores que otra marca puede repetir
PUBLICO_MINIMO=['Nombre corto','Situación','Dolores','Deseos']
def leer(f): return json.load(open(f,encoding='utf-8'))
def guardar(f,o): os.makedirs(os.path.dirname(os.path.abspath(f)),exist_ok=True);open(f,'w',encoding='utf-8').write(json.dumps(o,ensure_ascii=False,indent=1)+'\n')
def partidas(): return {k:v for k,v in leer(R+'/marca/puntos_de_partida.json').items() if isinstance(v,dict)}
def ejemplo(): return leer(R+'/marca/marca.ejemplo.json')
def modulos(): return {m['nombre']:m for m in map(leer,sorted(glob.glob(R+'/sistema/produccion/modulos/*/modulo.json')))}
def contraste(a,b='#FFFFFF'):
    def l(h):
        v=[int(h[i:i+2],16)/255 for i in(1,3,5)];v=[x/12.92 if x<=.03928 else((x+.055)/1.055)**2.4 for x in v];return .2126*v[0]+.7152*v[1]+.0722*v[2]
    x,y=sorted((l(a),l(b)),reverse=True);return (x+.05)/(y+.05)
# ---- llenar
def llenar(f,d):
    c=leer(f);mal=[];P=partidas();E=ejemplo();v=c.get('variables',{})
    p=P.get(c.get('punto_de_partida','Dar a conocer'))
    if not p: raise Alto('Punto de partida desconocido. Hay: '+', '.join(P))
    m={k:str(v.get(k,MA.DEFECTO.get(k,''))).strip() for k in E}
    m['redes']=m['redes'] or 'Instagram'
    mal+=[f'variables: no existe «{k}»' for k in v if k not in E]
    mal+=[e for e in MA.errores({**m,'id_base':m['id_base'] or 'x','id_calendario':m['id_calendario'] or 'x'})]
    B,K=V.plantilla('base'),V.plantilla('calendario');W=[]
    w=lambda l,t,g,x:W.append(dict(libro=l,range=f"'{t}'!{g}",values=x))
    i=[k[2] for k in B['Variables'][1:] if k[2]];w('base','Variables',f'D2:D{len(i)+1}',[[m[k]] for k in i])
    # público
    pu=c.get('publico') or [];filas=[x[0] for x in B['Público'][1:] if x[0]]
    if not 1<=len(pu)<=3: mal.append('publico: van de 1 a 3 perfiles')
    for n,x in enumerate(pu,1):
        mal+=[f'publico {n}: no existe «{k}»' for k in x if k not in filas]+[f'publico {n}: falta «{k}»' for k in PUBLICO_MINIMO if not str(x.get(k,'')).strip()]
    w('base','Público',f'B2:D{len(filas)+1}',[[str((pu[n] if n<len(pu) else {}).get(k,'')) for n in range(3)] for k in filas])
    # acciones
    act={x[0]:x for x in B['CTA'][1:] if x[0]};pide=c.get('cta');par={**p['parametros'],**c.get('parametros',{})};avisos=[]
    if pide is None: pide={k:True for k in p['cta'] if not act[k][4]};avisos+=[f'«{k}» quedó apagada: falta {act[k][4]}' for k in p['cta'] if act[k][4]]
    mal+=[f'cta: no existe «{k}». Hay: {", ".join(act)}' for k in pide if k not in act]
    for k,x in pide.items():
        if k in act and x and act[k][4] and not isinstance(x,str): mal.append(f'cta «{k}»: necesita {act[k][4]}. Escribirlo en lugar de true')
        if k in act and x and par.get('Intención comercial',4)<int(act[k][3]): mal.append(f'cta «{k}»: pide intención comercial {act[k][3]} o más, y está en {par["Intención comercial"]}')
    if not any(pide.values()): mal.append('cta: dejar activa al menos una acción')
    w('base','CTA',f'F2:G{len(act)+1}',[[pide[k] if isinstance(pide.get(k),str) else '','Sí' if pide.get(k) else 'No'] for k in act])
    # parámetros
    ini=next(n for n,x in enumerate(B['Parámetros']) if x[0]=='Parámetro');noms=[x[0] for x in B['Parámetros'][ini+1:ini+9]]
    mal+=[f'parametros: no existe «{k}»' for k in par if k not in noms]+[f'parametros «{k}»: va de 1 a 10' for k,x in par.items() if not(isinstance(x,int) and 1<=x<=10)]
    w('base','Parámetros',f'B{ini+2}:C{ini+9}',[[par.get(k,5),'Instalación'] for k in noms])
    # listas: objetivos, temas, perfiles y servicios
    T=[x for x in B['Listas'][1:] if x[0]];ob={x[0]:x[4] for x in T};gr=set(ob.values());pr=c.get('objetivos') or {}
    mal+=[f'objetivos «{k}»: se puntúa como {", ".join(sorted(gr))}' for k,x in pr.items() if x not in gr]
    ob={**pr,**{k:x for k,x in ob.items() if k not in pr}} if pr else ob
    te=c.get('territorios') or [x[1] for x in T if x[1]];pf=[str(x.get('Nombre corto','')) for x in pu]+['Todos'];se=c.get('servicios') or ['Oferta principal'];n=max(len(ob),len(te),len(pf),len(se),len(T));ks=list(ob);q=lambda L,a:L[a] if a<len(L) else ''
    w('base','Listas',f'A2:E{n+1}',[[q(ks,a),q(te,a),q(pf,a),q(se,a),ob.get(q(ks,a),'')] for a in range(n)])
    # estilos
    mo=modulos();es=[x for x in B['Estilos'][1:] if x[0]];uso=c.get('estilos') or {};sin=not m['personaje_1']
    mal+=[f'estilos: no existe «{k}». Hay: {", ".join(mo)}' for k in uso if k not in mo]+[f'estilos «{k}»: va Habitual, Experimento o Pausado' for k,x in uso.items() if x not in('Habitual','Experimento','Pausado')]
    fin={x[0]:uso.get(x[0],'Pausado' if sin and mo.get(x[0],{}).get('personaje')=='obligatorio' else x[1]) for x in es}
    mal+=[f'estilos «{k}»: necesita personajes y la marca no tiene' for k,x in fin.items() if x!='Pausado' and sin and mo[k]['personaje']=='obligatorio']
    if all(x=='Pausado' for x in fin.values()): avisos.append('Ningún estilo quedó activo. Las ideas funcionan igual; para producir hará falta sumar un estilo: docs/NUEVO_ESTILO.md')
    w('base','Estilos',f'B2:B{len(es)+1}',[[fin[x[0]]] for x in es])
    # calendario
    ep=K['Estado del proyecto'];fila=lambda t:next(n for n,x in enumerate(ep,1) if x[1]==t)
    w('calendario','Estado del proyecto',f"C{fila('Próximo Content ID')}",[[m['marca_prefijo']+'-0001']])
    if m['red_cuenta']: w('calendario','Listas','E2',[[m['red_cuenta']]])
    else: avisos.append('Sin cuenta de Instagram: se pueden crear y aprobar ideas, y producir o publicar queda para después')
    for k in('color_principal','color_acento'):
        if re.fullmatch(r'#[0-9A-Fa-f]{6}',m[k]) and contraste(m[k])<3: avisos.append(f'{k}: el texto blanco casi no se lee encima ({contraste(m[k]):.1f}). Usar un tono más oscuro')
    igual=[k for k in CONTEXTO+OFERTA+ESTRATEGIA if m[k] and m[k]==E[k] and k not in GENERALES]
    if igual: mal.append('todavía tienen el texto de la Marca Demo: '+', '.join(igual))
    if mal: raise Alto('El contexto tiene problemas:\n- '+'\n- '.join(dict.fromkeys(mal)))
    guardar(d+'/marca.json',m);guardar(d+'/escribir.json',W);hojas_llenas(W,d)
    return dict(marca=m['marca_nombre'],punto_de_partida=c.get('punto_de_partida','Dar a conocer'),deja=[d+'/'+x for x in('marca.json','Base_de_ideas.xlsx','Calendario_Editorial.xlsx','escribir.json')],acciones_activas=[k for k in act if pide.get(k)],estilos=fin,avisos=avisos,sigue='Subir los dos .xlsx con conversión a Google Sheets y seguir con instalacion.py ids. Si las hojas ya existen, no subir otras: escribir escribir.json, pestaña por pestaña, y releer')
def hojas_llenas(W,d):
    import openpyxl
    L={l:openpyxl.load_workbook(f'{R}/plantillas/{n}.xlsx') for l,n in(('base','Base_de_ideas'),('calendario','Calendario_Editorial'))}
    for e in W:
        t,g=e['range'].split('!');q=re.match(r'([A-Z]+)(\d+)',g);c0,f0=V.columna(q[1]),int(q[2])
        for a,f in enumerate(e['values']):
            for b,x in enumerate(f): L[e['libro']][t.strip("'")].cell(f0+a,c0+b).value=x if x!='' else None
    L['base'].save(d+'/Base_de_ideas.xlsx');L['calendario'].save(d+'/Calendario_Editorial.xlsx')
IDS=['id_base','id_calendario','id_carpeta_principal','id_carpeta_produccion','id_carpeta_publicaciones']
def ids(d,pares):
    m=leer(d+'/marca.json');v=dict(x.split('=',1) for x in pares);mal=[k for k in v if k not in IDS] or [k for k,x in v.items() if not re.fullmatch(r'[\w-]{15,}',x)]
    if mal: raise Alto('Revisar: '+', '.join(mal)+'. Van '+', '.join(IDS)+', con el código largo del enlace')
    m.update(v);guardar(d+'/marca.json',m);fi=[x[2] for x in V.plantilla('base')['Variables']]
    return dict(escribir_en_la_base=[dict(range=f"'Variables'!D{fi.index(k)+1}",values=[[x]]) for k,x in v.items()],faltan=[k for k in IDS if not m.get(k)])
# ---- revisar
def por_subir(d):
    """Antes de crear las hojas en Google, se revisan las que dejó llenar."""
    import openpyxl
    r={'base':{},'calendario':{}}
    for l,n in(('base','Base_de_ideas'),('calendario','Calendario_Editorial')):
        if os.path.exists(f'{d}/{n}.xlsx'): r[l]={t.title:[['' if c is None else str(c) for c in f] for f in t.iter_rows(values_only=True)] for t in openpyxl.load_workbook(f'{d}/{n}.xlsx')}
    return r
def revisar(d,ide=''):
    m=leer(d+'/marca.json') if os.path.exists(d+'/marca.json') else {};E=ejemplo();G=sorted(glob.glob(d+'/hojas/*.json'));H=V.hojas(G) if G else por_subir(d);b,k=H['base'],H['calendario'];cx=leer(d+'/conexiones.json') if os.path.exists(d+'/conexiones.json') else {};r=[]
    T=lambda t,l=b:[dict(zip(l[t][0],f+['']*(len(l[t][0])-len(f)))) for f in l[t][1:] if any(f)] if l.get(t) else []
    if b.get('Variables'):
        try: m={**m,**MA.leer_tabla(b['Variables'])}
        except MA.Falta as z: raise Alto(str(z))
    vac=lambda ks:[f'falta {x}' for x in ks if not m.get(x)]+[f'{x} tiene el texto de la Marca Demo' for x in ks if m.get(x) and m[x]==E.get(x) and x not in GENERALES]
    def paso(n,mal,opc=(),no=''): r.append(dict(paso=n,nombre=PASOS[n-1],estado='Listo' if not mal else no or 'Falta',falta=mal,**({'para_despues':list(opc)} if opc else {})))
    paso(1,vac(CONTEXTO)+[e for e in MA.errores({**E,**{x:y for x,y in m.items() if y}}) if 'marca_prefijo' in e or 'idioma' in e or 'secreta' in e])
    pu=b.get('Público') or [];g={f[0]:f[1] if len(f)>1 else '' for f in pu[1:] if f};dem={f[0]:f[1] for f in V.plantilla('base')['Público'][1:] if f[0]}
    paso(2,vac(OFERTA)+([f'Público, perfil 1: falta «{x}»' for x in PUBLICO_MINIMO if not g.get(x)]+(['Público todavía describe al cliente de la Marca Demo'] if g.get('Dolores')==dem['Dolores'] else []) if pu else ['leer la pestaña Público']))
    ac=[f for f in T('CTA') if f['Activo']=='Sí'];li=[f for f in T('Listas') if f['Objetivo de campaña']]
    paso(3,vac(ESTRATEGIA)+([] if ac else ['activar al menos una acción en CTA'])+[f"CTA «{f['Acción']}»: falta {f['Necesita']}" for f in ac if f['Necesita'] and not f['Dato']]+[f"Listas: decir cómo se puntúa «{f['Objetivo de campaña']}»" for f in li if not f.get('Se puntúa como')])
    ni=[f for f in b.get('Parámetros') or [] if len(f)>1 and f[0] in {x[0] for x in V.plantilla('base')['Parámetros'][7:16]} and f[0] not in('Parámetro','')];pj=T('Puntaje');ob=list((b.get('Puntaje') or [[]])[0][7:])
    paso(4,vac(VOZ)+([] if len(ni)==8 else ['leer o completar los 8 parámetros'])+[f'{f[0]} va de 1 a 10' for f in ni if not(str(f[1]).isdigit() and 1<=int(f[1])<=10)]+[f'Puntaje: {o} suma {s:g} y debe sumar 100' for o in ob if o and abs((s:=sum(float(str(f[o] or 0).replace(',','.')) for f in pj))-100)>.01])
    ma=MA.Marca(m);idf=[] if ide else ['revisar con --identidad CARPETA: logo, logo_dark'+(' y los gestos de cada personaje' if ma.personajes else '')]
    if ide:
        idf+=[f'falta {n} en la identidad' for n in('logo','logo_dark') if not any(os.path.exists(f'{ide}/{n}.{x}') for x in('webp','png'))]
        idf+=[f'falta stickers/{MA.clave(x)}_neutral' for x in ma.personajes+([m['personaje_cliente']] if m.get('personaje_cliente') else []) if not glob.glob(f'{ide}/stickers/{MA.clave(x)}_neutral.*')]
    cl=[f'{x}: el texto blanco casi no se lee encima ({contraste(m[x]):.1f})' for x in('color_principal','color_acento') if re.fullmatch(r'#[0-9A-Fa-f]{6}',m.get(x,'')) and contraste(m[x])<3]
    paso(5,vac(VISUAL)+idf+[f'{x} va como #1A2B3C' for x in VISUAL[:5] if m.get(x) and not re.fullmatch(r'#[0-9A-Fa-f]{6}',m[x])],cl)
    mo=modulos();on=[f for f in T('Estilos') if f['Uso']!='Pausado']
    paso(6,[f"«{f['Estilo']}» no está en el motor" for f in on if f['Estilo'] not in mo]+[f"«{f['Estilo']}» necesita personajes" for f in on if f['Estilo'] in mo and mo[f['Estilo']]['personaje']=='obligatorio' and not ma.personajes]+([] if b.get('Estilos') else ['leer la pestaña Estilos']),[] if on or not b.get('Estilos') else ['ningún estilo activo: se puede idear, no producir'])
    ep={f[1]:(f[2] if len(f)>2 else '') for f in k.get('Estado del proyecto') or [] if len(f)>1};ins=leer(d+'/instalacion.json') if os.path.exists(d+'/instalacion.json') else {}
    paso(7,[f'conectar {x}' for x in('Google Drive','Google Sheets') if cx.get(x)!='OK']+[f'falta {x} en Variables' for x in('id_base','id_calendario') if not m.get(x) or m[x]==E[x]]+([] if ins else ['subir los paquetes y crear instalacion.json'])+([] if ep.get('Ideas diarias','Sin crear')!='Sin crear' else ['crear la tarea Ideas diarias']),[f'conectar {x} antes de producir' for x in('ElevenLabs','Magnific') if cx.get(x)!='OK'])
    ids=[f for f in T('Ideas') if f['ID'].startswith('IDEA-')];paso(8,[] if ids else ['correr Ideas diarias una vez'],[f'{s} ideas entraron sin evaluador' for s in [sum(not f.get('Recomendación') for f in ids)] if s])
    co=[f for f in ids if 'APROB' in f.get('Estado','') or 'RECHAZ' in f.get('Estado','')];paso(9,[] if co else ['que quien aprueba ponga 🟢 o 🔴 en al menos una idea. Claude no puede hacerlo'])
    pz={f['Concepto']:f['Valor'] for f in T('Presupuesto') if f.get('Concepto')};top=[x for x in('ElevenLabs por video','ElevenLabs por mes','Magnific por video','Magnific por mes') if not pz.get(x)];enc=pz.get('Producción','Bloqueada')!='Bloqueada';pub=ep.get('Publicación automática')=='ENCENDIDA'
    fp=MA.errores(m,True) if m else ['marca.json'];x10=[f'poner el tope «{x}»' for x in top]+fp
    if enc or pub: paso(10,x10,no='ALTO: está encendido sin terminar')
    else: paso(10,['encender Producción y publicación cuando la marca quiera']+x10,no='Apagado a propósito')
    hasta=next((x['paso'] for x in r if x['estado']!='Listo'),11);ok=hasta>=10
    return dict(marca=m.get('marca_nombre',''),version=ins.get('actual','sin anotar'),paso_actual=f'{min(hasta-1,10)} de 10',sirve_para_idear=all(x['estado']=='Listo' for x in r if x['paso'] in(1,2,3,4,7)),instalacion_validada_sin_gastar=ok,sigue='Instalación completa' if hasta>10 else f"Paso {hasta}, {PASOS[hasta-1]}: {r[hasta-1]['falta'][0]}",pasos=r)
def main(a):
    if not a: return print(__doc__)
    if a[0]=='partidas': o={k:dict(para=v['para'],acciones=v['cta'],parametros=v['parametros']) for k,v in partidas().items()}
    elif a[0]=='llenar': o=llenar(a[1],a[2])
    elif a[0]=='ids': o=ids(a[1],a[2:])
    elif a[0]=='revisar': o=revisar(a[1],a[a.index('--identidad')+1] if '--identidad' in a else '')
    else: raise Alto('Orden desconocida: '+a[0])
    print(json.dumps(o,ensure_ascii=False,indent=1))
if __name__=='__main__':
    try: main(sys.argv[1:])
    except (Alto,V.Alto,MA.Falta,FileNotFoundError) as z: print('ALTO:',z);sys.exit(2)
