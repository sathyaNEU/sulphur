#!/usr/bin/env python3
"""pack.py: Generates all 10 structured data and operational CSV/JSON files under target/
directly from world.py (which executes core.py seed 3804 untouched), with realistic Layer 1
operational hygiene (irregular non-constant IDs, mixed Swiss/ISO timestamps, duplicate batch
retries, pre-2025 inactive accounts, cancelled/sandbox test rows, minor whitespace/case drift,
and two unlabelled non-fraud corporate distractors).
"""
import calendar
import csv
import datetime as dt
import json
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core as C  # noqa: E402
import world as WD  # noqa: E402

MESS_SEED = 380499


def _irregular_nums(rng, n, start=104210, step_lo=3, step_hi=59):
    """Non-constant-step strictly increasing integer IDs (passes H37 realism sweep)."""
    gaps = rng.integers(step_lo, step_hi, size=n)
    return start + np.cumsum(gaps)


def _fmt_date(d, use_swiss):
    return d.strftime("%d.%m.%Y") if use_swiss else d.strftime("%Y-%m-%d")


def _fmt_ts(ts_dt, style):
    if style == 0:
        return ts_dt.strftime("%Y-%m-%dT%H:%M:%S")
    if style == 1:
        return ts_dt.strftime("%d.%m.%Y %H:%M:%S")
    return ts_dt.strftime("%Y-%m-%d %H:%M:%S")


def _drift_str(val, rng, prob=0.015):
    """Introduce light realistic whitespace/case drift on ~1.5% of categorical labels."""
    u = rng.random()
    if u < prob * 0.45:
        return " " + val + " "
    if u < prob * 0.80:
        return val.upper()
    if u < prob:
        return val.capitalize() + " "
    return val


def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    return len(rows)


