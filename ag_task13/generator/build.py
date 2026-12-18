#!/usr/bin/env python3
"""ag_task13/generator/build.py -- Full deterministic builder for ag_task13 v6 (WBMPA H2 2027 Conformance).

Usage:
    python3 ag_task13/generator/build.py                # build full task into ag_task13/
    python3 ag_task13/generator/build.py --out <dir>    # cut target/ + golden/ + zips into <dir> (rebuild gate)
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core
import goldens
import pack
import writeup


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Output directory (for byte-identical rebuild verification)")
    ap.add_argument("--seed", type=int, default=core.DEFAULT_SEED)
    args = ap.parse_args()

    task_root = os.path.abspath(os.path.join(HERE, ".."))
    out_dir = os.path.abspath(args.out) if args.out else task_root
    is_scratch = bool(args.out and os.path.abspath(args.out) != task_root)

    spec, spec_summary = core.build_spec(args.seed, verbose=False)
    world, pack_info = pack.build_pack(out_dir, seed=args.seed)
    etl_res, etl_stdout = goldens.build_goldens(out_dir, spec_summary)

    if not is_scratch:
        writeup.build_writeup(task_root, world, spec, spec_summary, etl_res)

    print("Build complete -> %s (%d pack files, MISO=%d, CIS=%d)" % (
        out_dir, pack_info["file_count"], pack_info["miso_rows"], pack_info["cis_rows"]))
    for line in etl_stdout.strip().splitlines():
        print("  " + line)


if __name__ == "__main__":
    main()
