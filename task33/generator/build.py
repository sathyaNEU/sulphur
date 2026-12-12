#!/usr/bin/env python3
"""task33/generator/build.py: Deterministic end-to-end Stage 3 build orchestrator for task33 Architecture 7.

Usage:
  python3 task33/generator/build.py --out <dir>   # Build input pack only (used by gates.py byte-identical rebuild check)
  python3 task33/generator/build.py               # Full pipeline: target/ -> target.zip -> results.py -> metadata.py
                                                  # -> deliver.py -> task33_golden.zip -> writeup.py -> checks.py -> verify.py
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import checks  # noqa: E402
import deliver  # noqa: E402
import docs  # noqa: E402
import metadata  # noqa: E402
import pack  # noqa: E402
import results  # noqa: E402
import verify  # noqa: E402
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
    meta, _ = pack.build_csv_pack(out_dir=out_dir)
    docs.build_docs(out_dir=out_dir)
    postprocess.own_mtimes(out_dir, WD.TARGET_MTIMES)
    files = sorted(os.listdir(out_dir))
    assert set(files) == set(WD.TARGET_FILES.values()), f"Target manifest mismatch: {set(files) ^ set(WD.TARGET_FILES.values())}"
    print(f"Built {len(files)} target files cleanly under {out_dir}")
    return meta


def build_full():
    meta = build_target_pack(out_dir=WD.TARGET_DIR)
    figs, _ = results.compute_all(target_dir=WD.TARGET_DIR, write_files=True)
    metadata.build_metadata(archive_meta=meta)
    deliver.main()
    writeup.main()

    # Remove any legacy golden.zip from earlier architectures so only task33_golden.zip exists
    legacy_gzip = os.path.join(TASK_DIR, "golden.zip")
    if os.path.exists(legacy_gzip) and legacy_gzip != WD.GOLDEN_ZIP:
        os.remove(legacy_gzip)

    postprocess.zip_folder(WD.TARGET_DIR, WD.TARGET_ZIP, zone="UTC")
    postprocess.zip_folder(WD.GOLDEN_DIR, WD.GOLDEN_ZIP, zone="UTC")
    print(f"Cut {WD.TARGET_ZIP} ({os.path.getsize(WD.TARGET_ZIP):,} bytes)")
    print(f"Cut {WD.GOLDEN_ZIP} ({os.path.getsize(WD.GOLDEN_ZIP):,} bytes)")
    print(
        f"Call: {figs['n_suspended']} Suspended ({figs['call_suspended']}), "
        f"{figs['n_certified']} Certified ({figs['call_certified']}); "
        f"0/{figs['cartesian_variant_count']} flips, min M/S {figs['min_margin_to_spread_ratio']}x"
    )
    checks.main()
    verify.main()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Output folder for pack-only byte-identical rebuild checks")
    args = ap.parse_args()
    if args.out:
        build_target_pack(out_dir=args.out)
    else:
        build_full()
