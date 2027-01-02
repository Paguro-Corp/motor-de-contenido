# Idea, formato, estilo e identidad

| | Qué responde | Ejemplo | Dónde vive |
|---|---|---|---|
| **Idea** | Qué decimos | «Confirma tres datos antes de enviar» | Ideas |
| **Formato** | En qué envase | Reel, imagen, carrusel | `FORMATOS` en `registrar.py` |
| **Estilo audiovisual** | Cómo se cuenta | Stickers, Kurzgesagt, Vox | `modulos/` y pestaña Estilos |
| **Identidad visual** | De quién es | Colores, letras, logo, personajes | Variables y `01_Identidad` |

La idea escoge el formato y el estilo. Nunca al revés.

## Qué hay hoy
| | Se produce | Se publica |
|---|---|---|
| Reel | Sí | Sí |
| Imagen | No, se hace aparte | Sí |
| Carrusel, historia | No | No |

| Estilo | Cuenta bien | No sirve para |
|---|---|---|
| Stickers hablando | Una situación, una duda, un paso a paso | Marcas sin personajes |
| Kurzgesagt | Un mecanismo, una causa y su efecto | Lo que solo convence con una foto real |
| Vox | Una cifra con fuente, un contexto documental | Ideas sin cifra |

**Ninguno muestra producto real, espacios reales ni personas.** Una marca que dependa de eso no debe adaptarse a ellos: pausa los estilos y suma el suyo.

Vox trae letras de periódico. Con `"letras":"marca"` en el plan usa la fuente de títulos de la marca. Con un acento oscuro, el resaltado se aclara solo para que el titular se lea.

## Sumar un estilo
El paso a paso, con su plantilla y su comprobación, está en [NUEVO_ESTILO.md](NUEVO_ESTILO.md). En resumen:
1. Carpeta en `sistema/produccion/modulos/<clave>/` con `modulo.json` y `GUIA.md`.
2. En `modulo.json`: `familia` («escenas», «pieza» o «cuadros3d»), `personaje` (obligatorio u opcional), `cuenta_bien`, `no_sirve`, `pide` (cifra, fuente) y `fotos` (máximo por pieza).
3. Una muestra con `motor.py ensayo`, su fila en Laboratorio y tu 🟢.
4. Fila en Estilos como Experimento. El agente de ideas no se toca.

## Sumar un formato
Necesita cuatro cosas: cómo se produce, sus controles de calidad, cómo viaja en el Calendario y cómo lo envía el publicador. El carrusel, por ejemplo, exige que el Calendario guarde varios archivos por fila y que la huella de aprobación los cubra todos.

## Sumar un canal
El Calendario ya conoce otras redes, pero están fuera de alcance. Falta su conexión, sus requisitos de archivo y sus pruebas.
