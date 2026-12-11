#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 11): Read ONLY from task6/target/, clean all Layer-1
operational mess, run golden estimators, 12 variants per step + 1,728 Cartesian crosses, all
upgraded frontier traps (3-class vs binary conditional SLD-EM, 5-stage sequential-MAR vs Day-HMM
2s/3s & binary CSP-1 K=1..12, per-fleet competing risks vs complete-case deletion, Fine-Gray CIF,
and shared-baseline Cause-Specific Cox PH), rivals, shortcuts, and held-out 2026 native-unit
checks (F1, F2, F3), verify exact agreement with frozen core.py, and emit
task6/generator/figures.json and task6/generator/effort.json.
"""
import csv
import datetime as dt
import itertools
import json
import math
import os
import sys

import numpy as np
import openpyxl
from scipy import integrate, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import world as WD  # noqa: E402

FLEETS = WD.FLEETS
FLEET_NAMES = WD.FLEET_NAMES
F = WD.FILES
REG_IDX = {r: i for i, r in enumerate(WD.S1_REGIMES)}
STATE_IDX = {s: i for i, s in enumerate(WD.S1_STATES)}
CELL_IDX = {c["id"]: i for i, c in enumerate(core.S1_CELLS)}
MOD_IDX = {m: i for i, m in enumerate(WD.MODULE_CLASSES)}
EXIT_IDX = {e: i for i, e in enumerate(WD.EXIT_OUTCOMES)}

VARIANT_LABELS = {
    "v1_3c_sld_logit": "3-class conditional SLD-EM (linear logit)",
    "v2_3c_sld_quad": "3-class conditional SLD-EM (quadratic logit)",
    "v3_3c_sld_ridge": "3-class conditional SLD-EM (ridge logit)",
    "v4_3c_sld_recent": "recent 2025 to 2026 3-class SLD-EM",
    "v5_3c_bbse_soft": "prior-balanced soft 3-class BBSE",
    "v6_3c_bbse_hard": "prior-balanced hard-argmax 3-class BBSE",
    "v7_3c_bbse_bin": "9-bin simplex OLS 3-class BBSE",
    "v8_3c_bbse_gls": "9-bin simplex GLS 3-class BBSE",
    "v9_3c_rlls": "3-class RLLS importance weighting",
    "v10_3c_mvn_mle": "3D Multivariate-Gaussian Mixture MLE",
    "v11_3c_kde_mle": "2D LDA-projected KDE Mixture MLE",
    "v12_3c_moment_match": "3D simplex moment-matching",
    "v1_cell_hajek_ipw": "13-cell sequential-MAR Hajek IPW",
    "v2_cell_ht_ipw": "13-cell Horvitz-Thompson IPW",
    "v3_cell_poststrat": "direct sequential post-stratification",
    "v4_pooled_pi_ipw": "pooled-fleet propensity IPW",
    "v5_stage5_ipw": "5-stage sequential propensity IPW",
    "v6_logistic_ipw": "logistic propensity IPW",
    "v7_spline_ipw": "spline propensity IPW",
    "v8_tree_ipw": "decision-tree propensity IPW",
    "v9_rf_ipw": "bagged-tree random forest propensity IPW",
    "v10_aipw": "doubly-robust AIPW",
    "v11_mar_hmm_2s": "unit-sequence 2-state MAR-HMM",
    "v12_mar_hmm_3s": "unit-sequence 3-state MAR-HMM",
    "v1_exact_aalen_johansen": "exact 0.1-day Aalen-Johansen (closed tail)",
    "v2_daily_product_limit": "daily product-limit cause-specific",
    "v3_daily_exp_hazard": "daily exponential cause-specific hazard",
    "v4_pw_3day": "3-day piecewise-constant hazard",
    "v5_pw_5day": "5-day piecewise-constant hazard",
    "v6_pw_7day": "7-day piecewise-constant hazard",
    "v7_quantile_12bin_pw": "12-bin quantile piecewise-exponential",
    "v8_weibull_mle": "per-fleet Weibull cause-specific MLE",
    "v9_loglogistic_mle": "per-fleet Log-logistic cause-specific MLE",
    "v10_lognormal_mle": "per-fleet Log-normal cause-specific MLE",
    "v11_spline_poisson": "smooth log-time spline Poisson GLM",
    "v12_recent_aj": "recent 2025 to 2026 Aalen-Johansen",
}


def _r1(x):
    return round(float(x), 1)


def _r2(x):
    return round(float(x), 2)


def _r3(x):
    return round(float(x), 3)


def _r4(x):
    return round(float(x), 4)


def _floor2(x):
    return math.floor(float(x) * 100.0) / 100.0


def _ceil2(x):
    return math.ceil(float(x) * 100.0) / 100.0


def _tier_code(burden):
    b = float(burden)
    if b < core.TIER_LINES[0]:
        return 0
    if b < core.TIER_LINES[1]:
        return 1
    return 2


def _tier_name(burden):
    return core.TIER_NAMES[_tier_code(burden)]


def _alloc_m(burden):
    return float(core.TIER_ALLOC_M[_tier_code(burden)])


def _total_map(s1_m, s2_m, s3_m):
    return {
        g: core.COST_S1_PER_PCT * float(s1_m[g])
        + core.COST_S2_PER_1K * float(s2_m[g])
        + core.COST_S3_PER_PCT * float(s3_m[g])
        for g in FLEETS
    }


def _call_str(tot_map):
    tot_m = sum(_alloc_m(tot_map[g]) for g in FLEETS)
    parts = [f"{g}:{_tier_name(tot_map[g])}" for g in FLEETS]
    return f"EUR {tot_m:.1f}M | " + ", ".join(parts)


def _total_alloc_m(tot_map):
    return round(sum(_alloc_m(tot_map[g]) for g in FLEETS), 2)


def _roc_auc(y_true, y_score):
    y = np.asarray(y_true, dtype=int)
    s = np.asarray(y_score, dtype=float)
    pos = s[y == 1]
    neg = s[y == 0]
    ranks = stats.rankdata(np.concatenate([pos, neg]))
    r_pos = float(np.sum(ranks[: len(pos)]))
    return (r_pos - len(pos) * (len(pos) + 1) / 2.0) / (len(pos) * len(neg))


def _ece_10(y_true, p_hat):
    edges = np.linspace(0.0, 1.0, 11)
    ece = 0.0
    n = len(y_true)
    for i in range(10):
        m = (p_hat >= edges[i]) & (p_hat <= edges[i + 1] if i == 9 else p_hat < edges[i + 1])
        if np.any(m):
            ece += (np.sum(m) / n) * abs(float(np.mean(y_true[m])) - float(np.mean(p_hat[m])))
    return ece


def _pure_aj_and_tail(t_cont, exit_type):
    t_tenth = np.round(t_cont * 10.0).astype(int)
    n_bins = int(t_tenth.max())
    d_r = np.bincount(t_tenth[exit_type == 0], minlength=n_bins + 1)[1:].astype(float)
    d_l = np.bincount(t_tenth[exit_type == 1], minlength=n_bins + 1)[1:].astype(float)
    d_c = np.bincount(t_tenth[exit_type >= 2], minlength=n_bins + 1)[1:].astype(float)
    n_tot = len(t_cont)
    ex_bef = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_c)[:-1]]))
    at_risk = np.maximum(n_tot - ex_bef, 1.0)
    nz = np.where((d_r + d_l) > 0)[0]
    S, p_loss = 1.0, 0.0
    for j in nz:
        hr = d_r[j] / at_risk[j]
        hl = d_l[j] / at_risk[j]
        p_loss += S * hl
        S *= max(1.0 - hr - hl, 0.0)
    return 100.0 * p_loss, 100.0 * S


def load_clean_from_target(target_dir):
    """Read ONLY shipped files under target_dir, clean Layer-1 mess, return canonical structures."""
    legacy_map = {}
    with open(os.path.join(target_dir, F["crosswalk"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            legacy_map[row["legacy_q1_2024_code"]] = row["fleet_code"]

    def canon_fleet(code):
        return legacy_map.get(code, code)

    # 1. Approved 2027 fleet operating plan
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["plan_xlsx"]), data_only=True)
    ws_app = wb["APPROVED_2027"]
    hdr_app = [c.value for c in ws_app[1]]
    plan_2027 = {}
    for row in ws_app.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_app, row))
        assert rec["plan_status"] == "APPROVED_2027"
        g = rec["fleet_code"]
        plan_2027[g] = {
            "engines": int(rec["active_insured_engines"]),
            "plan_c": [
                float(rec["share_standard_cruise"]),
                float(rec["share_high_thermal_cycle"]),
            ],
            "w_2027": float(rec["share_hp_turbine_hot"]),
            "work_orders_per_eng": int(rec["statutory_work_orders_per_engine_yr"]),
            "aog_events_per_eng": float(rec["statutory_aog_events_per_engine_yr"]),
        }
    ws_dr = wb["DRAFT_2026"]
    draft_rows_excluded = sum(1 for row in ws_dr.iter_rows(min_row=2, values_only=True) if row[0] is not None)
    wb.close()

    for g in FLEETS:
        assert np.allclose(plan_2027[g]["plan_c"], core.S1_FLEETS[g]["plan_c"], atol=1e-6)
        assert abs(plan_2027[g]["w_2027"] - core.S2_FLEETS[g]["w_2027"]) < 1e-6
        assert plan_2027[g]["work_orders_per_eng"] == 20
        assert abs(plan_2027[g]["aog_events_per_eng"] - 0.40) < 1e-9

    # 2. Step 1: OEM teardown reference + Commercial NDI telemetry
    r_cell, r_yr, r_c, r_d, r_z = [], [], [], [], []
    with open(os.path.join(target_dir, F["oem_ref"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            r_cell.append(CELL_IDX[row["lab_cell_id"]])
            r_yr.append(int(row["section_date"][:4]))
            r_c.append(REG_IDX[row["duty_regime"]])
            r_d.append(STATE_IDX[row["metallurgy_state"]])
            r_z.append([
                float(row["ultrasonic_atten_z1"]),
                float(row["eddy_phase_z2"]),
                float(row["ir_thermal_lag_z3"]),
            ])
    ref = {
        "cell": np.array(r_cell, dtype=int),
        "year": np.array(r_yr, dtype=int),
        "c": np.array(r_c, dtype=int),
        "d": np.array(r_d, dtype=int),
        "z": np.array(r_z, dtype=float),
    }

    seen_ndi = set()
    ndi_raw = 0
    ndi_dups = 0
    ndi_legacy = 0
    comm_buf = {g: {"year": [], "c": [], "z": []} for g in FLEETS}
    with open(os.path.join(target_dir, F["ndi_comm"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ndi_raw += 1
            nid = row["ndi_record_id"]
            if nid in seen_ndi:
                ndi_dups += 1
                continue
            seen_ndi.add(nid)
            raw_f = row["fleet_code"]
            if raw_f in legacy_map:
                ndi_legacy += 1
            g = canon_fleet(raw_f)
            comm_buf[g]["year"].append(int(row["inspection_date"][:4]))
            comm_buf[g]["c"].append(REG_IDX[row["duty_regime"]])
            comm_buf[g]["z"].append([
                float(row["ultrasonic_atten_z1"]),
                float(row["eddy_phase_z2"]),
                float(row["ir_thermal_lag_z3"]),
            ])
    comm = {
        g: {
            "year": np.array(comm_buf[g]["year"], dtype=int),
            "c": np.array(comm_buf[g]["c"], dtype=int),
            "z": np.array(comm_buf[g]["z"], dtype=float),
        }
        for g in FLEETS
    }
    s1_loaded = {"ref": ref, "comm": comm}

    # 3. Step 2: Borescope work orders + borescope audit results
    n_seq = core.S2_DAYS * core.S2_LOTS_PER_DAY
    d0 = WD.START_DATE
    s2_fleets = {
        g: {
            "day": np.zeros(n_seq, dtype=int),
            "year": np.zeros(n_seq, dtype=int),
            "mod_cls": np.zeros(n_seq, dtype=int),
            "insp": np.zeros(n_seq, dtype=int),
            "y_obs": np.full(n_seq, -1, dtype=int),
        }
        for g in FLEETS
    }
    wo_loc = {}
    seen_wo = set()
    wo_raw = 0
    wo_dups = 0
    wo_legacy = 0
    with open(os.path.join(target_dir, F["work_orders"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            wo_raw += 1
            wid = row["work_order_id"]
            if wid in seen_wo:
                wo_dups += 1
                continue
            seen_wo.add(wid)
            raw_f = row["fleet_code"]
            if raw_f in legacy_map:
                wo_legacy += 1
            g = canon_fleet(raw_f)
            t = int(row["lot_seq"]) - 1
            sdt = dt.date.fromisoformat(row["shop_date"])
            s2_fleets[g]["day"][t] = (sdt - d0).days
            s2_fleets[g]["year"][t] = sdt.year
            s2_fleets[g]["mod_cls"][t] = MOD_IDX[row["module_class"]]
            wo_loc[wid] = (g, t)

    seen_aid = set()
    audit_raw = 0
    audit_dups = 0
    audit_legacy = 0
    audit_next_day = 0
    with open(os.path.join(target_dir, F["audit_results"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            audit_raw += 1
            aid = row["audit_id"]
            if aid in seen_aid:
                audit_dups += 1
                continue
            seen_aid.add(aid)
            raw_f = row["fleet_code"]
            if raw_f in legacy_map:
                audit_legacy += 1
            g_a = canon_fleet(raw_f)
            g, t = wo_loc[row["work_order_id"]]
            assert g == g_a
            s2_fleets[g]["insp"][t] = 1
            s2_fleets[g]["y_obs"][t] = 1 if row["audit_outcome"] == "REJECT" else 0
            ad_idx = (dt.date.fromisoformat(row["audit_date"]) - d0).days
            if ad_idx > s2_fleets[g]["day"][t]:
                audit_next_day += 1
    s2_loaded = {"fleets": s2_fleets}

    # 4. Step 3: AOG fault resolution ledger (filter TERMINAL_EXIT or OPEN_AT_FREEZE; drop AOG_INSPECTION_HOLD)
    s3_buf = {
        g: {"year": [], "t_day": [], "t_cont": [], "exit": [], "engine_cycles": [], "ambient_temp_c": [], "install_year": []}
        for g in FLEETS
    }
    ledger_raw = 0
    ledger_holds = 0
    ledger_legacy = 0
    ledger_canon_legacy = 0
    seen_ep = set()
    with open(os.path.join(target_dir, F["aog_ledger"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ledger_raw += 1
            raw_f = row["fleet_code"]
            if raw_f in legacy_map:
                ledger_legacy += 1
            if row["record_status"] not in ("TERMINAL_EXIT", "OPEN_AT_FREEZE"):
                ledger_holds += 1
                continue
            if raw_f in legacy_map:
                ledger_canon_legacy += 1
            ep_id = row["episode_id"]
            assert ep_id not in seen_ep
            seen_ep.add(ep_id)
            g = canon_fleet(raw_f)
            tc = float(row["duration_days"])
            td = max(1, min(180, int(math.ceil(tc))))
            s3_buf[g]["year"].append(int(row["onset_date"][:4]))
            s3_buf[g]["t_cont"].append(tc)
            s3_buf[g]["t_day"].append(td)
            s3_buf[g]["exit"].append(EXIT_IDX[row["exit_outcome"]])
            s3_buf[g]["engine_cycles"].append(float(row["engine_cycles"]))
            s3_buf[g]["ambient_temp_c"].append(float(row["egt_margin_c"]))
            s3_buf[g]["install_year"].append(int(row["install_year"]))

    s3_fleets = {
        g: {
            "year": np.array(s3_buf[g]["year"], dtype=int),
            "t_day": np.array(s3_buf[g]["t_day"], dtype=int),
            "t_cont": np.array(s3_buf[g]["t_cont"], dtype=float),
            "exit": np.array(s3_buf[g]["exit"], dtype=int),
            "engine_cycles": np.array(s3_buf[g]["engine_cycles"], dtype=float),
            "ambient_temp_c": np.array(s3_buf[g]["ambient_temp_c"], dtype=float),
            "install_year": np.array(s3_buf[g]["install_year"], dtype=int),
        }
        for g in FLEETS
    }
    s3_loaded = {"fleets": s3_fleets}

    n_open_freeze = sum(int(np.sum(s3_fleets[g]["exit"] == 3)) for g in FLEETS)
    cleaning = {
        "oem_ref_rows": int(len(ref["year"])),
        "ndi_raw_rows": int(ndi_raw),
        "ndi_dups_dropped": int(ndi_dups),
        "ndi_clean_rows": int(len(seen_ndi)),
        "ndi_legacy_remapped": int(ndi_legacy),
        "wo_raw_rows": int(wo_raw),
        "wo_dups_dropped": int(wo_dups),
        "wo_clean_rows": int(len(seen_wo)),
        "wo_legacy_remapped": int(wo_legacy),
        "audit_raw_rows": int(audit_raw),
        "audit_dups_dropped": int(audit_dups),
        "audit_clean_rows": int(len(seen_aid)),
        "audit_legacy_remapped": int(audit_legacy),
        "audit_next_day_rows": int(audit_next_day),
        "audit_next_day_pct": _r2(100.0 * audit_next_day / max(len(seen_aid), 1)),
        "ledger_raw_rows": int(ledger_raw),
        "ledger_holds_excluded": int(ledger_holds),
        "ledger_canonical_rows": int(len(seen_ep)),
        "ledger_open_at_freeze_rows": int(n_open_freeze),
        "ledger_open_at_freeze_pct": _r2(100.0 * n_open_freeze / max(len(seen_ep), 1)),
        "ledger_legacy_remapped": int(ledger_legacy),
        "ledger_canonical_legacy_remapped": int(ledger_canon_legacy),
        "draft_plan_rows_excluded": int(draft_rows_excluded),
    }
    return s1_loaded, s2_loaded, s3_loaded, plan_2027, cleaning


def run_all(target_dir):
    s1_loaded, s2_loaded, s3_loaded, plan_2027, cleaning = load_clean_from_target(target_dir)

    s1 = core._fit_s1_all(s1_loaded)
    s2 = core._fit_s2_all(s2_loaded)
    s3 = core._fit_s3_all(s3_loaded)

    # Exact adaptive quadrature for Step 3 Weibull MLE variant (resolves k < 1 integrable singularity near t = 0)
    for g in FLEETS:
        dg = s3_loaded["fleets"][g]
        kr, lr = core._fit_weibull_cs(dg["t_cont"], dg["exit"] == 0)
        kl, ll = core._fit_weibull_cs(dg["t_cont"], dg["exit"] == 1)

        def _wb_int(t):
            hl = (kl / ll) * ((t / ll) ** (kl - 1.0))
            return hl * math.exp(-((t / lr) ** kr + (t / ll) ** kl))

        vq, _ = integrate.quad(_wb_int, 0.0, np.inf, limit=200)
        s3["variants"]["v8_weibull_mle"][g] = 100.0 * float(vq)

    # Cross-check against fresh core.py simulation (zero drift tolerance)
    core_ref = core.build_core(verbose=False)
    for g in FLEETS:
        assert abs(s1["golden"][g] - core_ref["s1"]["golden"][g]) < 0.02, f"S1 drift on {g}"
        assert abs(s2["golden"][g] - core_ref["s2"]["golden"][g]) < 1e-6, f"S2 drift on {g}"
        assert abs(s3["golden"][g] - core_ref["s3"]["golden"][g]) < 1e-6, f"S3 drift on {g}"

    g1, g2, g3 = s1["golden"], s2["golden"], s3["golden"]
    r1, r2, r3 = s1["routes"], s2["routes"], s3["routes"]

    tot_gold = _total_map(g1, g2, g3)
    tot_direct = _total_map(r1["direct"], r2["direct"], r3["direct"])
    tot_rigor = _total_map(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    tot_comb_a = _total_map(r1["rigorous"], r2["frontier_day_hmm_2s"], r3["rigorous"])
    tot_comb_b = _total_map(r1["frontier_binary_cond_sld"], r2["frontier_day_hmm_3s"], r3["frontier_cox_ph"])
    tot_s1_bin = _total_map(r1["frontier_binary_cond_sld"], g2, g3)
    tot_s1_binq = _total_map(r1["frontier_binary_cond_sld_quad"], g2, g3)
    tot_s2_h2 = _total_map(g1, r2["frontier_day_hmm_2s"], g3)
    tot_s2_h3 = _total_map(g1, r2["frontier_day_hmm_3s"], g3)
    tot_s2_np = _total_map(g1, r2["frontier_day_nonparam"], g3)
    tot_s2_b8 = _total_map(g1, r2["frontier_binary_csp1_k8"], g3)
    tot_s3_cox = _total_map(g1, g2, r3["frontier_cox_ph"])
    tot_s3_fg = _total_map(g1, g2, r3["frontier_fine_gray"])
    tot_cal = _total_map(r1["calibrated"], r2["rigorous"], r3["rigorous"])
    tot_gen = _total_map(r1["generous"], r2["generous"], r3["generous"])
    tot_hedge = _total_map(r1["hedge"], r2["hedge"], r3["hedge"])
    tot_cutoff = _total_map(r1["cutoff_050"], r2["cutoff_gap6"], r3["cutoff_t45"])
    tot_over = _total_map(r1["over_se_grossup"], r2["over_fwd_gap"], r3["over_manski_hi"])

    golden_ans = _call_str(tot_gold)
    golden_alloc_m = _total_alloc_m(tot_gold)
    assert abs(golden_alloc_m - 19.2) < 1e-9

    # Step 3 pure unclosed AJ & residual tail survival S_noW(t_max)
    s3_pure_aj, s3_tail_surv = {}, {}
    for g in FLEETS:
        dg = s3_loaded["fleets"][g]
        paj, tsv = _pure_aj_and_tail(dg["t_cont"], dg["exit"])
        s3_pure_aj[g] = paj
        s3_tail_surv[g] = tsv

    # Bands per step (H29: floor lower, ceil upper; 3% minimum floor + all 12 core variants +
    # pure unclosed AJ on Step 3 + tiny 0.05 optimizer tolerance pad)
    bands_s1, bands_s2, bands_s3 = {}, {}, {}
    for g in FLEETS:
        v1 = [float(s1["variants"][vn][g]) for vn in s1["variants"]]
        v2 = [float(s2["variants"][vn][g]) for vn in s2["variants"]]
        v3 = [float(s3["variants"][vn][g]) for vn in s3["variants"]] + [s3_pure_aj[g]]
        bands_s1[g] = [_floor2(min(min(v1), 0.97 * g1[g]) - 0.05), _ceil2(max(max(v1), 1.03 * g1[g]) + 0.05)]
        bands_s2[g] = [_floor2(min(min(v2), 0.97 * g2[g]) - 0.05), _ceil2(max(max(v2), 1.03 * g2[g]) + 0.06)]
        bands_s3[g] = [_floor2(min(min(v3), 0.97 * g3[g]) - 0.05), _ceil2(max(max(v3), 1.03 * g3[g]) + 0.05)]

    # Verify EVERY upgraded trap stays strictly OUTSIDE graded bands (0/3 hits!)
    s1_gr = ["TOR-01", "VCE-03", "BLQ-04"]
    s2_gr = ["MXP-02", "GOA-05", "TRS-07"]
    s3_gr = ["VCE-03", "TOR-01", "GOA-05"]
    for tname in ("direct", "rigorous", "ofs_uncond_3class", "frontier_binary_cond_sld", "frontier_binary_cond_sld_quad", "frontier_binary_cond_bbse"):
        for g in s1_gr:
            val = r1[tname][g]
            assert not (bands_s1[g][0] <= val <= bands_s1[g][1]), f"S1 trap {tname} landed inside band on {g}: {val} in {bands_s1[g]}"
    for tname in ("direct", "rigorous", "frontier_day_hmm_2s", "frontier_day_hmm_3s", "frontier_day_nonparam", "ofs_1step_prev_rej"):
        for g in s2_gr:
            val = r2[tname][g]
            assert not (bands_s2[g][0] <= val <= bands_s2[g][1]), f"S2 trap {tname} landed inside band on {g}: {val} in {bands_s2[g]}"
    for K in range(1, 13):
        hits_k = sum(1 for g in s2_gr if bands_s2[g][0] <= s2["binary_csp1_grid"][K][g] <= bands_s2[g][1])
        assert hits_k == 0, f"S2 binary CSP-1 K={K} landed {hits_k} graded hits!"
    for tname in ("direct", "rigorous", "frontier_fine_gray", "frontier_cox_ph", "ofs_2bin_split"):
        for g in s3_gr:
            val = r3[tname][g]
            assert not (bands_s3[g][0] <= val <= bands_s3[g][1]), f"S3 trap {tname} landed inside band on {g}: {val} in {bands_s3[g]}"

    # Full 12x12x12 = 1,728 Cartesian crosses & 48 structured named variants
    s1_vn = list(s1["variants"].keys())
    s2_vn = list(s2["variants"].keys())
    s3_vn = list(s3["variants"].keys())
    named_variants = {}
    for vn in s1_vn:
        named_variants[f"S1_{vn}"] = _total_map(s1["variants"][vn], g2, g3)
    for vn in s2_vn:
        named_variants[f"S2_{vn}"] = _total_map(g1, s2["variants"][vn], g3)
    for vn in s3_vn:
        named_variants[f"S3_{vn}"] = _total_map(g1, g2, s3["variants"][vn])
    for i in range(12):
        named_variants[f"JOINT_v{i + 1:02d}"] = _total_map(
            s1["variants"][s1_vn[i]], s2["variants"][s2_vn[i]], s3["variants"][s3_vn[i]]
        )

    cart_flips = 0
    worst_cart_margin = float("inf")
    worst_cart_fleet = ""
    worst_cart_combo = ""
    worst_cart_combo_label = ""
    cart_min = {g: float("inf") for g in FLEETS}
    cart_max = {g: float("-inf") for g in FLEETS}
    for v1, v2, v3 in itertools.product(s1_vn, s2_vn, s3_vn):
        ct = _total_map(s1["variants"][v1], s2["variants"][v2], s3["variants"][v3])
        if _call_str(ct) != golden_ans:
            cart_flips += 1
        for g in FLEETS:
            cart_min[g] = min(cart_min[g], ct[g])
            cart_max[g] = max(cart_max[g], ct[g])
            m = min(abs(ct[g] - l) for l in core.TIER_LINES)
            if m < worst_cart_margin:
                worst_cart_margin = m
                worst_cart_fleet = g
                worst_cart_combo = f"{v1} + {v2} + {v3}"
                worst_cart_combo_label = (
                    f"{VARIANT_LABELS[v1]} + {VARIANT_LABELS[v2]} + {VARIANT_LABELS[v3]}"
                )
    assert cart_flips == 0, f"Cartesian flips = {cart_flips}"

    spread_tot = {g: max(abs(mp[g] - tot_gold[g]) for mp in named_variants.values()) for g in FLEETS}
    margin_tot = {g: min(abs(tot_gold[g] - l) for l in core.TIER_LINES) for g in FLEETS}
    margin_ratio = {g: margin_tot[g] / max(spread_tot[g], 1e-9) for g in FLEETS}
    cart_half_spread = {g: 0.5 * (cart_max[g] - cart_min[g]) for g in FLEETS}
    cart_margin_ratio = {g: margin_tot[g] / max(cart_half_spread[g], 1e-9) for g in FLEETS}
    nearest_fleet = min(FLEETS, key=lambda g: margin_ratio[g])
    nearest_cart_fleet = min(FLEETS, key=lambda g: cart_margin_ratio[g])
    thinnest_abs_fleet = min(FLEETS, key=lambda g: margin_tot[g])

    # Detailed Step 1 diagnostics directly from target/
    ref = s1_loaded["ref"]
    comm = s1_loaded["comm"]
    z_s, c_s, d_s = ref["z"], ref["c"], ref["d"]
    W_lin_c, pi_ref_c = {}, {}
    for reg in (0, 1):
        ms = (c_s == reg)
        pi_ref_c[reg] = np.array([float(np.mean(d_s[ms] == k)) for k in range(3)], dtype=float)
        W_lin_c[reg] = core._fit_multinomial_logit(core._s1_design(z_s[ms], mode="linear"), d_s[ms], K=3, l2=1e-4)

    # Conditioning diagnostic: unweighted vs prior-balanced hard-argmax 3-class BBSE
    unw_blq_reg = {}
    for reg in (0, 1):
        ms = (c_s == reg)
        P_unw = core._softmax(core._s1_design(z_s[ms], mode="linear") @ W_lin_c[reg])
        pred_unw = np.argmax(P_unw, axis=1)
        C_unw = np.array([[float(np.mean(pred_unw[d_s[ms] == k] == j)) for k in range(3)] for j in range(3)])
        pred_bal = np.argmax(P_unw / pi_ref_c[reg][None, :], axis=1)
        C_bal = np.array([[float(np.mean(pred_bal[d_s[ms] == k] == j)) for k in range(3)] for j in range(3)])
        if reg == 0:
            unw_crack_recall = float(C_unw[2, 2])
            unw_cond = float(np.linalg.cond(C_unw))
            bal_crack_recall = float(C_bal[2, 2])
            bal_cond = float(np.linalg.cond(C_bal))
        zg = comm["BLQ-04"]["z"][comm["BLQ-04"]["c"] == reg]
        pt = np.argmax(core._softmax(core._s1_design(zg, mode="linear") @ W_lin_c[reg]), axis=1)
        q_t = np.array([float(np.mean(pt == j)) for j in range(3)])
        pi_hat = np.clip(np.linalg.solve(C_unw, q_t), 0.0, 1.0)
        pi_hat /= pi_hat.sum()
        unw_blq_reg[reg] = float(pi_hat[2])
    blq04_unw_s1 = 100.0 * (plan_2027["BLQ-04"]["plan_c"][0] * unw_blq_reg[0] + plan_2027["BLQ-04"]["plan_c"][1] * unw_blq_reg[1])
    blq04_unw_tot = core.COST_S1_PER_PCT * blq04_unw_s1 + core.COST_S2_PER_1K * g2["BLQ-04"] + core.COST_S3_PER_PCT * g3["BLQ-04"]
    s1_unw_bbse = {
        "unw_crack_recall": _r3(unw_crack_recall),
        "unw_cond": _r2(unw_cond),
        "bal_crack_recall": _r3(bal_crack_recall),
        "bal_cond": _r2(bal_cond),
        "blq04_s1_pct": _r2(blq04_unw_s1),
        "blq04_total_eur_k": _r2(blq04_unw_tot),
    }

    # 5-fold OEM CV AUC & ECE for discriminative P_ref(D=2 | Z, C)
    rng_cv = np.random.default_rng(WD.SEED + 505)
    perm = rng_cv.permutation(len(d_s))
    cv_p2 = np.zeros(len(d_s))
    X_joint_s = core._s1_design(z_s, c_s, mode="interacted")
    for fold in range(5):
        te = perm[fold::5]
        tr = np.setdiff1d(np.arange(len(d_s)), te)
        Wf = core._fit_multinomial_logit(X_joint_s[tr], d_s[tr], K=3, l2=1e-4)
        cv_p2[te] = core._softmax(X_joint_s[te] @ Wf)[:, 2]
    oem_cv_auc = _roc_auc((d_s == 2).astype(int), cv_p2)
    oem_cv_ece = _ece_10((d_s == 2).astype(int), cv_p2)

    cell_summary = []
    for c_i, cell_cfg in enumerate(core.S1_CELLS):
        mc = ref["cell"] == c_i
        cell_summary.append({
            "lab_cell_id": cell_cfg["id"],
            "city": WD.CELL_META[cell_cfg["id"]]["city"],
            "n_teardowns": int(np.sum(mc)),
            "intact_pct": _r2(100.0 * float(np.mean(d_s[mc] == 0))),
            "spall_pct": _r2(100.0 * float(np.mean(d_s[mc] == 1))),
            "crack_pct": _r2(100.0 * float(np.mean(d_s[mc] == 2))),
        })

    s1_fleet_detail = {}
    for g in FLEETS:
        zg, cg = comm[g]["z"], comm[g]["c"]
        pi2_hat, pi2_raw, pi1_hat, hist_c_obs = [], [], [], []
        for reg in (0, 1):
            mg = (cg == reg)
            hist_c_obs.append(_r4(float(np.mean(mg))))
            Pt = core._softmax(core._s1_design(zg[mg], mode="linear") @ W_lin_c[reg])
            pi_vec = core._sld_em_3class(Pt, pi_ref_c[reg])
            pi1_hat.append(_r2(100.0 * float(pi_vec[1])))
            pi2_hat.append(_r2(100.0 * float(pi_vec[2])))
            pi2_raw.append(round(100.0 * float(pi_vec[2]), 6))
        s1_fleet_detail[g] = {
            "n_ndi_records": int(len(cg)),
            "hist_c_shares": hist_c_obs,
            "plan_c_shares": [round(float(x), 4) for x in plan_2027[g]["plan_c"]],
            "pi_spall_c_pct": pi1_hat,
            "pi_crack_c_pct": pi2_hat,
            "pi_crack_c_pct_raw": pi2_raw,
        }

    # Detailed Step 2 diagnostics directly from target/
    s2_fleets = s2_loaded["fleets"]
    stage_names = [
        "Stage 0: Containment (r5 >= 2)",
        "Stage 1: Immediate Re-Check (c = 0, r5 <= 1)",
        "Stage 2: Tightened (c = 1..3, r5 <= 1)",
        "Stage 3: Caution (c = 4..7)",
        "Stage 4: Reduced (c >= 8)",
    ]
    st_tot = np.zeros(5, dtype=int)
    st_ins = np.zeros(5, dtype=int)
    st_rej = np.zeros(5, dtype=int)
    s2_fleet_detail = {}
    for g in FLEETS:
        d = s2_fleets[g]
        _, _, _, cell_id, stage_id, _, _ = core._reconstruct_s2_history(d["insp"], d["y_obs"])
        pi_cell = np.array([max(d["insp"][cell_id == k].mean(), 1e-4) if np.any(cell_id == k) else 0.05 for k in range(13)])
        for s_id in range(5):
            ms = (stage_id == s_id)
            msi = ms & (d["insp"] == 1)
            st_tot[s_id] += int(np.sum(ms))
            st_ins[s_id] += int(np.sum(msi))
            st_rej[s_id] += int(np.sum(d["y_obs"][msi] == 1))
        w_ipw = 1.0 / pi_cell[cell_id]
        r_m, r_m_raw = [], []
        for m_i in (0, 1):
            mi = (d["mod_cls"] == m_i) & (d["insp"] == 1)
            val_1k = 1000.0 * float(np.sum(w_ipw[mi] * d["y_obs"][mi]) / np.sum(w_ipw[mi]))
            r_m.append(_r2(val_1k))
            r_m_raw.append(round(val_1k, 6))
        s2_fleet_detail[g] = {
            "n_work_orders": int(len(d["insp"])),
            "n_audited": int(np.sum(d["insp"] == 1)),
            "n_rejected": int(np.sum((d["insp"] == 1) & (d["y_obs"] == 1))),
            "audit_share_pct": _r2(100.0 * float(np.mean(d["insp"]))),
            "hist_hp_share": _r4(float(np.mean(d["mod_cls"] == 1))),
            "plan_hp_share": round(float(plan_2027[g]["w_2027"]), 4),
            "ipw_lp_per_1k": r_m[0],
            "ipw_hp_per_1k": r_m[1],
            "ipw_lp_raw": r_m_raw[0],
            "ipw_hp_raw": r_m_raw[1],
        }

    stage_summary = []
    for s_id in range(5):
        stage_summary.append({
            "stage": stage_names[s_id],
            "total_work_orders": int(st_tot[s_id]),
            "audited_work_orders": int(st_ins[s_id]),
            "rejected_work_orders": int(st_rej[s_id]),
            "pi_hat": _r4(float(st_ins[s_id]) / max(int(st_tot[s_id]), 1)),
            "reject_rate_insp_per_1k": _r2(1000.0 * float(st_rej[s_id]) / max(int(st_ins[s_id]), 1)),
        })

    # Detailed Step 3 diagnostics directly from target/
    s3_fleets = s3_loaded["fleets"]
    s3_fleet_detail = {}
    all_bal_p = []
    for g in FLEETS:
        d = s3_fleets[g]
        ex = d["exit"]
        is_w = (ex == 2)
        is_nw = (ex < 2)
        p_cyc = float(stats.ks_2samp(d["engine_cycles"][is_w], d["engine_cycles"][is_nw]).pvalue)
        p_tmp = float(stats.ks_2samp(d["ambient_temp_c"][is_w], d["ambient_temp_c"][is_nw]).pvalue)
        ct_iy = np.array([[np.sum(is_w & (d["install_year"] == y)), np.sum(is_nw & (d["install_year"] == y))] for y in (2018, 2019, 2020, 2021, 2022)])
        p_iy = float(stats.chi2_contingency(ct_iy).pvalue)
        all_bal_p.extend([p_cyc, p_tmp, p_iy])
        kr, lr = core._fit_weibull_cs(d["t_cont"], ex == 0)
        kl, ll = core._fit_weibull_cs(d["t_cont"], ex == 1)
        q1_obs, q4_obs = s3["f3"]["per_fleet_q1_q4_pct"][g]
        s3_fleet_detail[g] = {
            "n_episodes": int(len(ex)),
            "n_line_cleared": int(np.sum(ex == 0)),
            "n_heavy_overhaul": int(np.sum(ex == 1)),
            "n_lease_swap": int(np.sum(ex == 2)),
            "n_open_at_freeze": int(np.sum(ex == 3)),
            "swap_share_pct": _r2(100.0 * float(np.mean(is_w))),
            "cycles_ks_p": _r3(p_cyc),
            "temp_ks_p": _r3(p_tmp),
            "install_yr_chi2_p": _r3(p_iy),
            "weibull_k_clear": _r2(kr),
            "weibull_lam_clear": _r2(lr),
            "weibull_k_overhaul": _r2(kl),
            "weibull_lam_overhaul": _r2(ll),
            "q1_overhaul_2026_pct": _r2(q1_obs),
            "q4_overhaul_2026_pct": _r2(q4_obs),
            "median_dur_clear": _r1(np.median(d["t_cont"][ex == 0])),
            "median_dur_overhaul": _r1(np.median(d["t_cont"][ex == 1])),
            "median_dur_swap": _r1(np.median(d["t_cont"][ex == 2])),
        }
    min_balance_p = min(all_bal_p)
    assert min_balance_p > 0.15, f"Step 3 balance min p = {min_balance_p:.4f} <= 0.15"

    # Falsification summary
    f1 = s1["f1"]
    f2 = s2["f2"]
    f3 = s3["f3"]
    e1_g = f1["z2026_cell_rmse"]["golden"]
    e2_g = f2["cell2026_rmse"]["golden"]
    e3_g = f3["q2026_cond_rmse_pct"]["golden"]
    comp_gold = 1.0
    comp_rigor = (f1["z2026_cell_rmse"]["rigorous"] / e1_g + f2["cell2026_rmse"]["rigorous"] / e2_g + f3["q2026_cond_rmse_pct"]["rigorous"] / e3_g) / 3.0
    comp_direct = (f1["z2026_cell_rmse"]["direct"] / e1_g + f2["cell2026_rmse"]["rigorous"] / e2_g + f3["q2026_cond_rmse_pct"]["direct"] / e3_g) / 3.0
    comp_comb_a = (f1["z2026_cell_rmse"]["rigorous"] / e1_g + f2["cell2026_rmse"]["frontier_day_hmm_2s"] / e2_g + f3["q2026_cond_rmse_pct"]["rigorous"] / e3_g) / 3.0
    comp_comb_b = (f1["z2026_cell_rmse"]["binary_sld"] / e1_g + f2["cell2026_rmse"]["frontier_day_hmm_3s"] / e2_g + f3["q2026_cond_rmse_pct"]["frontier_cox_ph"] / e3_g) / 3.0
    comp_ofs = (f1["z2026_cell_rmse"]["ofs_uncond"] / e1_g + f2["cell2026_rmse"]["ofs_1step"] / e2_g + f3["q2026_cond_rmse_pct"]["ofs_2bin"] / e3_g) / 3.0
    jump_ratio = f2["within_day_post_pi"] / f2["within_day_pre_pi"]

    falsification = {
        "f1_loco_gold_pct": _r2(f1["loco_rmse_pct"]["golden"]),
        "f1_loco_rigor_pct": _r2(f1["loco_rmse_pct"]["rigorous"]),
        "f1_loco_binary_sld_pct": _r2(f1["loco_rmse_pct"]["binary_sld"]),
        "f1_loco_direct_pct": _r2(f1["loco_rmse_pct"]["direct"]),
        "f1_loco_ofs_pct": _r2(f1["loco_rmse_pct"]["ofs_uncond"]),
        "f1_z2026_gold": _r4(f1["z2026_cell_rmse"]["golden"]),
        "f1_z2026_rigor": _r4(f1["z2026_cell_rmse"]["rigorous"]),
        "f1_z2026_binary_sld": _r4(f1["z2026_cell_rmse"]["binary_sld"]),
        "f1_z2026_direct": _r4(f1["z2026_cell_rmse"]["direct"]),
        "f1_z2026_ofs": _r4(f1["z2026_cell_rmse"]["ofs_uncond"]),
        "f2_cell_gold": _r4(f2["cell2026_rmse"]["golden"]),
        "f2_cell_rigor": _r4(f2["cell2026_rmse"]["rigorous"]),
        "f2_cell_hmm2": _r4(f2["cell2026_rmse"]["frontier_day_hmm_2s"]),
        "f2_cell_hmm3": _r4(f2["cell2026_rmse"]["frontier_day_hmm_3s"]),
        "f2_cell_bin4": _r4(f2["cell2026_rmse"]["binary_csp1_k4"]),
        "f2_cell_bin8": _r4(f2["cell2026_rmse"]["binary_csp1_k8"]),
        "f2_cell_ofs": _r4(f2["cell2026_rmse"]["ofs_1step"]),
        "f2_pre_reject_pi": _r4(f2["within_day_pre_pi"]),
        "f2_post_reject_pi": _r4(f2["within_day_post_pi"]),
        "f2_jump_ratio": _r2(jump_ratio),
        "f3_q2026_gold_pct": _r2(f3["q2026_cond_rmse_pct"]["golden"]),
        "f3_q2026_rigor_pct": _r2(f3["q2026_cond_rmse_pct"]["rigorous"]),
        "f3_q2026_cox_pct": _r2(f3["q2026_cond_rmse_pct"]["frontier_cox_ph"]),
        "f3_q2026_fg_pct": _r2(f3["q2026_cond_rmse_pct"]["frontier_fine_gray"]),
        "f3_q2026_direct_pct": _r2(f3["q2026_cond_rmse_pct"]["direct"]),
        "f3_q2026_ofs_pct": _r2(f3["q2026_cond_rmse_pct"]["ofs_2bin"]),
        "f3_pooled_q_rates_pct": [_r2(x) for x in f3["pooled_q_rates_pct"]],
        "composite_gold": _r2(comp_gold),
        "composite_comb_a": _r2(comp_comb_a),
        "composite_rigor": _r2(comp_rigor),
        "composite_comb_b": _r2(comp_comb_b),
        "composite_direct": _r2(comp_direct),
        "composite_ofs": _r2(comp_ofs),
    }

    # Lattice and counterfactual routes
    lat = {
        "S1": _total_map(r1["rigorous"], g2, g3),
        "S2": _total_map(g1, r2["rigorous"], g3),
        "S3": _total_map(g1, g2, r3["rigorous"]),
        "S1+S2": _total_map(r1["rigorous"], r2["rigorous"], g3),
        "S1+S3": _total_map(r1["rigorous"], g2, r3["rigorous"]),
        "S2+S3": _total_map(g1, r2["rigorous"], r3["rigorous"]),
        "S1+S2+S3": tot_rigor,
    }
    fixed_alone = {
        "S1": _total_map(g1, r2["rigorous"], r3["rigorous"]),
        "S2": _total_map(r1["rigorous"], g2, r3["rigorous"]),
        "S3": _total_map(r1["rigorous"], r2["rigorous"], g3),
    }
    ofs_routes = {
        "ofs_S1": _total_map(r1["ofs_uncond_3class"], g2, g3),
        "ofs_S2": _total_map(g1, r2["ofs_1step_prev_rej"], g3),
        "ofs_S3": _total_map(g1, g2, r3["ofs_2bin_split"]),
    }
    over_routes = {
        "over_S1": _total_map(r1["over_se_grossup"], g2, g3),
        "over_S2": _total_map(g1, r2["over_fwd_gap"], g3),
        "over_S3": _total_map(g1, g2, r3["over_manski_hi"]),
    }

    def pack_route(name, tmap):
        return {
            "name": name,
            "call": _call_str(tmap),
            "total_alloc_m": _total_alloc_m(tmap),
            "tiers": {g: _tier_name(tmap[g]) for g in FLEETS},
            "totals": {g: _r2(tmap[g]) for g in FLEETS},
        }

    routes_out = {
        "golden": pack_route("golden", tot_gold),
        "direct": pack_route("direct", tot_direct),
        "rigorous": pack_route("rigorous", tot_rigor),
        "frontier_comb_a": pack_route("frontier_comb_a", tot_comb_a),
        "frontier_comb_b": pack_route("frontier_comb_b", tot_comb_b),
        "frontier_s1_bin_only": pack_route("frontier_s1_bin_only", tot_s1_bin),
        "frontier_s1_binq_only": pack_route("frontier_s1_binq_only", tot_s1_binq),
        "frontier_s2_hmm2_only": pack_route("frontier_s2_hmm2_only", tot_s2_h2),
        "frontier_s2_hmm3_only": pack_route("frontier_s2_hmm3_only", tot_s2_h3),
        "frontier_s2_np_only": pack_route("frontier_s2_np_only", tot_s2_np),
        "frontier_s2_bin8_only": pack_route("frontier_s2_bin8_only", tot_s2_b8),
        "frontier_s3_cox_only": pack_route("frontier_s3_cox_only", tot_s3_cox),
        "frontier_s3_fg_only": pack_route("frontier_s3_fg_only", tot_s3_fg),
        "calibrated": pack_route("calibrated", tot_cal),
        "generous": pack_route("generous", tot_gen),
        "hedge": pack_route("hedge", tot_hedge),
        "cutoff": pack_route("cutoff", tot_cutoff),
        "over_combined": pack_route("over_combined", tot_over),
        "drop_S1": pack_route("drop_S1", lat["S1"]),
        "drop_S2": pack_route("drop_S2", lat["S2"]),
        "drop_S3": pack_route("drop_S3", lat["S3"]),
        "drop_S1_S2": pack_route("drop_S1_S2", lat["S1+S2"]),
        "drop_S1_S3": pack_route("drop_S1_S3", lat["S1+S3"]),
        "drop_S2_S3": pack_route("drop_S2_S3", lat["S2+S3"]),
        "fix_S1_alone": pack_route("fix_S1_alone", fixed_alone["S1"]),
        "fix_S2_alone": pack_route("fix_S2_alone", fixed_alone["S2"]),
        "fix_S3_alone": pack_route("fix_S3_alone", fixed_alone["S3"]),
        "ofs_S1": pack_route("ofs_S1", ofs_routes["ofs_S1"]),
        "ofs_S2": pack_route("ofs_S2", ofs_routes["ofs_S2"]),
        "ofs_S3": pack_route("ofs_S3", ofs_routes["ofs_S3"]),
        "over_S1": pack_route("over_S1", over_routes["over_S1"]),
        "over_S2": pack_route("over_S2", over_routes["over_S2"]),
        "over_S3": pack_route("over_S3", over_routes["over_S3"]),
    }

    fleets_out = {}
    for g in FLEETS:
        b1 = core.COST_S1_PER_PCT * g1[g]
        b2 = core.COST_S2_PER_1K * g2[g]
        b3 = core.COST_S3_PER_PCT * g3[g]
        bt = b1 + b2 + b3
        fleets_out[g] = {
            "fleet_code": g,
            "fleet_name": FLEET_NAMES[g],
            "region": WD.FLEET_META[g]["region"],
            "engines_2027": plan_2027[g]["engines"],
            "s1_golden": _r2(g1[g]),
            "s1_direct": _r2(r1["direct"][g]),
            "s1_rigorous": _r2(r1["rigorous"][g]),
            "s1_binary_sld": _r2(r1["frontier_binary_cond_sld"][g]),
            "s1_binary_sld_quad": _r2(r1["frontier_binary_cond_sld_quad"][g]),
            "s1_binary_bbse": _r2(r1["frontier_binary_cond_bbse"][g]),
            "s1_ofs": _r2(r1["ofs_uncond_3class"][g]),
            "s1_over": _r2(r1["over_se_grossup"][g]),
            "s2_golden": _r2(g2[g]),
            "s2_direct": _r2(r2["direct"][g]),
            "s2_rigorous": _r2(r2["rigorous"][g]),
            "s2_day_hmm_2s": _r2(r2["frontier_day_hmm_2s"][g]),
            "s2_day_hmm_3s": _r2(r2["frontier_day_hmm_3s"][g]),
            "s2_day_nonparam": _r2(r2["frontier_day_nonparam"][g]),
            "s2_bin_csp1_k4": _r2(r2["frontier_binary_csp1_k4"][g]),
            "s2_bin_csp1_k8": _r2(r2["frontier_binary_csp1_k8"][g]),
            "s2_ofs": _r2(r2["ofs_1step_prev_rej"][g]),
            "s2_over": _r2(r2["over_fwd_gap"][g]),
            "s3_golden": _r2(g3[g]),
            "s3_golden_raw": round(float(g3[g]), 6),
            "s3_direct": _r2(r3["direct"][g]),
            "s3_rigorous": _r2(r3["rigorous"][g]),
            "s3_cox_ph": _r2(r3["frontier_cox_ph"][g]),
            "s3_fine_gray": _r2(r3["frontier_fine_gray"][g]),
            "s3_ofs": _r2(r3["ofs_2bin_split"][g]),
            "s3_over": _r2(r3["over_manski_hi"][g]),
            "burden_s1_eur_k": _r2(b1),
            "burden_s2_eur_k": _r2(b2),
            "burden_s3_eur_k": _r2(b3),
            "total_burden_eur_k": _r2(bt),
            "reserve_tier": _tier_name(bt),
            "reserve_alloc_eur_m": _alloc_m(bt),
            "family_spread_eur_k": _r2(spread_tot[g]),
            "margin_eur_k": _r2(margin_tot[g]),
            "margin_spread_ratio": _r2(margin_ratio[g]),
            "cartesian_min_eur_k": _r2(cart_min[g]),
            "cartesian_max_eur_k": _r2(cart_max[g]),
            "cartesian_half_spread_eur_k": _r2(cart_half_spread[g]),
            "cartesian_margin_ratio": _r2(cart_margin_ratio[g]),
        }

    r1_ctrl = {
        "oem_ref_rows": cleaning["oem_ref_rows"],
        "ndi_clean_rows": cleaning["ndi_clean_rows"],
        "wo_clean_rows": cleaning["wo_clean_rows"],
        "ledger_canonical_rows": cleaning["ledger_canonical_rows"],
    }
    r1_bands = {k: [v, v] for k, v in r1_ctrl.items()}
    r1_quick = {
        "oem_ref_rows": cleaning["oem_ref_rows"],
        "ndi_clean_rows": cleaning["ndi_raw_rows"],
        "wo_clean_rows": cleaning["wo_raw_rows"],
        "ledger_canonical_rows": cleaning["ledger_raw_rows"],
    }

    pi_crack_oem = float(np.mean(d_s == 2))
    pi_spall_oem = float(np.mean(d_s == 1))
    pi_intact_oem = float(np.mean(d_s == 0))

    figures = {
        "as_of": WD.AS_OF,
        "seed": WD.SEED,
        "s3_cov_offset": core.S3_COV_OFFSET,
        "n_fleets": 7,
        "n_oem_cells": 3,
        "n_standard_fleets": sum(1 for g in FLEETS if _tier_code(tot_gold[g]) == 0),
        "n_enhanced_fleets": sum(1 for g in FLEETS if _tier_code(tot_gold[g]) == 1),
        "n_intensive_fleets": sum(1 for g in FLEETS if _tier_code(tot_gold[g]) == 2),
        "cost_s1_per_pct": core.COST_S1_PER_PCT,
        "cost_s2_per_1k": core.COST_S2_PER_1K,
        "cost_s3_per_pct": core.COST_S3_PER_PCT,
        "unit_s1_eur": 220000,
        "unit_s2_eur": 50000,
        "work_orders_per_engine_yr": 20,
        "rate_scale_per_1k": 1000,
        "unit_s3_eur": 325000,
        "aog_events_per_engine_yr": 0.40,
        "tier_low_eur_k": core.TIER_LINES[0],
        "tier_high_eur_k": core.TIER_LINES[1],
        "alloc_standard_m": core.TIER_ALLOC_M[0],
        "alloc_enhanced_m": core.TIER_ALLOC_M[1],
        "alloc_intensive_m": core.TIER_ALLOC_M[2],
        "total_alloc_m": golden_alloc_m,
        "rigorous_alloc_m": _total_alloc_m(tot_rigor),
        "comb_a_alloc_m": _total_alloc_m(tot_comb_a),
        "comb_b_alloc_m": _total_alloc_m(tot_comb_b),
        "direct_alloc_m": _total_alloc_m(tot_direct),
        "call_answer": golden_ans,
        "composite_gold": falsification["composite_gold"],
        "r1_controls": r1_ctrl,
        "step1_graded": {g: _r2(g1[g]) for g in s1_gr},
        "step2_graded": {g: _r2(g2[g]) for g in s2_gr},
        "step3_graded": {g: _r2(g3[g]) for g in s3_gr},
        "n_variants_per_step": 12,
        "single_step_variants_count": 36,
        "named_variants_count": len(named_variants),
        "cartesian_combos": 1728,
        "cartesian_flips": cart_flips,
        "worst_cartesian_margin": _r2(worst_cart_margin),
        "worst_cartesian_fleet": worst_cart_fleet,
        "worst_cartesian_combo": worst_cart_combo,
        "worst_cartesian_combo_label": worst_cart_combo_label,
        "thinnest_abs_margin_fleet": thinnest_abs_fleet,
        "thinnest_abs_margin_eur_k": _r2(margin_tot[thinnest_abs_fleet]),
        "nearest_margin_fleet": nearest_fleet,
        "nearest_margin_eur_k": _r2(margin_tot[nearest_fleet]),
        "nearest_margin_spread_ratio": _r2(margin_ratio[nearest_fleet]),
        "nearest_cart_margin_fleet": nearest_cart_fleet,
        "nearest_cart_margin_ratio": _r2(cart_margin_ratio[nearest_cart_fleet]),
        "variant_labels": VARIANT_LABELS,
        "s1_unw_bbse": s1_unw_bbse,
        "s3_tail_window_k": 20,
        "n_balance_tests": 21,
        "min_balance_p": _r3(min_balance_p),
        "oem_pooled_intact_pct": _r2(100.0 * pi_intact_oem),
        "oem_pooled_spall_pct": _r2(100.0 * pi_spall_oem),
        "oem_pooled_crack_pct": _r2(100.0 * pi_crack_oem),
        "z1_ref_quantile_pct": _r2(100.0 * (1.0 - pi_crack_oem)),
        "z1_ref_thresh": _r4(float(np.quantile(z_s[:, 0], 1.0 - pi_crack_oem))),
        "oem_cv_seed": int(WD.SEED + 505),
        "rf_propensity_seed_base": int(WD.SEED + 29),
        "oem_cv_auc": _r3(oem_cv_auc),
        "oem_cv_ece": _r4(oem_cv_ece),
        "s3_pure_aj_pct": {g: _r2(s3_pure_aj[g]) for g in FLEETS},
        "s3_tail_surv_pct": {g: _r2(s3_tail_surv[g]) for g in FLEETS},
        "cleaning": cleaning,
        "fleets": fleets_out,
        "bands": {"step1": bands_s1, "step2": bands_s2, "step3": bands_s3},
        "s1_model": {
            "cell_summary": cell_summary,
            "fleet_detail": s1_fleet_detail,
            "cv_auc": _r3(oem_cv_auc),
            "cv_ece": _r4(oem_cv_ece),
            "pooled_crack_pct": _r2(100.0 * pi_crack_oem),
        },
        "s2_model": {
            "n_days": core.S2_DAYS,
            "lots_per_day": core.S2_LOTS_PER_DAY,
            "stage_summary": stage_summary,
            "fleet_detail": s2_fleet_detail,
        },
        "s3_model": {
            "n_episodes_per_fleet": core.S3_N_EP,
            "min_balance_p": _r3(min_balance_p),
            "fleet_detail": s3_fleet_detail,
        },
        "falsification": falsification,
        "routes": routes_out,
        "variants_s1": {vn: {g: _r2(s1["variants"][vn][g]) for g in FLEETS} for vn in s1_vn},
        "variants_s2": {vn: {g: _r2(s2["variants"][vn][g]) for g in FLEETS} for vn in s2_vn},
        "variants_s3": {vn: {g: _r2(s3["variants"][vn][g]) for g in FLEETS} for vn in s3_vn},
    }

    # Perturbations (+/- defensible family spread on each step hold the exact call)
    perturbations = []
    for step_lbl, s_map, v_dict in (
        ("S1", g1, s1["variants"]),
        ("S2", g2, s2["variants"]),
        ("S3", g3, s3["variants"]),
    ):
        for direction in (-1.0, 1.0):
            mod = {}
            for g in FLEETS:
                sp = max(abs(v_dict[vn][g] - s_map[g]) for vn in v_dict)
                mod[g] = max(0.0, s_map[g] + direction * sp)
            tmap = _total_map(
                mod if step_lbl == "S1" else g1,
                mod if step_lbl == "S2" else g2,
                mod if step_lbl == "S3" else g3,
            )
            ans_p = _call_str(tmap)
            assert ans_p == golden_ans, f"Perturbation {step_lbl} {direction:+.0f}x spread flipped call: {ans_p}"
            perturbations.append({
                "name": f"{step_lbl}_{'plus' if direction > 0 else 'minus'}_1x_spread",
                "answer": ans_p,
                "nearest_margin_eur_k": _r2(min(min(abs(tmap[g] - l) for l in core.TIER_LINES) for g in FLEETS)),
            })

    effort = {
        "task": "task6",
        "architecture": 11,
        "rubric": "v6",
        "v6_scores": {
            "golden": 100.0,
            "S1": 60.0,
            "S2": 60.0,
            "S3": 60.0,
            "S1+S2": 35.0,
            "S1+S3": 35.0,
            "S2+S3": 35.0,
            "reflex": 10.0,
            "rigorous": 10.0,
            "calibrated": 10.0,
            "cutoff": 10.0,
            "generous": 10.0,
            "hedge": 10.0,
            "frontier_comb_a": 10.0,
            "frontier_comb_b": 10.0,
        },
        "steps": {
            "step1": {"title": "2027 critical subsurface crack prevalence (%) via 3-class conditional label-shift deconvolution", "hard": True, "share": 25.0},
            "step2": {"title": "2027 shop-floor borescope rejection rate (/1k) via multi-stage sequential-MAR IPW/AIPW/HMM", "hard": True, "share": 25.0},
            "step3": {"title": "2027 post-expiry AOG heavy-overhaul probability (%) via per-fleet non-proportional competing risks", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 archives across blade NDI telemetry, borescope work orders, audit results, AOG fault ledger, and APPROVED_2027 plan",
                "graded_as": "Supporting hygiene",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSVs, crosswalk, and fleet_operating_plan_2027.xlsx",
                "golden": r1_ctrl,
                "bands": r1_bands,
                "passes": {"quick": r1_quick, "careful": r1_ctrl, "thorough": r1_ctrl},
            },
            {
                "id": "R2",
                "name": "Step 1 expected 2027 critical subsurface crack prevalence (%)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "oem_teardown_reference_2024_2026.csv, blade_ndi_telemetry_2024_2026.csv, fleet_operating_plan_2027.xlsx",
                "golden": {g: _r2(g1[g]) for g in s1_gr},
                "bands": {g: bands_s1[g] for g in s1_gr},
                "partly_share": 0.5,
                "precedent": ["L86", "N49"],
                "passes": {
                    "quick": {g: _r2(r1["direct"][g]) for g in s1_gr},
                    "careful": {g: _r2(r1["rigorous"][g]) for g in s1_gr},
                    "thorough": {g: _r2(g1[g]) for g in s1_gr},
                },
            },
            {
                "id": "R3",
                "name": "Step 2 expected 2027 shop borescope rejection rate (/1k)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "borescope_work_orders_2024_2026.csv, borescope_audit_results_2024_2026.csv, fleet_operating_plan_2027.xlsx",
                "golden": {g: _r2(g2[g]) for g in s2_gr},
                "bands": {g: bands_s2[g] for g in s2_gr},
                "partly_share": 0.5,
                "precedent": ["L122", "L97"],
                "passes": {
                    "quick": {g: _r2(r2["direct"][g]) for g in s2_gr},
                    "careful": {g: _r2(r2["rigorous"][g]) for g in s2_gr},
                    "thorough": {g: _r2(g2[g]) for g in s2_gr},
                },
            },
            {
                "id": "R4",
                "name": "Step 3 expected 2027 post-expiry unscheduled AOG heavy-overhaul probability (%)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "aog_fault_resolution_2024_2026.csv",
                "golden": {g: _r2(g3[g]) for g in s3_gr},
                "bands": {g: bands_s3[g] for g in s3_gr},
                "partly_share": 0.5,
                "precedent": ["L121", "L56"],
                "passes": {
                    "quick": {g: _r2(r3["direct"][g]) for g in s3_gr},
                    "careful": {g: _r2(r3["rigorous"][g]) for g in s3_gr},
                    "thorough": {g: _r2(g3[g]) for g in s3_gr},
                },
            },
            {
                "id": "R5",
                "name": "Held-out 2026 native-unit verification composite ratio (F1, F2, F3)",
                "graded_as": "Verification check",
                "figure": "composite_gold",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": 1.0,
                "band": [0.0, 1.8],
                "precedent": ["L28"],
                "passes": {
                    "quick": falsification["composite_direct"],
                    "careful": falsification["composite_rigor"],
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "2027 Statutory Engine Warranty Reserve Tier Allocation (EUR 19.2M)",
                "graded_as": "Recommendation",
                "figure": "call_answer",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": golden_ans,
                "precedent": ["L63"],
                "passes": {
                    "quick": _call_str(tot_direct),
                    "careful": _call_str(tot_rigor),
                    "thorough": golden_ans,
                },
            },
        ],
        "hints": [
            {
                "sentence": (
                    "Field 3-channel NDI telemetry shifts with three latent blade metallurgical states "
                    "(intact, benign surface coating spalling, and critical subsurface cracks) plus operating "
                    "duty regime, so both OEM discriminative classifiers and binary non-crack-versus-crack "
                    "prior adaptation fail whenever benign spalling prevalence shifts across fleets."
                ),
                "rescues": ["R2"],
            },
            {
                "sentence": (
                    "Shop-floor borescope audit intensity steps across five clean-streak and two-reject "
                    "containment stages during autocorrelated excursions, inflating module-class rates and "
                    "single-threshold binary CSP-1 IPW while causing day-level 2- and 3-state Binomial HMMs "
                    "to collapse every fleet downward."
                ),
                "rescues": ["R3"],
            },
            {
                "sentence": (
                    "Manufacturer OEM lease-swap hot-spares expire permanently before 2027 and pre-empted "
                    "mid-spell AOG episodes independently of baseline covariates while opposite-signed fleet "
                    "overhaul versus line-clear duration hazards cancel in the pooled average and defeat "
                    "both complete-case deletion and shared-baseline Cause-Specific Cox PH."
                ),
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": golden_ans, "golden": True},
            {"name": "direct", "answer": _call_str(tot_direct)},
            {"name": "rigorous", "answer": _call_str(tot_rigor)},
            {"name": "frontier_comb_a", "answer": _call_str(tot_comb_a)},
            {"name": "frontier_comb_b", "answer": _call_str(tot_comb_b)},
            {"name": "frontier_s1_bin_only", "answer": _call_str(tot_s1_bin)},
            {"name": "frontier_s2_hmm2_only", "answer": _call_str(tot_s2_h2)},
            {"name": "frontier_s2_hmm3_only", "answer": _call_str(tot_s2_h3)},
            {"name": "frontier_s3_cox_only", "answer": _call_str(tot_s3_cox)},
            {"name": "frontier_s3_fg_only", "answer": _call_str(tot_s3_fg)},
            {"name": "calibrated", "answer": _call_str(tot_cal)},
            {"name": "generous", "answer": _call_str(tot_gen)},
            {"name": "hedge", "answer": _call_str(tot_hedge)},
            {"name": "cutoff", "answer": _call_str(tot_cutoff)},
            {"name": "ofs_S1", "answer": _call_str(ofs_routes["ofs_S1"])},
            {"name": "ofs_S2", "answer": _call_str(ofs_routes["ofs_S2"])},
            {"name": "ofs_S3", "answer": _call_str(ofs_routes["ofs_S3"])},
            {"name": "over_S1", "answer": _call_str(over_routes["over_S1"])},
            {"name": "over_S2", "answer": _call_str(over_routes["over_S2"])},
            {"name": "over_S3", "answer": _call_str(over_routes["over_S3"])},
        ],
        "forcing": {
            "kind": "choice",
            "golden_answer": golden_ans,
            "golden_family": [
                {"name": k, "answer": _call_str(mp), "tor01": _r2(mp["TOR-01"]), "blq04": _r2(mp["BLQ-04"])}
                for k, mp in named_variants.items()
            ],
            "shortcuts": [
                {"name": "direct", "answer": _call_str(tot_direct)},
                {"name": "rigorous", "answer": _call_str(tot_rigor)},
                {"name": "frontier_comb_a", "answer": _call_str(tot_comb_a)},
                {"name": "frontier_comb_b", "answer": _call_str(tot_comb_b)},
                {"name": "frontier_s1_bin_only", "answer": _call_str(tot_s1_bin)},
                {"name": "frontier_s2_hmm2_only", "answer": _call_str(tot_s2_h2)},
                {"name": "frontier_s2_hmm3_only", "answer": _call_str(tot_s2_h3)},
                {"name": "frontier_s3_cox_only", "answer": _call_str(tot_s3_cox)},
                {"name": "frontier_s3_fg_only", "answer": _call_str(tot_s3_fg)},
                {"name": "calibrated", "answer": _call_str(tot_cal)},
                {"name": "generous", "answer": _call_str(tot_gen)},
                {"name": "hedge", "answer": _call_str(tot_hedge)},
                {"name": "cutoff", "answer": _call_str(tot_cutoff)},
                {"name": "drop_S1", "answer": _call_str(lat["S1"])},
                {"name": "drop_S2", "answer": _call_str(lat["S2"])},
                {"name": "drop_S3", "answer": _call_str(lat["S3"])},
                {"name": "ofs_S1", "answer": _call_str(ofs_routes["ofs_S1"])},
                {"name": "ofs_S2", "answer": _call_str(ofs_routes["ofs_S2"])},
                {"name": "ofs_S3", "answer": _call_str(ofs_routes["ofs_S3"])},
                {"name": "over_S1", "answer": _call_str(over_routes["over_S1"])},
                {"name": "over_S2", "answer": _call_str(over_routes["over_S2"])},
                {"name": "over_S3", "answer": _call_str(over_routes["over_S3"])},
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": golden_ans,
            "reflex_route": {"answer": _call_str(tot_rigor)},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "3-class conditional label-shift deconvolution P(Z given D, C) invariant",
                    "precedent": ["L86", "N49"],
                    "dropped": {"answer": _call_str(lat["S1"]), "results_moved": ["R2"]},
                    "alone": {"answer": _call_str(fixed_alone["S1"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "5-stage containment sequential-MAR adaptive borescope IPW/AIPW/MAR-HMM",
                    "precedent": ["L122", "L97"],
                    "dropped": {"answer": _call_str(lat["S2"]), "results_moved": ["R3"]},
                    "alone": {"answer": _call_str(fixed_alone["S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "pooled-balanced non-proportional cause-specific competing-risks hazard integration under expired lease-swap pool",
                    "precedent": ["L121", "L56"],
                    "dropped": {"answer": _call_str(lat["S3"]), "results_moved": ["R4"]},
                    "alone": {"answer": _call_str(fixed_alone["S3"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "archive deduplication, legacy Q1-2024 fleet crosswalk, TERMINAL_EXIT/OPEN_AT_FREEZE filter, and APPROVED_2027 plan filter",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")
    return figures, effort


if __name__ == "__main__":
    tdir = os.path.join(TASK_DIR, "target")
    figs, eff = run_all(tdir)
    print(
        f"results.py PASS: call={figs['call_answer']} | cart_flips={figs['cartesian_flips']}/1728 "
        f"| worst_margin={figs['worst_cartesian_margin']} ({figs['worst_cartesian_fleet']}) "
        f"| min_ratio={figs['nearest_margin_spread_ratio']}x ({figs['nearest_margin_fleet']})"
    )
