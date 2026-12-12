#!/usr/bin/env python3
"""task38/generator/build.py: Build the complete 12-file CoralPay input pack under task38/target/
(or --out <dir> for byte-identical rebuild checks) and apply distinct per-file timestamps via
postprocess.own_mtimes.
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import docs  # noqa: E402
import pack  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402


def build_all(out_dir=None):
    out_dir = os.path.abspath(out_dir) if out_dir else WD.TARGET_DIR
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    info = pack.build_pack(out_dir=out_dir)
    docs.build_docs(out_dir=out_dir)
    fallback = {fname: m_dt for fname, (_, m_dt) in WD.TARGET_STAMPS.items()}
    postprocess.own_mtimes(out_dir, fallback)
    files = sorted(os.listdir(out_dir))
    expected = sorted(WD.FILES.values())
    assert files == expected, f"Target file mismatch: got {files}, expected {expected}"
    print(f"Built {len(files)} target files cleanly under {out_dir}")
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Output folder (default: task38/target)")
    args = ap.parse_args()
    build_all(args.out)
