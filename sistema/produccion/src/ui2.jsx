// Interfaces de redes y creación de contenido (video 2). Datos ficticios; cuentas y comercios inventados.
import React from "react";
import { Img, staticFile, interpolate, Easing } from "remotion";
import { C, clamp, useT, Pop, FT, FX } from "./base.jsx";

const IG = { borde: "#DBDBDB", gris: "#737373", texto: "#0F1419" };

// Publicación tipo Instagram/Reels con contador de «me gusta» que sube
export const Post = ({ usuario, foto, t0, likes = [0, 0], tLikes = [0, 1], vistas, children, alto = 520 }) => {
  const t = useT();
  const n = Math.round(interpolate(t, tLikes, likes, { ...clamp, easing: Easing.out(Easing.quad) }));
  return (
    <div style={{ width: "100%", height: "100%", background: "#fff", fontFamily: FX, color: IG.texto, position: "relative" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "16px 20px" }}>
        <div style={{ width: 52, height: 52, borderRadius: 26, background: "conic-gradient(#F58529,#DD2A7B,#8134AF,#F58529)", padding: 3 }}><div style={{ width: "100%", height: "100%", borderRadius: 23, background: "#E9EEF3" }} /></div>
        <div style={{ fontWeight: 700, fontSize: 25 }}>{usuario} <span style={{ color: "#3897F0" }}>✓</span></div>
        <div style={{ marginLeft: "auto", fontSize: 30, color: IG.gris }}>···</div>
      </div>
      <div style={{ position: "relative", height: alto, overflow: "hidden" }}>
        <Img src={staticFile(foto)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        {vistas && <div style={{ position: "absolute", left: 18, bottom: 16, background: "rgba(0,0,0,.55)", color: "#fff", fontWeight: 700, fontSize: 24, padding: "8px 14px", borderRadius: 10 }}>▶ {vistas}</div>}
      </div>
      <div style={{ padding: "14px 20px", fontSize: 26 }}>
        <div style={{ fontSize: 34, letterSpacing: 10 }}>♡ ◯ ➤</div>
        <div style={{ fontWeight: 700, marginTop: 6 }}>{n.toLocaleString("es-CO")} Me gusta</div>
      </div>
      {children}
    </div>
  );
};

// Tarjeta de estadísticas con barras que crecen al nombrarse
export const Metrica = ({ etiqueta, valor, t0, ancho = 1, color = C.azul, sub }) => {
  const t = useT();
  if (t < t0) return null;
  const p = interpolate(t, [t0, t0 + 0.6], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ opacity: Math.min(1, p * 2), transform: `translateY(${(1 - p) * 24}px)`, marginBottom: 34 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", fontFamily: FX }}>
        <span style={{ fontSize: 30, color: "#4A5568", fontWeight: 600 }}>{etiqueta}</span>
        <span style={{ fontFamily: FT, fontWeight: 800, fontSize: 64, color: C.base }}>{typeof valor === "function" ? valor(p) : valor}</span>
      </div>
      <div style={{ height: 26, background: "#EDF0F4", borderRadius: 13, overflow: "hidden", marginTop: 8 }}>
        <div style={{ height: "100%", width: `${ancho * p * 100}%`, background: color, borderRadius: 13 }} />
      </div>
      {sub && <div style={{ fontFamily: FX, fontSize: 22, color: "#718096", marginTop: 6 }}>{sub}</div>}
    </div>
  );
};

// Comentario de una publicación; «sin respuesta» opcional
export const Comentario = ({ t0, usuario, texto, sinRespuesta, tSin }) => {
  const t = useT();
  if (t < t0) return null;
  return (
    <div style={{ display: "flex", gap: 14, alignItems: "flex-start", transform: `scale(${Pop(t, t0, 0.22)})`, transformOrigin: "left center", fontFamily: FX }}>
      <div style={{ width: 46, height: 46, borderRadius: 23, background: "#CBD5E0", flexShrink: 0 }} />
      <div style={{ fontSize: 27, color: IG.texto, lineHeight: 1.3 }}>
        <b>{usuario}</b> {texto}
        {sinRespuesta && t >= tSin && <div style={{ fontSize: 21, color: C.rosa, fontWeight: 600, marginTop: 2 }}>Sin respuesta</div>}
      </div>
    </div>
  );
};

// Editor de video: pista de clips, cabezal, corte y pista de subtítulos automáticos
export const Editor = ({ t0, clips, tCorte, tSubs, tListo, tFin, sub = "Tallas S a XL · Envíos", sello = "Publicación lista" }) => {
  const t = useT();
  const cab = interpolate(t, [t0, tFin], [40, 720], clamp);
  return (
    <div style={{ width: "100%", height: "100%", background: "#16181D", fontFamily: FX, color: "#E2E8F0", position: "relative" }}>
      <div style={{ height: 86, display: "flex", alignItems: "center", padding: "0 28px 0 130px", fontSize: 28, fontWeight: 600, borderBottom: "1px solid #2A2E37" }}>✂ Editor de video con IA</div>
      <div style={{ margin: "22px 28px", height: 330, borderRadius: 16, overflow: "hidden", position: "relative", background: "#000" }}>
        <Img src={staticFile(clips[Math.min(clips.length - 1, Math.floor(interpolate(t, [t0, tFin], [0, clips.length - 0.01], clamp)))])} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        {t >= tSubs && <div style={{ position: "absolute", left: 0, right: 0, bottom: 22, textAlign: "center" }}><span style={{ background: "rgba(30,41,62,.9)", color: "#fff", fontSize: 26, fontWeight: 600, padding: "6px 14px", borderRadius: 6, transform: `scale(${Pop(t, tSubs)})`, display: "inline-block" }}>{sub}</span></div>}
      </div>
      <div style={{ margin: "0 28px", position: "relative", height: 170 }}>
        <div style={{ display: "flex", gap: 6, height: 74 }}>
          {clips.map((c, i) => <div key={i} style={{ flex: 1, borderRadius: 8, overflow: "hidden", border: t >= tCorte && i === 1 ? `3px solid ${C.naranja}` : "3px solid transparent" }}><Img src={staticFile(c)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></div>)}
        </div>
        <div style={{ display: "flex", gap: 6, height: 40, marginTop: 10, opacity: t >= tSubs ? 1 : 0.25 }}>
          {[0, 1, 2, 3, 4].map((i) => <div key={i} style={{ flex: 1, borderRadius: 6, background: t >= tSubs ? C.rosa : "#3A3F4B", transform: `scaleX(${t >= tSubs ? interpolate(t, [tSubs + i * 0.06, tSubs + i * 0.06 + 0.2], [0, 1], clamp) : 1})`, transformOrigin: "left" }} />)}
        </div>
        <div style={{ position: "absolute", left: cab, top: -8, width: 4, height: 140, background: "#fff", borderRadius: 2 }} />
      </div>
      {t >= tListo && <div style={{ position: "absolute", right: 28, bottom: 24, background: C.fucsia, color: "#fff", fontSize: 28, fontWeight: 700, padding: "14px 26px", borderRadius: 14, transform: `scale(${Pop(t, tListo, 0.25)})` }}>✓ {sello}</div>}
    </div>
  );
};
