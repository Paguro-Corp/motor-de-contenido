# Sumar una marca nueva

Para quien ya instaló una y va a montar la siguiente. El motor es el mismo: **solo cambia el contexto**.

## Qué se comparte y qué no
| Igual para todas | Propio de cada marca |
|---|---|
| Este repositorio, el plugin, las plantillas | Proyecto de Claude, hojas, carpeta de Drive, tareas, identidad, presupuesto, cuenta de Instagram, Supabase |

## Antes de la entrevista, pide esto
1. Qué vende y a quién, en dos frases.
2. Tres cosas que dicen sus clientes antes de comprar, **con sus palabras**. Es lo que más mejora las ideas.
3. Qué nunca debe decir o prometer.
4. Logo, colores y letras. Personajes, si usa.
5. Qué le puede pedir hoy a la gente, y a qué enlace llega.
6. Nombre y apellido de quien aprueba.

## Escoger el punto de partida
| Punto | Para | Objetivo principal |
|---|---|---|
| Dar a conocer | Casi nadie conoce la marca | Reconocimiento |
| Enseñar | Gana confianza explicando su oficio | Guardados |
| Hacer comunidad | Una causa, un club, gente fiel | Conversaciones |
| Vender | Ya la conocen y necesita pedidos | Ventas |

Llena los parámetros y las acciones. Todo se puede cambiar después en la hoja.

## Montarla
Crea **otro proyecto de Claude** y sigue [INSTALAR_CON_CLAUDE.md](../INSTALAR_CON_CLAUDE.md). Los pasos 1 a 9 no gastan.

```text
Usa la skill «instalar». Es una marca nueva, no toques las que ya existen.
```

## El contexto en un archivo
Claude escribe un `contexto.json` y una orden lo valida y llena las dos hojas:

`python3 herramientas/instalacion.py llenar contexto.json CARPETA`

Hay cuatro ejemplos inventados en `pruebas/marcas/`:

| Ejemplo | Qué enseña |
|---|---|
| `floristeria.json` | Comercio de barrio, sin personajes, vende por chat |
| `clinica.json` | Lo que no se puede prometer: palabras y temas prohibidos |
| `software.json` | Una marca que sí habla de inteligencia artificial |
| `fundacion.json` | Una causa, con un personaje y sin ventas |

## Casos que piden cuidado
- **Salud, leyes, finanzas:** llena `prohibido`, `palabras_prohibidas` y `fuentes_autorizadas` con alguien del oficio. El sistema detiene palabras, no entiende de medicina ni de leyes.
- **Marca que vive de mostrar su producto:** ningún estilo actual muestra producto real. Instala y usa las ideas; el estilo se suma aparte: [NUEVO_ESTILO.md](NUEVO_ESTILO.md).
- **Otro idioma:** es experimental. Las acciones y varias reglas están pensadas en español.

## Después
Súmala a la [hoja maestra](HOJA_MAESTRA.md): «Suma esta marca».
