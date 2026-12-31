/**
 * PUBLICADOR DE INSTAGRAM. Versión 1.0.1, 26 de diciembre de 2026.
 * Cambio frente a la 1.0.0: Instagram API with Unified Login (graph.facebook.com y token de System User).
 *
 * Publica en Instagram (la cuenta autorizada) lo que el Calendario Editorial tenga aprobado y en hora.
 * Este archivo no contiene claves. Van en Configuración del proyecto > Propiedades de la secuencia de comandos.
 *
 * Para usarlo, elegir una función en el menú del editor y pulsar Ejecutar:
 *   paso1_base, paso2_supabase, paso3_instagram, paso4_pruebas, paso5_reloj
 *   modo_DISABLED, modo_DRY_RUN, modo_LIVE, PARADA_DE_EMERGENCIA, verEstado, aceptar_accesos_extra
 * Las funciones que terminan en _ son internas y no aparecen en el menú.
 */

const VERSION = '1.0.1';
const HOJA_ID = '{{id_calendario}}';
const CUENTA = '{{red_cuenta}}';
const RESPONSABLE = '{{aprobador}}';
const ZONA = '{{marca_zona}}';
const MARCA = '{{marca_nombre}}', PRE = '{{marca_prefijo}}'; // nombre de la marca y prefijo de sus piezas
const GRAPH = 'https://graph.facebook.com';
const GRAPH_VERSION = 'v27.0';
const IG_ID = '{{ig_id}}';        // Única cuenta donde se publica. No es una clave.
const META_APP_ID = '{{meta_app_id}}';   // La aplicación de Meta de la marca. No es una clave.
const PERMISOS = ['instagram_basic', 'instagram_content_publish']; // Los que Meta pide para publicar con Unified Login.
const PERMISOS_NEUTROS = ['public_profile'];                        // Meta lo agrega siempre.
const BUCKET = 'instagram-media-temp';
const PREFIJO = 'ig/';
const IMAGEN_DE_PRUEBA = '{{imagen_prueba}}'; // Un JPEG de Drive, entre 4:5 y 1.91:1. Solo se lee o se copia al depósito privado.

const MIN = 60 * 1000, DIA = 24 * 60 * MIN, MB = 1024 * 1024;
const VENTANA = 120 * MIN;          // DEC-005: con más de 2 horas de retraso no sale.
const GRACIA_EN_CURSO = 30 * MIN;   // margen extra para una publicación que ya empezó.
const ESPERA_DUDOSA = 4 * MIN;      // tiempo mínimo antes de repetir media_publish del mismo contenedor.
const FIRMA_SEG = 2 * 60 * 60;      // duración de la URL firmada que recibe Meta.
const MAX_VIDEO = 48 * MB, MAX_IMAGEN = 8 * MB;
const PRESUPUESTO = 200 * 1000;     // no esperar más allá de esto en una ejecución (el límite de Google es 6 minutos).
const EN_COLA = 'En cola del publicador';

const COLUMNAS = ['Publication ID', 'Content ID', 'Tipo de registro', 'Plataforma', 'Cuenta de destino', 'Formato',
  'Fecha de publicación', 'Hora', 'Zona horaria', 'Estado', 'Aprobación', 'Responsable de aprobación', 'Fecha de aprobación',
  'Versión del contenido', 'Versión aprobada del contenido', 'Caption', 'CTA', 'Hashtags', 'Guía interactiva',
  'Archivo multimedia', 'Portada', 'Metadata vigente', 'Siguiente acción', 'Publicado el', 'ID externo', 'URL de publicación',
  'Intentos', 'Último error', 'Última actualización', 'Destino autorizado', 'Fecha y hora autorizadas', 'Huella aprobada', 'Programación'];
const COLS_DEC = ['Estado', 'Tipo', 'Quién', 'Publication ID', 'Huella aprobada', 'Modo'];
const COLS_EJ = ['ID ejecución', 'Fecha y hora', 'Responsable', 'Tipo de registro', 'Content ID', 'Publication ID', 'Etapa', 'Acción',
  'Estado anterior', 'Estado nuevo', 'Resultado', 'Error', 'Archivo o enlace', 'Siguiente acción'];

/* ==================== FUNCIONES DEL MENÚ ==================== */

/** Paso 1. Comprueba el Calendario y Drive. No necesita claves. Deja el modo en DISABLED. */
function paso1_base() {
  props_().setProperty('MODO', 'DISABLED');
  const cal = leer_('Calendario', COLUMNAS), dec = leer_('Decisiones', COLS_DEC), ej = leer_('Ejecuciones', COLS_EJ);
  const pruebas = cal.filter(esTest_).length;
  const f = DriveApp.getFileById(IMAGEN_DE_PRUEBA), m = medidasJpeg_(f.getBlob().getBytes());
  const r = ['MODO: ' + modo_(), 'Interruptor de la hoja: ' + (interruptor_() ? 'ENCENDIDA' : 'APAGADA'),
    'Calendario: ' + cal.length + ' filas, ' + pruebas + ' de prueba', 'Decisiones: ' + dec.length, 'Ejecuciones: ' + ej.length,
    'Drive: ' + f.getName() + ', ' + f.getSize() + ' bytes, ' + (m ? m.ancho + ' x ' + m.alto : 'sin medidas')];
  registrar_({ 'Acción': 'Publicador ' + VERSION + ' instalado. Paso 1: ' + r.join('. '), 'Siguiente acción': 'Configurar Supabase' });
  return decir_('PASO 1 BIEN', r);
}

/** Paso 2. Copia una imagen al depósito privado, abre la URL firmada, comprueba que sin firma no abre, y la borra. */
function paso2_supabase() {
  const r = probarDeposito_();
  registrar_({ 'Acción': 'Paso 2, Supabase: ' + r.join('. '), 'Siguiente acción': 'Configurar Instagram' });
  return decir_('PASO 2 BIEN', r);
}

/** Paso 3. Confirma con lecturas que el token llega a la cuenta autorizada y qué más puede hacer. No publica. */
function paso3_instagram() {
  const c = cuenta_(), a = exigirAcceso_(), rec = recientes_();
  if (!rec.ok) throw new Error('La cuenta responde, pero no se pudo leer su contenido: ' + rec.error);
  const r = ['Cuenta: @' + c.username, 'Instagram ID: ' + c.id, 'Permisos necesarios: ' + (a.permisos ? 'concedidos' : 'sin comprobar'),
    'Vencimiento del token: ' + vence_(), 'Publicaciones recientes leídas: ' + rec.lista.length,
    'Por revisar antes de LIVE: ' + (a.pendientes.join('; ') || 'nada')];
  registrar_({ 'Acción': 'Paso 3, Instagram con Unified Login: ' + r.join('. '), 'Siguiente acción': a.pendientes.length ? 'Revisar los accesos del token' : 'Ejecutar paso4_pruebas' });
  rec.lista.slice(0, 10).forEach(x => console.log(x.timestamp + '  ' + x.media_type + '  ' + x.permalink + '  ' + String(x.caption || '').slice(0, 60)));
  return decir_('PASO 3 BIEN', r);
}

/** Solo el responsable, y solo si ya se intentó reducir los accesos. Si después cambian, hay que aceptarlos otra vez. */
function aceptar_accesos_extra() {
  cuenta_();
  const a = exigirAcceso_();
  if (!a.pendientes.length) return decir_('NADA POR ACEPTAR', ['El token solo tiene los accesos necesarios.']);
  props_().setProperty('ACCESOS_ACEPTADOS', sha_(a.pendientes.join('|')));
  registrar_({ 'Acción': 'El responsable aceptó estos accesos del token: ' + a.pendientes.join('; ') });
  return decir_('ACEPTADO', a.pendientes);
}

/** Paso 4. Pruebas de aceptación 2 a 14. No publica y no cambia el Calendario. La 12 completa se hace con prueba_concurrencia. */
function paso4_pruebas() {
  const res = pruebas_(), mal = res.filter(x => !x.ok);
  if (mal.length) props_().deleteProperty('PRUEBAS_OK');
  else props_().setProperty('PRUEBAS_OK', JSON.stringify({ version: VERSION, t: ahora_() }));
  const lineas = res.map(x => (x.ok ? 'BIEN  ' : 'FALLA ') + x.n + '. ' + x.nombre + ': ' + x.detalle);
  registrar_({ 'Acción': 'Pruebas de aceptación del publicador ' + VERSION + ': ' + (res.length - mal.length) + ' de ' + res.length + ' bien',
    'Resultado': mal.length ? 'ERROR' : 'OK', 'Error': mal.map(x => x.n + '. ' + x.nombre + ': ' + x.detalle).join(' | '),
    'Siguiente acción': mal.length ? 'Corregir lo que falla y repetir paso4_pruebas' : 'Ejecutar paso5_reloj y prueba_concurrencia' });
  return decir_(mal.length ? 'HAY FALLAS' : 'PASO 4 BIEN', lineas);
}

