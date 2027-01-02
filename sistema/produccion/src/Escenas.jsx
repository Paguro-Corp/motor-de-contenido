// Escenas guiadas por datos. Cada tipo recibe `e` (la escena ya compilada: todos los tiempos en segundos).
// Usan los componentes aprobados de los dos videos piloto (base, ui y ui2). No hay textos fijos aquí.
import React from "react";
import { Img, staticFile, interpolate, Easing } from "remotion";
import { C, clamp, useT, useEntrada, Pop, FT, FX, claro, MARCA } from "./base.jsx";
const CL = MARCA.cliente;
import { Telefono, WAHeader, Burbuja, Chat, Notif, NotaVoz, Tarjeta, Escribe, WA } from "./ui.jsx";
import { Post, Metrica, Comentario, Editor } from "./ui2.jsx";

const Cabecera = ({ children, paso }) => (
  <div style={{ minHeight: 96, background: C.base, color: "#fff", display: "flex", alignItems: "center", padding: `14px 28px 14px ${paso ? 130 : 32}px`, fontSize: 32, fontWeight: 600, lineHeight: 1.2 }}>{children}</div>
);
const Fuente = ({ children }) => children ? <div style={{ position: "absolute", left: 32, right: 32, bottom: 20, fontSize: 23, color: "#5A6B80", fontFamily: FX, fontWeight: 500 }}>Fuente: {children}</div> : null;
const centro = (h, paso) => (paso ? 215 : 215 + Math.max(0, 760 - h) * 0.35);   // con número de paso, pegada arriba
const renglones = (txt, letras) => Math.ceil(txt.length / letras);
const aparece = (t, ta) => ({ opacity: interpolate(t, [ta, ta + 0.2], [0, 1], clamp), transform: `translateY(${interpolate(t, [ta, ta + 0.28], [26, 0], { ...clamp, easing: Easing.out(Easing.cubic) })}px)` });

// chat de WhatsApp: {nombre, sub?, foto?, mensajes: [{yo, texto, t, visto?}]}
const ChatWA = ({ e, a }) => (
  <Telefono op={a.opacity} y={a.y}>
    <WAHeader nombre={e.nombre} sub={e.sub} foto={e.foto} />
    <Chat>{e.mensajes.map((m, i) => <Burbuja key={i} t0={m.t} yo={m.yo} hora={m.hora} ancho={380} ticks={m.yo ? { azul: m.visto ?? 1e9 } : null}>{m.foto && <Img src={staticFile(m.foto)} style={{ width: 330, height: 230, objectFit: "cover", borderRadius: 12, display: "block", marginBottom: m.texto ? 8 : 0 }} />}{m.texto}</Burbuja>)}</Chat>
  </Telefono>
);

// teléfono en reposo con notificaciones que caen: {hora?, items: [{titulo, texto, t}]}
const Notificaciones = ({ e, a }) => (
  <div style={{ opacity: a.opacity }}>
    <Telefono y={a.y}>
      <div style={{ position: "absolute", inset: 0, background: `linear-gradient(180deg, ${C.azul}, ${C.base})`, display: "flex", justifyContent: "center" }}>
        <div style={{ marginTop: 40, color: "#fff", fontFamily: FT, fontWeight: 800, fontSize: 84 }}>{e.hora || "10:42"}</div>
      </div>
    </Telefono>
    {e.items.map((n, i) => <Notif key={i} t0={n.t} x={140} y={400 + i * 140} titulo={n.titulo} texto={n.texto} />)}
  </div>
);

// nota de voz del cliente sobre una escena de apoyo: {nombre, sticker, apoyo?: {titulo, lineas:[{texto,t}]}}
const NotaDeVoz = ({ e, a }) => {
  const t = useT();
  const h = 150 + (e.lineas || []).length * 92, y = 300;
  return (
    <div style={{ opacity: a.opacity }}>
      {e.titulo && (
        <Tarjeta y={y} h={h} dy={a.y}>
          <Cabecera>{e.titulo}</Cabecera>
          <div style={{ padding: "30px 36px", display: "flex", flexDirection: "column", gap: 20 }}>
            {(e.lineas || []).map((l, i) => t >= l.t && <div key={i} style={{ ...aparece(t, l.t), fontSize: 46, lineHeight: 1.55, fontWeight: 600, color: C.base }}>{l.texto}</div>)}
          </div>
        </Tarjeta>
      )}
      <NotaVoz t0={e.t0 + 0.15} t1={e.t1 - 0.1} y={e.titulo ? y + h + 50 : 500} foto={`stickers/${e.sticker || CL.clave + "_neutral"}.webp`} nombre={`${e.nombre || CL.nombre} · nota de voz`} />
    </div>
  );
};

