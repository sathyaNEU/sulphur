#!/usr/bin/env python3
"""task6/generator/build.py (Architecture 19): Build the complete target/ input pack cleanly
with distinct deterministic timestamps (Europe/Stockholm) and zero stale residue.
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import docs as DOCS       # noqa: E402
import pack as PACK       # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build task6 target/ input pack.")
    ap.add_argument("--out", default=os.path.join(TASK_DIR, "target"), help="Output directory for built pack")
    args = ap.parse_args(argv)
    target_dir = os.path.abspath(args.out)
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)

    DOCS.write_spec_pdf(target_dir)
    DOCS.write_circular_docx(target_dir)
    PACK.write_all_data(target_dir)

    PP.own_mtimes(target_dir, WD.TARGET_MTIMES)

    print(f"Built {len(os.listdir(target_dir))} files in {target_dir}")
    for fname in sorted(os.listdir(target_dir)):
        sz = os.path.getsize(os.path.join(target_dir, fname))
        print(f"  {fname:44s} {sz:10,d} bytes  stamp={WD.STAMPS[fname]}")


if __name__ == "__main__":
    main()
