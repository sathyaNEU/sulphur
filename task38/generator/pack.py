#!/usr/bin/env python3
"""pack.py: Writes all 10 CSV files (8 operational clearing archives + 2 unlabelled Singapore
corporate distractors) under task38/target/ directly from world.build_world(), preserving exact
mathematical conservation with core.py while adding realistic Singapore Layer 1 operational mess.
"""
import calendar
import csv
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as C  # noqa: E402
import world as WD  # noqa: E402


def _fmt_date(d, rng, p_dmy=0.35):
    """Format a datetime.date as mixed Singapore DD/MM/YYYY or ISO YYYY-MM-DD."""
    if rng.random() < p_dmy:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%Y-%m-%d")


def _fmt_amt(val, decimals, rng, p_sgd=0.03, p_space=0.02):
    """Format a positive float with occasional realistic SGD prefix or whitespace padding."""
    r = rng.random()
    if r < p_sgd:
        return f"SGD {val:,.{decimals}f}"
    if r < p_sgd + p_space:
        return f" {val:.{decimals}f} "
    return f"{val:.{decimals}f}"


def _non_const_ids(prefix, n, rng, start=10400, lo=3, hi=27):
    """Generate structured non-constant-step IDs (H37 compliant)."""
    steps = rng.integers(lo, hi + 1, size=n)
    nums = start + np.cumsum(steps)
    return [f"{prefix}-{int(x):07d}" for x in nums]


def _calendar_window(m_idx):
    cal_m = m_idx % 12
    if cal_m == 0:
        return "CNY_PEAK"
    if cal_m == 1:
        return "CNY_SETTLEMENT"
    if cal_m == 4:
        return "HARI_RAYA"
    if cal_m == 9:
        return "DEEPAVALI_GOLDEN_WK"
    if cal_m == 11:
        return "YEAR_END_CLOSE"
    return "REGULAR"


def _write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def write_dispute_ledger(target_dir, w, rng):
    """Write dispute_chargeback_ledger_2025_2027.csv (6 banks x 9 corridors x 36 months + Layer 1 mess)."""
    d1 = w["d1"]
    fb_vol = d1["formal_bank_vol"]   # (6, 9, 36) SGD B
    fb_loss = d1["formal_bank_loss"] # (6, 9, 36) SGD M
    n_banks = len(WD.PARTICIPANT_BANKS)

    avg_ticket_sgd_m = np.array([0.0085, 0.0012, 0.0062, 0.0009, 0.0048, 0.0007, 0.0006, 0.0110, 0.0145])
    n_active = n_banks * C.N_CORR * C.N_MONTHS
    n_junk = 36  # 24 INACTIVE_PRE25 + 12 CANCELLED / TEST_SANDBOX
    ids = _non_const_ids("DCL", n_active + n_junk, rng, start=20140)
    id_ptr = 0

    rows = []
    # Group by month then bank (realistic monthly clearing export order, not alphabetical by corridor)
    corr_order = [2, 7, 0, 5, 3, 8, 1, 6, 4]
    for m in range(C.N_MONTHS):
        md = WD.month_end_date(m)
        for b in range(n_banks):
            bcode = WD.PARTICIPANT_BANKS[b][0]
            for c in corr_order:
                vol_m = float(fb_vol[b, c, m]) * 1000.0
                loss_m = float(fb_loss[b, c, m])
                lam_cases = max(2.0, loss_m / avg_ticket_sgd_m[c])
                cases = max(1, int(rng.poisson(lam_cases)))
                rows.append({
                    "ledger_id": ids[id_ptr],
                    "bank_code": bcode,
                    "corridor_id": C.CORRIDORS[c],
                    "account_status": "ACTIVE",
                    "month_date": _fmt_date(md, rng, p_dmy=0.35),
                    "cleared_volume_sgd_m": _fmt_amt(vol_m, 4, rng, p_sgd=0.03, p_space=0.02),
                    "formal_dispute_loss_sgd_m": _fmt_amt(loss_m, 6, rng, p_sgd=0.02, p_space=0.02),
                    "dispute_case_count": str(cases),
                })
                id_ptr += 1

    # Add 24 pre-2025 closed test accounts (INACTIVE_PRE25) + 12 CANCELLED/TEST_SANDBOX rows
    for k in range(n_junk):
        c = int(rng.integers(0, C.N_CORR))
        b = int(rng.integers(0, n_banks))
        if k < 24:
            status = "INACTIVE_PRE25"
            pre_m = int(rng.integers(-12, 0))
            md = WD.month_end_date(pre_m)
        else:
            status = "CANCELLED" if (k % 2 == 0) else "TEST_SANDBOX"
            md = WD.month_end_date(int(rng.integers(0, C.N_MONTHS)))
        rows.append({
            "ledger_id": ids[id_ptr],
            "bank_code": WD.PARTICIPANT_BANKS[b][0],
            "corridor_id": C.CORRIDORS[c],
            "account_status": status,
            "month_date": _fmt_date(md, rng, p_dmy=0.40),
            "cleared_volume_sgd_m": f"{float(rng.uniform(18.0, 210.0)):.4f}",
            "formal_dispute_loss_sgd_m": f"{float(rng.uniform(0.015, 0.285)):.6f}",
            "dispute_case_count": str(int(rng.integers(3, 65))),
        })
        id_ptr += 1

    # Add ~1.3% exact duplicate primary-key batch retries
    n_dups = 26
    dup_idxs = rng.choice(n_active, size=n_dups, replace=False)
    for idx in dup_idxs:
        rows.append(dict(rows[int(idx)]))

    # Interleave deterministically by shuffling order of appended retries/junk into the export
    perm = rng.permutation(len(rows))
    rows = [rows[int(i)] for i in perm]

    fields = [
        "ledger_id",
        "bank_code",
        "corridor_id",
        "account_status",
        "month_date",
        "cleared_volume_sgd_m",
        "formal_dispute_loss_sgd_m",
        "dispute_case_count",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["disputes"]), fields, rows)


