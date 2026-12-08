#!/usr/bin/env python3
"""Full end-to-end deterministic build orchestrator for ag_task10 v3."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    ("core.py", "Verify core mathematical laws & corelib v6"),
    ("build.py", "Generate 18 pack files (target/ + target.zip)"),
    ("metadata.py", "Write metadata.json provenance & checksums"),
    ("results.py", "Run blind analysis -> figures.json & effort.json"),
    ("deliver.py", "Build golden CSV, linked workbook & golden.zip"),
    ("writeup.py", "Emit submission.md strictly from figures.json"),
    ("checks.py", "Run SF1-SF12, relational integrity & Calc checks"),
    ("verify.py", "Independent zip-to-figures verification"),
]


def main():
    for script, label in STEPS:
        print(f"\n=== [{script}] {label} ===")
        subprocess.run([sys.executable, os.path.join(HERE, script)], check=True)
    print("\nALL ag_task10 v3 BUILD STEPS PASSED.")


if __name__ == "__main__":
    main()
