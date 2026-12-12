#!/usr/bin/env python3
"""Generate all 11 CSV datasets under target/ directly from core.py's exact stochastic arrays."""
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402
import world  # noqa: E402


def _fmt_cad_k(val, rng, pct_prefix=0.14):
    """Format a CAD thousands float cleanly, adding realistic CAD currency prefix/spaces on a small share."""
    r = rng.random()
    if r < pct_prefix * 0.65:
        return f"CAD {val:,.2f}"
    if r < pct_prefix:
        return f" {val:.2f} "
    return f"{val:.2f}"


def _fmt_bps(val, rng, pct_suffix=0.18):
    r = rng.random()
    if r < pct_suffix * 0.70:
        return f"{val:.2f} bps"
    if r < pct_suffix:
        return f" {val:.2f} "
    return f"{val:.2f}"


def _fmt_status(val, rng, pct_ws=0.07):
    if rng.random() < pct_ws:
        return f" {val} "
    return val


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)


def _split_amount_exact(total_val, weights, decimals=2):
    """Split total_val across len(weights) buckets rounding to `decimals` so sum == round(total_val, decimals)."""
    w = np.asarray(weights, dtype=float)
    w = w / np.sum(w)
    raw = np.round(total_val * w, decimals)
    target_total = round(float(total_val), decimals)
    diff = round(target_total - float(np.sum(raw)), decimals)
    # Place rounding residual on the largest bucket so every bucket stays strictly positive
    idx_max = int(np.argmax(raw))
    raw[idx_max] = round(float(raw[idx_max]) + diff, decimals)
    return raw