def write_consortium_benchmark(target_dir, w, rng):
    """Write interbank_consortium_benchmark_2025_2027.csv (9 corridors x 36 months)."""
    d1 = w["d1"]
    bench = d1["bench_c_t"]
    vol = d1["vol_c_t"]

    base_cb_ratio = np.array([1.42, 2.85, 0.94, 3.40, 2.65, 1.18, 1.35, 1.92, 1.08])
    rows = []
    corr_order = [5, 0, 7, 2, 4, 8, 1, 3, 6]
    for m in range(C.N_MONTHS):
        md = WD.month_end_date(m)
        for c in corr_order:
            loss_m = float(bench[c, m])
            bps = (loss_m / float(vol[c, m])) * 10.0
            cb_ratio = base_cb_ratio[c] * float(C._gamma_mult(rng, 45.0, 1)[0])
            sla = min(99.98, max(98.10, 99.45 + float(rng.normal(0.0, 0.24))))
            rows.append({
                "corridor_id": C.CORRIDORS[c],
                "month_date": _fmt_date(md, rng, p_dmy=0.25),
                "consortium_formal_loss_sgd_m": f"{loss_m:.6f}",
                "consortium_dispute_bps": f"{bps:.4f}",
                "peer_chargeback_ratio_pct": f"{cb_ratio:.2f}",
                "network_settlement_sla_pct": f"{sla:.2f}",
            })
    fields = [
        "corridor_id",
        "month_date",
        "consortium_formal_loss_sgd_m",
        "consortium_dispute_bps",
        "peer_chargeback_ratio_pct",
        "network_settlement_sla_pct",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["consortium"]), fields, rows)


