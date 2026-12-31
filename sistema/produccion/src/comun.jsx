// Piezas comunes a Kurzgesagt y Vox: tiempo, curvas y anclas de voz.
import { useCurrentFrame } from "remotion";
import { C, FPS } from "./base";
import CAPS from "./data/captions.json";
export { C, FPS };
export const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const R = (t, a, d = 0.4) => cl((t - a) / d);
export const out = (k) => 1 - Math.pow(1 - k, 3);
export const io = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
export const back = (k) => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
export const P = (t, a, d = 0.42) => (t < a ? 0 : back(R(t, a, d)));   // escala de entrada con rebote
export const useSeg = () => useCurrentFrame() / FPS;
export const az = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };  // azar fijo
const nor = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
// A("f3:palabra") o A("palabra#2", .1): segundo en que se dice esa palabra
export const A = (q, mas = 0) => { const m = /^(?:f(\d+):)?(.+?)(?:#(\d+))?$/.exec(q), L = CAPS.filter((c) => (!m[1] || c.f === +m[1]) && nor(c.text) === nor(m[2])), c = L[(+m[3] || 1) - 1]; if (!c) throw new Error("Ancla no encontrada: " + q); return c.startMs / 1000 + mas; };
