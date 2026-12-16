#!/usr/bin/env python3
"""
pack.py -- Generates all empirical data files for task4 (Architecture 19:
Yarra Predictive Systems Pty Ltd, MERIDIAN-9 / SAP-2027) directly from
core.py's exact process simulators with authentic operational Layer-1 mess.
"""
import csv
import datetime as dt
import json
import sqlite3
from pathlib import Path

import numpy as np

import core

SEED = core.SEED_W2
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
    "compute_vendor_tariffs_2026.xlsx": dt.datetime(2026, 11, 5, 3, 27, 40, tzinfo=dt.timezone.utc),
    "deployment_tracks_2027.xlsx": dt.datetime(2026, 11, 18, 5, 14, 33, tzinfo=dt.timezone.utc),
    "SAP-2027_statistical_assurance_policy.pdf": dt.datetime(2026, 11, 20, 1, 49, 12, tzinfo=dt.timezone.utc),
    "governance_correspondence_nov2026.txt": dt.datetime(2026, 11, 20, 5, 8, 51, tzinfo=dt.timezone.utc),
    "meridian9_changelog_2026.txt": dt.datetime(2026, 12, 9, 2, 33, 19, tzinfo=dt.timezone.utc),
    "clearing_stream_registry_2026.json": dt.datetime(2026, 12, 29, 4, 12, 7, tzinfo=dt.timezone.utc),
    "buffered_settlement_load_2026.csv": dt.datetime(2026, 12, 22, 3, 45, 19, tzinfo=dt.timezone.utc),
    "clearing_buffer_audit_2026.sqlite": dt.datetime(2026, 12, 23, 6, 18, 54, tzinfo=dt.timezone.utc),
    "support_ticket_queue_2026.csv": dt.datetime(2026, 12, 31, 5, 11, 44, tzinfo=dt.timezone.utc),
    "pipeline_registry_2026.tsv": dt.datetime(2026, 12, 31, 5, 34, 18, tzinfo=dt.timezone.utc),
    "pipeline_cycle_profiles_2026.csv": dt.datetime(2026, 12, 31, 5, 56, 35, tzinfo=dt.timezone.utc),
    "adaptive_risk_monitor_2026.csv": dt.datetime(2026, 12, 31, 6, 24, 11, tzinfo=dt.timezone.utc),
}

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


def _nonseq_ids(rng, prefix, count, lo=10400, hi=98700):
    vals = rng.choice(np.arange(lo, hi), size=count, replace=False)
    return [f"{prefix}-{int(v):05d}" for v in vals]


def _engine_build_for_date(d):
    if d < dt.date(2026, 2, 18):
        return "9.1.2"
    if d < dt.date(2026, 4, 1):
        return "9.1.4"
    if d < dt.date(2026, 8, 1):
        return "9.2.0"
    if d < dt.date(2026, 10, 12):
        return "9.2.3"
    if d < dt.date(2026, 12, 9):
        return "9.3.1"
    return "9.3.4"


