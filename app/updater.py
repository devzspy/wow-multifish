"""Check GitHub for a newer release than the one we're running.

This only ever reads the public releases API and reports what it finds -
it never downloads or installs anything. The user decides whether to
update, same way they'd decide after seeing a "new version" notice from
any other app.
"""
import json
import urllib.request
from urllib.error import URLError

from .version import APP_VERSION

REPO = "devzspy/wow-multifish"
_API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
_TIMEOUT_SECONDS = 5


def _parse_version(tag: str) -> tuple:
    cleaned = tag.lstrip("vV")
    parts = []
    for piece in cleaned.split("."):
        try:
            parts.append(int(piece))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def check_for_update():
    """Return (latest_version, release_url) if a newer release exists,
    else None. Never raises - a network hiccup or rate limit just means
    no update is reported, rather than interrupting startup.
    """
    try:
        req = urllib.request.Request(
            _API_URL,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "WoWMultiFish",
            },
        )
        with urllib.request.urlopen(req, timeout=_TIMEOUT_SECONDS) as resp:
            data = json.load(resp)
    except (URLError, OSError, ValueError, TimeoutError):
        return None

    tag = data.get("tag_name", "")
    if not tag:
        return None
    html_url = data.get("html_url", f"https://github.com/{REPO}/releases/latest")

    if _parse_version(tag) > _parse_version(APP_VERSION):
        return tag.lstrip("vV"), html_url
    return None
