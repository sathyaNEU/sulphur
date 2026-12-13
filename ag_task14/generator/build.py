#!/usr/bin/env python3
"""
ag_task14 v2 (Aotearoa Distributed Flex Ltd) — Master Deterministic Build Script
================================================================================
Runs pack -> analysis -> goldens -> checks -> verify in sequence.
Supports `--out <dir>` so `gates.py --full` parallel rebuild_twice never collides
with in-place checks on ag_task14/target/.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import analysis  # noqa: E402
import checks  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402
import verify  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    out_root = None
    if "--out" in sys.argv:
        out_root = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
        out_root.mkdir(parents=True, exist_ok=True)
    root = out_root if out_root is not None else TASK_DIR

    print("[1/5] Building input pack under target/ and target.zip ...")
    pack.build_pack(out_root=out_root)

    print("[2/5] Running shipped staging ETL and emitting figures.json & effort.json ...")
    analysis.analyze_pack(out_root=out_root)

    print("[3/5] Building golden deliverables, golden.zip, and submission.md ...")
    goldens.build_goldens(out_root=out_root)

    print("[4/5] Running checks.py (SF1-SF10, R1-R7, 448-combo sweep, 1-line ETL guard) ...")
    checks.run_checks(out_root=out_root)

    print("[5/5] Running independent bundle-only verify.py ...")
    verify.verify_bundle(out_root=out_root)

    print("SHA-256 digests:")
    print(f"  target.zip : {sha256_file(root / 'target.zip')}")
    print(f"  golden.zip : {sha256_file(root / 'golden.zip')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
