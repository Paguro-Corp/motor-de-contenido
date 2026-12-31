/**
 * Disparador 1.0.1 de {{marca_nombre}}. Vive en la hoja Base de ideas.
 * Cuando el responsable cambia un color, arranca la tarea "Producción {{marca_nombre}}" en menos de un minuto.
 * Cada 5 minutos: actualiza el avance y arranca otra corrida si queda algo aprobado por producir.
 * No aprueba, no publica y no gasta. Si se quita un verde, anula el permiso al instante.
 * La clave va solo en Propiedades de la secuencia de comandos: TOKEN_TAREA. Nunca en la hoja ni en un chat.
 */
const VERSION = '1.0.1';
const TAREA = '{{tarea_produccion}}';
const CALENDARIO = '{{id_calendario}}';
const SEMANA = 'Aprobar semana', ZONA = '{{marca_zona}}';
const ESPERA = 40 * 1000;          // junta varios cambios seguidos en un solo arranque
const DESCANSO = 10 * 60 * 1000;   // mínimo entre arranques del reloj
const MAX_DIA = 24, MAX_IGUAL = 2; // topes para no repetir corridas sin fin
const AVANCE = { PUBLISHED: '✅ Publicado', PUBLISHING: '🗓️ Listo y programado', QUEUED: '🗓️ Listo y programado', READY: '🗓️ Listo y programado' };

/** Ejecutar una vez, después de poner TOKEN_TAREA. */
function instalar() {
  if (!prop_('TOKEN_TAREA')) throw new Error('Falta la propiedad TOKEN_TAREA');
  const libro = SpreadsheetApp.getActive();
  tabla_(libro.getSheetByName('Ideas')); decisiones_(); candadoLibre_();
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('alCambiar').forSpreadsheet(libro).onEdit().create();
  ScriptApp.newTrigger('reloj').timeBased().everyMinutes(5).create();
  const r = arrancar_('Instalación');
  const m = r ? 'DISPARADOR INSTALADO. Se arrancó una corrida de prueba.' : 'Instalado, pero la prueba no arrancó: ' + prop_('ULTIMO_ERROR');
  console.log(m); return m;
}

/** el responsable cambió una celda. Los cambios que hace el sistema no pasan por aquí. */
function alCambiar(e) {
  const ideas = tocadas_(e.range); if (!ideas.length) return 'NADA';
  if (e.range.getSheet().getName() === 'Ideas') espejo_(ideas);
  SpreadsheetApp.flush();
  const verdes = colores_(); let quitadas = 0;
  ideas.forEach(i => { if (verdes[i] !== 'APROBADO') quitadas += frenar_(i); });
  if (!quitadas && !ideas.some(i => verdes[i] === 'APROBADO')) return 'SIN VERDE';
  const marca = String(Date.now()) + Math.random();
  guardar_('CAMBIO', marca); guardar_('POR_REVISAR', 'SI');
  Utilities.sleep(ESPERA);
  if (prop_('CAMBIO') !== marca) return 'OTRO CAMBIO SIGUE';
  if (!candadoLibre_()) return 'EN CURSO: LO TOMA EL RELOJ';
  return arrancar_('Cambio de color en la hoja') ? 'ARRANCÓ' : 'ERROR';
}

function reloj() {
  const c = LockService.getScriptLock(); if (!c.tryLock(1000)) return 'OCUPADO';
  try {
    avance_();
    const cola = enCola_(), revisar = prop_('POR_REVISAR') === 'SI';
    if (!cola.length && !revisar) return 'NADA';
    if (!candadoLibre_()) return 'EN CURSO';
    if (Date.now() - Number(prop_('ULTIMO') || 0) < DESCANSO) return 'DESCANSO';
    const firma = cola.join(',');
    const veces = prop_('FIRMA') === firma ? Number(prop_('VECES') || 0) : 0;
    if (!revisar && veces >= MAX_IGUAL) return 'YA SE INTENTÓ: SIGUE LA CORRIDA DE CADA HORA';
    if (!arrancar_('Quedan ideas aprobadas por producir')) return 'ERROR';
    guardar_('FIRMA', firma); guardar_('VECES', String(veces + 1));
    return 'ARRANCÓ';
  } finally { c.releaseLock(); }
}