/** Paso 5. Crea el reloj de cada 5 minutos y el mantenimiento diario. En DISABLED el reloj no publica. */
function paso5_reloj() {
  ScriptApp.getProjectTriggers().forEach(t => {
    if (['cicloPublicador', 'mantenimientoDiario'].indexOf(t.getHandlerFunction()) >= 0) ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('cicloPublicador').timeBased().everyMinutes(5).create();
  ScriptApp.newTrigger('mantenimientoDiario').timeBased().everyDays(1).atHour(6).create();
  registrar_({ 'Acción': 'Se creó el reloj del publicador: cada 5 minutos, y mantenimiento diario. Modo ' + modo_() });
  return decir_('PASO 5 BIEN', ['Reloj cada 5 minutos', 'Mantenimiento diario entre 6 y 7 a. m.', 'MODO: ' + modo_()]);
}

function modo_DISABLED() { return cambiarModo_('DISABLED'); }
function modo_DRY_RUN() { return cambiarModo_('DRY_RUN'); }

/** Solo el responsable. Exige pruebas aprobadas de esta versión en los últimos 7 días y la cuenta correcta. */
function modo_LIVE() {
  const p = json_(prop_('PRUEBAS_OK'));
  if (!p || p.version !== VERSION || ahora_() - p.t > 7 * DIA) throw new Error('No se activa LIVE: primero ejecuta paso4_pruebas y que todas salgan bien.');
  if (!num_('CONCURRENCIA_OK')) throw new Error('No se activa LIVE: falta ejecutar prueba_concurrencia.');
  cuenta_();
  const a = exigirAcceso_();
  if (a.pendientes.length && prop_('ACCESOS_ACEPTADOS') !== sha_(a.pendientes.join('|')))
    throw new Error('No se activa LIVE: el token tiene accesos por revisar. ' + a.pendientes.join('; ') + '. Redúcelos, o ejecuta aceptar_accesos_extra.');
  return cambiarModo_('LIVE');
}

/** Detiene todo de inmediato. También sirve poner APAGADA en la hoja, en Estado del proyecto. */
function PARADA_DE_EMERGENCIA() {
  props_().setProperty('MODO', 'DISABLED');
  let hoja = 'La hoja quedó APAGADA';
  try { fijarProyecto_('Publicación automática', 'APAGADA', 'Parada de emergencia. Solo el responsable la enciende'); } catch (e) { hoja = 'No se pudo escribir en la hoja: ' + limpio_(e); }
  registrarSeguro_({ 'Acción': 'PARADA DE EMERGENCIA. Modo DISABLED', 'Siguiente acción': 'El responsable decide cuándo volver a encender' });
  return decir_('DETENIDO', ['MODO: ' + modo_(), hoja]);
}

function verEstado() {
  const t = ScriptApp.getProjectTriggers().map(x => x.getHandlerFunction());
  return decir_('ESTADO', ['Versión ' + VERSION, 'MODO: ' + modo_(), 'Interruptor de la hoja: ' + (interruptor_() ? 'ENCENDIDA' : 'APAGADA'),
    'Relojes: ' + (t.join(', ') || 'ninguno'), 'Envíos abiertos: ' + (trabajos_().map(j => j.pub + ' en ' + j.fase).join(', ') || 'ninguno'),
    'Token de Instagram: ' + (prop_('IG_TOKEN') ? 'guardado. Vencimiento: ' + vence_() : 'falta'), 'Clave de la aplicación de Meta: ' + (prop_('META_APP_SECRET') ? 'guardada' : 'no está (es opcional)'),
    'Claves de Supabase: ' + (['SB_PROYECTO', 'SB_REGION', 'SB_ACCESS_KEY', 'SB_SECRET_KEY'].every(prop_) ? 'guardadas' : 'faltan')]);
}

/** Crea en Instagram un contenedor con la imagen de prueba y NO lo publica. Nadie lo ve y vence solo en 24 horas. */
function prueba_contenedor() {
  cuenta_(); const clave = PREFIJO + 'prueba/' + Utilities.getUuid() + '.jpg';
  try {
    const url = subir_(IMAGEN_DE_PRUEBA, clave);
    const r = graph_('post', '/' + IG_ID + '/media', { image_url: url, caption: 'Prueba técnica sin publicar', is_ai_generated: 'true' });
    if (!r.ok) throw new Error('Meta no creó el contenedor: ' + r.error);
    let e = null;
    for (let i = 0; i < 6; i++) { Utilities.sleep(10000); e = contenedor_(r.json.id); if (e.estado !== 'IN_PROGRESS') break; }
    if (!e || e.estado !== 'FINISHED') throw new Error('El contenedor quedó en ' + (e && (e.estado || e.error)));
    registrar_({ 'Acción': 'Prueba de contenedor: Meta procesó la imagen y respondió FINISHED. No se publicó' });
    return decir_('CONTENEDOR BIEN', ['Meta respondió FINISHED. No se publicó nada.']);
  } finally { borrarSeguro_(clave); }
}

/** Retiene el bloqueo 5 minutos y medio y comprueba que el reloj no pudo entrar. Requiere paso5_reloj. */
function prueba_concurrencia() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) throw new Error('El publicador está trabajando. Repite en un minuto.');
  const ini = ahora_();
  let ok = false;
  try {
    while (ahora_() - ini < 330 * 1000 && !ok) { Utilities.sleep(5000); ok = num_('ULTIMO_OCUPADO') > ini; }
  } finally { lock.releaseLock(); }
  if (!ok) throw new Error('El reloj no se cruzó con la prueba. Revisa que paso5_reloj esté hecho y repite.');
  props_().setProperty('CONCURRENCIA_OK', String(ahora_()));
  registrar_({ 'Acción': 'Prueba de concurrencia: el reloj encontró el bloqueo y no entró' });
  return decir_('CONCURRENCIA BIEN', ['La segunda ejecución encontró el bloqueo y terminó sin hacer nada.']);
}

/* ==================== RELOJ ==================== */

function cicloPublicador() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) { props_().setProperty('ULTIMO_OCUPADO', String(ahora_())); return 'OCUPADO'; }
  try { return ciclo_(ahora_()); }
  catch (e) { alerta_('ciclo', 'El publicador tuvo un error', limpio_(e)); return 'ERROR'; }
  finally { lock.releaseLock(); }
}

function ciclo_(inicio) {
  const modo = modo_(), abiertos = trabajos_();
  // Lo que ya empezó se atiende primero. Sin permiso para publicar solo se consulta y se limpia.
  for (const j of abiertos) avanzar_(j, inicio);
  if (modo === 'DISABLED') return 'DISABLED';
  if (modo === 'LIVE' && !interruptor_()) return 'APAGADA';
  const filas = leer_('Calendario', COLUMNAS), ctx = { filas: filas, dec: leer_('Decisiones', COLS_DEC) };
  if (modo === 'DRY_RUN') return simular_(ctx);

  // En PUBLISHING sin envío abierto: se perdió el registro interno. No se repite nunca por cuenta propia.
  const vivos = trabajos_().map(j => j.pub);
  filas.filter(f => !esTest_(f) && f['Estado'] === 'PUBLISHING' && vivos.indexOf(f['Publication ID']) < 0).forEach(f =>
    alerta_('huerfana' + f['Publication ID'], 'Revisar a mano ' + f['Publication ID'], 'Está en PUBLISHING y no hay un envío abierto. Comprueba en Instagram si salió. El publicador no la repite.'));

  for (const f of filas) {
    if (decidir_(f, ahora_()).accion !== 'ADMITIR') continue;
    const mal = revisar_(f, ctx);
    if (mal.length) { sacarDeCola_(f, mal); continue; }
    escribir_(f['Publication ID'], { 'Estado': 'QUEUED', 'Programación': EN_COLA, 'Siguiente acción': 'El publicador la envía a su hora', 'Último error': '' }, 'READY');
    f['Estado'] = 'QUEUED';
    anotar_(f, 'El publicador revisó la publicación y la puso en cola para ' + f['Fecha de publicación'] + ' ' + f['Hora'], 'READY', 'QUEUED');
  }
  for (const f of filas) if (decidir_(f, ahora_()).accion === 'VENCIDA')
    sacarDeCola_(f, [{ tipo: 'otro', msg: 'Pasaron más de 2 horas de la hora prevista. No se envió: El responsable decide' }]);
  if (trabajos_().length) return 'EN CURSO';
  // Una publicación nueva por ejecución. Las demás salen en las siguientes.
  const f = filas.filter(x => decidir_(x, ahora_()).accion === 'PUBLICAR').sort((a, b) => cuando_(a) - cuando_(b))[0];
  if (!f) return 'NADA';
  return iniciar_(f, ctx, inicio);
}

/** Qué hacer con una fila según tipo, estado y hora. No consulta nada externo. */
function decidir_(f, t) {
  if (esTest_(f)) return { accion: 'NO', motivo: 'Es TEST: excluida siempre' };
  if (f['Estado'] !== 'READY' && f['Estado'] !== 'QUEUED') return { accion: 'NO', motivo: 'Estado ' + f['Estado'] };
  if (f['ID externo'] || f['URL de publicación']) return { accion: 'NO', motivo: 'Ya tiene respuesta de Instagram' };
  const c = cuando_(f);
  if (c === null) return { accion: f['Estado'] === 'READY' ? 'ADMITIR' : 'PUBLICAR', motivo: 'Fecha no válida: la revisión la detiene' };
  if (t - c > VENTANA) return { accion: 'VENCIDA', motivo: 'Más de 2 horas de retraso' };
  if (f['Estado'] === 'READY') return { accion: 'ADMITIR', motivo: '' };
  return t >= c ? { accion: 'PUBLICAR', motivo: '' } : { accion: 'ESPERAR', motivo: 'Todavía no es la hora' };
}

