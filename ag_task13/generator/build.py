#!/usr/bin/env python3
"""Full reproducible build orchestrator for ag_task13 v5.

Supports `--out <dir>` for isolated byte-for-byte rebuild verification in gates.py.
"""
import argparse
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import checks  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402
import verify  # noqa: E402


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description="Build ag_task13 v5 pack and golden deliverables.")
    parser.add_argument("--out", default=None, help="Optional isolated output directory for rebuild checks.")
    args = parser.parse_args()

    if args.out is not None:
        out_root = os.path.abspath(args.out)
        os.makedirs(out_root, exist_ok=True)
        pack.build_pack(out_root=out_root)
        goldens.build_goldens(out_root=out_root)
        return

    print("[1/5] Building input pack under target/ and target.zip ...")
    pack.build_pack()
    print("[2/5] Running shipped staging ETL and emitting figures.json and effort.json ...")
    analysis.analyze_bundle()
    print("[3/5] Building golden deliverables, golden.zip, and submission.md ...")
    goldens.build_goldens()
    print("[4/5] Running checks.py (SF1-SF10, R1-R7, 1,152-combo sweep, 1-line ETL guard) ...")
    checks.run_all_checks()
    print("[5/5] Running independent bundle-only verify.py ...")
    verify.verify()
    print("SHA-256 digests:")
    print(f"  target.zip : {sha256(os.path.join(TASK_DIR, 'target.zip'))}")
    print(f"  golden.zip : {sha256(os.path.join(TASK_DIR, 'golden.zip'))}")


if __name__ == "__main__":
    main()
