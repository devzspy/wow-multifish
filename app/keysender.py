"""Send a real hardware-style key press via SendInput + scan codes.

Uses KEYEVENTF_SCANCODE rather than a virtual-key code so this behaves like
an actual keypress at the OS level - the same mechanism macro pads and voice
tools (Talon, VoiceAttack) use, and reliable for games that read raw input.
"""
import ctypes
import time

user32 = ctypes.windll.user32

INPUT_KEYBOARD = 1
KEYEVENTF_SCANCODE = 0x0008
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_EXTENDEDKEY = 0x0001

PUL = ctypes.POINTER(ctypes.c_ulong)


class _KeyBdInput(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", PUL),
    ]


class _HardwareInput(ctypes.Structure):
    _fields_ = [
        ("uMsg", ctypes.c_ulong),
        ("wParamL", ctypes.c_short),
        ("wParamH", ctypes.c_ushort),
    ]


class _MouseInput(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", PUL),
    ]


class _InputUnion(ctypes.Union):
    _fields_ = [("ki", _KeyBdInput), ("mi", _MouseInput), ("hi", _HardwareInput)]


class _Input(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong), ("ii", _InputUnion)]


def _send_scan_code(scan_code: int, extended: bool, key_up: bool) -> None:
    flags = KEYEVENTF_SCANCODE
    if extended:
        flags |= KEYEVENTF_EXTENDEDKEY
    if key_up:
        flags |= KEYEVENTF_KEYUP
    extra = ctypes.pointer(ctypes.c_ulong(0))
    inner = _InputUnion()
    inner.ki = _KeyBdInput(0, scan_code, flags, 0, extra)
    packet = _Input(INPUT_KEYBOARD, inner)
    user32.SendInput(1, ctypes.pointer(packet), ctypes.sizeof(packet))


def press_key(scan_code: int, extended: bool = False, hold_seconds: float = 0.04) -> None:
    """Press and release a key, identified by its hardware scan code."""
    _send_scan_code(scan_code, extended, key_up=False)
    time.sleep(hold_seconds)
    _send_scan_code(scan_code, extended, key_up=True)
