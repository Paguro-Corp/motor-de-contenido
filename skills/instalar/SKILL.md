---
name: instalar
description: Instala el sistema de contenido para una marca nueva en 10 pasos, desde el chat y sin gastar hasta el último, con entrevista, hojas de Google, identidad, estilos, paquetes, primeras ideas y aprobación. Úsala cuando digan «instalar», «configurar mi marca», «nueva marca», «replicar el sistema», «seguir la instalación» o compartan este repositorio.
---

# Instalar el sistema para una marca

Raíz del repositorio: la carpeta que contiene `skills/`, `herramientas/` y `sistema/` (en un plugin, `${CLAUDE_PLUGIN_ROOT}`). Cópiala a la carpeta de trabajo antes de usarla. La persona sigue el mismo recorrido en `INSTALAR_CON_CLAUDE.md`.

## Cómo acompañar
- Haz tú todo lo que puedas; a la persona pídele solo decisiones, clics donde solo ella entra y claves, que pega ella misma y nunca en el chat.
- **Nada del código del motor se cambia para una marca.** Si algo no cabe en las variables, dilo: es una mejora del motor, no de esta instalación.
- **Los pasos 1 a 9 no gastan.** No pidas ElevenLabs, Magnific, Meta ni Supabase antes del 10. No enciendas nada.
- Guarda todo lo de la marca en `<trabajo>/<marca>/`, nunca en el repositorio.
- Para saber dónde va: `python3 herramientas/instalacion.py revisar CARPETA --identidad CARPETA_IDENTIDAD`. Lee `marca.json`, las hojas guardadas en `CARPETA/hojas/`, `instalacion.json` y `conexiones.json`, y dice qué falta. Córrelo al terminar cada bloque y anota `paso_actual` en Estado del proyecto. Para retomar, empieza por ahí.
- Si la marca ya existe, no la reinstales: pregunta si quiere seguir, cambiar una variable, actualizar la versión o crear otra marca.

Antes de todo, en la copia: `pip install --break-system-packages -r requirements.txt` y `python3 pruebas/correr.py`. Debe decir TODO BIEN. Si falla, no sigas.

## 1 a 4. Contexto, cliente ideal y oferta, estrategia, parámetros
1. Lee primero lo que la persona adjunte o su sitio web, y muéstrale lo que entendiste para que corrija.
2. Ofrece un punto de partida (`instalacion.py partidas`): dar a conocer, enseñar, hacer comunidad o vender. Llena los parámetros y las acciones; ella cambia lo que quiera.
3. Pregunta solo lo que falte, en bloques cortos:
   - **Contexto:** qué es la marca, prefijo de 2 a 5 letras, zona, idioma, quién aprueba.
   - **Cliente ideal y oferta:** qué vende; de 1 a 3 perfiles con su situación, dolores, deseos y objeciones **con sus palabras**. La edad solo si cambia el mensaje.
   - **Estrategia:** objetivo de la etapa, temas a investigar, acciones que puede atender hoy y su enlace, objetivos propios y cómo se puntúan.
   - **Parámetros:** actualidad, intención comercial, lenguaje, protagonismo de la IA; tono, prohibidos y temas excluidos. Explica `docs/EDITORIAL.md` en palabras simples.
4. Escribe `contexto.json`, con la forma de `pruebas/marcas/*.json`, y corre `instalacion.py llenar contexto.json CARPETA`. Si dice ALTO, corrige el contexto con la persona. Deja `marca.json` y las dos hojas ya llenas.
5. Muestra la tabla final y espera su visto bueno.

## 5 y 6. Identidad y estilos
1. Sigue `docs/IDENTIDAD.md`. Sin personajes bastan `logo` y `logo_dark`. Con personajes, los gestos de cada uno. No imites personajes famosos ni la cara de una persona real sin su permiso. Crear imágenes con Magnific gasta: solo si lo pide, diciendo antes el costo. Mientras tanto sirve la identidad de ejemplo.
2. Estilos: pausa los que no respeten la marca. Si no queda ninguno, dilo y sigue: las ideas no dependen de eso. Para sumar uno: `docs/NUEVO_ESTILO.md`. No adaptes la marca al estilo.
3. Ensayo sin gasto: `construir.py marca.json --identidad CARPETA --salida ENTREGA`; en el motor construido, `motor.py preparar`, `motor.py ensayo ejemplo_plan.json` y `motor.py fotogramas`. Sin personajes: `motor.py preparada EJEMPLO-SIN-PERSONAJES <PREFIJO>-0001` y `motor.py ensayo plan.json`. Muestra la hoja de imágenes. `motor.py storyboard plan.json` da el guion y el storyboard en texto.

