"""Info: tool version and supported languages."""

from __future__ import annotations

from .. import __version__
from ..core import LANGUAGES


def run() -> None:
    print(f"makeforge {__version__}")
    print("languages: " + ", ".join(LANGUAGES))
    print("cpp: CMake project (CMakeLists.txt, src/main.cpp, one ctest test)")
    print("rust: Cargo project (Cargo.toml, src/main.rs, src/lib.rs, one test)")
