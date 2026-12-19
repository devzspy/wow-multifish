"""Audio feedback for voice recognition - a short beep whenever the keyword
is heard, so the player can tell "heard but missed the fish" apart from
"never heard at all" instead of guessing. Also the lure-timer expiry
alert, a distinctly different sound so it can't be confused with that
same confirmation beep.

Uses the stdlib winsound module - no sound files or extra dependencies.
"""
import threading
import winsound

_HEARD_FREQUENCY_HZ = 1200
_HEARD_DURATION_MS = 120

_LURE_EXPIRED_FREQUENCY_HZ = 600
_LURE_EXPIRED_DURATION_MS = 250
_LURE_EXPIRED_REPEATS = 3


def play_heard() -> None:
    """Confirmation beep: the keyword (or a voice command) was recognized.

    Runs on its own short-lived thread - winsound.Beep blocks for its
    duration, and this must never stall the voice-recognition loop that
    triggers it.
    """
    threading.Thread(target=_beep, daemon=True).start()


def play_lure_expired() -> None:
    """Alert: a lure buff timer ran out - time to reapply it.

    Lower-pitched and repeated, deliberately unlike the short "heard"
    beep so the two can't be mistaken for each other.
    """
    threading.Thread(target=_lure_expired_beep, daemon=True).start()


def _beep() -> None:
    try:
        winsound.Beep(_HEARD_FREQUENCY_HZ, _HEARD_DURATION_MS)
    except Exception:
        pass


def _lure_expired_beep() -> None:
    try:
        for _ in range(_LURE_EXPIRED_REPEATS):
            winsound.Beep(_LURE_EXPIRED_FREQUENCY_HZ, _LURE_EXPIRED_DURATION_MS)
    except Exception:
        pass
