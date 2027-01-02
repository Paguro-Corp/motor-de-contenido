---
name: instalar
description: Instala el sistema de contenido para una marca nueva, paso a paso y desde el chat, con entrevista, hojas de Google, identidad, paquetes, tareas automáticas y publicador de Instagram. Úsala cuando digan «instalar», «configurar mi marca», «nueva marca», «replicar el sistema», «seguir la instalación» o compartan este repositorio.
---

# Instalar el sistema para una marca

Raíz del repositorio: la carpeta que contiene `skills/`, `herramientas/` y `sistema/` (en un plugin, `${CLAUDE_PLUGIN_ROOT}`). Cópiala a la carpeta de trabajo antes de usarla. La persona sigue el mismo recorrido en `INSTALAR_CON_CLAUDE.md`.

## Cómo acompañar
- Un paso a la vez. Haz tú todo lo que puedas con los conectores; a la persona pídele solo decisiones, clics en sitios donde solo ella entra y claves, que pega ella misma y nunca en el chat.
- Al terminar cada paso, comprueba, anota en Estado del proyecto la fila «Paso actual» («4 de 9») y di qué sigue. Para retomar, lee esa fila.
- No enciendas nada que gaste o publique antes del paso 9.
- Si la marca ya existe, no la reinstales: pregunta si quiere seguir, cambiar una variable, actualizar la versión (`docs/VERSIONES.md`) o crear otra marca.

## 1. Cuentas y conexiones
Comprueba qué conectores hay: Google Drive, Google Sheets, ElevenLabs y Magnific. Pide conectar los que falten. Meta, Supabase y Apps Script son del paso 8. Explica antes los costos de `docs/CONEXIONES.md`: créditos de ElevenLabs y Magnific, plan de Claude con tareas programadas y licencia de Remotion.

## 2. Pruebas del equipo
`pip install --break-system-packages -r requirements.txt` y `python3 pruebas/correr.py` en la copia. Debe decir TODO BIEN. Si falla, no sigas.

## 3. Entrevista de marca
Parte de `marca/marca.ejemplo.json` y guarda la copia como `marca.json` en la carpeta de trabajo, no en el repositorio. Si la persona tiene sitio web, manual de marca o documentos, léelos primero y muéstrale lo que entendiste para que corrija. Pregunta solo lo que falte, en bloques cortos: marca y oferta; cliente ideal y qué le duele; objetivo; tono y prohibidos; colores, fuentes y referencias; personajes; cuenta, hora y quién aprueba. Después llena con ella Público (una columna por perfil), CTA (qué acciones se activan y con qué enlace o número), Puntaje (pesos por objetivo) y Parámetros. Explica `docs/EDITORIAL.md` en palabras simples. Pregunta si la marca usa personajes: puede no usarlos, y entonces solo hace falta `voz_narrador`. Propón un valor cuando dude y dilo. El detalle de cada variable está en `docs/VARIABLES.md`.
Muestra la tabla final y espera su visto bueno.

## 4. Carpeta y hojas
En Drive, con el conector:
1. Carpeta `<Marca> - Contenido`, y adentro `01_Identidad`, `02_Produccion`, `03_Calendario_de_publicaciones`, `04_Paquetes`.
2. Subir `plantillas/Base_de_ideas.xlsx` y `plantillas/Calendario_Editorial.xlsx` con conversión a Google Sheets, como `<Marca> - Base de ideas` y `<Marca> - Calendario Editorial`.
3. Poner los 5 ID (id_base, id_calendario, id_carpeta_principal, id_carpeta_produccion, id_carpeta_publicaciones) en `marca.json`.
4. Escribir la columna Valor de Variables con los de `marca.json`, clave por clave, y releer. Vacío donde no haya valor: nunca dejar el dato de relleno.
5. En el Calendario: «Próximo Content ID» en `<PREFIJO>-0001`; en Listas, la cuenta de Instagram en «Cuenta autorizada». La conexión sigue en «Sin conectar».
6. Ajustar Listas (territorios, servicios y cómo se puntúa cada objetivo), Público, CTA, Puntaje, Parámetros y Estilos. Pausar en Estilos los que no respeten la identidad de la marca. Si no queda ninguno, decirlo: no adaptar la marca al estilo.
7. Proteger con `addProtectedRange` la pestaña Variables, 'Aprobar semana' y la columna Estado de Ideas (AF), con los correos de quienes aprueban en `editors.users`. Leer antes los sheetId. Recordar que el dueño de la hoja siempre puede editar.

