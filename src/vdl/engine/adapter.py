"""Run yt-dlp.exe as a subprocess and stream progress events."""

from __future__ import annotations

import json
import subprocess
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from vdl.engine.errors import EngineError, translate_error
from vdl.engine.models import DownloadOptions, MediaInfo, ProgressEvent
from vdl.engine.paths import ffmpeg_dir, ytdlp_executable
from vdl.engine.progress import parse_filepath_line, parse_progress_line

ProgressCallback = Callable[[ProgressEvent], None]
StdoutCallback = Callable[[str], None]
ProcessRunner = Callable[[list[str], StdoutCallback], tuple[int, str]]

_PROGRESS_TEMPLATE = "download:VDL|%(progress._percent_str)s|%(progress._speed_str)s|%(progress._eta_str)s"
_FILE_TEMPLATE = "after_move:VDLFILE|%(filepath)s"

_FORMAT_BY_QUALITY = {
    "720p": "bv*[height<=720]+ba/b[height<=720]",
    "1080p": "bv*[height<=1080]+ba/b[height<=1080]",
    "best": "bv*+ba/b",
}


def build_download_args(
    ytdlp_path: Path,
    url: str,
    options: DownloadOptions,
    ffmpeg_location: Path,
) -> list[str]:
    """Build the yt-dlp command for one public download."""
    output_template = str(options.output_dir / "%(title)s.%(ext)s")
    args = [
        str(ytdlp_path),
        "--no-playlist",
        "--newline",
        "--no-colors",
        "--windows-filenames",
        "--ffmpeg-location",
        str(ffmpeg_location),
        "-o",
        output_template,
        "--progress-template",
        _PROGRESS_TEMPLATE,
        "--print",
        _FILE_TEMPLATE,
    ]
    if options.media_format == "mp3":
        args.extend(["-f", "ba/b", "-x", "--audio-format", "mp3"])
    else:
        args.extend(
            [
                "-f",
                _FORMAT_BY_QUALITY[options.quality],
                "--merge-output-format",
                "mp4",
                "--remux-video",
                "mp4",
            ]
        )
    if options.subtitles:
        args.extend(
            [
                "--write-subs",
                "--write-auto-subs",
                "--sub-langs",
                "all",
                "--convert-subs",
                "srt",
            ]
        )
    args.append(url)
    return args


def build_probe_args(ytdlp_path: Path, url: str) -> list[str]:
    """Build the yt-dlp command that prints title and platform as JSON."""
    return [
        str(ytdlp_path),
        "--dump-single-json",
        "--no-playlist",
        "--no-warnings",
        "--no-colors",
        url,
    ]


def run_process(args: list[str], on_stdout: StdoutCallback) -> tuple[int, str]:
    """Run a command, stream stdout lines, and return ``(code, stderr)``."""
    process = subprocess.Popen(
        args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )
    stderr_chunks: list[str] = []

    def _read_stderr() -> None:
        if process.stderr is None:
            return
        for line in process.stderr:
            stderr_chunks.append(line)

    thread = threading.Thread(target=_read_stderr, daemon=True)
    thread.start()
    if process.stdout is None:
        process.kill()
        thread.join(timeout=5)
        raise EngineError("No se pudo leer la salida del motor.")
    for line in process.stdout:
        on_stdout(line)
    return_code = process.wait()
    thread.join(timeout=5)
    return return_code, "".join(stderr_chunks)


class YtDlpAdapter:
    """Talk to the bundled yt-dlp executable."""

    def __init__(
        self,
        ytdlp_path: Path | None = None,
        ffmpeg_location: Path | None = None,
        runner: ProcessRunner | None = None,
    ) -> None:
        self.ytdlp_path = ytdlp_path or ytdlp_executable()
        self.ffmpeg_location = ffmpeg_location or ffmpeg_dir()
        self._runner = runner or run_process
        self._check_binaries = runner is None

    def probe(self, url: str) -> MediaInfo:
        """Return the title and platform without downloading."""
        self._ensure_ytdlp()
        stdout: list[str] = []
        code, stderr = self._runner(build_probe_args(self.ytdlp_path, url), stdout.append)
        if code != 0:
            raise EngineError(translate_error(stderr))
        return _media_info_from_json("".join(stdout), url)

    def download(
        self,
        url: str,
        options: DownloadOptions,
        on_progress: ProgressCallback | None = None,
    ) -> Path:
        """Download ``url`` and emit progress events. Return the final file."""
        self._ensure_ytdlp()
        self._ensure_ffmpeg()
        options.output_dir.mkdir(parents=True, exist_ok=True)
        final_path: Path | None = None

        def _on_stdout(line: str) -> None:
            nonlocal final_path
            event = parse_progress_line(line)
            if event is not None and on_progress is not None:
                on_progress(event)
            found = parse_filepath_line(line)
            if found:
                final_path = Path(found)

        args = build_download_args(self.ytdlp_path, url, options, self.ffmpeg_location)
        code, stderr = self._runner(args, _on_stdout)
        if code != 0:
            raise EngineError(translate_error(stderr))
        if final_path is None or not final_path.is_file():
            raise EngineError("La descarga terminó, pero no se encontró el archivo.")
        return final_path

    def _ensure_ytdlp(self) -> None:
        if self._check_binaries and not self.ytdlp_path.is_file():
            raise EngineError("No se encontró yt-dlp.exe. Ejecuta fetch_engine.py.")

    def _ensure_ffmpeg(self) -> None:
        if not self._check_binaries:
            return
        if not (self.ffmpeg_location / "ffmpeg.exe").is_file():
            raise EngineError("No se encontró ffmpeg.exe. Ejecuta fetch_engine.py.")
        if not (self.ffmpeg_location / "ffprobe.exe").is_file():
            raise EngineError("No se encontró ffprobe.exe. Ejecuta fetch_engine.py.")


def _media_info_from_json(raw: str, url: str) -> MediaInfo:
    try:
        payload: Any = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise EngineError("El motor no devolvió información del video.") from exc
    if not isinstance(payload, dict):
        raise EngineError("El motor no devolvió información del video.")
    if payload.get("_type") in {"playlist", "multi_video"}:
        raise EngineError("El enlace apunta a una lista. Pega la URL de un solo video.")
    title = str(payload.get("title") or "Sin título")
    platform = str(payload.get("extractor_key") or payload.get("extractor") or "Desconocida")
    resolved_url = str(payload.get("webpage_url") or url)
    return MediaInfo(title=title, platform=platform, url=resolved_url)
