"""MakeForge tests: pure file generation, no cmake or cargo needed."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from makeforge import cli

ROOT = Path(__file__).resolve().parent.parent

CPP_FILES = [
    "CMakeLists.txt",
    "src/main.cpp",
    "include/{name}/version.hpp",
    "tests/test_version.cpp",
    ".gitignore",
    "README.md",
]

RUST_FILES = [
    "Cargo.toml",
    "src/main.rs",
    "src/lib.rs",
    "tests/version.rs",
    ".gitignore",
    "README.md",
]


@pytest.fixture()
def workdir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


# ---------------------------------------------------------------------------
# new: cpp
# ---------------------------------------------------------------------------

def test_new_cpp_layout(workdir):
    assert cli.main(["new", "alpha"]) == 0
    proj = workdir / "alpha"
    for rel in CPP_FILES:
        assert (proj / rel.format(name="alpha")).is_file(), rel
    cmake = (proj / "CMakeLists.txt").read_text()
    assert "project(alpha VERSION 0.1.0" in cmake
    assert "cmake_minimum_required(VERSION 3.20)" in cmake
    assert "CMAKE_CXX_STANDARD 17" in cmake
    assert "add_test" in cmake
    hpp = (proj / "include/alpha/version.hpp").read_text()
    assert '"0.1.0"' in hpp
    main_cpp = (proj / "src/main.cpp").read_text()
    assert "alpha" in main_cpp
    assert (proj / ".gitignore").read_text() == "build/\n"
    test_source = (proj / "tests/test_version.cpp").read_text()
    assert "if (actual !=" in test_source and "return 1;" in test_source
    assert "#include <cassert>" not in test_source


def test_new_cpp_prints_tree(workdir, capsys):
    assert cli.main(["new", "alpha"]) == 0
    out = capsys.readouterr().out
    assert "alpha" in out
    assert "CMakeLists.txt" in out


def test_new_dir_option(workdir):
    dest = workdir / "elsewhere"
    dest.mkdir()
    assert cli.main(["new", "alpha", "--dir", str(dest)]) == 0
    assert (dest / "alpha" / "CMakeLists.txt").is_file()


# ---------------------------------------------------------------------------
# new: rust
# ---------------------------------------------------------------------------

def test_new_rust_layout(workdir):
    assert cli.main(["new", "beta", "--lang", "rust"]) == 0
    proj = workdir / "beta"
    for rel in RUST_FILES:
        assert (proj / rel).is_file(), rel
    cargo = (proj / "Cargo.toml").read_text()
    assert "[package]" in cargo
    assert 'name = "beta"' in cargo
    assert 'version = "0.1.0"' in cargo
    assert 'edition = "2021"' in cargo
    lib = (proj / "src/lib.rs").read_text()
    assert '"0.1.0"' in lib
    assert (proj / ".gitignore").read_text() == "/target\n"


def test_new_rust_hyphen_name_uses_underscores_in_code(workdir):
    assert cli.main(["new", "my-proj", "--lang", "rust"]) == 0
    proj = workdir / "my-proj"
    assert 'name = "my-proj"' in (proj / "Cargo.toml").read_text()
    assert "my_proj::version()" in (proj / "src/main.rs").read_text()
    assert "my_proj::version()" in (proj / "tests/version.rs").read_text()


def test_new_cpp_hyphen_name(workdir):
    assert cli.main(["new", "my-proj"]) == 0
    proj = workdir / "my-proj"
    assert (proj / "include/my-proj/version.hpp").is_file()
    assert "namespace my_proj" in (proj / "include/my-proj/version.hpp").read_text()


# ---------------------------------------------------------------------------
# new: validation and refusal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad", ["1abc", "_lead", "bad name",
                                 "bad.name", "bad/name", "", "a b", "no!"])
def test_new_bad_names_refused(workdir, bad):
    assert cli.main(["new", bad]) == 1
    assert not (workdir / bad).exists() if bad else True


def test_new_refuses_existing_nonempty_dir(workdir):
    proj = workdir / "alpha"
    proj.mkdir()
    (proj / "keep.txt").write_text("mine")
    assert cli.main(["new", "alpha"]) == 1
    assert (proj / "keep.txt").read_text() == "mine"
    assert not (proj / "CMakeLists.txt").exists()


def test_new_refuses_second_run(workdir):
    assert cli.main(["new", "alpha"]) == 0
    assert cli.main(["new", "alpha"]) == 1


def test_new_allows_existing_empty_dir(workdir):
    (workdir / "alpha").mkdir()
    assert cli.main(["new", "alpha"]) == 0
    assert (workdir / "alpha" / "CMakeLists.txt").is_file()


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------

def test_list_finds_both_projects(workdir, capsys):
    assert cli.main(["new", "alpha"]) == 0
    assert cli.main(["new", "beta", "--lang", "rust"]) == 0
    (workdir / "random").mkdir()
    capsys.readouterr()
    assert cli.main(["list", str(workdir)]) == 0
    out = capsys.readouterr().out
    lines = {ln.split()[0]: ln for ln in out.splitlines() if ln.strip()}
    assert "alpha" in lines and "cpp" in lines["alpha"]
    assert "0.1.0" in lines["alpha"]
    assert "beta" in lines and "rust" in lines["beta"]
    assert "0.1.0" in lines["beta"]
    assert "random" not in lines


def test_list_empty_dir(workdir, capsys):
    assert cli.main(["list", str(workdir)]) == 0
    assert "no projects found" in capsys.readouterr().out


def test_list_missing_dir_errors(workdir):
    assert cli.main(["list", str(workdir / "nope")]) == 1


# ---------------------------------------------------------------------------
# check
# ---------------------------------------------------------------------------

def test_check_good_cpp(workdir, capsys):
    assert cli.main(["new", "alpha"]) == 0
    assert cli.main(["check", str(workdir / "alpha")]) == 0
    assert "OK" in capsys.readouterr().out


def test_check_good_rust(workdir, capsys):
    assert cli.main(["new", "beta", "--lang", "rust"]) == 0
    assert cli.main(["check", str(workdir / "beta")]) == 0
    assert "OK" in capsys.readouterr().out


def test_check_broken_project_fails(workdir, capsys):
    assert cli.main(["new", "alpha"]) == 0
    (workdir / "alpha" / "src" / "main.cpp").unlink()
    capsys.readouterr()
    assert cli.main(["check", str(workdir / "alpha")]) == 1
    out = capsys.readouterr().out
    assert "src/main.cpp" in out


def test_check_name_mismatch_fails(workdir, capsys):
    assert cli.main(["new", "alpha"]) == 0
    (workdir / "alpha").rename(workdir / "renamed")
    capsys.readouterr()
    assert cli.main(["check", str(workdir / "renamed")]) == 1
    assert "name mismatch" in capsys.readouterr().out


def test_check_not_a_project(workdir):
    plain = workdir / "plain"
    plain.mkdir()
    assert cli.main(["check", str(plain)]) == 1


def test_check_missing_dir_errors(workdir):
    assert cli.main(["check", str(workdir / "nope")]) == 1


# ---------------------------------------------------------------------------
# info and entry points
# ---------------------------------------------------------------------------

def test_info(capsys):
    assert cli.main(["info"]) == 0
    out = capsys.readouterr().out
    assert "1.0.0" in out
    assert "cpp" in out
    assert "rust" in out


def test_quiet_new_prints_nothing(workdir, capsys):
    assert cli.main(["--quiet", "new", "alpha"]) == 0
    assert capsys.readouterr().out == ""
    assert (workdir / "alpha" / "CMakeLists.txt").is_file()


def test_module_entry_point(workdir):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    proc = subprocess.run(
        [sys.executable, "-m", "makeforge", "info"],
        capture_output=True, text=True, cwd=workdir, env=env,
    )
    assert proc.returncode == 0
    assert "1.0.0" in proc.stdout
