"""Tests for engine zip selection. No network."""

from __future__ import annotations

from fetch_engine import select_bin_member, select_ffmpeg_member


def test_select_ffmpeg_member_finds_bin_executable() -> None:
    names = [
        "ffmpeg-master-latest-win64-gpl/doc/ffmpeg.exe.txt",
        "ffmpeg-master-latest-win64-gpl/bin/ffprobe.exe",
        "ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe",
    ]
    assert select_ffmpeg_member(names) == "ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe"


def test_select_ffmpeg_member_returns_none_when_missing() -> None:
    assert select_ffmpeg_member(["bin/ffprobe.exe", "README.txt"]) is None


def test_select_bin_member_finds_ffprobe() -> None:
    names = [
        "ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe",
        "ffmpeg-master-latest-win64-gpl/bin/ffprobe.exe",
    ]
    assert (
        select_bin_member(names, "ffprobe.exe")
        == "ffmpeg-master-latest-win64-gpl/bin/ffprobe.exe"
    )
