#!/usr/bin/env python3
"""Reglas del Calendario Editorial . Versión 1.2.

No se conecta a nada: lee un estado en JSON y devuelve los cambios que la sesión
debe aplicar con los conectores de Google. Nunca publica.

estado.json = {
  "ahora": "2026-12-25T12:30",              hora real de la marca, consultada
  "calendario": <salida de get_values de Calendario!A1:AP>,
  "ejecuciones": <... Ejecuciones!A1:N>,
  "decisiones": <... Decisiones!A1:N>,
  "listas": <... Listas!A1:L>,
  "proyecto": <... 'Estado del proyecto'!A1:F>,
  "archivos": {"<id de Drive>": {"title","mimeType","fileSize","trashed"} o null}
}
Para crearlo:  calendario.py armar estado.json 2026-12-25T12:30 <respuestas guardadas de get_values y Drive>
Uso:           calendario.py estado.json <orden> [opciones]   (--help en cada orden)
"""
import argparse, hashlib, json, re, sys, unicodedata
from datetime import datetime, timedelta

COL = ["Publication ID","Content ID","Tipo de registro","Título","Plataforma","Cuenta de destino","Formato",
 "Fecha de publicación","Hora","Zona horaria","Estado","Aprobación","Responsable de aprobación","Fecha de aprobación",
 "Versión del contenido","Versión aprobada del contenido","Idea de origen","ID producción","Campaña","Objetivo","Caption",
 "CTA","Hashtags","Guía interactiva","Carpeta del paquete","Archivo multimedia","Portada","Archivo del caption",
 "Metadata vigente","Siguiente acción","Publicado el","ID externo","URL de publicación","Intentos","Último error",
 "Última actualización","Destino autorizado","Fecha y hora autorizadas","Huella aprobada","Programación","Validación",
 "Versión de la metadata"]
EJ = ["ID ejecución","Fecha y hora","Responsable","Tipo de registro","Content ID","Publication ID","Etapa","Acción",
 "Estado anterior","Estado nuevo","Resultado","Error","Archivo o enlace","Siguiente acción"]
DEC = ["ID","Fecha","Decisión","Quién","Aplica a","Estado","Origen","Tipo","Content ID","Publication ID",
 "Versión del contenido","Huella aprobada","Destinos autorizados","Modo"]
from marca import M
ZONA = M["marca_zona"]
COD = {"Instagram":"IG","Facebook":"FB","TikTok":"TT","YouTube":"YT","LinkedIn":"LI","X":"X","Threads":"TH"}
FORMATOS = {"Instagram":{"Reel","Carrusel","Historia","Imagen","Video"},"Facebook":{"Reel","Carrusel","Historia","Imagen","Video","Texto"},
 "TikTok":{"Video corto","Carrusel"},"YouTube":{"Video corto","Video"},"LinkedIn":{"Carrusel","Imagen","Video","Texto"},
 "X":{"Imagen","Video","Texto"},"Threads":{"Carrusel","Imagen","Video","Texto"}}
# Límites de texto. Instagram: documentación de Meta (25-dic-2026). Las demás redes, fuera de alcance, vienen de la Fase B.
LIMITE = {"Instagram":2200,"TikTok":2200,"Facebook":63206,"LinkedIn":3000,"Threads":500,"YouTube":5000}
VIDEO = {"video/mp4","video/mov","video/quicktime","video/webm"}
IMAGEN = {"image/jpeg","image/jpg","image/png","image/gif"}
CERRADOS = {"PUBLISHED","CANCELLED"}
FIJOS = {"PUBLISHED","CANCELLED","PUBLISHING","SCHEDULED"}
# Fase C: única red y cuenta autorizadas (DEC-005). Lo real no puede salir por otra.
UNICA = {M.red:M.get("red_cuenta") or "SIN CUENTA AUTORIZADA"}
APR, PRE = M["aprobador"], M["marca_prefijo"]
INTERNO, EN_COLA = "Solo calendario interno", "En cola del publicador"
MB = 1024*1024
ETAPAS = ["01 Investigación","02 Idea y hooks","03 Guion","04 Storyboard y prompts","05 Audio","06 Imágenes","07 Video",
 "08 Caption y CTA","09 Control de calidad","10 Paquete de publicación"]
MESES = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]
DIAS = ["lunes","martes","miercoles","jueves","viernes","sabado","domingo"]
VENTANA_MIN, MARGEN_MIN = 120, 60

class Alto(Exception): pass

def leer(ruta):
    with open(ruta, encoding="utf-8") as f: return f.read()

