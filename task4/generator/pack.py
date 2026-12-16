#!/usr/bin/env python3
"""
pack.py -- Generates all empirical data files for task4 (Architecture 18:
Yarra Predictive Systems Pty Ltd, MERIDIAN-9 / SAP-2027) directly from
core.py's exact process simulators with authentic operational Layer-1 mess.
"""
import csv
import datetime as dt
import json
import os
import sqlite3
from pathlib import Path

import numpy as np

import core

SEED = core.SEED
AS_OF = "2026-12-31"

HUBS = [
    ("MEL-01", "Melbourne", "VIC", "Primary", 2019, 128.0, 0.37),
    ("SYD-02", "Sydney", "NSW", "Primary", 2019, 122.0, 0.29),
    ("BNE-03", "Brisbane", "QLD", "Regional", 2021, 116.0, 0.20),
    ("PER-04", "Perth", "WA", "Regional", 2022, 112.0, 0.14),
]
HUB_CODES = [h[0] for h in HUBS]
HUB_STANDBY = {h[0]: h[5] for h in HUBS}
HUB_PROBS = np.array([h[6] for h in HUBS], dtype=float)
HUB_PROBS /= HUB_PROBS.sum()

PACK_TIMESTAMPS = {
    "meridian8_2025_postmortem.pdf": dt.datetime(2026, 2, 19, 4, 18, 22, tzinfo=dt.timezone.utc),
    "model_calibration_registry_2026.json": dt.datetime(2026, 10, 22, 6, 41, 15, tzinfo=dt.timezone.utc),
    "compute_vendor_tariffs_2026.xlsx": dt.datetime(2026, 11, 5, 3, 27, 40, tzinfo=dt.timezone.utc),
    "deployment_tracks_2027.xlsx": dt.datetime(2026, 11, 18, 5, 14, 33, tzinfo=dt.timezone.utc),
    "SAP-2027_statistical_assurance_policy.pdf": dt.datetime(2026, 11, 20, 1, 49, 12, tzinfo=dt.timezone.utc),
    "governance_correspondence_nov2026.txt": dt.datetime(2026, 11, 20, 5, 8, 51, tzinfo=dt.timezone.utc),
    "meridian9_changelog_2026.txt": dt.datetime(2026, 12, 9, 2, 33, 19, tzinfo=dt.timezone.utc),
    "scheduled_2027_stress_batches.csv": dt.datetime(2026, 12, 15, 4, 52, 7, tzinfo=dt.timezone.utc),
    "support_ticket_queue_2026.csv": dt.datetime(2026, 12, 31, 8, 11, 44, tzinfo=dt.timezone.utc),
    "pipeline_registry_2026.tsv": dt.datetime(2026, 12, 31, 8, 34, 18, tzinfo=dt.timezone.utc),
    "pipeline_cycle_profiles_2026.csv": dt.datetime(2026, 12, 31, 8, 56, 35, tzinfo=dt.timezone.utc),
    "shadow_triple_scores_2026.csv": dt.datetime(2026, 12, 31, 9, 19, 50, tzinfo=dt.timezone.utc),
    "batch_transaction_features_2026.csv": dt.datetime(2026, 12, 31, 10, 15, 9, tzinfo=dt.timezone.utc),
    "batch_settlement_audits_2026.sqlite": dt.datetime(2026, 12, 31, 10, 42, 27, tzinfo=dt.timezone.utc),
}


def _nonseq_ids(rng, prefix, count, lo=10400, hi=98700):
    vals = rng.choice(np.arange(lo, hi), size=count, replace=False)
    return [f"{prefix}-{int(v):05d}" for v in vals]


def _engine_build_for_date(d):
    if d < dt.date(2026, 2, 18):
        return "9.1.2"
    if d < dt.date(2026, 4, 1):
        return "9.1.4"
    if d < dt.date(2026, 7, 15):
        return "9.2.0"
    if d < dt.date(2026, 10, 12):
        return "9.2.3"
    if d < dt.date(2026, 12, 9):
        return "9.3.1"
    return "9.3.4"


AU_PUBLIC_HOLIDAYS_2026 = {
    dt.date(2026, 1, 1),   # New Year's Day
    dt.date(2026, 1, 26),  # Australia Day
    dt.date(2026, 4, 3),   # Good Friday
    dt.date(2026, 4, 6),   # Easter Monday
    dt.date(2026, 4, 25),  # Anzac Day
    dt.date(2026, 12, 25), # Christmas Day
    dt.date(2026, 12, 26), # Boxing Day
    dt.date(2026, 12, 28), # Boxing Day observed (national substitute holiday)
}