def generate_step1_csvs(out_dir, rec1, rng):
    """Generate factoring_fee_ledger.csv, bank_lockbox_clearings.csv, seller_reserve_settlements.csv,
    and fy28_portfolio_turnover_plan.csv directly from core.py rec1."""
    n_sellers = 36
    T = core.S1_N_MONTHS
    n_desks = len(core.S1_DESK_ASSIGNMENT)

    # Split each seller-month formal logged dispute into logged_credit_dispute (~64%) + posted_credit_memo (~36%)
    # with stochastic variation so both sum identically to seller_logged_disp[s, t] * 1000.0
    seller_disp_k = np.zeros((n_sellers, T))
    seller_memo_k = np.zeros((n_sellers, T))
    desk_disp_k = np.zeros((n_desks, T))
    desk_memo_k = np.zeros((n_desks, T))

    # 1. factoring_fee_ledger.csv (~2,670 rows)
    ledger_clean = []
    entry_ids = world.make_nonconstant_ids("ENT_", n_sellers * T + 80, 14000, 3, 21, rng, width=6)
    eid_ptr = 0
    for t, ym in enumerate(world.MONTHS_S1):
        for s in range(n_sellers):
            p_idx = int(rec1["seller_port"][s])
            d_idx = int(rec1["seller_desk"][s])
            p_code = world.PORTFOLIOS[p_idx]
            cfg = core.S1_TRUE[p_code]

            vol_k = round(float(rec1["seller_vol"][s, t]) * 1000.0, 2)
            # Historical billed fee rate fluctuates realistically (+/- 3.5 bps) around contracted schedule
            hist_fee_rate = max(0.015, cfg["gross_fee_rate"] + float(rng.normal(0.0, 0.00035)))
            fee_k = round(vol_k * hist_fee_rate, 2)

            tot_formal_k = round(float(rec1["seller_logged_disp"][s, t]) * 1000.0, 2)
            disp_share = float(np.clip(rng.normal(0.64, 0.06), 0.42, 0.84))
            d_k = round(tot_formal_k * disp_share, 2)
            m_k = round(tot_formal_k - d_k, 2)
            seller_disp_k[s, t] = d_k
            seller_memo_k[s, t] = m_k
            desk_disp_k[d_idx, t] += d_k
            desk_memo_k[d_idx, t] += m_k

            ledger_clean.append([
                entry_ids[eid_ptr],
                world.SELLER_IDS[s],
                p_code,
                world.DESK_IDS[d_idx],
                ym,
                _fmt_cad_k(vol_k, rng, pct_prefix=0.10),
                _fmt_cad_k(fee_k, rng, pct_prefix=0.06),
                f"{d_k:.2f}",
                f"{m_k:.2f}",
                _fmt_status("POSTED", rng, pct_ws=0.07),
            ])
            eid_ptr += 1

    # Add realistic Layer 1 mess: ~54 exact PK duplicates + ~34 VOID_CANCELLED draft entries
    dup_idx = rng.choice(len(ledger_clean), size=54, replace=False)
    ledger_dups = [list(ledger_clean[i]) for i in dup_idx]
    ledger_voids = []
    for _ in range(34):
        s = int(rng.integers(0, n_sellers))
        t = int(rng.integers(0, T))
        p_code = world.PORTFOLIOS[int(rec1["seller_port"][s])]
        d_idx = int(rec1["seller_desk"][s])
        v_k = round(float(rng.uniform(4200.0, 18500.0)), 2)
        f_k = round(v_k * core.S1_TRUE[p_code]["gross_fee_rate"], 2)
        ledger_voids.append([
            entry_ids[eid_ptr],
            world.SELLER_IDS[s],
            p_code,
            world.DESK_IDS[d_idx],
            world.MONTHS_S1[t],
            f"{v_k:.2f}",
            f"{f_k:.2f}",
            f"{round(v_k * 0.0022, 2):.2f}",
            f"{round(v_k * 0.0011, 2):.2f}",
            "VOID_CANCELLED",
        ])
        eid_ptr += 1

    ledger_all = ledger_clean + ledger_dups + ledger_voids
    perm = rng.permutation(len(ledger_all))
    ledger_all = [ledger_all[i] for i in perm]
    _write_csv(
        os.path.join(out_dir, "factoring_fee_ledger.csv"),
        [
            "entry_id", "seller_id", "portfolio_code", "lockbox_desk_id",
            "billing_month", "gross_invoice_volume_cad_k", "booked_fee_revenue_cad_k",
            "logged_credit_dispute_cad_k", "posted_credit_memo_cad_k", "entry_status",
        ],
        ledger_all,
    )

    # 2. seller_reserve_settlements.csv (~2,670 rows)
    stmt_ids = world.make_nonconstant_ids("STM_", n_sellers * T + 80, 31000, 3, 23, rng, width=6)
    sid_ptr = 0
    res_clean = []
    for s in range(n_sellers):
        open_k = round(float(rec1["seller_vol"][s, 0]) * 1000.0 * float(rng.uniform(0.18, 0.24)), 2)
        for t, ym in enumerate(world.MONTHS_S1):
            vol_k = round(float(rec1["seller_vol"][s, t]) * 1000.0, 2)
            hold_k = round(vol_k * float(rng.uniform(0.085, 0.115)), 2)
            reb_k = round(float(rec1["seller_rebate"][s, t]) * 1000.0, 2)
            target_close_k = round(vol_k * float(rng.uniform(0.18, 0.23)), 2)
            rel_k = round(max(0.0, open_k + hold_k - reb_k - target_close_k), 2)
            close_k = round(open_k + hold_k - reb_k - rel_k, 2)
            res_clean.append([
                stmt_ids[sid_ptr],
                world.SELLER_IDS[s],
                ym,
                f"{open_k:.2f}",
                f"{hold_k:.2f}",
                _fmt_cad_k(reb_k, rng, pct_prefix=0.10),
                f"{rel_k:.2f}",
                f"{close_k:.2f}",
                _fmt_status("SETTLED", rng, pct_ws=0.07),
            ])
            open_k = close_k
            sid_ptr += 1

    res_dup_idx = rng.choice(len(res_clean), size=52, replace=False)
    res_dups = [list(res_clean[i]) for i in res_dup_idx]
    res_voids = []
    for _ in range(32):
        s = int(rng.integers(0, n_sellers))
        t = int(rng.integers(0, T))
        op = round(float(rng.uniform(2500.0, 6200.0)), 2)
        hd = round(float(rng.uniform(1200.0, 2800.0)), 2)
        rb = round(float(rng.uniform(45.0, 210.0)), 2)
        rl = round(max(0.0, hd - rb), 2)
        cl = round(op + hd - rb - rl, 2)
        res_voids.append([
            stmt_ids[sid_ptr],
            world.SELLER_IDS[s],
            world.MONTHS_S1[t],
            f"{op:.2f}", f"{hd:.2f}", f"{rb:.2f}", f"{rl:.2f}", f"{cl:.2f}",
            "VOID_REVERSED",
        ])
        sid_ptr += 1

    res_all = res_clean + res_dups + res_voids
    perm = rng.permutation(len(res_all))
    res_all = [res_all[i] for i in perm]
    _write_csv(
        os.path.join(out_dir, "seller_reserve_settlements.csv"),
        [
            "statement_id", "seller_id", "settlement_month", "opening_reserve_cad_k",
            "holdback_contribution_cad_k", "commercial_rebate_chargeback_cad_k",
            "reserve_release_cad_k", "closing_reserve_cad_k", "statement_status",
        ],
        res_all,
    )

    # 3. bank_lockbox_clearings.csv (Large Messy CSV #1: ~27,250 rows across 12 desks x 72 months)
    # Vary wire count realistically per desk-month (26 to 35 wires) so counts are never identical across periods/desks.
    # Recompute exact desk-month sums from the rounded seller ledger so gross face, logged dispute, and posted memo
    # tie out to $0.01k identically, and unlogged gap equals rec1["raw_gap_desk"][d, t] * 1000.0 identically!
    desk_vol_k = np.zeros((n_desks, T))
    for t in range(T):
        for s in range(n_sellers):
            d_idx = int(rec1["seller_desk"][s])
            desk_vol_k[d_idx, t] += round(float(rec1["seller_vol"][s, t]) * 1000.0, 2)

    wire_counts = rng.integers(26, 36, size=(n_desks, T))
    total_clean_wires = int(np.sum(wire_counts))
    n_void_wires = 340
    wire_ids = world.make_nonconstant_ids("WIR_", total_clean_wires + n_void_wires + 20, 102000, 2, 13, rng, width=7)
    wid_ptr = 0
    wires_clean = []

    for t, ym in enumerate(world.MONTHS_S1):
        bdays = world.business_days_in_month(ym)
        for d in range(n_desks):
            nw = int(wire_counts[d, t])
            tot_v = round(float(desk_vol_k[d, t]), 2)
            tot_ld = round(float(desk_disp_k[d, t]), 2)
            tot_pm = round(float(desk_memo_k[d, t]), 2)
            tot_gap = round(float(rec1["raw_gap_desk"][d, t]) * 1000.0, 2)

            w_vol = rng.dirichlet(np.full(nw, 4.5))
            # Slightly jittered weights for disputes, memos, and cash gaps so wires have realistic cross-wire dispersion
            w_ld = w_vol * rng.lognormal(0.0, 0.22, size=nw)
            w_pm = w_vol * rng.lognormal(0.0, 0.25, size=nw)
            w_gap = w_vol * rng.lognormal(0.0, 0.18, size=nw)

            v_arr = _split_amount_exact(tot_v, w_vol, decimals=2)
            ld_arr = _split_amount_exact(tot_ld, w_ld, decimals=2)
            pm_arr = _split_amount_exact(tot_pm, w_pm, decimals=2)
            gap_arr = _split_amount_exact(tot_gap, w_gap, decimals=2)

            # Sample clearing dates from business days in month ym
            day_idxs = np.sort(rng.integers(0, len(bdays), size=nw))
            for k in range(nw):
                gross_k = float(v_arr[k])
                ld_k = float(ld_arr[k])
                pm_k = float(pm_arr[k])
                gap_k = float(gap_arr[k])
                cash_k = round(gross_k - ld_k - pm_k - gap_k, 2)
                inv_cnt = int(max(8, round(gross_k / float(rng.uniform(34.0, 58.0)))))
                c_date = world.format_date_messy(bdays[int(day_idxs[k])], rng, pct_canadian=0.25)
                wires_clean.append([
                    wire_ids[wid_ptr],
                    c_date,
                    ym,
                    world.DESK_IDS[d],
                    inv_cnt,
                    _fmt_cad_k(gross_k, rng, pct_prefix=0.14),
                    _fmt_cad_k(cash_k, rng, pct_prefix=0.14),
                    f"{ld_k:.2f}",
                    f"{pm_k:.2f}",
                    _fmt_status("CLEARED", rng, pct_ws=0.07),
                ])
                wid_ptr += 1

    # Add realistic Layer 1 mess: 580 exact PK duplicates + 340 VOID_REVERSED bank wire reversals
    w_dup_idx = rng.choice(len(wires_clean), size=580, replace=False)
    wires_dups = [list(wires_clean[i]) for i in w_dup_idx]
    wires_voids = []
    for _ in range(n_void_wires):
        t = int(rng.integers(0, T))
        d = int(rng.integers(0, n_desks))
        ym = world.MONTHS_S1[t]
        bdays = world.business_days_in_month(ym)
        c_date = world.format_date_messy(bdays[int(rng.integers(0, len(bdays)))], rng, pct_canadian=0.25)
        gk = round(float(rng.uniform(950.0, 3400.0)), 2)
        ldk = round(gk * float(rng.uniform(0.001, 0.003)), 2)
        pmk = round(gk * float(rng.uniform(0.0005, 0.0015)), 2)
        ck = round(gk - ldk - pmk - gk * 0.009, 2)
        wires_voids.append([
            wire_ids[wid_ptr],
            c_date,
            ym,
            world.DESK_IDS[d],
            int(rng.integers(14, 72)),
            f"{gk:.2f}",
            f"{ck:.2f}",
            f"{ldk:.2f}",
            f"{pmk:.2f}",
            "VOID_REVERSED",
        ])
        wid_ptr += 1

    wires_all = wires_clean + wires_dups + wires_voids
    perm = rng.permutation(len(wires_all))
    wires_all = [wires_all[i] for i in perm]
    _write_csv(
        os.path.join(out_dir, "bank_lockbox_clearings.csv"),
        [
            "wire_id", "clearing_date", "clearing_month", "lockbox_desk_id",
            "wire_invoice_count", "batch_gross_face_cad_k", "wire_cash_received_cad_k",
            "logged_dispute_deduction_cad_k", "posted_memo_deduction_cad_k", "wire_status",
        ],
        wires_all,
    )

    # 4. fy28_portfolio_turnover_plan.csv (6 rows, alphabetical)
    plan_rows = []
    for p in world.PORTFOLIOS_ALPHA:
        cfg = core.S1_TRUE[p]
        plan_rows.append([
            p,
            world.PORTFOLIO_LABELS[p],
            f"{cfg['fy28_turnover_cad_m']:.2f}",
            f"{cfg['gross_fee_rate']:.4f}",
        ])
    _write_csv(
        os.path.join(out_dir, "fy28_portfolio_turnover_plan.csv"),
        ["portfolio_code", "portfolio_name", "fy28_planned_turnover_cad_m", "contracted_gross_fee_rate"],
        plan_rows,
    )

    return {
        "ledger_rows": len(ledger_all),
        "ledger_clean": len(ledger_clean),
        "reserve_rows": len(res_all),
        "reserve_clean": len(res_clean),
        "wire_rows": len(wires_all),
        "wire_clean": len(wires_clean),
    }


