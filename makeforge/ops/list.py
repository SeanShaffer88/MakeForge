"""List: find generated projects under a directory."""

from __future__ import annotations

from pathlib import Path

from ..core import detect_project, print_table
from ..errors import MakeForgeError


def run(directory: str) -> None:
    root = Path(directory)
    if not root.is_dir():
        raise MakeForgeError(f"not a directory: {root}")
    rows = []
    for child in sorted(root.iterdir()):
        if not child.is_dir():
            continue
        found = detect_project(child)
        if found:
            rows.append(found)
    if not rows:
        print("no projects found")
        return
    print_table(("NAME", "LANG", "VERSION"), rows)
