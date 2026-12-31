#!/usr/bin/env python3
"""Pruebas del script con datos inventados. No toca Drive ni Sheets."""
import copy, contextlib, io, json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calendario as C
C.UNICA = {}  # las pruebas de la Fase B usan una cuenta inventada; la clase FaseC activa la regla real
V, P, K, M, F, D4, D5 = ("v"*28, "p"*28, "k"*28, "m"*28, "f"*28, "d"*28, "e"*28)
def fila(**k):
    b = {"Publication ID":"DEMO-0001-IG-01","Content ID":"DEMO-0001","Tipo de registro":"REAL","Título":"T","Plataforma":"Instagram","Cuenta de destino":"cuenta.demo","Formato":"Reel","Fecha de publicación":"2027-01-04","Hora":"09:00","Zona horaria":C.ZONA,"Estado":"REVIEW","Aprobación":"Pendiente","Responsable de aprobación":"Nombre Apellido","Versión del contenido":"1","Caption":"Hola","CTA":"Síguenos","Hashtags":"#a","Carpeta del paquete":F,"Archivo multimedia":V,"Portada":P,"Archivo del caption":K,"Metadata vigente":M,"Versión de la metadata":"1"}
    b.update(k); return [b.get(c,"") for c in C.COL]
def base(*fs):
    return {"ahora":"2026-12-25T12:30","calendario":{"values":[C.COL]+list(fs)},"ejecuciones":{"values":[C.EJ]},"decisiones":{"values":[C.DEC]},
     "listas":{"values":[[]]+[["","",p,c,"cuenta.demo","Conectada"] for p, c in C.COD.items()]},"proyecto":{"values":[["Contador","Próximo Content ID","DEMO-0007"],["Interruptor","Publicación automática","APAGADA"]]},
     "archivos":{V:{"title":"v.mp4","mimeType":"video/mp4","fileSize":"900"},P:{"title":"p.jpg","mimeType":"image/jpeg","fileSize":"90"},K:{"title":"c.txt","mimeType":"text/plain","fileSize":"4","parentId":F},M:{"title":"metadata_v1.json","mimeType":"application/json","fileSize":"99","parentId":F},
      F:{"title":"0900_Instagram_DEMO-0001","parentId":D4},D4:{"title":"2027-01-04"},D5:{"title":"2027-02-04"}}}
def run(d, *a):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t: json.dump(d, t)
    o = io.StringIO()
    with contextlib.redirect_stdout(o): C.main([t.name, *a])
    os.unlink(t.name); return json.loads(o.getvalue())
def aplicar(d, res):
    d = copy.deepcopy(d); m = {"Calendario":"calendario","Ejecuciones":"ejecuciones","Decisiones":"decisiones"}
    for c in res["cambios"]:
        if c["hoja"] not in m: continue
        v = d[m[c["hoja"]]]["values"]; ini = c["rango"].split("!")[1].split(":")[0]; f = int("".join(x for x in ini if x.isdigit())); k = 0
        for x in ini:
            if x.isalpha(): k = k*26 + ord(x) - 64
        while len(v) < f: v.append([])
        v[f-1] += [""] * (k - 1 + len(c["valores"][0]) - len(v[f-1]))
        for i, x in enumerate(c["valores"][0]): v[f-1][k-1+i] = M if str(x).startswith("<<ENLACE") else x
    for x in res.get("drive", []):
        if x.get("nombre","").startswith("metadata"): d["archivos"][M]["title"] = x["nombre"]
        if x["accion"].startswith("mover"): d["archivos"][F] = {"title":x["nombre"],"parentId":D5}
    return d
