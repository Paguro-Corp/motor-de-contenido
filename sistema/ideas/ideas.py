#!/usr/bin/env python3
"""V1, ideas de la marca. No se conecta a nada: lee respuestas guardadas y dice qué escribir.
Aquí no se decide cómo se verá una idea ni quién la presenta: eso lo resuelve producción cuando la idea ya está aprobada (DEC-004).
RUTAS = respuestas guardadas (_save_result_to_file) de get_values, en cualquier orden.
 candado AHORA tomar|confirmar|soltar CLAVE RUTAS   evita dos corridas a la vez. Sin candado no se escribe nada
 memoria RUTAS                                      ideas anteriores, resultados y aprendizajes que sirven para pensar ideas nuevas
 huecos AHORA RUTAS                                 qué fechas de los próximos 14 días no tienen idea
 mezcla AHORA RUTAS                                 cuánta actualidad, qué enfoques y qué temas hay en el ciclo, contra lo pedido
 puntuar ideas.json RUTAS [--plana MOTIVO]          calcula el puntaje con los pesos del objetivo y dice si la evaluación sirve para decidir
 ciegas ideas.json CARPETA                          deja para_evaluar.json sin autor, fecha, notas ni ID, en orden mezclado, y aparte clave.json. El evaluador solo ve el primero
 juntar ideas.json CARPETA evaluacion.json          pone las notas del evaluador en cada idea y muestra dónde no coincidió con quien la escribió
 referencias CARPETA RUTAS                          deja referencias.json: qué aprobó, qué rechazó y qué comentó esta marca antes, para que el evaluador conozca su criterio
 contrastar RUTAS                                   compara el puntaje y el veredicto con las notas humanas y con lo aprobado o rechazado. Lo pendiente no cuenta
 proponer AHORA ideas.json RUTAS                    registra ideas nuevas, siempre en PENDIENTE. Devuelve las que incumplen algo obligatorio; lo creativo solo lo avisa
 aprobar-ideas AHORA decisiones.json RUTAS          registra la respuesta que el responsable dio en un chat
decisiones.json = [{"idea":"IDEA-...","decision":"Aprobada|Rechazada|Cambios","cita":"palabras exactas del responsable"}]
"""
import sys
from nucleo import *
import editorial as ED
# Columnas que llena producción. Si V1 las trae, se devuelven: la idea no debe nacer atada a una forma de producirla.
DE_PRODUCCION=['Estilo','Personaje','Presentador','Formato','Duración','Recursos visuales','Demostración en pantalla','Costo máximo']
OBLIGATORIAS=['Hook principal','Idea general','CTA','Caption','Objetivo de campaña','Contexto','Perfil del ICP','Dolor']
HOOKS=['Dato','Pregunta','Contradicción','Situación','Demostración']
def memoria(rutas):
    """Lo que V1 necesita recordar. Deja por fuera cómo se produjo cada pieza: eso no debe inclinar la idea siguiente."""
    x={}
    for r in rutas:
        j=json.load(open(r,encoding='utf-8'));h=str(j.get('range','')).split('!')[0].strip("'")
        if h: x[h]=nombres(j.get('values',[]))
    c=['ID','Idea general','Hook principal','Tipo de hook','Solución','CTA','Acción del CTA','Origen','Enfoque','Temporada','Papel de la IA','Objetivo de campaña','Territorio','Perfil del ICP','Dolor','Dato clave','Vigencia','Puntaje','Estado','Comentario del aprobador','Likes','Seguidores nuevos','Compartidos','Fecha de publicación','Avance']
    d={'ideas':[{k:f[k] for k in c if f.get(k)} for f in tabla(x,'Ideas')]}
    if x.get('Reportes'): d['aprendizajes']=[{k:f.get(k,'') for k in('Fecha','Muestra','Para V1: idea y hook','Confianza')} for f in tabla(x,'Reportes') if f.get('Para V1: idea y hook')][-6:]
    if x.get('Parámetros'): d['parametros']=next((f[1] for f in x['Parámetros'] if len(f)>1 and f[0]=='V1'),'')
    print(json.dumps(d,ensure_ascii=False,indent=1))
