# Sumar un estilo nuevo

Un estilo es una carpeta. Entra sin cambiar el código del motor ni el agente de ideas, y queda disponible para cualquier marca.

Si solo le sirve a una marca por sus colores o su logo, no es un estilo: eso va en Variables e identidad.

## 1. Decidir si hace falta
Un estilo nuevo se justifica cuando hay ideas aprobadas que ninguno de los actuales cuenta bien. Producción lo dice: «ningún estilo llega a 5 de 10».

## 2. Crear la base
```text
Crea un estilo nuevo llamado «…» para el motor. Sigue docs/NUEVO_ESTILO.md.
```

`python3 herramientas/estilo.py nuevo clave "Nombre"` copia uno que ya funciona:

| Archivo | Qué es |
|---|---|
| `modulos/<clave>/modulo.json` | Su ficha |
| `modulos/<clave>/GUIA.md` | Cómo se traduce una idea a este estilo, y qué lo rompe |
| `src/<clave>/kit.jsx` | Los dibujos y movimientos propios |
| `src/<clave>/entrada.jsx` | El montaje: subtítulo, sonido, portada |
| `preparadas/EJEMPLO-<CLAVE>/` | Una pieza completa de ejemplo |

## 3. Llenar la ficha
| Campo | Qué va |
|---|---|
| `cuenta_bien`, `no_sirve` | Para qué ideas sí y para cuáles no. Con esto producción escoge |
| `personaje` | `obligatorio` u `opcional` |
| `pide` | `cifra` y `fuente`, si no funciona sin ellas |
| `fotos` | Cuántas puede usar por pieza. Cada una gasta |
| `version` | Empieza en 0.1. Sube con cada cambio |

Los colores, letras y logo salen de Variables. No los escribas en el estilo.

## 4. Comprobar, sin gastar
1. `estilo.py comprobar clave`. Revisa la ficha, la guía, el ejemplo y que el kit ya sea propio.
2. En un motor construido: `motor.py preparada EJEMPLO-<CLAVE> DEMO-0001`, `ensayo plan.json`, `fotogramas`.
3. **Mirar las imágenes.** Las pruebas no ven si se ve bien. Un video de este motor pasó las 16 medidas con el subtítulo tapando la fuente.
4. Ensayarlo con una marca sin personajes y con colores oscuros y claros.
5. `pruebas/correr.py --todo`.

## 5. Ofrecerlo a una marca
`estilo.py fila clave` da las filas para sus pestañas **Estilos** y **Laboratorio**. Entra como **Experimento**: se usa poco hasta que su muestra esté en 🟢. Después pasa a Habitual.

La marca lo recibe con la siguiente versión del motor: [VERSIONES.md](VERSIONES.md). Para quitarlo, **Pausado** en su hoja.

## Límites
- La orden `nuevo` crea estilos dibujados en 2D. Uno en 3D, como Vox, o uno con video o fotografía real necesita trabajo en el motor.
- Hacer el kit es diseño y programación. Claude ayuda, pero alguien con criterio visual debe decidir.
