"""Tracks the fishing lure buff's countdown so the app can alert the
player when it's about to run out - WoW itself can't be queried for this
from outside the game, so the app just tracks the duration it was told
(5 or 10 minutes) from when the "lure five"/"lure ten" command was heard.
"""
import threading
import time
from typing import Callable, Optional


class LureTimer:
    def __init__(self, on_expire: Optional[Callable[[], None]] = None):
        self.on_expire = on_expire
        self._timer: Optional[threading.Timer] = None
        self._end_time: Optional[float] = None  # time.monotonic() deadline
        self._lock = threading.Lock()

    def start(self, minutes: int) -> None:
        """Start (or restart) the countdown for a freshly-applied lure."""
        with self._lock:
            if self._timer:
                self._timer.cancel()
            self._end_time = time.monotonic() + minutes * 60
            self._timer = threading.Timer(minutes * 60, self._expire)
            self._timer.daemon = True
            self._timer.start()

    def cancel(self) -> None:
        with self._lock:
            if self._timer:
                self._timer.cancel()
                self._timer = None
            self._end_time = None

    def remaining_seconds(self) -> Optional[float]:
        """Seconds left on the countdown, or None if no lure is active -
        for the main window's live display."""
        with self._lock:
            if self._end_time is None:
                return None
            return max(0.0, self._end_time - time.monotonic())

    def _expire(self) -> None:
        with self._lock:
            self._end_time = None
        if self.on_expire:
            self.on_expire()
