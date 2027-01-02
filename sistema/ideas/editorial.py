"""Criterio editorial. Dos clases de reglas, separadas a propósito:
 OBLIGATORIAS  se pueden comprobar y protegen a la marca: la idea se devuelve.
 CREATIVAS     orientan: salen como avisos y la idea entra igual. Nunca se descarta una buena idea por un aviso.
Las categorías (actualidad, estacional, evergreen; educativo, comercial, entretenimiento, situación cotidiana) sirven para abrir posibilidades, no para limitarlas."""
import re
from datetime import date,timedelta
from nucleo import CTA as C
from marca import M
LL=C.llano
ENFOQUES=['Educativo','Comercial','Entretenimiento','Situación cotidiana','Inspiración','Prueba o caso']
TERMINOS_IA=re.compile(r'\b(ia|inteligencia artificial|chat ?gpt|gemini|claude|copilot|midjourney|prompts?|chatbots?|modelos? de lenguaje)\b')
# Solo frena instrucciones de producción, no palabras: una tienda puede hablar de cámaras, personajes o animación.
COMO_SE_VE=re.compile(r'\b(hacerl[oa]|contarl[oa]|mostrarl[oa]|grabarl[oa]|producirl[oa]|presentarl[oa]|animarl[oa]|que lo presente|presentad[oa] por)\b.{0,40}\b(personajes?|animad[oa]s?|animacion|stickers?|dibujos?|toma|plano|camara lenta|3d|voz en off|recortes)\b|\b(estilo|formato) (visual|audiovisual|animado|de video)\s*:|\b(primera|segunda|ultima) (toma|escena)\s*:')
ABSOLUTAS=re.compile(r'\bgarantiza\w*|\b100 ?%|sin esfuerzo|\bnunca falla|\bsiempre funciona|\bcura\b|el mejor del (mundo|pais|mercado)')
TEXTOS=['Hook principal','Hook alterno 1','Hook alterno 2','Idea general','Contexto','Desarrollo','Solución','CTA','Caption']
def num(k,d):
    v=str(M.get(k,'')).strip();return int(v) if v.isdigit() else d
def trozos(k): return [LL(z).strip() for z in str(M.get(k,'')).split(',') if z.strip()]
def fecha(s):
    m=re.search(r'(\d{4})-(\d\d)(?:-(\d\d))?',str(s))
    try: return date(int(m[1]),int(m[2]),int(m[3] or 1)) if m else None
    except ValueError: return None
def tiene(t,p): return re.search(r'(?<!\w)'+re.escape(p)+r'(?!\w)',t)
class Hoja:
    """Lo que la marca configuró. Cada pestaña es opcional: si falta, esa comprobación no se hace y se avisa."""
    def __init__(s,x,tabla):
        t=lambda n:tabla(x,n) if x.get(n) else [];s.faltan=[n for n in('Público','CTA','Puntaje','Investigación','Listas','Parámetros') if not x.get(n)]
        s.inv={f['ID']:f for f in t('Investigación')};s.hay_inv=bool(x.get('Investigación'));s.cta=C.catalogo(t('CTA'));s.hay_cta=bool(x.get('CTA'))
        li=t('Listas');s.objetivos={f['Objetivo de campaña']:f.get('Se puntúa como','') for f in li if f.get('Objetivo de campaña')};s.territorios=[f['Territorio'] for f in li if f.get('Territorio')]
        s.perfiles=[f['Perfil del ICP'] for f in li if f.get('Perfil del ICP')];pu=x.get('Público') or [];s.no_entiende=[];s.dolores=''
        s.perfiles+=[c for i,c in enumerate((pu or [[]])[0][1:4],1) if any(len(f)>i and f[i] for f in pu[1:])]      # «Perfil 1» también vale
        for f in pu[1:]:
            if not f: continue
            if LL(f[0])=='nombre corto': s.perfiles+=[c for c in f[1:4] if c]
            if LL(f[0]).startswith('palabras que no'): s.no_entiende=[LL(w).strip() for c in f[1:4] for w in str(c).split(',') if w.strip()]
            if LL(f[0]) in('dolores','deseos'): s.dolores+=' '+LL(' '.join(map(str,f[1:4])))
        s.par={LL(f[0]):int(f[1]) for f in x.get('Parámetros') or [] if len(f)>1 and str(f[1]).isdigit()}
        v=x.get('Puntaje') or [];s.criterios=[];s.pesos={}
        if v:
            h=v[0];i=h.index('9 a 10')+1
            for f in v[1:]:
                f=list(f)+['']*(len(h)-len(f))
                if f[1]: s.criterios.append(f[1]);[s.pesos.setdefault(h[j],{}).__setitem__(f[1],float(str(f[j] or 0).replace(',','.'))) for j in range(i,len(h)) if h[j]]
            s.pesos={k:p for k,p in s.pesos.items() if sum(p.values())};s.mal=[f'{k} suma {sum(p.values()):g}' for k,p in s.pesos.items() if abs(sum(p.values())-100)>.01]
    def nivel(s,n,d=5): return next((v for k,v in s.par.items() if n in k),d)
    def proporcion(s,n,d=5): v=s.nivel(n,d);return 0 if v<=1 else v*10
