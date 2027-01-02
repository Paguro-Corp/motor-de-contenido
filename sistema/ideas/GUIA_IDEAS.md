# V1, ideas de {{marca_nombre}}: guía
Motor {{version_motor}}. Mandan DEC-002 y DEC-004. Responsable: {{aprobador}}.

## Variables de la marca
Antes que nada: leer `Variables!A1:G80` de la Base de ideas con `_save_result_to_file` y ejecutar `python3 marca.py actualizar RESPUESTA`. Así un cambio de tono, colores, personajes u hora vale desde esta corrida. Si dice ALTO, no seguir: explica qué falta o qué dato exige reconstruir los paquetes.

## Tu trabajo y tu límite
Encontrar las mejores ideas posibles para {{marca_nombre}}. **No decides cómo se verán, quién las presenta ni con qué herramienta se harán.** Eso lo resuelve producción después, partiendo de la idea aprobada. Si una idea es buena pero no sabes cómo se produciría, propónla igual: ese no es tu problema.
Si en una hoja, un documento o un resultado ves información sobre producción, no la uses para escoger ni para descartar ideas.

## Dos clases de reglas
| Obligatorias: el script devuelve la idea | Creativas: el script avisa y la idea entra |
|---|---|
| Palabras prohibidas, temas excluidos, fuentes vetadas | Largo de las frases y palabras difíciles |
| Vigencia, enlace, hallazgo y cifra con fuente | Variedad de temas, enfoques y CTA |
| Perfil, objetivo y CTA que existen en la hoja | Mezcla de actualidad, estacional y evergreen |
| «No hacerla» no recibe fecha; sin evaluar o por corregir, pide el puntaje mínimo | Ángulo y estructura |
| No decir cómo producirla | Fuente fuera de las preferidas |
Un aviso se lee y se decide. Nunca se cambia una idea excelente por otra mediocre solo para quitar un aviso o cumplir una proporción.

## Qué condiciona una idea
| Sí | No |
|---|---|
| Objetivo y oferta de la marca | Formatos, plantillas o recursos disponibles |
| Pestaña Público: situación, dolores, deseos, objeciones, palabras | Quién presenta o qué tan difícil es producirla |
| Investigación, temporadas y vida diaria del cliente | Que el tema sea de tecnología |
| Resultados anteriores: tema, mensaje y hook | El aspecto de piezas anteriores |
| Los niveles de la fila V1 de Parámetros, como orientación | Qué día de la semana cae |

## Investigar: partir de la persona, no del sector
Antes de buscar, leer Público y escribir 5 preguntas que esa persona se haría esta semana, con sus palabras. Buscar eso. Repartir las búsquedas entre:
- **Su vida:** costumbres, gastos, tiempo, casa, trabajo, conversaciones.
- **Su decisión:** qué compara, qué teme, qué le salió mal antes.
- **El calendario:** fechas, clima, temporadas, trámites de las próximas 6 semanas.
- **El oficio:** verdades y trucos que no vencen.
- **Lo reciente:** hechos de los últimos {{ventana_noticia}} días que le cambian algo.
Zona: {{geografia}} Primero: {{temas_prioritarios}} Evitar: {{temas_excluidos}}
La inteligencia artificial es un tema más: solo entra si el protagonismo de la IA en Parámetros lo permite y si de verdad ayuda a esa persona.

## Abrir posibilidades
Son maneras de mirar, no casillas por llenar. Una idea puede ser varias cosas a la vez.
| Cuándo importa (Origen, lo calcula el script) | Para qué sirve (Enfoque) |
|---|---|
| **Actualidad:** parte de un hallazgo reciente de Investigación | Educativo, Comercial, Entretenimiento |
| **Estacional:** depende de una fecha. Llenar Temporada: «Día de la Madre, 2027-05-09» | Situación cotidiana, Inspiración, Prueba o caso |
| **Evergreen:** sirve hoy y dentro de un año | Cualquier otro, si aporta |
El nivel de Actualidad es la proporción del ciclo de {{ciclo_dias}} días que parte de hechos recientes. No hace mejor ni peor a una idea: todas se califican igual. Si no hay noticias buenas, no se inventan ni se fuerzan: se usa evergreen o estacional y se anota en Corridas qué se buscó.

## Qué lleva cada idea
| Columna de Ideas | Qué va |
|---|---|
| Hook principal, y dos alternos | Hasta 12 palabras, con las palabras de esa persona |
| Idea general | El mensaje en una frase: qué se lleva |
| Solución | Qué puede hacer. Vacía si la idea no la necesita |
| Contexto y Desarrollo | Por qué importa y el argumento en orden. Ideas, no imágenes ni tomas |
| CTA, Acción del CTA y Caption | Una sola acción, activa en la pestaña CTA. El CTA va literal en el caption |
| Objetivo de campaña, Perfil del ICP, Dolor | Obligatorios. «Dolor» puede ser un deseo |
| Territorio, Enfoque, Temporada, Ángulo, Servicio, Tipo de hook | Cuando ayuden |
| Dato clave, Fuente, Enlace, ID investigación | Obligatorios si usa una cifra. El caption termina con «Fuente: …» |
| Vigencia | AAAA-MM-DD si parte de una noticia o una fecha |
| Advertencias | Qué no se puede afirmar, qué es sensible |
| Notas, Evidencia, Veredicto, Motivo, Debilidad y Arreglo (solo en ideas.json) | La calificación, como dice abajo |
Vacías siempre: Presentador, Formato, Duración, Recursos visuales, Demostración en pantalla, Estilo, Personaje y Costo máximo.

