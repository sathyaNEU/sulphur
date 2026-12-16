#!/usr/bin/env python3
"""Generate the 10 data, register, log, correspondence, and distractor files under task4/target/.

Architecture 17: Rheinbogen Analytics AG (Basel, Switzerland, CHF) - KRONOS-7 / PEP-2027.
All core data arrays come directly from core.simulate_step1/2/3 at frozen seeds so every
number reproduces identically from target/.
"""
import csv
import datetime as dt
import os
import sqlite3
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")

sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Rheinbogen Analytics AG"

# Distinct in-fiction file save timestamps (all <= 2026-12-31, strictly unique)
PACK_TIMESTAMPS = {
    "kronos7_2025_capacity_review.pdf": dt.datetime(2026, 2, 19, 16, 42, 0, tzinfo=dt.timezone.utc),
    "PEP-2027_platform_expansion_policy.pdf": dt.datetime(2026, 11, 24, 15, 35, 0, tzinfo=dt.timezone.utc),
    "deployment_blueprints_2027.xlsx": dt.datetime(2026, 11, 25, 14, 19, 0, tzinfo=dt.timezone.utc),
    "vendor_license_schedule_2026.xlsx": dt.datetime(2026, 12, 11, 17, 4, 0, tzinfo=dt.timezone.utc),
    "allocation_correspondence_dec2026.txt": dt.datetime(2026, 12, 14, 16, 28, 0, tzinfo=dt.timezone.utc),
    "kronos7_changelog_2026.txt": dt.datetime(2026, 12, 21, 18, 11, 0, tzinfo=dt.timezone.utc),
    "api_gateway_latency_2026.csv": dt.datetime(2026, 12, 28, 7, 33, 0, tzinfo=dt.timezone.utc),
    "labeled_benchmark_2026.csv": dt.datetime(2026, 12, 29, 13, 47, 0, tzinfo=dt.timezone.utc),
    "production_feature_stream_2026.csv": dt.datetime(2026, 12, 30, 6, 15, 0, tzinfo=dt.timezone.utc),
    "core_interaction_graph_2026.tsv": dt.datetime(2026, 12, 30, 11, 52, 0, tzinfo=dt.timezone.utc),
    "partner_onboarding_2026.sqlite": dt.datetime(2026, 12, 30, 19, 8, 0, tzinfo=dt.timezone.utc),
    "account_activity_panel_2026.csv": dt.datetime(2026, 12, 31, 8, 41, 0, tzinfo=dt.timezone.utc),
}


def _irregular_ids(prefix, n, start, low_step, high_step, rng):
    """Build non-constant-step realistic IDs (never sequential +1)."""
    steps = rng.integers(low_step, high_step, size=n)
    nums = start + np.cumsum(steps)
    perm = rng.permutation(n)
    return [f"{prefix}{int(nums[i])}" for i in perm]


