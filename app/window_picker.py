"""Enumerate open top-level windows, for the settings window picker."""
import ctypes
from ctypes import wintypes

from . import window_guard

user32 = ctypes.windll.user32

_EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)


def list_candidate_windows() -> list[dict]:
    """Return [{"title": ..., "process": ...}] for visible, titled windows."""
    results: list[dict] = []
    seen_titles = set()

    def _callback(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if not title or title in seen_titles:
            return True
        seen_titles.add(title)

        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        process = window_guard.process_name_for_pid(pid.value)
        results.append({"title": title, "process": process})
        return True

    user32.EnumWindows(_EnumWindowsProc(_callback), 0)
    return results
