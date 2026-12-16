#!/usr/bin/env python3
"""Standalone pack builder CLI for ag_task4 (architecture v3).

Invoked by gates.py --full twice into fresh scratch folders to prove byte-identical rebuilds:
    python3 ag_task4/generator/build.py --out <dir>
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from pack import write_pack  # noqa: E402
from sim import simulate_all  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build ag_task4 v3 input pack deterministically.")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(HERE), "target"),
                    help="Target directory for the 12 shipped pack files.")
    args = ap.parse_args(argv)
    world = simulate_all()
    write_pack(args.out, world)
    return 0


if __name__ == "__main__":
    sys.exit(main())
