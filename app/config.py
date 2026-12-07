"""User config: load/save a small JSON file in the user's AppData folder."""
import json
import os
from pathlib import Path

APP_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "WoWMultiFish"
CONFIG_PATH = APP_DIR / "config.json"
MODEL_DIR = APP_DIR / "model"
LOG_PATH = APP_DIR / "app.log"

# Space bar, Set 1 scan code - sensible default since it matches Forever
# Fishing's own default Fishing Key.
DEFAULT_CONFIG = {
    "keyword": "fish",
    "key_scan_code": 0x39,
    "key_extended": False,
    "key_display_name": "space",
    "target_process": None,
    "target_title": None,
    "mic_device": None,
    "setup_complete": False,
}


def load_config() -> dict:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            merged = DEFAULT_CONFIG.copy()
            merged.update(data)
            return merged
        except (json.JSONDecodeError, OSError):
            pass
    return DEFAULT_CONFIG.copy()


def save_config(config: dict) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
