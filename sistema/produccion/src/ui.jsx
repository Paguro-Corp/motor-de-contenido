// Interfaces como componentes (datos ficticios). Todas viven entre el 10 % y el 52 % de la altura.
import React from "react";
import { Img, staticFile, interpolate, Easing } from "remotion";
import { C, clamp, useT, Pop, Foto, FT, FX, claro } from "./base.jsx";

const WA = { verde: "#075E54", claro: "#DCF8C6", fondo: "#ECE5DD", azulTick: "#34B7F1" };

// Marco de teléfono: 470 × 790, centrado, entre y 200 y 990
export const Telefono = ({ children, op = 1, y = 0, rotY = 0, scale = 1 }) => (
  <div style={{ position: "absolute", left: 305, top: 200, width: 470, height: 790, opacity: op, transform: `translateY(${y}px) perspective(1600px) rotateY(${rotY}deg) scale(${scale})`, borderRadius: 58, background: "#0E1218", padding: 14, boxShadow: "0 30px 60px rgba(0,0,0,.45)" }}>
    <div style={{ width: "100%", height: "100%", borderRadius: 46, overflow: "hidden", position: "relative", background: WA.fondo }}>{children}</div>
  </div>
);

export const WAHeader = ({ nombre, foto, sub = "en línea" }) => (
  <div style={{ height: 112, background: WA.verde, display: "flex", alignItems: "flex-end", padding: "0 22px 16px", gap: 14 }}>
    {foto ? <Img src={staticFile(foto)} style={{ width: 54, height: 54, borderRadius: 27, background: "#fff", objectFit: "cover" }} /> : <div style={{ width: 54, height: 54, borderRadius: 27, background: "#9FB3C8" }} />}
    <div style={{ color: "#fff", fontFamily: FX }}><div style={{ fontWeight: 600, fontSize: 25 }}>{nombre}</div><div style={{ fontSize: 18, opacity: .8 }}>{sub}</div></div>
  </div>
);

// Burbuja de WhatsApp. ticks: null | {gris: t, azul: t}
export const Burbuja = ({ t0, yo, children, ticks, tachado, ancho = 300, hora = "10:42" }) => {
  const t = useT();
  if (t < t0) return null;
  const s = Pop(t, t0, 0.22);
  const azul = ticks && t >= ticks.azul;
  const tach = tachado != null && t >= tachado ? interpolate(t, [tachado, tachado + 0.25], [0, 100], clamp) : 0;
  return (
    <div style={{ alignSelf: yo ? "flex-end" : "flex-start", maxWidth: ancho, background: yo ? WA.claro : "#fff", borderRadius: 16, padding: "14px 20px 8px", fontFamily: FX, fontSize: 34, color: "#111", boxShadow: "0 1px 1px rgba(0,0,0,.15)", transform: `scale(${s})`, transformOrigin: yo ? "right bottom" : "left bottom", position: "relative" }}>
      {children}
      <div style={{ fontSize: 18, color: "#667", textAlign: "right", marginTop: 2 }}>{hora} {yo && ticks ? <span style={{ color: azul ? WA.azulTick : "#999", fontWeight: 700 }}>✓✓</span> : null}</div>
      {tach > 0 && <div style={{ position: "absolute", left: 10, top: "45%", height: 4, width: `${tach * 0.9}%`, background: C.rosa, borderRadius: 2 }} />}
    </div>
  );
};

export const Chat = ({ children }) => (
  <div style={{ position: "absolute", top: 112, left: 0, right: 0, bottom: 0, padding: 18, display: "flex", flexDirection: "column", justifyContent: "flex-end", gap: 12 }}>{children}</div>
);