// lista con marcas: {titulo, items: [{texto, t, estado: "si" | "no" | "punto"}], fuente?}
const Lista = ({ e, a }) => {
  const t = useT();
  const pocos = e.items.length <= 2, alto = pocos ? 160 : 112, h = Math.min(760, 150 + e.items.length * (alto + 20) + (e.fuente ? 50 : 0));
  const marca = { si: ["✓", C.azul], no: ["✕", C.rosa], punto: ["•", C.naranja] };
  return (
    <Tarjeta y={centro(h, e.paso)} h={h} op={a.opacity} dy={a.y}>
      <Cabecera paso={e.paso}>{e.titulo}</Cabecera>
      <div style={{ padding: "26px 34px", display: "flex", flexDirection: "column", gap: 20 }}>
        {e.items.map((l, i) => {
          const [s, col] = marca[l.estado || "punto"];
          return t >= l.t && (
            <div key={i} style={{ ...aparece(t, l.t), display: "flex", alignItems: "center", gap: 26, minHeight: alto }}>
              <div style={{ width: pocos ? 84 : 64, height: pocos ? 84 : 64, borderRadius: 42, background: col, color: "#fff", fontSize: pocos ? 50 : 38, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>{s}</div>
              <div style={{ fontSize: pocos ? 50 : 40, fontWeight: 600, color: C.base, lineHeight: 1.2 }}>{l.texto}</div>
            </div>
          );
        })}
      </div>
      <Fuente>{e.fuente}</Fuente>
    </Tarjeta>
  );
};

// cifra o fecha grande con fuente obligatoria: {valor, etiqueta, fuente, t}
const Cifra = ({ e, a }) => {
  const t = useT();
  return (
    <Tarjeta y={260} h={600} op={a.opacity} dy={a.y}>
      <div style={{ padding: "70px 50px 0", textAlign: "center" }}>
        {t >= e.t && <div style={{ fontFamily: FT, fontWeight: 800, fontSize: Math.min(190, 1150 / Math.max(4, e.valor.length)), color: C.azul, lineHeight: 1.05, transform: `scale(${Pop(t, e.t, 0.3)})` }}>{e.valor}</div>}
        <div style={{ marginTop: 36, fontSize: 42, fontWeight: 600, color: C.base, lineHeight: 1.25 }}>{e.etiqueta}</div>
      </div>
      <Fuente>{e.fuente}</Fuente>
    </Tarjeta>
  );
};

// calendario del mes: {titulo, primerDia (0 = lunes), dias, marcas: [{dia, t, texto?}], fuente?}
const Calendario = ({ e, a }) => {
  const t = useT();
  const celdas = [...Array(e.primerDia).fill(null), ...Array.from({ length: e.dias }, (_, i) => i + 1)];
  const nota = [...e.marcas].reverse().find((m) => m.texto && t >= m.t);
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y}>
      <Cabecera>{e.titulo}</Cabecera>
      <div style={{ padding: "22px 34px", display: "grid", gridTemplateColumns: "repeat(7, 1fr)", gap: 8, fontSize: 32, color: C.base, textAlign: "center" }}>
        {["L", "M", "M", "J", "V", "S", "D"].map((d, i) => <div key={"h" + i} style={{ color: "#5A6B80", fontWeight: 700, fontSize: 26 }}>{d}</div>)}
        {celdas.map((d, i) => {
          const m = d && e.marcas.find((x) => x.dia === d);
          const on = m && t >= m.t;
          return <div key={i} style={{ width: 74, height: 74, margin: "0 auto", borderRadius: 37, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: on ? 800 : 500, background: on ? C.fucsia : "transparent", color: on ? "#fff" : C.base, transform: on ? `scale(${Pop(t, m.t, 0.3) * 1.08})` : "none" }}>{d}</div>;
        })}
      </div>
      {nota && <div style={{ position: "absolute", left: 34, right: 34, bottom: e.fuente ? 62 : 28, ...aparece(t, nota.t), fontSize: 34, fontWeight: 700, color: C.fucsia, textAlign: "center" }}>{nota.texto}</div>}
      <Fuente>{e.fuente}</Fuente>
    </Tarjeta>
  );
};

// asistente de IA: {titulo?, pedido, t, respuestas: [{texto, t}]}
const Asistente = ({ e, a }) => {
  const t = useT();
  const h = Math.min(760, 180 + renglones(e.pedido, 28) * 48 + 32 + (e.respuestas || []).reduce((s, r) => s + renglones(r.texto, 32) * 47 + 50, 0));
  return (
    <Tarjeta y={centro(h, e.paso)} h={h} op={a.opacity} dy={a.y} fondo="#F7F8FA">
      <Cabecera paso={e.paso}>✦ {e.titulo || "Asistente de IA"}</Cabecera>
      <div style={{ padding: 28, display: "flex", flexDirection: "column", gap: 18, color: C.base }}>
        {t >= e.t && <div style={{ alignSelf: "flex-end", background: C.azul, color: "#fff", padding: "16px 22px", borderRadius: 20, maxWidth: 680, fontSize: 38, lineHeight: 1.25, transform: `scale(${Pop(t, e.t)})`, transformOrigin: "right", minHeight: renglones(e.pedido, 28) * 47 }}><Escribe texto={e.pedido} t0={e.t} t1={e.tEscrito} /></div>}
        {(e.respuestas || []).map((r, i) => t >= r.t && (
          <div key={i} style={{ background: "#fff", borderLeft: `7px solid ${C.naranja}`, borderRadius: 14, padding: "16px 22px", fontSize: 38, fontWeight: 600, lineHeight: 1.22, boxShadow: "0 2px 8px rgba(0,0,0,.08)", transform: `scale(${Pop(t, r.t)})`, transformOrigin: "left" }}>{r.texto}</div>
        ))}
      </div>
    </Tarjeta>
  );
};

// dos columnas: {izq: {titulo, texto, t}, der: {titulo, texto, t}}
const Comparacion = ({ e, a }) => {
  const t = useT();
  const col = (l, x, color) => (
    <Tarjeta x={x} y={250} w={400} h={600} op={a.opacity} dy={a.y}>
      <div style={{ height: 110, background: color, color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 36, fontWeight: 700, textAlign: "center", padding: "0 14px" }}>{l.titulo}</div>
      {l.foto && <Img src={staticFile(l.foto)} style={{ width: 400, height: 260, objectFit: "cover" }} />}
      {t >= l.t && <div style={{ ...aparece(t, l.t), padding: "30px 28px", fontSize: 38, fontWeight: 600, lineHeight: 1.25, color: C.base }}>{l.texto}</div>}
    </Tarjeta>
  );
  return <>{col(e.izq, 120, C.rosa)}{t >= e.der.t - 0.05 && col(e.der, 560, C.azul)}</>;
};