/** Arranca la tarea de Claude. No lleva datos: la tarea lee la hoja y decide con sus reglas. */
function arrancar_(motivo) {
  const hoy = Utilities.formatDate(new Date(), ZONA, 'yyyy-MM-dd');
  const n = prop_('DIA') === hoy ? Number(prop_('HOY') || 0) : 0;
  if (n >= MAX_DIA) { guardar_('ULTIMO_ERROR', 'Tope de ' + MAX_DIA + ' arranques por día'); return false; }
  guardar_('ULTIMO', String(Date.now()));
  let cod = 0, txt = '';
  try {
    const r = UrlFetchApp.fetch('https://api.anthropic.com/v1/claude_code/routines/' + TAREA + '/fire', {
      method: 'post', contentType: 'application/json', muteHttpExceptions: true,
      headers: { Authorization: 'Bearer ' + prop_('TOKEN_TAREA'), 'anthropic-version': '2026-10-21' },
      payload: JSON.stringify({ text: 'Arranque automático desde la Base de ideas. Motivo: ' + motivo + '. Leer la hoja y seguir las instrucciones de la tarea.' })
    });
    cod = r.getResponseCode(); txt = r.getContentText();
  } catch (x) { txt = String(x); }
  if (cod === 200) { guardar_('DIA', hoy); guardar_('HOY', String(n + 1)); guardar_('POR_REVISAR', ''); guardar_('ULTIMO_ERROR', ''); return true; }
  guardar_('POR_REVISAR', 'SI'); guardar_('ULTIMO_ERROR', cod + ' ' + txt.slice(0, 200));
  if ([400, 401, 403, 404].indexOf(cod) >= 0) avisar_(hoy, 'La hoja no pudo arrancar la producción (error ' + cod + '). La corrida de cada hora sigue funcionando. Suele ser la clave: generar otra en la tarea y pegarla en TOKEN_TAREA.');
  return false;
}
function avisar_(hoy, texto) {
  if (prop_('AVISO') === hoy) return;
  guardar_('AVISO', hoy); MailApp.sendEmail(Session.getEffectiveUser().getEmail(), '{{marca_nombre}}: revisar el disparador', texto);
}

/** Anula el permiso de una idea que dejó de estar en verde. El publicador no envía nada sin ese permiso. */
function frenar_(idea) {
  const d = decisiones_(), pubs = calendario_().filter(r => r['Idea de origen'] === idea && r['Tipo de registro'] === 'REAL' && ['PUBLISHED', 'CANCELLED'].indexOf(r['Estado']) < 0).map(r => r['Publication ID']);
  const f = d.filas.filter(r => r['Estado'] === 'Vigente' && ((r['Tipo'] === 'Aprobación de idea' && r['Aplica a'] === idea) || (r['Tipo'] === 'Aprobación' && pubs.indexOf(r['Publication ID']) >= 0)));
  const s = 'Retirada por el responsable en la hoja, ' + Utilities.formatDate(new Date(), ZONA, 'yyyy-MM-dd HH:mm');
  f.forEach(r => d.hoja.getRange(r._f, d.cols.indexOf('Estado') + 1).setValue(s));
  if (f.length) SpreadsheetApp.flush();
  return f.length;
}

/** Estado real de cada pieza, tomado del Calendario. Solo escribe lo que cambió. */
function avance_() {
  const h = SpreadsheetApp.getActive().getSheetByName('Ideas'), t = tabla_(h), ult = {};
  calendario_().forEach(r => { if (r['Tipo de registro'] === 'REAL' && r['Idea de origen'] && r['Estado'] !== 'CANCELLED') ult[r['Idea de origen']] = r; });
  t.filas.forEach(f => {
    const r = ult[f['ID']]; if (!r) return;
    const v = { 'Avance': AVANCE[r['Estado']] || '⚠️ Error: revisar en el Calendario', 'Video final': r['Archivo multimedia'], 'Enlace publicado': r['URL de publicación'] };
    Object.keys(v).forEach(c => { if (v[c] && f[c] !== v[c]) h.getRange(f._f, t.cols.indexOf(c) + 1).setValue(v[c]); });
  });
  h.getParent().getSheetByName(SEMANA).getRange('B4').setValue(Utilities.formatDate(new Date(), ZONA, 'yyyy-MM-dd HH:mm'));
}

