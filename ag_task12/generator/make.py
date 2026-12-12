#!/usr/bin/env python3
"""Master Stage 3 pipeline orchestrator for ag_task12 (v8):
build.py -> analysis.py -> goldens.py -> writeup.py -> checks.py -> verify.py.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

STEPS = [
    ("build.py", "Build 14 target/ files, target.zip, and metadata.json"),
    ("analysis.py", "Analyze cut target/ CSVs and emit figures.json + effort.json"),
    ("goldens.py", "Build golden/laurentian_buyout_valuation_fy28.xlsx and golden.zip"),
    ("writeup.py", "Emit submission.md strictly from figures.json"),
    ("checks.py", "Run Stage 3 assertions (IG, R1-R7, SF1-SF14, realism, distractors, Calc)"),
    ("verify.py", "Run independent zero-generator-import verifier on target.zip & golden.zip"),
]


def main():
    for script, desc in STEPS:
        print(f"\n=== [{script}] {desc} ===")
        r = subprocess.run([PY, os.path.join(HERE, script)], check=False)
        if r.returncode != 0:
            print(f"FAILED at {script} (exit {r.returncode})")
            return r.returncode
    print("\n=== ALL 6 STAGE 3 PIPELINE STEPS PASSED ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