def _orthogonal_facility_offsets(balances, target_sd, rng):
    """Return 6 offsets orthogonal to BOTH ones and balances so simple mean == weighted mean == 0."""
    n = len(balances)
    b = np.asarray(balances, dtype=float)
    A = np.column_stack([np.ones(n), b - np.mean(b)])
    Q, _ = np.linalg.qr(A)
    u = rng.normal(0.0, 1.0, size=n)
    u = u - Q @ (Q.T @ u)
    sd = float(np.std(u))
    if sd < 1e-9:
        return np.zeros(n)
    return u * (target_sd / sd)


def generate_step2_csvs(out_dir, rec2, corra_96, rng):
    """Generate portfolio_funding_carry_monthly.csv, canadian_anchor_buyer_credit_monitor.csv,
    and fy28_buyout_funding_schedules.csv directly from core.py rec2."""
    T_h = core.S2_T_HIST
    n_p = len(world.PORTFOLIOS)
    n_fac = 6

    # 5. portfolio_funding_carry_monthly.csv (~3,580 rows: 36 facilities x 96 months + Layer 1 mess)
    rec_ids = world.make_nonconstant_ids("FND_", n_p * n_fac * T_h + 100, 41000, 3, 19, rng, width=6)
    rid_ptr = 0
    fund_clean = []

    for p in world.PORTFOLIOS:
        ead = core.S2_TRUE[p]["funded_ead_cad_m"]
        facs = world.FACILITIES_BY_PORTFOLIO[p]
        base_shares = rng.dirichlet(np.full(n_fac, 7.0))
        y_series = rec2["Y"][p]

        for t, ym in enumerate(world.MONTHS_S2_HIST):
            tot_bal = ead * float(np.clip(rng.normal(0.95, 0.08), 0.72, 1.18))
            sh = base_shares * rng.lognormal(0.0, 0.09, size=n_fac)
            sh = sh / np.sum(sh)
            bals = np.round(tot_bal * sh, 2)
            # Facility spreads average identically to y_series[t] under BOTH simple mean and balance-weighted mean!
            offs = _orthogonal_facility_offsets(bals, 6.5, rng)
            sps = y_series[t] + offs
            # Round to 4 decimals keeping exact mean parity to y_series[t]
            sps_r = np.round(sps, 4)
            diff = round(float(y_series[t] * n_fac - np.sum(sps_r)), 4)
            sps_r[0] = round(float(sps_r[0]) + diff, 4)

            corra_val = float(corra_96[t])
            for fi in range(n_fac):
                fund_clean.append([
                    rec_ids[rid_ptr],
                    facs[fi],
                    p,
                    ym,
                    f"{bals[fi]:.2f}",
                    f"{corra_val:.2f}",
                    _fmt_bps(float(sps_r[fi]), rng, pct_suffix=0.18),
                    _fmt_status("FINAL", rng, pct_ws=0.07),
                ])
                rid_ptr += 1

    f_dup_idx = rng.choice(len(fund_clean), size=78, replace=False)
    fund_dups = [list(fund_clean[i]) for i in f_dup_idx]
    fund_voids = []
    for _ in range(46):
        p = world.PORTFOLIOS[int(rng.integers(0, n_p))]
        fac = world.FACILITIES_BY_PORTFOLIO[p][int(rng.integers(0, n_fac))]
        t = int(rng.integers(0, T_h))
        fund_voids.append([
            rec_ids[rid_ptr],
            fac,
            p,
            world.MONTHS_S2_HIST[t],
            f"{round(float(rng.uniform(18.0, 62.0)), 2):.2f}",
            f"{float(corra_96[t]):.2f}",
            f"{round(float(rng.uniform(140.0, 480.0)), 2):.2f}",
            "VOID_REVERSED",
        ])
        rid_ptr += 1

    fund_all = fund_clean + fund_dups + fund_voids
    perm = rng.permutation(len(fund_all))
    fund_all = [fund_all[i] for i in perm]
    _write_csv(
        os.path.join(out_dir, "portfolio_funding_carry_monthly.csv"),
        [
            "record_id", "facility_id", "portfolio_code", "funding_month",
            "funded_balance_cad_m", "corra_ref_pct", "warehouse_spread_bps", "record_status",
        ],
        fund_all,
    )

    # 6. canadian_anchor_buyer_credit_monitor.csv (~2,045 rows: 18 anchors x 110 months + Layer 1 mess)
    mon_ids = world.make_nonconstant_ids("MON_", core.S2_N_ANCHORS * core.S2_T_TOTAL + 60, 70100, 3, 17, rng, width=6)
    mid_ptr = 0
    mon_clean = []
    S = rec2["S"]
    for t, ym in enumerate(world.MONTHS_S2):
        status = "REALIZED" if t < core.S2_T_HIST else "SCHEDULED_REFI_WALL"
        for j in range(core.S2_N_ANCHORS):
            mon_clean.append([
                mon_ids[mid_ptr],
                world.ANCHOR_IDS[j],
                world.ANCHOR_NAMES[j],
                ym,
                f"{float(S[j, t]):.6f}",
                _fmt_status(status, rng, pct_ws=0.06),
            ])
            mid_ptr += 1

    m_dup_idx = rng.choice(len(mon_clean), size=44, replace=False)
    mon_dups = [list(mon_clean[i]) for i in m_dup_idx]
    mon_voids = []
    for _ in range(22):
        j = int(rng.integers(0, core.S2_N_ANCHORS))
        t = int(rng.integers(0, core.S2_T_HIST))
        mon_voids.append([
            mon_ids[mid_ptr],
            world.ANCHOR_IDS[j],
            world.ANCHOR_NAMES[j],
            world.MONTHS_S2[t],
            f"{float(rng.uniform(-0.20, 2.40)):.6f}",
            "VOID_REVERSED",
        ])
        mid_ptr += 1

    mon_all = mon_clean + mon_dups + mon_voids
    perm = rng.permutation(len(mon_all))
    mon_all = [mon_all[i] for i in perm]
    _write_csv(
        os.path.join(out_dir, "canadian_anchor_buyer_credit_monitor.csv"),
        [
            "monitor_id", "anchor_buyer_id", "anchor_buyer_name",
            "credit_month", "refinancing_stress_idx", "series_status",
        ],
        mon_all,
    )

    # 7. fy28_buyout_funding_schedules.csv (6 rows, alphabetical)
    sched_rows = []
    for p in world.PORTFOLIOS_ALPHA:
        sched_rows.append([
            p,
            f"{core.S2_TRUE[p]['funded_ead_cad_m']:.2f}",
            f"{world.FY28_CORRA_PCT:.2f}",
        ])
    _write_csv(
        os.path.join(out_dir, "fy28_buyout_funding_schedules.csv"),
        ["portfolio_code", "fy28_funded_ead_cad_m", "fy28_corra_benchmark_pct"],
        sched_rows,
    )

    return {
        "funding_rows": len(fund_all),
        "funding_clean": len(fund_clean),
        "monitor_rows": len(mon_all),
        "monitor_clean": len(mon_clean),
    }


