"""Audio feedback for voice recognition - a short beep whenever the keyword
is heard, so the player can tell "heard but missed the fish" apart from
"never heard at all" instead of guessing.

Uses the stdlib winsound module - no sound files or extra dependencies.
"""
import threading
import winsound

_HEARD_FREQUENCY_HZ = 1200
_HEARD_DURATION_MS = 120


def play_heard() -> None:
    """Confirmation beep: the keyword was recognized.

    Runs on its own short-lived thread - winsound.Beep blocks for its
    duration, and this must never stall the voice-recognition loop that
    triggers it.
    """
    threading.Thread(target=_beep, daemon=True).start()


def _beep() -> None:
    try:
        winsound.Beep(_HEARD_FREQUENCY_HZ, _HEARD_DURATION_MS)
    except Exception:
        pass
