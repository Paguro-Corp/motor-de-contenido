# Manual de instalación, paso a paso con Claude

Tú pegas un mensaje, Claude hace el trabajo y te dice qué sigue. Son 10 pasos. Puedes parar cuando quieras: el avance queda guardado en tu hoja.

**Los pasos 1 a 9 no gastan créditos ni publican nada.** Solo necesitas Google Drive y Google Sheets. Las voces, las imágenes e Instagram se conectan en el paso 10, si algún día quieres producir.

> 🔒 **Nunca pegues contraseñas, claves ni tokens en el chat.** Cuando haga falta una, Claude te dice en qué página pegarla.

| Paso | Qué decides tú | Tiempo |
|---|---|---|
| 1. Contexto de la empresa | Quién es la marca y quién aprueba | 5 min |
| 2. Cliente ideal y oferta | A quién le hablas y qué vendes | 10 min |
| 3. Estrategia de contenido | Qué buscas y qué le pides a la gente | 5 min |
| 4. Parámetros editoriales | Cuánta noticia, cuánta venta, qué tono | 5 min |
| 5. Identidad visual | Colores, letras, logo y personajes, o ninguno | 10 min |
| 6. Estilos | Cuáles respetan a tu marca | 2 min |
| 7. Herramientas | Confirmar las hojas y las tareas | 15 min |
| 8. Primeras ideas | Nada: las lees | 15 min |
| 9. Aprobación | El color de cada idea | 5 min |
| 10. Producción y publicación | Si enciendes, y cuánto gastar | Cuando quieras |

Los tiempos son una estimación. Todavía no los ha medido una persona nueva.

## Antes de empezar
1. **Sube el plugin.** En claude.ai abre **Plugins**, **Add**, **Upload plugin**, y elige `dist/motor-de-contenido.plugin`. Si tu cuenta no muestra esa opción, adjunta ese mismo archivo en el chat y dilo en el primer mensaje.
2. **Crea un proyecto** en Claude con el nombre de tu marca. Todo se hace dentro de él.
3. **Conecta Google Drive y Google Sheets** en Plugins, con la cuenta de Google donde vivirá todo.

## Pasos 1 a 4. Contar quién eres
Si tienes manual de marca, sitio web o documentos, adjúntalos.

```text
Usa la skill «instalar» del plugin motor-de-contenido. Quiero montar el sistema para mi marca.
Haz los pasos 1 a 4: contexto, cliente ideal y oferta, estrategia y parámetros editoriales.
Lee primero lo que te adjunté y pregúntame solo lo que falte. Si dudo, propón tú una opción.
Ofréceme un punto de partida: dar a conocer, enseñar, hacer comunidad o vender.
Al final muéstrame todo en una tabla para aprobarla. Explícame como si no supiera de tecnología.
```

✅ Listo cuando apruebes la tabla. Qué significa cada dato: [docs/VARIABLES.md](docs/VARIABLES.md). Cómo se deciden las ideas: [docs/EDITORIAL.md](docs/EDITORIAL.md).

## Pasos 5 y 6. Cómo se ve
```text
Pasos 5 y 6: revisa mi logo, colores, letras y personajes, y dime qué falta.
Dime qué estilos respetan mi marca y cuáles no. Haz un ensayo sin gastar y muéstrame las imágenes.
```

¿No tienes personajes? Basta el logo. ¿Todavía no tienes logo? Di «usa la identidad de ejemplo» y sigue: sirve para ensayar, no para publicar. ¿Ningún estilo te sirve? Sigue igual: las ideas no dependen de eso.

✅ Listo cuando veas tus colores y letras en las imágenes.

## Paso 7. Herramientas
```text
Paso 7: crea en mi Drive las carpetas y las dos hojas ya llenas con lo que aprobé. Construye y sube mis paquetes,
crea las tareas automáticas de ideas y dame el archivo instrucciones_del_proyecto.md.
```

**Ahora tú:** abre tu proyecto en Claude, busca las **instrucciones del proyecto** y pega ahí todo el texto de ese archivo. Es el system prompt de tu marca.

✅ Listo cuando abras las dos hojas y veas tu marca en la pestaña **Variables**.

## Paso 8. Primeras ideas
```text
Paso 8: corre Ideas diarias una vez. Muéstrame qué propuso, qué descartó el evaluador y por qué.
```

✅ Listo cuando haya ideas en 🟡 en la pestaña **Aprobar semana**, con la opinión del evaluador al lado.

## Paso 9. Aprobar
Esto lo haces tú. En **Aprobar semana**, pon 🟢 o 🔴 a cada idea. Con 🔴, escribe por qué en «Comentario del aprobador» de la pestaña Ideas: así el evaluador aprende tu criterio.

```text
Paso 9: revisa mi instalación completa y dime si está validada sin gastar.
```

✅ Listo cuando Claude diga **instalación validada**. Poner 🟢 no gasta: producción sigue bloqueada. **Puedes quedarte aquí** y usar solo las ideas.

## Paso 10. Producir y publicar, cuando quieras
El paso más largo. Necesitas ElevenLabs, Magnific, Supabase, Meta y una cuenta de Instagram **profesional y pública**. Costos: [docs/CONEXIONES.md](docs/CONEXIONES.md).

```text
Paso 10: quiero producir. Dime qué me falta conectar, cuánto cuesta y qué topes de gasto me recomiendas.
Ayúdame a escoger las voces y crea la tarea de Producción. Después guíame con el publicador, un clic a la vez. Yo pego las claves, tú no las veas.
```

Aquí decides tú, con tus manos:
1. En **Presupuesto**, los 4 topes. Después, Producción en **Automática**.
2. En **Aprobar semana**, una sola idea en 🟢. Mira ese video completo.
3. Cuando te guste, en Apps Script: `modo_LIVE`. En **Estado del proyecto**: Publicación automática en **ENCENDIDA**.

✅ Listo cuando veas la primera publicación en Instagram. Guía del publicador: [docs/PUBLICADOR.md](docs/PUBLICADOR.md).

## Si algo se corta
```text
Sigue la instalación donde quedamos. Revisa en qué paso voy y qué falta.
```

## Después
- El día a día: [MANUAL_DE_USO.md](MANUAL_DE_USO.md).
- Montar otra marca: [docs/NUEVA_MARCA.md](docs/NUEVA_MARCA.md). Cada una va en **otro proyecto de Claude**.
- Ver todas tus marcas juntas: [docs/HOJA_MAESTRA.md](docs/HOJA_MAESTRA.md).
- Actualizar o volver atrás: [docs/VERSIONES.md](docs/VERSIONES.md). Nada se actualiza solo y no pierdes tus datos.

## Con Claude Code
Abre la carpeta del repositorio y escribe «instalar». `CLAUDE.md` le dice qué hacer. Los conectores y las tareas programadas se manejan desde claude.ai.