def write_nostro_suspense(target_dir, w, rng):
    """Write nostro_settlement_suspense_2025_2027.csv (LARGE messy CSV #1, ~36,400 rows).
    Zero corridor_id column; aggregates exactly to core.py's aged_writeoff_p_t and benign_float_p_t.
    """
    d1 = w["d1"]
    aged_w = d1["aged_writeoff_p_t"]    # (6, 36) SGD M
    benign_f = d1["benign_float_p_t"]   # (6, 36) SGD M
    h_flag = d1["holiday_flag"]         # (36,)
    mean_aged = float(aged_w.mean())

    raw_entries = []
    for m in range(C.N_MONTHS):
        y, mo = WD.month_index_to_ym(m)
        last_d = calendar.monthrange(y, mo)[1]
        max_float_day = 28 if m == C.N_MONTHS - 1 else last_d
        cal_win = _calendar_window(m)
        for p, pname in enumerate(C.POOLS):
            ccys = WD.POOL_CURRENCY_PAIRS[pname]
            # 1. Benign T+1..T+3 self-clearing float entries (sum exactly to benign_f[p, m] * 1e6 SGD)
            n_fl = int(round(rng.uniform(118, 168) * (0.78 + 0.22 * float(h_flag[m]))))
            fl_tot_sgd = float(benign_f[p, m]) * 1_000_000.0
            fl_weights = rng.dirichlet(np.full(n_fl, 1.8))
            fl_amts = np.round(fl_tot_sgd * fl_weights, 2)
            fl_amts[-1] = round(fl_tot_sgd - float(fl_amts[:-1].sum()), 2)
            if fl_amts[-1] <= 0:
                fl_amts = np.maximum(100.0, fl_amts)
                fl_amts *= fl_tot_sgd / fl_amts.sum()
                fl_amts = np.round(fl_amts, 2)
                fl_amts[-1] = round(fl_tot_sgd - float(fl_amts[:-1].sum()), 2)

            fl_days = rng.integers(1, max_float_day + 1, size=n_fl)
            fl_lags = rng.choice([1, 2, 3], size=n_fl, p=[0.48, 0.34, 0.18])
            fl_ccy_idx = rng.integers(0, len(ccys), size=n_fl)
            for j in range(n_fl):
                ed = dt.date(y, mo, int(fl_days[j]))
                lag = int(fl_lags[j])
                cd = ed + dt.timedelta(days=lag)
                if cd > dt.date(2027, 12, 31):
                    ed = dt.date(2027, 12, 31) - dt.timedelta(days=lag)
                    cd = dt.date(2027, 12, 31)
                amt = float(fl_amts[j])
                raw_entries.append((
                    ed,
                    pname,
                    ed,
                    cd,
                    f"CLEARED_T{lag}",
                    ccys[int(fl_ccy_idx[j])],
                    cal_win,
                    amt,
                    amt,
                ))

            # 2. Aged unrecovered write-downs (sum of suspense - recovered == aged_w[p, m] * 1e6 SGD)
            scale_a = 0.72 + 0.28 * (float(aged_w[p, m]) / max(0.05, mean_aged))
            n_ag = int(np.clip(round(rng.uniform(14, 29) * scale_a), 10, 44))
            ag_tot_sgd = float(aged_w[p, m]) * 1_000_000.0
            ag_weights = rng.dirichlet(np.full(n_ag, 1.6))
            ag_nets = np.round(ag_tot_sgd * ag_weights, 2)
            ag_nets[-1] = round(ag_tot_sgd - float(ag_nets[:-1].sum()), 2)
            if ag_nets[-1] <= 0:
                ag_nets = np.maximum(50.0, ag_nets)
                ag_nets *= ag_tot_sgd / ag_nets.sum()
                ag_nets = np.round(ag_nets, 2)
                ag_nets[-1] = round(ag_tot_sgd - float(ag_nets[:-1].sum()), 2)

            ag_days = rng.integers(1, last_d + 1, size=n_ag)
            ag_ccy_idx = rng.integers(0, len(ccys), size=n_ag)
            ag_partial = rng.random(n_ag) < 0.34
            for j in range(n_ag):
                ed = dt.date(y, mo, int(ag_days[j]))
                net_w = float(ag_nets[j])
                if ag_partial[j]:
                    lag = int(rng.integers(14, 39))
                    cd = ed + dt.timedelta(days=lag)
                    if cd <= dt.date(2027, 12, 31):
                        rec_frac = float(rng.beta(2.0, 5.0))
                        susp = round(net_w / (1.0 - rec_frac), 2)
                        rec = round(susp - net_w, 2)
                        raw_entries.append((
                            ed, pname, ed, cd, "PARTIAL_RECOVERY",
                            ccys[int(ag_ccy_idx[j])], cal_win, susp, rec,
                        ))
                        continue
                raw_entries.append((
                    ed, pname, ed, None, "AGED_WRITEOFF",
                    ccys[int(ag_ccy_idx[j])], cal_win, net_w, 0.0,
                ))

    # Add 186 CANCELLED / TEST_SANDBOX entries (strictly <= 2027-12-31)
    n_junk = 186
    for k in range(n_junk):
        m = int(rng.integers(0, C.N_MONTHS))
        y, mo = WD.month_index_to_ym(m)
        last_d = calendar.monthrange(y, mo)[1]
        ed = dt.date(y, mo, int(rng.integers(1, last_d + 1)))
        pname = C.POOLS[int(rng.integers(0, C.N_POOLS))]
        ccys = WD.POOL_CURRENCY_PAIRS[pname]
        st = "CANCELLED" if (k % 2 == 0) else "TEST_SANDBOX"
        susp = round(float(rng.uniform(4500.0, 185000.0)), 2)
        raw_entries.append((
            ed, pname, ed, None, st,
            ccys[int(rng.integers(0, len(ccys)))], _calendar_window(m), susp, 0.0,
        ))

    # Order roughly chronologically by entry_date with randomized intra-day arrival order
    order_key = np.array([e[0].toordinal() + float(rng.random()) for e in raw_entries])
    sort_idx = np.argsort(order_key)
    raw_entries = [raw_entries[int(i)] for i in sort_idx]

    n_unique = len(raw_entries)
    ids = _non_const_ids("NSS", n_unique, rng, start=108400, lo=3, hi=23)

    rows = []
    for idx, rec in enumerate(raw_entries):
        _, pname, ed, cd, st, ccy, cal_win, susp, rec_amt = rec
        rows.append({
            "suspense_id": ids[idx],
            "clearing_pool": pname,
            "entry_date": _fmt_date(ed, rng, p_dmy=0.35),
            "clear_date": _fmt_date(cd, rng, p_dmy=0.35) if cd is not None else "",
            "settlement_status": st,
            "currency_pair": ccy,
            "clearing_calendar_window": cal_win,
            "suspense_sgd": _fmt_amt(susp, 2, rng, p_sgd=0.025, p_space=0.015),
            "recovered_sgd": _fmt_amt(rec_amt, 2, rng, p_sgd=0.02, p_space=0.015),
        })

    # Add ~1.2% exact duplicate primary-key SWIFT/MEPS+ retries inserted near originals
    n_dups = int(round(0.012 * n_unique))
    dup_idxs = rng.choice(n_unique, size=n_dups, replace=False)
    for idx in dup_idxs:
        rows.append(dict(rows[int(idx)]))

    # Mix duplicate retries into the tail/body deterministically without sorting IDs linearly
    # Keep mostly chronological order by interleaving duplicates near their own month
    out_rows = list(rows[:n_unique])
    dup_rows = rows[n_unique:]
    # Insert duplicates at random offsets in a single O(N) pass
    ins_pos = sorted(int(x) for x in rng.integers(0, n_unique, size=len(dup_rows)))
    merged = []
    dp = 0
    for i, r in enumerate(out_rows):
        merged.append(r)
        while dp < len(ins_pos) and ins_pos[dp] == i:
            merged.append(dup_rows[dp])
            dp += 1
    while dp < len(dup_rows):
        merged.append(dup_rows[dp])
        dp += 1

    fields = [
        "suspense_id",
        "clearing_pool",
        "entry_date",
        "clear_date",
        "settlement_status",
        "currency_pair",
        "clearing_calendar_window",
        "suspense_sgd",
        "recovered_sgd",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["nostro"]), fields, merged)