def huecos(ahora,rutas):
    e,x=leer(rutas,ahora);hoy=e.ahora.date();ps=[p for p in tabla(x,'Plan semanal',PLAN) if not prueba(p['ID idea']) and p['Decisión'] not in('Rechazada','Retirada')];oc={p['Fecha de publicación'] for p in ps}
    d=[f'{hoy+timedelta(k):%Y-%m-%d}' for k in range(1,HORIZONTE+1)]
    gu=reserva(x) if 'Ideas' in x else [];cabe=max(0,ED.num('reserva_max',5)-len(gu))
    print(json.dumps({'huecos':[q for q in d if q not in oc],'reserva_sin_fecha':gu,'crear_como_maximo':len([q for q in d if q not in oc])+cabe,'pendientes_de_color':[[p['Fecha de publicación'],p['ID idea']] for p in ps if p['Decisión'] in('','Pendiente') and p['Fecha de publicación']>=f'{hoy:%Y-%m-%d}']},ensure_ascii=False,indent=1))
def reserva(x): return [f['ID'] for f in tabla(x,'Ideas') if marca(f.get('Estado',''))=='PENDIENTE' and not f.get('Fecha de publicación') and not f.get('Enlace publicado') and not prueba(f['ID']) and '-P' not in f['ID'] and f['ID'] not in {p['ID idea'] for p in (tabla(x,'Plan semanal') if 'Plan semanal' in x else [])}]
def puntuar(arch,rutas):
    motivo=''
    if '--plana' in rutas: k=rutas.index('--plana');motivo=rutas[k+1];rutas=rutas[:k]+rutas[k+2:]
    e,x=leer(rutas,'2000-01-01T00:00');h=ED.Hoja(x,tabla)
    if not h.pesos: raise Alto('Falta leer la pestaña Puntaje')
    if h.mal: raise Alto('En Puntaje los pesos de cada objetivo suman 100: '+'; '.join(h.mal))
    ids=json.load(open(arch,encoding='utf-8'));r=[]
    for i in ids:
        try: t,o,b=ED.puntuar(i,h)
        except ValueError as z: raise Alto(f"{i.get('ID','')}: {z}")
        i['Puntaje']=str(t);rec,por=ED.recomendar(i,t,ED.num('puntaje_minimo',65));r.append(dict(id=i.get('ID',''),hook=i.get('Hook principal',''),recomendacion=rec,por_que=por,puntaje=t,banda=ED.banda(t),pesos_de=o,**({'bajaron_a_7_por_falta_de_evidencia':b} if b else {})))
    p=ED.plana([z['puntaje'] for z in r])
    if p and not motivo: raise Alto(f'La evaluación no separa: {p}. Comparar las ideas de a dos, criterio por criterio, y volver a calificar. Si de verdad son parejas, repetir con --plana y el motivo')
    json.dump(ids,open(arch,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print(json.dumps({'orden':sorted(r,key=lambda z:(ED.ORDEN[z['recomendacion']],-z['puntaje'])),'resumen':{k:n for k in ED.ORDEN if (n:=sum(z['recomendacion']==k for z in r))},'nota':'Primero la recomendación, después el número. Es una estimación para comparar ideas entre sí. No predice resultados'+(f'. Evaluación pareja: {motivo}' if motivo else '')},ensure_ascii=False,indent=1))
def ciegas(arch,d):
    import hashlib
    ids=json.load(open(arch,encoding='utf-8'));os.makedirs(d,exist_ok=True)
    o=sorted(ids,key=lambda i:hashlib.sha256((i['ID']+i.get('Hook principal','')).encode()).hexdigest());cl={f'E{k:02d}':i['ID'] for k,i in enumerate(o,1)}
    json.dump([{'codigo':c,**{k:i[k] for k in ED.VISIBLE if str(i.get(k,'')).strip()}} for c,i in zip(cl,o)],open(d+'/para_evaluar.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);json.dump(cl,open(d+'/clave.json','w',encoding='utf-8'),indent=1)
    print(json.dumps({'para_el_evaluador':d+'/para_evaluar.json','no_mostrarle':[d+'/clave.json',arch],'ideas':len(ids)},ensure_ascii=False,indent=1))
def juntar(arch,d,ev):
    ids=json.load(open(arch,encoding='utf-8'));cl=json.load(open(d+'/clave.json'));E={cl[e['codigo']]:e for e in json.load(open(ev,encoding='utf-8')) if e.get('codigo') in cl};falta=[i['ID'] for i in ids if i['ID'] not in E]
    if falta: raise Alto('El evaluador no calificó: '+', '.join(falta))
    for k,e in E.items():
        if e.get('Veredicto') not in ED.VEREDICTOS: raise Alto(f"{k}: el evaluador debe decir {', '.join(ED.VEREDICTOS)}")
        m=[c for c in({'Hacerla':['Motivo'],'Corregir':['Debilidad','Arreglo'],'Descartar':['Debilidad']}[e['Veredicto']]) if len(str(e.get(c,'')).split())<4]
        if m: raise Alto(f"{k}: «{e['Veredicto']}» necesita {' y '.join(m)} con una frase que sirva para decidir")
    s=sum(e['Veredicto']=='Hacerla' for e in E.values())
    if len(E)>=6 and s>len(E)/2: raise Alto(f'El evaluador haría {s} de {len(E)}: así no ayuda a escoger. Comparar de a dos y dejar en «Hacerla» solo las que publicaría mañana')
    dif=[]
    for i in ids:
        e=E[i['ID']];p=i.get('Notas') or {};q={k:[p[k],v] for k,v in e['Notas'].items() if isinstance(p.get(k),(int,float)) and abs(p[k]-v)>=3}
        if q: dif.append({'id':i['ID'],'quien_escribio_y_evaluador':q})
        i.update(Notas=e['Notas'],Evidencia=e.get('Evidencia',{}),Debilidad=e.get('Debilidad',''),Veredicto=e['Veredicto'],Motivo=e.get('Motivo',''),Arreglo=e.get('Arreglo',''),Confianza=e.get('Confianza','Media'),Evaluada='aparte')
    json.dump(ids,open(arch,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print(json.dumps({'calificadas_aparte':len(ids),'diferencias_de_3_o_mas':dif,'nota':'Mandan las notas del evaluador. Sigue: ideas.py puntuar'},ensure_ascii=False,indent=1))
def abrir(rutas):
    x={}
    for r in rutas:
        j=json.load(open(r,encoding='utf-8'));h=str(j.get('range','')).split('!')[0].strip("'")
        if h: x[h]=nombres(j.get('values',[]))
    return x
def decision(f): return 'aprobadas' if 'APROB' in f.get('Estado','') else 'rechazadas' if 'RECHAZ' in f.get('Estado','') else 'pendientes'
def humanas(x):
    n={}
    for f in (tabla(x,'Evaluación humana') if x.get('Evaluación humana') else []):
        v=str(f.get('Nota (0 a 10)','')).replace(',','.')
        if f['ID idea'] and v.replace('.','',1).isdigit(): n.setdefault(f['ID idea'],[]).append((float(v),f.get('Qué le sobra o le falta','')))
    return n
def referencias(d,rutas):
    """El criterio de la marca en ejemplos. Solo entra lo que una persona decidió o calificó: una idea pendiente no dice nada."""
    x=abrir(rutas);H=humanas(x);r=[]
    for f in tabla(x,'Ideas'):
        k=decision(f);n=[a for a,_ in H.get(f['ID'],[])];c='. '.join(z for z in [f.get('Comentario del aprobador','')]+[b for _,b in H.get(f['ID'],[])] if z)
        if k!='pendientes' or n: r.append(dict(hook=f.get('Hook principal',''),idea=f.get('Idea general',''),cta=f.get('CTA',''),decision={'aprobadas':'Aprobada','rechazadas':'Rechazada'}.get(k,'Sin decidir'),nota_humana=round(sum(n)/len(n),1) if n else None,comentario=c))
    lado=lambda z:z['nota_humana']>=6 if z['nota_humana'] is not None else z['decision']=='Aprobada'
    val=lambda z:(bool(z['comentario']),z['nota_humana'] is not None)
    si=sorted([z for z in reversed(r) if lado(z)],key=val,reverse=True)[:6];no=sorted([z for z in reversed(r) if not lado(z)],key=val,reverse=True)[:6]
    os.makedirs(d,exist_ok=True);json.dump(dict(le_gustaron=si,no_le_gustaron=no,como_usarlas='Muestran el criterio de la marca. No son una lista de temas para repetir ni para prohibir'),open(d+'/referencias.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(json.dumps(dict(archivo=d+'/referencias.json',le_gustaron=len(si),no_le_gustaron=len(no),aviso='' if no else 'No hay rechazadas ni notas bajas: el evaluador solo conoce la mitad del criterio. Rechazar con 🔴 y un comentario le enseña más que dejar en 🟡'),ensure_ascii=False,indent=1))
def contrastar(rutas):
    x=abrir(rutas);P={f['ID']:f for f in tabla(x,'Ideas') if str(f.get('Puntaje','')).replace('.','',1).isdigit()};H={k:v for k,v in humanas(x).items() if k in P};pj=lambda k:float(P[k]['Puntaje'])
    me={k:sum(a for a,_ in v)/len(v)*10 for k,v in H.items()};r=ED.acuerdo([pj(k) for k in H],list(me.values()));so={};ve={}
    for f in P.values():
        so.setdefault(decision(f),[]).append(float(f['Puntaje']));v=str(f.get('Recomendación','')).split('.')[0]
        if v: ve.setdefault(v,{}).setdefault(decision(f),0);ve[v][decision(f)]+=1
    b=ED.ordena_bien(so.get('aprobadas',[]),so.get('rechazadas',[]));na,nr=len(so.get('aprobadas',[])),len(so.get('rechazadas',[]));fa=ve.get('No hacerla',{}).get('aprobadas',0);fb=ve.get('Hacerla',{}).get('rechazadas',0)
    sirve='Todavía no se sabe' if r is None and b is None else 'Sí, como ayuda para ordenar' if (r is None or r>=.6) and (b is None or b>=70) else 'A medias: leer el motivo, no el número' if (r is None or r>=.3) and (b is None or b>=60) else 'No: mandan las personas. Revisar Puntaje y las referencias'
    print(json.dumps({'sirve_para_decidir':sirve,'ideas_con_nota_humana':len(H),'acuerdo_de_orden':r,'lectura':ED.lectura(r),'aprobada_arriba_de_rechazada':'Faltan datos: se necesitan 5 aprobadas y 5 rechazadas, y hay %d y %d'%(na,nr) if b is None else f'{b} de cada 100 parejas. 50 es azar','recomendacion_y_decision':ve,'errores_que_mas_importan':{'dijo_no_hacerla_y_se_aprobo':fa,'dijo_hacerla_y_se_rechazo':fb},'las_mas_distintas':sorted(({'id':k,'sistema':pj(k),'personas':round(me[k]),'comentarios':[c for _,c in H[k] if c]} for k in H),key=lambda z:-abs(z['sistema']-z['personas']))[:5],'puntaje_medio_segun_decision':{k:round(sum(v)/len(v),1) for k,v in so.items()},'nota':'Una idea pendiente no es una idea rechazada: no entra en ninguna cuenta de aciertos. Con menos de 20 notas humanas esto es una pista'},ensure_ascii=False,indent=1))
def mezcla(ahora,rutas):
    e,x=leer(rutas,ahora);print(json.dumps(ED.mezcla(tabla(x,'Ideas'),ED.Hoja(x,tabla),e.ahora.date()),ensure_ascii=False,indent=1))
def tope(x):
    P={p['Concepto']:p['Valor'] for p in tabla(x,'Presupuesto')} if 'Presupuesto' in x else {}
    n=lambda s:str(P.get(s,'')).replace(',','.')
    return f"{n('ElevenLabs por video')} ElevenLabs y {n('Magnific por video')} Magnific" if n('ElevenLabs por video') and n('Magnific por video') else ''
def proponer(ahora,arch,rutas):
    """ideas.json = lista de ideas con las columnas de Ideas. «Fecha de publicación» vacía = va solo a la base, sin fecha."""
    e,x=leer(rutas,ahora);h,ids=hoja_ideas(x);ps=tabla(x,'Plan semanal',PLAN);v=x.get(PANEL);panel(x);cs=[];fo=[];hechas=[];costo=tope(x)
    oc={p['Fecha de publicación'] for p in ps if p['Decisión'] not in('Rechazada','Retirada')};hooks={K.sin_tildes(f['Hook principal']) for z in ids.values() for f in z}
    ui=max([f['_f'] for z in ids.values() for f in z] or [1]);up=max([p['_f'] for p in ps] or [1]);hoy=f'{e.ahora:%Y-%m-%d}'
    pub={p['ID idea'] for p in ps if p['Fecha de publicación']<hoy}
    g=lambda f:(v[f-1][0] if len(v)>=f and v[f-1] else '')
    libres=[f for f in range(8,FIN_PANEL+1) if not g(f) or g(f) in pub]
    H=ED.Hoja(x,tabla);avisos={};gu=len(reserva(x));nuevas=[]
    for i in json.load(open(arch,encoding='utf-8')):
        i={nombre(c):z for c,z in i.items()};k=i.get('ID','');d=i.get('Fecha de publicación','')
        if not re.fullmatch(r'IDEA-\d{8}-(P?\d\d)',k) or k in ids: raise Alto(f'ID no válido o repetido: {k}')
        sobra=[c for c in DE_PRODUCCION if str(i.get(c,'')).strip()]
        if sobra: raise Alto(f'{k}: {", ".join(sobra)} lo decide producción. Quitarlo de la idea')
        falta=[c for c in OBLIGATORIAS if not str(i.get(c,'')).strip()]
        if falta: raise Alto(f'{k}: falta {", ".join(falta)}')
        if re.search(r'\d',i['Hook principal']+str(i.get('Dato clave',''))):
            falta=[c for c in('Dato clave','Fuente','Enlace') if not str(i.get(c,'')).strip()]
            if falta: raise Alto(f'{k}: usa una cifra y falta {", ".join(falta)}')
            if 'fuente' not in K.sin_tildes(i['Caption']): raise Alto(f'{k}: usa una cifra, así que el caption dice la fuente')
        if i.get('Tipo de hook') and i['Tipo de hook'] not in HOOKS: raise Alto(f'{k}: Tipo de hook es {", ".join(HOOKS)}')
        if K.sin_tildes(i['CTA']).strip(' .') not in K.sin_tildes(i['Caption']): raise Alto(f'{k}: el CTA debe estar tal cual en el caption')
        if '—' in json.dumps(i,ensure_ascii=False): raise Alto(f'{k}: hay un guion largo')
        if any(str(z).lstrip()[:1] in('=','+','-') for z in i.values()): raise Alto(f'{k}: ningún texto empieza con =, + o -')
        if len(i['Hook principal'].split())>14: raise Alto(f'{k}: el hook es muy largo')
        if K.sin_tildes(i['Hook principal']) in hooks: raise Alto(f'{k}: ese hook ya existe')
        m=ED.obligatorias(i,H,e.ahora.date())
        if m: raise Alto(f"{k}: {'; '.join(m)}")
        if H.pesos:
            if H.mal: raise Alto('En Puntaje los pesos de cada objetivo suman 100: '+'; '.join(H.mal))
            try: t,_,_=ED.puntuar(i,H)
            except ValueError as z: raise Alto(f'{k}: {z}')
            i['Puntaje']=str(t);i['Notas del puntaje']=f"{ED.banda(t)}. "+', '.join(f'{c} {v:g}' for c,v in i['Notas'].items())+(f". Debilidad: {i['Debilidad']}" if i.get('Debilidad') else '')
        pj=str(i.get('Puntaje','')).strip();mi=ED.num('puntaje_minimo',65)
        rec,por=ED.recomendar(i,round(float(pj)) if pj.replace('.','',1).isdigit() else 0,mi)
        if d and rec=='No hacerla': raise Alto(f'{k}: el evaluador no la haría. {por} Dejarla sin fecha o cambiarla por otra')
        if d and rec in('Corregir antes','Sin evaluar') and pj.replace('.','',1).isdigit() and float(pj)<mi: raise Alto(f'{k}: tiene {pj} puntos y el mínimo para ponerle fecha es {mi}'+(f'. Primero corregir: {por}' if rec=='Corregir antes' else ''))
        i['Recomendación']='' if rec=='Sin evaluar' else f'{rec}. {por}'
        i['Origen']=ED.origen(i,H,e.ahora.date());i['Papel de la IA']=ED.papel_ia(i);i['Acción del CTA']=ED.C.accion(i);a=ED.creativas(i,H)+([] if i.get('Evaluada')=='aparte' or not H.pesos else ['la calificó quien la escribió: falta pasarla por el evaluador'])
        if a: avisos[k]=a
        if not d and '-P' not in k:
            gu+=1
            if gu>ED.num('reserva_max',5): raise Alto(f"{k}: ya hay {gu-1} ideas sin fecha esperando. Aprobar, rechazar o subir reserva_max antes de crear más")
        if d:
            if d in oc: raise Alto(f'{k}: el {d} ya tiene idea')
            if d<=hoy: raise Alto(f'{k}: la fecha ya pasó')
        nuevas.append(i);ids[k]=[1];hooks.add(K.sin_tildes(i['Hook principal']));ui+=1
        r={**dict.fromkeys(h,''),**{c:z for c,z in i.items() if c in h},'Fecha':i.get('Fecha') or hoy,'Estado':VALOR['PENDIENTE'],'Costo máximo':costo,'Avance':'🟡 Pendiente de aprobación'}
        cs.append(celda('Ideas',f'A{ui}:{K.letra(len(h))}{ui}',[[r[c] for c in h]]))
        if d:
            oc.add(d);up+=1;cs.append(celda('Plan semanal',f'A{up}:U{up}',[[d,k,i['Hook principal'],i.get('Mensaje') or '. '.join(str(z).strip().rstrip('.') for z in(i['Idea general'],i.get('Solución','')) if str(z).strip()),i.get('Dato clave',''),i.get('Fuente',''),'',i['CTA'],i['Caption'],i.get('Advertencias',''),'Pendiente','','','','','','Idea nueva. Falta tu color','','',costo,HORA]]))
            cp=x['Plan semanal'][0]
            if 'Acción del CTA' in cp: cs.append(celda('Plan semanal',f"{K.letra(cp.index('Acción del CTA')+1)}{up}",[[i['Acción del CTA']]]))
            if not libres: raise Alto('No quedan filas en Aprobar semana')
            f=libres.pop(0);w=g(f)
            if w and w in ids and ids[w]!=[1]: cs.append(en_ideas(h,ids[w][0],'Estado',ids[w][0]['Estado']))
            cs+=[celda(PANEL,f'A{f}',[[k]]),celda(PANEL,f'E{f}',[[VALOR['PENDIENTE']]])]
            fo.append({**celda('Ideas',f"{K.letra(h.index('Estado')+1)}{ui}",[[f"=IFERROR(INDEX('{PANEL}'!$E$8:$E$60,MATCH($A{ui},'{PANEL}'!$A$8:$A$60,0)),\"{VALOR['PENDIENTE']}\")"]])})
        hechas.append([k,d])
    salida(cs,registradas=hechas,avisos_creativos=avisos,mezcla=ED.mezcla(tabla(x,'Ideas')+nuevas,H,e.ahora.date()),sin_comprobar=[f'{n}: no se leyó, así que no se comprobó' for n in H.faltan],formulas_despues=fo,nota='Escribir primero todo lo de escribir_en_este_orden con update_values y después las fórmulas con update_formulas. Releer Aprobar semana antes de tocarla: no pisar un color que el responsable cambió')
if __name__=='__main__':
    a=sys.argv[1:]
    try:
        if not a: print(__doc__)
        elif a[0]=='candado': candado(a[1],a[2],a[3],a[4:])
        elif a[0]=='memoria': memoria(a[1:])
        elif a[0]=='huecos': huecos(a[1],a[2:])
        elif a[0]=='mezcla': mezcla(a[1],a[2:])
        elif a[0]=='puntuar': puntuar(a[1],a[2:])
        elif a[0]=='ciegas': ciegas(a[1],a[2])
        elif a[0]=='juntar': juntar(a[1],a[2],a[3])
        elif a[0]=='referencias': referencias(a[1],a[2:])
        elif a[0]=='contrastar': contrastar(a[1:])
        elif a[0]=='proponer': proponer(a[1],a[2],a[3:])
        elif a[0]=='aprobar-ideas': aprobar(a[1],a[2],a[3:])
        else: print(__doc__)
    except (Alto,K.Alto) as z: print('ALTO:',z);sys.exit(2)
