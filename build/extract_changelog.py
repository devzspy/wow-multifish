"""Pull one version's section out of CHANGELOG.md, for use as GitHub
release notes - keeps the changelog as the single source of truth
instead of writing release notes twice.

Usage:
    python build/extract_changelog.py 1.0.0
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def extract(version: str) -> str:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    pattern = rf"^## \[{re.escape(version)}\].*?\n(.*?)(?=^## \[|\Z)"
    match = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    if not match:
        return "See CHANGELOG.md for details."
    return match.group(1).strip()


if __name__ == "__main__":
    print(extract(sys.argv[1]))
