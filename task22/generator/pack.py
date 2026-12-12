#!/usr/bin/env python3
"""
task22/generator/pack.py
========================
Materializes all 13 CSV operational files and the governing circular PDF into target/,
preserving byte-identical determinism across repeated runs.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import docs  # noqa: E402
import world as W  # noqa: E402


def write_pack(target_dir, world_data=None):
    os.makedirs(target_dir, exist_ok=True)
    if world_data is None:
        world_data = W.generate_world(W.SEED)

    counts = {}
    for key, df in world_data["shipped"].items():
        fname = W.FILES[key]
        fpath = os.path.join(target_dir, fname)
        df.to_csv(fpath, index=False, lineterminator="\n", na_rep="")
        counts[fname] = len(df)

    circ_path = docs.write_circular(target_dir)
    counts[os.path.basename(circ_path)] = os.path.getsize(circ_path)
    return counts, world_data


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    c, _ = write_pack(out_dir)
    for k, v in sorted(c.items()):
        print(f"{k:46s} {v:10d}")
