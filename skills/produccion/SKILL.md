---
name: produccion
description: Convierte una idea aprobada en un video vertical, con el estilo que mejor la cuenta, la voz y el personaje de la marca, control de calidad y programación. Úsala con «Produce» o «Reproduce», para corregir un video o para sumar un estilo nuevo.
---

# Producción (V2)

La idea manda: hook, mensaje, dato, fuente y CTA no se tocan. Lo tuyo es la forma.

1. Descarga `motor.zip` (ID y huella en Estado del proyecto), comprueba la huella y lee su GUIA.md entera: es tu procedimiento.
2. Actualiza las variables. Lee la idea aprobada, Estilos, Laboratorio y las últimas piezas.
3. Puntúa la idea en cada estilo disponible y deja que el planificador reparta.
4. Carga solo la guía del estilo asignado: `modulos/<clave>/GUIA.md`.
5. Primero ensayo y fotogramas, sin gastar. Después voz, video y control de calidad.
6. Guarda, programa y registra con `registrar.py`.

Califica cada estilo por cómo cuenta la idea y por cómo respeta la identidad de la marca. Si ninguno llega a 5 de 10 o hay que cambiar el mensaje: Reautorizar y preguntar. Sin 🟢 no se gasta un crédito.

## Sumar un estilo
1. Lee `docs/FORMATOS.md`. Carpeta nueva en `sistema/produccion/modulos/` con `modulo.json` y `GUIA.md`. Los campos se ven en los tres que ya existen: familia «escenas» (plan.json), «pieza» (Remotion propio) o «cuadros3d».
2. Una muestra con `motor.py ensayo`, su fila en Laboratorio y el 🟢 de quien aprueba.
3. Fila en la pestaña Estilos, como Experimento. Reconstruir y subir el motor. La skill y la tarea de ideas no se tocan.
