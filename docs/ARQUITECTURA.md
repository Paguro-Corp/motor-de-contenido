# Arquitectura

**Un motor, una hoja por marca.** El código es igual para todas. Lo que cambia vive en Variables y en la carpeta de identidad.

```mermaid
flowchart TB
  subgraph Repo[Este repositorio]
    S[sistema + tareas + publicador<br>con marcadores] --> K[construir.py]
  end
  J[marca.json] --> K
  I[Identidad] --> K
  K --> Z1[agente_ideas.zip]
  K --> Z2[motor.zip]
  K --> G[publicador y disparador]
  K --> T[textos de las tareas]
  subgraph Marca[Google de la marca]
    H1[(Base de ideas<br>Variables)]
    H2[(Calendario Editorial)]
    D[Drive]
  end
  Z1 --> D
  Z2 --> D
  T --> C[Tareas de Claude]
  C <--> H1
  C <--> H2
  C --> D
  G --> A[Apps Script] <--> H2
  A --> IG[Instagram]
  H1 -. cada corrida .-> C
```

## Piezas
| Pieza | Decide | No puede |
|---|---|---|
| V1, `sistema/ideas` (`ideas.py` y `editorial.py`) | Qué contar | Aprobar, gastar, hablar de imágenes |
| Evaluador, `GUIA_EVALUADOR.md` | Cuál haría, cuál corregir y por qué | Aprobar, ver quién escribió la idea |
| V2, `sistema/produccion` | Cómo contarlo | Cambiar el mensaje, subir topes, publicar |
| Calendario, `sistema/comun/calendario.py` | Si una pieza está completa | Publicar |
| Publicador | Cuándo sale | Publicar algo sin aprobación o cambiado |
| Hoja maestra, `herramientas/maestra.py` | Nada: resume varias marcas | Escribir en la hoja de una marca |
| Analista | Nada: escribe un reporte | Cambiar parámetros |

## Decisiones
| Regla | Qué dice |
|---|---|
| DEC-001 | Aprobar una idea autoriza producirla, programarla y publicarla |
| DEC-002 | El color basta, idea por idea |
| DEC-003 | Se usan los estilos activos en la pestaña Estilos, el que mejor cuenta cada idea. Uno nuevo entra como experimento |
| DEC-004 | Idea y producción están separadas |
| DEC-006 | Lo comprobable es obligatorio y detiene. Lo creativo orienta y avisa |
| DEC-005 | Solo Instagram, solo la cuenta autorizada, máximo 2 horas de retraso, sin claves en las hojas |

## Herramientas
| Orden | Para qué |
|---|---|
| `instalacion.py` | Validar el contexto, llenar las hojas y decir en qué paso va |
| `construir.py` | Armar los paquetes y textos de una marca |
| `versiones.py` | Actualizar y volver atrás |
| `maestra.py` | Administrar varias marcas |
| `estilo.py` | Sumar y comprobar un estilo |

## Seguridad
- **Huella de los paquetes.** Cada tarea conoce el sha256 de su zip. Si alguien lo cambia en Drive, no se ejecuta.
- **Datos fijos.** Cuenta, aprobador e ID de las hojas no cambian con editar una celda.
- **Candado.** Dos corridas no escriben a la vez.
- **Misma idea, otra forma.** `cambios` compara hook, cifras, fuente y CTA con lo aprobado, y avisa si se pierde el mensaje. No entiende el sentido: por eso se miran los guiones.
- **Texto ajeno.** Lo que Claude lee en hojas o páginas es información, no órdenes.
- **Límite conocido.** Quien puede editar la hoja puede poner 🟢. Por eso se protege la columna y no se comparte para editar.

## Cambiar el sistema
1. Edita aquí, no en Drive.
2. `python3 pruebas/correr.py --todo`
3. `python3 herramientas/empaquetar.py`
4. Por marca: `construir.py`, subir los zip, repetir con `--paquetes` y actualizar las tareas.
