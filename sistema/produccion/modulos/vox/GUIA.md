# Vox
Documental de datos: un dato real y qué significa para quien vende. Papel, recortes, gráficas animadas, stop motion en 3D. El aspecto es editorial; los colores de {{marca_nombre}} son acentos pequeños.
**Cómo se traduce una idea:** se abre con el hook aprobado y su cifra; el contexto se vuelve gráfica; la solución, qué hacer con ese dato. No se busca una cifra nueva para que quepa: si la idea no tiene, Vox no le sirve.
**Control:** cada cifra igual a la fuente, barras en proporción, fuente visible en el video y en el caption, sin afirmar causas que la fuente no diga.
Motor: familia «cuadros3d». `vox/pieza.js`, piezas de `vox/utiles.js` y `vox/graficas.js`. Ejemplo: `preparadas/EJEMPLO-VOX`.

Además de lo común, el plan lleva: `estilo`, `frases` sin `gesto` (11 a 14, 80 a 120 palabras), `clave` (palabras que se colorean en el subtítulo), `escenas` con `desde` y `tipo` (un nombre propio por escena, todos distintos, de 7 a 9), `sfx` [{f,en,mas}], `pantalla` (TODO texto que se ve, para comprobar cifras), `accion`, `portada`, `fuente`, `cta`, `caption`, `hashtags`. El ejemplo completo está en `preparadas/` (plan y escenas). Se lee entero antes de escribir una pieza nueva: enseña cómo se usan los componentes.
- Escenas nuevas en cada pieza: otra metáfora, otros fondos, otra composición, otras transiciones y otro cierre que las dos piezas anteriores del mismo estilo. Copiar la mecánica, nunca la escena.
- El Content ID debe aparecer dentro de Pieza.jsx o pieza.js. El kit no se modifica.
- Movimiento: algo cambia cada 1 a 2 s, atado a la voz con `A("f3:palabra")`. Nada importante a menos de 90 px del borde. El subtítulo lo pone el motor y no puede tapar nada: en Kurzgesagt va entre y 1390 y 1480, y en Vox entre y 1490 y 1600; dejar esa franja libre. Los fotogramas de Vox salen sin subtítulo: mirar también el video terminado.
- Vox: cada escena es `async nombre(){...; return (t)=>{...}}`: arma el decorado una vez y dibuja según t, sin azar ni relojes. La cuadrícula de datos usa `barra`, `columna`, `cifra`, `fichas100`. La fuente va en una escena con `fuente(...)` y en el pie de la gráfica. Imágenes en `vox/img`. Una foto nueva cuesta 50 créditos de Magnific: máximo tres y sin rostros.
- Cifras de Vox: fuente primaria o informe reconocido, abierto hoy, con año, alcance y lo que NO dice. Preferir datos del país y del sector del cliente ideal. Si la cifra no se confirma: Reautorizar.
- Para dos piezas a la vez, una copia de la carpeta por pieza: `src/data` y `public/voz.wav` se sobrescriben.