// foto con rótulo: {src, rotulo?, t?, pos?}  (sin rostros; nunca se presenta como prueba)
const FotoGrande = ({ e, a }) => {
  const t = useT();
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y} fondo="#000">
      <Img src={staticFile(e.src)} style={{ width: 820, height: 760, objectFit: "cover", objectPosition: e.pos || "center", transform: `scale(${interpolate(t, [e.t0, e.t1], [1, 1.12], clamp)})` }} />
      {e.rotulo && t >= e.t && <div style={{ position: "absolute", left: 28, bottom: 28, right: 28, background: claro(C.base, 0.88), color: "#fff", fontSize: 36, fontWeight: 600, padding: "16px 24px", borderRadius: 16, transform: `scale(${Pop(t, e.t)})`, transformOrigin: "left bottom" }}>{e.rotulo}</div>}
    </Tarjeta>
  );
};

// estados de WhatsApp o publicaciones que se van llenando: {titulo, items: [{texto, t, foto?}], publicado?: t}
const Publicaciones = ({ e, a }) => {
  const t = useT();
  const colores = [C.azul, C.fucsia, C.naranja, C.base];
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y}>
      <Cabecera paso={e.paso}>{e.titulo}</Cabecera>
      <div style={{ padding: 28, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 18 }}>
        {e.items.slice(0, 4).map((p, i) => (
          <div key={i} style={{ height: 294, borderRadius: 20, position: "relative", overflow: "hidden", border: t >= p.t ? "none" : "4px dashed #CBD2DC", background: t >= p.t ? colores[i % 4] : "#F1F4F8", transform: t >= p.t ? `scale(${Pop(t, p.t, 0.28)})` : "none" }}>
            {e.numeros && t < p.t && <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FT, fontWeight: 800, fontSize: 120, color: "#CBD2DC" }}>{i + 1}</div>}
            {t >= p.t && p.foto && <Img src={staticFile(p.foto)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />}
            {t >= p.t && <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, top: p.foto ? "auto" : 0, display: "flex", alignItems: "center", background: p.foto ? "rgba(30,41,62,.85)" : "transparent", padding: "16px 22px", color: "#fff", fontSize: 40, fontWeight: 700, lineHeight: 1.2 }}>{p.texto}</div>}
          </div>
        ))}
      </div>
    </Tarjeta>
  );
};

// métricas ilustrativas: {titulo, items: [{etiqueta, valor, ancho (0 a 1), t}], fuente?}
const Metricas = ({ e, a }) => (
  <Tarjeta y={240} h={640} op={a.opacity} dy={a.y}>
    <Cabecera>{e.titulo}</Cabecera>
    <div style={{ padding: "36px 40px 0" }}>{e.items.map((m, i) => <Metrica key={i} etiqueta={m.etiqueta} valor={m.valor} t0={m.t} ancho={m.ancho} color={[C.azul, C.fucsia, C.rosa][i % 3]} />)}</div>
    <Fuente>{e.fuente}</Fuente>
  </Tarjeta>
);

// publicación con comentarios: {usuario, foto, comentarios: [{usuario, texto, t}]}
const PublicacionConComentarios = ({ e, a }) => (
  <Telefono op={a.opacity} y={a.y}>
    <div style={{ position: "absolute", inset: 0, background: "#fff" }}>
      <Img src={staticFile(e.foto)} style={{ width: "100%", height: 320, objectFit: "cover" }} />
      <div style={{ padding: "18px", display: "flex", flexDirection: "column", gap: 18 }}>{e.comentarios.map((c, i) => <Comentario key={i} t0={c.t} usuario={c.usuario} texto={c.texto} />)}</div>
    </div>
  </Telefono>
);

// editor de video: {clips: [3 fotos], corte, subtitulos, listo}  (tiempos ya compilados)
const EditorVideo = ({ e, a }) => (
  <Tarjeta y={240} h={680} op={a.opacity} dy={a.y} fondo="#16181D"><Editor t0={e.t0} tFin={e.t1} clips={e.clips} tCorte={e.corte.t} tSubs={e.subtitulos.t} tListo={e.listo.t} sub={e.sub} sello={e.sello} /></Tarjeta>
);

// cierre según el objetivo: {accion: "seguir" | "like" | "compartir" | "guardar" | "comentar" | "escribir" | "visitar" | "agendar" | "comprar", t, palabra?, texto}
const Cierre = ({ e, a }) => {
  const t = useT();
  const hecho = t >= e.t + 0.45;
  const boton = { seguir: ["Seguir", "Siguiendo ✓"], like: ["♡ Me gusta", "♥ Me gusta"], compartir: ["➤ Compartir", "➤ Enviado"], guardar: ["Guardar", "Guardado ✓"], escribir: ["Escribir", "Mensaje enviado ✓"], visitar: ["Visitar", "Abriendo…"], agendar: ["Agendar", "Agendado ✓"], comprar: ["Comprar", "En tu carrito ✓"] }[e.accion];
  return (
    <div style={{ opacity: a.opacity }}>
      <Img src={staticFile("logo_dark.webp")} style={{ position: "absolute", left: 390, top: 215, width: 300 }} />
      <div style={{ position: "absolute", left: 130, top: 370, width: 820, background: "#fff", borderRadius: 34, padding: "40px 40px 44px", boxShadow: "0 30px 60px rgba(0,0,0,.4)", fontFamily: FX, transform: `translateY(${a.y}px)`, textAlign: "center" }}>
        <div style={{ fontSize: 44, fontWeight: 700, color: C.base, lineHeight: 1.2, textWrap: "balance" }}>{e.texto}</div>
        {boton
          ? <div style={{ marginTop: 34, display: "inline-block", background: e.color === "acento" ? C.fucsia : hecho ? (e.accion === "like" ? C.rosa : C.base) : C.azul, color: "#fff", fontSize: 48, fontWeight: 700, padding: "24px 74px", borderRadius: 24, transform: `scale(${t >= e.t ? Pop(t, e.t + 0.35, 0.28) : 1})` }}>{hecho ? boton[1] : boton[0]}</div>
          : <div style={{ marginTop: 34, background: "#EEF1F5", borderRadius: 40, padding: "24px 34px", fontSize: 46, fontWeight: 700, color: C.base, textAlign: "left" }}><Escribe texto={e.palabra || ""} t0={e.t} t1={e.t + 0.5} /></div>}
      </div>
    </div>
  );
};

