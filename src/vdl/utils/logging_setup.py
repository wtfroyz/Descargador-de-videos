"""Basic application logging to the console and a file."""

from __future__ import annotations

import logging
from pathlib import Path

from vdl.engine.paths import log_dir as default_log_dir

_LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(log_directory: Path | None = None) -> logging.Logger:
    """Configure console and file logging and return the application logger.

    Calling this again replaces handlers already attached to the ``vdl`` logger.
    """
    directory = log_directory if log_directory is not None else default_log_dir()
    directory.mkdir(parents=True, exist_ok=True)
    log_file = directory / "vdl.log"

    logger = logging.getLogger("vdl")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger
