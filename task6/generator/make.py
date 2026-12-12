#!/usr/bin/env python3
"""task6/generator/make.py (Architecture 16): End-to-end deterministic build orchestrator.
Runs build.py -> results.py -> deliver.py -> writeup.py -> metadata.py in order and cuts
task6/target.zip and task6/golden.zip via postprocess.zip_folder (Europe/Helsinki) so zips
match disk byte-for-byte.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402


def run_step(script_name):
    path = os.path.join(HERE, script_name)
    print(f"=== Running {script_name} ===", flush=True)
    r = subprocess.run([sys.executable, path], cwd=REPO_DIR)
    if r.returncode != 0:
        sys.exit(r.returncode)


def main():
    for script in ("build.py", "results.py", "deliver.py", "writeup.py", "metadata.py"):
        run_step(script)
    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    target_zip = os.path.join(TASK_DIR, "target.zip")
    golden_zip = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(target_dir, target_zip, zone="Europe/Helsinki")
    postprocess.zip_folder(golden_dir, golden_zip, zone="Europe/Helsinki")
    print(f"Cut {target_zip} ({os.path.getsize(target_zip):,} bytes)")
    print(f"Cut {golden_zip} ({os.path.getsize(golden_zip):,} bytes)")


if __name__ == "__main__":
    main()
