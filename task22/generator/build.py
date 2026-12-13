#!/usr/bin/env python3
"""
task22/generator/build.py -- Architecture 12
Byte-identical pack builder entry point invoked by gates.py --full:
    python3 generator/build.py --out <dir>
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import pack  # noqa: E402
import world  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(TASK_DIR, "target"))
    ap.add_argument("--zip", default=None)
    ap.add_argument("--seed", type=int, default=world.SEED)
    args = ap.parse_args()
    zip_out = args.zip
    if zip_out is None and os.path.abspath(args.out) == os.path.abspath(os.path.join(TASK_DIR, "target")):
        zip_out = os.path.join(TASK_DIR, "target.zip")
    pack.build_pack(args.out, zip_out, args.seed)


if __name__ == "__main__":
    main()
