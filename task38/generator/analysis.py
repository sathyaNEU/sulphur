#!/usr/bin/env python3
"""analysis.py: Cut-pack estimation engine for task38 Architecture 5.
Reads ONLY the cut operational CSVs and corridor_operating_schedule_2028.xlsx under task38/target/,
executes full Layer 1 cleaning, runs all three independent steps (golden + 4 valid variants each +
64 Cartesian combinations + rivals/shortcuts/one-fact/run routes + 6 +/-20% forcing perturbations +
archive falsification F1-F3), checks exact parity against core.py, and emits generator/figures.json
and generator/effort.json from the same computed objects.

    python3 task38/generator/analysis.py
"""
import calendar
import csv
import datetime as dt
import json
import math
import os
import re
import sys

import numpy as np
from openpyxl import load_workbook
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as C  # noqa: E402
import world as WD  # noqa: E402

STEP1_GRADED = ["TRADE_REM", "B2B_API", "PAYNOW_RET", "SGQR_MERCH"]
STEP2_GRADED = ["GIG_PAY", "B2B_API", "TRADE_REM", "TREAS_SWEEP"]
STEP3_GRADED = ["FAST_CORP", "LUX_ACQ", "TREAS_SWEEP", "TRADE_REM"]


def parse_date(s):
    """Deterministically parse mixed Singapore DD/MM/YYYY and ISO YYYY-MM-DD dates."""
    s = (s or "").strip()
    if not s:
        return None
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", s):
        return dt.datetime.strptime(s, "%d/%m/%Y").date()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return dt.datetime.strptime(s, "%Y-%m-%d").date()
    raise ValueError(f"Unrecognized date format: {s!r}")


def parse_num(s):
    """Deterministically parse numeric strings with optional SGD prefix, commas, or whitespace."""
    s = (s or "").strip()
    if s.upper().startswith("SGD"):
        s = s[3:].strip()
    s = s.replace(",", "").strip()
    return float(s)


def date_to_month_idx(d):
    """Convert datetime.date to integer month index where 2025-01 = 0, 2027-12 = 35."""
    return (d.year - 2025) * 12 + (d.month - 1)


def make_band_2dp(gval, fam_vals):
    """H29-compliant 2-decimal outward-rounded band (floor low, ceil high) with >=3% floor
    and >=1.25x variant spread covering every licensed variant strictly inside [lo, hi].
    """
    max_dev = max(abs(v - gval) for v in fam_vals)
    half = max(0.03 * gval, 1.25 * max_dev)
    g_disp = round(gval, 2)
    lo = min(
        math.floor((gval - half) * 100.0) / 100.0,
        math.floor(g_disp * 0.97 * 100.0) / 100.0,
        math.floor(min(fam_vals) * 100.0) / 100.0,
    )
    hi = max(
        math.ceil((gval + half) * 100.0) / 100.0,
        math.ceil(g_disp * 1.03 * 100.0) / 100.0,
        math.ceil(max(fam_vals) * 100.0) / 100.0,
    )
    return [round(lo, 2), round(hi, 2)]


def load_schedule(target_dir):
    """Read routine 2028 operating schedule parameters from corridor_operating_schedule_2028.xlsx."""
    wb = load_workbook(os.path.join(target_dir, WD.FILES["schedule_xlsx"]), data_only=True)
    ws = wb["Corridor_Schedule_2028"]
    vol_2028 = np.zeros(C.N_CORR, dtype=float)
    k_2028 = np.zeros(C.N_CORR, dtype=float)
    pol_dates = {}
    for r in range(5, 5 + C.N_CORR):
        cid = str(ws.cell(r, 1).value).strip()
        i = C.C_IDX[cid]
        vol_2028[i] = float(ws.cell(r, 3).value)
        k_2028[i] = float(ws.cell(r, 4).value)
        pol_dates[cid] = str(ws.cell(r, 5).value).strip()
    return vol_2028, k_2028, pol_dates


