"""Foreground-window checks, so the app only ever acts while WoW is focused."""
import ctypes
from ctypes import wintypes

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


def process_name_for_pid(pid: int) -> str | None:
    if not pid:
        return None
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return None
    try:
        buf_len = wintypes.DWORD(260)
        buf = ctypes.create_unicode_buffer(260)
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(buf_len)):
            return buf.value.split("\\")[-1]
    finally:
        kernel32.CloseHandle(handle)
    return None


def get_foreground_window_title() -> str:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return ""
    length = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    return buf.value


def get_foreground_process_name() -> str | None:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return process_name_for_pid(pid.value)


def is_target_foreground(target_process: str | None, target_title: str | None) -> bool:
    """True if the configured WoW window is the one currently focused.

    Matches by process name first (more stable - the window title changes
    with character/zone), falling back to a title substring if we never
    managed to resolve a process name for the saved target.
    """
    if target_process:
        proc = get_foreground_process_name()
        return bool(proc) and proc.lower() == target_process.lower()
    if target_title:
        title = get_foreground_window_title()
        return target_title.lower() in title.lower()
    return False