// ---- Escenas nuevas del piloto PAG-0002 ----
const Aviso = ({ children }) => <div style={{ position: "absolute", left: 32, right: 32, bottom: 18, fontSize: 25, color: "#5A6B80", fontWeight: 500, textAlign: "center" }}>{children}</div>;

// dos cuentas de la misma lista: {titulo, izq:{etiqueta,valor}, der:{etiqueta,valor,t}, fuente}
const DosCuentas = ({ e, a }) => {
  const t = useT();
  const der = t >= e.der.t;
  const fila = (l, color, on, grande) => (
    <div style={{ margin: "0 36px 24px", borderRadius: 26, padding: "26px 32px 28px", background: on ? color : "#F1F4F8", border: on ? "4px solid transparent" : "4px dashed #CBD2DC", color: on ? "#fff" : "#5A6B80", transform: `scale(${on && grande ? Pop(t, e.der.t, 0.3) : 1})` }}>
      <div style={{ fontSize: 36, fontWeight: 600 }}>{l.etiqueta}</div>
      <div style={{ fontFamily: FT, fontWeight: 800, fontSize: grande ? 128 : 104, lineHeight: 1.1, letterSpacing: -2 }}>{on ? l.valor : "$ ?"}</div>
    </div>
  );
  return (
    <Tarjeta y={225} h={700} op={Math.max(a.opacity, t < 0.4 ? 1 : 0)} dy={a.y * 0.25}>
      <Cabecera>{e.titulo}</Cabecera>
      <div style={{ height: 34 }} />
      {fila(e.izq, C.azul, true, false)}
      {fila(e.der, C.fucsia, der, true)}
      <Fuente>{e.fuente}</Fuente>
    </Tarjeta>
  );
};

// chat del cliente con la nota de voz del cliente debajo
const ChatNota = ({ e, a }) => {
  const t = useT();
  return (
    <div style={{ opacity: a.opacity }}>
      <Tarjeta y={205} h={e.sin_nota ? 770 : 600} dy={a.y} fondo={WA.fondo}>
        <WAHeader nombre={e.titulo} sub="en línea" />
        <div style={{ padding: "26px 28px", display: "flex", flexDirection: "column", gap: 18 }}>
          {e.mensajes.map((m, i) => <Burbuja key={i} t0={m.t} yo={m.yo} hora={m.hora} ancho={560} ticks={m.yo ? { azul: m.t + 0.4 } : null}><span style={{ fontSize: 44 }}>{m.texto}</span></Burbuja>)}
          {e.fin && t >= e.fin.t && <div style={{ ...aparece(t, e.fin.t), alignSelf: "center", background: C.base, color: "#fff", fontSize: 32, fontWeight: 600, padding: "12px 28px", borderRadius: 999 }}>{e.fin.texto}</div>}
        </div>
      </Tarjeta>
      {!e.sin_nota && <NotaVoz t0={e.t0 + 0.05} t1={e.t1 - 0.1} y={840} foto={`stickers/${CL.clave}_neutral.webp`} nombre={`${e.nombre || CL.nombre} · nota de voz`} />}
    </div>
  );
};

// foto con fichas que se suman y fuente visible
const FotoDato = ({ e, a }) => {
  const t = useT();
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y} fondo="#fff">
      <div style={{ height: e.fuente ? 690 : 760, overflow: "hidden", position: "relative" }}>
        <Img src={staticFile(e.src)} style={{ width: 820, height: e.fuente ? 690 : 760, objectFit: "cover", objectPosition: "50% 72%", transform: `scale(${interpolate(t, [e.t0, e.t1], [1.02, 1.16], clamp)})` }} />
        <div style={{ position: "absolute", left: 28, right: 28, bottom: 26, display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start" }}>
          {e.chips.map((c, i) => (c.ya || t >= c.t) && <div key={i} style={{ background: i ? C.fucsia : C.base, color: "#fff", fontSize: i ? 40 : 56, fontWeight: 700, padding: "14px 28px", borderRadius: 18, transform: `scale(${c.ya ? 1 : Pop(t, c.t, 0.25)})`, transformOrigin: "left bottom" }}>{c.texto}</div>)}
        </div>
      </div>
      <Fuente>{e.fuente}</Fuente>
    </Tarjeta>
  );
};

// tres paquetes: {items:[{nombre,trae[],precio,t}], trae:{t}, vale:{t}, nota}
const Paquetes = ({ e, a }) => {
  const t = useT();
  const col = [C.azul, C.fucsia, C.base];
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y}>
      <Cabecera paso={e.paso}>{e.titulo}</Cabecera>
      <div style={{ padding: "26px 20px", display: "flex", gap: 14, height: 590, boxSizing: "border-box", alignItems: "stretch" }}>
        {e.items.map((p, i) => {
          const on = t >= p.t;
          return (
            <div key={i} style={{ flex: 1, borderRadius: 22, overflow: "hidden", border: on ? `4px solid ${col[i]}` : "4px dashed #CBD2DC", background: on ? "#fff" : "#F1F4F8", transform: on ? `scale(${Pop(t, p.t, 0.28)})` : "none", display: "flex", flexDirection: "column" }}>
              {on && <div style={{ background: col[i], color: "#fff", fontSize: 36, fontWeight: 700, textAlign: "center", padding: "16px 0" }}>{p.nombre}</div>}
              <div style={{ padding: "16px 18px", flex: 1, display: "flex", flexDirection: "column", gap: 6 }}>
                {on && t >= e.trae.t && p.trae.map((x, k) => t >= e.trae.t + k * 0.07 && <div key={k} style={{ ...aparece(t, e.trae.t + k * 0.07), fontSize: 32, fontWeight: 500, color: C.base }}>✓ {x}</div>)}
              </div>
              <div style={{ height: 84, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FT, fontWeight: 800, fontSize: 42, color: col[i], letterSpacing: -1 }}>{on && t >= e.vale.t && <span style={{ transform: `scale(${Pop(t, e.vale.t, 0.25)})`, display: "inline-block" }}>{p.precio}</span>}</div>
            </div>
          );
        })}
      </div>
      <Aviso>{e.nota}</Aviso>
    </Tarjeta>
  );
};

