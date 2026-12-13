"""Refuse world packages that contain content which must never be published.

Some third-party content is licensed for the owner's own world only (for example the bought
3DCADBrowser Munich model, see sixpack-ride: UE5-Test/corridor/extra_munich3d/LIESMICH.md).
All of it lives in Unreal folders whose names contain one of MARKERS. Package names appear as plain
text in the .pak / .utoc directory index, so a byte search finds them.
"""
from pathlib import Path

MARKERS = [b"Extra_Munich3D"]
CHUNK = 8 * 1024 * 1024


def find_blocked(path: Path) -> str | None:
    """Return the first marker found in the file, or None."""
    keep = max(len(m) for m in MARKERS) - 1
    tail = b""
    with open(path, "rb") as f:
        while True:
            block = f.read(CHUNK)
            if not block:
                return None
            data = tail + block
            for m in MARKERS:
                if m in data:
                    return m.decode()
            tail = data[-keep:]