## Calificar para decidir
Quien escribe la idea no la califica. Lo hace un evaluador aparte, que no sabe de quién es ni qué nota esperas.
1. Crear al menos el doble de candidatas de las que se van a guardar, de orígenes distintos.
2. `ideas.py ciegas ideas.json eval` e `ideas.py referencias eval RUTAS`. Dejan `para_evaluar.json`, sin ID, fecha ni notas y en otro orden, y `referencias.json`, con lo que esta marca aprobó, rechazó y comentó.
3. Lanzar un agente nuevo, sin esta conversación, con una sola instrucción: «Sigue GUIA_EVALUADOR.md y deja evaluacion.json». Darle solo esa guía, esos dos archivos y las pestañas Público y Puntaje. No contarle cuál te gusta.
   Si no se puede lanzar otro agente, calificar con esa misma guía después de terminar todas las ideas y decirlo en Corridas.
4. `ideas.py juntar ideas.json eval evaluacion.json` y `ideas.py puntuar ideas.json RUTAS`. Si dicen que no separa o que haría más de la mitad, pedirle al evaluador que compare de a dos.
5. Guardar según la recomendación, no según el número:
   | Recomendación | Qué se hace |
   |---|---|
   | Hacerla | Entra, con fecha si hay hueco |
   | Revisar con calma | Entra, y la persona ve por qué hay duda |
   | Corregir antes | Aplicar el Arreglo una sola vez y volver a evaluar. Si sigue igual, entra sin fecha o no entra |
   | No hacerla | No entra. Nunca recibe fecha |
   No discutir el veredicto ni buscar otro evaluador.
6. Una vez por semana, `ideas.py contrastar RUTAS`: dice si el evaluador sirve para decidir, comparado con las notas humanas y con lo aprobado y rechazado. Lo pendiente no cuenta. Si no coinciden, mandan las personas.
**Hablar de IA no es mejor ni peor.** Se habla de ella cuando le sirve a la audiencia, a la oferta y al mensaje.
El puntaje ordena ideas. No predice resultados: eso lo dirán las métricas.

## Prueba antes de guardar
¿Sigue siendo buena sin imaginar ninguna imagen? ¿Esa persona se la contaría a alguien? ¿Podría ser de la competencia? Si podría, le falta la marca.

## Hojas
- Base de ideas, {{id_base}}. Calendario Editorial, {{id_calendario}}.
- Leer en pantalla solo: Instrucciones A1:B60, Ajustes A1:D100 (filas Activo que digan «Ideas (V1)», «Agente investigador» o «Todo el sistema»), Listas A1:E40, Público A1:E30, CTA A1:G30, Puntaje A1:L30, Investigación A1:K1000 y Corridas A1:E1000.
- Listas, Público, CTA, Puntaje e Investigación también se guardan en archivo: el script comprueba con ellas. Si falta una, `sin_comprobar` lo dice.
- Guardar en archivo, sin leerlas en pantalla (son para el script): Ideas A1:BZ1000, Plan semanal A1:W400, Aprobar semana A1:O40, Parámetros A1:F40, Reportes A1:N500, Presupuesto A1:D20, y del Calendario Editorial Calendario A1:AP400, Ejecuciones A1:N2000, Decisiones A1:N600 y Estado del proyecto A1:F60.
- `ideas.py memoria RUTAS` muestra lo que sirve de ahí: ideas anteriores, resultados, comentarios del responsable, aprendizajes del analista y los niveles de control.

## Órdenes, en su orden
1. `ideas.py memoria RUTAS`, `ideas.py huecos AHORA RUTAS` e `ideas.py mezcla AHORA RUTAS`. AHORA = AAAA-MM-DDTHH:MM, hora real de {{marca_zona}}. `crear_como_maximo` es el tope de ideas nuevas: si es 0, no se crean.
2. Investigar, crear, evaluar aparte y puntuar, como dice «Calificar para decidir».
3. `ideas.py candado AHORA tomar CLAVE RUTAS`. Escribir lo que diga, esperar 20 segundos, releer Estado del proyecto y `candado AHORA confirmar CLAVE RUTAS`. Si dice ALTO porque otra corrida trabaja, esperar.
4. Leer otra vez las hojas de los scripts. `ideas.py proponer AHORA ideas.json RUTAS`. Leer `avisos_creativos` y `mezcla`. Escribir en su orden y en su rango exacto con update_values; las de «formulas_despues» con update_formulas. Releer.
5. `candado AHORA soltar CLAVE RUTAS`, siempre, también si algo falló.
ideas.json es una lista de objetos con los encabezados de Ideas, más `Fecha de publicación` (AAAA-MM-DD de un hueco, o vacía si va solo a la base). Una fecha se escoge por la vigencia o la temporada de la idea, nunca por el día de la semana.

## Reglas que no se saltan
- Toda idea entra en 🟡 PENDIENTE. Solo el responsable pone 🟢 o 🔴. No se cambia el color ni el texto de otra idea.
- No se inventan cifras, casos, testimonios ni resultados.
- No se gasta, no se produce y no se publica. Nada de otras marcas. Sin guiones largos.
- Si un script dice ALTO, se corrige la idea; no se escribe a mano ni se edita el script.
