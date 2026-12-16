#!/usr/bin/env python3
"""Master deterministic build orchestrator for task4 Architecture 17 (Rheinbogen Analytics AG).

Runs in clean forward order:
  1. pack.build_pack() + docs.build_docs() -> task4/target/
  2. postprocess.own_mtimes(target/, PACK_TIMESTAMPS)
  3. metadata.write_metadata() -> task4/metadata.json
  4. analysis.run_analysis() -> task4/generator/figures.json + effort.json
  5. deliver.build_deliverables() -> task4/golden/
  6. postprocess.own_mtimes(golden/, GOLDEN_TIMESTAMPS)
  7. writeup.write_submission() -> task4/submission.md
  8. postprocess.zip_folder() -> task4/target.zip + task4/golden.zip (UTC clock)
  9. checks.run_checks() + verify.main()
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import analysis  # noqa: E402
import checks  # noqa: E402
import deliver  # noqa: E402
import docs  # noqa: E402
import metadata  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402
import verify  # noqa: E402
import writeup  # noqa: E402


import argparse


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Build only the target pack into a scratch folder for byte-identical rebuild check")
    args = ap.parse_args()

    if args.out:
        os.makedirs(args.out, exist_ok=True)
        pack.build_pack(args.out)
        docs.build_docs(args.out)
        postprocess.own_mtimes(args.out, pack.PACK_TIMESTAMPS)
        return

    # Clean target/ and golden/ so zero stale artifacts survive
    for d in (TARGET_DIR, GOLDEN_DIR):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    print("=== [1/9] Generating target/ data files (pack.py) ===")
    pack.build_pack(TARGET_DIR)

    print("=== [2/9] Generating target/ PDFs (docs.py) ===")
    docs.build_docs(TARGET_DIR)
    postprocess.own_mtimes(TARGET_DIR, pack.PACK_TIMESTAMPS)

    print("=== [3/9] Writing metadata.json ===")
    metadata.write_metadata()

    print("=== [4/9] Running full analysis from target/ (analysis.py) ===")
    analysis.run_analysis(TARGET_DIR, write_outputs=True)

    print("=== [5/9] Building golden deliverables (deliver.py) ===")
    deliver.build_deliverables(GOLDEN_DIR)
    postprocess.own_mtimes(GOLDEN_DIR, deliver.GOLDEN_TIMESTAMPS)

    print("=== [6/9] Emitting submission.md (writeup.py) ===")
    writeup.write_submission()

    print("=== [7/9] Cutting deterministic archives (target.zip & golden.zip) ===")
    postprocess.zip_folder(TARGET_DIR, os.path.join(TASK_DIR, "target.zip"), zone="UTC")
    postprocess.zip_folder(GOLDEN_DIR, os.path.join(TASK_DIR, "golden.zip"), zone="UTC")

    print("=== [8/9] Running checks.py ===")
    rc_ck = checks.run_checks()
    if rc_ck != 0:
        sys.exit(rc_ck)

    print("=== [9/9] Running independent verify.py ===")
    rc_vf = verify.main()
    if rc_vf != 0:
        sys.exit(rc_vf)

    print("\nBUILD SUCCESS: task4 Architecture 17 built, zipped, checked, and independently verified.")


if __name__ == "__main__":
    main()
