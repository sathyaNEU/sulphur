#!/usr/bin/env python3
"""Stage 3 pipeline for ag_task12 architecture 9:
build.py -> figures.py -> goldens.py -> writeup.py -> checks.py -> verify.py."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

STEPS = [
    ("build.py", "Cut target/, target.zip and metadata.json from the simulated records"),
    ("figures.py", "Run the estimators on the cut pack: figures.json and effort.json"),
    ("goldens.py", "Write the golden workbook and golden.zip from figures.json"),
    ("writeup.py", "Write submission.md from figures.json"),
    ("checks.py", "Bar block, semantic forks, stump distances, batteries, deletion test, read-back"),
    ("verify.py", "Independent recompute from target.zip on its own code path"),
]


def main():
    for script, desc in STEPS:
        print("\n=== [%s] %s ===" % (script, desc))
        r = subprocess.run([PY, os.path.join(HERE, script)], check=False, cwd=HERE)
        if r.returncode != 0:
            print("FAILED at %s (exit %d)" % (script, r.returncode))
            return r.returncode
    print("\n=== all %d steps passed ===" % len(STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
