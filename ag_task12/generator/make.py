#!/usr/bin/env python3
"""Master end-to-end build & byte-identical rebuild script for ag_task12 v2."""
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
    # Double scratch build to prove 100% byte-identical determinism across all 14 shipped files
    with tempfile.TemporaryDirectory(prefix="rb1_ag12_") as d1, tempfile.TemporaryDirectory(prefix="rb2_ag12_") as d2:
        build.build_pack(d1, None)
        build.build_pack(d2, None)
        h1, h2 = _dir_hashes(d1), _dir_hashes(d2)
        assert h1 == h2, f"Non-deterministic files: {[k for k in h1 if h1[k] != h2.get(k)]}"
        n_files = len(h1)

    build.build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
    metadata.write_metadata()
    results.compute_all()
    deliver.build_golden()
    writeup.write_submission()
    checks.run_checks()
    verify.verify()
    print(f"Byte-identical rebuild PASS across {n_files} files.")


if __name__ == "__main__":
    main()
