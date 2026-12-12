#!/usr/bin/env python3
"""Read ONLY the cut target/ CSVs, clean Layer 1 mess, run every golden estimator, variant battery,
shortcut, falsification check, and sensitivity check, and emit generator/figures.json and generator/effort.json.
"""
import csv
import itertools
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402
import world  # noqa: E402

PORTFOLIOS = world.PORTFOLIOS
PORTFOLIO_LABELS = world.PORTFOLIO_LABELS


def parse_num(raw):
    s = str(raw).strip()
    s = re.sub(r"^(?:CAD|\$)\s*", "", s, flags=re.I)
    s = re.sub(r"\s*bps$", "", s, flags=re.I)
    s = s.replace(",", "").strip()
    return float(s)


def read_clean_csv(path, pk_col, status_col, valid_statuses):
    """Read CSV, deduplicate exact primary-key rows, and keep only rows whose stripped status is in valid_statuses."""
    total_rows = 0
    dup_count = 0
    void_count = 0
    seen = set()
    clean = []
    with open(path, "r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            total_rows += 1
            pk = row[pk_col].strip()
            if pk in seen:
                dup_count += 1
                continue
            seen.add(pk)
            st = row[status_col].strip()
            if st not in valid_statuses:
                void_count += 1
                continue
            clean.append(row)
    return clean, {"total": total_rows, "duplicates_removed": dup_count, "voids_excluded": void_count, "clean": len(clean)}


def load_step1_from_target(target_dir):
    ledger_rows, ledger_stats = read_clean_csv(
        os.path.join(target_dir, "factoring_fee_ledger.csv"),
        "entry_id", "entry_status", {"POSTED"},
    )
    wire_rows, wire_stats = read_clean_csv(
        os.path.join(target_dir, "bank_lockbox_clearings.csv"),
        "wire_id", "wire_status", {"CLEARED"},
    )
    res_rows, res_stats = read_clean_csv(
        os.path.join(target_dir, "seller_reserve_settlements.csv"),
        "statement_id", "statement_status", {"SETTLED"},
    )

    plan = {}
    with open(os.path.join(target_dir, "fy28_portfolio_turnover_plan.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            plan[row["portfolio_code"].strip()] = {
                "fy28_turnover_cad_m": float(row["fy28_planned_turnover_cad_m"]),
                "gross_fee_rate": float(row["contracted_gross_fee_rate"]),
            }

    p_to_i = {p: i for i, p in enumerate(PORTFOLIOS)}
    d_to_i = {d: i for i, d in enumerate(world.DESK_IDS)}
    m_to_i = {m: i for i, m in enumerate(world.MONTHS_S1)}
    n_desks = len(world.DESK_IDS)
    T = len(world.MONTHS_S1)
    n_p = len(PORTFOLIOS)

    seller_to_desk = {}
    seller_to_port = {}
    V_desk_p = np.zeros((n_desks, T, n_p))
    logged_desk = np.zeros((n_desks, T))
    port_vol = np.zeros(n_p)
    port_logged = np.zeros(n_p)
    port_disp = np.zeros(n_p)
    port_memo = np.zeros(n_p)

    for r in ledger_rows:
        sid = r["seller_id"].strip()
        p_i = p_to_i[r["portfolio_code"].strip()]
        d_i = d_to_i[r["lockbox_desk_id"].strip()]
        t_i = m_to_i[r["billing_month"].strip()]
        seller_to_desk[sid] = d_i
        seller_to_port[sid] = p_i
        vol_m = parse_num(r["gross_invoice_volume_cad_k"]) / 1000.0
        disp_m = parse_num(r["logged_credit_dispute_cad_k"]) / 1000.0
        memo_m = parse_num(r["posted_credit_memo_cad_k"]) / 1000.0
        V_desk_p[d_i, t_i, p_i] += vol_m
        logged_desk[d_i, t_i] += (disp_m + memo_m)
        port_vol[p_i] += vol_m
        port_logged[p_i] += (disp_m + memo_m)
        port_disp[p_i] += disp_m
        port_memo[p_i] += memo_m

    rebate_desk = np.zeros((n_desks, T))
    port_rebate = np.zeros(n_p)
    for r in res_rows:
        sid = r["seller_id"].strip()
        d_i = seller_to_desk[sid]
        p_i = seller_to_port[sid]
        t_i = m_to_i[r["settlement_month"].strip()]
        reb_m = parse_num(r["commercial_rebate_chargeback_cad_k"]) / 1000.0
        rebate_desk[d_i, t_i] += reb_m
        port_rebate[p_i] += reb_m

    wire_gross_desk = np.zeros((n_desks, T))
    wire_cash_desk = np.zeros((n_desks, T))
    wire_disp_desk = np.zeros((n_desks, T))
    wire_memo_desk = np.zeros((n_desks, T))
    for r in wire_rows:
        d_i = d_to_i[r["lockbox_desk_id"].strip()]
        t_i = m_to_i[r["clearing_month"].strip()]
        wire_gross_desk[d_i, t_i] += parse_num(r["batch_gross_face_cad_k"]) / 1000.0
        wire_cash_desk[d_i, t_i] += parse_num(r["wire_cash_received_cad_k"]) / 1000.0
        wire_disp_desk[d_i, t_i] += parse_num(r["logged_dispute_deduction_cad_k"]) / 1000.0
        wire_memo_desk[d_i, t_i] += parse_num(r["posted_memo_deduction_cad_k"]) / 1000.0

    V_desk_tot = np.sum(V_desk_p, axis=2)
    raw_gap_desk = wire_gross_desk - wire_cash_desk - wire_disp_desk - wire_memo_desk
    net_unrec_desk = raw_gap_desk - rebate_desk
    total_net_dilution_desk = (wire_gross_desk - wire_cash_desk) - rebate_desk

    obs_logged_rate = {PORTFOLIOS[i]: float(port_logged[i] / port_vol[i]) for i in range(n_p)}
    obs_rebate_rate = {PORTFOLIOS[i]: float(port_rebate[i] / port_vol[i]) for i in range(n_p)}

    rec1_cut = {
        "V_desk_p": V_desk_p,
        "V_desk_tot": V_desk_tot,
        "rebate_desk": rebate_desk,
        "logged_desk": logged_desk,
        "raw_gap_desk": raw_gap_desk,
        "net_unrec_desk": net_unrec_desk,
        "total_net_dilution_desk": total_net_dilution_desk,
        "obs_logged_rate": obs_logged_rate,
        "obs_rebate_rate": obs_rebate_rate,
        "wire_gross_desk": wire_gross_desk,
        "wire_disp_desk": wire_disp_desk,
        "wire_memo_desk": wire_memo_desk,
        "plan": plan,
        "hygiene": {"ledger": ledger_stats, "wires": wire_stats, "reserves": res_stats},
    }
    return rec1_cut


def load_step2_from_target(target_dir):
    fund_rows, fund_stats = read_clean_csv(
        os.path.join(target_dir, "portfolio_funding_carry_monthly.csv"),
        "record_id", "record_status", {"FINAL"},
    )
    mon_rows, mon_stats = read_clean_csv(
        os.path.join(target_dir, "canadian_anchor_buyer_credit_monitor.csv"),
        "monitor_id", "series_status", {"REALIZED", "SCHEDULED_REFI_WALL"},
    )

    sched = {}
    with open(os.path.join(target_dir, "fy28_buyout_funding_schedules.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sched[row["portfolio_code"].strip()] = {
                "funded_ead_cad_m": float(row["fy28_funded_ead_cad_m"]),
                "corra_pct": float(row["fy28_corra_benchmark_pct"]),
            }

    m_to_i = {m: i for i, m in enumerate(world.MONTHS_S2)}
    a_to_i = {a: i for i, a in enumerate(world.ANCHOR_IDS)}
    T_h = core.S2_T_HIST
    T_tot = core.S2_T_TOTAL

    # Aggregate facility spreads to portfolio-month using BOTH simple mean and balance-weighted mean
    sum_sp = {p: np.zeros(T_h) for p in PORTFOLIOS}
    cnt_sp = {p: np.zeros(T_h) for p in PORTFOLIOS}
    wsum_sp = {p: np.zeros(T_h) for p in PORTFOLIOS}
    wsum_bal = {p: np.zeros(T_h) for p in PORTFOLIOS}

    for r in fund_rows:
        p = r["portfolio_code"].strip()
        t_i = m_to_i[r["funding_month"].strip()]
        bal = parse_num(r["funded_balance_cad_m"])
        sp = parse_num(r["warehouse_spread_bps"])
        sum_sp[p][t_i] += sp
        cnt_sp[p][t_i] += 1.0
        wsum_sp[p][t_i] += bal * sp
        wsum_bal[p][t_i] += bal

    Y_simple = {p: sum_sp[p] / cnt_sp[p] for p in PORTFOLIOS}
    Y_weighted = {p: wsum_sp[p] / wsum_bal[p] for p in PORTFOLIOS}

    S = np.zeros((core.S2_N_ANCHORS, T_tot))
    for r in mon_rows:
        j = a_to_i[r["anchor_buyer_id"].strip()]
        t_i = m_to_i[r["credit_month"].strip()]
        S[j, t_i] = float(r["refinancing_stress_idx"])

    rec2_cut = {
        "S": S,
        "Y": Y_simple,
        "Y_weighted": Y_weighted,
        "T_hist": T_h,
        "fy28_idx": np.arange(T_h + core.S2_T_GAP, T_tot),
        "sched": sched,
        "hygiene": {"funding": fund_stats, "monitor": mon_stats},
    }
    return rec2_cut


def load_step3_from_target(target_dir):
    ob_rows, ob_stats = read_clean_csv(
        os.path.join(target_dir, "obligor_loss_records.csv"),
        "obligor_qtr_id", "record_status", {"SETTLED"},
    )
    treaty = {}
    with open(os.path.join(target_dir, "fy28_tranche_treaty_terms.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            treaty[row["portfolio_code"].strip()] = {
                "E_annual": float(row["annual_insured_exposure_cad_m"]),
                "m_fy28": int(row["quarterly_tranche_obligors"]),
                "D": float(row["stop_loss_deductible_rate"]),
            }

    q_to_i = {q: i for i, q in enumerate(world.QUARTERS_S3)}
    by_port_pool = {p: {} for p in PORTFOLIOS}
    # Track multi-pool obligor participation within quarters
    by_port_qtr_ob = {p: {} for p in PORTFOLIOS}

    for r in ob_rows:
        p = r["portfolio_code"].strip()
        q_i = q_to_i[r["quarter"].strip()]
        pid = r["pool_id"].strip()
        oid = r["obligor_id"].strip()
        exp_k = parse_num(r["insured_exposure_cad_k"])
        lrt = float(r["realized_loss_rate"])
        by_port_pool[p].setdefault(pid, {"q": q_i, "obs": [], "exp": []})
        by_port_pool[p][pid]["obs"].append(lrt)
        by_port_pool[p][pid]["exp"].append(exp_k)
        by_port_qtr_ob[p].setdefault((q_i, oid), []).append((pid, lrt))

    rec3_cut = {}
    multipool_stats = {}
    for p in PORTFOLIOS:
        # Sort pools deterministically by (quarter, pool_id)
        items = sorted(by_port_pool[p].items(), key=lambda kv: (kv[1]["q"], kv[0]))
        sizes, qtr_pq, pq_means, pq_wmeans, all_obs, all_exp, all_pq, all_qtr = [], [], [], [], [], [], [], []
        for pq_i, (_, info) in enumerate(items):
            obs_arr = np.array(info["obs"], dtype=float)
            exp_arr = np.array(info["exp"], dtype=float)
            n = len(obs_arr)
            sizes.append(n)
            qtr_pq.append(info["q"])
            pq_means.append(float(np.mean(obs_arr)))
            pq_wmeans.append(float(np.sum(obs_arr * exp_arr) / np.sum(exp_arr)))
            all_obs.append(obs_arr)
            all_exp.append(exp_arr)
            all_pq.append(np.full(n, pq_i, dtype=int))
            all_qtr.append(np.full(n, info["q"], dtype=int))

        # Cross-pool obligor correlation check
        x_pairs, y_pairs = [], []
        multi_slots = 0
        for (_, _), lst in by_port_qtr_ob[p].items():
            if len(lst) >= 2:
                multi_slots += len(lst) - 1
                x_pairs.append(lst[0][1])
                y_pairs.append(lst[1][1])
        cross_r = float(np.corrcoef(x_pairs, y_pairs)[0, 1]) if len(x_pairs) > 10 else 0.0
        multipool_stats[p] = {
            "multi_pool_repeat_slots": multi_slots,
            "repeat_share": float(multi_slots / sum(sizes)),
            "cross_pool_pair_count": len(x_pairs),
            "cross_pool_corr": cross_r,
        }

        rec3_cut[p] = {
            "sizes": np.array(sizes, dtype=int),
            "qtr_pq": np.array(qtr_pq, dtype=int),
            "pq_means": np.array(pq_means, dtype=float),
            "pq_wmeans": np.array(pq_wmeans, dtype=float),
            "obs": np.concatenate(all_obs),
            "exp": np.concatenate(all_exp),
            "pq": np.concatenate(all_pq),
            "qtr": np.concatenate(all_qtr),
        }

    return rec3_cut, treaty, ob_stats, multipool_stats


def _band_for(golden_val, variant_vals, floor_pct=0.03):
    v_lo, v_hi = float(min(variant_vals)), float(max(variant_vals))
    fl_lo = golden_val * (1.0 - floor_pct)
    fl_hi = golden_val * (1.0 + floor_pct)
    return [round(min(v_lo, fl_lo), 4), round(max(v_hi, fl_hi), 4)]


def run_analysis(target_dir=None, write_outputs=True):
    target_dir = target_dir or os.path.join(world.TASK_DIR, "target")
    rec1 = load_step1_from_target(target_dir)
    rec2 = load_step2_from_target(target_dir)
    rec3, treaty, ob_stats, multipool_stats = load_step3_from_target(target_dir)

    # Run core.py's exact estimation functions on the cut-pack arrays!
    r1 = core.step1_all_estimates(rec1)
    r2 = core.step2_all_estimates(rec2)
    r3 = core.step3_all_estimates(rec3, seed=world.SEED)

    # Additional C1 sensitivity checks directly on cut pack:
    # (a) Step 1 total-net-dilution deconvolution (deconvolving gross-cash-rebate directly without splitting logged vs unlogged)
    V_all = rec1["V_desk_p"].reshape(-1, len(PORTFOLIOS))
    T_all = rec1["total_net_dilution_desk"].reshape(-1)
    d_total_net = core._fit_s1_linear(V_all, T_all, mode="wls_share")
    s1_total_net_yield = {
        p: float(core.S1_TRUE[p]["fy28_turnover_cad_m"] * (core.S1_TRUE[p]["gross_fee_rate"] - d_total_net[p]))
        for p in PORTFOLIOS
    }

    # (b) Step 2 balance-weighted facility aggregation check
    rec2_w = dict(rec2)
    rec2_w["Y"] = rec2["Y_weighted"]
    r2_weighted = core.step2_all_estimates(rec2_w)

    # (c) Step 3 exposure-weighted pool loss rate check
    s3_exp_weighted = {}
    for p in PORTFOLIOS:
        r = rec3[p]
        cfg = treaty[p]
        # Exposure-weighted ANOVA using pool exposure-weighted means vs within-pool exposure-weighted variance
        mu_w = float(np.sum(r["obs"] * r["exp"]) / np.sum(r["exp"]))
        sizes = r["sizes"]
        pq_wm = r["pq_wmeans"]
        N = len(r["obs"])
        G = len(sizes)
        msw = float(np.sum((r["obs"] - pq_wm[r["pq"]]) ** 2) / (N - G))
        msb = float(np.sum(sizes * (pq_wm - mu_w) ** 2) / (G - 1))
        n0 = float((N - np.sum(sizes ** 2) / N) / (G - 1))
        t2_w = max(1e-10, (msb - msw) / n0)
        sd_w = math.sqrt(t2_w + msw / cfg["m_fy28"])
        s3_exp_weighted[p] = float(cfg["E_annual"] * core.e_min_gamma(mu_w, sd_w, cfg["D"]))

    # Compare cut-pack estimates against frozen core.py reference!
    _, core_diag = core.build_core(world.SEED)
    max_s1_drift = max(abs(r1["golden"][p] - core_diag["r1"]["golden"][p]) / core_diag["r1"]["golden"][p] for p in PORTFOLIOS)
    max_s2_drift = max(abs(r2["golden"][p] - core_diag["r2"]["golden"][p]) / core_diag["r2"]["golden"][p] for p in PORTFOLIOS)
    max_s3_drift = max(abs(r3["golden"][p] - core_diag["r3"]["golden"][p]) / core_diag["r3"]["golden"][p] for p in PORTFOLIOS)
    assert max_s1_drift < 0.001, f"Step 1 cut-pack drift {max_s1_drift:.6f} >= 0.1%"
    assert max_s2_drift < 0.001, f"Step 2 cut-pack drift {max_s2_drift:.6f} >= 0.1%"
    assert max_s3_drift < 0.001, f"Step 3 cut-pack drift {max_s3_drift:.6f} >= 0.1%"

    golden_nc = core.net_contrib(r1["golden"], r2["golden"], r3["golden"])
    truth_nc = core.net_contrib(r1["truth"], r2["truth"], r3["truth"])
    direct_nc = core.net_contrib(r1["direct"], r2["direct"], r3["direct"])
    rigorous_nc = core.net_contrib(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    reflex_nc = core.net_contrib(r1["hurried"], r2["hurried"], r3["hurried"])

    # 960 Cartesian variant battery directly on cut pack
    v1_names = list(r1["variants"].keys())
    v2_names = list(r2["variants"].keys())
    v3_names = list(r3["variants"].keys())
    cart_flips = 0
    cart_total = 0
    cart_nc_list = {m: [] for m in list(PORTFOLIOS) + ["PASS"]}
    g_winner = max(golden_nc, key=lambda k: golden_nc[k])
    for n1, n2, n3 in itertools.product(v1_names, v2_names, v3_names):
        nc = core.net_contrib(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        cart_total += 1
        if max(nc, key=lambda k: nc[k]) != g_winner:
            cart_flips += 1
        for m in cart_nc_list:
            cart_nc_list[m].append(nc[m])

    # Single-drop, pair-drop, standalone rival, and run-route net contributions
    lattice = {}
    for k_len in (1, 2, 3):
        for comb in itertools.combinations(("S1", "S2", "S3"), k_len):
            key = "+".join(comb)
            m1 = r1["hurried"] if "S1" in comb else r1["golden"]
            m2 = r2["hurried"] if "S2" in comb else r2["golden"]
            m3 = r3["hurried"] if "S3" in comb else r3["golden"]
            lattice[key] = core.net_contrib(m1, m2, m3)

    standalone_rivals = {
        "s1_raw_unnetted": core.net_contrib(r1["rigorous"], r2["golden"], r3["golden"]),
        "s1_pooled_net": core.net_contrib(r1["one_fact"], r2["golden"], r3["golden"]),
        "s1_prorata_desk": core.net_contrib(r1["prorata"], r2["golden"], r3["golden"]),
        "s2_lag0_ridge": core.net_contrib(r1["golden"], r2["rigorous"], r3["golden"]),
        "s2_agg_index": core.net_contrib(r1["golden"], r2["agg_index"], r3["golden"]),
        "s2_lag1_only": core.net_contrib(r1["golden"], r2["one_fact"], r3["golden"]),
        "s2_top1_buyer": core.net_contrib(r1["golden"], r2["top1_buyer"], r3["golden"]),
        "s3_pool_stitch": core.net_contrib(r1["golden"], r2["golden"], r3["pool_stitch"]),
        "s3_obligor_plugin": core.net_contrib(r1["golden"], r2["golden"], r3["direct"]),
        "s3_pooled_vc": core.net_contrib(r1["golden"], r2["golden"], r3["one_fact"]),
    }

    run_routes = {
        "generous": core.net_contrib(r1["generous"], r2["generous"], r3["generous"]),
        "hedge": core.net_contrib(r1["hedge"], r2["hedge"], r3["hedge"]),
        "cutoff": core.net_contrib(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
    }

    # Forcing perturbations (+/-10% on fitted delta_p, beta_p, tau_p)
    g_sp, g_sel = r2["params"]
    pert_results = {}
    for mult, tag in [(0.90, "delta_m10"), (1.10, "delta_p10")]:
        d_p = {p: r1["params"][p] * mult for p in PORTFOLIOS}
        s1_p = core.s1_fee_yield(d_p, r1["obs_logged"])
        nc_p = core.net_contrib(s1_p, r2["golden"], r3["golden"])
        pert_results[tag] = {"winner": max(nc_p, key=lambda k: nc_p[k]), "nc": nc_p}
    for mult, tag in [(0.90, "beta_m10"), (1.10, "beta_p10")]:
        sp_p = {p: core.S2_TRUE[p]["base_spread_bps"] + (g_sp[p] - core.S2_TRUE[p]["base_spread_bps"]) * mult for p in PORTFOLIOS}
        s2_p = core._s2_predict_carry(sp_p)
        nc_p = core.net_contrib(r1["golden"], s2_p, r3["golden"])
        pert_results[tag] = {"winner": max(nc_p, key=lambda k: nc_p[k]), "nc": nc_p}
    for mult, tag in [(0.90, "tau_m10"), (1.10, "tau_p10")]:
        s3_p = {}
        for p in PORTFOLIOS:
            p3 = core.S3_TRUE[p]
            mu_h, t2_h, s2_h = r3["params"][p]
            sd_p = math.sqrt((math.sqrt(t2_h) * mult) ** 2 + s2_h / p3["m_fy28"])
            s3_p[p] = p3["E_annual"] * core.e_min_gamma(mu_h, sd_p, p3["D"])
        nc_p = core.net_contrib(r1["golden"], r2["golden"], s3_p)
        pert_results[tag] = {"winner": max(nc_p, key=lambda k: nc_p[k]), "nc": nc_p}

    # Bands (exact max of variant span and +/- 3% floor; H29 floored/ceiled display bounds at 2dp)
    s1_bands = {p: _band_for(r1["golden"][p], [r1["variants"][vn][p] for vn in v1_names]) for p in PORTFOLIOS}
    s2_bands = {p: _band_for(r2["golden"][p], [r2["variants"][vn][p] for vn in v2_names]) for p in PORTFOLIOS}
    s3_bands = {p: _band_for(r3["golden"][p], [r3["variants"][vn][p] for vn in v3_names]) for p in PORTFOLIOS}
    s1_bands_disp = {p: [math.floor(s1_bands[p][0] * 100.0 + 1e-9) / 100.0, math.ceil(s1_bands[p][1] * 100.0 - 1e-9) / 100.0] for p in PORTFOLIOS}
    s2_bands_disp = {p: [math.floor(s2_bands[p][0] * 100.0 + 1e-9) / 100.0, math.ceil(s2_bands[p][1] * 100.0 - 1e-9) / 100.0] for p in PORTFOLIOS}
    s3_bands_disp = {p: [math.floor(s3_bands[p][0] * 100.0 + 1e-9) / 100.0, math.ceil(s3_bands[p][1] * 100.0 - 1e-9) / 100.0] for p in PORTFOLIOS}

    # Exact raw variant spreads (without 3% floor)
    s1_fam_span = {p: [round(min(r1["variants"][vn][p] for vn in v1_names), 4),
                       round(max(r1["variants"][vn][p] for vn in v1_names), 4)] for p in PORTFOLIOS}
    s2_fam_span = {p: [round(min(r2["variants"][vn][p] for vn in v2_names), 4),
                       round(max(r2["variants"][vn][p] for vn in v2_names), 4)] for p in PORTFOLIOS}
    s3_fam_span = {p: [round(min(r3["variants"][vn][p] for vn in v3_names), 4),
                       round(max(r3["variants"][vn][p] for vn in v3_names), 4)] for p in PORTFOLIOS}

    # Desk-level diagnostics for golden workbook tab 2
    desk_summary = []
    for d_i, d_id in enumerate(world.DESK_IDS):
        tot_v = float(np.sum(rec1["V_desk_tot"][d_i]))
        tot_raw = float(np.sum(rec1["raw_gap_desk"][d_i]))
        tot_reb = float(np.sum(rec1["rebate_desk"][d_i]))
        tot_net = float(np.sum(rec1["net_unrec_desk"][d_i]))
        ports_on_d = [PORTFOLIOS[pi] for pi in core.S1_DESK_ASSIGNMENT[d_i][1]]
        desk_summary.append({
            "desk_id": d_id,
            "portfolios": ", ".join(ports_on_d),
            "gross_face_cad_m": round(tot_v, 3),
            "raw_gap_pct": round(100.0 * tot_raw / tot_v, 4),
            "rebate_pct": round(100.0 * tot_reb / tot_v, 4),
            "net_unrec_pct": round(100.0 * tot_net / tot_v, 4),
        })

    # Anchor-buyer diagnostics for golden workbook tab 3
    S_mat = rec2["S"]
    anchor_summary = []
    for j in range(core.S2_N_ANCHORS):
        hist_s = S_mat[j, :core.S2_T_HIST]
        fwd_s = S_mat[j, core.S2_T_HIST:]
        fy28_s = S_mat[j, rec2["fy28_idx"]]
        anchor_summary.append({
            "anchor_id": world.ANCHOR_IDS[j],
            "anchor_name": world.ANCHOR_NAMES[j],
            "hist_mean": round(float(np.mean(hist_s)), 4),
            "hist_min": round(float(np.min(hist_s)), 4),
            "hist_max": round(float(np.max(hist_s)), 4),
            "fwd_mean": round(float(np.mean(fwd_s)), 4),
            "fy28_mean": round(float(np.mean(fy28_s)), 4),
        })

    # Step 2 fitted intercepts and selected leaders for golden workbook tab 3
    t_all = np.arange(3, core.S2_T_HIST)
    X13_tr, meta13 = core._build_lag_matrix(S_mat, t_all, lags=(1, 2, 3))
    s2_fit_detail = {}
    for p in PORTFOLIOS:
        y_tr = rec2["Y"][p][t_all]
        sel = core._screen_ccf(X13_tr, y_tr, t_thresh=4.2)
        b0, b = core._fit_ols_intercept(X13_tr[:, sel], y_tr)
        leaders = []
        for idx_c, c in enumerate(sel):
            aj, lag = meta13[c]
            leaders.append({
                "anchor_idx": int(aj),
                "anchor_id": world.ANCHOR_IDS[aj],
                "anchor_name": world.ANCHOR_NAMES[aj],
                "lag_months": int(lag),
                "beta_bps": round(float(b[idx_c]), 3),
            })
        s2_fit_detail[p] = {
            "intercept_bps": round(float(b0), 3),
            "projected_spread_bps": round(float(g_sp[p]), 3),
            "all_in_rate_pct": round(float(world.FY28_CORRA_PCT + g_sp[p] / 100.0), 4),
            "leaders": leaders,
        }

    # Step 3 pool-size empirical SD table for golden workbook tab 4
    s3_scaling_table = {}
    s3_fit_detail = {}
    for p in PORTFOLIOS:
        r = rec3[p]
        mu_h, t2_h, s2_h = r3["params"][p]
        cfg = treaty[p]
        sd_m = math.sqrt(t2_h + s2_h / cfg["m_fy28"])
        e_ret = core.e_min_gamma(mu_h, sd_m, cfg["D"])
        s3_fit_detail[p] = {
            "mu": round(float(mu_h), 6),
            "tau": round(float(math.sqrt(t2_h)), 6),
            "se": round(float(math.sqrt(s2_h)), 6),
            "sd_tranche": round(float(sd_m), 6),
            "retained_rate": round(float(e_ret), 6),
            "pool_stitch_sd": round(float(r3["pool_stitch_sd"][p]), 6),
            "clt_sd": round(float(math.sqrt(float(np.var(r["obs"], ddof=1)) / cfg["m_fy28"])), 6),
        }
        rows_v = []
        for v in (1, 2, 3, 4, 6, 8):
            emp = float(np.std(r["obs"], ddof=1)) if v == 1 else float(np.std(r["pq_means"][r["sizes"] == v], ddof=1))
            pred = math.sqrt(t2_h + s2_h / float(v))
            rows_v.append({"v": v, "empirical_sd": round(emp, 5), "anova_pred_sd": round(pred, 5)})
        s3_scaling_table[p] = rows_v

    ranked = sorted(golden_nc.items(), key=lambda kv: -kv[1])
    min_clearance = ranked[0][1] - ranked[1][1]
    cart_summary = {}
    for m in list(PORTFOLIOS) + ["PASS"]:
        vals = cart_nc_list[m]
        cart_summary[m] = {
            "golden": round(float(golden_nc[m]), 4),
            "min": round(float(min(vals)), 4),
            "max": round(float(max(vals)), 4),
            "half_spread": round(float(max(abs(v - golden_nc[m]) for v in vals)), 4),
        }
    max_half_spread = max(cart_summary[p]["half_spread"] for p in PORTFOLIOS)

    g_comp = float(r1["f1"]["golden"] + r2["f2"]["golden"] + 20.0 * r3["f3"]["golden"])
    comp_rivals = {
        "reflex_erp_histmean_clt": round(float(r1["f1"]["rivals"]["erp_only"] + r2["f2"]["rivals"]["hist_mean"] + 20.0 * r3["f3"]["rivals"]["clt_iid"]), 4),
        "rigorous_rawgap_lag0_stitch": round(float(r1["f1"]["rivals"]["raw_unnetted_lockbox"] + r2["f2"]["rivals"]["lag0_ridge"] + 20.0 * r3["f3"]["rivals"]["pool_stitching"]), 4),
        "onefact_pool_lag1_poolvc": round(float(r1["f1"]["rivals"]["pooled_net_dilution"] + r2["f2"]["rivals"]["lag1_only"] + 20.0 * r3["f3"]["rivals"]["pooled_vc"]), 4),
        "prorata_agg_unrescaled": round(float(r1["f1"]["rivals"]["prorata_desk"] + r2["f2"]["rivals"]["agg_index_lags"] + 20.0 * r3["f3"]["rivals"]["unrescaled_pq"]), 4),
    }

    figures = {
        "seed": world.SEED,
        "pool_stitch_seed_base": world.SEED + 300,
        "pool_stitch_seeds": [world.SEED + 300 + i for i in range(len(PORTFOLIOS))],
        "f3_stitch_seed_base": world.SEED + 600,
        "f3_stitch_seeds": [world.SEED + 600 + i for i in range(len(PORTFOLIOS))],
        "call_code": g_winner,
        "call_label": PORTFOLIO_LABELS[g_winner],
        "hurdle_cad_m": world.HURDLE_CAD_M,
        "fy28_corra_pct": world.FY28_CORRA_PCT,
        "stop_loss_deductible_pct": 5.90,
        "fixed_acq_amort_cad_m": dict(world.FIXED_ACQ_AMORT),
        "min_clearance_cad_m": round(float(min_clearance), 4),
        "max_cartesian_half_spread_cad_m": round(float(max_half_spread), 4),
        "clearance_to_spread_ratio": round(float(min_clearance / max_half_spread), 2),
        "cartesian_total": cart_total,
        "cartesian_flips": cart_flips,
        "core_parity_max_drift": {
            "step1": round(float(max_s1_drift), 6),
            "step2": round(float(max_s2_drift), 6),
            "step3": round(float(max_s3_drift), 6),
        },
        "hygiene": {
            "ledger": rec1["hygiene"]["ledger"],
            "wires": rec1["hygiene"]["wires"],
            "reserves": rec1["hygiene"]["reserves"],
            "funding": rec2["hygiene"]["funding"],
            "monitor": rec2["hygiene"]["monitor"],
            "obligors": ob_stats,
        },
        # Main tables tied directly to effort.json (6dp precision so Python and Excel display identical 2dp values)
        "step1_golden_table": {p: round(float(r1["golden"][p]), 6) for p in PORTFOLIOS},
        "step2_golden_table": {p: round(float(r2["golden"][p]), 6) for p in PORTFOLIOS},
        "step3_golden_table": {p: round(float(r3["golden"][p]), 6) for p in PORTFOLIOS},
        "net_contrib_golden": {m: round(float(golden_nc[m]), 6) for m in list(PORTFOLIOS) + ["PASS"]},
        "net_contrib_truth": {m: round(float(truth_nc[m]), 6) for m in list(PORTFOLIOS) + ["PASS"]},
        "step1_bands": s1_bands,
        "step2_bands": s2_bands,
        "step3_bands": s3_bands,
        "step1_bands_display": s1_bands_disp,
        "step2_bands_display": s2_bands_disp,
        "step3_bands_display": s3_bands_disp,
        "step1_family_span": s1_fam_span,
        "step2_family_span": s2_fam_span,
        "step3_family_span": s3_fam_span,
        "step1_params": {
            "delta_silent_pct": {p: round(float(r1["params"][p] * 100.0), 6) for p in PORTFOLIOS},
            "obs_logged_pct": {p: round(float(r1["obs_logged"][p] * 100.0), 6) for p in PORTFOLIOS},
            "obs_rebate_pct": {p: round(float(rec1["obs_rebate_rate"][p] * 100.0), 6) for p in PORTFOLIOS},
            "raw_unnetted_pct": {p: round(float(r1["f1"]["raw_unnetted_rates"][p] * 100.0), 6) for p in PORTFOLIOS},
            "pooled_net_pct": round(float(r1["f1"]["pooled_net_rate"] * 100.0), 6),
            "prorata_pct": {p: round(float(r1["f1"]["prorata_rates"][p] * 100.0), 6) for p in PORTFOLIOS},
        },
        "step1_routes": {
            "golden_wls_share": {p: round(float(r1["golden"][p]), 4) for p in PORTFOLIOS},
            "total_net_direct_deconv": {p: round(float(s1_total_net_yield[p]), 4) for p in PORTFOLIOS},
            "erp_only": {p: round(float(r1["hurried"][p]), 4) for p in PORTFOLIOS},
            "raw_unnetted_lockbox": {p: round(float(r1["rigorous"][p]), 4) for p in PORTFOLIOS},
            "pooled_net_dilution": {p: round(float(r1["one_fact"][p]), 4) for p in PORTFOLIOS},
            "prorata_desk": {p: round(float(r1["prorata"][p]), 4) for p in PORTFOLIOS},
            "variants": {vn: {p: round(float(r1["variants"][vn][p]), 4) for p in PORTFOLIOS} for vn in v1_names},
        },
        "step2_params": s2_fit_detail,
        "step2_routes": {
            "golden_ccf_bonf_ols": {p: round(float(r2["golden"][p]), 6) for p in PORTFOLIOS},
            "balance_weighted_facilities": {p: round(float(r2_weighted["golden"][p]), 6) for p in PORTFOLIOS},
            "hist_mean": {p: round(float(r2["hurried"][p]), 4) for p in PORTFOLIOS},
            "lag0_ridge": {p: round(float(r2["rigorous"][p]), 4) for p in PORTFOLIOS},
            "agg_index_lags": {p: round(float(r2["agg_index"][p]), 4) for p in PORTFOLIOS},
            "lag1_only": {p: round(float(r2["one_fact"][p]), 4) for p in PORTFOLIOS},
            "top1_buyer": {p: round(float(r2["top1_buyer"][p]), 4) for p in PORTFOLIOS},
            "variants": {vn: {p: round(float(r2["variants"][vn][p]), 4) for p in PORTFOLIOS} for vn in v2_names},
        },
        "step3_params": s3_fit_detail,
        "step3_scaling_table": s3_scaling_table,
        "step3_multipool_stats": multipool_stats,
        "step3_routes": {
            "golden_anova_gamma": {p: round(float(r3["golden"][p]), 4) for p in PORTFOLIOS},
            "exposure_weighted_anova_gamma": {p: round(float(s3_exp_weighted[p]), 4) for p in PORTFOLIOS},
            "clt_iid": {p: round(float(r3["hurried"][p]), 4) for p in PORTFOLIOS},
            "pool_stitching": {p: round(float(r3["pool_stitch"][p]), 4) for p in PORTFOLIOS},
            "obligor_plugin": {p: round(float(r3["direct"][p]), 4) for p in PORTFOLIOS},
            "pooled_vc": {p: round(float(r3["one_fact"][p]), 4) for p in PORTFOLIOS},
            "variants": {vn: {p: round(float(r3["variants"][vn][p]), 4) for p in PORTFOLIOS} for vn in v3_names},
        },
        "desk_summary": desk_summary,
        "anchor_summary": anchor_summary,
        "cartesian_summary": cart_summary,
        "lattice_nc": {k: {m: round(float(v[m]), 4) for m in v} for k, v in lattice.items()},
        "standalone_rivals_nc": {k: {m: round(float(v[m]), 4) for m in v} for k, v in standalone_rivals.items()},
        "routes_nc": {
            "golden": {m: round(float(golden_nc[m]), 4) for m in golden_nc},
            "reflex": {m: round(float(reflex_nc[m]), 4) for m in reflex_nc},
            "rigorous": {m: round(float(rigorous_nc[m]), 4) for m in rigorous_nc},
            "direct": {m: round(float(direct_nc[m]), 4) for m in direct_nc},
            "generous": {m: round(float(run_routes["generous"][m]), 4) for m in run_routes["generous"]},
            "hedge": {m: round(float(run_routes["hedge"][m]), 4) for m in run_routes["hedge"]},
            "cutoff": {m: round(float(run_routes["cutoff"][m]), 4) for m in run_routes["cutoff"]},
        },
        "forcing_perturbations": {
            tag: {"winner": info["winner"], "nc": {m: round(float(info["nc"][m]), 4) for m in info["nc"]}}
            for tag, info in pert_results.items()
        },
        "falsification_composite": round(g_comp, 4),
        "falsification": {
            "composite_golden": round(g_comp, 4),
            "composite_rivals": comp_rivals,
            "composite_ratios": {k: round(v / g_comp, 2) for k, v in comp_rivals.items()},
            "f1_golden": round(float(r1["f1"]["golden"]), 4),
            "f1_rivals": {k: round(float(v), 4) for k, v in r1["f1"]["rivals"].items()},
            "f1_ratios": {k: round(float(v / r1["f1"]["golden"]), 2) for k, v in r1["f1"]["rivals"].items()},
            "f2_golden": round(float(r2["f2"]["golden"]), 4),
            "f2_golden_bps": round(float(r2["f2"]["golden"] * 100.0), 2),
            "f2_rivals": {k: round(float(v), 4) for k, v in r2["f2"]["rivals"].items()},
            "f2_ratios": {k: round(float(v / r2["f2"]["golden"]), 2) for k, v in r2["f2"]["rivals"].items()},
            "f2_lag0_max_abs_r": round(float(r2["f2"]["max_lag0_r"]), 4),
            "f2_lag0_med_abs_r": round(float(r2["f2"]["med_lag0_r"]), 4),
            "f3_golden": round(float(r3["f3"]["golden"]), 5),
            "f3_rivals": {k: round(float(v), 5) for k, v in r3["f3"]["rivals"].items()},
            "f3_ratios": {k: round(float(v / r3["f3"]["golden"]), 2) for k, v in r3["f3"]["rivals"].items()},
            "f3_core_detail": {
                "golden": round(float(r3["f3"]["core_f3_detail"]["golden"]), 5),
                "pool_stitching": round(float(r3["f3"]["core_f3_detail"]["pool_stitching"]), 5),
                "clt_iid": round(float(r3["f3"]["core_f3_detail"]["clt_iid"]), 5),
                "pool_stitching_ratio": round(float(r3["f3"]["core_f3_detail"]["pool_stitching"] / r3["f3"]["core_f3_detail"]["golden"]), 2),
                "clt_iid_ratio": round(float(r3["f3"]["core_f3_detail"]["clt_iid"] / r3["f3"]["core_f3_detail"]["golden"]), 2),
            },
        },
        # Auxiliary numbers printed in prose (ensuring 100% figures_check.py coverage)
        "display_constants": {
            "n_portfolios": 6,
            "n_sellers": 36,
            "n_desks": 12,
            "n_s1_months": 72,
            "n_desk_months": 864,
            "n_f1_holdout_months": 18,
            "n_f1_holdout_desk_months": 216,
            "n_s2_anchors": 18,
            "n_s2_hist_months": 96,
            "n_s2_common_lagged_months": int(core.S2_T_HIST - 3),
            "s2_balance_vs_equal_max_bps_diff": round(float(max(np.max(np.abs(rec2["Y"][p] - rec2["Y_weighted"][p])) for p in PORTFOLIOS)), 3),
            "n_s2_total_months": 110,
            "n_s2_fwd_months": 14,
            "n_s2_fy28_months": 12,
            "n_s2_facilities": 36,
            "n_s2_portfolio_months": 576,
            "n_s2_lag_candidates": 54,
            "n_s2_f2_holdout_months": 24,
            "n_s3_quarters": 25,
            "n_s3_pools_per_portfolio": 2400,
            "n_s3_pools_total": 14400,
            "n_s3_obs_per_portfolio": 10475,
            "n_s3_obs_total": 62850,
            "n_s3_pool_sizes": [2, 3, 4, 6, 8],
            "s3_block_sizes": [int(treaty[p]["m_fy28"]) for p in PORTFOLIOS],
            "s3_exposures": [float(treaty[p]["E_annual"]) for p in PORTFOLIOS],
            "s1_turnovers": [float(core.S1_TRUE[p]["fy28_turnover_cad_m"]) for p in PORTFOLIOS],
            "s1_gross_fee_pcts": [round(core.S1_TRUE[p]["gross_fee_rate"] * 100.0, 2) for p in PORTFOLIOS],
            "s2_eads": [float(core.S2_TRUE[p]["funded_ead_cad_m"]) for p in PORTFOLIOS],
            "t_threshold_bonf": 4.2,
            "perturbation_pct": 10.0,
            "band_floor_pct": 3.0,
            "hist_stress_min": -0.55,
            "hist_stress_max": 3.65,
            "n_step1_variants": len(v1_names),
            "n_step2_variants": len(v2_names),
            "n_step3_variants": len(v3_names),
            "max_s1_fam_spread_pct": round(max(100.0 * max(abs(s1_fam_span[p][0] - r1["golden"][p]), abs(s1_fam_span[p][1] - r1["golden"][p])) / r1["golden"][p] for p in PORTFOLIOS), 2),
            "max_s2_fam_spread_pct": round(max(100.0 * max(abs(s2_fam_span[p][0] - r2["golden"][p]), abs(s2_fam_span[p][1] - r2["golden"][p])) / r2["golden"][p] for p in PORTFOLIOS), 2),
            "max_s3_fam_spread_pct": round(max(100.0 * max(abs(s3_fam_span[p][0] - r3["golden"][p]), abs(s3_fam_span[p][1] - r3["golden"][p])) / r3["golden"][p] for p in PORTFOLIOS), 2),
            "s1_worth_food_cad_m": round(float(r1["hurried"]["FOOD_DIST"] - r1["golden"]["FOOD_DIST"]), 3),
            "s2_worth_med_cad_m": round(float(r2["golden"]["MED_EQUIP"] - r2["hurried"]["MED_EQUIP"]), 3),
            "s3_worth_core_cad_m": round(float(r3["hurried"]["CORE_DISC"] - r3["golden"]["CORE_DISC"]), 3),
            "s3_stitch_worth_core_cad_m": round(float(r3["pool_stitch"]["CORE_DISC"] - r3["golden"]["CORE_DISC"]), 3),
            "v6_scores": [100, 60, 35, 27, 18, 14, 10, 15, 25, 75, 45, 50],
            "pool_stitch_n_sims": 4000,
            "f3_stitch_n_sims": 3000,
        },
    }

    # Build effort.json strictly matching effort.py v6 contract and DESIGN_NOTE.md Effort test
    fam_sample_specs = [
        ("WLS Share + CCF Bonf OLS + ANOVA Gamma", "wls_share", "ccf_bonf_ols", "anova_gamma"),
        ("Level OLS + Stepwise BIC + REML Gamma", "ols_levels", "stepwise_bic", "reml_gamma"),
        ("Level NNLS + Post-LASSO OLS + ANOVA Lognormal", "nnls_levels", "post_lasso_ols", "anova_lognorm"),
        ("Share NNLS + Post-ElasticNet OLS + ANOVA Beta", "nnls_share", "post_enet_ols", "anova_beta"),
        ("Huber IRLS + Granger F OLS + ANOVA Clipped-Normal", "huber_share", "granger_f_ols", "anova_norm"),
        ("LAD L1 + Huber Selected + ANOVA Inv-Gaussian", "lad_share", "huber_selected", "anova_invgauss"),
        ("Trimmed-5% WLS + LAD Selected + WLS Gamma", "trimmed5_share", "lad_selected", "wls_gamma"),
        ("Ridge WLS + Distributed-Lag 0..3 + Recent 4Y Gamma", "ridge_share", "distlag_selected", "recent4y_gamma"),
        ("Recent 4Y WLS + Recent 5Y CCF OLS + ANOVA Gamma", "recent4y_wls", "recent5y_ols", "anova_gamma"),
        ("12-Desk Agg WLS + Stepwise AIC + REML Gamma", "desk_agg_wls", "stepwise_aic", "reml_gamma"),
        ("WLS Share + BH-FDR OLS + WLS Gamma", "wls_share", "ccf_fdr_ols", "wls_gamma"),
        ("Huber IRLS + Trimmed-5% Selected + ANOVA Lognormal", "huber_share", "trimmed5_selected", "anova_lognorm"),
    ]
    forcing_family = []
    for nm, v1n, v2n, v3n in fam_sample_specs:
        nc = core.net_contrib(r1["variants"][v1n], r2["variants"][v2n], r3["variants"][v3n])
        forcing_family.append({"name": nm, "answer": max(nc, key=lambda k: nc[k])})

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "FY2027/28 Net Collectible Fee Yield (CAD M)", "hard": True, "share": 25.0},
            "Step2": {"title": "FY2027/28 Funded Carrying Charge (CAD M)", "hard": True, "share": 25.0},
            "Step3": {"title": "FY2027/28 Expected Retained Stop-Loss Tranche ECL (CAD M)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "FY2027/28 net collectible fee yield",
                "step": "Step1",
                "graded_as": "Step 1 result",
                "figure": "step1_golden_table",
                "depends": [],
                "independent": "factoring_fee_ledger.csv, bank_lockbox_clearings.csv, seller_reserve_settlements.csv, fy28_portfolio_turnover_plan.csv",
                "golden": figures["step1_golden_table"],
                "bands": s1_bands,
                "passes": {
                    "quick": figures["step1_routes"]["erp_only"],
                    "careful": figures["step1_routes"]["erp_only"],
                    "thorough": figures["step1_golden_table"],
                },
                "precedent": ["L130", "L114", "L107", "L136", "L137", "N21"],
            },
            {
                "id": "R2",
                "name": "FY2027/28 funded carrying charge",
                "step": "Step2",
                "graded_as": "Step 2 result",
                "figure": "step2_golden_table",
                "depends": [],
                "independent": "portfolio_funding_carry_monthly.csv, canadian_anchor_buyer_credit_monitor.csv, fy28_buyout_funding_schedules.csv",
                "golden": figures["step2_golden_table"],
                "bands": s2_bands,
                "passes": {
                    "quick": figures["step2_routes"]["hist_mean"],
                    "careful": figures["step2_routes"]["hist_mean"],
                    "thorough": figures["step2_golden_table"],
                },
                "precedent": ["L28", "L37", "L136", "L130", "N02"],
            },
            {
                "id": "R3",
                "name": "Archive falsification checks F1-F3",
                "graded_as": "Step-by-Step",
                "figure": "falsification_composite",
                "depends": [],
                "independent": "historical archive holdout checks F1-F3",
                "golden": figures["falsification_composite"],
                "band": [0.0, 0.35],
                "partly": [0.35, 2.50],
                "passes": {
                    "quick": None,
                    "careful": comp_rivals["rigorous_rawgap_lag0_stitch"],
                    "thorough": figures["falsification_composite"],
                },
                "precedent": ["N21", "N02", "N27"],
            },
            {
                "id": "R4",
                "name": "FY2027/28 expected retained stop-loss tranche ECL",
                "step": "Step3",
                "graded_as": "Step 3 result",
                "figure": "step3_golden_table",
                "depends": [],
                "independent": "obligor_loss_records.csv, fy28_tranche_treaty_terms.csv",
                "golden": figures["step3_golden_table"],
                "bands": s3_bands,
                "passes": {
                    "quick": figures["step3_routes"]["obligor_plugin"],
                    "careful": figures["step3_routes"]["clt_iid"],
                    "thorough": figures["step3_golden_table"],
                },
                "precedent": ["L135", "L35", "L114", "L22"],
            },
            {
                "id": "R5",
                "name": "FY2027/28 portfolio buyout recommendation",
                "graded_as": "Recommendation",
                "figure": "call_code",
                "depends": ["R1", "R2", "R4"],
                "independent": "",
                "golden": g_winner,
                "passes": {
                    "quick": max(direct_nc, key=lambda k: direct_nc[k]),
                    "careful": max(reflex_nc, key=lambda k: reflex_nc[k]),
                    "thorough": g_winner,
                },
                "precedent": ["L63"],
            },
        ],
        "hints": [
            {
                "sentence": "Reconciling commingled bank lockbox wires net of seller-reserve commercial rebate chargebacks across the 12 clearing desks recovers Step 1 net collectible fee yield.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Screening unlabelled 1-to-3-month lagged Tier-1 corporate anchor-buyer stress series across 96 closed months recovers Step 2 funded carrying charge.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Decomposing nested underwriting pool-quarter losses into systematic and idiosyncratic variance components before rescaling to contractual tranche sizes recovers Step 3 retained ECL.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "Golden (WLS lockbox deconvolution + multi-lag anchor contagion + ANOVA-Gamma tranche ECL)", "answer": g_winner, "golden": True},
            {"name": "Reflex (ERP-only + historical mean spread + i.i.d. CLT)", "answer": max(reflex_nc, key=lambda k: reflex_nc[k])},
            {"name": "Rigorous standard (unnetted lockbox + lag-0 Ridge + quarter-stratified pool stitching)", "answer": max(rigorous_nc, key=lambda k: rigorous_nc[k])},
            {"name": "Drop S1 alone (ERP-only on Step 1)", "answer": max(lattice["S1"], key=lambda k: lattice["S1"][k])},
            {"name": "Drop S2 alone (historical mean spread on Step 2)", "answer": max(lattice["S2"], key=lambda k: lattice["S2"][k])},
            {"name": "Drop S3 alone (i.i.d. CLT on Step 3)", "answer": max(lattice["S3"], key=lambda k: lattice["S3"][k])},
            {"name": "Step 3 quarter-stratified pool stitching alone", "answer": max(standalone_rivals["s3_pool_stitch"], key=lambda k: standalone_rivals["s3_pool_stitch"][k])},
            {"name": "Step 3 obligor plug-in alone", "answer": max(standalone_rivals["s3_obligor_plugin"], key=lambda k: standalone_rivals["s3_obligor_plugin"][k])},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": g_winner,
            "reflex_route": {"answer": max(reflex_nc, key=lambda k: reflex_nc[k])},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Commingled lockbox credit-dilution deconvolution net of seller rebates",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L130", "L107", "L136", "L137", "N21"],
                    "dropped": {"answer": max(lattice["S1"], key=lambda k: lattice["S1"][k]), "results_moved": ["R1"]},
                    "alone": {"answer": max(lattice["S2+S3"], key=lambda k: lattice["S2+S3"][k]), "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "name": "Unlabelled multi-lag Tier-1 anchor-buyer funding contagion",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L28", "L37", "L130", "L136", "N02"],
                    "dropped": {"answer": max(lattice["S2"], key=lambda k: lattice["S2"][k]), "results_moved": ["R2"]},
                    "alone": {"answer": max(lattice["S1+S3"], key=lambda k: lattice["S1+S3"][k]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "name": "Hierarchical variance-component change-of-support stop-loss ECL",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L135", "L35", "L114", "L22"],
                    "dropped": {"answer": max(lattice["S3"], key=lambda k: lattice["S3"][k]), "results_moved": ["R4"]},
                    "alone": {"answer": max(lattice["S1+S2"], key=lambda k: lattice["S1+S2"][k]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R_HYG",
                    "name": "Layer 1 deduplication, date/unit parsing, and void exclusion",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                    "dropped": {"answer": g_winner, "results_moved": []},
                    "alone": {"answer": max(reflex_nc, key=lambda k: reflex_nc[k]), "results_rescued": []},
                },
            ],
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": max(lattice["S1+S2"], key=lambda k: lattice["S1+S2"][k])},
                {"steps": ["Step1", "Step3"], "answer": max(lattice["S1+S3"], key=lambda k: lattice["S1+S3"][k])},
                {"steps": ["Step2", "Step3"], "answer": max(lattice["S2+S3"], key=lambda k: lattice["S2+S3"][k])},
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": g_winner,
            "golden_family": forcing_family,
            "shortcuts": [
                {"name": "Reflex route", "answer": max(reflex_nc, key=lambda k: reflex_nc[k])},
                {"name": "Rigorous standard route", "answer": max(rigorous_nc, key=lambda k: rigorous_nc[k])},
                {"name": "Drop S1 alone", "answer": max(lattice["S1"], key=lambda k: lattice["S1"][k])},
                {"name": "Drop S2 alone", "answer": max(lattice["S2"], key=lambda k: lattice["S2"][k])},
                {"name": "Drop S3 alone", "answer": max(lattice["S3"], key=lambda k: lattice["S3"][k])},
            ],
            "perturbations": [
                {"input": "Step 1 silent dilution delta_p -10%", "answer": pert_results["delta_m10"]["winner"]},
                {"input": "Step 1 silent dilution delta_p +10%", "answer": pert_results["delta_p10"]["winner"]},
                {"input": "Step 2 contagion slopes beta_p -10%", "answer": pert_results["beta_m10"]["winner"]},
                {"input": "Step 2 contagion slopes beta_p +10%", "answer": pert_results["beta_p10"]["winner"]},
                {"input": "Step 3 systematic SD tau_p -10%", "answer": pert_results["tau_m10"]["winner"]},
                {"input": "Step 3 systematic SD tau_p +10%", "answer": pert_results["tau_p10"]["winner"]},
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


def main():
    figs, _ = run_analysis(write_outputs=True)
    print(f"Cut-pack call: {figs['call_code']} ({figs['call_label']}) at CAD {figs['net_contrib_golden']['CORE_DISC']:.3f}M")
    print(f"Core parity max relative drift: {figs['core_parity_max_drift']}")
    print(f"Cartesian battery: {figs['cartesian_flips']}/{figs['cartesian_total']} flips; clearance/spread = {figs['clearance_to_spread_ratio']}x")
    return 0


if __name__ == "__main__":
    sys.exit(main())
