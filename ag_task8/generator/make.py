#!/usr/bin/env python3
"""Master reproducible build orchestrator for ag_task8 (including byte-identical rebuild verification)."""
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")


def _sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _run(script: str):
    subprocess.run([sys.executable, os.path.join(HERE, script)], check=True)


def run_build(verify_identical: bool = True):
    steps = ["build.py", "results.py", "deliver.py", "writeup.py", "metadata.py"]
    for s in steps:
        _run(s)
    t1, g1 = _sha(TARGET_ZIP), _sha(GOLDEN_ZIP)
    if verify_identical:
        for s in steps:
            _run(s)
        t2, g2 = _sha(TARGET_ZIP), _sha(GOLDEN_ZIP)
        assert t1 == t2, f"Non-deterministic target.zip: {t1} != {t2}"
        assert g1 == g2, f"Non-deterministic golden.zip: {g1} != {g2}"
        print(f"Byte-identical rebuild PASS: target={t1}, golden={g1}")
    _run("checks.py")
    _run("verify.py")


if __name__ == "__main__":
    run_build(verify_identical=("--once" not in sys.argv))