// suma revisada a mano
const Suma = ({ e, a }) => {
  const t = useT();
  const fila = (l, fuerte) => (
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", fontSize: fuerte ? 58 : 48, fontWeight: fuerte ? 800 : 600, color: C.base, ...aparece(t, l.t) }}><span>{l.texto}</span><span style={{ fontFamily: FT, fontWeight: 800 }}>{l.valor}</span></div>
  );
  return (
    <Tarjeta y={235} h={640} op={a.opacity} dy={a.y}>
      <Cabecera paso={e.paso}>{e.titulo}</Cabecera>
      <div style={{ padding: "40px 48px", display: "flex", flexDirection: "column", gap: 30 }}>
        {e.lineas.map((l, i) => <React.Fragment key={i}>{fila(l)}</React.Fragment>)}
        <div style={{ height: 4, background: "#CBD2DC", borderRadius: 2 }} />
        {fila(e.total, true)}
        {t >= e.sello.t && <div style={{ alignSelf: "center", marginTop: 8, background: C.azul, color: "#fff", fontSize: 40, fontWeight: 700, padding: "16px 34px", borderRadius: 999, transform: `scale(${Pop(t, e.sello.t, 0.25)})` }}>{e.sello.texto}</div>}
      </div>
      <Aviso>{e.nota}</Aviso>
    </Tarjeta>
  );
};

// chat donde el negocio manda la foto con las tres opciones
const ChatFoto = ({ e, a }) => {
  const t = useT();
  return (
    <Tarjeta y={205} h={800} op={a.opacity} dy={a.y} fondo={WA.fondo}>
      <WAHeader nombre={e.titulo} sub="en línea" />
      <div style={{ position: "absolute", top: 112, left: 0, right: 0, bottom: 0, padding: "16px 26px", display: "flex", flexDirection: "column", gap: 12 }}>
        <Burbuja t0={e.pregunta.t} ancho={560}><span style={{ fontSize: 38 }}>{e.pregunta.texto}</span></Burbuja>
        <Burbuja t0={e.foto.t} yo ancho={600} ticks={{ azul: e.respuesta.t - 0.4 }}>
          <Img src={staticFile(e.foto.src)} style={{ width: 540, height: 236, objectFit: "cover", objectPosition: "50% 78%", borderRadius: 12, display: "block" }} />
          <div style={{ fontSize: 32, marginTop: 8, lineHeight: 1.25, height: 120, width: 540, whiteSpace: "pre-line", fontWeight: 600 }}>{t >= e.precios.t ? <span style={{ display: "inline-block", ...aparece(t, e.precios.t) }}>{e.precios.texto}</span> : null}</div>
        </Burbuja>
        <Burbuja t0={e.respuesta.t} ancho={560}><span style={{ fontSize: 42, fontWeight: 600 }}>{e.respuesta.texto}</span></Burbuja>
      </div>
    </Tarjeta>
  );
};

// un precio frente a tres opciones
const PrecioOpciones = ({ e, a }) => {
  const t = useT();
  const on = t >= e.tres.t, x = interpolate(t, [e.tachar.t, e.tachar.t + 0.25], [0, 100], clamp);
  return (
    <div style={{ opacity: a.opacity }}>
      <Tarjeta y={215} h={270} dy={a.y}>
        <div style={{ padding: "30px 44px" }}>
          <div style={{ fontSize: 38, fontWeight: 600, color: "#5A6B80" }}>{e.uno.titulo}</div>
          <div style={{ position: "relative", display: "inline-block", fontFamily: FT, fontWeight: 800, fontSize: 118, color: on ? C.gris : C.base, lineHeight: 1.2, letterSpacing: -2 }}>{e.uno.valor}
            <div style={{ position: "absolute", left: 0, top: "52%", height: 12, width: `${x}%`, background: C.rosa, borderRadius: 6 }} />
          </div>
        </div>
      </Tarjeta>
      {on && <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transform: `scale(${Pop(t, e.tres.t, 0.28)})`, transformOrigin: "540px 740px" }}>
        <Tarjeta y={520} h={440}>
          <div style={{ padding: "26px 44px", fontSize: 38, fontWeight: 700, color: C.base }}>{e.tres.titulo}</div>
          {e.tres.items.map((n, i) => t >= e.tres.t + i * 0.22 && <div key={i} style={{ margin: "0 44px 16px", background: [C.azul, C.fucsia, C.base][i % 3], color: "#fff", borderRadius: 20, fontSize: 46, fontWeight: 700, padding: "16px 30px", width: 430 + i * (242 / Math.max(1, e.tres.items.length - 1)), boxSizing: "content-box", ...aparece(t, e.tres.t + i * 0.22) }}>{n}</div>)}
        </Tarjeta>
      </div>}
    </div>
  );
};

