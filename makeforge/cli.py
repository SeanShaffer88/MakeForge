"""Command line entry point. Parsing only; work lives in makeforge.ops."""

from __future__ import annotations

import argparse
import sys

from .errors import MakeForgeError
from .ops import check, info, new
from .ops import list as list_op


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="makeforge",
        description="Small, fast project generator for C++ (CMake) and Rust (Cargo).",
    )
    p.add_argument("--quiet", action="store_true", help="less output")
    sub = p.add_subparsers(dest="command", required=True)

    n = sub.add_parser("new", help="create a new project")
    n.add_argument("name", help="project name")
    n.add_argument("--lang", choices=["cpp", "rust"], default="cpp",
                   help="project layout (default: cpp)")
    n.add_argument("--dir", default=None,
                   help="parent directory (default: current directory)")

    li = sub.add_parser("list", help="list generated projects in a directory")
    li.add_argument("dir", nargs="?", default=".",
                    help="directory to scan (default: current directory)")

    ch = sub.add_parser("check", help="verify a generated project")
    ch.add_argument("dir", help="project directory to verify")

    sub.add_parser("info", help="show tool version and supported languages")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    quiet = getattr(args, "quiet", False)
    try:
        if args.command == "new":
            new.run(args.name, args.lang, args.dir, quiet)
        elif args.command == "list":
            list_op.run(args.dir)
        elif args.command == "check":
            return check.run(args.dir)
        elif args.command == "info":
            info.run()
    except MakeForgeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
