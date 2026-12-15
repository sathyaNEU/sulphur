#!/usr/bin/env python3
"""pack.py: Builds all non-PDF files in task4/target/ directly from core.simulate_world().

Produces 10 data, schedule, config, correspondence, and distractor files (alongside the 2 PDFs
written by docs.py = 12 usable files spanning 7 formats: .pdf, .db, .json, .csv, .xlsx, .tsv, .txt):
  1. surge_index_6h_2023_2026.db             (SQLite: v1 milli-index 2023-2024, v2 base index 2025-2026)
  2. telemetry_release_changelog_2024_2026.json
  3. submodel_calibration_matrix_2024_2026.csv (714 raw / 700 FINAL rows x 598 cols, >200 pages)
  4. submodel_registry_2026.xlsx             (Active_Submodels + Calibration_Calendar)
  5. baseline_drift_streams_2025_2026.csv    (22,440 raw / 21,600 settled rows = 120 x 180)
  6. horizon_exposure_schedule_2027_2028.xlsx (Board_Ratified_Dec2026 + Provisional_Q3_2026)
  7. workload_stream_registry_2026.json      (120 active workload streams metadata)
  8. ab_console_latency_experiment_2026.tsv  (unlabelled distractor #1, 480 rows)
  9. api_token_rate_tiers_2026.json          (unlabelled distractor #2)
 10. sla_governance_correspondence_2026.txt  (internal email exchange confirming ratification & cutover)

Deterministic (fixed seeds), zero boilerplate cleaning tells, zero dates after 2026-12-31.
"""
import csv
import datetime as dt
import hashlib
import json
import math
import os
import sqlite3
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

import core
import postprocess

COMPANY = "Aldercrest Statistical Systems Inc."
PACK_SEED = 415202607

# Distinct pre-as-of UTC save timestamps for every non-container export in target/
EXPORT_TIMESTAMPS = {
    "api_token_rate_tiers_2026.json": dt.datetime(2026, 10, 7, 15, 18, 42, tzinfo=dt.timezone.utc),
    "ab_console_latency_experiment_2026.tsv": dt.datetime(2026, 11, 19, 19, 33, 50, tzinfo=dt.timezone.utc),
    "telemetry_release_changelog_2024_2026.json": dt.datetime(2026, 12, 15, 16, 41, 9, tzinfo=dt.timezone.utc),
    "sla_governance_correspondence_2026.txt": dt.datetime(2026, 12, 21, 15, 52, 6, tzinfo=dt.timezone.utc),
    "submodel_calibration_matrix_2024_2026.csv": dt.datetime(2026, 12, 31, 7, 14, 33, tzinfo=dt.timezone.utc),
    "baseline_drift_streams_2025_2026.csv": dt.datetime(2026, 12, 31, 9, 27, 44, tzinfo=dt.timezone.utc),
    "workload_stream_registry_2026.json": dt.datetime(2026, 12, 31, 16, 48, 21, tzinfo=dt.timezone.utc),
    "surge_index_6h_2023_2026.db": dt.datetime(2026, 12, 31, 18, 7, 12, tzinfo=dt.timezone.utc),
}

# Container timestamps (XLSX inside target/)
SUBMODEL_REG_CREATED = "2026-01-14T15:10:00Z"
SUBMODEL_REG_MODIFIED = "2026-12-31T15:20:00Z"
SCHEDULE_CREATED = "2026-09-24T13:15:00Z"
SCHEDULE_MODIFIED = "2026-12-16T17:42:00Z"


def _hex_tag(key, length=6):
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:length].upper()