def g(d, pid, col): return next(x for x in C.Estado(d).cal if x["Publication ID"] == pid)[col]
OKC = ("--modo","REAL","--cita","Apruebo este video")
class T(unittest.TestCase):
    def lista(s):
        d = base(fila()); d = aplicar(d, run(d,"aprobar","--pub","DEMO-0001-IG-01",*OKC)); return aplicar(d, run(d,"validar","--pub","DEMO-0001-IG-01"))
    def test_ciclo(s):
        d = s.lista(); s.assertEqual(g(d,"DEMO-0001-IG-01","Estado"),"READY")
        r = run(d,"publicador","--simular","--reloj","2027-01-04T09:01"); s.assertEqual(len(r["se_publicarian"]),1)
        d = aplicar(d, r); s.assertEqual(g(d,"DEMO-0001-IG-01","Estado"),"READY"); s.assertEqual(g(d,"DEMO-0001-IG-01","ID externo"),"")
        s.assertEqual(run(d,"publicador","--simular","--reloj","2027-01-04T09:02")["se_publicarian"],[])
    def test_horas_publicador(s):
        d = s.lista(); s.assertEqual(run(d,"publicador","--simular","--reloj","2027-01-04T08:59")["se_publicarian"],[])
        s.assertIn("ventana",run(d,"publicador","--simular","--reloj","2027-01-04T11:01")["excluidas"][0]["motivo"])
    def test_real_apagado(s): s.assertFalse(run(s.lista(),"publicador")["ok"])
    def test_sin_aprobar(s):
        r = run(base(fila()),"validar","--pub","DEMO-0001-IG-01"); s.assertFalse(r["lista"]); s.assertEqual(r["estado"],"REVIEW")
    def test_aprobar_sin_cita(s): s.assertFalse(run(base(fila()),"aprobar","--pub","DEMO-0001-IG-01","--modo","REAL")["ok"])
    def test_real_no_simulada(s): s.assertFalse(run(base(fila()),"aprobar","--pub","DEMO-0001-IG-01","--modo","SIMULADA")["ok"])
    def test_cambio_contenido(s):
        for col, val in (("Caption","Otro"),("Archivo multimedia",P),("Cuenta de destino","otra")):
            d = s.lista(); d["calendario"]["values"][1][C.COL.index(col)] = val
            r = run(d,"validar","--pub","DEMO-0001-IG-01"); s.assertEqual(r["estado"],"REVIEW",col); s.assertEqual(g(aplicar(d,r),"DEMO-0001-IG-01","Aprobación"),"Pendiente")
    def test_reprogramar(s):
        d = s.lista(); r = run(d,"reprogramar","--pub","DEMO-0001-IG-01","--fecha","2027-02-04"); s.assertEqual(r["ahora"],"2027-02-04 09:00")
        s.assertEqual(r["drive"][0]["ruta"][2:],["02_Febrero","2027-02-04"]); s.assertEqual(r["drive"][1]["nombre"],"metadata_v3.json")
        d = aplicar(d,r); s.assertEqual(g(d,"DEMO-0001-IG-01","Estado"),"APPROVED"); s.assertTrue(run(d,"validar","--pub","DEMO-0001-IG-01")["lista"])
    def test_fecha_cambiada_a_mano(s):
        d = s.lista(); d["calendario"]["values"][1][C.COL.index("Hora")] = "10:00"; r = run(d,"validar","--pub","DEMO-0001-IG-01"); s.assertFalse(r["lista"]); s.assertEqual(r["estado"],"APPROVED")
    def test_pasado(s): s.assertFalse(run(s.lista(),"reprogramar","--pub","DEMO-0001-IG-01","--fecha","2026-12-24")["ok"])
    def test_cancelar(s):
        d = s.lista(); d = aplicar(d, run(d,"cancelar","--pub","DEMO-0001-IG-01")); s.assertEqual(g(d,"DEMO-0001-IG-01","Estado"),"CANCELLED")
        s.assertFalse(run(d,"reprogramar","--pub","DEMO-0001-IG-01","--fecha","2027-02-04")["ok"]); s.assertEqual(run(d,"publicador","--simular","--reloj","2027-01-04T09:01")["se_publicarian"],[])
    def test_faltantes(s):
        for f in (None, {"title":"v","mimeType":"video/mp4","fileSize":"1"}, {"title":"v","mimeType":"video/mp4","fileSize":"900","trashed":True}, {"title":"v","mimeType":"application/pdf","fileSize":"900"}):
            d = s.lista(); d["archivos"][V] = f; r = run(d,"validar","--pub","DEMO-0001-IG-01"); s.assertFalse(r["lista"]); s.assertEqual(r["estado"],"APPROVED")
        d = s.lista(); d["archivos"][V] = None; s.assertTrue(run(d,"problemas")["archivos_faltantes"]); s.assertEqual(run(d,"publicador","--simular","--reloj","2027-01-04T09:01")["se_publicarian"],[])
    def prog(s, d, *x, pl="TikTok", fo="Video corto", fe="2027-01-04", ho="12:00", cu="cuenta.demo", de="DEMO-0001-IG-01"):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as t: t.write("Texto")
        return run(d,"programar","--desde-pub",de,"--plataforma",pl,"--formato",fo,"--cuenta",cu,"--fecha",fe,"--hora",ho,"--caption",t.name,*x)
    def test_multiplataforma(s):
        d = base(fila()); r = s.prog(d); s.assertEqual(r["publicacion"],"DEMO-0001-TT-01"); s.assertNotIn("cambios",r); s.assertEqual(r["drive"][0]["nombre"],"1200_TikTok_DEMO-0001")
        q = s.prog(d,"--carpeta",F,"--caption-id",K); s.assertEqual(q["drive"][0]["contenido"]["package_folder_id"],F); s.assertNotIn("cambios",q)
        d = aplicar(d, s.prog(d,"--carpeta",F,"--caption-id",K,"--metadata-id",M)); s.assertEqual(g(d,"DEMO-0001-TT-01","Estado"),"REVIEW")
    def test_duplicado(s): s.assertIn("Duplicado",s.prog(base(fila()),pl="Instagram",fo="Reel")["motivo"])
    def test_numero_tras_cancelar(s): s.assertEqual(s.prog(base(fila(Estado="CANCELLED")),pl="Instagram",fo="Reel")["publicacion"],"DEMO-0001-IG-02")
    def test_choque(s):
        d = base(fila(), fila(**{"Publication ID":"DEMO-0002-TT-01","Content ID":"DEMO-0002","Plataforma":"TikTok","Archivo multimedia":P})); s.assertIn("Choque",s.prog(d,ho="09:00")["motivo"]); s.assertEqual(s.prog(d,ho="09:30")["avisos"][0]["minutos"],30)
    def test_formato(s): s.assertFalse(s.prog(base(fila()),fo="Reel")["ok"])
    def test_test_cuenta(s): s.assertFalse(s.prog(base(fila(**{"Publication ID":"TEST-0009-IG-01","Content ID":"TEST-0009","Tipo de registro":"TEST"})),de="TEST-0009-IG-01")["ok"])
    def test_test_excluido(s):
        d = base(fila(**{"Publication ID":"TEST-0009-IG-01","Content ID":"TEST-0009","Tipo de registro":"TEST","Cuenta de destino":"SIMULADA"}))
        d["archivos"][F]["title"] = "0900_Instagram_TEST-0009"
        d = aplicar(d, run(d,"aprobar","--pub","TEST-0009-IG-01","--modo","SIMULADA")); d = aplicar(d, run(d,"validar","--pub","TEST-0009-IG-01")); s.assertEqual(g(d,"TEST-0009-IG-01","Estado"),"READY")
        s.assertEqual(run(d,"publicador","--simular","--reloj","2027-01-04T09:01")["se_publicarian"],[]); s.assertEqual(len(run(d,"publicador","--simular","--incluir-test","--reloj","2027-01-04T09:01")["se_publicarian"]),1)
        s.assertEqual(run(d,"consultar")["total"],0); s.assertEqual(run(d,"consultar","--con-test")["total"],1)
    def test_cuenta_ajena(s):
        C.UNICA = {"Instagram":"@marca.demo"}; s.addCleanup(setattr,C,"UNICA",{}); d = base(fila(**{"Cuenta de destino":"otra.cuenta"})); d["listas"]["values"][1][4] = "otra.cuenta"; d = aplicar(d, run(d,"aprobar","--pub","DEMO-0001-IG-01",*OKC)); s.assertFalse(run(d,"validar","--pub","DEMO-0001-IG-01")["lista"])
    def test_publicada_no_se_repite(s):
        d = s.lista(); d["calendario"]["values"][1][C.COL.index("ID externo")] = "123"; s.assertEqual(run(d,"publicador","--simular","--reloj","2027-01-04T09:01")["se_publicarian"],[])
    def test_id_repetido(s): s.assertFalse(run(base(fila(),fila()),"validar","--pub","DEMO-0001-IG-01")["ok"])
    def test_encabezados(s):
        d = base(fila()); d["calendario"]["values"][0] = ["X"]+C.COL[1:]; s.assertFalse(run(d,"consultar")["ok"])
    def test_semana(s):
        r = run(s.lista(),"semana","--fecha","2027-01-06"); s.assertEqual(r["semana"],"2027-01-04 a 2027-01-10"); s.assertEqual(r["solo_en_el_calendario_interno"],["DEMO-0001-IG-01"]); s.assertEqual(r["confirmadas_por_una_plataforma"],[])
    def test_fechas(s):
        for t, f in (("jueves 7","2027-01-07"),("martes 5 a las 9:00 a. m.","2027-01-05"),("viernes 8 a la misma hora","2027-01-08"),("el 31","2026-12-31")): s.assertEqual(run(base(),"fecha",t)["fecha"],f,t)
        s.assertFalse(run(base(),"fecha","jueves 8")["ok"]); s.assertFalse(run(base(),"fecha","lunes 5 de enero")["ok"]); s.assertEqual(run(base(),"fecha","lunes 9 a. m.")["fecha"],"2026-12-28"); s.assertEqual(run(base(),"fecha","el lunes 12:00 p. m.")["fecha"],"2026-12-28")
        for t, f, h in (("el lunes a las 9:00 a. m.","2026-12-28","09:00"),("mañana a las 12:00 p. m.","2026-12-26","12:00"),("mañana a las 9 de la mañana","2026-12-26","09:00"),("jueves 6 de la tarde","2026-12-31","18:00"),("4 de enero a las 18:00","2027-01-04","18:00"),("hoy 12:00 a. m.","2026-12-25","00:00"),("viernes","2027-01-01",None),("a las 9 de la mañana",None,"09:00")):
            r = run(base(),"fecha",t); s.assertEqual((r["fecha"],r["hora"]),(f,h),t)
    def test_etapas(s):
        d = base(); d["archivos"]["g"*28] = {"title":"g.md","mimeType":"text/markdown","fileSize":"50"}
        a = ("etapa","--content","DEMO-0001","--etapa","03 Guion","--archivo","g"*28,"--siguiente","Storyboard"); r = run(d,*a); s.assertTrue(r["ok"]); d = aplicar(d,r); s.assertFalse(run(d,*a)["ok"])
        q = run(d,"recuperar","--content","DEMO-0001"); s.assertEqual(q["etapa_siguiente"],"04 Storyboard y prompts"); s.assertEqual(q["saltadas"],["01 Investigación","02 Idea y hooks"])
        d1 = aplicar(d, run(d,"etapa","--content","DEMO-0001","--etapa","01 Investigación","--archivo","INV-20261225-05","--siguiente","Storyboard")); q = run(d1,"recuperar","--content","DEMO-0001"); s.assertEqual((q["ultima_etapa_terminada"],q["etapa_siguiente"]),("03 Guion","04 Storyboard y prompts"))
        s.assertFalse(run(d,"etapa","--content","DEMO-0001","--etapa","05 Audio","--archivo","z"*28,"--siguiente","x")["ok"])
        d = aplicar(d, run(d,"etapa","--content","DEMO-0001","--etapa","04 Storyboard y prompts","--siguiente","Repetir","--resultado","ERROR","--error","Falló")); q = run(d,"recuperar","--content","DEMO-0001"); s.assertEqual((q["ultima_etapa_terminada"],q["resolver_primero"],q["etapa_siguiente"]),("03 Guion","Falló","04 Storyboard y prompts"))
    def test_nuevo(s): r = run(base(),"nuevo"); s.assertEqual((r["content_id"],r["cambios"][0]["valores"]),("DEMO-0007",[["DEMO-0008"]]))