def _seasonal_dates(rng, count, start_date, end_date):
    span = (end_date - start_date).days + 1
    days = np.arange(span)
    # Mildly seasonal trading volume across 2026 (avoiding uniform identical monthly counts)
    w = 1.0 + 0.14 * np.sin(2.0 * np.pi * days / 365.0 - 0.7) + 0.08 * np.cos(4.0 * np.pi * days / 365.0)
    # Lower weekend probability and exclude major Australian public holidays from standard settlement runs
    for i in range(span):
        cur_d = start_date + dt.timedelta(days=int(i))
        if cur_d in AU_PUBLIC_HOLIDAYS_2026:
            w[i] = 0.0
        elif cur_d.weekday() >= 5:
            w[i] *= 0.22
    w /= w.sum()
    chosen = rng.choice(days, size=count, p=w)
    return [start_date + dt.timedelta(days=int(x)) for x in chosen]


def write_step1_files(out_dir, w1, rng):
    """Write pipeline_registry_2026.tsv and pipeline_cycle_profiles_2026.csv."""
    Y_obs = w1["Y_obs"]
    t_grid = w1["t_grid"]
    N1, T1 = Y_obs.shape

    n_aborted = 52
    n_retried = 38
    all_run_ids = _nonseq_ids(rng, "MR9-26", N1 + n_aborted, lo=11200, hi=96800)
    completed_ids = all_run_ids[:N1]
    aborted_ids = all_run_ids[N1:]

    dates_comp = _seasonal_dates(rng, N1, dt.date(2026, 1, 2), dt.date(2026, 12, 31))
    dates_abrt = _seasonal_dates(rng, n_aborted, dt.date(2026, 1, 6), dt.date(2026, 12, 30))
    hubs_comp = rng.choice(HUB_CODES, size=N1, p=HUB_PROBS)
    hubs_abrt = rng.choice(HUB_CODES, size=n_aborted, p=HUB_PROBS)

    retried_idx = set(int(x) for x in rng.choice(N1, size=n_retried, replace=False))

    reg_rows = []
    prof_rows = []

    for i in range(N1):
        rid = completed_ids[i]
        d = dates_comp[i]
        hub = str(hubs_comp[i])
        sb = HUB_STANDBY[hub]
        bld = _engine_build_for_date(d)
        if i in retried_idx:
            # Superseded revision 1: degraded/noisy telemetry before retry revision 2 (morning AEST/AEDT = 00:xxZ)
            reg_rows.append((rid, d.isoformat(), hub, 1, "SUPERSEDED", f"{sb:.1f}", bld))
            corrupted = np.maximum(35.0, sb + 0.55 * Y_obs[i] + rng.normal(0.0, 22.0, size=T1))
            ext1 = f"{d.isoformat()}T00:{int(rng.integers(10,55)):02d}:{int(rng.integers(0,60)):02d}Z"
            for t in range(T1):
                prof_rows.append((rid, 1, t, f"{t_grid[t]:.6f}", f"{corrupted[t]:.4f}", ext1))
            rev_final = 2
        else:
            rev_final = 1

        reg_rows.append((rid, d.isoformat(), hub, rev_final, "COMPLETED", f"{sb:.1f}", bld))
        # Australian business daytime (11:10-18:58 AEDT / 10:10-17:58 AEST = 01:xx-07:xx UTC, same local calendar date)
        ext_f = f"{d.isoformat()}T{int(rng.integers(1,8)):02d}:{int(rng.integers(10,58)):02d}:{int(rng.integers(0,60)):02d}Z"
        tot = sb + Y_obs[i]
        for t in range(T1):
            prof_rows.append((rid, rev_final, t, f"{t_grid[t]:.6f}", f"{tot[t]:.4f}", ext_f))

    for j in range(n_aborted):
        rid = aborted_ids[j]
        d = dates_abrt[j]
        hub = str(hubs_abrt[j])
        sb = HUB_STANDBY[hub]
        bld = _engine_build_for_date(d)
        stop_t = int(rng.integers(14, 46))
        reg_rows.append((rid, d.isoformat(), hub, 1, "ABORTED", f"{sb:.1f}", bld))
        ext_a = f"{d.isoformat()}T{int(rng.integers(0,7)):02d}:{int(rng.integers(10,58)):02d}:{int(rng.integers(0,60)):02d}Z"
        base_a = sb + 52.0 + rng.normal(0.0, 28.0, size=stop_t)
        spike_t = int(rng.integers(4, stop_t))
        base_a[spike_t] += float(rng.uniform(110.0, 260.0))
        base_a = np.maximum(40.0, base_a)
        for t in range(stop_t):
            prof_rows.append((rid, 1, t, f"{t_grid[t]:.6f}", f"{base_a[t]:.4f}", ext_a))

    # Chronological order (realistic operational extract, never alphabetical by ID)
    reg_rows.sort(key=lambda r: (r[1], r[0], r[3]))
    # Sort profiles by extract timestamp, run_id, revision, step_idx
    prof_rows.sort(key=lambda r: (r[5], r[0], r[1], r[2]))

    reg_path = Path(out_dir) / "pipeline_registry_2026.tsv"
    with reg_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["run_id", "run_date", "hub_code", "run_revision", "run_status", "standby_cu", "engine_build"])
        w.writerows(reg_rows)

    prof_path = Path(out_dir) / "pipeline_cycle_profiles_2026.csv"
    with prof_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["run_id", "run_revision", "step_idx", "cycle_frac", "total_cu", "telemetry_extract_utc"])
        w.writerows(prof_rows)

    return {
        "registry_rows": len(reg_rows),
        "profile_rows": len(prof_rows),
        "completed_runs": N1,
        "aborted_runs": n_aborted,
        "superseded_revisions": n_retried,
    }


