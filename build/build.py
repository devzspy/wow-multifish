"""Build a standalone Windows .exe with PyInstaller.

Run from anywhere:
    python build/build.py

Output lands in dist/WoWMultiFish.exe
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--name",
        "WoWMultiFish",
        "--onefile",
        "--windowed",
        # vosk and sounddevice both ship native binaries (libvosk / portaudio)
        # that PyInstaller's import analysis doesn't pick up on its own.
        "--collect-all",
        "vosk",
        "--collect-data",
        "sounddevice",
        "--distpath",
        str(ROOT / "dist"),
        "--workpath",
        str(ROOT / "build" / "work"),
        "--specpath",
        str(ROOT / "build"),
        str(ROOT / "run.py"),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT)


if __name__ == "__main__":
    main()