// ---- Escena nueva de PAG-0007 ----
// zapato dibujado que se abre en capas: {titulo?, paso?, globo?, abrir:{t}, partes:[4 {nombre,texto,t}]?, nota}. Siempre lleva el aviso de ilustración
const CapasZapato = ({ e, a }) => {
  const t = useT();
  const o = interpolate(t, [e.abrir.t, e.abrir.t + 0.55], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const con = (e.partes || []).length > 0;
  const Y = [[165, 0], [165, 176], [306, 372], [312, con ? 462 : 434]].map(([c, b]) => c + (b - c) * o);
  const esc = interpolate(o, [0, 1], [1.62, con ? 1 : 1.04]);
  const x = interpolate(o, [0, 1], [410 - 220 * 1.62, con ? 26 : 410 - 220 * 1.04]);
  const y0 = interpolate(o, [0, 1], [-70, con ? 128 : 165]);
  const cuero = "M14 150 C8 118 40 100 92 92 C150 82 188 58 214 14 L396 4 C404 50 424 96 422 150 Z";
  const capas = [
    <g key="s" transform={`translate(0 ${Y[3]})`}><path d="M6 0 L430 0 C436 22 434 40 430 56 L318 56 L306 34 L120 34 C70 36 20 34 8 22 C2 16 2 6 6 0 Z" fill={C.base} /><path d="M18 11 L422 11" stroke="#fff" strokeWidth="4" strokeDasharray="12 9" /></g>,
    <g key="p" transform={`translate(0 ${Y[2]})`} opacity={0.15 + 0.85 * o}><path d="M22 6 C90 -4 160 12 230 4 C300 -6 360 -4 412 6 L412 24 L22 24 Z" fill={C.naranja} /></g>,
    <g key="f" transform={`translate(0 ${Y[1]})`}><path d={cuero} transform="translate(12 8) scale(.945)" fill="#F4C9A4" /><path d="M222 30 L386 22" stroke="#C98F60" strokeWidth="5" strokeDasharray="10 8" /></g>,
    <g key="c" transform={`translate(0 ${Y[0]})`}><path d={cuero} fill="#8A4B22" /><path d="M118 90 C150 104 172 126 178 150" fill="none" stroke="#fff" strokeWidth="4" strokeDasharray="10 8" opacity=".85" /><path d="M318 9 C312 62 316 110 330 150" fill="none" stroke="#fff" strokeWidth="4" strokeDasharray="10 8" opacity=".85" />{[0, 1, 2, 3].map((i) => <path key={i} d={`M${148 + i * 20} ${76 - i * 15} l34 17`} stroke="#F1F4F8" strokeWidth="7" strokeLinecap="round" />)}</g>,
  ];
  const cy = [90, 262, 370, 496];
  return (
    <Tarjeta y={215} h={760} op={Math.max(a.opacity, e.t0 === 0 && t < 0.4 ? 1 : 0)} dy={a.y}>
      {e.titulo && <Cabecera paso={e.paso}>{e.titulo}</Cabecera>}
      <svg width="440" height="500" viewBox="0 0 440 500" style={{ position: "absolute", left: 0, top: 0, transformOrigin: "0 0", transform: `translate(${x}px, ${y0 + (e.titulo ? 0 : o * 20) + (1 - o) * 40}px) scale(${esc})`, overflow: "visible" }}>{capas}</svg>
      {(e.partes || []).map((p, i) => t >= p.t && (
        <div key={i} style={{ position: "absolute", left: 478, top: 128 + cy[i] - 44, width: 318, ...aparece(t, p.t), borderLeft: `8px solid ${["#8A4B22", "#E0A878", C.naranja, C.base][i]}`, paddingLeft: 18, color: C.base }}>
          <div style={{ fontSize: 27, fontWeight: 600, color: "#5A6B80", lineHeight: 1.15 }}>{p.nombre}</div>
          <div style={{ fontSize: 36, fontWeight: 700, lineHeight: 1.12 }}>{p.texto}</div>
        </div>
      ))}
      {e.globo && <div style={{ position: "absolute", left: 60, right: 60, top: 34, background: C.fucsia, color: "#fff", borderRadius: 30, fontFamily: FT, fontWeight: 800, fontSize: 62, textAlign: "center", padding: "18px 0 22px" }}>{e.globo}<div style={{ position: "absolute", left: 90, bottom: -24, width: 0, height: 0, borderLeft: "16px solid transparent", borderRight: "26px solid transparent", borderTop: `26px solid ${C.fucsia}` }} /></div>}
      <Aviso>{e.nota || "Ilustración. Zapato de ejemplo."}</Aviso>
    </Tarjeta>
  );
};

// ---- Escena nueva de PAG-0010 ----
// publicación ancha con comentarios grandes: {foto, pie?, comentarios: [{usuario, texto, t}]}
const PostComentarios = ({ e, a }) => {
  const t = useT();
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y}>
      <Img src={staticFile(e.foto)} style={{ width: 820, height: e.comentarios.length > 2 ? 350 : 430, objectFit: "cover", objectPosition: e.pos || "center" }} />
      <div style={{ padding: "24px 34px", display: "flex", flexDirection: "column", gap: 20 }}>
        {e.comentarios.map((c, i) => t >= c.t && (
          <div key={i} style={{ display: "flex", gap: 20, alignItems: "center", transform: `scale(${Pop(t, c.t, 0.22)})`, transformOrigin: "left center" }}>
            <div style={{ width: 76, height: 76, borderRadius: 38, background: [C.azul, C.fucsia][i % 2], flexShrink: 0, color: "#fff", fontWeight: 700, fontSize: 36, display: "flex", alignItems: "center", justifyContent: "center" }}>{c.usuario[0]}</div>
            <div style={{ color: C.base, lineHeight: 1.15 }}><div style={{ fontSize: 26, color: "#5A6B80", fontWeight: 600 }}>{c.usuario}</div><div style={{ fontSize: 46, fontWeight: 700 }}>{c.texto}</div></div>
          </div>
        ))}
      </div>
      <Aviso>{e.pie || "Comentarios de ejemplo"}</Aviso>
    </Tarjeta>
  );
};

