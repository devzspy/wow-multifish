"""Offline keyword spotting on the microphone, using a constrained Vosk grammar
so recognition is cheap (CPU-only, no GPU) and biased toward the one word we
care about rather than searching a full vocabulary.
"""
import json
import queue
import threading
import time
from pathlib import Path
from typing import Callable, Optional

import sounddevice as sd
from vosk import KaldiRecognizer, Model

from .log import get_logger

log = get_logger()

SAMPLE_RATE = 16000
TRIGGER_COOLDOWN_SECONDS = 1.0

# Fixed vocabulary for the lure-timer command ("lure five" / "lure ten") -
# not user-configurable like the fishing keyword, since it maps directly
# to the two buff durations fishing lures actually come in.
LURE_WORD = "lure"
LURE_MINUTES_BY_WORD = {"five": 5, "ten": 10}


class VoiceListener:
    def __init__(
        self,
        model_path: Path,
        keyword: str,
        device=None,
        on_detect: Optional[Callable[[str], None]] = None,
        on_status: Optional[Callable[[str], None]] = None,
        on_lure: Optional[Callable[[int], None]] = None,
    ):
        self.model = Model(str(model_path))
        self.keyword = keyword.lower().strip()
        self.device = device
        self.on_detect = on_detect
        self.on_status = on_status
        self.on_lure = on_lure

        self._stop_event = threading.Event()
        self._paused = threading.Event()
        self._audio_q: "queue.Queue[bytes]" = queue.Queue()
        self._thread: Optional[threading.Thread] = None
        self._last_trigger = 0.0
        self._last_lure_trigger = 0.0

    def set_keyword(self, keyword: str) -> None:
        self.keyword = keyword.lower().strip()

    def is_paused(self) -> bool:
        return self._paused.is_set()

    def pause(self) -> None:
        self._paused.set()
        if self.on_status:
            self.on_status("paused")

    def resume(self) -> None:
        self._paused.clear()
        if self.on_status:
            self.on_status("listening")

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()

    def _make_recognizer(self) -> KaldiRecognizer:
        words = {LURE_WORD, *LURE_MINUTES_BY_WORD.keys()}
        if self.keyword:
            words.add(self.keyword)
        grammar = json.dumps([*words, "[unk]"])
        return KaldiRecognizer(self.model, SAMPLE_RATE, grammar)

    def _audio_callback(self, indata, _frames, _time_info, status):
        if status:
            log.warning("Audio status: %s", status)
        self._audio_q.put(bytes(indata))

    def _run(self) -> None:
        rec = self._make_recognizer()
        try:
            with sd.RawInputStream(
                samplerate=SAMPLE_RATE,
                blocksize=8000,
                device=self.device,
                dtype="int16",
                channels=1,
                callback=self._audio_callback,
            ):
                if self.on_status:
                    self.on_status("listening")
                while not self._stop_event.is_set():
                    try:
                        data = self._audio_q.get(timeout=0.5)
                    except queue.Empty:
                        continue
                    if self._paused.is_set():
                        continue
                    if not rec.AcceptWaveform(data):
                        continue
                    text = json.loads(rec.Result()).get("text", "")
                    if text:
                        log.info("Recognized: %s", text)
                    words = text.split()
                    if self.keyword and self.keyword in words:
                        now = time.monotonic()
                        if now - self._last_trigger >= TRIGGER_COOLDOWN_SECONDS:
                            self._last_trigger = now
                            if self.on_detect:
                                self.on_detect(text)
                    if LURE_WORD in words and self.on_lure:
                        minutes = next(
                            (m for w, m in LURE_MINUTES_BY_WORD.items() if w in words), None
                        )
                        if minutes:
                            now = time.monotonic()
                            if now - self._last_lure_trigger >= TRIGGER_COOLDOWN_SECONDS:
                                self._last_lure_trigger = now
                                self.on_lure(minutes)
        except Exception:
            log.exception("Voice listener crashed")
            if self.on_status:
                self.on_status("error")
