# Cómo se deciden las ideas

## Detener o avisar
**Detiene** lo que se puede comprobar y protege a la marca: palabras y temas prohibidos, vigencia, enlaces, cifras sin fuente, un CTA que no existe o no tiene enlace, un puntaje por debajo del mínimo.

**Avisa** sobre lo creativo: variedad, mezcla, largo de las frases, palabras difíciles. La idea entra igual. Una idea excelente no se cambia por cumplir una proporción.

## Tres preguntas distintas
| Pregunta | Respuestas | Quién la responde |
|---|---|---|
| ¿Cuándo importa? | Actualidad, Estacional, Evergreen | El código, con la fecha del hallazgo |
| ¿Para qué sirve? | Educativo, Comercial, Entretenimiento, Situación cotidiana, Inspiración, Prueba o caso, u otra | El agente. Puede ser más de una |
| ¿Qué le pedimos? | Seguir, guardar, escribir, comprar… | La idea, según las acciones activas en CTA |

## Actualidad
El nivel es la proporción del ciclo que parte de hechos recientes: nivel 3 en 14 días son unas 4 ideas. Nivel 1 es ninguna.

Reciente es lo que tiene hasta `ventana_noticia` días. Un dato viejo no pasa por noticia aunque el agente lo diga. Si no hay noticias buenas, el sistema lo informa y usa otra clase de idea. **Una evergreen se califica igual que una noticia.**

## Público
Una columna por perfil. Lo más valioso son los **dolores, deseos y objeciones con sus palabras**. El investigador parte de ahí, no del sector de la marca.

## Puntaje
Ocho criterios de 0 a 10 y cinco objetivos con pesos propios.

| Para | Pesa más |
|---|---|
| Reconocimiento | Curiosidad, identificación, originalidad |
| Comunidad | Curiosidad, identificación |
| Educación | Relevancia |
| Consideración | Investigación |
| Ventas | Identificación, coherencia con el objetivo |

Para que el puntaje sirva:
- Un 5 es lo normal. Cada nivel está descrito en la hoja.
- Un 8 o más exige copiar la frase de la idea que lo demuestra. Sin ella cuenta como 7.
- El total lo calcula el código. Nadie lo escribe a mano.
- Si casi todas sacan lo mismo, la evaluación se devuelve.

## El evaluador
**Quien escribe no califica.** Un agente aparte recibe las ideas a ciegas: sin autor, sin notas y en otro orden. Recibe también ejemplos de lo que la marca aprobó, rechazó y comentó.

Primero dice si la haría, la corregiría o la descartaría. Después pone las notas. El sistema une las dos cosas:

| Recomendación | Cuándo | Fecha |
|---|---|---|
| Hacerla | La haría, y dice por qué | Sí |
| Revisar con calma | El veredicto y las notas se contradicen, o no está seguro | Sí, y lo ve la persona |
| Corregir antes | Tiene arreglo, y dice cuál | Solo si llega al puntaje mínimo |
| No hacerla | No le importa a esta persona | No |

El veredicto pesa más que el número. Si haría más de la mitad, la evaluación se devuelve: así no ayuda a escoger.

**Hablar de inteligencia artificial no suma ni resta.** Se habla de ella cuando le sirve a la audiencia, a la oferta y al mensaje.

## Evaluación humana
En esa pestaña, cualquiera del equipo pone una nota de 0 a 10 **sin mirar el puntaje**. `ideas.py contrastar` dice si el evaluador sirve para decidir: compara su orden con las notas humanas, y su recomendación con lo aprobado y lo rechazado. **Lo pendiente no cuenta:** esperar no es rechazar. Con menos de 20 notas es una pista. Si no coinciden, se ajustan los criterios, no las notas de las personas.

**Su límite:** el evaluador también es Claude. Ayuda a comparar; no predice ventas ni alcance. Eso lo dicen las personas y las métricas.

## Parámetros
| Parámetro | Efecto | Lo comprueba el código |
|---|---|---|
| Creatividad | Cuánto se explora | No, orienta |
| Percepción del ICP | Cuánto se le habla al cliente ideal | No, orienta |
| Diversidad audiovisual | Alternar estilos y personajes | Sí, al repartir |
| Intención comercial | Qué acciones de CTA se permiten | Sí |
| Actualidad | Proporción reciente del ciclo | Sí, informa |
| Complejidad del lenguaje | Largo de frases | Sí, avisa |
| Profundidad educativa | Llamar la atención o enseñar | No, orienta |
| Protagonismo de la IA | Con 1, no se menciona | Sí: detiene con 1, avisa con más |
