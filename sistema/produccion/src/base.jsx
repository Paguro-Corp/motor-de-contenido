// Piezas reutilizables del estilo Stickers hablando (Remotion). Colores y tipografías: pestaña Variables, por data/marca.json.
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring, Easing, delayRender, continueRender } from "remotion";
import CAPS from "./data/captions.json";
import MARCA from "./data/marca.json";

export { MARCA };
export const C = { ...MARCA.colores, blanco: "#FFFFFF", gris: "#8A94A6" };
export const FT = MARCA.titulos, FX = MARCA.textos;
const canal = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export const mezcla = (a, b, k) => { const x = canal(a), y = canal(b); return "#" + x.map((v, i) => Math.round(v + (y[i] - v) * k).toString(16).padStart(2, "0")).join(""); };
export const claro = (c, a) => `rgba(${canal(c).join(",")},${a})`;
const archivo = (f, w) => `${f.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, "-")}-latin-${w}-normal.woff2`;
export const FPS = 30;
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
export const useT = () => useCurrentFrame() / FPS;

// Fuentes de la marca
const fh = delayRender("fuentes");
Promise.all([...MARCA.pesosTitulos.map((w) => [FT, archivo(FT, w), String(w)]), ...MARCA.pesosTextos.map((w) => [FX, archivo(FX, w), String(w)])].map(([f, file, w]) => new FontFace(f, `url(${staticFile("fonts/" + file)})`, { weight: w }).load()))
  .then((fs) => { fs.forEach((f) => document.fonts.add(f)); continueRender(fh); });

// Anclas: inicio real de una palabra en captions.json (n = ocurrencia)
const norm = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
export const W = (palabra, n = 1) => {
  const m = CAPS.filter((c) => norm(c.text) === norm(palabra));
  if (!m[n - 1]) throw new Error(`Ancla no encontrada: ${palabra} #${n}`);
  return m[n - 1].startMs / 1000;
};
export const ONSETS = CAPS.map((c) => c.startMs / 1000);

// Entrada/salida estándar del estilo: cae 120 px con fundido en 0,3 s; sale con fundido 0,18 s
export const useEntrada = (t0, t1, { desde = -120, dur = 0.3 } = {}) => {
  const t = useT();
  const { fps } = useVideoConfig();
  const sp = spring({ frame: Math.round((t - t0) * fps), fps, config: { damping: 14, stiffness: 140, mass: 0.8 } });
  const e = interpolate(t, [t0, t0 + dur * 0.6], [0, 1], clamp);
  const s = t1 == null ? 1 : interpolate(t, [t1 - 0.18, t1], [1, 0], clamp);
  return { opacity: Math.min(e, s), y: (1 - sp) * desde + (t1 != null ? interpolate(t, [t1 - 0.18, t1], [0, -40], clamp) : 0), visible: t >= t0 - 0.01 && (t1 == null || t < t1) };
};

export const Pop = (t, t0, dur = 0.2) => interpolate(t, [t0, t0 + dur * 0.6, t0 + dur], [0.8, 1.06, 1], clamp);

// Fondos dibujados con código (los autorizados: azul cuadrícula y navy con puntos)
export const Fondo = ({ tipo, t0, t1 }) => {
  const t = useT();
  const z = interpolate(t, [t0, t1], [1.02, 1.08], clamp);
  const px = Math.sin(t * 0.35) * 14, py = Math.cos(t * 0.28) * 18;
  if (tipo === "cuadricula") {
    return (
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${mezcla(C.azul, C.base, 0.3)} 0%, ${C.azul} 55%, ${mezcla(C.azul, C.base, 0.38)} 100%)`, transform: `translate(${px}px, ${py}px) scale(${z})` }}>
        <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(255,255,255,.13) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,.13) 2px, transparent 2px)", backgroundSize: "72px 72px" }} />
        <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(255,255,255,.06) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.06) 1px, transparent 1px)", backgroundSize: "18px 18px" }} />
        {/* regla en los bordes */}
        <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 26, backgroundImage: "linear-gradient(90deg, rgba(255,255,255,.55) 2px, transparent 2px)", backgroundSize: "72px 26px" }} />
        <div style={{ position: "absolute", left: 0, top: 0, width: 26, height: 1920, backgroundImage: "linear-gradient(rgba(255,255,255,.55) 2px, transparent 2px)", backgroundSize: "26px 72px" }} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${C.base} 0%, ${mezcla(C.base, C.azul, 0.4)} 42%, ${mezcla(C.base, C.azul, 0.24)} 60%, ${C.base} 100%)`, transform: `translate(${px}px, ${py}px) scale(${z})` }}>
      <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(255,255,255,.10) 1.6px, transparent 1.7px)", backgroundSize: "24px 24px" }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 38%, ${claro(C.azul, 0.35)}, transparent 60%)` }} />
    </AbsoluteFill>
  );
};

