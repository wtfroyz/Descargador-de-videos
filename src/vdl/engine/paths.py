"""Resolve application paths in development and in a PyInstaller build."""

from __future__ import annotations

import sys
from pathlib import Path


def is_frozen() -> bool:
    """Return True when running from a PyInstaller executable."""
    return bool(getattr(sys, "frozen", False))


def app_root() -> Path:
    """Return the repo root in development, or the executable folder when frozen."""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[3]


def log_dir() -> Path:
    """Return the directory where log files are written."""
    return app_root() / "logs"


def engine_dir() -> Path:
    """Return the folder that contains yt-dlp, ffmpeg and ffprobe.

    Development uses ``engine_bin``. A PyInstaller build uses ``engine``
    next to the executable.
    """
    folder_name = "engine" if is_frozen() else "engine_bin"
    return app_root() / folder_name


def ytdlp_executable() -> Path:
    """Return the path to yt-dlp.exe."""
    return engine_dir() / "yt-dlp.exe"


def ffmpeg_dir() -> Path:
    """Return the directory passed to yt-dlp ``--ffmpeg-location``."""
    return engine_dir()
