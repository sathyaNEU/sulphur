#!/usr/bin/env python3
"""build.py: End-to-end deterministic Stage 3 orchestrator for task22 Architecture 19."""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_step(script: str) -> None:
    print(f"=== Running {script} ===", flush=True)
    subprocess.run([sys.executable, str(GEN_DIR / script)], check=True)


def run_once() -> tuple[str, str]:
    for script in ("pack.py", "analysis.py", "goldens.py", "writeup.py", "checks.py", "verify.py"):
        run_step(script)
    return sha256(TASK_DIR / "target.zip"), sha256(TASK_DIR / "golden.zip")


def main() -> int:
    if "--out" in sys.argv:
        idx = sys.argv.index("--out")
        out_dir = Path(sys.argv[idx + 1]).resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(GEN_DIR))
        import pack  # noqa: E402
        pack.cut_pack(target_dir=out_dir / "target", zip_path=out_dir / "target.zip")
        return 0
    check_repro = "--check-repro" in sys.argv
    h_t1, h_g1 = run_once()
    print(f"Build 1 SHA-256: target.zip={h_t1} | golden.zip={h_g1}", flush=True)
    if check_repro:
        print("=== Re-running pack.py + goldens.py for byte-identical determinism check ===", flush=True)
        run_step("pack.py")
        run_step("goldens.py")
        h_t2 = sha256(TASK_DIR / "target.zip")
        h_g2 = sha256(TASK_DIR / "golden.zip")
        print(f"Build 2 SHA-256: target.zip={h_t2} | golden.zip={h_g2}", flush=True)
        if h_t1 != h_t2:
            raise AssertionError(f"target.zip NOT byte-identical: {h_t1} vs {h_t2}")
        if h_g1 != h_g2:
            raise AssertionError(f"golden.zip NOT byte-identical: {h_g1} vs {h_g2}")
        print("BYTE-IDENTICAL REBUILD PASS (target.zip and golden.zip)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