def write_pool_corridor_mix(target_dir, w, rng):
    """Write clearing_pool_corridor_mix_2025_2027.csv (6 pools x 9 corridors x 36 months = 1,944 rows)."""
    d1 = w["d1"]
    pvol = d1["pool_vol_c_p_t"]  # (9, 6, 36) SGD B
    ptot = d1["pool_tot_vol"]    # (6, 36) SGD B

    rows = []
    corr_order = [0, 7, 2, 5, 3, 6, 1, 4, 8]
    for m in range(C.N_MONTHS):
        md = WD.month_end_date(m)
        for p, pname in enumerate(C.POOLS):
            pt_m = float(ptot[p, m]) * 1000.0
            for c in corr_order:
                rv_m = float(pvol[c, p, m]) * 1000.0
                sh = rv_m / pt_m if pt_m > 0 else 0.0
                rows.append({
                    "clearing_pool": pname,
                    "corridor_id": C.CORRIDORS[c],
                    "month_date": _fmt_date(md, rng, p_dmy=0.20),
                    "routed_volume_sgd_m": f"{rv_m:.4f}",
                    "pool_total_volume_sgd_m": f"{pt_m:.4f}",
                    "pool_routing_share": f"{sh:.6f}",
                })
    fields = [
        "clearing_pool",
        "corridor_id",
        "month_date",
        "routed_volume_sgd_m",
        "pool_total_volume_sgd_m",
        "pool_routing_share",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["pool_mix"]), fields, rows)


def write_velocity_panel(target_dir, w, rng):
    """Write velocity_rule_anomaly_panel_2025_2027.csv (9 corridors x 4 sub-tiers x 36 months + mess)."""
    d2 = w["d2_pack"]
    vol = d2["vol_c_t"]           # (9, 36) SGD B
    k_ct = d2["k_c_t"]            # (9, 36)
    ploss = d2["prim_loss_c_t"]   # (9, 36) SGD M

    n_tiers = len(WD.SUB_TIERS)
    tier_base = np.array([s[1] for s in WD.SUB_TIERS])
    n_active = C.N_CORR * n_tiers * C.N_MONTHS
    n_junk = 14
    ids = _non_const_ids("VRP", n_active + n_junk, rng, start=31050, lo=3, hi=21)
    id_ptr = 0

    rows = []
    corr_order = [3, 0, 7, 2, 8, 5, 1, 6, 4]
    for m in range(C.N_MONTHS):
        md = WD.month_end_date(m)
        for c in corr_order:
            v_tot = float(vol[c, m]) * 1000.0
            l_tot = float(ploss[c, m])
            k_val = float(k_ct[c, m])

            v_sh = rng.dirichlet(tier_base * 45.0)
            v_parts = np.round(v_tot * v_sh, 4)
            v_parts[-1] = round(v_tot - float(v_parts[:-1].sum()), 4)

            l_sh = v_sh * C._gamma_mult(rng, 40.0, n_tiers)
            l_sh /= l_sh.sum()
            l_parts = np.round(l_tot * l_sh, 6)
            l_parts[-1] = round(l_tot - float(l_parts[:-1].sum()), 6)

            for ti, (tname, _) in enumerate(WD.SUB_TIERS):
                far = max(0.35, (0.75 + 0.42 * k_val + 0.14 * ti) * float(C._gamma_mult(rng, 45.0, 1)[0]))
                rows.append({
                    "panel_id": ids[id_ptr],
                    "corridor_id": C.CORRIDORS[c],
                    "sub_tier": tname,
                    "account_status": "ACTIVE",
                    "month_date": _fmt_date(md, rng, p_dmy=0.32),
                    "velocity_rule_k": f"{k_val:.2f}",
                    "cleared_volume_sgd_m": f"{float(v_parts[ti]):.4f}",
                    "single_tx_velocity_loss_sgd_m": f"{float(l_parts[ti]):.6f}",
                    "false_alarm_rate_pct": f"{far:.2f}",
                })
                id_ptr += 1

    # Add 14 CANCELLED / TEST_SANDBOX rows
    for k in range(n_junk):
        c = int(rng.integers(0, C.N_CORR))
        ti = int(rng.integers(0, n_tiers))
        md = WD.month_end_date(int(rng.integers(0, C.N_MONTHS)))
        st = "CANCELLED" if (k % 2 == 0) else "TEST_SANDBOX"
        rows.append({
            "panel_id": ids[id_ptr],
            "corridor_id": C.CORRIDORS[c],
            "sub_tier": WD.SUB_TIERS[ti][0],
            "account_status": st,
            "month_date": _fmt_date(md, rng, p_dmy=0.35),
            "velocity_rule_k": f"{float(rng.uniform(2.5, 7.8)):.2f}",
            "cleared_volume_sgd_m": f"{float(rng.uniform(40.0, 320.0)):.4f}",
            "single_tx_velocity_loss_sgd_m": f"{float(rng.uniform(0.01, 0.25)):.6f}",
            "false_alarm_rate_pct": f"{float(rng.uniform(1.5, 4.9)):.2f}",
        })
        id_ptr += 1

    # Add ~1.2% exact duplicate primary-key retries
    n_dups = 16
    for idx in rng.choice(n_active, size=n_dups, replace=False):
        rows.append(dict(rows[int(idx)]))

    perm = rng.permutation(len(rows))
    rows = [rows[int(i)] for i in perm]

    fields = [
        "panel_id",
        "corridor_id",
        "sub_tier",
        "account_status",
        "month_date",
        "velocity_rule_k",
        "cleared_volume_sgd_m",
        "single_tx_velocity_loss_sgd_m",
        "false_alarm_rate_pct",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["velocity"]), fields, rows)


