#!/usr/bin/env python3
"""Master build orchestrator for ag_task8 v2 (DRPDN Denmark): build -> metadata -> results -> deliver -> writeup -> checks -> verify -> double rebuild."""
from __future__ import annotations

import hashlib
import os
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


def _dir_hashes(d: str) -> dict[str, str]:
    out = {}
    for fn in sorted(os.listdir(d)):
        p = os.path.join(d, fn)
        if os.path.isfile(p):
            out[fn] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


def main():
    build.build_target(os.path.join(TASK_DIR, "target"), write_zip=True)
    metadata.write_metadata()

    with tempfile.TemporaryDirectory(prefix="rebuild_ag8_") as tmpd:
        build.build_target(tmpd, write_zip=False)
        h1 = _dir_hashes(os.path.join(TASK_DIR, "target"))
        h2 = _dir_hashes(tmpd)
        assert h1 == h2, f"Byte-identical rebuild mismatch: {set(h1.items()) ^ set(h2.items())}"

    results.compute_all()
    deliver.build_golden()
    writeup.write_submission()
    checks.run_checks()
    verify.verify()
    print(f"Byte-identical rebuild PASS across {len(h1)} files.")


if __name__ == "__main__":
    main()
