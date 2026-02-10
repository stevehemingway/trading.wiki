#!/usr/bin/env python3
"""
Move all .m4 and .md files from single-character subdirectories
of the 'short' directory into the 'short' directory itself.
"""

import shutil
from pathlib import Path

def unify_files(root: Path, extensions: tuple[str, ...] = (".m4", ".md")) -> None:
    """
    Move files matching any of the given extensions from immediate
    single-character subdirectories into the root directory.
    Existing files in the root will be overwritten without warning.
    """
    # Collect every file we intend to move first, so we can report collisions
    moves: list[tuple[Path, Path]] = []

    for subdir in root.iterdir():
        if not subdir.is_dir():
            continue
        # Only process directories whose name is exactly one character
        if len(subdir.name) != 1:
            continue

        for ext in extensions:
            for file in subdir.glob(f"*{ext}"):
                destination = root / file.name
                moves.append((file, destination))

    # Perform the moves
    for src, dst in moves:
        shutil.move(str(src), str(dst))

def main() -> None:
    unify_files(Path("short"))

if __name__ == "__main__":
    main()
