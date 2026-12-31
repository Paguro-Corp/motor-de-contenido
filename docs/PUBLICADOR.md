# Publicador de Instagram

Un programa de Google Apps Script. Cada 5 minutos mira el Calendario, toma lo aprobado que está en hora y lo publica. Funciona con Claude cerrado y el computador apagado.

Usa los archivos **ya construidos para tu marca**: `entregas/<marca>/publicador/`. Los de este repositorio tienen llaves dobles y no funcionan solos.

## 1. Google
1. Abre el Calendario Editorial con la cuenta dueña. **Extensiones, Apps Script**.
2. Borra lo que trae `Código.gs` y pega `Codigo.gs`.
3. **Configuración del proyecto**: marca la casilla que muestra `appsscript.json`. Vuelve al editor, ábrelo y pega el tuyo. Guarda.
4. Elige `paso1_base` y pulsa **Ejecutar**. Acepta los permisos.

✅ «PASO 1 BIEN». Antes debe estar en Variables `imagen_prueba`: el ID de un JPEG tuyo en Drive, entre 4:5 y 1.91:1.

## 2. Supabase
1. En [supabase.com/dashboard](https://supabase.com/dashboard) crea un proyecto **solo para esto**.
2. **Storage, New bucket**: nombre `instagram-media-temp`, privado, límite 50 MB, tipos `image/jpeg`, `video/mp4`, `video/quicktime`.
3. En la configuración de Storage, sección **S3**, activa la conexión y crea una clave de acceso.
4. Copia los datos directo a las propiedades (tabla de abajo).
5. Ejecuta `paso2_supabase`.

✅ «PASO 2 BIEN».

## 3. Meta
1. En Instagram: cuenta profesional, pública y con verificación en dos pasos.
2. En [developers.facebook.com](https://developers.facebook.com), **Create App**, caso de uso de Instagram, con tu portafolio comercial.
3. Entra a **API setup with Unified login**. Agrega solo tu cuenta.
4. Permisos necesarios: `instagram_basic` e `instagram_content_publish`. Quita los demás que se dejen quitar.
5. Anota el App ID y el Instagram ID en Variables: `meta_app_id`, `ig_id`. No son claves. Pide a Claude reconstruir y vuelve a pegar `Codigo.gs`.
6. **Generate token**, y pégalo directo en `IG_TOKEN`.
7. Ejecuta `paso3_instagram`.
8. Pide a Claude marcar la conexión de Instagram como «Conectada» en Listas.

✅ «PASO 3» muestra tu cuenta. Si avisa de accesos de más que Meta no deja quitar, decide tú y ejecuta `aceptar_accesos_extra`.

## 4. Pruebas y reloj
En este orden: `paso4_pruebas`, `prueba_contenedor`, `paso5_reloj`, `prueba_concurrencia` (tarda hasta 6 minutos), `modo_DRY_RUN`. Nada de esto publica.

## 5. Encender
`modo_LIVE` y, en Estado del proyecto, «Publicación automática» en **ENCENDIDA**. Hacen falta las dos.

## Propiedades
**Configuración del proyecto, Propiedades de la secuencia de comandos.** Solo ahí.

| Propiedad | Qué es | Secreta |
|---|---|---|
| `SB_PROYECTO` | Código del proyecto de Supabase, sin https | No |
| `SB_REGION` | La región que muestra la página de S3 | No |
| `SB_ACCESS_KEY` | Access key ID de S3 | 🔒 |
| `SB_SECRET_KEY` | Secret access key de S3 | 🔒 |
| `IG_TOKEN` | Token de Instagram | 🔒 |
| `META_APP_SECRET` | Clave de la app de Meta. Recomendada: permite ver cuándo vence el token | 🔒 |
| `AVISOS_EMAIL` | Correo para avisos. Opcional | No |

Las demás las escribe el programa. ¿Se filtró una clave? Revócala donde la creaste, haz otra y pégala aquí.

## Modos
| Modo | Qué hace |
|---|---|
| DISABLED | Nada. Así empieza |
| DRY_RUN | Revisa y anota, sin publicar |
| LIVE | Publica lo aprobado |

**Detener todo:** APAGADA en la hoja, o `PARADA_DE_EMERGENCIA`.

## Lo que revisa antes de publicar
Que lo aprobó la persona correcta, que nada cambió después, que la cuenta es la autorizada, que no está repetido y que el archivo cumple: JPEG hasta 8 MB, o MP4/MOV hasta 48 MB con portada. Con más de 2 horas de retraso no publica.

## Quién puede ver las claves
Quien pueda **editar** el Calendario puede abrir Apps Script y verlas. Compártelo solo para ver o comentar.

## Fuentes
[Publicar contenido](https://developers.facebook.com/docs/instagram-platform/content-publishing/) · [S3 en Supabase](https://supabase.com/docs/guides/storage/s3/authentication) · [Límites de Supabase](https://supabase.com/docs/guides/storage/uploads/file-limits). Los nombres de los menús pueden cambiar.
