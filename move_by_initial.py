#!/usr/bin/env python3
"""
move_by_initial.py

Move every file with a given extension into a subdirectory named after the
file’s initial letter.  Non-matching files are left untouched.  Target
directories are created automatically if they don’t exist.

Examples
--------
$ python move_by_initial.py .txt
  a.txt  → a/a.txt
  b.txt  → b/b.txt
  z.md   (unchanged)

$ python move_by_initial.py .pdf
  Apple.pdf  → A/Apple.pdf
  banana.pdf → B/banana.pdf
"""

import argparse
import os
import shutil
from pathlib import Path


def move_by_initial(root: Path, ext: str, *, dry_run: bool = False) -> None:
    """
    Move all files ending with *ext* (case-insensitive) directly under *root*
    into sub-directories named after their first character.

    Parameters
    ----------
    root : Path
        Directory to scan (non-recursively).
    ext : str
        File extension to match, including the dot (e.g. '.txt').
    dry_run : bool
        If True, only print what *would* happen without moving anything.
    """
    ext = ext.lower()

    for item in root.iterdir():
        if item.is_file() and item.suffix.lower() == ext:
            target_dir: Path = root / item.name[0].upper()
            target_file: Path = target_dir / item.name

            if not dry_run:
                target_dir.mkdir(exist_ok=True)

            print(f"{item.relative_to(root)}  →  {target_file.relative_to(root)}")

            if not dry_run:
                shutil.move(str(item), str(target_file))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Move files into letter-named sub-directories by extension."
    )
    parser.add_argument(
        "extension",
        help="File extension to process (include the dot, e.g. .txt, .pdf)",
    )
    parser.add_argument(
        "root_directory",
        type=Path,
        nargs="?",
        default=Path.cwd(),
        help="Directory to scan (default: current directory)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show planned moves without executing them",
    )

    args = parser.parse_args()
    move_by_initial(args.root_directory, args.extension, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
