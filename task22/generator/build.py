#!/usr/bin/env python3
"""Build task22 v5 target/ directory and deterministic target.zip with distinct Europe/Prague timestamps."""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import docs  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402
import world  # noqa: E402


def build_pack(out_dir=None, zip_path=None):
    target_dir = out_dir or os.path.join(TASK_DIR, "target")
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    pack.generate_pack(target_dir)
    docs.generate_docs(target_dir)
    postprocess.own_mtimes(target_dir, world.PACK_MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Prague")
        print(f"Built {zip_path} with {len(world.PACK_MTIMES)} files.")
    else:
        print(f"Built scratch pack in {target_dir} with {len(world.PACK_MTIMES)} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Optional scratch directory for byte-identical rebuild checks")
    args = ap.parse_args()
    if args.out:
        build_pack(args.out, None)
    else:
        build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
