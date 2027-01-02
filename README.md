# Motor de contenido con Claude

Un sistema que investiga, propone ideas, hace videos verticales y los publica en Instagram, para **cualquier marca**. Tú apruebas con un color. Claude hace el resto.

```mermaid
flowchart LR
  V[Variables<br>de tu marca] --> A
  A[Claude investiga<br>y propone ideas] --> B{Tú pones<br>el color}
  B -- 🟢 --> C[Claude hace<br>el video]
  B -- 🔴 --> X[No se hace]
  B -- 🟡 --> E[Espera]
  C --> D[Calendario] --> P[Instagram]
  P --> R[Resultados] --> A
```

## Empieza aquí

1. Descarga este repositorio: botón **Code**, **Download ZIP**.
2. Abre [INSTALAR_CON_CLAUDE.md](INSTALAR_CON_CLAUDE.md). Trae los mensajes exactos para pegar en el chat.
3. Cuando esté funcionando, usa el [Manual de uso](MANUAL_DE_USO.md).
4. ¿Otra marca? [Sumar una marca](docs/NUEVA_MARCA.md). ¿Varias? [Hoja maestra](docs/HOJA_MAESTRA.md).

No tienes que programar. Sí tienes que crear unas cuentas, pegar unas claves y aprobar.

## Qué trae

| Archivo o carpeta | Para qué |
|---|---|
| [INSTALAR_CON_CLAUDE.md](INSTALAR_CON_CLAUDE.md) | Manual de instalación, 10 pasos. Los 9 primeros no gastan |
| [MANUAL_DE_USO.md](MANUAL_DE_USO.md) | El día a día, para quien aprueba |
| [SYSTEM_PROMPT.md](SYSTEM_PROMPT.md) | Las instrucciones que recibe Claude. El instalador las llena con tu marca y tú las pegas en tu proyecto |
| `dist/motor-de-contenido.plugin` | Las 6 skills y todo lo de abajo, listo para subir a Claude |
| `skills/` | instalar, orquestador, ideas, produccion, calendario, administrar |
| `plantillas/` | Las 2 hojas de cada marca y la hoja maestra para administrar varias |
| `marca/` | **Marca Demo**, una marca inventada de referencia: variables, personajes y logo. No la borres: copia su forma para la tuya y úsala para ensayar |
| `sistema/` | El motor: ideas, video, calendario |
| `tareas/` | El texto de las 4 tareas automáticas |
| `publicador/`, `disparador/` | Los programas de Google que publican y avisan |
| `herramientas/`, `pruebas/` | Arman los archivos de tu marca y comprueban que todo funciona |
| [docs/](docs) | Guías: [marcas nuevas](docs/NUEVA_MARCA.md), [estilos nuevos](docs/NUEVO_ESTILO.md), [versiones](docs/VERSIONES.md), [hoja maestra](docs/HOJA_MAESTRA.md), [limitaciones](docs/LIMITACIONES.md), variables, cuentas y costos, identidad, publicador y arquitectura |

## Qué necesitas

**Para tener ideas:** un plan de Claude con tareas programadas y conectores, Google Drive y Sheets. **Para producir:** además, ElevenLabs y Magnific. **Para publicar:** Supabase y Meta. Detalle y costos en [docs/CONEXIONES.md](docs/CONEXIONES.md).

## Qué decide y qué no

- **La idea manda.** Un agente piensa qué decir sin saber cómo se verá. Otro le busca la forma cuando ya la aprobaste.
- **Quien escribe no califica.** Un evaluador aparte lee las ideas a ciegas y dice cuál haría, cuál corregir y por qué. Decides tú.
- **Lo obligatorio detiene; lo creativo avisa.** Una idea vencida no pasa. Una idea distinta, sí.
- **Cada marca pone sus reglas:** público, acciones, pesos, objetivos, estilos y personajes, o ninguno.

Novedades de la 1.1: [CAMBIOS.md](CAMBIOS.md).

## Qué no hace todavía

- Publica solo en Instagram, y solo Imagen y Reel. En `redes` puedes anotar otras, pero no se envían.
- Las métricas de Instagram se anotan a mano en la pestaña Métricas.
- No incluye guías interactivas, ManyChat ni un panel web.
- Está probado en español. Otro idioma es experimental.
- Trae tres estilos animados. Una marca que necesite fotografía o espacios reales debe sumar el suyo: [docs/NUEVO_ESTILO.md](docs/NUEVO_ESTILO.md).

Lo probado y lo que falta probar: [docs/LIMITACIONES.md](docs/LIMITACIONES.md).

## Licencias

Antes de usarlo en una empresa, lee [LICENCIAS.md](LICENCIAS.md). **Remotion**, el programa que arma los videos, es gratis para personas y empresas de hasta 3 personas. Con 4 o más hay que pagar su licencia.
