"""System tray icon - the only place the user gets live status, since the
game itself has no way to show it (see README / plan notes on Lua sandboxing)."""
import pystray
from PIL import Image, ImageDraw


def _make_icon_image(color) -> Image.Image:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((4, 4, 60, 60), fill=color)
    draw.ellipse((20, 22, 32, 34), fill=(255, 255, 255, 255))
    return img


_ICONS = {
    "listening": _make_icon_image((46, 160, 67, 255)),
    "paused": _make_icon_image((150, 150, 150, 255)),
    "error": _make_icon_image((200, 60, 60, 255)),
}

_LABELS = {
    "listening": "Listening",
    "paused": "Paused",
    "error": "Error - check log",
}


class TrayApp:
    def __init__(
        self,
        on_toggle_pause,
        on_open_settings,
        on_show_window,
        on_quit,
        on_check_updates,
    ):
        self.on_toggle_pause = on_toggle_pause
        self.on_open_settings = on_open_settings
        self.on_show_window = on_show_window
        self.on_quit = on_quit
        self.on_check_updates = on_check_updates
        self.status = "listening"
        self.icon = pystray.Icon(
            "wowmultifish",
            _ICONS[self.status],
            "WoW MultiFish - Listening",
            menu=self._build_menu(),
        )

    def _build_menu(self) -> pystray.Menu:
        return pystray.Menu(
            pystray.MenuItem(
                "Show window", lambda icon, item: self.on_show_window(), default=True
            ),
            pystray.MenuItem(
                lambda item: "Resume listening" if self.status == "paused" else "Pause listening",
                lambda icon, item: self.on_toggle_pause(),
            ),
            pystray.MenuItem("Settings...", lambda icon, item: self.on_open_settings()),
            pystray.MenuItem(
                "Check for updates...", lambda icon, item: self.on_check_updates()
            ),
            pystray.MenuItem("Quit", lambda icon, item: self.on_quit()),
        )

    def set_status(self, status: str) -> None:
        self.status = status
        self.icon.icon = _ICONS.get(status, _ICONS["listening"])
        self.icon.title = f"WoW MultiFish - {_LABELS.get(status, status)}"
        self.icon.update_menu()

    def run(self) -> None:
        self.icon.run()

    def stop(self) -> None:
        self.icon.stop()