def _seasonal_dates(rng, count, start_date, end_date):
    span = (end_date - start_date).days + 1
    days = np.arange(span)
    w = 1.0 + 0.14 * np.sin(2.0 * np.pi * days / 365.0 - 0.7) + 0.08 * np.cos(4.0 * np.pi * days / 365.0)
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
    """Write pipeline_registry_2026.tsv and pipeline_cycle_profiles_2026.csv (exact live-proven L166)."""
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
            reg_rows.append((rid, d.isoformat(), hub, 1, "SUPERSEDED", f"{sb:.1f}", bld))
            corrupted = np.maximum(35.0, sb + 0.55 * Y_obs[i] + rng.normal(0.0, 22.0, size=T1))
            ext1 = f"{d.isoformat()}T00:{int(rng.integers(10,55)):02d}:{int(rng.integers(0,60)):02d}Z"
            for t in range(T1):
                prof_rows.append((rid, 1, t, f"{t_grid[t]:.6f}", f"{corrupted[t]:.4f}", ext1))
            rev_final = 2
        else:
            rev_final = 1

        reg_rows.append((rid, d.isoformat(), hub, rev_final, "COMPLETED", f"{sb:.1f}", bld))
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

    reg_rows.sort(key=lambda r: (r[1], r[0], r[3]))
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
    """Write adaptive_risk_monitor_2026.csv and clearing_stream_registry_2026.json."""
    M_active = w2["M_streams"]
    T_hor = w2["T_horizon"]
    stream_ts = w2["stream_ts"]
    stream_xs = w2["stream_xs"]

    n_test = 21
    n_decom = 15
    n_extra = n_test + n_decom
    all_ids = _nonseq_ids(rng, "STR-26", M_active + n_extra, lo=10600, hi=98200)
    active_ids = all_ids[:M_active]
    extra_ids = all_ids[M_active:]

    # Spread 160-hour (6.67d) monitoring windows from Jan 4 to Dec 19 so every window closes by Dec 26 (before Dec 28 & Dec 31)
    active_starts = _seasonal_dates(rng, M_active, dt.date(2026, 1, 4), dt.date(2026, 12, 18))
    extra_starts = _seasonal_dates(rng, n_extra, dt.date(2026, 1, 6), dt.date(2026, 12, 16))
    active_hubs = rng.choice(HUB_CODES, size=M_active, p=HUB_PROBS)
    extra_hubs = rng.choice(HUB_CODES, size=n_extra, p=HUB_PROBS)

    reg_entries = []
    event_rows = []
    active_clean_rows = []

    for s in range(M_active):
        sid = active_ids[s]
        hub = str(active_hubs[s])
        start_hr = int(rng.integers(0, 7))
        start_min = int(rng.integers(0, 60))
        t0 = dt.datetime(active_starts[s].year, active_starts[s].month, active_starts[s].day, start_hr, start_min, 0, tzinfo=dt.timezone.utc)
        t1 = t0 + dt.timedelta(hours=T_hor)
        reg_entries.append({
            "stream_id": sid,
            "hub_code": hub,
            "stream_status": "ACTIVE_PRODUCTION",
            "monitor_mode": "ADAPTIVE_EVENT_DRIVEN",
            "window_start_utc": t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "window_end_utc": t1.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "window_hours": float(T_hor),
            "alert_threshold": float(core.C2_THR),
        })
        ts_arr = stream_ts[s]
        xs_arr = stream_xs[s]
        for k in range(len(ts_arr)):
            oh = float(ts_arr[k])
            ev_dt = t0 + dt.timedelta(seconds=round(oh * 3600.0))
            ing_dt = ev_dt + dt.timedelta(seconds=int(rng.integers(4, 28)))
            row = (
                sid,
                k + 1,
                f"{oh:.6f}",
                ev_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                f"{float(xs_arr[k]):.5f}",
                ing_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            active_clean_rows.append((row, ev_dt, ing_dt, float(xs_arr[k])))
            event_rows.append(row)

    # Inject 185 duplicate collector heartbeat retransmissions (earlier stale ingest_utc superseded by latest ingest_utc)
    n_dups = 185
    dup_idx = rng.choice(len(active_clean_rows), size=n_dups, replace=False)
    rng_cosmetic = np.random.default_rng(core.SEED_W2 + 9901)
    for di in dup_idx:
        row, ev_dt, ing_dt, x_val = active_clean_rows[int(di)]
        stale_ing = ev_dt + dt.timedelta(seconds=1)
        _ = rng.choice([-0.45, -0.30, 0.35, 0.55])  # preserve downstream rng_s23 state
        corrupted_x = x_val + float(rng_cosmetic.uniform(-0.48, 0.52))
        event_rows.append((
            row[0],
            row[1],
            row[2],
            row[3],
            f"{corrupted_x:.5f}",
            stale_ing.strftime("%Y-%m-%dT%H:%M:%SZ"),
        ))

    # Inject 36 non-eligible streams (TEST_SHADOW and DECOMMISSIONED) on the same 0.01h collector clock
    extra_obs_count = 0
    for j in range(n_extra):
        sid = extra_ids[j]
        hub = str(extra_hubs[j])
        st_label = "TEST_SHADOW" if j < n_test else "DECOMMISSIONED"
        start_hr = int(rng.integers(0, 7))
        start_min = int(rng.integers(0, 60))
        t0 = dt.datetime(extra_starts[j].year, extra_starts[j].month, extra_starts[j].day, start_hr, start_min, 0, tzinfo=dt.timezone.utc)
        t1 = t0 + dt.timedelta(hours=T_hor)
        reg_entries.append({
            "stream_id": sid,
            "hub_code": hub,
            "stream_status": st_label,
            "monitor_mode": "ADAPTIVE_EVENT_DRIVEN",
            "window_start_utc": t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "window_end_utc": t1.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "window_hours": float(T_hor),
            "alert_threshold": float(core.C2_THR),
        })
        n_ev = int(rng.integers(10, 26))
        _ = rng.uniform(0.5, T_hor - 0.5, size=n_ev)  # preserve downstream rng_s23 state
        grid_idx = np.sort(rng_cosmetic.choice(np.arange(50, int(T_hor * 100) - 50), size=n_ev, replace=False))
        hrs = (grid_idx + 0.5) * 0.01
        vals = rng.normal(1.65 if st_label == "TEST_SHADOW" else -0.40, 0.95, size=n_ev)
        for k in range(n_ev):
            ev_dt = t0 + dt.timedelta(seconds=round(float(hrs[k]) * 3600.0))
            ing_dt = ev_dt + dt.timedelta(seconds=int(rng.integers(4, 25)))
            event_rows.append((
                sid,
                k + 1,
                f"{float(hrs[k]):.6f}",
                ev_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                f"{float(vals[k]):.5f}",
                ing_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            ))
            extra_obs_count += 1

    # Order registry chronologically so eligible and non-eligible streams are naturally interleaved
    reg_entries.sort(key=lambda r: (r["window_start_utc"], r["stream_id"]))
    event_rows.sort(key=lambda r: (r[3], r[0], r[1], r[5]))

    reg_doc = {
        "platform": "MERIDIAN-9",
        "catalog_as_of": "2026-12-29",
        "alert_threshold": float(core.C2_THR),
        "monitoring_window_hours": float(T_hor),
        "streams": reg_entries,
    }
    (Path(out_dir) / "clearing_stream_registry_2026.json").write_text(json.dumps(reg_doc, indent=2) + "\n", encoding="utf-8")

    mon_path = Path(out_dir) / "adaptive_risk_monitor_2026.csv"
    with mon_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["stream_id", "event_seq", "obs_hour", "event_utc", "risk_index", "ingest_utc"])
        w.writerows(event_rows)

    return {
        "total_registry_streams": len(reg_entries),
        "active_production_streams": M_active,
        "excluded_streams": n_extra,
        "zero_event_active_streams": int(w2["zero_obs_streams"]),
        "raw_monitor_rows": len(event_rows),
        "duplicate_retransmissions": n_dups,
        "excluded_stream_rows": extra_obs_count,
        "conformed_active_events": len(active_clean_rows),
    }


