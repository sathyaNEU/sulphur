#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/build.py -- Single deterministic entry point for full rebuilds.

Usage:
  python3 ag_task4/generator/build.py                # full build in ag_task4/ (pack -> analysis -> deliver -> writeup -> metadata)
  python3 ag_task4/generator/build.py --out <dir>    # deterministic scratch build (target/ + target.zip) for gates.py byte-identical rebuild check
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis
import deliver
import metadata
import pack
import writeup


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Optional scratch directory for deterministic pack rebuild verification")
    args = ap.parse_args()

    if args.out:
        out_root = os.path.abspath(args.out)
        os.makedirs(out_root, exist_ok=True)
        pack.build_pack(os.path.join(out_root, "target"), os.path.join(out_root, "target.zip"))
        print(f"Built deterministic pack into {out_root}")
        return

    pack.build_pack(os.path.join(TASK, "target"), os.path.join(TASK, "target.zip"))
    analysis.run_analysis(os.path.join(TASK, "target"), HERE)
    deliver.build_goldens(
        os.path.join(HERE, "figures.json"),
        os.path.join(TASK, "golden"),
        os.path.join(TASK, "golden.zip"),
    )
    writeup.render_submission(os.path.join(HERE, "figures.json"), os.path.join(TASK, "submission.md"))
    metadata.write_metadata(os.path.join(TASK, "metadata.json"))
    print("Full ag_task4 v5 build complete (target/, target.zip, figures.json, effort.json, golden/, golden.zip, submission.md, metadata.json).")


if __name__ == "__main__":
    main()
