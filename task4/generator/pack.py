#!/usr/bin/env python3
"""Generate the 10 non-PDF input files in task4/target/ for Architecture 16
(Stichting Rijnwaard Statistiek, Utrecht, Netherlands).

Every data file is generated forward from the frozen statistical process in core.py
with authentic process-native ETL traces (no boilerplate cleaning tells, no data
dictionary, no method hints). Deterministic across repeated builds.
"""
import csv
import json
import math
import os
import sqlite3
from datetime import datetime, timedelta, timezone

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from scipy import stats

import core
import postprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")

# Feature naming scheme (544 predictors):
#   col 0   -> VEL_SIG_01  (primary velocity-anomaly indicator, pinned in feature_registry_2026.json)
#   col 1..179 -> TXN_Z002..TXN_Z180 (transaction cadence & amount-structure block)
#   col 180..359 -> NET_Z181..NET_Z360 (counterparty graph & routing-topology block)
#   col 360..543 -> ACT_Z361..ACT_Z544 (account-behaviour & settlement-profile block)
def build_feature_names():
    names = ["VEL_SIG_01"]
    for idx in range(2, 181):
        names.append(f"TXN_Z{idx:03d}")
    for idx in range(181, 361):
        names.append(f"NET_Z{idx:03d}")
    for idx in range(361, 545):
        names.append(f"ACT_Z{idx:03d}")
    assert len(names) == core.P1
    return names


