#!/usr/bin/env python3
"""Full build & verification pipeline for ag_task3 v2 (IRVEP Portugal)."""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _run(script: str, extra: list[str] | None = None) -> None:
    cmd = [sys.executable, os.path.join(HERE, script)] + (extra or [])
    subprocess.run(cmd, check=True)


def main():
    _run("build.py")
    _run("metadata.py")
    # Byte-identical double rebuild check
    with tempfile.TemporaryDirectory(prefix="rebuild_ag3_") as tmpd:
        _run("build.py", ["--out", tmpd])
        f_orig = sorted(os.listdir(TARGET_DIR))
        f_copy = sorted(os.listdir(tmpd))
        assert f_orig == f_copy, f"File list mismatch: {f_orig} vs {f_copy}"
        for fn in f_orig:
            h1, h2 = _sha256(os.path.join(TARGET_DIR, fn)), _sha256(os.path.join(tmpd, fn))
            assert h1 == h2, f"Byte-identical rebuild FAILED on {fn}: {h1} != {h2}"
        print(f"Byte-identical rebuild PASS across {len(f_orig)} files.")

    _run("results.py")
    _run("deliver.py")
    _run("writeup.py")
    _run("checks.py")
    _run("verify.py")


if __name__ == "__main__":
    main()
