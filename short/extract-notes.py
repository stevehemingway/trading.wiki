#!/usr/bin/env python3
"""
Extract text content from <note> tags, discarding everything else.
Writes one long line per note to stdout.
"""

import re
import sys
from pathlib import Path

NOTE_RE = re.compile(r"<note>(.*?)</note>", re.DOTALL | re.IGNORECASE)


def extract_notes(text: str) -> list[str]:
    """Return list of note contents; each note is returned as one long line."""
    notes = []
    for match in NOTE_RE.finditer(text):
        # Remove internal newlines/spaces and strip surrounding whitespace
        raw = match.group(1).replace("\n", " ").replace("\r", " ").strip()
        # Collapse multiple spaces
        cleaned = re.sub(r"\s{2,}", " ", raw)
        notes.append(cleaned)
    return notes


def main() -> None:
    # Accept filename as first argument or fall back to stdin
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
        text = path.read_text(encoding="utf-8")
        # print(text)
    else:
        text = sys.stdin.read()

    for line in extract_notes(text):
        print(line)


if __name__ == "__main__":
    main()