def generate_step3_csvs(out_dir, rec3, rng):
    """Generate obligor_loss_records.csv (Large Messy CSV #2: ~64,850 rows) and fy28_tranche_treaty_terms.csv
    directly from core.py rec3."""
    n_p = len(world.PORTFOLIOS)
    total_clean = sum(len(rec3[p]["obs"]) for p in world.PORTFOLIOS)  # 62,850
    n_voids = 760
    n_dups = 1280

    oq_ids = world.make_nonconstant_ids("OQL_", total_clean + n_voids + 20, 205000, 2, 11, rng, width=7)
    pool_ids_all = world.make_nonconstant_ids("PL_", n_p * 2400 + 40, 11000, 2, 9, rng, width=6)
    ob_ids_all = world.make_nonconstant_ids("OBL_", n_p * 420, 50100, 2, 11, rng, width=6)

    oq_ptr = 0
    pl_ptr = 0
    rows_clean = []

    for p_idx, p in enumerate(world.PORTFOLIOS):
        r = rec3[p]
        obs = r["obs"]
        pq_arr = r["pq"]
        sizes = r["sizes"]
        qtr_pq = r["qtr_pq"]

        # Portfolio-specific obligor roster (420 obligors); ~18% of slots in each quarter reuse an obligor
        # in a second distinct pool of the same quarter (never twice in the same pool!)
        p_obligors = ob_ids_all[p_idx * 420:(p_idx + 1) * 420]
        p_pool_ids = pool_ids_all[pl_ptr:pl_ptr + len(sizes)]
        pl_ptr += len(sizes)

        # Assign obligor_id per (pq_i, slot) quarter by quarter
        obs_by_pq = {}
        for idx_row, pq_i in enumerate(pq_arr):
            obs_by_pq.setdefault(int(pq_i), []).append(idx_row)

        for q_idx, q_str in enumerate(world.QUARTERS_S3):
            s_dates = world.quarter_settlement_dates(q_str)
            q_pqs = np.where(qtr_pq == q_idx)[0]
            # 419 slots in quarter across 96 pools -> vary unique obligors (336..361) so repeat share varies naturally (~14%-20%)
            n_unique_q = int(rng.integers(336, 362))
            q_roster = list(rng.choice(p_obligors, size=n_unique_q, replace=False))
            extra = list(rng.choice(q_roster, size=419 - n_unique_q, replace=False))
            pool_bag = q_roster + extra
            rng.shuffle(pool_bag)

            bag_ptr = 0
            for pq_i in q_pqs:
                row_idxs = obs_by_pq[int(pq_i)]
                n_sz = len(row_idxs)
                # Ensure no duplicate obligor inside the same pool_id
                chosen = []
                for _ in range(n_sz):
                    cand = pool_bag[bag_ptr]
                    bag_ptr += 1
                    if cand in chosen:
                        # Swap with a later slot in pool_bag not in chosen
                        for sw in range(bag_ptr, len(pool_bag)):
                            if pool_bag[sw] not in chosen:
                                pool_bag[sw], cand = cand, pool_bag[sw]
                                break
                    chosen.append(cand)

                p_date = s_dates[int(rng.integers(0, len(s_dates)))]
                pool_base_k = float(rng.lognormal(mean=math.log(640.0), sigma=0.18))
                for k, r_i in enumerate(row_idxs):
                    exp_k = round(pool_base_k * float(rng.lognormal(mean=0.0, sigma=0.07)), 2)
                    loss_rt = float(obs[r_i])
                    rows_clean.append([
                        oq_ids[oq_ptr],
                        p,
                        q_str,
                        world.format_date_messy(p_date, rng, pct_canadian=0.24),
                        p_pool_ids[int(pq_i)],
                        chosen[k],
                        _fmt_cad_k(exp_k, rng, pct_prefix=0.10),
                        f"{loss_rt:.6f}",
                        _fmt_status("SETTLED", rng, pct_ws=0.07),
                    ])
                    oq_ptr += 1

    # Add Layer 1 mess: 1,280 exact PK duplicates + 760 VOID_REVERSED rows
    dup_idx = rng.choice(len(rows_clean), size=n_dups, replace=False)
    rows_dups = [list(rows_clean[i]) for i in dup_idx]
    rows_voids = []
    for _ in range(n_voids):
        p_idx = int(rng.integers(0, n_p))
        p = world.PORTFOLIOS[p_idx]
        q_idx = int(rng.integers(0, len(world.QUARTERS_S3)))
        q_str = world.QUARTERS_S3[q_idx]
        s_dates = world.quarter_settlement_dates(q_str)
        p_date = s_dates[int(rng.integers(0, len(s_dates)))]
        exp_k = round(float(rng.uniform(320.0, 980.0)), 2)
        rows_voids.append([
            oq_ids[oq_ptr],
            p,
            q_str,
            world.format_date_messy(p_date, rng, pct_canadian=0.24),
            pool_ids_all[int(rng.integers(0, n_p * 2400))],
            ob_ids_all[int(rng.integers(0, len(ob_ids_all)))],
            f"{exp_k:.2f}",
            f"{float(rng.uniform(0.015, 0.145)):.6f}",
            "VOID_REVERSED",
        ])
        oq_ptr += 1

    rows_all = rows_clean + rows_dups + rows_voids
    perm = rng.permutation(len(rows_all))
    rows_all = [rows_all[i] for i in perm]
    _write_csv(
        os.path.join(out_dir, "obligor_loss_records.csv"),
        [
            "obligor_qtr_id", "portfolio_code", "quarter", "settlement_date",
            "pool_id", "obligor_id", "insured_exposure_cad_k", "realized_loss_rate", "record_status",
        ],
        rows_all,
    )

    # 9. fy28_tranche_treaty_terms.csv (6 rows, alphabetical)
    treaty_rows = []
    for p in world.PORTFOLIOS_ALPHA:
        cfg = core.S3_TRUE[p]
        treaty_rows.append([
            p,
            f"{cfg['E_annual']:.2f}",
            int(cfg["m_fy28"]),
            f"{cfg['D']:.4f}",
        ])
    _write_csv(
        os.path.join(out_dir, "fy28_tranche_treaty_terms.csv"),
        ["portfolio_code", "annual_insured_exposure_cad_m", "quarterly_tranche_obligors", "stop_loss_deductible_rate"],
        treaty_rows,
    )

    return {
        "obligor_rows": len(rows_all),
        "obligor_clean": len(rows_clean),
    }


