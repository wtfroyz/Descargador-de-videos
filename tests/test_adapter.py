"""Adapter tests with a fake process runner. No UI and no network."""

from __future__ import annotations

from pathlib import Path

import pytest

from vdl.engine.adapter import YtDlpAdapter, build_download_args
from vdl.engine.errors import EngineError, translate_error
from vdl.engine.models import DownloadOptions
from vdl.engine.progress import parse_filepath_line, parse_progress_line


def test_parse_progress_line() -> None:
    event = parse_progress_line("VDL|  45.2%|  1.20MiB/s|00:12\n")
    assert event is not None
    assert event.percent == 45.2
    assert event.speed == "1.20MiB/s"
    assert event.eta == "00:12"


def test_parse_progress_line_ignores_unknown_metrics() -> None:
    event = parse_progress_line("VDL|NA|Unknown|NA")
    assert event is not None
    assert event.percent is None
    assert event.speed is None
    assert event.eta is None


def test_parse_progress_line_ignores_other_output() -> None:
    assert parse_progress_line("[download] Destination: video.mp4") is None
    assert parse_filepath_line("VDLFILE|C:/videos/clip.mp4") == "C:/videos/clip.mp4"


def test_build_download_args_for_720_mp4_with_subtitles(tmp_path: Path) -> None:
    options = DownloadOptions(output_dir=tmp_path, quality="720p", media_format="mp4", subtitles=True)
    args = build_download_args(Path("yt-dlp.exe"), "https://example.com/v", options, Path("engine_bin"))
    assert "--newline" in args
    assert "--progress-template" in args
    assert "bv*[height<=720]+ba/b[height<=720]" in args
    assert "--merge-output-format" in args
    assert "--write-subs" in args
    assert args[-1] == "https://example.com/v"


def test_build_download_args_for_mp3_extracts_audio(tmp_path: Path) -> None:
    options = DownloadOptions(output_dir=tmp_path, quality="1080p", media_format="mp3")
    args = build_download_args(Path("yt-dlp.exe"), "https://example.com/a", options, Path("engine_bin"))
    assert "--audio-format" in args
    assert "mp3" in args
    assert "height<=1080" not in " ".join(args)


def test_probe_reads_title_and_platform() -> None:
    def runner(args: list[str], on_stdout) -> tuple[int, str]:
        assert "--dump-single-json" in args
        on_stdout('{"title": "Gato", "extractor_key": "TikTok", "webpage_url": "https://t.example/v"}')
        return 0, ""

    info = YtDlpAdapter(runner=runner).probe("https://t.example/v")
    assert info.title == "Gato"
    assert info.platform == "TikTok"
    assert info.url == "https://t.example/v"


def test_download_emits_progress_and_returns_file(tmp_path: Path) -> None:
    output = tmp_path / "clip.mp4"
    events = []

    def runner(args: list[str], on_stdout) -> tuple[int, str]:
        assert "--newline" in args
        on_stdout("VDL| 10%|500KiB/s|00:04\n")
        on_stdout("VDL|100%|500KiB/s|00:00\n")
        on_stdout(f"VDLFILE|{output}\n")
        output.write_bytes(b"video")
        return 0, ""

    options = DownloadOptions(output_dir=tmp_path, quality="best", media_format="mp4")
    path = YtDlpAdapter(runner=runner).download(
        "https://example.com/v",
        options,
        on_progress=events.append,
    )
    assert path == output
    assert [event.percent for event in events] == [10.0, 100.0]


def test_download_translates_stderr(tmp_path: Path) -> None:
    def runner(args: list[str], on_stdout) -> tuple[int, str]:
        return 1, "ERROR: Unsupported URL: https://example.com/nope\n"

    options = DownloadOptions(output_dir=tmp_path)
    with pytest.raises(EngineError, match="no está soportado"):
        YtDlpAdapter(runner=runner).download("https://example.com/nope", options)


def test_translate_error_private_video() -> None:
    assert translate_error("ERROR: Private video. Sign in if you've been granted access") == (
        "El video es privado."
    )


def test_invalid_quality_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        DownloadOptions(output_dir=tmp_path, quality="4k")  # type: ignore[arg-type]
