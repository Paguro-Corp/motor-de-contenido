// Reel guiado por datos: lee src/data/reel.json y src/data/captions.json, que escribe motor.py.
import React from "react";
import { Img } from "remotion";
import { registerRoot, Composition, AbsoluteFill, Audio, Sequence, staticFile, interpolate } from "remotion";
import { C, FPS, clamp, useT, Fondo, Personaje, Subtitulo, Pildora, Sello, Camara, FT, FX } from "./base.jsx";
import { Paso } from "./ui.jsx";
import { Escena } from "./Escenas.jsx";
import R from "./data/reel.json";

const CIERRE = R.escenas[R.escenas.length - 1];
const TOMAS = R.escenas.map((e, i) => {
  const fin = Math.max(e.t0 + 0.2, e.t1 - 0.02);
  return e.enfasis != null && e.enfasis > e.t0 + 0.1 && e.enfasis + 0.3 < fin
    ? { t: [e.t0 + 0.01, e.enfasis - 0.05, e.enfasis + 0.25, fin], s: [1, 1.02, 1.07, 1.07], o: [540, 420] }
    : { t: [e.t0 + 0.01, fin], s: [1, 1.04], o: [540, 420] };
});

const Reel = () => {
  const t = useT();
  const fondo = R.fondos.find((f) => t >= f.t0 && t < f.t1) || R.fondos[R.fondos.length - 1];
  return (
    <AbsoluteFill style={{ background: C.base }}>
      <Fondo tipo={fondo.tipo} t0={fondo.t0} t1={fondo.t1} />
      <Camara tomas={TOMAS}>
        {R.escenas.map((e, i) => t >= e.t0 - 0.02 && t < e.t1 + 0.06 && (
          <React.Fragment key={i}>
            <Escena e={e} />
            {e.paso && <Paso n={e.paso} t0={e.t0} t1={e.t1} />}
            {(e.sellos || []).map((s, k) => <Sello key={k} t0={s.t} t1={e.t1} x={s.x ?? 560} y={s.y ?? 880} color={s.bien ? C.naranja : C.rosa} rot={-4}>{s.texto}</Sello>)}
          </React.Fragment>
        ))}
      </Camara>
      {R.escenas.map((e, i) => (e.pildora ? <Pildora key={i} t0={e.pildora.t} t1={e.t1} x={e.pildora.x ?? 60} y={1340}>{e.pildora.texto}</Pildora> : null))}
      <Personaje nombre={R.avatar} tramos={R.tramos} golpes={R.golpes} escala={[[CIERRE.t0, 1], [CIERRE.t0 + 0.35, 1.5]]} />
      <Subtitulo clave={R.clave} top={interpolate(t, [CIERRE.t0, CIERRE.t0 + 0.3], [1056, 935], clamp)} />
      {R.prueba && <div style={{ position: "absolute", left: 0, right: 0, top: 120, textAlign: "center", fontFamily: FX, fontWeight: 700, fontSize: 28, color: "#fff" }}><span style={{ background: C.rosa, padding: "8px 24px", borderRadius: 999 }}>PRUEBA</span></div>}
      <Audio src={staticFile("voz.wav")} />
      <Audio src={staticFile("musica/base.wav")} volume={(f) => R.volumenMusica * interpolate(f / FPS, [0, 0.6, R.duracion - 1.2, R.duracion], [0, 1, 1, 0], clamp)} />
      {R.sfx.map((x, i) => (
        <Sequence key={i} from={Math.max(0, Math.round(x.t * FPS))} durationInFrames={Math.max(1, Math.round(x.dur * FPS))}>
          <Audio src={staticFile(`sfx/${x.f}.mp3`)} volume={x.vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

const P = R.portada;
const Portada = () => (
  <AbsoluteFill style={{ background: C.azul }}>
    <Fondo tipo="cuadricula" t0={0} t1={10} />
    <Img src={staticFile("logo_dark.webp")} style={{ position: "absolute", left: 390, top: 300, width: 300 }} />
    <div style={{ position: "absolute", left: 60, right: 60, top: 430, height: 660, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 30, textAlign: "center", color: "#fff", fontFamily: FT, fontWeight: 800 }}>
      <div style={{ fontSize: Math.min(84, 1900 / Math.max(12, P.linea.length)), lineHeight: 1.12, textWrap: "balance" }}>{P.linea}</div>
      {P.chico && <span style={{ background: "#fff", color: C.azul, borderRadius: 28, padding: "18px 36px", fontSize: Math.min(110, 1280 / Math.max(6, P.chico.length)), letterSpacing: -2 }}>{P.chico}</span>}
      {P.grande && <span style={{ background: C.fucsia, borderRadius: 28, padding: "18px 40px", fontSize: Math.min(148, 1250 / Math.max(6, P.grande.length)), letterSpacing: -3 }}>{P.grande}</span>}
    </div>
    <Img src={staticFile(`stickers/${R.avatar}_${P.gesto}.webp`)} style={{ position: "absolute", left: 330, top: 1130, width: 420, filter: "drop-shadow(0 14px 22px rgba(0,0,0,.35))" }} />
    {P.fuente && <div style={{ position: "absolute", left: 40, right: 40, top: 1590, textAlign: "center", color: "#fff", fontFamily: FX, fontWeight: 600, fontSize: 28 }}>Fuente: {P.fuente}</div>}
  </AbsoluteFill>
);

registerRoot(() => <><Composition id="Portada" component={Portada} durationInFrames={1} fps={FPS} width={1080} height={1920} /><Composition id="Reel" component={Reel} durationInFrames={Math.ceil(R.duracion * FPS)} fps={FPS} width={1080} height={1920} /></>);