## 7. Herramientas
1. Comprueba Google Drive y Google Sheets, y anota `conexiones.json`: `{"Google Drive":"OK","Google Sheets":"OK","ElevenLabs":"Falta"}`.
2. En Drive: carpeta `<Marca> - Contenido` con `01_Identidad`, `02_Produccion`, `03_Calendario_de_publicaciones` y `04_Paquetes`.
3. Sube `Base_de_ideas.xlsx` y `Calendario_Editorial.xlsx` de CARPETA, con conversión a Google Sheets, como `<Marca> - Base de ideas` y `<Marca> - Calendario Editorial`.
4. `instalacion.py ids CARPETA id_base=… id_calendario=… id_carpeta_principal=… id_carpeta_produccion=… id_carpeta_publicaciones=…`. Escribe cada ID **en la celda que responda**, no a ojo, y relee Variables.
5. `construir.py marca.json --identidad CARPETA --salida ENTREGA`. Sube `agente_ideas.zip` y `motor.zip` a `04_Paquetes`, sin conversión (unos 7 MB por archivo). Repite con `--paquetes ID_IDEAS ID_MOTOR`: las huellas deben ser iguales. Anota ID y huella en Estado del proyecto.
6. `versiones.py anotar CARPETA/instalacion.json ENTREGA ID_IDEAS ID_MOTOR` y sube `instalacion.json` a `04_Paquetes`.
7. Crea «Ideas diarias», «Ideas semanales» y «Analista semanal» con el texto exacto de `ENTREGA/tareas/` y los horarios de HORARIOS.md. Busca antes si ya existen. «Producción» se crea en el paso 10.
8. Protege con `addProtectedRange` la pestaña Variables, 'Aprobar semana' y la columna Estado de Ideas (AF), con los correos de quienes aprueban en `editors.users`. El dueño de la hoja siempre puede editar.
9. Entrega `instrucciones_del_proyecto.md` y pide pegarlo completo en las instrucciones del proyecto.

## 8. Primeras ideas
Arranca «Ideas diarias» una vez. Comprueba en la hoja, no en el resumen: ideas en 🟡, con fecha y con la columna «Qué opina el evaluador» llena. Cuenta también cuáles descartó y por qué.

## 9. Aprobación
Solo la persona pone 🟢 o 🔴. Tú nunca, ni para probar. Pídele que comente los 🔴: el evaluador aprende de eso. Luego `instalacion.py revisar`: debe decir `instalacion_validada_sin_gastar: true` y el paso 10 en «Apagado a propósito». **La instalación ya está completa para idear.** Si tiene hoja maestra, usa la skill `administrar` para sumarla.

## 10. Producción y publicación, solo si la piden
1. Explica los costos de `docs/CONEXIONES.md`: créditos de ElevenLabs y Magnific, plan de Claude y licencia de Remotion.
2. Conecta ElevenLabs y Magnific. Ayuda a escoger la voz de cada personaje o del narrador. Llena `red_cuenta`, las voces y los ID de carpetas en Variables y en `marca.json`.
3. Publicador: `docs/PUBLICADOR.md`, con los archivos de `ENTREGA/publicador/`. La persona crea las cuentas y pega las claves. Al conocer `ig_id`, `meta_app_id` e `imagen_prueba`, repite el punto 5 del paso 7. Si cambió una huella, actualiza las tareas. El Disparador es opcional: `docs/DISPARADOR.md`.
4. `marca.py comprobar completo`: no debe quedar relleno.
5. La persona pone los 4 topes en Presupuesto y cambia Producción a «Automática». Crea la tarea «Producción».
6. Ella aprueba UNA idea. Revisen juntos el video, el gasto y la fila en READY.
7. Publicador en DRY_RUN; después ella ejecuta modo_LIVE y pone «Publicación automática» en ENCENDIDA. Comprueba la primera publicación.
