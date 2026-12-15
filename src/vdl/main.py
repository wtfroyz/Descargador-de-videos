"""Application entry point. Phase 0 shows an empty window."""

from __future__ import annotations

import logging

import customtkinter as ctk

from vdl.utils.logging_setup import setup_logging


def create_app() -> ctk.CTk:
    """Build the empty main window."""
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Descargador de videos")
    app.geometry("960x640")
    app.minsize(800, 500)

    ctk.CTkLabel(
        app,
        text="Aplicación lista.",
        font=ctk.CTkFont(size=18),
    ).pack(expand=True)
    return app


def main() -> None:
    """Configure logging and show the main window."""
    setup_logging()
    logging.getLogger("vdl").info("Aplicación iniciada")
    app = create_app()
    app.mainloop()


if __name__ == "__main__":
    main()
