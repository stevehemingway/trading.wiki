#!/usr/bin/env python3
"""
Merge markdown files from the 'short' directory into the 'stocks' directory.

All .md files under 'short' are moved into 'stocks' by basename, appending
their content to any existing file with the same name. .m4 files under 'short'
are deleted because they are redundant.
"""

from pathlib import Path

SHORT_DIR_NAME = "short"
STOCKS_DIR_NAME = "stocks"


def merge_short_into_stocks(root: Path) -> None:
    short_dir = root / SHORT_DIR_NAME
    stocks_dir = root / STOCKS_DIR_NAME

    if not short_dir.is_dir() or not stocks_dir.is_dir():
        print(f"Expected both '{SHORT_DIR_NAME}' and '{STOCKS_DIR_NAME}' directories under {root}")
        return

    # Gather all .md files recursively under short/
    md_files = sorted(short_dir.rglob("*.md"))

    for src in md_files:
        dest = stocks_dir / src.name

        # Read source content before deleting anything
        content = src.read_text(encoding="utf-8")

        if dest.exists():
            # Merge by appending. Ensure there's a newline separator if needed.
            existing = dest.read_text(encoding="utf-8")
            if existing and not existing.endswith("\n"):
                existing += "\n"
            combined = existing + content
            dest.write_text(combined, encoding="utf-8")
        else:
            # Move the content without leaving a copy in short/
            dest.write_text(content, encoding="utf-8")

        # Remove the source .md file and any empty parent directories
        src.unlink()
        parent = src.parent
        while parent != short_dir and parent != root:
            try:
                parent.rmdir()
            except OSError:
                break
            parent = parent.parent

    # Delete all .m4 files under short/ (redundant)
    for m4_file in sorted(short_dir.rglob("*.m4")):
        m4_file.unlink()
        parent = m4_file.parent
        while parent != short_dir and parent != root:
            try:
                parent.rmdir()
            except OSError:
                break
            parent = parent.parent


def main() -> None:
    merge_short_into_stocks(Path("."))


if __name__ == "__main__":
    main()
