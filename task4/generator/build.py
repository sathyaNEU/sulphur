#!/usr/bin/env python3
"""build.py: Deterministic master build entrypoint for task4 (Architecture 15).

Usage:
  python3 task4/generator/build.py                # full pipeline: target/, figures.json, effort.json, golden/, submission.md, metadata.json, target.zip, golden.zip
  python3 task4/generator/build.py --out <dir>    # rebuild ONLY the target pack into <dir> (for byte-identical rebuild verification in gates.py)
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core
import pack
import docs
import analysis
import deliver
import writeup
import metadata
import postprocess


def build_target_only(out_dir):
    world = core.simulate_world()
    pstats = pack.build_pack(out_dir, world=world)
    docs.build_docs(out_dir, pstats)
    postprocess.own_mtimes(out_dir, pack.EXPORT_TIMESTAMPS)
    return pstats


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Build only the target pack into this directory (for byte-identical rebuild checks)")
    args = ap.parse_args(argv)

    if args.out:
        build_target_only(os.path.abspath(args.out))
        return 0

    task_dir = os.path.abspath(os.path.join(HERE, ".."))
    target_dir = os.path.join(task_dir, "target")
    golden_dir = os.path.join(task_dir, "golden")

    # 1. Cut target pack + PDFs + own mtimes
    build_target_only(target_dir)

    # 2. Run analysis reading ONLY from target/ -> figures.json + effort.json
    figures, _ = analysis.run_analysis(target_dir, HERE)

    # 3. Build golden deliverables (.xlsx + .pptx) + own mtimes
    deliver.build_deliverables(figures, golden_dir)
    postprocess.own_mtimes(golden_dir, {})

    # 4. Emit submission.md & metadata.json
    writeup.build_submission(figures, os.path.join(task_dir, "submission.md"))
    metadata.build_metadata(os.path.join(task_dir, "metadata.json"))

    # 5. Cut target.zip and golden.zip deterministically in America/Toronto local time
    postprocess.zip_folder(target_dir, os.path.join(task_dir, "target.zip"), prefix="", zone="America/Toronto")
    postprocess.zip_folder(golden_dir, os.path.join(task_dir, "golden.zip"), prefix="", zone="America/Toronto")

    print("build.py COMPLETE:")
    print("  target/ & target.zip (12 files)")
    print("  golden/ & golden.zip (2 deliverables)")
    print("  submission.md, metadata.json, generator/figures.json, generator/effort.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
