#!/usr/bin/env python3
"""Master deterministic build pipeline for task4 v20 (KMDN FY2027 Flagship Host Selection).

Usage:
    python3 task4/generator/build.py                 # full build into task4/ + checks + verify
    python3 task4/generator/build.py --out <dir>     # isolated deterministic build into <dir> (for gates.py rebuild_twice)
"""
import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import analysis  # noqa: E402
import checks  # noqa: E402
import deliver  # noqa: E402
import docs  # noqa: E402
import metadata  # noqa: E402
import pack  # noqa: E402
import verify  # noqa: E402
import writeup  # noqa: E402


def build(out_dir=None, run_qa=True):
    odir = Path(out_dir).resolve() if out_dir is not None else TASK_DIR
    tdir = odir / "target"
    gdir = odir / "golden"

    # Clean output target/ and golden/ directories before cutting fresh files
    if tdir.exists():
        shutil.rmtree(tdir)
    if gdir.exists():
        shutil.rmtree(gdir)
    tdir.mkdir(parents=True, exist_ok=True)
    gdir.mkdir(parents=True, exist_ok=True)

    # 1. Cut data pack + governing documents
    pack.build_pack(target_dir=tdir)
    docs.build_docs(target_dir=tdir)

    # 2. Run strict disk-only analysis -> figures.json & effort.json
    figures, _ = analysis.run_analysis(target_dir=tdir, out_dir=odir)

    # 3. Build golden deliverables (CSV + normalized PPTX) and zip archives with distinct stamps
    deliver.build_deliverables_and_zips(figures, target_dir=tdir, out_dir=odir)

    # 4. Emit submission.md & metadata.json
    writeup.write_submission(figures, out_dir=odir)
    metadata.build_metadata(out_dir=odir)

    # 5. Run checks.py & verify.py when building into TASK_DIR
    if run_qa and odir == TASK_DIR:
        rc1 = checks.run_checks()
        if rc1 != 0:
            return rc1
        rc2 = verify.verify()
        if rc2 != 0:
            return rc2
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Optional output folder for isolated deterministic rebuild verification")
    ap.add_argument("--no-qa", action="store_true", help="Skip checks.py and verify.py")
    args = ap.parse_args()
    return build(out_dir=args.out, run_qa=not args.no_qa)


if __name__ == "__main__":
    sys.exit(main())
