#!/usr/bin/env python3
"""ag_task4/generator/build.py -- Single Deterministic Build Entry Point for Basel-Nordwestschweiz (v6).

Supports `--out <dir>` for byte-identical scratch rebuild verification (`gates.py --full`).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import pack  # noqa: E402
import goldens  # noqa: E402
import writeup  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=TASK_DIR, help="Output root directory (default: ag_task4)")
    ap.add_argument("--skip-writeup", action="store_true", help="Build target/ and golden/ only")
    args = ap.parse_args()

    out_root = os.path.abspath(args.out)
    os.makedirs(out_root, exist_ok=True)

    p_meta = pack.build_pack(out_root)
    g_meta = goldens.build_goldens(out_root, uni=p_meta["uni"])
    if not args.skip_writeup:
        writeup.emit_all(out_root, pack_meta=p_meta, golden_meta=g_meta)

    print(
        "BUILD COMPLETE (%s): %d target files -> target.zip, %d golden files -> golden.zip"
        % (out_root, p_meta["file_count"], len(g_meta["files"]))
    )


if __name__ == "__main__":
    main()