// Personaje sticker: UN GESTO POR FRASE . tramos = [desde, hasta, sticker] por frase;
// el sticker solo cambia entre frases. Movimiento suave y continuo, sin pulsos por palabra.
export const Personaje = ({ nombre, tramos, golpes = [], escala = [], x = [] }) => {
  const t = useT();
  const tr = tramos.find(([a, b]) => t >= a && t < b) || tramos[tramos.length - 1];
  const sticker = tr[2];
  const bob = Math.sin((t / 1.2) * Math.PI * 2) * 8;
  const rot = Math.sin((t / 2.4) * Math.PI * 2) * 2;
  const golpe = golpes.reduce((m, g) => m * interpolate(t, [g, g + 0.12, g + 0.24], [1, 1.08, 1], clamp), 1);
  const esc = escala.length ? interpolate(t, escala.map((e) => e[0]), escala.map((e) => e[1]), { ...clamp, easing: Easing.out(Easing.back(1.6)) }) : 1;
  const dx = x.length ? interpolate(t, x.map((e) => e[0]), x.map((e) => e[1]), { ...clamp, easing: Easing.inOut(Easing.cubic) }) : 0;
  const ancho = 290;
  return (
    <div style={{ position: "absolute", left: 540 - ancho / 2 + dx, top: 1171, width: ancho, height: ancho, transformOrigin: "50% 100%",
      transform: `translateY(${bob}px) rotate(${rot}deg) scale(${golpe * esc})` }}>
      <Img src={staticFile(`stickers/${nombre}_${sticker}.webp`)} style={{ width: ancho, height: ancho, filter: "drop-shadow(0 14px 22px rgba(0,0,0,.35))" }} />
    </div>
  );
};

// Subtítulo karaoke: grupos de a_captions.py (pageBreakAfter), caja oscura entre el 55 % y el 59 %
const GRUPOS = (() => { const g = []; let cur = []; CAPS.forEach((c) => { cur.push(c); if (c.pageBreakAfter) { g.push(cur); cur = []; } }); if (cur.length) g.push(cur); return g; })();
export const Subtitulo = ({ clave, top = 1056 }) => {
  const t = useT() * 1000;
  const i = GRUPOS.findIndex((g, k) => t >= g[0].startMs && t < (GRUPOS[k + 1] ? GRUPOS[k + 1][0].startMs : g[g.length - 1].endMs + 600));
  if (i < 0) return null;
  const g = GRUPOS[i];
  const txt = g.map((c) => c.text).join("").trim();
  const fs = Math.max(46, Math.min(58, 712 / (txt.length * 0.56)));
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top, display: "flex", justifyContent: "center" }}>
      <div style={{ background: claro(C.base, 0.92), borderRadius: 8, padding: "12px 22px", fontFamily: FX, fontWeight: 600, fontSize: fs, lineHeight: 1.15, whiteSpace: "nowrap" }}>
        {g.map((c, k) => {
          const dicho = t >= c.startMs;
          const esClave = clave.includes(c.text.toLowerCase().replace(/[^\p{L}\p{N}]/gu, ""));
          return <span key={k} style={{ color: dicho ? (esClave ? C.rosa : C.blanco) : C.gris }}>{c.text}</span>;
        })}
      </div>
    </div>
  );
};

export const Pildora = ({ t0, t1, x, y, children, fondo = C.blanco, color = C.base, size = 30 }) => {
  const t = useT();
  if (t < t0 || (t1 != null && t >= t1)) return null;
  const s = Pop(t, t0);
  const op = t1 == null ? 1 : interpolate(t, [t1 - 0.18, t1], [1, 0], clamp);
  return <div style={{ position: "absolute", left: x, top: y, transform: `scale(${s})`, transformOrigin: "left center", opacity: op, background: fondo, color, fontFamily: FX, fontWeight: 600, fontSize: size, padding: "12px 26px", borderRadius: 999, boxShadow: "0 8px 20px rgba(0,0,0,.25)", whiteSpace: "nowrap" }}>{children}</div>;
};

export const Sello = ({ t0, t1, x, y, children, color = C.rosa, rot = -6 }) => (
  <Pildora t0={t0} t1={t1} x={x} y={y} fondo={color} color={C.blanco} size={34}><span style={{ display: "inline-block", transform: `rotate(${rot}deg)` }}>{children}</span></Pildora>
);

// Foto: si aún no existe la imagen de Magnific, un hueco rayado con su descripción (solo en storyboard)
export const Foto = ({ src, alt, style, pos = "center" }) => src ? <Img src={staticFile(src)} style={{ objectFit: "cover", objectPosition: pos, ...style }} /> : (
  <div style={{ ...style, background: "repeating-linear-gradient(45deg,#CBD2DC,#CBD2DC 14px,#DDE2E9 14px,#DDE2E9 28px)", display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", color: "#4A5568", fontFamily: FX, fontWeight: 600, fontSize: 24, padding: 20 }}>
    {"Foto Magnific · " + alt}
  </div>
);

// Cámara virtual sobre la capa de interfaces: empuje continuo + zooms de énfasis anclados a palabras.
// tomas: [{t: [t0, t1, ...], s: [s0, s1, ...], o: [x, y]}]
export const Camara = ({ tomas, children }) => {
  const t = useT();
  let s = 1, o = [540, 600];
  for (const k of tomas) {
    const ts = k.t.reduce((a, v, i) => (a.push(i && v <= a[i - 1] ? a[i - 1] + 0.01 : v), a), []);  // siempre creciente
    if (t >= ts[0] && t <= ts[ts.length - 1]) { s = interpolate(t, ts, k.s, { ...clamp, easing: Easing.inOut(Easing.cubic) }); o = k.o; }
  }
  const rx = Math.sin(t * 0.6) * 2.2, ry = Math.cos(t * 0.45) * 3, fy = Math.sin(t * 0.9) * 6;
  return (
    <AbsoluteFill style={{ perspective: 1800 }}>
      <AbsoluteFill style={{ transformOrigin: `${o[0]}px ${o[1]}px`, transform: `translateY(${fy}px) scale(${s}) rotateX(${rx}deg) rotateY(${ry}deg)` }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
