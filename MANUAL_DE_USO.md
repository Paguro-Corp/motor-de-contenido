# Manual de usuario

Para quien aprueba. Se lee en 5 minutos.

## Tu trabajo: un color

Abre la **Base de ideas**, pestaña **Aprobar semana**, y pon el color de cada idea:

| Color | Qué pasa |
|---|---|
| 🟢 APROBADO | Se hace el video, se programa y se publica. Nadie te pregunta otra vez |
| 🟡 PENDIENTE | Nada. Espera tu decisión |
| 🔴 RECHAZADO | No se hace. Si ya estaba programado, se cancela |

Antes de poner 🟢 mira cuatro cosas: el **hook**, el **mensaje**, el **dato con su fuente** y **qué opina el evaluador**.

## Qué opina el evaluador

Otro agente lee cada idea sin saber quién la escribió y te dice qué haría:

| Dice | Qué significa | Tú |
|---|---|---|
| Hacerla | La publicaría mañana, y dice por qué | Si estás de acuerdo, 🟢 |
| Corregir antes | Hay algo bueno, y dice qué cambiar | Pide el cambio, o apruébala así si te gusta |
| Revisar con calma | Sus notas y su veredicto no coinciden | Decide tú: ahí tu criterio vale más |
| No hacerla | No llega a tu hoja de la semana | Nada |

Es una opinión, no una orden. **Cuando pongas 🔴, escribe por qué** en «Comentario del aprobador» de la pestaña Ideas: así aprende tu criterio. Dejar una idea en 🟡 no le dice nada.

¿Cambiaste de opinión? Cambia el color. Funciona hasta que empieza el envío a Instagram. Lo ya publicado se borra desde Instagram.

## Cómo va cada idea

La columna **Avance** cambia sola: en producción, control de calidad, listo y programado, publicado. El enlace del video aparece cuando está listo.

## Qué pasa y cuándo

| Cuándo | Qué | Tú |
|---|---|---|
| Cada mañana | Llegan ideas nuevas en 🟡 | Pones colores |
| Lunes | Se completan los próximos 14 días y llega el reporte | Lo lees |
| Cada hora, de día | Si hay algo en 🟢, se produce | Nada |
| A la hora de tu marca | Sale la publicación, a veces unos minutos después | Nada |
| Una vez por semana | | Anotas los números de Instagram en **Métricas**. Lo que no sepas, déjalo vacío |

## Hablar con Claude

Abre un chat en el proyecto de tu marca y escribe:

| Escribe | Y Claude |
|---|---|
| `Ideas` | Te muestra las mejores ideas disponibles |
| `Investiga regalos de fin de año` | Busca ideas de ese tema |
| `Produce IDEA-20270105-02` | Hace ese video ya, si está en 🟢 |
| `Reproduce DEMO-0007: la voz va muy rápido` | Lo corrige, sin pagar otra vez lo que sirve |
| `Ajusta: menos humor en los hooks` | Lo aplica desde la próxima corrida |
| `Mezcla` | Te dice cuánta actualidad y qué temas hay en las próximas fechas |
| `¿Sirve el evaluador?` | Compara lo que recomendó con lo que tú decidiste y con las notas del equipo |
| `Estado` | Te dice cómo va todo |
| `Créditos` | Te dice cuánto has gastado |

## Cambiar algo de la marca

Pestaña **Variables**, columna **Valor**.

- **Vale desde la próxima corrida:** tono, público, objetivo, CTA, colores, fuentes, hora, palabras prohibidas.
- **Pídeselo a Claude:** nombre, cuenta, quién aprueba, personajes, logo, zona horaria. Hay que volver a armar los archivos. Escribe: «Cambié el personaje 2 en Variables. Reconstruye y actualiza lo que haga falta».

No cambies el **prefijo**: numera todas tus piezas.

## Dirigir las ideas

| Quieres | Cambia |
|---|---|
| Más o menos noticias | **Parámetros**, Actualidad |
| Que venda más, o menos | **Parámetros**, Intención comercial, y las acciones activas en **CTA** |
| Que hable más sencillo | **Parámetros**, Complejidad del lenguaje |
| Que el evaluador entienda tu gusto | Comenta los 🔴 y llena **Evaluación humana** |
| Que entienda mejor a tu cliente | **Público**: escribe sus dolores y deseos con sus palabras |
| Que premie otra cosa al calificar | **Puntaje**. Los pesos de cada objetivo suman 100 |
| Que no toque un tema | **Variables**, Temas excluidos |

El puntaje sirve para comparar ideas: 80 o más es excelente, 65 buena, 50 regular. **No promete resultados.** Detalle en [docs/EDITORIAL.md](docs/EDITORIAL.md).

## El dinero

Pestaña **Presupuesto**.

- Los topes por video y por mes los pones tú. Claude no los sube.
- Un tope vacío significa «no producir».
- Para frenar el gasto: Producción en **Bloqueada**.

## Detener todo

En el **Calendario Editorial**, pestaña **Estado del proyecto**, pon «Publicación automática» en **APAGADA**. Sirve desde el celular. Además, si no quieres que haga más videos, pon Producción en **Bloqueada**.

## Problemas comunes

| Ves esto | Haz esto |
|---|---|
| Una idea en 🟢 no avanza en 2 horas | Escribe `Estado`. Suele ser un tope, producción bloqueada o el uso de tu plan de Claude |
| «Reautorizar» | El dato cambió o la idea no se puede contar igual. Lee la nota y decide |
| «Fallida» | No pasó el control de calidad en 2 intentos. Lee el motivo y escribe `Reproduce` |
| Se hizo el video y no salió | Mira «Último error» en el Calendario. Escribe `Estado` |
| Correo de que Instagram no responde | Hay que generar otro token: [docs/PUBLICADOR.md](docs/PUBLICADOR.md) |
| Claude dice **ALTO** | Es un freno de seguridad. Pídele que te explique por qué |

## Cuidados

- Quien pueda editar tus hojas puede aprobar y puede ver las claves del publicador. Compártelas solo **para ver o comentar**.
- Claude puede equivocarse. Mira los primeros videos completos, y siempre las cifras.
- No borres pestañas ni cambies encabezados.