def write_batch_settlement(target_dir, w, rng):
    """Write batch_subaccount_settlement_2025_2027.csv (LARGE messy CSV #2, ~26,500 rows).
    Zero adversary vs ERP split column; aggregates exactly to core.py's payroll_vol, supplier_vol,
    and batch_outflow_c_t by (corridor_id, month).
    """
    d2 = w["d2_pack"]
    pay_ct = d2["payroll_vol_c_t"]     # (9, 36) SGD M
    sup_ct = d2["supplier_vol_c_t"]    # (9, 36) SGD M
    out_ct = d2["batch_outflow_c_t"]   # (9, 36) SGD M
    adv_ct = d2["adv_split_c_t"]       # (9, 36) SGD M (used only for realistic intra-month dispersion, never shipped)

    raw_entries = []
    for m in range(C.N_MONTHS):
        y, mo = WD.month_index_to_ym(m)
        last_d = calendar.monthrange(y, mo)[1]
        for c, cname in enumerate(C.CORRIDORS):
            n_b = int(rng.integers(72, 91))
            days = rng.integers(1, last_d + 1, size=n_b)
            # Heavier ERP payroll weighting on mid-month (14-16) and month-end (25-31)
            pay_prior = np.where((days >= 25) | ((days >= 14) & (days <= 16)), 2.8, 1.0)
            sup_prior = np.where((days <= 5) | (days >= 20), 1.9, 1.1)

            pay_w = rng.dirichlet(pay_prior * 1.4)
            sup_w = rng.dirichlet(sup_prior * 1.4)

            pay_tot = float(pay_ct[c, m])
            sup_tot = float(sup_ct[c, m])
            out_tot = float(out_ct[c, m])

            pay_parts = np.round(pay_tot * pay_w, 6)
            pay_parts[-1] = round(pay_tot - float(pay_parts[:-1].sum()), 6)
            sup_parts = np.round(sup_tot * sup_w, 6)
            sup_parts[-1] = round(sup_tot - float(sup_parts[:-1].sum()), 6)

            # Construct realistic daily batch outflow weights tied to ERP + residual activity, summing EXACTLY to out_tot
            base_part = (0.22 * float(C.S2_ERP_BASE_M[c]) + float(adv_ct[c, m])) / n_b
            raw_out_w = np.maximum(
                1e-6,
                (base_part + 0.88 * pay_parts + 0.72 * sup_parts) * C._gamma_mult(rng, 65.0, n_b),
            )
            raw_out_w /= raw_out_w.sum()
            out_parts = np.round(out_tot * raw_out_w, 6)
            out_parts[-1] = round(out_tot - float(out_parts[:-1].sum()), 6)
            if out_parts[-1] <= 0:
                out_parts = np.maximum(1e-5, out_parts)
                out_parts *= out_tot / out_parts.sum()
                out_parts = np.round(out_parts, 6)
                out_parts[-1] = round(out_tot - float(out_parts[:-1].sum()), 6)

            for j in range(n_b):
                sd = dt.date(y, mo, int(days[j]))
                clients = max(1, int(rng.poisson(max(2.0, float(pay_parts[j]) * 480.0))))
                sub_tx = max(4, int(rng.poisson(max(8.0, float(out_parts[j]) * 1850.0))))
                raw_entries.append((
                    sd, cname, sd, "SETTLED", clients,
                    float(pay_parts[j]), float(sup_parts[j]), sub_tx, float(out_parts[j]),
                ))

    # Add 144 CANCELLED / TEST_SANDBOX rows
    n_junk = 144
    for k in range(n_junk):
        m = int(rng.integers(0, C.N_MONTHS))
        y, mo = WD.month_index_to_ym(m)
        last_d = calendar.monthrange(y, mo)[1]
        sd = dt.date(y, mo, int(rng.integers(1, last_d + 1)))
        cname = C.CORRIDORS[int(rng.integers(0, C.N_CORR))]
        st = "CANCELLED" if (k % 2 == 0) else "TEST_SANDBOX"
        pv = round(float(rng.uniform(0.002, 0.035)), 6)
        sv = round(float(rng.uniform(0.001, 0.025)), 6)
        ov = round(float(rng.uniform(0.005, 0.065)), 6)
        raw_entries.append((
            sd, cname, sd, st, int(rng.integers(1, 25)), pv, sv, int(rng.integers(6, 120)), ov,
        ))

    order_key = np.array([e[0].toordinal() + float(rng.random()) for e in raw_entries])
    sort_idx = np.argsort(order_key)
    raw_entries = [raw_entries[int(i)] for i in sort_idx]

    n_unique = len(raw_entries)
    ids = _non_const_ids("BCH", n_unique, rng, start=504200, lo=3, hi=25)

    rows = []
    for idx, rec in enumerate(raw_entries):
        _, cname, sd, st, clients, pv, sv, sub_tx, ov = rec
        rows.append({
            "batch_id": ids[idx],
            "corridor_id": cname,
            "settlement_date": _fmt_date(sd, rng, p_dmy=0.35),
            "batch_status": st,
            "erp_payroll_clients": str(clients),
            "scheduled_payroll_vol_sgd_m": f"{pv:.6f}",
            "supplier_batch_vol_sgd_m": f"{sv:.6f}",
            "sub_tx_count": str(sub_tx),
            "batch_split_outflow_sgd_m": _fmt_amt(ov, 6, rng, p_sgd=0.02, p_space=0.015),
        })

    # Add ~1.2% exact duplicate primary-key file retries
    n_dups = int(round(0.012 * n_unique))
    dup_idxs = rng.choice(n_unique, size=n_dups, replace=False)
    dup_rows = [dict(rows[int(idx)]) for idx in dup_idxs]
    ins_pos = sorted(int(x) for x in rng.integers(0, n_unique, size=len(dup_rows)))
    merged = []
    dp = 0
    for i, r in enumerate(rows):
        merged.append(r)
        while dp < len(ins_pos) and ins_pos[dp] == i:
            merged.append(dup_rows[dp])
            dp += 1
    while dp < len(dup_rows):
        merged.append(dup_rows[dp])
        dp += 1

    fields = [
        "batch_id",
        "corridor_id",
        "settlement_date",
        "batch_status",
        "erp_payroll_clients",
        "scheduled_payroll_vol_sgd_m",
        "supplier_batch_vol_sgd_m",
        "sub_tx_count",
        "batch_split_outflow_sgd_m",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["batch"]), fields, merged)


