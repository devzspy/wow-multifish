"""Load the CHANGELOG.md bundled with the app, for the in-app "What's
new" viewer (see changelog_window.py). Same file is PyInstaller's
--add-data target and the one at the repo root, so there's one source
of truth whether running from source or from the packaged exe."""
import sys
from pathlib import Path


def _changelog_path() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent
    return base / "CHANGELOG.md"


def read_changelog() -> str:
    try:
        return _changelog_path().read_text(encoding="utf-8")
    except OSError:
        return "Changelog not available."