def origen(i,h,hoy):
    """Lo decide la fecha del hallazgo, no lo que diga quien propone."""
    if fecha(i.get('Temporada')): return 'Estacional'
    d=max((z for z in(fecha(h.inv[k].get('Fecha del dato')) for k in re.findall(r'INV-\d{8}-\d\d',str(i.get('ID investigación',''))) if k in h.inv) if z),default=None)
    return 'Actualidad' if d and 0<=(hoy-d).days<=num('ventana_noticia',30) else 'Evergreen'
def papel_ia(i):
    if TERMINOS_IA.search(LL(i.get('Hook principal','')+' '+i.get('Idea general',''))): return 'Tema'
    return 'Apoyo' if TERMINOS_IA.search(LL(' '.join(str(i.get(c,'')) for c in TEXTOS))) else 'Ninguno'
def puntuar(i,h):
    """Total de 0 a 100 con los pesos del objetivo. La nota 8 o más exige una frase literal de la idea que la demuestre; sin ella cuenta como 7."""
    o=h.objetivos.get(i.get('Objetivo de campaña',''),'') or i.get('Objetivo de campaña','');p=h.pesos.get(o)
    if not p: raise ValueError(f'«{i.get("Objetivo de campaña","")}» no tiene pesos: decir en Listas, columna «Se puntúa como», cuál de {", ".join(h.pesos)}')
    n=i.get('Notas') or {};e=i.get('Evidencia') or {};cuerpo=LL(' '.join(str(i.get(c,'')) for c in TEXTOS+['Dato clave','Fuente']));bajadas=[];t=0
    for k,w in p.items():
        if not w: continue
        v=n.get(k)
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not 0<=v<=10: raise ValueError(f'falta la nota de «{k}», de 0 a 10')
        q=LL(e.get(k,'')).strip()
        if v>=8 and (len(q)<8 or q not in cuerpo): bajadas.append(k);v=7
        t+=v*w/10
    return round(t),o,bajadas
VEREDICTOS=['Hacerla','Corregir','Descartar']
def recomendar(i,t,minimo):
    """Une el veredicto del evaluador con el puntaje. Devuelve (recomendación, motivo). Nunca aprueba: le sirve a quien decide.
    El veredicto manda sobre el número, porque es una lectura completa de la idea; si se contradicen, se dice y decide la persona."""
    v=i.get('Veredicto','');c=i.get('Confianza','Media');x=lambda *k:' '.join(str(i.get(q,'')).strip().rstrip('.')+'.' for q in k if str(i.get(q,'')).strip())
    if v not in VEREDICTOS: return 'Sin evaluar','Falta pasarla por el evaluador.'
    if v=='Hacerla' and t<minimo-15: return 'Revisar con calma',f'El evaluador la haría, pero sus notas son bajas ({t}). '+x('Motivo','Debilidad')
    if v=='Hacerla' and c=='Baja': return 'Revisar con calma','El evaluador la haría, pero no está seguro. '+x('Motivo','Debilidad')
    if v=='Hacerla': return 'Hacerla',x('Motivo')+(' Ojo: '+x('Debilidad') if i.get('Debilidad') else '')
    if v=='Corregir': return 'Corregir antes',x('Debilidad')+(' Cambio: '+x('Arreglo') if i.get('Arreglo') else '')
    if t>=minimo: return 'Revisar con calma',f'Tiene buenas notas ({t}), pero el evaluador no la haría. '+x('Debilidad')
    return 'No hacerla',x('Debilidad')