def _write_step1_files(out_dir):
    X_lab, y_lab, X_unlab, _ = core.simulate_step1()
    rng = np.random.default_rng(41711)
    feat_cols = [f"FEAT_{j + 1:03d}" for j in range(core.P1)]

    # 1. labeled_benchmark_2026.csv: 400 VERIFIED + 28 PENDING_QA (blank y) + 24 superseded earlier revisions
    n_ver = core.N1_LAB
    n_pend = 28
    n_sup = 24
    eval_ids = _irregular_ids("EV26-", n_ver + n_pend, 10412, 3, 17, rng)
    ver_ids = eval_ids[:n_ver]
    pend_ids = eval_ids[n_ver:]

    base_ts = dt.datetime(2026, 2, 3, 8, 15, 0, tzinfo=dt.timezone.utc)
    # Irregular timestamps across Feb..Dec 2026 (strictly <= 2026-12-22)
    ver_offsets_sec = rng.integers(0, 322 * 86400, size=n_ver)
    ver_times = [base_ts + dt.timedelta(seconds=int(s)) for s in ver_offsets_sec]

    rows = []
    # Verified final rows
    for i in range(n_ver):
        wk = min(4, (ver_times[i].day - 1) // 7 + 1)
        rows.append(
            {
                "account_eval_id": ver_ids[i],
                "qa_status": "VERIFIED",
                "revision_utc": ver_times[i].strftime("%Y-%m-%dT%H:%M:%SZ"),
                "scoring_batch": f"B{ver_times[i].strftime('%Y%m')}-W{wk}",
                "telemetry_score_y": f"{float(y_lab[i]):.4f}",
                "feats": X_lab[i],
            }
        )

    # 24 superseded earlier revisions (3 to 18 days earlier, preliminary score slightly noisy)
    sup_idx = rng.choice(n_ver, size=n_sup, replace=False)
    for idx in sup_idx:
        earlier = ver_times[idx] - dt.timedelta(days=int(rng.integers(3, 19)), minutes=int(rng.integers(15, 600)))
        if earlier < dt.datetime(2026, 1, 15, 0, 0, 0, tzinfo=dt.timezone.utc):
            earlier = dt.datetime(2026, 1, 15, 9, 12, 0, tzinfo=dt.timezone.utc)
            ver_times[idx] = earlier + dt.timedelta(days=7)
            wk_new = min(4, (ver_times[idx].day - 1) // 7 + 1)
            rows[idx]["revision_utc"] = ver_times[idx].strftime("%Y-%m-%dT%H:%M:%SZ")
            rows[idx]["scoring_batch"] = f"B{ver_times[idx].strftime('%Y%m')}-W{wk_new}"
        prelim_y = float(y_lab[idx]) + float(rng.normal(0.0, 2.8))
        wk_e = min(4, (earlier.day - 1) // 7 + 1)
        rows.append(
            {
                "account_eval_id": ver_ids[idx],
                "qa_status": "VERIFIED",
                "revision_utc": earlier.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "scoring_batch": f"B{earlier.strftime('%Y%m')}-W{wk_e}",
                "telemetry_score_y": f"{prelim_y:.4f}",
                "feats": X_lab[idx] + rng.normal(0.0, 0.03, size=core.P1),
            }
        )

    # 28 PENDING_QA unverified holdouts (blank telemetry_score_y, realistic features from unlabeled dist)
    pend_src = rng.choice(core.N1_UNLAB, size=n_pend, replace=False)
    for k, pid in enumerate(pend_ids):
        ts_p = dt.datetime(2026, 12, 16, 8, 0, 0, tzinfo=dt.timezone.utc) + dt.timedelta(
            hours=int(rng.integers(1, 180)), minutes=int(rng.integers(0, 60))
        )
        wk_p = min(4, (ts_p.day - 1) // 7 + 1)
        rows.append(
            {
                "account_eval_id": pid,
                "qa_status": "PENDING_QA",
                "revision_utc": ts_p.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "scoring_batch": f"B{ts_p.strftime('%Y%m')}-W{wk_p}",
                "telemetry_score_y": "",
                "feats": X_unlab[pend_src[k]].astype(np.float64),
            }
        )

    order = rng.permutation(len(rows))
    lab_path = os.path.join(out_dir, "labeled_benchmark_2026.csv")
    with open(lab_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["account_eval_id", "qa_status", "revision_utc", "scoring_batch", "telemetry_score_y"] + feat_cols)
        for idx in order:
            r = rows[idx]
            w.writerow(
                [r["account_eval_id"], r["qa_status"], r["revision_utc"], r["scoring_batch"], r["telemetry_score_y"]]
                + [f"{float(v):.4f}" for v in r["feats"]]
            )

    # 2. production_feature_stream_2026.csv: 12,000 rows x 462 cols (3 decimals for exact recovery & compact zip)
    stream_ids = _irregular_ids("PS-", core.N1_UNLAB, 410000, 2, 14, rng)
    # Realistic unequal monthly counts summing to 12,000
    month_weights = np.array([0.074, 0.071, 0.082, 0.079, 0.085, 0.088, 0.081, 0.077, 0.089, 0.092, 0.094, 0.088])
    month_weights /= month_weights.sum()
    months = [f"2026-{m:02d}" for m in range(1, 13)]
    cap_months = rng.choice(months, size=core.N1_UNLAB, p=month_weights)

    df_unlab = pd.DataFrame(np.round(X_unlab.astype(np.float64), 3), columns=feat_cols)
    df_unlab.insert(0, "capture_month", cap_months)
    df_unlab.insert(0, "stream_id", stream_ids)
    unlab_path = os.path.join(out_dir, "production_feature_stream_2026.csv")
    df_unlab.to_csv(unlab_path, index=False, float_format="%.3f", lineterminator="\n")


def _write_step2_file(out_dir):
    Y2, _ = core.simulate_step2()
    rng = np.random.default_rng(41721)
    quarters = ["2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"]
    # Initial quarter-close posting windows (all after quarter end; Q4 closes on Dec 31 as-of date)
    q_prelim = {
        "2025Q4": dt.datetime(2026, 1, 3, 8, 15, 0, tzinfo=dt.timezone.utc),
        "2026Q1": dt.datetime(2026, 4, 2, 8, 15, 0, tzinfo=dt.timezone.utc),
        "2026Q2": dt.datetime(2026, 7, 2, 8, 15, 0, tzinfo=dt.timezone.utc),
        "2026Q3": dt.datetime(2026, 10, 2, 8, 15, 0, tzinfo=dt.timezone.utc),
        "2026Q4": dt.datetime(2026, 12, 31, 0, 45, 0, tzinfo=dt.timezone.utc),
    }
    segs = ["Enterprise", "Institutional", "MidMarket", "Regional"]
    seg_probs = [0.29, 0.24, 0.31, 0.16]

    n_prod = core.N2
    n_trial = 250
    all_ids = _irregular_ids("ACT-", n_prod + n_trial, 302100, 3, 21, rng)
    prod_ids = all_ids[:n_prod]
    trial_ids = all_ids[n_prod:]
    prod_segs = rng.choice(segs, size=n_prod, p=seg_probs)
    trial_segs = rng.choice(segs, size=n_trial, p=seg_probs)

    records = []
    # Select 420 production account-quarters that have a superseded preliminary posting (posting_seq=1 vs 2)
    restated_pairs = set()
    cand_acc = rng.choice(n_prod, size=420, replace=False)
    cand_q = rng.integers(0, 5, size=420)
    for ai, qi in zip(cand_acc, cand_q):
        restated_pairs.add((int(ai), int(qi)))

    for i in range(n_prod):
        aid = prod_ids[i]
        seg = prod_segs[i]
        for qi, qtr in enumerate(quarters):
            val = int(round(Y2[i, qi]))
            if qtr == "2026Q4":
                base_t = q_prelim[qtr] + dt.timedelta(minutes=int(rng.integers(15, 190)))
            else:
                base_t = q_prelim[qtr] + dt.timedelta(days=int(rng.integers(0, 3)), minutes=int(rng.integers(10, 720)))
            if (i, qi) in restated_pairs:
                # Preliminary posting (posting_seq=1) strictly after quarter end
                prelim_val = max(0, val + int(rng.choice([-3, -2, -1, 1, 2, 4])))
                records.append((aid, qtr, seg, "PRODUCTION", 1, base_t.strftime("%Y-%m-%dT%H:%M:%SZ"), prelim_val))
                # Later restated posting (posting_seq=2)
                if qtr == "2026Q4":
                    fin_t = base_t + dt.timedelta(minutes=int(rng.integers(140, 230)))
                    fin_t = min(fin_t, dt.datetime(2026, 12, 31, 7, 55, 0, tzinfo=dt.timezone.utc))
                else:
                    fin_t = base_t + dt.timedelta(days=int(rng.integers(5, 13)), minutes=int(rng.integers(15, 420)))
                records.append((aid, qtr, seg, "PRODUCTION", 2, fin_t.strftime("%Y-%m-%dT%H:%M:%SZ"), val))
            else:
                records.append((aid, qtr, seg, "PRODUCTION", 1, base_t.strftime("%Y-%m-%dT%H:%M:%SZ"), val))

    # 250 PRE_LAUNCH_TRIAL non-production accounts x 5 quarters = 1,250 rows
    for k in range(n_trial):
        aid = trial_ids[k]
        seg = trial_segs[k]
        base_rate = float(rng.uniform(0.6, 5.5))
        for qi, qtr in enumerate(quarters):
            if qtr == "2026Q4":
                t_post = q_prelim[qtr] + dt.timedelta(minutes=int(rng.integers(25, 210)))
            else:
                t_post = q_prelim[qtr] + dt.timedelta(days=int(rng.integers(0, 3)), minutes=int(rng.integers(30, 900)))
            val = int(rng.poisson(base_rate * (1.0 + 0.15 * qi)))
            records.append((aid, qtr, seg, "PRE_LAUNCH_TRIAL", 1, t_post.strftime("%Y-%m-%dT%H:%M:%SZ"), val))

    # Shuffle rows deterministically
    perm = rng.permutation(len(records))
    panel_path = os.path.join(out_dir, "account_activity_panel_2026.csv")
    with open(panel_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["account_id", "fiscal_quarter", "account_segment", "account_status", "posting_seq", "posted_utc", "activity_events"])
        for idx in perm:
            w.writerow(records[idx])


def _write_step3_files(out_dir):
    A3, P3, tr3, D3_new, _ = core.simulate_step3()
    rng = np.random.default_rng(41731)

    core_ids = _irregular_ids("RBA-", core.N3_CORE, 10400, 2, 11, rng)
    new_ids = _irregular_ids("N27-", len(tr3), 2100, 2, 13, rng)

    # 1. core_interaction_graph_2026.tsv
    eu, ev = A3.nonzero()
    mask = eu < ev
    eu, ev = eu[mask], ev[mask]
    n_active = len(eu)
    n_decomm = 186
    n_revdup = 42

    edge_ids = _irregular_ids("EG-", n_active + n_decomm + n_revdup, 510000, 3, 19, rng)
    edge_rows = []
    eid_pos = 0
    for idx in range(n_active):
        u_id = core_ids[int(eu[idx])]
        v_id = core_ids[int(ev[idx])]
        # ~4% mixed-case partner IDs (case-insensitive per PEP-2027 §2.3)
        if rng.random() < 0.04:
            u_id = u_id.lower()
        elif rng.random() < 0.04:
            v_id = v_id.lower()
        obs_d = dt.date(2024, 1, 10) + dt.timedelta(days=int(rng.integers(0, 790)))
        ver_d = dt.date(2026, 7, 1) + dt.timedelta(days=int(rng.integers(0, 180)))
        edge_rows.append((edge_ids[eid_pos], u_id, v_id, "ACTIVE", obs_d.isoformat(), ver_d.isoformat()))
        eid_pos += 1

    # Add 42 reversed-orientation duplicate active edges (same undirected link logged both ways)
    dup_pick = rng.choice(n_active, size=n_revdup, replace=False)
    for idx in dup_pick:
        u_id = core_ids[int(ev[idx])]
        v_id = core_ids[int(eu[idx])]
        obs_d = dt.date(2024, 3, 1) + dt.timedelta(days=int(rng.integers(0, 720)))
        ver_d = dt.date(2026, 8, 1) + dt.timedelta(days=int(rng.integers(0, 145)))
        edge_rows.append((edge_ids[eid_pos], u_id, v_id, "ACTIVE", obs_d.isoformat(), ver_d.isoformat()))
        eid_pos += 1

    # Add 186 DECOMMISSIONED non-edges (historical links retired before Q4 2026)
    active_set = set(zip(eu.tolist(), ev.tolist()))
    added_dec = 0
    while added_dec < n_decomm:
        a = int(rng.integers(0, core.N3_CORE))
        b = int(rng.integers(0, core.N3_CORE))
        if a == b:
            continue
        lo, hi = (a, b) if a < b else (b, a)
        if (lo, hi) in active_set:
            continue
        active_set.add((lo, hi))
        obs_d = dt.date(2023, 2, 1) + dt.timedelta(days=int(rng.integers(0, 620)))
        ver_d = dt.date(2025, 6, 1) + dt.timedelta(days=int(rng.integers(0, 360)))
        edge_rows.append((edge_ids[eid_pos], core_ids[lo], core_ids[hi], "DECOMMISSIONED", obs_d.isoformat(), ver_d.isoformat()))
        eid_pos += 1
        added_dec += 1

    perm_e = rng.permutation(len(edge_rows))
    tsv_path = os.path.join(out_dir, "core_interaction_graph_2026.tsv")
    with open(tsv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["edge_id", "source_partner_id", "target_partner_id", "link_status", "first_observed_date", "last_verified_date"])
        for idx in perm_e:
            w.writerow(edge_rows[idx])

    # 2. partner_onboarding_2026.sqlite (fresh deterministic file)
    db_path = os.path.join(out_dir, "partner_onboarding_2026.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE partner_directory_2026 ("
        "partner_id TEXT PRIMARY KEY, region_code TEXT NOT NULL, onboard_year INTEGER NOT NULL, tier_band TEXT NOT NULL)"
    )
    cur.execute(
        "CREATE TABLE tranche_capacity_2027 ("
        "new_partner_id TEXT PRIMARY KEY, tranche_code TEXT NOT NULL, target_degree_2027 REAL NOT NULL, onboarding_wave TEXT NOT NULL)"
    )
    cur.execute(
        "CREATE TABLE onboarding_probes ("
        "probe_id TEXT PRIMARY KEY, new_partner_id TEXT NOT NULL, core_partner_id TEXT NOT NULL, "
        "probe_date TEXT NOT NULL, probe_status TEXT NOT NULL)"
    )

    regions = ["CH-BS", "CH-ZH", "CH-GE", "DE-BW", "FR-GE", "AT-VBG"]
    reg_p = [0.24, 0.27, 0.14, 0.16, 0.11, 0.08]
    tiers = ["Tier-A", "Tier-B", "Tier-C"]
    tier_p = [0.22, 0.47, 0.31]
    dir_rows = []
    for i, cid in enumerate(core_ids):
        dir_rows.append((cid, str(rng.choice(regions, p=reg_p)), int(rng.choice([2022, 2023, 2024, 2025], p=[0.21, 0.28, 0.31, 0.20])), str(rng.choice(tiers, p=tier_p))))
    dir_rows.sort(key=lambda r: r[0])
    cur.executemany("INSERT INTO partner_directory_2026 VALUES (?, ?, ?, ?)", dir_rows)

    cap_rows = []
    for u, nid in enumerate(new_ids):
        tcode = "TRANCHE_1" if int(tr3[u]) == 1 else "TRANCHE_2"
        wave = "2027-Q1" if u % 3 != 0 else "2027-Q2"
        cap_rows.append((nid, tcode, round(float(D3_new[u]), 4), wave))
    cap_rows.sort(key=lambda r: r[0])
    cur.executemany("INSERT INTO tranche_capacity_2027 VALUES (?, ?, ?, ?)", cap_rows)

    pu, pv = P3.nonzero()
    n_probes = len(pu)
    n_timeout = 94
    probe_ids = _irregular_ids("PR-", n_probes + n_timeout, 810000, 3, 17, rng)
    probe_rows = []
    p_pos = 0
    for idx in range(n_probes):
        pd_date = dt.date(2026, 10, 5) + dt.timedelta(days=int(rng.integers(0, 85)))
        probe_rows.append((probe_ids[p_pos], new_ids[int(pu[idx])], core_ids[int(pv[idx])], pd_date.isoformat(), "VERIFIED"))
        p_pos += 1
    existing_probes = set(zip(pu.tolist(), pv.tolist()))
    added_to = 0
    while added_to < n_timeout:
        u = int(rng.integers(0, len(new_ids)))
        v = int(rng.integers(0, core.N3_CORE))
        if (u, v) in existing_probes:
            continue
        existing_probes.add((u, v))
        pd_date = dt.date(2026, 10, 5) + dt.timedelta(days=int(rng.integers(0, 85)))
        probe_rows.append((probe_ids[p_pos], new_ids[u], core_ids[v], pd_date.isoformat(), "TIMEOUT"))
        p_pos += 1
        added_to += 1
    probe_rows.sort(key=lambda r: r[0])
    cur.executemany("INSERT INTO onboarding_probes VALUES (?, ?, ?, ?, ?)", probe_rows)
    conn.commit()
    conn.close()


def _style_sheet(ws, col_widths, freeze="A2"):
    ws.freeze_panes = freeze
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(style="thin", color="D9E2EC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for r_idx, row in enumerate(ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=ws.max_column), start=1):
        for cell in row:
            cell.border = border
            if r_idx == 1:
                cell.fill = hdr_fill
                cell.font = hdr_font
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            else:
                cell.font = body_font
                cell.alignment = Alignment(vertical="center")
    for col_idx, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = w


def _write_blueprints_xlsx(out_dir):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ratified_Nov2026"
    ws.append([
        "Blueprint_Code",
        "Blueprint_Name",
        "CapEx_CHF_M",
        "Gate_Scale_Tier",
        "Gate_Scale_Rule",
        "Gate_Load_Tier",
        "Gate_Load_Rule",
        "Gate_Fabric_Tier",
        "Gate_Fabric_Rule",
        "Priority_Rule",
        "Effective_Date",
    ])
    ratified_rows = [
        ("BP-1", "Atlas-Spine", 8.4, "AUTHORIZED", "[0.55, 0.90)", "Elastic-Cluster", "[30.0, 55.0)", "Cross-Tranche Spine", "[2.50, 8.50)", "Standard gate match", "2027-01-01"),
        ("BP-2", "Atlas-Shard", 7.6, "AUTHORIZED", "[0.55, 0.90)", "Elastic-Cluster", "[30.0, 55.0)", "Intra-Tranche Shards", "< 2.50", "Standard gate match", "2027-01-01"),
        ("BP-3", "Base-Spine", 6.8, "AUTHORIZED", "[0.55, 0.90)", "Base-Cluster", "< 30.0", "Any Non-Hold Fabric", "< 8.50", "Standard gate match", "2027-01-01"),
        ("BP-4", "Surge-Spine", 10.6, "AUTHORIZED", "[0.55, 0.90)", "Surge-Cluster", ">= 55.0", "Any Non-Hold Fabric", "< 8.50", "Standard gate match", "2027-01-01"),
        ("BP-5", "Lean-Elastic-Spine", 5.9, "DEFERRED", "< 0.55", "Elastic-Cluster", "[30.0, 55.0)", "Any Non-Hold Fabric", "< 8.50", "Standard gate match", "2027-01-01"),
        ("BP-6", "Lean-Base-Shard", 4.6, "DEFERRED", "< 0.55", "Base-Cluster", "< 30.0", "Any Non-Hold Fabric", "< 8.50", "Standard gate match", "2027-01-01"),
        ("BP-7", "Lean-Surge-Shard", 7.8, "DEFERRED", "< 0.55", "Surge-Cluster", ">= 55.0", "Any Non-Hold Fabric", "< 8.50", "Standard gate match", "2027-01-01"),
        ("BP-8", "Quarantine-Audit-Hold", 3.2, "LEAKAGE_HOLD", ">= 0.90", "Any Load Tier", "Any", "Strict-Bipartite", ">= 8.50", "Overrides if Scale >= 0.90 OR Fabric >= 8.50", "2027-01-01"),
    ]
    for r in ratified_rows:
        ws.append(list(r))
    for r_idx in range(2, ws.max_row + 1):
        ws.cell(row=r_idx, column=3).number_format = "0.0"
    _style_sheet(ws, [16, 23, 14, 17, 16, 17, 16, 22, 16, 38, 15])

    ws2 = wb.create_sheet("Draft_Jul2026")
    ws2.append([
        "Blueprint_Code",
        "Blueprint_Name",
        "Draft_CapEx_CHF_M",
        "Draft_Scale_Rule",
        "Draft_Load_Rule",
        "Draft_Fabric_Rule",
        "Schedule_Status",
    ])
    draft_rows = [
        ("BP-1", "Atlas-Spine", 9.1, "[0.45, 0.85)", "[25.0, 50.0)", "[2.00, 7.50)", "SUPERSEDED BY RATIFIED_NOV2026"),
        ("BP-2", "Atlas-Shard", 8.2, "[0.45, 0.85)", "[25.0, 50.0)", "< 2.00", "SUPERSEDED BY RATIFIED_NOV2026"),
        ("BP-3", "Base-Spine", 7.3, "[0.45, 0.85)", "< 25.0", "< 7.50", "SUPERSEDED BY RATIFIED_NOV2026"),
        ("BP-4", "Surge-Spine", 11.4, "[0.45, 0.85)", ">= 50.0", "< 7.50", "SUPERSEDED BY RATIFIED_NOV2026"),
        ("BP-5", "Lean-Elastic-Spine", 6.4, "< 0.45", "[25.0, 50.0)", "< 7.50", "SUPERSEDED BY RATIFIED_NOV2026"),
        ("BP-6", "Lean-Base-Shard", 5.1, "< 0.45", "< 25.0", "< 7.50", "SUPERSEDED BY RATIFIED_NOV2026"),
        ("BP-7", "Lean-Surge-Shard", 8.5, "< 0.45", ">= 50.0", "< 7.50", "SUPERSEDED BY RATIFIED_NOV2026"),
        ("BP-8", "Quarantine-Audit-Hold", 3.6, ">= 0.85", "Any", ">= 7.50", "SUPERSEDED BY RATIFIED_NOV2026"),
    ]
    for r in draft_rows:
        ws2.append(list(r))
    for r_idx in range(2, ws2.max_row + 1):
        ws2.cell(row=r_idx, column=3).number_format = "0.0"
    _style_sheet(ws2, [16, 23, 18, 18, 18, 18, 34])

    path = os.path.join(out_dir, "deployment_blueprints_2027.xlsx")
    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Alexa Widmer",
        last_by="Priscilla Stadelmann",
        created="2026-07-14T10:08:00Z",
        modified="2026-11-25T14:19:00Z",
        excel=True,
        company=ORG_NAME,
    )


def _write_distractors(out_dir):
    rng = np.random.default_rng(41741)

    # 1. api_gateway_latency_2026.csv (16 European/Swiss edge PoPs x 12 months = 192 rows)
    pops = [
        ("BSL-01", "Basel"), ("ZRH-01", "Zurich"), ("ZRH-02", "Zurich"), ("GVA-01", "Geneva"),
        ("BRN-01", "Bern"), ("LUG-01", "Lugano"), ("FRA-01", "Frankfurt"), ("MUC-01", "Munich"),
        ("STR-01", "Stuttgart"), ("MIL-01", "Milan"), ("LYS-01", "Lyon"), ("PAR-01", "Paris"),
        ("VIE-01", "Vienna"), ("AMS-01", "Amsterdam"), ("LUX-01", "Luxembourg"), ("BRU-01", "Brussels"),
    ]
    lat_path = os.path.join(out_dir, "api_gateway_latency_2026.csv")
    with open(lat_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["pop_code", "city", "calendar_month", "requests_millions", "p50_ms", "p95_ms", "p99_ms", "timeout_rate_bps"])
        for pop_code, city in pops:
            base_p50 = float(rng.uniform(7.2, 18.4))
            base_vol = float(rng.uniform(14.0, 92.0))
            for m in range(1, 13):
                season = 1.0 + 0.08 * np.sin(2 * np.pi * m / 12.0)
                vol = base_vol * season * float(rng.uniform(0.92, 1.09))
                p50 = base_p50 * float(rng.uniform(0.94, 1.08))
                p95 = p50 * float(rng.uniform(2.15, 2.75))
                p99 = p95 * float(rng.uniform(1.45, 1.85))
                to_bps = float(rng.uniform(0.35, 3.90))
                w.writerow([pop_code, city, f"2026-{m:02d}", f"{vol:.2f}", f"{p50:.2f}", f"{p95:.2f}", f"{p99:.2f}", f"{to_bps:.2f}"])

    # 2. vendor_license_schedule_2026.xlsx (22 third-party software & tooling licenses)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "License_Register_2026"
    ws.append(["Contract_ID", "Vendor_Name", "Product_Module", "Billing_Metric", "Licensed_Units", "Annual_Fee_CHF", "Renewal_Date", "Contract_Owner"])
    vendors = [
        ("LIC-2041", "Helvetia Cloud AG", "Kubernetes Control Plane", "Cluster-Nodes", 64, 184200, "2027-03-31", "Harry Stauffer"),
        ("LIC-2048", "PostgresPro Europe", "Enterprise HA Cluster", "vCPU-Cores", 128, 142500, "2027-06-30", "Pius Bader"),
        ("LIC-2053", "Datadog EMEA Sarl", "APM & Infrastructure Logs", "Host-Seats", 210, 118800, "2027-02-28", "Harry Stauffer"),
        ("LIC-2059", "HashiCorp Switzerland", "Vault Enterprise HSM", "Namespaces", 18, 96400, "2027-04-30", "Pius Bader"),
        ("LIC-2064", "Snowflake Computing Zurich", "Analytical Archive Warehouse", "Compute-Credits", 42000, 214900, "2027-05-31", "Alexa Widmer"),
        ("LIC-2071", "Confluent GmbH", "Managed Event Streaming", "Broker-Partitions", 96, 163000, "2027-08-31", "Harry Stauffer"),
        ("LIC-2077", "Red Hat Switzerland", "RHEL Server Datacenter", "Socket-Pairs", 36, 78600, "2027-01-31", "Pius Bader"),
        ("LIC-2082", "Cloudflare Switzerland", "WAF & Zero-Trust Edge", "Edge-Zones", 16, 64200, "2027-07-31", "Harry Stauffer"),
        ("LIC-2089", "GitLab B.V.", "Ultimate CI/CD Platform", "Developer-Seats", 85, 91800, "2027-09-30", "Tessa Zollinger"),
        ("LIC-2094", "PagerDuty EMEA", "Incident Escalation Suite", "Responder-Seats", 48, 34560, "2027-04-15", "Harry Stauffer"),
        ("LIC-2103", "Okta Switzerland GmbH", "Workforce SSO & MFA", "User-Seats", 240, 41280, "2027-10-31", "Pius Bader"),
        ("LIC-2109", "JetBrains s.r.o.", "All Products IDE Pack", "Developer-Seats", 72, 23400, "2027-03-15", "Tessa Zollinger"),
        ("LIC-2115", "Atlassian Pty Ltd", "Jira & Confluence Cloud", "User-Seats", 220, 48900, "2027-11-30", "Silvia Ritter"),
        ("LIC-2122", "Grafana Labs EMEA", "Enterprise Metrics Cloud", "Active-Series-k", 350, 57400, "2027-05-15", "Harry Stauffer"),
        ("LIC-2128", "Snyk Ltd", "Container & Dependency Scan", "Developer-Seats", 80, 52800, "2027-06-15", "Pius Bader"),
        ("LIC-2135", "ClickHouse Inc", "Real-Time Telemetry OLAP", "Storage-TB", 48, 129600, "2027-09-15", "Harry Stauffer"),
        ("LIC-2141", "Tailscale Inc", "Private Mesh Overlay", "Device-Nodes", 310, 22320, "2027-02-15", "Pius Bader"),
        ("LIC-2149", "Temporal Technologies", "Workflow Orchestration", "Action-Millions", 45, 71500, "2027-08-15", "Alexa Widmer"),
        ("LIC-2156", "Fivetran Inc", "Managed Connector Sync", "MAR-Millions", 18, 63900, "2027-07-15", "Alexa Widmer"),
        ("LIC-2163", "LaunchDarkly EMEA", "Feature Flag Governance", "Seat-Bundle", 40, 31200, "2027-10-15", "Tessa Zollinger"),
        ("LIC-2170", "Linear Orbit Inc", "Engineering Issue Tracking", "User-Seats", 95, 17100, "2027-12-15", "Silvia Ritter"),
        ("LIC-2178", "SentinelOne DACH", "Endpoint Telemetry Agent", "Endpoints", 260, 46800, "2027-11-15", "Pius Bader"),
    ]
    for row in vendors:
        ws.append(list(row))
    for r_idx in range(2, ws.max_row + 1):
        ws.cell(row=r_idx, column=5).number_format = "#,##0"
        ws.cell(row=r_idx, column=6).number_format = "#,##0"
    _style_sheet(ws, [14, 27, 28, 18, 16, 16, 15, 18])

    lic_path = os.path.join(out_dir, "vendor_license_schedule_2026.xlsx")
    wb.save(lic_path)
    postprocess.normalize_ooxml(
        lic_path,
        creator="Pius Bader",
        last_by="Pius Bader",
        created="2026-01-22T08:45:00Z",
        modified="2026-12-11T17:04:00Z",
        excel=True,
        company=ORG_NAME,
    )


def _write_text_logs(out_dir):
    # 1. kronos7_changelog_2026.txt (authentic 2026 engineering changelog, verified 2026 weekdays)
    release_txt = """RHEINBOGEN ANALYTICS AG - KRONOS-7 PLATFORM CHANGELOG (2026)
Maintained by Platform Engineering (Basel)

Release v7.1.0 - 2026-01-19 (Monday) - Harry Stauffer
- Rotated TLS 1.3 leaf certificates across Zurich and Basel ingress gateways.
- Enabled automated Kafka topic compaction on non-archival audit topics.
- Updated benchmark export pipeline so QA refreshes append a new row with a later
  revision timestamp for the same evaluated account rather than mutating earlier
  extracts in place. Unverified holdout accounts carry PENDING_QA status with an
  empty target score until sign-off completes.

Release v7.1.4 - 2026-03-16 (Monday) - Pius Bader
- Upgraded edge telemetry collector daemon from v3.8 to v3.9; zero schema changes
  across all 460 production telemetry indicators.
- Reduced Grafana alert evaluation jitter on regional PoP latency dashboards.

Release v7.2.0 - 2026-05-11 (Monday) - Harry Stauffer
- Migrated quarterly account activity ledger to versioned posting sequences and
  backfilled historical Q4 2025 and Q1 2026 ledger partitions so late billing
  adjustments appear as incremented sequence rows rather than overwriting prior runs.
- Isolated onboarding dry-run accounts under PRE_LAUNCH_TRIAL status so trial
  traffic remains separated from settled PRODUCTION accounts.

Release v7.2.6 - 2026-07-20 (Monday) - Pius Bader
- Deployed memory-pool tuning on Basel inference nodes during scheduled Sunday
  maintenance window; memory headroom improved by 14%.
- Added automated archiving for retired partner interconnects: decommissioned links
  remain in historical graph dumps marked DECOMMISSIONED.

Release v7.3.1 - 2026-09-21 (Monday) - Harry Stauffer
- Standardized partner lookup services to normalize partner identifiers case-insensitively
  (uppercase canonical RBA-XXXXX format) after legacy edge collectors emitted mixed-case
  prefixes on some active edges.
- Added automated health-check probes for incoming 2027 partner onboarding sessions;
  probes that do not complete connection setup are logged as TIMEOUT while completed
  links carry VERIFIED status.

Release v7.4.0 - 2026-11-16 (Monday) - Pius Bader
- Completed Swiss winter holiday change-freeze readiness audit across all Basel clusters.
- Verified end-to-end backup checksums for the Q4 2026 quarterly close window.

Release v7.4.2 - 2026-12-21 (Monday) - Harry Stauffer
- Enabled automated year-end snapshot scheduling to cut read-only closing archives of
  KRONOS-7 telemetry, quarterly activity, core interaction graph, and 2027 partner
  onboarding probes through the December 31 as-of close.
"""
    with open(os.path.join(out_dir, "kronos7_changelog_2026.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(release_txt)

    # 2. allocation_correspondence_dec2026.txt (verified 2026 weekdays: Tue Dec 8, Thu Dec 10, Mon Dec 14)
    corr_txt = """From: Silvia Ritter <s.ritter@rheinbogen-analytics.ch>
To: Priscilla Stadelmann <p.stadelmann@rheinbogen-analytics.ch>
Date: Tue, 08 Dec 2026 09:42:18 +0100
Subject: 2027 KRONOS-7 blueprint schedule, procurement window, and 2025 review scope

Priscilla,

Three items ahead of the January 5 Basel committee sign-off meeting:
1. Finance circulated the July draft blueprint workbook earlier this year, and both
   Draft_Jul2026 and Ratified_Nov2026 tabs remain in deployment_blueprints_2027.xlsx.
   Confirming Ratified_Nov2026 is the sole binding schedule under PEP-2027?
2. Tessa's February 2026 review of 2025 capacity utilization is still in the shared
   folder. Confirming none of its historical ratios enter the 2027 authorization gates?
3. Harry asked whether our optical switch supplier needs a soft reservation ahead of
   the January 1 effective date or if procurement waits for the signed authorization.

Best,
Silvia

------------------------------------------------------------------------

From: Priscilla Stadelmann <p.stadelmann@rheinbogen-analytics.ch>
To: Silvia Ritter <s.ritter@rheinbogen-analytics.ch>
Date: Thu, 10 Dec 2026 14:17:05 +0100
Subject: Re: 2027 KRONOS-7 blueprint schedule, procurement window, and 2025 review scope

Silvia,

Confirmed on all three points:
1. Ratified_Nov2026 was approved by the executive committee on November 24 and fully
   supersedes Draft_Jul2026. Do not use the July draft thresholds or CapEx figures in
   any 2027 determination; Draft_Jul2026 stays in the workbook strictly as an audit
   trail of the earlier proposal.
2. Tessa's 2025 capacity review is historical background only and carries no binding
   weight for 2027 sizing. All three PEP-2027 technical gates must be determined solely
   from the settled 2026 archives closing December 31, 2026, for the January 1, 2027
   effective deployment date.
3. Procurement holds all binding POs until the committee signs off on the selected
   blueprint at the January 5 session; the supplier's six-week lead time fits Q1
   rack installation once approved.

Regards,
Priscilla

------------------------------------------------------------------------

From: Silvia Ritter <s.ritter@rheinbogen-analytics.ch>
To: Priscilla Stadelmann <p.stadelmann@rheinbogen-analytics.ch>
Date: Mon, 14 Dec 2026 16:28:00 +0100
Subject: Re: 2027 KRONOS-7 blueprint schedule, procurement window, and 2025 review scope

Understood, thanks Priscilla. I have updated Harry on the procurement hold and will
keep Ratified_Nov2026 as the sole governing schedule for the December 31 close package.

Silvia
"""
    with open(os.path.join(out_dir, "allocation_correspondence_dec2026.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(corr_txt)


def build_pack(out_dir=TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    _write_step1_files(out_dir)
    _write_step2_file(out_dir)
    _write_step3_files(out_dir)
    _write_blueprints_xlsx(out_dir)
    _write_distractors(out_dir)
    _write_text_logs(out_dir)
    print(f"pack.py: wrote 10 files under {out_dir}")


if __name__ == "__main__":
    build_pack()