def write_step2_files(out_dir, w2, rng):
    """Write shadow_triple_scores_2026.csv and model_calibration_registry_2026.json."""
    P_obs = w2["P_obs"]
    obs_mask = w2["obs_mask"]
    Y_sim = w2["Y_sim"]
    triples = w2["triples"]
    N2 = w2["N2"]

    eval_ids = _nonseq_ids(rng, "SHD-26", N2, lo=100400, hi=989900)
    dates = _seasonal_dates(rng, N2, dt.date(2026, 1, 2), dt.date(2026, 12, 31))
    hubs = rng.choice(HUB_CODES, size=N2, p=HUB_PROBS)

    cutover = dt.date(2026, 4, 1)
    q1_count = 0
    rows = []
    for i in range(N2):
        tr = triples[i % len(triples)]
        a, b, c = tr
        d = dates[i]
        ma, mb, mc = f"M0{a+1}", f"M0{b+1}", f"M0{c+1}"
        pa, pb, pc = float(P_obs[i, a]), float(P_obs[i, b]), float(P_obs[i, c])
        if d < cutover:
            # v9.1.x percentage scale (0 to 100) prior to 2026-04-01 v9.2.0 cutover
            sa, sb_, sc = f"{pa * 100.0:.4f}", f"{pb * 100.0:.4f}", f"{pc * 100.0:.4f}"
            q1_count += 1
        else:
            sa, sb_, sc = f"{pa:.6f}", f"{pb:.6f}", f"{pc:.6f}"
        tr_code = f"TR-{(i % len(triples)) + 1:02d}"
        rows.append((eval_ids[i], d.isoformat(), str(hubs[i]), tr_code, ma, mb, mc, sa, sb_, sc, int(Y_sim[i])))

    rows.sort(key=lambda r: (r[1], r[0]))
    shadow_path = Path(out_dir) / "shadow_triple_scores_2026.csv"
    with shadow_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "eval_id", "eval_date", "hub_code", "triple_code",
            "model_a", "model_b", "model_c",
            "score_a", "score_b", "score_c", "settled_anomaly_y",
        ])
        w.writerows(rows)

    # Model calibration registry (operational catalog -- non-monotonic recalibration dates, zero block signposting)
    model_specs = [
        ("M01", "Clearing-Ledger Gradient Scorer", "2026-09-29", "Joshua Nguyen"),
        ("M02", "Settlement-Velocity Tree Ensemble", "2026-08-19", "Joshua Nguyen"),
        ("M03", "Counterparty-Flow Risk Scorer", "2026-10-14", "Teresa Foster"),
        ("M04", "Intraday-Exposure Calibrated Classifier", "2026-09-03", "Teresa Foster"),
        ("M05", "Clearing-Window Hazard Model", "2026-10-05", "Joshua Nguyen"),
        ("M06", "Batch-Imbalance Signal Scorer", "2026-08-27", "Teresa Foster"),
        ("M07", "Cross-Border Routing Pattern Scorer", "2026-09-17", "Edgar Clark"),
        ("M08", "Liquidity-Buffer Stress Scorer", "2026-10-19", "Peggy Martin"),
        ("M09", "Messaging-Timing Anomaly Scorer", "2026-09-11", "Edgar Clark"),
    ]
    registry = {
        "platform": "MERIDIAN-9",
        "catalog_as_of": "2026-10-22",
        "target_base_rate": 0.10,
        "shadow_protocol": "Rotating 3-model concurrent shadow harness across all 84 unique triples",
        "models": [
            {
                "model_id": mid,
                "display_name": name,
                "last_recalibration_date": cdate,
                "calibration_owner": owner,
                "calibration_status": "CALIBRATED_ACTIVE",
            }
            for mid, name, cdate, owner in model_specs
        ],
    }
    reg_path = Path(out_dir) / "model_calibration_registry_2026.json"
    reg_path.write_text(json.dumps(registry, indent=2) + "\n", encoding="utf-8")

    return {"shadow_rows": N2, "q1_pct_rows": q1_count, "n_models": 9, "n_triples": len(triples)}


