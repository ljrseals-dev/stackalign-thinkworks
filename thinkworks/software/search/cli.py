"""thinkworks-search CLI."""
from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="thinkworks-search")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("probe", help="Detect accelerators")
    sub.add_parser("grid", help="Show search grid")
    args = p.parse_args(argv)
    if args.cmd == "probe":
        from search.hardware.probe import verify
        return verify()
    if args.cmd == "grid":
        from search.space.grid import enumerate_grid
        g = enumerate_grid()
        print(f"total={g.n_total} realizable={g.n_realizable} invalid={len(g.invalid)}")
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
