"""Settings window: the only way users configure the app - no hand-edited
JSON or code required, by design (this is meant to be shared with players
who aren't going to read source)."""
import threading

import sounddevice as sd
import tkinter as tk
from tkinter import ttk

from . import config as cfgmod
from . import keycapture
from . import sounds
from . import window_picker


class SettingsWindow(tk.Toplevel):
    def __init__(self, master, config: dict, on_save):
        super().__init__(master)
        self.title("WoW MultiFish - Settings")
        self.resizable(False, False)
        self.config_data = dict(config)
        self.on_save = on_save

        self._window_choices: list[dict] = []
        self._mic_choices: list[tuple[int, str]] = []

        self._build_window_section()
        self._build_keyword_section()
        self._build_key_section()
        self._build_mic_section()
        self._build_buttons()
        self._refresh_windows()

    def _safe_update(self, fn) -> None:
        """Run fn() on the Tk thread, but only if this window is still open.

        Background threads (keyword test, key capture) can outlive the
        window if the user closes it before they finish - without this
        guard their self.after(...) callback would hit a destroyed widget
        and raise TclError.
        """
        if self.winfo_exists():
            fn()

    # --- 1. Target window ---
    def _build_window_section(self) -> None:
        frame = ttk.LabelFrame(self, text="1. Which window is WoW Forever?")
        frame.pack(fill="x", padx=10, pady=8)
        self.window_combo = ttk.Combobox(frame, width=50, state="readonly")
        self.window_combo.pack(side="left", padx=6, pady=6)
        ttk.Button(frame, text="Refresh", command=self._refresh_windows).pack(side="left", padx=6)

    def _refresh_windows(self) -> None:
        self._window_choices = window_picker.list_candidate_windows()
        labels = [f"{w['title']}  ({w['process'] or 'unknown'})" for w in self._window_choices]
        self.window_combo["values"] = labels
        target_proc = self.config_data.get("target_process")
        for idx, w in enumerate(self._window_choices):
            if target_proc and w["process"] == target_proc:
                self.window_combo.current(idx)
                return
        if labels:
            self.window_combo.current(0)

    # --- 2. Keyword ---
    def _build_keyword_section(self) -> None:
        frame = ttk.LabelFrame(self, text="2. Keyword to listen for")
        frame.pack(fill="x", padx=10, pady=8)
        self.keyword_var = tk.StringVar(value=self.config_data.get("keyword", "fish"))
        ttk.Entry(frame, textvariable=self.keyword_var, width=20).pack(side="left", padx=6, pady=6)
        ttk.Button(frame, text="Test keyword", command=self._test_keyword).pack(side="left", padx=6)
        self.test_label = ttk.Label(frame, text="")
        self.test_label.pack(side="left", padx=6)

    def _test_keyword(self) -> None:
        self.test_label.config(text="Listening for 5s...")
        threading.Thread(target=self._run_keyword_test, daemon=True).start()

    def _run_keyword_test(self) -> None:
        from . import listener as listener_mod
        from . import model_manager

        heard = {"text": None}

        def _on_detect(text):
            heard["text"] = text
            sounds.play_heard()

        try:
            model_path = model_manager.ensure_model()
            vl = listener_mod.VoiceListener(
                model_path,
                self.keyword_var.get(),
                device=self._selected_device(),
                on_detect=_on_detect,
            )
            vl.start()
            threading.Event().wait(5)
            vl.stop()
        except Exception as exc:  # pragma: no cover - surfaced to the user instead
            self.after(0, lambda: self._safe_update(lambda: self.test_label.config(text=f"Error: {exc}")))
            return
        msg = f'Heard: "{heard["text"]}"' if heard["text"] else "Didn't catch that - try again."
        self.after(0, lambda: self._safe_update(lambda: self.test_label.config(text=msg)))

    # --- 3. Key binding ---
    def _build_key_section(self) -> None:
        frame = ttk.LabelFrame(
            self, text="3. Key to send (must match your fishing addon's bound key)"
        )
        frame.pack(fill="x", padx=10, pady=8)
        self.key_display = tk.StringVar(value=self.config_data.get("key_display_name", "space"))
        ttk.Label(frame, textvariable=self.key_display, width=20).pack(side="left", padx=6, pady=6)
        ttk.Button(frame, text="Click, then press a key", command=self._capture_key).pack(
            side="left", padx=6
        )

    def _capture_key(self) -> None:
        self.key_display.set("Press a key now...")
        threading.Thread(target=self._run_key_capture, daemon=True).start()

    def _run_key_capture(self) -> None:
        result = keycapture.capture_next_key(timeout=10)
        if not result:
            fallback = self.config_data.get("key_display_name", "space")
            self.after(0, lambda: self._safe_update(lambda: self.key_display.set(fallback)))
            return
        self.config_data["key_scan_code"] = result["scan_code"]
        self.config_data["key_extended"] = result["extended"]
        self.config_data["key_display_name"] = result["name"]
        self.after(0, lambda: self._safe_update(lambda: self.key_display.set(result["name"])))

    # --- 4. Microphone ---
    def _build_mic_section(self) -> None:
        frame = ttk.LabelFrame(self, text="4. Microphone")
        frame.pack(fill="x", padx=10, pady=8)
        self.mic_combo = ttk.Combobox(frame, width=50, state="readonly")
        self.mic_combo.pack(side="left", padx=6, pady=6)

        devices = sd.query_devices()
        self._mic_choices = [
            (i, d["name"]) for i, d in enumerate(devices) if d.get("max_input_channels", 0) > 0
        ]
        self.mic_combo["values"] = [name for _, name in self._mic_choices]
        current = self.config_data.get("mic_device")
        selected = False
        for idx, (dev_id, _name) in enumerate(self._mic_choices):
            if dev_id == current:
                self.mic_combo.current(idx)
                selected = True
                break
        if not selected and self._mic_choices:
            self.mic_combo.current(0)

    def _selected_device(self):
        idx = self.mic_combo.current()
        if idx is None or idx < 0 or idx >= len(self._mic_choices):
            return None
        return self._mic_choices[idx][0]

    # --- Buttons ---
    def _build_buttons(self) -> None:
        frame = ttk.Frame(self)
        frame.pack(fill="x", padx=10, pady=10)
        ttk.Button(frame, text="Save", command=self._save).pack(side="right", padx=6)
        ttk.Button(frame, text="Cancel", command=self.destroy).pack(side="right")

    def _save(self) -> None:
        idx = self.window_combo.current()
        if 0 <= idx < len(self._window_choices):
            chosen = self._window_choices[idx]
            self.config_data["target_process"] = chosen["process"]
            self.config_data["target_title"] = chosen["title"]
        self.config_data["keyword"] = self.keyword_var.get().strip().lower() or "fish"
        self.config_data["mic_device"] = self._selected_device()
        self.config_data["setup_complete"] = True
        cfgmod.save_config(self.config_data)
        if self.on_save:
            self.on_save(self.config_data)
        self.destroy()