def write_corp_ato_monthly(target_dir, w, rng):
    """Write corp_treasury_ato_monthly_2025_2027.csv (9 corridors x 36 months = 324 rows)."""
    d3 = w["d3_pack"]
    leg_e = d3["leg_exp_c_t"]
    fido_e = d3["fido_exp_c_t"]
    leg_l = d3["leg_ato_c_t"]
    fido_l = d3["fido_ato_c_t"]

    rows = []
    corr_order = [2, 8, 4, 7, 0, 5, 6, 3, 1]
    for m in range(C.N_MONTHS):
        md = WD.month_end_date(m)
        for c in corr_order:
            le = float(leg_e[c, m])
            fe = float(fido_e[c, m])
            ll = float(leg_l[c, m])
            fl = float(fido_l[c, m])
            rows.append({
                "corridor_id": C.CORRIDORS[c],
                "month_date": _fmt_date(md, rng, p_dmy=0.25),
                "legacy_exposure_share": f"{le:.6f}",
                "fido2_exposure_share": f"{fe:.6f}",
                "legacy_ato_loss_sgd_m": f"{ll:.6f}",
                "fido2_ato_loss_sgd_m": f"{fl:.6f}",
                "total_ato_loss_sgd_m": f"{(ll + fl):.6f}",
            })
    fields = [
        "corridor_id",
        "month_date",
        "legacy_exposure_share",
        "fido2_exposure_share",
        "legacy_ato_loss_sgd_m",
        "fido2_ato_loss_sgd_m",
        "total_ato_loss_sgd_m",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["ato"]), fields, rows)


