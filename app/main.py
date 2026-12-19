"""Entry point: ties together the tray icon, settings window, model
download and the voice listener. Tkinter owns the main thread; the tray
icon and voice listener each run in their own background thread, and
anything that touches Tk widgets from those threads is marshalled back via
root.after(...)."""
import threading
import tkinter as tk
import webbrowser
from tkinter import messagebox

from . import config as cfgmod
from . import keysender
from . import model_manager
from . import updater
from . import window_guard
from .listener import VoiceListener
from .log import get_logger
from .lure_timer import LureTimer
from .main_window import MainWindow
from .recast_reminder import RecastReminder
from .settings_gui import SettingsWindow
from . import sounds
from . import speech
from .tray import TrayApp
from .version import APP_VERSION

log = get_logger()


class App:
    def __init__(self):
        self.config = cfgmod.load_config()
        self.root = tk.Tk()
        self.listener: VoiceListener | None = None
        self.lure_timer = LureTimer(on_expire=self._on_lure_expired)
        self.recast_reminder = RecastReminder(on_idle=self._on_recast_idle)
        self.tray = TrayApp(
            on_toggle_pause=self._toggle_pause,
            on_open_settings=self._open_settings_from_tray,
            on_show_window=self._show_window,
            on_quit=self._quit,
            on_check_updates=lambda: self._check_for_updates(silent=False),
        )
        self.main_window = MainWindow(
            self.root,
            self.config,
            on_toggle_pause=self._toggle_pause,
            on_open_settings=self._open_settings_from_tray,
        )

    def run(self) -> None:
        if not self.config.get("setup_complete"):
            self.root.after(100, self._first_run)
        else:
            self.root.after(100, self._ensure_model_and_start)
        self.root.after(3000, lambda: self._check_for_updates(silent=True))
        self.root.after(0, self._tick_lure_display)
        threading.Thread(target=self.tray.run, daemon=True).start()
        self.root.mainloop()

    # --- Lure timer display (main window's live countdown) ---
    def _tick_lure_display(self) -> None:
        self.main_window.set_lure_status(self.lure_timer.remaining_seconds())
        self.root.after(1000, self._tick_lure_display)

    # --- First run / settings ---
    def _first_run(self) -> None:
        messagebox.showinfo(
            "WoW MultiFish - Setup",
            "Let's set up your voice fishing key.\n\n"
            "1. Pick the WoW Forever window.\n"
            "2. Choose your keyword (default: fish).\n"
            "3. Press the same key you've bound as your fishing addon's "
            "Fishing Key.\n"
            "4. Pick your microphone.\n\n"
            "This first run also downloads a small (~40MB) offline speech "
            "model - nothing you say is ever sent anywhere.",
        )
        self._open_settings(after_save=self._ensure_model_and_start)

    def _open_settings_from_tray(self) -> None:
        self.root.after(0, lambda: self._open_settings(after_save=self._apply_live_config))

    def _open_settings(self, after_save=None) -> None:
        win = SettingsWindow(
            self.root, self.config, on_save=lambda cfg: self._on_settings_saved(cfg, after_save)
        )
        win.grab_set()

    def _on_settings_saved(self, cfg: dict, after_save) -> None:
        self.config = cfg
        self.main_window.set_config(cfg)
        if after_save:
            after_save()

    def _show_window(self) -> None:
        self.root.after(0, self.main_window.show)

    def _apply_live_config(self) -> None:
        if self.listener:
            self.listener.set_keyword(self.config["keyword"])

    # --- Model + listener lifecycle ---
    def _ensure_model_and_start(self) -> None:
        if self.listener:
            return  # already running, just reconfigured
        dialog = tk.Toplevel(self.root)
        dialog.title("WoW MultiFish")
        dialog.resizable(False, False)
        tk.Label(
            dialog, text="Preparing speech model (first run only)...", padx=24, pady=24
        ).pack()
        dialog.update()

        def _work():
            try:
                path = model_manager.ensure_model()
            except Exception as exc:
                log.exception("Model setup failed")
                self.root.after(0, lambda: self._model_failed(dialog, exc))
                return
            self.root.after(0, lambda: self._model_ready(dialog, path))

        threading.Thread(target=_work, daemon=True).start()

    def _model_failed(self, dialog: tk.Toplevel, exc: Exception) -> None:
        dialog.destroy()
        messagebox.showerror(
            "WoW MultiFish", f"Could not prepare the speech model:\n{exc}"
        )

    def _model_ready(self, dialog: tk.Toplevel, model_path) -> None:
        dialog.destroy()
        self._start_listener(model_path)

    def _start_listener(self, model_path) -> None:
        self.listener = VoiceListener(
            model_path,
            self.config["keyword"],
            device=self.config.get("mic_device"),
            on_detect=self._on_keyword_detected,
            on_status=self._on_listener_status,
            on_lure=self._on_lure_detected,
        )
        self.listener.start()

    # --- Listener callbacks (run on the listener's background thread) ---
    def _on_keyword_detected(self, text: str) -> None:
        log.info("Keyword matched in: %s", text)
        sounds.play_heard()
        self.recast_reminder.reset()
        if window_guard.is_target_foreground(
            self.config.get("target_process"), self.config.get("target_title")
        ):
            keysender.press_key(
                self.config["key_scan_code"], self.config.get("key_extended", False)
            )
            log.info("Sent key press (WoW Forever focused)")
        else:
            log.info("Ignored - WoW Forever is not the focused window")

    def _on_recast_idle(self) -> None:
        log.info("Keyword not heard in a while - reminding to recast")
        speech.say("Recast")

    # --- Lure timer (listener thread detects the command; the stdlib
    # Timer thread fires the expiry callback) ---
    def _on_lure_detected(self, minutes: int) -> None:
        if not window_guard.is_target_foreground(
            self.config.get("target_process"), self.config.get("target_title")
        ):
            log.info("Ignored lure command (%d min) - WoW Forever is not focused", minutes)
            return
        log.info("Lure timer started: %d minutes", minutes)
        sounds.play_heard()
        self.lure_timer.start(minutes)

    def _on_lure_expired(self) -> None:
        log.info("Lure timer expired")
        sounds.play_lure_expired()

    def _on_listener_status(self, status: str) -> None:
        self.root.after(0, lambda: self.tray.set_status(status))
        self.root.after(0, lambda: self.main_window.set_status(status))

    # --- Update check ---
    def _check_for_updates(self, *, silent: bool) -> None:
        threading.Thread(target=self._run_update_check, args=(silent,), daemon=True).start()

    def _run_update_check(self, silent: bool) -> None:
        result = updater.check_for_update()
        self.root.after(0, lambda: self._show_update_result(result, silent))

    def _show_update_result(self, result, silent: bool) -> None:
        if result:
            version, url = result
            if messagebox.askyesno(
                "WoW MultiFish - Update available",
                f"Version {version} is available (you're on {APP_VERSION}).\n\n"
                "Open the download page?",
            ):
                webbrowser.open(url)
        elif not silent:
            messagebox.showinfo("WoW MultiFish", f"You're up to date (v{APP_VERSION}).")

    # --- Tray actions ---
    def _toggle_pause(self) -> None:
        if not self.listener:
            return
        if self.listener.is_paused():
            self.listener.resume()
        else:
            self.listener.pause()
            self.recast_reminder.cancel()

    def _quit(self) -> None:
        if self.listener:
            self.listener.stop()
        self.lure_timer.cancel()
        self.recast_reminder.cancel()
        self.tray.stop()
        self.root.after(0, self.root.quit)


def main() -> None:
    from . import single_instance

    if not single_instance.acquire():
        single_instance.notify_already_running()
        return
    App().run()


if __name__ == "__main__":
    main()