ORDEN={'Hacerla':0,'Revisar con calma':1,'Corregir antes':2,'Sin evaluar':3,'No hacerla':4}
def banda(t): return 'Excelente' if t>=80 else 'Buena' if t>=65 else 'Regular' if t>=50 else 'Débil'
def plana(ts):
    """Una evaluación donde casi todo saca lo mismo no ayuda a decidir."""
    ts=sorted(ts)
    if len(ts)<5: return ''
    junta=max(sum(a<=b<=a+6 for b in ts) for a in ts)
    return f'de {ts[0]} a {ts[-1]}, con {junta} de {len(ts)} en un rango de 6 puntos' if ts[-1]-ts[0]<15 or junta/len(ts)>=.7 else ''
def obligatorias(i,h,hoy):
    m=[];t=LL(' '.join(str(i.get(c,'')) for c in TEXTOS));d=fecha(i.get('Fecha de publicación'))
    for w in M.prohibidas:
        if tiene(t,LL(w)): m.append(f'usa «{w}», que está en las palabras prohibidas')
    for w in trozos('temas_excluidos'):
        if tiene(t,w): m.append(f'toca «{w}», que es un tema excluido')
    v=str(i.get('Vigencia','')).strip();z=fecha(v)
    if z and re.search(r'\d{4}-\d\d-\d\d',v) and z<(d or hoy): m.append(f'su vigencia es {v} y saldría después')
    if h.hay_inv and origen(i,h,hoy)=='Actualidad' and not z: m.append('parte de una noticia: necesita Vigencia (AAAA-MM-DD)')
    u=str(i.get('Enlace','')).strip()
    if u and not re.match(r'https?://[\w-]+(\.[\w-]+)+(/|$|\?|#)',u): m.append('el Enlace no es una dirección web')
    for w in trozos('fuentes_vetadas'):
        if u and w in LL(u): m.append(f'cita «{w}», que es una fuente vetada')
    for k in re.findall(r'INV-\d{8}-\d\d',str(i.get('ID investigación',''))):
        if h.hay_inv and k not in h.inv: m.append(f'cita {k}, que no está en Investigación')
    if h.perfiles and i.get('Perfil del ICP') not in h.perfiles+['Todos']: m.append(f'el perfil «{i.get("Perfil del ICP")}» no existe. Hay: {", ".join(dict.fromkeys(h.perfiles))}')
    if h.objetivos and i.get('Objetivo de campaña') not in h.objetivos: m.append(f'el objetivo «{i.get("Objetivo de campaña")}» no está en Listas')
    if h.hay_cta:
        k=C.accion(i);c=h.cta.get(k)
        if not k: m.append('no se entiende qué acción pide el CTA: llenar «Acción del CTA»')
        elif not c or not c['activo']: m.append(f'la acción «{k}» no está activa en la pestaña CTA')
        elif c['necesita'] and not c['dato']: m.append(f'la acción «{k}» necesita {c["necesita"]}: falta el Dato en la pestaña CTA')
        elif h.nivel('intencion comercial',2)<c['minimo']: m.append(f'la acción «{k}» pide intención comercial {c["minimo"]} o más, y está en {h.nivel("intencion comercial",2)}')
    if h.par and h.nivel('protagonismo de la ia',5)<=1 and papel_ia(i)!='Ninguno': m.append('habla de IA y la marca tiene ese protagonismo en 1')
    if COMO_SE_VE.search(t+' '+LL(i.get('Advertencias',''))): m.append('dice cómo producirla. Eso lo decide producción: dejar solo el mensaje')
    return m
def creativas(i,h):
    a=[];lim=8+2*h.nivel('complejidad del lenguaje',4)
    largas=[f for f in re.split(r'[.!?\n]+',f"{i.get('Hook principal','')}. {i.get('Caption','')}") if len(f.split())>lim and 'http' not in f]
    if largas: a.append(f'hay frases de más de {lim} palabras para el lenguaje pedido')
    t=LL(' '.join(str(i.get(c,'')) for c in('Hook principal','Idea general','CTA','Caption')))
    w=[z for z in h.no_entiende if tiene(t,z)]
    if w: a.append('usa palabras que el público no maneja: '+', '.join(w))
    if ABSOLUTAS.search(t): a.append('suena a promesa absoluta: revisar que se pueda sostener')
    if len(C.acciones(i.get('CTA','')))>1: a.append('el CTA pide más de una cosa')
    if i.get('Enfoque') and not any(LL(e) in LL(i['Enfoque']) for e in ENFOQUES): a.append('enfoque nuevo: está bien si aporta')
    f=trozos('fuentes_autorizadas');u=LL(i.get('Enlace',''))
    if f and u and not any(z in u for z in f): a.append('la fuente no está entre las preferidas: confirmar que es primaria o reconocida')
    return a
