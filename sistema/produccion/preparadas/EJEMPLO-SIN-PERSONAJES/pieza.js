/* DEMO-0003 · Anotas los pedidos en papelitos. Ejemplo sin personajes ni fotos: todo se dibuja con papel. */
const rr = (g, x, y, w, h, r, c) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
const celular = () => canvas(520, 900, (g) => { rr(g, 20, 20, 480, 860, 64, '#1c2026'); rr(g, 44, 50, 432, 800, 44, '#20324d'); for (let i = 0; i < 4; i++) { rr(g, 74, 110 + i * 176, 372, 150, 20, i % 2 ? '#3a5273' : '#e7edf3'); rr(g, 96, 134 + i * 176, 200, 18, 8, i % 2 ? '#e7edf3' : '#5b6d82'); } });
const mesaMadera = (w, h, seed) => hoja(w, h, seed, (g, a, b) => { g.fillStyle = '#c9a27a'; g.fillRect(0, 0, a, b); for (let i = 0; i < 46; i++) { g.strokeStyle = `rgba(110,72,40,${.06 + .1 * hash(seed + i)})`; g.lineWidth = 2 + 5 * hash(seed + i + 50); g.beginPath(); const y = b * i / 46; g.moveTo(0, y); g.bezierCurveTo(a * .3, y + 18 * (hash(i) - .5), a * .6, y - 18 * (hash(i + 9) - .5), a, y + 6); g.stroke(); } }, { k: 190 });
const alza = (g, a = .4) => { g.children[0].rotation.x = -Math.PI / 2 + a; return g; };
const LINO = '#d9dee4', PAPELCLARO = '#dfe5ea';
const papelitos = () => canvas(900, 760, (g) => { [[60, 90, -.12, '#f7e7a6'], [330, 40, .08, '#f3c9c9'], [560, 130, -.05, '#cfe3d4'], [150, 380, .1, '#d3dff0'], [470, 400, -.09, '#f7e7a6']].forEach(([x, y, r, c], i) => { g.save(); g.translate(x + 130, y + 130); g.rotate(r); rr(g, -130, -130, 260, 260, 6, c); for (let k = 0; k < 4; k++) rr(g, -96, -80 + k * 46, [170, 130, 180, 90][(k + i) % 4], 12, 6, 'rgba(50,46,42,.5)'); g.restore(); }); });
const cuaderno = () => canvas(700, 860, (g) => { rr(g, 20, 20, 660, 820, 26, AZUL); rr(g, 56, 44, 600, 772, 10, '#fbfaf6'); for (let k = 0; k < 9; k++) { rr(g, 130, 130 + k * 74, 470, 4, 2, '#c9ced3'); if (k < 6) rr(g, 146, 96 + k * 74, [300, 240, 340, 210, 280, 250][k], 15, 7, '#59534c'); } for (let k = 0; k < 11; k++) { g.fillStyle = '#8f979f'; g.beginPath(); g.arc(60, 90 + k * 68, 13, 0, 7); g.fill(); } });
const ver = (sc, t, l, K) => { const c = cam(sc, K, t); aim(c); l(c.x, c.z); develop(t, new V3(c.x, .2, c.z), .7); };
const E = {
  /* f1 y f2. La mesa llena de papelitos */
  async gancho() {
    const sc = SC('gancho'), l = luces(0xfff3e4, 7); scene.add(desk(LINO)); pon(mesaMadera(5.2, 4.6, 11), 0, .03, 1.5, -.02); const p = pon(cutout(papelitos(), { width: 3.4, edge: .05 }), -.1, .1, 1.35, .05);
    const h = headline(['Pedidos', 'en papelitos'], { width: 3.7, highlight: 'papelitos' }), u = para(h, { x: 0, y: .04, z: -2.0, lean: .5 }); h.position.y = .1 + h.userData.height / 2; const s = alza(pon(strip('¿Cuántos se pierden?', { size: .25, bg: FUC, fg: '#fff', seed: 9 }), 0, .7, 3.3, .03)), a = A('f2:pierden'), sw = A('f1:papelitos');
    return (t) => { u.open(1 + jitter(6, t, .004)); h.userData.swipe(ya(t, sw) ? poses([.3, .7, 1], t, sw) : 0); p.rotation.y = .05 + jitter(3, t, .003); cae(s, t, a - .15, .3, 1.6, 1.3, .3, 21); ver(sc, t, l, { x: 0, y: .2, z: [[0, .2], [1, .75]], dist: [[0, 13.2], [1, 14.6]], el: [[0, 52], [1, 62]], az: [[0, -9], [1, 3]] }); };
  },
  /* f3 y f4. Una cifra de ejemplo: se ve igual que una real, con su fuente */
  async dato() {
    const sc = SC('dato'), l = luces(0xfffaf4, 7.4); scene.add(desk('#e6e9ec')); pon(papel(1, 5, 93, AZUL), -3.6, .015, -3.2, .18);
    const P = (g, x, y, c, i) => { const r = c * .37, X = x + c / 2, Y = y + c / 2, f = i < 30 ? 1 : 0; g.fillStyle = '#d3d8dd'; g.beginPath(); g.arc(X, Y, r, 0, 7); g.fill(); if (f) { g.save(); g.beginPath(); g.rect(X - r, Y - r, 2 * r * f, 2 * r); g.clip(); g.fillStyle = AZUL; g.beginPath(); g.arc(X, Y, r, 0, 7); g.fill(); g.restore(); } };
    pon(fichas100(4.0, 21, P), 0, .05, -1.0, 0); const n = alza(pon(cifra(3.3, 1.6, 61, () => '30', { px: .92, c: AZUL, pie: 'de cada 100 se pierden', pp: .225 }), 0, .55, 2.0, -.03), .35), F = pon(hoja(4.3, .78, 78, (g, w, h, k) => { g.textAlign = 'center'; g.fillStyle = INK; g.font = `600 ${.21 * k}px Inter`; g.fillText('Cifra inventada', w / 2, .33 * k); g.fillText('Solo para el ejemplo', w / 2, .6 * k); }, { k: 400 }), 0, .2, 3.45, .01), a = A('f4:30'), md = alza(pon(strip('CASI UNO DE CADA TRES', { size: .22, bg: AZUL, fg: '#fff', seed: 64 }), 0, .5, 1.9, -.02), .3), am = A('f3:uno');
    return (t) => { cae(md, t, am - .25, -.5, 1.5, 1.2, .3, 93); if (onTwos(t) > a - .2) md.visible = false; cae(n, t, a - .15, .6, 1.8, 1.4, -.4, 91); cae(F, t, A('f4:ejemplo') - .1, 0, 1, .8, .1, 92); ver(sc, t, l, { x: 0, y: .1, z: [[0, .2], [1, .75]], dist: [[0, 13.2], [1, 14]], el: [[0, 62], [1, 70]], az: [[0, -6], [1, 3]] }); };
  },
  /* f5 a f7. Un solo lugar: lo que hay en la mesa cambia, la mesa no */
  async mesa() {
    const sc = SC('mesa'), l = luces(0xfff1df, 7); scene.add(desk(LINO)); pon(mesaMadera(5.3, 5.4, 12), 0, .03, .3, .01);
    const O = [[papelitos(), 3.3, 'f5:papelitos', 'JÚNTALOS', AZUL, '#fff'], [cuaderno(), 2.3, 'f6:cuaderno', 'UN CUADERNO', PAPER, INK], [celular(), 1.75, 'f7:foto', 'Y UNA FOTO', FUC, '#fff']].map(([c, w, q, tx, bg, fg], i) => ({ g: pon(cutout(c, { width: w, edge: .05 }), 0, .12 + i * .03, .2, [.04, -.03, .12][i]), s: alza(pon(strip(tx, { size: .27, bg, fg, seed: 30 + i }), 0, .6, 3.0, (i - 1) * .03), .3), a: A(q) }));
    const ti = pon(strip('UN SOLO LUGAR', { size: .26, bg: PAPER, seed: 40 }), 0, .15, -3.1, -.02), m = A('f5:hoy');
    return (t) => { cae(ti, t, m - .1, 0, 1.3, 1, .2, 50); O.forEach((o, i) => { const sig = O[i + 1], fin = sig ? sig.a - .12 : 1e9, fu = onTwos(t) >= fin; cae(o.g, t, o.a - .2, i % 2 ? 1.6 : -1.6, 1.8, .6, .5, 51 + i); cae(o.s, t, o.a - .05, .3, 1.2, 1, .2, 55 + i); if (fu) { const k = Math.min(1, (onTwos(t) - fin) / .25); o.g.visible = o.s.visible = k < 1; o.g.position.x = (i % 2 ? -5 : 5) * k; o.s.position.x = (i % 2 ? 4 : -4) * k; } }); ver(sc, t, l, { x: 0, y: .1, z: [[0, .1], [1, .25]], dist: [[0, 13.6], [1, 14.8]], el: [[0, 66], [1, 74]], az: [[0, 7], [1, -4]] }); };
  },
  /* f8. Tres pasos, uno por palabra */
  async gestos() {
    const sc = SC('gestos'), l = luces(0xf3f2ee, 7); scene.add(desk('#8d9aa8')); const cu = pon(cutout(cuaderno(), { width: 2.0, edge: .04 }), 0, .06, -1.5, .06);
    const T = [['QUIÉN PIDIÓ', 'f8:quién', .95, PAPER, INK], ['QUÉ PIDIÓ', 'f8:qué', 1.95, AZUL, '#fff'], ['CUÁNDO SE ENTREGA', 'f8:cuándo', 2.95, FUC, '#fff']].map(([x, q, z, bg, fg], j) => ({ g: alza(pon(strip(x, { size: .25, bg, fg, seed: 120 + j }), 0, .25 + j * .04, z, (j - 1) * .025), .2), a: A(q) }));
    return (t) => { cu.rotation.y = .06 + jitter(4, t, .003); T.forEach((o, i) => cae(o.g, t, o.a - .08, i % 2 ? .8 : -.8, 1.4, 1, .25, 140 + i)); ver(sc, t, l, { x: 0, y: .2, z: [[0, .2], [1, .85]], dist: [[0, 12.4], [1, 13.6]], el: [[0, 50], [1, 60]], az: [[0, 10], [1, -4]] }); };
  },
  /* f9. El pedido y el logo */
  async cierre() {
    const sc = SC('cierre'), l = luces(0xfff6ec, 7); scene.add(desk('#eef1f4')); pon(papel(5.0, 4.2, 181, PAPELCLARO), 0, .02, .2, -.03); const q = alza(pon(strip('Más ideas para', { size: .32, bg: PAPER, seed: 185 }), 0, .4, -.55, -.02), .3), q2 = alza(pon(strip('tu negocio', { size: .32, bg: PAPER, seed: 187 }), 0, .45, .35, .02), .3), c = alza(pon(strip('SÍGUENOS', { size: .3, bg: FUC, fg: '#fff', seed: 186 }), 0, .5, 1.5, .02), .3);
    const lg = await lienzo('logo.webp', 760), ta = pon(hoja(2.6, .95, 188, (g, w, h, k) => { const u = 2.0 * k; g.drawImage(lg, (w - u) / 2, (h - u * lg.height / lg.width) / 2, u, u * lg.height / lg.width); }, { k: 380, bg: '#ffffff' }), 0, .12, -2.6, .02), a = A('f9:ideas'), b = A('f9:negocio');
    return (t) => { cae(q, t, a - .1, -.4, 1.5, 1.2, .3, 193); cae(q2, t, a + .1, .4, 1.5, 1.2, -.3, 195); cae(c, t, b - .1, .5, 1.3, 1.1, -.25, 194); cae(ta, t, sc.t0 + .1, 0, 1.2, .9, .2, 196); ver(sc, t, l, { x: 0, y: .2, z: [[0, -.1], [1, .1]], dist: [[0, 12.8], [1, 13.8]], el: [[0, 56], [1, 64]], az: [[0, -7], [1, 3]] }); };
  },
};
