# Versiones: un motor central, muchas marcas

El motor es uno solo: este repositorio. Cada marca tiene una **versión instalada** de él y sus propios datos. Los datos nunca viven aquí.

| Vive en el motor central | Vive en cada marca |
|---|---|
| Código, guías, skills, plantillas, estilos, system prompt con llaves | Variables, público, ideas, calendario, historial, identidad, presupuesto, claves |
| Cambia para todas | Nunca se sobrescribe |

## Cómo se numera
`VERSION` dice la versión central.

| Número | Qué cambió | Qué pide |
|---|---|---|
| 1.1.**1** | Un arreglo | Cambiar paquetes |
| 1.**2**.0 | Algo nuevo que se suma | Agregar pestañas, filas o columnas, y cambiar paquetes |
| **2**.0.0 | Algo que rompe lo anterior | Copia, aprobación y prueba aparte |
| 1.1.0-**rc.2** | Candidata: todavía en prueba | No usar en una marca activa |

`main` es la estable. Cada versión nueva se prueba en su rama y se fusiona cuando la aprueba el responsable. Cada estable queda en una rama `version-X.Y`.

## Saber qué tiene cada marca
- En su Calendario: **Estado del proyecto**, fila «Versión instalada».
- En su carpeta `04_Paquetes`: `instalacion.json`, con cada versión que ha tenido, la fecha, los estilos y los paquetes.

```text
Muéstrame la versión de todas mis marcas con herramientas/versiones.py flota
```

## Cómo se actualiza cada cosa
| Parte | Cómo llega a la marca | Cómo se vuelve atrás |
|---|---|---|
| Motor de ideas y de video | Dos paquetes nuevos en Drive y su huella en las tareas | Poner los ID y huellas anteriores |
| Hojas | Solo se suma, con `versiones.py plan` | No hace falta: lo nuevo no estorba |
| Skills | Subir el plugin nuevo. Es uno para todas las marcas | Subir el plugin anterior |
| System prompt | Pegar el `instrucciones_del_proyecto.md` nuevo | Pegar el anterior, guardado con su versión |
| Estilos | Van dentro del paquete de video, con versión propia. Uno nuevo entra como Experimento | Pausarlo en la pestaña Estilos |
| Variables nuevas | Entran con valor por defecto | Se ignoran |
| Publicador | No se toca, salvo que la versión lo diga. Pide a la persona | Versión anterior en Apps Script |

## Actualizar una marca

```text
Actualiza esta marca a la última versión siguiendo docs/VERSIONES.md.
Muéstrame el plan antes de escribir y no toques mis datos.
```

1. **Esperar** a que no haya piezas produciéndose. Tomar el candado.
2. **Copiar** las dos hojas en Drive, con la fecha en el nombre.
3. **Leer** todas las pestañas a archivos y pedir el plan: `versiones.py plan VERSION_INSTALADA RUTAS`. Lo ensaya en memoria. Si algún dato cambiaría, se detiene.
4. **Mostrar** el plan y esperar el sí. Escribir en su orden.
5. **Comprobar** contra la copia: `versiones.py comprobar ANTES DESPUES`. Debe decir «Ningún dato cambió». La fila «Versión instalada» y los nombres que avisó el plan son los únicos cambios esperados.
6. **Construir** con `construir.py`, subir los paquetes con la versión en el nombre, sin borrar los anteriores, y cambiar las tareas.
7. **Anotar**: `versiones.py anotar instalacion.json ENTREGA ID_IDEAS ID_PRODUCCION`.
8. **Probar** con una idea TEST. Soltar el candado.

Lo escrito en `formulas_despues` va con update_formulas.

Una marca a la vez. Primero la de prueba, luego la menos activa, al final la que publica a diario.

## Si algo sale mal
**Una actualización nunca es un camino sin regreso.** Lo nuevo se suma, así que la versión anterior sigue leyendo las hojas.

| Qué pasa | Qué haces |
|---|---|
| El plan dice ALTO | No escribas nada. Corrige lo que señala y pídelo otra vez |
| `comprobar` muestra un dato cambiado | Cópialo de la hoja de respaldo, celda por celda. No reemplaces la hoja entera: perderías lo que entró después |
| Las ideas o el video fallan después | Vuelve los paquetes a los anteriores, como dice abajo |
| Se borró o dañó una hoja | En Google Sheets: **Archivo, Historial de versiones**. O usa la copia del paso 2, y cambia su ID en Variables y reconstruye |

Mientras lo resuelves: Producción en **Bloqueada** y Publicación automática en **APAGADA**.

## Volver a una anterior

```text
Vuelve esta marca a la versión anterior siguiendo docs/VERSIONES.md.
```

`versiones.py volver instalacion.json 1.0.0` dice qué paquetes poner en las tareas. Las hojas se quedan como están: sus datos, calendario e historial no se tocan. Si alguien pegó un system prompt nuevo, se pega el anterior.

## Crear una versión nueva
1. Rama propia. Cambiar `VERSION` y `.claude-plugin/plugin.json`.
2. Si las hojas cambian: `migraciones/X.Y.Z.json`. Solo agrega o cambia un nombre. Nunca borra, mueve ni pisa.
3. `pruebas/correr.py --todo` y `pruebas/regresion_1_0.sh`.
4. `CAMBIOS.md`, `empaquetar.py` y aprobación para fusionar.

**Regla para no terminar con decenas de sistemas:** ninguna marca cambia el código. Lo que una necesita se vuelve una variable, un estilo o un módulo del motor central, y queda disponible para todas.
