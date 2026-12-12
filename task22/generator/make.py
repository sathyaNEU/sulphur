#!/usr/bin/env python3
"""
task22/generator/make.py
========================
One-command deterministic build pipeline for task22 (Architecture 10):
  1. build.py    -> target/ (14 CSVs + Word-exported directive PDF, distinct pre-as-of mtimes)
  2. analysis.py -> generator/figures.json + generator/effort.json (strictly from target/ CSVs)
  3. goldens.py  -> golden/ (CSV + normalized XLSX, distinct post-as-of mtimes) + target.zip + golden.zip
  4. writeup.py  -> submission.md + metadata.json (strictly from figures.json)
  5. checks.py   -> IG1-IG5, R1-R7, distractor invariance, H37 realism, PDF readback, LibreOffice Calc
  6. verify.py   -> independent zero-generator-import verifier on target.zip & golden.zip
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402
import build  # noqa: E402
import checks  # noqa: E402
import goldens  # noqa: E402
import verify  # noqa: E402
import writeup  # noqa: E402


def main():
    print("=== [1/6] build.py: cutting target/ pack ===")
    counts, _ = build.build(os.path.join(TASK_DIR, "target"))
    print(f"Cut {len(counts)} files into task22/target/")

    print("=== [2/6] analysis.py: running cut-pack estimation + figures.json + effort.json ===")
    figs, _ = analysis.analyze(os.path.join(TASK_DIR, "target"), write_files=True)
    print(f"Golden call: {figs['golden_call']}")

    print("=== [3/6] goldens.py: generating CSV, normalized XLSX, target.zip, golden.zip ===")
    p_csv, p_xlsx, t_zip, g_zip = goldens.build_goldens_and_zips(TASK_DIR)
    for p in (p_csv, p_xlsx, t_zip, g_zip):
        print(f"  {os.path.basename(p):46s} {os.path.getsize(p):10,d} bytes")

    print("=== [4/6] writeup.py: generating submission.md + metadata.json ===")
    ps = writeup.write_submission(figs, TASK_DIR)
    pm = writeup.write_metadata(TASK_DIR)
    print(f"  submission.md ({os.path.getsize(ps):,} bytes), metadata.json ({os.path.getsize(pm):,} bytes)")

    print("=== [5/6] checks.py: running full generator checks + LibreOffice Calc ===")
    checks.run_checks(TASK_DIR)

    print("=== [6/6] verify.py: running independent zero-import verifier ===")
    verify.verify(TASK_DIR)
    print("=== MAKE COMPLETE: ALL 6 STAGES PASSED ===")


if __name__ == "__main__":
    main()
