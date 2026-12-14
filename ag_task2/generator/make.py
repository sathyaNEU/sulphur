#!/usr/bin/env python3
"""Master build script for ag_task2 v8 HLE (Slovenia 2027 Municipal Housing Equalization Reserve-Tier Filing):
1. Verifies byte-identical pack rebuilds across two isolated temporary directories (all 12 files + target.zip)
2. Builds target/ and target.zip (12 multi-format files: PDF, JSON, XLSX, CSV, TSV, SQLITE)
3. Generates metadata.json, figures.json, effort.json (25/25/25 + 15 Rec + 10 IF = 100.0)
4. Builds golden deliverables (5-tab Calc-cached XLSX + JSON filing manifest) and golden.zip
5. Generates submission.md strictly from figures.json
6. Runs checks.py (SF1-SF9 + unimodality + biconnected graph + Calc-cached formula audit + distractor invariance + 0 em/en dashes)
7. Runs verify.py (completely independent zero-shared-code verification from target.zip)
"""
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


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_byte_identical_pack():
    with tempfile.TemporaryDirectory(prefix="ag2v8_detA_") as d1, tempfile.TemporaryDirectory(prefix="ag2v8_detB_") as d2:
        t1, z1 = os.path.join(d1, "target"), os.path.join(d1, "target.zip")
        t2, z2 = os.path.join(d2, "target"), os.path.join(d2, "target.zip")
        build.build_pack(t1, z1)
        build.build_pack(t2, z2)
        f1, f2 = sorted(os.listdir(t1)), sorted(os.listdir(t2))
        assert f1 == f2, f"File lists differ: {f1} vs {f2}"
        diffs = [(fn, _sha256(os.path.join(t1, fn))[:12], _sha256(os.path.join(t2, fn))[:12])
                 for fn in f1 if _sha256(os.path.join(t1, fn)) != _sha256(os.path.join(t2, fn))]
        assert not diffs, f"Non-deterministic pack files: {diffs}"
        hz1, hz2 = _sha256(z1), _sha256(z2)
        assert hz1 == hz2, f"target.zip not byte-identical: {hz1[:12]} vs {hz2[:12]}"
        print(f"BYTE-IDENTICAL PACK PASS: all {len(f1)} files + target.zip SHA256={hz1[:16]}")


def run_all(skip_repro=False):
    if not skip_repro:
        check_byte_identical_pack()
    build.build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
    metadata.write_metadata()
    results.compute_all()
    deliver.build_golden()
    writeup.write_submission()
    checks.check_all()
    verify.verify_independent()
    print("MAKE ALL PASS: ag_task2 v8 HLE built, verified, and reconciled.")


if __name__ == "__main__":
    run_all(skip_repro=("--fast" in sys.argv))
