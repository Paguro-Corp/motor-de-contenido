# Stickers hablando
El personaje ({{personajes_claves}}) comenta sobre pantallas de la vida diaria, con karaoke. La idea aprobada llega sin forma: aquí se traduce a situaciones y pantallas, sin cambiar el mensaje.
**Cómo se traduce una idea:** el dolor se vuelve una conversación o una pantalla conocida; la solución, 3 pasos que se ven; el dato, una cifra con su fuente en una sola escena. {{cliente}} puede decir la objeción.
**Control:** gestos variados, pantallas reconocibles, karaoke legible, cada texto dura 1 s o más.
Motor: familia «escenas». `plan.json` con las escenas de la tabla (src/Escenas.jsx).

## plan.json
Ver `ejemplo_plan.json`. Además de lo que trae, son obligatorios: `titulo`, `produccion` (PROD-AAAAMMDD-NN), `caption`, `cta` (tal cual aparece en el caption), `hashtags` (última línea del caption), `fuente`, `enlace` y `ejemplos` (cifras inventadas para ilustrar, que en pantalla deben decir «de ejemplo»).
- `avatar`: {{personajes_claves}}. Uno por video. {{cliente}} solo habla en una frase con `"quien":"{{cliente_clave}}"` y dice la objeción.
- `frases`: 11 a 14, de 90 a 130 palabras en total, unos 35 a 45 s. `texto` es lo que se lee. Lo que se lee distinto de como se dice va así: `[52 mil|cincuenta y dos mil]`. Un gesto por frase. Los gestos disponibles son los archivos de `public/stickers`: lo usual es neutral, feliz, riendo, sorpresa, duda, guino y triste.
- `escenas`: 8 a 10. `desde` es la frase donde empieza (f1, f2...). La primera es f1 y la última es `cierre`. Algo debe cambiar cada 2 s y nada debe durar menos de 1 s en pantalla.
- `en`: la palabra que dispara un elemento, tal como se ve. `f7:precios` la busca en la frase 7. `precios#2` es la segunda vez. `mas` suma o resta segundos. `son`: pop, notification, typing o click.
- `enfasis`: palabra donde la cámara se acerca. `paso`: número naranja 1, 2 o 3.
- `portada`: linea (hasta 40 letras), chico y grande (hasta 14 cada uno, opcionales), gesto, fuente.
- Estructura: hook con la prueba en pantalla, objeción, giro, contexto con fuente, la solución de la idea en pasos que se ven, resultado, CTA. No regañar al cliente ideal.

### Tipos de escena y sus campos
| Tipo | Campos | Cuidado |
|---|---|---|
| dos_cuentas | titulo, izq{etiqueta,valor}, der{etiqueta,valor,en}, fuente | valor hasta 9 letras |
| cifra | valor, etiqueta, fuente, en | fuente obligatoria |
| chat_nota | titulo, mensajes[{yo,texto,en}], fin{texto,en}, nombre | hasta 3 mensajes de 24 letras; para la frase de {{cliente}}. Con `sin_nota`, chat grande de hasta 4 mensajes |
| chat | nombre, mensajes[{yo,texto,en}] | hasta 5 mensajes cortos |
| chat_foto | titulo, pregunta{texto,en}, foto{src,en}, precios{texto con \n,en}, respuesta{texto,en} | 3 renglones de 24 letras |
| notificaciones | hora, items[{titulo,texto,en}] | hasta 3, texto de 34 letras |
| nota_voz | sticker, nombre, titulo, lineas[{texto,en}] | hasta 3 líneas |
| foto | src, rotulo, en, paso | foto cuadrada |
| foto_dato | src, chips[{texto,en}], fuente | 2 fichas; la segunda hasta 32 letras. `ya` muestra la ficha desde el primer fotograma |
| precio_opciones | uno{titulo,valor,en}, tachar{en}, tres{titulo,items[],en} | 3 opciones |
| montones | titulo, paso, src, items[3 {texto,en,decision{texto,en}}]; `ya` = ya salió, `espera` = todavía no | foto con tres grupos separados; se enciende uno a la vez |
| comparacion | izq{titulo,texto,en,foto}, der{igual} | con texto corto queda vacía: usar foto |
| asistente (solo si la idea habla de un asistente de IA) | titulo, paso, pedido, en, tEscritoEn, respuestas[{texto,en}] | pedido hasta 110 letras, 1 a 3 respuestas |
| paquetes | titulo, paso, items[{nombre,trae[],precio,en}], trae{en}, vale{en}, nota | 3 columnas; palabras de 10 letras |
| suma | titulo, paso, lineas[{texto,valor,en}], total{texto,valor,en}, sello{texto,en}, nota | hasta 3 líneas y la suma exacta |
| lista | titulo, paso, items[{texto,en,estado si/no/punto}], fuente | hasta 4 |
| calendario | titulo, primerDia (0 = lunes), dias, marcas[{dia,en,texto}], fuente | comprobar el primer día del mes |
| publicaciones | titulo, paso, items[{texto,en,foto}] | exactamente 4 |
| metricas | titulo, items[{etiqueta,valor,ancho,en}], fuente | hasta 3 |
| cartel | titulo, paso, encabezado, lineas[4 {texto,en}], revisar{en}, nota; o src, colgar{en} | línea hasta 22 letras; con src se cuelga sobre una foto |
| contador | hasta, decimales, unidad, etiqueta, en, nota{texto,en}, fuente | cifra que sube desde cero; fuente obligatoria |
| ficha | titulo, paso, src, campos[5 {nombre,texto,en}], revisar{en}, nota | texto hasta 17 letras |
| cajas | titulo, antes{valor,etiqueta}, despues{valor,etiqueta,en}, quedan, fuente | 40 cajas en proporción: quedan = despues / antes por 40 |
| capas | titulo, paso, globo, abrir{en}, partes[4 {nombre,texto,en}], nota | zapato dibujado; siempre con aviso de ilustración |
| post_comentarios | foto, pie, comentarios[{usuario,texto,en}] | hasta 3; avisar que son de ejemplo |
| cierre | accion (la de la idea), texto, en, color (`acento` pinta el botón con color_acento); con comentar, `palabra` es lo que se escribe | texto hasta 45 letras |
En chat y chat_nota cada mensaje acepta `hora` y, en chat, `foto`. No repetir la misma secuencia de escenas de la pieza anterior. Si una idea necesita una escena que no existe, se agrega en src/Escenas.jsx sin cambiar colores, tipografías ni posiciones, y se anota en Ejecuciones para sumarla al motor.

## Identidad visual de Stickers hablando, fija
Colores: principal {{color_principal}}, acentos {{color_acento}}, {{color_acento_2}} y {{color_acento_3}}, oscuro {{color_oscuro}} y blanco. {{fuente_titulos}} en títulos, {{fuente_textos}} en textos. Stickers oficiales, sin caras nuevas ni cambios. Fondo de cuadrícula al abrir y cerrar, color oscuro en el desarrollo.
