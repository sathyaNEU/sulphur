#!/usr/bin/env python3
"""One-command deterministic build, double-rebuild verification, checks, and independent verify for ag_task12."""
import hashlib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build  # noqa: E402
import checks  # noqa: E402
import deliver  # noqa: E402
import metadata  # noqa: E402
import results  # noqa: E402
import verify  # noqa: E402
import writeup  # noqa: E402


def _dir_hashes(path):
    out = {}
    for root, _, files in os.walk(path):
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, path)
            out[rel] = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    return out


def main():
    build.build_target()
    metadata.write_metadata()
    results.compute_all()
    deliver.build_golden()
    writeup.write_submission()
    checks.run_checks()
    verify.verify_independent()

    # Byte-identical rebuild proof across two fresh scratch directories
    with tempfile.TemporaryDirectory(prefix="rb1_ag12_") as d1, tempfile.TemporaryDirectory(prefix="rb2_ag12_") as d2:
        subprocess.run([sys.executable, os.path.join(HERE, "build.py"), "--out", d1], check=True)
        subprocess.run([sys.executable, os.path.join(HERE, "build.py"), "--out", d2], check=True)
        h1 = _dir_hashes(d1)
        h2 = _dir_hashes(d2)
        assert h1 == h2, f"Byte-identical rebuild mismatch: {set(h1.items()) ^ set(h2.items())}"
        print(f"Byte-identical rebuild PASS across {len(h1)} files.")


if __name__ == "__main__":
    main()
