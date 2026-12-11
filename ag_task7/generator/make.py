#!/usr/bin/env python3
"""End-to-end deterministic build pipeline for ag_task7 v2 (HMHQC Switzerland)."""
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


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    target_dir = os.path.join(TASK_DIR, "target")
    target_zip = os.path.join(TASK_DIR, "target.zip")
    build.build_pack(target_dir, target_zip)
    metadata.write_metadata()

    # Byte-identical scratch rebuild check
    with tempfile.TemporaryDirectory(prefix="rebuild_ag7_") as tmp:
        build.build_pack(tmp, None)
        f1 = sorted(os.listdir(target_dir))
        f2 = sorted(os.listdir(tmp))
        assert f1 == f2, f"File list mismatch: {f1} vs {f2}"
        for fn in f1:
            h1 = _sha256(os.path.join(target_dir, fn))
            h2 = _sha256(os.path.join(tmp, fn))
            assert h1 == h2, f"Non-deterministic rebuild on {fn}: {h1} != {h2}"

    results.compute_all(target_dir)
    deliver.build_goldens()
    writeup.write_submission()
    checks.run_checks()
    verify.verify()
    print(f"Byte-identical rebuild PASS across {len(f1)} files.")


if __name__ == "__main__":
    main()
