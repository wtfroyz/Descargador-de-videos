"""Tests for development path resolution."""

from __future__ import annotations

from vdl.engine.paths import app_root, engine_dir, ffmpeg_dir, is_frozen, log_dir, ytdlp_executable


def test_dev_run_is_not_frozen() -> None:
    assert is_frozen() is False


def test_app_root_is_the_repository() -> None:
    root = app_root()
    assert (root / "src" / "vdl").is_dir()
    assert (root / "requirements.txt").is_file()


def test_log_dir_is_under_app_root() -> None:
    assert log_dir() == app_root() / "logs"


def test_engine_paths_point_at_engine_bin() -> None:
    assert engine_dir() == app_root() / "engine_bin"
    assert ffmpeg_dir() == engine_dir()
    assert ytdlp_executable() == engine_dir() / "yt-dlp.exe"
