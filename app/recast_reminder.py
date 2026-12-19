"""Nags the player to recast if the fishing keyword hasn't been heard in
a while - likely means the bobber already expired without a bite, so a
spoken reminder beats silently sitting idle. The countdown is measured
from the last time the keyword was heard (via reset()), not from when
listening started, since there's nothing to recast until the player has
cast at least once.
"""
import threading
from typing import Callable, Optional

IDLE_SECONDS = 32.0


class RecastReminder:
    def __init__(self, on_idle: Optional[Callable[[], None]] = None, idle_seconds: float = IDLE_SECONDS):
        self.on_idle = on_idle
        self.idle_seconds = idle_seconds
        self._timer: Optional[threading.Timer] = None
        self._lock = threading.Lock()

    def reset(self) -> None:
        """Restart the idle countdown - call every time the keyword is heard."""
        with self._lock:
            self._reschedule()

    def cancel(self) -> None:
        with self._lock:
            if self._timer:
                self._timer.cancel()
                self._timer = None

    def _reschedule(self) -> None:
        if self._timer:
            self._timer.cancel()
        self._timer = threading.Timer(self.idle_seconds, self._fire)
        self._timer.daemon = True
        self._timer.start()

    def _fire(self) -> None:
        with self._lock:
            # Keep nagging every idle_seconds until the player casts again.
            self._reschedule()
        if self.on_idle:
            self.on_idle()