def write_credential_registry(target_dir, w, rng):
    """Write corp_credential_renewal_registry_2025_2027.csv (~33,000+ rows).
    Serializes every closed 2025-2027 credential renewal and every surviving Dec-31-2027 active
    credential from world.build_world(), plus Layer 1 inactive/cancelled/duplicate hygiene rows.
    """
    lrows = w["d3_lifecycle"]

    # Assign unique non-constant-step account_ids for all 9 x 2,400 = 21,600 corporate accounts
    n_accts_total = C.N_CORR * C.S3_N_ACCTS_PER_CORR
    acct_ids_flat = _non_const_ids("CTA", n_accts_total, rng, start=140200, lo=3, hi=19)
    acct_id_map = {}
    ptr = 0
    for c in range(C.N_CORR):
        for i in range(C.S3_N_ACCTS_PER_CORR):
            acct_id_map[(c, i)] = acct_ids_flat[ptr]
            ptr += 1

    # Assign realistic intra-month day per account so issue_date and renewal_event_date stay consistent
    acct_day = {}
    for c in range(C.N_CORR):
        days_c = rng.integers(2, 26, size=C.S3_N_ACCTS_PER_CORR)
        for i in range(C.S3_N_ACCTS_PER_CORR):
            acct_day[(c, i)] = int(days_c[i])

    def _m_to_date(m_idx, day_pref):
        y, mo = WD.month_index_to_ym(m_idx)
        last_d = calendar.monthrange(y, mo)[1]
        return dt.date(y, mo, min(day_pref, last_d))

    n_valid = len(lrows)
    n_junk = 168  # 110 INACTIVE_PRE25 + 58 CANCELLED / TEST_SANDBOX
    cred_ids = _non_const_ids("CRD", n_valid + n_junk, rng, start=302100, lo=5, hi=29)

    rows = []
    tier_names = ("STANDARD_TOKEN", "ENTERPRISE_HSM")
    for idx, rec in enumerate(lrows):
        c = rec["corr_idx"]
        i = rec["acct_idx"]
        dpref = acct_day[(c, i)]
        iss_d = _m_to_date(rec["issue_m"], dpref)
        nom_d = _m_to_date(rec["nom_exp_m"], dpref)
        ev_d = _m_to_date(rec["event_m"], dpref) if rec["event_m"] is not None else None
        p_nom_dmy = 0.38
        rows.append({
            "credential_id": cred_ids[idx],
            "account_id": acct_id_map[(c, i)],
            "corridor_id": C.CORRIDORS[c],
            "credential_tier": tier_names[rec["tier"]],
            "auth_type": rec["auth_type"],
            "annual_exposure_weight": f"{rec['weight']:.6f}",
            "issue_date": _fmt_date(iss_d, rng, p_dmy=0.35),
            "term_months": str(rec["term_months"]),
            "nominal_expiry_date": _fmt_date(nom_d, rng, p_dmy=p_nom_dmy),
            "renewal_event_date": _fmt_date(ev_d, rng, p_dmy=0.35) if ev_d is not None else "",
            "renewal_event_type": rec["event_type"],
        })

    # Add 168 INACTIVE_PRE25 / CANCELLED / TEST_SANDBOX rows (strictly <= 2027-12-31)
    junk_acct_ids = _non_const_ids("CTA", n_junk, rng, start=890100, lo=7, hi=31)
    for k in range(n_junk):
        c = int(rng.integers(0, C.N_CORR))
        tr = int(rng.integers(0, 2))
        term = 24 if tr == 0 else 48
        if k < 110:
            ev_type = "INACTIVE_PRE25"
            nom_m = int(rng.integers(-18, 0))
            iss_m = nom_m - term
            ev_m = nom_m
        else:
            ev_type = "CANCELLED" if (k % 2 == 0) else "TEST_SANDBOX"
            iss_m = int(rng.integers(0, 28))
            nom_m = min(35, iss_m + 6)
            ev_m = None
        dpref = int(rng.integers(3, 25))
        iss_d = _m_to_date(iss_m, dpref)
        nom_d = _m_to_date(nom_m, dpref)
        ev_d = _m_to_date(ev_m, dpref) if ev_m is not None else None
        rows.append({
            "credential_id": cred_ids[n_valid + k],
            "account_id": junk_acct_ids[k],
            "corridor_id": C.CORRIDORS[c],
            "credential_tier": tier_names[tr],
            "auth_type": "LEGACY_KEY",
            "annual_exposure_weight": f"{float(rng.uniform(0.7, 2.4)):.6f}",
            "issue_date": _fmt_date(iss_d, rng, p_dmy=0.40),
            "term_months": str(term),
            "nominal_expiry_date": _fmt_date(nom_d, rng, p_dmy=0.40),
            "renewal_event_date": _fmt_date(ev_d, rng, p_dmy=0.40) if ev_d is not None else "",
            "renewal_event_type": ev_type,
        })

    # Add ~1.1% exact duplicate primary-key sync retries
    n_dups = int(round(0.011 * n_valid))
    for idx in rng.choice(n_valid, size=n_dups, replace=False):
        rows.append(dict(rows[int(idx)]))

    perm = rng.permutation(len(rows))
    rows = [rows[int(i)] for i in perm]

    fields = [
        "credential_id",
        "account_id",
        "corridor_id",
        "credential_tier",
        "auth_type",
        "annual_exposure_weight",
        "issue_date",
        "term_months",
        "nominal_expiry_date",
        "renewal_event_date",
        "renewal_event_type",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["registry"]), fields, rows)


