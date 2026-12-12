#!/usr/bin/env python3
"""
task22/generator/make.py
========================
Clean end-to-end Stage 3 build orchestrator:
  1. Build target/ (13 CSVs + governing circular PDF via LibreOffice Writer) with distinct stamps
  2. Run full analysis strictly on target/ -> emit generator/figures.json + generator/effort.json
  3. Build golden/ (CSV + live-formula normalized XLSX, LibreOffice Calc verified) and cut target.zip + golden.zip
  4. Emit submission.md and metadata.json strictly from figures.json
  5. Run checks.py and independent verify.py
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
    tdir = os.path.join(TASK_DIR, "target")
    print("=== 1. Building target/ pack ===")
    build.build(tdir)

    print("\n=== 2. Running shipped-pack analysis -> figures.json & effort.json ===")
    res = analysis.run_full_analysis(tdir, write_outputs=True)

    print("\n=== 3. Building goldens, Calc audit, target.zip & golden.zip ===")
    goldens.build_goldens_and_zips(res=res, task_dir=TASK_DIR)

    print("\n=== 4. Emitting submission.md & metadata.json ===")
    writeup.write_submission(fig=res["figures"], task_dir=TASK_DIR)
    writeup.write_metadata(task_dir=TASK_DIR)

    print("\n=== 5. Running checks.py ===")
    checks.main()

    print("\n=== 6. Running independent verify.py ===")
    verify.main()


if __name__ == "__main__":
    main()
