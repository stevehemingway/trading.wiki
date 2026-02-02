#!/usr/bin/env python3
"""
Convert every regular file in a directory to UTF-8 encoding,
whatever the original encoding was.  Files are modified in place.

Usage:
    python convert_to_utf8.py /some/dir
"""
import os
import sys
import chardet               # fallback detector
from pathlib import Path

def to_utf8(path: Path) -> None:
    """
    Read the file, detect encoding, re-write as UTF-8.
    """
    raw = path.read_bytes()
    if not raw:               # empty file
        return

    # let Python try first (cheap & fast)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        # ask chardet
        guess = chardet.detect(raw)
        enc = (guess["encoding"] or "latin1").lower()
        if enc in {"ascii", "utf-8"}:
            text = raw.decode("utf-8")
        else:
            text = raw.decode(enc)
    else:
        # already utf-8 or pure ascii
        return

    # write back as UTF-8
    path.write_text(text, encoding="utf-8")

def main(root: str) -> None:
    root_path = Path(root).expanduser().resolve()
    if not root_path.is_dir():
        sys.exit(f"{root_path} is not a directory")

    for p in root_path.rglob("*"):
        if p.is_file():
            try:
                to_utf8(p)
                print(f"fixed: {p}")
            except Exception as exc:        # noqa: BLE001
                print(f"skip:  {p}  ({exc})")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python convert_to_utf8.py <directory>")
    main(sys.argv[1])
