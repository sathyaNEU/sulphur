#!/usr/bin/env python3
"""Master Stage 3 build orchestrator for ag_task4 (architecture v3).

Runs the full deterministic build order cleanly:
  1. build.py      -> cut target/ (12 multi-format files with distinct pre-as-of timestamps)
  2. analysis.py   -> compute figures.json and effort.json strictly from target/
  3. metadata.py   -> write metadata.json (provenance outside target/)
  4. deliver.py    -> build 3 golden deliverables (Calc-verified XLSX, CSV, PPTX) + target.zip & golden.zip
  5. writeup.py    -> generate submission.md from figures.json
  6. checks.py     -> run 50+ Stage 3 bar-block, fork, realism, and consistency assertions
  7. verify.py     -> run independent zero-shared-code verifier on shipped files
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def main():
    steps = [
        ("build.py", [PY, os.path.join(HERE, "build.py")]),
        ("analysis.py", [PY, os.path.join(HERE, "analysis.py")]),
        ("metadata.py", [PY, os.path.join(HERE, "metadata.py")]),
        ("deliver.py", [PY, os.path.join(HERE, "deliver.py")]),
        ("writeup.py", [PY, os.path.join(HERE, "writeup.py")]),
        ("checks.py", [PY, os.path.join(HERE, "checks.py")]),
        ("verify.py", [PY, os.path.join(HERE, "verify.py")]),
    ]
    for name, cmd in steps:
        print(f"==> Running {name} ...", flush=True)
        r = subprocess.run(cmd, cwd=os.path.dirname(HERE))
        if r.returncode != 0:
            print(f"FAILED at {name} (exit {r.returncode})", file=sys.stderr)
            return r.returncode
    print("MAKE PASS: full ag_task4 v3 build, deliverables, checks, and independent verify succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
