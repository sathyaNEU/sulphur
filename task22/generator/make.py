#!/usr/bin/env python3
"""
task22/generator/make.py
========================
Single deterministic end-to-end build script for task22 Architecture 11:
  core -> build -> analysis -> goldens -> writeup -> checks -> verify
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

STEPS = [
    ("core.py",     [PY, os.path.join(HERE, "core.py")]),
    ("build.py",    [PY, os.path.join(HERE, "build.py")]),
    ("analysis.py", [PY, os.path.join(HERE, "analysis.py")]),
    ("goldens.py",  [PY, os.path.join(HERE, "goldens.py")]),
    ("writeup.py",  [PY, os.path.join(HERE, "writeup.py")]),
    ("checks.py",   [PY, os.path.join(HERE, "checks.py")]),
    ("verify.py",   [PY, os.path.join(HERE, "verify.py")]),
]


def main():
    for name, cmd in STEPS:
        print(f"\n=== Running {name} ===")
        r = subprocess.run(cmd, cwd=os.path.dirname(HERE))
        if r.returncode != 0:
            print(f"FAILED at {name} (exit {r.returncode})")
            sys.exit(r.returncode)
    print("\nALL 7 BUILD STEPS PASSED.")


if __name__ == "__main__":
    main()
