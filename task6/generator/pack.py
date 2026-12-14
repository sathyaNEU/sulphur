#!/usr/bin/env python3
"""task6/generator/pack.py -- Architecture 22 data-pack generator for Waalkade Datatechniek B.V.
Writes all 10 data files into out_dir from core.generate_world(world.SEED):
  1. MRGC_2027_Parameters.xlsx (RATIFIED_2027 + PROVISIONAL_OCT2026)
  2. sensor_firmware_calibration_2024_2026.sqlite
  3. hub_environment_training_2024_2026.csv (40,000 rows, raw v1 gains applied pre-2025-07-01 on Alkmaar/Venlo)
  4. maasvlakte_shift_features_2027.csv (9,000 unlabelled rows, 3,000/module)
  5. dispatch_telemetry_history_2024_2026.csv (24,000 rows across 5 hubs: f01..f08, unit_cost_eur)
  6. maasvlakte_dispatch_plan_2027.csv (6,000 rows = 2,000/module: identical f01..f08)
  7. peak_lane_archive_2024_2026.tsv (30,000 rows = 6,000 historical 5-lane windows x 5 lanes: k01..k04, lane_deviation_pts)
  8. maasvlakte_peak_lane_plan_2027.json (4,500 planned 12-lane Hub-Maasvlakte windows = 1,500/module x 12 lanes)
  9. nl_grid_wholesale_clearing_2024_2026.xlsx (commercial distractor #1)
 10. rotterdam_berth_throughput_2026.json (commercial distractor #2)
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as CORE       # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402


NAVY_FILL = PatternFill("solid", fgColor="1B365D")
SUB_FILL = PatternFill("solid", fgColor="E8EEF5")
ZEBRA_FILL = PatternFill("solid", fgColor="F8FAFC")
THIN = Side(border_style="thin", color="CBD5E1")
GRID_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _style_sheet(ws, col_widths, num_fmts=None):
    num_fmts = num_fmts or {}
    ws.views.sheetView[0].showGridLines = True
    for col_idx, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = w
    for r_idx, row in enumerate(ws.iter_rows(), 1):
        for c_idx, cell in enumerate(row, 1):
            cell.border = GRID_BORDER
            if r_idx == 1:
                cell.fill = NAVY_FILL
                cell.font = Font(name="Calibri", size=10.5, bold=True, color="FFFFFF")
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            else:
                cell.font = Font(name="Calibri", size=10.0, color="1E293B")
                if r_idx % 2 == 1:
                    cell.fill = ZEBRA_FILL
                if c_idx in num_fmts and isinstance(cell.value, (int, float)):
                    cell.number_format = num_fmts[c_idx]
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 24
    for r_idx in range(2, ws.max_row + 1):
        ws.row_dimensions[r_idx].height = 20


def write_params_xlsx(out_dir):
    path = os.path.join(out_dir, WD.FILES["params_xlsx"])
    wb = openpyxl.Workbook()

    ws = wb.active
    ws.title = "RATIFIED_2027"
    ws.append([
        "release_module", "module_code", "site_zone", "annual_block_volume_v_m",
        "surge_threshold_pts", "lane_deviation_threshold_pts", "parallel_lanes_target",
        "min_simultaneous_breach_lanes", "cascade_multiplier_alpha",
        "annual_risk_ceiling_eur_m", "ratification_status", "plan_year",
    ])
    for m in WD.MODULES:
        meta = WD.MODULE_META[m]
        ws.append([
            m, meta["code"], meta["site_zone"], int(WD.VOLUMES[m]),
            float(WD.SURGE_THRESH), float(WD.DEV_THRESH), int(WD.K_TARG),
            int(WD.K_MIN), float(WD.ALPHA_CASC),
            float(WD.RISK_CEILING), "RATIFIED_2026-12-14", int(WD.PLAN_YEAR),
        ])
    _style_sheet(
        ws,
        [18, 14, 24, 24, 20, 26, 20, 28, 24, 24, 22, 12],
        num_fmts={4: "#,##0", 5: "0.0", 6: "0.0", 7: "0", 8: "0", 9: "0.00", 10: "0.00", 12: "0"},
    )

    ws2 = wb.create_sheet("PROVISIONAL_OCT2026")
    ws2.append([
        "release_module", "module_code", "site_zone", "annual_block_volume_v_m",
        "surge_threshold_pts", "lane_deviation_threshold_pts", "parallel_lanes_target",
        "min_simultaneous_breach_lanes", "cascade_multiplier_alpha",
        "annual_risk_ceiling_eur_m", "ratification_status", "plan_year",
    ])
    for m in WD.MODULES:
        meta = WD.MODULE_META[m]
        ws2.append([
            m, meta["code"], meta["site_zone"], int(WD.PROVISIONAL_VOLUMES[m]),
            float(WD.PROVISIONAL_SURGE_THRESH), float(WD.PROVISIONAL_DEV_THRESH), int(WD.K_TARG),
            int(WD.K_MIN), float(WD.PROVISIONAL_ALPHA_CASC),
            float(WD.PROVISIONAL_RISK_CEILING), "SUPERSEDED_DRAFT_2026-10-16", int(WD.PLAN_YEAR),
        ])
    _style_sheet(
        ws2,
        [18, 14, 24, 24, 20, 26, 20, 28, 24, 24, 26, 12],
        num_fmts={4: "#,##0", 5: "0.0", 6: "0.0", 7: "0", 8: "0", 9: "0.00", 10: "0.00", 12: "0"},
    )

    wb.save(path)
    PP.normalize_ooxml(
        path=path,
        creator=WD.PEOPLE["governance_analyst"],
        last_by=WD.PEOPLE["qa_reviewer"],
        created=WD.PARAMS_CREATED_UTC,
        modified=WD.PARAMS_MODIFIED_UTC,
        excel=True,
        company=WD.ORG,
    )
    return path


def write_calibration_sqlite(out_dir):
    path = os.path.join(out_dir, WD.FILES["cal_sqlite"])
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    cur = con.cursor()
    cur.execute(
        """
        CREATE TABLE sensor_gains (
            calibration_id INTEGER PRIMARY KEY,
            hub_id TEXT NOT NULL,
            sensor_channel TEXT NOT NULL,
            firmware_ver TEXT NOT NULL,
            gain_multiplier REAL NOT NULL,
            effective_from TEXT NOT NULL,
            effective_to TEXT NOT NULL,
            engineering_note TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE hub_registry (
            hub_id TEXT PRIMARY KEY,
            province TEXT NOT NULL,
            commissioning_year INTEGER NOT NULL,
            current_firmware TEXT NOT NULL,
            site_role TEXT NOT NULL
        )
        """
    )

    hub_rows = [
        ("Hub-Alkmaar", "Noord-Holland", 2021, "v2", "Regional Historical Hub"),
        ("Hub-Breda", "Noord-Brabant", 2022, "v2", "Regional Historical Hub"),
        ("Hub-Zwolle", "Overijssel", 2022, "v2", "Regional Historical Hub"),
        ("Hub-Venlo", "Limburg", 2021, "v2", "Regional Historical Hub"),
        ("Hub-Arnhem", "Gelderland", 2023, "v2", "Regional Historical Hub"),
        ("Hub-Maasvlakte", "Zuid-Holland", 2027, "v2", "2027 Certification Target Hub"),
    ]
    cur.executemany("INSERT INTO hub_registry VALUES (?, ?, ?, ?, ?)", hub_rows)

    gain_rows = []
    cid = 1
    for hub in (*WD.HUBS, WD.TARGET_HUB):
        for ch in ("intake_density", "conveyor_load"):
            if (hub, ch) in WD.V1_GAINS:
                gain_rows.append((
                    cid, hub, ch, "v1", float(WD.V1_GAINS[(hub, ch)]),
                    "2024-01-01", "2025-06-30",
                    "Pre-retrofit transducer gain scaling; divide raw reading by gain_multiplier for v2 scale",
                ))
                cid += 1
                gain_rows.append((
                    cid, hub, ch, "v2", 1.0,
                    "2025-07-01", "2027-12-31",
                    "Standardized firmware v2 engineering scale",
                ))
                cid += 1
            else:
                eff_from = "2027-01-01" if hub == WD.TARGET_HUB else "2024-01-01"
                gain_rows.append((
                    cid, hub, ch, "v2", 1.0,
                    eff_from, "2027-12-31",
                    "Standardized firmware v2 engineering scale",
                ))
                cid += 1
    cur.executemany("INSERT INTO sensor_gains VALUES (?, ?, ?, ?, ?, ?, ?, ?)", gain_rows)
    con.commit()
    con.close()
    return path


def write_step1_csvs(out_dir, W):
    S1 = W["S1"]
    X_tr, y_tr, E_tr = S1["X_tr"], S1["y_tr"], S1["E_tr"]
    rng = np.random.default_rng(WD.SEED + 901)

    start_d = dt.date(2024, 1, 1)
    n_days = (dt.date(2026, 12, 31) - start_d).days + 1
    cutover_d = dt.date.fromisoformat(WD.FIRMWARE_CUTOVER_DATE)

    tr_path = os.path.join(out_dir, WD.FILES["s1_train_csv"])
    header = ["record_id", "hub_id", "record_date", "firmware_ver", *WD.S1_FEATURE_COLS, "overload_score_pts"]
    with open(tr_path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(header)
        for e_idx, hub in enumerate(WD.HUBS):
            mask = np.where(E_tr == e_idx)[0]
            day_offsets = np.sort(rng.integers(0, n_days, size=len(mask)))
            for seq_i, (row_i, doff) in enumerate(zip(mask, day_offsets), 1):
                rec_d = start_d + dt.timedelta(days=int(doff))
                is_v1 = (hub in ("Hub-Alkmaar", "Hub-Venlo")) and (rec_d < cutover_d)
                fw = "v1" if is_v1 else "v2"
                vals = X_tr[row_i].copy()
                if is_v1:
                    vals[0] *= WD.V1_GAINS[(hub, "intake_density")]
                    vals[1] *= WD.V1_GAINS[(hub, "conveyor_load")]
                rec_id = f"{hub.split('-')[1][:3].upper()}-{rec_d.year}-{seq_i:05d}"
                w.writerow([
                    rec_id, hub, rec_d.isoformat(), fw,
                    *[f"{v:.6f}" for v in vals],
                    f"{y_tr[row_i]:.6f}",
                ])

    te_path = os.path.join(out_dir, WD.FILES["s1_target_csv"])
    te_header = ["plan_shift_id", "hub_id", "release_module", "firmware_ver", *WD.S1_FEATURE_COLS]
    with open(te_path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(te_header)
        for m in WD.MODULES:
            Xm = S1["te"][m]["X"]
            m_tag = WD.MODULE_META[m]["code"].split("-")[1]
            for i in range(len(Xm)):
                w.writerow([
                    f"MVK-2027-{m_tag}-{i + 1:04d}",
                    WD.TARGET_HUB,
                    m,
                    "v2",
                    *[f"{v:.6f}" for v in Xm[i]],
                ])
    return tr_path, te_path


def write_step2_csvs(out_dir, W):
    """Step 2 Multi-Hub Dispatch Telemetry: identical f01..f08 columns in train and target (zero extra columns!)."""
    S2 = W["S2"]
    X2, Y2, E2 = S2["X_tr"], S2["Y_tr"], S2["E_tr"]
    rng = np.random.default_rng(WD.SEED + 902)

    start_d = dt.date(2024, 1, 1)
    n_days = (dt.date(2026, 12, 31) - start_d).days + 1

    tr_path = os.path.join(out_dir, WD.FILES["s2_train_csv"])
    header = ["dispatch_id", "dispatch_date", "hub_id", *WD.S2_FEATURE_COLS, "unit_cost_eur"]
    with open(tr_path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(header)
        seq_global = 0
        for e_idx, hub in enumerate(WD.HUBS):
            mask = np.where(E2 == e_idx)[0]
            day_offsets = np.sort(rng.integers(0, n_days, size=len(mask)))
            for row_i, doff in zip(mask, day_offsets):
                seq_global += 1
                rec_d = start_d + dt.timedelta(days=int(doff))
                w.writerow([
                    f"DSP-{rec_d.year}-{seq_global:05d}",
                    rec_d.isoformat(),
                    hub,
                    *[f"{v:.6f}" for v in X2[row_i]],
                    f"{Y2[row_i]:.6f}",
                ])

    te_path = os.path.join(out_dir, WD.FILES["s2_target_csv"])
    te_header = ["schedule_slot_id", "hub_id", "release_module", *WD.S2_FEATURE_COLS]
    with open(te_path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(te_header)
        for m in WD.MODULES:
            Xm = S2["te"][m]["X"]
            m_tag = WD.MODULE_META[m]["code"].split("-")[1]
            for i in range(len(Xm)):
                w.writerow([
                    f"SCH-2027-{m_tag}-{i + 1:04d}",
                    WD.TARGET_HUB,
                    m,
                    *[f"{v:.6f}" for v in Xm[i]],
                ])
    return tr_path, te_path


def write_step3_files(out_dir, W):
    """Step 3 Parallel-Bank Peak Archive:
    - TSV: 6,000 historical 5-lane peak windows x 5 lanes = 30,000 rows (k01, k02 window; k03, k04 lane; lane_deviation_pts)
    - JSON: 4,500 planned 12-lane Hub-Maasvlakte windows (1,500/module x 12 lanes, identical k01..k04 schema).
    """
    S3 = W["S3"]
    X3, Y3, E3 = S3["X_tr"], S3["Y_tr"], S3["E_tr"]
    n_win, k_hist, _ = X3.shape
    rng = np.random.default_rng(WD.SEED + 903)

    start_d = dt.date(2024, 1, 1)
    n_days = (dt.date(2026, 12, 31) - start_d).days + 1
    day_offsets = np.sort(rng.integers(0, n_days, size=n_win))

    tsv_path = os.path.join(out_dir, WD.FILES["s3_train_tsv"])
    with open(tsv_path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "window_id", "hub_id", "window_date", "lane_id",
            *WD.S3_FEATURE_COLS, "lane_deviation_pts",
        ])
        for t in range(n_win):
            rec_d = start_d + dt.timedelta(days=int(day_offsets[t]))
            hub = WD.HUBS[int(E3[t])]
            wid = f"PKW-{rec_d.year}-{t + 1:05d}"
            for k in range(k_hist):
                w.writerow([
                    wid,
                    hub,
                    rec_d.isoformat(),
                    k + 1,
                    *[f"{v:.6f}" for v in X3[t, k]],
                    f"{Y3[t, k]:.6f}",
                ])

    json_path = os.path.join(out_dir, WD.FILES["s3_target_json"])
    payload = {
        "site": WD.TARGET_HUB,
        "plan_year": WD.PLAN_YEAR,
        "ratified_date": "2026-12-14",
        "parallel_lanes": WD.K_TARG,
        "min_simultaneous_breach_lanes": WD.K_MIN,
        "lane_deviation_threshold_pts": WD.DEV_THRESH,
        "windows": [],
    }
    for m in WD.MODULES:
        Xm = S3["te"][m]["X"]  # (1500, 12, 4)
        m_tag = WD.MODULE_META[m]["code"].split("-")[1]
        for i in range(Xm.shape[0]):
            lanes = [
                {
                    "lane_id": k + 1,
                    "k03": round(float(Xm[i, k, 2]), 6),
                    "k04": round(float(Xm[i, k, 3]), 6),
                }
                for k in range(Xm.shape[1])
            ]
            payload["windows"].append({
                "window_id": f"PKP-2027-{m_tag}-{i + 1:04d}",
                "release_module": m,
                "k01": round(float(Xm[i, 0, 0]), 6),
                "k02": round(float(Xm[i, 0, 1]), 6),
                "lanes": lanes,
            })
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, separators=(",", ":"))
        f.write("\n")
    return tsv_path, json_path


def write_distractors(out_dir):
    rng = np.random.default_rng(WD.SEED + 999)

    grid_path = os.path.join(out_dir, WD.FILES["grid_xlsx"])
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "NL_DayAhead_Monthly"
    ws.append([
        "delivery_month", "bidding_zone", "baseload_eur_mwh", "peakload_eur_mwh",
        "offpeak_eur_mwh", "negative_price_hours", "rotterdam_hub_draw_mwh",
    ])
    for yr in (2024, 2025, 2026):
        for mo in range(1, 13):
            season = 12.0 * np.cos(2.0 * np.pi * (mo - 1) / 12.0)
            base = round(float(76.0 + season + (yr - 2024) * 2.4 + rng.normal(0.0, 5.5)), 2)
            peak = round(float(base + 14.5 + rng.uniform(2.0, 9.0)), 2)
            offp = round(float(base - 11.2 - rng.uniform(1.0, 6.0)), 2)
            neg_h = int(max(0, round(18.0 - 0.8 * season + rng.normal(0.0, 6.0))))
            draw = round(float(1420.0 + 95.0 * (mo in (11, 12)) + rng.normal(0.0, 42.0)), 1)
            ws.append([f"{yr}-{mo:02d}", "NL-APX", base, peak, offp, neg_h, draw])
    _style_sheet(
        ws,
        [16, 14, 18, 18, 18, 22, 24],
        num_fmts={3: "0.00", 4: "0.00", 5: "0.00", 6: "#,##0", 7: "#,##0.0"},
    )
    wb.save(grid_path)
    PP.normalize_ooxml(
        path=grid_path,
        creator=WD.PEOPLE["commercial_ops"],
        last_by=WD.PEOPLE["qa_reviewer"],
        created=WD.GRID_CREATED_UTC,
        modified=WD.GRID_MODIFIED_UTC,
        excel=True,
        company=WD.ORG,
    )

    berth_path = os.path.join(out_dir, WD.FILES["berth_json"])
    berth_doc = {
        "reporting_authority": "Rotterdam Port Operations Liaison",
        "terminal_corridor": "Maasvlakte II Container Basin",
        "year": 2026,
        "prepared_by": WD.PEOPLE["commercial_ops"],
        "quarters": [
            {"quarter": "2026-Q1", "vessel_calls": 412, "throughput_k_teu": 1284.6, "mean_gate_turnaround_min": 41.2, "rail_shuttle_share_pct": 14.8},
            {"quarter": "2026-Q2", "vessel_calls": 438, "throughput_k_teu": 1362.1, "mean_gate_turnaround_min": 43.5, "rail_shuttle_share_pct": 15.3},
            {"quarter": "2026-Q3", "vessel_calls": 451, "throughput_k_teu": 1418.9, "mean_gate_turnaround_min": 46.1, "rail_shuttle_share_pct": 15.1},
            {"quarter": "2026-Q4", "vessel_calls": 467, "throughput_k_teu": 1495.4, "mean_gate_turnaround_min": 48.7, "rail_shuttle_share_pct": 16.0},
        ],
    }
    with open(berth_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(berth_doc, f, indent=2)
        f.write("\n")
    return grid_path, berth_path


def write_all_data(out_dir):
    W = CORE.generate_world(WD.SEED)
    write_params_xlsx(out_dir)
    write_calibration_sqlite(out_dir)
    write_step1_csvs(out_dir, W)
    write_step2_csvs(out_dir, W)
    write_step3_files(out_dir, W)
    write_distractors(out_dir)


if __name__ == "__main__":
    out = os.path.join(TASK_DIR, "target")
    os.makedirs(out, exist_ok=True)
    write_all_data(out)
    print("Wrote all 10 data files to", out)
