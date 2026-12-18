#!/usr/bin/env python3
"""task33/generator/build.py: End-to-end deterministic build orchestrator for VMAMC (task33 Arch 11).

Pipeline:
  1. Clean and rebuild task33/target/ (docs.py + pack.py)
  2. Emit task33/metadata.json (metadata.py)
  3. Compute all golden figures, bands, rivals, and effort.json strictly from target/ (results.py)
  4. Build all 3 golden deliverables under task33/golden/ (deliver.py)
  5. Emit task33/submission.md from generator/figures.json (writeup.py)
  6. Stamp distinct authentic per-file mtimes via postprocess.own_mtimes and cut target.zip + task33_golden.zip via zip_folder (Europe/Oslo)
  7. Run checks.py (50+ assertions) and independent verify.py (unzip-only recompute)
"""
import datetime as dt
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import checks  # noqa: E402
import deliver  # noqa: E402
import docs  # noqa: E402
import metadata  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402
import verify  # noqa: E402
import world as WD  # noqa: E402
import writeup  # noqa: E402


def _parse_utc(iso_str):
    return dt.datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    out_root = None
    if "--out" in argv:
        idx = argv.index("--out")
        out_root = os.path.abspath(argv[idx + 1])

    if out_root:
        target_dir = os.path.join(out_root, "target")
        golden_dir = os.path.join(out_root, "golden")
        target_zip = os.path.join(out_root, "target.zip")
        golden_zip = os.path.join(out_root, "task33_golden.zip")
        sub_md = os.path.join(out_root, "submission.md")
        os.makedirs(target_dir, exist_ok=True)
        os.makedirs(golden_dir, exist_ok=True)
        docs.build_docs(target_dir)
        W = WD.load_world()
        pack.build_pack(target_dir, W=W)
        figs, _ = results.compute_all(target_dir=target_dir, write_files=False)
        pk = reader.read_pack(target_dir)
        deliver.build_deliverables(figs=figs, pack=pk, out_dir=golden_dir)
        writeup.build_submission(figs=figs, out_path=sub_md)
        pack_fallback = {k: _parse_utc(v) for k, v in WD.PACK_MTIMES.items()}
        gold_fallback = {k: _parse_utc(v) for k, v in WD.GOLDEN_MTIMES.items()}
        postprocess.own_mtimes(target_dir, pack_fallback)
        postprocess.own_mtimes(golden_dir, gold_fallback)
        postprocess.zip_folder(target_dir, target_zip, zone="Europe/Oslo")
        postprocess.zip_folder(golden_dir, golden_zip, zone="Europe/Oslo")
        return 0

    # Clean target/ and golden/ so zero stale artifacts survive from prior builds
    for d in (WD.TARGET_DIR, WD.GOLDEN_DIR):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)
    for z in (WD.TARGET_ZIP, WD.GOLDEN_ZIP):
        if os.path.exists(z):
            os.remove(z)

    print("[1/7] Building operational QA manual, Inspectorate notice, and field/lab memos...")
    docs.build_docs(WD.TARGET_DIR)

    print("[2/7] Cutting unified 2024-2026 operational monitoring network data files...")
    W = WD.load_world()
    counts = pack.build_pack(WD.TARGET_DIR, W=W)
    print("      Pack counts:", counts)

    print("[3/7] Writing task33/metadata.json...")
    metadata.build_metadata(counts=counts)

    print("[4/7] Computing all golden figures, 64-variant bands, rivals, and effort.json from target/...")
    figs, _ = results.compute_all(target_dir=WD.TARGET_DIR, write_files=True)
    print("      Golden call:", figs["golden_call"], f"| 64-variant unanimous: {figs['variant_calls_agree']}/64")

    print("[5/7] Building 3 golden deliverables and submission.md...")
    pk = reader.read_pack(WD.TARGET_DIR)
    deliver.build_deliverables(figs=figs, pack=pk, out_dir=WD.GOLDEN_DIR)
    writeup.build_submission(figs=figs, out_path=WD.SUBMISSION_MD)

    print("[6/7] Stamping distinct per-file mtimes and cutting target.zip + task33_golden.zip...")
    pack_fallback = {k: _parse_utc(v) for k, v in WD.PACK_MTIMES.items()}
    gold_fallback = {k: _parse_utc(v) for k, v in WD.GOLDEN_MTIMES.items()}
    postprocess.own_mtimes(WD.TARGET_DIR, pack_fallback)
    postprocess.own_mtimes(WD.GOLDEN_DIR, gold_fallback)
    postprocess.zip_folder(WD.TARGET_DIR, WD.TARGET_ZIP, zone="Europe/Oslo")
    postprocess.zip_folder(WD.GOLDEN_DIR, WD.GOLDEN_ZIP, zone="Europe/Oslo")

    print(f"      target.zip        size={os.path.getsize(WD.TARGET_ZIP):,} bytes  md5={_md5(WD.TARGET_ZIP)}")
    print(f"      task33_golden.zip size={os.path.getsize(WD.GOLDEN_ZIP):,} bytes  md5={_md5(WD.GOLDEN_ZIP)}")
    print(f"      prompt.txt        md5={_md5(WD.PROMPT_TXT)}")
    print(f"      submission.md     md5={_md5(WD.SUBMISSION_MD)}")

    print("[7/7] Running checks.py (50+ assertions) and verify.py (independent unzip recompute)...")
    ok_checks = checks.run_checks()
    ok_verify = verify.run_verify()
    if not (ok_checks and ok_verify):
        print("BUILD FAILED.")
        return 1
    print("BUILD COMPLETE: ALL CHECKS AND INDEPENDENT VERIFIER PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