/** Un TEST lo es si cualquiera de sus señales lo dice. Ante la duda, cuenta como TEST. */
function esTest_(f) {
  return f['Tipo de registro'] !== 'REAL' || !new RegExp('^' + PRE + '-\\d{4}-IG-\\d{2}$').test(f['Publication ID']) || !new RegExp('^' + PRE + '-\\d{4}$').test(f['Content ID']) ||
    /simulad/i.test(f['Cuenta de destino'] + f['Aprobación'] + f['Destino autorizado']);
}

/** Todas las condiciones para publicar. Devuelve lo que falla. ctx.meta permite dar la metadata en una prueba. */
function revisar_(f, ctx) {
  const mal = [], no = (cond, msg, tipo) => { if (!cond) mal.push({ tipo: tipo || 'otro', msg: msg }); };
  const pub = f['Publication ID'], cap = String(f['Caption'] || '');
  no(!esTest_(f), 'Es un registro TEST');
  no(f['Plataforma'] === 'Instagram', 'La plataforma no es Instagram', 'contenido');
  no(f['Cuenta de destino'] === CUENTA, 'La cuenta no es ' + CUENTA, 'contenido');
  no(pub.indexOf(f['Content ID'] + '-IG-') === 0, 'El Publication ID no corresponde al Content ID');
  no(f['Formato'] === 'Imagen' || f['Formato'] === 'Reel', 'El publicador 1.0 envía Imagen y Reel, no ' + (f['Formato'] || 'un formato vacío'));
  no(cuando_(f) !== null, 'La fecha o la hora no son válidas');
  no(f['Zona horaria'] === ZONA, 'La zona horaria no es ' + ZONA);
  // Aprobación humana, en la fila y en Decisiones.
  no(f['Aprobación'] === 'Aprobada' && f['Responsable de aprobación'] === RESPONSABLE, 'Falta la aprobación de ' + RESPONSABLE, 'contenido');
  no(f['Versión del contenido'] && f['Versión del contenido'] === f['Versión aprobada del contenido'], 'La versión del contenido no es la aprobada', 'contenido');
  const h = huella_(f);
  no(f['Huella aprobada'] && f['Huella aprobada'] === h, 'El contenido cambió después de aprobarse', 'contenido');
  no(f['Destino autorizado'] === f['Plataforma'] + ' | ' + f['Cuenta de destino'], 'El destino no es el autorizado', 'contenido');
  no(f['Fecha y hora autorizadas'] === f['Fecha de publicación'] + ' ' + f['Hora'], 'La fecha y la hora no son las autorizadas');
  no(ctx.dec.some(d => d['Tipo'] === 'Aprobación' && d['Estado'] === 'Vigente' && d['Modo'] === 'REAL' && d['Quién'] === RESPONSABLE &&
    d['Publication ID'] === pub && d['Huella aprobada'] === h), 'No hay una aprobación real vigente en Decisiones', 'contenido');
  // Duplicados.
  no(!f['ID externo'] && !f['URL de publicación'], 'Ya tiene ID o enlace de Instagram');
  no(ctx.filas.filter(x => x['Publication ID'] === pub).length <= 1, 'El Publication ID está repetido en la hoja');
  const archivo = driveId_(f['Archivo multimedia']);
  const gemela = ctx.filas.find(x => x['Publication ID'] !== pub && x['Estado'] !== 'CANCELLED' && x['Plataforma'] === 'Instagram' &&
    (x['Content ID'] === f['Content ID'] || (archivo && driveId_(x['Archivo multimedia']) === archivo)));
  no(!gemela, 'El mismo contenido ya está en ' + (gemela ? gemela['Publication ID'] : ''));
  // Texto.
  no(cap.trim(), 'El caption está vacío', 'contenido');
  no(cap.length <= 2200, 'El caption pasa de 2.200 caracteres', 'contenido');
  no((cap.match(/(^|[^\p{L}\p{N}_])#[\p{L}\p{N}_]+/gu) || []).length <= 30, 'El caption tiene más de 30 hashtags', 'contenido');
  no((cap.match(/(^|[^\p{L}\p{N}_])@[\p{L}\p{N}_]/gu) || []).length <= 20, 'El caption tiene más de 20 menciones', 'contenido');
  if (mal.length) return mal; // Sin esto en orden no vale la pena abrir archivos.
  // Metadata y archivos.
  try {
    const m = ctx.meta || JSON.parse(DriveApp.getFileById(driveId_(f['Metadata vigente'])).getBlob().getDataAsString());
    no(m.record_type === 'REAL' && m.publication_id === pub, 'La metadata es de otra publicación');
    no(m.approval && m.approval.approved_fingerprint === h, 'La metadata no tiene la huella aprobada');
    f._ia = m.ai_generated !== false;
  } catch (e) { no(false, 'No se pudo leer la metadata: ' + limpio_(e)); }
  const video = f['Formato'] === 'Reel';
  mal.push.apply(mal, revisarArchivo_(archivo, video ? 'video' : 'imagen', f));
  if (video) mal.push.apply(mal, revisarArchivo_(driveId_(f['Portada']), 'portada', f));
  return mal;
}

function revisarArchivo_(id, clase, f) {
  const mal = [], no = (c, m) => { if (!c) mal.push({ tipo: 'otro', msg: clase + ': ' + m }); };
  if (!id) return [{ tipo: 'otro', msg: clase + ': falta el enlace de Drive' }];
  try {
    const a = DriveApp.getFileById(id), mime = a.getMimeType(), n = a.getSize(), ap = fecha_(f['Fecha de aprobación']);
    no(!a.isTrashed(), 'está en la papelera');
    no(n > 1, 'está vacío');
    no(ap !== null && a.getLastUpdated().getTime() <= ap + MIN, 'el archivo se modificó después de la aprobación');
    if (clase === 'video') {
      no(mime === 'video/mp4' || mime === 'video/quicktime', 'debe ser MP4 o MOV, es ' + mime);
      no(n <= MAX_VIDEO, 'pesa ' + (n / MB).toFixed(1) + ' MB y el máximo es 48');
    } else {
      no(mime === 'image/jpeg', 'debe ser JPEG, es ' + mime);
      no(n <= MAX_IMAGEN, 'pesa más de 8 MB');
      if (clase === 'imagen' && !mal.length) {
        const m = medidasJpeg_(a.getBlob().getBytes()), p = m ? m.ancho / m.alto : 0;
        no(m, 'no se pudieron leer sus medidas');
        if (m) { no(m.ancho >= 320, 'mide menos de 320 px de ancho'); no(p >= 0.799 && p <= 1.911, 'su proporción es ' + p.toFixed(2) + ' y debe estar entre 0,80 y 1,91'); }
      }
    }
  } catch (e) { mal.push({ tipo: 'otro', msg: clase + ': Drive no lo entrega. ' + limpio_(e) }); }
  return mal;
}

/** DRY_RUN: revisa lo que está en hora y lo anota una vez. No toca el Calendario, Supabase ni Instagram. */
function simular_(ctx) {
  const ya = {};
  leer_('Ejecuciones', COLS_EJ).forEach(e => {
    const m = /^SIMULACIÓN de publicación, prevista el (\d{4}-\d\d-\d\d \d\d:\d\d)/.exec(e['Acción']);
    if (m) ya[e['Publication ID'] + m[1]] = true;
  });
  let n = 0;
  for (const f of ctx.filas) {
    if (['NO', 'VENCIDA'].indexOf(decidir_(f, ahora_()).accion) >= 0) continue;
    const c = cuando_(f), p = f['Fecha de publicación'] + ' ' + f['Hora'];
    if ((c !== null && c > ahora_()) || ya[f['Publication ID'] + p]) continue;
    const mal = revisar_(f, ctx);
    registrar_({ 'Tipo de registro': 'REAL', 'Content ID': f['Content ID'], 'Publication ID': f['Publication ID'],
      'Acción': 'SIMULACIÓN de publicación, prevista el ' + p + ', con reloj ' + texto_(ahora_(), 'yyyy-MM-dd HH:mm') + '. No se envió nada y no hay ID externo',
      'Estado anterior': f['Estado'], 'Estado nuevo': f['Estado'], 'Resultado': mal.length ? 'BLOQUEADO' : 'OK', 'Error': mal.map(x => x.msg).join('; ') });
    n++;
  }
  return 'SIMULADAS ' + n;
}

/* ==================== ENVÍO POR FASES ==================== */
/* SUBIENDO > CREAR > PROCESANDO > LISTO > PUBLICANDO > (DUDOSA) > CONFIRMAR > LIMPIAR
   Cada fase se guarda antes de actuar, para retomar si Google corta la ejecución. */

function iniciar_(f, ctx, inicio) {
  const pub = f['Publication ID'];
  const mal = revisar_(f, ctx);
  if (mal.length) { sacarDeCola_(f, mal); return 'BLOQUEADA'; }
  let c;
  try { c = cuenta_(); }
  catch (e) { alerta_('cuenta', 'No se pudo confirmar la cuenta de Instagram', limpio_(e) + '\n\n' + pub + ' sigue en cola y no se ha enviado.'); return 'SIN CUENTA'; }
  const rec = recientes_();
  if (!rec.ok) { alerta_('lectura', 'No se pudo leer el contenido reciente de Instagram', rec.error + '\n\n' + pub + ' sigue en cola y no se ha enviado.'); return 'SIN LECTURA'; }
  const cap = huellaTexto_(f['Caption']), igual = rec.lista.find(x => huellaTexto_(x.caption) === cap);
  if (igual) { sacarDeCola_(f, [{ tipo: 'otro', msg: 'En Instagram ya hay una publicación con el mismo caption: ' + igual.permalink }]); return 'DUPLICADA'; }

  const base = PREFIJO + pub + '/' + Utilities.getUuid(), video = f['Formato'] === 'Reel';
  const ext = video ? (DriveApp.getFileById(driveId_(f['Archivo multimedia'])).getMimeType() === 'video/quicktime' ? '.mov' : '.mp4') : '.jpg';
  const j = { pub: pub, fase: 'SUBIENDO', ig: c.id, inicio: ahora_(), previsto: cuando_(f), huella: f['Huella aprobada'], cap: cap,
    formato: f['Formato'], ia: f._ia !== false, claves: [base + ext].concat(video ? [base + '_portada.jpg'] : []), reintentos: 0, fallos: 0 };
  guardar_(j);
  escribir_(pub, { 'Estado': 'PUBLISHING', 'Intentos': String(Number(f['Intentos'] || 0) + 1), 'Siguiente acción': 'Esperar la confirmación de Instagram', 'Último error': '' }, 'QUEUED');
  anotar_(f, 'Empezó el envío. Hora prevista: ' + f['Hora'] + '. Hora real: ' + texto_(ahora_(), 'HH:mm:ss'), 'QUEUED', 'PUBLISHING');
  return avanzar_(j, inicio);
}

/** Lleva un envío tan lejos como alcance el tiempo. Lo que falte sigue en la próxima ejecución. */
function avanzar_(j, inicio) {
  const antes = ['SUBIENDO', 'CREAR', 'PROCESANDO', 'LISTO'];
  for (let vuelta = 0; vuelta < 40; vuelta++) {
    if (antes.indexOf(j.fase) >= 0) {
      const f = filaDe_(j.pub);
      if (!f || f['Estado'] !== 'PUBLISHING' || huella_(f) !== j.huella) {
        // Alguien la canceló o la cambió en la hoja. No se publica y se respeta lo que diga la hoja.
        if (f && f['Estado'] === 'PUBLISHING') return fallar_(j, 'El contenido cambió durante el envío. No se publicó');
        registrar_({ 'Tipo de registro': 'REAL', 'Publication ID': j.pub, 'Acción': 'Envío detenido: la fila ya no está en PUBLISHING. No se publicó', 'Estado nuevo': f ? f['Estado'] : '' });
        limpiarTrabajo_(j); return 'DETENIDA';
      }
      if (ahora_() - j.previsto > VENTANA + GRACIA_EN_CURSO) return fallar_(j, 'Se venció el tiempo de envío. No se publicó: El responsable decide');
      if (!permitido_()) return 'EN PAUSA';
      if (j.fase === 'SUBIENDO') { if (!faseSubir_(j, f)) return j.fase; }
      else if (j.fase === 'CREAR') { const r = faseCrear_(j, f); if (r) return r; }
      else if (j.fase === 'PROCESANDO') { const r = faseProcesar_(j, inicio); if (r) return r; }
      else fasePublicar_(j);
      continue;
    }
    if (j.fase === 'PUBLICANDO' || j.fase === 'DUDOSA') { const r = faseDudosa_(j); if (r) return r; continue; }
    if (j.fase === 'CONFIRMAR') { if (!faseConfirmar_(j)) return j.fase; continue; }
    if (j.fase === 'LIMPIAR') { limpiarTrabajo_(j); return 'PUBLICADA'; }
    throw new Error('Fase desconocida: ' + j.fase);
  }
  return j.fase;
}

function faseSubir_(j, f) {
  try {
    subir_(driveId_(f['Archivo multimedia']), j.claves[0]);
    if (j.claves[1]) subir_(driveId_(f['Portada']), j.claves[1]);
  } catch (e) { return tropiezo_(j, 'No se pudo copiar el archivo a Supabase: ' + limpio_(e)); }
  j.fallos = 0; fase_(j, 'CREAR'); return true;
}

function faseCrear_(j, f) {
  const p = { caption: f['Caption'] };
  if (j.ia) p.is_ai_generated = 'true';
  const url = firmar_('GET', j.claves[0], FIRMA_SEG);
  if (j.formato === 'Reel') { p.media_type = 'REELS'; p.video_url = url; p.cover_url = firmar_('GET', j.claves[1], FIRMA_SEG); p.share_to_feed = 'true'; }
  else p.image_url = url;
  const r = graph_('post', '/' + j.ig + '/media', p);
  if (r.ok && r.json.id) {
    j.contenedor = String(r.json.id); j.creado = ahora_(); j.fallos = 0; fase_(j, 'PROCESANDO');
    registrarSeguro_({ 'Tipo de registro': 'REAL', 'Publication ID': j.pub, 'Acción': 'Instagram creó el contenedor ' + j.contenedor + '. Todavía no se publica' });
    return null;
  }
  if (r.ok || r.pasajero) { tropiezo_(j, 'Instagram no creó el contenedor: ' + (r.error || 'respuesta sin ID')); return j.fase === 'FIN' ? 'FAILED' : 'CREAR'; }
  return fallar_(j, 'Instagram rechazó el contenido: ' + r.error);
}

function faseProcesar_(j, inicio) {
  const esperas = [5, 10, 20, 30, 60];
  for (let i = 0; ; i++) {
    const s = esperas[Math.min(i, 4)] * 1000;
    if (i > 0 || ahora_() - j.creado < 5000) {
      if (ahora_() + s - inicio > PRESUPUESTO) return 'PROCESANDO';
      Utilities.sleep(s);
    }
    const e = contenedor_(j.contenedor);
    if (!e.ok) { if (e.pasajero) return 'PROCESANDO'; return fallar_(j, 'No se pudo consultar el contenedor: ' + e.error); }
    if (e.estado === 'FINISHED') { fase_(j, 'LISTO'); return null; }
    if (e.estado === 'PUBLISHED') { j.tPub = j.tPub || j.creado; fase_(j, 'DUDOSA'); return null; }
    if (e.estado === 'ERROR' || e.estado === 'EXPIRED') return fallar_(j, 'Instagram no procesó el archivo (' + e.estado + '): ' + (e.detalle || 'sin detalle'));
    if (ahora_() - j.creado > 60 * MIN) return fallar_(j, 'Instagram lleva más de una hora procesando el archivo. No se publicó');
  }
}

/** El único lugar del programa que publica. avanzar_ ya comprobó modo, interruptor, estado, huella y ventana en esta misma vuelta. */
function fasePublicar_(j) {
  j.tPub = ahora_(); j.tPrimero = j.tPrimero || j.tPub; fase_(j, 'PUBLICANDO'); // Se guarda antes de llamar: si se corta aquí, la próxima ejecución pregunta primero.
  const r = graph_('post', '/' + j.ig + '/media_publish', { creation_id: j.contenedor });
  if (r.ok && r.json.id) { j.media = String(r.json.id); fase_(j, 'CONFIRMAR'); return; }
  j.error = r.error || 'Respuesta sin ID'; j.definitivo = !r.ok && !r.pasajero;
  fase_(j, 'DUDOSA');
}

/** No hay certeza de si salió. Se pregunta a Instagram antes de intentar otra vez. */
function faseDudosa_(j) {
  const e = contenedor_(j.contenedor), rec = recientes_();
  const hallada = rec.ok && rec.lista.find(x => huellaTexto_(x.caption) === j.cap && new Date(iso_(x.timestamp)).getTime() >= (j.tPrimero || j.tPub) - 2 * MIN);
  if (hallada) { j.media = String(hallada.id); fase_(j, 'CONFIRMAR'); return null; }
  const min = Math.round((ahora_() - j.tPub) / MIN);
  if (!e.ok || !rec.ok || e.estado === 'PUBLISHED' || e.estado === 'IN_PROGRESS') {
    if (min >= 30) {
      const msg = e.estado === 'PUBLISHED' ? 'Instagram dice que se publicó, pero todavía no entrega el enlace' : 'No se sabe si se publicó. No se reintenta';
      escribir_(j.pub, { 'Último error': msg, 'Siguiente acción': 'El responsable revisa el perfil de Instagram. No repetir el envío' });
      alerta_('dudosa' + j.pub, 'Revisar una publicación: ' + j.pub, msg + '. ' + (e.error || rec.error || ''));
    }
    return 'DUDOSA';
  }
  // Aquí Instagram respondió las dos consultas y la publicación no está.
  if (e.estado === 'FINISHED') {
    if (j.definitivo) return fallar_(j, 'Instagram rechazó la publicación: ' + j.error);
    if (ahora_() - j.tPub < ESPERA_DUDOSA) return 'DUDOSA';
    if (j.reintentos < 1) {
      j.reintentos++; fase_(j, 'LISTO');
      registrarSeguro_({ 'Tipo de registro': 'REAL', 'Publication ID': j.pub, 'Acción': 'Se comprobó que no salió. Se intenta otra vez con el mismo contenedor ' + j.contenedor });
      return permitido_() ? null : 'EN PAUSA';
    }
    return fallar_(j, 'Se intentó dos veces y se comprobó que no salió: ' + j.error);
  }
  return fallar_(j, 'El contenedor terminó en ' + e.estado + ' y la publicación no está en la cuenta: ' + (e.detalle || j.error || ''));
}

function faseConfirmar_(j) {
  const r = graph_('get', '/' + j.media, { fields: 'id,permalink,timestamp,username' });
  const enlace = r.ok ? r.json.permalink || '' : '', real = r.ok && r.json.timestamp ? new Date(iso_(r.json.timestamp)).getTime() : j.tPub;
  // El ID ya prueba que salió. Se escribe aunque falte el enlace.
  escribir_(j.pub, { 'Estado': 'PUBLISHED', 'ID externo': j.media, 'URL de publicación': enlace, 'Publicado el': texto_(real, 'yyyy-MM-dd HH:mm:ss'),
    'Programación': 'Publicada en Instagram', 'Último error': '', 'Siguiente acción': enlace ? 'Ninguna' : 'Completar el enlace' });
  j.vueltas = (j.vueltas || 0) + 1;
  if (!enlace && j.vueltas < 6) { guardar_(j); return false; }
  registrarSeguro_({ 'Tipo de registro': 'REAL', 'Content ID': j.pub.slice(0, 8), 'Publication ID': j.pub,
    'Acción': 'PUBLICADA en Instagram. ID ' + j.media + '. Prevista: ' + texto_(j.previsto, 'yyyy-MM-dd HH:mm') + '. Real: ' + texto_(real, 'yyyy-MM-dd HH:mm:ss'),
    'Estado anterior': 'PUBLISHING', 'Estado nuevo': 'PUBLISHED', 'Archivo o enlace': enlace });
  fase_(j, 'LIMPIAR'); return true;
}

/** Falla pasajera antes de publicar: se repite hasta 3 veces. */
function tropiezo_(j, msg) {
  j.fallos = (j.fallos || 0) + 1;
  if (j.fallos >= 3) { fallar_(j, msg); j.fase = 'FIN'; return false; }
  guardar_(j);
  escribir_(j.pub, { 'Último error': msg });
  return false;
}

function fallar_(j, msg) {
  escribir_(j.pub, { 'Estado': 'FAILED', 'Último error': msg, 'Programación': 'Solo calendario interno', 'Siguiente acción': 'Revisar el error. Antes de reintentar, comprobar en Instagram que no se publicó' });
  registrarSeguro_({ 'Tipo de registro': 'REAL', 'Content ID': j.pub.slice(0, 8), 'Publication ID': j.pub, 'Acción': 'Falló el envío a Instagram',
    'Estado anterior': 'PUBLISHING', 'Estado nuevo': 'FAILED', 'Resultado': 'ERROR', 'Error': msg });
  limpiarTrabajo_(j);
  alerta_('fallo' + j.pub + j.inicio, 'No se publicó ' + j.pub, msg);
  return 'FAILED';
}

function sacarDeCola_(f, mal) {
  const pub = f['Publication ID'], msg = mal.map(x => x.msg).join('; '), nuevo = mal.some(x => x.tipo === 'contenido') ? 'REVIEW' : 'APPROVED';
  try { escribir_(pub, { 'Estado': nuevo, 'Programación': 'Solo calendario interno', 'Último error': msg, 'Siguiente acción': 'Resolver y validar otra vez el paquete' }, f['Estado']); }
  catch (e) { alerta_('hoja' + pub, 'Revisar ' + pub + ' en el Calendario', limpio_(e) + '. ' + msg); f['Estado'] = 'SIN CAMBIAR'; return; } // Una fila con problemas no frena a las demás.
  anotar_(f, 'El publicador no la aceptó', f['Estado'], nuevo, 'BLOQUEADO', msg);
  alerta_('bloqueo' + pub + msg, 'El publicador detuvo ' + pub, msg);
  f['Estado'] = nuevo;
}

/** Se lee cada vez, para que la parada de emergencia funcione aunque haya un envío en marcha. */
function permitido_() { return modo_() === 'LIVE' && interruptor_(); }

/* ==================== INSTAGRAM ==================== */

/** Llama a la Graph API. otroToken y callado solo se usan para inspeccionar el token. */
function graph_(metodo, ruta, datos, otroToken, callado) {
  const token = otroToken || prop_('IG_TOKEN'), clave = prop_('META_APP_SECRET');
  if (!token) return { ok: false, pasajero: false, error: 'Falta IG_TOKEN en las propiedades' };
  const d = Object.assign({}, datos, { access_token: token });
  // Firma opcional de Meta: demuestra que quien usa el token también tiene la clave de la aplicación.
  if (clave && !otroToken) d.appsecret_proof = hex_(Utilities.computeHmacSha256Signature(bytes_(token), bytes_(clave)));
  let url = GRAPH + '/' + GRAPH_VERSION + ruta;
  const op = { method: metodo, muteHttpExceptions: true, timeoutSeconds: 60 };
  if (metodo === 'get') url += '?' + Object.keys(d).map(k => k + '=' + encodeURIComponent(d[k])).join('&'); else op.payload = d;
  let http, texto;
  try { const r = UrlFetchApp.fetch(url, op); http = r.getResponseCode(); texto = r.getContentText(); }
  catch (e) { return { ok: false, pasajero: true, error: 'Sin respuesta: ' + limpio_(e) }; }
  const j = json_(texto), er = j && j.error;
  if (http >= 200 && http < 300 && j && !er) return { ok: true, json: j };
  const cod = er ? Number(er.code) : null, permiso = cod === 3 || cod === 10 || (cod >= 200 && cod <= 299);
  if (cod === 190 && !callado) alerta_('token', 'El token de Instagram no sirve', 'Venció, se revocó o se pegó incompleto. Genera uno nuevo en Meta Developers, en API setup with Unified login, y pégalo en IG_TOKEN.');
  if (permiso && !callado) alerta_('permiso' + cod, 'Meta rechazó un permiso del token', 'Código ' + cod + '. Revisa que el token tenga ' + PERMISOS.join(' e ') + ' y acceso a ' + CUENTA + '.');
  const pasajero = !er || http >= 500 || http === 429 || (cod !== 190 && !permiso && (er.is_transient === true || [-1, 1, 2, 4, 17, 32, 341, 613, 9007].indexOf(cod) >= 0));
  return { ok: false, pasajero: pasajero, codigo: cod, error: limpio_(er ? 'código ' + cod + (er.error_subcode ? '/' + er.error_subcode : '') + ': ' + (er.error_user_msg || er.message) : 'HTTP ' + http) };
}

function contenedor_(id) {
  const r = graph_('get', '/' + id, { fields: 'status_code,status' });
  return r.ok ? { ok: true, estado: r.json.status_code, detalle: limpio_(r.json.status || '') } : r;
}

function recientes_() {
  const r = graph_('get', '/' + IG_ID + '/media', { fields: 'id,caption,media_type,permalink,timestamp', limit: 50 });
  return r.ok ? { ok: true, lista: r.json.data || [] } : r;
}

/** Confirma por su Instagram ID que el token llega a la única cuenta autorizada. */
function cuenta_() {
  const r = graph_('get', '/' + IG_ID, { fields: 'id,username' });
  if (!r.ok) throw new Error('Instagram no confirmó la cuenta. ' + r.error);
  const c = r.json;
  if (String(c.id) !== IG_ID || '@' + String(c.username).toLowerCase() !== CUENTA) {
    props_().setProperty('MODO', 'DISABLED');
    throw new Error('Meta respondió @' + c.username + ' y no ' + CUENTA + '. El publicador quedó en DISABLED');
  }
  return { id: IG_ID, username: c.username };
}

/** Qué puede hacer el token: permisos, cuentas y vencimiento. Lo que Meta no deje leer queda como null, nunca como correcto. */
function acceso_() {
  const token = prop_('IG_TOKEN'), clave = prop_('META_APP_SECRET'), a = { permisos: null, cuentas: null, vence: null, valido: null };
  // Meta documenta debug_token con el token de la aplicación. Sin esa clave se intenta con el propio token.
  const d = graph_('get', '/debug_token', { input_token: token }, clave ? META_APP_ID + '|' + clave : token, true), t = d.ok && d.json.data;
  if (t && t.is_valid !== undefined) {
    a.valido = t.is_valid === true;
    if (t.app_id && String(t.app_id) !== META_APP_ID) throw new Error('El token es de otra aplicación de Meta, no de la que está en Variables');
    if (Array.isArray(t.scopes)) a.permisos = t.scopes.map(String);
    const fechas = [t.expires_at, t.data_access_expires_at].filter(x => x !== undefined).map(Number);
    if (t.expires_at !== undefined) { const con = fechas.filter(x => x > 0); a.vence = con.length ? Math.min.apply(null, con) * 1000 : 0; }
  }
  if (!a.permisos) {
    const p = graph_('get', '/me/permissions', {}, null, true);
    if (p.ok && Array.isArray(p.json.data)) a.permisos = p.json.data.filter(x => x.status === 'granted').map(x => String(x.permission));
  }
  const c = graph_('get', '/me/assigned_instagram_accounts', { fields: 'id,username', limit: 100 }, null, true);
  if (c.ok && Array.isArray(c.json.data)) a.cuentas = c.json.data.map(x => ({ id: String(x.id), username: x.username }));
  props_().setProperty('IG_TOKEN_VENCE', a.vence === null ? '' : String(a.vence));
  return a;
}

/** Detiene si falta algo necesario o si el token llega a otra cuenta. Lo demás lo deja en pendientes. */
function exigirAcceso_() {
  const a = acceso_(); a.pendientes = [];
  if (a.valido === false) throw new Error('Meta dice que el token no es válido');
  if (a.vence && a.vence <= ahora_()) throw new Error('El token venció');
  if (a.permisos) {
    const faltan = PERMISOS.filter(p => a.permisos.indexOf(p) < 0), extra = a.permisos.filter(p => PERMISOS.concat(PERMISOS_NEUTROS).indexOf(p) < 0).sort();
    if (faltan.length) throw new Error('Al token le falta: ' + faltan.join(', '));
    if (extra.length) a.pendientes.push('Permisos de más: ' + extra.join(', '));
  } else a.pendientes.push('No se pudieron leer los permisos del token');
  if (a.cuentas) {
    const otras = a.cuentas.filter(x => x.id !== IG_ID);
    if (otras.length) throw new Error('El token también llega a otras cuentas: ' + otras.map(x => '@' + (x.username || x.id)).join(', ') + '. Genera uno solo para ' + CUENTA);
  }
  if (!a.cuentas || !a.cuentas.length) a.pendientes.push('No se pudo leer la lista de cuentas del token');
  return a;
}

function vence_() { const v = prop_('IG_TOKEN_VENCE'); return v === '' ? 'sin comprobar' : v === '0' ? 'sin fecha de vencimiento' : texto_(Number(v), 'yyyy-MM-dd'); }

/* ==================== MANTENIMIENTO DIARIO ==================== */

/** Comprueba el token (el de System User no se renueva), avisa si falla o si está por vencer, borra copias viejas y mantiene activo el proyecto de Supabase. */
function mantenimientoDiario() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(30000)) return 'OCUPADO';
  const r = [];
  try {
    if (prop_('IG_TOKEN')) {
      try {
        cuenta_(); const a = exigirAcceso_();
        r.push('Token bien, vencimiento: ' + vence_() + (a.pendientes.length ? '. Por revisar: ' + a.pendientes.join('; ') : ''));
        const dias = a.vence ? Math.floor((a.vence - ahora_()) / DIA) : null;
        if (dias !== null && dias <= 10) alerta_('vence', 'El token de Instagram vence en ' + dias + ' días', 'Este token no se renueva solo. Genera uno nuevo en Meta Developers, en API setup with Unified login, y pégalo en IG_TOKEN.');
      } catch (e) { r.push('Token con error'); alerta_('vigilar', 'Problema con el token de Instagram', limpio_(e)); }
    } else r.push('Sin token');
    if (prop_('SB_SECRET_KEY')) {
      try { r.push('Supabase responde, ' + barrer_() + ' copias viejas borradas'); }
      catch (e) { r.push('Supabase con error'); alerta_('supabase', 'Supabase no responde', limpio_(e) + '\n\nSi el proyecto está en pausa, ábrelo en supabase.com y pulsa Restore project.'); }
    } else r.push('Sin Supabase');
    // Los avisos de días anteriores ya no hacen falta.
    const hoy = texto_(ahora_(), 'yyyy-MM-dd'), todas = props_().getProperties();
    Object.keys(todas).forEach(k => { if (k.indexOf('AVISO_') === 0 && todas[k] !== hoy) props_().deleteProperty(k); });
    fijarProyecto_('Publicador de Instagram', 'v' + VERSION + ', modo ' + modo_() + '. ' + r.join('. '), null);
    return r.join('. ');
  } finally { lock.releaseLock(); }
}

/** Borra las copias de más de un día que no sean de un envío abierto. */
function barrer_() {
  const vivas = {}; trabajos_().forEach(j => j.claves.forEach(k => { vivas[k] = true; }));
  let n = 0;
  listar_().forEach(o => { if (!vivas[o.clave] && ahora_() - o.t > DIA) { borrar_(o.clave); n++; } });
  return n;
}

/* ==================== SUPABASE STORAGE (protocolo S3) ==================== */
/* Se usan claves S3 porque solo abren Storage, no la base de datos. Además, las claves sb_secret_ rechazan los
   User-Agent de navegador, y el de Apps Script empieza por Mozilla/5.0 y no se puede cambiar. */

/** URL firmada con AWS Signature V4 en la dirección. t solo se usa en las pruebas. */
function firmar_(metodo, clave, seg, extra, t) {
  const ref = exigir_('SB_PROYECTO'), region = exigir_('SB_REGION'), id = exigir_('SB_ACCESS_KEY'), sec = exigir_('SB_SECRET_KEY');
  if (!/^[a-z0-9]{15,30}$/.test(ref)) throw new Error('SB_PROYECTO debe ser solo el código del proyecto, sin https ni puntos');
  const host = ref + '.storage.supabase.co', ruta = '/storage/v1/s3/' + BUCKET + (clave ? '/' + clave.split('/').map(rfc_).join('/') : '');
  const ts = Utilities.formatDate(new Date(t || ahora_()), 'GMT', "yyyyMMdd'T'HHmmss'Z'"), dia = ts.slice(0, 8), alcance = dia + '/' + region + '/s3/aws4_request';
  const q = Object.assign({ 'X-Amz-Algorithm': 'AWS4-HMAC-SHA256', 'X-Amz-Credential': id + '/' + alcance, 'X-Amz-Date': ts, 'X-Amz-Expires': String(seg), 'X-Amz-SignedHeaders': 'host' }, extra || {});
  const qs = Object.keys(q).sort().map(k => rfc_(k) + '=' + rfc_(q[k])).join('&');
  const pedido = [metodo, ruta, qs, 'host:' + host + '\n', 'host', 'UNSIGNED-PAYLOAD'].join('\n');
  const porFirmar = ['AWS4-HMAC-SHA256', ts, alcance, sha_(pedido)].join('\n');
  let k = bytes_('AWS4' + sec);
  [dia, region, 's3', 'aws4_request'].forEach(x => { k = Utilities.computeHmacSha256Signature(bytes_(x), k); });
  return 'https://' + host + ruta + '?' + qs + '&X-Amz-Signature=' + hex_(Utilities.computeHmacSha256Signature(bytes_(porFirmar), k));
}

function s3_(metodo, url, op) {
  const r = UrlFetchApp.fetch(url, Object.assign({ method: metodo, muteHttpExceptions: true, timeoutSeconds: 180 }, op || {}));
  const c = r.getResponseCode();
  if (c < 200 || c > 299) { const m = /<Code>([^<]*)<\/Code>/.exec(r.getContentText()); throw new Error('Supabase respondió ' + c + (m ? ' ' + m[1] : '')); }
  return r;
}

/** Copia un archivo de Drive, comprueba que la copia abre con el mismo tamaño y devuelve su URL firmada. */
function subir_(driveId, clave) {
  const a = DriveApp.getFileById(driveId), b = a.getBlob().getBytes();
  s3_('put', firmar_('PUT', clave, 900), { contentType: a.getMimeType(), payload: b });
  const url = firmar_('GET', clave, FIRMA_SEG), n = pesar_(url);
  if (n !== b.length) throw new Error('La copia mide ' + n + ' bytes y el original ' + b.length);
  return url;
}

function pesar_(url) {
  const r = s3_('get', url, { headers: { Range: 'bytes=0-0' } }), h = r.getHeaders();
  const cr = h['Content-Range'] || h['content-range'], m = cr && /\/(\d+)$/.exec(cr);
  return m ? Number(m[1]) : r.getContent().length;
}

function borrar_(clave) { s3_('delete', firmar_('DELETE', clave, 300)); }
function borrarSeguro_(clave) { try { borrar_(clave); return true; } catch (e) { console.log('Quedó una copia temporal, se borra en el mantenimiento diario: ' + limpio_(e)); return false; } }

function listar_() {
  const x = s3_('get', firmar_('GET', '', 300, { 'list-type': '2', 'prefix': PREFIJO, 'max-keys': '1000' })).getContentText(), out = [];
  (x.match(/<Contents>[\s\S]*?<\/Contents>/g) || []).forEach(c => {
    const k = /<Key>([^<]*)<\/Key>/.exec(c), t = /<LastModified>([^<]*)<\/LastModified>/.exec(c);
    if (k && t) out.push({ clave: k[1].replace(/&amp;/g, '&'), t: new Date(t[1]).getTime() });
  });
  return out;
}

function probarDeposito_() {
  const clave = PREFIJO + 'prueba/' + Utilities.getUuid() + '.jpg', n = DriveApp.getFileById(IMAGEN_DE_PRUEBA).getSize(), r = [];
  try {
    const url = subir_(IMAGEN_DE_PRUEBA, clave);
    r.push('Copia privada creada y URL firmada abierta, ' + n + ' bytes');
    const estado = u => UrlFetchApp.fetch(u, { muteHttpExceptions: true }).getResponseCode();
    const sin = [estado(url.split('?')[0]), estado('https://' + prop_('SB_PROYECTO') + '.supabase.co/storage/v1/object/public/' + BUCKET + '/' + clave)];
    if (sin.some(c => c >= 200 && c < 300)) throw new Error('El archivo abre sin firma: el depósito NO es privado. Cámbialo a privado en Supabase');
    r.push('Sin firma no abre');
    const corta = firmar_('GET', clave, 1); Utilities.sleep(4000);
    const v = estado(corta); if (v >= 200 && v < 300) throw new Error('La URL firmada no venció');
    r.push('La URL firmada vence');
    borrar_(clave);
    const b = estado(firmar_('GET', clave, 60)); if (b >= 200 && b < 300) throw new Error('La copia no se borró');
    r.push('Copia borrada');
  } finally { if (r.length < 4) borrarSeguro_(clave); }
  return r;
}

/* ==================== PRUEBAS DE ACEPTACIÓN ==================== */

function pruebas_() {
  const out = [], t = (n, nombre, fn) => { try { out.push({ n: n, nombre: nombre, ok: true, detalle: String(fn()) }); } catch (e) { out.push({ n: n, nombre: nombre, ok: false, detalle: limpio_(e) }); } };
  const debe = (c, m) => { if (!c) throw new Error(m); };
  let filas = [], dep = null;
  const caso = cambios => { const f = filaDePrueba_(cambios); return { f: f, ctx: { filas: [f], dec: [decisionDePrueba_(f)], meta: metaDePrueba_(f) } }; };
  t(2, 'Lectura del calendario', () => { filas = leer_('Calendario', COLUMNAS); debe(filas.length, 'Está vacío'); return filas.length + ' filas'; });
  t(3, 'Archivo desde Drive', () => { const f = DriveApp.getFileById(IMAGEN_DE_PRUEBA); debe(f.getBlob().getBytes().length === f.getSize(), 'El tamaño no coincide'); return f.getSize() + ' bytes'; });
  t(4, 'Carga temporal en Supabase', () => { dep = probarDeposito_(); return dep[0]; });
  t(5, 'URL firmada', () => { debe(dep, 'No se pudo probar porque falló la carga'); return dep.slice(1).join('. '); });
  t(6, 'Autenticación con Instagram', () => { cuenta_(); return 'Unified Login, ' + GRAPH.slice(8) + ' ' + GRAPH_VERSION; });
  t(7, 'Cuenta y permisos', () => { const c = cuenta_(), a = exigirAcceso_(); return '@' + c.username + ', ID ' + c.id + '. Por revisar antes de LIVE: ' + (a.pendientes.join('; ') || 'nada'); });
  t(8, 'Simulación', () => { const c = caso(); const mal = revisar_(c.f, c.ctx); debe(!mal.length, mal.map(x => x.msg).join('; ')); debe(decidir_(c.f, ahora_()).accion === 'PUBLICAR', 'No la eligió'); return 'Una pieza en memoria pasa todas las revisiones. No se envió nada'; });
  t(9, 'Bloqueo de TEST', () => {
    ['TEST-0001-IG-01', PRE + '-9999-IG-01'].forEach(id => ['READY', 'QUEUED'].forEach(e => {
      const c = caso({ 'Publication ID': id, 'Tipo de registro': 'TEST', 'Estado': e }); debe(decidir_(c.f, ahora_()).accion === 'NO' && revisar_(c.f, c.ctx).length, 'Pasó un TEST'); }));
    const reales = filas.filter(f => /^TEST/.test(f['Publication ID'])); debe(reales.every(f => decidir_(f, cuando_(f) || 0).accion === 'NO'), 'Un TEST de la hoja se podría enviar');
    return reales.length + ' TEST de la hoja excluidos, incluso a su hora'; });
  t(10, 'Duplicados', () => {
    const a = caso({ 'ID externo': '123' }); debe(decidir_(a.f, ahora_()).accion === 'NO', 'Repitió una con ID');
    const b = caso(); b.ctx.filas.push(filaDePrueba_({ 'Publication ID': PRE + '-9998-IG-01', 'Content ID': PRE + '-9998', 'Estado': 'PUBLISHED' })); debe(revisar_(b.f, b.ctx).length, 'Repitió el mismo archivo');
    return 'Bloquea por ID y por archivo repetido'; });
  t(11, 'Canceladas', () => { debe(decidir_(caso({ 'Estado': 'CANCELLED' }).f, ahora_()).accion === 'NO', 'Eligió una cancelada'); return 'No se eligen'; });
  t(12, 'Bloqueo de ejecuciones', () => { const l = LockService.getScriptLock(); debe(l.tryLock(5000), 'No hay bloqueo'); l.releaseLock(); return num_('CONCURRENCIA_OK') ? 'Comprobado con el reloj' : 'El bloqueo responde. Falta prueba_concurrencia'; });
  t(13, 'Errores y vencimiento', () => {
    const a = exigirAcceso_();
    debe(limpio_('x access_token=ABC&y=1').indexOf('ABC') < 0 && limpio_('EAA' + 'b1'.repeat(20)).indexOf('b1b1') < 0, 'Los registros muestran claves'); debe(MailApp.getRemainingDailyQuota() > 0, 'No quedan correos para avisos');
    return 'Vencimiento del token: ' + vence_() + (a.vence === null ? '. Se vigila cada día con una lectura' : '') + '. Los registros ocultan claves'; });
  t(14, 'Interruptor de emergencia', () => {
    const antes = modo_(); props_().setProperty('MODO', 'DISABLED'); const p = permitido_(); props_().setProperty('MODO', antes); debe(!p, 'Permite publicar en DISABLED');
    return 'En DISABLED no se publica. Interruptor de la hoja: ' + (interruptor_() ? 'ENCENDIDA' : 'APAGADA'); });
  return out;
}

function filaDePrueba_(cambios) {
  const t = ahora_() - MIN, d = texto_(t, 'yyyy-MM-dd'), h = texto_(t, 'HH:mm');
  const f = Object.assign({ 'Publication ID': PRE + '-9999-IG-01', 'Content ID': PRE + '-9999', 'Tipo de registro': 'REAL', 'Plataforma': 'Instagram', 'Cuenta de destino': CUENTA,
    'Formato': 'Imagen', 'Fecha de publicación': d, 'Hora': h, 'Zona horaria': ZONA, 'Estado': 'QUEUED', 'Aprobación': 'Aprobada', 'Responsable de aprobación': RESPONSABLE,
    'Fecha de aprobación': texto_(t, 'yyyy-MM-dd HH:mm'), 'Versión del contenido': '1', 'Versión aprobada del contenido': '1', 'Caption': 'Prueba en memoria', 'CTA': '', 'Hashtags': '',
    'Guía interactiva': 'No lleva', 'Archivo multimedia': 'https://drive.google.com/file/d/' + IMAGEN_DE_PRUEBA + '/view', 'Portada': '', 'Metadata vigente': '', 'ID externo': '',
    'URL de publicación': '', 'Destino autorizado': 'Instagram | ' + CUENTA, 'Fecha y hora autorizadas': d + ' ' + h }, cambios || {});
  f['Huella aprobada'] = huella_(f); return f;
}
function decisionDePrueba_(f) { return { 'Estado': 'Vigente', 'Tipo': 'Aprobación', 'Quién': RESPONSABLE, 'Publication ID': f['Publication ID'], 'Huella aprobada': f['Huella aprobada'], 'Modo': 'REAL' }; }
function metaDePrueba_(f) { return { record_type: 'REAL', publication_id: f['Publication ID'], approval: { approved_fingerprint: f['Huella aprobada'] } }; }

/* ==================== HOJA ==================== */

function hoja_(n) { const h = SpreadsheetApp.openById(HOJA_ID).getSheetByName(n); if (!h) throw new Error('No existe la pestaña ' + n); return h; }

/** Lee por nombre de columna y con el texto tal como se ve, igual que calendario.py. */
function leer_(nombre, cols) {
  const v = hoja_(nombre).getDataRange().getDisplayValues(), cab = v[0], falta = cols.filter(c => cab.indexOf(c) < 0);
  if (falta.length) throw new Error('En ' + nombre + ' faltan columnas: ' + falta.join(', '));
  return v.slice(1).map((r, i) => { const o = { _f: i + 2 }; cab.forEach((c, k) => { if (c) o[c] = r[k]; }); return o; }).filter(o => o[cols[0]]);
}

function filaDe_(pub) { SpreadsheetApp.flush(); const r = leer_('Calendario', COLUMNAS).filter(f => f['Publication ID'] === pub); return r.length === 1 ? r[0] : null; }

/** Escribe solo las celdas indicadas, buscando la fila por su ID. Si esperado no coincide con el estado, no escribe. */
function escribir_(pub, cambios, esperado) {
  const f = filaDe_(pub); if (!f) throw new Error(pub + ' no está, o está repetida, en el Calendario');
  if (esperado && f['Estado'] !== esperado) throw new Error(pub + ' cambió a ' + f['Estado'] + ' mientras se revisaba');
  const h = hoja_('Calendario'), cab = h.getRange(1, 1, 1, h.getLastColumn()).getDisplayValues()[0];
  const c = Object.assign({}, cambios, { 'Última actualización': texto_(ahora_(), 'yyyy-MM-dd HH:mm') });
  // Como texto: los ID de Instagram tienen 17 cifras y la hoja las redondearía.
  Object.keys(c).forEach(k => h.getRange(f._f, cab.indexOf(k) + 1).setNumberFormat('@').setValue(String(c[k])));
  SpreadsheetApp.flush();
}

function registrar_(d) {
  const h = hoja_('Ejecuciones'), pre = 'EJ-' + texto_(ahora_(), 'yyyyMMdd') + '-';
  const n = leer_('Ejecuciones', COLS_EJ).reduce((m, e) => e['ID ejecución'].indexOf(pre) === 0 ? Math.max(m, Number(e['ID ejecución'].slice(pre.length)) || 0) : m, 0) + 1;
  const o = Object.assign({ 'ID ejecución': pre + ('00' + n).slice(-3), 'Fecha y hora': texto_(ahora_(), 'yyyy-MM-dd HH:mm'), 'Responsable': 'Publicador', 'Tipo de registro': 'REAL', 'Resultado': 'OK' }, d);
  const cab = h.getRange(1, 1, 1, h.getLastColumn()).getDisplayValues()[0], r = h.getRange(h.getLastRow() + 1, 1, 1, cab.length);
  r.setNumberFormat('@').setValues([cab.map(c => limpio_(o[c] === undefined ? '' : o[c], 1500))]);
  SpreadsheetApp.flush();
}
function registrarSeguro_(d) { try { registrar_(d); } catch (e) { console.log('No se pudo registrar: ' + limpio_(e)); } }
function anotar_(f, accion, de, a, res, err) {
  registrarSeguro_({ 'Tipo de registro': f['Tipo de registro'], 'Content ID': f['Content ID'], 'Publication ID': f['Publication ID'], 'Acción': accion, 'Estado anterior': de, 'Estado nuevo': a, 'Resultado': res || 'OK', 'Error': err || '' });
}

function proyecto_(elemento) {
  const v = hoja_('Estado del proyecto').getDataRange().getDisplayValues(), i = v.findIndex(f => f[1] === elemento);
  return i < 0 ? null : { fila: i + 1, valor: v[i][2] };
}
function fijarProyecto_(elemento, valor, siguiente) {
  const p = proyecto_(elemento); if (!p) return false;
  const h = hoja_('Estado del proyecto');
  h.getRange(p.fila, 3).setValue(valor); if (siguiente !== null) h.getRange(p.fila, 4).setValue(siguiente);
  h.getRange(p.fila, 6).setNumberFormat('@').setValue(texto_(ahora_(), 'yyyy-MM-dd HH:mm')); SpreadsheetApp.flush(); return true;
}
/** Cualquier valor distinto de ENCENDIDA, o un error al leer, cuenta como apagada. */
function interruptor_() { try { SpreadsheetApp.flush(); const p = proyecto_('Publicación automática'); return !!p && p.valor.trim() === 'ENCENDIDA'; } catch (e) { return false; } }

/* ==================== UTILIDADES ==================== */

function props_() { return PropertiesService.getScriptProperties(); }
function prop_(k) { return String(props_().getProperty(k) || '').trim(); }
function num_(k) { return Number(prop_(k)) || 0; }
function exigir_(k) { const v = prop_(k); if (!v) throw new Error('Falta la propiedad ' + k); return v; }
function ahora_() { return Date.now(); }
function modo_() { const m = prop_('MODO'); return m === 'LIVE' || m === 'DRY_RUN' ? m : 'DISABLED'; }
function cambiarModo_(m) {
  const a = modo_(); props_().setProperty('MODO', m); registrarSeguro_({ 'Acción': 'Modo del publicador: de ' + a + ' a ' + m });
  return decir_('MODO ' + m, ['Interruptor de la hoja: ' + (interruptor_() ? 'ENCENDIDA' : 'APAGADA'), m === 'LIVE' ? 'Publica solo si el interruptor está ENCENDIDA' : 'No se publica nada']);
}
function json_(s) { try { return JSON.parse(s); } catch (e) { return null; } }
function decir_(titulo, lineas) { const s = titulo + '\n' + lineas.join('\n'); console.log(s); return s; }
function texto_(t, formato) { return t ? Utilities.formatDate(new Date(t), ZONA, formato) : 'sin fecha'; }

function fecha_(s) { const m = /^(\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d)$/.exec(String(s || '').trim()); if (!m) return null;
  const t = new Date(m[1] + '-' + m[2] + '-' + m[3] + 'T' + m[4] + ':' + m[5] + ':00-05:00').getTime();
  return isNaN(t) || texto_(t, 'yyyy-MM-dd HH:mm') !== m[0] ? null : t; }
function cuando_(f) { return fecha_(f['Fecha de publicación'] + ' ' + f['Hora']); }
function iso_(s) { return String(s).replace(/([+-]\d\d)(\d\d)$/, '$1:$2'); }

function driveId_(u) { const s = String(u || ''), m = /(?:\/d\/|\/folders\/|id=)([\w-]{20,})/.exec(s); return m ? m[1] : (/^[\w-]{20,}$/.test(s) ? s : ''); }

/** Misma huella que calendario.py. Si cambia allá, debe cambiar aquí. */
function huella_(f) {
  const s = c => String(f[c] || '').trim();
  return sha_([f['Content ID'], f['Versión del contenido'], driveId_(f['Archivo multimedia']), driveId_(f['Portada']), f['Formato'], s('Caption'), s('CTA'), s('Hashtags'), s('Guía interactiva')].join('\x1f')).slice(0, 16);
}
function huellaTexto_(s) { return sha_(String(s || '').normalize('NFC').replace(/\s+/g, ' ').trim()).slice(0, 24); }

function bytes_(s) { return Utilities.newBlob(s).getBytes(); }
function hex_(b) { return b.map(x => ('0' + (x & 255).toString(16)).slice(-2)).join(''); }
function sha_(s) { return hex_(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(s), Utilities.Charset.UTF_8)); }
function rfc_(s) { return encodeURIComponent(s).replace(/[!'()*]/g, c => '%' + c.charCodeAt(0).toString(16).toUpperCase()); }

function medidasJpeg_(b) {
  const u = i => b[i] & 255; if (u(0) !== 255 || u(1) !== 216) return null;
  for (let i = 2; i + 9 < b.length;) {
    if (u(i) !== 255) { i++; continue; }
    const m = u(i + 1); if (m === 255) { i++; continue; }
    if (m >= 192 && m <= 207 && [196, 200, 204].indexOf(m) < 0) return { alto: u(i + 5) * 256 + u(i + 6), ancho: u(i + 7) * 256 + u(i + 8) };
    i += (m >= 208 && m <= 217) || m === 1 ? 2 : 2 + u(i + 2) * 256 + u(i + 3);
  }
  return null;
}

/** Quita claves, tokens y URLs firmadas de cualquier texto antes de mostrarlo o guardarlo. */
function limpio_(x, max) {
  let s = String(x && x.message ? x.message : x);
  ['IG_TOKEN', 'META_APP_SECRET', 'SB_SECRET_KEY', 'SB_ACCESS_KEY'].forEach(k => { const v = prop_(k); if (v.length > 5) s = s.split(v).join('[oculto]').split(encodeURIComponent(v)).join('[oculto]'); });
  s = s.replace(/(access_token|input_token|appsecret_proof)=[^&\s"]+/g, '$1=[oculto]').replace(/EAA[A-Za-z0-9]{20,}/g, '[oculto]').replace(/(https?:\/\/[^\s?"]+)\?[^\s"]+/g, '$1?[oculto]');
  return s.slice(0, max || 400);
}

/** Correo al dueño del proyecto o a AVISOS_EMAIL. Un mismo aviso sale una vez al día. */
function alerta_(clave, asunto, texto) {
  const k = 'AVISO_' + sha_(clave).slice(0, 16), hoy = texto_(ahora_(), 'yyyy-MM-dd');
  console.log('AVISO: ' + asunto + '. ' + limpio_(texto));
  if (prop_(k) === hoy) return;
  try { MailApp.sendEmail(prop_('AVISOS_EMAIL') || Session.getEffectiveUser().getEmail(), MARCA + ', publicador: ' + asunto, limpio_(texto, 2000) + '\n\nModo: ' + modo_() + '\nCalendario: https://docs.google.com/spreadsheets/d/' + HOJA_ID + '/edit'); props_().setProperty(k, hoy); }
  catch (e) { console.log('No se pudo enviar el correo: ' + limpio_(e)); }
}

/* Envíos abiertos: una propiedad por publicación. No guardan claves ni URLs firmadas. */
function guardar_(j) { props_().setProperty('ENVIO_' + j.pub, JSON.stringify(j)); }
function fase_(j, f) { j.fase = f; guardar_(j); }
function trabajos_() { const p = props_().getProperties(); return Object.keys(p).filter(k => k.indexOf('ENVIO_') === 0).map(k => JSON.parse(p[k])); }
function limpiarTrabajo_(j) { j.claves.forEach(borrarSeguro_); props_().deleteProperty('ENVIO_' + j.pub); }