def write_step3_files(out_dir, w3, rng):
    """Write batch_transaction_features_2026.csv, batch_settlement_audits_2026.sqlite, and scheduled_2027_stress_batches.csv."""
    X_list = w3["X_list"]
    K_arr = w3["K_arr"]
    n_arr = w3["n_arr"]
    X27 = w3["X27"]
    B_hist = len(X_list)
    B_27 = X27.shape[0]

    hist_ids = _nonseq_ids(rng, "CLR-26", B_hist, lo=10800, hi=94500)
    hist_dates = _seasonal_dates(rng, B_hist, dt.date(2026, 1, 2), dt.date(2026, 12, 31))
    hist_hubs = rng.choice(HUB_CODES, size=B_hist, p=HUB_PROBS)

    # Order batches chronologically for realistic extract
    order = np.argsort([d.toordinal() for d in hist_dates])
    superseded_set = set(int(x) for x in rng.choice(B_hist, size=45, replace=False))

    feat_rows = []
    audit_rows = []
    for pos in order:
        b = int(pos)
        bid = hist_ids[b]
        d = hist_dates[b]
        hub = str(hist_hubs[b])
        nb = int(n_arr[b])
        kb = int(K_arr[b])
        Xb = X_list[b]

        for seq in range(nb):
            feat_rows.append((
                bid,
                seq + 1,
                f"{Xb[seq, 0]:.5f}",
                f"{Xb[seq, 1]:.5f}",
                f"{Xb[seq, 2]:.5f}",
                f"{Xb[seq, 3]:.5f}",
            ))

        if b in superseded_set:
            # Preliminary v1 count before final settlement reconciliation v2
            delta = int(rng.choice([-4, -3, -2, 2, 3, 4]))
            k_pre = int(np.clip(kb + delta, 0, nb))
            if k_pre == kb:
                k_pre = max(0, kb - 2) if kb >= 2 else kb + 2
            audit_rows.append((bid, d.isoformat(), hub, 1, nb, k_pre, "SUPERSEDED_PRELIM"))
            audit_rows.append((bid, d.isoformat(), hub, 2, nb, kb, "FINALIZED"))
        else:
            audit_rows.append((bid, d.isoformat(), hub, 1, nb, kb, "FINALIZED"))

    feat_path = Path(out_dir) / "batch_transaction_features_2026.csv"
    with feat_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["batch_id", "txn_seq", "f1_exposure", "f2_velocity", "f3_counterparty", "f4_liquidity"])
        w.writerows(feat_rows)

    db_path = Path(out_dir) / "batch_settlement_audits_2026.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("PRAGMA journal_mode = DELETE;")
    cur.execute("""
        CREATE TABLE clearing_hubs (
            hub_code TEXT PRIMARY KEY,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            clearing_tier TEXT NOT NULL,
            opened_year INTEGER NOT NULL
        );
    """)
    cur.executemany(
        "INSERT INTO clearing_hubs VALUES (?, ?, ?, ?, ?);",
        [(h[0], h[1], h[2], h[3], h[4]) for h in HUBS],
    )
    cur.execute("""
        CREATE TABLE batch_audit_totals (
            batch_id TEXT NOT NULL,
            batch_date TEXT NOT NULL,
            hub_code TEXT NOT NULL,
            audit_version INTEGER NOT NULL,
            txn_count INTEGER NOT NULL,
            exception_count INTEGER NOT NULL,
            audit_status TEXT NOT NULL,
            PRIMARY KEY (batch_id, audit_version),
            FOREIGN KEY (hub_code) REFERENCES clearing_hubs(hub_code)
        );
    """)
    audit_rows.sort(key=lambda r: (r[1], r[0], r[3]))
    cur.executemany("INSERT INTO batch_audit_totals VALUES (?, ?, ?, ?, ?, ?, ?);", audit_rows)
    conn.commit()
    conn.close()

    # Scheduled 2027 stress batches (no ISO dates after as-of; uses plan_quarter 2027Q1..2027Q4)
    s27_ids = _nonseq_ids(rng, "S27-STR", B_27, lo=20100, hi=89400)
    q_labels = rng.choice(["2027Q1", "2027Q2", "2027Q3", "2027Q4"], size=B_27, p=[0.27, 0.24, 0.23, 0.26])
    s27_hubs = rng.choice(HUB_CODES, size=B_27, p=HUB_PROBS)
    s27_rows = []
    for b in range(B_27):
        bid = s27_ids[b]
        ql = str(q_labels[b])
        hub = str(s27_hubs[b])
        for seq in range(X27.shape[1]):
            s27_rows.append((
                bid,
                ql,
                hub,
                seq + 1,
                f"{X27[b, seq, 0]:.5f}",
                f"{X27[b, seq, 1]:.5f}",
                f"{X27[b, seq, 2]:.5f}",
                f"{X27[b, seq, 3]:.5f}",
            ))
    s27_rows.sort(key=lambda r: (r[1], r[0], r[3]))
    s27_path = Path(out_dir) / "scheduled_2027_stress_batches.csv"
    with s27_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["batch_id", "plan_quarter", "hub_code", "txn_seq", "f1_exposure", "f2_velocity", "f3_counterparty", "f4_liquidity"])
        w.writerows(s27_rows)

    return {
        "hist_batches": B_hist,
        "hist_txn_rows": len(feat_rows),
        "audit_rows": len(audit_rows),
        "superseded_audits": len(superseded_set),
        "scheduled_2027_batches": B_27,
        "scheduled_2027_rows": len(s27_rows),
    }


