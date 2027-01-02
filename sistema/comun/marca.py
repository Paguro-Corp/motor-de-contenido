#!/usr/bin/env python3
"""Variables de la marca. Es el único lugar del código que sabe para quién trabaja el sistema.
Los valores viven en la pestaña «Variables» de la Base de ideas; marca.json es la copia que usa cada corrida.
 marca.py actualizar RESPUESTA   lee la respuesta guardada de get_values de Variables!A1:G80 y reescribe marca.json
 marca.py comprobar [completo]   dice qué falta. «completo» exige también lo necesario para producir y publicar
 marca.py ver                    muestra los valores en uso
"""
import json,os,re,sys,unicodedata
AQUI=os.path.dirname(os.path.abspath(__file__));RUTA=os.environ.get('MARCA_JSON') or os.path.join(AQUI,'marca.json')
IDEAS=['marca_nombre','marca_prefijo','marca_descripcion','marca_oferta','marca_zona','aprobador','icp_1','objetivo','investigacion_temas','cta','ideas_cantidad','tono','prohibido','red_hora','id_base','id_calendario']
# Con valor por defecto: una hoja de la 1.0 que no las tiene sigue funcionando igual.
DEFECTO={'idioma':'es','duracion_min':'26','duracion_max':'62','ciclo_dias':'14','ventana_noticia':'30','reserva_max':'5','puntaje_minimo':'65'}
NUMEROS=['duracion_min','duracion_max','ciclo_dias','ventana_noticia','reserva_max','puntaje_minimo']
PRODUCIR=['color_oscuro','color_principal','color_acento','color_acento_2','color_acento_3','fuente_titulos','fuente_textos','visual_imagenes','id_carpeta_produccion','id_carpeta_publicaciones','red_cuenta']
PUBLICAR=['ig_id','meta_app_id','imagen_prueba']
VACIO={'','por definir','pendiente'}
# Datos que cambian qué cuenta publica, quién aprueba o dónde se escribe: no se aceptan a mitad de camino sin reconstruir los paquetes.
FIJAS=['marca_nombre','marca_prefijo','aprobador','red_cuenta','id_base','id_calendario']
class Falta(Exception): pass
def llano(s): return ''.join(c for c in unicodedata.normalize('NFD',str(s).lower()) if unicodedata.category(c)!='Mn')
def clave(n): return re.sub(r'[^a-z0-9]+','_',llano(n)).strip('_')
def leer_tabla(v):
    """Convierte la tabla de la hoja en {clave: valor}. Se guía por los encabezados «Clave» y «Valor»."""
    h=[llano(c).strip() for c in v[0]] if v else []
    if 'clave' not in h or not any(c.startswith('valor') for c in h): raise Falta('La pestaña Variables debe tener las columnas Clave y Valor')
    k=h.index('clave');j=next(i for i,c in enumerate(h) if c.startswith('valor'));d={}
    for f in v[1:]:
        n=f[k].strip() if len(f)>k else ''
        if not n: continue
        if n in d: raise Falta(f'La clave {n} está repetida en Variables')
        x=f[j].strip() if len(f)>j else '';d[n]='' if llano(x) in VACIO else x
    return d
def errores(d,completo=False):
    mal=[f'falta {k}' for k in IDEAS+(PRODUCIR+PUBLICAR if completo else []) if not d.get(k)]
    if completo: mal+=[f'falta {k}_voz' for k in('personaje_1','personaje_2','personaje_cliente') if d.get(k) and not d.get(k+'_voz')]+([] if d.get('personaje_1') or d.get('voz_narrador') else ['falta personaje_1, o voz_narrador si la marca no usa personajes'])
    mal+=[f'{k} va en número' for k in NUMEROS if d.get(k) and not str(d[k]).isdigit()]
    if str(d.get('duracion_min','')).isdigit() and str(d.get('duracion_max','')).isdigit() and int(d['duracion_min'])>=int(d['duracion_max']): mal.append('duracion_min debe ser menor que duracion_max')
    if d.get('idioma') and not re.fullmatch(r'[a-z]{2}(-[A-Z]{2})?',d['idioma']): mal.append('idioma va como es, es-CO o en')
    if completo: mal+=[f'{k} todavía tiene el valor de relleno' for k,v in d.items() if re.match(r'(ID_DE|VOZ_DE_EJEMPLO|ID_DEL)',str(v)) or (k,v) in(('marca_nombre','Marca Demo'),('aprobador','Nombre Apellido'),('red_cuenta','@marca.demo'),('ig_id','10000000000000001'),('meta_app_id','2000000000000002'))]
    if d.get('marca_prefijo') and not re.fullmatch(r'[A-Z]{2,5}',d['marca_prefijo']): mal.append('marca_prefijo son de 2 a 5 letras mayúsculas, sin tildes')
    if d.get('marca_prefijo') in('TEST','IDEA','PROD','DEC','INV'): mal.append(f"marca_prefijo no puede ser {d['marca_prefijo']}: el sistema ya lo usa")
    if d.get('red_hora') and not re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d',d['red_hora']): mal.append('red_hora va como 12:00, en formato de 24 horas')
    if d.get('red_cuenta') and not re.fullmatch(r'@[\w.]+',d['red_cuenta']): mal.append('red_cuenta empieza por @')
    mal+=[f'{k} va como #1A2B3C' for k in d if k.startswith('color_') and d[k] and not re.fullmatch(r'#[0-9A-Fa-f]{6}',d[k])]
    mal+=[f'{k} parece una clave secreta: quitarla de la hoja' for k,v in d.items() if re.search(r'\b(EAA[A-Za-z0-9]{20,}|sk[-_][\w-]{16,}|sb_secret_\w+|gh[pousr]_\w{20,}|AIza[\w-]{20,})',str(v))]
    if d.get('personaje_1') and clave(d['personaje_1'])==clave(d.get('personaje_2','')): mal.append('los dos personajes se llaman igual')
    return mal