def write_distractor_leases(target_dir, rng):
    """Write unlabelled corporate facility distractor #1: marina_bay_datacentre_leases_2027.csv (~186 rows)."""
    sites = [
        ("Marina Bay Core Vault", 42, 34500.0, 21400.0),
        ("Jurong West DR Cage", 36, 28100.0, 17900.0),
        ("Changi North Backup Suite", 28, 22400.0, 14600.0),
        ("Tampines Network PoP", 18, 13900.0, 9800.0),
        ("Tuas Cold-Standby Hall", 24, 16200.0, 11200.0),
    ]
    approvers = [WD.PEOPLE["ops"], WD.PEOPLE["treasury"]]
    entries = []
    for mo in range(1, 13):
        # Vary row count per month organically (13..18 invoices/month -> ~186 total, no identical counts)
        n_inv = int(rng.integers(13, 19))
        for j in range(n_inv):
            site, racks_b, kwh_b, lease_b = sites[int(rng.integers(0, len(sites)))]
            day_lim = 26 if mo == 12 else calendar.monthrange(2027, mo)[1]
            inv_d = dt.date(2027, mo, int(rng.integers(1, day_lim + 1)))
            racks = max(6, int(round(racks_b * float(rng.uniform(0.75, 1.25)))))
            kwh = round(kwh_b * float(C._gamma_mult(rng, 40.0, 1)[0]), 1)
            lease = round(lease_b * float(C._gamma_mult(rng, 55.0, 1)[0]), 2)
            entries.append((inv_d, site, racks, kwh, lease, approvers[int(rng.integers(0, 2))]))

    entries.sort(key=lambda x: x[0])
    ids = _non_const_ids("MBD", len(entries), rng, start=71200, lo=3, hi=19)
    rows = []
    for idx, (inv_d, site, racks, kwh, lease, appr) in enumerate(entries):
        rows.append({
            "lease_invoice_id": ids[idx],
            "billing_date": _fmt_date(inv_d, rng, p_dmy=0.30),
            "facility_site": site,
            "rack_units": str(racks),
            "power_draw_kwh": f"{kwh:.1f}",
            "monthly_lease_sgd": f"{lease:.2f}",
            "approved_by": appr,
        })
    fields = [
        "lease_invoice_id",
        "billing_date",
        "facility_site",
        "rack_units",
        "power_draw_kwh",
        "monthly_lease_sgd",
        "approved_by",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["dist_leases"]), fields, rows)


def write_distractor_fees(target_dir, rng):
    """Write unlabelled regulatory fee distractor #2: mas_liquidity_facility_fees_2027.csv (~214 rows)."""
    tiers = [
        ("INTRADAY_REPO_T1", 185.0, 14200.0, 3150.0),
        ("STANDING_FACILITY_T2", 120.0, 9850.0, 2400.0),
        ("OVERNIGHT_BUFFER_T3", 75.0, 6100.0, 1750.0),
    ]
    entries = []
    for mo in range(1, 13):
        n_rec = int(rng.integers(15, 22))
        for _ in range(n_rec):
            bcode = WD.PARTICIPANT_BANKS[int(rng.integers(0, len(WD.PARTICIPANT_BANKS)))][0]
            tname, coll_b, fee_b, cust_b = tiers[int(rng.integers(0, len(tiers)))]
            day_lim = 27 if mo == 12 else calendar.monthrange(2027, mo)[1]
            bd = dt.date(2027, mo, int(rng.integers(1, day_lim + 1)))
            coll = round(coll_b * float(C._gamma_mult(rng, 25.0, 1)[0]), 2)
            draws = max(1, int(rng.poisson(7.5)))
            sfee = round(fee_b * float(C._gamma_mult(rng, 35.0, 1)[0]), 2)
            cfee = round(cust_b * float(C._gamma_mult(rng, 40.0, 1)[0]), 2)
            entries.append((bd, bcode, tname, coll, draws, sfee, cfee))

    entries.sort(key=lambda x: x[0])
    ids = _non_const_ids("MLF", len(entries), rng, start=82400, lo=4, hi=23)
    rows = []
    for idx, (bd, bcode, tname, coll, draws, sfee, cfee) in enumerate(entries):
        rows.append({
            "fee_record_id": ids[idx],
            "billing_date": _fmt_date(bd, rng, p_dmy=0.25),
            "member_bank_code": bcode,
            "facility_tier": tname,
            "pledged_sgs_collateral_sgd_m": f"{coll:.2f}",
            "intraday_draw_count": str(draws),
            "standing_facility_fee_sgd": f"{sfee:.2f}",
            "custody_admin_fee_sgd": f"{cfee:.2f}",
        })
    fields = [
        "fee_record_id",
        "billing_date",
        "member_bank_code",
        "facility_tier",
        "pledged_sgs_collateral_sgd_m",
        "intraday_draw_count",
        "standing_facility_fee_sgd",
        "custody_admin_fee_sgd",
    ]
    return _write_csv(os.path.join(target_dir, WD.FILES["dist_fees"]), fields, rows)


def write_all(target_dir, w=None):
    """Write all 10 CSV files deterministically into target_dir and return row counts."""
    if w is None:
        w = WD.build_world(C.PRIMARY_SEED)
    rng = np.random.default_rng(C.PRIMARY_SEED * 100 + 57)
    counts = {}
    counts[WD.FILES["disputes"]] = write_dispute_ledger(target_dir, w, rng)
    counts[WD.FILES["consortium"]] = write_consortium_benchmark(target_dir, w, rng)
    counts[WD.FILES["nostro"]] = write_nostro_suspense(target_dir, w, rng)
    counts[WD.FILES["pool_mix"]] = write_pool_corridor_mix(target_dir, w, rng)
    counts[WD.FILES["velocity"]] = write_velocity_panel(target_dir, w, rng)
    counts[WD.FILES["batch"]] = write_batch_settlement(target_dir, w, rng)
    counts[WD.FILES["ato"]] = write_corp_ato_monthly(target_dir, w, rng)
    counts[WD.FILES["registry"]] = write_credential_registry(target_dir, w, rng)
    counts[WD.FILES["dist_leases"]] = write_distractor_leases(target_dir, rng)
    counts[WD.FILES["dist_fees"]] = write_distractor_fees(target_dir, rng)
    return counts


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    print(write_all(out))
