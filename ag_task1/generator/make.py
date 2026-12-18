#!/usr/bin/env python3
"""make.py: End-to-end deterministic build orchestrator for ag_task1 v7.5.

Sequence:
  1. build.py   -> target/ (18 files) + target.zip + metadata.json
  2. results.py -> generator/figures.json + generator/effort.json (pack-only via analysis.py)
  3. deliver.py -> golden/ (CSV, PY, Calc-recalculated XLSX) + golden.zip
  4. writeup.py -> submission.md (strictly from figures.json)
  5. checks.py  -> full Stage 3 assertions (pack, docs, parity, independence, goldens)
  6. verify.py  -> completely independent bundle-only verifier
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    ("build.py", "Building pack (target/, target.zip, metadata.json)"),
    ("results.py", "Computing pack-only figures.json and effort.json"),
    ("deliver.py", "Building golden deliverables (CSV, PY, XLSX) and golden.zip"),
    ("writeup.py", "Writing submission.md from figures.json"),
    ("checks.py", "Running Stage 3 checks"),
    ("verify.py", "Running independent bundle-only verifier"),
]


def main():
    for script, desc in STEPS:
        print(f"\n>>> [{script}] {desc}")
        cp = subprocess.run([sys.executable, os.path.join(HERE, script)], check=False)
        if cp.returncode != 0:
            print(f"ABORT: {script} exited with code {cp.returncode}")
            sys.exit(cp.returncode)
    print("\n=== make.py COMPLETE: all 6 stages passed ===")


if __name__ == "__main__":
    main()
