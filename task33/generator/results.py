#!/usr/bin/env python3
"""task33/generator/results.py: Compute all golden estimates, 64-variant Cartesian battery,
forcing perturbations, shortcut routes, and closed-archive falsification diagnostics strictly
from task33/target/ CSVs via reader.read_pack().

Emits:
  - task33/generator/figures.json
  - task33/generator/effort.json (exact effort.py schema)
"""
import json
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core as CORE  # noqa: E402
import reader as RD  # noqa: E402
import world as WD  # noqa: E402


def _call_set(totals, line=WD.LINE):
    return sorted([obs for obs in WD.OBSERVATORIES if float(totals[obs]) >= line])


def _band_for(gval, fam_list):
    lo = min(min(fam_list), gval)
    hi = max(max(fam_list), gval)
    w = hi - lo
    lo = min(lo - 0.25 * w, gval * (1.0 - 0.03))
    hi = max(hi + 0.25 * w, gval * (1.0 + 0.03))
    return [round(float(lo), 2), round(float(hi), 2)]


def _sum3(d1, d2, d3):
    return {obs: float(d1[obs] + d2[obs] + d3[obs]) for obs in WD.OBSERVATORIES}


def compute_all(target_dir=WD.TARGET_DIR, write_files=True):
    P = RD.read_pack(target_dir)
    r1 = CORE.eval_step1(P)
    r2 = CORE.eval_step2(P)
    r3 = CORE.eval_step3(P)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    h1, h2, h3 = r1["hurried"], r2["hurried"], r3["hurried"]
    tot_g = _sum3(g1, g2, g3)
    call_golden = _call_set(tot_g)
    cert_golden = sorted([o for o in WD.OBSERVATORIES if o not in call_golden])

    # 4 x 4 x 6 = 96 Cartesian variant battery (matching core.py evaluate)
    v1_names = ["mmpp_stationary_mle", "mmpp_conditional_mle", "mmpp_seasonal_mle", "mmpp_map_l2_002"]
    v2_names = ["gamma_log_binary_sign", "log_ols_duan_smearing", "gamma_log_continuous_dp", "gamma_log_per_obs_sign"]
    v3_names = [
        "median_mad_z35",
        "trimmed_iqr_z30",
        "huber_trimmedsd_z40",
        "median_mad_cusum",
        "loo_median_mad_z35",
        "win10_6_median_mad_z35",
    ]

    v1s = r1["variants"][:4]
    v2s = r2["variants"][:4]
    v3s = r3["variants"][:6]

    fam_s1 = {o: [float(v[o]) for v in v1s] for o in WD.OBSERVATORIES}
    fam_s2 = {o: [float(v[o]) for v in v2s] for o in WD.OBSERVATORIES}
    fam_s3 = {o: [float(v[o]) for v in v3s] for o in WD.OBSERVATORIES}
    fam_tot = {o: [] for o in WD.OBSERVATORIES}

    cartesian_flips = 0
    min_clearance = 1e9
    for a in v1s:
        for b in v2s:
            for c in v3s:
                t = _sum3(a, b, c)
                if _call_set(t) != call_golden:
                    cartesian_flips += 1
                for o in WD.OBSERVATORIES:
                    fam_tot[o].append(float(t[o]))
                    min_clearance = min(min_clearance, abs(float(t[o]) - WD.LINE))

    b1 = {o: _band_for(g1[o], fam_s1[o]) for o in WD.OBSERVATORIES}
    b2 = {o: _band_for(g2[o], fam_s2[o]) for o in WD.OBSERVATORIES}
    b3 = {o: _band_for(g3[o], fam_s3[o]) for o in WD.OBSERVATORIES}

    # Margin / spread metrics
    margin_by_obs = {}
    spread_by_obs = {}
    ms_ratio_by_obs = {}
    for o in WD.OBSERVATORIES:
        sp = max(abs(x - tot_g[o]) for x in fam_tot[o])
        mg = abs(tot_g[o] - WD.LINE)
        margin_by_obs[o] = round(mg, 2)
        spread_by_obs[o] = round(sp, 2)
        ms_ratio_by_obs[o] = round(mg / sp if sp > 0 else 999.0, 2)
    min_ms_ratio = min(ms_ratio_by_obs.values())

    # Extra per-subsystem diagnostics directly from P
    s1_diag = {}
    for i, o in enumerate(WD.OBSERVATORIES):
        ot, os_ = P["s1"]["checks"][o]
        dts = np.diff(ot)
        g1_dt = float(np.mean(dts[os_[1:] == 1]))
        g0_dt = float(np.mean(dts[os_[1:] == 0]))
        l01, l10, m0, m1 = r1["mmpp_params"][o]
        pi1 = l01 / (l01 + l10)
        s1_diag[o] = {
            "n_checks": int(len(ot)),
            "n_oot_checks": int(np.sum(os_)),
            "raw_fail_pct": round(float(np.mean(os_)) * 100.0, 2),
            "mean_dt_after_ok_h": round(g0_dt, 3),
            "mean_dt_after_oot_h": round(g1_dt, 3),
            "log_gap_ratio": round(math.log(g1_dt / g0_dt), 3),
            "lam01": round(float(l01), 5),
            "lam10": round(float(l10), 5),
            "mu0": round(float(m0), 4),
            "mu1": round(float(m1), 4),
            "mu1_over_mu0": round(float(m1 / m0), 3),
            "pi1_pct": round(pi1 * 100.0, 3),
            "H_hist": float(P["s1"]["H_hist"][i]),
            "H_2027": float(P["s1"]["H_2027"][i]),
            "raw_hours": round(float(r1["hurried"][o]), 2),
            "locf_hours": round(float(r1["locf"][o]), 2),
            "midpoint_hours": round(float(r1["midpoint"][o]), 2),
            "ctmc_hours": round(float(r1["rigorous"][o]), 2),
        }

    s2_p = P["s2"]
    dp_enc_mean = np.mean(s2_p["supply_wk"] - s2_p["baro_wk"], axis=1)
    enc_sign_hat = np.where(dp_enc_mean >= 0.0, 1.0, -1.0)
    X_g = CORE._build_X_s2(
        s2_p["rows_obs"], s2_p["rows_T"], s2_p["rows_D"], s2_p["rows_age"], s2_p["rows_du"],
        dir_feat=enc_sign_hat[s2_p["rows_enc"]] * s2_p["rows_du"],
    )
    w_g = CORE._fit_gamma_log_glm(X_g, s2_p["drift_h"])

    # Compute exact deduped barometric archive observatory means directly from manifold_barometry_weekly.csv
    obs_baro_means = {}
    for i, o in enumerate(WD.OBSERVATORIES):
        all_eids = np.arange(i * WD.N_ENC_HIST, (i + 1) * WD.N_ENC_HIST)
        obs_baro_means[o] = float(np.mean(s2_p["baro_wk"][all_eids]))
    baro_min_obs = min(obs_baro_means, key=obs_baro_means.get)
    baro_max_obs = max(obs_baro_means, key=obs_baro_means.get)
    baro_min_val = obs_baro_means[baro_min_obs]
    baro_max_val = obs_baro_means[baro_max_obs]

    s2_diag = {
        "unsigned_r2": round(float(r2["r2_abs"]), 3),
        "pooled_signed_t": round(float(r2["t_signed_pooled"]), 2),
        "beta_temp": round(float(w_g[WD.N_OBS]), 4),
        "beta_dust": round(float(w_g[WD.N_OBS + 1]), 4),
        "beta_age": round(float(w_g[WD.N_OBS + 2]), 4),
        "beta_abs_du": round(float(w_g[WD.N_OBS + 3]), 4),
        "beta_dir_du": round(float(w_g[WD.N_OBS + 4]), 4),
        "baro_min_obs": baro_min_obs,
        "baro_max_obs": baro_max_obs,
        "baro_min_kpa": round(baro_min_val, 2),
        "baro_max_kpa": round(baro_max_val, 2),
        "baro_span_kpa": round(baro_max_val - baro_min_val, 2),
        "min_baro_kpa": round(baro_min_val, 2),
        "max_baro_kpa": round(baro_max_val, 2),
        "mean_abs_dp_network_kpa": round(float(np.mean(np.abs(dp_enc_mean))), 2),
        "hist_enc_per_obs": int(WD.N_ENC_HIST),
        "hist_pos_per_obs": int(WD.N_ENC_HIST // 2),
        "hist_neg_per_obs": int(WD.N_ENC_HIST // 2),
        "total_enclosures": int(WD.N_OBS * WD.N_ENC_HIST),
        "dust_min_aod": round(float(np.min(s2_p["rows_D"])), 3),
        "by_observatory": {},
    }
    for i, o in enumerate(WD.OBSERVATORIES):
        m_act = s2_p["manifest_obs"] == i
        act_eids = s2_p["manifest_enc"][m_act]
        n_pos_act = int(np.sum(enc_sign_hat[act_eids] > 0))
        n_neg_act = int(np.sum(enc_sign_hat[act_eids] < 0))
        all_eids = np.arange(i * WD.N_ENC_HIST, (i + 1) * WD.N_ENC_HIST)
        n_pos_hist = int(np.sum(enc_sign_hat[all_eids] > 0))
        n_neg_hist = int(np.sum(enc_sign_hat[all_eids] < 0))
        s2_diag["by_observatory"][o] = {
            "elevation_m": int(WD.OBS_META[o]["elevation_m"]),
            "mean_baro_kpa": round(obs_baro_means[o], 2),
            "mean_supply_kpa": round(float(np.mean(s2_p["supply_wk"][all_eids])), 2),
            "mean_abs_dp_kpa": round(float(np.mean(np.abs(dp_enc_mean[all_eids]))), 3),
            "hist_pos_enc": n_pos_hist,
            "hist_neg_enc": n_neg_hist,
            "active_pos_enc": n_pos_act,
            "active_neg_enc": n_neg_act,
            "planned_purge_shift_pct": round(float(s2_p["manifest_du"][m_act][0]), 1),
            "direct_hours": round(float(r2["direct"][o]), 2),
            "unsigned_glm_hours": round(float(r2["hurried"][o]), 2),
            "pooled_signed_hours": round(float(r2["rigorous"][o]), 2),
            "raw_supply_split_hours": round(float(r2["one_fact"][o]), 2),
        }

    # Step 3 quiet noise floors, episode stats, and causal F3 transfer gain
    s3_p = P["s3"]
    alert_mask = np.zeros((WD.N_OBS, WD.N_HOURS_S3), dtype=bool)
    mask_h_gold = np.zeros(WD.N_HOURS_S3, dtype=bool)
    h_i, t_i = WD.OBS_IDX["Huasco Bench"], WD.OBS_IDX["Taltal Bluff"]
    solo_ep_cnt = 0
    multi_ep_cnt = 0
    max_ep_h = 0
    for ep in s3_p["episodes"]:
        if len(ep["alerts"]) == 1:
            solo_ep_cnt += 1
        else:
            multi_ep_cnt += 1
        t_first = min(a["alert_onset_h"] for a in ep["alerts"])
        max_ep_h = max(max_ep_h, max(a["alert_onset_h"] for a in ep["alerts"]))
        alert_mask[:, max(0, t_first - 10):min(WD.N_HOURS_S3, t_first + 22)] = True
        a_obs = {a["obs"] for a in ep["alerts"]}
        if h_i in a_obs or t_i in a_obs:
            mask_h_gold[max(0, t_first - 9):min(WD.N_HOURS_S3, t_first + 20)] = True
    U_med = CORE._desynopt(s3_p["residuals_hourly"], method="median")
    mu_q, sd_q = CORE._quiet_stats(U_med, alert_mask, method="mad")
    raw_sd = np.std(s3_p["residuals_hourly"], axis=1)
    uH_lag = U_med[h_i, :-3][mask_h_gold[3:]]
    uT_cur = U_med[t_i, 3:][mask_h_gold[3:]]
    g_hat_f3 = float(np.dot(uH_lag, uT_cur) / max(float(np.dot(uH_lag, uH_lag)), 1e-6))

    s3_diag = {
        "episodes_total": int(len(s3_p["episodes"])),
        "single_alert_episodes": int(solo_ep_cnt),
        "multi_alert_episodes": int(multi_ep_cnt),
        "trailing_gap_h": int(WD.N_HOURS_S3 - 1 - max_ep_h),
        "f3_transfer_gain_ghat": round(g_hat_f3, 3),
        "ccf_asym_obs": round(float(r3["ccf_asym_ht"]), 3),
        "ccf_asym_golden": round(float(r3["ccf_asym_golden"]), 3),
        "ccf_asym_rival": round(float(-r3["ccf_asym_golden"]), 3),
        "same_sign_own_norm_lead_h": round(float(r3["f3_obs_lead"]), 2),
        "same_sign_alert_lead_h": round(float(r3["f3_alert_lead"]), 2),
        "by_observatory": {},
    }
    for i, o in enumerate(WD.OBSERVATORIES):
        s3_diag["by_observatory"][o] = {
            "raw_sd_wm2": round(float(raw_sd[i]), 2),
            "quiet_mad_sd_wm2": round(float(sd_q[i]), 2),
            "duty_2027": round(float(s3_p["duty_2027"][i]), 4),
            "direct_raw_alert_hours": round(float(r3["direct"][o]), 2),
            "earliest_alert_hours": round(float(r3["rigorous"][o]), 2),
            "peak_residual_hours": round(float(r3["hurried"][o]), 2),
            "smaller_peak_ofs_hours": round(float(r3["one_fact"][o]), 2),
        }

    # Composite falsification metrics (exact core.py formula)
    f1_obs, f1_g = float(r1["f1_obs"]), float(r1["f1_golden"])
    f2_obs, f2_g = float(r2["f2_obs"]), float(r2["f2_golden"])
    f2_rig = float(r2["f2_rivals"]["pooled_signed_glm"])
    f3_obs, f3_g = float(r3["ccf_asym_ht"]), float(r3["ccf_asym_golden"])

    def _fal_rms(p1, p2, p3):
        e1 = (p1 - f1_obs) / max(abs(f1_obs), 1e-6)
        e2 = (p2 - f2_obs) / max(abs(f2_obs), 1e-6)
        e3 = (p3 - f3_obs) / max(abs(f3_obs), 1e-6)
        return math.sqrt((e1 ** 2 + e2 ** 2 + e3 ** 2) / 3.0)

    rms_g = _fal_rms(f1_g, f2_g, f3_g)
    rms_d = _fal_rms(0.0, 0.0, 0.0)
    rms_rf = _fal_rms(0.0, 0.0, -f3_g)
    rms_rg = _fal_rms(0.0, f2_rig, -f3_g)

    falsification = {
        "F1_log_gap_ratio_contrast": {
            "obs": round(f1_obs, 3),
            "golden": round(f1_g, 3),
            "raw_locf_ctmc": 0.0,
        },
        "F2_stress_relief_log_contrast": {
            "obs": round(f2_obs, 3),
            "golden": round(f2_g, 3),
            "unsigned_glm": 0.0,
            "pooled_signed_glm": 0.0 if abs(round(f2_rig, 3)) == 0.0 else round(f2_rig, 3),
        },
        "F3_desynopted_ccf_asym_ht": {
            "obs": round(f3_obs, 3),
            "golden": round(f3_g, 3),
            "earliest_peak_rival": round(-f3_g, 3),
            "direct_rival": 0.0,
            "transfer_gain_ghat": round(g_hat_f3, 3),
            "same_sign_own_norm_lead_h": round(float(r3["f3_obs_lead"]), 2),
            "same_sign_alert_lead_h": round(float(r3["f3_alert_lead"]), 2),
        },
        "composite_rms": {
            "golden": round(rms_g, 3),
            "direct": round(rms_d, 3),
            "reflex": round(rms_rf, 3),
            "rigorous": round(rms_rg, 3),
        },
        "composite_rms_ratios": {
            "direct_over_golden": round(rms_d / max(rms_g, 1e-6), 1),
            "reflex_over_golden": round(rms_rf / max(rms_g, 1e-6), 1),
            "rigorous_over_golden": round(rms_rg / max(rms_g, 1e-6), 1),
        },
    }

    # Build observatory summary table sorted descending by combined 2027/28 hours
    obs_table = []
    for o in sorted(WD.OBSERVATORIES, key=lambda x: -tot_g[x]):
        status = "SUSPEND" if tot_g[o] >= WD.LINE else "CERTIFY"
        obs_table.append({
            "observatory": o,
            "region": WD.OBS_META[o]["region"],
            "elevation_m": int(WD.OBS_META[o]["elevation_m"]),
            "pyranometer_oot_h": round(float(g1[o]), 2),
            "enclosure_drift_oot_h": round(float(g2[o]), 2),
            "spectral_fault_oot_h": round(float(g3[o]), 2),
            "total_oot_h": round(float(tot_g[o]), 2),
            "margin_vs_420_h": round(float(tot_g[o] - WD.LINE), 2),
            "certification_status": status,
            "family_spread_h": spread_by_obs[o],
            "margin_to_spread_ratio": ms_ratio_by_obs[o],
        })

    # Routes dictionary
    gen_s1 = {o: r1["over"][o] * 1.04 for o in WD.OBSERVATORIES}
    gen_s2 = {o: r2["over"][o] * 1.04 for o in WD.OBSERVATORIES}
    gen_s3 = {o: r3["over"][o] * 1.04 for o in WD.OBSERVATORIES}
    cut_s1 = r1["cutoffs"][12.0]
    cut_s2 = r2["cutoffs"][12.0]
    cut_s3 = r3["cutoffs"][12.0]

    def _v6_score(d1, d2, d3):
        sc = 10.0  # instruction following
        if _call_set(_sum3(d1, d2, d3)) == call_golden:
            sc += 15.0
        if b1["Pampa Salar"][0] <= d1["Pampa Salar"] <= b1["Pampa Salar"][1]:
            sc += 12.5
        if b1["Vallenar Basin"][0] <= d1["Vallenar Basin"] <= b1["Vallenar Basin"][1]:
            sc += 12.5
        if b2["Elqui Ridge"][0] <= d2["Elqui Ridge"] <= b2["Elqui Ridge"][1]:
            sc += 12.5
        if b2["Copiapo Mesa"][0] <= d2["Copiapo Mesa"] <= b2["Copiapo Mesa"][1]:
            sc += 12.5
        if b3["Huasco Bench"][0] <= d3["Huasco Bench"] <= b3["Huasco Bench"][1]:
            sc += 12.5
        if b3["Taltal Bluff"][0] <= d3["Taltal Bluff"] <= b3["Taltal Bluff"][1]:
            sc += 12.5
        return round(sc, 1)

    def _pack_route(d1, d2, d3):
        t = _sum3(d1, d2, d3)
        return {
            "s1": {o: round(float(d1[o]), 2) for o in WD.OBSERVATORIES},
            "s2": {o: round(float(d2[o]), 2) for o in WD.OBSERVATORIES},
            "s3": {o: round(float(d3[o]), 2) for o in WD.OBSERVATORIES},
            "total": {o: round(float(t[o]), 2) for o in WD.OBSERVATORIES},
            "call": _call_set(t),
            "n_suspended": len(_call_set(t)),
            "v6_score": _v6_score(d1, d2, d3),
        }

    routes = {
        "golden": _pack_route(g1, g2, g3),
        "direct": _pack_route(r1["direct"], r2["direct"], r3["direct"]),
        "reflex": _pack_route(h1, h2, h3),
        "rigorous": _pack_route(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "generous": _pack_route(gen_s1, gen_s2, gen_s3),
        "hedge": _pack_route(r1["direct"], r2["direct"], r3["direct"]),
        "hedge_locf_s1": _pack_route(r1["locf"], h2, r3["rigorous"]),
        "hedge_mid_s1": _pack_route(r1["midpoint"], h2, r3["rigorous"]),
        "cutoff": _pack_route(cut_s1, cut_s2, cut_s3),
        "cutoff_gap_6h": _pack_route(r1["cutoffs"][6.0], cut_s2, cut_s3),
        "cutoff_gap_24h": _pack_route(r1["cutoffs"][24.0], cut_s2, cut_s3),
        "cutoff_shift_8pct": _pack_route(cut_s1, r2["cutoffs"][8.0], cut_s3),
        "cutoff_shift_16pct": _pack_route(cut_s1, r2["cutoffs"][16.0], cut_s3),
        "cutoff_raw_8wm2": _pack_route(cut_s1, cut_s2, r3["cutoffs"][8.0]),
        "cutoff_raw_16wm2": _pack_route(cut_s1, cut_s2, r3["cutoffs"][16.0]),
        "S1_dropped": _pack_route(h1, g2, g3),
        "S2_dropped": _pack_route(g1, h2, g3),
        "S3_dropped": _pack_route(g1, g2, h3),
        "S1_alone": _pack_route(g1, h2, h3),
        "S2_alone": _pack_route(h1, g2, h3),
        "S3_alone": _pack_route(h1, h2, g3),
        "ofs_S1": _pack_route(r1["one_fact"], g2, g3),
        "ofs_S2": _pack_route(g1, r2["one_fact"], g3),
        "ofs_S3": _pack_route(g1, g2, r3["one_fact"]),
        "over_S1": _pack_route(r1["over"], g2, g3),
        "over_S2": _pack_route(g1, r2["over"], g3),
        "over_S3": _pack_route(g1, g2, r3["over"]),
    }

    # Single-step named variants for writeup & workbook
    single_step_variants = []
    for nm, d in zip(v1_names, v1s):
        single_step_variants.append({
            "step": "step1", "name": nm,
            "values": {o: round(float(d[o]), 2) for o in WD.OBSERVATORIES},
            "call": _call_set(_sum3(d, g2, g3)),
        })
    for nm, d in zip(v2_names, v2s):
        single_step_variants.append({
            "step": "step2", "name": nm,
            "values": {o: round(float(d[o]), 2) for o in WD.OBSERVATORIES},
            "call": _call_set(_sum3(g1, d, g3)),
        })
    for nm, d in zip(v3_names, v3s):
        single_step_variants.append({
            "step": "step3", "name": nm,
            "values": {o: round(float(d[o]), 2) for o in WD.OBSERVATORIES},
            "call": _call_set(_sum3(g1, g2, d)),
        })

    # Forcing perturbations (+-20% on each step's fitted shift from rival)
    perturbations = []
    for lbl, idx in [("S1", 0), ("S2", 1), ("S3", 2)]:
        for factor in (0.80, 1.20):
            d1, d2, d3 = dict(g1), dict(g2), dict(g3)
            if idx == 0:
                d1 = {o: r1["rigorous"][o] + factor * (g1[o] - r1["rigorous"][o]) for o in WD.OBSERVATORIES}
            elif idx == 1:
                d2 = {o: r2["hurried"][o] + factor * (g2[o] - r2["hurried"][o]) for o in WD.OBSERVATORIES}
            else:
                d3 = {o: r3["rigorous"][o] + factor * (g3[o] - r3["rigorous"][o]) for o in WD.OBSERVATORIES}
            tp = _sum3(d1, d2, d3)
            pc = _call_set(tp)
            min_m = min(abs(tp[o] - WD.LINE) for o in WD.OBSERVATORIES)
            perturbations.append({
                "input": f"{lbl} fitted shift x{factor:.2f}",
                "name": f"{lbl}_effect_x{factor:.2f}",
                "answer": pc,
                "holds": pc == call_golden,
                "min_margin_h": round(float(min_m), 2),
            })

    am = P["meta"]
    conformed_archive_counts = {
        "pyranometer_unique_rows": int(am["pyranometer_unique_rows"]),
        "drift_unique_rows": int(am["drift_unique_rows"]),
        "baro_unique_rows": int(am["baro_unique_rows"]),
        "alerts_unique_rows": int(am["alerts_unique_rows"]),
        "residuals_unique_rows": int(am["residuals_unique_rows"]),
    }
    raw_archive_counts = {
        "pyranometer_unique_rows": int(am["pyranometer_raw_rows"]),
        "drift_unique_rows": int(am["drift_raw_rows"]),
        "baro_unique_rows": int(am["baro_raw_rows"]),
        "alerts_unique_rows": int(am["alerts_raw_rows"]),
        "residuals_unique_rows": int(am["residuals_raw_rows"]),
    }

    model_constants = {
        "l2_reg_map": 0.02,
        "z_crit_median_mad": 3.5,
        "z_crit_trimmed_iqr": 3.0,
        "z_crit_huber_sd": 4.0,
        "cusum_threshold": 5.5,
        "cusum_slack": 1.5,
        "cusum_floor": 2.5,
        "quiet_mask_lo": 10,
        "quiet_mask_hi": 22,
        "onset_win_lo": 9,
        "onset_win_hi": 10,
        "alt_win_lo": 10,
        "alt_win_hi": 6,
        "f3_win_lo": 9,
        "f3_win_hi": 20,
        "alert_thresh_wm2": float(WD.ALERT_THRESH_WM2),
        "n_years": int(WD.N_YEARS),
        "n_days": int(WD.N_DAYS),
        "n_hours_s3": int(WD.N_HOURS_S3),
        "n_enc_hist": int(WD.N_ENC_HIST),
        "n_enc_active": int(WD.N_ENC_ACTIVE),
        "n_quarters": int(WD.N_QUARTERS),
        "n_weeks": int(WD.N_WEEKS),
        "quarter_age_step_yr": 0.25,
        "hpa_per_kpa": 10.0,
        "lag_hours_s3": 3,
        "over_s1_mult": 3.45,
        "over_s2_mult": 2.10,
        "over_s3_mult": 1.45,
        "perturb_pct": 20.0,
        "band_floor_pct": 3.0,
        "cut_s1_hours": [6.0, 12.0, 24.0],
        "cut_s2_pct": [8.0, 12.0, 16.0],
        "cut_s3_wm2": [8.0, 12.0, 16.0],
    }

    figures = {
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "archive_close": WD.ARCHIVE_CLOSE,
        "ceiling_h": WD.LINE,
        "n_observatories": WD.N_OBS,
        "n_suspended": len(call_golden),
        "n_certified": len(cert_golden),
        "call_suspended": call_golden,
        "call_certified": cert_golden,
        "cutoff_call": routes["cutoff"]["call"],
        "cutoff_n_suspended": routes["cutoff"]["n_suspended"],
        "cartesian_variant_count": len(v1s) * len(v2s) * len(v3s),
        "cartesian_flips": int(cartesian_flips),
        "cartesian_min_clearance_h": round(float(min_clearance), 2),
        "min_margin_to_spread_ratio": round(float(min_ms_ratio), 2),
        "F1_PampaSalar_Pyranometer": round(float(g1["Pampa Salar"]), 2),
        "F2_VallenarBasin_Pyranometer": round(float(g1["Vallenar Basin"]), 2),
        "F3_ElquiRidge_EnclosureDrift": round(float(g2["Elqui Ridge"]), 2),
        "F4_CopiapoMesa_EnclosureDrift": round(float(g2["Copiapo Mesa"]), 2),
        "F5_HuascoBench_SpectralFaults": round(float(g3["Huasco Bench"]), 2),
        "F6_TaltalBluff_SpectralFaults": round(float(g3["Taltal Bluff"]), 2),
        "conformed_archive_counts": conformed_archive_counts,
        "raw_archive_counts": raw_archive_counts,
        "step1_golden": {o: round(float(g1[o]), 2) for o in WD.OBSERVATORIES},
        "step2_golden": {o: round(float(g2[o]), 2) for o in WD.OBSERVATORIES},
        "step3_golden": {o: round(float(g3[o]), 2) for o in WD.OBSERVATORIES},
        "step1_golden_exact": {o: round(float(g1[o]), 6) for o in WD.OBSERVATORIES},
        "step2_golden_exact": {o: round(float(g2[o]), 6) for o in WD.OBSERVATORIES},
        "step3_golden_exact": {o: round(float(g3[o]), 6) for o in WD.OBSERVATORIES},
        "total_golden": {o: round(float(tot_g[o]), 2) for o in WD.OBSERVATORIES},
        "step1_bands": b1,
        "step2_bands": b2,
        "step3_bands": b3,
        "observatory_table": obs_table,
        "routes": routes,
        "single_step_variants": single_step_variants,
        "perturbations": perturbations,
        "falsification": falsification,
        "step1_diag": s1_diag,
        "step2_diag": s2_diag,
        "step3_diag": s3_diag,
        "model_constants": model_constants,
        "archive_meta": am,
    }

    # Build effort.json matching effort.py v6 schema
    effort = {
        "rubric": "v6",
        "steps": {
            "step1": {
                "title": "Broadband pyranometer out-of-tolerance daylight hours (2-state MMPP occupancy)",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "Ventilated pyrheliometer enclosure thermal-drift hours (manifold pressure-sign interaction)",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "Primary spectral-tracker fault hours (de-synopted own-norm cascade onset)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R0",
                "name": "Conformed 2022-2026 radiometry archive row counts",
                "graded_as": "Step-by-Step (ungraded Layer 1 conformance)",
                "figure": "conformed_archive_counts",
                "depends": [],
                "independent": "AURCC_Accreditation_Terms_FY26_27.pdf Section 2.2 deduplication and unit rules",
                "golden": conformed_archive_counts,
                "passes": {
                    "quick": raw_archive_counts,
                    "careful": conformed_archive_counts,
                    "thorough": conformed_archive_counts,
                },
            },
            {
                "id": "R1a",
                "name": "Pampa Salar 2027/28 broadband pyranometer out-of-tolerance hours",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "F1_PampaSalar_Pyranometer",
                "depends": [],
                "independent": "pyranometer_check_events.csv and solar_observing_calendar.csv",
                "golden": round(float(g1["Pampa Salar"]), 2),
                "band": b1["Pampa Salar"],
                "precedent": ["L22", "L28"],
                "passes": {
                    "quick": round(float(h1["Pampa Salar"]), 2),
                    "careful": round(float(r1["rigorous"]["Pampa Salar"]), 2),
                    "thorough": round(float(g1["Pampa Salar"]), 2),
                },
            },
            {
                "id": "R1b",
                "name": "Vallenar Basin 2027/28 broadband pyranometer out-of-tolerance hours",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "F2_VallenarBasin_Pyranometer",
                "depends": [],
                "independent": "pyranometer_check_events.csv and solar_observing_calendar.csv",
                "golden": round(float(g1["Vallenar Basin"]), 2),
                "band": b1["Vallenar Basin"],
                "precedent": ["L22", "N05"],
                "passes": {
                    "quick": round(float(h1["Vallenar Basin"]), 2),
                    "careful": round(float(r1["rigorous"]["Vallenar Basin"]), 2),
                    "thorough": round(float(g1["Vallenar Basin"]), 2),
                },
            },
            {
                "id": "R2a",
                "name": "Elqui Ridge 2027/28 pyrheliometer enclosure thermal-drift hours",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "F3_ElquiRidge_EnclosureDrift",
                "depends": [],
                "independent": "enclosure_drift_quarterly.csv, manifold_barometry_weekly.csv, and purge_operating_roster.csv",
                "golden": round(float(g2["Elqui Ridge"]), 2),
                "band": b2["Elqui Ridge"],
                "precedent": ["L130", "L24", "L28"],
                "passes": {
                    "quick": round(float(h2["Elqui Ridge"]), 2),
                    "careful": round(float(r2["rigorous"]["Elqui Ridge"]), 2),
                    "thorough": round(float(g2["Elqui Ridge"]), 2),
                },
            },
            {
                "id": "R2b",
                "name": "Copiapo Mesa 2027/28 pyrheliometer enclosure thermal-drift hours",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "F4_CopiapoMesa_EnclosureDrift",
                "depends": [],
                "independent": "enclosure_drift_quarterly.csv, manifold_barometry_weekly.csv, and purge_operating_roster.csv",
                "golden": round(float(g2["Copiapo Mesa"]), 2),
                "band": b2["Copiapo Mesa"],
                "precedent": ["L130", "L03"],
                "passes": {
                    "quick": round(float(h2["Copiapo Mesa"]), 2),
                    "careful": round(float(r2["rigorous"]["Copiapo Mesa"]), 2),
                    "thorough": round(float(g2["Copiapo Mesa"]), 2),
                },
            },
            {
                "id": "R3a",
                "name": "Huasco Bench 2027/28 primary spectral-tracker fault hours",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "F5_HuascoBench_SpectralFaults",
                "depends": [],
                "independent": "spectral_residuals_hourly.csv, spectral_alert_events.csv, and spectral_duty_schedule.csv",
                "golden": round(float(g3["Huasco Bench"]), 2),
                "band": b3["Huasco Bench"],
                "precedent": ["L26", "L28"],
                "passes": {
                    "quick": round(float(h3["Huasco Bench"]), 2),
                    "careful": round(float(r3["rigorous"]["Huasco Bench"]), 2),
                    "thorough": round(float(g3["Huasco Bench"]), 2),
                },
            },
            {
                "id": "R3b",
                "name": "Taltal Bluff 2027/28 primary spectral-tracker fault hours",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "F6_TaltalBluff_SpectralFaults",
                "depends": [],
                "independent": "spectral_residuals_hourly.csv, spectral_alert_events.csv, and spectral_duty_schedule.csv",
                "golden": round(float(g3["Taltal Bluff"]), 2),
                "band": b3["Taltal Bluff"],
                "precedent": ["L26", "L32"],
                "passes": {
                    "quick": round(float(h3["Taltal Bluff"]), 2),
                    "careful": round(float(r3["rigorous"]["Taltal Bluff"]), 2),
                    "thorough": round(float(g3["Taltal Bluff"]), 2),
                },
            },
            {
                "id": "R7",
                "name": "2027/28 ISO-9060 Class-A certification suspension set",
                "graded_as": "Recommendation",
                "figure": "call_suspended",
                "depends": ["R1a", "R1b", "R2a", "R2b", "R3a", "R3b"],
                "independent": "",
                "ordered": False,
                "golden": call_golden,
                "precedent": ["L107", "N25"],
                "passes": {
                    "quick": routes["reflex"]["call"],
                    "careful": routes["rigorous"]["call"],
                    "thorough": call_golden,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Pyranometer verification checks arrive at continuous-time state-dependent intensities that rise during faults on polled observatories and drop during faults on uplink-throttled observatories.",
                "rescues": ["R1a", "R1b"],
            },
            {
                "sentence": "Positively pressurized and negatively pressurized pyrheliometer enclosures respond with opposite signs to scheduled purge-flow shifts once local Andean barometric pressure is subtracted from supply pressure.",
                "rescues": ["R2a", "R2b"],
            },
            {
                "sentence": "High-gain downstream spectral trackers cross the uniform 15 W/m^2 alarm threshold earlier and peak higher than quiet slow-ramping upstream origins after regional synoptic aerosol variation is stripped.",
                "rescues": ["R3a", "R3b"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": call_golden, "golden": True},
            {"name": "direct", "answer": routes["direct"]["call"]},
            {"name": "reflex", "answer": routes["reflex"]["call"]},
            {"name": "rigorous", "answer": routes["rigorous"]["call"]},
            {"name": "generous", "answer": routes["generous"]["call"]},
            {"name": "hedge", "answer": routes["hedge"]["call"]},
            {"name": "hedge_locf_s1", "answer": routes["hedge_locf_s1"]["call"]},
            {"name": "hedge_mid_s1", "answer": routes["hedge_mid_s1"]["call"]},
            {"name": "cutoff", "answer": routes["cutoff"]["call"]},
            {"name": "cutoff_gap_6h", "answer": routes["cutoff_gap_6h"]["call"]},
            {"name": "cutoff_gap_24h", "answer": routes["cutoff_gap_24h"]["call"]},
            {"name": "cutoff_shift_8pct", "answer": routes["cutoff_shift_8pct"]["call"]},
            {"name": "cutoff_shift_16pct", "answer": routes["cutoff_shift_16pct"]["call"]},
            {"name": "cutoff_raw_8wm2", "answer": routes["cutoff_raw_8wm2"]["call"]},
            {"name": "cutoff_raw_16wm2", "answer": routes["cutoff_raw_16wm2"]["call"]},
            {"name": "S1_dropped", "answer": routes["S1_dropped"]["call"]},
            {"name": "S2_dropped", "answer": routes["S2_dropped"]["call"]},
            {"name": "S3_dropped", "answer": routes["S3_dropped"]["call"]},
            {"name": "ofs_S1", "answer": routes["ofs_S1"]["call"]},
            {"name": "ofs_S2", "answer": routes["ofs_S2"]["call"]},
            {"name": "ofs_S3", "answer": routes["ofs_S3"]["call"]},
            {"name": "over_S1", "answer": routes["over_S1"]["call"]},
            {"name": "over_S2", "answer": routes["over_S2"]["call"]},
            {"name": "over_S3", "answer": routes["over_S3"]["call"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": call_golden,
            "golden_family": [
                {"name": f"{v['step']}:{v['name']}", "answer": v["call"]}
                for v in single_step_variants
            ],
            "perturbations": [
                {"input": p["input"], "answer": p["answer"], "min_margin_h": p["min_margin_h"]}
                for p in perturbations
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": call_golden,
            "reflex_route": {"answer": routes["reflex"]["call"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "continuous-time 2-state MMPP MLE for bidirectional state-dependent pyranometer check intensity",
                    "precedent": ["L22", "L28", "N05"],
                    "dropped": {
                        "answer": routes["S1_dropped"]["call"],
                        "results_moved": ["R1a", "R1b"],
                    },
                    "alone": {
                        "answer": routes["S1_alone"]["call"],
                        "results_rescued": ["R1a", "R1b"],
                    },
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "altitude-masked manifold gauge-pressure sign interacted with signed purge-flow shift",
                    "precedent": ["L130", "L24", "L03"],
                    "dropped": {
                        "answer": routes["S2_dropped"]["call"],
                        "results_moved": ["R2a", "R2b"],
                    },
                    "alone": {
                        "answer": routes["S2_alone"]["call"],
                        "results_rescued": ["R2a", "R2b"],
                    },
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "cross-observatory synoptic aerosol stripping and own-norm onset dating of spectral tracker cascades",
                    "precedent": ["L26", "L28", "L32"],
                    "dropped": {
                        "answer": routes["S3_dropped"]["call"],
                        "results_moved": ["R3a", "R3b"],
                    },
                    "alone": {
                        "answer": routes["S3_alone"]["call"],
                        "results_rescued": ["R3a", "R3b"],
                    },
                },
                {
                    "id": "R0",
                    "kind": "reflex",
                    "name": "Layer 1 mixed date normalization, exact upload batch deduplication, and kPa/hPa unit harmonization",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    if write_files:
        fig_path = os.path.join(HERE, "figures.json")
        eff_path = os.path.join(HERE, "effort.json")
        with open(fig_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(eff_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")
    return figures, effort


if __name__ == "__main__":
    fig, eff = compute_all()
    print(f"Suspended ({fig['n_suspended']}): {fig['call_suspended']}")
    print(f"Certified ({fig['n_certified']}): {fig['call_certified']}")
    print(f"Cartesian flips: {fig['cartesian_flips']}/{fig['cartesian_variant_count']}, min clearance: {fig['cartesian_min_clearance_h']} h, min M/S: {fig['min_margin_to_spread_ratio']}x")