// ---- Escena nueva de PAG-0011 ----
// cartel del local, escrito línea por línea: {paso?, src?, colgar?:{t}, titulo?, encabezado, lineas:[{texto,t}], revisar?:{t}, sello?:{texto,t}, nota}
// Con src, el cartel ya hecho se cuelga sobre la foto del mostrador.
const Cartel = ({ e, a }) => {
  const t = useT();
  const hoja = (grande) => (
    <div style={{ background: "#fff", border: `${grande ? 10 : 7}px solid ${C.azul}`, borderRadius: grande ? 26 : 18, padding: grande ? "26px 34px 28px" : "18px 22px 20px", color: C.base, boxShadow: "0 16px 34px rgba(0,0,0,.28)" }}>
      <div style={{ fontFamily: FT, fontWeight: 800, fontSize: grande ? 54 : 34, color: C.fucsia, lineHeight: 1.1, textAlign: "center", marginBottom: grande ? 22 : 12 }}>{e.encabezado}</div>
      {e.lineas.map((l, i) => {
        const on = !grande || t >= l.t, ok = grande && e.revisar && t >= e.revisar.t + i * 0.28;
        return (
          <div key={i} style={{ minHeight: grande ? 82 : 44, display: "flex", alignItems: "center", gap: 20, borderTop: "3px solid #EEF1F5" }}>
            {on ? <div style={{ flex: 1, fontSize: grande ? 46 : 28, fontWeight: 700, ...(grande ? aparece(t, l.t) : {}) }}>{l.texto}</div> : <div style={{ flex: 1, height: 26, borderRadius: 13, background: "#EEF1F5" }} />}
            {ok && <div style={{ width: 60, height: 60, borderRadius: 30, background: C.azul, color: "#fff", fontSize: 36, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${Pop(t, e.revisar.t + i * 0.28, 0.25)})` }}>✓</div>}
          </div>
        );
      })}
    </div>
  );
  if (e.src) return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y} fondo="#000">
      <Img src={staticFile(e.src)} style={{ width: 820, height: 760, objectFit: "cover", objectPosition: e.pos || "center", transform: `scale(${interpolate(t, [e.t0, e.t1], [1, 1.07], clamp)})` }} />
      {t >= e.colgar.t && <div style={{ position: "absolute", left: e.x ?? 60, top: e.y ?? 70, width: 430, transformOrigin: "50% 0", transform: `scale(${Pop(t, e.colgar.t, 0.28)}) rotate(${interpolate(t, [e.colgar.t, e.colgar.t + 0.2, e.colgar.t + 0.45, e.colgar.t + 0.7], [-7, 4, -2, 0], clamp)}deg)` }}>{hoja(false)}</div>}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, background: claro(C.base, 0.88), color: "#fff", fontSize: 25, fontWeight: 500, textAlign: "center", padding: "12px 0" }}>{e.nota}</div>
    </Tarjeta>
  );
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y} fondo="#F1F4F8">
      <Cabecera paso={e.paso}>{e.titulo}</Cabecera>
      <div style={{ padding: "36px 46px 0" }}>{hoja(true)}</div>
      <Aviso>{e.nota}</Aviso>
    </Tarjeta>
  );
};

// ---- Escenas nuevas de PAG-0012 ----
// contador que sube: {hasta, decimales?, unidad, etiqueta, t, nota:{texto,t}, fuente}
const Contador = ({ e, a }) => {
  const t = useT();
  const n = interpolate(t, [e.t, e.t + 1.5], [0, e.hasta], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <Tarjeta y={215} h={750} op={a.opacity} dy={a.y}>
      <div style={{ padding: "50px 40px 0", textAlign: "center", color: C.base }}>
        <div style={{ fontFamily: FT, fontWeight: 800, fontSize: 210, color: C.azul, lineHeight: 1, letterSpacing: -6 }}>{n.toFixed(e.decimales ?? 1).replace(".", ",")}</div>
        <div style={{ fontFamily: FT, fontWeight: 800, fontSize: 82, color: C.fucsia, lineHeight: 1.15, marginTop: 34 }}>{e.unidad}</div>
        <div style={{ marginTop: 22, fontSize: 42, fontWeight: 600, lineHeight: 1.25 }}>{e.etiqueta}</div>
        {t >= e.nota.t && <div style={{ ...aparece(t, e.nota.t), marginTop: 28, background: "#EEF1F5", borderRadius: 18, padding: "16px 22px", fontSize: 32, fontWeight: 600, lineHeight: 1.25 }}>{e.nota.texto}</div>}
      </div>
      <Fuente>{e.fuente}</Fuente>
    </Tarjeta>
  );
};
// ficha de producto que se llena: {paso?, titulo, src, campos:[5 {nombre,texto,t}], revisar?:{t}, nota}
const FichaProducto = ({ e, a }) => {
  const t = useT();
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y}>
      <Cabecera paso={e.paso}>{e.titulo}</Cabecera>
      <div style={{ display: "flex", padding: "26px 28px 0", gap: 24 }}>
        <Img src={staticFile(e.src)} style={{ width: 325, height: 570, objectFit: "cover", objectPosition: "47% 50%", borderRadius: 22, flexShrink: 0 }} />
        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 12 }}>
          {e.campos.map((c, i) => {
            const on = t >= c.t, ok = e.revisar && t >= e.revisar.t + i * 0.16;
            return (
              <div key={i} style={{ height: 104, borderRadius: 18, padding: "0 18px", display: "flex", alignItems: "center", gap: 12, background: on ? "#fff" : "#F1F4F8", border: on ? `4px solid ${[C.azul, C.fucsia, C.naranja, C.rosa, C.base][i % 5]}` : "4px dashed #CBD2DC", boxSizing: "border-box", transform: on ? `scale(${Pop(t, c.t, 0.25)})` : "none" }}>
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: 24, fontWeight: 600, color: "#5A6B80" }}>{c.nombre}</div>
                  {on && <div style={{ fontSize: 33, fontWeight: 700, color: C.base, lineHeight: 1.1 }}>{c.texto}</div>}
                </div>
                {ok && <div style={{ width: 46, height: 46, borderRadius: 23, background: C.azul, color: "#fff", fontSize: 28, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${Pop(t, e.revisar.t + i * 0.16, 0.25)})` }}>✓</div>}
              </div>
            );
          })}
        </div>
      </div>
      <Aviso>{e.nota}</Aviso>
    </Tarjeta>
  );
};

