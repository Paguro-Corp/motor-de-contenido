# Identidad

Una carpeta con esta forma. El ejemplo completo está en `marca/identidad.ejemplo/`.

```text
01_Identidad/
├── logo.png          para fondos claros
├── logo_dark.png     para fondos oscuros
├── stickers/         luz_neutral.png, luz_feliz.png, teo_neutral.png ...
├── fotos/            opcional, .jpg propias para reutilizar
└── musica.mp3        opcional, base instrumental propia o con licencia. Sin ella, el motor compone una
```

## Personajes
- Archivo: nombre del personaje, guion bajo, gesto. Minúsculas, sin tildes ni espacios: «Don Carlos» es `don_carlos_feliz.png`.
- Gestos: `neutral`, `feliz`, `riendo`, `guino`, `sorpresa`, `duda`, `triste`. **`neutral` es obligatorio.** Si falta otro, el sistema no lo usa bien: haz los siete.
- PNG o WebP con fondo transparente, de los hombros hacia arriba, mirando al frente, con el mismo tamaño y encuadre en todos.

Para crearlos con Claude y Magnific, pide primero el `neutral`, apruébalo, y de ese saca los demás. Así es siempre la misma cara.

## Voces
En ElevenLabs, escoge una voz por personaje y copia su **voice_id** en Variables. Prueba cada una con una frase tuya. No uses la voz ni la cara de una persona real sin su permiso por escrito.

## Colores
Revisa que el texto blanco se lea sobre el color principal y los acentos. Claude lo comprueba en el ensayo.
