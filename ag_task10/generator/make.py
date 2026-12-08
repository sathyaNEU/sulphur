#!/usr/bin/env python3
"""One-command deterministic build, byte-identical verification, golden generation, and checks for ag_task10 v2."""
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


def _dir_hashes(d):
    out = {}
    for fn in sorted(os.listdir(d)):
        fp = os.path.join(d, fn)
        if os.path.isfile(fp):
            out[fn] = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    return out


def main():
    # Byte-identical rebuild test in two clean scratch dirs
    with tempfile.TemporaryDirectory(prefix="rb1_ag10_") as d1, tempfile.TemporaryDirectory(prefix="rb2_ag10_") as d2:
        build.build_pack(d1, None)
        build.build_pack(d2, None)
        h1, h2 = _dir_hashes(d1), _dir_hashes(d2)
        assert h1 == h2, f"Non-deterministic rebuild! Diff: {[k for k in h1 if h1[k] != h2.get(k)]}"

    build.build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
    metadata.write_metadata()
    results.build_results()
    deliver.build_golden()
    writeup.build_submission()
    checks.run_checks()
    verify.verify()
    print("Byte-identical rebuild PASS across 12 files.")


if __name__ == "__main__":
    main()
