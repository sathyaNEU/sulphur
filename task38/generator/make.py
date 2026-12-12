#!/usr/bin/env python3
"""make.py: End-to-end deterministic Stage 3 build orchestrator for task38 Architecture 5.
Runs build.py -> analysis.py -> goldens.py -> writeup.py -> checks.py -> verify.py in strict order.

    python3 task38/generator/make.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

STEPS = [
    ("build.py", [PY, os.path.join(HERE, "build.py")]),
    ("analysis.py", [PY, os.path.join(HERE, "analysis.py")]),
    ("goldens.py", [PY, os.path.join(HERE, "goldens.py")]),
    ("writeup.py", [PY, os.path.join(HERE, "writeup.py")]),
    ("checks.py", [PY, os.path.join(HERE, "checks.py")]),
    ("verify.py", [PY, os.path.join(HERE, "verify.py")]),
]


def main():
    for name, cmd in STEPS:
        print(f"\n================ {name} ================")
        r = subprocess.run(cmd)
        if r.returncode != 0:
            print(f"ABORT: {name} exited {r.returncode}")
            return r.returncode
    print("\n================ ALL STAGE 3 BUILD STEPS PASSED ================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
