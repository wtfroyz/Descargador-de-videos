"""Tests for logging setup. No UI and no network."""

from __future__ import annotations

import logging
from pathlib import Path

from vdl.utils.logging_setup import setup_logging


def test_setup_logging_writes_a_file(tmp_path: Path) -> None:
    logger = setup_logging(tmp_path)
    logger.info("arranque de prueba")

    for handler in logger.handlers:
        handler.flush()

    contents = (tmp_path / "vdl.log").read_text(encoding="utf-8")
    assert "arranque de prueba" in contents
    assert logging.getLogger("vdl") is logger
