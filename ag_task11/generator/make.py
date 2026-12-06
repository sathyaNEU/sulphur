#!/usr/bin/env python3
"""Master end-to-end build script for ag_task11 with byte-identical rebuild verification."""
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _run(script):
    subprocess.run([sys.executable, os.path.join(HERE, script)], check=True)


def run_build(verify_identical=True):
    for step in ("build.py", "results.py", "deliver.py", "writeup.py", "metadata.py"):
        _run(step)
    if verify_identical:
        h1_t, h1_g = _sha(TARGET_ZIP), _sha(GOLDEN_ZIP)
        for step in ("build.py", "results.py", "deliver.py", "writeup.py", "metadata.py"):
            _run(step)
        h2_t, h2_g = _sha(TARGET_ZIP), _sha(GOLDEN_ZIP)
        assert h1_t == h2_t, f"Non-deterministic target.zip: {h1_t} vs {h2_t}"
        assert h1_g == h2_g, f"Non-deterministic golden.zip: {h1_g} vs {h2_g}"
        print(f"Byte-identical rebuild PASS: target={h1_t[:16]}, golden={h1_g[:16]}")
    _run("checks.py")
    _run("verify.py")


if __name__ == "__main__":
    run_build(verify_identical=("--once" not in sys.argv))
