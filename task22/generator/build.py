#!/usr/bin/env python3
"""Master build entry point for task22 Architecture 13 (Jysk-Fynsk Elnet A/S).

Usage:
  python3 task22/generator/build.py                # full build: target/, target.zip, analysis, golden/, golden.zip, submission.md, metadata.json
  python3 task22/generator/build.py --out <dir>    # deterministic target/ build into <dir> for byte-identical rebuild verification
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import analysis  # noqa: E402
import core  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402
import writeup  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Build task22 Architecture 13 bundle")
    ap.add_argument("--out", default=None, help="Scratch directory for deterministic target/ rebuild check")
    ap.add_argument("--seed", type=int, default=core.DEFAULT_SEED, help="Generator seed (frozen 22131)")
    args = ap.parse_args()

    if args.out is not None:
        out_target = os.path.join(os.path.abspath(args.out), "target")
        pack.build_pack(out_target, seed=args.seed)
        return 0

    target_dir = os.path.join(TASK_DIR, "target")
    pack.build_pack(target_dir, seed=args.seed)

    # Cut target.zip with distinct per-file save timestamps in Europe/Copenhagen local clock
    target_zip = os.path.join(TASK_DIR, "target.zip")
    postprocess.zip_folder(target_dir, target_zip, prefix="", zone="Europe/Copenhagen")

    # Run cut-pack analysis -> figures.json + effort.json
    figs, _ = analysis.run_analysis(target_dir, gen_dir=HERE)

    # Build golden/ deliverables + golden.zip
    goldens.build_goldens(TASK_DIR)

    # Build submission.md + metadata.json
    writeup.write_submission(TASK_DIR)
    writeup.write_metadata(TASK_DIR)

    print("BUILD COMPLETE (task22 arch 13):")
    print("  Proposals:", {k: (v["net_value_dkk_m"], v["verdict"]) for k, v in figs["proposals"].items()})
    print("  Graded:", {k: v for k, v in figs["graded"].items() if not k.endswith("_raw")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
