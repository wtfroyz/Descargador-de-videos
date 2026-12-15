"""Spanish messages for yt-dlp failures."""

from __future__ import annotations


class EngineError(Exception):
    """A download or probe failed. The message is ready to show to the user."""


_RULES: tuple[tuple[str, str], ...] = (
    ("unsupported url", "El enlace no está soportado."),
    ("is not a valid url", "El enlace no es válido."),
    ("private video", "El video es privado."),
    ("login required", "Este contenido pide iniciar sesión."),
    ("sign in to confirm", "Este contenido pide iniciar sesión."),
    ("video unavailable", "El video no está disponible."),
    ("this video has been removed", "El video fue eliminado."),
    ("requested format is not available", "No hay un formato con esa calidad."),
    ("ffmpeg is not installed", "No se encontró ffmpeg. Ejecuta fetch_engine.py."),
    ("ffprobe and ffmpeg not found", "No se encontró ffmpeg. Ejecuta fetch_engine.py."),
    ("unable to download api page", "No se pudo contactar la plataforma. Revisa la conexión."),
    ("urlopen error", "No hay conexión o la red bloqueó la descarga."),
    ("network is unreachable", "No hay conexión."),
    ("timed out", "La conexión tardó demasiado."),
    ("http error 403", "La plataforma rechazó la descarga."),
    ("http error 404", "No se encontró el video."),
    ("only a playlist", "El enlace apunta a una lista. Pega la URL de un solo video."),
)


def translate_error(stderr: str) -> str:
    """Turn yt-dlp stderr into a short Spanish message."""
    lowered = stderr.lower()
    for needle, message in _RULES:
        if needle in lowered:
            return message

    detail = ""
    for line in reversed(stderr.splitlines()):
        cleaned = line.strip()
        if cleaned.lower().startswith("error:"):
            detail = cleaned.split(":", 1)[1].strip()
            break
    if detail:
        return f"No se pudo descargar: {detail}"
    return "No se pudo descargar el video."