class U(unittest.TestCase):
    def test_paquete(s):
        for c in (lambda a: a[M].update(title="metadata_v9.json"), lambda a: a[M].update(parentId=D5), lambda a: a[F].update(trashed=True), lambda a: a[F].update(parentId=D5), lambda a: a[F].update(title="1000_Instagram_DEMO-0001"), lambda a: a[K].update(fileSize="77")):
            d = T.lista(T()); s.assertTrue(run(d,"validar","--pub","DEMO-0001-IG-01")["lista"]); c(d["archivos"]); s.assertFalse(run(d,"validar","--pub","DEMO-0001-IG-01")["lista"])
    def test_duplicado_antes(s): s.assertIn("Duplicado", run(base(fila()),"programar","--desde-pub","DEMO-0001-IG-01","--plataforma","Instagram","--formato","Reel","--cuenta","cuenta.demo","--fecha","2027-01-09","--hora","12:00")["motivo"])
    def test_simular_otra_fecha(s):
        d = T.lista(T()); d = aplicar(d, run(d,"publicador","--simular","--reloj","2027-01-04T09:01")); d = aplicar(d, run(d,"reprogramar","--pub","DEMO-0001-IG-01","--fecha","2027-02-04")); d = aplicar(d, run(d,"validar","--pub","DEMO-0001-IG-01"))
        r = run(d,"publicador","--simular","--reloj","2027-02-04T09:01"); s.assertEqual(len(r["se_publicarian"]),1); s.assertEqual(run(aplicar(d,r),"publicador","--simular","--reloj","2027-02-04T09:02")["se_publicarian"],[])
    def test_recuperar_calendario(s):
        d = T.lista(T()); q = run(d,"recuperar","--content","DEMO-0001"); s.assertEqual(q.get("saltadas"),[]); s.assertIn("Calendario", q["siguiente_accion"])
    def test_piezas_sin_fecha(s):
        d = base(); d["archivos"]["g"*28] = {"title":"g","mimeType":"text/plain","fileSize":"50"}; d = aplicar(d, run(d,"etapa","--content","DEMO-0003","--etapa","09 Control de calidad","--archivo","g"*28,"--siguiente","Aprobar"))
        s.assertEqual(run(d,"consultar","--pendientes")["piezas_terminadas_sin_aprobar_ni_fecha"],["DEMO-0003"]); d = aplicar(d, run(d,"aprobar-contenido","--content","DEMO-0003","--version","1","--modo","REAL","--cita","Apruebo este video")); s.assertEqual(run(d,"consultar","--pendientes")["piezas_terminadas_sin_aprobar_ni_fecha"],[])
    def test_no_pisa(s):
        r = run(base(fila()),"cancelar","--pub","DEMO-0001-IG-01"); celdas = [c["rango"] for c in r["cambios"] if c["hoja"]=="Calendario"]
        s.assertFalse(any(x.startswith("Calendario!A") and not x.startswith("Calendario!A"+chr(65)) and x[12].isdigit() for x in celdas)); s.assertNotIn("Hola", json.dumps([c["valores"] for c in r["cambios"]]))
    def test_archivos_lista(s):
        d = base(fila()); d["archivos"] = [{"files":[{"id":k, **v} for k, v in d["archivos"].items()]}]; r = run(d,"validar","--pub","DEMO-0001-IG-01"); s.assertTrue(next(c for c in r["revisiones"] if c["revision"]=="Archivo multimedia")["ok"])