def sin_tildes(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
def letra(n):
    s = ""
    while n: n, r = divmod(n-1, 26); s = chr(65+r)+s
    return s
def drive_id(url):
    m = re.search(r"(?:/d/|/folders/|id=)([\w-]{20,})", url or "")
    return m.group(1) if m else ((url or "") if re.fullmatch(r"[\w-]{20,}", url or "") else "")

class Estado:
    def __init__(s, d):
        s.ahora = datetime.fromisoformat(d["ahora"][:16]); s.archivos = s._arch(d.get("archivos", {}))
        s.cal = s._t(d.get("calendario"), COL, "Calendario"); s.ej = s._t(d.get("ejecuciones"), EJ, "Ejecuciones")
        s.dec = s._t(d.get("decisiones"), DEC, "Decisiones"); s.proy = s._v(d.get("proyecto"))
        s.listas = s._v(d.get("listas")); s.nej = 0; s.ndec = 0; s.nuevas = 0
    @staticmethod
    def _arch(x):
        """Acepta {id: ficha} o una lista con respuestas de search_files y get_file_metadata tal como llegan."""
        if isinstance(x, dict) and "files" not in x and "id" not in x: return x
        out = {}
        for y in (x if isinstance(x, list) else [x]):
            for a in y.get("files", [y]):
                if a.get("id"): out[a["id"]] = a
        return out
    @staticmethod
    def _v(x): return (x or {}).get("values", []) if isinstance(x, dict) else (x or [])
    def _t(s, x, cols, hoja):
        v = s._v(x)
        if not v: return []
        if v[0][:len(cols)] != cols: raise Alto(f"Los encabezados de {hoja} cambiaron. No se escribe nada hasta revisarlos.")
        out = []
        for i, f in enumerate(v[1:], 2):
            if any(f):
                o = {c: (f[k] if k < len(f) else "") for k, c in enumerate(cols)}; out.append({**o, "_f": i, "_o": o})
        return out
    def pub(s, pid):
        r = [x for x in s.cal if x["Publication ID"] == pid]
        if not r: raise Alto(f"No existe {pid} en el Calendario.")
        if len(r) > 1: raise Alto(f"{pid} está repetido en el Calendario (filas {', '.join(str(x['_f']) for x in r)}).")
        return r[0]
    def sello(s): return s.ahora.strftime("%Y-%m-%d %H:%M")
    def fila_ej(s, **k):
        pre = "EJ-"+s.ahora.strftime("%Y%m%d")+"-"
        n = max([int(x["ID ejecución"][-3:]) for x in s.ej if x["ID ejecución"].startswith(pre)] or [0]) + 1 + s.nej
        f = max([x["_f"] for x in s.ej] or [1]) + 1 + s.nej; s.nej += 1
        base = {"ID ejecución": f"{pre}{n:03d}", "Fecha y hora": s.sello(), "Responsable": "Claude", "Resultado": "OK"}
        base.update(k); return {"hoja":"Ejecuciones","rango":f"Ejecuciones!A{f}:N{f}","valores":[[base.get(c,"") for c in EJ]]}
    def fila_dec(s, **k):
        n = max([int(x["ID"][4:]) for x in s.dec if re.fullmatch(r"DEC-\d+", x["ID"])] or [0]) + 1 + s.ndec
        f = max([x["_f"] for x in s.dec] or [1]) + 1 + s.ndec; s.ndec += 1
        base = {"ID": f"DEC-{n:03d}", "Fecha": s.ahora.strftime("%Y-%m-%d"), "Estado":"Vigente"}
        base.update(k); return {"hoja":"Decisiones","rango":f"Decisiones!A{f}:N{f}","valores":[[base.get(c,"") for c in DEC]]}
    def fila_cal(s, r):
        """Solo las celdas que cambian, en tramos seguidos, para no pisar lo que otra persona edite."""
        r["Última actualización"] = s.sello(); f = r["_f"]; o = r.get("_o")
        k = [i for i, c in enumerate(COL) if o is None or r.get(c,"") != o.get(c,"")]; tr = []
        for i in k:
            if tr and i - tr[-1][1] <= 3: tr[-1][1] = i
            else: tr.append([i, i])
        return [{"hoja":"Calendario","rango":f"Calendario!{letra(a+1)}{f}:{letra(b+1)}{f}","valores":[[r.get(c,"") for c in COL[a:b+1]]]} for a, b in tr]
    def cuentas(s):
        return {f[2]: {"cuenta": f[4], "conexion": f[5]} for f in s.listas[1:] if len(f) > 5 and f[2] in COD}
    def interruptor(s):
        return next((f[2] for f in s.proy if len(f) > 2 and f[1] == "Publicación automática"), "APAGADA")

def cuando(r):
    try: return datetime.strptime(f"{r['Fecha de publicación']} {r['Hora']}", "%Y-%m-%d %H:%M")
    except ValueError: return None
def destino(r): return f"{r['Plataforma']} | {r['Cuenta de destino']}"
def huella(r):
    p = [r["Content ID"], r["Versión del contenido"], drive_id(r["Archivo multimedia"]), drive_id(r["Portada"]), r["Formato"],
         r["Caption"].strip(), r["CTA"].strip(), r["Hashtags"].strip(), r["Guía interactiva"].strip()]
    return hashlib.sha256("\x1f".join(p).encode()).hexdigest()[:16]
def carpeta(r):
    t = cuando(r)
    return {"ruta": ["03_Calendario_de_publicaciones", f"{t:%Y}", f"{t:%m}_{MESES[t.month-1]}", f"{t:%Y-%m-%d}"],
            "nombre": f"{t:%H%M}_{r['Plataforma']}_{r['Content ID']}"}
def metadata(e, r, nota):
    t = cuando(r)
    def arch(rol, c):
        i = drive_id(r[c]); a = e.archivos.get(i) or {}
        return {"rol":rol,"drive_file_id":i or None,"titulo":a.get("title"),"mime":a.get("mimeType"),"bytes":int(a["fileSize"]) if a.get("fileSize") else None}
    ap = r["Aprobación"] in ("Aprobada","Simulada")
    return {"record_type":r["Tipo de registro"],"metadata_version":int(r["Versión de la metadata"] or 1),"change_note":nota,
     "content_id":r["Content ID"],"publication_id":r["Publication ID"],"brand":M["marca_nombre"],"campaign":r["Campaña"],"objective":r["Objetivo"],
     "title":r["Título"],"platform":r["Plataforma"],"destination_account":r["Cuenta de destino"] or None,"format":r["Formato"],
     "scheduled_date":r["Fecha de publicación"],"scheduled_time":r["Hora"],"scheduled_at":f"{t:%Y-%m-%dT%H:%M}:00-05:00","timezone":ZONA,
     "schedule_is_fictitious":r["Tipo de registro"]=="TEST","scheduling":r["Programación"],
     "status_at_this_version":r["Estado"],"status_source_of_truth":"Calendario Editorial, pestaña Calendario",
     "content_version":r["Versión del contenido"],"approval":{"state":r["Aprobación"],"simulated":r["Aprobación"]=="Simulada",
       "owner":r["Responsable de aprobación"],"approved_at":(r["Fecha de aprobación"] or None) if ap else None,
       "approved_content_version":(r["Versión aprobada del contenido"] or None) if ap else None,"approved_fingerprint":r["Huella aprobada"] or None,
       "authorized_destination":r["Destino autorizado"] or None,"authorized_datetime":r["Fecha y hora autorizadas"] or None},
     "caption":r["Caption"],"cta":r["CTA"],"hashtags":r["Hashtags"].split(),"interactive_guide":r["Guía interactiva"],
     "caption_file_id":drive_id(r["Archivo del caption"]) or None,"package_folder_id":drive_id(r["Carpeta del paquete"]) or None,
     "assets":[arch("multimedia","Archivo multimedia"),arch("portada","Portada")],
     "idea_id":r["Idea de origen"],"production_id":r["ID producción"],
     "published_at":r["Publicado el"] or None,"platform_post_id":r["ID externo"] or None,"published_url":r["URL de publicación"] or None}

def conflictos(e, r=None):
    act = [x for x in e.cal if x["Estado"] not in CERRADOS and cuando(x)]
    out = []
    for i, a in enumerate(act):
        for b in act[i+1:]:
            if r is not None and r["Publication ID"] not in (a["Publication ID"], b["Publication ID"]): continue
            if destino(a) != destino(b): continue
            m = abs((cuando(a)-cuando(b)).total_seconds())/60
            if m < MARGEN_MIN:
                out.append({"tipo":"choque" if m == 0 else "muy cerca","minutos":int(m),"publicaciones":[a["Publication ID"],b["Publication ID"]]})
    return out
def duplicados(e, r=None):
    out = []; ids = {}
    for x in e.cal: ids.setdefault(x["Publication ID"], []).append(x["_f"])
    out += [{"tipo":"Publication ID repetido","publicaciones":[k],"filas":v} for k, v in ids.items() if len(v) > 1]
    viv = [x for x in e.cal if x["Estado"] != "CANCELLED"]
    for i, a in enumerate(viv):
        for b in viv[i+1:]:
            if a["Publication ID"] == b["Publication ID"] or a["Plataforma"] != b["Plataforma"]: continue
            if a["Content ID"] == b["Content ID"] or (drive_id(a["Archivo multimedia"]) and drive_id(a["Archivo multimedia"]) == drive_id(b["Archivo multimedia"])):
                out.append({"tipo":"mismo contenido en la misma red","publicaciones":[a["Publication ID"],b["Publication ID"]]})
    return out if r is None else [d for d in out if r["Publication ID"] in d["publicaciones"]]

def ver_archivo(e, url, tipos, nombre):
    i = drive_id(url)
    if not i: return False, f"{nombre}: falta el enlace"
    if i not in e.archivos: return False, f"{nombre}: no se consultó su ficha en Drive ({i})"
    a = e.archivos[i]
    if not a: return False, f"{nombre}: Drive no encuentra el archivo ({i})"
    if a.get("trashed"): return False, f"{nombre}: está en la papelera"
    if int(a.get("fileSize") or 0) <= 1: return False, f"{nombre}: el archivo está vacío o aún se procesa"
    if tipos and a.get("mimeType") not in tipos: return False, f"{nombre}: tipo {a.get('mimeType')} no sirve"
    return True, f"{nombre}: {a.get('title')}, {a.get('fileSize')} bytes"

def requisitos_instagram(e, r):
    """Lo que la API de Instagram exige y se puede saber desde la hoja y Drive. Las medidas en píxeles se revisan al producir."""
    mal = []; cap = r["Caption"]; ficha = lambda c: e.archivos.get(drive_id(r[c])) or {}; m = ficha("Archivo multimedia"); t = m.get("mimeType"); n = int(m.get("fileSize") or 0)
    if len(re.findall(r"(?<!\w)#\w+", cap)) > 30: mal.append("más de 30 hashtags")
    if len(re.findall(r"(?<!\w)@\w", cap)) > 20: mal.append("más de 20 menciones")
    if t in IMAGEN:
        if t not in ("image/jpeg","image/jpg"): mal.append("la imagen debe ser JPEG")
        if n > 8*MB: mal.append("la imagen pesa más de 8 MB")
    elif t in VIDEO:
        if t == "video/webm": mal.append("el video debe ser MP4 o MOV")
        if n > 50*MB: mal.append("el video pesa más de 50 MB, el máximo que puede mover el publicador")
    if r["Formato"] in ("Reel","Video"):
        p = ficha("Portada")
        if p.get("mimeType") not in ("image/jpeg","image/jpg"): mal.append("la portada debe ser JPEG")
        if int(p.get("fileSize") or 0) > 8*MB: mal.append("la portada pesa más de 8 MB")
    if r["Formato"] == "Imagen" and t not in IMAGEN: mal.append("el formato Imagen necesita una imagen")
    return not mal, "; ".join(mal) or "cumple"

def ver_paquete(e, r, t):
    """La carpeta existe, está en su fecha, y el caption y la metadata vigente son los suyos."""
    i = drive_id(r["Carpeta del paquete"]); a = e.archivos.get(i); q = carpeta(r) if t else None; mal = []
    if not a: return False, "No se consultó o no existe la carpeta del paquete"
    if a.get("trashed"): return False, "La carpeta del paquete está en la papelera"
    if q and a.get("title") != q["nombre"]: mal.append(f"la carpeta se llama {a.get('title')} y debe ser {q['nombre']}")
    p = e.archivos.get(a.get("parentId"))
    if q and (not p or p.get("title") != q["ruta"][-1]): mal.append(f"la carpeta no está dentro de {q['ruta'][-1]}")
    for c, n in (("Archivo del caption",None),("Metadata vigente",f"metadata_v{r['Versión de la metadata']}.json")):
        f = e.archivos.get(drive_id(r[c])) or {}
        if f.get("parentId") != i: mal.append(f"{c}: no está en esta carpeta")
        if n and f.get("title") != n: mal.append(f"{c}: es {f.get('title')} y debe ser {n}")
    f = e.archivos.get(drive_id(r["Archivo del caption"])) or {}
    if f.get("fileSize") and int(f["fileSize"]) not in (len(r["Caption"].encode()), len(r["Caption"].encode())+1): mal.append("el archivo del caption no mide lo mismo que el caption de la hoja")
    return not mal, "; ".join(mal) or a.get("title")

def revisar(e, r):
    """Las verificaciones de READY. Devuelve lista de (nombre, ok, detalle)."""
    t = cuando(r); test = r["Tipo de registro"] == "TEST"; c = []
    add = lambda n, ok, d="": c.append({"revision":n,"ok":bool(ok),"detalle":d})
    texto = r["Formato"] == "Texto"
    if texto: add("Archivo multimedia", True, "Formato de texto: no lleva")
    else: add("Archivo multimedia", *ver_archivo(e, r["Archivo multimedia"], VIDEO if r["Formato"] in ("Reel","Video corto","Video") else VIDEO|IMAGEN, "Multimedia"))
    if r["Formato"] in ("Reel","Video corto","Video"): add("Portada", *ver_archivo(e, r["Portada"], IMAGEN, "Portada"))
    ok, d = ver_archivo(e, r["Archivo del caption"], None, "Caption"); add("Caption", ok and r["Caption"].strip(), d if r["Caption"].strip() else "Caption vacío en la hoja")
    lim = LIMITE.get(r["Plataforma"]); n = len(r["Caption"])
    add("Largo del caption", lim is None or n <= lim, f"{n} de {lim}" if lim else "Límite sin confirmar para X")
    add("Metadata", *ver_archivo(e, r["Metadata vigente"], None, "Metadata"))
    add("Carpeta del paquete", *ver_paquete(e, r, t))
    fuera = bool(UNICA) and not test and r["Plataforma"] not in UNICA
    add("Plataforma", r["Plataforma"] in COD and not fuera, (r["Plataforma"] or "vacía") + (". Fuera de alcance: en esta fase solo Instagram" if fuera else ""))
    add("Requisitos de Instagram", *(requisitos_instagram(e, r) if r["Plataforma"] == "Instagram" else (True, "no aplica")))
    add("Formato compatible", r["Formato"] in FORMATOS.get(r["Plataforma"], ()), f"{r['Formato']} en {r['Plataforma']}")
    cta = r["Cuenta de destino"]; reg = e.cuentas().get(r["Plataforma"], {})
    if test: add("Cuenta de destino", cta == "SIMULADA", "Cuenta simulada, solo para TEST" if cta == "SIMULADA" else f"Un TEST solo usa la cuenta SIMULADA, no «{cta}»")
    else: add("Cuenta de destino", cta and cta == reg.get("cuenta") and reg.get("conexion") == "Conectada" and (not UNICA or cta == UNICA.get(r["Plataforma"])), f"{cta or 'vacía'}. En Listas: {reg.get('cuenta')}, {reg.get('conexion')}")
    add("Fecha y hora", t and t > e.ahora, r["Fecha de publicación"]+" "+r["Hora"]+("" if t and t > e.ahora else ": no es válida o ya pasó"))
    add("Zona horaria", r["Zona horaria"] == ZONA, r["Zona horaria"])
    quiere = "Simulada" if test else "Aprobada"
    add("Aprobación registrada", r["Aprobación"] == quiere and r["Responsable de aprobación"] == APR, r["Aprobación"] or "sin aprobación")
    add("Versión aprobada", r["Versión del contenido"] and r["Versión del contenido"] == r["Versión aprobada del contenido"], f"contenido {r['Versión del contenido']}, aprobada {r['Versión aprobada del contenido'] or 'ninguna'}")
    add("Contenido sin cambios", r["Huella aprobada"] and r["Huella aprobada"] == huella(r), "igual al aprobado" if r["Huella aprobada"] == huella(r) else "distinto del aprobado o sin aprobar")
    add("Destino autorizado", r["Destino autorizado"] == destino(r), r["Destino autorizado"] or "ninguno")
    add("Fecha autorizada", r["Fecha y hora autorizadas"] == f"{r['Fecha de publicación']} {r['Hora']}", r["Fecha y hora autorizadas"] or "ninguna")
    pat = PRE+r"-\d{4}-(IG|FB|TT|YT|LI|X|TH)-\d{2}|TEST-\d{4}-(IG|FB|TT|YT|LI|X|TH)-\d{2}"
    add("Identificador único", re.fullmatch(pat, r["Publication ID"]) and r["Publication ID"].startswith(r["Content ID"]+"-"+COD.get(r["Plataforma"],"?")) and (r["Publication ID"].startswith("TEST") == test), r["Publication ID"])
    dup = duplicados(e, r); add("Sin duplicados", not dup and not r["ID externo"] and not r["URL de publicación"], json.dumps(dup, ensure_ascii=False) if dup else ("ya tiene ID externo" if r["ID externo"] else "ninguno"))
    ch = [x for x in conflictos(e, r) if x["tipo"] == "choque"]; add("Sin choque de horario", not ch, json.dumps(ch, ensure_ascii=False) if ch else "ninguno")
    return c

def subir_meta(r): r["Versión de la metadata"] = str(int(r["Versión de la metadata"] or 0) + 1)
def mover(r): return {"accion":"mover y renombrar la carpeta del paquete (conserva su ID)","carpeta_id":drive_id(r["Carpeta del paquete"]), **carpeta(r)}
def guardar_meta(e, r, nota):
    if r["Metadata vigente"]: r["Metadata vigente"] = f"<<ENLACE de metadata_v{r['Versión de la metadata']}.json>>"
    return {"accion":"crear archivo nuevo en la carpeta del paquete y poner su enlace en «Metadata vigente»","nombre":f"metadata_v{r['Versión de la metadata']}.json","contenido":metadata(e, r, nota)}
def exigir_abierta(r):
    if r["Estado"] in FIJOS: raise Alto(f"{r['Publication ID']} está en {r['Estado']}. " + ("Ya se publicó." if r["Estado"]=="PUBLISHED" else "Está cancelada; se crea una publicación nueva." if r["Estado"]=="CANCELLED" else "Primero hay que cambiarlo o confirmarlo en la plataforma externa."))
def leer_dt(e, f, h):
    try: t = datetime.strptime(f"{f} {h}", "%Y-%m-%d %H:%M")
    except ValueError: raise Alto("La fecha va como AAAA-MM-DD y la hora como HH:MM, en 24 horas.")
    if t <= e.ahora: raise Alto(f"{f} {h} ya pasó. Ahora son las {e.sello()} ({ZONA}).")
    return t

# ---------- órdenes ----------
def o_fecha(e, a):
    """Convierte 'lunes 9:00 a. m.' en fecha y hora. El día nombrado es el próximo, sin contar hoy."""
    s = sin_tildes(a.texto); d = None; h = None; av = []
    m = re.search(r"\d{4}-\d{2}-\d{2}", s)
    if m: d = datetime.strptime(m.group(), "%Y-%m-%d")
    elif "pasado manana" in s: d = e.ahora + timedelta(2)
    elif re.search(r"\bmanana\b", s.replace("de la manana", "").replace("en la manana", "")): d = e.ahora + timedelta(1)
    elif re.search(r"\bhoy\b", s): d = e.ahora
    else:
        m = re.search(r"\b(\d{1,2}) de ("+"|".join(x.lower() for x in MESES)+r")(?: de (\d{4}))?", s)
        if m:
            mes = [x.lower() for x in MESES].index(m.group(2))+1; an = int(m.group(3) or e.ahora.year)
            d = datetime(an, mes, int(m.group(1)))
            if not m.group(3) and d.date() < e.ahora.date(): d = datetime(an+1, mes, int(m.group(1)))
        else:
            num = re.search(r"\b(?:"+"|".join(DIAS)+r"|el|dia)\s+(\d{1,2})(?!\d)(?!\s*(?::|a\.?\s*m|p\.?\s*m|de la|del))", s)
            if num:
                d = next((x for x in (e.ahora + timedelta(k) for k in range(0, 62)) if x.day == int(num.group(1))), None)
                if not d: raise Alto("Ese número de día no existe en los próximos dos meses. Decir también el mes.")
                av.append(f"Sin mes: se tomó el próximo día {d.day}, {d:%Y-%m-%d}.")
            for i, n in enumerate(DIAS if not num else []):
                if re.search(rf"\b{n}\b", s):
                    k = (i - e.ahora.weekday()) % 7
                    if k == 0: k = 7; av.append("Hoy es ese día; se tomó el de la próxima semana. Confirmar.")
                    d = e.ahora + timedelta(k); break
    dicho = next((n for n in DIAS if re.search(rf"\b{n}\b", s)), None)
    if d and dicho and DIAS[d.weekday()] != dicho: raise Alto(f"El {d:%Y-%m-%d} es {DIAS[d.weekday()]}, no {dicho}. Preguntar al responsable cuál de los dos.")
    m = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(a\.?\s*m\.?|p\.?\s*m\.?|de la manana|de la tarde|de la noche|del mediodia)", s) or re.search(r"\b(\d{1,2}):(\d{2})\b", s)
    if m:
        hh = int(m.group(1)); mm = int(m.group(2) or 0); suf = (m.group(3) if m.lastindex and m.lastindex >= 3 else "") or ""
        pm = suf.startswith("p") or "tarde" in suf or "noche" in suf or "mediodia" in suf
        if pm and hh < 12: hh += 12
        if suf.startswith("a") and hh == 12: hh = 0
        if hh > 23 or mm > 59: raise Alto("Hora no válida.")
        h = f"{hh:02d}:{mm:02d}"
    return {"fecha": f"{d:%Y-%m-%d}" if d else None, "dia": DIAS[d.weekday()] if d else None, "hora": h, "avisos": av,
            "texto": "Decirle al responsable la fecha exacta antes de registrar."}

def resumen(r): return {k: r[c] for k, c in {"publicacion":"Publication ID","tipo":"Tipo de registro","titulo":"Título","plataforma":"Plataforma","cuenta":"Cuenta de destino","fecha":"Fecha de publicación","hora":"Hora","estado":"Estado","aprobacion":"Aprobación","programacion":"Programación","siguiente":"Siguiente acción","url":"URL de publicación"}.items()}
def o_consultar(e, a):
    rs = e.cal
    if a.desde: rs = [r for r in rs if r["Fecha de publicación"] >= a.desde]
    if a.hasta: rs = [r for r in rs if r["Fecha de publicación"] <= a.hasta]
    if a.plataforma: rs = [r for r in rs if r["Plataforma"] == a.plataforma]
    if a.estado: rs = [r for r in rs if r["Estado"] in a.estado.split(",")]
    if a.content: rs = [r for r in rs if r["Content ID"] == a.content]
    if a.pendientes: rs = [r for r in rs if r["Estado"] == "REVIEW"]
    if a.aprobados: rs = [r for r in rs if r["Aprobación"] in ("Aprobada","Simulada") and r["Estado"] != "CANCELLED"]
    if not a.con_test: rs = [r for r in rs if r["Tipo de registro"] == "REAL"]
    ocultos = 0 if a.con_test else sum(r["Tipo de registro"] == "TEST" for r in e.cal)
    rs = sorted(rs, key=lambda r: (r["Fecha de publicación"], r["Hora"]))
    ex = {}
    if a.pendientes:
        en = {r["Content ID"] for r in e.cal}; ap = {x["Content ID"] for x in e.dec if x["Tipo"] == "Aprobación de pieza"}
        ex["piezas_terminadas_sin_aprobar_ni_fecha"] = sorted({x["Content ID"] for x in e.ej if x["Etapa"] == ETAPAS[8] and x["Resultado"] == "OK"} - en - ap - (set() if a.con_test else {x["Content ID"] for x in e.ej if x["Tipo de registro"] == "TEST"}))
    return {"total": len(rs), "publicaciones": [resumen(r) for r in rs], **ex, "pruebas_ocultas_en_todo_el_calendario": ocultos}
def o_semana(e, a):
    base = datetime.strptime(a.fecha, "%Y-%m-%d") if a.fecha else e.ahora
    ini = base - timedelta(base.weekday()); fin = ini + timedelta(6)
    rs = [r for r in e.cal if f"{ini:%Y-%m-%d}" <= r["Fecha de publicación"] <= f"{fin:%Y-%m-%d}" and (a.con_test or r["Tipo de registro"] == "REAL")]
    rs.sort(key=lambda r: (r["Fecha de publicación"], r["Hora"])); por = {}
    for r in rs: por[r["Estado"]] = por.get(r["Estado"], 0) + 1
    ids = {r["Publication ID"] for r in rs}
    return {"semana": f"{ini:%Y-%m-%d} a {fin:%Y-%m-%d}", "total": len(rs), "por_estado": por,
      "en_cola_del_publicador": [r["Publication ID"] for r in rs if r["Estado"] == "QUEUED"],
      "confirmadas_por_una_plataforma": [r["Publication ID"] for r in rs if r["Estado"] in ("SCHEDULED","PUBLISHED")],
      "solo_en_el_calendario_interno": [r["Publication ID"] for r in rs if r["Estado"] not in ("QUEUED","SCHEDULED","PUBLISHED","CANCELLED")],
      "pendientes_de_aprobacion": [r["Publication ID"] for r in rs if r["Estado"] == "REVIEW"],
      "conflictos": [c for c in conflictos(e) if ids & set(c["publicaciones"])], "duplicados": [d for d in duplicados(e) if ids & set(d["publicaciones"])],
      "detalle": [resumen(r) for r in rs]}
def o_problemas(e, a):
    falt = []
    for r in e.cal:
        if r["Estado"] in CERRADOS: continue
        for c in revisar(e, r):
            if c["revision"] in ("Archivo multimedia","Portada","Caption","Metadata","Carpeta del paquete") and not c["ok"]: falt.append({"publicacion":r["Publication ID"],"problema":c["detalle"]})
    venc = [r["Publication ID"] for r in e.cal if r["Estado"] not in CERRADOS and cuando(r) and cuando(r) < e.ahora]
    return {"conflictos": conflictos(e), "duplicados": duplicados(e), "archivos_faltantes": falt, "fechas_vencidas": venc}

def o_programar(e, a):
    base = e.pub(a.desde_pub) if a.desde_pub else None
    if not base and not a.datos: raise Alto("Usar --desde-pub (copiar una publicación del mismo contenido) o --datos (JSON con las columnas).")
    r = {c: "" for c in COL}
    if base: r.update({c: base[c] for c in ["Content ID","Tipo de registro","Título","Versión del contenido","Idea de origen","ID producción","Campaña","Objetivo","Guía interactiva","Archivo multimedia","Portada"]})
    if a.datos: r.update({k: v for k, v in json.loads(leer(a.datos)).items() if k in COL})
    if a.caption: r["Caption"] = leer(a.caption).strip()
    r["Plataforma"] = a.plataforma; r["Formato"] = a.formato; r["Cuenta de destino"] = a.cuenta
    cid = r["Content ID"]
    if not re.fullmatch(PRE+r"-\d{4}|TEST-\d{4}", cid): raise Alto("Content ID no válido.")
    r["Tipo de registro"] = "TEST" if cid.startswith("TEST") else "REAL"
    if r["Tipo de registro"] == "TEST" and a.cuenta != "SIMULADA": raise Alto("Un TEST solo usa la cuenta SIMULADA.")
    if r["Tipo de registro"] == "REAL" and a.cuenta == "SIMULADA": raise Alto("La cuenta SIMULADA es solo para TEST.")
    if r["Tipo de registro"] == "REAL" and UNICA and UNICA.get(a.plataforma) != a.cuenta: raise Alto("En esta fase solo se publica en Instagram, en la cuenta "+UNICA[M.red]+".")
    prev = [x for x in e.cal if x["Content ID"] == cid and x["Plataforma"] == a.plataforma]
    viva = [x for x in prev if x["Estado"] != "CANCELLED"]
    if viva and not a.repetir: raise Alto(f"Duplicado: {cid} ya está en {a.plataforma} como {viva[0]['Publication ID']} ({viva[0]['Estado']}, {viva[0]['Fecha de publicación']} {viva[0]['Hora']}). Para cambiar la fecha, usar reprogramar.")
    if a.formato not in FORMATOS[a.plataforma]: raise Alto(f"{a.formato} no va en {a.plataforma}. Opciones: {', '.join(sorted(FORMATOS[a.plataforma]))}.")
    if a.formato != "Texto" and not drive_id(r["Archivo multimedia"]): raise Alto(f"{cid} no tiene archivo multimedia final. Se queda en 02_Produccion hasta tenerlo.")
    if not r["Caption"].strip(): raise Alto("Falta el caption de esta plataforma.")
    leer_dt(e, a.fecha, a.hora); r["Fecha de publicación"], r["Hora"], r["Zona horaria"] = a.fecha, a.hora, ZONA
    r["Publication ID"] = f"{cid}-{COD[a.plataforma]}-{len(prev)+1:02d}"
    r["_f"] = max([x["_f"] for x in e.cal] or [1]) + 1
    r.update({"Estado":"REVIEW","Aprobación":"Pendiente","Responsable de aprobación":APR,"Intentos":"0","Programación":INTERNO,
      "Versión del contenido": r["Versión del contenido"] or "1", "Versión de la metadata":"1",
      "Siguiente acción":"Registrar la autorización de la idea aprobada y validar el paquete"})
    e.cal.append(r); ch = conflictos(e, r)
    if any(c["tipo"] == "choque" for c in ch): raise Alto(f"Choque de horario: {json.dumps(ch, ensure_ascii=False)}")
    if a.carpeta: r["Carpeta del paquete"] = "https://drive.google.com/drive/folders/"+a.carpeta
    if a.caption_id: r["Archivo del caption"] = f"https://drive.google.com/file/d/{a.caption_id}/view"
    if a.metadata_id: r["Metadata vigente"] = f"https://drive.google.com/file/d/{a.metadata_id}/view"
    if not (a.carpeta and a.caption_id):
        return {"paso":"1 de 3: crear en Drive y repetir la orden con --carpeta y --caption-id","publicacion":r["Publication ID"],"avisos":ch,
          "drive":[{"accion":"crear la carpeta del paquete", **carpeta(r)},{"accion":"crear caption_v1.txt en esa carpeta","contenido":r["Caption"]}]}
    if not a.metadata_id:
        return {"paso":"2 de 3: crear la metadata y repetir la orden agregando --metadata-id","publicacion":r["Publication ID"],"avisos":ch,"drive":[guardar_meta(e, r, "Primera versión del paquete")]}
    return {"paso":"3 de 3: escribir en Sheets","publicacion":r["Publication ID"],"avisos":ch,"cambios":[*e.fila_cal(r),
      e.fila_ej(**{"Tipo de registro":r["Tipo de registro"],"Content ID":cid,"Publication ID":r["Publication ID"],"Etapa":ETAPAS[9],"Acción":f"Se registró en el calendario interno para {a.plataforma}, {a.fecha} {a.hora}","Estado nuevo":"REVIEW","Archivo o enlace":r["Carpeta del paquete"],"Siguiente acción":r["Siguiente acción"]})]}

def o_aprobar(e, a):
    cambios = []; drive = []; det = []; av = []
    if a.modo == "REAL" and not a.cita: raise Alto("Una aprobación real necesita --cita con las palabras exactas del responsable en el chat.")
    for pid in a.pub.split(","):
        r = e.pub(pid); exigir_abierta(r); test = r["Tipo de registro"] == "TEST"
        if test != (a.modo == "SIMULADA"): raise Alto(f"{pid}: un TEST se aprueba en modo SIMULADA y un contenido real en modo REAL.")
        ant = r["Estado"]; h = huella(r); t = f"{r['Fecha de publicación']} {r['Hora']}"
        r.update({"Aprobación":"Simulada" if test else "Aprobada","Fecha de aprobación":e.sello(),"Versión aprobada del contenido":r["Versión del contenido"],
          "Huella aprobada":h,"Destino autorizado":destino(r),"Fecha y hora autorizadas":t,"Estado":"APPROVED","Programación":INTERNO,"Validación":"","Siguiente acción":"Validar el paquete"})
        subir_meta(r); drive.append(guardar_meta(e, r, "Aprobación registrada")); det.append(pid)
        cambios += [*e.fila_cal(r), e.fila_dec(**{"Decisión":("Aprobación SIMULADA para una prueba. No es una aprobación del responsable" if test else f"Aprobó: «{a.cita}»"),"Quién":"Claude (prueba)" if test else APR,"Aplica a":pid,"Origen":"Prueba de la Fase B" if test else "Mensaje en el chat","Tipo":"Aprobación","Content ID":r["Content ID"],"Publication ID":pid,"Versión del contenido":r["Versión del contenido"],"Huella aprobada":h,"Destinos autorizados":f"{destino(r)} | {t}","Modo":a.modo}),
          e.fila_ej(**{"Tipo de registro":r["Tipo de registro"],"Content ID":r["Content ID"],"Publication ID":pid,"Acción":"Aprobación "+("simulada" if test else "final de "+APR)+f" de la versión {r['Versión del contenido']}","Estado anterior":ant,"Estado nuevo":"APPROVED","Siguiente acción":"Validar el paquete"})]
    return {"aprobadas":det,"drive":drive,"cambios":cambios,"avisos":av}
def o_aprobar_contenido(e, a):
    """Aprobación de una pieza que todavía no tiene fecha ni plataforma."""
    test = a.content.startswith("TEST")
    if test != (a.modo == "SIMULADA"): raise Alto("Un TEST se aprueba en modo SIMULADA y un contenido real en modo REAL.")
    if a.modo == "REAL" and not a.cita: raise Alto("Falta --cita con las palabras del responsable.")
    return {"cambios":[e.fila_dec(**{"Decisión":"Aprobación SIMULADA de la pieza, sin destino" if test else f"Aprobó la pieza: «{a.cita}»","Quién":"Claude (prueba)" if test else APR,"Aplica a":a.content,"Origen":"Prueba" if test else "Mensaje en el chat","Tipo":"Aprobación de pieza","Content ID":a.content,"Versión del contenido":a.version,"Destinos autorizados":"Ninguno todavía","Modo":a.modo}),
      e.fila_ej(**{"Tipo de registro":"TEST" if test else "REAL","Content ID":a.content,"Acción":f"Pieza aprobada en su versión {a.version}, sin destino","Siguiente acción":"Preguntar plataforma, cuenta, fecha y hora"})]}

def o_validar(e, a):
    r = e.pub(a.pub); exigir_abierta(r)
    if r["Estado"] == "FAILED" and not a.no_publicada: raise Alto(f"{a.pub} falló. Antes de reintentar, comprobar en Instagram que no se publicó y repetir con --no-publicada.")
    c = revisar(e, r); mal = [x for x in c if not x["ok"]]; ant = r["Estado"]; nom = [x["revision"] for x in mal]
    cambio = r["Huella aprobada"] and any(n in nom for n in ("Contenido sin cambios","Versión aprobada","Destino autorizado"))
    if not mal: r.update({"Estado":"READY","Siguiente acción":"Prueba terminada: no se publica" if r["Tipo de registro"]=="TEST" else "Esperar al publicador","Último error":""})
    elif cambio:
        r.update({"Estado":"REVIEW","Aprobación":"Pendiente","Versión aprobada del contenido":"","Fecha de aprobación":"","Huella aprobada":"","Destino autorizado":"","Fecha y hora autorizadas":"","Siguiente acción":"El contenido o el destino cambió: El responsable debe aprobar otra vez"})
    else:
        if ant in ("READY","QUEUED","FAILED"): r["Estado"] = "APPROVED"
        r["Siguiente acción"] = ("Resolver: " + "; ".join(nom)) if ant != "REVIEW" else "El responsable revisa y aprueba. Además falta: " + "; ".join(n for n in nom if n not in ("Aprobación registrada","Versión aprobada","Contenido sin cambios","Destino autorizado","Fecha autorizada"))
    r["Programación"] = INTERNO
    r["Validación"] = f"{e.sello()}: " + (f"{len(c)} de {len(c)} bien" if not mal else f"{len(c)-len(mal)} de {len(c)}. Falla: " + "; ".join(nom))
    return {"publicacion":a.pub,"lista":not mal,"estado":r["Estado"],"revisiones":c,"cambios":[*e.fila_cal(r),e.fila_ej(**{"Tipo de registro":r["Tipo de registro"],"Content ID":r["Content ID"],"Publication ID":a.pub,"Acción":"Validación automática del paquete","Estado anterior":ant,"Estado nuevo":r["Estado"],"Resultado":"OK" if not mal else "BLOQUEADO","Error":"; ".join(x["detalle"] for x in mal),"Archivo o enlace":r["Metadata vigente"],"Siguiente acción":r["Siguiente acción"]})]}

def o_reprogramar(e, a):
    r = e.pub(a.pub); exigir_abierta(r); h = a.hora or r["Hora"]; leer_dt(e, a.fecha, h)
    antes = f"{r['Fecha de publicación']} {r['Hora']}"; ant = r["Estado"]
    if antes == f"{a.fecha} {h}": raise Alto("Ya está en esa fecha y hora.")
    r["Fecha de publicación"], r["Hora"] = a.fecha, h; ch = conflictos(e, r)
    if any(c["tipo"] == "choque" for c in ch): raise Alto(f"Choque de horario: {json.dumps(ch, ensure_ascii=False)}")
    if r["Aprobación"] in ("Aprobada","Simulada"): r["Fecha y hora autorizadas"] = f"{a.fecha} {h}"
    if ant in ("READY","QUEUED"): r["Estado"] = "APPROVED"
    r["Programación"] = INTERNO; r["Validación"] = ""; r["Siguiente acción"] = "Validar el paquete" if r["Estado"] == "APPROVED" else r["Siguiente acción"]
    subir_meta(r); dr = [mover(r), guardar_meta(e, r, f"Cambio de fecha: de {antes} a {a.fecha} {h}")]
    return {"publicacion":a.pub,"antes":antes,"ahora":f"{a.fecha} {h}","avisos":ch,"nota":"La orden del responsable autoriza la fecha nueva. El contenido no se aprueba otra vez.",
      "drive":dr,
      "cambios":[*e.fila_cal(r),e.fila_ej(**{"Tipo de registro":r["Tipo de registro"],"Content ID":r["Content ID"],"Publication ID":a.pub,"Acción":f"Reprogramada: de {antes} a {a.fecha} {h}"+(f". Motivo: {a.motivo}" if a.motivo else ""),"Estado anterior":ant,"Estado nuevo":r["Estado"],"Archivo o enlace":r["Carpeta del paquete"],"Siguiente acción":r["Siguiente acción"]})]}
def o_cancelar(e, a):
    r = e.pub(a.pub); exigir_abierta(r); ant = r["Estado"]; subir_meta(r)
    r.update({"Estado":"CANCELLED","Programación":INTERNO,"Siguiente acción":"Ninguna. El paquete se conserva","Validación":""}); dr = [guardar_meta(e, r, f"Cancelada. {a.motivo or ''}".strip())]
    return {"publicacion":a.pub,"nota":"Nada se borra. La carpeta se queda en su fecha.","drive":dr,
      "cambios":[*e.fila_cal(r),e.fila_ej(**{"Tipo de registro":r["Tipo de registro"],"Content ID":r["Content ID"],"Publication ID":a.pub,"Acción":"Cancelada"+(f". Motivo: {a.motivo}" if a.motivo else ""),"Estado anterior":ant,"Estado nuevo":"CANCELLED","Archivo o enlace":r["Carpeta del paquete"]})]}

def o_publicador(e, a):
    """Decide qué se publicaría. En esta versión solo simula."""
    if not a.simular: raise Alto(f"Esta herramienta no publica: lo hará el publicador de la Fase C. Publicación automática: {e.interruptor()}.")
    cuando_ = datetime.fromisoformat(a.reloj[:16]) if a.reloj else e.ahora; plan = []; no = []; cambios = []
    hechas = {(x["Publication ID"], m.group(1)) for x in e.ej if x["Resultado"] == "OK" and (m := re.match(r"SIMULACIÓN de publicación, prevista el (\d{4}-\d\d-\d\d \d\d:\d\d)", x["Acción"]))}
    for r in sorted(e.cal, key=lambda x: (x["Fecha de publicación"], x["Hora"])):
        pid = r["Publication ID"]; t = cuando(r); fuera = lambda m: no.append({"publicacion":pid,"motivo":m})
        if r["Tipo de registro"] == "TEST" and not a.incluir_test: fuera("Es TEST: excluida siempre"); continue
        if r["Estado"] not in ("READY","QUEUED"): fuera(f"Estado {r['Estado']}"); continue
        if r["ID externo"] or r["URL de publicación"]: fuera("Ya tiene respuesta de la plataforma"); continue
        if (pid, f"{t:%Y-%m-%d %H:%M}") in hechas: fuera("Ya se simuló para esa fecha: no se repite"); continue
        if t > cuando_: fuera(f"Todavía no es la hora ({t:%Y-%m-%d %H:%M})"); continue
        if cuando_ - t > timedelta(minutes=VENTANA_MIN): fuera("Se pasó la ventana de 2 horas: preguntar al responsable"); continue
        real = e.ahora; e.ahora = min(real, t - timedelta(minutes=1)); mal = [c for c in revisar(e, r) if not c["ok"]]; e.ahora = real
        if mal: fuera("No pasa la validación: " + "; ".join(c["detalle"] for c in mal)); continue
        plan.append({"publicacion":pid,"idempotencia":pid,"plataforma":r["Plataforma"],"cuenta":r["Cuenta de destino"],"multimedia":drive_id(r["Archivo multimedia"]),"caption":r["Caption"],"pasos_reales_en_fase_C":["marcar PUBLISHING","enviar con la integración autorizada","guardar ID y enlace","marcar PUBLISHED"]})
        cambios.append(e.fila_ej(**{"Tipo de registro":r["Tipo de registro"],"Content ID":r["Content ID"],"Publication ID":pid,"Acción":f"SIMULACIÓN de publicación, prevista el {t:%Y-%m-%d %H:%M}, con reloj {cuando_:%Y-%m-%d %H:%M}. No se envió nada y no hay ID externo","Estado anterior":r["Estado"],"Estado nuevo":r["Estado"],"Siguiente acción":r["Siguiente acción"]}))
    return {"simulacion":True,"reloj":f"{cuando_:%Y-%m-%d %H:%M}","interruptor":e.interruptor(),"se_publicarian":plan,"excluidas":no,"cambios":cambios}

def o_etapa(e, a):
    """Registra una etapa de producción ya guardada en Drive."""
    if a.etapa not in ETAPAS: raise Alto("Etapa no válida. Opciones: "+"; ".join(ETAPAS))
    i = drive_id(a.archivo); ok, d = ver_archivo(e, a.archivo, None, "Archivo de la etapa")
    ref = re.fullmatch(r"INV-\d{8}-P?\d+", a.archivo or "")
    if a.resultado == "OK" and not ok and not ref: raise Alto(f"{d}. La etapa no se registra como terminada.")
    prev = [x for x in e.ej if x["Content ID"] == a.content and x["Etapa"] == a.etapa and x["Resultado"] == "OK"]
    if a.resultado == "OK" and any(x["Archivo o enlace"] and (drive_id(x["Archivo o enlace"]) or x["Archivo o enlace"]) == (i or a.archivo) for x in prev): raise Alto("Esa etapa ya está registrada con ese mismo archivo.")
    test = a.content.startswith("TEST")
    c = [e.fila_ej(**{"Tipo de registro":"TEST" if test else "REAL","Content ID":a.content,"Etapa":a.etapa,"Acción":a.accion or (f"Versión nueva de la etapa ({len(prev)+1})" if prev else "Etapa terminada y guardada"),"Estado anterior":"IN_PRODUCTION","Estado nuevo":"IN_PRODUCTION","Resultado":a.resultado,"Error":a.error or "","Archivo o enlace":a.archivo or "","Siguiente acción":a.siguiente})]
    fila = next((n for n, f in enumerate(e.proy, 1) if f and f[0] == "Producción abierta" and len(f) > 1 and f[1].startswith(a.content)), None)
    hechas = sorted({x["Etapa"] for x in e.ej if x["Content ID"] == a.content and x["Etapa"] and x["Resultado"] == "OK"} | ({a.etapa} if a.resultado == "OK" else set()))
    if fila: c.append({"hoja":"Estado del proyecto","rango":f"'Estado del proyecto'!C{fila}:F{fila}","valores":[[f"IN_PRODUCTION. Terminadas: {', '.join(hechas)}",a.siguiente,e.proy[fila-1][4] if len(e.proy[fila-1])>4 else "",e.sello()]]})
    else: c.append({"hoja":"Estado del proyecto","rango":"primera fila vacía, columnas A:F","valores":[["Producción abierta",f"{a.content}: {a.titulo or ''}".strip(),f"IN_PRODUCTION. Terminadas: {', '.join(hechas)}",a.siguiente,a.carpeta or "",e.sello()]]})
    return {"cambios":c}
def o_recuperar(e, a):
    f = [x for x in e.ej if x["Content ID"] == a.content]; et = [x for x in f if x["Etapa"]]
    if not f: return {"content_id":a.content,"nota":"Sin filas en Ejecuciones. Mirar el Indice_de_produccion y la pestaña Producción de la Base de ideas."}
    ok = {x["Etapa"]: x for x in et if x["Resultado"] == "OK"}; ult = et[-1] if et else f[-1]; buenas = [x for x in et if x["Resultado"] == "OK"]
    base = max(buenas, key=lambda x: ETAPAS.index(x["Etapa"])) if buenas else ult
    falta = [s for s in ETAPAS if s not in ok]; idx = [ETAPAS.index(s) for s in ok]; pubs = [r for r in e.cal if r["Content ID"] == a.content]
    if ult["Resultado"] in ("ERROR","BLOQUEADO","PENDIENTE"): sig = ult["Siguiente acción"]
    elif pubs: sig = "Ya está en el Calendario: seguir la siguiente acción de cada publicación"
    else: sig = base["Siguiente acción"]
    if pubs: falta = []
    return {"content_id":a.content,"ultima_etapa_terminada":base["Etapa"],"terminadas":{k:v["Archivo o enlace"] for k,v in sorted(ok.items())},
      "saltadas":[s for s in falta if idx and ETAPAS.index(s) < max(idx)],"etapa_siguiente":next((s for s in falta if not idx or ETAPAS.index(s) > max(idx)), None),
      "siguiente_accion":sig,"nota_mas_reciente":f[-1]["Siguiente acción"] if f[-1]["Siguiente acción"] != sig and not pubs else None,"resolver_primero":ult["Error"] if ult["Resultado"] in ("ERROR","BLOQUEADO","PENDIENTE") else None,
      "publicaciones":[resumen(r) for r in pubs]}
def o_nuevo(e, a):
    n = [int(x["Content ID"].split("-")[1]) for x in e.cal+e.ej if re.fullmatch(PRE+r"-\d{4}", x["Content ID"])]
    k = next((i for i, f in enumerate(e.proy, 1) if len(f) > 2 and f[1] == "Próximo Content ID"), None)
    if not k: raise Alto("Falta la fila «Próximo Content ID» en Estado del proyecto.")
    m = max([int(e.proy[k-1][2].split("-")[1])-1] + n) + 1
    if a.idea and any(x["Idea de origen"] == a.idea and x["Tipo de registro"] == "REAL" for x in e.cal): raise Alto(f"{a.idea} ya tiene una pieza en el Calendario.")
    return {"content_id":f"{PRE}-{m:04d}","drive":[{"accion":"crear carpeta en 02_Produccion","nombre":f"{PRE}-{m:04d}_[tema]"}],"cambios":[{"hoja":"Estado del proyecto","rango":f"'Estado del proyecto'!C{k}","valores":[[f"{PRE}-{m+1:04d}"]]}]}

def armar(salida, ahora, rutas):
    """Junta en un estado.json las respuestas guardadas de get_values y de Drive."""
    d = {"ahora": ahora, "archivos": []}; m = {"Calendario":"calendario","Ejecuciones":"ejecuciones","Decisiones":"decisiones","Listas":"listas","Estado del proyecto":"proyecto"}
    for x in rutas:
        j = json.loads(leer(x)); h = str(j.get("range","")).split("!")[0].strip("'")
        if h in m: d[m[h]] = j
        elif "files" in j or "id" in j: d["archivos"].append(j)
        else: raise Alto(f"No reconozco {x}.")
    falta = [k for k in m.values() if k not in d]
    if falta: raise Alto("Faltan pestañas: " + ", ".join(falta))
    with open(salida, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
    return {"estado": salida, "archivos_de_drive": len(Estado(d).archivos)}

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["armar"]:
        try: print(json.dumps({"ok":True, **armar(argv[1], argv[2], argv[3:])}, ensure_ascii=False)); return 0
        except (Alto, IndexError, OSError, ValueError) as x: print(json.dumps({"ok":False,"motivo":f"{x}. Uso: calendario.py armar estado.json AAAA-MM-DDTHH:MM respuesta1.json ..."}, ensure_ascii=False)); return 2
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("archivo_estado", metavar="estado.json"); s = p.add_subparsers(dest="orden", required=True)
    def c(n, f, *ops):
        q = s.add_parser(n, help=(f.__doc__ or "").split("\n")[0]); q.set_defaults(f=f)
        for o in ops:
            nom, kw = (o, {}) if isinstance(o, str) else o; q.add_argument(nom, **kw)
    R = {"required":True}; B = {"action":"store_true"}; P = ("--plataforma", {"choices":list(COD),"required":True}); M = ("--modo", {"choices":["REAL","SIMULADA"],"required":True})
    c("fecha", o_fecha, "texto")
    c("consultar", o_consultar, "--desde","--hasta",("--plataforma",{"choices":list(COD)}),"--estado","--content",("--pendientes",B),("--aprobados",B),("--con-test",B))
    c("semana", o_semana, "--fecha", ("--con-test",B)); c("problemas", o_problemas)
    c("programar", o_programar, "--desde-pub","--datos","--caption",P,("--formato",R),("--cuenta",R),("--fecha",R),("--hora",R),"--carpeta","--caption-id","--metadata-id",("--repetir",B))
    c("aprobar", o_aprobar, ("--pub",R), M, "--cita"); c("aprobar-contenido", o_aprobar_contenido, ("--content",R),("--version",R), M, "--cita")
    c("validar", o_validar, ("--pub",R),("--no-publicada",B)); c("reprogramar", o_reprogramar, ("--pub",R),("--fecha",R),"--hora","--motivo"); c("cancelar", o_cancelar, ("--pub",R),"--motivo")
    c("publicador", o_publicador, ("--simular",B),"--reloj",("--incluir-test",B))
    c("etapa", o_etapa, ("--content",R),("--etapa",R),"--archivo",("--siguiente",R),"--accion","--titulo","--carpeta","--error",("--resultado",{"choices":["OK","ERROR","BLOQUEADO","PENDIENTE"],"default":"OK"}))
    c("recuperar", o_recuperar, ("--content",R)); c("nuevo", o_nuevo, "--idea")
    a = p.parse_args(argv)
    try: out = {"ok":True, **a.f(Estado(json.loads(leer(a.archivo_estado))), a)}; cod = 0
    except Alto as x: out = {"ok":False,"motivo":str(x),"cambios":[]}; cod = 2
    print(json.dumps(out, ensure_ascii=False, indent=1)); return cod
if __name__ == "__main__": sys.exit(main())
