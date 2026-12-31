/* Tiempos de la voz y piezas para datos. Todo sale de tiempos.json (lo escribe motor.py). */
const __T = await (await fetch('tiempos.json')).json(), __n = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
/** A('f3:palabra') o A('palabra#2', .1): segundo en que se dice esa palabra */
const A = (q, mas = 0) => { const m = /^(?:f(\d+):)?(.+?)(?:#(\d+))?$/.exec(q), L = __T.caps.filter((c) => (!m[1] || c.f === +m[1]) && __n(c.text) === __n(m[2])), c = L[(+m[3] || 1) - 1]; if (!c) throw new Error('Ancla no encontrada: ' + q); return c.startMs / 1000 + mas; };
/** SC('barras') = {t0,t1} de la escena */
const SC = (n) => { const e = __T.escenas.find((x) => x.tipo === String(n)); if (!e) throw new Error('La escena ' + n + ' no está en el plan'); return e; };
/** desde(t,a): el tiempo en doses ya pasó de a */
const ya = (t, a) => onTwos(t) >= a - .01;
/** cam(sc,{x:[[0,v],[1,v]],...}): claves de cámara en fracción de la escena (0 a 1) */
const AIRE = 1.1; // la cámara se aleja 10 % para dejar aire a los lados
const cam = (sc, K, t) => { const o = {}; for (const k in K) o[k] = Array.isArray(K[k]) ? keys(K[k].map(([u, v]) => [sc.t0 + u * (sc.t1 - sc.t0), v]), t) : K[k]; if (o.dist) o.dist *= AIRE; return o; };
/** Barra de papel acostada que crece desde su base: .crece(0..1). alto en unidades de mesa */
const barra = (ancho, alto, color, x, z, y = .08, seed = 1) => { const m = sheet(rectCut(ancho, alto, seed, .02).map(([a, b]) => [a, b + alto / 2]), { color, back: color }), g = flat(m); g.position.set(x, y, z); scene.add(g); g.crece = (k) => { const q = Math.max(.001, k); m.scale.y = q; g.visible = k > .002; }; g.crece(0); return g; };
/** Columna de papel de pie, con frente, costado y tapa */
const columna = (w, h, d, color, lado, x, z) => { const g = new THREE.Group(), mk = (W2, H2, c, s) => sheet(rectCut(W2, H2, s, .012), { color: c, back: c }); const f = mk(w, h, color, 3); f.position.set(0, h / 2, d / 2); const b = mk(w, h, lado, 4); b.position.set(0, h / 2, -d / 2); const l = mk(d, h, lado, 5); l.rotation.y = Math.PI / 2; l.position.set(w / 2, h / 2, 0); const r = mk(d, h, lado, 6); r.rotation.y = Math.PI / 2; r.position.set(-w / 2, h / 2, 0); const t = mk(w, d, PAPER, 7); t.rotation.x = -Math.PI / 2; t.position.set(0, h, 0); g.add(f, b, l, r, t); g.position.set(x, .02, z); scene.add(g); g.crece = (k) => { g.scale.y = Math.max(.001, k); g.visible = k > .002; }; g.crece(0); return g; };
/** Cifra grande que cuenta: hoja de papel que se vuelve a imprimir. .va(valor) */
const cifra = (w, h, seed, fmt, o = {}) => { const m = hoja(w, h, seed, null, { k: o.k || 320, bg: o.bg }); let was = null; m.va = (v) => { const s = fmt(v); if (s === was) return m; was = s; m.userData.re((g, a, b, k) => { negra(g, s, a / 2, b / 2 + (o.px || .5) * k * .36, (o.px || .5) * k, o.c || INK, 'center'); if (o.pie) { g.font = `600 ${(o.pp || .16) * k}px Inter`; g.fillStyle = o.cp || '#5b554d'; g.textAlign = 'center'; g.fillText(o.pie, a / 2, b - .14 * k); } }); return m; }; return m.va(0); };
/** Cuadrícula de fichas impresas (100 por defecto). dibuja(g, x, y, lado, i) */
const fichas100 = (lado, seed, dibuja, n = 10, bg) => hoja(lado, lado, seed, (g, w, h, k) => { const c = w * .92 / n; for (let i = 0; i < n * n; i++) dibuja(g, w * .04 + (i % n) * c, h * .04 + (i / n | 0) * c, c, i); }, { k: 260, bg });
/** Local pequeño dibujado: toldo, vitrina y puerta */
const local = (g, x, y, c, tinta1 = '#4a453f', toldo = '#8d877b', luz = null, claro = '#c8c1b3') => { const u = c / 10; g.fillStyle = tinta1; g.fillRect(x + 1.6 * u, y + 3.4 * u, 6.8 * u, 5 * u); g.fillStyle = luz || '#efe7d6'; g.fillRect(x + 2.3 * u, y + 5 * u, 2.9 * u, 2.1 * u); g.fillRect(x + 6 * u, y + 5 * u, 1.6 * u, 3.4 * u); g.fillStyle = tinta1; g.fillRect(x + 1.1 * u, y + 1.3 * u, 7.8 * u, .5 * u); for (let i = 0; i < 5; i++) { g.fillStyle = i % 2 ? claro : toldo; g.beginPath(); const a = x + (1.1 + i * 1.56) * u; g.moveTo(a, y + 1.6 * u); g.lineTo(a + 1.56 * u, y + 1.6 * u); g.lineTo(a + 1.56 * u, y + 3.8 * u); g.arc(a + .78 * u, y + 3.8 * u, .78 * u, 0, Math.PI); g.closePath(); g.fill(); } };
/** Ficha de fuente: título, líneas y banda de marcador. .marca(0..1) */
const fuente = (w, titulo, lineas, seed = 5) => { const h = 1.1 + lineas.length * .52 + titulo.length * .62, m = hoja(w, h, seed, (g, a, b, k) => { negra(g, 'FUENTE', .3 * k, .46 * k, .2 * k, '#6b655b'); g.fillStyle = INK; g.fillRect(.3 * k, .6 * k, a - .6 * k, 4); titulo.forEach((s, i) => serif(g, s, .3 * k, (1.15 + i * .6) * k, Math.min(.52, (w - .7) / (.47 * Math.max(...titulo.map((x) => x.length)))) * k)); lineas.forEach((s, i) => { g.font = `600 ${.235 * k}px Inter`; g.fillStyle = INK; g.textAlign = 'left'; g.fillText(s, .3 * k, (.95 + titulo.length * .6 + .3 + i * .46) * k); }); }, { k: 300 }); m.userData.alto = h; return m; };
/** Círculo a marcador */
const circulo = (r, color = FUC, g = .09) => tinta(r * 2.4, r * 2.4, [Array.from({ length: 50 }, (_, i) => { const a = -1.9 + i / 49 * 6.9, q = r * (1 + .06 * Math.sin(a * 1.3)); return [r * 1.2 + Math.cos(a) * q, r * 1.2 + Math.sin(a) * q * .92]; })], color, g);
/** Resaltador: trazo translúcido que deja leer el texto */
const resalta = (w, h, color = NAR) => { const m = tinta(w, h, [curva([[.12, h / 2], [w / 2, h * .42], [w - .12, h * .55]])], color, h * .78); m.material.opacity = .42; return m; };
