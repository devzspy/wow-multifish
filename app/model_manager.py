"""Download and cache the small offline Vosk speech model on first run."""
import urllib.request
import zipfile
from pathlib import Path
from typing import Callable, Optional

from . import config as cfgmod
from .log import get_logger

MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
MODEL_FOLDER_NAME = "vosk-model-small-en-us-0.15"

log = get_logger()


def model_path() -> Path:
    return cfgmod.MODEL_DIR / MODEL_FOLDER_NAME


def model_ready() -> bool:
    return model_path().exists()


def download_model(progress_cb: Optional[Callable[[float], None]] = None) -> None:
    cfgmod.MODEL_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = cfgmod.MODEL_DIR / "model.zip"
    log.info("Downloading Vosk model from %s", MODEL_URL)
    with urllib.request.urlopen(MODEL_URL) as resp:
        total = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 256 * 1024
        with open(zip_path, "wb") as f:
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if progress_cb and total:
                    progress_cb(downloaded / total)
    log.info("Extracting Vosk model")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(cfgmod.MODEL_DIR)
    zip_path.unlink(missing_ok=True)
    log.info("Model ready at %s", model_path())


def ensure_model(progress_cb: Optional[Callable[[float], None]] = None) -> Path:
    if not model_ready():
        download_model(progress_cb)
    return model_path()
