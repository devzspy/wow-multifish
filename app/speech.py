"""Spoken voice prompts (not just a beep) via Windows' built-in
System.Speech text-to-speech - no extra Python dependency or bundled
audio file, just the OS's own speech engine, invoked through PowerShell.
"""
import subprocess
import threading

_CREATE_NO_WINDOW = 0x08000000
_SPEAK_SCRIPT = (
    "Add-Type -AssemblyName System.Speech; "
    "(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak($args[0])"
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
        subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", _SPEAK_SCRIPT, phrase],
            creationflags=_CREATE_NO_WINDOW,
            check=False,
            timeout=10,
        )
    except Exception:
        pass
