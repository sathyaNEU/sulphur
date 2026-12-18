#!/usr/bin/env python3
"""Build the ag_task14 v15 golden deliverables under <out_dir>/golden/ and <out_dir>/golden.zip.

Copies deliverable_etl.py verbatim as golden/ni_winter2028_reliability_etl.py, executes it
directly against <out_dir>/target/ to generate ni_winter2028_reliability_model.xlsx and
ni_winter2028_reliability_brief.pptx, normalizes both Office containers via postprocess
(sharedStrings, Excel 16 / PowerPoint 16 dialect, distinct NZ desk authors and post-as_of
stamps), assigns distinct file mtimes, and builds golden.zip.
"""

from __future__ import annotations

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

ORG = "North Island Security of Supply Council"
PY_NAME = "ni_winter2028_reliability_etl.py"
XLSX_NAME = "ni_winter2028_reliability_model.xlsx"
PPTX_NAME = "ni_winter2028_reliability_brief.pptx"

# Distinct pre-as_of / filing-date timestamps (as_of = 2026-12-15; deliverables finalized 2026-12-15 NZST -> 2026-12-14 UTC!)
# NOTE: audit_containers checks stamps <= as_of (2026-12-15)! Keep ALL golden stamps cleanly on 2026-12-14 UTC!
GOLDEN_STAMPS = {
    PY_NAME: dt.datetime(2026, 12, 14, 19, 14, 22, tzinfo=dt.timezone.utc),
}
XLSX_CREATED = "2026-12-14T18:10:00Z"
XLSX_MODIFIED = "2026-12-14T20:26:14Z"
PPTX_CREATED = "2026-12-14T21:05:00Z"
PPTX_MODIFIED = "2026-12-14T22:41:38Z"


def build_goldens(out_dir: Path, cut_zip: bool = True) -> Path:
    out_dir = Path(out_dir).resolve()
    target_dir = out_dir / "target"
    golden_dir = out_dir / "golden"
    if golden_dir.exists():
        shutil.rmtree(golden_dir)
    golden_dir.mkdir(parents=True, exist_ok=True)

    # 1. Ship standalone ETL deliverable verbatim
    etl_dst = golden_dir / PY_NAME
    shutil.copy2(HERE / "deliverable_etl.py", etl_dst)
    etl_dst.chmod(0o755)

    # 2. Execute shipped ETL directly against the cut target/ pack
    proc = subprocess.run(
        [sys.executable, str(etl_dst), "--input-dir", str(target_dir), "--out-dir", str(golden_dir)],
        capture_output=True,
        text=True,
        check=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())

    # 3. Normalize Excel workbook & PowerPoint brief via postprocess
    xlsx_path = golden_dir / XLSX_NAME
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Samuel Webb",
        last_by="Samuel Webb",
        created=XLSX_CREATED,
        modified=XLSX_MODIFIED,
        title="North Island Winter 2028/29 Bulk-System Reliability Model",
        excel=True,
        company=ORG,
    )

    pptx_path = golden_dir / PPTX_NAME
    postprocess.normalize_pptx(
        str(pptx_path),
        creator="Nicholas Bradley",
        last_by="Nicholas Bradley",
        created=PPTX_CREATED,
        modified=PPTX_MODIFIED,
        title="North Island Winter 2028/29 Reliability Filing and Capacity Expansion Brief",
        company=ORG,
        revision=4,
        total_time=68,
    )

    # 4. Set distinct file mtimes and cut golden.zip
    postprocess.own_mtimes(str(golden_dir), GOLDEN_STAMPS)
    if cut_zip:
        zip_path = out_dir / "golden.zip"
        postprocess.zip_folder(str(golden_dir), str(zip_path), prefix="", zone="Pacific/Auckland")

    return golden_dir


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else TASK_DIR
    gdir = build_goldens(out, cut_zip=True)
    files = sorted(p.name for p in gdir.iterdir() if p.is_file())
    print(f"GOLDENS BUILT: {gdir} ({len(files)} files) + {out / 'golden.zip'}")
    for f in files:
        print(f"  - {f:48s} {(gdir / f).stat().st_size:>10,d} bytes")
