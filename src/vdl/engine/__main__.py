"""Console entry point to try one download before the window exists.

Run from the repo root, with the virtualenv active:

    python -m vdl.engine URL
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from vdl.engine.adapter import YtDlpAdapter
from vdl.engine.errors import EngineError
from vdl.engine.models import DownloadOptions, ProgressEvent
from vdl.utils.logging_setup import setup_logging


def _print_progress(event: ProgressEvent, last_percent: list[int]) -> None:
    if event.percent is None:
        return
    current = int(event.percent)
    if current == last_percent[0] and current != 100:
        return
    last_percent[0] = current
    speed = event.speed or "velocidad desconocida"
    eta = event.eta or "tiempo desconocido"
    print(f"{current}% — {speed} — queda {eta}", flush=True)


def main(argv: list[str] | None = None) -> int:
    """Probe a URL and download it, printing progress in Spanish."""
    parser = argparse.ArgumentParser(description="Descarga un video público con yt-dlp.")
    parser.add_argument("url", help="Enlace del video.")
    parser.add_argument("--quality", choices=["720p", "1080p", "best"], default="best")
    parser.add_argument("--format", dest="media_format", choices=["mp4", "mp3"], default="mp4")
    parser.add_argument("--subtitles", action="store_true", help="Descarga subtítulos si existen.")
    parser.add_argument("--output", type=Path, default=Path("downloads"), help="Carpeta de destino.")
    args = parser.parse_args(argv)

    setup_logging()
    adapter = YtDlpAdapter()
    try:
        info = adapter.probe(args.url)
        print(f"Título: {info.title}")
        print(f"Plataforma: {info.platform}")
        options = DownloadOptions(
            output_dir=args.output,
            quality=args.quality,
            media_format=args.media_format,
            subtitles=args.subtitles,
        )
        last_percent = [-1]
        path = adapter.download(
            args.url,
            options,
            on_progress=lambda event: _print_progress(event, last_percent),
        )
    except EngineError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(f"Listo: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
