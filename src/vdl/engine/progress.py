"""Parse the progress lines produced by the adapter's yt-dlp template."""

from __future__ import annotations

from vdl.engine.models import ProgressEvent

_PROGRESS_PREFIX = "VDL|"
_FILE_PREFIX = "VDLFILE|"
_UNKNOWN = {"", "unknown", "na", "n/a", "none"}


def parse_progress_line(line: str) -> ProgressEvent | None:
    """Return a progress event, or None when the line is not a progress update."""
    stripped = line.strip()
    if not stripped.startswith(_PROGRESS_PREFIX):
        return None
    parts = stripped.split("|", 3)
    if len(parts) != 4:
        return None
    _, percent_raw, speed_raw, eta_raw = parts
    return ProgressEvent(
        percent=_parse_percent(percent_raw),
        speed=_clean_metric(speed_raw),
        eta=_clean_metric(eta_raw),
    )


def parse_filepath_line(line: str) -> str | None:
    """Return the final file path printed by yt-dlp, or None."""
    stripped = line.strip()
    if not stripped.startswith(_FILE_PREFIX):
        return None
    path = stripped[len(_FILE_PREFIX) :].strip()
    return path or None


def _parse_percent(value: str) -> float | None:
    cleaned = value.strip().rstrip("%").strip()
    if cleaned.lower() in _UNKNOWN:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def _clean_metric(value: str) -> str | None:
    cleaned = value.strip()
    if cleaned.lower() in _UNKNOWN:
        return None
    return cleaned