def cargar():
    if not os.path.isfile(RUTA): raise Falta('No hay marca.json. Ejecutar: marca.py actualizar RESPUESTA_DE_VARIABLES')
    return json.load(open(RUTA,encoding='utf-8'))
class Marca(dict):
    @property
    def personajes(s): return [s[k] for k in('personaje_1','personaje_2') if s.get(k)]
    @property
    def cliente(s): return s.get('personaje_cliente') or 'Cliente'
    @property
    def voces(s): return {**({} if s.personajes else {'narrador':s.get('voz_narrador','')}),**{clave(s[k]):s.get(k+'_voz','') for k in('personaje_1','personaje_2','personaje_cliente') if s.get(k)}}
    @property
    def sin_personajes(s): return not s.personajes
    def num(s,k): return int(s.get(k) or DEFECTO[k])
    @property
    def idioma(s): return s.get('idioma') or DEFECTO['idioma']
    @property
    def prohibidas(s): return [w.strip().lower() for w in s.get('palabras_prohibidas','').split(',') if w.strip()]
    @property
    def red(s): return 'Instagram'      # el publicador solo sabe enviar a Instagram
M=Marca(cargar()) if os.path.isfile(RUTA) else Marca()
NO_DE_IDEAS=re.compile(r'(color|fuente|visual|personaje|personajes|identidad|ig|meta|imagen|logo|voz|duracion)_')   # el paquete de ideas no conoce cómo se produce (DEC-004)
def para_ideas(d): return {**{k:v for k,v in d.items() if not NO_DE_IDEAS.match(k)},'alcance':'ideas'}
def actualizar(r):
    j=json.load(open(r,encoding='utf-8'))
    if isinstance(j,list): j=json.loads(j[0]['text'])
    d=leer_tabla(j.get('values') or j.get('content',{}).get('values') or []);mal=errores(d)
    if mal: raise Falta('Variables con problemas:\n- '+'\n- '.join(mal))
    if os.path.isfile(RUTA):
        a=cargar();d=para_ideas(d) if a.get('alcance')=='ideas' else d;c=[k for k in FIJAS if a.get(k)!=d.get(k) and (a.get(k) or (d.get(k) and a.get('alcance')!='ideas'))]   # poner por primera vez la cuenta también exige reconstruir el motor
        if c: raise Falta(f"Cambió {', '.join(c)}. Eso decide quién aprueba, qué cuenta publica o dónde se escribe: reconstruir los paquetes con herramientas/construir.py y actualizar las tareas")
    json.dump(d,open(RUTA,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print(f"Variables de {d['marca_nombre']} al día: {sum(bool(v) for v in d.values())} con valor.")
if __name__=='__main__':
    a=sys.argv[1:]
    try:
        if not a: print(__doc__)
        elif a[0]=='actualizar': actualizar(a[1])
        elif a[0]=='ver': print(json.dumps(cargar(),ensure_ascii=False,indent=1))
        elif a[0]=='comprobar':
            m=errores(cargar(),a[1:]==['completo'])
            if m: raise Falta('\n- '.join(['Faltan datos:']+m))
            print('Variables completas.')
        else: print(__doc__)
    except (Falta,FileNotFoundError) as z: print('ALTO:',z);sys.exit(2)
