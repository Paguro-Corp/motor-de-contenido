---
name: administrar
description: Administra varias marcas que usan el motor desde una hoja maestra, con su versión, estado, automatizaciones, conexiones, errores y pendientes. Úsala con «crea mi hoja maestra», «suma esta marca», «revisa todas mis marcas», «qué marcas están atrasadas», «qué está fallando» o «actualiza el motor de mis clientes».
---

# Administrar varias marcas

La hoja maestra resume. La hoja de cada marca es la verdad. Aquí no se idea, no se aprueba, no se produce y no se publica. El detalle está en `docs/HOJA_MAESTRA.md`.

## Reglas
- Solo escribes en la hoja maestra. Las hojas de las marcas se leen.
- Ninguna clave, contraseña ni token. Una conexión es su estado y su fecha.
- Una marca «Fuera del motor» tiene su propio sistema: se ve, no se revisa ni se toca.
- No mezcles marcas: una carpeta de trabajo por cada una.

## Crear la hoja
Sube `plantillas/Hoja_Maestra.xlsx` a Drive con conversión a Google Sheets. Va en una carpeta de quien administra, no en la de un cliente. No la compartas con clientes: muestra a todos.

## Cada orden
Lee antes Proyectos, Conexiones, Pendientes e Historial con `_save_result_to_file`.

| Piden | Qué haces |
|---|---|
| Sumar una marca | Ficha con sus enlaces y `maestra.py alta ficha.json RUTAS`. Responsable es obligatorio |
| Revisar una o todas | Por marca: guarda sus hojas en `CARPETA/hojas/`, baja su `instalacion.json`, anota `conexiones.json` con lo que compruebes hoy, y corre `maestra.py revisar "Marca" CARPETA RUTAS` |
| Cómo van | `maestra.py resumen RUTAS`. Responde primero errores, luego atrasadas, luego pendientes |
| Actualizar el motor | `docs/VERSIONES.md`, una marca a la vez, primero la menos activa. Después `maestra.py revisar` |
| Anotar un problema | Fila en Pendientes, con quién lo resuelve |

Escribe `escribir_en_este_orden` con update_values y relee. Si dice ALTO, explica y no escribas a mano.

Una conexión solo es «OK» si hoy respondió. Si no la probaste, «Sin revisar».
