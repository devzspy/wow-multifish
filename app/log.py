"""Rotating file logger. No console output - the packaged app runs windowed."""
import logging
from logging.handlers import RotatingFileHandler

from . import config as cfgmod

_logger = None


def get_logger() -> logging.Logger:
    global _logger
    if _logger is not None:
        return _logger

    cfgmod.APP_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("wowmultifish")
    logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(
        cfgmod.LOG_PATH, maxBytes=1_000_000, backupCount=2, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    _logger = logger
    return logger