def mezcla(ideas,h,hoy):
    """Lo que hay y lo que se pidió para el ciclo. Informa; no bloquea ni obliga a rellenar."""
    n=num('ciclo_dias',14);fin=hoy+timedelta(n);en=[i for i in ideas if (z:=fecha(i.get('Fecha de publicación'))) and hoy<z<=fin and 'RECHAZADO' not in str(i.get('Estado','')).upper()]
    c=lambda k,f:(lambda r:[r.__setitem__(v,r.get(v,0)+1) for v in map(f,en)] and r or r)({});o=c('o',lambda i:i.get('Origen') or origen(i,h,hoy));ac=o.get('Actualidad',0);pide=round(n*h.proporcion('actualidad',h.nivel('tendencias',5))/100);ia=sum(papel_ia(i)=='Tema' for i in en)
    r=dict(ciclo=f'{hoy+timedelta(1)} a {fin}',fechas=n,con_idea=len(en),sin_idea=n-len(en),actualidad=dict(meta=pide,hay=ac,faltan=max(0,pide-ac)),por_origen=o,por_enfoque=c('e',lambda i:i.get('Enfoque') or 'Sin anotar'),por_tema=c('t',lambda i:i.get('Territorio') or 'Sin anotar'),por_cta=c('c',lambda i:C.accion(i) or 'Sin reconocer'),ia_como_tema=ia,avisos=[])
    if ac>pide+1: r['avisos'].append(f'Hay más actualidad ({ac}) que la pedida ({pide})')
    if pide>ac: r['avisos'].append(f'Faltan {pide-ac} de actualidad. Solo con hallazgos reales: si no hay, usar evergreen o estacional y anotar en Corridas qué se buscó')
    if len(en)>=4:
        for nom,k in(('tema','por_tema'),('llamado a la acción','por_cta')):
            v,q=max(r[k].items(),key=lambda z:z[1])
            if q/len(en)>.5 and not v.startswith('Sin'): r['avisos'].append(f'{q} de {len(en)} comparten {nom}: {v}')
        tope=(max(1,h.nivel('protagonismo de la ia',5))-1)*10
        if ia*100/len(en)>tope: r['avisos'].append(f'La IA es el tema de {ia} de {len(en)}; lo pedido es hasta {tope} %')
    return r

# ---- Evaluación separada: quien escribe la idea no la califica
VISIBLE=['Hook principal','Idea general','Contexto','Desarrollo','Solución','CTA','Caption','Objetivo de campaña','Perfil del ICP','Dato clave','Fuente','Enlace']
def rangos(v):
    o=sorted(range(len(v)),key=lambda k:v[k]);r=[0]*len(v);i=0
    while i<len(o):
        j=i
        while j+1<len(o) and v[o[j+1]]==v[o[i]]: j+=1
        for k in range(i,j+1): r[o[k]]=(i+j)/2
        i=j+1
    return r
def acuerdo(a,b):
    """Correlación de orden (Spearman), de -1 a 1. Con menos de 5 pares no dice nada."""
    if len(a)<5: return None
    x,y=rangos(a),rangos(b);mx,my=sum(x)/len(x),sum(y)/len(y);d=(sum((p-mx)**2 for p in x)*sum((q-my)**2 for q in y))**.5
    return round(sum((p-mx)*(q-my) for p,q in zip(x,y))/d,2) if d else None
def ordena_bien(si,no):
    """De cada 100 parejas aprobada y rechazada, en cuántas el puntaje pone arriba la aprobada. 50 es azar. Las pendientes no cuentan."""
    return round(100*sum((a>b)+.5*(a==b) for a in si for b in no)/(len(si)*len(no))) if len(si)>=5 and len(no)>=5 else None
def lectura(r): return 'Faltan datos' if r is None else 'Ordenan parecido' if r>=.6 else 'Coinciden a medias' if r>=.3 else 'No coinciden: revisar criterios antes de confiar en el puntaje'
