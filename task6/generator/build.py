#!/usr/bin/env python3
"""task6/generator/build.py (Architecture 13): Clean rebuild of task6/target/
(2 narrative documents + 11 tabular files = 13 files across 4 formats) with exact distinct mtimes.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK_DIR),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import docs          # noqa: E402
import pack          # noqa: E402
import postprocess   # noqa: E402
import world as WD   # noqa: E402


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=TARGET, help="Target output directory")
    args = ap.parse_args(argv)
    out_dir = os.path.abspath(args.out)

    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    docs.write_charter_pdf(out_dir)
    docs.write_minutes_docx(out_dir)
    pack.write_all_tables(out_dir)

    # Set distinct per-file modification times before AS_OF (H1 container gate):
    # containers take their own internal modified stamp, CSVs take FILE_MTIMES.
    csv_fallback = {
        fname: stamp for fname, stamp in WD.FILE_MTIMES.items()
        if not fname.endswith((".xlsx", ".docx", ".pdf"))
    }
    postprocess.own_mtimes(out_dir, csv_fallback)

    print(f"Built {len(os.listdir(out_dir))} target files in {out_dir}")


if __name__ == "__main__":
    main()
