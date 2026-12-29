"""thinkworks CLI entry point."""
from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="thinkworks", description="ThinkWorks control CLI")
    p.add_argument("command", nargs="?", default="help")
    args = p.parse_args(argv)
    if args.command in ("help", None):
        print("ThinkWorks 0.1.0 — StackAlign AI inference server")
        print("Commands: help | version | health")
        print("Run the API: make run  (uvicorn thinkworks.api:app)")
        return 0
    if args.command == "version":
        from thinkworks import __version__
        print(__version__)
        return 0
    if args.command == "health":
        print("ok")
        return 0
    print(f"unknown command: {args.command}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
