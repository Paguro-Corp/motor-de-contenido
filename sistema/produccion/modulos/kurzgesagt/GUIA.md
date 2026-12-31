# Kurzgesagt
Explica cómo funciona algo o por qué pasa, con metáforas dibujadas: vector plano, color profundo, luz de un lado. Prohibidos planetas, estrellas como tema, cohetes y espacio.
**Cómo se traduce una idea:** el mensaje se vuelve un mecanismo que se ve moverse; el dolor, lo que se atasca; la solución, la pieza que lo destraba. Si hay cifra, una sola, con su fuente.
**Control:** cada escena enseña una sola cosa, etiquetas y subtítulo sin encimarse, nada de espacio.
Motor: familia «pieza». `src/kurz/Pieza.jsx`, componentes de `src/kurz/kit.jsx`. Ejemplo: `preparadas/EJEMPLO-KURZGESAGT`.

Además de lo común, el plan lleva: `estilo`, `frases` sin `gesto` (11 a 14, 80 a 120 palabras), `clave` (palabras que se colorean en el subtítulo), `escenas` con `desde` y `tipo` (un nombre propio por escena, todos distintos, de 7 a 9), `sfx` [{f,en,mas}], `pantalla` (TODO texto que se ve, para comprobar cifras), `accion`, `portada`, `fuente`, `cta`, `caption`, `hashtags`. El ejemplo completo está en `preparadas/` (plan y escenas). Se lee entero antes de escribir una pieza nueva: enseña cómo se usan los componentes.
- Escenas nuevas en cada pieza: otra metáfora, otros fondos, otra composición, otras transiciones y otro cierre que las dos piezas anteriores del mismo estilo. Copiar la mecánica, nunca la escena.
- El Content ID debe aparecer dentro de Pieza.jsx o pieza.js. El kit no se modifica.
- Movimiento: algo cambia cada 1 a 2 s, atado a la voz con `A("f3:palabra")`. Nada importante a menos de 90 px del borde. El subtítulo lo pone el motor y no puede tapar nada: en Kurzgesagt va entre y 1390 y 1480, y en Vox entre y 1490 y 1600; dejar esa franja libre. Los fotogramas de Vox salen sin subtítulo: mirar también el video terminado.
- Kurzgesagt: exportar lo mismo que el ejemplo. Escenario de 1080 por 1920. Prohibidos planetas, estrellas como tema, cohetes y espacio. El personaje entra como sticker oficial (`Avatar`), pequeño, en dos o tres momentos.
- Para dos piezas a la vez, una copia de la carpeta por pieza: `src/data` y `public/voz.wav` se sobrescriben.
