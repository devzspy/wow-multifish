"""Spoken voice prompts (not just a beep) via Windows' built-in
System.Speech text-to-speech - no extra Python dependency or bundled
audio file, just the OS's own speech engine, invoked through PowerShell.
"""
import subprocess
import threading

from .log import get_logger

log = get_logger()

_CREATE_NO_WINDOW = 0x08000000
# Wrapped in a script block (`& { ... }`) so the trailing argument is
# passed in as $args - plain `-Command "...$args[0]" phrase` appends
# "phrase" as literal script text instead and fails to parse.
_SPEAK_SCRIPT = (
    "& { Add-Type -AssemblyName System.Speech; "
    "(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak($args[0]) }"
)


def say(phrase: str) -> None:
    """Speak a short phrase aloud.

    Runs on its own thread - this shells out to PowerShell, which takes a
    moment to start and to finish speaking, and must never stall the
    voice-recognition loop that triggers it.
    """
    threading.Thread(target=_speak, args=(phrase,), daemon=True).start()


def _speak(phrase: str) -> None:
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", _SPEAK_SCRIPT, phrase],
            creationflags=_CREATE_NO_WINDOW,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode != 0:
            log.warning("Text-to-speech failed (exit %s): %s", result.returncode, result.stderr.strip())
    except Exception:
        log.exception("Text-to-speech failed")