## 5. Identidad y voces
Sigue `docs/IDENTIDAD.md`. Si la marca no usa personajes, basta `logo`, `logo_dark` y la voz que narra. Si los usa, necesitas por personaje los stickers por gesto y el voice_id de ElevenLabs, más `logo` y `logo_dark`. Si no hay personajes, propón crearlos con Magnific: di antes cuántos créditos cuesta y espera el sí. No imites personajes famosos ni la cara o la voz de una persona real sin su permiso. Mientras tanto se puede seguir con la identidad de ejemplo, solo para ensayar.

## 6. Construir y subir
1. `python3 herramientas/construir.py marca.json --identidad CARPETA`.
2. Ensayo sin gasto con el motor construido: `motor.py preparar`, `motor.py ensayo ejemplo_plan.json`, `motor.py fotogramas`. Si la marca no usa personajes: `motor.py preparada EJEMPLO-SIN-PERSONAJES <PREFIJO>-0001` y `motor.py ensayo plan.json` en lugar del ejemplo. Muestra la hoja de imágenes: ahí se ven colores, fuentes y personajes. Corrige hasta que le guste.
3. Subir `paquetes/agente_ideas.zip` y `paquetes/motor.zip` a `04_Paquetes`, sin conversión. El conector recibe unos 7 MB por archivo.
4. Repetir `construir.py` con `--paquetes ID_IDEAS ID_MOTOR`. Las huellas deben ser las mismas.
5. Anotar ID y huella en Estado del proyecto. Crear `instalacion.json` con `versiones.py anotar` y subirlo a `04_Paquetes`: dice qué versión tiene la marca y permite volver atrás (`docs/VERSIONES.md`).
6. Entregar `instrucciones_del_proyecto.md` y pedirle a la persona que pegue su texto completo en las instrucciones del proyecto de Claude. Repetirlo si más adelante cambian el nombre, la cuenta, la hora o quién aprueba.

## 7. Tareas automáticas
Crea las 4 con el texto exacto de `entregas/<marca>/tareas/` y los horarios de HORARIOS.md, en la zona de la marca. Antes busca si ya existen, para no duplicar. Con Presupuesto en «Bloqueada», Producción no gasta. Arranca «Ideas diarias» una vez y comprueba que las ideas aparezcan en Aprobar semana.

## 8. Publicador
Guía a la persona con `docs/PUBLICADOR.md`: Supabase, Meta y Apps Script. Ella crea las cuentas y pega las claves. Los archivos ya construidos están en `entregas/<marca>/publicador/`. Al conocer ig_id, meta_app_id e imagen_prueba, ponlos en Variables y en `marca.json`, y repite el paso 6. Si cambió la huella de un paquete, actualiza las tareas. El Disparador es opcional: `docs/DISPARADOR.md`.

## 9. Prueba y encendido
1. `marca.py comprobar completo` sobre el `marca.json` construido: no debe quedar relleno.
2. La persona pone los 4 topes en Presupuesto y cambia Producción a «Automática».
3. Ella aprueba UNA idea con 🟢. Deja correr Producción, y revisen juntos el video, el gasto y la fila en READY.
4. Publicador en DRY_RUN; después ella ejecuta modo_LIVE y pone «Publicación automática» en ENCENDIDA.
5. Comprueba la primera publicación y anota «9 de 9».
