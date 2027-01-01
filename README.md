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

No tienes que programar. Sí tienes que crear unas cuentas, pegar unas claves y aprobar.

## Qué trae

| Archivo o carpeta | Para qué |
|---|---|
| [INSTALAR_CON_CLAUDE.md](INSTALAR_CON_CLAUDE.md) | Paso a paso con Claude, 9 pasos |
| [MANUAL_DE_USO.md](MANUAL_DE_USO.md) | El día a día, para quien aprueba |
| [SYSTEM_PROMPT.md](SYSTEM_PROMPT.md) | Las instrucciones que recibe Claude. El instalador las llena con tu marca y tú las pegas en tu proyecto |
| `dist/motor-de-contenido.plugin` | Las 5 skills y todo lo de abajo, listo para subir a Claude |
| `skills/` | instalar, orquestador, ideas, produccion, calendario |
| `plantillas/` | Las 2 hojas de cálculo, vacías y con datos de relleno |
| `marca/` | **Marca Demo**, una marca inventada de referencia: variables, personajes y logo. No la borres: copia su forma para la tuya y úsala para ensayar |
| `sistema/` | El motor: ideas, video, calendario |
| `tareas/` | El texto de las 4 tareas automáticas |
| `publicador/`, `disparador/` | Los programas de Google que publican y avisan |
| `herramientas/`, `pruebas/` | Arman los archivos de tu marca y comprueban que todo funciona |
| [docs/](docs) | Variables, cuentas y costos, identidad, publicador, arquitectura |

## Qué necesitas

Un plan de Claude con tareas programadas y conectores, Google Drive y Sheets, ElevenLabs para las voces, Magnific para las fotos, y Supabase y Meta para publicar. Detalle y costos en [docs/CONEXIONES.md](docs/CONEXIONES.md).

## Qué decide y qué no

- **La idea manda.** Un agente piensa qué decir sin saber cómo se verá. Otro le busca la forma cuando ya la aprobaste.
- **Lo obligatorio detiene; lo creativo avisa.** Una idea vencida no pasa. Una idea distinta, sí.
- **Cada marca pone sus reglas:** público, acciones, pesos, objetivos, estilos y personajes, o ninguno.

Novedades de la 1.1: [CAMBIOS.md](CAMBIOS.md).

## Qué no hace todavía

- Publica solo en Instagram, y solo Imagen y Reel. En `redes` puedes anotar otras, pero no se envían.
- Las métricas de Instagram se anotan a mano en la pestaña Métricas.
- No incluye guías interactivas, ManyChat ni un panel web.
- Está probado en español. Otro idioma es experimental.
- Trae tres estilos animados. Una marca que necesite fotografía o espacios reales debe sumar el suyo: [docs/FORMATOS.md](docs/FORMATOS.md).

## Licencias

Antes de usarlo en una empresa, lee [LICENCIAS.md](LICENCIAS.md). **Remotion**, el programa que arma los videos, es gratis para personas y empresas de hasta 3 personas. Con 4 o más hay que pagar su licencia.
