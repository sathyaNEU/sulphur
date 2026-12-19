#!/usr/bin/env python3
"""ag_task15/generator/build.py -- Single deterministic entry point supporting --out for parallel rebuild checks."""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import checks  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402
import verify  # noqa: E402
import writeup  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Build ag_task15 Architecture v5")
    parser.add_argument("--out", default=None, help="Optional scratch output directory (used by gates.py rebuild)")
    args = parser.parse_args()

    if args.out:
        pack.build_pack(out_dir=args.out)
        goldens.build_goldens(out_dir=args.out)
        writeup.build_writeup(out_dir=args.out)
        print(f"SCRATCH BUILD COMPLETE: {args.out}")
        return

    pack.build_pack()
    goldens.build_goldens()
    writeup.build_writeup()
    checks.run_checks()
    verify.verify()
    print("BUILD COMPLETE: ag_task15 Architecture v5 (pack, goldens, writeup, checks, verify all PASS)")


if __name__ == "__main__":
    main()
