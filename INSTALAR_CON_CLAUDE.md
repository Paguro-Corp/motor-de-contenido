# Instalar con Claude, paso a paso

Tú pegas un mensaje, Claude hace el trabajo y te dice qué sigue. Son 9 pasos. Puedes parar cuando quieras: el avance queda guardado en tu hoja.

**Hasta el paso 9 no se publica nada ni se hace ningún video de pago.** La única excepción es si le pides a Claude crear tus personajes en el paso 5: primero te dice cuánto cuesta.

> 🔒 **Nunca pegues contraseñas, claves ni tokens en el chat.** Cuando haga falta una, Claude te dice en qué página pegarla.

## Antes de empezar

1. **Sube el plugin.** En claude.ai abre **Plugins**, **Add**, **Upload plugin**, y elige `dist/motor-de-contenido.plugin`. Si tu cuenta no muestra esa opción, adjunta ese mismo archivo en el chat y dilo en el primer mensaje.
2. **Crea un proyecto** en Claude con el nombre de tu marca. Todo se hace dentro de él.
3. **Conecta Google Drive y Google Sheets** en Plugins, con la cuenta de Google donde vivirá todo.

## Paso 1. Cuentas y conexiones

Pega esto en un chat nuevo del proyecto:

```text
Usa la skill «instalar» del plugin motor-de-contenido. Quiero montar el sistema para mi marca.
Empieza por el paso 1: revisa qué conexiones tengo, dime cuáles faltan y cuánto cuesta cada una.
Ve un paso a la vez y explícame como si no supiera de tecnología.
```

✅ Listo cuando Claude diga que Drive, Sheets, ElevenLabs y Magnific responden.

## Paso 2. Comprobar el equipo

```text
Sigue con el paso 2: corre las pruebas del sistema y dime el resultado.
```

✅ Listo cuando diga **TODO BIEN**. No se conecta a nada y no gasta.

## Paso 3. Contarle de tu marca

Si tienes manual de marca, sitio web o documentos, adjúntalos.

```text
Paso 3: hazme la entrevista de marca. Lee primero lo que te adjunté y pregúntame solo lo que falte.
Si dudo, propón tú una opción. Incluye mi público, qué le puedo pedir a la gente, mis objetivos y si uso personajes.
Al final muéstrame la tabla completa para aprobarla.
```

✅ Listo cuando apruebes la tabla. Qué significa cada dato: [docs/VARIABLES.md](docs/VARIABLES.md). Cómo se deciden las ideas: [docs/EDITORIAL.md](docs/EDITORIAL.md).

## Paso 4. Crear las carpetas y las hojas

```text
Paso 4: crea en mi Drive las carpetas y las dos hojas con las plantillas, llena Variables con lo que aprobé
y dame los enlaces.
```

✅ Listo cuando abras las dos hojas y veas tu marca en la pestaña **Variables**.

## Paso 5. Personajes, voces y logo

Lo que ya tengas, súbelo a la carpeta `01_Identidad`.

```text
Paso 5: revisa mi carpeta 01_Identidad y dime qué falta. Si no tengo personajes, propón dos,
dime cuántos créditos cuesta crearlos y espera mi sí. Ayúdame también a escoger las voces.
```

✅ Listo cuando estén los gestos de cada personaje, las voces y el logo en claro y oscuro. ¿Tu marca no usa personajes? Basta el logo y una voz. ¿Todavía no los tienes? Di «usa la identidad de ejemplo» y sigue: sirve para ensayar, no para publicar.

## Paso 6. Armar tu versión

```text
Paso 6: construye los paquetes de mi marca, haz un ensayo sin gastar y muéstrame las imágenes.
Dime también qué estilos respetan mi marca y cuáles no. Cuando me gusten, súbelos a 04_Paquetes y dame el archivo instrucciones_del_proyecto.md.
```

**Ahora tú:** abre tu proyecto en Claude, busca las **instrucciones del proyecto** y pega ahí todo el texto de ese archivo. Es el system prompt de tu marca: con él, cualquier chat del proyecto sabe qué hacer.

✅ Listo cuando veas tus colores, letras y personajes, te gusten, y las instrucciones estén pegadas.

## Paso 7. Tareas automáticas

```text
Paso 7: crea las 4 tareas automáticas con los textos y horarios de mi marca. Arranca una vez las ideas
y muéstrame lo que propuso.
```

✅ Listo cuando haya ideas en 🟡 en la pestaña **Aprobar semana**. Pon los colores que quieras: producción sigue bloqueada, así que no gasta.

## Paso 8. Conectar Instagram

El paso más largo. Necesitas una cuenta de Instagram **profesional y pública**.

```text
Paso 8: guíame para instalar el publicador. Un clic a la vez: Supabase, Meta y Apps Script.
Dime siempre en qué casilla pego cada clave. Yo las pego, tú no las veas.
```

✅ Listo cuando los pasos 1 a 5 del publicador digan **BIEN**. Guía completa: [docs/PUBLICADOR.md](docs/PUBLICADOR.md).

¿Quieres probar sin publicar? Salta este paso. El sistema hace los videos y los deja en Drive.

## Paso 9. Prueba real y encendido

```text
Paso 9: revisa que no quede ningún dato de relleno. Dime qué topes de gasto pongo y por qué.
Hagamos un solo video real, y cuando lo apruebe te digo si encendemos.
```

Aquí decides tú, con tus manos:

1. En **Presupuesto**, los 4 topes. Después, Producción en **Automática**.
2. En **Aprobar semana**, una sola idea en 🟢.
3. Cuando el video te guste, en Apps Script: `modo_LIVE`. En **Estado del proyecto**: Publicación automática en **ENCENDIDA**.

✅ Listo cuando veas la primera publicación en Instagram.

## Si algo se corta

```text
Sigue la instalación donde quedamos. Mira el Paso actual en Estado del proyecto.
```

## Para montar otra marca

Repite todo en **otro proyecto de Claude**. Cada marca tiene sus hojas, sus carpetas, sus tareas, su Supabase y su cuenta. Nada se comparte, salvo este repositorio.

## ¿Vienes de la 1.0?

Lee [docs/VERSIONES.md](docs/VERSIONES.md). Nada se actualiza solo y no pierdes tus datos.

## Con Claude Code

Abre la carpeta del repositorio y escribe «instalar». `CLAUDE.md` le dice qué hacer. Los conectores y las tareas programadas se manejan desde claude.ai.
