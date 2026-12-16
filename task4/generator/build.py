#!/usr/bin/env python3
"""
build.py -- Full deterministic orchestrator for task4 (Architecture 18:
Yarra Predictive Systems Pty Ltd, MERIDIAN-9 / SAP-2027).

Supports:
  python3 task4/generator/build.py             # full build in task4/
  python3 task4/generator/build.py --out DIR   # pack-only build into DIR/target
                                               # (used by gates.py byte-identical rebuild)
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import analysis
import checks
import deliver
import docs
import metadata
import pack
import postprocess
import verify
import writeup


def build_pack_only(out_root):
    out_root = Path(out_root)
    tdir = out_root / "target"
    if tdir.exists():
        shutil.rmtree(tdir)
    tdir.mkdir(parents=True, exist_ok=True)
    pack.build_pack(tdir)
    docs.build_docs(tdir)
    postprocess.own_mtimes(str(tdir), pack.PACK_TIMESTAMPS)
    postprocess.zip_folder(str(tdir), str(out_root / "target.zip"), zone="Australia/Melbourne")
    return tdir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Optional output root for isolated byte-identical pack rebuilds")
    ap.add_argument("--skip-verify", action="store_true", help="Skip independent verify.py at the end")
    args = ap.parse_args()

    if args.out:
        build_pack_only(args.out)
        print("Built isolated target/ and target.zip under", args.out)
        return 0

    print("[1/6] Building target/ pack, governing docs, distractors, and target.zip ...")
    build_pack_only(TASK_DIR)

    print("[2/6] Writing metadata.json ...")
    metadata.write_metadata(TASK_DIR)

    print("[3/6] Running forward statistical analysis from target/ (figures.json & effort.json) ...")
    figs, _ = analysis.run_analysis(TASK_DIR)

    print("[4/6] Building golden deliverables (JSON + live-formula XLSX) and golden.zip ...")
    deliver.build_goldens(TASK_DIR, figs)

    print("[5/6] Writing submission.md from figures.json ...")
    writeup.write_submission(TASK_DIR, figs)

    print("[6/6] Running checks.py and independent verify.py ...")
    ok = checks.run_checks(TASK_DIR)
    if not ok:
        print("BUILD FAILED in checks.py")
        return 1
    if not args.skip_verify:
        verify.main()
    print("BUILD COMPLETE: task4 Architecture 18")
    return 0


if __name__ == "__main__":
    sys.exit(main())
