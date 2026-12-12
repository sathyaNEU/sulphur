#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 16): Read strictly from task6/target/ archives
(never calling core.gen_*), clean all Layer-1 anomalies, fit all three independent golden
models, all 36 honest family variants (12/step), all 1,728 Cartesian crosses, shortcut/run
routes, and chronological 2025 falsification suite F1-F3, then emit task6/generator/figures.json
and task6/generator/effort.json.
"""
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402
import world as WD   # noqa: E402

START_DATE = dt.date(2023, 1, 1)
START_UTC = dt.datetime(2023, 1, 1, 0, 0, 0)
F = WD.FILES
STREAMS = WD.STREAMS

S1_VARIANT_NAMES = [
    "Normal variance-component MLE (32,000-spear barge limit)",
    "Normal variance-component MLE (infinite-support tau_g limit)",
    "Restricted maximum likelihood (REML)",
    "Weighted least-squares MoM variance regression on 1/v",
    "Ordinary least-squares MoM variance regression on 1/v",
    "Student-t variance-component MLE (df=25)",
    "Student-t variance-component MLE (df=40)",
    "Huber robust variance-component M-estimator",
    "Normal MLE excluding single-spear v=1 lots",
    "Normal MLE on 2023-2024 training window only",
    "Normal MLE on 2024-2025 recent window only",
    "Normal MLE with 0.2% two-sided tail trimming",
]

S2_VARIANT_NAMES = [
    "Left-truncated LogNormal renewal MLE",
    "Left-truncated Gamma renewal MLE",
    "Left-truncated Inverse-Gaussian renewal MLE",
    "Left-truncated Log-Logistic renewal MLE",
    "Left-truncated Weibull renewal MLE",
    "L2-regularized LogNormal renewal MLE (reg=0.05)",
    "LogNormal renewal MLE on 2023-2024 windows only",
    "LogNormal renewal MLE on 2024-2025 windows only",
    "LogNormal renewal MLE excluding L=12h regime",
    "LogNormal renewal MLE on even-indexed windows",
    "LogNormal renewal MLE with 0.5% spell-duration trim",
    "Joint Poisson-count plus excess-rate GMM",
]

S3_VARIANT_NAMES = [
    "3-stratum NNLS at (1300, 1600) kg/m3 with annual Fourier",
    "3-stratum unconstrained OLS at (1300, 1600) kg/m3",
    "3-stratum Huber M-regression at (1300, 1600) kg/m3",
    "3-stratum Ridge regression (lambda=25)",
    "3 empirical density-tertile bins NNLS",
    "4 empirical density-quartile bins NNLS",
    "5 empirical density-quintile bins NNLS",
    "6 empirical density-sextile bins NNLS",
    "Continuous single-peak Gaussian density kernel",
    "Smooth normalized 3-center RBF density basis (no cuts)",
    "3-stratum NNLS without annual Fourier terms",
    "3-stratum NNLS on 2023-2024 training days only",
]


def _parse_date(s):
    s = s.strip()
    if "." in s:
        return dt.datetime.strptime(s, "%d.%m.%Y").date()
    return dt.datetime.strptime(s, "%Y-%m-%d").date()


def _parse_utc(s):
    return dt.datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%SZ")


def _band_with_floor(gold_val, fam_vals):
    lo = min(min(fam_vals), gold_val * 0.97)
    hi = max(max(fam_vals), gold_val * 1.03)
    # Match corelib 10% expansion margin beyond family min/max around golden
    lo_c = min(gold_val * 0.97, gold_val - 1.10 * max(0.0, gold_val - min(fam_vals)))
    hi_c = max(gold_val * 1.03, gold_val + 1.10 * max(0.0, max(fam_vals) - gold_val))
    return [round(float(min(lo, lo_c)), 4), round(float(max(hi, hi_c)), 4)]


def load_from_target(target_dir=TARGET_DIR):
    cleaning = {}

    # 0. Ratified 2026 schedule
    sched_raw = 0
    sched_ratified = {}
    sched_prelim = {}
    with open(os.path.join(target_dir, F["schedule_2026"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sched_raw += 1
            st = row["stream_name"].strip()
            rec = {
                "site": row["site"].strip(),
                "silo": row["silo_unit"].strip(),
                "ratified_date": row["ratified_date"].strip(),
                "planned_kt_2026": float(row["planned_volume_kt_2026"]),
                "cache_ttl_hours": float(row["cache_ttl_hours"]),
                "commercial_lot_tonnes": float(row["commercial_lot_tonnes"]),
                "impurity_threshold": float(row["impurity_threshold"]),
            }
            if row["revision_status"].strip() == "RATIFIED":
                sched_ratified[st] = rec
            else:
                sched_prelim[st] = rec
    cleaning["schedule_raw_rows"] = sched_raw
    cleaning["schedule_ratified_rows"] = len(sched_ratified)
    cleaning["schedule_prelim_excluded"] = len(sched_prelim)

    # 1. Step 1: lot_impurity_assays + field_sampling_logs
    assays_raw = 0
    assay_by_lot = {}
    with open(os.path.join(target_dir, F["lot_assays"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            assays_raw += 1
            lid = row["lot_id"].strip()
            if lid in assay_by_lot:
                continue
            assay_by_lot[lid] = (
                row["stream_name"].strip(),
                (_parse_date(row["assay_date"]) - START_DATE).days,
                float(row["impurity_index"]),
            )
    cleaning["assays_raw_rows"] = assays_raw
    cleaning["assays_unique_lots"] = len(assay_by_lot)
    cleaning["assays_dups_removed"] = assays_raw - len(assay_by_lot)

    samp_raw = 0
    fi_date_rows = 0
    samp_by_lot = {}
    with open(os.path.join(target_dir, F["sampling_logs"]), encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            samp_raw += 1
            lid = row["lot_id"].strip()
            if "." in row["sample_date"]:
                fi_date_rows += 1
            if lid in samp_by_lot:
                continue
            samp_by_lot[lid] = int(row["probe_spears"].strip())
    cleaning["sampling_raw_rows"] = samp_raw
    cleaning["sampling_unique_lots"] = len(samp_by_lot)
    cleaning["sampling_dups_removed"] = samp_raw - len(samp_by_lot)
    cleaning["sampling_fi_date_rows"] = fi_date_rows

    s1_buf = {s: {"y": [], "v": [], "days": []} for s in STREAMS}
    for lid, (st, day_i, yv) in assay_by_lot.items():
        vv = samp_by_lot[lid]
        s1_buf[st]["y"].append(yv)
        s1_buf[st]["v"].append(float(vv))
        s1_buf[st]["days"].append(day_i)
    s1_data = {
        s: {
            "y": np.array(s1_buf[s]["y"], dtype=float),
            "v": np.array(s1_buf[s]["v"], dtype=float),
            "days": np.array(s1_buf[s]["days"], dtype=int),
        }
        for s in STREAMS
    }

    # 2. Step 2: controller_cache_config_history + controller_fallback_spells
    cfg_rows_by_s = {s: [] for s in STREAMS}
    cfg_raw = 0
    with open(os.path.join(target_dir, F["cache_cfg"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cfg_raw += 1
            st = row["stream_name"].strip()
            cfg_rows_by_s[st].append((
                _parse_utc(row["window_start_utc"]),
                _parse_utc(row["window_end_utc"]),
                float(row["operating_hours"]),
                float(row["cache_ttl_hours"]),
            ))
    for s in STREAMS:
        cfg_rows_by_s[s].sort(key=lambda x: x[0])
    cleaning["cache_cfg_rows"] = cfg_raw

    sp_raw = 0
    seen_sp = set()
    sp_by_s = {s: [] for s in STREAMS}
    with open(os.path.join(target_dir, F["fallback"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sp_raw += 1
            sid = row["spell_id"].strip()
            if sid in seen_sp:
                continue
            seen_sp.add(sid)
            sp_by_s[row["stream_name"].strip()].append((
                _parse_utc(row["spell_start_utc"]),
                float(row["fallback_hours"]),
            ))
    cleaning["fallback_raw_rows"] = sp_raw
    cleaning["fallback_unique_spells"] = len(seen_sp)
    cleaning["fallback_dups_removed"] = sp_raw - len(seen_sp)

    s2_data = {}
    for s in STREAMS:
        cfgs = cfg_rows_by_s[s]
        n_win = len(cfgs)
        starts = np.array([(c[0] - START_UTC).total_seconds() for c in cfgs])
        ends = np.array([(c[1] - START_UTC).total_seconds() for c in cfgs])
        win_hrs = np.array([c[2] for c in cfgs], dtype=float)
        L_win = np.array([c[3] for c in cfgs], dtype=float)
        win_N = np.zeros(n_win, dtype=int)
        win_Wsum = np.zeros(n_win, dtype=float)
        W_list, Lsp_list, wsp_list = [], [], []
        for ts, wv in sp_by_s[s]:
            sec = (ts - START_UTC).total_seconds()
            p = int(np.searchsorted(ends, sec, side="right"))
            if p >= n_win:
                p = n_win - 1
            assert starts[p] <= sec <= ends[p], f"Spell out of window for {s}"
            win_N[p] += 1
            win_Wsum[p] += wv
            W_list.append(wv)
            Lsp_list.append(L_win[p])
            wsp_list.append(p)
        win_split = int(round(n_win * WD.DAY_SPLIT / WD.N_DAYS))
        s2_data[s] = {
            "L_win": L_win,
            "win_hrs": win_hrs,
            "win_N": win_N,
            "win_Wsum": win_Wsum,
            "W": np.array(W_list, dtype=float),
            "L_sp": np.array(Lsp_list, dtype=float),
            "win_sp": np.array(wsp_list, dtype=int),
            "win_split": win_split,
            "L_2026": sched_ratified[s]["cache_ttl_hours"],
        }

    # 3. Step 3: silo_discharge_quality + kiln_discharge_batches + quarry_2026_bench_assays
    silo_raw = 0
    seen_silo = set()
    y_by_s = {s: np.zeros(WD.N_DAYS, dtype=float) for s in STREAMS}
    bppm_by_s = {s: np.zeros(WD.N_DAYS, dtype=float) for s in STREAMS}
    brho_by_s = {s: np.zeros(WD.N_DAYS, dtype=float) for s in STREAMS}
    with open(os.path.join(target_dir, F["silo_daily"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            silo_raw += 1
            did = row["discharge_day_id"].strip()
            if did in seen_silo:
                continue
            seen_silo.add(did)
            st = row["stream_name"].strip()
            di = (_parse_date(row["production_date"]) - START_DATE).days
            y_by_s[st][di] = float(row["chute_offgrade_per_1000kt"])
            bppm_by_s[st][di] = float(row["daily_bulk_contaminant_ppm"])
            brho_by_s[st][di] = float(row["daily_bulk_density_kg_m3"])
    cleaning["silo_raw_rows"] = silo_raw
    cleaning["silo_unique_days"] = len(seen_silo)
    cleaning["silo_dups_removed"] = silo_raw - len(seen_silo)

    batch_raw = 0
    seen_batch = set()
    b_buf = {s: {"day": [], "rho": [], "ppm": []} for s in STREAMS}
    with open(os.path.join(target_dir, F["kiln_batches"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            batch_raw += 1
            bid = row["batch_id"].strip()
            if bid in seen_batch:
                continue
            seen_batch.add(bid)
            st = row["stream_name"].strip()
            di = (_parse_date(row["production_date"]) - START_DATE).days
            b_buf[st]["day"].append(di)
            b_buf[st]["rho"].append(float(row["batch_density_kg_m3"]))
            b_buf[st]["ppm"].append(float(row["batch_contaminant_ppm"]))
    cleaning["kiln_raw_rows"] = batch_raw
    cleaning["kiln_unique_batches"] = len(seen_batch)
    cleaning["kiln_dups_removed"] = batch_raw - len(seen_batch)

    q26_raw = 0
    q_buf = {s: {"rho": [], "ppm": []} for s in STREAMS}
    with open(os.path.join(target_dir, F["quarry_2026"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            q26_raw += 1
            st = row["stream_name"].strip()
            q_buf[st]["rho"].append(float(row["bulk_density_kg_m3"]))
            q_buf[st]["ppm"].append(float(row["contaminant_ppm"]))
    cleaning["quarry_2026_cores"] = q26_raw

    s3_data = {}
    for s in STREAMS:
        s3_data[s] = {
            "b_day": np.array(b_buf[s]["day"], dtype=int),
            "b_rho": np.array(b_buf[s]["rho"], dtype=float),
            "b_ppm": np.array(b_buf[s]["ppm"], dtype=float),
            "y_day": y_by_s[s],
            "bulk_ppm": bppm_by_s[s],
            "bulk_rho": brho_by_s[s],
            "p26_rho": np.array(q_buf[s]["rho"], dtype=float),
            "p26_ppm": np.array(q_buf[s]["ppm"], dtype=float),
        }

    return s1_data, s2_data, s3_data, sched_ratified, sched_prelim, cleaning


def _call_str(dials_map):
    by_dial = {d: [] for d in reversed(WD.DIALS)}
    for s in STREAMS:
        by_dial[dials_map[s]].append(s)
    parts = [f"{d}: {', '.join(by_dial[d])}" for d in reversed(WD.DIALS) if by_dial[d]]
    return "; ".join(parts)


def compute_all(target_dir=TARGET_DIR):
    s1_data, s2_data, s3_data, sched_rat, sched_pre, cleaning = load_from_target(target_dir)

    r1_g, r1_fam, r1_rt, f1_rmse, p1 = CORE.run_step1(s1_data)
    r2_g, r2_fam, r2_rt, f2_rmse, p2 = CORE.run_step2(s2_data)
    r3_g, r3_fam, r3_rt, f3_rmse, r2_s3_gold, r2_s3_bulk = CORE.run_step3(s3_data)

    # Also compute Step 1 mean-slope diagnostic on probe_spears (verifying zero mean shift) and Step 3 marginal stats
    s1_diag, s3_diag, s3_weights = {}, {}, {}
    for s in STREAMS:
        y, v = s1_data[s]["y"], s1_data[s]["v"]
        mu_h, tau_h, sig_h = p1[s]
        b_mean = np.linalg.lstsq(np.column_stack([np.ones_like(v), v]), y, rcond=None)[0]
        res_m = y - (b_mean[0] + b_mean[1] * v)
        se_b1 = float(np.sqrt(np.sum(res_m ** 2) / (len(y) - 2) / np.sum((v - np.mean(v)) ** 2)))
        s1_diag[s] = {
            "mu_hat": round(float(mu_h), 4),
            "tau_hat": round(float(tau_h), 4),
            "sigma_hat": round(float(sig_h), 4),
            "icc": round(float(tau_h ** 2 / (tau_h ** 2 + sig_h ** 2)), 4),
            "mean_slope_on_spears": round(float(b_mean[1]), 5),
            "mean_slope_t": round(float(b_mean[1] / se_b1), 2),
            "emp_var_v1": round(float(np.var(y[v == 1.0], ddof=1)), 3),
            "emp_var_v8": round(float(np.var(y[v == 8.0], ddof=1)), 3),
        }

        d3 = s3_data[s]
        _, b3, _ = CORE._fit_s3_layer(d3, 0, WD.N_DAYS, cuts=WD.RHO_CUTS, method="nnls")
        s3_weights[s] = {
            "intercept": round(float(b3[0]), 3),
            "beta_light": round(float(b3[1]), 4),
            "beta_mid": round(float(b3[2]), 4),
            "beta_dense": round(float(b3[3]), 4),
            "sin_annual": round(float(b3[4]), 3),
            "cos_annual": round(float(b3[5]), 3),
            "r2_stratified": round(float(r2_s3_gold[s]), 4),
            "r2_bulk_only": round(float(r2_s3_bulk[s]), 4),
        }
        s3_diag[s] = {
            "hist_ppm_mean": round(float(np.mean(d3["b_ppm"])), 3),
            "hist_ppm_sd": round(float(np.std(d3["b_ppm"])), 3),
            "plan26_ppm_mean": round(float(np.mean(d3["p26_ppm"])), 3),
            "plan26_ppm_sd": round(float(np.std(d3["p26_ppm"])), 3),
            "hist_rho_mean": round(float(np.mean(d3["b_rho"])), 2),
            "hist_rho_sd": round(float(np.std(d3["b_rho"])), 2),
            "plan26_rho_mean": round(float(np.mean(d3["p26_rho"])), 2),
            "plan26_rho_sd": round(float(np.std(d3["p26_rho"])), 2),
            "hist_corr_rho_ppm": round(float(np.corrcoef(d3["b_rho"], d3["b_ppm"])[0, 1]), 4),
            "plan26_corr_rho_ppm": round(float(np.corrcoef(d3["p26_rho"], d3["p26_ppm"])[0, 1]), 4),
        }

    def combine(m1, m2, m3):
        return {s: WD.W1 * m1[s] + WD.W2 * m2[s] + WD.W3 * m3[s] for s in STREAMS}

    gold_E = combine(r1_g, r2_g, r3_g)
    gold_dials = {s: CORE.dial_of(gold_E[s]) for s in STREAMS}

    # Cartesian 12x12x12 = 1,728 crosses
    cart_flips, worst_margin, worst_stream = 0, 1e9, ""
    per_stream_worst = {s: 1e9 for s in STREAMS}
    for i in range(12):
        for j in range(12):
            for k in range(12):
                for s in STREAMS:
                    ev = WD.W1 * r1_fam[s][i] + WD.W2 * r2_fam[s][j] + WD.W3 * r3_fam[s][k]
                    if CORE.dial_of(ev) != gold_dials[s]:
                        cart_flips += 1
                    md = min(abs(ev - ln) for ln in WD.LINES)
                    if md < per_stream_worst[s]:
                        per_stream_worst[s] = md
                    if md < worst_margin:
                        worst_margin, worst_stream = md, s

    # Superseded PRELIMINARY schedule counterfactual (sanity check: flat 6.0h TTL flips Dolomite Gravel!)
    r2_prelim = {}
    for s in STREAMS:
        d = s2_data[s]
        r2_prelim[s] = CORE._fit_s2_renewal(
            d["L_win"], d["win_hrs"], d["win_N"], d["W"], d["L_sp"], sched_pre[s]["cache_ttl_hours"]
        )[0]
    prelim_E = combine(r1_g, r2_prelim, r3_g)

    # Routes
    routes_E = {
        "golden":     gold_E,
        "direct":     combine(r1_rt["direct"], r2_rt["direct"], r3_rt["direct"]),
        "rigorous":   combine(r1_rt["rigorous"], r2_rt["rigorous"], r3_rt["rigorous"]),
        "calibrated": combine(r1_rt["calibrated"], r2_rt["calibrated"], r3_rt["calibrated"]),
        "cutoff":     combine(r1_rt["cutoff"], r2_rt["cutoff"], r3_rt["cutoff"]),
        "generous":   combine(r1_rt["generous"], r2_rt["generous"], r3_rt["generous"]),
        "hedge":      combine(r1_rt["hedge"], r2_rt["hedge"], r3_rt["hedge"]),
        "drop_S1":    combine(r1_rt["rigorous"], r2_g, r3_g),
        "drop_S2":    combine(r1_g, r2_rt["rigorous"], r3_g),
        "drop_S3":    combine(r1_g, r2_g, r3_rt["rigorous"]),
        "drop_S1_S2": combine(r1_rt["rigorous"], r2_rt["rigorous"], r3_g),
        "drop_S1_S3": combine(r1_rt["rigorous"], r2_g, r3_rt["rigorous"]),
        "drop_S2_S3": combine(r1_g, r2_rt["rigorous"], r3_rt["rigorous"]),
        "fix_S1":     combine(r1_g, r2_rt["rigorous"], r3_rt["rigorous"]),
        "fix_S2":     combine(r1_rt["rigorous"], r2_g, r3_rt["rigorous"]),
        "fix_S3":     combine(r1_rt["rigorous"], r2_rt["rigorous"], r3_g),
        "one_fact_S1": combine(r1_rt["pooled_icc"], r2_g, r3_g),
        "one_fact_S2": combine(r1_g, r2_rt["untruncated"], r3_g),
        "one_fact_S3": combine(r1_g, r2_g, r3_rt["pooled_layers"]),
        "prelim_sched": prelim_E,
    }
    routes_out = {}
    for rk, emap in routes_E.items():
        dmap = {s: CORE.dial_of(emap[s]) for s in STREAMS}
        routes_out[rk] = {
            "exposure_eur_kt": {s: round(float(emap[s]), 4) for s in STREAMS},
            "dials": dmap,
            "call_summary": _call_str(dmap),
            "matches_golden": (dmap == gold_dials),
        }

    # Per-stream summary dictionary
    streams_out = {}
    for s in STREAMS:
        lam_1k, th2, nll2 = p2[s]
        b1 = _band_with_floor(r1_g[s], r1_fam[s])
        b2 = _band_with_floor(r2_g[s], r2_fam[s])
        b3 = _band_with_floor(r3_g[s], r3_fam[s])
        e_val = gold_E[s]
        nearest_line = min(WD.LINES, key=lambda ln: abs(e_val - ln))
        margin = abs(e_val - nearest_line)
        streams_out[s] = {
            "site": WD.STREAM_META[s]["site"],
            "silo": WD.STREAM_META[s]["silo"],
            "planned_kt_2026": WD.STREAM_META[s]["planned_kt_2026"],
            "ratified_ttl_2026_h": sched_rat[s]["cache_ttl_hours"],
            "s1_golden": round(float(r1_g[s]), 4),
            "s1_band": b1,
            "s1_fam_min": round(float(min(r1_fam[s])), 4),
            "s1_fam_max": round(float(max(r1_fam[s])), 4),
            "s1_emp": round(float(r1_rt["direct"][s]), 4),
            "s1_boot": round(float(r1_rt["rigorous"][s]), 4),
            "s1_v8": round(float(r1_rt["v8_only"][s]), 4),
            "s1_pooled_icc": round(float(r1_rt["pooled_icc"][s]), 4),
            "s1_params": s1_diag[s],
            "s2_golden": round(float(r2_g[s]), 4),
            "s2_band": b2,
            "s2_fam_min": round(float(min(r2_fam[s])), 4),
            "s2_fam_max": round(float(max(r2_fam[s])), 4),
            "s2_raw": round(float(r2_rt["direct"][s]), 4),
            "s2_linear": round(float(r2_rt["rigorous"][s]), 4),
            "s2_log_linear": round(float(r2_rt["log_linear"][s]), 4),
            "s2_untruncated": round(float(r2_rt["untruncated"][s]), 4),
            "s2_nearest_L": round(float(r2_rt["cutoff"][s]), 4),
            "s2_params": {
                "lambda_per_1000h": round(float(lam_1k), 4),
                "mu_log_D": round(float(th2[0]), 4),
                "sigma_log_D": round(float(math.exp(float(th2[1]))), 4),
                "nll": round(float(nll2), 3),
                "observed_spells": int(len(s2_data[s]["W"])),
                "analyzer_hours": round(float(np.sum(s2_data[s]["win_hrs"])), 1),
            },
            "s3_golden": round(float(r3_g[s]), 4),
            "s3_band": b3,
            "s3_fam_min": round(float(min(r3_fam[s])), 4),
            "s3_fam_max": round(float(max(r3_fam[s])), 4),
            "s3_raw_mean": round(float(r3_rt["direct"][s]), 4),
            "s3_bulk_ols": round(float(r3_rt["rigorous"][s]), 4),
            "s3_bulk_plus_rho": round(float(r3_rt["bulk_plus_rho"][s]), 4),
            "s3_pooled_layers": round(float(r3_rt["pooled_layers"][s]), 4),
            "s3_params": s3_weights[s],
            "s3_marginals": s3_diag[s],
            "comp1_eur_kt": round(float(WD.W1 * r1_g[s]), 4),
            "comp2_eur_kt": round(float(WD.W2 * r2_g[s]), 4),
            "comp3_eur_kt": round(float(WD.W3 * r3_g[s]), 4),
            "composite_E_eur_kt": round(float(e_val), 4),
            "dial_2026": gold_dials[s],
            "dial_eur_kt": WD.DIAL_EUR[gold_dials[s]],
            "nearest_boundary_eur_kt": nearest_line,
            "boundary_margin_eur_kt": round(float(margin), 4),
            "cartesian_worst_margin_eur_kt": round(float(per_stream_worst[s]), 4),
        }

    # Falsification summary
    def _ratio(k1, k2, k3):
        return round(float((f1_rmse[k1] / f1_rmse["golden"] + f2_rmse[k2] / f2_rmse["golden"] + f3_rmse[k3] / f3_rmse["golden"]) / 3.0), 3)

    falsification = {
        "F1_2025_v8_rmse_per_1k": {k: round(float(v), 4) for k, v in f1_rmse.items()},
        "F2_2025_L4_rmse_per_1kh": {k: round(float(v), 4) for k, v in f2_rmse.items()},
        "F3_2025_divlayer_rmse_per_1k": {k: round(float(v), 4) for k, v in f3_rmse.items()},
        "composite_ratios": {
            "golden": 1.0,
            "direct": _ratio("direct", "direct", "direct"),
            "rigorous": _ratio("rigorous", "rigorous", "rigorous"),
            "one_fact": _ratio("pooled_icc", "untruncated", "pooled_layers"),
            "over": _ratio("over", "over", "over"),
        },
    }

    dial_groups = {
        "EUR 30/kt": [s for s in sorted(STREAMS, key=lambda x: -gold_E[x]) if gold_dials[s] == "EUR 30/kt"],
        "EUR 24/kt": [s for s in sorted(STREAMS, key=lambda x: -gold_E[x]) if gold_dials[s] == "EUR 24/kt"],
        "EUR 18/kt": [s for s in sorted(STREAMS, key=lambda x: -gold_E[x]) if gold_dials[s] == "EUR 18/kt"],
        "EUR 12/kt": [s for s in sorted(STREAMS, key=lambda x: -gold_E[x]) if gold_dials[s] == "EUR 12/kt"],
    }

    s1_graded = ("Feldspar Fines", "Quartz Sand", "Dolomite Gravel")
    s2_graded = ("Dolomite Gravel", "Apatite Concentrate", "Olivine Grit")
    s3_graded = ("Talc Powder", "Olivine Grit", "Apatite Concentrate")

    r1_controls = {
        "assays_unique_lots": cleaning["assays_unique_lots"],
        "fallback_unique_spells": cleaning["fallback_unique_spells"],
        "silo_unique_days": cleaning["silo_unique_days"],
        "kiln_unique_batches": cleaning["kiln_unique_batches"],
        "schedule_ratified_rows": cleaning["schedule_ratified_rows"],
    }
    step1_golden = {s: streams_out[s]["s1_golden"] for s in s1_graded}
    step2_golden = {s: streams_out[s]["s2_golden"] for s in s2_graded}
    step3_golden = {s: streams_out[s]["s3_golden"] for s in s3_graded}
    r5_falsification = {
        "F1": falsification["F1_2025_v8_rmse_per_1k"]["golden"],
        "F2": falsification["F2_2025_L4_rmse_per_1kh"]["golden"],
        "F3": falsification["F3_2025_divlayer_rmse_per_1k"]["golden"],
    }

    figures = {
        "task": "task6",
        "architecture": 16,
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "organization": WD.ORG,
        "spec_name": WD.SPEC_NAME,
        "weights": {"W1": WD.W1, "W2": WD.W2, "W3": WD.W3},
        "boundary_lines_eur_kt": WD.LINES,
        "reference_constants": {
            "rate_basis": 1000,
            "archive_days": WD.N_DAYS,
            "day_split_train": WD.DAY_SPLIT,
            "day_split_test": WD.N_DAYS - WD.DAY_SPLIT,
            "lots_per_stream": int(CORE.N_LOTS_PER_STREAM),
            "quarry_cores_per_stream": 1800,
            "commercial_lot_tonnes": 64,
            "spear_equivalents": int(WD.M_TARGET),
            "impurity_threshold": WD.C_CRIT,
            "density_cuts_kg_m3": list(WD.RHO_CUTS),
            "block_boot_k_barge": 20,
            "block_boot_k_f1": 3,
        },
        "dial_groups": dial_groups,
        "call_summary": _call_str(gold_dials),
        "r1_controls": r1_controls,
        "step1_golden": step1_golden,
        "step2_golden": step2_golden,
        "step3_golden": step3_golden,
        "r5_falsification": r5_falsification,
        "cartesian_check": {
            "total_crosses": 1728,
            "flips": cart_flips,
            "worst_margin_eur_kt": round(float(worst_margin), 4),
            "worst_stream": worst_stream,
        },
        "cleaning": cleaning,
        "streams": streams_out,
        "variants_s1": [
            {"name": nm, "values": {s: round(float(r1_fam[s][idx]), 4) for s in STREAMS}}
            for idx, nm in enumerate(S1_VARIANT_NAMES)
        ],
        "variants_s2": [
            {"name": nm, "values": {s: round(float(r2_fam[s][idx]), 4) for s in STREAMS}}
            for idx, nm in enumerate(S2_VARIANT_NAMES)
        ],
        "variants_s3": [
            {"name": nm, "values": {s: round(float(r3_fam[s][idx]), 4) for s in STREAMS}}
            for idx, nm in enumerate(S3_VARIANT_NAMES)
        ],
        "routes": routes_out,
        "falsification": falsification,
    }

    def _tight(v):
        return [round(float(v * 0.9985), 4), round(float(v * 1.0015), 4)]

    # Forcing family (36 single-step variants, all filing golden dial vector)
    forcing_family = []
    for idx, nm in enumerate(S1_VARIANT_NAMES):
        ep = {s: WD.W1 * r1_fam[s][idx] + WD.W2 * r2_g[s] + WD.W3 * r3_g[s] for s in STREAMS}
        dp = {s: CORE.dial_of(ep[s]) for s in STREAMS}
        forcing_family.append({
            "name": f"S1_V{idx + 1}: {nm}",
            "answer": _call_str(dp),
            "min_margin": round(float(min(min(abs(ep[s] - ln) for ln in WD.LINES) for s in STREAMS)), 3),
        })
    for idx, nm in enumerate(S2_VARIANT_NAMES):
        ep = {s: WD.W1 * r1_g[s] + WD.W2 * r2_fam[s][idx] + WD.W3 * r3_g[s] for s in STREAMS}
        dp = {s: CORE.dial_of(ep[s]) for s in STREAMS}
        forcing_family.append({
            "name": f"S2_V{idx + 1}: {nm}",
            "answer": _call_str(dp),
            "min_margin": round(float(min(min(abs(ep[s] - ln) for ln in WD.LINES) for s in STREAMS)), 3),
        })
    for idx, nm in enumerate(S3_VARIANT_NAMES):
        ep = {s: WD.W1 * r1_g[s] + WD.W2 * r2_g[s] + WD.W3 * r3_fam[s][idx] for s in STREAMS}
        dp = {s: CORE.dial_of(ep[s]) for s in STREAMS}
        forcing_family.append({
            "name": f"S3_V{idx + 1}: {nm}",
            "answer": _call_str(dp),
            "min_margin": round(float(min(min(abs(ep[s] - ln) for ln in WD.LINES) for s in STREAMS)), 3),
        })

    forcing_shortcuts = [
        {"name": rk, "answer": routes_out[rk]["call_summary"]}
        for rk in (
            "direct", "rigorous", "calibrated", "cutoff", "generous", "hedge",
            "drop_S1", "drop_S2", "drop_S3",
            "one_fact_S1", "one_fact_S2", "one_fact_S3",
        )
    ]

    pert = []
    for label, scale_idx, mult in [
        ("W1_minus_10pct", 1, 0.90), ("W1_plus_10pct", 1, 1.10),
        ("W2_minus_10pct", 2, 0.90), ("W2_plus_10pct", 2, 1.10),
        ("W3_minus_10pct", 3, 0.90), ("W3_plus_10pct", 3, 1.10),
    ]:
        w1p = WD.W1 * (mult if scale_idx == 1 else 1.0)
        w2p = WD.W2 * (mult if scale_idx == 2 else 1.0)
        w3p = WD.W3 * (mult if scale_idx == 3 else 1.0)
        ep = {s: w1p * r1_g[s] + w2p * r2_g[s] + w3p * r3_g[s] for s in STREAMS}
        dp = {s: CORE.dial_of(ep[s]) for s in STREAMS}
        pert.append({
            "input": label,
            "answer": _call_str(dp),
            "min_threshold_margin_eur_kt": round(float(min(min(abs(ep[s] - ln) for ln in WD.LINES) for s in STREAMS)), 3),
        })

    effort = {
        "rubric": "v6",
        "core_prices": {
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
        },
        "steps": {
            "step1": {
                "title": "Commercial 64-tonne barge-lot impurity rejection rates (> 14.0 per 1,000 lots)",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "Expected 2026 stale-certificate fallback hours (per 1,000 analyzer operating hours)",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "Expected 2026 silo-chute off-grade discharge rates (per 1,000 kt)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed Jan 2023 - Sep 2025 Pohjola operating archives and ratified 2026 schedule",
                "graded_as": "Ungraded (hygiene)",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSVs and operating_schedule_2026.csv",
                "golden": r1_controls,
                "bands": {
                    "assays_unique_lots": _tight(cleaning["assays_unique_lots"]),
                    "fallback_unique_spells": _tight(cleaning["fallback_unique_spells"]),
                    "silo_unique_days": _tight(cleaning["silo_unique_days"]),
                    "kiln_unique_batches": _tight(cleaning["kiln_unique_batches"]),
                    "schedule_ratified_rows": [6.0, 6.0],
                },
                "passes": {
                    "quick": {
                        "assays_unique_lots": cleaning["assays_raw_rows"],
                        "fallback_unique_spells": cleaning["fallback_raw_rows"],
                        "silo_unique_days": cleaning["silo_raw_rows"],
                        "kiln_unique_batches": cleaning["kiln_raw_rows"],
                        "schedule_ratified_rows": cleaning["schedule_raw_rows"],
                    },
                    "careful": r1_controls,
                    "thorough": r1_controls,
                },
            },
            {
                "id": "R2",
                "name": "Per-stream expected 2026 true 64-tonne barge-lot impurity rejection rates (> 14.0 per 1,000 lots)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_golden",
                "depends": ["R1"],
                "independent": "lot_impurity_assays_2023_2025.csv and field_sampling_logs_2023_2025.csv",
                "golden": step1_golden,
                "bands": {s: streams_out[s]["s1_band"] for s in s1_graded},
                "precedent": ["L135"],
                "passes": {
                    "quick": {s: streams_out[s]["s1_emp"] for s in s1_graded},
                    "careful": {s: streams_out[s]["s1_boot"] for s in s1_graded},
                    "thorough": step1_golden,
                },
            },
            {
                "id": "R3",
                "name": "Per-stream expected 2026 stale-certificate fallback hours (per 1,000 analyzer operating hours)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_golden",
                "depends": ["R1"],
                "independent": "controller_fallback_spells_2023_2025.csv, controller_cache_config_history_2023_2025.csv, and operating_schedule_2026.csv",
                "golden": step2_golden,
                "bands": {s: streams_out[s]["s2_band"] for s in s2_graded},
                "precedent": ["L39", "L138"],
                "passes": {
                    "quick": {s: streams_out[s]["s2_raw"] for s in s2_graded},
                    "careful": {s: streams_out[s]["s2_linear"] for s in s2_graded},
                    "thorough": step2_golden,
                },
            },
            {
                "id": "R4",
                "name": "Per-stream expected 2026 silo-chute off-grade discharge rates (per 1,000 kt)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_golden",
                "depends": ["R1"],
                "independent": "silo_discharge_quality_2023_2025.csv, kiln_discharge_batches_2023_2025.csv, and quarry_2026_bench_assays.csv",
                "golden": step3_golden,
                "bands": {s: streams_out[s]["s3_band"] for s in s3_graded},
                "precedent": ["L136", "L141"],
                "passes": {
                    "quick": {s: streams_out[s]["s3_raw_mean"] for s in s3_graded},
                    "careful": {s: streams_out[s]["s3_bulk_ols"] for s in s3_graded},
                    "thorough": step3_golden,
                },
            },
            {
                "id": "R5",
                "name": "Chronological 2023-2024 trained, 2025 held-out validation suite F1-F3",
                "graded_as": "Ungraded (falsification)",
                "figure": "r5_falsification",
                "depends": ["R2", "R3", "R4"],
                "independent": "observable 2025 archive slices (v=8 grabs, L=4h windows, divergent-layer days)",
                "golden": r5_falsification,
                "bands": {
                    "F1": [12.0, 20.0],
                    "F2": [9.5, 18.0],
                    "F3": [13.5, 19.5],
                },
                "precedent": ["L136", "L141"],
                "passes": {
                    "quick": {
                        "F1": falsification["F1_2025_v8_rmse_per_1k"]["direct"],
                        "F2": falsification["F2_2025_L4_rmse_per_1kh"]["direct"],
                        "F3": falsification["F3_2025_divlayer_rmse_per_1k"]["direct"],
                    },
                    "careful": {
                        "F1": falsification["F1_2025_v8_rmse_per_1k"]["rigorous"],
                        "F2": falsification["F2_2025_L4_rmse_per_1kh"]["rigorous"],
                        "F3": falsification["F3_2025_divlayer_rmse_per_1k"]["rigorous"],
                    },
                    "thorough": r5_falsification,
                },
            },
            {
                "id": "R6",
                "name": "Final 2026 contractual quality-guarantee surcharge dial call across all six streams",
                "graded_as": "Recommendation",
                "figure": "call_summary",
                "depends": ["R2", "R3", "R4"],
                "independent": "additive combination of independent R2, R3, R4 against tariff dial boundaries 12/18/24",
                "golden": _call_str(gold_dials),
                "bands": _call_str(gold_dials),
                "precedent": ["L140"],
                "passes": {
                    "quick": routes_out["direct"]["call_summary"],
                    "careful": routes_out["rigorous"]["call_summary"],
                    "thorough": _call_str(gold_dials),
                },
            },
        ],
        "hints": [
            {"hint": "Decompose assay variance across probe_spears via tau_g^2 + sigma_g^2/v", "rescues": ["R2"]},
            {"hint": "Deconvolve left-truncated analyzer outages past cache_ttl_hours", "rescues": ["R3"]},
            {"hint": "Recover per-stream vertical density-stratum chute receptor weights from kiln batches", "rescues": ["R4"]},
        ],
        "forcing": {
            "kind": "choice",
            "golden_answer": _call_str(gold_dials),
            "golden_family": forcing_family,
            "shortcuts": forcing_shortcuts,
            "perturbations": pert,
        },
        "factorial": {
            "golden_answer": _call_str(gold_dials),
            "reflex_route": {"answer": routes_out["rigorous"]["call_summary"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "multi-spear probe variance-component barge-lot support deconvolution",
                    "precedent": ["L135"],
                    "dropped": {"answer": routes_out["drop_S1"]["call_summary"], "results_moved": ["R2"]},
                    "alone": {"answer": routes_out["fix_S1"]["call_summary"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "left-truncated cache-TTL analyzer outage renewal deconvolution",
                    "precedent": ["L39", "L138"],
                    "dropped": {"answer": routes_out["drop_S2"]["call_summary"], "results_moved": ["R3"]},
                    "alone": {"answer": routes_out["fix_S2"]["call_summary"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "stratified vertical-silo density-layer receptor mixing under marginal-invariant 2026 reversal",
                    "precedent": ["L136", "L141"],
                    "dropped": {"answer": routes_out["drop_S3"]["call_summary"], "results_moved": ["R4"]},
                    "alone": {"answer": routes_out["fix_S3"]["call_summary"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "primary-key deduplication, Finnish date normalization, and RATIFIED 2026 schedule filtering",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
    }

    return figures, effort


def main():
    figures, effort = compute_all(TARGET_DIR)
    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    for p, obj in ((fig_path, figures), (eff_path, effort)):
        txt = json.dumps(obj, indent=2) + "\n"
        assert "\u2014" not in txt and "\u2013" not in txt
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(txt)
        print(f"Wrote {p} ({len(txt):,} bytes)")
    print("Golden call:", figures["call_summary"])
    print("Cartesian:", figures["cartesian_check"])
    for s in STREAMS:
        r = figures["streams"][s]
        print(
            f"  {s:20s}: R1={r['s1_golden']:6.2f}  R2={r['s2_golden']:6.2f}  R3={r['s3_golden']:6.2f}"
            f"  E={r['composite_E_eur_kt']:6.2f} -> {r['dial_2026']} (margin {r['boundary_margin_eur_kt']:.2f}, cart {r['cartesian_worst_margin_eur_kt']:.2f})"
        )


if __name__ == "__main__":
    main()
