#!/usr/bin/env python3
"""
task22/generator/make.py -- Architecture 12
Single master runner building the entire task22 bundle cleanly end to end:
  pack -> analysis -> goldens -> writeup -> checks -> verify
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

STEPS = ["pack.py", "analysis.py", "goldens.py", "writeup.py", "checks.py", "verify.py"]


def main():
    for script in STEPS:
        path = os.path.join(HERE, script)
        print(f"=== RUNNING {script} ===")
        subprocess.run([PY, path], check=True)
    print("\nALL MAKE STEPS PASSED.")


if __name__ == "__main__":
    main()
