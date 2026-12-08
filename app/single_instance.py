"""Make sure only one copy of the app runs at a time.

Uses a named Win32 mutex rather than e.g. a lock file - the OS cleans it up
automatically if the process dies/crashes, so there's no stale-lock-file
edge case to handle.
"""
import ctypes

_MUTEX_NAME = "WoWMultiFish_SingleInstance_Lock"
_ERROR_ALREADY_EXISTS = 183

_mutex_handle = None  # kept alive for the process's lifetime; OS releases it on exit


def acquire() -> bool:
    """Try to become the one running instance.

    Returns False only when another instance is confirmed to hold the
    lock already. If mutex creation fails for some unrelated reason, we
    let the app start anyway rather than blocking it on an unenforceable
    check.
    """
    global _mutex_handle
    kernel32 = ctypes.windll.kernel32
    kernel32.SetLastError(0)
    handle = kernel32.CreateMutexW(None, False, _MUTEX_NAME)
    already_running = ctypes.GetLastError() == _ERROR_ALREADY_EXISTS
    if already_running:
        if handle:
            kernel32.CloseHandle(handle)
        return False
    _mutex_handle = handle
    return True


def notify_already_running() -> None:
    MB_ICONINFORMATION = 0x40
    MB_TOPMOST = 0x40000
    ctypes.windll.user32.MessageBoxW(
        0,
        "WoW MultiFish is already running.\n\n"
        "Check your system tray - right-click the icon for Settings, "
        "or Quit to close it first.",
        "WoW MultiFish",
        MB_ICONINFORMATION | MB_TOPMOST,
    )
