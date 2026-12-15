"""Download yt-dlp.exe, ffmpeg.exe and ffprobe.exe into engine_bin/."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

YTDLP_URL = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
FFMPEG_URL = (
    "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/"
    "ffmpeg-master-latest-win64-gpl.zip"
)
USER_AGENT = "vdl-fetch-engine/0.1"
ENGINE_DIR = Path(__file__).resolve().parent / "engine_bin"


def select_bin_member(names: list[str], executable: str) -> str | None:
    """Return the zip member path of ``bin/<executable>``, if present."""
    suffix = f"bin/{executable}"
    for name in names:
        normalized = name.replace("\\", "/")
        if normalized.endswith("/" + suffix) or normalized == suffix:
            return name
    return None


def select_ffmpeg_member(names: list[str]) -> str | None:
    """Return the zip member path of bin/ffmpeg.exe, if present."""
    return select_bin_member(names, "ffmpeg.exe")


def _download(url: str, destination: Path) -> None:
    """Download ``url`` to ``destination``."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_suffix(destination.suffix + ".part")
    try:
        with urllib.request.urlopen(request, timeout=120) as response, partial.open("wb") as handle:
            shutil.copyfileobj(response, handle)
        partial.replace(destination)
    except Exception:
        partial.unlink(missing_ok=True)
        raise


def _check_runs(executable: Path, args: list[str]) -> str:
    """Run ``executable`` and return its first output line."""
    completed = subprocess.run(
        [str(executable), *args],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    output = (completed.stdout or completed.stderr).strip()
    return output.splitlines()[0] if output else ""


def fetch_ytdlp(destination: Path) -> str:
    """Download yt-dlp.exe and return the version line."""
    print("Descargando yt-dlp.exe...")
    _download(YTDLP_URL, destination)
    return _check_runs(destination, ["--version"])


def fetch_ffmpeg_tools(engine_dir: Path, executables: list[str]) -> dict[str, str]:
    """Download the ffmpeg zip and extract the requested executables.

    Returns a map of executable name to its version line.
    """
    print("Descargando ffmpeg y ffprobe (el archivo es grande y puede tardar)...")
    engine_dir.mkdir(parents=True, exist_ok=True)
    versions: dict[str, str] = {}
    with tempfile.TemporaryDirectory() as temp_dir:
        archive_path = Path(temp_dir) / "ffmpeg.zip"
        _download(FFMPEG_URL, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            for executable in executables:
                member = select_bin_member(names, executable)
                if member is None:
                    raise RuntimeError(f"El archivo de ffmpeg no contiene bin/{executable}.")
                destination = engine_dir / executable
                extracted = Path(temp_dir) / executable
                with archive.open(member) as source, extracted.open("wb") as target:
                    shutil.copyfileobj(source, target)
                shutil.copy2(extracted, destination)
                versions[executable] = _check_runs(destination, ["-version"])
    return versions


def main(argv: list[str] | None = None) -> int:
    """Download missing engine binaries into engine_bin/."""
    parser = argparse.ArgumentParser(
        description="Descarga yt-dlp.exe, ffmpeg.exe y ffprobe.exe en la carpeta engine_bin."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Vuelve a descargar los ejecutables aunque ya existan.",
    )
    args = parser.parse_args(argv)

    ENGINE_DIR.mkdir(parents=True, exist_ok=True)
    ytdlp_path = ENGINE_DIR / "yt-dlp.exe"
    ffmpeg_tools = ["ffmpeg.exe", "ffprobe.exe"]

    try:
        if args.force or not ytdlp_path.is_file():
            version = fetch_ytdlp(ytdlp_path)
            print(f"yt-dlp listo: {version}")
        else:
            print(f"yt-dlp ya existe: {ytdlp_path}")

        missing_tools = [
            name
            for name in ffmpeg_tools
            if args.force or not (ENGINE_DIR / name).is_file()
        ]
        if missing_tools:
            versions = fetch_ffmpeg_tools(ENGINE_DIR, missing_tools)
            for name, version in versions.items():
                print(f"{name} listo: {version}")
        else:
            print(f"ffmpeg y ffprobe ya existen en {ENGINE_DIR}")
    except Exception as exc:
        print(f"No se pudo preparar el motor: {exc}", file=sys.stderr)
        return 1

    print(f"Motor en: {ENGINE_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
