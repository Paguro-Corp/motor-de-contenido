# Disparador (opcional)

Sin él, la producción mira la hoja cada hora. Con él, empieza uno o dos minutos después de que cambias un color.

1. **ID de la tarea.** Pide a Claude: «Reconstruye con el ID de la tarea Producción y dame el Disparador».
2. **Clave.** En [claude.ai/code/routines](https://claude.ai/code/routines) abre «Producción» de tu marca, edítala, agrega un disparador de tipo **API** y genera el token. Se ve una sola vez.
3. **Código.** Base de ideas, **Extensiones, Apps Script**. Pega `Disparador.gs` y `appsscript.json` de `entregas/<marca>/disparador/`.
4. **Guardar la clave.** Propiedades de la secuencia de comandos: `TOKEN_TAREA`.
5. **Encender.** Ejecuta `instalar`. Debe decir «DISPARADOR INSTALADO».

Para apagarlo: Apps Script, **Activadores**, borra los dos. La revisión de cada hora sigue.
