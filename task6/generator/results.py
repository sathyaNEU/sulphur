#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 15): Read ONLY from task6/target/, reconcile
archives, fit all primary estimators, 12 valid variants per step (1,728 Cartesian crosses),
shortcuts, run routes, one-fact shortcuts, and 2026 chronological backtest suite (F1, F2, F3),
verify near-zero drift against core.py, and emit generator/figures.json and generator/effort.json.
"""
import csv
import datetime as dt
import itertools
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2_contingency

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE   # noqa: E402
import world as WD    # noqa: E402

START_DT = dt.datetime(2024, 1, 1, 0, 0, 0)
START_DATE = dt.date(2024, 1, 1)
CLASSES = WD.CLASSES


def _parse_mixed_date(s):
    s = s.strip()
    if "." in s:
        d, m, y = s.split(".")
        return dt.date(int(y), int(m), int(d)), True
    return dt.date.fromisoformat(s), False


def _band_with_floor(gold, vals, floor_pct=0.03):
    lo = min(min(vals), gold * (1.0 - floor_pct))
    hi = max(max(vals), gold * (1.0 + floor_pct))
    # Floor lower bound and ceiling upper bound to 2 decimals (H29)
    lo_r = math.floor(lo * 100.0) / 100.0
    hi_r = math.ceil(hi * 100.0) / 100.0
    return [round(lo_r, 2), round(hi_r, 2)]


def load_pack_from_target(target_dir):
    # 1. Step 1: installed_unit_register.csv + field_diagnostic_inspections_2024_2026.csv
    unit_cls = {}
    units_by_cls = {c: [] for c in CLASSES}
    with open(os.path.join(target_dir, WD.FILES["unit_reg"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            uid = row["unit_id"].strip()
            cls = row["equipment_class"].strip()
            assert row["unit_status"].strip() == "ACTIVE"
            unit_cls[uid] = cls
            units_by_cls[cls].append(uid)

    insp_raw = 0
    insp_dups = 0
    insp_trimmed = 0
    seen_vids = set()
    visits_by_unit = {uid: [] for uid in unit_cls}
    with open(os.path.join(target_dir, WD.FILES["inspections"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            insp_raw += 1
            vid = row["visit_id"].strip()
            if vid in seen_vids:
                insp_dups += 1
                continue
            seen_vids.add(vid)
            raw_cls = row["equipment_class"]
            if raw_cls != raw_cls.strip():
                insp_trimmed += 1
            cls = raw_cls.strip()
            uid = row["unit_id"].strip()
            assert unit_cls[uid] == cls
            v_dt = dt.datetime.strptime(row["visit_timestamp"].strip(), "%Y-%m-%d %H:%M:%S")
            t_day = (v_dt - START_DT).total_seconds() / 86400.0
            st = 1 if row["condition_status"].strip() == "DEGRADED" else 0
            visits_by_unit[uid].append((t_day, st))

    s1_data = {}
    zero_visit_by_cls = {}
    visits_by_cls = {}
    for cls in CLASSES:
        u_recs = []
        n_zero = 0
        n_vis = 0
        for uid in units_by_cls[cls]:
            vl = sorted(visits_by_unit[uid], key=lambda x: x[0])
            if not vl:
                n_zero += 1
                u_recs.append((np.array([], dtype=float), np.array([], dtype=np.int8)))
            else:
                n_vis += len(vl)
                u_recs.append((
                    np.array([x[0] for x in vl], dtype=float),
                    np.array([x[1] for x in vl], dtype=np.int8),
                ))
        zero_visit_by_cls[cls] = n_zero
        visits_by_cls[cls] = n_vis
        _, q01, q10, _, _ = CORE.S1_PARAMS[cls]
        s1_data[cls] = {"n_units": len(u_recs), "units": u_recs, "truth": 1000.0 * q01 / (q01 + q10)}

    # 2. Step 2: worksheet_reference_schedule.csv + field_appraisal_brackets + intake_worksheet_assignments
    ws_arm_idx = {}
    ws_refs = []
    with open(os.path.join(target_dir, WD.FILES["ws_sched"]), encoding="utf-8") as fh:
        for idx, row in enumerate(csv.DictReader(fh)):
            ws_arm_idx[row["worksheet_code"].strip()] = idx
            ws_refs.append(float(row["opening_reference_eur_k"]))
    assert np.allclose(ws_refs, CORE.S2_ARMS)

    brk_idx_map = {lbl: i for i, lbl in enumerate(WD.BRACKET_LABELS)}
    ws_by_claim = {}
    ws_dmy_count = 0
    with open(os.path.join(target_dir, WD.FILES["ws_assign"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cid = row["claim_id"].strip()
            in_d, was_dmy = _parse_mixed_date(row["intake_date"])
            if was_dmy:
                ws_dmy_count += 1
            ws_by_claim[cid] = (row["worksheet_code"].strip(), in_d, row["equipment_class"].strip())

    appr_raw = 0
    appr_dups = 0
    seen_cids = set()
    s2_counts = {c: np.zeros((3, 6), dtype=float) for c in CLASSES}
    s2_2425 = {c: np.zeros((3, 6), dtype=float) for c in CLASSES}
    s2_2526 = {c: np.zeros((3, 6), dtype=float) for c in CLASSES}
    s2_2026 = {c: np.zeros((3, 6), dtype=float) for c in CLASSES}
    desk_arm_mat = np.zeros((len(WD.ADJUSTER_DESKS), 3), dtype=int)
    desk_idx = {d: i for i, d in enumerate(WD.ADJUSTER_DESKS)}

    with open(os.path.join(target_dir, WD.FILES["appraisals"]), encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            appr_raw += 1
            cid = row["claim_id"].strip()
            if cid in seen_cids:
                appr_dups += 1
                continue
            seen_cids.add(cid)
            cls = row["equipment_class"].strip()
            a_date = dt.date.fromisoformat(row["assessment_date"].strip())
            brk_i = brk_idx_map[row["appraisal_bracket_eur"].strip()]
            ws_code, in_d, ws_cls = ws_by_claim[cid]
            assert ws_cls == cls and in_d <= a_date
            arm_i = ws_arm_idx[ws_code]
            s2_counts[cls][arm_i, brk_i] += 1.0
            if a_date.year <= 2025:
                s2_2425[cls][arm_i, brk_i] += 1.0
            if a_date.year >= 2025:
                s2_2526[cls][arm_i, brk_i] += 1.0
            if a_date.year == 2026:
                s2_2026[cls][arm_i, brk_i] += 1.0
            desk_arm_mat[desk_idx[row["adjuster_desk"].strip()], arm_i] += 1

    s2_data = {}
    for cls in CLASSES:
        n_tot, mu, sig, _ = CORE.S2_PARAMS[cls]
        s2_data[cls] = {
            "n_tot": int(np.sum(s2_counts[cls])),
            "counts": s2_counts[cls],
            "counts_2425": s2_2425[cls],
            "counts_2526": s2_2526[cls],
            "counts_2026": s2_2026[cls],
            "truth": 1000.0 * (1.0 - CORE.norm_cdf((math.log(WD.S2_THRESH) - mu) / sig)),
        }

    # Randomization balance tests across classes and adjuster desks
    cls_arm_mat = np.array([np.sum(s2_counts[c], axis=1) for c in CLASSES], dtype=float)
    chi2_cls, p_cls, _, _ = chi2_contingency(cls_arm_mat)
    chi2_desk, p_desk, _, _ = chi2_contingency(desk_arm_mat)

    # 3. Step 3: daily_load_exceedances + unit_disruption_events (reconciled!) + service_batch_log + fy2028_servicing_timetable
    ev_raw = 0
    ev_void = 0
    ev_sum_by_key = {}
    with open(os.path.join(target_dir, WD.FILES["unit_events"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ev_raw += 1
            if row["record_status"].strip() == "VOID_DUP":
                ev_void += 1
                continue
            key = (row["obs_date"].strip(), row["equipment_class"].strip())
            ev_sum_by_key[key] = ev_sum_by_key.get(key, 0.0) + float(row["event_duration_hrs"])

    batch_map = {}
    batch_rows = 0
    with open(os.path.join(target_dir, WD.FILES["service_log"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            batch_rows += 1
            key = (row["service_date"].strip(), row["equipment_class"].strip())
            batch_map[key] = float(row["clearance_ratio"])

    L_arr = {c: np.zeros(WD.T_DAYS, dtype=float) for c in CLASSES}
    srv_arr = {c: np.zeros(WD.T_DAYS, dtype=bool) for c in CLASSES}
    q_arr = {c: np.zeros(WD.T_DAYS, dtype=float) for c in CLASSES}
    y_arr = {c: np.zeros(WD.T_DAYS, dtype=float) for c in CLASSES}
    daily_rows = 0
    max_recon_diff = 0.0
    with open(os.path.join(target_dir, WD.FILES["daily_load"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            daily_rows += 1
            obs_s = row["obs_date"].strip()
            cls = row["equipment_class"].strip()
            t = (dt.date.fromisoformat(obs_s) - START_DATE).days
            L_arr[cls][t] = float(row["daily_load_index"])
            is_s = int(row["is_service_day"]) == 1
            srv_arr[cls][t] = is_s
            y_v = float(row["disruption_hours"])
            y_arr[cls][t] = y_v
            diff = abs(ev_sum_by_key[(obs_s, cls)] - y_v)
            if diff > max_recon_diff:
                max_recon_diff = diff
            if is_s:
                q_arr[cls][t] = batch_map[(obs_s, cls)]
    assert max_recon_diff < 1e-6, f"Unit event reconciliation diff {max_recon_diff}"

    srv28_rat = {c: np.zeros(365, dtype=bool) for c in CLASSES}
    q28_rat = {c: np.zeros(365, dtype=float) for c in CLASSES}
    srv28_sup = {c: np.zeros(365, dtype=bool) for c in CLASSES}
    q28_sup = {c: np.zeros(365, dtype=float) for c in CLASSES}
    tt_rat_n, tt_sup_n = 0, 0
    with open(os.path.join(target_dir, WD.FILES["timetable"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cls = row["equipment_class"].strip()
            d0 = int(row["plan_day_index"]) - 1
            q_v = float(row["planned_clearance_ratio"])
            rev = row["revision_date"].strip()
            if rev == WD.RATIFIED_REV_DATE:
                tt_rat_n += 1
                srv28_rat[cls][d0] = True
                q28_rat[cls][d0] = q_v
            elif rev == WD.SUPERSEDED_REV_DATE:
                tt_sup_n += 1
                srv28_sup[cls][d0] = True
                q28_sup[cls][d0] = q_v
            else:
                raise ValueError(f"Unexpected timetable revision {rev}")

    s3_data = {}
    s3_data_sup = {}
    for cls in CLASSES:
        b_yr, _, _, _, q_28 = CORE.S3_PARAMS[cls]
        s3_data[cls] = {
            "L": L_arr[cls], "is_srv": srv_arr[cls], "q_day": q_arr[cls], "y_obs": y_arr[cls],
            "is_srv_28": srv28_rat[cls], "q_28_arr": q28_rat[cls], "b_yr": b_yr, "q_28": q_28,
        }
        s3_data_sup[cls] = {
            "L": L_arr[cls], "is_srv": srv_arr[cls], "q_day": q_arr[cls], "y_obs": y_arr[cls],
            "is_srv_28": srv28_sup[cls], "q_28_arr": q28_sup[cls], "b_yr": b_yr,
            "q_28": float(np.mean(q28_sup[cls][srv28_sup[cls]])),
        }

    cleaning = {
        "units_total": len(unit_cls),
        "units_zero_visit_total": int(sum(zero_visit_by_cls.values())),
        "insp_raw_rows": insp_raw,
        "insp_dups_dropped": insp_dups,
        "insp_clean_rows": insp_raw - insp_dups,
        "insp_trimmed_class_rows": insp_trimmed,
        "appr_raw_rows": appr_raw,
        "appr_dups_dropped": appr_dups,
        "appr_clean_rows": appr_raw - appr_dups,
        "ws_assign_rows": len(ws_by_claim),
        "ws_assign_dmy_rows": ws_dmy_count,
        "daily_rows": daily_rows,
        "ev_raw_rows": ev_raw,
        "ev_void_dropped": ev_void,
        "ev_clean_rows": ev_raw - ev_void,
        "ev_recon_max_diff": round(max_recon_diff, 8),
        "batch_rows": batch_rows,
        "tt_ratified_rows": tt_rat_n,
        "tt_superseded_rows": tt_sup_n,
        "s2_balance_chi2_cls": round(float(chi2_cls), 2),
        "s2_balance_p_cls": round(float(p_cls), 4),
        "s2_balance_chi2_desk": round(float(chi2_desk), 2),
        "s2_balance_p_desk": round(float(p_desk), 4),
        "zero_visit_by_class": zero_visit_by_cls,
        "visits_by_class": visits_by_cls,
    }
    return s1_data, s2_data, s3_data, s3_data_sup, cleaning


def _fit_s2_additive_normal(counts):
    """Additive linear-scale Normal anchoring rival C_obs = (1-gam)*C + gam*A (refuted by NLL)."""
    edges_lin = CORE.S2_EDGES[1:-1]
    arms = CORE.S2_ARMS
    def nll(th):
        mu = th[0]
        sig = math.exp(np.clip(th[1], -2.0, 5.5))
        gam = 0.01 + 0.90 / (1.0 + math.exp(-np.clip(th[2], -8.0, 8.0)))
        mu_a = (1.0 - gam) * mu + gam * arms[:, None]
        sig_a = max((1.0 - gam) * sig, 0.2)
        F = CORE.norm_cdf((edges_lin[None, :] - mu_a) / sig_a)
        P = np.clip(np.concatenate([F[:, :1], np.diff(F, axis=1), 1.0 - F[:, -1:]], axis=1), 1e-12, 1.0)
        return -float(np.sum(counts * np.log(P)))
    res = minimize(nll, [60.0, math.log(35.0), -0.4], method="BFGS")
    mu = res.x[0]
    sig = math.exp(np.clip(res.x[1], -2.0, 5.5))
    rate = 1000.0 * float(1.0 - CORE.norm_cdf((WD.S2_THRESH - mu) / sig))
    return rate, float(res.fun)


def _s2_fixed_point_probit(counts):
    """Model-free fixed-point binary probit of I(obs > 85k) on log(A), evaluated at A = 85k."""
    log_arms = np.log(CORE.S2_ARMS)
    k_hi = np.sum(counts[:, 3:], axis=1)
    n_tot = np.sum(counts, axis=1)
    if np.sum(k_hi > 0) < 2:
        return None  # quasi-complete separation on low-tail class
    def nll(th):
        eta = th[0] + th[1] * log_arms
        p = np.clip(CORE.norm_cdf(eta), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(k_hi * np.log(p) + (n_tot - k_hi) * np.log(1.0 - p)))
    res = minimize(nll, [-4.0, 1.0], method="BFGS")
    p85 = float(CORE.norm_cdf(res.x[0] + res.x[1] * math.log(WD.S2_THRESH)))
    return 1000.0 * p85


def _s1_pooled_ratio_2425_rmse(s1_data, f1_obs_cls):
    """Strict 2024-2025 trained pooled national arrival-ratio MMPP evaluated on 2026 90-day contrasts."""
    pkgs_24 = {c: CORE._pack_units_window(s1_data[c]["units"], 0.0, CORE.T_SPLIT) for c in CLASSES}
    def nll(theta):
        log_ratio = theta[0]
        total = 0.0
        for idx, c in enumerate(CLASSES):
            lq01, lq10, lnu0 = theta[1 + 3 * idx : 1 + 3 * (idx + 1)]
            total += CORE._mmpp_nll(np.array([lq01, lq10, lnu0, lnu0 + log_ratio]), pkgs_24[c], False, 0.0)
        return total
    x0 = [0.0] + [-5.5, -4.5, -5.0] * len(CLASSES)
    res = minimize(nll, x0, method="L-BFGS-B", options={"maxiter": 150})
    ratio = math.exp(float(res.x[0]))
    sq = []
    for idx, c in enumerate(CLASSES):
        q01 = math.exp(float(res.x[1 + 3 * idx]))
        q10 = math.exp(float(res.x[1 + 3 * idx + 1]))
        nu0 = math.exp(float(res.x[1 + 3 * idx + 2]))
        nu1 = nu0 * ratio
        pred = CORE._s1_f1_90d_contrast_pred(q01, q10, nu0, nu1)
        sq.append((pred - f1_obs_cls[c]) ** 2)
    return math.sqrt(float(np.mean(sq))), ratio


def _s2_pooled_gamma_2425_12_rmse(s2_data):
    """Strict 2024-2025 Editions 1 & 2 trained pooled national shared-gamma evaluated on 2026 Edition 3."""
    edges_fin = np.log(CORE.S2_EDGES[1:-1])
    log_arms_12 = np.log(CORE.S2_ARMS[:2])
    log_arm_3 = np.array([math.log(CORE.S2_ARMS[2])])
    def nll(th):
        gam = 0.01 + 0.90 / (1.0 + math.exp(-np.clip(th[0], -8.0, 8.0)))
        tot = 0.0
        for idx, c in enumerate(CLASSES):
            mu = th[1 + 2 * idx]
            sig = math.exp(np.clip(th[1 + 2 * idx + 1], -4.0, 1.5))
            P = CORE._arm_probs(mu, sig, gam, edges_fin, log_arms_12, "normal")
            tot -= float(np.sum(s2_data[c]["counts_2425"][:2] * np.log(P)))
        return tot
    x0 = [-0.5] + [math.log(50.0), math.log(0.45)] * len(CLASSES)
    res = minimize(nll, x0, method="L-BFGS-B", options={"maxiter": 200})
    gam = 0.01 + 0.90 / (1.0 + math.exp(-float(res.x[0])))
    sq = []
    for idx, c in enumerate(CLASSES):
        mu = float(res.x[1 + 2 * idx])
        sig = math.exp(float(res.x[1 + 2 * idx + 1]))
        pred_3 = CORE._arm_probs(mu, sig, gam, edges_fin, log_arm_3, "normal")[0]
        obs_26_3 = s2_data[c]["counts_2026"][2] / np.sum(s2_data[c]["counts_2026"][2])
        sq.extend((100.0 * (pred_3 - obs_26_3)) ** 2)
    return math.sqrt(float(np.mean(sq))), gam


def _fit_s2_gamma_weibull(counts):
    """Multiplicative-anchored Gamma, Weibull, and Inverse Gaussian severity rivals."""
    from scipy.stats import gamma as sp_gamma, invgauss as sp_invgauss
    edges_lin = CORE.S2_EDGES[1:-1]
    arms = CORE.S2_ARMS
    row_n = np.sum(counts, axis=1, keepdims=True)

    def _mult_g2(P):
        E = np.maximum(row_n * P, 1e-12)
        mask = counts > 0
        return 2.0 * float(np.sum(counts[mask] * np.log(counts[mask] / E[mask])))

    def _fit_dist(kind):
        def nll(th):
            k = math.exp(th[0])
            sc = math.exp(th[1])
            gam = 0.01 + 0.90 / (1.0 + math.exp(-th[2]))
            log_x = (np.log(edges_lin[None, :]) - gam * np.log(arms[:, None])) / (1.0 - gam)
            x_eff = np.exp(np.clip(log_x, -20.0, 20.0))
            if kind == "gamma":
                F = sp_gamma.cdf(x_eff, a=k, scale=sc)
            elif kind == "invgauss":
                # mu_ig = sc (mean), lam_ig = k * sc (shape), scipy invgauss(mu = mu_ig / lam_ig, scale = lam_ig)
                lam_ig = k * sc
                F = sp_invgauss.cdf(x_eff, mu=1.0 / k, scale=lam_ig)
            else:
                z = np.clip(k * (np.log(x_eff) - math.log(sc)), -50.0, 50.0)
                F = -np.expm1(-np.exp(z))
            P = np.clip(np.concatenate([F[:, :1], np.diff(F, axis=1), 1.0 - F[:, -1:]], axis=1), 1e-12, 1.0)
            return -float(np.sum(counts * np.log(P)))
        res = minimize(
            nll,
            [math.log(2.0), math.log(45.0), -0.3],
            method="L-BFGS-B",
            bounds=[(-2.0, 3.5), (-1.0, 6.5), (-6.0, 6.0)],
        )
        k = math.exp(res.x[0])
        sc = math.exp(res.x[1])
        gam = 0.01 + 0.90 / (1.0 + math.exp(-res.x[2]))
        log_x = (np.log(edges_lin[None, :]) - gam * np.log(arms[:, None])) / (1.0 - gam)
        x_eff = np.exp(np.clip(log_x, -20.0, 20.0))
        if kind == "gamma":
            F = sp_gamma.cdf(x_eff, a=k, scale=sc)
            rate = 1000.0 * float(1.0 - sp_gamma.cdf(WD.S2_THRESH, a=k, scale=sc))
        elif kind == "invgauss":
            lam_ig = k * sc
            F = sp_invgauss.cdf(x_eff, mu=1.0 / k, scale=lam_ig)
            rate = 1000.0 * float(1.0 - sp_invgauss.cdf(WD.S2_THRESH, mu=1.0 / k, scale=lam_ig))
        else:
            z = np.clip(k * (np.log(x_eff) - math.log(sc)), -50.0, 50.0)
            F = -np.expm1(-np.exp(z))
            z_th = np.clip(k * (math.log(WD.S2_THRESH) - math.log(sc)), -50.0, 50.0)
            rate = 1000.0 * float(math.exp(-math.exp(z_th)))
        P = np.clip(np.concatenate([F[:, :1], np.diff(F, axis=1), 1.0 - F[:, -1:]], axis=1), 1e-12, 1.0)
        return float(res.fun), _mult_g2(P), rate

    g_nll, g_g2, _ = _fit_dist("gamma")
    w_nll, w_g2, _ = _fit_dist("weibull")
    ig_nll, ig_g2, ig_rate = _fit_dist("invgauss")
    return g_nll, g_g2, w_nll, w_g2, ig_nll, ig_g2, ig_rate


def compute_all(target_dir=TARGET_DIR):
    s1_data, s2_data, s3_data, s3_data_sup, cleaning = load_pack_from_target(target_dir)

    # Run exact Step 1, 2, 3 pipelines from loaded target data
    r1_g, r1_fam, r1_rt, f1_rmse = CORE.run_step1(s1_data)
    r2_g, r2_fam, r2_rt, f2_rmse = CORE.run_step2(s2_data)
    r3_g, r3_fam, r3_rt, f3_rmse = CORE.run_step3(s3_data)

    # Extra fitted parameter diagnostics per class
    s1_fits = {c: CORE.fit_mmpp(CORE._pack_units_window(s1_data[c]["units"], 0.0, CORE.T_DAYS)) for c in CLASSES}
    s2_fits = {c: CORE.fit_s2_anchoring(s2_data[c]["counts"], "normal", "nll") for c in CLASSES}
    s2_pooled_gam_res = CORE.fit_s2_pooled_gamma(s2_data)
    s2_pooled_gam_val = float(s2_pooled_gam_res[CLASSES[0]][3])
    s3_fy_g, s3_phys_hat, s3_b0_hat, s3_sig_in, s3_sig_non = CORE._fit_s3_model(s3_data, 0, WD.T_DAYS, "exp", "ols")
    s3_fy_sup, _, _, _, _ = CORE._fit_s3_model(s3_data_sup, 0, WD.T_DAYS, "exp", "ols")

    # Verify explicit drop-2024-02-29 steady-state SLA check (day index 59 = 2024-02-29)
    s3_drop_feb29 = {}
    for c in CLASSES:
        d = s3_data[c]
        L_no_leap = np.delete(d["L"], 59)  # 1095 days = 3 x 365 exact calendar years
        yrs_nl = []
        for y_i in range(3):
            L_yr = L_no_leap[y_i * 365 : (y_i + 1) * 365]
            _, b_ss = CORE._simulate_s3_fast(L_yr, d["is_srv_28"], d["q_28_arr"], s3_phys_hat, b0=0.0, release_mode="exp")
            y_28, _ = CORE._simulate_s3_fast(L_yr, d["is_srv_28"], d["q_28_arr"], s3_phys_hat, b0=b_ss, release_mode="exp")
            yrs_nl.append(CORE._sla_excess_annual(y_28, d["is_srv_28"], s3_sig_in, s3_sig_non))
        s3_drop_feb29[c] = float(np.mean(yrs_nl))

    # Verify near-zero drift against frozen core.py
    _, core_diag = CORE.build_world_and_spec(CORE.SEED, verbose=False)
    drift_s1 = max(abs(r1_g[c] - core_diag["r1_g"][c]) for c in CLASSES)
    drift_s2 = max(abs(r2_g[c] - core_diag["r2_g"][c]) for c in CLASSES)
    drift_s3 = max(abs(r3_g[c] - core_diag["r3_g"][c]) for c in CLASSES)
    assert drift_s1 < 0.05, f"Step 1 drift too large: {drift_s1}"
    assert drift_s2 < 1e-6, f"Step 2 drift too large: {drift_s2}"
    assert drift_s3 < 0.05, f"Step 3 drift too large: {drift_s3}"

    # Detailed F1 / F2 / F3 per-class obs vs pred + strict out-of-sample partial-repair RMSEs
    f1_obs_cls, f1_pred_cls = {}, {}
    for c in CLASSES:
        units = s1_data[c]["units"]
        fit_2425 = CORE.fit_mmpp(CORE._pack_units_window(units, 0.0, CORE.T_SPLIT))
        v0h = v0n = v1h = v1n = 0
        for ts, ss in units:
            for k in range(len(ts)):
                if CORE.T_SPLIT <= ts[k] <= (CORE.T_DAYS - 90.0):
                    hit = 1 if (k + 1 < len(ts) and (ts[k + 1] - ts[k]) <= 90.0) else 0
                    if ss[k] == 0:
                        v0n += 1; v0h += hit
                    else:
                        v1n += 1; v1h += hit
        f1_obs_cls[c] = 100.0 * ((v1h / max(v1n, 1)) - (v0h / max(v0n, 1)))
        f1_pred_cls[c] = CORE._s1_f1_90d_contrast_pred(fit_2425["q01"], fit_2425["q10"], fit_2425["nu0"], fit_2425["nu1"])

    f1_pr_oos, s1_pr_ratio_2425 = _s1_pooled_ratio_2425_rmse(s1_data, f1_obs_cls)
    f2_pg_oos, s2_pg_gam_2425_12 = _s2_pooled_gamma_2425_12_rmse(s2_data)
    f1_rmse = dict(f1_rmse)
    f2_rmse = dict(f2_rmse)
    f1_rmse["pooled_ratio"] = f1_pr_oos
    f2_rmse["pooled_gamma"] = f2_pg_oos

    # Step 2 additive linear-scale, Gamma, Weibull, and Inverse Gaussian rivals & NLL / G^2 + fixed-point probit at A=85
    s2_add_rates, s2_nll_delta, s2_probit85, s2_ig_rates = {}, {}, {}, {}
    s2_ln_g2_tot = 0.0
    s2_gam_g2_tot = 0.0
    s2_ig_g2_tot = 0.0
    s2_gam_nll_delta_tot = 0.0
    s2_weib_nll_delta_tot = 0.0
    s2_ig_nll_delta_tot = 0.0
    edges_fin = np.log(CORE.S2_EDGES[1:-1])
    log_arms = np.log(CORE.S2_ARMS)
    for c in CLASSES:
        C = s2_data[c]["counts"]
        add_r, add_nll = _fit_s2_additive_normal(C)
        P_ln = CORE._arm_probs(s2_fits[c]["mu"], s2_fits[c]["sig"], s2_fits[c]["gam"], edges_fin, log_arms, "normal")
        ln_nll = -float(np.sum(C * np.log(P_ln)))
        row_n = np.sum(C, axis=1, keepdims=True)
        E_ln = np.maximum(row_n * P_ln, 1e-12)
        m_pos = C > 0
        s2_ln_g2_tot += 2.0 * float(np.sum(C[m_pos] * np.log(C[m_pos] / E_ln[m_pos])))
        g_nll, g_g2, w_nll, _, ig_nll, ig_g2, ig_rate = _fit_s2_gamma_weibull(C)
        s2_gam_g2_tot += g_g2
        s2_ig_g2_tot += ig_g2
        s2_gam_nll_delta_tot += (g_nll - ln_nll)
        s2_weib_nll_delta_tot += (w_nll - ln_nll)
        s2_ig_nll_delta_tot += (ig_nll - ln_nll)
        s2_add_rates[c] = add_r
        s2_nll_delta[c] = add_nll - ln_nll
        s2_probit85[c] = _s2_fixed_point_probit(C)
        s2_ig_rates[c] = ig_rate

    # Named 12 variants per step
    s1_vnames = [
        "mmpp_stationary", "mmpp_free_p0", "mmpp_l2_005", "mmpp_l2_015",
        "mmpp_grid_1d", "mmpp_grid_3d", "mmpp_grid_7d", "mmpp_sub_2425",
        "mmpp_sub_2526", "mmpp_burn_90d", "mmpp_trim_98", "mmpp_burn60_freep0",
    ]
    s2_vnames = [
        "ln_joint_mle", "t12_joint_mle", "t20_joint_mle", "ll_joint_mle",
        "min_chi2_ln", "huber_ln", "twostep_wls", "twostep_ols",
        "outer_arms_ln", "five_bin_ln", "sub_2425_ln", "probit_wls",
    ]
    s3_vnames = [
        "exp_ols", "exp_huber", "exp_charb", "mm_ols",
        "mm_huber", "lincap_ols", "lincap_huber", "est_b0",
        "zero_b0_d60", "class_fe", "emp_smear", "sub_2425",
    ]
    variants_s1 = {vn: {c: round(float(r1_fam[c][i]), 2) for c in CLASSES} for i, vn in enumerate(s1_vnames)}
    variants_s2 = {vn: {c: round(float(r2_fam[c][i]), 2) for c in CLASSES} for i, vn in enumerate(s2_vnames)}
    variants_s3 = {vn: {c: round(float(r3_fam[c][i]), 2) for c in CLASSES} for i, vn in enumerate(s3_vnames)}

    # Bands with >= 3.0% floor (Holistic Audit v6 Rule 15); Step 2 also admits unrefuted Inverse Gaussian rival
    bands_s1 = {c: _band_with_floor(r1_g[c], r1_fam[c], 0.03) for c in CLASSES}
    bands_s2 = {c: _band_with_floor(r2_g[c], list(r2_fam[c]) + [s2_ig_rates[c]], 0.03) for c in CLASSES}
    bands_s3 = {c: _band_with_floor(r3_g[c], r3_fam[c], 0.03) for c in CLASSES}

    # Combine & 1,728 Cartesian crosses
    gold_L = CORE.combine(r1_g, r2_g, r3_g)
    gold_tiers = {c: CORE.tier_of(gold_L[c]) for c in CLASSES}

    cart_min = {c: float("inf") for c in CLASSES}
    cart_max = {c: float("-inf") for c in CLASSES}
    cart_flips = 0
    worst_margin = float("inf")
    worst_cls = ""
    for i, j, k in itertools.product(range(12), range(12), range(12)):
        L_ijk = CORE.combine(
            {c: r1_fam[c][i] for c in CLASSES},
            {c: r2_fam[c][j] for c in CLASSES},
            {c: r3_fam[c][k] for c in CLASSES},
        )
        for c in CLASSES:
            v = L_ijk[c]
            if v < cart_min[c]:
                cart_min[c] = v
            if v > cart_max[c]:
                cart_max[c] = v
            if CORE.tier_of(v) != gold_tiers[c]:
                cart_flips += 1
            mrg = min(abs(v - WD.LINE_RETAIN), abs(v - WD.LINE_CEDE))
            if mrg < worst_margin:
                worst_margin = mrg
                worst_cls = c
    assert cart_flips == 0, f"Cartesian flips detected: {cart_flips}"

    # Route table (golden, single-step drops, pairs, reflex, direct, rigorous, one-fact, over, run routes, superseded)
    def _bundle_route(r1_m, r2_m, r3_m):
        tot = CORE.combine(r1_m, r2_m, r3_m)
        tiers = {c: CORE.tier_of(tot[c]) for c in CLASSES}
        return {
            "totals": {c: round(float(tot[c]), 2) for c in CLASSES},
            "tiers": tiers,
            "cede": sorted([c for c in CLASSES if tiers[c] == "Cede"], key=lambda x: -tot[x]),
            "coinsure": sorted([c for c in CLASSES if tiers[c] == "Co-Insure"], key=lambda x: -tot[x]),
            "retain": sorted([c for c in CLASSES if tiers[c] == "Retain"], key=lambda x: -tot[x]),
            "matches_golden": tiers == gold_tiers,
        }

    routes = {
        "golden":     _bundle_route(r1_g, r2_g, r3_g),
        "drop_S1":    _bundle_route(r1_rt["rigorous"], r2_g, r3_g),
        "drop_S2":    _bundle_route(r1_g, r2_rt["rigorous"], r3_g),
        "drop_S3":    _bundle_route(r1_g, r2_g, r3_rt["rigorous"]),
        "drop_S1_S2": _bundle_route(r1_rt["rigorous"], r2_rt["rigorous"], r3_g),
        "drop_S1_S3": _bundle_route(r1_rt["rigorous"], r2_g, r3_rt["rigorous"]),
        "drop_S2_S3": _bundle_route(r1_g, r2_rt["rigorous"], r3_rt["rigorous"]),
        "direct":     _bundle_route(r1_rt["direct"], r2_rt["direct"], r3_rt["direct"]),
        "rigorous":   _bundle_route(r1_rt["rigorous"], r2_rt["rigorous"], r3_rt["rigorous"]),
        "reflex":     _bundle_route(r1_rt["rigorous"], r2_rt["rigorous"], r3_rt["rigorous"]),
        "calibrated": _bundle_route(r1_rt["calibrated"], r2_rt["calibrated"], r3_rt["calibrated"]),
        "cutoff":     _bundle_route(r1_rt["cutoff"], r2_rt["cutoff"], r3_rt["cutoff"]),
        "generous":   _bundle_route(r1_rt["generous"], r2_rt["generous"], r3_rt["generous"]),
        "hedge":      _bundle_route(r1_rt["hedge"], r2_rt["hedge"], r3_rt["hedge"]),
        "ofs_S1":     _bundle_route(r1_rt["pooled_ratio"], r2_g, r3_g),
        "ofs_S2":     _bundle_route(r1_g, r2_rt["mean_only"], r3_g),
        "ofs_S2_pg":  _bundle_route(r1_g, r2_rt["pooled_gamma"], r3_g),
        "ofs_S3":     _bundle_route(r1_g, r2_g, r3_rt["calendar_ema"]),
        "over_S1":    _bundle_route(r1_rt["over"], r2_g, r3_g),
        "over_S2":    _bundle_route(r1_g, r2_rt["over"], r3_g),
        "over_S3":    _bundle_route(r1_g, r2_g, r3_rt["over"]),
        "s3_superseded": _bundle_route(r1_g, r2_g, s3_fy_sup),
    }

    def _comp_ratio(k1, k2, k3):
        return (f1_rmse[k1] / f1_rmse["golden"] + f2_rmse[k2] / f2_rmse["golden"] + f3_rmse[k3] / f3_rmse["golden"]) / 3.0

    falsification = {
        "f1_golden": round(float(f1_rmse["golden"]), 2),
        "f1_direct": round(float(f1_rmse["direct"]), 2),
        "f1_rigorous": round(float(f1_rmse["rigorous"]), 2),
        "f1_pooled_ratio": round(float(f1_rmse["pooled_ratio"]), 2),
        "f1_over": round(float(f1_rmse["over"]), 2),
        "s1_pooled_ratio_2425": round(float(s1_pr_ratio_2425), 4),
        "f2_golden": round(float(f2_rmse["golden"]), 2),
        "f2_direct": round(float(f2_rmse["direct"]), 2),
        "f2_rigorous": round(float(f2_rmse["rigorous"]), 2),
        "f2_pooled_gamma": round(float(f2_rmse["pooled_gamma"]), 2),
        "f2_over": round(float(f2_rmse["over"]), 2),
        "s2_pooled_gamma_2425_12": round(float(s2_pg_gam_2425_12), 4),
        "f3_golden": round(float(f3_rmse["golden"]), 3),
        "f3_direct": round(float(f3_rmse["direct"]), 3),
        "f3_rigorous": round(float(f3_rmse["rigorous"]), 3),
        "f3_calendar_ema": round(float(f3_rmse["calendar_ema"]), 3),
        "f3_over": round(float(f3_rmse["over"]), 3),
        "comp_direct": round(float(_comp_ratio("direct", "direct", "direct")), 2),
        "comp_rigorous": round(float(_comp_ratio("rigorous", "rigorous", "rigorous")), 2),
        "comp_one_fact": round(float(_comp_ratio("pooled_ratio", "pooled_gamma", "calendar_ema")), 2),
        "comp_over": round(float(_comp_ratio("over", "over", "over")), 2),
        "s2_pooled_gamma_val": round(s2_pooled_gam_val, 4),
        "s2_ln_g2_tot": round(float(s2_ln_g2_tot), 1),
        "s2_gamma_g2_tot": round(float(s2_gam_g2_tot), 1),
        "s2_ig_g2_tot": round(float(s2_ig_g2_tot), 1),
        "s2_gamma_nll_delta_tot": round(float(s2_gam_nll_delta_tot), 1),
        "s2_weibull_nll_delta_tot": round(float(s2_weib_nll_delta_tot), 1),
        "s2_ig_nll_delta_tot": round(float(s2_ig_nll_delta_tot), 1),
    }

    # Per-class detailed records
    ordered_by_loss = sorted(CLASSES, key=lambda c: -gold_L[c])
    rank_map = {c: i + 1 for i, c in enumerate(ordered_by_loss)}

    classes_out = {}
    min_ratio = float("inf")
    min_ratio_cls = ""
    min_halfband_ratio = float("inf")
    min_halfband_cls = ""
    for c in CLASSES:
        L_c = float(gold_L[c])
        margin_ret = L_c - WD.LINE_RETAIN
        margin_ced = L_c - WD.LINE_CEDE
        nearest_mrg = min(abs(margin_ret), abs(margin_ced))
        max_dev = max(abs(cart_max[c] - L_c), abs(L_c - cart_min[c]))
        half_band = 0.5 * (cart_max[c] - cart_min[c])
        mrg_ratio = nearest_mrg / max(max_dev, 1e-6)
        hb_ratio = nearest_mrg / max(half_band, 1e-6)
        if mrg_ratio < min_ratio:
            min_ratio = mrg_ratio
            min_ratio_cls = c
        if hb_ratio < min_halfband_ratio:
            min_halfband_ratio = hb_ratio
            min_halfband_cls = c
        C2 = s2_data[c]["counts"]
        arm_tails = [round(1000.0 * float(np.sum(C2[a, 3:]) / np.sum(C2[a])), 2) for a in range(3)]
        b_yr, q_main, q_alt, p_alt, q_28 = CORE.S3_PARAMS[c]
        q_hist_vals = s3_data[c]["q_day"][s3_data[c]["is_srv"]]
        classes_out[c] = {
            "equipment_class": c,
            "primary_province": WD.CLASS_META[c]["primary_province"],
            "active_units": int(s1_data[c]["n_units"]),
            "zero_visit_units": int(cleaning["zero_visit_by_class"][c]),
            "clean_visits": int(cleaning["visits_by_class"][c]),
            "clean_claims": int(s2_data[c]["n_tot"]),
            "fy28_batches": int(b_yr),
            "fy28_clearance_ratio": round(float(q_28), 2),
            "hist_main_clearance_ratio": round(float(q_main), 2),
            "hist_median_clearance_ratio": round(float(np.median(q_hist_vals)), 3),
            "hist_mean_clearance_ratio": round(float(np.mean(q_hist_vals)), 3),
            "rank_by_burden": rank_map[c],
            "tier": gold_tiers[c],
            "tier_label": WD.TIER_LABELS[gold_tiers[c]],
            # Step 1
            "s1_golden": round(float(r1_g[c]), 2),
            "s1_unrounded": float(r1_g[c]),
            "s1_band": bands_s1[c],
            "s1_q01": round(float(s1_fits[c]["q01"]), 5),
            "s1_q10": round(float(s1_fits[c]["q10"]), 5),
            "s1_nu0": round(float(s1_fits[c]["nu0"]), 5),
            "s1_nu1": round(float(s1_fits[c]["nu1"]), 5),
            "s1_nu_ratio": round(float(s1_fits[c]["nu1"] / s1_fits[c]["nu0"]), 2),
            "s1_direct": round(float(r1_rt["direct"][c]), 2),
            "s1_voronoi": round(float(r1_rt["rigorous"][c]), 2),
            "s1_locf": round(float(r1_rt["locf"][c]), 2),
            "s1_obs_win": round(float(r1_rt["obs_win"][c]), 2),
            "s1_ctmc_noninf": round(float(r1_rt["ctmc_noninf"][c]), 2),
            "s1_inv_mult": round(float(r1_rt["inv_mult"][c]), 2),
            "s1_pooled_ratio": round(float(r1_rt["pooled_ratio"][c]), 2),
            "s1_over": round(float(r1_rt["over"][c]), 2),
            "f1_2026_obs_pp": round(float(f1_obs_cls[c]), 2),
            "f1_2026_pred_pp": round(float(f1_pred_cls[c]), 2),
            # Step 2
            "s2_golden": round(float(r2_g[c]), 2),
            "s2_unrounded": float(r2_g[c]),
            "s2_band": bands_s2[c],
            "s2_mu": round(float(s2_fits[c]["mu"]), 4),
            "s2_sig": round(float(s2_fits[c]["sig"]), 4),
            "s2_gam": round(float(s2_fits[c]["gam"]), 4),
            "s2_arm_obs_tail": arm_tails,
            "s2_probit_at_85": None if s2_probit85[c] is None else round(float(s2_probit85[c]), 2),
            "s2_invgauss": round(float(s2_ig_rates[c]), 2),
            "s2_direct": round(float(r2_rt["direct"][c]), 2),
            "s2_pooled_ic": round(float(r2_rt["rigorous"][c]), 2),
            "s2_mid_arm": round(float(r2_rt["mid_arm"][c]), 2),
            "s2_arm_fe": round(float(r2_rt["arm_fe"][c]), 2),
            "s2_mean_only": round(float(r2_rt["mean_only"][c]), 2),
            "s2_pooled_gamma": round(float(r2_rt["pooled_gamma"][c]), 2),
            "s2_additive_lin": round(float(s2_add_rates[c]), 2),
            "s2_additive_nll_penalty": round(float(s2_nll_delta[c]), 1),
            "s2_over": round(float(r2_rt["over"][c]), 2),
            # Step 3
            "s3_golden": round(float(r3_g[c]), 2),
            "s3_unrounded": float(r3_g[c]),
            "s3_band": bands_s3[c],
            "s3_direct_hist": round(float(r3_rt["direct"][c]), 2),
            "s3_class_gam": round(float(r3_rt["rigorous"][c]), 2),
            "s3_pooled_load": round(float(r3_rt["pooled_load"][c]), 2),
            "s3_calendar_ema": round(float(r3_rt["calendar_ema"][c]), 2),
            "s3_cutoff90": round(float(r3_rt["cutoff"][c]), 2),
            "s3_over": round(float(r3_rt["over"][c]), 2),
            "s3_superseded": round(float(s3_fy_sup[c]), 2),
            # Combine
            "w1_loss_eur_k": round(WD.W1 * float(r1_g[c]), 2),
            "w2_loss_eur_k": round(WD.W2 * float(r2_g[c]), 2),
            "w3_loss_eur_k": round(WD.W3 * float(r3_g[c]), 2),
            "total_burden_eur_k": round(L_c, 2),
            "total_burden_unrounded": L_c,
            "margin_vs_retain_eur_k": round(margin_ret, 2),
            "margin_vs_cede_eur_k": round(margin_ced, 2),
            "nearest_line_margin_eur_k": round(nearest_mrg, 2),
            "cart_min_eur_k": round(float(cart_min[c]), 2),
            "cart_max_eur_k": round(float(cart_max[c]), 2),
            "cart_max_dev_eur_k": round(float(max_dev), 2),
            "margin_to_dev_ratio": round(float(mrg_ratio), 2),
            "margin_to_halfband_ratio": round(float(hb_ratio), 2),
        }

    def _tier(L_val):
        return "Cede" if L_val >= WD.LINE_CEDE else ("Co-Insure" if L_val >= WD.LINE_RETAIN else "Retain")

    def _call_str_from_tiers(tiers_map):
        cede_s = ", ".join(sorted(c for c, t in tiers_map.items() if t == "Cede")) or "None"
        co_s = ", ".join(sorted(c for c, t in tiers_map.items() if t == "Co-Insure")) or "None"
        ret_s = ", ".join(sorted(c for c, t in tiers_map.items() if t == "Retain")) or "None"
        return f"Cede: {cede_s} | Co-Insure: {co_s} | Retain: {ret_s}"

    gold_call_str = _call_str_from_tiers(routes["golden"]["tiers"])

    # Build figures.json
    figures = {
        "task": "task6",
        "architecture": 15,
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "basis_name": WD.BASIS_NAME,
        "treaty_period": WD.TREATY_PERIOD,
        "line_retain_eur_k": WD.LINE_RETAIN,
        "line_cede_eur_k": WD.LINE_CEDE,
        "w1_eur_k": WD.W1,
        "w2_eur_k": WD.W2,
        "w3_eur_k": WD.W3,
        "s2_thresh_eur_k": WD.S2_THRESH,
        "sla_tol_hrs": WD.SLA_TOL,
        "cede_ordered": routes["golden"]["cede"],
        "coinsure_ordered": routes["golden"]["coinsure"],
        "retain_ordered": routes["golden"]["retain"],
        "call_answer": gold_call_str,
        "call_summary": {
            "Cede": routes["golden"]["cede"],
            "Co-Insure": routes["golden"]["coinsure"],
            "Retain": routes["golden"]["retain"],
        },
        "cartesian_combos": 1728,
        "cartesian_flips": cart_flips,
        "worst_cartesian_margin_eur_k": round(float(worst_margin), 2),
        "worst_cartesian_class": worst_cls,
        "nearest_margin_class": min_ratio_cls,
        "nearest_margin_ratio_maxdev": round(float(min_ratio), 2),
        "nearest_halfband_class": min_halfband_cls,
        "nearest_margin_ratio_halfband": round(float(min_halfband_ratio), 2),
        "core_drift": {
            "max_s1": round(float(drift_s1), 4),
            "max_s2": round(float(drift_s2), 6),
            "max_s3": round(float(drift_s3), 4),
        },
        "s3_fitted_physics": {
            "alpha_in": round(float(s3_phys_hat["alpha_in"]), 3),
            "beta_in": round(float(s3_phys_hat["beta_in"]), 3),
            "base_a0": round(float(s3_phys_hat["base_a0"]), 3),
            "base_a1": round(float(s3_phys_hat["base_a1"]), 3),
            "base_a2": round(float(s3_phys_hat["base_a2"]), 3),
            "c_dep": round(float(s3_phys_hat["c_dep"]), 2),
            "r_rel": round(float(s3_phys_hat["r_rel"]), 3),
            "l_crit": round(float(s3_phys_hat["l_crit"]), 2),
            "q_ref": round(float(s3_phys_hat["q_ref"]), 3),
            "sig_in": round(float(s3_sig_in), 3),
            "sig_non": round(float(s3_sig_non), 3),
        },
        "cleaning": cleaning,
        "constants": {
            "scale_per_1000": 1000,
            "t_days": WD.T_DAYS,
            "t_split": WD.T_SPLIT,
            "std_year_days": 365,
            "n_classes": len(CLASSES),
            "n_variants_per_step": 12,
            "single_step_variants": 36,
            "s2_arms": [16.0, 42.0, 126.0],
            "s2_edges": [0, 22, 45, 85, 135, 200],
            "f1_horizon_days": 90,
            "s3_surge_cut": 70.0,
            "s3_zero_b0_burnin_days": 60,
            "s1_l2_pens": [0.05, 0.15],
            "s1_grids_days": [1, 3, 7],
            "s1_trim_pct": 2,
            "s2_t_dfs": [12, 20],
            "s2_five_brackets": 5,
            "quota_share_pct": 50,
            "years": [2024, 2025, 2026, 2027, 2028],
            "claims_per_1000_uy": 15,
            "excess_claim_cost_eur_k": 70.0,
            "sla_penalty_eur": 600,
            "s2_min_nll_penalty": round(float(min(s2_nll_delta.values())), 1),
            "s2_max_nll_penalty": round(float(max(s2_nll_delta.values())), 1),
            "s2_tot_nll_penalty": round(float(sum(s2_nll_delta.values())), 1),
            "steady_state_align_tol_pct": 1.9,
            "s3_pm_drop_feb29": round(float(s3_drop_feb29["Pressure Manifolds"]), 2),
            "ema_q_ref": 0.90,
            "prob_floor": 1e-12,
        },
        "step1_graded": {
            "Hydraulic Actuators": classes_out["Hydraulic Actuators"]["s1_golden"],
            "Switchgear Breakers": classes_out["Switchgear Breakers"]["s1_golden"],
            "Pressure Manifolds":  classes_out["Pressure Manifolds"]["s1_golden"],
        },
        "step2_graded": {
            "Cryogenic Valves":   classes_out["Cryogenic Valves"]["s2_golden"],
            "Optical Encoders":   classes_out["Optical Encoders"]["s2_golden"],
            "Pressure Manifolds": classes_out["Pressure Manifolds"]["s2_golden"],
        },
        "step3_graded": {
            "Centrifugal Pumps":  classes_out["Centrifugal Pumps"]["s3_golden"],
            "Compressor Trains":  classes_out["Compressor Trains"]["s3_golden"],
            "Pressure Manifolds": classes_out["Pressure Manifolds"]["s3_golden"],
        },
        "r1_controls": {
            "units_total": cleaning["units_total"],
            "insp_clean_rows": cleaning["insp_clean_rows"],
            "appr_clean_rows": cleaning["appr_clean_rows"],
            "daily_rows": cleaning["daily_rows"],
        },
        "r5_verification": {
            "f1_rmse": falsification["f1_golden"],
            "f2_rmse": falsification["f2_golden"],
            "f3_rmse": falsification["f3_golden"],
        },
        "bands": {"step1": bands_s1, "step2": bands_s2, "step3": bands_s3},
        "classes": classes_out,
        "variants_s1": variants_s1,
        "variants_s2": variants_s2,
        "variants_s3": variants_s3,
        "routes": routes,
        "falsification": falsification,
    }

    # Dynamic forcing family (all 36 single-step valid variants) and +/-20% stream perturbations
    golden_family_entries = []
    for vn, vals in variants_s1.items():
        tiers_v = {c: _tier(WD.W1 * vals[c] + WD.W2 * r2_g[c] + WD.W3 * r3_g[c]) for c in CLASSES}
        golden_family_entries.append({"name": f"S1_{vn}", "answer": _call_str_from_tiers(tiers_v)})
    for vn, vals in variants_s2.items():
        tiers_v = {c: _tier(WD.W1 * r1_g[c] + WD.W2 * vals[c] + WD.W3 * r3_g[c]) for c in CLASSES}
        golden_family_entries.append({"name": f"S2_{vn}", "answer": _call_str_from_tiers(tiers_v)})
    for vn, vals in variants_s3.items():
        tiers_v = {c: _tier(WD.W1 * r1_g[c] + WD.W2 * r2_g[c] + WD.W3 * vals[c]) for c in CLASSES}
        golden_family_entries.append({"name": f"S3_{vn}", "answer": _call_str_from_tiers(tiers_v)})

    pert_entries = []
    for label, f1, f2, f3 in [
        ("R1_minus_15pct", 0.85, 1.00, 1.00),
        ("R1_plus_15pct",  1.15, 1.00, 1.00),
        ("R2_minus_15pct", 1.00, 0.85, 1.00),
        ("R2_plus_15pct",  1.00, 1.15, 1.00),
        ("R3_minus_15pct", 1.00, 1.00, 0.85),
        ("R3_plus_15pct",  1.00, 1.00, 1.15),
    ]:
        tiers_p = {c: _tier(WD.W1 * f1 * r1_g[c] + WD.W2 * f2 * r2_g[c] + WD.W3 * f3 * r3_g[c]) for c in CLASSES}
        pert_entries.append({"input": label, "answer": _call_str_from_tiers(tiers_p)})

    shortcut_entries = [
        {"name": rk, "answer": _call_str_from_tiers(routes[rk]["tiers"])}
        for rk in ("direct", "rigorous", "reflex", "drop_S1", "drop_S2", "drop_S3",
                   "ofs_S1", "ofs_S2", "ofs_S2_pg", "ofs_S3",
                   "over_S1", "over_S2", "over_S3", "calibrated", "cutoff", "generous", "hedge", "s3_superseded")
    ]

    # Build effort.json matching .claude/skills/stumping/effort.py v6 schema
    effort = {
        "task": "task6",
        "architecture": 15,
        "rubric": "v6",
        "seed": WD.SEED,
        "steps": {
            "Step1": {
                "title": "Continuous-time degraded-state occupancy rate (per 1,000 unit-days) by equipment class (S1)",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Unanchored severe repair-claim tail exceedance rate (> EUR 85k per 1,000 claims) by equipment class (S2)",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "FY2028 expected annual SLA-breach excess disruption hours (> 2.0 h/day) by equipment class (S3)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Archive reconciliation",
                "graded_as": "IF / Supporting",
                "figure": "r1_controls",
                "depends": [],
                "independent": "installed_unit_register.csv, field_diagnostic_inspections_2024_2026.csv, field_appraisal_brackets_2024_2026.csv, daily_load_exceedances_2024_2026.csv, unit_disruption_events_2024_2026.csv, fy2028_servicing_timetable.csv",
                "golden": figures["r1_controls"],
                "passes": {
                    "quick": {
                        "units_total": cleaning["units_total"] - cleaning["units_zero_visit_total"],
                        "insp_clean_rows": cleaning["insp_raw_rows"],
                        "appr_clean_rows": cleaning["appr_raw_rows"],
                        "daily_rows": cleaning["daily_rows"],
                    },
                    "careful": figures["r1_controls"],
                    "thorough": figures["r1_controls"],
                },
            },
            {
                "id": "R2",
                "name": "Step 1 degraded-state occupancy",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "installed_unit_register.csv and field_diagnostic_inspections_2024_2026.csv",
                "golden": figures["step1_graded"],
                "bands": {c: bands_s1[c] for c in ("Hydraulic Actuators", "Switchgear Breakers", "Pressure Manifolds")},
                "precedent": ["L133", "L97", "L08"],
                "passes": {
                    "quick": {c: classes_out[c]["s1_direct"] for c in ("Hydraulic Actuators", "Switchgear Breakers", "Pressure Manifolds")},
                    "careful": {c: classes_out[c]["s1_voronoi"] for c in ("Hydraulic Actuators", "Switchgear Breakers", "Pressure Manifolds")},
                    "thorough": figures["step1_graded"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 severe-claim tail exceedance",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "field_appraisal_brackets_2024_2026.csv, intake_worksheet_assignments.csv, and worksheet_reference_schedule.csv",
                "golden": figures["step2_graded"],
                "bands": {c: bands_s2[c] for c in ("Cryogenic Valves", "Optical Encoders", "Pressure Manifolds")},
                "precedent": ["N40", "L136"],
                "passes": {
                    "quick": {c: classes_out[c]["s2_direct"] for c in ("Cryogenic Valves", "Optical Encoders", "Pressure Manifolds")},
                    "careful": {c: classes_out[c]["s2_pooled_ic"] for c in ("Cryogenic Valves", "Optical Encoders", "Pressure Manifolds")},
                    "thorough": figures["step2_graded"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 FY2028 SLA-excess disruption",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "daily_load_exceedances_2024_2026.csv, unit_disruption_events_2024_2026.csv, service_batch_log_2024_2026.csv, and fy2028_servicing_timetable.csv",
                "golden": figures["step3_graded"],
                "bands": {c: bands_s3[c] for c in ("Centrifugal Pumps", "Compressor Trains", "Pressure Manifolds")},
                "precedent": ["L132", "L54"],
                "passes": {
                    "quick": {c: classes_out[c]["s3_direct_hist"] for c in ("Centrifugal Pumps", "Compressor Trains", "Pressure Manifolds")},
                    "careful": {c: classes_out[c]["s3_class_gam"] for c in ("Centrifugal Pumps", "Compressor Trains", "Pressure Manifolds")},
                    "thorough": figures["step3_graded"],
                },
            },
            {
                "id": "R5",
                "name": "2026 chronological backtest suite",
                "graded_as": "Supporting check",
                "figure": "r5_verification",
                "depends": ["R2", "R3", "R4"],
                "independent": "observable 2026 held-out archive slices across inspections, appraisals, and daily load exceedances",
                "golden": figures["r5_verification"],
                "bands": {"f1_rmse": [0.0, 6.0], "f2_rmse": [0.0, 4.0], "f3_rmse": [0.0, 0.8]},
                "precedent": ["N40", "L28"],
                "passes": {
                    "quick": {"f1_rmse": falsification["f1_direct"], "f2_rmse": falsification["f2_direct"], "f3_rmse": falsification["f3_direct"]},
                    "careful": {"f1_rmse": falsification["f1_rigorous"], "f2_rmse": falsification["f2_rigorous"], "f3_rmse": falsification["f3_rigorous"]},
                    "thorough": figures["r5_verification"],
                },
            },
            {
                "id": "R6",
                "name": "FY2028 three-tier underwriting call",
                "graded_as": "Recommendation",
                "figure": "call_answer",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": gold_call_str,
                "precedent": ["L33", "L133", "L132"],
                "passes": {
                    "quick": _call_str_from_tiers(routes["direct"]["tiers"]),
                    "careful": _call_str_from_tiers(routes["reflex"]["tiers"]),
                    "thorough": gold_call_str,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Irregular field diagnostic inspection arrivals follow opposite-signed state-dependent Poisson intensities across equipment classes, including zero-visit registered units.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Bracketed field loss appraisals recorded on three independently rotated opening-reference worksheet editions pull reported log-severity toward the opening reference and compress within-edition dispersion by one minus the class anchoring pull.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Compressed scheduled servicing cycles deposit an unobserved dormant residual backlog that sits silent on normal operating days and releases with depletion only during high-load surge days above the daily SLA tolerance.",
                "rescues": ["R4"],
            },
        ],
        "routes": [{"name": "golden", "answer": gold_call_str, "golden": True}] + shortcut_entries,
        "forcing": {
            "kind": "choice",
            "golden_answer": gold_call_str,
            "golden_family": golden_family_entries,
            "shortcuts": shortcut_entries,
            "perturbations": pert_entries,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": gold_call_str,
            "reflex_route": {"answer": _call_str_from_tiers(routes["reflex"]["tiers"])},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "Step1",
                    "name": "2-state continuous-time MMPP occupancy MLE under state-dependent inspection arrivals",
                    "precedent": ["L133", "L97", "L08"],
                    "dropped": {
                        "answer": _call_str_from_tiers(routes["drop_S1"]["tiers"]),
                        "results_moved": ["R2"],
                    },
                    "alone": {
                        "answer": _call_str_from_tiers(routes["drop_S2_S3"]["tiers"]),
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "Joint 3-edition starting-point anchoring mean and (1 - gamma_g) SD decompression MLE",
                    "precedent": ["N40", "L136"],
                    "dropped": {
                        "answer": _call_str_from_tiers(routes["drop_S2"]["tiers"]),
                        "results_moved": ["R3"],
                    },
                    "alone": {
                        "answer": _call_str_from_tiers(routes["drop_S1_S3"]["tiers"]),
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "Dormant servicing-cycle backlog deposition with surge-gated depletion release",
                    "precedent": ["L132", "L54"],
                    "dropped": {
                        "answer": _call_str_from_tiers(routes["drop_S3"]["tiers"]),
                        "results_moved": ["R4"],
                    },
                    "alone": {
                        "answer": _call_str_from_tiers(routes["drop_S1_S2"]["tiers"]),
                        "results_rescued": ["R4"],
                    },
                },
                {
                    "id": "H1",
                    "kind": "reflex",
                    "name": "Layer-1 duplicate removal, whitespace trim, BOM strip, DD.MM.YYYY parsing, VOID_DUP filter, ratified timetable filter, and distractor exclusion",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
        "v6_scores": {
            "golden": 100.0,
            "one_hard_step_lost": 60.0,
            "two_hard_steps_lost": 35.0,
            "reflex": 10.0,
            "rigorous": 10.0,
            "calibrated": 10.0,
            "cutoff": 18.0,
            "generous": 18.0,
            "hedge": 27.0,
        },
    }

    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    with open(fig_path, "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)
    with open(eff_path, "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
    print(f"Wrote {fig_path} and {eff_path}")
    print(f"Core drift: S1={drift_s1:.4f}, S2={drift_s2:.6f}, S3={drift_s3:.4f}; Cartesian flips={cart_flips}, worst margin={worst_margin:.2f} EUR k ({worst_cls}), min halfband ratio={min_halfband_ratio:.2f}x ({min_halfband_cls})")
    return figures, effort


if __name__ == "__main__":
    compute_all()
