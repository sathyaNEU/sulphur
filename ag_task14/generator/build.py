#!/usr/bin/env python3
"""Master deterministic build orchestrator for ag_task14 v12 (Warta-Baltyk Sieci S.A.).

Supports:
    python3 ag_task14/generator/build.py                # builds into ag_task14/
    python3 ag_task14/generator/build.py --out <dir>    # isolated byte-identical rebuild test
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO = TASK_DIR.parent
WRITERS_DIR = REPO / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
if str(WRITERS_DIR) not in sys.path:
    sys.path.insert(0, str(WRITERS_DIR))

import analysis  # noqa: E402
import core  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402


def run_build(out_root: Path, write_gen_artifacts: bool = True) -> dict:
    out_root.mkdir(parents=True, exist_ok=True)
    target_dir = out_root / "target"
    golden_dir = out_root / "golden"
    target_zip = out_root / "target.zip"
    golden_zip = out_root / "golden.zip"

    pack_meta = pack.build_pack(target_dir, seed=core.SEED)
    write_dir = HERE if write_gen_artifacts else (out_root / "generator")
    figs, _ = analysis.run_analysis(target_dir, write_dir=write_dir)
    golden_meta = goldens.build_goldens(golden_dir, figs)

    import shutil
    for d in (target_dir, golden_dir):
        pc = d / "__pycache__"
        if pc.exists():
            shutil.rmtree(pc)

    if target_zip.exists():
        target_zip.unlink()
    if golden_zip.exists():
        golden_zip.unlink()

    postprocess.zip_folder(str(target_dir), str(target_zip), prefix="", zone="Europe/Warsaw")
    postprocess.zip_folder(str(golden_dir), str(golden_zip), prefix="", zone="Europe/Warsaw")

    return {
        "out_root": str(out_root),
        "conformation_seal": figs["conformation_seal"],
        "statutory_call": figs["statutory_call"],
        "pack": pack_meta,
        "goldens": golden_meta,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build ag_task14 v12 pack, analysis, goldens, and zips")
    ap.add_argument("--out", type=Path, default=None, help="Scratch output directory for byte-identical rebuild checks")
    args = ap.parse_args(argv)

    if args.out is not None:
        res = run_build(args.out.resolve(), write_gen_artifacts=False)
    else:
        res = run_build(TASK_DIR, write_gen_artifacts=True)

    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