def write_suites_json(out_dir):
    """2. candidate_fraud_suites_2028.json: binding 2028 suite parameters and Dec-2027 baselines."""
    payload = {
        "mandate_reference": WD.MANDATE_ID,
        "issuer": WD.ORG,
        "evaluation_year": 2028,
        "as_of_date": WD.AS_OF,
        "reporting_currency": "CHF",
        "annual_operating_envelope_chf_m": 8.5,
        "cnp_deployment_rule": (
            "Effective 1 January 2028, Limmat replaces legacy dispersed 2025-2027 merchant-level "
            "gateway settings with a single uniform 3DS2 challenge rate applied identically across "
            "all merchants within each vertical-tier. Channel 1 evaluates each candidate "
            "configuration's uniform 2028 tier target (cnp_target_3ds2_challenge_rate_pct) relative "
            "to the standardized year-end 2027 tier-level gateway baseline "
            "(dec_2027_deployed_3ds2_pct / dec_2027_baseline.cnp_3ds2_challenge_rate_pct), with "
            "cnp_challenge_increment_pp defined solely as target minus baseline under the uniform "
            "tier policy and not as an additive shift on legacy dispersed merchant settings."
        ),
        "dec_2027_baseline": {
            "cnp_3ds2_challenge_rate_pct": {
                v: round(float(C.X_BASE_2027[i]), 2) for i, v in enumerate(C.VERTICALS)
            },
            "instant_wire_trigger_cutoffs": {
                mod: round(float(1.0 - C.S2_BASELINE_SHARE[j]), 4)
                for j, mod in enumerate(C.MODULES)
            },
            "instant_wire_trigger_rule": "alert flagged for manual review when trigger_score >= module_cutoff",
        },
        "suites": [],
    }
    for m in C.SUITES:
        dx = C.S1_DX[m]
        sh = C.S2_MODULE_SHARE[m]
        cov = C.S3_COV[m]
        payload["suites"].append({
            "suite_id": m,
            "summary": WD.SUITE_NOTES[m],
            "cnp_target_3ds2_challenge_rate_pct": {
                v: round(float(C.X_BASE_2027[i] + dx[i]), 2)
                for i, v in enumerate(C.VERTICALS)
            },
            "cnp_challenge_increment_pp": {
                v: round(float(dx[i]), 2) for i, v in enumerate(C.VERTICALS)
            },
            "instant_wire_trigger_cutoffs": {
                mod: round(float(1.0 - sh[j]), 4) for j, mod in enumerate(C.MODULES)
            },
            "bustout_control_effectiveness": {
                seg: round(float(cov[s]), 4) for s, seg in enumerate(C.PORT_SEGMENTS)
            },
        })
    path = os.path.join(out_dir, WD.FILES["suites"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return len(C.SUITES)


def write_cnp_monthly(out_dir, w, rng):
    """3. cnp_merchant_monthly_2025_2027.csv (~26,600 rows: 25,920 active + ~335 duplicates
    + ~300 INACTIVE_PRE25 + ~45 CANCELLED/TEST_SANDBOX). Zero market benchmark column."""
    d1 = w["d1"]
    n_m, n_t = d1["y_mt"].shape
    v_of_m = d1["v_of_m"]
    x_mt = d1["x_mt"]
    vol_mt = d1["vol_mt"]
    y_mt = d1["y_mt"]

    # Irregular non-constant merchant IDs (720 active merchants)
    m_nums = _irregular_nums(rng, n_m, start=201400, step_lo=7, step_hi=131)
    rng.shuffle(m_nums)
    m_ids = [f"LMC-M{int(k):06d}" for k in m_nums]

    total_active = n_m * n_t
    rec_nums = _irregular_nums(rng, total_active + 360, start=5102000, step_lo=5, step_hi=43)
    rec_ptr = 0

    rows = []
    active_rows = []
    for t in range(n_t):
        md = WD.month_end_date(t)
        for m in range(n_m):
            rid = f"CNP-{md.strftime('%y%m')}-{int(rec_nums[rec_ptr]):07d}"
            rec_ptr += 1
            vert = C.VERTICALS[int(v_of_m[m])]
            vol_chf = round(float(vol_mt[m, t]) * 1e6, 2)
            x_val = round(float(x_mt[m, t]), 2)
            r_cell = round(float(d1["R_mt"][m, t]), 2)
            if d1["cross_mt"][m, t] == 0.0 and x_val >= r_cell:
                x_val = round(r_cell - 0.01, 2)
            loss_chf = round(vol_chf * float(y_mt[m, t]) * 1e-4, 2)
            use_swiss = rng.random() < 0.38
            row = [
                rid,
                m_ids[m],
                _drift_str("ACTIVE_25_27", rng, prob=0.015),
                _drift_str(vert, rng, prob=0.012),
                _fmt_date(md, use_swiss),
                f"{vol_chf:.2f}",
                f"{x_val:.2f}",
                f"{loss_chf:.2f}",
            ]
            active_rows.append(row)
            rows.append(row)

    # Exact primary-key duplicate retransmissions (~1.3% of active rows)
    n_dups = int(round(0.013 * total_active))
    dup_idx = rng.choice(total_active, size=n_dups, replace=False)
    for idx in dup_idx:
        rows.append(list(active_rows[int(idx)]))

    # Pre-2025 closed accounts (300 rows in 2024, tagged INACTIVE_PRE25)
    pre_m_nums = _irregular_nums(rng, 50, start=104100, step_lo=13, step_hi=97)
    for k in range(300):
        mo = 7 + (k % 6)
        last_d = calendar.monthrange(2024, mo)[1]
        md = dt.date(2024, mo, last_d)
        rid = f"CNP-24{mo:02d}-{int(rec_nums[rec_ptr]):07d}"
        rec_ptr += 1
        mid = f"LMC-M{int(pre_m_nums[k % 50]):06d}"
        vert = C.VERTICALS[int(rng.integers(0, len(C.VERTICALS)))]
        vol_chf = round(float(rng.lognormal(np.log(920000.0), 0.35)), 2)
        x_val = round(float(rng.uniform(5.0, 21.0)), 2)
        loss_chf = round(vol_chf * float(rng.uniform(45.0, 180.0)) * 1e-4, 2)
        rows.append([
            rid,
            mid,
            "INACTIVE_PRE25",
            vert,
            _fmt_date(md, rng.random() < 0.4),
            f"{vol_chf:.2f}",
            f"{x_val:.2f}",
            f"{loss_chf:.2f}",
        ])

    # Small batch of CANCELLED / TEST_SANDBOX rows (45 rows, excluded per mandate)
    for k in range(45):
        t = int(rng.integers(0, n_t))
        md = WD.month_end_date(t)
        rid = f"CNP-{md.strftime('%y%m')}-{int(rec_nums[rec_ptr]):07d}"
        rec_ptr += 1
        mid = f"LMC-SBX{int(rng.integers(1001, 9989)):04d}"
        vert = C.VERTICALS[int(rng.integers(0, len(C.VERTICALS)))]
        st_lbl = "TEST_SANDBOX" if (k % 2 == 0) else "CANCELLED"
        vol_chf = round(float(rng.uniform(1200.0, 48000.0)), 2)
        x_val = round(float(rng.uniform(4.0, 24.0)), 2)
        loss_chf = round(float(rng.uniform(0.0, 1250.0)), 2)
        rows.append([
            rid,
            mid,
            st_lbl,
            vert,
            _fmt_date(md, rng.random() < 0.35),
            f"{vol_chf:.2f}",
            f"{x_val:.2f}",
            f"{loss_chf:.2f}",
        ])

    # Realistic non-alphabetical export ordering (shuffled within billing export chunks)
    perm = rng.permutation(len(rows))
    rows = [rows[int(i)] for i in perm]

    header = [
        "record_id",
        "merchant_id",
        "account_status",
        "vertical_tier",
        "month_date",
        "gross_cnp_volume_chf",
        "challenge_rate_pct",
        "cnp_fraud_loss_chf",
    ]
    return _write_csv(os.path.join(out_dir, WD.FILES["cnp"]), header, rows)


def write_scheme_telemetry(out_dir, w, rng):
    """4. swiss_scheme_quarterly_telemetry.csv: 192 historical rows (2024Q1-2027Q4) + 12 2028_OUTLOOK rows."""
    d1 = w["d1"]
    R_vq = d1["R_vq"]  # shape (12, 12) for 2025Q1..2027Q4

    # Realistic base levels per vertical for routine scheme telemetry columns (uncorrelated with R drift)
    base_interchange = np.array([29.4, 31.8, 27.6, 30.2, 34.5, 36.1, 24.8, 26.9, 25.3, 28.1, 30.7, 33.4])
    base_latency = np.array([312.0, 328.0, 345.0, 359.0, 388.0, 404.0, 296.0, 315.0, 284.0, 299.0, 336.0, 352.0])
    base_mkt_fraud = np.array([112.0, 134.0, 98.0, 118.0, 126.0, 149.0, 84.0, 102.0, 76.0, 91.0, 108.0, 129.0])
    base_cb = np.array([0.42, 0.56, 0.39, 0.48, 0.51, 0.64, 0.27, 0.35, 0.31, 0.38, 0.44, 0.53])
    base_ticket = np.array([68.5, 54.2, 412.0, 348.0, 289.0, 241.0, 625.0, 488.0, 42.8, 36.4, 134.5, 112.0])

    quarters_2024 = ["2024Q1", "2024Q2", "2024Q3", "2024Q4"]
    quarters_25_27 = [f"{y}Q{q}" for y in (2025, 2026, 2027) for q in (1, 2, 3, 4)]

    rows = []
    # 2024Q1..2024Q4 (pre-window routine history, 48 rows)
    for qi, qlbl in enumerate(quarters_2024):
        for vi, vert in enumerate(C.VERTICALS):
            r_val = round(float(C.R_INIT[vi] - (4 - qi) * C.R_QDRIFT[vi]), 2)
            rows.append([
                vert,
                qlbl,
                f"{r_val:.2f}",
                f"{base_interchange[vi] + rng.normal(0.0, 1.4):.2f}",
                f"{base_latency[vi] + rng.normal(0.0, 18.0):.1f}",
                f"{base_mkt_fraud[vi] + rng.normal(0.0, 9.5):.2f}",
                f"{max(0.12, base_cb[vi] + rng.normal(0.0, 0.05)):.3f}",
                f"{max(15.0, base_ticket[vi] * rng.uniform(0.93, 1.07)):.2f}",
            ])

    # 2025Q1..2027Q4 (exact core.py R_vq, 144 rows)
    for qi, qlbl in enumerate(quarters_25_27):
        for vi, vert in enumerate(C.VERTICALS):
            r_val = round(float(R_vq[vi, qi]), 2)
            rows.append([
                vert,
                qlbl,
                f"{r_val:.2f}",
                f"{base_interchange[vi] + rng.normal(0.0, 1.4):.2f}",
                f"{base_latency[vi] + rng.normal(0.0, 18.0):.1f}",
                f"{base_mkt_fraud[vi] + rng.normal(0.0, 9.5):.2f}",
                f"{max(0.12, base_cb[vi] + rng.normal(0.0, 0.05)):.3f}",
                f"{max(15.0, base_ticket[vi] * rng.uniform(0.93, 1.07)):.2f}",
            ])

    # 2028_OUTLOOK (exact core.py R_2028, 12 rows)
    for vi, vert in enumerate(C.VERTICALS):
        r_val = round(float(C.R_2028[vi]), 2)
        rows.append([
            vert,
            "2028_OUTLOOK",
            f"{r_val:.2f}",
            f"{base_interchange[vi] + rng.normal(0.0, 1.1):.2f}",
            f"{base_latency[vi] + rng.normal(0.0, 14.0):.1f}",
            f"{base_mkt_fraud[vi] + rng.normal(0.0, 8.0):.2f}",
            f"{max(0.12, base_cb[vi] + rng.normal(0.0, 0.04)):.3f}",
            f"{max(15.0, base_ticket[vi] * rng.uniform(0.95, 1.05)):.2f}",
        ])

    # Non-alphabetical order (by quarter, shuffled vertical order per quarter)
    header = [
        "vertical_tier",
        "quarter",
        "market_3ds_challenge_rate_pct",
        "scheme_interchange_bps",
        "scheme_auth_latency_ms",
        "market_fraud_bps",
        "chargeback_ratio_pct",
        "avg_ticket_chf",
    ]
    return _write_csv(os.path.join(out_dir, WD.FILES["scheme"]), header, rows)


def write_wire_alerts_and_recalls(out_dir, w, rng):
    """5. instant_wire_alerts_2025_2027.csv (~35k rows) and
    6. recall_settlement_log_2025_2027.csv (~24.8k rows).
    Exact second-level calendar timestamps, 100.0% strict FIFO review starts,
    zero pre-computed wait/handle/burst columns."""
    s2 = w["s2_cal"]
    n_all = len(s2["ts"])
    alert_nums = _irregular_nums(rng, n_all, start=3084100, step_lo=4, step_hi=47)
    alert_ids = []
    alert_rows = []

    for i in range(n_all):
        ts_dt = WD.minutes_to_dt(s2["ts"][i])
        aid = f"WIR-{ts_dt.strftime('%y%m')}-{int(alert_nums[i]):07d}"
        alert_ids.append(aid)
        style = int(rng.choice([0, 1, 2], p=[0.46, 0.36, 0.18]))
        cor_str = _drift_str(C.CORRIDORS[int(s2["cor"][i])], rng, prob=0.012)
        mod_str = C.MODULES[int(s2["mod"][i])]
        alert_rows.append([
            aid,
            _fmt_ts(ts_dt, style),
            cor_str,
            mod_str,
            f"{float(s2['sc'][i]):.6f}",
            f"{float(s2['amt'][i]):.2f}",
            str(int(s2["frd"][i])),
        ])

    # Add ~1.2% exact alert_id duplicate gateway retries
    n_dup_a = int(round(0.012 * n_all))
    dup_a = rng.choice(n_all, size=n_dup_a, replace=False)
    for idx in dup_a:
        alert_rows.append(list(alert_rows[int(idx)]))

    # Slight out-of-order gateway export jitter (still chronological by day, mixed within day)
    perm_a = rng.permutation(len(alert_rows))
    alert_rows = [alert_rows[int(i)] for i in perm_a]

    n_alert_written = _write_csv(
        os.path.join(out_dir, WD.FILES["wire_alerts"]),
        [
            "alert_id",
            "tx_ts",
            "corridor",
            "trigger_module",
            "trigger_score",
            "wire_amount_chf",
            "is_confirmed_fraud",
        ],
        alert_rows,
    )

    # Recall settlement log (historical legacy baseline manual reviews ONLY)
    bm = s2["base_mask"]
    base_indices = np.flatnonzero(bm)
    n_base = len(base_indices)
    case_nums = _irregular_nums(rng, n_base, start=7412000, step_lo=3, step_hi=39)
    recall_rows = []

    for j in range(n_base):
        orig_i = int(base_indices[j])
        t_arr = float(s2["base_ts"][j])
        t_start = t_arr + float(s2["base_waits"][j])
        t_end = t_arr + float(s2["base_delays"][j])
        dt_arr = WD.minutes_to_dt(t_arr)
        dt_start = WD.minutes_to_dt(t_start)
        dt_end = WD.minutes_to_dt(t_end)
        cid = f"RCL-{dt_start.strftime('%y%m')}-{int(case_nums[j]):07d}"
        shift_band = (
            "WEEKDAY_PEAK_8"
            if (dt_start.weekday() < 5 and 8 <= dt_start.hour < 18)
            else "CORE_24X7_4"
        )
        style = int(rng.choice([0, 1, 2], p=[0.48, 0.34, 0.18]))
        recall_rows.append([
            cid,
            alert_ids[orig_i],
            _drift_str(C.CORRIDORS[int(s2["base_cor"][j])], rng, prob=0.010),
            _fmt_ts(dt_arr, style),
            _fmt_ts(dt_start, style),
            _fmt_ts(dt_end, style),
            shift_band,
            f"{float(s2['base_amt'][j]):.2f}",
            str(int(s2["base_frd"][j])),
            f"{float(s2['base_rec_chf'][j]):.2f}",
        ])

    # Add ~1.0% exact case_id duplicate settlement retries
    n_dup_r = int(round(0.010 * n_base))
    dup_r = rng.choice(n_base, size=n_dup_r, replace=False)
    for idx in dup_r:
        recall_rows.append(list(recall_rows[int(idx)]))

    perm_r = rng.permutation(len(recall_rows))
    recall_rows = [recall_rows[int(i)] for i in perm_r]

    n_recall_written = _write_csv(
        os.path.join(out_dir, WD.FILES["recall_log"]),
        [
            "case_id",
            "alert_id",
            "corridor",
            "tx_ts",
            "review_start_ts",
            "review_end_ts",
            "desk_shift_band",
            "wire_amount_chf",
            "is_confirmed_fraud",
            "recovered_chf",
        ],
        recall_rows,
    )
    return n_alert_written, n_recall_written


def write_shift_roster(out_dir):
    """7. desk_shift_roster_2028.csv: 168 rows (7 days x 24 CET hours)."""
    rows = []
    for d_idx, d_name in enumerate(WD.DOW_NAMES):
        for h in range(24):
            staff = 8 if (d_idx < 5 and 8 <= h < 18) else 4
            rows.append([d_name, str(h), str(staff)])
    return _write_csv(
        os.path.join(out_dir, WD.FILES["roster"]),
        ["day_of_week", "hour_cet", "analysts_on_duty"],
        rows,
    )


def write_bustout_and_lifecycle(out_dir, w, rng):
    """8. portfolio_bustout_monthly_2025_2027.csv (~1,460 rows, no openings/closures columns) and
    9. merchant_lifecycle_events_2025_2027.csv (~111,600 rows, exact opening/closing timestamps)."""
    s3 = w["s3_exact"]
    n_p, n_t = s3["opens"].shape

    # 8. Monthly bust-out panel
    m_nums = _irregular_nums(rng, n_p * n_t, start=602100, step_lo=5, step_hi=41)
    ptr = 0
    b_rows = []
    for t in range(n_t):
        md = WD.month_end_date(t)
        for p in range(n_p):
            sp = WD.SUB_PORTFOLIOS[p]
            mid = f"MBS-{md.strftime('%y%m')}-{int(m_nums[ptr]):06d}"
            ptr += 1
            vol_chf = round(float(s3["vol_chf_m"][p, t]) * 1e6, 2)
            loss_chf = float(s3["loss_chf"][p, t])
            row = [
                mid,
                sp["sub_portfolio_id"],
                _drift_str(sp["segment"], rng, prob=0.012),
                _fmt_date(md, rng.random() < 0.38),
                f"{float(s3['stock'][p, t]):.1f}",
                f"{vol_chf:.2f}",
                f"{loss_chf:.2f}",
            ]
            b_rows.append(row)

    # Add ~1.2% exact monthly_id duplicates
    n_dup_b = int(round(0.012 * len(b_rows)))
    dup_b = rng.choice(len(b_rows), size=n_dup_b, replace=False)
    for idx in dup_b:
        b_rows.append(list(b_rows[int(idx)]))

    perm_b = rng.permutation(len(b_rows))
    b_rows = [b_rows[int(i)] for i in perm_b]

    n_b_written = _write_csv(
        os.path.join(out_dir, WD.FILES["bustout"]),
        [
            "monthly_id",
            "sub_portfolio_id",
            "segment",
            "month_date",
            "active_merchants",
            "monthly_volume_chf",
            "bustout_loss_chf",
        ],
        b_rows,
    )

    # 9. Individual merchant lifecycle events reconciling 100.0% onto s3_exact
    s0_int = s3["s0_int"]
    opens = s3["opens"]
    closes = s3["closes"]

    total_events = int(s0_int.sum() + opens.sum())
    n_pre25 = 1200
    n_sbx = 60
    lc_nums = _irregular_nums(rng, total_events + n_pre25 + n_sbx, start=8100400, step_lo=3, step_hi=31)
    mc_nums = _irregular_nums(rng, total_events + n_pre25 + n_sbx, start=4012000, step_lo=4, step_hi=37)
    # Shuffle merchant numeric pool so IDs are uncorrelated with sub-portfolio or chronological order
    rng.shuffle(mc_nums)

    ev_ptr = 0
    lc_rows = []
    pre_start_epoch = dt.datetime(2021, 1, 4, 8, 0, 0)
    pre_span_sec = int((dt.datetime(2024, 12, 30, 17, 30, 0) - pre_start_epoch).total_seconds())

    for p in range(n_p):
        sp = WD.SUB_PORTFOLIOS[p]
        sp_id = sp["sub_portfolio_id"]
        seg = sp["segment"]

        # Initial active pool S0[p], opened in 2021-2024
        active_pool = []
        n0 = int(s0_int[p])
        off_secs = rng.integers(0, pre_span_sec, size=n0)
        for k in range(n0):
            o_dt = pre_start_epoch + dt.timedelta(seconds=int(off_secs[k]))
            rec = {
                "lc_id": f"MLC-{o_dt.strftime('%y')}-{int(lc_nums[ev_ptr]):07d}",
                "m_id": f"MRC-{int(mc_nums[ev_ptr]):07d}",
                "sp_id": sp_id,
                "seg": seg,
                "opened_dt": o_dt,
                "closed_dt": None,
            }
            ev_ptr += 1
            active_pool.append(rec)

        # Month-by-month openings and closures across 2025-01..2027-12
        for t in range(n_t):
            year = 2025 + (t // 12)
            month = 1 + (t % 12)
            last_day = calendar.monthrange(year, month)[1]
            m_start = dt.datetime(year, month, 1, 7, 15, 0)
            # Keep Dec 2027 events before 17:40 CET on Dec 31 so every event precedes export pull time
            end_hr = 17 if (year == 2027 and month == 12) else 20
            m_end = dt.datetime(year, month, last_day, end_hr, 35, 0)
            span_s = int((m_end - m_start).total_seconds())

            # Close c_t existing merchants from active_pool (all opened strictly before month t!)
            c_t = int(closes[p, t])
            close_pos = rng.choice(len(active_pool), size=c_t, replace=False)
            close_pos_sorted = sorted(close_pos, reverse=True)
            c_secs = rng.integers(0, span_s, size=c_t)
            for idx_c, pos in enumerate(close_pos_sorted):
                rec = active_pool.pop(int(pos))
                rec["closed_dt"] = m_start + dt.timedelta(seconds=int(c_secs[idx_c]))
                lc_rows.append(rec)

            # Open o_t new merchants during month t
            o_t = int(opens[p, t])
            o_secs = rng.integers(0, span_s, size=o_t)
            for idx_o in range(o_t):
                o_dt = m_start + dt.timedelta(seconds=int(o_secs[idx_o]))
                rec = {
                    "lc_id": f"MLC-{o_dt.strftime('%y')}-{int(lc_nums[ev_ptr]):07d}",
                    "m_id": f"MRC-{int(mc_nums[ev_ptr]):07d}",
                    "sp_id": sp_id,
                    "seg": seg,
                    "opened_dt": o_dt,
                    "closed_dt": None,
                }
                ev_ptr += 1
                active_pool.append(rec)

        # Remaining still-active merchants at 2027-12-31
        lc_rows.extend(active_pool)

    # Format active/2025-2027 rows
    out_rows = []
    for rec in lc_rows:
        st_open = int(rng.choice([0, 1, 2], p=[0.46, 0.36, 0.18]))
        open_str = _fmt_ts(rec["opened_dt"], st_open)
        if rec["closed_dt"] is None:
            close_str = ""
            status = _drift_str("ACTIVE_25_27", rng, prob=0.012)
        else:
            st_close = int(rng.choice([0, 1, 2], p=[0.46, 0.36, 0.18]))
            close_str = _fmt_ts(rec["closed_dt"], st_close)
            status = _drift_str("CLOSED_25_27", rng, prob=0.012)
        out_rows.append([
            rec["lc_id"],
            rec["m_id"],
            rec["sp_id"],
            _drift_str(rec["seg"], rng, prob=0.010),
            open_str,
            close_str,
            status,
        ])

    n_in_scope = len(out_rows)

    # Add ~1.1% exact lifecycle_id duplicate sync rows
    n_dup_l = int(round(0.011 * n_in_scope))
    dup_l = rng.choice(n_in_scope, size=n_dup_l, replace=False)
    for idx in dup_l:
        out_rows.append(list(out_rows[int(idx)]))

    # Add 1,200 pre-2025 closed accounts (opened 2020-2023, closed 2022-2024, INACTIVE_PRE25)
    o_pre_epoch = dt.datetime(2020, 2, 1, 8, 0, 0)
    o_pre_span = int((dt.datetime(2023, 9, 15, 17, 0, 0) - o_pre_epoch).total_seconds())
    for _ in range(n_pre25):
        sp = WD.SUB_PORTFOLIOS[int(rng.integers(0, n_p))]
        o_dt = o_pre_epoch + dt.timedelta(seconds=int(rng.integers(0, o_pre_span)))
        max_close_s = int((dt.datetime(2024, 12, 28, 17, 0, 0) - o_dt).total_seconds())
        c_dt = o_dt + dt.timedelta(seconds=int(rng.integers(86400 * 30, max(86400 * 31, max_close_s))))
        lc_id = f"MLC-{o_dt.strftime('%y')}-{int(lc_nums[ev_ptr]):07d}"
        m_id = f"MRC-{int(mc_nums[ev_ptr]):07d}"
        ev_ptr += 1
        st_f = int(rng.choice([0, 1], p=[0.55, 0.45]))
        out_rows.append([
            lc_id,
            m_id,
            sp["sub_portfolio_id"],
            sp["segment"],
            _fmt_ts(o_dt, st_f),
            _fmt_ts(c_dt, st_f),
            "INACTIVE_PRE25",
        ])

    # Add 60 CANCELLED / TEST_SANDBOX lifecycle rows (excluded per mandate)
    sbx_epoch = dt.datetime(2025, 1, 10, 9, 0, 0)
    sbx_span = int((dt.datetime(2027, 11, 20, 16, 0, 0) - sbx_epoch).total_seconds())
    for k in range(n_sbx):
        sp = WD.SUB_PORTFOLIOS[int(rng.integers(0, n_p))]
        o_dt = sbx_epoch + dt.timedelta(seconds=int(rng.integers(0, sbx_span)))
        c_dt = o_dt + dt.timedelta(days=int(rng.integers(2, 25)))
        lc_id = f"MLC-{o_dt.strftime('%y')}-{int(lc_nums[ev_ptr]):07d}"
        m_id = f"MRC-{int(mc_nums[ev_ptr]):07d}"
        ev_ptr += 1
        out_rows.append([
            lc_id,
            m_id,
            sp["sub_portfolio_id"],
            sp["segment"],
            _fmt_ts(o_dt, 0),
            _fmt_ts(c_dt, 0) if (k % 3 != 0) else "",
            "CANCELLED" if (k % 2 == 0) else "TEST_SANDBOX",
        ])

    perm_l = rng.permutation(len(out_rows))
    out_rows = [out_rows[int(i)] for i in perm_l]

    n_l_written = _write_csv(
        os.path.join(out_dir, WD.FILES["lifecycle"]),
        [
            "lifecycle_id",
            "merchant_id",
            "sub_portfolio_id",
            "segment",
            "opened_ts",
            "closed_ts",
            "registry_status",
        ],
        out_rows,
    )
    return n_b_written, n_l_written


def write_distractors(out_dir, rng):
    """11. zurich_hq_office_leases_2027.csv (~180 rows) and
    12. scheme_interchange_rebates_2027.csv (~240 rows): unlabelled non-fraud corporate tables."""
    # Distractor 1: Zurich and Basel corporate office floor leases & utilities (2027)
    buildings = [
        ("Zurich Hardturmstr 161", "Floor 3 Risk & Clearing", 845, 38400.0),
        ("Zurich Hardturmstr 161", "Floor 4 Fraud Operations", 910, 41200.0),
        ("Zurich Hardturmstr 161", "Floor 5 Executive & Legal", 620, 29800.0),
        ("Zurich Hardturmstr 161", "Floor 6 Core Engineering", 1040, 46900.0),
        ("Zurich Bahnhofquai 11", "Client Onboarding Suite", 380, 24100.0),
        ("Zurich Oerlikon Tech Hub", "Disaster Recovery Cage", 290, 17400.0),
        ("Basel Aeschenvorstadt 48", "Floor 2 Merchant Support", 540, 21900.0),
        ("Basel Aeschenvorstadt 48", "Floor 3 Compliance Office", 495, 20200.0),
        ("Basel Grosspeteranlage 29", "Archive & Print Vault", 215, 8950.0),
        ("Zurich Hardturmstr 161", "Basement Parking & Storage", 310, 9400.0),
        ("Basel Aeschenvorstadt 48", "Ground Reception & Security", 190, 8200.0),
        ("Zurich Hardturmstr 161", "Floor 2 Data Operations", 760, 34100.0),
        ("Zurich Oerlikon Tech Hub", "Secondary Network Room", 185, 11800.0),
        ("Basel Grosspeteranlage 29", "Regional Training Suite", 265, 11400.0),
        ("Zurich Bahnhofquai 11", "Board Meeting Annex", 240, 16800.0),
    ]
    n_l = len(buildings) * 12
    l_nums = _irregular_nums(rng, n_l, start=90410, step_lo=7, step_hi=53)
    l_rows = []
    ptr = 0
    for mo in range(1, 13):
        last_d = calendar.monthrange(2027, mo)[1]
        md = dt.date(2027, mo, last_d)
        season_util = 1.18 if mo in (1, 2, 11, 12) else (1.08 if mo in (7, 8) else 0.94)
        for site, unit, sqm, base_rent in buildings:
            lid = f"FAC-27{mo:02d}-{int(l_nums[ptr]):06d}"
            ptr += 1
            rent = round(base_rent * (1.0 if mo <= 6 else 1.015), 2)
            util = round(sqm * 4.65 * season_util * rng.uniform(0.91, 1.11), 2)
            maint = round(sqm * 2.15 * rng.uniform(0.88, 1.15), 2)
            l_rows.append([
                lid,
                site,
                unit,
                _fmt_date(md, rng.random() < 0.45),
                str(sqm),
                f"{rent:.2f}",
                f"{util:.2f}",
                f"{maint:.2f}",
                "POSTED",
            ])
    perm1 = rng.permutation(len(l_rows))
    l_rows = [l_rows[int(i)] for i in perm1]
    n_leases = _write_csv(
        os.path.join(out_dir, WD.FILES["leases"]),
        [
            "lease_entry_id",
            "property_site",
            "floor_unit",
            "billing_month",
            "leased_sqm",
            "base_rent_chf",
            "utilities_chf",
            "facility_service_chf",
            "posting_status",
        ],
        l_rows,
    )

    # Distractor 2: Quarterly card-scheme commercial volume interchange rebate accruals (2025Q1-2027Q4)
    schemes = ["Visa Commercial CH", "Mastercard Business EU", "PostFinance Acquiring", "TWINT Merchant Rail", "Swiss Debit Network"]
    tiers = ["Tier_1_Core", "Tier_2_Growth", "Tier_3_Enterprise", "Tier_4_Strategic"]
    quarters = [f"{y}Q{q}" for y in (2025, 2026, 2027) for q in (1, 2, 3, 4)]
    n_r = len(schemes) * len(tiers) * len(quarters)
    r_nums = _irregular_nums(rng, n_r, start=184200, step_lo=11, step_hi=67)
    r_rows = []
    ptr = 0
    for qlbl in quarters:
        for sc in schemes:
            for ti_idx, tier in enumerate(tiers):
                rid = f"REB-{qlbl}-{int(r_nums[ptr]):06d}"
                ptr += 1
                vol_m = round(float(rng.lognormal(np.log(85.0 + 35.0 * ti_idx), 0.25)), 2)
                bps = round(float(1.15 + 0.42 * ti_idx + rng.normal(0.0, 0.14)), 2)
                accrued = round(vol_m * 1e6 * bps * 1e-4, 2)
                r_rows.append([
                    rid,
                    qlbl,
                    sc,
                    tier,
                    f"{vol_m:.2f}",
                    f"{bps:.2f}",
                    f"{accrued:.2f}",
                    "SETTLED" if qlbl < "2027Q4" else "ACCRUED",
                ])
    perm2 = rng.permutation(len(r_rows))
    r_rows = [r_rows[int(i)] for i in perm2]
    n_rebates = _write_csv(
        os.path.join(out_dir, WD.FILES["rebates"]),
        [
            "rebate_accrual_id",
            "quarter",
            "payment_scheme",
            "volume_tier",
            "qualifying_volume_chf_m",
            "rebate_rate_bps",
            "accrued_rebate_chf",
            "settlement_status",
        ],
        r_rows,
    )
    return n_leases, n_rebates


def write_all(out_dir, w=None):
    """Generate all 10 data files into out_dir from world w."""
    if w is None:
        w = WD.build_world(C.PRIMARY_SEED)
    rng = np.random.default_rng(MESS_SEED)
    counts = {}
    counts[WD.FILES["suites"]] = write_suites_json(out_dir)
    counts[WD.FILES["cnp"]] = write_cnp_monthly(out_dir, w, rng)
    counts[WD.FILES["scheme"]] = write_scheme_telemetry(out_dir, w, rng)
    n_a, n_r = write_wire_alerts_and_recalls(out_dir, w, rng)
    counts[WD.FILES["wire_alerts"]] = n_a
    counts[WD.FILES["recall_log"]] = n_r
    counts[WD.FILES["roster"]] = write_shift_roster(out_dir)
    n_b, n_l = write_bustout_and_lifecycle(out_dir, w, rng)
    counts[WD.FILES["bustout"]] = n_b
    counts[WD.FILES["lifecycle"]] = n_l
    n_ls, n_rb = write_distractors(out_dir, rng)
    counts[WD.FILES["leases"]] = n_ls
    counts[WD.FILES["rebates"]] = n_rb
    return counts


if __name__ == "__main__":
    tgt = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(tgt, exist_ok=True)
    print(write_all(tgt))
