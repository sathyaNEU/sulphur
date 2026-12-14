#!/usr/bin/env python3
"""Master build entry point for task22 Architecture 17.

Usage:
  python3 task22/generator/build.py               # full rebuild: target/, target.zip, figures.json, effort.json, golden/, golden.zip, submission.md, metadata.json
  python3 task22/generator/build.py --out <dir>   # scratch target/ rebuild for byte-identical verification (gates.py)
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402
import writeup  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Output directory for target/ files only (used by gates.py rebuild test)")
    ap.add_argument("--seed", type=int, default=core.SEED_DEFAULT)
    args = ap.parse_args()

    if args.out:
        pack.build_pack(args.out, zip_path=None, seed=args.seed)
        return 0

    task_dir = os.path.abspath(os.path.join(HERE, ".."))
    target_dir = os.path.join(task_dir, "target")
    target_zip = os.path.join(task_dir, "target.zip")

    pack.build_pack(target_dir, zip_path=target_zip, seed=args.seed)
    figs = analysis.run_analysis(task_dir)
    goldens.build_goldens(task_dir)
    writeup.write_submission(task_dir)
    writeup.write_metadata(task_dir)

    c = figs["combine"]
    print(f"BUILD COMPLETE (task22 arch 17, seed {args.seed}): E_2028={c['E_2028']} [{c['LCB_95']}, {c['UCB_95']}] -> {c['verdict']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