def write_distractor_csv(out_dir, rng):
    """Write unlabelled operational distractor support_ticket_queue_2026.csv (~1,840 rows)."""
    n_tkt = 1843
    tkt_ids = _nonseq_ids(rng, "TKT-26", n_tkt, lo=10200, hi=97500)
    dates = _seasonal_dates(rng, n_tkt, dt.date(2026, 1, 2), dt.date(2026, 12, 31))
    hubs = rng.choice(HUB_CODES, size=n_tkt, p=HUB_PROBS)
    queues = ["Certificate-Renewal", "UI-Dashboard", "Report-Export", "SSO-Access", "Webhook-Timeout"]
    q_p = np.array([0.14, 0.27, 0.24, 0.21, 0.14])
    priorities = ["P3-Normal", "P2-High", "P4-Low", "P1-Urgent"]
    p_p = np.array([0.54, 0.23, 0.19, 0.04])
    hub_desk = {"MEL-01": "Ops-Desk-MEL", "SYD-02": "Ops-Desk-SYD", "BNE-03": "Ops-Desk-BNE", "PER-04": "Ops-Desk-PER"}
    other_desks = list(hub_desk.values())

    rows = []
    for i in range(n_tkt):
        h = str(hubs[i])
        q = str(rng.choice(queues, p=q_p))
        pr = str(rng.choice(priorities, p=p_p))
        mins = float(np.round(rng.lognormal(mean=3.6, sigma=0.65), 1))
        breach_flag = 1 if (pr == "P1-Urgent" and mins > 45.0) or (pr == "P2-High" and mins > 180.0) else 0
        u = float(rng.random())
        if u < 0.78:
            desk = hub_desk[h]
        elif u < 0.92:
            desk = "Platform-SRE"
        else:
            desk = str(rng.choice([d for d in other_desks if d != hub_desk[h]]))
        rows.append((tkt_ids[i], dates[i].isoformat(), h, q, pr, f"{mins:.1f}", breach_flag, desk))

    rows.sort(key=lambda r: (r[1], r[0]))
    p = Path(out_dir) / "support_ticket_queue_2026.csv"
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["ticket_id", "opened_date", "hub_code", "queue_category", "priority", "resolution_minutes", "sla_breached", "assigned_queue"])
        w.writerows(rows)
    return {"ticket_rows": n_tkt}


def build_pack(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    w1 = core.simulate_world1()
    w2 = core.simulate_world2()
    w3 = core.simulate_world3()
    rng_meta = np.random.default_rng(SEED + 901)

    s1_info = write_step1_files(out_dir, w1, rng_meta)
    s2_info = write_step2_files(out_dir, w2, rng_meta)
    s3_info = write_step3_files(out_dir, w3, rng_meta)
    dist_info = write_distractor_csv(out_dir, rng_meta)
    return {"step1": s1_info, "step2": s2_info, "step3": s3_info, "distractor": dist_info}


if __name__ == "__main__":
    info = build_pack(Path(__file__).resolve().parent.parent / "target")
    print(json.dumps(info, indent=2))
