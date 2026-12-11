#!/usr/bin/env python3
"""task33/generator/build.py: Complete deterministic Stage 3 pipeline builder for task33.

Usage:
  python3 task33/generator/build.py              # Full pipeline: target/, results, goldens, submission.md, metadata.json, target.zip, task33_golden.zip
  python3 task33/generator/build.py --out <dir>  # Pack-only deterministic build into <dir> for gates.py byte-identical rebuild verification
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import deliver  # noqa: E402
import docs  # noqa: E402
import metadata  # noqa: E402
import pack  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402
import writeup  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402


def build_pack_dir(out_dir):
    out_dir = os.path.abspath(out_dir)
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    info = pack.build_pack(out_dir=out_dir)
    docs.build_docs(out_dir=out_dir)
    fallback = {fname: m_dt for fname, (_, m_dt) in WD.TARGET_STAMPS.items()}
    postprocess.own_mtimes(out_dir, fallback)
    files = sorted(os.listdir(out_dir))
    assert set(files) == set(WD.FILES.values()), set(files) ^ set(WD.FILES.values())
    print(f"Built {len(files)} target files cleanly under {out_dir}")
    return info


def build_full():
    build_pack_dir(WD.TARGET_DIR)
    print("=== Running results.py ===", flush=True)
    results.run_all(target_dir=WD.TARGET_DIR, write_files=True)
    print("=== Running deliver.py ===", flush=True)
    deliver.main()
    print("=== Running writeup.py ===", flush=True)
    writeup.main()
    print("=== Running metadata.py ===", flush=True)
    metadata.write_metadata()

    target_zip = os.path.join(WD.TASK_DIR, "target.zip")
    golden_zip = os.path.join(WD.TASK_DIR, "task33_golden.zip")
    postprocess.zip_folder(WD.TARGET_DIR, target_zip, zone="UTC")
    postprocess.zip_folder(WD.GOLDEN_DIR, golden_zip, zone="UTC")
    print(f"Cut {target_zip} ({os.path.getsize(target_zip):,} bytes)")
    print(f"Cut {golden_zip} ({os.path.getsize(golden_zip):,} bytes)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Output folder for pack-only rebuild check")
    args = ap.parse_args()
    if args.out:
        build_pack_dir(args.out)
    else:
        build_full()


if __name__ == "__main__":
    main()
