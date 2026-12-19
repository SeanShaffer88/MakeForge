# MakeForge

A small, fast, CLI-first project generator. It is a purpose-built slice of CMake and Cargo project setup: create a clean C++ (CMake) or Rust (Cargo) skeleton with one command, list the projects you have made, and check that a skeleton is still complete, without a GUI and without ceremony.

MakeForge writes plain text files only. It does not build the projects it creates; building stays with `cmake` and `cargo`, where it belongs. It has no runtime dependencies beyond Python itself.

## Install

```sh
pip install .
```

## Commands

### new — create a project

```sh
makeforge new hello-app                 # C++ / CMake layout (default)
makeforge new hello-app --lang rust     # Rust / Cargo layout
makeforge new hello-app --dir ~/code    # create it under ~/code instead
```

Project names may use letters, digits, hyphens, and underscores, and must start with a letter. For Rust, hyphens in the name become underscores in crate identifiers (`my-proj` is used as `my_proj` in code), while the package name keeps the hyphens.

`new` refuses to touch a target directory that already exists and is not empty. When it finishes, it prints the created file tree.

#### C++ layout (`--lang cpp`, the default)

```
hello-app/
  CMakeLists.txt            cmake_minimum_required 3.20, project(hello-app VERSION 0.1.0), C++17
  src/main.cpp              hello program that prints the name and version
  include/hello-app/version.hpp   version string header
  tests/test_version.cpp    assert-based test, wired with enable_testing + add_test
  .gitignore                build/
  README.md                 build and test steps
```

#### Rust layout (`--lang rust`)

```
hello-app/
  Cargo.toml                [package] name, version 0.1.0, edition 2021
  src/main.rs               hello program that prints the name and version
  src/lib.rs                a version() function
  tests/version.rs          one test for version()
  .gitignore                /target
  README.md                 build and test steps
```

### list — find generated projects

```sh
makeforge list
makeforge list ~/code
```

Scans a directory (default: the current directory) one level deep for generated projects: directories holding a `CMakeLists.txt` with a `project()` line, or a `Cargo.toml` with a `[package]` line. Prints a table with the project name, language, and version parsed from the file.

### check — verify a project

```sh
makeforge check hello-app
```

Checks that every expected file for the project's language is present, and that the name in `CMakeLists.txt` / `Cargo.toml` matches the directory name. Prints `OK` when the project is complete; otherwise it prints each problem and exits non-zero.

### info — tool details

```sh
makeforge info
```

Reports the MakeForge version and the supported languages.

## Global options

- `--quiet`: less output.

## Scope and safety notes

- Generator only. MakeForge never compiles, builds, or runs the projects it creates. Use `cmake` / `ctest` or `cargo` for that.
- It never overwrites an existing non-empty directory, and it never deletes anything.
- The only external effect is writing the new project's files.
- Errors are plain messages on stderr with a non-zero exit code. No tracebacks for expected failures, such as a bad project name or an existing directory.

## Design rules

- Small: one job, the first five minutes of a new project.
- Fast: plain file writes, no external tools invoked at all.
- Scriptable: tables on stdout, `--quiet`, non-zero exit codes, errors on stderr.

## License

MIT, copyright Sean Shaffer.

## Verify generated projects on Windows

MakeForge does not build projects itself. The Windows CI job builds a generated
C++ sample in Release with CMake and MSVC, runs its CTest test, and builds and
tests a generated Rust sample through Cargo. A deliberate version mismatch
must fail the C++ test even in Release, where C++ assert checks may be disabled.
