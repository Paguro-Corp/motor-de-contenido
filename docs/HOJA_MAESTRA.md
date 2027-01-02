# Hoja maestra

Todas las marcas que usan el motor en un solo lugar. Es la primera fase de la plataforma central: una hoja, no una aplicación.

| Pestaña | Qué responde |
|---|---|
| **Proyectos** | Una fila por marca: responsable, proyecto de Claude, repositorio, documentos, hojas, carpeta, versión, estado, automatizaciones, paso, última actualización, errores y pendientes |
| **Conexiones** | Por marca y servicio: OK, Falta, Falla, No aplica o Sin revisar, con la fecha |
| **Pendientes** | Errores, tareas y decisiones, con quién las resuelve |
| **Historial** | Altas y cambios de versión |

## Empezar
```text
Usa la skill «administrar». Crea mi hoja maestra y suma esta marca.
```

## Cada semana
```text
Revisa todas mis marcas y dime primero lo que está fallando.
```

## Qué se llena solo y qué no
| Lo actualiza Claude al revisar | Lo escribes tú |
|---|---|
| Versión, paso, automatizaciones, conexiones, errores, fecha | Responsable, cliente, proyecto de Claude, documentos, pendientes |

«Estado de implementación» lo calcula Claude, salvo que pongas **En pausa**: eso se respeta.

## Estados
| Estado | Cuándo |
|---|---|
| En instalación | Le falta algún paso del 1 al 9 |
| Lista | Validada sin gastar. Puede idear |
| En uso | Produce o publica |
| Con problemas | Algo falla o se encendió sin terminar |
| Fuera del motor | Tiene su propio sistema. Se ve y no se toca |

## Límites
- No se actualiza sola: dice lo que había en la última revisión. Con más de 14 días, el resumen avisa.
- Si no coincide con la hoja de la marca, vale la de la marca.
- Claude no puede ver la lista de proyectos de Claude: ese enlace se pega a mano.
- No la compartas con un cliente: muestra a todos los demás.
