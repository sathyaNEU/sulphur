#!/usr/bin/env python3
"""task22/generator/build.py (Architecture 7): End-to-end deterministic build orchestrator.

Modes:
  python3 task22/generator/build.py               Full build: pack -> results -> goldens -> submission -> metadata -> zips
  python3 task22/generator/build.py --out <dir>   Pack-only cut into <dir> for byte-identical rebuild verification
"""
import argparse
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import deliver      # noqa: E402
import metadata     # noqa: E402
import pack         # noqa: E402
import postprocess  # noqa: E402
import results      # noqa: E402
import world as WD  # noqa: E402
import writeup      # noqa: E402


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_all():
    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    target_zip = os.path.join(TASK_DIR, "target.zip")
    golden_zip = os.path.join(TASK_DIR, "golden.zip")

    # 1. Cut 16-file input pack from frozen core.py worlds
    files = pack.build_pack(target_dir)
    print(f"[1/6] Pack built: {len(files)} files in {target_dir}")

    # 2. Compute figures.json and effort.json strictly from target/
    results.main()
    print("[2/6] Computed generator/figures.json and generator/effort.json")

    # 3. Build 3 golden deliverables (CSV, XLSX, PPTX)
    gpaths = deliver.build_goldens()
    print(f"[3/6] Goldens built: {len(gpaths)} files in {golden_dir}")

    # 4. Write submission.md strictly from figures.json
    writeup.main()
    sp = os.path.join(TASK_DIR, "submission.md")
    print(f"[4/6] Wrote {sp}")

    # 5. Write metadata.json from target/
    metadata.main()
    mp = os.path.join(TASK_DIR, "metadata.json")
    print(f"[5/6] Wrote {mp}")

    # 6. Cut deterministic archives using Chile local time
    for zpath in (target_zip, golden_zip):
        if os.path.exists(zpath):
            os.unlink(zpath)
    postprocess.zip_folder(target_dir, target_zip, prefix="", zone="America/Santiago")
    postprocess.zip_folder(golden_dir, golden_zip, prefix="", zone="America/Santiago")
    print(f"[6/6] Archives cut:")
    print(f"      target.zip  {os.path.getsize(target_zip):>10,} bytes  md5={_md5(target_zip)}")
    print(f"      golden.zip  {os.path.getsize(golden_zip):>10,} bytes  md5={_md5(golden_zip)}")
    print(f"      prompt.txt  {os.path.getsize(os.path.join(TASK_DIR, 'prompt.txt')):>10,} bytes  md5={_md5(os.path.join(TASK_DIR, 'prompt.txt'))}")
    print(f"      submission  {os.path.getsize(sp):>10,} bytes  md5={_md5(sp)}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build task22 Architecture 7 pack and deliverables")
    ap.add_argument("--out", default=None, help="If given, build only the 16-file pack into this directory (for rebuild gate)")
    args = ap.parse_args(argv)
    if args.out:
        out_dir = os.path.abspath(args.out)
        pack.build_pack(out_dir)
        return 0
    build_all()
    return 0


if __name__ == "__main__":
    sys.exit(main())