def write_step3_files(out_dir, w3, rng):
    """Write buffered_settlement_load_2026.csv (20,280 rows) and clearing_buffer_audit_2026.sqlite."""
    Y = w3["Y"]
    T = w3["T"]

    start_utc = dt.datetime(2026, 5, 20, 0, 0, 0, tzinfo=dt.timezone.utc)
    cutover_utc = dt.datetime(2026, 8, 1, 0, 0, 0, tzinfo=dt.timezone.utc)

    # 145 intervals carrying meter glitches in CSV, restated cleanly in SQLite (audit_version 2 FINALIZED)
    n_restated = 145
    restated_idx = sorted(int(x) for x in rng.choice(np.arange(100, T - 100), size=n_restated, replace=False))
    restated_set = set(restated_idx)

    hubs_t = rng.choice(HUB_CODES, size=T, p=HUB_PROBS)
    csv_rows = []
    audit_rows = []
    pre_cutover_count = 0

    for idx in range(T):
        ts = start_utc + dt.timedelta(minutes=15 * idx)
        hub = str(hubs_t[idx])
        bld = _engine_build_for_date(ts.date())
        val_true = float(Y[idx])
        if idx in restated_set:
            glitch = float(rng.choice([-42.0, -31.5, 36.0, 48.5]))
            val_csv = max(140.0, val_true + glitch)
            prelim_val = max(140.0, val_true + glitch * 0.45)
            rec_d = min(dt.date(2026, 12, 22), ts.date() + dt.timedelta(days=int(rng.integers(2, 6))))
            while rec_d.weekday() >= 5 or rec_d in AU_PUBLIC_HOLIDAYS_2026:
                rec_d = min(dt.date(2026, 12, 22), rec_d + dt.timedelta(days=1))
            audit_rows.append((idx, ts.strftime("%Y-%m-%dT%H:%M:%SZ"), hub, 1, round(prelim_val, 4), "SUPERSEDED_PRELIM", rec_d.isoformat()))
            rec_d2 = min(dt.date(2026, 12, 22), rec_d + dt.timedelta(days=1))
            while rec_d2.weekday() >= 5 or rec_d2 in AU_PUBLIC_HOLIDAYS_2026:
                rec_d2 = min(dt.date(2026, 12, 22), rec_d2 + dt.timedelta(days=1))
            audit_rows.append((idx, ts.strftime("%Y-%m-%dT%H:%M:%SZ"), hub, 2, round(val_true, 4), "FINALIZED", rec_d2.isoformat()))
        else:
            val_csv = val_true

        if ts < cutover_utc:
            # Legacy v9.2.0 deci-CU storage (x10) prior to 2026-08-01 00:00 UTC v9.2.3 cutover
            load_str = f"{val_csv * 10.0:.3f}"
            pre_cutover_count += 1
        else:
            load_str = f"{val_csv:.4f}"

        csv_rows.append((idx, ts.strftime("%Y-%m-%dT%H:%M:%SZ"), hub, "PRODUCTION", load_str, bld))

    # Add 280 SHADOW_REPLAY rows scattered across the window so raw CSV has 20,280 rows
    n_shadow = 280
    sh_idx = rng.choice(T, size=n_shadow, replace=False)
    for si in sh_idx:
        idx = int(si)
        ts = start_utc + dt.timedelta(minutes=15 * idx)
        hub = str(hubs_t[idx])
        bld = _engine_build_for_date(ts.date())
        s_val = float(rng.normal(310.0, 42.0))
        load_str = f"{s_val * 10.0:.3f}" if ts < cutover_utc else f"{s_val:.4f}"
        csv_rows.append((idx, ts.strftime("%Y-%m-%dT%H:%M:%SZ"), hub, "SHADOW_REPLAY", load_str, bld))

    csv_rows.sort(key=lambda r: (r[1], r[3], r[0]))
    load_path = Path(out_dir) / "buffered_settlement_load_2026.csv"
    with load_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["interval_idx", "interval_utc", "hub_code", "record_channel", "buffered_load", "engine_build"])
        w.writerows(csv_rows)

    db_path = Path(out_dir) / "clearing_buffer_audit_2026.sqlite"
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
        CREATE TABLE interval_load_restatements (
            interval_idx INTEGER NOT NULL,
            interval_utc TEXT NOT NULL,
            hub_code TEXT NOT NULL,
            audit_version INTEGER NOT NULL,
            settled_buffered_load_cu REAL NOT NULL,
            audit_status TEXT NOT NULL,
            reconciled_date TEXT NOT NULL,
            PRIMARY KEY (interval_idx, audit_version),
            FOREIGN KEY (hub_code) REFERENCES clearing_hubs(hub_code)
        );
    """)
    audit_rows.sort(key=lambda r: (r[1], r[0], r[3]))
    cur.executemany("INSERT INTO interval_load_restatements VALUES (?, ?, ?, ?, ?, ?, ?);", audit_rows)
    conn.commit()
    conn.close()

    return {
        "raw_load_rows": len(csv_rows),
        "production_intervals": T,
        "shadow_replay_rows": n_shadow,
        "pre_aug_decicu_rows": pre_cutover_count,
        "restated_intervals": n_restated,
        "audit_table_rows": len(audit_rows),
    }


def write_distractor_csv(out_dir, rng):
    """Write unlabelled operational distractor support_ticket_queue_2026.csv (~1,843 rows)."""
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
    # Keep Step 1 meta RNG identical to Arch 18 (SEED_W1 + 901) for exact Step 1 operational fidelity
    rng_s1 = np.random.default_rng(core.SEED_W1 + 901)
    rng_s23 = np.random.default_rng(core.SEED_W2 + 901)

    s1_info = write_step1_files(out_dir, w1, rng_s1)
    s2_info = write_step2_files(out_dir, w2, rng_s23)
    s3_info = write_step3_files(out_dir, w3, rng_s23)
    dist_info = write_distractor_csv(out_dir, rng_s23)
    return {"step1": s1_info, "step2": s2_info, "step3": s3_info, "distractor": dist_info}


if __name__ == "__main__":
    info = build_pack(Path(__file__).resolve().parent.parent / "target")
    print(json.dumps(info, indent=2))
