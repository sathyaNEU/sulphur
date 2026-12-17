#!/usr/bin/env python3
"""Master deterministic build entry point for ag_task14 v11 (Mittelland Netzwerke AG).

Usage:
    python3 ag_task14/generator/build.py                 # full repo build (target/, golden/, zips, figures, effort, submission)
    python3 ag_task14/generator/build.py --out <dir>     # isolated scratch build for gates.py byte-identical rebuild check
"""

from __future__ import annotations

import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import analysis  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build ag_task14 v11 input pack, figures, effort, goldens, and zips.")
    ap.add_argument("--out", type=pathlib.Path, default=None, help="Optional scratch output root for byte-identical rebuild verification.")
    args = ap.parse_args(argv)

    if args.out is not None:
        out_root = args.out.resolve()
        out_root.mkdir(parents=True, exist_ok=True)
        target_dir = out_root / "target"
        golden_dir = out_root / "golden"
        gen_dir = out_root / "generator"
        pack.build_pack(target_dir, out_root)
        figs, _ = analysis.run_analysis(target_dir, gen_dir)
        goldens.build_goldens_and_zips(target_dir, golden_dir, out_root, figs, write_submission=True)
        print(f"Scratch build complete under {out_root}")
        return 0

    pack_info = pack.build_pack(TASK_DIR / "target", TASK_DIR)
    figs, _ = analysis.run_analysis(TASK_DIR / "target", HERE)
    gold_info = goldens.build_goldens_and_zips(TASK_DIR / "target", TASK_DIR / "golden", TASK_DIR, figs, write_submission=True)
    print(
        f"BUILD COMPLETE: {pack_info['n_files']} target files, {len(gold_info['golden_files'])} golden files, "
        f"seal={figs['conformation_seal']}"
    )
    print(
        f"  #1 HEAT_PUMP_OVERLOAD = CHF {figs['c_hp_chf_m']:.2f}M/yr ({figs['recommendation']['hp_posture_band']}) | "
        f"#2 TARIFF_NOTCH_CAPACITY_GAP = CHF {figs['c_tn_chf_m']:.2f}M/yr ({figs['recommendation']['tn_posture_band']}) | "
        f"#3 OUTAGE_EXCEEDANCE_PENALTY = CHF {figs['c_fo_chf_m']:.2f}M/yr ({figs['recommendation']['fo_posture_band']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