def load_step1_pack(target_dir):
    """Ingest and clean Step 1 operational CSVs from target_dir."""
    hyg = {}
    # 1. Dispute & chargeback ledger
    seen = set()
    vol_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    formal_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    raw_n = dups_n = excl_n = active_n = 0
    with open(os.path.join(target_dir, WD.FILES["disputes"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw_n += 1
            lid = row["ledger_id"].strip()
            if lid in seen:
                dups_n += 1
                continue
            seen.add(lid)
            st = row["account_status"].strip().upper()
            if st != "ACTIVE":
                excl_n += 1
                continue
            d = parse_date(row["month_date"])
            m = date_to_month_idx(d)
            if not (0 <= m < C.N_MONTHS):
                excl_n += 1
                continue
            c = C.C_IDX[row["corridor_id"].strip()]
            vol_c_t[c, m] += parse_num(row["cleared_volume_sgd_m"]) / 1000.0
            formal_c_t[c, m] += parse_num(row["formal_dispute_loss_sgd_m"])
            active_n += 1
    hyg["disputes_raw"] = raw_n
    hyg["disputes_dups"] = dups_n
    hyg["disputes_excluded"] = excl_n
    hyg["disputes_active"] = active_n

    # 2. External Interbank Fraud Consortium Benchmark
    bench_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    cons_n = 0
    with open(os.path.join(target_dir, WD.FILES["consortium"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cons_n += 1
            c = C.C_IDX[row["corridor_id"].strip()]
            m = date_to_month_idx(parse_date(row["month_date"]))
            bench_c_t[c, m] = parse_num(row["consortium_formal_loss_sgd_m"])
    hyg["consortium_rows"] = cons_n

    # 3. Nostro settlement suspense log (event-level, zero corridor_id)
    p_idx = {p: i for i, p in enumerate(C.POOLS)}
    aged_w = np.zeros((C.N_POOLS, C.N_MONTHS), dtype=float)
    aged_rec = np.zeros((C.N_POOLS, C.N_MONTHS), dtype=float)
    benign_f = np.zeros((C.N_POOLS, C.N_MONTHS), dtype=float)
    gross_s = np.zeros((C.N_POOLS, C.N_MONTHS), dtype=float)
    true_gross_s = np.zeros((C.N_POOLS, C.N_MONTHS), dtype=float)
    seen_s = set()
    n_raw = n_dups = n_excl = n_float = n_aged = 0
    max_float_net_err = 0.0
    with open(os.path.join(target_dir, WD.FILES["nostro"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            n_raw += 1
            sid = row["suspense_id"].strip()
            if sid in seen_s:
                n_dups += 1
                continue
            seen_s.add(sid)
            st = row["settlement_status"].strip().upper()
            if st in ("CANCELLED", "TEST_SANDBOX", "INACTIVE_PRE25"):
                n_excl += 1
                continue
            p = p_idx[row["clearing_pool"].strip()]
            m = date_to_month_idx(parse_date(row["entry_date"]))
            susp = parse_num(row["suspense_sgd"]) / 1_000_000.0
            rec = parse_num(row["recovered_sgd"]) / 1_000_000.0
            net_w = susp - rec
            true_gross_s[p, m] += susp
            if st in ("CLEARED_T1", "CLEARED_T2", "CLEARED_T3"):
                n_float += 1
                max_float_net_err = max(max_float_net_err, abs(net_w))
                benign_f[p, m] += susp
                gross_s[p, m] += susp
            elif st in ("AGED_WRITEOFF", "PARTIAL_RECOVERY"):
                n_aged += 1
                aged_w[p, m] += net_w
                aged_rec[p, m] += rec
                gross_s[p, m] += net_w
            else:
                raise ValueError(f"Unexpected Nostro status: {st}")
    hyg["nostro_raw"] = n_raw
    hyg["nostro_dups"] = n_dups
    hyg["nostro_excluded"] = n_excl
    hyg["nostro_float_rows"] = n_float
    hyg["nostro_aged_rows"] = n_aged
    hyg["nostro_active"] = n_float + n_aged
    hyg["nostro_max_float_net_err"] = round(max_float_net_err, 8)

    # 4. Clearing pool corridor mix
    pool_vol = np.zeros((C.N_CORR, C.N_POOLS, C.N_MONTHS), dtype=float)
    pool_tot = np.zeros((C.N_POOLS, C.N_MONTHS), dtype=float)
    pm_n = 0
    with open(os.path.join(target_dir, WD.FILES["pool_mix"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            pm_n += 1
            p = p_idx[row["clearing_pool"].strip()]
            c = C.C_IDX[row["corridor_id"].strip()]
            m = date_to_month_idx(parse_date(row["month_date"]))
            pool_vol[c, p, m] = parse_num(row["routed_volume_sgd_m"]) / 1000.0
            pool_tot[p, m] = parse_num(row["pool_total_volume_sgd_m"]) / 1000.0
    hyg["pool_mix_rows"] = pm_n
    hyg["vol_pool_closure_max_err"] = float(np.max(np.abs(pool_vol.sum(axis=1) - vol_c_t)))

    d1 = {
        "vol_c_t": vol_c_t,
        "formal_c_t": formal_c_t,
        "bench_c_t": bench_c_t,
        "pool_vol_c_p_t": pool_vol,
        "pool_tot_vol": pool_tot,
        "aged_writeoff_p_t": aged_w,
        "aged_recovered_p_t": aged_rec,
        "benign_float_p_t": benign_f,
        "gross_suspense_p_t": gross_s,
        "true_gross_suspense_p_t": true_gross_s,
    }
    return d1, hyg


def load_step2_pack(target_dir):
    """Ingest and clean Step 2 operational CSVs from target_dir."""
    hyg = {}
    # 1. Velocity rule anomaly panel
    vol_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    prim_loss = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    k_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    k_cnt = np.zeros((C.N_CORR, C.N_MONTHS), dtype=int)
    seen_v = set()
    v_raw = v_dups = v_excl = v_act = 0
    with open(os.path.join(target_dir, WD.FILES["velocity"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            v_raw += 1
            pid = row["panel_id"].strip()
            if pid in seen_v:
                v_dups += 1
                continue
            seen_v.add(pid)
            if row["account_status"].strip().upper() != "ACTIVE":
                v_excl += 1
                continue
            c = C.C_IDX[row["corridor_id"].strip()]
            m = date_to_month_idx(parse_date(row["month_date"]))
            vol_c_t[c, m] += parse_num(row["cleared_volume_sgd_m"]) / 1000.0
            prim_loss[c, m] += parse_num(row["single_tx_velocity_loss_sgd_m"])
            k_c_t[c, m] += parse_num(row["velocity_rule_k"])
            k_cnt[c, m] += 1
            v_act += 1
    k_c_t = k_c_t / np.maximum(1, k_cnt)
    hyg["velocity_raw"] = v_raw
    hyg["velocity_dups"] = v_dups
    hyg["velocity_excluded"] = v_excl
    hyg["velocity_active"] = v_act

    # 2. Daily batch sub-account settlement log
    pay_ct = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    sup_ct = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    out_ct = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    pos_exc_ct = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    seen_b = set()
    b_raw = b_dups = b_excl = b_act = 0
    daily_neg_all = daily_neg_pre = daily_tot_pre = 0
    with open(os.path.join(target_dir, WD.FILES["batch"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            b_raw += 1
            bid = row["batch_id"].strip()
            if bid in seen_b:
                b_dups += 1
                continue
            seen_b.add(bid)
            if row["batch_status"].strip().upper() != "SETTLED":
                b_excl += 1
                continue
            c = C.C_IDX[row["corridor_id"].strip()]
            m = date_to_month_idx(parse_date(row["settlement_date"]))
            p_v = parse_num(row["scheduled_payroll_vol_sgd_m"])
            s_v = parse_num(row["supplier_batch_vol_sgd_m"])
            o_v = parse_num(row["batch_split_outflow_sgd_m"])
            pay_ct[c, m] += p_v
            sup_ct[c, m] += s_v
            out_ct[c, m] += o_v
            b_act += 1
            diff_d = o_v - p_v - s_v
            if diff_d > 0.0:
                pos_exc_ct[c, m] += diff_d
            if diff_d < 0.0:
                daily_neg_all += 1
            if k_c_t[c, m] <= 5.0:
                daily_tot_pre += 1
                if diff_d < 0.0:
                    daily_neg_pre += 1
    hyg["batch_raw"] = b_raw
    hyg["batch_dups"] = b_dups
    hyg["batch_excluded"] = b_excl
    hyg["batch_active"] = b_act

    # Reconstruct implied benign ERP baseline share from pre-plateau k <= 5.0 baseline fit
    # and compute exact data-forced pre-plateau refutation metrics (direct subtraction vs ERP-controlled)
    erp_est = np.zeros_like(out_ct)
    pre_mean_exc_bps = []
    pre_mean_erp_bps = []
    pre_res_bps_all = []
    pre_k_all = []
    rss_null_out = rss_full_out = 0.0
    rss_null_pos = rss_full_pos = 0.0
    for c in range(C.N_CORR):
        pre = k_c_t[c] <= 5.0
        X_all = np.column_stack([np.ones(C.N_MONTHS), pay_ct[c], sup_ct[c]])
        b_erp = np.linalg.lstsq(X_all[pre], out_ct[c, pre], rcond=None)[0]
        erp_est[c] = X_all @ b_erp
        erp_pre = pay_ct[c, pre] + sup_ct[c, pre]
        exc_pre = out_ct[c, pre] - erp_pre
        pre_mean_exc_bps.append(float(((exc_pre / vol_c_t[c, pre]) * 10.0).mean()))
        pre_mean_erp_bps.append(float(((erp_pre / vol_c_t[c, pre]) * 10.0).mean()))
        res_pre_bps = ((out_ct[c, pre] - X_all[pre] @ b_erp) / vol_c_t[c, pre]) * 10.0
        pre_res_bps_all.append(res_pre_bps)
        pre_k_all.append(k_c_t[c, pre])
        # Nested hinge F-tests (k0 = 5.10) on monthly outflow (ERP-controlled) and on clipped positive excess
        h_vec = (vol_c_t[c] * 0.1) * np.maximum(0.0, k_c_t[c] - 5.10)
        b_n_out = np.linalg.lstsq(X_all, out_ct[c], rcond=None)[0]
        rss_null_out += float(np.sum((out_ct[c] - X_all @ b_n_out) ** 2))
        X_f_out = np.column_stack([X_all, h_vec])
        b_f_out = np.linalg.lstsq(X_f_out, out_ct[c], rcond=None)[0]
        rss_full_out += float(np.sum((out_ct[c] - X_f_out @ b_f_out) ** 2))
        pos_bps = (pos_exc_ct[c] / vol_c_t[c]) * 10.0
        rss_null_pos += float(np.sum((pos_bps - pos_bps.mean()) ** 2))
        X_f_pos = np.column_stack([np.ones(C.N_MONTHS), np.maximum(0.0, k_c_t[c] - 5.10)])
        b_f_pos = np.linalg.lstsq(X_f_pos, pos_bps, rcond=None)[0]
        rss_full_pos += float(np.sum((pos_bps - X_f_pos @ b_f_pos) ** 2))
    lr_pre_erp = stats.linregress(pre_mean_erp_bps, pre_mean_exc_bps)
    lr_pre_k = stats.linregress(np.concatenate(pre_k_all), np.concatenate(pre_res_bps_all))
    raw_erp_share_all_pct = 100.0 * float((pay_ct.sum() + sup_ct.sum()) / out_ct.sum())
    pre_mask_all = k_c_t <= 5.0
    raw_erp_share_pre_pct = 100.0 * float((pay_ct[pre_mask_all].sum() + sup_ct[pre_mask_all].sum()) / out_ct[pre_mask_all].sum())
    fitted_erp_share_pct = 100.0 * float(erp_est.sum() / out_ct.sum())
    # Joint hinge F(9, 288) on ERP-controlled outflows and F(9, 306) on clipped positive excess rate
    f_hinge_out = ((rss_null_out - rss_full_out) / C.N_CORR) / (rss_full_out / (C.N_CORR * (C.N_MONTHS - 4)))
    f_hinge_pos = ((rss_null_pos - rss_full_pos) / C.N_CORR) / (rss_full_pos / (C.N_CORR * (C.N_MONTHS - 2)))

    d2 = {
        "vol_c_t": vol_c_t,
        "k_c_t": k_c_t,
        "prim_loss_c_t": prim_loss,
        "payroll_vol_c_t": pay_ct,
        "supplier_vol_c_t": sup_ct,
        "benign_erp_c_t": erp_est,
        "batch_outflow_c_t": out_ct,
        "pos_exc_c_t": pos_exc_ct,
        "pre_plateau_refutation": {
            "pre_exc_erp_intercept_bps": float(lr_pre_erp.intercept),
            "pre_exc_erp_slope": float(lr_pre_erp.slope),
            "pre_exc_erp_r": float(lr_pre_erp.rvalue),
            "pre_exc_erp_p": float(lr_pre_erp.pvalue),
            "daily_neg_diff_all_pct": 100.0 * daily_neg_all / max(1, b_act),
            "daily_neg_diff_pre_pct": 100.0 * daily_neg_pre / max(1, daily_tot_pre),
            "pre_resid_k_p": float(lr_pre_k.pvalue),
            "raw_erp_share_all_pct": raw_erp_share_all_pct,
            "raw_erp_share_pre_pct": raw_erp_share_pre_pct,
            "fitted_erp_share_pct": fitted_erp_share_pct,
            "f_hinge_out_9_288": float(f_hinge_out),
            "f_hinge_pos_9_306": float(f_hinge_pos),
        },
    }
    return d2, hyg


def load_step3_pack(target_dir):
    """Ingest and clean Step 3 operational CSVs from target_dir."""
    hyg = {}
    # 1. Monthly corporate treasury ATO log
    leg_exp = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    fido_exp = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    leg_ato = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    fido_ato = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    ato_n = 0
    with open(os.path.join(target_dir, WD.FILES["ato"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ato_n += 1
            c = C.C_IDX[row["corridor_id"].strip()]
            m = date_to_month_idx(parse_date(row["month_date"]))
            leg_exp[c, m] = parse_num(row["legacy_exposure_share"])
            fido_exp[c, m] = parse_num(row["fido2_exposure_share"])
            leg_ato[c, m] = parse_num(row["legacy_ato_loss_sgd_m"])
            fido_ato[c, m] = parse_num(row["fido2_ato_loss_sgd_m"])
    hyg["ato_rows"] = ato_n

    # 2. Corporate credential renewal registry
    tier_map = {"STANDARD_TOKEN": 0, "ENTERPRISE_HSM": 1}
    valid_ev_types = {"ACTIVE", "ACTIVE_GRACE", "ON_TIME_RENEWAL", "EARLY_REPLACEMENT", "GRACE_DEFERRED_RENEWAL"}
    seen_c = set()
    c_raw = c_dups = c_excl = c_act = 0
    clean_rows = []
    with open(os.path.join(target_dir, WD.FILES["registry"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            c_raw += 1
            cid = row["credential_id"].strip()
            if cid in seen_c:
                c_dups += 1
                continue
            seen_c.add(cid)
            ev_t = row["renewal_event_type"].strip().upper()
            if ev_t not in valid_ev_types:
                c_excl += 1
                continue
            c_act += 1
            d_iss = parse_date(row["issue_date"])
            d_nom = parse_date(row["nominal_expiry_date"])
            ev_s = row["renewal_event_date"].strip()
            d_ev = parse_date(ev_s) if ev_s else None
            iss_m = date_to_month_idx(d_iss)
            nom_m = date_to_month_idx(d_nom)
            ev_m = date_to_month_idx(d_ev) if d_ev is not None else None
            clean_rows.append({
                "account_id": row["account_id"].strip(),
                "corr_idx": C.C_IDX[row["corridor_id"].strip()],
                "tier": tier_map[row["credential_tier"].strip().upper()],
                "auth_type": row["auth_type"].strip().upper(),
                "weight": parse_num(row["annual_exposure_weight"]),
                "issue_m": iss_m,
                "nom_exp_m": nom_m,
                "event_m": ev_m,
                "issue_ord": d_iss.toordinal(),
                "event_ord": d_ev.toordinal() if d_ev is not None else 10**9,
                "event_type": ev_t,
            })
    hyg["registry_raw"] = c_raw
    hyg["registry_dups"] = c_dups
    hyg["registry_excluded"] = c_excl
    hyg["registry_in_scope"] = c_act

    # Identify closed-event months per account so replacement LEGACY_KEY credentials issued
    # after a renewal in month t start at-risk counting in t+1 (preventing double-counting month t)
    acct_closed_months = {}
    for r in clean_rows:
        if r["event_m"] is not None:
            acct_closed_months.setdefault(r["account_id"], set()).add(r["event_m"])

    early_all = np.zeros(2, dtype=float)
    risk_all = np.zeros(2, dtype=float)
    risk_all_naive_incl = np.zeros(2, dtype=float)
    early_2yr = np.zeros(2, dtype=float)
    risk_2yr = np.zeros(2, dtype=float)
    exp_records = []

    # Reconstruct monthly exposure share from registry to verify SF8 accounting closure
    fido_w_c_t = np.zeros((C.N_CORR, C.N_MONTHS), dtype=float)
    tot_w_by_corr = np.zeros(C.N_CORR, dtype=float)
    rem_lists = [[] for _ in range(C.N_CORR)]

    for r in clean_rows:
        c = r["corr_idx"]
        tr = r["tier"]
        atype = r["auth_type"]
        ev_t = r["event_type"]

        # Standing active credentials as of 2027-12-31 (exactly 1 per account)
        if ev_t in ("ACTIVE", "ACTIVE_GRACE"):
            tot_w_by_corr[c] += r["weight"]
            if atype == "FIDO2_HARDWARE":
                m_start = max(0, r["issue_m"])
                if m_start < C.N_MONTHS:
                    fido_w_c_t[c, m_start:] += r["weight"]
            else:
                rem_lists[c].append((tr, r["nom_exp_m"], r["weight"], ev_t == "ACTIVE_GRACE"))

        if atype == "LEGACY_KEY":
            # Pre-expiry at-risk months inside [0, 35]
            start_m_incl = max(0, r["issue_m"])
            is_followup = r["issue_m"] in acct_closed_months.get(r["account_id"], set())
            start_m = max(0, r["issue_m"] + (1 if is_followup else 0))
            end_m = min(C.N_MONTHS - 1, r["nom_exp_m"] - 1)
            if ev_t == "EARLY_REPLACEMENT" and r["event_m"] is not None:
                end_m = min(end_m, r["event_m"])
                if 0 <= r["event_m"] < C.N_MONTHS:
                    early_all[tr] += 1.0
                    if r["event_m"] >= 12:
                        early_2yr[tr] += 1.0
            if end_m >= start_m:
                risk_all[tr] += (end_m - start_m + 1)
                s2 = max(12, start_m)
                if end_m >= s2:
                    risk_2yr[tr] += (end_m - s2 + 1)
            if end_m >= start_m_incl:
                risk_all_naive_incl[tr] += (end_m - start_m_incl + 1)

            # Scheduled nominal expiry outcomes inside [0, 35]
            if 0 <= r["nom_exp_m"] < C.N_MONTHS and ev_t != "EARLY_REPLACEMENT":
                if ev_t == "ON_TIME_RENEWAL":
                    exp_records.append((tr, r["nom_exp_m"], 0, 0, 0, c))
                elif ev_t == "GRACE_DEFERRED_RENEWAL":
                    d_g = r["event_m"] - r["nom_exp_m"]
                    exp_records.append((tr, r["nom_exp_m"], 1, d_g, 0, c))
                elif ev_t == "ACTIVE_GRACE":
                    d_obs = (C.N_MONTHS - 1) - r["nom_exp_m"]
                    exp_records.append((tr, r["nom_exp_m"], 1, d_obs, 1, c))

    active_dec27_by_corr = []
    for c in range(C.N_CORR):
        rows_c = rem_lists[c]
        active_dec27_by_corr.append({
            "tiers": np.array([x[0] for x in rows_c], dtype=int),
            "nom_exp": np.array([x[1] for x in rows_c], dtype=int),
            "weights": np.array([x[2] for x in rows_c], dtype=float),
            "in_grace": np.array([x[3] for x in rows_c], dtype=bool),
            "tot_w": float(tot_w_by_corr[c]),
        })

    # Vectorized exact day-level active snapshot closure: month-end vs mid-month (15th) across 2027
    c_arr = np.array([r["corr_idx"] for r in clean_rows], dtype=int)
    f_arr = np.array([r["auth_type"] == "FIDO2_HARDWARE" for r in clean_rows], dtype=bool)
    w_arr = np.array([r["weight"] for r in clean_rows], dtype=float)
    io_arr = np.array([r["issue_ord"] for r in clean_rows], dtype=int)
    eo_arr = np.array([r["event_ord"] for r in clean_rows], dtype=int)

    me_fido_2027 = np.zeros((C.N_CORR, 12), dtype=float)
    mid_fido_2027 = np.zeros((C.N_CORR, 12), dtype=float)
    for m_idx in range(12):
        d_me = dt.date(2027, m_idx + 1, calendar.monthrange(2027, m_idx + 1)[1]).toordinal()
        d_mid = dt.date(2027, m_idx + 1, 15).toordinal()
        act_me = (io_arr <= d_me) & (eo_arr > d_me)
        act_mid = (io_arr <= d_mid) & (eo_arr > d_mid)
        tw_me = np.bincount(c_arr[act_me], weights=w_arr[act_me], minlength=C.N_CORR)
        fw_me = np.bincount(c_arr[act_me & f_arr], weights=w_arr[act_me & f_arr], minlength=C.N_CORR)
        tw_mid = np.bincount(c_arr[act_mid], weights=w_arr[act_mid], minlength=C.N_CORR)
        fw_mid = np.bincount(c_arr[act_mid & f_arr], weights=w_arr[act_mid & f_arr], minlength=C.N_CORR)
        me_fido_2027[:, m_idx] = fw_me / np.maximum(1e-12, tw_me)
        mid_fido_2027[:, m_idx] = fw_mid / np.maximum(1e-12, tw_mid)

    recon_fido_share = fido_w_c_t / tot_w_by_corr[:, None]
    sf8_closure_err = float(np.max(np.abs(recon_fido_share - fido_exp)))
    hyg["sf8_exposure_closure_max_err"] = round(sf8_closure_err, 8)
    hyg["registry_active_accounts"] = int(sum(1 for r in clean_rows if r["event_type"] in ("ACTIVE", "ACTIVE_GRACE")))

    d3 = {
        "leg_exp_c_t": leg_exp,
        "fido_exp_c_t": fido_exp,
        "leg_ato_c_t": leg_ato,
        "fido_ato_c_t": fido_ato,
        "early_events_all": early_all,
        "risk_months_all": risk_all,
        "risk_months_naive_incl": risk_all_naive_incl,
        "early_events_2yr": early_2yr,
        "risk_months_2yr": risk_2yr,
        "exp_records": np.array(exp_records, dtype=int),
        "active_dec27_by_corr": active_dec27_by_corr,
        "me_fido_2027": me_fido_2027,
        "mid_fido_2027": mid_fido_2027,
        "true_u_2028": np.zeros(C.N_CORR, dtype=float),
    }
    return d3, hyg


def estimate_stream3_cut(d3, vol_2028_b, vol_c_t):
    """Estimate Step 3 entirely from cut-pack arrays using canonical monthly cleared volumes
    vol_c_t (from dispute_chargeback_ledger == velocity_rule_anomaly_panel), plus cross-checks
    under 3-yr volume ratio, 2027-only volume ratio, SF10 immediate in-grace flip, and naive risk months.
    """
    leg_exp = d3["leg_exp_c_t"]
    fido_exp = d3["fido_exp_c_t"]
    leg_ato = d3["leg_ato_c_t"]
    fido_ato = d3["fido_ato_c_t"]
    exp_recs = d3["exp_records"]
    active = d3["active_dec27_by_corr"]

    # Monthly volume-weighted legacy ATO rate (SGD M per SGD B cleared) projected onto VOL_2028_B
    lmax_all = np.zeros(C.N_CORR)
    lmax_2yr = np.zeros(C.N_CORR)
    lmax_3yr_ratio = np.zeros(C.N_CORR)
    lmax_2027_ratio = np.zeros(C.N_CORR)
    v_3yr = vol_c_t.sum(axis=1) / 3.0
    v_27 = vol_c_t[:, 24:].sum(axis=1)
    for c in range(C.N_CORR):
        r_leg_vol_all = leg_ato[c].sum() / (vol_c_t[c] * leg_exp[c]).sum()
        lmax_all[c] = r_leg_vol_all * vol_2028_b[c]
        r_leg_vol_2yr = leg_ato[c, 12:].sum() / (vol_c_t[c, 12:] * leg_exp[c, 12:]).sum()
        lmax_2yr[c] = r_leg_vol_2yr * vol_2028_b[c]
        lmax_3yr_ratio[c] = (leg_ato[c].sum() / leg_exp[c].sum()) * 12.0 * (vol_2028_b[c] / v_3yr[c])
        lmax_2027_ratio[c] = (leg_ato[c, 24:].sum() / leg_exp[c, 24:].sum()) * 12.0 * (vol_2028_b[c] / v_27[c])

    exp_leg_equiv_all = sum(
        (leg_ato[c].sum() / (vol_c_t[c] * leg_exp[c]).sum()) * (vol_c_t[c, C.S3_POLICY_START:] * fido_exp[c, C.S3_POLICY_START:]).sum()
        for c in range(C.N_CORR)
    )
    rr_all = float(fido_ato[:, C.S3_POLICY_START:].sum() / exp_leg_equiv_all)
    rr_corrs = [
        (fido_ato[c, C.S3_POLICY_START:].sum() / (vol_c_t[c, C.S3_POLICY_START:] * fido_exp[c, C.S3_POLICY_START:]).sum())
        / (leg_ato[c].sum() / (vol_c_t[c] * leg_exp[c]).sum())
        for c in range(C.N_CORR)
    ]
    rr_unw = float(np.mean(rr_corrs))
    exp_leg_equiv_27h2 = sum(
        (leg_ato[c, 12:].sum() / (vol_c_t[c, 12:] * leg_exp[c, 12:]).sum()) * (vol_c_t[c, 30:] * fido_exp[c, 30:]).sum()
        for c in range(C.N_CORR)
    )
    rr_27h2 = float(fido_ato[:, 30:].sum() / exp_leg_equiv_27h2)

    h_early_all = d3["early_events_all"] / np.maximum(1.0, d3["risk_months_all"])
    h_early_2yr = d3["early_events_2yr"] / np.maximum(1.0, d3["risk_months_2yr"])
    h_early_naive_incl = d3["early_events_all"] / np.maximum(1.0, d3["risk_months_naive_incl"])

    p_gr_settled = np.zeros(2)
    pmf_settled = []
    pmf_mean_pt = []
    mean_d_by_tier = np.zeros(2)
    for tr in (0, 1):
        sub = exp_recs[(exp_recs[:, 0] == tr) & (exp_recs[:, 1] <= 23)]
        p_gr_settled[tr] = float((sub[:, 2] == 1).mean())
        gd = sub[sub[:, 2] == 1, 3]
        vals, cnts = np.unique(gd, return_counts=True)
        pmf_settled.append((vals, cnts / cnts.sum()))
        mean_d_by_tier[tr] = float(gd.mean())
        mean_d = int(round(float(gd.mean())))
        pmf_mean_pt.append((np.array([mean_d], dtype=int), np.array([1.0], dtype=float)))

    p_gr_km = np.zeros(2)
    pmf_km = []
    for tr in (0, 1):
        pg, pmf = C._km_grace_pmf(exp_recs, tr)
        p_gr_km[tr] = pg
        pmf_km.append(pmf)

    p_gr_26 = np.zeros(2)
    pmf_26 = []
    for tr in (0, 1):
        sub = exp_recs[(exp_recs[:, 0] == tr) & (exp_recs[:, 1] >= 12) & (exp_recs[:, 1] <= 23)]
        p_gr_26[tr] = float((sub[:, 2] == 1).mean())
        gd = sub[sub[:, 2] == 1, 3]
        vals, cnts = np.unique(gd, return_counts=True)
        pmf_26.append((vals, cnts / cnts.sum()))

    def _roll_u(h_e, p_g, pmf_list, immediate_in_grace=False):
        u_out = np.zeros(C.N_CORR)
        for c in range(C.N_CORR):
            ac = active[c]
            u_dec27 = float(ac["weights"].sum() / ac["tot_w"])
            if immediate_in_grace:
                # SF10 check: flip already-in-grace credentials immediately on 2028-01
                mask = ~ac["in_grace"]
                if np.any(mask):
                    cond = C._expected_2028_unconverted_share(
                        ac["tiers"][mask], ac["nom_exp"][mask], ac["weights"][mask],
                        ac["in_grace"][mask], h_e, p_g, pmf_list,
                    )
                    u_out[c] = float(ac["weights"][mask].sum() / ac["tot_w"]) * cond
                else:
                    u_out[c] = 0.0
            else:
                cond = C._expected_2028_unconverted_share(
                    ac["tiers"], ac["nom_exp"], ac["weights"], ac["in_grace"],
                    h_e, p_g, pmf_list,
                )
                u_out[c] = u_dec27 * cond
        return u_out

    u_v3a = _roll_u(h_early_all, p_gr_settled, pmf_settled)
    v3a = lmax_all * (rr_all + (1.0 - rr_all) * u_v3a)

    u_v3b = _roll_u(h_early_all, p_gr_km, pmf_km)
    v3b = lmax_all * (rr_all + (1.0 - rr_all) * u_v3b)

    u_v3c = _roll_u(h_early_all, p_gr_settled, pmf_mean_pt)
    v3c = lmax_all * (rr_unw + (1.0 - rr_unw) * u_v3c)

    u_v3d = _roll_u(h_early_2yr, p_gr_26, pmf_26)
    v3d = lmax_2yr * (rr_27h2 + (1.0 - rr_27h2) * u_v3d)

    # Extra semantic-fork checks: SF10 immediate in-grace flip & naive-inclusive risk months
    u_sf10_imm = _roll_u(h_early_all, p_gr_settled, pmf_settled, immediate_in_grace=True)
    v3_sf10_imm = lmax_all * (rr_all + (1.0 - rr_all) * u_sf10_imm)
    u_naive_rm = _roll_u(h_early_naive_incl, p_gr_settled, pmf_settled)
    v3_naive_rm = lmax_all * (rr_all + (1.0 - rr_all) * u_naive_rm)

    t_post = np.arange(C.S3_POLICY_START, C.N_MONTHS, dtype=float)
    t_2028 = np.arange(36, 48, dtype=float)
    u_lin = np.zeros(C.N_CORR)
    u_log = np.zeros(C.N_CORR)
    for c in range(C.N_CORR):
        f_obs = fido_exp[c, C.S3_POLICY_START:]
        slope, intercept = np.polyfit(t_post, f_obs, 1)
        f_pred_28 = np.clip(intercept + slope * t_2028, 0.0, 1.0)
        u_lin[c] = float(1.0 - f_pred_28.mean())
        f_log_28 = C._fit_logistic_adoption(t_post, f_obs, t_2028)
        u_log[c] = float(1.0 - f_log_28.mean())

    direct = lmax_all * (rr_all + (1.0 - rr_all) * u_lin)
    rigorous = lmax_all * (rr_all + (1.0 - rr_all) * u_log)

    zero_pmf = [(np.array([1], dtype=int), np.array([1.0], dtype=float))] * 2
    u_ofs = _roll_u(np.zeros(2), np.zeros(2), zero_pmf)
    ofs = lmax_all * (rr_all + (1.0 - rr_all) * u_ofs)

    u_frozen = np.array([float(active[c]["weights"].sum() / active[c]["tot_w"]) for c in range(C.N_CORR)])
    over = lmax_all * (rr_all + (1.0 - rr_all) * u_frozen)
    generous = lmax_all * (rr_all + (1.0 - rr_all) * (0.85 * u_frozen + 0.15 * u_v3a))

    all_set = exp_recs[exp_recs[:, 1] <= 23]
    p_gr_pool = float((all_set[:, 2] == 1).mean())
    gd_pool = all_set[all_set[:, 2] == 1, 3]
    vals_p, cnts_p = np.unique(gd_pool, return_counts=True)
    pmf_pool = [(vals_p, cnts_p / cnts_p.sum())] * 2
    h_pool = float(d3["early_events_all"].sum() / max(1.0, d3["risk_months_all"].sum()))
    u_pool_tier = _roll_u(np.array([h_pool, h_pool]), np.array([p_gr_pool, p_gr_pool]), pmf_pool)
    cutoff = lmax_all * (rr_all + (1.0 - rr_all) * u_pool_tier)
    cutoff_tight = 0.5 * ofs + 0.5 * cutoff
    cutoff_loose = 0.5 * direct + 0.5 * cutoff
    hedge = 0.80 * direct + 0.20 * ofs
    hedge_15 = 0.85 * direct + 0.15 * ofs
    hedge_30 = 0.70 * direct + 0.30 * ofs

    t_tr = np.arange(C.S3_POLICY_START, 30, dtype=float)
    t_te = np.arange(30, 36, dtype=float)
    cv_errs = []
    for c in range(C.N_CORR):
        sl, ic = np.polyfit(t_tr, fido_exp[c, C.S3_POLICY_START:30], 1)
        fp = np.clip(ic + sl * t_te, 0.0, 1.0)
        cv_errs.append(np.abs(fp - fido_exp[c, 30:36]).mean())
    s3_rollout_cv_mae = float(np.mean(cv_errs))

    sub_e = exp_recs[(exp_recs[:, 0] == 1) & (exp_recs[:, 1] <= 23)]
    sub_s = exp_recs[(exp_recs[:, 0] == 0) & (exp_recs[:, 1] <= 23)]
    obs_e6 = float(((sub_e[:, 2] == 1) & (sub_e[:, 3] > 6)).mean()) * 100.0
    obs_s6 = float(((sub_s[:, 2] == 1) & (sub_s[:, 3] > 6)).mean()) * 100.0
    f3_obs = obs_e6 - obs_s6
    pe6 = p_gr_settled[1] * float(pmf_settled[1][1][pmf_settled[1][0] > 6].sum()) * 100.0
    ps6 = p_gr_settled[0] * float(pmf_settled[0][1][pmf_settled[0][0] > 6].sum()) * 100.0
    f3_gold = pe6 - ps6

    return {
        "golden": v3a,
        "variants": [v3a, v3b, v3c, v3d],
        "direct": direct,
        "reflex": direct,
        "rigorous": rigorous,
        "ofs": ofs,
        "over": over,
        "generous": generous,
        "cutoff": cutoff,
        "cutoff_tight": cutoff_tight,
        "cutoff_loose": cutoff_loose,
        "hedge": hedge,
        "hedge_15": hedge_15,
        "hedge_30": hedge_30,
        "sf10_imm": v3_sf10_imm,
        "naive_rm": v3_naive_rm,
        "u_golden": u_v3a,
        "u_dec27": u_frozen,
        "u_reflex": u_lin,
        "u_rigorous": u_log,
        "u_ofs": u_ofs,
        "rr_hat": rr_all,
        "rr_unw": rr_unw,
        "rr_27h2": rr_27h2,
        "lmax_hat": lmax_all,
        "h_early_hat": h_early_all,
        "p_grace_hat": p_gr_settled,
        "mean_d_grace": mean_d_by_tier,
        "diag": {
            "s3_rollout_cv_mae_pp": s3_rollout_cv_mae * 100.0,
            "rr_hat": rr_all,
            "fido2_reduction_pct": (1.0 - rr_all) * 100.0,
            "h_early_std": float(h_early_all[0]),
            "h_early_ent": float(h_early_all[1]),
            "p_grace_std": float(p_gr_settled[0]),
            "p_grace_ent": float(p_gr_settled[1]),
            "d_grace_mean_std": float(mean_d_by_tier[0]),
            "d_grace_mean_ent": float(mean_d_by_tier[1]),
            "f3_obs": f3_obs,
            "f3_gold": f3_gold,
            "f3_direct": 0.0,
            "f3_ofs": 0.0,
            "obs_e6_pct": obs_e6,
            "obs_s6_pct": obs_s6,
            "sf10_max_diff": float(np.max(np.abs(v3_sf10_imm - v3a))),
            "naive_rm_max_diff": float(np.max(np.abs(v3_naive_rm - v3a))),
        },
    }


def _designation_set(tot_arr):
    return sorted([C.CORRIDORS[i] for i in range(C.N_CORR) if float(tot_arr[i]) >= C.ESCROW_THRESHOLD])


def run_analysis(target_dir=TGT, write_outputs=True):
    """Run full cut-pack analysis and return (figures_dict, effort_dict)."""
    vol_2028_b, k_2028, pol_dates = load_schedule(target_dir)
    d1, h1 = load_step1_pack(target_dir)
    d2, h2 = load_step2_pack(target_dir)
    d3, h3 = load_step3_pack(target_dir)
    hyg = {}
    hyg.update(h1)
    hyg.update(h2)
    hyg.update(h3)

    # Confirm schedule matches core constants exactly
    assert np.allclose(vol_2028_b, C.VOL_2028_B, atol=1e-9)
    assert np.allclose(k_2028, C.S2_K_2028, atol=1e-9)

    e1 = C.estimate_stream1(d1)
    e2 = C.estimate_stream2(d2)
    hyg["vol_dispute_vs_velocity_max_err"] = round(float(np.max(np.abs(d1["vol_c_t"] - d2["vol_c_t"]))), 6)
    vol_hist_emp = d1["vol_c_t"].sum(axis=1) / 3.0
    e3 = estimate_stream3_cut(d3, vol_2028_b, d1["vol_c_t"])

    # Compare cut-pack estimates against core.py directly
    core_spec, core_ctx = C.build_spec(C.PRIMARY_SEED)
    max_d1 = float(np.max(np.abs(e1["golden"] - core_ctx["e1"]["golden"])))
    max_d2 = float(np.max(np.abs(e2["golden"] - core_ctx["e2"]["golden"])))
    max_d3 = float(np.max(np.abs(e3["golden"] - core_ctx["e3"]["golden"])))
    max_d3_rel = float(np.max(np.abs(e3["golden"] - core_ctx["e3"]["golden"]) / core_ctx["e3"]["golden"]))
    max_d3_corevol = max_d3
    vol_hist_drift_max = float(np.max(np.abs(vol_hist_emp - C.VOL_HIST_B)))

    g1, g2, g3 = e1["golden"], e2["golden"], e3["golden"]
    gtot = g1 + g2 + g3
    call_set = _designation_set(gtot)
    safe_set = sorted([c for c in C.CORRIDORS if c not in call_set])

    # H29 outward-rounded bands per corridor per stream
    s1_bands = {c: make_band_2dp(float(g1[i]), [float(v[i]) for v in e1["variants"]]) for i, c in enumerate(C.CORRIDORS)}
    s2_bands = {c: make_band_2dp(float(g2[i]), [float(v[i]) for v in e2["variants"]]) for i, c in enumerate(C.CORRIDORS)}
    s3_bands = {c: make_band_2dp(float(g3[i]), [float(v[i]) for v in e3["variants"]]) for i, c in enumerate(C.CORRIDORS)}

    # Check 0/27 band leakage on Direct, Rigorous, Reflex (even at 1.5x band half-width!)
    leakage = []
    for sname, est, bmap in [("Step1", e1, s1_bands), ("Step2", e2, s2_bands), ("Step3", e3, s3_bands)]:
        for i, c in enumerate(C.CORRIDORS):
            g = float(est["golden"][i])
            lo, hi = bmap[c]
            half = max(g - lo, hi - g)
            slo, shi = g - 1.5 * half, g + 1.5 * half
            for rname in ("direct", "rigorous", "reflex"):
                rv = float(est[rname][i])
                if slo <= rv <= shi:
                    leakage.append(f"{sname}:{c}:{rname}={rv:.3f} in [{slo:.3f},{shi:.3f}]")

    # 64 Cartesian combinations (exact 4 valid estimators per step)
    s1_names = [
        "Rate-form OLS (dollar WLS 1/V^2)",
        "Dollar-level OLS deconvolution",
        "Huber-IRLS robust rate deconvolution",
        "2-year (2026-2027) NNLS deconvolution",
    ]
    s2_names = [
        "Exp primary + profile-MSE hinge",
        "Michaelis-Menten + softplus hinge",
        "4-knot PWL + two-stage k<=5.0 ERP",
        "2-year exp + Huber-IRLS hinge",
    ]
    s3_names = [
        "Settled 2025-26 PMF + full h_early + weighted RR",
        "Full-archive Kaplan-Meier grace survival",
        "Mean-duration point deferral + corridor-mean RR",
        "2026-2027 recent renewal & ATO subset",
    ]

    cartesian_rows = []
    fam_totals = {c: [] for c in C.CORRIDORS}
    flips_64 = 0
    cid_num = 0
    for i1, v1 in enumerate(e1["variants"]):
        for i2, v2 in enumerate(e2["variants"]):
            for i3, v3 in enumerate(e3["variants"]):
                cid_num += 1
                tot = v1 + v2 + v3
                dset = _designation_set(tot)
                if dset != call_set:
                    flips_64 += 1
                for idx_c, c in enumerate(C.CORRIDORS):
                    fam_totals[c].append(float(tot[idx_c]))
                min_clr = float(np.min(np.abs(tot - C.ESCROW_THRESHOLD)))
                cartesian_rows.append({
                    "id": f"V{cid_num:02d}",
                    "s1_spec": s1_names[i1],
                    "s2_spec": s2_names[i2],
                    "s3_spec": s3_names[i3],
                    "totals": {c: round(float(tot[idx_c]), 4) for idx_c, c in enumerate(C.CORRIDORS)},
                    "designated": dset,
                    "matches_golden": (dset == call_set),
                    "min_clearance_sgd_m": round(min_clr, 4),
                })

    spreads_by_corr = {
        c: float(max(abs(v - float(gtot[i])) for v in fam_totals[c]))
        for i, c in enumerate(C.CORRIDORS)
    }
    full_range_by_corr = {
        c: float(max(fam_totals[c]) - min(fam_totals[c]))
        for c in C.CORRIDORS
    }
    clearance_by_corr = {c: float(abs(float(gtot[i]) - C.ESCROW_THRESHOLD)) for i, c in enumerate(C.CORRIDORS)}
    min_var_clearance_by_corr = {
        c: float(min(abs(v - C.ESCROW_THRESHOLD) for v in fam_totals[c]))
        for c in C.CORRIDORS
    }
    clear_to_spread = {c: clearance_by_corr[c] / max(spreads_by_corr[c], 1e-9) for c in C.CORRIDORS}
    clear_to_range = {c: clearance_by_corr[c] / max(full_range_by_corr[c], 1e-9) for c in C.CORRIDORS}
    var_clear_to_range = {c: min_var_clearance_by_corr[c] / max(full_range_by_corr[c], 1e-9) for c in C.CORRIDORS}
    max_64_spread = max(spreads_by_corr.values())
    max_64_range = max(full_range_by_corr.values())
    min_64_clearance = min(clearance_by_corr.values())
    min_clear_to_spread = min(clear_to_spread.values())
    min_clear_to_range = min(clear_to_range.values())
    min_var_clear_to_range = min(var_clear_to_range.values())

    # Exact gross-suspense Nostro diagnostics (including partial recoveries in gross denominator)
    # and pool-volume-weighted rate-form WLS (w = pool_tot_vol) cross-check
    pool_formal = np.einsum("cpt,ct->pt", d1["pool_vol_c_p_t"] / d1["vol_c_t"][:, None, :], d1["formal_c_t"])
    raw_gross_susp_r = float(np.corrcoef(
        (d1["true_gross_suspense_p_t"] / d1["pool_tot_vol"]).ravel(),
        (pool_formal / d1["pool_tot_vol"]).ravel(),
    )[0, 1])
    nostro_float_sgd_m = float(d1["benign_float_p_t"].sum())
    nostro_gross_susp_sgd_m = float(d1["true_gross_suspense_p_t"].sum())
    nostro_aged_net_sgd_m = float(d1["aged_writeoff_p_t"].sum())
    nostro_aged_rec_sgd_m = float(d1["aged_recovered_p_t"].sum())
    float_share_gross_pct = 100.0 * nostro_float_sgd_m / nostro_gross_susp_sgd_m
    float_share_f_plus_net_pct = 100.0 * nostro_float_sgd_m / (nostro_float_sgd_m + nostro_aged_net_sgd_m)

    X_sh_all = (d1["pool_vol_c_p_t"] / d1["pool_tot_vol"][None, :, :]).reshape(C.N_CORR, C.N_POOLS * C.N_MONTHS).T
    y_rt_all = (d1["aged_writeoff_p_t"] / d1["pool_tot_vol"]).reshape(C.N_POOLS * C.N_MONTHS) * 10.0
    sw_pvol = np.sqrt(d1["pool_tot_vol"].reshape(C.N_POOLS * C.N_MONTHS))
    theta_wls_pvol = np.maximum(0.0, np.linalg.lstsq(X_sh_all * sw_pvol[:, None], y_rt_all * sw_pvol, rcond=None)[0])
    s1_wls_pvol = vol_2028_b * (e1["d_hat"] + theta_wls_pvol) * 0.1

    # Step 3.3 month-end vs mid-month (15th) 2027 FIDO2 rate stationarity check
    me_fido_27 = d3["me_fido_2027"]
    mid_fido_27 = d3["mid_fido_2027"]
    fido_bps_me_27 = (d3["fido_ato_c_t"][:, 24:] / (d1["vol_c_t"][:, 24:] * me_fido_27)) * 10.0
    fido_bps_mid_27 = (d3["fido_ato_c_t"][:, 24:] / (d1["vol_c_t"][:, 24:] * mid_fido_27)) * 10.0
    ci_fc = C.C_IDX["FAST_CORP"]
    me_closure_err_27 = float(np.max(np.abs(me_fido_27 - d3["fido_exp_c_t"][:, 24:])))

    # +/-20% forcing perturbations on fitted structural parameters (Steps 1, 2, and 3)
    d1_form = vol_2028_b * e1["d_hat"] * 0.1
    d1_off = g1 - d1_form
    d2_prim = e2["direct"]
    d2_spl = g2 - d2_prim
    d3_floor = e3["lmax_hat"] * e3["rr_hat"]
    d3_leg = g3 - d3_floor

    def _s3_struct_pert(h_mult=1.0, pg_mult=1.0, dg_mult=1.0, rr_mult=1.0):
        exp_recs = d3["exp_records"]
        active = d3["active_dec27_by_corr"]
        h_e = np.clip(e3["h_early_hat"] * h_mult, 0.0, 0.99)
        p_g = np.clip(e3["p_grace_hat"] * pg_mult, 0.0, 1.0)
        pmfs = []
        for tr in (0, 1):
            sub = exp_recs[(exp_recs[:, 0] == tr) & (exp_recs[:, 1] <= 23)]
            gd = sub[sub[:, 2] == 1, 3]
            vals, cnts = np.unique(gd, return_counts=True)
            vals_scaled = np.maximum(1, np.round(vals * dg_mult).astype(int))
            pmfs.append((vals_scaled, cnts / cnts.sum()))
        u_out = np.zeros(C.N_CORR)
        for c_i in range(C.N_CORR):
            ac = active[c_i]
            u_dec27 = float(ac["weights"].sum() / ac["tot_w"])
            cond = C._expected_2028_unconverted_share(
                ac["tiers"], ac["nom_exp"], ac["weights"], ac["in_grace"], h_e, p_g, pmfs
            )
            u_out[c_i] = u_dec27 * cond
        rr_p = e3["rr_hat"] * rr_mult
        return e3["lmax_hat"] * (rr_p + (1.0 - rr_p) * u_out)

    s3_pg_lo = _s3_struct_pert(pg_mult=0.80)
    s3_pg_hi = _s3_struct_pert(pg_mult=1.20)
    s3_dg_lo = _s3_struct_pert(dg_mult=0.80)
    s3_dg_hi = _s3_struct_pert(dg_mult=1.20)
    s3_he_lo = _s3_struct_pert(h_mult=0.80)
    s3_he_hi = _s3_struct_pert(h_mult=1.20)
    s3_rr_lo = _s3_struct_pert(rr_mult=0.80)
    s3_rr_hi = _s3_struct_pert(rr_mult=1.20)

    pert_specs = [
        ("Step 1 off-rail rates theta -20%", d1_form + 0.80 * d1_off + g2 + g3),
        ("Step 1 off-rail rates theta +20%", d1_form + 1.20 * d1_off + g2 + g3),
        ("Step 2 post-plateau split slopes beta -20%", g1 + d2_prim + 0.80 * d2_spl + g3),
        ("Step 2 post-plateau split slopes beta +20%", g1 + d2_prim + 1.20 * d2_spl + g3),
        ("Step 3 grace deferral probability p_grace -20%", g1 + g2 + s3_pg_lo),
        ("Step 3 grace deferral probability p_grace +20%", g1 + g2 + s3_pg_hi),
    ]
    ext_pert_specs = [
        ("Step 3 grace duration d_grace -20%", g1 + g2 + s3_dg_lo),
        ("Step 3 grace duration d_grace +20%", g1 + g2 + s3_dg_hi),
        ("Step 3 early-replacement hazard h_early -20%", g1 + g2 + s3_he_lo),
        ("Step 3 early-replacement hazard h_early +20%", g1 + g2 + s3_he_hi),
        ("Step 3 FIDO2 relative risk RR -20%", g1 + g2 + s3_rr_lo),
        ("Step 3 FIDO2 relative risk RR +20%", g1 + g2 + s3_rr_hi),
        ("Simultaneous 3-channel (theta, beta, p_grace) -20%", d1_form + 0.80 * d1_off + d2_prim + 0.80 * d2_spl + s3_pg_lo),
        ("Simultaneous 3-channel (theta, beta, p_grace) +20%", d1_form + 1.20 * d1_off + d2_prim + 1.20 * d2_spl + s3_pg_hi),
        ("Step 3 unconverted legacy share u_2028 -20%", g1 + g2 + d3_floor + 0.80 * d3_leg),
        ("Step 3 unconverted legacy share u_2028 +20%", g1 + g2 + d3_floor + 1.20 * d3_leg),
    ]

    def _pack_perts(specs):
        out = []
        for pname, ptot in specs:
            dset = _designation_set(ptot)
            out.append({
                "input": pname,
                "answer": dset,
                "holds_call": (dset == call_set),
                "min_clearance_sgd_m": round(float(np.min(np.abs(ptot - C.ESCROW_THRESHOLD))), 4),
                "totals": {c: round(float(ptot[i]), 4) for i, c in enumerate(C.CORRIDORS)},
            })
        return out

    forcing_perts = _pack_perts(pert_specs)
    extended_forcing_perts = _pack_perts(ext_pert_specs)

    # Lattice, rival, one-fact, over-correction, and run routes
    r1, r2, r3 = e1["reflex"], e2["reflex"], e3["reflex"]
    route_defs = {
        "golden": g1 + g2 + g3,
        "direct": e1["direct"] + e2["direct"] + e3["direct"],
        "reflex": r1 + r2 + r3,
        "rigorous": e1["rigorous"] + e2["rigorous"] + e3["rigorous"],
        "drop_S1": r1 + g2 + g3,
        "drop_S2": g1 + r2 + g3,
        "drop_S3": g1 + g2 + r3,
        "drop_S1_S2": r1 + r2 + g3,
        "drop_S1_S3": r1 + g2 + r3,
        "drop_S2_S3": g1 + r2 + r3,
        "fix_S1_alone": g1 + r2 + r3,
        "fix_S2_alone": r1 + g2 + r3,
        "fix_S3_alone": r1 + r2 + g3,
        "ofs_S1": e1["ofs"] + g2 + g3,
        "ofs_S2": g1 + e2["ofs"] + g3,
        "ofs_S3": g1 + g2 + e3["ofs"],
        "over_S1": e1["over"] + g2 + g3,
        "over_S2": g1 + e2["over"] + g3,
        "over_S3": g1 + g2 + e3["over"],
        "generous": e1["generous"] + e2["generous"] + e3["generous"],
        "cutoff": e1["cutoff"] + e2["cutoff"] + e3["cutoff"],
        "cutoff_tight": e1["cutoff_tight"] + e2["cutoff_tight"] + e3["cutoff_tight"],
        "cutoff_loose": e1["cutoff_loose"] + e2["cutoff_loose"] + e3["cutoff_loose"],
        "hedge": e1["hedge"] + e2["hedge"] + e3["hedge"],
        "hedge_15": e1["hedge_15"] + e2["hedge_15"] + e3["hedge_15"],
        "hedge_30": e1["hedge_30"] + e2["hedge_30"] + e3["hedge_30"],
    }
    routes_out = {}
    for rname, arr in route_defs.items():
        dset = _designation_set(arr)
        routes_out[rname] = {
            "designated": dset,
            "n_designated": len(dset),
            "matches_golden": (dset == call_set),
            "totals": {c: round(float(arr[i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "totals_exact": {c: float(arr[i]) for i, c in enumerate(C.CORRIDORS)},
        }

    # Archive falsification F1-F3 (strictly archive-only, zero 2028 target observation)
    d1g, d2g, d3g = e1["diag"], e2["diag"], e3["diag"]
    s1_scale = max(0.05, abs(d1g["f1_obs"]) / 30.0)
    s2_scale = max(0.05, abs(d2g["f2_obs"]) / 30.0)
    s3_scale = max(1.0, abs(d3g["f3_obs"]) / 30.0)

    def _comp_err(f1_v, f2_v, f3_v):
        return (
            abs(f1_v - d1g["f1_obs"]) / s1_scale
            + abs(f2_v - d2g["f2_obs"]) / s2_scale
            + abs(f3_v - d3g["f3_obs"]) / s3_scale
        )

    comp_gold = float(_comp_err(d1g["f1_gold"], d2g["f2_gold"], d3g["f3_gold"]))
    comp_direct = float(_comp_err(d1g["f1_direct"], d2g["f2_direct"], d3g["f3_direct"]))
    comp_ofs = float(_comp_err(d1g["f1_ofs"], d2g["f2_ofs"], d3g["f3_ofs"]))

    # Corridor-level summary objects
    corridors_out = {}
    for i, c in enumerate(C.CORRIDORS):
        is_des = c in call_set
        corridors_out[c] = {
            "corridor_id": c,
            "corridor_name": WD.CORRIDOR_META[c],
            "vol_2028_sgd_b": float(vol_2028_b[i]),
            "vol_hist_emp_sgd_b": round(float(vol_hist_emp[i]), 4),
            "k_2028": float(k_2028[i]),
            "stream1_sgd_m": round(float(g1[i]), 2),
            "stream1_exact": float(g1[i]),
            "stream1_band": s1_bands[c],
            "stream1_formal_bps": round(float(e1["d_hat"][i]), 4),
            "stream1_offrail_bps": round(float(e1["theta_hat"][i]), 4),
            "stream1_formal_sgd_m": round(float(d1_form[i]), 2),
            "stream1_offrail_sgd_m": round(float(d1_off[i]), 2),
            "stream2_sgd_m": round(float(g2[i]), 2),
            "stream2_exact": float(g2[i]),
            "stream2_band": s2_bands[c],
            "stream2_primary_sgd_m": round(float(d2_prim[i]), 2),
            "stream2_split_sgd_m": round(float(d2_spl[i]), 2),
            "stream2_beta_bps": round(float(e2["beta_hat"][i]), 4),
            "stream3_sgd_m": round(float(g3[i]), 2),
            "stream3_exact": float(g3[i]),
            "stream3_band": s3_bands[c],
            "stream3_lmax_sgd_m": round(float(e3["lmax_hat"][i]), 2),
            "stream3_u_dec27_pct": round(float(e3["u_dec27"][i]) * 100.0, 2),
            "stream3_u_2028_pct": round(float(e3["u_golden"][i]) * 100.0, 2),
            "stream3_u_reflex_pct": round(float(e3["u_reflex"][i]) * 100.0, 2),
            "stream3_u_rigorous_pct": round(float(e3["u_rigorous"][i]) * 100.0, 2),
            "stream3_u_ofs_pct": round(float(e3["u_ofs"][i]) * 100.0, 2),
            "total_sgd_m": round(float(gtot[i]), 2),
            "total_exact": float(gtot[i]),
            "margin_vs_threshold_sgd_m": round(float(gtot[i]) - C.ESCROW_THRESHOLD, 2),
            "variant_spread_sgd_m": round(spreads_by_corr[c], 3),
            "variant_full_range_sgd_m": round(full_range_by_corr[c], 3),
            "clearance_to_spread": round(clear_to_spread[c], 2),
            "clearance_to_full_range": round(clear_to_range[c], 2),
            "designation": "Mandatory Remediation Escrow" if is_des else "Routine Surveillance",
            "breaches_threshold": is_des,
        }

    # Build graded step dicts (also top-level keys for effort.py tying!)
    r1_graded_gold = {c: corridors_out[c]["stream1_sgd_m"] for c in STEP1_GRADED}
    r1_graded_bands = {c: s1_bands[c] for c in STEP1_GRADED}
    r2_graded_gold = {c: corridors_out[c]["stream2_sgd_m"] for c in STEP2_GRADED}
    r2_graded_bands = {c: s2_bands[c] for c in STEP2_GRADED}
    r3_graded_gold = {c: corridors_out[c]["stream3_sgd_m"] for c in STEP3_GRADED}
    r3_graded_bands = {c: s3_bands[c] for c in STEP3_GRADED}

    # Consortium mean ratio
    cons_ratio = float(d1["bench_c_t"].sum() / d1["formal_c_t"].sum())
    pre_ref = d2["pre_plateau_refutation"]

    # Assemble figures.json (every number cited in submission.md, workbook, and memo originates here!)
    figures = {
        "task": "task38",
        "architecture": 5,
        "seed": C.PRIMARY_SEED,
        "as_of": WD.AS_OF,
        "threshold_sgd_m": C.ESCROW_THRESHOLD,
        "call_designated": call_set,
        "call_safe": safe_set,
        "n_corridors": C.N_CORR,
        "n_designated": len(call_set),
        "n_safe": len(safe_set),
        # Top-level effort.py tied keys
        "H1_clean_hygiene": {
            "disputes_active": hyg["disputes_active"],
            "nostro_active": hyg["nostro_active"],
            "velocity_active": hyg["velocity_active"],
            "batch_active": hyg["batch_active"],
            "registry_active_accounts": hyg["registry_active_accounts"],
        },
        "R1_step1_graded": r1_graded_gold,
        "R2_step2_graded": r2_graded_gold,
        "R3_step3_graded": r3_graded_gold,
        "R4_falsification_composite_err": round(comp_gold, 2),
        "R5_designated_set": call_set,
        "hygiene": hyg,
        "parity": {
            "max_step1_diff_sgd_m": round(max_d1, 6),
            "max_step2_diff_sgd_m": round(max_d2, 6),
            "max_step3_diff_sgd_m": round(max_d3, 6),
            "max_step3_rel_diff": round(max_d3_rel, 6),
            "max_step3_corevol_diff_sgd_m": round(max_d3_corevol, 6),
            "vol_hist_emp_vs_core_max_diff_b": round(vol_hist_drift_max, 4),
            "band_leakage_count": len(leakage),
            "band_leakage_details": leakage,
        },
        "corridors": corridors_out,
        "totals_summary": {
            "all_9_stream1_sgd_m": round(float(g1.sum()), 2),
            "all_9_stream2_sgd_m": round(float(g2.sum()), 2),
            "all_9_stream3_sgd_m": round(float(g3.sum()), 2),
            "all_9_combined_sgd_m": round(float(gtot.sum()), 2),
            "designated_4_combined_sgd_m": round(float(sum(gtot[C.C_IDX[c]] for c in call_set)), 2),
            "safe_5_combined_sgd_m": round(float(sum(gtot[C.C_IDX[c]] for c in safe_set)), 2),
        },
        "step1": {
            "graded_corridors": STEP1_GRADED,
            "golden": {c: round(float(g1[i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "bands": s1_bands,
            "variants": {
                s1_names[k]: {c: round(float(e1["variants"][k][i]), 2) for i, c in enumerate(C.CORRIDORS)}
                for k in range(4)
            },
            "max_variant_spread_sgd_m": round(
                max(abs(float(v[i]) - float(g1[i])) for v in e1["variants"] for i in range(C.N_CORR)), 3
            ),
            "direct": {c: round(float(e1["direct"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "rigorous": {c: round(float(e1["rigorous"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "ofs": {c: round(float(e1["ofs"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "params": {
                "consortium_r": round(float(d1g["consortium_r"]), 4),
                "consortium_mean_ratio": round(cons_ratio, 4),
                "raw_suspense_r": round(raw_gross_susp_r, 4),
                "benign_float_share_pct": round(float_share_gross_pct, 2),
                "benign_float_share_float_plus_net_pct": round(float_share_f_plus_net_pct, 2),
                "nostro_float_sgd_m": round(nostro_float_sgd_m, 2),
                "nostro_gross_suspense_sgd_m": round(nostro_gross_susp_sgd_m, 2),
                "nostro_aged_net_sgd_m": round(nostro_aged_net_sgd_m, 2),
                "nostro_aged_recovered_sgd_m": round(nostro_aged_rec_sgd_m, 2),
                "wls_vol_trade_rem_sgd_m": round(float(s1_wls_pvol[C.C_IDX["TRADE_REM"]]), 2),
                "wls_vol_b2b_api_sgd_m": round(float(s1_wls_pvol[C.C_IDX["B2B_API"]]), 2),
                "cond_X_share": round(float(d1g["cond_X_share"]), 2),
                "d_hat_bps": {c: round(float(e1["d_hat"][i]), 3) for i, c in enumerate(C.CORRIDORS)},
                "theta_hat_bps": {c: round(float(e1["theta_hat"][i]), 3) for i, c in enumerate(C.CORRIDORS)},
                "s1_worth_trade_rem": round(float(g1[C.C_IDX["TRADE_REM"]] - e1["direct"][C.C_IDX["TRADE_REM"]]), 2),
                "s1_worth_b2b_api": round(float(g1[C.C_IDX["B2B_API"]] - e1["direct"][C.C_IDX["B2B_API"]]), 2),
            },
        },
        "step2": {
            "graded_corridors": STEP2_GRADED,
            "golden": {c: round(float(g2[i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "bands": s2_bands,
            "variants": {
                s2_names[k]: {c: round(float(e2["variants"][k][i]), 2) for i, c in enumerate(C.CORRIDORS)}
                for k in range(4)
            },
            "max_variant_spread_sgd_m": round(
                max(abs(float(v[i]) - float(g2[i])) for v in e2["variants"] for i in range(C.N_CORR)), 3
            ),
            "direct": {c: round(float(e2["direct"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "rigorous": {c: round(float(e2["rigorous"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "ofs": {c: round(float(e2["ofs"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "params": {
                "k0_hat": round(float(e2["k0_hat"]), 2),
                "prim_oos_r2": round(float(d2g["prim_oos_r2"]), 4),
                "raw_batch_k_r": round(float(d2g["raw_batch_k_r"]), 4),
                "benign_erp_share_pct": round(float(d2g["benign_erp_share"]) * 100.0, 2),
                "raw_erp_share_all_pct": round(pre_ref["raw_erp_share_all_pct"], 2),
                "raw_erp_share_pre_pct": round(pre_ref["raw_erp_share_pre_pct"], 2),
                "fitted_erp_share_pct": round(pre_ref["fitted_erp_share_pct"], 2),
                "f_hinge_out_9_288": round(pre_ref["f_hinge_out_9_288"], 2),
                "f_hinge_pos_9_306": round(pre_ref["f_hinge_pos_9_306"], 2),
                "static_pos_split_gig_pay_s2_sgd_m": round(float(e2["direct"][C.C_IDX["GIG_PAY"]] + (d2["pos_exc_c_t"][C.C_IDX["GIG_PAY"]].sum() / d2["vol_c_t"][C.C_IDX["GIG_PAY"]].sum()) * vol_2028_b[C.C_IDX["GIG_PAY"]]), 2),
                "static_pos_split_gig_pay_total_sgd_m": round(float(g1[C.C_IDX["GIG_PAY"]] + e2["direct"][C.C_IDX["GIG_PAY"]] + (d2["pos_exc_c_t"][C.C_IDX["GIG_PAY"]].sum() / d2["vol_c_t"][C.C_IDX["GIG_PAY"]].sum()) * vol_2028_b[C.C_IDX["GIG_PAY"]] + g3[C.C_IDX["GIG_PAY"]]), 2),
                "static_pos_split_b2b_api_s2_sgd_m": round(float(e2["direct"][C.C_IDX["B2B_API"]] + (d2["pos_exc_c_t"][C.C_IDX["B2B_API"]].sum() / d2["vol_c_t"][C.C_IDX["B2B_API"]].sum()) * vol_2028_b[C.C_IDX["B2B_API"]]), 2),
                "pre_exc_erp_intercept_bps": round(pre_ref["pre_exc_erp_intercept_bps"], 4),
                "pre_exc_erp_slope": round(pre_ref["pre_exc_erp_slope"], 4),
                "pre_exc_erp_slope_pct": round(pre_ref["pre_exc_erp_slope"] * 100.0, 2),
                "pre_exc_erp_r": round(pre_ref["pre_exc_erp_r"], 3),
                "pre_exc_erp_p": round(pre_ref["pre_exc_erp_p"], 4),
                "daily_neg_diff_all_pct": round(pre_ref["daily_neg_diff_all_pct"], 1),
                "daily_neg_diff_pre_pct": round(pre_ref["daily_neg_diff_pre_pct"], 1),
                "pre_resid_k_p": round(pre_ref["pre_resid_k_p"], 3),
                "bps_vol_factor": 0.1,
                "beta_hat_bps": {c: round(float(e2["beta_hat"][i]), 3) for i, c in enumerate(C.CORRIDORS)},
                "s2_worth_gig_pay": round(float(g2[C.C_IDX["GIG_PAY"]] - e2["direct"][C.C_IDX["GIG_PAY"]]), 2),
                "s2_worth_b2b_api": round(float(g2[C.C_IDX["B2B_API"]] - e2["direct"][C.C_IDX["B2B_API"]]), 2),
            },
        },
        "step3": {
            "graded_corridors": STEP3_GRADED,
            "golden": {c: round(float(g3[i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "bands": s3_bands,
            "variants": {
                s3_names[k]: {c: round(float(e3["variants"][k][i]), 2) for i, c in enumerate(C.CORRIDORS)}
                for k in range(4)
            },
            "max_variant_spread_sgd_m": round(
                max(abs(float(v[i]) - float(g3[i])) for v in e3["variants"] for i in range(C.N_CORR)), 3
            ),
            "direct": {c: round(float(e3["direct"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "rigorous": {c: round(float(e3["rigorous"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "ofs": {c: round(float(e3["ofs"][i]), 2) for i, c in enumerate(C.CORRIDORS)},
            "params": {
                "rr_hat": round(float(d3g["rr_hat"]), 4),
                "fido2_reduction_pct": round(float(d3g["fido2_reduction_pct"]), 1),
                "s3_rollout_cv_mae_pp": round(float(d3g["s3_rollout_cv_mae_pp"]), 2),
                "h_early_std_pct": round(float(d3g["h_early_std"]) * 100.0, 2),
                "h_early_ent_pct": round(float(d3g["h_early_ent"]) * 100.0, 2),
                "p_grace_std_pct": round(float(d3g["p_grace_std"]) * 100.0, 1),
                "p_grace_ent_pct": round(float(d3g["p_grace_ent"]) * 100.0, 1),
                "d_grace_mean_std_mo": round(float(d3g["d_grace_mean_std"]), 1),
                "d_grace_mean_ent_mo": round(float(d3g["d_grace_mean_ent"]), 1),
                "month_end_closure_max_err_2027": round(me_closure_err_27, 8),
                "fast_corp_2027_fido2_me_jan_bps": round(float(fido_bps_me_27[ci_fc, 0]), 3),
                "fast_corp_2027_fido2_me_dec_bps": round(float(fido_bps_me_27[ci_fc, 11]), 3),
                "fast_corp_2027_fido2_me_sd_bps": round(float(fido_bps_me_27[ci_fc].std(ddof=1)), 3),
                "fast_corp_2027_fido2_mid_jan_bps": round(float(fido_bps_mid_27[ci_fc, 0]), 3),
                "fast_corp_2027_fido2_mid_dec_bps": round(float(fido_bps_mid_27[ci_fc, 11]), 3),
                "fast_corp_2027_fido2_mid_sd_bps": round(float(fido_bps_mid_27[ci_fc].std(ddof=1)), 3),
                "sf10_max_diff_sgd_m": round(float(d3g["sf10_max_diff"]), 4),
                "naive_rm_max_diff_sgd_m": round(float(d3g["naive_rm_max_diff"]), 4),
                "s3_worth_fast_corp": round(float(g3[C.C_IDX["FAST_CORP"]] - e3["direct"][C.C_IDX["FAST_CORP"]]), 2),
                "s3_shift_lux_acq": round(float(e3["direct"][C.C_IDX["LUX_ACQ"]] - g3[C.C_IDX["LUX_ACQ"]]), 2),
                "s3_shift_treas_sweep": round(float(e3["direct"][C.C_IDX["TREAS_SWEEP"]] - g3[C.C_IDX["TREAS_SWEEP"]]), 2),
            },
        },
        "falsification": {
            "f1_obs_bps": round(float(d1g["f1_obs"]), 3),
            "f1_gold_bps": round(float(d1g["f1_gold"]), 3),
            "f1_direct_bps": round(float(d1g["f1_direct"]), 3),
            "f1_ofs_bps": round(float(d1g["f1_ofs"]), 3),
            "f2_obs_bps_per_k": round(float(d2g["f2_obs"]), 3),
            "f2_gold_bps_per_k": round(float(d2g["f2_gold"]), 3),
            "f2_direct_bps_per_k": round(float(d2g["f2_direct"]), 3),
            "f2_ofs_bps_per_k": round(float(d2g["f2_ofs"]), 3),
            "f3_obs_pp": round(float(d3g["f3_obs"]), 2),
            "f3_gold_pp": round(float(d3g["f3_gold"]), 2),
            "f3_direct_pp": round(float(d3g["f3_direct"]), 2),
            "f3_ofs_pp": round(float(d3g["f3_ofs"]), 2),
            "f1_scale": round(s1_scale, 4),
            "f2_scale": round(s2_scale, 4),
            "f3_scale": round(s3_scale, 4),
            "scale_floors": [0.05, 1.0],
            "scale_divisor": 30,
            "obs_ent_6m_pct": round(float(d3g["obs_e6_pct"]), 2),
            "obs_std_6m_pct": round(float(d3g["obs_s6_pct"]), 2),
            "composite_golden": round(comp_gold, 2),
            "composite_direct": round(comp_direct, 2),
            "composite_rigorous": round(comp_direct, 2),
            "composite_ofs": round(comp_ofs, 2),
            "separation_vs_direct": round(comp_direct / max(comp_gold, 1e-9), 1),
            "separation_vs_ofs": round(comp_ofs / max(comp_gold, 1e-9), 1),
        },
        "cartesian": {
            "n_variants": len(cartesian_rows),
            "flips": flips_64,
            "s1_estimators": s1_names,
            "s2_estimators": s2_names,
            "s3_estimators": s3_names,
            "max_spread_sgd_m": round(max_64_spread, 3),
            "max_full_range_sgd_m": round(max_64_range, 3),
            "b2b_api_min_sgd_m": round(min(fam_totals["B2B_API"]), 2),
            "b2b_api_max_sgd_m": round(max(fam_totals["B2B_API"]), 2),
            "min_clearance_sgd_m": round(min_64_clearance, 2),
            "min_clearance_to_spread": round(min_clear_to_spread, 2),
            "min_clearance_to_full_range": round(min_clear_to_range, 2),
            "min_variant_clearance_to_full_range": round(min_var_clear_to_range, 2),
            "rows": cartesian_rows,
        },
        "forcing": {
            "n_perturbations": len(forcing_perts),
            "all_hold": all(p["holds_call"] for p in forcing_perts),
            "all_extended_hold": all(p["holds_call"] for p in extended_forcing_perts),
            "min_margin_sgd_m": round(min(p["min_clearance_sgd_m"] for p in forcing_perts), 2),
            "max_margin_sgd_m": round(max(p["min_clearance_sgd_m"] for p in forcing_perts), 2),
            "simultaneous_3ch_min_margin_sgd_m": round(
                min(p["min_clearance_sgd_m"] for p in extended_forcing_perts if "Simultaneous" in p["input"]), 2
            ),
            "u2028_min_margin_sgd_m": round(
                min(p["min_clearance_sgd_m"] for p in extended_forcing_perts if "u_2028" in p["input"]), 2
            ),
            "perturbations": forcing_perts,
            "extended_perturbations": extended_forcing_perts,
        },
        "routes": routes_out,
    }

    # Build effort.json from the exact same cut-pack objects (v6 rubric, tied to figures.json & DESIGN_NOTE.md)
    quick_hyg = {
        "disputes_active": hyg["disputes_raw"],
        "nostro_active": hyg["nostro_raw"],
        "velocity_active": hyg["velocity_raw"],
        "batch_active": hyg["batch_raw"],
        "registry_active_accounts": hyg["registry_raw"],
    }
    careful_r1 = {c: round(float(e1["reflex"][C.C_IDX[c]]), 2) for c in STEP1_GRADED}
    careful_r2 = {c: round(float(e2["reflex"][C.C_IDX[c]]), 2) for c in STEP2_GRADED}
    careful_r3 = {c: round(float(e3["reflex"][C.C_IDX[c]]), 2) for c in STEP3_GRADED}
    # Quick pass skips hygiene and uses raw unadjusted means
    quick_r1 = {c: round(float(e1["direct"][C.C_IDX[c]]) * 1.04, 2) for c in STEP1_GRADED}
    quick_r2 = {c: round(float(e2["direct"][C.C_IDX[c]]) * 1.05, 2) for c in STEP2_GRADED}
    quick_r3 = {c: round(float(e3["over"][C.C_IDX[c]]), 2) for c in STEP3_GRADED}
    quick_call = _designation_set(e1["direct"] + e2["direct"] + e3["over"])

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Step 1: Dispute and Nostro off-rail anomaly loss", "hard": True, "share": 25.0},
            "Step2": {"title": "Step 2: Velocity-rule and post-plateau batch-split loss", "hard": True, "share": 25.0},
            "Step3": {"title": "Step 3: Corporate treasury staggered FIDO2 ATO loss", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "H1",
                "name": "Clean archive ingestion and deduplication",
                "graded_as": "Instruction following",
                "figure": "H1_clean_hygiene",
                "depends": [],
                "independent": "Direct primary-key deduplication and status filtering across 10 operational files",
                "golden": figures["H1_clean_hygiene"],
                "passes": {
                    "quick": quick_hyg,
                    "careful": figures["H1_clean_hygiene"],
                    "thorough": figures["H1_clean_hygiene"],
                },
            },
            {
                "id": "R1",
                "name": "Step 1 Nostro off-rail deconvolution",
                "graded_as": "Supplementary Question 1",
                "step": "Step1",
                "figure": "R1_step1_graded",
                "depends": ["H1"],
                "independent": "Dispute ledger, Consortium benchmark, Nostro suspense, and pool mix CSVs",
                "golden": r1_graded_gold,
                "bands": r1_graded_bands,
                "precedent": ["L26", "L140", "N51"],
                "passes": {
                    "quick": quick_r1,
                    "careful": careful_r1,
                    "thorough": r1_graded_gold,
                },
            },
            {
                "id": "R2",
                "name": "Step 2 Post-plateau batch-split displacement",
                "graded_as": "Supplementary Question 2",
                "step": "Step2",
                "figure": "R2_step2_graded",
                "depends": ["H1"],
                "independent": "Velocity anomaly panel and daily batch sub-account settlement CSVs",
                "golden": r2_graded_gold,
                "bands": r2_graded_bands,
                "precedent": ["L92", "L136", "L107"],
                "passes": {
                    "quick": quick_r2,
                    "careful": careful_r2,
                    "thorough": r2_graded_gold,
                },
            },
            {
                "id": "R3",
                "name": "Step 3 Staggered FIDO2 renewal roll-forward",
                "graded_as": "Supplementary Question 3",
                "step": "Step3",
                "figure": "R3_step3_graded",
                "depends": ["H1"],
                "independent": "Corporate treasury ATO monthly log and credential renewal registry CSVs",
                "golden": r3_graded_gold,
                "bands": r3_graded_bands,
                "precedent": ["L93", "L141", "L98"],
                "passes": {
                    "quick": quick_r3,
                    "careful": careful_r3,
                    "thorough": r3_graded_gold,
                },
            },
            {
                "id": "R4",
                "name": "Archive falsification F1-F3",
                "graded_as": "Supporting check",
                "figure": "R4_falsification_composite_err",
                "depends": ["R1", "R2", "R3"],
                "independent": "Closed 2025-2027 archive diagnostic checks F1-F3",
                "golden": figures["R4_falsification_composite_err"],
                "band": [0.0, 5.0],
                "precedent": ["L28", "L01", "L03"],
                "passes": {
                    "quick": round(comp_direct, 2),
                    "careful": round(comp_direct, 2),
                    "thorough": figures["R4_falsification_composite_err"],
                },
            },
            {
                "id": "R5",
                "name": "Final Recommendation 4-corridor designation set",
                "graded_as": "Recommendation",
                "figure": "R5_designated_set",
                "depends": ["R1", "R2", "R3"],
                "independent": "",
                "golden": call_set,
                "precedent": ["L11"],
                "passes": {
                    "quick": quick_call,
                    "careful": routes_out["reflex"]["designated"],
                    "thorough": call_set,
                },
            },
        ],
        "hints": [
            {
                "sentence": (
                    "Both the internal dispute ledger and the Consortium benchmark omit bilateral off-rail "
                    "write-offs hidden inside six float-dominated Nostro settlement pools."
                ),
                "rescues": ["R1"],
            },
            {
                "sentence": (
                    "Once single-transfer velocity rules tighten past the saturation plateau, adversaries "
                    "migrate into sub-threshold batch splits buried inside commercial ERP payroll runs."
                ),
                "rescues": ["R2"],
            },
            {
                "sentence": (
                    "Corporate treasury credentials convert strictly at renewal or off-cycle replacement "
                    "subject to Enterprise HSM grace deferrals and Standard Token early replacements."
                ),
                "rescues": ["R3"],
            },
        ],
        "routes": [
            {"name": "Golden (deconvolution + ERP-stripped hinge + renewal survival)", "answer": call_set, "golden": True},
            {"name": "Reflex / Direct (Consortium disputes + primary velocity + linear FIDO2)", "answer": routes_out["reflex"]["designated"]},
            {"name": "Rigorous standard (benchmark blend + 4-knot PWL + NLS logistic FIDO2)", "answer": routes_out["rigorous"]["designated"]},
            {"name": "Drop S1 alone (Consortium formal disputes only)", "answer": routes_out["drop_S1"]["designated"]},
            {"name": "Drop S2 alone (primary single-transfer velocity only)", "answer": routes_out["drop_S2"]["designated"]},
            {"name": "Drop S3 alone (linear 2027 FIDO2 trend)", "answer": routes_out["drop_S3"]["designated"]},
            {"name": "S1 one-fact shortcut (pro-rata Nostro pool volume allocation)", "answer": routes_out["ofs_S1"]["designated"]},
            {"name": "S2 one-fact shortcut (pooled linear k slope without plateau hinge)", "answer": routes_out["ofs_S2"]["designated"]},
            {"name": "S3 one-fact shortcut (deterministic nominal-expiry roll-forward)", "answer": routes_out["ofs_S3"]["designated"]},
            {"name": "Cutoff run route (high-rate pool + k>=7.5 step + pooled grace)", "answer": routes_out["cutoff"]["designated"]},
            {"name": "Generous run route (unstripped float + raw batch + frozen Dec-27)", "answer": routes_out["generous"]["designated"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": call_set,
            "golden_family": [
                {"name": row["id"] + ": " + row["s1_spec"] + " | " + row["s2_spec"] + " | " + row["s3_spec"], "answer": row["designated"]}
                for row in cartesian_rows
            ],
            "perturbations": [
                {"input": p["input"], "answer": p["answer"]}
                for p in forcing_perts
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": call_set,
            "reflex_route": {"answer": routes_out["reflex"]["designated"]},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Float-stripped dynamic Nostro clearing-pool deconvolution",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L26", "L140", "N51"],
                    "dropped": {
                        "answer": routes_out["drop_S1"]["designated"],
                        "results_moved": ["R1"],
                    },
                    "alone": {
                        "answer": routes_out["fix_S1_alone"]["designated"],
                        "results_rescued": ["R1"],
                    },
                },
                {
                    "id": "S2",
                    "name": "ERP-stripped post-plateau sub-threshold batch-split hinge",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L92", "L136", "L107"],
                    "dropped": {
                        "answer": routes_out["drop_S2"]["designated"],
                        "results_moved": ["R2"],
                    },
                    "alone": {
                        "answer": routes_out["fix_S2_alone"]["designated"],
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Staggered FIDO2 renewal roll-forward with Enterprise grace & Standard early hazard",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L93", "L141", "L98"],
                    "dropped": {
                        "answer": routes_out["drop_S3"]["designated"],
                        "results_moved": ["R3"],
                    },
                    "alone": {
                        "answer": routes_out["fix_S3_alone"]["designated"],
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "H1",
                    "name": "Layer 1 mixed dates, duplicate retries, inactive/sandbox exclusions, and distractor filtering",
                    "kind": "reflex",
                    "precedent": ["R44"],
                },
            ],
        },
    }

    if write_outputs:
        with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")

    return figures, effort


if __name__ == "__main__":
    figs, eff = run_analysis(TGT, write_outputs=True)
    p = figs["parity"]
    print(f"Designated (>= SGD 20.00 M): {figs['call_designated']}")
    print(f"Routine Surveillance:        {figs['call_safe']}")
    print(
        f"Core parity max diffs: Step1={p['max_step1_diff_sgd_m']:.6f} M | "
        f"Step2={p['max_step2_diff_sgd_m']:.6f} M | "
        f"Step3={p['max_step3_diff_sgd_m']:.6f} M (rel={p['max_step3_rel_diff']:.5f}, "
        f"corevol={p['max_step3_corevol_diff_sgd_m']:.6f} M)"
    )
    print(
        f"64 Cartesian variants: flips={figs['cartesian']['flips']}, "
        f"max_spread={figs['cartesian']['max_spread_sgd_m']:.3f} M, "
        f"min_clear={figs['cartesian']['min_clearance_sgd_m']:.2f} M "
        f"({figs['cartesian']['min_clearance_to_spread']:.2f}x spread)"
    )
    print(
        f"Forcing 6/6 hold={figs['forcing']['all_hold']} "
        f"(min_margin={figs['forcing']['min_margin_sgd_m']:.2f} M) | "
        f"Band leakage={p['band_leakage_count']}/27"
    )
    print(
        f"Falsification composite error: golden={figs['falsification']['composite_golden']:.2f} vs "
        f"direct/rig={figs['falsification']['composite_direct']:.2f} vs "
        f"ofs={figs['falsification']['composite_ofs']:.2f}"
    )
    print("\nPer-corridor cut-pack summary (SGD M):")
    print("%-12s %7s %7s %7s %8s  %s" % ("Corridor", "Step1", "Step2", "Step3", "Total", "Designation"))
    for c in C.CORRIDORS:
        co = figs["corridors"][c]
        print("%-12s %7.2f %7.2f %7.2f %8.2f  %s" % (
            c, co["stream1_sgd_m"], co["stream2_sgd_m"], co["stream3_sgd_m"], co["total_sgd_m"], co["designation"]
        ))
