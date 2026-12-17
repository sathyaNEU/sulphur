#!/usr/bin/env python3
"""Master build script for ag_task1 v6:
1. Verifies byte-identical pack rebuilds across two isolated temporary directories
2. Builds target/ and target.zip (12 files across 6 formats)
3. Generates metadata.json, figures.json, effort.json
4. Builds golden deliverables (pinheiros_2027_capacity_model.xlsx + pinheiros_2027_capacity_committee_deck.pptx) and golden.zip
5. Generates submission.md strictly from figures.json
6. Runs checks.py (50+ assertions: R1-R7, SF1-SF12, realism, distractor deletion, PDF/XLSX/PPTX)
7. Runs verify.py (completely independent zero-shared-code verification)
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
    with tempfile.TemporaryDirectory(prefix="ag1v6_detA_") as d1, tempfile.TemporaryDirectory(prefix="ag1v6_detB_") as d2:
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
        assert hz1 == hz2, f"Non-deterministic target.zip: {hz1[:12]} vs {hz2[:12]}"
        print(f"BYTE-IDENTICAL PACK REBUILD PASS: {len(f1)}/12 files + target.zip SHA256={hz1[:16]}")


def main():
    check_byte_identical_pack()
    build.build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
    metadata.write_metadata()
    results.compute_all()
    deliver.build_goldens()
    writeup.write_submission()
    checks.run_all_checks()
    verify.verify_independent()
    print("=== ag_task1 v6 FULL MAKE COMPLETE ===")


if __name__ == "__main__":
    main()
