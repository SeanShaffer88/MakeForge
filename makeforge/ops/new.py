"""New: generate a project skeleton. Never overwrites existing work."""

from __future__ import annotations

from pathlib import Path

from ..core import files_for, validate_name
from ..errors import MakeForgeError


def run(name: str, lang: str, parent: str | None, quiet: bool) -> None:
    validate_name(name)
    base = Path(parent) if parent else Path.cwd()
    target = base / name
    if target.exists():
        if not target.is_dir():
            raise MakeForgeError(f"{target} already exists and is not a directory")
        if any(target.iterdir()):
            raise MakeForgeError(
                f"{target} already exists and is not empty; refusing to overwrite"
            )
    files = files_for(lang, name)
    for rel in sorted(files):
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(files[rel], encoding="utf-8")
    if quiet:
        return
    print(f"created {lang} project {name} in {target}")
    print(f"{name}/")
    for rel in sorted(files):
        print(f"  {rel}")