def _style_header(ws, max_col, fill_hex="1F3864"):
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(border_style="thin", color="BFBFBF")
    border = Border(bottom=thin, top=thin, left=thin, right=thin)
    for col in range(1, max_col + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.freeze_panes = "A2"


def _autofit_columns(ws, min_w=11, max_w=42):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        best = min_w
        for cell in col:
            val = "" if cell.value is None else str(cell.value)
            best = max(best, min(max_w, len(val) + 3))
        ws.column_dimensions[col_letter].width = best


def write_feature_registry(feat_names):
    """5. feature_registry_2026.json"""
    entries = []
    block_map = {
        "VEL": "Velocity Signal",
        "TXN": "Transaction Cadence",
        "NET": "Counterparty Topology",
        "ACT": "Account Settlement Profile",
    }
    rng = np.random.default_rng(41631)
    # Non-sequential internal registry IDs aligned with onboarding chronology (2024-2025)
    base_dt = datetime(2024, 3, 10, tzinfo=timezone.utc)
    onboard_days = rng.integers(0, 650, size=len(feat_names))
    # Assign ascending FREG numbers by onboarding date order so registry_id tracks onboarding chronology naturally
    order_by_date = np.argsort(onboard_days, kind="mergesort")
    reg_nums_sorted = np.cumsum(rng.integers(3, 19, size=len(feat_names))) + 1100
    reg_nums = np.empty(len(feat_names), dtype=int)
    reg_nums[order_by_date] = reg_nums_sorted
    for i, code in enumerate(feat_names):
        prefix = code.split("_")[0]
        onboard = base_dt + timedelta(days=int(onboard_days[i]))
        entries.append({
            "registry_id": f"FREG-{int(reg_nums[i]):05d}",
            "feature_code": code,
            "feature_block": block_map[prefix],
            "standardization": "zero_mean_unit_variance",
            "primary_velocity_indicator": bool(code == "VEL_SIG_01"),
            "active_in_rase4": True,
            "effective_date": onboard.strftime("%Y-%m-%d"),
        })
    payload = {
        "registry_version": "RASE4-FR-2026.4",
        "as_of_date": "2026-12-31",
        "owner": "Benthe Gellemeyer",
        "organization": "Stichting Rijnwaard Statistiek",
        "total_deployed_features": len(entries),
        "primary_velocity_feature_code": "VEL_SIG_01",
        "features": entries,
    }
    out = os.path.join(TARGET_DIR, "feature_registry_2026.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
    return out


def write_benchmark_cohort(w, feat_names):
    """1. benchmark_cohort_2026.csv (Large Messy CSV #1: 3,680 rows x 549 cols)"""
    X1 = w["X1"]
    y1 = w["y1"]
    n_settled = X1.shape[0]
    p = X1.shape[1]

    rng = np.random.default_rng(41632)
    # Non-constant-step realistic eval IDs
    steps = rng.integers(7, 41, size=n_settled + 280)
    raw_ids = np.cumsum(steps) + 210400
    settled_ids = [f"EV-{int(k)}" for k in raw_ids[:n_settled]]
    prov_ids = [f"EV-{int(k)}" for k in raw_ids[n_settled:]]

    # Settled extraction timestamps in late Dec 2026 (2026-12-27 .. 2026-12-29)
    base_ext = datetime(2026, 12, 27, 8, 15, 0, tzinfo=timezone.utc)
    settled_ts = [
        base_ext + timedelta(seconds=int(rng.integers(0, 210000)))
        for _ in range(n_settled)
    ]
    batches = ["B2026Q4-A", "B2026Q4-B", "B2026Q4-C", "B2026Q4-D"]
    settled_batch = rng.choice(batches, size=n_settled, p=[0.27, 0.24, 0.28, 0.21])

    rows = []
    # (a) 3,200 settled labelled rows
    for i in range(n_settled):
        rows.append((
            settled_ids[i],
            str(settled_batch[i]),
            settled_ts[i].strftime("%Y-%m-%dT%H:%M:%SZ"),
            "SETTLED_LABELLED",
            str(int(y1[i])),
            X1[i],
        ))

    # (b) 200 superseded earlier-extraction duplicates (older extracted_utc by 4-18h, stale feature jitter)
    dup_indices = rng.choice(n_settled, size=200, replace=False)
    for idx in dup_indices:
        old_ts = settled_ts[idx] - timedelta(seconds=int(rng.integers(14400, 64800)))
        stale_x = X1[idx] + rng.normal(0.0, 0.14, size=p)
        stale_y = int(1 - y1[idx]) if rng.random() < 0.25 else int(y1[idx])
        rows.append((
            settled_ids[idx],
            str(settled_batch[idx]),
            old_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "SETTLED_LABELLED",
            str(stale_y),
            stale_x,
        ))

    # (c) 280 unlabelled provisional holdout rows (blank label_y, PROVISIONAL_BENCH)
    X_prov = rng.standard_normal((280, p))
    for j in range(280):
        pts = datetime(2026, 12, 30, 6, 0, 0, tzinfo=timezone.utc) + timedelta(
            seconds=int(rng.integers(0, 54000))
        )
        rows.append((
            prov_ids[j],
            "B2026Q4-P",
            pts.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "PROVISIONAL_BENCH",
            "",
            X_prov[j],
        ))

    # Deterministic non-alphabetical shuffle
    order = rng.permutation(len(rows))
    out = os.path.join(TARGET_DIR, "benchmark_cohort_2026.csv")
    header = ["eval_id", "cohort_batch", "extracted_utc", "scoring_status", "label_y"] + feat_names
    with open(out, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        for idx in order:
            eid, bch, ts, st, lbl, vec = rows[idx]
            writer.writerow([eid, bch, ts, st, lbl] + [f"{val:.5f}" for val in vec])
    return out


def write_signature_log_and_crosswalk(w):
    """2. signature_event_log_2026.csv (Large Messy CSV #2: 30,800 rows)
       4. signature_crosswalk_2026.tsv (legacy -> canonical hash crosswalk)
    """
    stream = w["stream2"]
    n_prod = len(stream)
    rng = np.random.default_rng(41633)

    # Map every distinct integer species index in stream to a deterministic realistic 8-char code RW-XXXXXX
    uniq_species = np.unique(stream)
    alphabet = list("ABCDEFGHJKLMNPQRSTUVWXYZ23456789")
    canon_codes = {}
    used = set()
    for sp in uniq_species:
        while True:
            tok = "".join(rng.choice(alphabet, size=6))
            code = f"RW-{tok}"
            if code not in used:
                used.add(code)
                canon_codes[int(sp)] = code
                break

    # Realistic non-uniform event timestamps spanning full 2026 through 2026-12-31 23:45 UTC
    base_ts = datetime(2026, 1, 1, 0, 5, 0, tzinfo=timezone.utc)
    total_sec = int((datetime(2026, 12, 31, 23, 45, 0, tzinfo=timezone.utc) - base_ts).total_seconds())
    prod_offsets = np.sort(rng.integers(0, total_sec, size=n_prod))

    # Pre-v4 legacy prefixes apply strictly to events before the 2026-01-18 06:00 UTC hash migration
    cutover_sec = int((datetime(2026, 1, 18, 6, 0, 0, tzinfo=timezone.utc) - base_ts).total_seconds())
    legacy_mask = prod_offsets < cutover_sec
    early_species = sorted(set(int(stream[i]) for i in range(n_prod) if legacy_mask[i]))
    legacy_map = {}  # canonical_code -> legacy_code
    used_leg = set()
    for sp in early_species:
        cc = canon_codes[sp]
        while True:
            lcode = f"LEG4-{int(rng.integers(10000, 99999))}"
            if lcode not in used_leg:
                used_leg.add(lcode)
                legacy_map[cc] = lcode
                break

    # Add 320 retired historical legacy entries not appearing in 2026 so crosswalk looks complete
    crosswalk_rows = []
    for cc, lc in legacy_map.items():
        crosswalk_rows.append((lc, cc, "2026-01-18"))
    for _ in range(320):
        while True:
            lc = f"LEG4-{int(rng.integers(10000, 99999))}"
            if lc not in used_leg:
                used_leg.add(lc)
                break
        while True:
            tok = "".join(rng.choice(alphabet, size=6))
            cc = f"RW-{tok}"
            if cc not in used:
                used.add(cc)
                break
        ret_day = datetime(2025, 4, 1, tzinfo=timezone.utc) + timedelta(days=int(rng.integers(0, 260)))
        crosswalk_rows.append((lc, cc, ret_day.strftime("%Y-%m-%d")))

    rng.shuffle(crosswalk_rows)
    cw_path = os.path.join(TARGET_DIR, "signature_crosswalk_2026.tsv")
    with open(cw_path, "w", encoding="utf-8", newline="") as f:
        wtsv = csv.writer(f, delimiter="\t", lineterminator="\n")
        wtsv.writerow(["legacy_code", "canonical_code", "retired_date"])
        for r in crosswalk_rows:
            wtsv.writerow(r)

    # Build 30,000 PRODUCTION rows + 800 REPLAY_SHADOW harness rows
    rails = ["SEPA_INST", "SEPA_CT", "TARGET2_NL", "IDEAL_BATCH"]
    rail_p = [0.41, 0.26, 0.14, 0.19]
    prod_rails = rng.choice(rails, size=n_prod, p=rail_p)

    all_events = []
    for i in range(n_prod):
        cc = canon_codes[int(stream[i])]
        sig_out = legacy_map[cc] if legacy_mask[i] else cc
        ts_str = (base_ts + timedelta(seconds=int(prod_offsets[i]))).strftime("%Y-%m-%dT%H:%M:%SZ")
        all_events.append((int(prod_offsets[i]), ts_str, str(prod_rails[i]), sig_out, "PRODUCTION"))

    # 800 REPLAY_SHADOW rows (Q3-Q4 2026 load-balancer shadow mirroring)
    shadow_start = int((datetime(2026, 7, 1, 0, 0, 0, tzinfo=timezone.utc) - base_ts).total_seconds())
    shadow_offsets = rng.integers(shadow_start, total_sec, size=800)
    shadow_rails = rng.choice(rails, size=800, p=[0.35, 0.30, 0.15, 0.20])
    shadow_pool = []
    for _ in range(520):
        tok = "".join(rng.choice(alphabet, size=6))
        shadow_pool.append(f"RW-{tok}")
    for j in range(800):
        ts_str = (base_ts + timedelta(seconds=int(shadow_offsets[j]))).strftime("%Y-%m-%dT%H:%M:%SZ")
        sig_out = shadow_pool[j % len(shadow_pool)]
        all_events.append((int(shadow_offsets[j]), ts_str, str(shadow_rails[j]), sig_out, "REPLAY_SHADOW"))

    # Sort chronologically with deterministic tie-break, assign realistic non-constant-step event IDs
    all_events.sort(key=lambda x: (x[0], x[3], x[4]))
    id_steps = rng.integers(3, 29, size=len(all_events))
    id_nums = np.cumsum(id_steps) + 408100

    log_path = os.path.join(TARGET_DIR, "signature_event_log_2026.csv")
    with open(log_path, "w", encoding="utf-8", newline="") as f:
        wcsv = csv.writer(f, lineterminator="\n")
        wcsv.writerow(["event_id", "event_utc", "clearing_rail", "signature_code", "stream_mode"])
        for idx, (_, ts_str, rail, sig_out, mode) in enumerate(all_events):
            wcsv.writerow([f"SG26-{int(id_nums[idx]):07d}", ts_str, rail, sig_out, mode])
    return log_path, cw_path


def write_stress_sqlite(w):
    """3. dual_channel_stress_telemetry.sqlite (60,000 paired windows across 2025 v1 & 2026 v2)"""
    ch_a = w["ch_a"]
    ch_b = w["ch_b"]
    n_tot = len(ch_a)
    n_2025 = n_tot // 2  # 30,000 rows in 2025 v1 (bp100 = native * 100)
    n_2026 = n_tot - n_2025  # 30,000 rows in 2026 v2 (native)

    rng = np.random.default_rng(41634)
    db_path = os.path.join(TARGET_DIR, "dual_channel_stress_telemetry.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("""
        CREATE TABLE stress_2025_v1 (
            window_id TEXT PRIMARY KEY,
            window_utc TEXT NOT NULL,
            channel_alpha_bp100 REAL NOT NULL,
            channel_beta_bp100 REAL NOT NULL,
            settlement_hub TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE stress_2026_v2 (
            window_id TEXT PRIMARY KEY,
            window_utc TEXT NOT NULL,
            channel_alpha_native REAL NOT NULL,
            channel_beta_native REAL NOT NULL,
            settlement_hub TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE schema_audit_log (
            change_id TEXT PRIMARY KEY,
            effective_utc TEXT NOT NULL,
            table_name TEXT NOT NULL,
            unit_scale_note TEXT NOT NULL,
            recorded_by TEXT NOT NULL
        );
    """)

    hubs = ["AMS-CLR-01", "RTM-CLR-02", "UTR-CLR-03", "EHV-CLR-04"]
    hub_p = [0.38, 0.24, 0.23, 0.15]

    # 2025 timestamps (non-uniform realistic clearing windows across full 2025)
    t25_start = datetime(2025, 1, 1, 0, 12, 0, tzinfo=timezone.utc)
    span25 = int((datetime(2025, 12, 31, 23, 45, 0, tzinfo=timezone.utc) - t25_start).total_seconds())
    off25 = np.sort(rng.integers(0, span25, size=n_2025))
    ids25 = np.cumsum(rng.integers(2, 13, size=n_2025)) + 100200
    hubs25 = rng.choice(hubs, size=n_2025, p=hub_p)
    rows25 = [
        (
            f"WIN25-{int(ids25[i]):07d}",
            (t25_start + timedelta(seconds=int(off25[i]))).strftime("%Y-%m-%dT%H:%M:%SZ"),
            round(float(ch_a[i]) * 100.0, 2),
            round(float(ch_b[i]) * 100.0, 2),
            str(hubs25[i]),
        )
        for i in range(n_2025)
    ]
    cur.executemany(
        "INSERT INTO stress_2025_v1 VALUES (?, ?, ?, ?, ?);", rows25
    )

    # 2026 timestamps (non-uniform realistic clearing windows across full 2026 through 2026-12-31)
    t26_start = datetime(2026, 1, 1, 0, 8, 0, tzinfo=timezone.utc)
    span26 = int((datetime(2026, 12, 31, 23, 52, 0, tzinfo=timezone.utc) - t26_start).total_seconds())
    off26 = np.sort(rng.integers(0, span26, size=n_2026))
    ids26 = np.cumsum(rng.integers(2, 13, size=n_2026)) + 500400
    hubs26 = rng.choice(hubs, size=n_2026, p=hub_p)
    rows26 = [
        (
            f"WIN26-{int(ids26[j]):07d}",
            (t26_start + timedelta(seconds=int(off26[j]))).strftime("%Y-%m-%dT%H:%M:%SZ"),
            round(float(ch_a[n_2025 + j]), 4),
            round(float(ch_b[n_2025 + j]), 4),
            str(hubs26[j]),
        )
        for j in range(n_2026)
    ]
    cur.executemany(
        "INSERT INTO stress_2026_v2 VALUES (?, ?, ?, ?, ?);", rows26
    )

    audit_rows = [
        ("CHG-2025-01", "2025-01-01T00:00:00Z", "stress_2025_v1",
         "Initial v1 schema: channel_alpha_bp100 and channel_beta_bp100 stored at 100.0x native stress index units (scaled hundredths).",
         "Phileine Verbeek"),
        ("CHG-2025-07", "2025-07-14T04:15:00Z", "stress_2025_v1",
         "B-tree index rebuilt on window_utc; unit scale unchanged (100.0x native).",
         "Phileine Verbeek"),
        ("CHG-2026-01", "2026-01-01T00:00:00Z", "stress_2026_v2",
         "RASE-4 v2 schema cutover: channel_alpha_native and channel_beta_native store 1.0x native stress index units (1/100.0 of stress_2025_v1 bp100 scale).",
         "Phileine Verbeek"),
        ("CHG-2026-12", "2026-12-31T23:59:00Z", "stress_2026_v2",
         "Annual 2026 clearing archive sealed through 2026-12-31 23:59 UTC (VACUUM and SHA-256 snapshot complete).",
         "Emily Timmerman"),
    ]
    cur.executemany("INSERT INTO schema_audit_log VALUES (?, ?, ?, ?, ?);", audit_rows)
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()
    return db_path


def write_dial_schedule_xlsx():
    """6. monitoring_dial_schedule_2027.xlsx (Ratified_Dec2026 + archived Provisional_Q2_2026)"""
    wb = openpyxl.Workbook()

    # Sheet 1: Ratified_Dec2026
    ws1 = wb.active
    ws1.title = "Ratified_Dec2026"
    headers1 = [
        "Control_Code", "Control_Name", "Input_Metric", "Unit",
        "Band1_Upper_Excl", "Band2_Upper_Excl",
        "Band1_Label", "Band2_Label", "Band3_Label", "Effective_Status"
    ]
    ws1.append(headers1)
    rows1 = [
        ["Gate_Cls", "Classifier Signal Gate", "beta_1 * gamma", "log-odds * SD",
         1.55, 2.75, "Band-1 (Standard)", "Band-2 (Elevated)", "Band-3 (Maximum)", "RATIFIED_DEC2026"],
        ["Gate_Nov", "Novel-Signature Quarantine Gate", "U(3.0)", "unseen signature codes",
         24000, 32000, "Band-1 (Routine)", "Band-2 (Expanded)", "Band-3 (Surge-Quarantine)", "RATIFIED_DEC2026"],
        ["Gate_Tail", "Dual-Channel Concurrency Gate", "E_dual", "breaches per 1,000,000 windows",
         9.5, 21.0, "Band-1 (Passive)", "Band-2 (Active-Breaker)", "Band-3 (Hard-Lockout)", "RATIFIED_DEC2026"],
        ["Dial_Sys", "Systemic Reserve Escalation Dial", "I_sys", "composite stress index",
         5.10, 7.95, "Dial-A (Baseline)", "Dial-B (Elevated Monitoring)", "Dial-C (Full Escalation)", "RATIFIED_DEC2026"],
    ]
    for r in rows1:
        ws1.append(r)

    ws1.append([])
    ws1.append(["Parameter_Key", "Ratified_Value", "Unit_or_Scope", "Authority_Reference"])
    params1 = [
        ["rollout_effective_date", "2027-01-01", "ISO date", "MRS-2027 Section 1.1"],
        ["as_of_cutoff_date", "2026-12-31", "ISO date", "MRS-2027 Section 1.2"],
        ["primary_velocity_feature", "VEL_SIG_01", "feature_registry_2026.json", "MRS-2027 Section 3.1"],
        ["expansion_multiple_phase1", 2.0, "x historical settled volume (60,000 events)", "MRS-2027 Section 3.2"],
        ["expansion_multiple_full2027", 3.0, "x historical settled volume (90,000 events)", "MRS-2027 Section 3.2"],
        ["marginal_extreme_tail_level", 0.0002, "per-channel exceedance prob (99.98th pct)", "MRS-2027 Section 3.3"],
        ["planned_windows_2027", 1000000, "annual clearing windows", "MRS-2027 Section 3.3 & Dec-2026 Confirmation"],
        ["isys_exponent_cls", 0.70, "exponent on Gate_Cls", "MRS-2027 Section 4.2"],
        ["isys_exponent_nov", 0.65, "exponent on (Gate_Nov / 10000)", "MRS-2027 Section 4.2"],
        ["isys_exponent_tail", 0.75, "exponent on (1 + Gate_Tail / 10)", "MRS-2027 Section 4.2"],
        ["boundary_rule", ">=", "inclusive lower edge steps up one band/dial", "MRS-2027 Section 4.1"],
    ]
    for pr in params1:
        ws1.append(pr)

    _style_header(ws1, len(headers1), fill_hex="1B365D")
    ws1.cell(row=2, column=5).number_format = "0.00"
    ws1.cell(row=2, column=6).number_format = "0.00"
    ws1.cell(row=3, column=5).number_format = "#,##0"
    ws1.cell(row=3, column=6).number_format = "#,##0"
    ws1.cell(row=4, column=5).number_format = "0.0"
    ws1.cell(row=4, column=6).number_format = "0.0"
    ws1.cell(row=5, column=5).number_format = "0.00"
    ws1.cell(row=5, column=6).number_format = "0.00"
    _autofit_columns(ws1)

    # Sheet 2: Provisional_Q2_2026 (archived May draft replaced by Ratified_Dec2026)
    ws2 = wb.create_sheet("Provisional_Q2_2026")
    ws2.append(headers1)
    rows2 = [
        ["Gate_Cls", "Classifier Signal Gate", "beta_1 * gamma", "log-odds * SD",
         1.30, 2.40, "Band-1 (Standard)", "Band-2 (Elevated)", "Band-3 (Maximum)", "ARCHIVED_DRAFT_Q2_2026"],
        ["Gate_Nov", "Novel-Signature Quarantine Gate", "U(3.0)", "unseen signature codes",
         20000, 28000, "Band-1 (Routine)", "Band-2 (Expanded)", "Band-3 (Surge-Quarantine)", "ARCHIVED_DRAFT_Q2_2026"],
        ["Gate_Tail", "Dual-Channel Concurrency Gate", "E_dual", "breaches per 850,000 windows",
         8.0, 18.0, "Band-1 (Passive)", "Band-2 (Active-Breaker)", "Band-3 (Hard-Lockout)", "ARCHIVED_DRAFT_Q2_2026"],
        ["Dial_Sys", "Systemic Reserve Escalation Dial", "I_sys", "composite stress index",
         4.60, 6.80, "Dial-A (Baseline)", "Dial-B (Elevated Monitoring)", "Dial-C (Full Escalation)", "ARCHIVED_DRAFT_Q2_2026"],
    ]
    for r in rows2:
        ws2.append(r)
    ws2.append([])
    ws2.append(["Note", "Draft thresholds circulated 2026-05-14 under provisional 850,000-window volume assumption; replaced by Ratified_Dec2026 on 2026-12-18."])
    _style_header(ws2, len(headers1), fill_hex="595959")
    _autofit_columns(ws2)

    out = os.path.join(TARGET_DIR, "monitoring_dial_schedule_2027.xlsx")
    wb.save(out)
    postprocess.normalize_ooxml(
        out, excel=True,
        creator="Finn Coolen",
        last_by="Finn Coolen",
        created="2026-12-18T14:22:10Z",
        modified="2026-12-18T14:25:44Z",
        company="Stichting Rijnwaard Statistiek",
    )
    return out


def write_text_notes():
    """9. rase4_deployment_notes_2026.txt & 10. governance_correspondence_dec2026.txt"""
    deploy_txt = (
        "STICHTING RIJNWAARD STATISTIEK - RASE-4 PLATFORM ENGINEERING CHANGELOG (2026)\n"
        "Maintainer: Phileine Verbeek, Platform Engineering\n"
        "Compiled: 2026-12-31 23:55 UTC\n"
        "Repository Tag Range: rase4-v4.1.0 .. rase4-v4.3.2\n"
        "========================================================================\n\n"
        "[v4.1.0 - 2026-01-01 00:05 UTC] Annual Storage Cutover & TLS Hardening\n"
        "- Rotated clearing gateway ingress certificates to TLS 1.3 ECDHE-ECDSA\n"
        "  across Amsterdam, Rotterdam, Utrecht, and Eindhoven collectors.\n"
        "- Cut over dual-channel clearing stress persistence from stress_2025_v1\n"
        "  (bp100 scaled hundredths, 100.0x native units) to stress_2026_v2\n"
        "  (1.0x native stress index units).\n\n"
        "[v4.1.4 - 2026-01-18 06:00 UTC] Canonical Signature Hash Format\n"
        "- Replaced legacy LEG4-XXXXX anomaly signature identifiers with canonical\n"
        "  8-character RW-XXXXXX hashes in live gateway telemetry.\n"
        "- Archived legacy-to-canonical identifier mappings in\n"
        "  signature_crosswalk_2026.tsv.\n"
        "- Patched SEPA Instant batch serializer buffer reuse under peak load.\n\n"
        "[v4.1.9 - 2026-03-11 03:20 UTC] Kafka Consumer Telemetry & Calendar Sync\n"
        "- Added Prometheus consumer-lag alerts for clearing partition group nl-04.\n"
        "- Loaded 2026 TARGET2 settlement holiday calendar (Good Friday, Easter\n"
        "  Monday, Ascension, Christmas) into batch scheduler.\n\n"
        "[v4.2.2 - 2026-07-01 02:30 UTC] Shadow Traffic Mirroring\n"
        "- Enabled blue/green load-balancer mirroring on the Utrecht staging cluster.\n"
        "- Mirrored replay probes are written to the event stream with\n"
        "  stream_mode = REPLAY_SHADOW alongside live PRODUCTION traffic.\n"
        "- Reduced SQLite archival WAL checkpoint interval from 30 min to 10 min.\n\n"
        "[v4.2.7 - 2026-10-08 04:45 UTC] Feature Store Snapshot Compression\n"
        "- Switched nightly Parquet staging archives to zstd level 5, lowering\n"
        "  inter-region replication bandwidth by 28%.\n"
        "- Fixed timezone normalization bug on DST autumn fallback logs.\n\n"
        "[v4.3.2 - 2026-12-30 18:40 UTC] Year-End Settlement Backfill & Staging\n"
        "- Completed afternoon settlement backfill runs for updated December\n"
        "  evaluation batches; amended records carry newer extracted_utc timestamps\n"
        "  under their existing eval_id keys.\n"
        "- Staged pending Q1 holdout evaluation rows with scoring_status =\n"
        "  PROVISIONAL_BENCH and blank outcome field ahead of January settlement.\n"
    )
    p1 = os.path.join(TARGET_DIR, "rase4_deployment_notes_2026.txt")
    with open(p1, "w", encoding="utf-8", newline="\n") as f:
        f.write(deploy_txt)

    corr_txt = (
        "From: Finn Coolen <f.coolen@rijnwaard-statistiek.nl>\n"
        "To: Emily Timmerman <e.timmerman@rijnwaard-statistiek.nl>\n"
        "Cc: Tobias Hoekstra <t.hoekstra@rijnwaard-statistiek.nl>\n"
        "Date: Fri, 18 Dec 2026 16:14:22 +0100\n"
        "Subject: Ratified MRS-2027 Dial Schedule and 2027 Clearing Window Volume\n\n"
        "Emily,\n\n"
        "Following this afternoon's Supervisory Methodology Panel sign-off, MRS-2027\n"
        "Rev. 2 and the Ratified_Dec2026 tab in monitoring_dial_schedule_2027.xlsx are\n"
        "now effective for the January 1, 2027 RASE-4 rollout. Please use exclusively\n"
        "Ratified_Dec2026 rather than the archived Provisional_Q2_2026 draft, which\n"
        "was sized against the earlier 850,000-window volume assumption.\n\n"
        "Can you confirm the final interbank clearing volume commitment for 2027 so we\n"
        "lock the denominator before archive seal?\n\n"
        "Best regards,\n"
        "Finn Coolen\n"
        "Chair, Monitoring Governance\n"
        "Stichting Rijnwaard Statistiek, Utrecht\n"
        "------------------------------------------------------------------------\n\n"
        "From: Emily Timmerman <e.timmerman@rijnwaard-statistiek.nl>\n"
        "To: Finn Coolen <f.coolen@rijnwaard-statistiek.nl>\n"
        "Cc: Tobias Hoekstra <t.hoekstra@rijnwaard-statistiek.nl>\n"
        "Date: Mon, 21 Dec 2026 09:38:05 +0100\n"
        "Subject: Re: Ratified MRS-2027 Dial Schedule and 2027 Clearing Window Volume\n\n"
        "Finn,\n\n"
        "Confirmed. Interbank clearing operations signed off on exactly 1,000,000\n"
        "clearing windows for calendar year 2027, matching Ratified_Dec2026. Volume\n"
        "staging remains 2.0x historical settled event count (60,000 events) for Phase 1\n"
        "expansion and 3.0x historical settled event count (90,000 events) across the\n"
        "full 2027 rollout window.\n\n"
        "Also confirming that Benthe's March 2026 retrospective review of 2025 stays\n"
        "archived as historical operating context only with no binding parameters for\n"
        "the 2027 determination.\n\n"
        "Regards,\n"
        "Emily Timmerman\n"
        "Telemetry Operations Manager\n"
    )
    p2 = os.path.join(TARGET_DIR, "governance_correspondence_dec2026.txt")
    with open(p2, "w", encoding="utf-8", newline="\n") as f:
        f.write(corr_txt)
    return p1, p2


def write_distractors():
    """11. clearing_latency_sla_2026.csv & 12. participant_fee_tiers_2026.xlsx (unlabelled distractors)"""
    rng = np.random.default_rng(41639)
    nodes = [
        "NL-AMS-GW01", "NL-AMS-GW02", "NL-AMS-GW03", "NL-RTM-GW01", "NL-RTM-GW02",
        "NL-UTR-GW01", "NL-UTR-GW02", "NL-UTR-GW03", "NL-EHV-GW01", "NL-EHV-GW02",
        "NL-HAA-GW01", "NL-GRQ-GW01", "NL-MST-GW01", "NL-ARN-GW01", "NL-ZWO-GW01",
        "NL-TIL-GW01", "NL-BRE-GW01", "NL-LEI-GW01",
    ]
    # Realistic node-specific steady baselines (large hubs Amsterdam/Rotterdam/Utrecht higher than regional)
    node_base = {}
    node_p50 = {}
    for nd in nodes:
        if any(hub in nd for hub in ("AMS", "RTM", "UTR")):
            node_base[nd] = float(rng.integers(380000, 560000))
            node_p50[nd] = float(rng.uniform(12.2, 17.5))
        else:
            node_base[nd] = float(rng.integers(155000, 295000))
            node_p50[nd] = float(rng.uniform(15.0, 22.8))

    d1 = os.path.join(TARGET_DIR, "clearing_latency_sla_2026.csv")
    with open(d1, "w", encoding="utf-8", newline="") as f:
        wcsv = csv.writer(f, lineterminator="\n")
        wcsv.writerow([
            "month_ym", "gateway_node", "messages_processed",
            "p50_latency_ms", "p95_latency_ms", "p99_latency_ms", "sla_uptime_pct"
        ])
        for m in range(1, 13):
            ym = f"2026-{m:02d}"
            season = 1.0 + 0.06 * math.sin(2.0 * math.pi * (m - 3) / 12.0) + 0.008 * m
            for node in nodes:
                msgs = int(round(node_base[node] * season * float(rng.uniform(0.95, 1.05))))
                p50 = round(node_p50[node] * float(rng.uniform(0.94, 1.06)), 2)
                p95 = round(p50 * float(rng.uniform(2.20, 2.75)), 2)
                p99 = round(p95 * float(rng.uniform(1.48, 1.92)), 2)
                up = round(float(rng.uniform(99.92, 99.997)), 3)
                wcsv.writerow([ym, node, msgs, f"{p50:.2f}", f"{p95:.2f}", f"{p99:.2f}", f"{up:.3f}"])

    # Distractor #2: participant_fee_tiers_2026.xlsx
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Fee_Schedule_2026"
    headers = [
        "Tier_Code", "Participant_Segment", "Monthly_Min_Txns", "Monthly_Max_Txns",
        "Base_Fee_EUR_per_1k", "Volume_Rebate_Pct", "Annual_Membership_EUR"
    ]
    ws.append(headers)
    fee_rows = [
        ["FT-01", "Regional Savings Bank", 0, 250000, 4.85, 0.0, 14500],
        ["FT-02", "Mid-Tier Commercial Bank", 250001, 1200000, 3.90, 4.5, 26000],
        ["FT-03", "National Retail Clearing Bank", 1200001, 5000000, 2.95, 8.0, 44000],
        ["FT-04", "Tier-1 Systemic Clearing Bank", 5000001, 25000000, 2.15, 12.5, 72000],
        ["FT-05", "Licensed Payment Institution", 0, 1000000, 4.40, 2.0, 18500],
        ["FT-06", "Cross-Border SEPA Direct Participant", 1000001, 15000000, 2.65, 9.5, 51000],
    ]
    for fr in fee_rows:
        ws.append(fr)
    _style_header(ws, len(headers), fill_hex="2F5597")
    for r in range(2, 8):
        ws.cell(row=r, column=3).number_format = "#,##0"
        ws.cell(row=r, column=4).number_format = "#,##0"
        ws.cell(row=r, column=5).number_format = "0.00"
        ws.cell(row=r, column=6).number_format = "0.0"
        ws.cell(row=r, column=7).number_format = "#,##0"
    _autofit_columns(ws)

    d2 = os.path.join(TARGET_DIR, "participant_fee_tiers_2026.xlsx")
    wb.save(d2)
    postprocess.normalize_ooxml(
        d2, excel=True,
        creator="Emily Timmerman",
        last_by="Emily Timmerman",
        created="2026-11-12T09:41:18Z",
        modified="2026-11-12T09:44:02Z",
        company="Stichting Rijnwaard Statistiek",
    )
    return d1, d2


def build_pack():
    os.makedirs(TARGET_DIR, exist_ok=True)
    w = core.simulate_world()
    feat_names = build_feature_names()
    paths = [
        write_benchmark_cohort(w, feat_names),
        *write_signature_log_and_crosswalk(w),
        write_stress_sqlite(w),
        write_feature_registry(feat_names),
        write_dial_schedule_xlsx(),
        *write_text_notes(),
        *write_distractors(),
    ]
    print(f"pack.py: wrote {len(paths)} non-PDF files to {TARGET_DIR}")
    return paths


if __name__ == "__main__":
    build_pack()