IG = {"Instagram":"@marca.demo"}
class FaseC(unittest.TestCase):
    def setUp(s): C.UNICA = IG
    def tearDown(s): C.UNICA = {}
    def lista(s, **k):
        d = base(fila(**{"Cuenta de destino":"@marca.demo", **k}))
        for f in d["listas"]["values"][1:]:
            if f[2] == "Instagram": f[4] = "@marca.demo"
        d = aplicar(d, run(d,"aprobar","--pub","DEMO-0001-IG-01",*OKC)); return aplicar(d, run(d,"validar","--pub","DEMO-0001-IG-01"))
    def poner(s, d, col, v): d["calendario"]["values"][1][C.COL.index(col)] = v; return d
    def test_instagram_pasa(s): s.assertEqual(g(s.lista(),"DEMO-0001-IG-01","Estado"),"READY")
    def test_sin_conectar(s):
        d = s.lista(); d["listas"]["values"][1][5] = "Sin conectar"; s.assertFalse(run(d,"validar","--pub","DEMO-0001-IG-01")["lista"])
    def test_otra_red(s):
        d = base(fila(**{"Publication ID":"DEMO-0001-TT-01","Plataforma":"TikTok","Formato":"Video corto"})); m = [x["revision"] for x in run(d,"validar","--pub","DEMO-0001-TT-01")["revisiones"] if not x["ok"]]; s.assertIn("Plataforma",m)
    def test_programar_otra(s):
        for pl, fo, cu in (("TikTok","Video corto","@marca.demo"),("Instagram","Reel","@otra.cuenta"),("Instagram","Reel","@cuenta.demo")):
            s.assertIn("solo se publica en Instagram", T.prog(s, base(fila(**{"Content ID":"DEMO-0002","Publication ID":"DEMO-0002-IG-01","Estado":"CANCELLED"})), pl=pl, fo=fo, cu=cu, de="DEMO-0002-IG-01")["motivo"])
    def test_requisitos(s):
        for cambio in ({"mimeType":"image/png"},{"fileSize":str(9*C.MB)}):
            d = s.lista(Formato="Imagen", **{"Archivo multimedia":P,"Portada":""}) ; s.assertEqual(g(d,"DEMO-0001-IG-01","Estado"),"READY"); d["archivos"][P].update(cambio); s.assertFalse(run(d,"validar","--pub","DEMO-0001-IG-01")["lista"])
        d = s.lista(); d["archivos"][V]["fileSize"] = str(51*C.MB); s.assertFalse(run(d,"validar","--pub","DEMO-0001-IG-01")["lista"])
    def test_hashtags(s):
        d = base(fila(Caption=" ".join(f"#a{i}" for i in range(31)))); s.assertIn("Requisitos de Instagram",[x["revision"] for x in run(d,"validar","--pub","DEMO-0001-IG-01")["revisiones"] if not x["ok"]])
    def test_cola(s):
        d = s.poner(s.poner(s.lista(),"Estado","QUEUED"),"Programación",C.EN_COLA)
        s.assertEqual(run(d,"semana","--fecha","2027-01-04")["en_cola_del_publicador"],["DEMO-0001-IG-01"])
        r = run(d,"reprogramar","--pub","DEMO-0001-IG-01","--fecha","2027-02-04"); q = aplicar(d,r); s.assertEqual((g(q,"DEMO-0001-IG-01","Estado"),g(q,"DEMO-0001-IG-01","Programación")),("APPROVED",C.INTERNO))
        q = aplicar(d, run(d,"cancelar","--pub","DEMO-0001-IG-01")); s.assertEqual((g(q,"DEMO-0001-IG-01","Estado"),g(q,"DEMO-0001-IG-01","Programación")),("CANCELLED",C.INTERNO))
        q = aplicar(d, run(s.poner(copy.deepcopy(d),"Caption","Otro"),"validar","--pub","DEMO-0001-IG-01")); s.assertEqual(g(q,"DEMO-0001-IG-01","Estado"),"REVIEW")
    def test_publicando_no_se_toca(s):
        d = s.poner(s.lista(),"Estado","PUBLISHING")
        for o in (("reprogramar","--fecha","2027-02-04"),("cancelar",),("validar",)): s.assertFalse(run(d,o[0],"--pub","DEMO-0001-IG-01",*o[1:])["ok"])
    def test_fallida(s):
        d = s.poner(s.lista(),"Estado","FAILED"); s.assertIn("comprobar en Instagram",run(d,"validar","--pub","DEMO-0001-IG-01")["motivo"]); s.assertTrue(run(d,"validar","--pub","DEMO-0001-IG-01","--no-publicada")["lista"])
if __name__ == "__main__": unittest.main(verbosity=1)