// Notificación tipo banner
export const Notif = ({ t0, x = 140, y, titulo, texto, foto, ancho = 800 }) => {
  const t = useT();
  if (t < t0) return null;
  const e = interpolate(t, [t0, t0 + 0.28], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", left: x, top: y, width: ancho, opacity: e, transform: `translateY(${(1 - e) * -80}px)`, background: "rgba(245,246,248,.97)", borderRadius: 26, padding: "18px 22px", display: "flex", gap: 16, alignItems: "center", boxShadow: "0 14px 30px rgba(0,0,0,.30)", fontFamily: FX }}>
      <div style={{ width: 56, height: 56, borderRadius: 14, background: "#25D366", display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontWeight: 700, fontSize: 30, flexShrink: 0 }}>✆</div>
      <div style={{ flex: 1 }}><div style={{ display: "flex", justifyContent: "space-between", fontSize: 20, color: "#555" }}><b style={{ color: "#111" }}>{titulo}</b><span>ahora</span></div><div style={{ fontSize: 30, color: "#111", marginTop: 2 }}>{texto}</div></div>
    </div>
  );
};

// Nota de voz del cliente
export const NotaVoz = ({ t0, t1, y, foto, nombre }) => {
  const t = useT();
  if (t < t0) return null;
  const p = interpolate(t, [t0, t1], [0, 1], clamp);
  const e = interpolate(t, [t0, t0 + 0.28], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const barras = Array.from({ length: 34 }, (_, i) => 10 + Math.abs(Math.sin(i * 1.7) * 34) + (i % 3) * 6);
  return (
    <div style={{ position: "absolute", left: 140, top: y, width: 800, opacity: e, transform: `translateY(${(1 - e) * 60}px)`, background: "#fff", borderRadius: 30, padding: "18px 26px", display: "flex", alignItems: "center", gap: 20, boxShadow: "0 14px 30px rgba(0,0,0,.30)", fontFamily: FX }}>
      <Img src={staticFile(foto)} style={{ width: 96, height: 96, borderRadius: 48, objectFit: "cover", background: "#eee" }} />
      <div style={{ flex: 1 }}>
        <div style={{ fontSize: 22, fontWeight: 600, color: "#075E54" }}>{nombre}</div>
        <div style={{ display: "flex", alignItems: "center", gap: 3, height: 56 }}>
          <div style={{ fontSize: 30, color: "#075E54", marginRight: 10 }}>▶</div>
          {barras.map((h, i) => <div key={i} style={{ width: 9, height: h, borderRadius: 4, background: i / barras.length <= p ? "#25D366" : "#C7CDD4" }} />)}
        </div>
      </div>
    </div>
  );
};

// Tarjeta blanca genérica (interfaces de app)
export const Tarjeta = ({ x = 130, y = 210, w = 820, h = 760, op = 1, dy = 0, children, fondo = "#fff" }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: op, transform: `translateY(${dy}px)`, background: fondo, borderRadius: 34, overflow: "hidden", boxShadow: "0 30px 60px rgba(0,0,0,.4)", fontFamily: FX }}>{children}</div>
);

// Número del paso (1, 2, 3)
export const Paso = ({ n, t0, t1 }) => {
  const t = useT();
  if (t < t0 || t >= t1) return null;
  return <div style={{ position: "absolute", left: 70, top: 196, width: 112, height: 112, borderRadius: 60, background: C.naranja, color: "#fff", fontFamily: FT, fontWeight: 800, fontSize: 72, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${Pop(t, t0, 0.25)})`, boxShadow: "0 12px 26px rgba(0,0,0,.35)", zIndex: 5 }}>{n}</div>;
};

// Texto que se escribe letra a letra
export const Escribe = ({ texto, t0, t1 }) => {
  const t = useT();
  const n = Math.round(interpolate(t, [t0, t1], [0, texto.length], clamp));
  return <span>{texto.slice(0, n)}{t >= t0 && t < t1 + 0.5 && Math.floor(t * 3) % 2 === 0 ? <span style={{ opacity: .6 }}>|</span> : null}</span>;
};

export { Foto, WA };
