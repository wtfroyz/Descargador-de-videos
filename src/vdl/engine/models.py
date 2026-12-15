"""Options and events used by the yt-dlp adapter."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

Quality = Literal["720p", "1080p", "best"]
MediaFormat = Literal["mp4", "mp3"]

_QUALITIES: tuple[str, ...] = ("720p", "1080p", "best")
_FORMATS: tuple[str, ...] = ("mp4", "mp3")


@dataclass(frozen=True)
class DownloadOptions:
    """Per-download choices passed to yt-dlp."""

    output_dir: Path
    quality: Quality = "best"
    media_format: MediaFormat = "mp4"
    subtitles: bool = False

    def __post_init__(self) -> None:
        if self.quality not in _QUALITIES:
            raise ValueError("La calidad debe ser 720p, 1080p o best.")
        if self.media_format not in _FORMATS:
            raise ValueError("El formato debe ser mp4 o mp3.")


@dataclass(frozen=True)
class MediaInfo:
    """Title and platform resolved before a download starts."""

    title: str
    platform: str
    url: str


@dataclass(frozen=True)
class ProgressEvent:
    """One progress update parsed from yt-dlp output."""

    percent: float | None
    speed: str | None
    eta: str | None
