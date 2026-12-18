"""Check: verify a generated project is complete and consistent."""

from __future__ import annotations

from pathlib import Path

from ..core import detect_project, expected_files
from ..errors import MakeForgeError


def run(directory: str) -> int:
    root = Path(directory)
    if not root.exists():
        raise MakeForgeError(f"no such directory: {root}")
    if not root.is_dir():
        raise MakeForgeError(f"not a directory: {root}")
    found = detect_project(root)
    if found is None:
        print(
            f"{root}: not a generated project "
            "(no CMakeLists.txt project() or Cargo.toml [package])"
        )
        return 1
    name, lang, version = found
    problems = []
    for rel in expected_files(lang, name):
        if not (root / rel).is_file():
            problems.append(f"missing file: {rel}")
    if name != root.name:
        problems.append(
            f"name mismatch: project name is {name}, directory is {root.name}"
        )
    if problems:
        print(f"{root}: problems found")
        for problem in problems:
            print(f"  {problem}")
        return 1
    print(f"OK: {name} ({lang}, version {version})")
    return 0
