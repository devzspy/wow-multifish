"""One-shot "press a key to bind it" capture, used by the settings window.

This only runs while the settings dialog is open and waiting for the user to
press a key - it is not used for sending keys to the game (see keysender.py).
"""
import threading

import keyboard

# Names of keys whose hardware scan code needs the "extended" flag when it is
# later replayed with SendInput. Best-effort list covering the common ones.
_EXTENDED_NAMES = {
    "right alt",
    "right ctrl",
    "insert",
    "delete",
    "home",
    "end",
    "page up",
    "page down",
    "up",
    "down",
    "left",
    "right",
    "num lock",
    "print screen",
}


def _is_extended(name: str) -> bool:
    return (name or "").lower() in _EXTENDED_NAMES


def capture_next_key(timeout: float = 10.0) -> dict | None:
    """Block until a key is pressed (or timeout). Returns None on timeout."""
    result: dict = {}
    done = threading.Event()

    def _handler(event):
        if event.event_type == keyboard.KEY_DOWN:
            result["scan_code"] = event.scan_code
            result["name"] = event.name
            result["extended"] = _is_extended(event.name)
            done.set()
            return False

    hook = keyboard.hook(_handler)
    try:
        done.wait(timeout=timeout)
    finally:
        keyboard.unhook(hook)
    return result or None
