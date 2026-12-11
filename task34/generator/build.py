#!/usr/bin/env python3
"""task34/generator/build.py: Complete deterministic Stage 3 build orchestrator for task34.

Usage:
  python3 task34/generator/build.py --out <dir>   # Build input pack only (used by gates.py byte-identical rebuild check)
  python3 task34/generator/build.py               # Full pipeline: target/ -> results.py -> deliver.py -> writeup.py
                                                  # -> metadata.py -> own_mtimes -> target.zip & task34_golden.zip
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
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


def build_target_pack(out_dir=None):
    out_dir = os.path.abspath(out_dir) if out_dir else WD.TARGET_DIR
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    info = pack.build_pack(out_dir=out_dir)
    docs.build_docs(out_dir=out_dir, closeout_stats=info["closeout_stats"])
    fallback = {fname: m_dt for fname, (_, m_dt) in WD.TARGET_STAMPS.items()}
    postprocess.own_mtimes(out_dir, fallback)
    files = sorted(os.listdir(out_dir))
    assert set(files) == set(WD.FILES.values()), f"Target manifest mismatch: {set(files) ^ set(WD.FILES.values())}"
    print(f"Built {len(files)} target files cleanly under {out_dir}")
    return info


def build_full():
    build_target_pack(out_dir=WD.TARGET_DIR)
    figs, _ = results.run_all(target_dir=WD.TARGET_DIR, write_files=True)
    deliver.main()
    writeup.main()
    metadata.write_metadata()

    target_zip = os.path.join(TASK_DIR, "target.zip")
    golden_zip = os.path.join(TASK_DIR, WD.GOLDEN_ZIP_NAME)
    # Remove any legacy golden.zip from earlier architectures so only task34_golden.zip exists
    legacy_gzip = os.path.join(TASK_DIR, "golden.zip")
    if os.path.exists(legacy_gzip) and legacy_gzip != golden_zip:
        os.remove(legacy_gzip)

    postprocess.zip_folder(WD.TARGET_DIR, target_zip, zone="UTC")
    postprocess.zip_folder(WD.GOLDEN_DIR, golden_zip, zone="UTC")
    print(f"Cut {target_zip} ({os.path.getsize(target_zip):,} bytes)")
    print(f"Cut {golden_zip} ({os.path.getsize(golden_zip):,} bytes)")
    print(f"Call: {figs['call_ranked']} (runner-up {figs['runner_up']}), top3_gap={figs['golden_top3_gap_bps']} bps")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Output folder for pack-only byte-identical rebuild checks")
    args = ap.parse_args()
    if args.out:
        build_target_pack(out_dir=args.out)
    else:
        build_full()
