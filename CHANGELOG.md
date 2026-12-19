# Changelog

## [Unreleased]

## [1.0.1] - 2026-12-19

### Fixed
- Generated C++ Release tests still detect version mismatches with assertions disabled.
- Generated Rust tests import hyphenated crate names correctly.
- Re-running a release leaves its published archive untouched.

### Verified
- CMake/CTest Release and Cargo tests run on native Windows CI.

## [1.0.0] - 2026-12-18

### Added
- `new` command: generate a project skeleton in the current directory (or `--dir PATH`), print the created file tree, and refuse any target that already exists and is not empty.
- C++ layout (`--lang cpp`, the default): CMakeLists.txt (cmake_minimum_required 3.20, project name with version 0.1.0, C++17, executable from src/main.cpp, enable_testing with one add_test), src/main.cpp hello program, include/<name>/version.hpp version header, tests/test_version.cpp assert-based test, .gitignore with build/, and a project README.md.
- Rust layout (`--lang rust`): Cargo.toml (package name, version 0.1.0, edition 2021), src/main.rs hello program, src/lib.rs with a version function, tests/version.rs with one test, .gitignore with /target, and a project README.md.
- Project name validation: letters, digits, hyphens, and underscores only, starting with a letter; hyphens convert to underscores in Rust and C++ identifiers where needed.
- `list` command: scan a directory for generated projects (CMakeLists.txt with a project() line, or Cargo.toml with a [package] line) and print a name / lang / version table parsed from the files.
- `check` command: verify a generated project has every expected file for its language and that the name in CMakeLists.txt / Cargo.toml matches the directory name; prints OK or the problems found, with a non-zero exit when problems exist.
- `info` command: report the tool version and the supported languages.
- Safety by design: no overwriting of existing non-empty directories, and no deleting of anything, anywhere in the tool.
- Global `--quiet`.
- Plain errors on stderr with non-zero exit codes; no tracebacks for expected errors.
- Python standard library only at runtime; generation is plain file writes, with no cmake or cargo binary needed.

### Changed
-

### Deprecated
-

### Removed
-

### Fixed
-

### Security
-