def generate_distractor_csvs(out_dir, corra_96, rng):
    """Generate two realistic unlabelled Canadian operational distractors."""
    # Distractor #1: boc_corra_cad_yield_curve_2021_2027.csv (72 rows: 2021-05 .. 2027-04)
    # Matches corra_96[24:] for exact cross-archive consistency
    yc_rows = []
    for idx, ym in enumerate(world.MONTHS_S1):
        c_rate = float(corra_96[24 + idx])
        tb3m = round(c_rate + float(rng.normal(0.04, 0.05)), 2)
        y1 = round(c_rate + float(rng.normal(-0.08 if c_rate > 4.0 else 0.22, 0.08)), 2)
        y2 = round(y1 + float(rng.normal(-0.22 if c_rate > 4.0 else 0.18, 0.09)), 2)
        y5 = round(y2 + float(rng.normal(-0.15 if c_rate > 4.2 else 0.32, 0.11)), 2)
        fx = round(float(np.clip(1.34 + 0.03 * math.sin(idx / 9.0) + rng.normal(0.0, 0.018), 1.21, 1.44)), 4)
        yc_rows.append([ym, f"{c_rate:.2f}", f"{tb3m:.2f}", f"{y1:.2f}", f"{y2:.2f}", f"{y5:.2f}", f"{fx:.4f}"])
    _write_csv(
        os.path.join(out_dir, "boc_corra_cad_yield_curve_2021_2027.csv"),
        [
            "quote_month", "corra_avg_pct", "goc_3m_tbill_pct", "goc_1y_yield_pct",
            "goc_2y_yield_pct", "goc_5y_yield_pct", "cad_usd_fx_avg",
        ],
        yc_rows,
    )

    # Distractor #2: montreal_toronto_backoffice_staffing_2024_2027.csv (72 rows: 2 offices x 36 months)
    months_36 = world.MONTHS_S1[-36:]  # 2024-05 .. 2027-04
    staff_rows = []
    for city, base_fte, base_tix in [("Montreal", 46, 1180), ("Toronto", 58, 1520)]:
        for i, ym in enumerate(months_36):
            fte = int(round(base_fte + 0.14 * i + float(rng.normal(0.0, 1.6))))
            analysts = int(round(fte * float(rng.uniform(0.32, 0.38))))
            collectors = int(round(fte * float(rng.uniform(0.41, 0.47))))
            tix = int(round(base_tix * (1.0 + 0.08 * math.sin(2.0 * math.pi * i / 12.0)) + float(rng.normal(0.0, 62.0))))
            tat = round(float(np.clip(rng.normal(14.8, 1.9), 9.4, 23.5)), 1)
            ot = round(float(np.clip(rng.normal(165.0 if city == "Toronto" else 128.0, 26.0), 42.0, 310.0)), 1)
            staff_rows.append([ym, city, fte, analysts, collectors, tix, f"{tat:.1f}", f"{ot:.1f}"])
    _write_csv(
        os.path.join(out_dir, "montreal_toronto_backoffice_staffing_2024_2027.csv"),
        [
            "ops_month", "office_city", "active_fte_count", "credit_analysts_fte",
            "collections_officers_fte", "sla_tickets_closed", "avg_ticket_turnaround_hrs", "overtime_hours",
        ],
        staff_rows,
    )

    return {"yield_rows": len(yc_rows), "staff_rows": len(staff_rows)}


def generate_all_csvs(out_dir, rec1, rec2, rec3, corra_96, seed=world.SEED):
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(seed + 50021)
    s1_info = generate_step1_csvs(out_dir, rec1, rng)
    s2_info = generate_step2_csvs(out_dir, rec2, corra_96, rng)
    s3_info = generate_step3_csvs(out_dir, rec3, rng)
    d_info = generate_distractor_csvs(out_dir, corra_96, rng)
    return {**s1_info, **s2_info, **s3_info, **d_info}
