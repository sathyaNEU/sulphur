#!/usr/bin/env python3
"""task6/generator/build.py (Architecture 18): Clean target directory, generate all 11 multi-format
pack files (pack.py + docs.py), and assign distinct per-file Europe/Brussels business-day mtimes.
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK_DIR),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import docs as DOCS       # noqa: E402
import pack as PACK       # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=TARGET_DIR, help="Output directory for generated target pack")
    args = ap.parse_args(argv)
    out_dir = os.path.abspath(args.out)
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    info = PACK.generate_pack(out_dir)
    DOCS.write_spec_pdf(out_dir)
    DOCS.write_circular_docx(out_dir)
    PP.own_mtimes(out_dir, WD.TARGET_MTIMES)
    files = sorted(os.listdir(out_dir))
    expected = sorted(WD.FILES.values())
    assert files == expected, f"Target mismatch: got {files} vs expected {expected}"
    print(f"Built {len(files)} target files cleanly: {info}")


if __name__ == "__main__":
    main()
