#!/usr/bin/env python3
"""task34/generator/build.py: Deterministic end-to-end build orchestrator for task34 Arch 5.

Supports:
  python3 task34/generator/build.py              # Full build: target/, target.zip, figures.json,
                                                 # effort.json, golden/, task34_golden.zip,
                                                 # submission.md, metadata.json
  python3 task34/generator/build.py --out <dir>  # Pack-only build into scratch dir (used by
                                                 # gates.py rebuild_twice for byte-identical check)
"""
import argparse
import hashlib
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


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_target_pack(out_dir=WD.TARGET_DIR, zip_out=None):
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    p_info = pack.build_pack(out_dir=out_dir)
    docs.build_docs(out_dir=out_dir, review_stats=p_info["review_stats"])

    fallback = {
        fn: stamps[1]
        for fn, stamps in WD.TARGET_STAMPS.items()
        if not fn.endswith((".xlsx", ".pdf", ".docx", ".pptx"))
    }
    postprocess.own_mtimes(out_dir, fallback)

    if zip_out is not None:
        postprocess.zip_folder(out_dir, zip_out, zone="Europe/Stockholm")
    return p_info


def build_full():
    target_zip = os.path.join(TASK_DIR, "target.zip")
    build_target_pack(out_dir=WD.TARGET_DIR, zip_out=target_zip)
    figs, _ = results.run_all(target_dir=WD.TARGET_DIR, write_files=True)
    _, golden_zip = deliver.build_deliverables(
        golden_dir=WD.GOLDEN_DIR,
        zip_out=os.path.join(TASK_DIR, WD.GOLDEN_ZIP_NAME),
    )
    writeup.main()
    metadata.write_metadata()

    print(f"target.zip:        {os.path.getsize(target_zip):,} B  md5={_md5(target_zip)}")
    print(f"task34_golden.zip: {os.path.getsize(golden_zip):,} B  md5={_md5(golden_zip)}")
    print(
        f"Call: FUND {figs['call_ranked']} (runner-up {figs['runner_up']}), "
        f"top3_gap={figs['golden_top3_gap_bps']:.2f} bps, "
        f"0/{figs['cartesian_variant_count']:,} flips (min_gap {figs['cartesian_min_top3_gap_bps']:.2f} bps)"
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Output folder for pack-only byte-identical rebuild checks")
    args = ap.parse_args()
    if args.out:
        build_target_pack(out_dir=args.out)
    else:
        build_full()
