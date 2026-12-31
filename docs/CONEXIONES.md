# Cuentas, dependencias y costos

Revisado el 31 de diciembre de 2026. Los precios cambian: confírmalos en cada sitio.

## Cuentas
| Cuenta | Para qué | Paso | Costo |
|---|---|---|---|
| Claude | Investigar, producir y correr las tareas | 1 | Plan con conectores y tareas programadas. Producción cada hora consume bastante uso del plan |
| Google: Drive, Sheets, Apps Script | Hojas, archivos y publicador | 1 | Gratis |
| ElevenLabs | Voces | 1 | Por créditos. Referencia: hasta 1.000 por video |
| Magnific | Fotos y personajes | 1 | Por créditos. Referencia: 50 por foto, hasta 150 por video |
| Supabase | Copia temporal del video para Instagram | 8 | El plan gratis alcanza para un video al día |
| Meta Developers | Permiso para publicar | 8 | Gratis |
| Remotion | Arma los videos | 6 | Gratis hasta 3 personas. Con 4 o más, licencia de empresa: [precios](https://www.remotion.dev/docs/license/pricing) |

Las referencias de créditos salen del sistema original. En Presupuesto pones los topes.

## Programas
Claude los instala solo en su espacio de trabajo. Nada de esto va en tu computador.

| Programa | Uso | De dónde sale |
|---|---|---|
| Python 3.10+, numpy, Pillow, openpyxl | Reglas, sonido, imágenes y plantillas | `requirements.txt` |
| Node 20+, Remotion 4.0.551, React 19.3.1, playwright-core 1.63.0 | Video | `sistema/produccion/package.json` |
| three.js y kit Vox | Estilo de recortes de papel | Ya incluidos |
| Fuentes de la marca | Títulos y textos | Fontsource, por npm |
| ffmpeg y Chrome o Chromium | Codificar y dibujar | Vienen en el espacio de Claude |
| sherpa-onnx y su modelo | Comprobar que la voz dijo lo escrito | pip y GitHub. Si no baja, se registra «sin comprobar» |

## Red
El espacio de Claude debe poder bajar paquetes de npm, pip y GitHub. En cuentas de equipo lo controla el administrador. El paso 2 y el ensayo del paso 6 lo comprueban.
