#!/usr/bin/env python3
"""Build the ag_task14 v14 golden deliverables under <out_dir>/golden/ and <out_dir>/golden.zip.

Copies deliverable_etl.py verbatim as golden/ercot_summer2028_adequacy_etl.py,
executes it against <out_dir>/target/ to produce the CSV adequacy schedule and
live-formula Excel appraisal workbook directly from the cut input pack, normalizes
the workbook into Excel 16 OOXML dialect with shared strings via postprocess,
sets distinct post-as_of timestamps (2026-12-16), and cuts golden.zip containing
strictly the three requested deliverables.
"""
import datetime as dt
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO = TASK_DIR.parent
WRITERS = REPO / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"
sys.path.insert(0, str(WRITERS))
import postprocess  # noqa: E402

ORG = "Texas Bulk Reliability Planning Council"
PY_NAME = "ercot_summer2028_adequacy_etl.py"
CSV_NAME = "ercot_summer2028_adequacy_schedule.csv"
XLSX_NAME = "ercot_summer2028_adequacy_appraisal.xlsx"

# Distinct post-as_of stamps (as_of = 2026-12-15; deliverables finalized 2026-12-16)
GOLDEN_STAMPS = {
    PY_NAME: dt.datetime(2026, 12, 16, 15, 11, 24, tzinfo=dt.timezone.utc),
    CSV_NAME: dt.datetime(2026, 12, 16, 16, 42, 8, tzinfo=dt.timezone.utc),
}
XLSX_CREATED = "2026-12-16T14:20:00Z"
XLSX_MODIFIED = "2026-12-16T16:48:00Z"


def build_goldens(out_dir: Path, cut_zip: bool = True) -> Path:
    out_dir = Path(out_dir).resolve()
    target_dir = out_dir / "target"
    golden_dir = out_dir / "golden"
    if golden_dir.exists():
        shutil.rmtree(golden_dir)
    golden_dir.mkdir(parents=True, exist_ok=True)

    # 1. Ship the standalone ETL deliverable verbatim
    etl_dst = golden_dir / PY_NAME
    shutil.copy2(HERE / "deliverable_etl.py", etl_dst)
    etl_dst.chmod(0o755)

    # 2. Execute the shipped ETL script directly against the cut target/ pack
    proc = subprocess.run(
        [sys.executable, str(etl_dst), "--input-dir", str(target_dir), "--out-dir", str(golden_dir)],
        capture_output=True,
        text=True,
        check=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())

    # 3. Normalize golden workbook into native Excel 16 OOXML dialect with shared strings
    xlsx_path = golden_dir / XLSX_NAME
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Alejandro Simpson",
        last_by="Alejandro Simpson",
        created=XLSX_CREATED,
        modified=XLSX_MODIFIED,
        title="ERCOT Summer 2028 Bulk-System Resource Adequacy Appraisal",
        excel=True,
        company=ORG,
    )

    # 4. Assign distinct post-as_of modification times and cut golden.zip
    postprocess.own_mtimes(str(golden_dir), GOLDEN_STAMPS)
    if cut_zip:
        zip_path = out_dir / "golden.zip"
        postprocess.zip_folder(str(golden_dir), str(zip_path), prefix="", zone="America/Chicago")

    return golden_dir


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else TASK_DIR
    gdir = build_goldens(out, cut_zip=True)
    files = sorted(p.name for p in gdir.iterdir() if p.is_file())
    print(f"GOLDENS BUILT: {gdir} ({len(files)} files) + {out / 'golden.zip'}")
    for f in files:
        print(f"  - {f:48s} {(gdir / f).stat().st_size:>10,d} bytes")
