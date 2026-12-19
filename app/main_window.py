"""Persistent status window shown alongside the tray icon.

Closing it (the X button) just hides it back to the tray rather than
quitting - the tray icon's "Show window" brings it back, and "Quit" is the
only thing that actually exits.
"""
import tkinter as tk
from tkinter import ttk

from .changelog_window import show_changelog
from .version import APP_VERSION

_STATUS_LABELS = {"listening": "Listening", "paused": "Paused", "error": "Error - check log"}


class MainWindow:
    def __init__(self, root: tk.Tk, config: dict, on_toggle_pause, on_open_settings):
        self.root = root
        self.on_toggle_pause = on_toggle_pause

        root.title(f"WoW MultiFish v{APP_VERSION}")
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.hide)

        self.status_var = tk.StringVar(value="Starting...")
        self.info_var = tk.StringVar()
        self.lure_var = tk.StringVar(value="Lure timer: not active")

        frame = ttk.Frame(root, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, textvariable=self.status_var, font=("Segoe UI", 14, "bold")).pack(
            anchor="w"
        )
        ttk.Label(frame, textvariable=self.info_var, justify="left").pack(
            anchor="w", pady=(4, 8)
        )
        self.lure_label = ttk.Label(frame, textvariable=self.lure_var)
        self.lure_label.pack(anchor="w", pady=(0, 12))

        button_row = ttk.Frame(frame)
        button_row.pack(fill="x")
        self.pause_button = ttk.Button(button_row, text="Pause", command=self.on_toggle_pause)
        self.pause_button.pack(side="left")
        ttk.Button(button_row, text="Settings...", command=on_open_settings).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(
            button_row, text="What's new", command=lambda: show_changelog(self.root)
        ).pack(side="left", padx=(8, 0))

        self.set_config(config)

    def set_status(self, status: str) -> None:
        self.status_var.set(_STATUS_LABELS.get(status, status))
        self.pause_button.config(text="Resume" if status == "paused" else "Pause")

    def set_lure_status(self, remaining_seconds: float | None) -> None:
        if remaining_seconds is None:
            self.lure_var.set("Lure timer: not active")
            self.lure_label.config(foreground="")
        else:
            minutes, seconds = divmod(int(remaining_seconds), 60)
            self.lure_var.set(f"Lure timer: {minutes}:{seconds:02d} remaining")
            self.lure_label.config(foreground="#b35900")

    def set_config(self, config: dict) -> None:
        target = config.get("target_title") or config.get("target_process") or "(not set)"
        self.info_var.set(
            f'Keyword: "{config.get("keyword", "fish")}"\n'
            f"Key: {config.get('key_display_name', 'space')}\n"
            f"Window: {target}"
        )

    def show(self) -> None:
        self.root.deiconify()
        self.root.lift()

    def hide(self) -> None:
        self.root.withdraw()
