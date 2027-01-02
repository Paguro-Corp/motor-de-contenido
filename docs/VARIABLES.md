# Variables

Todo lo que distingue una marca de otra está en la pestaña **Variables** de su Base de ideas. El motor no trae datos de ninguna marca.

**Cómo viaja un dato:** hoja, `marca.py actualizar`, `marca.json`, y de ahí a los textos, colores, voces y reglas. Cada corrida lo lee de nuevo.

| Grupo | Claves | Consejo |
|---|---|---|
| Marca | `marca_nombre`, `marca_prefijo`, `marca_descripcion`, `marca_oferta`, `marca_web`, `marca_zona`, `idioma` | Prefijo: 2 a 5 mayúsculas. No se cambia |
| Público | `icp_1`, `icp_2`, `icp_3`, `icp_excluido` | Una frase por perfil. El detalle va en la pestaña Público. No limites por edad si no cambia el mensaje |
| Editorial | `ciclo_dias`, `ventana_noticia`, `puntaje_minimo`, `reserva_max`, `geografia`, `temas_prioritarios`, `temas_excluidos`, `fuentes_autorizadas`, `fuentes_vetadas` | Con valor por defecto. Explicadas en [EDITORIAL.md](EDITORIAL.md) |
| Estrategia | `objetivo`, `campana`, `investigacion_temas`, `cta`, `ideas_cantidad` | Un solo objetivo por etapa |
| Voz | `tono`, `prohibido`, `palabras_prohibidas` | Las palabras prohibidas frenan el video si aparecen |
| Visual | `color_*` (5), `fuente_titulos`, `fuente_textos`, `visual_imagenes`, `visual_referencias`, `duracion_min`, `duracion_max`, `identidad_carpeta` | Colores como `#1A2B3C`. Fuentes que existan en fontsource.org |
| Personajes | `personaje_1`, `personaje_2`, `personaje_cliente` y su `_voz` | Opcionales. Sin personajes, llena `voz_narrador`. La voz es el voice_id de ElevenLabs. El cliente pone la duda, no la solución |
| Redes | `redes`, `red_cuenta`, `red_hora`, `ig_id`, `meta_app_id`, `imagen_prueba` | Hora en 24 h. Hoy solo se envía a Instagram |
| Control | `aprobador` | Nombre y apellido de quien pone 🟢 |
| Conexiones | `id_base`, `id_calendario`, `id_carpeta_principal`, `id_carpeta_produccion`, `id_carpeta_publicaciones` | El código largo del enlace de Drive |

En la hoja, la columna **Obligatoria** dice cuándo hace falta cada una: «Sí» para tener ideas, «Para producir» o «Para publicar».

## Qué obliga a reconstruir
| Cambio | Qué hay que hacer |
|---|---|
| Editorial, duración, idioma, tono, público, objetivo, CTA, colores, fuentes, hora, palabras prohibidas | Nada |
| `marca_nombre`, `marca_prefijo`, `aprobador`, `red_cuenta`, `id_base`, `id_calendario` | Reconstruir. El sistema se detiene hasta que se haga: así nadie cambia la cuenta o al aprobador con solo editar una celda |
| Personajes, logo, zona horaria, `ig_id`, `meta_app_id`, `imagen_prueba` | Reconstruir los paquetes o el publicador |

## Dos ejemplos
| Clave | Tienda de escritorios | Panadería |
|---|---|---|
| `icp_1` | Personas que trabajan desde casa y terminan el día con dolor de espalda | Familias del barrio que compran pan antes de las 8 |
| `marca_oferta` | Escritorios, sillas y accesorios para la casa | Pan fresco, desayunos y tortas por encargo |
| `tono` | Claro y moderno | Cálido, de vecino |
| `investigacion_temas` | Trabajo remoto, ergonomía, fechas de descuento | Recetas, fechas familiares, precio de la harina |

Nunca pongas claves ni tokens aquí. Si el sistema ve una, se detiene.
