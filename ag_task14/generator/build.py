#!/usr/bin/env python3
"""
ag_task14 v10 -- Single-Entry Deterministic Build Orchestrator
Builds target/, target.zip, metadata.json, figures.json, effort.json, golden/, golden.zip, and submission.md.
Supports `--out <dir>` for isolated byte-identical rebuild verification (gates.py --full).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
sys.path.insert(0, GEN_DIR)

import analysis  # noqa: E402
import checks  # noqa: E402
import core  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402
import verify  # noqa: E402


def _md5(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build ag_task14 v10 end-to-end deterministically.")
    ap.add_argument("--out", default=None, help="Optional isolated output directory (for byte-identical rebuild checks)")
    ap.add_argument("--skip-verify", action="store_true", help="Skip checks.py and verify.py on in-place build")
    args = ap.parse_args(argv)

    out_root = os.path.abspath(args.out) if args.out else TASK_DIR
    os.makedirs(out_root, exist_ok=True)
    target_dir = os.path.join(out_root, "target")
    fig_path = os.path.join(out_root, "figures.json") if args.out else analysis.FIGURES_PATH
    eff_path = os.path.join(out_root, "effort.json") if args.out else analysis.EFFORT_PATH

    print(f"=== [1/3] Building ag_task14 v10 pack under {out_root} (seed={core.SEED}) ===")
    pack.build_pack(seed=core.SEED, out_root=out_root)

    print("=== [2/3] Running cut-pack empirical analysis ===")
    figs, _ = analysis.run_analysis(target_dir=target_dir, write_files=True, figures_path=fig_path, effort_path=eff_path)

    print("=== [3/3] Building golden deliverables, golden.zip, and submission.md ===")
    goldens.build_goldens(figs=figs, out_root=out_root)

    tz = os.path.join(out_root, "target.zip")
    gz = os.path.join(out_root, "golden.zip")
    print(f"  target.zip: {os.path.getsize(tz):,} bytes | md5={_md5(tz)}")
    print(f"  golden.zip: {os.path.getsize(gz):,} bytes | md5={_md5(gz)}")

    if not args.out and not args.skip_verify:
        checks.run_checks(task_dir=out_root)
        verify.verify_bundle(task_dir=out_root)

    return 0


if __name__ == "__main__":
    sys.exit(main())
