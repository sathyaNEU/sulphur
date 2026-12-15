#!/usr/bin/env python3
"""task22/generator/pack.py -- Cut task22/target/ and task22/target.zip cleanly (Arch 19).

Every file gets a distinct UTC mtime strictly >= its internal export/record
timestamps and <= as_of (2026-06-30), and target.zip is packed with
postprocess.zip_folder(..., prefix='target/', zone='Pacific/Auckland').
"""
import datetime as dt
import shutil
import sys
from pathlib import Path

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
REPO_ROOT = TASK_DIR.parent
WRITERS_DIR = REPO_ROOT / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

sys.path.insert(0, str(GEN_DIR))
sys.path.insert(0, str(WRITERS_DIR))

import core  # noqa: E402
import docs  # noqa: E402
import postprocess  # noqa: E402
import world  # noqa: E402

# Distinct per-file UTC mtimes, every one strictly >= internal timestamps and <= 2026-06-30
EXPORT_MTIMES = {
    "scada_cutover_notice_fy2024.txt": dt.datetime(2024, 3, 14, 4, 18, 30, tzinfo=dt.timezone.utc),
    "wcgl_network_assets.sqlite": dt.datetime(2026, 4, 11, 2, 35, 18, tzinfo=dt.timezone.utc),
    "subtransmission_circuit_register.xml": dt.datetime(2026, 4, 12, 5, 11, 44, tzinfo=dt.timezone.utc),
    "feeder_monthly_transfer_outages_2021_2026.csv": dt.datetime(2026, 4, 18, 3, 14, 22, tzinfo=dt.timezone.utc),
    "feeder_control_switching_log_2021_2026.csv": dt.datetime(2026, 4, 19, 2, 17, 44, tzinfo=dt.timezone.utc),
    "substation_bay_thermal_trips_2019_2026.csv": dt.datetime(2026, 4, 20, 1, 49, 10, tzinfo=dt.timezone.utc),
    "bay_load_settlement_revisions.jsonl": dt.datetime(2026, 4, 21, 6, 22, 51, tzinfo=dt.timezone.utc),
    "niwa_canterbury_otago_weather_2019_2026.tsv": dt.datetime(2026, 4, 22, 0, 58, 17, tzinfo=dt.timezone.utc),
    "transpower_gxp_spot_prices_2024_2026.json": dt.datetime(2026, 4, 22, 4, 31, 5, tzinfo=dt.timezone.utc),
    "regional_restoration_tickets_2022_2026.csv": dt.datetime(2026, 4, 23, 2, 44, 39, tzinfo=dt.timezone.utc),
    "nz_south_island_hydro_storage_2020_2026.xlsx": dt.datetime(2026, 4, 27, 4, 41, 9, tzinfo=dt.timezone.utc),
    "wcgl_amp_fy2029_capital_standard.pdf": dt.datetime(2026, 5, 19, 4, 28, 42, tzinfo=dt.timezone.utc),
    "wcgl_fy2029_workstream_parameters.xlsx": dt.datetime(2026, 6, 11, 3, 47, 33, tzinfo=dt.timezone.utc),
}


def cut_pack(target_dir=None, zip_path=None, seed=core.DEFAULT_SEED):
    target_dir = Path(target_dir) if target_dir else (TASK_DIR / "target")
    zip_path = Path(zip_path) if zip_path else (TASK_DIR / "target.zip")
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    world.build_world(target_dir, seed=seed)
    docs.build_docs(target_dir)

    found = sorted(p.name for p in target_dir.iterdir() if p.is_file())
    expected = sorted(EXPORT_MTIMES.keys())
    assert found == expected, f"Pack file mismatch: found={found}, expected={expected}"

    postprocess.own_mtimes(str(target_dir), EXPORT_MTIMES)
    if zip_path.exists():
        zip_path.unlink()
    postprocess.zip_folder(str(target_dir), str(zip_path), prefix="target/", zone="Pacific/Auckland")
    return len(found), zip_path.stat().st_size


if __name__ == "__main__":
    n, sz = cut_pack()
    print(f"pack.py OK (Arch 19): {n} files packed into task22/target.zip ({sz:,} bytes)")
