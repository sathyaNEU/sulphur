#!/usr/bin/env python3
"""End-to-end deterministic build pipeline for ag_task9 v3 (BCRBFA Canada)."""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run_step(script: str) -> None:
    print(f"=== Running {script} ===")
    subprocess.run([sys.executable, os.path.join(HERE, script)], check=True)


def main() -> None:
    for sc in ("build.py", "metadata.py", "results.py", "deliver.py", "writeup.py", "checks.py", "verify.py"):
        run_step(sc)
    print("ALL ag_task9 v3 BUILD STEPS COMPLETE.")


if __name__ == "__main__":
    main()
