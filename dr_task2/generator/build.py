#!/usr/bin/env python3
"""Master deterministic build entry point for dr_task2 Architecture 9 (v9).

Builds target/, golden/, submission.md, generator/figures.json, generator/effort.json,
metadata.json, target.zip, and viesr_2027_containment_order_golden.zip cleanly in one pass,
then executes checks.py and the independent unzip verifier verify.py.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK_DIR, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import corelib  # noqa: E402
import postprocess  # noqa: E402
import core  # noqa: E402
import pack  # noqa: E402
import goldens  # noqa: E402
import writeup  # noqa: E402
import checks  # noqa: E402
import verify  # noqa: E402


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    print("=== [1/6] Running core.build_spec & corelib verification ===")
    spec, diag = core.build_spec(core.PRIMARY_SEED, verbose=False)
    rc = corelib.run(spec)
    if rc != 0:
        sys.exit(rc)
    core.write_effort_and_figures(spec, diag, HERE)

    print("=== [2/6] Building input pack under dr_task2/target/ ===")
    _, pack_summary = pack.build_pack(seed=core.PRIMARY_SEED)
    print(f"Pack files: {len(pack_summary['files'])} | met_rows={pack_summary['met_rows']} | cems_rows={pack_summary['cems_rows']}")

    print("=== [3/6] Building golden deliverables under dr_task2/golden/ ===")
    goldens.build_goldens(diag)

    print("=== [4/6] Emitting submission.md, figures.json, and metadata.json ===")
    writeup.emit_submission_and_figures(spec, diag, pack_summary, task_dir=TASK_DIR)

    print("=== [5/6] Cutting deterministic ZIP archives (Europe/Brussels) ===")
    tdir = os.path.join(TASK_DIR, "target")
    gdir = os.path.join(TASK_DIR, "golden")
    tzip = os.path.join(TASK_DIR, "target.zip")
    gzip = os.path.join(TASK_DIR, "viesr_2027_containment_order_golden.zip")
    postprocess.zip_folder(tdir, tzip, prefix="", zone="Europe/Brussels")
    postprocess.zip_folder(gdir, gzip, prefix="", zone="Europe/Brussels")

    print("=== [6/6] Running checks.py and independent unzip verifier verify.py ===")
    ok_ck = checks.run_checks(spec, diag)
    ok_vf = verify.run_verify()

    for label, fp in [
        ("prompt.txt", os.path.join(TASK_DIR, "prompt.txt")),
        ("target.zip", tzip),
        ("viesr_2027_containment_order_golden.zip", gzip),
        ("submission.md", os.path.join(TASK_DIR, "submission.md")),
    ]:
        print(f"  MD5 {label:42s} {os.path.getsize(fp):10d} bytes  {_md5(fp)}")

    if not (ok_ck and ok_vf):
        sys.exit(1)
    print("BUILD PASS: dr_task2 Architecture 9")


if __name__ == "__main__":
    main()
