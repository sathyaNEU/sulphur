#!/usr/bin/env python3
"""
task22/generator/build.py
=========================
Standard pack build entry point invoked by gates.py --full (byte-identical rebuild check):

    python3 task22/generator/build.py                 -> builds task22/target/
    python3 task22/generator/build.py --out <folder>  -> builds into <folder>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import pack  # noqa: E402
import postprocess  # noqa: E402
import world as W  # noqa: E402


def build(target_dir, world_data=None):
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir)
    counts, world_data = pack.write_pack(target_dir, world_data=world_data)
    postprocess.own_mtimes(target_dir, W.EXPORTED)
    return counts, world_data


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    counts, _ = build(out)
    for name in sorted(os.listdir(out)):
        print("%10d  %s" % (os.path.getsize(os.path.join(out, name)), name))
