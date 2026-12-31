/* Arranque: dibuja la escena pedida en ?e=nombre */
const __pinta = await (async () => { try { if (!E[ESC]) throw new Error('No existe la escena ' + ESC); return await E[ESC](); } catch (e) { window.__mal = true; throw e; } })();
window.addEventListener('hf-seek', (e) => __pinta(e.detail.time)); __pinta(SC(ESC).t0 + .5);
window.__ready = true; window.__built = true;