// ---- Escena nueva de PAG-0014 ----
// cajas que desaparecen en proporción: {titulo, antes:{valor,etiqueta}, despues:{valor,etiqueta,t}, quedan (de 40), fuente}
const Cajas = ({ e, a }) => {
  const t = useT(), on = t >= e.despues.t, l = on ? e.despues : e.antes;
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y}>
      <Cabecera>{e.titulo}</Cabecera>
      <div style={{ padding: "26px 36px 0", display: "grid", gridTemplateColumns: "repeat(10, 1fr)", gap: 9 }}>
        {Array.from({ length: 40 }, (_, i) => {
          const ta = e.despues.t + (39 - i) * 0.018, entra = i < 10 ? 1 : interpolate(t, [0.2 + (i - 10) * 0.05, 0.32 + (i - 10) * 0.05], [0, 1], clamp), se = Math.min(entra, i >= e.quedan ? interpolate(t, [ta, ta + 0.18], [1, 0], clamp) : 1);
          return (
            <div key={i} style={{ height: 62, position: "relative", borderRadius: 8, border: "3px dashed #CBD2DC", boxSizing: "border-box" }}>
              <div style={{ position: "absolute", inset: -3, opacity: se, transform: `translateY(${(1 - se) * -22}px)`, borderRadius: 8, background: "#C98F60", overflow: "hidden" }}>
                <div style={{ height: 19, background: "#A9713F" }} /><div style={{ margin: "9px auto 0", width: 26, height: 14, borderRadius: 3, background: "#fff" }} />
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ textAlign: "center", marginTop: 14 }}>
        <div style={{ fontFamily: FT, fontWeight: 800, fontSize: 148, lineHeight: 1.05, letterSpacing: -4, color: on ? C.fucsia : C.azul, transform: `scale(${on ? Pop(t, e.despues.t, 0.3) : 1})` }}>{l.valor}</div>
        <div style={{ fontSize: 38, fontWeight: 600, color: C.base }}>{l.etiqueta}</div>
      </div>
      <Fuente>{e.fuente}</Fuente>
    </Tarjeta>
  );
};

// tres grupos sobre una foto: se enciende uno a la vez y después recibe su decisión. {src, titulo, paso?, items: [3 {texto, t | ya: true | espera: true, decision: {texto, t}}]}
const Montones = ({ e, a }) => {
  const t = useT(), n = e.items.length, w = 820 / n, sale = (x) => x.ya || (!x.espera && t >= x.t), activo = e.items.reduce((m, x, i) => (sale(x) && !x.ya ? i : m), -1);
  return (
    <Tarjeta y={215} h={760} op={a.opacity} dy={a.y} fondo={C.base}>
      <Cabecera paso={e.paso}>{e.titulo}</Cabecera>
      <div style={{ position: "absolute", top: 96, left: 0, right: 0, bottom: 0, overflow: "hidden" }}>
        <Img src={staticFile(e.src)} style={{ width: 820, height: 664, objectFit: "cover", objectPosition: e.pos || "50% 60%" }} />
        {e.items.map((x, i) => {
          const pas = sale(x), on = activo === i, dec = x.decision && (x.ya || (pas && t >= x.decision.t));
          return (
            <div key={i} style={{ position: "absolute", left: i * w, top: 0, width: w, height: 664, background: claro(C.base, on ? 0 : activo < 0 ? 0.12 : 0.62), borderRight: i < n - 1 ? "3px solid rgba(255,255,255,.75)" : "none", boxSizing: "border-box", boxShadow: on ? `inset 0 0 0 8px ${C.fucsia}` : "none" }}>
              <div style={{ position: "absolute", left: 14, top: 14, width: 62, height: 62, borderRadius: 31, background: pas ? C.fucsia : claro(C.base, 0.8), color: "#fff", fontSize: 36, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</div>
              {pas && <div style={{ ...(x.ya ? {} : aparece(t, x.t)), position: "absolute", left: 10, right: 10, bottom: 118, background: "#fff", color: C.base, borderRadius: 14, padding: "12px 8px", fontSize: 33, fontWeight: 700, lineHeight: 1.12, textAlign: "center", textWrap: "balance" }}>{x.texto}</div>}
              {dec && <div style={{ position: "absolute", left: 10, right: 10, bottom: 18, background: C.fucsia, color: "#fff", borderRadius: 14, padding: "12px 6px", fontSize: 33, fontWeight: 700, lineHeight: 1.12, textAlign: "center", transform: `scale(${x.ya ? 1 : Pop(t, x.decision.t, 0.28)})` }}>{x.decision.texto}</div>}
            </div>
          );
        })}
      </div>
    </Tarjeta>
  );
};

export const TIPOS = { montones: Montones, cajas: Cajas, contador: Contador, ficha: FichaProducto, cartel: Cartel, post_comentarios: PostComentarios, capas: CapasZapato, precio_opciones: PrecioOpciones, dos_cuentas: DosCuentas, chat_nota: ChatNota, foto_dato: FotoDato, paquetes: Paquetes, suma: Suma, chat_foto: ChatFoto, chat: ChatWA, notificaciones: Notificaciones, nota_voz: NotaDeVoz, lista: Lista, cifra: Cifra, calendario: Calendario, asistente: Asistente, comparacion: Comparacion, foto: FotoGrande, publicaciones: Publicaciones, metricas: Metricas, comentarios: PublicacionConComentarios, editor: EditorVideo, cierre: Cierre };

export const Escena = ({ e }) => {
  const a0 = useEntrada(e.t0, e.tipo === "cierre" ? null : e.t1 + 0.05);
  const t = useT();
  const a = e.t0 === 0 && t < 0.4 ? { ...a0, opacity: 1, y: a0.y * 0.25 } : a0; // el primer fotograma nunca sale vacío
  const T = TIPOS[e.tipo];
  if (!T) throw new Error(`Tipo de escena desconocido: ${e.tipo}`);
  return <T e={e} a={a} />;
};