/** Ideas en verde que todavía no se han producido y cuya fecha no ha pasado. */
function enCola_() {
  const libro = SpreadsheetApp.getActive(), verdes = colores_(), hoy = Utilities.formatDate(new Date(), ZONA, 'yyyy-MM-dd'), plan = {};
  tabla_(libro.getSheetByName('Plan semanal')).filas.forEach(p => { plan[p['ID idea']] = p; });
  return Object.keys(verdes).filter(i => {
    if (verdes[i] !== 'APROBADO' || /^TEST-/.test(i)) return false;
    const p = plan[i]; if (!p) return true;
    return p['Fecha de publicación'] > hoy && ['Lista', 'Fallida', 'Reautorizar'].indexOf(p['Estado']) < 0;
  }).sort();
}

/** Si el responsable marca en Ideas una idea de la semana, el color pasa a Aprobar semana y la celda vuelve a ser su espejo. */
function espejo_(ideas) {
  const libro = SpreadsheetApp.getActive(), s = libro.getSheetByName(SEMANA), t = tabla_(libro.getSheetByName('Ideas')), k = t.cols.indexOf('Estado') + 1;
  s.getRange('A8:E40').getDisplayValues().forEach((f, i) => {
    if (ideas.indexOf(f[0]) < 0) return;
    const x = t.filas.filter(q => q['ID'] === f[0])[0], v = x['Estado'];
    if (['🟡 PENDIENTE', '🟢 APROBADO', '🔴 RECHAZADO'].indexOf(v) >= 0) s.getRange(8 + i, 5).setValue(v);
    t.hoja.getRange(x._f, k).setFormula("='" + SEMANA + "'!E" + (8 + i));
  });
}

/** Color que vale para cada idea: el de Aprobar semana si está en la semana, o el de Ideas. */
function colores_() {
  const libro = SpreadsheetApp.getActive(), o = {};
  tabla_(libro.getSheetByName('Ideas')).filas.forEach(f => { o[f['ID']] = color_(f['Estado']); });
  libro.getSheetByName(SEMANA).getRange('A8:E40').getDisplayValues().forEach(f => {
    if (f[0]) o[f[0]] = color_(f[4]);
  });
  return o;
}
function color_(v) { const t = String(v).toUpperCase(), h = ['APROBADO', 'RECHAZADO', 'PENDIENTE'].filter(k => t.indexOf(k) >= 0); return h.length === 1 ? h[0] : 'PENDIENTE'; }
function tocadas_(r) {
  const h = r.getSheet(), n = h.getName(), a = r.getRow(), b = a + r.getNumRows() - 1, c1 = r.getColumn(), c2 = c1 + r.getNumColumns() - 1, out = [];
  let col, ini, fin;
  if (n === SEMANA) { col = 5; ini = 8; fin = 40; }
  else if (n === 'Ideas') { col = tabla_(h).cols.indexOf('Estado') + 1; ini = 2; fin = h.getLastRow(); }
  else return out;
  if (col < c1 || col > c2) return out;
  for (let f = Math.max(a, ini); f <= Math.min(b, fin); f++) { const i = h.getRange(f, 1).getDisplayValue(); if (i) out.push(i); }
  return out;
}
function tabla_(h) {
  if (!h) throw new Error('Falta una pestaña');
  const v = h.getDataRange().getDisplayValues(), cols = v[0];
  return { hoja: h, cols: cols, filas: v.slice(1).map((f, i) => { const o = { _f: i + 2 }; cols.forEach((c, k) => { o[c] = f[k]; }); return o; }).filter(o => o[cols[0]]) };
}
function decisiones_() { return tabla_(SpreadsheetApp.openById(CALENDARIO).getSheetByName('Decisiones')); }
function calendario_() { return tabla_(SpreadsheetApp.openById(CALENDARIO).getSheetByName('Calendario')).filas; }
function candadoLibre_() {
  const f = SpreadsheetApp.openById(CALENDARIO).getSheetByName('Estado del proyecto').getDataRange().getDisplayValues().filter(r => r[1] === 'Candado de producción')[0];
  if (!f) throw new Error('Falta el candado de producción');
  const m = /hasta (\d{4}-\d\d-\d\d \d\d:\d\d)/.exec(f[2]);
  return f[2] === 'LIBRE' || (!!m && m[1] < Utilities.formatDate(new Date(), ZONA, 'yyyy-MM-dd HH:mm'));
}
function prop_(k) { return String(PropertiesService.getScriptProperties().getProperty(k) || '').trim(); }
function guardar_(k, v) { PropertiesService.getScriptProperties().setProperty(k, v); }
