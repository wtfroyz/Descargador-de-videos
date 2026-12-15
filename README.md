# Descargador de videos

Aplicación de escritorio para **Windows** que descarga videos desde plataformas como YouTube, TikTok (sin marca de agua cuando el motor lo permite), Twitter/X, Reddit y otras. Es un proyecto de **uso personal y no comercial**.

La app no implementa los extractores de cada sitio: usa [yt-dlp](https://github.com/yt-dlp/yt-dlp) como motor y [ffmpeg](https://ffmpeg.org/) para unir y convertir audio y video. Este proyecto es la interfaz y la organización alrededor de ese motor.

> **Estado:** en desarrollo. Todavía no hay una versión usable con ventana; consulta [Estado del proyecto](#estado-del-proyecto).

## Funciones previstas

- Pegar un enlace y descargar, con una cola de descargas y barra de progreso.
- Elegir calidad (720p, 1080p o la mejor disponible).
- Elegir formato: video MP4 o solo audio MP3.
- Descargar subtítulos (convertidos a SRT).
- Elegir la carpeta de destino.
- Historial de lo descargado.
- Botón **Actualizar motor**, para reemplazar `yt-dlp.exe` sin reinstalar la app.
- Soporte opcional de cookies del navegador, para contenido que pide iniciar sesión (fase posterior).
- Entrega como carpeta portátil con `VideoDownloader.exe`, sin instalar nada.

## Estado del proyecto

El desarrollo avanza por fases, con una validación al cierre de cada una.

| Fase | Contenido | Estado |
|---|---|---|
| 0 | Preparación: estructura, entorno, logging, descarga del motor, ventana vacía | Completa |
| 1 | Motor: adaptador de yt-dlp, progreso, errores en español, consola de prueba | **En curso** |
| 2 | Núcleo: cola con hilos, cancelación, modelos y eventos | Pendiente |
| 3 | Persistencia: historial en SQLite y ajustes | Pendiente |
| 4 | Interfaz: cola, opciones, historial y ajustes | Pendiente |
| 5 | Actualizar motor desde la app | Pendiente |
| 6 | Pulido: errores claros, validación de URL, notificaciones, log rotativo | Pendiente |
| 7 | Cookies opcionales | Pendiente |
| 8 | Empaquetado portátil con PyInstaller | Pendiente |

### Fase 1, en detalle

Ya implementado:

- `YtDlpAdapter`: ejecuta `yt-dlp.exe` como subproceso, consulta título y plataforma antes de descargar y descarga con las opciones elegidas.
- Lectura del progreso (porcentaje, velocidad y tiempo restante) y de la ruta del archivo final.
- Traducción de errores de yt-dlp a mensajes en español (enlace no soportado, video privado, sin conexión, falta de ffmpeg, etc.).
- Rechazo de listas de reproducción: por ahora solo se aceptan enlaces de un video.
- Consola de prueba: `python -m vdl.engine URL`.
- Pruebas automáticas del adaptador con un ejecutor simulado (sin red).

Pendiente para cerrar la fase:

- Validar con descargas reales desde la consola, al menos un video de YouTube y uno de TikTok.
- Corregir lo que aparezca en esa validación.

## Requisitos

- Windows 10 u 11.
- Python 3.12 o superior.
- [Git](https://git-scm.com/download/win).
- Conexión a internet para descargar el motor (yt-dlp y ffmpeg, aproximadamente 150 MB en total).

## Instalación

Estos pasos son para ejecutar el proyecto desde el código fuente, en PowerShell.

**1. Clonar el repositorio**

```powershell
git clone https://github.com/wtfroyz/Descargador-de-videos.git
cd Descargador-de-videos
```

**2. Crear y activar el entorno virtual**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación, ejecuta una vez
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y vuelve a intentarlo.

**3. Instalar las dependencias**

```powershell
pip install -r requirements.txt
```

**4. Descargar el motor (yt-dlp, ffmpeg y ffprobe)**

```powershell
python fetch_engine.py
```

Los ejecutables quedan en `engine_bin/`. No se suben al repositorio. Para volver a descargarlos, usa `python fetch_engine.py --force`.

**5. Indicar dónde está el código**

El código vive en `src/`. Mientras no haya un instalador del paquete, indica esa ruta en cada sesión de PowerShell antes de ejecutar la app:

```powershell
$env:PYTHONPATH = "src"
```

## Uso

### Abrir la ventana (fase 0)

```powershell
python -m vdl
```

Por ahora muestra una ventana vacía con el mensaje "Aplicación lista".

### Descargar desde la consola (fase 1)

```powershell
python -m vdl.engine "https://www.youtube.com/watch?v=ID_DEL_VIDEO"
```

Opciones:

| Opción | Valores | Por defecto |
|---|---|---|
| `--quality` | `720p`, `1080p`, `best` | `best` |
| `--format` | `mp4`, `mp3` | `mp4` |
| `--subtitles` | (sin valor) descarga subtítulos si existen | desactivado |
| `--output` | carpeta de destino | `downloads` |

Ejemplos:

```powershell
# Video en 720p con subtítulos
python -m vdl.engine "URL" --quality 720p --subtitles

# Solo audio en MP3, en otra carpeta
python -m vdl.engine "URL" --format mp3 --output "C:\Videos\Musica"
```

Se muestra el título, la plataforma y el progreso en español, y al final la ruta del archivo.

## Pruebas

```powershell
pytest
```

Las pruebas no usan red ni la interfaz. `pytest.ini` ya configura la ruta del código.

## Estructura del proyecto

```
Descargador-de-videos/
├─ src/vdl/
│  ├─ main.py            Punto de entrada: configura logging y abre la ventana
│  ├─ engine/            Adaptador de yt-dlp, progreso, errores y rutas
│  ├─ core/              Cola de descargas (fase 2)
│  ├─ storage/           Historial y ajustes (fase 3)
│  ├─ ui/                Interfaz (fase 4)
│  └─ utils/             Logging y utilidades
├─ tests/                Pruebas con pytest
├─ engine_bin/           yt-dlp.exe, ffmpeg.exe y ffprobe.exe (no se versionan)
├─ build/                Empaquetado (fase 8)
├─ fetch_engine.py       Descarga el motor a engine_bin/
├─ requirements.txt
└─ pytest.ini
```

## Arquitectura

- **ui**: solo interfaz (CustomTkinter). Habla con el núcleo, nunca con yt-dlp.
- **core**: cola de descargas con hilos de trabajo. Los hilos no tocan la interfaz; envían eventos.
- **engine**: único lugar que conoce yt-dlp y sus argumentos.
- **storage**: historial (SQLite) y ajustes (JSON).

El motor se ejecuta como **subproceso** y no como librería. Así `yt-dlp.exe` puede actualizarse sin reconstruir la aplicación, algo importante porque los sitios cambian a menudo y los extractores se rompen.

## Solución de problemas

- **"No se encontró yt-dlp.exe" o "No se encontró ffmpeg"**: ejecuta `python fetch_engine.py`.
- **`No module named 'vdl'`**: falta `$env:PYTHONPATH = "src"` (paso 5 de la instalación).
- **Una descarga que antes funcionaba falla**: casi siempre es el motor desactualizado. Ejecuta `python fetch_engine.py --force`.
- **El video es privado o pide iniciar sesión**: por ahora solo se admite contenido público.

## Uso responsable

Esta herramienta es para uso personal. Descarga solo contenido que tengas derecho a guardar y respeta los derechos de autor y las condiciones de uso de cada plataforma.

## Licencia

[MIT](LICENSE)
