import React from "react";
import { registerRoot, Composition, Freeze } from "remotion";
import { Montaje, Sonido, DATOS as D, AbsoluteFill, PO } from "./kit";
import { useSeg, FPS } from "../comun";
import { PASOS } from "./Pieza";
const Reel = () => <><Montaje pasos={PASOS} t={useSeg()} /><Sonido /></>;
const Portada = () => <AbsoluteFill><Montaje pasos={PASOS} t={D.portada.t} texto={false} />{D.portada.titulo && <AbsoluteFill style={{ zIndex: 9 }}><div style={{ position: "absolute", left: 0, width: 1080, top: D.portada.y || 1330, textAlign: "center", font: `600 84px/1.12 ${PO}`, color: "#fff", textShadow: "0 4px 26px rgba(10,5,40,.95), 0 0 8px rgba(10,5,40,.8)" }}>{D.portada.titulo.map((x, i) => <div key={i} style={{ color: i % 2 ? "#ffc93b" : "#fff" }}>{x}</div>)}</div></AbsoluteFill>}</AbsoluteFill>;
const p = { width: 1080, height: 1920, fps: FPS };
registerRoot(() => <><Composition id="Portada" component={Portada} {...p} durationInFrames={1} /><Composition id="Reel" component={Reel} {...p} durationInFrames={Math.ceil(D.duracion * FPS)} /></>);