def _style_sheet(ws, col_widths, num_fmts=None, freeze="A2"):
    """Apply clean corporate Excel styling compatible with postprocess.excel_dialect."""
    header_fill = PatternFill("solid", fgColor="1F3864")
    stripe_fill = PatternFill("solid", fgColor="F4F7FB")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1A1A1A")
    thin = Side(style="thin", color="D0D7DE")
    med = Side(style="medium", color="1F3864")
    hdr_border = Border(bottom=med, top=thin, left=thin, right=thin)
    cell_border = Border(bottom=thin, top=thin, left=thin, right=thin)

    ws.views.sheetView[0].showGridLines = True
    ws.freeze_panes = freeze

    max_row = ws.max_row
    max_col = ws.max_column
    for c in range(1, max_col + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = hdr_border
        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 24

    for r in range(2, max_row + 1):
        ws.row_dimensions[r].height = 18
        for c in range(1, max_col + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = body_font
            cell.border = cell_border
            if r % 2 == 1:
                cell.fill = stripe_fill
            if num_fmts and c in num_fmts:
                cell.number_format = num_fmts[c]
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    for idx, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    ws.auto_filter.ref = f"A1:{get_column_letter(max_col)}{max_row}"


def _build_surge_db(out_dir, X1, rng):
    """Write surge_index_6h_2023_2026.db with v1 (milli-index, 2023-2024) and v2 (base index, 2025-2026)."""
    db_path = os.path.join(out_dir, "surge_index_6h_2023_2026.db")
    if os.path.exists(db_path):
        os.remove(db_path)

    start = dt.datetime(2023, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    cutover = dt.datetime(2025, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    asof = dt.datetime(2026, 12, 31, 18, 0, 0, tzinfo=dt.timezone.utc)

    # Confirm T1 = 5844 spans exactly 2023-01-01 00:00 UTC to 2026-12-31 18:00 UTC
    end_ts = start + dt.timedelta(hours=6 * (len(X1) - 1))
    assert end_ts == asof, (end_ts, asof)

    nodes_v1 = ["tor-ing-01", "tor-ing-02", "mtl-ing-04", "yvr-ing-03"]
    probs_v1 = [0.34, 0.29, 0.21, 0.16]
    nodes_v2 = ["af4-tor-a", "af4-tor-b", "af4-mtl-a", "af4-yyc-a", "af4-yvr-a"]
    probs_v2 = [0.27, 0.24, 0.19, 0.16, 0.14]

    rows_v1 = []
    rows_v2 = []
    cut_extract = dt.datetime(2026, 12, 31, 18, 6, 0, tzinfo=dt.timezone.utc)
    for t, val in enumerate(X1):
        ts = start + dt.timedelta(hours=6 * t)
        delay_sec = int(rng.integers(45, 780))
        ing = min(ts + dt.timedelta(seconds=delay_sec), cut_extract)
        win_str = ts.strftime("%Y-%m-%dT%H:%M:%SZ")
        ing_str = ing.strftime("%Y-%m-%dT%H:%M:%SZ")
        if ts < cutover:
            uid = f"SV1-{ts.strftime('%y%m%d')}-{_hex_tag(f'v1:{t}:{win_str}', 6)}"
            node = str(rng.choice(nodes_v1, p=probs_v1))
            rows_v1.append((uid, win_str, round(float(val) * 1000.0, 4), node, ing_str))
        else:
            uid = f"SV2-{ts.strftime('%y%m%d')}-{_hex_tag(f'v2:{t}:{win_str}', 6)}"
            node = str(rng.choice(nodes_v2, p=probs_v2))
            rows_v2.append((uid, win_str, round(float(val), 7), node, ing_str))

    assert len(rows_v1) == 2924 and len(rows_v2) == 2920

    # Shuffle in realistic multi-day batch order so analysts must sort by window_utc
    perm1 = rng.permutation(len(rows_v1))
    perm2 = rng.permutation(len(rows_v2))
    rows_v1 = [rows_v1[i] for i in perm1]
    rows_v2 = [rows_v2[i] for i in perm2]

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("PRAGMA journal_mode = DELETE;")
    cur.execute("""
        CREATE TABLE surge_telemetry_v1 (
            record_uid TEXT PRIMARY KEY,
            window_utc TEXT NOT NULL,
            surge_milli_idx REAL NOT NULL,
            cluster_node TEXT NOT NULL,
            ingested_at_utc TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE surge_telemetry_v2 (
            record_uid TEXT PRIMARY KEY,
            window_utc TEXT NOT NULL,
            surge_idx REAL NOT NULL,
            cluster_node TEXT NOT NULL,
            ingested_at_utc TEXT NOT NULL
        );
    """)
    cur.executemany(
        "INSERT INTO surge_telemetry_v1 (record_uid, window_utc, surge_milli_idx, cluster_node, ingested_at_utc) VALUES (?, ?, ?, ?, ?);",
        rows_v1,
    )
    cur.executemany(
        "INSERT INTO surge_telemetry_v2 (record_uid, window_utc, surge_idx, cluster_node, ingested_at_utc) VALUES (?, ?, ?, ?, ?);",
        rows_v2,
    )
    conn.commit()
    conn.close()

    # Return FY2025 summary stats for prior_cycle_model_review_2025.pdf
    x_2025 = np.array([r[2] for r in rows_v2 if r[1].startswith("2025-")], dtype=float)
    return {
        "n_v1": len(rows_v1),
        "n_v2": len(rows_v2),
        "fy2025_windows": int(len(x_2025)),
        "fy2025_mean_surge": float(np.mean(x_2025)),
        "fy2025_p95_surge": float(np.quantile(x_2025, 0.95)),
        "fy2025_max_surge": float(np.max(x_2025)),
        "fy2025_exceed_12_5_count": int(np.sum(x_2025 > 12.5)),
    }


def _build_changelog_json(out_dir):
    """Write telemetry_release_changelog_2024_2026.json documenting v4.1.0 cutover and 4 routine releases."""
    payload = {
        "platform": "AtlasForecast 4",
        "organization": COMPANY,
        "maintainer": "Deborah Cox",
        "maintainer_role": "Lead Data Infrastructure Engineer",
        "exported_utc": "2026-12-15T16:41:09Z",
        "releases": [
            {
                "release_tag": "v3.9.2",
                "effective_utc": "2024-04-11T04:00:00Z",
                "change_ticket": "INF-2108",
                "author": "Deborah Cox",
                "component": "telemetry-ingestor",
                "summary": "Rotated regional TLS client certificates across Toronto, Montreal, and Vancouver ingestion nodes and tightened write-retry backoff jitter.",
                "unit_conversion_impact": "None; surge telemetry continued writing milli-index readings (1000x scaled floating-point units per base index point) to surge_telemetry_v1."
            },
            {
                "release_tag": "v4.0.0",
                "effective_utc": "2024-09-19T02:30:00Z",
                "change_ticket": "INF-2491",
                "author": "Deborah Cox",
                "component": "calibration-worker-pool",
                "summary": "Upgraded worker pool autoscaling for parallel sub-model calibration runs and added finalized settlement stage tagging after overnight verification.",
                "unit_conversion_impact": "None; calibration deviations remain archived in Deviation Units (DU)."
            },
            {
                "release_tag": "v4.1.0",
                "effective_utc": "2025-01-01T00:00:00Z",
                "change_ticket": "INF-2684",
                "author": "Deborah Cox",
                "component": "surge-telemetry-store",
                "summary": "Retired legacy milli-index ingestion table surge_telemetry_v1 at 2024-12-31T18:00:00Z and cut over six-hourly surge telemetry to surge_telemetry_v2 in native base index points effective 2025-01-01T00:00:00Z.",
                "unit_conversion_impact": "Readings archived in surge_telemetry_v1 (through 2024-12-31T18:00:00Z) are stored at 1000x base scale (milli-index units); divide v1 values by 1000.0 to conform with surge_telemetry_v2 base index points. Historical v1 rows were retained verbatim for audit immutability."
            },
            {
                "release_tag": "v4.2.3",
                "effective_utc": "2025-10-08T05:15:00Z",
                "change_ticket": "INF-3042",
                "author": "Deborah Cox",
                "component": "drift-settlement-ledger",
                "summary": "Introduced secondary settlement vintage restatement (V2_RESTATED) for delayed upstream baseline feed reconciliations while preserving preliminary V1_PRELIM ledger entries.",
                "unit_conversion_impact": "None; baseline drift errors remain in Deviation Units (DU)."
            },
            {
                "release_tag": "v4.3.1",
                "effective_utc": "2026-07-22T03:00:00Z",
                "change_ticket": "INF-3519",
                "author": "Deborah Cox",
                "component": "reporting-exporter",
                "summary": "Patched UTF-8 quoting in scheduled governance exports and expanded audit batch concurrency for Calgary compute nodes.",
                "unit_conversion_impact": "None."
            }
        ]
    }
    path = os.path.join(out_dir, "telemetry_release_changelog_2024_2026.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def _build_calibration_pack(out_dir, X2, rng):
    """Write submodel_calibration_matrix_2024_2026.csv (714 raw / 700 FINAL rows x 598 cols)
    and submodel_registry_2026.xlsx (Active_Submodels + Calibration_Calendar)."""
    N2, P2 = X2.shape
    assert N2 == core.N2 and P2 == core.P2

    # Generate 595 structured non-constant-step submodel codes across 6 realistic families
    families = [
        ("StateSpace-Kalman", "SS", 118),
        ("GradientBoost-Quantile", "GB", 131),
        ("Spline-Additive", "SP", 94),
        ("Dynamic-Factor", "DF", 107),
        ("Copula-Margin", "CM", 79),
        ("Bayesian-Regime", "BR", 66),
    ]
    assert sum(c for _, _, c in families) == P2
    regions = ["ca-central-tor", "ca-east-mtl", "ca-west-yyc", "ca-pacific-yvr"]
    region_probs = [0.37, 0.26, 0.21, 0.16]
    cadences = [6, 12, 24]
    cadence_probs = [0.41, 0.34, 0.25]

    submodels = []
    # Irregular stepped numeric suffix per family, then randomly ordered across matrix columns
    for fam_name, prefix, count in families:
        num = int(rng.integers(104, 139))
        for _ in range(count):
            code = f"{prefix}-{num:04d}"
            num += int(rng.integers(3, 14))
            # All 595 active sub-models were commissioned before the 2024-2026 calibration archive began
            comm_days = int(rng.integers(0, 950))
            comm_date = (dt.date(2021, 5, 3) + dt.timedelta(days=comm_days)).isoformat()
            submodels.append({
                "submodel_code": code,
                "model_family": fam_name,
                "deployment_region": str(rng.choice(regions, p=region_probs)),
                "refresh_cadence_hr": int(rng.choice(cadences, p=cadence_probs)),
                "commission_date": comm_date,
                "calibration_unit": "DU",
            })
    perm_cols = rng.permutation(P2)
    submodels = [submodels[i] for i in perm_cols]
    col_codes = [s["submodel_code"] for s in submodels]

    # Build 700 calibration run dates spanning 2024-01-03 to 2026-12-30 (excluding weekends & Canadian statutory holidays)
    holidays = {(1, 1), (7, 1), (12, 25), (12, 26)}
    all_biz = []
    cur_d = dt.date(2024, 1, 3)
    end_d = dt.date(2026, 12, 30)
    while cur_d <= end_d:
        if cur_d.weekday() < 5 and (cur_d.month, cur_d.day) not in holidays:
            all_biz.append(cur_d)
        cur_d += dt.timedelta(days=1)
    # Pick exactly 700 dates deterministically from the operating business days
    chosen_idx = np.sort(rng.choice(len(all_biz), size=N2, replace=False))
    run_dates = [all_biz[i] for i in chosen_idx]
    assert run_dates[-1] <= dt.date(2026, 12, 30)

    run_meta = []
    ticket = 1408
    for i, rd in enumerate(run_dates):
        ticket += int(rng.integers(5, 29))
        rid = f"CAL-{rd.strftime('%y%m%d')}-{ticket % 9000 + 1000}"
        qtr = f"FY{rd.year}-Q{(rd.month - 1) // 3 + 1}"
        batch = f"B{rd.year}{(rd.month - 1) // 3 + 1}-{_hex_tag(rid, 4)}"
        # Overnight verification finishes 01:04-01:54 Toronto EST (06:04-06:54 UTC the next calendar day)
        next_d = rd + dt.timedelta(days=1)
        fin_dt = dt.datetime(next_d.year, next_d.month, next_d.day, 6, int(rng.integers(4, 54)), int(rng.integers(0, 59)), tzinfo=dt.timezone.utc)
        run_meta.append({
            "run_id": rid,
            "run_date": rd.isoformat(),
            "fiscal_quarter": qtr,
            "extraction_batch": batch,
            "finalized_utc": fin_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "participating_submodels": P2,
        })

    # Select 14 calibration runs across the archive that also emitted an earlier PROVISIONAL row
    prov_indices = sorted(rng.choice(N2, size=14, replace=False).tolist())
    csv_rows = []
    for i in range(N2):
        vals = [f"{float(v):.6f}" for v in X2[i]]
        csv_rows.append([run_meta[i]["run_id"], run_meta[i]["run_date"], "FINAL"] + vals)
        if i in prov_indices:
            # Preliminary unfinalized residual before late upstream feed reconciliation (preserves ~4.0 bulk variance)
            prov_vec = X2[i] * 0.78 + rng.normal(0.0, 1.25, size=P2)
            pvals = [f"{float(v):.6f}" for v in prov_vec]
            csv_rows.append([run_meta[i]["run_id"], run_meta[i]["run_date"], "PROVISIONAL"] + pvals)

    assert len(csv_rows) == 714
    # Export in realistic unsorted extraction-queue order
    row_perm = rng.permutation(len(csv_rows))
    csv_rows = [csv_rows[i] for i in row_perm]

    csv_path = os.path.join(out_dir, "submodel_calibration_matrix_2024_2026.csv")
    with open(csv_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh)
        w.writerow(["run_id", "run_date", "settlement_stage"] + col_codes)
        w.writerows(csv_rows)

    # Write submodel_registry_2026.xlsx (non-alphabetical order, realistic operational register)
    xlsx_path = os.path.join(out_dir, "submodel_registry_2026.xlsx")
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Active_Submodels"
    ws1.append(["submodel_code", "model_family", "deployment_region", "refresh_cadence_hr", "commission_date", "calibration_unit"])
    for s in submodels:
        ws1.append([
            s["submodel_code"], s["model_family"], s["deployment_region"],
            s["refresh_cadence_hr"], s["commission_date"], s["calibration_unit"],
        ])
    _style_sheet(ws1, [16, 24, 19, 19, 17, 17], num_fmts={4: "0"})

    ws2 = wb.create_sheet("Calibration_Calendar")
    ws2.append(["run_id", "run_date", "fiscal_quarter", "extraction_batch", "finalized_utc", "participating_submodels"])
    for rm in run_meta:
        ws2.append([
            rm["run_id"], rm["run_date"], rm["fiscal_quarter"],
            rm["extraction_batch"], rm["finalized_utc"], rm["participating_submodels"],
        ])
    _style_sheet(ws2, [21, 14, 15, 18, 22, 22], num_fmts={6: "0"})

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Deborah Cox",
        last_by="Deborah Cox",
        created=SUBMODEL_REG_CREATED,
        modified=SUBMODEL_REG_MODIFIED,
        title="AtlasForecast 4 Active Sub-Model Registry 2026",
        excel=True,
        company=COMPANY,
    )

    # FY2025 calibration summary stats for prior_cycle_model_review_2025.pdf
    idx_2025 = [i for i, rm in enumerate(run_meta) if rm["run_date"].startswith("2025-")]
    X2_2025 = X2[idx_2025]
    return {
        "n_raw_rows": len(csv_rows),
        "n_final_rows": N2,
        "n_provisional_rows": 14,
        "n_submodels": P2,
        "fy2025_calib_runs": len(idx_2025),
        "fy2025_mean_abs_du": float(np.mean(np.abs(X2_2025))),
        "fy2025_rms_du": float(np.sqrt(np.mean(X2_2025 ** 2))),
    }


def _build_drift_pack(out_dir, E3, rng):
    """Write baseline_drift_streams_2025_2026.csv (22,440 raw / 21,600 settled rows)
    and workload_stream_registry_2026.json (120 active streams)."""
    J3, T3 = E3.shape
    assert J3 == core.J3 and T3 == core.T3

    # Non-constant-step, multi-shape stream identifiers across 5 realistic client verticals
    verticals = [
        ("Energy-Grid-Load", "EG", 29),
        ("Freight-Network", "FN", 26),
        ("Payments-Clearing", "PC", 24),
        ("Telecom-Capacity", "TC", 22),
        ("Retail-Inventory", "RI", 19),
    ]
    assert sum(c for _, _, c in verticals) == J3
    regions = ["ON", "QC", "AB", "BC", "US-NE", "US-MW"]
    reg_probs = [0.29, 0.19, 0.16, 0.13, 0.13, 0.10]
    sla_tiers = ["Tier-1-Critical", "Tier-2-Standard", "Tier-3-Batch"]
    sla_probs = [0.36, 0.43, 0.21]

    streams = []
    for vert_name, vcode, cnt in verticals:
        num = int(rng.integers(1140, 1290))
        for _ in range(cnt):
            reg = str(rng.choice(regions, p=reg_probs))
            if num % 3 == 0:
                sid = f"WS-{vcode}-{num}"
            elif num % 3 == 1:
                sid = f"{vcode}{reg.replace('-', '')}-{num}"
            else:
                sid = f"STR-{vcode}{num}"
            num += int(rng.integers(7, 43))
            # Each stream's 180-day archive window ends between 2026-01-10 and 2026-12-30 (spanning 2025-2026)
            end_offset = int(rng.integers(0, 355))
            win_end = dt.date(2026, 12, 30) - dt.timedelta(days=end_offset)
            win_start = win_end - dt.timedelta(days=T3 - 1)
            onb_d = win_start - dt.timedelta(days=int(rng.integers(45, 420)))
            onb_q = f"FY{onb_d.year}-Q{(onb_d.month - 1) // 3 + 1}"
            base_vol = float(np.exp(rng.normal(math.log(48.0), 0.55)))
            streams.append({
                "stream_id": sid,
                "client_vertical": vert_name,
                "operating_region": reg,
                "sla_tier": str(rng.choice(sla_tiers, p=sla_probs)),
                "onboarding_quarter": onb_q,
                "window_start_date": win_start.isoformat(),
                "window_end_date": win_end.isoformat(),
                "settled_operating_days": T3,
                "base_vol": base_vol,
                "win_start_obj": win_start,
            })

    perm_s = rng.permutation(J3)
    streams = [streams[i] for i in perm_s]

    # Pick exactly 840 (stream, day) cells across 42 streams to have V1_PRELIM superseded by V2_RESTATED
    restated_streams = set(rng.choice(J3, size=42, replace=False).tolist())
    # Allocate exactly 840 restated days unevenly across those 42 streams (mean 20, range 11 to 31)
    raw_w = rng.uniform(0.55, 1.45, size=len(restated_streams))
    alloc = np.floor(raw_w / np.sum(raw_w) * 840).astype(int)
    alloc = np.clip(alloc, 10, 34)
    diff = 840 - int(np.sum(alloc))
    s_list = sorted(restated_streams)
    k = 0
    while diff != 0:
        idx_k = k % len(s_list)
        if diff > 0 and alloc[idx_k] < 36:
            alloc[idx_k] += 1
            diff -= 1
        elif diff < 0 and alloc[idx_k] > 9:
            alloc[idx_k] -= 1
            diff += 1
        k += 1
    assert int(np.sum(alloc)) == 840
    restated_map = {}
    for j_idx, cnt in zip(s_list, alloc):
        restated_map[j_idx] = set(rng.choice(T3, size=int(cnt), replace=False).tolist())

    csv_rows = []
    fy2025_errs = []
    for j in range(J3):
        st = streams[j]
        w0 = st["win_start_obj"]
        bvol = st["base_vol"]
        r_days = restated_map.get(j, set())
        st["restated_days_count"] = len(r_days)
        phase = rng.uniform(0.0, 2.0 * math.pi)
        for t in range(T3):
            cdate = (w0 + dt.timedelta(days=t)).isoformat()
            vol_k = round(bvol * (1.0 + 0.14 * math.sin(2.0 * math.pi * t / 30.0 + phase)) * float(np.exp(rng.normal(0.0, 0.08))), 2)
            settled_err = round(float(E3[j, t]), 6)
            if cdate.startswith("2025-"):
                fy2025_errs.append(settled_err)
            if t in r_days:
                prelim_err = round(float(E3[j, t] + rng.normal(0.0, 0.28)), 6)
                csv_rows.append([st["stream_id"], t + 1, cdate, "V1_PRELIM", f"{prelim_err:.6f}", f"{vol_k:.2f}"])
                csv_rows.append([st["stream_id"], t + 1, cdate, "V2_RESTATED", f"{settled_err:.6f}", f"{vol_k:.2f}"])
            else:
                csv_rows.append([st["stream_id"], t + 1, cdate, "V1_FINAL", f"{settled_err:.6f}", f"{vol_k:.2f}"])

    assert len(csv_rows) == 22440
    # Unsorted export order
    rperm = rng.permutation(len(csv_rows))
    csv_rows = [csv_rows[i] for i in rperm]

    csv_path = os.path.join(out_dir, "baseline_drift_streams_2025_2026.csv")
    with open(csv_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh)
        w.writerow(["stream_id", "operating_day", "calendar_date", "settlement_vintage", "drift_error_du", "baseline_volume_k"])
        w.writerows(csv_rows)

    reg_payload = {
        "platform": "AtlasForecast 4",
        "organization": COMPANY,
        "owner": "Sabrina Robbins",
        "as_of_utc": "2026-12-31T16:48:21Z",
        "active_stream_count": J3,
        "streams": [
            {
                "stream_id": s["stream_id"],
                "client_vertical": s["client_vertical"],
                "operating_region": s["operating_region"],
                "sla_tier": s["sla_tier"],
                "onboarding_quarter": s["onboarding_quarter"],
                "window_start_date": s["window_start_date"],
                "window_end_date": s["window_end_date"],
                "settled_operating_days": s["settled_operating_days"],
                "restated_days_count": s["restated_days_count"],
            }
            for s in streams
        ],
    }
    reg_path = os.path.join(out_dir, "workload_stream_registry_2026.json")
    with open(reg_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(reg_payload, fh, indent=2)
        fh.write("\n")

    fy25 = np.array(fy2025_errs, dtype=float) if fy2025_errs else np.array([0.0])
    return {
        "n_raw_rows": len(csv_rows),
        "n_settled_rows": J3 * T3,
        "n_restated_rows": 840,
        "fy2025_drift_obs": int(len(fy2025_errs)),
        "fy2025_drift_sd": float(np.std(fy25, ddof=1)) if len(fy25) > 1 else 0.0,
    }


def _build_schedule_xlsx(out_dir):
    """Write horizon_exposure_schedule_2027_2028.xlsx with Board_Ratified_Dec2026 and Provisional_Q3_2026."""
    xlsx_path = os.path.join(out_dir, "horizon_exposure_schedule_2027_2028.xlsx")
    wb = openpyxl.Workbook()

    # Sheet 1: Authoritative Board-Ratified December 2026 Schedule
    ws1 = wb.active
    ws1.title = "Board_Ratified_Dec2026"
    ws1.append([
        "checkpoint_id", "review_period", "horizon_days", "surge_coupling_delta",
        "common_mode_weight_w", "drift_scale_s", "reserve_ceiling_sru", "ratification_status",
    ])
    labels = {
        "H1_2027": "H1 2027 Semi-Annual Review",
        "H2_2027": "H2 2027 Semi-Annual Review",
        "H1_2028": "H1 2028 Semi-Annual Review",
        "H2_2028": "H2 2028 Semi-Annual Review",
    }
    for cp in core.CHECKPOINT_ORDER:
        cfg = core.CHECKPOINTS[cp]
        ws1.append([
            cp, labels[cp], int(cfg["H"]), float(cfg["delta"]),
            float(cfg["w"]), float(cfg["s"]), float(cfg["C"]), "RATIFIED_2026-12-16",
        ])
    _style_sheet(
        ws1, [16, 28, 14, 21, 22, 15, 20, 22],
        num_fmts={3: "0", 4: "0.00", 5: "0.0", 6: "0.00", 7: "0.0"},
    )

    # Sheet 2: Superseded Provisional Q3 2026 Planning Draft
    ws2 = wb.create_sheet("Provisional_Q3_2026")
    ws2.append([
        "checkpoint_id", "review_period", "horizon_days", "surge_coupling_delta",
        "common_mode_weight_w", "drift_scale_s", "reserve_ceiling_sru", "ratification_status",
    ])
    prov = [
        ("H1_2027", "H1 2027 Semi-Annual Review", 180, 1.15, 9.5, 0.40, 215.0, "SUPERSEDED_2026-09-24"),
        ("H2_2027", "H2 2027 Semi-Annual Review", 365, 0.50, 32.0, 0.65, 435.0, "SUPERSEDED_2026-09-24"),
        ("H1_2028", "H1 2028 Semi-Annual Review", 545, 0.50, 26.0, 0.70, 455.0, "SUPERSEDED_2026-09-24"),
        ("H2_2028", "H2 2028 Semi-Annual Review", 730, 0.15, 7.5, 0.95, 325.0, "SUPERSEDED_2026-09-24"),
    ]
    for row in prov:
        ws2.append(list(row))
    _style_sheet(
        ws2, [16, 28, 14, 21, 22, 15, 20, 24],
        num_fmts={3: "0", 4: "0.00", 5: "0.0", 6: "0.00", 7: "0.0"},
    )

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Sabrina Robbins",
        last_by="Sabrina Robbins",
        created=SCHEDULE_CREATED,
        modified=SCHEDULE_MODIFIED,
        title="AtlasForecast 4 Horizon Exposure Schedule 2027-2028",
        excel=True,
        company=COMPANY,
    )


def _build_distractors(out_dir, rng):
    """Write two unlabelled domain-authentic distractors: TSV frontend latency A/B test & JSON API token tiers."""
    # Distractor 1: ab_console_latency_experiment_2026.tsv (480 rows)
    tsv_path = os.path.join(out_dir, "ab_console_latency_experiment_2026.tsv")
    variants = ["virtualized_grid_v2", "legacy_dom_pager"]
    browsers = ["Chromium-146", "Firefox-148", "Safari-19", "Edge-146"]
    b_probs = [0.46, 0.22, 0.19, 0.13]
    regions = ["ca-on", "ca-qc", "ca-ab", "ca-bc", "us-east"]
    r_probs = [0.33, 0.21, 0.18, 0.15, 0.13]

    base_d = dt.date(2026, 5, 4)
    day_offsets = np.sort(rng.integers(0, 196, size=480))
    rows = []
    sess_no = 7104
    for d_off in day_offsets:
        sess_no += int(rng.integers(3, 19))
        sdate = (base_d + dt.timedelta(days=int(d_off))).isoformat()
        var = variants[0] if rng.random() < 0.517 else variants[1]
        br = str(rng.choice(browsers, p=b_probs))
        rg = str(rng.choice(regions, p=r_probs))
        n_tbl = int(rng.integers(120, 2480))
        payload_kb = round(float(n_tbl * rng.uniform(0.31, 0.49) + rng.uniform(14.0, 42.0)), 1)
        mu_ms = 148.0 if var == "virtualized_grid_v2" else 234.0
        render_ms = round(float(np.exp(rng.normal(math.log(mu_ms), 0.34)) + 0.022 * n_tbl), 1)
        rows.append([
            f"EXP-{sess_no}-{_hex_tag(f'ab:{sess_no}', 3)}",
            sdate, var, br, rg, f"{render_ms:.1f}", f"{payload_kb:.1f}", str(n_tbl),
        ])

    with open(tsv_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["experiment_id", "session_date", "ui_variant", "browser_engine", "region_code", "render_ms", "payload_kb", "table_rows_rendered"])
        w.writerows(rows)

    # Distractor 2: api_token_rate_tiers_2026.json
    tiers_payload = {
        "service": "AtlasForecast 4 External Inference API",
        "organization": COMPANY,
        "currency": "CAD",
        "effective_date": "2026-01-01",
        "last_reviewed": "2026-10-07",
        "owner": "Carrie Moran",
        "tiers": [
            {
                "tier_code": "API-STD",
                "display_name": "Standard Analyst",
                "monthly_platform_fee_cad": 1850.00,
                "sustained_requests_per_min": 120,
                "burst_token_bucket": 300,
                "max_payload_mb": 8,
                "webhook_retry_attempts": 3
            },
            {
                "tier_code": "API-ENT",
                "display_name": "Enterprise Production",
                "monthly_platform_fee_cad": 6400.00,
                "sustained_requests_per_min": 650,
                "burst_token_bucket": 1600,
                "max_payload_mb": 32,
                "webhook_retry_attempts": 5
            },
            {
                "tier_code": "API-DED",
                "display_name": "Dedicated Compute Cluster",
                "monthly_platform_fee_cad": 14900.00,
                "sustained_requests_per_min": 2400,
                "burst_token_bucket": 5000,
                "max_payload_mb": 128,
                "webhook_retry_attempts": 8
            },
            {
                "tier_code": "API-BAT",
                "display_name": "Overnight Batch Export",
                "monthly_platform_fee_cad": 3250.00,
                "sustained_requests_per_min": 90,
                "burst_token_bucket": 240,
                "max_payload_mb": 256,
                "webhook_retry_attempts": 4
            }
        ]
    }
    json_path = os.path.join(out_dir, "api_token_rate_tiers_2026.json")
    with open(json_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(tiers_payload, fh, indent=2)
        fh.write("\n")


def _build_correspondence_txt(out_dir):
    """Write sla_governance_correspondence_2026.txt (authentic email thread, zero column names verbatim)."""
    text = """From: Carrie Moran <cmoran@aldercreststats.ca>
To: Jasmin Rivera <jrivera@aldercreststats.ca>
Date: Thu, 17 Dec 2026 10:14:22 -0500
Subject: Quantitative Risk Committee ratification of 2027-2028 checkpoint schedule

Hi Jasmin,

Following yesterday's Quantitative Risk Committee session, Sabrina Robbins posted the ratified December 2026 checkpoint parameters alongside the September planning draft in the 2027-2028 horizon exposure workbook. The ratified December sheet supersedes the Q3 draft for all four semi-annual SLA review checkpoints, and Janice Bailey is issuing PRG-2027 tomorrow with the finalized reserve ceilings.

Could you confirm with Deborah's infrastructure team whether the historical surge telemetry archive still keeps pre-2025 entries in the legacy milli-index table before we close the year-end valuation package on December 31?

Best,
Carrie Moran
Director of Platform Reliability Engineering
Aldercrest Statistical Systems Inc.

------------------------------------------------------------------------

From: Jasmin Rivera <jrivera@aldercreststats.ca>
To: Carrie Moran <cmoran@aldercreststats.ca>
Date: Fri, 18 Dec 2026 16:08:41 -0500
Subject: Re: Quantitative Risk Committee ratification of 2027-2028 checkpoint schedule

Hi Carrie,

Confirmed on both points. Janice published PRG-2027 this afternoon with the December 31, 2026 18:00 UTC valuation timestamp and the December-ratified checkpoint ceilings.

Deborah Cox confirmed that the 2023-2024 surge readings remain immutable in the original milli-index table under release v4.1.0, while all post-cutover readings from January 1, 2025 onward write directly in base index points. The release changelog lists the exact cutover timestamp and conversion factor.

Regards,
Jasmin Rivera
Senior Governance Operations Analyst
Aldercrest Statistical Systems Inc.

------------------------------------------------------------------------

From: Carrie Moran <cmoran@aldercreststats.ca>
To: Jasmin Rivera <jrivera@aldercreststats.ca>
Date: Mon, 21 Dec 2026 10:52:06 -0500
Subject: Re: Quantitative Risk Committee ratification of 2027-2028 checkpoint schedule

Thanks Jasmin. Let's hold the year-end extract cut right after the 18:00 UTC window closes and ingests on December 31 so the audit workbook and leadership slide deck can be assembled cleanly in the first week of January.

Carrie
"""
    path = os.path.join(out_dir, "sla_governance_correspondence_2026.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build_pack(out_dir, world=None):
    """Build all 10 non-PDF files in out_dir and return FY2025 empirical summary stats for docs.py."""
    os.makedirs(out_dir, exist_ok=True)
    if world is None:
        world = core.simulate_world()
    rng = np.random.default_rng(PACK_SEED)

    surge_stats = _build_surge_db(out_dir, world["X1"], rng)
    _build_changelog_json(out_dir)
    calib_stats = _build_calibration_pack(out_dir, world["X2"], rng)
    drift_stats = _build_drift_pack(out_dir, world["E3"], rng)
    _build_schedule_xlsx(out_dir)
    _build_distractors(out_dir, rng)
    _build_correspondence_txt(out_dir)

    return {
        "surge": surge_stats,
        "calib": calib_stats,
        "drift": drift_stats,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.abspath(os.path.join(here, "..", "target"))
    stats_out = build_pack(out)
    print("pack.py built:", json.dumps(stats_out, indent=2))
