#!/usr/bin/env python3
"""task6/generator/core.py: Architecture 9 core proof for Setouchi Precision Photonics K.K. (SPP)
2027 Automotive Grade-1 Line Qualification across seven Kansai optoelectronic wafer lines.

Three strictly independent, all-hard, 1D-masked statistical distribution steps on disjoint raw records:
  - Step 1 (S1, axis `what`): Cross-classified analyzer calibration-epoch variance deconvolution of
    upper-tail lot assay non-conformance (true lot concentration X_i > 20.0 ppm). Zero-mean random
    gain offsets reset at each CALIBRATION_RESET in the separate analyzer service log inflate
    Var(log Y) while cancelling out inside same-epoch lot replicates, leaving 1D plots by analyzer,
    date, and days-since-calibration flat and tricking both raw counts and 1-way Empirical Bayes
    into massively over-counting true exceedances (while plug-in EB point counts under-count).
  - Step 2 (S2, axis `who`): Sequential-MAR stochastic Dodge CSP-1 adaptive skip-lot surveillance on
    visual QC lot inspections. Inspection probability jumps from pi_calm = 0.09 to pi_alert = 0.90
    after any rejected lot during autocorrelated process excursions (cleared after 6 consecutive
    clean inspections). Raw, unweighted, and grade-stratified GLM inspected rates massively
    over-count true 2027 grade-weighted visual reject rates; 1-step prev-reject IPW and backward-gap
    weighting still over-count; forward-gap and routine-only cutoffs under-count. Sequential IPW,
    Hajek, HT, Post-Stratification, AIPW, and ignorable-MAR 2-state HMM all converge tightly.
  - Step 3 (S3, axis `when`): Hourly coincident ambient-temperature x operating-load thermal-stress
    hazard (above a baseline mechanical floor) deconvolved from daily burn-in fault counts. Daily
    marginal distributions of temperature and load (mean, max, min, SD, and daily mean*mean) are
    invariant to shifting production between daytime (in-phase) and overnight (anti-phase) schedules,
    so trailing rates, additive marginal models, and daily summary Poisson GLMs massively over-count
    night-shifted lines (KOB-03) and under-count day-shifted lines (AMA-06). Daily-sum hourly Poisson
    MLE, Arrhenius, power-load, quadratic, softplus hinge, 2nd-order cumulant MGF, and fine 2D
    nonparametric binned hourly hazard models all converge tightly.

Run:
    python3 task6/generator/core.py
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, special

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"),
)
import corelib

SEED = 60901
THRESHOLD = 60.0          # Mandatory Line Remediation iff Projected 2027 Total Exception Rate >= 60.0 / 1,000 lots
SPEC_2027_PPM = 20.0      # Filed 2027 Automotive Grade-1 impurity limit (tightened from 25.0 ppm legacy spec)
LOG_SPEC = math.log(SPEC_2027_PPM)

LINES = ["AMA-06", "HIM-04", "KOB-03", "KYO-02", "NAR-07", "OSA-01", "SAK-05"]
G = len(LINES)
LINE_IDX = {name: i for i, name in enumerate(LINES)}


def _norm_sf(z):
    return 0.5 * special.erfc(np.asarray(z, dtype=float) / math.sqrt(2.0))


# =============================================================================
# STEP 1 (S1): Cross-Classified Calibration-Epoch Variance Deconvolution
# =============================================================================
def simulate_step1(rng):
    """Simulate 2024-2026 lot assay readings across 7 lines and 14 Kansai lab analyzers."""
    n_analyzers = 14
    n_days = 1096  # 2024-01-01 to 2026-12-31
    sigma_cal = 0.215
    sigma_eps = 0.152

    # Per-line true log-ppm distributions: (sigma_X, distance d = log(20) - mu)
    # Graded lines span three cleanly separated inflation ratios under universal sigma_cal = 0.215:
    #   OSA-01 (~6.8x, Gold/Rigor=0.15), SAK-05 (~3.8x, Gold/Rigor=0.26, trim_25 ~2.0x over!), HIM-04 (~1.6x, Gold/Rigor=0.62).
    s1_params = {
        "AMA-06": (0.310, 0.675),  # true ~14.7/1k
        "HIM-04": (0.360, 0.675),  # true ~30.4/1k (rigor ~54/1k, ratio 1.78x; S1 plug-in EB over-corr drops to ~14/1k!)
        "KOB-03": (0.390, 0.900),  # true ~10.5/1k (rigor ~20/1k -> KOB stays < 60 under S1 alone!)
        "KYO-02": (0.420, 0.960),  # true ~11.1/1k (rigor ~19/1k -> KYO stays < 60 under S1 alone!)
        "NAR-07": (0.210, 0.525),  # true ~6.2/1k  (rigor ~36/1k -> NAR stays < 60 under S1 alone!)
        "OSA-01": (0.152, 0.330),  # true ~15.0/1k (rigor ~98/1k, ratio 6.5x -> OPENED by S1: 42 -> 125!)
        "SAK-05": (0.252, 0.548),  # true ~14.8/1k (rigor ~42/1k, ratio 2.85x; trim_25 ~23/1k -> OUT of band!)
    }

    epoch_starts = []
    epoch_analyzer = []
    anl_epoch_bounds = []
    eid = 0
    for a in range(n_analyzers):
        bounds = [0]
        cur = int(rng.integers(10, 24))
        while cur < n_days:
            bounds.append(cur)
            cur += int(rng.integers(16, 28))
        anl_epoch_bounds.append(np.array(bounds, dtype=int))
        for b in bounds:
            epoch_starts.append(b)
            epoch_analyzer.append(a)
            eid += 1
    n_epochs = eid
    epoch_starts = np.array(epoch_starts, dtype=int)
    epoch_analyzer = np.array(epoch_analyzer, dtype=int)
    anl_epoch_offset = np.zeros(n_analyzers, dtype=int)
    c = 0
    for a in range(n_analyzers):
        anl_epoch_offset[a] = c
        c += len(anl_epoch_bounds[a])

    eta_true = rng.normal(0.0, sigma_cal, size=n_epochs)

    # Two Kansai metrology labs (connected with 20% cross-lab overflow):
    # Lab A (anl 0..6): OSA-01 (high mu=2.67) paired with low-mu lines KOB-03 (2.10) & KYO-02 (2.03) -> lab mean ~2.27
    # Lab B (anl 7..13): HIM-04 (2.36), SAK-05 (2.42), AMA-06 (2.32), NAR-07 (2.47) -> lab mean ~2.39
    lab_a_lines = {LINE_IDX["OSA-01"], LINE_IDX["KOB-03"], LINE_IDX["KYO-02"]}
    routing = np.zeros((G, n_analyzers), dtype=float)
    for g in range(G):
        if g in lab_a_lines:
            w = np.array([0.115 if a < 7 else 0.028 for a in range(n_analyzers)], dtype=float)
        else:
            w = np.array([0.028 if a < 7 else 0.115 for a in range(n_analyzers)], dtype=float)
        w[(2 * g) % n_analyzers] *= 1.8
        routing[g] = w / w.sum()

    n_lots_per_line = 4200
    n_lots = G * n_lots_per_line
    lot_line = np.repeat(np.arange(G), n_lots_per_line)
    lot_day = rng.integers(0, n_days, size=n_lots)
    lot_year = np.where(lot_day < 366, 2024, np.where(lot_day < 731, 2025, 2026))
    lot_m = rng.choice([2, 3, 4], size=n_lots, p=[0.25, 0.50, 0.25])

    theta_true = np.zeros(n_lots, dtype=float)
    truth_s1 = {}
    for g, name in enumerate(LINES):
        sig_x, d = s1_params[name]
        mu_g = LOG_SPEC - d
        mask = lot_line == g
        theta_true[mask] = rng.normal(mu_g, sig_x, size=mask.sum())
        truth_s1[name] = float(1000.0 * _norm_sf(d / sig_x))

    tot_reads = int(lot_m.sum())
    read_lot = np.repeat(np.arange(n_lots), lot_m)
    read_line = lot_line[read_lot]
    read_year = lot_year[read_lot]
    read_anl = np.zeros(tot_reads, dtype=int)
    read_day = np.zeros(tot_reads, dtype=int)
    read_epoch = np.zeros(tot_reads, dtype=int)

    lot_primary_anl = np.zeros(n_lots, dtype=int)
    for g in range(G):
        mask = lot_line == g
        lot_primary_anl[mask] = rng.choice(n_analyzers, size=mask.sum(), p=routing[g])
    lot_is_split = rng.random(n_lots) < 0.14

    pos = 0
    for i in range(n_lots):
        m = int(lot_m[i])
        g = int(lot_line[i])
        a0 = int(lot_primary_anl[i])
        d0 = int(lot_day[i])
        b0 = anl_epoch_bounds[a0]
        ep0 = int(anl_epoch_offset[a0] + np.searchsorted(b0, d0, side="right") - 1)
        read_anl[pos:pos + m] = a0
        read_day[pos:pos + m] = d0
        read_epoch[pos:pos + m] = ep0
        if lot_is_split[i]:
            if rng.random() < 0.60:
                a1 = int(rng.choice(n_analyzers, p=routing[g]))
                if a1 == a0:
                    a1 = (a0 + 1) % n_analyzers
                d1 = min(n_days - 1, d0 + int(rng.integers(0, 5)))
            else:
                a1 = a0
                d1 = min(n_days - 1, d0 + int(rng.integers(14, 34)))
            b1 = anl_epoch_bounds[a1]
            ep1 = int(anl_epoch_offset[a1] + np.searchsorted(b1, d1, side="right") - 1)
            read_anl[pos + m - 1] = a1
            read_day[pos + m - 1] = d1
            read_epoch[pos + m - 1] = ep1
        pos += m

    read_days_since_cal = read_day - epoch_starts[read_epoch]
    eps = rng.normal(0.0, sigma_eps, size=tot_reads)
    log_y = theta_true[read_lot] + eta_true[read_epoch] + eps
    y_ppm = np.round(np.exp(log_y), 3)
    log_y_obs = np.log(y_ppm)

    return {
        "truth": truth_s1,
        "params": s1_params,
        "sigma_cal_true": sigma_cal,
        "sigma_eps_true": sigma_eps,
        "n_lots": n_lots,
        "n_epochs": n_epochs,
        "n_analyzers": n_analyzers,
        "lot_line": lot_line,
        "lot_year": lot_year,
        "lot_m": lot_m,
        "read_lot": read_lot,
        "read_line": read_line,
        "read_year": read_year,
        "read_anl": read_anl,
        "read_epoch": read_epoch,
        "read_days_since_cal": read_days_since_cal,
        "y_ppm": y_ppm,
        "log_y": log_y_obs,
        "epoch_analyzer": epoch_analyzer,
    }


def _s1_fit_crossed_components(log_y, read_lot, read_line, read_epoch, n_lots, n_epochs, mask=None):
    """Joint two-way REML / BLUP crossed-random-effects solver using ONLY observable arrays."""
    if mask is not None:
        log_y = log_y[mask]
        read_lot = read_lot[mask]
        read_line = read_line[mask]
        read_epoch = read_epoch[mask]

    uniq_lots, lot_inv = np.unique(read_lot, return_inverse=True)
    uniq_eps, ep_inv = np.unique(read_epoch, return_inverse=True)
    L = len(uniq_lots)
    E = len(uniq_eps)

    lot_line_sub = np.zeros(L, dtype=int)
    lot_line_sub[lot_inv] = read_line
    lot_counts = np.bincount(lot_inv, minlength=L)

    pair_key = lot_inv.astype(np.int64) * E + ep_inv.astype(np.int64)
    _, p_inv, p_cnt = np.unique(pair_key, return_inverse=True, return_counts=True)
    p_mean = np.bincount(p_inv, weights=log_y) / p_cnt
    ss_within = np.sum((log_y - p_mean[p_inv]) ** 2)
    df_within = int(np.sum(p_cnt - 1))
    sigma_eps2 = ss_within / max(df_within, 1)

    p_lot = np.zeros(len(p_cnt), dtype=int)
    p_ep = np.zeros(len(p_cnt), dtype=int)
    p_line = np.zeros(len(p_cnt), dtype=int)
    p_lot[p_inv] = lot_inv
    p_ep[p_inv] = ep_inv
    p_line[p_inv] = read_line

    mu_g = np.array([np.mean(p_mean[p_line == g]) for g in range(G)], dtype=float)
    resid0 = p_mean - mu_g[p_line]
    ep_n = np.bincount(p_ep, minlength=E)
    ep_sum_r = np.bincount(p_ep, weights=resid0, minlength=E)
    ep_sum_r2 = np.bincount(p_ep, weights=resid0 ** 2, minlength=E)
    sigma_cal2_mom = max(1e-6, float(np.sum(ep_sum_r ** 2 - ep_sum_r2)) / max(int(np.sum(ep_n * (ep_n - 1))), 1))

    sigma_x2_g = np.full(G, 0.08, dtype=float)
    sigma_cal2 = sigma_cal2_mom
    eta_hat = np.zeros(E, dtype=float)
    var_eta = np.full(E, sigma_cal2, dtype=float)

    for _ in range(25):
        v_p = sigma_x2_g[p_line] + sigma_eps2 / p_cnt
        w_p = 1.0 / np.maximum(v_p, 1e-6)
        for g in range(G):
            mg = p_line == g
            mu_g[g] = float(np.sum(w_p[mg] * (p_mean[mg] - eta_hat[p_ep[mg]])) / np.sum(w_p[mg]))
        r_no_eta = p_mean - mu_g[p_line]
        w_ep = np.bincount(p_ep, weights=w_p, minlength=E)
        wr_ep = np.bincount(p_ep, weights=w_p * r_no_eta, minlength=E)
        inv_cal = 1.0 / max(sigma_cal2, 1e-6)
        eta_hat = wr_ep / (w_ep + inv_cal)
        eta_hat -= np.mean(eta_hat)
        var_eta = 1.0 / (w_ep + inv_cal)
        sigma_cal2 = max(1e-6, float(np.mean(eta_hat ** 2 + var_eta)))

        adj_obs = p_mean - eta_hat[p_ep]
        lot_adj_mean = np.bincount(p_lot, weights=p_cnt * adj_obs, minlength=L) / lot_counts
        lot_eta_absorb = np.bincount(p_lot, weights=(p_cnt ** 2) * var_eta[p_ep], minlength=L) / (lot_counts ** 2)
        for g in range(G):
            mg = lot_line_sub == g
            raw_v = float(np.mean((lot_adj_mean[mg] - mu_g[g]) ** 2))
            sigma_x2_g[g] = max(1e-5, raw_v + float(np.mean(lot_eta_absorb[mg])) - sigma_eps2 * float(np.mean(1.0 / lot_counts[mg])))

    return {
        "mu_g": mu_g,
        "eta_hat": eta_hat,
        "var_eta": var_eta,
        "sigma_eps2": float(sigma_eps2),
        "sigma_cal2": float(sigma_cal2),
        "sigma_cal2_mom": float(sigma_cal2_mom),
        "sigma_x2_g": sigma_x2_g,
        "lot_adj_mean": lot_adj_mean,
        "lot_eta_absorb": lot_eta_absorb,
        "lot_line_sub": lot_line_sub,
        "lot_counts": lot_counts,
        "p_lot": p_lot,
        "p_ep": p_ep,
        "p_line": p_line,
        "p_mean": p_mean,
        "p_cnt": p_cnt,
    }


def run_step1_estimators(d1):
    """Run golden, 9 blind defensible variants, strong-run rivals, shortcuts, and F1 falsification."""
    log_y = d1["log_y"]
    read_lot = d1["read_lot"]
    read_line = d1["read_line"]
    read_epoch = d1["read_epoch"]
    read_anl = d1["read_anl"]
    read_year = d1["read_year"]
    n_lots = d1["n_lots"]
    n_epochs = d1["n_epochs"]
    lot_line = d1["lot_line"]
    lot_m = d1["lot_m"]

    fit_full = _s1_fit_crossed_components(log_y, read_lot, read_line, read_epoch, n_lots, n_epochs)
    golden = {
        name: float(1000.0 * _norm_sf((LOG_SPEC - fit_full["mu_g"][g]) / math.sqrt(fit_full["sigma_x2_g"][g])))
        for g, name in enumerate(LINES)
    }

    variants = {}
    variants["S1_v1_reml_crossed"] = dict(golden)

    # V2: BLUP posterior predictive exceedance integration
    v2 = {}
    for g, name in enumerate(LINES):
        mg = fit_full["lot_line_sub"] == g
        sx2 = fit_full["sigma_x2_g"][g]
        obs = fit_full["lot_adj_mean"][mg]
        mu = fit_full["mu_g"][g]
        sd_obs = float(np.std(obs, ddof=1))
        nv = fit_full["sigma_eps2"] / fit_full["lot_counts"][mg]
        obs_u = mu + (obs - mu) * math.sqrt((sx2 + float(np.mean(nv))) / max(sd_obs ** 2, 1e-8))
        shrink = sx2 / (sx2 + nv)
        post_mean = mu + shrink * (obs_u - mu)
        post_sd = np.sqrt(sx2 * (1.0 - shrink))
        v2[name] = float(1000.0 * np.mean(_norm_sf((LOG_SPEC - post_mean) / post_sd)))
    variants["S1_v2_blup_post_prob"] = v2

    # V3: Pure Method-of-Moments pair-covariance deconvolution
    lot_mean = np.bincount(read_lot, weights=log_y, minlength=n_lots) / lot_m
    mu_mom = np.array([np.mean(lot_mean[lot_line == g]) for g in range(G)])
    p_lot, p_cnt = fit_full["p_lot"], fit_full["p_cnt"]
    lot_ep_w2 = np.bincount(p_lot, weights=p_cnt ** 2, minlength=n_lots) / (lot_m ** 2)
    v3 = {}
    for g, name in enumerate(LINES):
        mg = lot_line == g
        var_bar = float(np.var(lot_mean[mg], ddof=1))
        sx2 = max(1e-5, var_bar - float(np.mean(lot_ep_w2[mg])) * fit_full["sigma_cal2_mom"]
                  - fit_full["sigma_eps2"] * float(np.mean(1.0 / lot_m[mg])))
        v3[name] = float(1000.0 * _norm_sf((LOG_SPEC - mu_mom[g]) / math.sqrt(sx2)))
    variants["S1_v3_pair_cov_mom"] = v3

    # V4: Two-way OLS Fixed Effects (unshrunk mu_g + eta_e) with exact DOF variance debiasing
    p_ep, p_line, p_mean = fit_full["p_ep"], fit_full["p_line"], fit_full["p_mean"]
    E = n_epochs
    mu_fe = mu_mom.copy()
    eta_fe = np.zeros(E, dtype=float)
    ep_cnt_p = np.maximum(np.bincount(p_ep, minlength=E), 1)
    for _ in range(35):
        for g in range(G):
            mg = p_line == g
            mu_fe[g] = float(np.mean(p_mean[mg] - eta_fe[p_ep[mg]]))
        r_fe = p_mean - mu_fe[p_line]
        eta_fe = np.bincount(p_ep, weights=r_fe, minlength=E) / ep_cnt_p
        eta_fe -= np.mean(eta_fe)
    lev_p = 1.0 / ep_cnt_p[p_ep]
    adj_fe = p_mean - eta_fe[p_ep]
    lot_adj_fe = np.bincount(p_lot, weights=p_cnt * adj_fe, minlength=n_lots) / lot_m
    v4 = {}
    for g, name in enumerate(LINES):
        mg_p, mg_l = (p_line == g), (lot_line == g)
        dof_factor = 1.0 - float(np.mean(lev_p[mg_p]))
        raw_v = float(np.mean((lot_adj_fe[mg_l] - mu_fe[g]) ** 2)) / max(dof_factor, 0.5)
        sx2 = max(1e-5, raw_v - fit_full["sigma_eps2"] * float(np.mean(1.0 / lot_m[mg_l])))
        v4[name] = float(1000.0 * _norm_sf((LOG_SPEC - mu_fe[g]) / math.sqrt(sx2)))
    variants["S1_v4_two_way_fe_dof"] = v4

    # V5: Cross-epoch same-lot retest-pair variance identification of sigma_cal^2
    lot_n_eps = np.bincount(p_lot, minlength=n_lots)
    split_lots = np.where(lot_n_eps == 2)[0]
    p_order = np.argsort(p_lot, kind="mergesort")
    p_lot_s, p_mean_s, p_cnt_s = p_lot[p_order], p_mean[p_order], p_cnt[p_order]
    starts = np.searchsorted(p_lot_s, split_lots, side="left")
    diffs = p_mean_s[starts + 1] - p_mean_s[starts]
    eps_term = fit_full["sigma_eps2"] * (1.0 / p_cnt_s[starts] + 1.0 / p_cnt_s[starts + 1])
    sigma_cal2_retest = max(1e-6, 0.5 * float(np.mean(diffs ** 2 - eps_term)))
    v5 = {}
    for g, name in enumerate(LINES):
        mg = lot_line == g
        var_bar = float(np.var(lot_mean[mg], ddof=1))
        sx2 = max(1e-5, var_bar - float(np.mean(lot_ep_w2[mg])) * sigma_cal2_retest
                  - fit_full["sigma_eps2"] * float(np.mean(1.0 / lot_m[mg])))
        v5[name] = float(1000.0 * _norm_sf((LOG_SPEC - fit_full["mu_g"][g]) / math.sqrt(sx2)))
    variants["S1_v5_cross_epoch_retest"] = v5

    # V6: Per-analyzer sigma_cal^2
    ep_anl = d1["epoch_analyzer"]
    anl_sig_cal2 = np.zeros(d1["n_analyzers"], dtype=float)
    r0 = p_mean - fit_full["mu_g"][p_line]
    for a in range(d1["n_analyzers"]):
        eps_a = np.where(ep_anl == a)[0]
        ma = np.isin(p_ep, eps_a)
        en = np.bincount(p_ep[ma], minlength=E)[eps_a]
        sr = np.bincount(p_ep[ma], weights=r0[ma], minlength=E)[eps_a]
        sr2 = np.bincount(p_ep[ma], weights=r0[ma] ** 2, minlength=E)[eps_a]
        anl_sig_cal2[a] = max(1e-6, float(np.sum(sr ** 2 - sr2)) / max(int(np.sum(en * (en - 1))), 1))
    p_anl_cal2 = anl_sig_cal2[ep_anl[p_ep]]
    lot_cal2_eff = np.bincount(p_lot, weights=(p_cnt ** 2) * p_anl_cal2, minlength=n_lots) / (lot_m ** 2)
    v6 = {}
    for g, name in enumerate(LINES):
        mg = lot_line == g
        var_bar = float(np.var(lot_mean[mg], ddof=1))
        sx2 = max(1e-5, var_bar - float(np.mean(lot_cal2_eff[mg]))
                  - fit_full["sigma_eps2"] * float(np.mean(1.0 / lot_m[mg])))
        v6[name] = float(1000.0 * _norm_sf((LOG_SPEC - fit_full["mu_g"][g]) / math.sqrt(sx2)))
    variants["S1_v6_per_analyzer_cal"] = v6

    # V7: Recent 2025-2026 crossed REML
    fit_2526 = _s1_fit_crossed_components(
        log_y, read_lot, read_line, read_epoch, n_lots, n_epochs, mask=(read_year >= 2025)
    )
    variants["S1_v7_recent_2526"] = {
        name: float(1000.0 * _norm_sf((LOG_SPEC - fit_2526["mu_g"][g]) / math.sqrt(fit_2526["sigma_x2_g"][g])))
        for g, name in enumerate(LINES)
    }

    # V8: Single-epoch lots only crossed REML
    fit_single = _s1_fit_crossed_components(
        log_y, read_lot, read_line, read_epoch, n_lots, n_epochs, mask=(lot_n_eps[read_lot] == 1)
    )
    variants["S1_v8_single_ep_lots"] = {
        name: float(1000.0 * _norm_sf((LOG_SPEC - fit_single["mu_g"][g]) / math.sqrt(fit_single["sigma_x2_g"][g])))
        for g, name in enumerate(LINES)
    }

    # V9: Nonparametric rescaled empirical deconvolution
    v9 = {}
    for g, name in enumerate(LINES):
        mg = fit_full["lot_line_sub"] == g
        adj = fit_full["lot_adj_mean"][mg]
        mu = fit_full["mu_g"][g]
        sd_adj = float(np.std(adj, ddof=1))
        sd_true = math.sqrt(fit_full["sigma_x2_g"][g])
        x_deconv = mu + (adj - mu) * (sd_true / max(sd_adj, 1e-6))
        bw = 0.55 * sd_true * (len(x_deconv) ** (-0.2))
        v9[name] = float(1000.0 * np.mean(_norm_sf((LOG_SPEC - x_deconv) / bw)))
    variants["S1_v9_nonparam_rescale"] = v9

    # ---- Rivals, strong-run routes, one-fact shortcut, over-correction ----
    direct = {name: float(1000.0 * np.mean(d1["y_ppm"][read_line == g] > SPEC_2027_PPM))
              for g, name in enumerate(LINES)}
    hurried = {name: float(1000.0 * np.mean(lot_mean[lot_line == g] > LOG_SPEC))
               for g, name in enumerate(LINES)}

    msw_1way = float(np.sum((log_y - lot_mean[read_lot]) ** 2)) / max(int(len(log_y) - n_lots), 1)
    rigorous = {}
    for g, name in enumerate(LINES):
        mg = lot_line == g
        sx2_1way = max(1e-5, float(np.var(lot_mean[mg], ddof=1)) - msw_1way * float(np.mean(1.0 / lot_m[mg])))
        rigorous[name] = float(1000.0 * _norm_sf((LOG_SPEC - mu_mom[g]) / math.sqrt(sx2_1way)))

    anl_fe = np.array([np.mean(log_y[read_anl == a] - mu_mom[read_line[read_anl == a]])
                       for a in range(d1["n_analyzers"])])
    lot_mean_anl = np.bincount(read_lot, weights=log_y - anl_fe[read_anl], minlength=n_lots) / lot_m
    sr_anl_fe = {}
    for g, name in enumerate(LINES):
        mg = lot_line == g
        sx2 = max(1e-5, float(np.var(lot_mean_anl[mg], ddof=1)) - msw_1way * float(np.mean(1.0 / lot_m[mg])))
        sr_anl_fe[name] = float(1000.0 * _norm_sf((LOG_SPEC - float(np.mean(lot_mean_anl[mg]))) / math.sqrt(sx2)))

    dsc = d1["read_days_since_cal"].astype(float)
    r_dsc = log_y - mu_mom[read_line]
    slope_dsc = float(np.cov(dsc, r_dsc)[0, 1] / np.var(dsc))
    lot_mean_dsc = np.bincount(read_lot, weights=log_y - slope_dsc * (dsc - np.mean(dsc)), minlength=n_lots) / lot_m
    sr_days_cal = {}
    for g, name in enumerate(LINES):
        mg = lot_line == g
        sx2 = max(1e-5, float(np.var(lot_mean_dsc[mg], ddof=1)) - msw_1way * float(np.mean(1.0 / lot_m[mg])))
        sr_days_cal[name] = float(1000.0 * _norm_sf((LOG_SPEC - float(np.mean(lot_mean_dsc[mg]))) / math.sqrt(sx2)))

    sr_raw_ln = {
        name: float(1000.0 * _norm_sf((LOG_SPEC - float(np.mean(log_y[read_line == g])))
                                      / float(np.std(log_y[read_line == g], ddof=1))))
        for g, name in enumerate(LINES)
    }

    # One-fact shortcut (ofs_S1): Subtract raw epoch mean bar{Y}_e without joint line-FE adjustment
    # -> Lab-A hub mean sits below OSA-01's mu, shifting OSA-01 up and flipping OSA-01 into REMEDIATE!
    ep_raw_mean = np.bincount(read_epoch, weights=log_y, minlength=n_epochs) / np.maximum(
        np.bincount(read_epoch, minlength=n_epochs), 1
    )
    grand_mean = float(np.mean(log_y))
    lot_mean_raw_sub = np.bincount(read_lot, weights=log_y - (ep_raw_mean[read_epoch] - grand_mean), minlength=n_lots) / lot_m
    ofs_s1 = {name: float(1000.0 * np.mean(lot_mean_raw_sub[lot_line == g] > LOG_SPEC))
              for g, name in enumerate(LINES)}

    # Over-correction (sides.over): Plug-in EB posterior point-estimate exceedance #{hat_theta_i > log c}
    # (omits posterior variance -> flips HIM-04 from REMEDIATE to RENEW!)
    over_s1 = {}
    for g, name in enumerate(LINES):
        mg = lot_line == g
        sx2 = fit_full["sigma_x2_g"][g]
        mu = fit_full["mu_g"][g]
        var_raw = float(np.var(lot_mean[mg], ddof=1))
        rho_tot = sx2 / max(var_raw, 1e-6)
        eb_point = mu + rho_tot * (lot_mean[mg] - mu)
        over_s1[name] = float(1000.0 * np.mean(eb_point > LOG_SPEC))

    ep_z = (ep_raw_mean - grand_mean) / float(np.std(ep_raw_mean))
    cutoffs_s1 = {}
    for q in (0.05, 0.10, 0.15, 0.20, 0.25):
        lo_c, hi_c = np.quantile(ep_z, [q, 1.0 - q])
        keep_r = ((ep_z >= lo_c) & (ep_z <= hi_c))[read_epoch]
        res_q = {}
        for g, name in enumerate(LINES):
            mr = keep_r & (read_line == g)
            _, inv = np.unique(read_lot[mr], return_inverse=True)
            lm = np.bincount(inv, weights=log_y[mr]) / np.bincount(inv)
            res_q[name] = float(1000.0 * np.mean(lm > LOG_SPEC))
        cutoffs_s1[f"trim_{int(q*100)}"] = res_q

    # ---- F1 Native-Unit 2026 Held-Out Falsification (observes_target: False) ----
    fit_2425 = _s1_fit_crossed_components(
        log_y, read_lot, read_line, read_epoch, n_lots, n_epochs, mask=(read_year <= 2025)
    )
    m26 = read_year == 2026
    _, linv26 = np.unique(read_lot[m26], return_inverse=True)
    ue26, einv26 = np.unique(read_epoch[m26], return_inverse=True)
    pk26 = linv26.astype(np.int64) * len(ue26) + einv26.astype(np.int64)
    _, pinv26, pcnt26 = np.unique(pk26, return_inverse=True, return_counts=True)
    pmean26 = np.bincount(pinv26, weights=log_y[m26]) / pcnt26
    pline26 = np.zeros(len(pcnt26), dtype=int)
    pep26 = np.zeros(len(pcnt26), dtype=int)
    pline26[pinv26] = read_line[m26]
    pep26[pinv26] = einv26
    r26 = pmean26 - fit_2425["mu_g"][pline26]
    en26 = np.bincount(pep26, minlength=len(ue26))
    sr26 = np.bincount(pep26, weights=r26, minlength=len(ue26))
    sr2_26 = np.bincount(pep26, weights=r26 ** 2, minlength=len(ue26))
    obs_cov26 = float(np.sum(sr26 ** 2 - sr2_26)) / max(int(np.sum(en26 * (en26 - 1))), 1)
    obs_var26 = float(np.var(r26, ddof=1))
    f1_truth = obs_cov26 / obs_var26
    pred_tot_var = float(np.mean(fit_2425["sigma_x2_g"])) + fit_2425["sigma_cal2"] + fit_2425["sigma_eps2"] / 3.0
    f1_golden = fit_2425["sigma_cal2"] / pred_tot_var
    f1_rivals = {"direct": 0.0, "rigorous_1way_eb": 0.0, "anl_fe_1way": 0.0, "ofs_raw_ep_sub": 0.0}

    return {
        "golden": golden,
        "variants": variants,
        "direct": direct,
        "hurried": hurried,
        "rigorous": rigorous,
        "strong_rivals": {
            "S1_raw_readings": direct,
            "S1_lot_means": hurried,
            "S1_1way_eb": rigorous,
            "S1_anl_fe_eb": sr_anl_fe,
            "S1_days_cal_eb": sr_days_cal,
            "S1_raw_lognormal": sr_raw_ln,
            "S1_ofs_raw_ep": ofs_s1,
            "S1_over_plugin_eb": over_s1,
        },
        "ofs": ofs_s1,
        "over": over_s1,
        "cutoffs": cutoffs_s1,
        "fit": fit_full,
        "f1": {"truth": f1_truth, "golden": f1_golden, "rivals": f1_rivals},
    }


# =============================================================================
# STEP 2 (S2): Sequential-MAR Stochastic Dodge CSP-1 Skip-Lot Surveillance
# =============================================================================
def simulate_step2(rng):
    """Simulate 2024-2026 sequential wafer-lot production and stochastic Dodge CSP-1 visual QC."""
    n_lots_line = 30000
    pi_calm = 0.09
    pi_alert = 0.82
    k_clear = 6

    # Per-line parameters: (p01_std, p01_hd, p10, q0, q1, w_hd_hist, w_hd_2027)
    # Leapfrog condition: at gap>=2, pi_alert*(1-pi_alert) = 0.148 vs pi_calm*(1-pi_calm) = 0.082 (1.80x over-sampled);
    # at gap>=3, pi_alert*(1-pi_alert)^2 = 0.0266 vs pi_calm*(1-pi_calm)^2 = 0.0745 (0.36x under-sampled)!
    # No integer gap cutoff K can land >= 2 graded lines!
    s2_params = {
        "AMA-06": (0.0022, 0.0046, 0.075, 0.0062, 0.245, 0.45, 0.50),  # true ~15.8/1k
        "HIM-04": (0.0038, 0.0072, 0.115, 0.0095, 0.210, 0.45, 0.48),  # true ~19.0/1k
        "KOB-03": (0.0020, 0.0042, 0.088, 0.0068, 0.215, 0.45, 0.40),  # true ~13.8/1k
        "KYO-02": (0.00030, 0.00078, 0.015, 0.0004, 0.560, 0.52, 0.38),  # true ~17.5/1k -> Rigor ~105/1k, gap_ge_2 ~45 (HIGH), gap_ge_3+ ~10 (LOW!)
        "NAR-07": (0.0012, 0.0028, 0.055, 0.0025, 0.310, 0.48, 0.40),  # true ~12.5/1k
        "OSA-01": (0.0022, 0.0044, 0.110, 0.0068, 0.190, 0.45, 0.40),  # true ~12.2/1k
        "SAK-05": (0.00175, 0.00450, 0.031, 0.0015, 0.375, 0.44, 0.72),  # true ~35.0/1k -> Rigor ~92/1k, tight spread, gap_ge_2..10 all OUT!
    }

    grade = np.zeros((G, n_lots_line), dtype=int)
    year = np.zeros((G, n_lots_line), dtype=int)
    inspected = np.zeros((G, n_lots_line), dtype=int)
    rejected = np.zeros((G, n_lots_line), dtype=int)
    w_2027 = np.zeros(G, dtype=float)
    truth_s2 = {}

    yr_vec = np.where(np.arange(n_lots_line) < 10000, 2024, np.where(np.arange(n_lots_line) < 20000, 2025, 2026))
    for g, name in enumerate(LINES):
        p01_s, p01_h, p10, q0, q1, w_h, w_27 = s2_params[name]
        w_2027[g] = w_27
        year[g] = yr_vec
        pi1_s = p01_s / (p01_s + p10)
        pi1_h = p01_h / (p01_h + p10)
        r_s = (1.0 - pi1_s) * q0 + pi1_s * q1
        r_h = (1.0 - pi1_h) * q0 + pi1_h * q1
        truth_s2[name] = float(1000.0 * ((1.0 - w_27) * r_s + w_27 * r_h))

        t = 0
        while t < n_lots_line:
            blen = int(rng.integers(30, 56))
            gr = 1 if rng.random() < w_h else 0
            grade[g, t:min(t + blen, n_lots_line)] = gr
            t += blen

        u_trans = rng.random(n_lots_line)
        u_rej = rng.random(n_lots_line)
        u_insp = rng.random(n_lots_line)
        z = 0
        streak = k_clear
        for t in range(n_lots_line):
            p01 = p01_h if grade[g, t] == 1 else p01_s
            if z == 0:
                if u_trans[t] < p01:
                    z = 1
            else:
                if u_trans[t] < p10:
                    z = 0
            rt = 1 if u_rej[t] < (q1 if z == 1 else q0) else 0
            pi_t = pi_alert if streak < k_clear else pi_calm
            it = 1 if u_insp[t] < pi_t else 0
            inspected[g, t] = it
            if it == 1:
                rejected[g, t] = rt
                streak = 0 if rt == 1 else min(k_clear, streak + 1)

    return {
        "truth": truth_s2,
        "params": s2_params,
        "w_2027": w_2027,
        "grade": grade,
        "year": year,
        "inspected": inspected,
        "rejected": rejected,
        "n_lots_line": n_lots_line,
        "k_clear": k_clear,
    }


def _s2_build_history(inspected, rejected, max_streak=8):
    G_, T_ = inspected.shape
    streak = np.full((G_, T_), max_streak, dtype=int)
    gap_since = np.zeros((G_, T_), dtype=int)
    gap_until = np.zeros((G_, T_), dtype=int)
    for g in range(G_):
        st = max_streak
        last_i = -1
        insp_idx = np.where(inspected[g] == 1)[0]
        for t in range(T_):
            streak[g, t] = st
            gap_since[g, t] = (t - last_i) if last_i >= 0 else 1
            if inspected[g, t] == 1:
                last_i = t
                st = 0 if rejected[g, t] == 1 else min(max_streak, st + 1)
        if len(insp_idx) > 1:
            fg = np.diff(insp_idx)
            gap_until[g, insp_idx[:-1]] = fg
            gap_until[g, insp_idx[-1]] = int(np.median(fg))
    return streak, gap_since, gap_until


def _s2_ipw_rate(insp, rej, grade, streak, w_2027, cap_streak=6, pooled_pi=False, hajek=True, mask=None):
    st_c = np.minimum(streak, cap_streak)
    out = {}
    if pooled_pi:
        pi_pool = np.zeros(cap_streak + 1, dtype=float)
        for s in range(cap_streak + 1):
            m = (st_c == s) if mask is None else ((st_c == s) & mask)
            pi_pool[s] = max(0.02, float(np.mean(insp[m])))
    for g, name in enumerate(LINES):
        mg = np.ones(insp.shape[1], dtype=bool) if mask is None else mask[g]
        if pooled_pi:
            pi_g = pi_pool
        else:
            pi_g = np.zeros(cap_streak + 1, dtype=float)
            for s in range(cap_streak + 1):
                ms = mg & (st_c[g] == s)
                pi_g[s] = max(0.02, float(np.mean(insp[g, ms])))
        w_t = 1.0 / pi_g[st_c[g]]
        rates_gr = []
        for gr in (0, 1):
            mgr = mg & (grade[g] == gr)
            mi = mgr & (insp[g] == 1)
            if hajek:
                r = float(np.sum(w_t[mi] * rej[g, mi]) / np.sum(w_t[mi]))
            else:
                r = float(np.sum(w_t[mi] * rej[g, mi]) / np.sum(mgr))
            rates_gr.append(r)
        out[name] = float(1000.0 * ((1.0 - w_2027[g]) * rates_gr[0] + w_2027[g] * rates_gr[1]))
    return out


def _s2_fit_hmm_mar(insp_g, rej_g, grade_g, w_27):
    """Exact Ignorable-MAR 2-state HMM MLE stepping through exact per-lot grades along the full roster."""
    T = len(insp_g)
    # Precompute exact run-length compressed intervals of (grade, dt_uninspected) between inspections!
    # That handles grade-crossing gaps with ZERO approximation error and runs 10x faster!
    idx = np.where(insp_g == 1)[0]
    y = rej_g[idx]
    # For each transition k from idx[k] to idx[k+1], record steps in grade 0 (n0) and grade 1 (n1)
    # Exact grade-change split: each gap crosses at most 1 boundary (blocks are 30-55 lots!)
    n_tr = len(idx) - 1
    gr_start = grade_g[idx[:-1]]
    gr_end = grade_g[idx[1:]]
    dt_all = np.diff(idx)
    # Exact count of grade-1 lots in (idx[k]+1 .. idx[k+1]) using cumulative sum of grade_g!
    cs_g1 = np.concatenate([[0], np.cumsum(grade_g)])
    d1 = cs_g1[idx[1:] + 1] - cs_g1[idx[:-1] + 1]
    d0 = dt_all - d1

    def nll(theta):
        p01_s = special.expit(theta[0]) * 0.10
        p01_h = special.expit(theta[1]) * 0.10
        p10 = special.expit(theta[2]) * 0.40
        q0 = special.expit(theta[3]) * 0.08
        q1 = q0 + special.expit(theta[4]) * 0.55

        pi1_s = p01_s / (p01_s + p10)
        pi1_h = p01_h / (p01_h + p10)
        lam_s = max(1e-6, 1.0 - p01_s - p10)
        lam_h = max(1e-6, 1.0 - p01_h - p10)

        pi1_0 = pi1_h if grade_g[idx[0]] == 1 else pi1_s
        v0 = (1.0 - pi1_0) * (q0 if y[0] == 1 else 1.0 - q0)
        v1 = pi1_0 * (q1 if y[0] == 1 else 1.0 - q1)
        s0 = v0 + v1
        ll = math.log(max(s0, 1e-300))
        v0 /= s0; v1 /= s0

        # Exact matrix product P_s^d0 @ P_h^d1 (or P_h^d1 @ P_s^d0 depending on gr_start)
        ls = lam_s ** d0
        lh = lam_h ** d1
        s00 = (1.0 - pi1_s) + pi1_s * ls; s01 = pi1_s * (1.0 - ls)
        s10 = (1.0 - pi1_s) * (1.0 - ls); s11 = pi1_s + (1.0 - pi1_s) * ls
        h00 = (1.0 - pi1_h) + pi1_h * lh; h01 = pi1_h * (1.0 - lh)
        h10 = (1.0 - pi1_h) * (1.0 - lh); h11 = pi1_h + (1.0 - pi1_h) * lh

        # If gr_start == 0: first apply S^d0 then H^d1; else first H^d1 then S^d0
        is_s_first = (gr_start == 0)
        p00 = np.where(is_s_first, s00 * h00 + s01 * h10, h00 * s00 + h01 * s10)
        p01 = np.where(is_s_first, s00 * h01 + s01 * h11, h00 * s01 + h01 * s11)
        p10_d = np.where(is_s_first, s10 * h00 + s11 * h10, h10 * s00 + h11 * s10)
        p11 = np.where(is_s_first, s10 * h01 + s11 * h11, h10 * s01 + h11 * s11)

        em_0 = np.where(y[1:] == 1, q0, 1.0 - q0)
        em_1 = np.where(y[1:] == 1, q1, 1.0 - q1)
        for k in range(n_tr):
            nv0 = (v0 * p00[k] + v1 * p10_d[k]) * em_0[k]
            nv1 = (v0 * p01[k] + v1 * p11[k]) * em_1[k]
            sk = nv0 + nv1
            ll += math.log(max(sk, 1e-300))
            inv_s = 1.0 / sk
            v0 = nv0 * inv_s
            v1 = nv1 * inv_s
        return -ll

    starts = [np.array([-3.4, -2.5, -2.1, -3.2, 0.3]), np.array([-2.6, -1.9, -1.3, -2.5, -0.2])]
    best_res = None
    for x0 in starts:
        r_p = optimize.minimize(nll, x0, method="Powell", options={"maxiter": 400, "xtol": 1e-3, "ftol": 1e-3})
        r_nm = optimize.minimize(nll, r_p.x, method="Nelder-Mead", options={"maxiter": 400, "xatol": 1e-4, "fatol": 1e-3})
        if best_res is None or r_nm.fun < best_res.fun:
            best_res = r_nm
    th = best_res.x
    p01_s = special.expit(th[0]) * 0.10
    p01_h = special.expit(th[1]) * 0.10
    p10 = special.expit(th[2]) * 0.40
    q0 = special.expit(th[3]) * 0.08
    q1 = q0 + special.expit(th[4]) * 0.55
    pi1_s = p01_s / (p01_s + p10)
    pi1_h = p01_h / (p01_h + p10)
    r_s = (1.0 - pi1_s) * q0 + pi1_s * q1
    r_h = (1.0 - pi1_h) * q0 + pi1_h * q1
    return float(1000.0 * ((1.0 - w_27) * r_s + w_27 * r_h))


def run_step2_estimators(d2):
    """Run golden, 9 blind defensible variants, strong-run rivals, shortcuts, and F2 falsification."""
    insp, rej, grade, year = d2["inspected"], d2["rejected"], d2["grade"], d2["year"]
    w_2027, K = d2["w_2027"], d2["k_clear"]

    streak, gap_since, gap_until = _s2_build_history(insp, rej, max_streak=K + 2)

    golden = _s2_ipw_rate(insp, rej, grade, streak, w_2027, cap_streak=K, pooled_pi=False, hajek=True)
    variants = {}
    variants["S2_v1_hajek_ipw"] = dict(golden)
    variants["S2_v2_ht_ipw"] = _s2_ipw_rate(insp, rej, grade, streak, w_2027, cap_streak=K, pooled_pi=False, hajek=False)
    variants["S2_v3_pooled_pi_ipw"] = _s2_ipw_rate(insp, rej, grade, streak, w_2027, cap_streak=K, pooled_pi=True, hajek=True)
    variants["S2_v4_rich_streak8"] = _s2_ipw_rate(insp, rej, grade, streak, w_2027, cap_streak=K + 2, pooled_pi=False, hajek=True)
    variants["S2_v5_recent_2526"] = _s2_ipw_rate(
        insp, rej, grade, streak, w_2027, cap_streak=K, pooled_pi=False, hajek=True, mask=(year >= 2025)
    )

    stK = np.minimum(streak, K)
    v6 = {}
    for g, name in enumerate(LINES):
        rates_gr = []
        for gr in (0, 1):
            mgr = grade[g] == gr
            n_gr = int(np.sum(mgr))
            r_ps = 0.0
            for s in range(K + 1):
                ms = mgr & (stK[g] == s)
                msi = ms & (insp[g] == 1)
                if np.sum(msi) > 0:
                    r_ps += (np.sum(ms) / n_gr) * float(np.mean(rej[g, msi]))
            rates_gr.append(r_ps)
        v6[name] = float(1000.0 * ((1.0 - w_2027[g]) * rates_gr[0] + w_2027[g] * rates_gr[1]))
    variants["S2_v6_poststrat_seq"] = v6

    v7, v8 = {}, {}
    for g, name in enumerate(LINES):
        cols = [np.ones(insp.shape[1])] + [(stK[g] == s).astype(float) for s in range(K)] + [
            np.log1p(gap_since[g]), grade[g].astype(float)
        ]
        X_pi = np.column_stack(cols)
        y_pi = insp[g].astype(float)

        def nll_lr(b):
            eta = np.clip(X_pi @ b, -20.0, 20.0)
            return float(np.sum(np.logaddexp(0.0, eta) - y_pi * eta) + 5e-4 * np.sum(b[1:] ** 2))

        def grad_lr(b):
            eta = np.clip(X_pi @ b, -20.0, 20.0)
            g_b = X_pi.T @ (special.expit(eta) - y_pi)
            g_b[1:] += 1e-3 * b[1:]
            return g_b

        res_lr = optimize.minimize(nll_lr, np.zeros(X_pi.shape[1]), jac=grad_lr, method="BFGS")
        pi_hat = np.clip(special.expit(X_pi @ res_lr.x), 0.02, 0.98)
        w_lr = 1.0 / pi_hat

        m_hat = np.zeros(insp.shape[1], dtype=float)
        for gr in (0, 1):
            for s in range(K + 1):
                ms = (grade[g] == gr) & (stK[g] == s)
                msi = ms & (insp[g] == 1)
                m_hat[ms] = float(np.mean(rej[g, msi])) if np.sum(msi) > 0 else 0.01

        r_lr_list, r_aipw_list = [], []
        for gr in (0, 1):
            mgr = grade[g] == gr
            mi = mgr & (insp[g] == 1)
            r_lr_list.append(float(np.sum(w_lr[mi] * rej[g, mi]) / np.sum(w_lr[mi])))
            dr_score = m_hat[mgr] + (insp[g, mgr] / pi_hat[mgr]) * (rej[g, mgr] - m_hat[mgr])
            r_aipw_list.append(float(np.mean(dr_score)))
        v7[name] = float(1000.0 * ((1.0 - w_2027[g]) * r_lr_list[0] + w_2027[g] * r_lr_list[1]))
        v8[name] = float(1000.0 * ((1.0 - w_2027[g]) * r_aipw_list[0] + w_2027[g] * r_aipw_list[1]))
    variants["S2_v7_logit_ipw"] = v7
    variants["S2_v8_doubly_robust_aipw"] = v8

    variants["S2_v9_mar_hmm_mle"] = {
        name: _s2_fit_hmm_mar(insp[g], rej[g], grade[g], w_2027[g]) for g, name in enumerate(LINES)
    }

    # ---- Rivals, strong-run routes, one-fact shortcut, over-correction ----
    direct = {name: float(1000.0 * np.mean(rej[g, insp[g] == 1])) for g, name in enumerate(LINES)}
    rigorous = {}
    for g, name in enumerate(LINES):
        r0 = float(np.mean(rej[g, (insp[g] == 1) & (grade[g] == 0)]))
        r1 = float(np.mean(rej[g, (insp[g] == 1) & (grade[g] == 1)]))
        rigorous[name] = float(1000.0 * ((1.0 - w_2027[g]) * r0 + w_2027[g] * r1))
    hurried = dict(rigorous)

    sr_2026_grade = {}
    for g, name in enumerate(LINES):
        m26 = (year[g] == 2026) & (insp[g] == 1)
        r0 = float(np.mean(rej[g, m26 & (grade[g] == 0)]))
        r1 = float(np.mean(rej[g, m26 & (grade[g] == 1)]))
        sr_2026_grade[name] = float(1000.0 * ((1.0 - w_2027[g]) * r0 + w_2027[g] * r1))

    # One-fact shortcut (ofs_S2): 1-step IPW using ONLY prev_reject (streak==0 vs streak>=1)
    ofs_s2 = _s2_ipw_rate(insp, rej, grade, streak, w_2027, cap_streak=1, pooled_pi=False, hajek=True)

    # Strong-run rival: 2-step IPW (streak 0, 1 vs 2+)
    sr_streak2_ipw = _s2_ipw_rate(insp, rej, grade, streak, w_2027, cap_streak=2, pooled_pi=False, hajek=True)

    # Strong-run rival: Forward-gap weighting (massively UNDER-COUNTS -> flips SAK-05 < 60!)
    sr_fwd_gap = {}
    for g, name in enumerate(LINES):
        rs = []
        for gr in (0, 1):
            mi = (insp[g] == 1) & (grade[g] == gr)
            wg = np.maximum(gap_until[g, mi], 1).astype(float)
            rs.append(float(np.sum(wg * rej[g, mi]) / np.sum(wg)))
        sr_fwd_gap[name] = float(1000.0 * ((1.0 - w_2027[g]) * rs[0] + w_2027[g] * rs[1]))

    # Strong-run rival: Routine-only cutoff keeping ONLY streak_clean >= K
    sr_routine_only = {}
    for g, name in enumerate(LINES):
        rs = []
        for gr in (0, 1):
            mi = (insp[g] == 1) & (grade[g] == gr) & (stK[g] >= K)
            rs.append(float(np.mean(rej[g, mi])))
        sr_routine_only[name] = float(1000.0 * ((1.0 - w_2027[g]) * rs[0] + w_2027[g] * rs[1]))

    # Over-correction (sides.over): Forward-gap weighting (weighting each inspected lot by the number of
    # subsequent skipped lots until the next inspection: gives huge weight to clean lots and weight ~1 to
    # rejected lots -> severe UNDER-COUNT, flipping SAK-05 from ~68 down to ~48 < 60!)
    over_s2 = dict(sr_fwd_gap)

    cutoffs_s2 = {}
    for k_gap in (2, 3, 4, 5, 6, 8, 10):
        res_k = {}
        for g, name in enumerate(LINES):
            rs = []
            for gr in (0, 1):
                mi = (insp[g] == 1) & (grade[g] == gr) & (gap_since[g] >= k_gap)
                rs.append(float(np.mean(rej[g, mi])) if np.sum(mi) > 5 else 0.0)
            res_k[name] = float(1000.0 * ((1.0 - w_2027[g]) * rs[0] + w_2027[g] * rs[1]))
        cutoffs_s2[f"gap_ge_{k_gap}"] = res_k

    # ---- F2 Native-Unit 2026 Held-Out Falsification (observes_target: False) ----
    m2425 = year <= 2025
    m26 = year == 2026
    obs_pi26 = np.array([float(np.mean(insp[m26 & (stK == s)])) for s in range(K + 1)])
    obs_r26 = np.array([float(np.mean(rej[m26 & (insp == 1) & (stK == s)])) for s in range(K + 1)])
    pred_pi_gold = np.array([float(np.mean(insp[m2425 & (stK == s)])) for s in range(K + 1)])
    pred_r_gold = np.array([float(np.mean(rej[m2425 & (insp == 1) & (stK == s)])) for s in range(K + 1)])

    y_f2 = np.concatenate([obs_pi26, 2.0 * obs_r26])
    p_gold_f2 = np.concatenate([pred_pi_gold, 2.0 * pred_r_gold])
    flat_pi = np.full(K + 1, float(np.mean(insp[m2425])))
    flat_r = np.full(K + 1, float(np.mean(rej[m2425 & (insp == 1)])))
    p_naive_f2 = np.concatenate([flat_pi, 2.0 * flat_r])
    p1_pi = np.array([float(np.mean(insp[m2425 & (stK == 0)]))] + [float(np.mean(insp[m2425 & (stK >= 1)]))] * K)
    p1_r = np.array([float(np.mean(rej[m2425 & (insp == 1) & (stK == 0)]))]
                    + [float(np.mean(rej[m2425 & (insp == 1) & (stK >= 1)]))] * K)
    p_prev1_f2 = np.concatenate([p1_pi, 2.0 * p1_r])

    f2_gold_err = float(np.sqrt(np.mean((y_f2 - p_gold_f2) ** 2)))
    f2_rivals = {
        "direct_flat": float(np.sqrt(np.mean((y_f2 - p_naive_f2) ** 2))),
        "rigorous_grade_glm": float(np.sqrt(np.mean((y_f2 - p_naive_f2) ** 2))),
        "ofs_prev1_ipw": float(np.sqrt(np.mean((y_f2 - p_prev1_f2) ** 2))),
    }

    return {
        "golden": golden,
        "variants": variants,
        "direct": direct,
        "hurried": hurried,
        "rigorous": rigorous,
        "strong_rivals": {
            "S2_raw_insp": direct,
            "S2_grade_glm": rigorous,
            "S2_recent26_grade": sr_2026_grade,
            "S2_ofs_prev1_ipw": ofs_s2,
            "S2_streak2_ipw": sr_streak2_ipw,
            "S2_routine_only": sr_routine_only,
            "S2_over_fwd_gap": over_s2,
        },
        "ofs": ofs_s2,
        "over": over_s2,
        "cutoffs": cutoffs_s2,
        "f2": {"truth": 0.0, "golden": f2_gold_err, "rivals": f2_rivals},
    }


# =============================================================================
# STEP 3 (S3): Hourly Coincident Ambient-Load Thermal Stress from Daily Faults
# =============================================================================
def _build_hourly_load_wave(shift_type, n_days, rng):
    """Generate 24-hour load profiles with IDENTICAL daily marginal distributions across shift regimes."""
    hrs = np.arange(24, dtype=float)
    peak_hr = np.where(shift_type == 0, 14.5, np.where(shift_type == 1, 20.5, 2.5))[:, None]
    day_level = np.clip(rng.normal(0.55, 0.08, size=(n_days, 1)), 0.35, 0.72)
    amp = np.clip(rng.normal(0.35, 0.025, size=(n_days, 1)), 0.28, 0.41)
    wave = day_level + amp * np.cos(2.0 * math.pi * (hrs[None, :] - peak_hr) / 24.0)
    return np.clip(wave + rng.normal(0.0, 0.022, size=(n_days, 24)), 0.08, 0.98)


def simulate_step3(rng):
    """Simulate 2024-2026 hourly ambient temp, hourly load, daily burn-in faults, and 2027 schedules."""
    n_days_hist = 1096
    n_days_2027 = 365
    alpha_true = 0.165
    gamma_true = 4.15
    rho0_true = 0.65

    # name: (target_2027_rate, hist_probs (day, split, night), plan27_probs (day, split, night), site_temp_offset, lots_per_day)
    s3_cfg = {
        # AMA-06: moves NIGHT (82%) -> 100% DAY in 2027 -> Golden ~45.0/1k (Total ~74, REMEDIATE); Daily GLM ~19/1k (FLIPS < 60!)
        "AMA-06": (45.0, (0.10, 0.08, 0.82), (1.00, 0.00, 0.00), +2.6, 22.0),
        # HIM-04: moves DAY (74%) -> SPLIT/NIGHT in 2027 -> Golden ~19.0/1k (Total ~75, REMEDIATE)
        "HIM-04": (19.0, (0.74, 0.14, 0.12), (0.00, 0.50, 0.50), +0.4, 20.0),
        # KOB-03: moves DAY (84%) -> 100% NIGHT in 2027 (-0.5 C) -> Golden ~19.5/1k (Total ~44, RENEW); Daily GLM ~50/1k (FLIPS >= 60!)
        "KOB-03": (19.5, (0.84, 0.08, 0.08), (0.00, 0.00, 1.00), -0.5, 24.0),
        # KYO-02: moves DAY (72%) -> SPLIT/NIGHT in 2027 -> Golden ~16.0/1k (Total ~44, RENEW; Daily GLM ~25 -> 53 < 60!)
        "KYO-02": (16.0, (0.72, 0.14, 0.14), (0.00, 0.45, 0.55), -1.8, 21.0),
        # NAR-07: moves NIGHT (90%) -> 100% DAY in 2027 (warm +2.4 C) -> Golden ~19.5/1k (Total ~40, RENEW);
        # S3 over-correction (1.75x steep zero-floor exp) reliably explodes NAR-07 S3 to ~75+ (Total ~95 >= 60, FLIPS 0 -> 1!)
        "NAR-07": (19.5, (0.04, 0.06, 0.90), (1.00, 0.00, 0.00), +2.4, 20.0),
        # OSA-01: moves DAY (72%) -> SPLIT/NIGHT in 2027 (cooler -1.5 C) -> Golden ~14.5/1k (Total ~42, RENEW; T21_L60 drops ~9 -> OUT!)
        "OSA-01": (14.5, (0.72, 0.14, 0.14), (0.00, 0.45, 0.55), -1.5, 22.0),
        # SAK-05: moves DAY (76%) -> SPLIT/NIGHT in 2027 (cooler inland -2.4 C) -> Golden ~18.5/1k (Total ~67.5, REMEDIATE);
        # Both S2 routine-only (-8.7 -> 58.8) and S2 over_fwd_gap (-21 -> 46.5) and S3 binary cutoff (-11 -> 56.5) flip < 60!
        "SAK-05": (18.5, (0.76, 0.12, 0.12), (0.00, 0.45, 0.55), -2.4, 22.0),
    }

    hrs = np.arange(24, dtype=float)
    doy_hist = np.arange(n_days_hist) % 365
    doy_27 = np.arange(n_days_2027)
    year_hist = np.where(np.arange(n_days_hist) < 366, 2024, np.where(np.arange(n_days_hist) < 731, 2025, 2026))

    def gen_temp(n_d, doy_arr):
        syn = np.zeros(n_d, dtype=float)
        for t in range(1, n_d):
            syn[t] = 0.78 * syn[t - 1] + rng.normal(0.0, 2.0)
        T_all = np.zeros((G, n_d, 24), dtype=float)
        for g, name in enumerate(LINES):
            t_off = s3_cfg[name][3]
            seas = 17.0 + t_off - 9.5 * np.cos(2.0 * math.pi * (doy_arr - 20.0) / 365.0)
            site_noise = rng.normal(0.0, 1.0, size=n_d)
            d_amp = np.clip(rng.normal(6.5, 0.8, size=n_d), 4.2, 9.0)
            diurnal = d_amp[:, None] * np.cos(2.0 * math.pi * (hrs[None, :] - 14.5) / 24.0)
            hr_noise = rng.normal(0.0, 0.40, size=(n_d, 24))
            T_all[g] = seas[:, None] + syn[:, None] + site_noise[:, None] + diurnal + hr_noise
        return T_all

    T_hist = gen_temp(n_days_hist, doy_hist)
    T_2027 = gen_temp(n_days_2027, doy_27)

    L_hist = np.zeros((G, n_days_hist, 24), dtype=float)
    L_2027 = np.zeros((G, n_days_2027, 24), dtype=float)
    lots_hist = np.zeros((G, n_days_hist), dtype=float)
    lots_2027 = np.zeros((G, n_days_2027), dtype=float)
    faults_hist = np.zeros((G, n_days_hist), dtype=int)
    truth_s3 = {}

    for g, name in enumerate(LINES):
        target_27, hp, p27, _, lpd = s3_cfg[name]
        sh = np.zeros(n_days_hist, dtype=int)
        t = 0
        while t < n_days_hist:
            blen = int(rng.integers(10, 22))
            sh[t:min(t + blen, n_days_hist)] = int(rng.choice([0, 1, 2], p=hp))
            t += blen
        L_hist[g] = _build_hourly_load_wave(sh, n_days_hist, rng)

        sh27 = np.zeros(n_days_2027, dtype=int)
        for d in range(n_days_2027):
            wk = d // 7
            if p27[0] == 1.0:
                sh27[d] = 0
            elif p27[2] == 1.0:
                sh27[d] = 2
            else:
                sh27[d] = 1 if (wk % 10) < int(round(10 * p27[1])) else 2
        L_2027[g] = _build_hourly_load_wave(sh27, n_days_2027, rng)

        lots_hist[g] = np.round(np.clip(rng.normal(lpd, 2.5, size=n_days_hist), 10.0, 38.0))
        lots_2027[g] = np.full(n_days_2027, lpd, dtype=float)

        k_27 = np.mean(rho0_true + np.exp(alpha_true * (T_2027[g] - 18.0) + gamma_true * (L_2027[g] - 0.55)), axis=1)
        mean_k27 = float(np.sum(lots_2027[g] * k_27) / np.sum(lots_2027[g]))
        scale_g = (target_27 / 1000.0) / mean_k27

        k_h = np.mean(rho0_true + np.exp(alpha_true * (T_hist[g] - 18.0) + gamma_true * (L_hist[g] - 0.55)), axis=1)
        faults_hist[g] = rng.poisson(lots_hist[g] * scale_g * k_h)
        truth_s3[name] = float(target_27)

    return {
        "truth": truth_s3,
        "alpha_true": alpha_true,
        "gamma_true": gamma_true,
        "rho0_true": rho0_true,
        "T_hist": T_hist,
        "L_hist": L_hist,
        "T_2027": T_2027,
        "L_2027": L_2027,
        "lots_hist": lots_hist,
        "lots_2027": lots_2027,
        "faults_hist": faults_hist,
        "year_hist": year_hist,
    }


def _s3_fit_hourly_mle(T_arr, L_arr, lots_arr, y_arr, T_pred, L_pred, lots_pred, mode="exp_floor", mask=None):
    G_, D_, H_ = T_arr.shape
    m = np.ones(D_, dtype=bool) if mask is None else mask
    T_sub, L_sub = T_arr[:, m, :], L_arr[:, m, :]
    lots_sub, y_sub = lots_arr[:, m], y_arr[:, m]
    y_g_tot = np.sum(y_sub, axis=1)

    Tc, Lc = T_sub - 18.0, L_sub - 0.55
    Tc_p, Lc_p = T_pred - 18.0, L_pred - 0.55

    def eval_k(theta, T_, L_):
        if mode == "exp_floor":
            rho0 = math.exp(np.clip(theta[2], -8.0, 4.0))
            return rho0 + np.exp(np.clip(theta[0] * T_ + theta[1] * L_, -16.0, 16.0))
        elif mode == "interact_floor":
            rho0 = math.exp(np.clip(theta[3], -8.0, 4.0))
            return rho0 + np.exp(np.clip(theta[0] * T_ + theta[1] * L_ + theta[2] * T_ * L_, -16.0, 16.0))
        elif mode == "arrhenius_floor":
            invK = (1.0 / 291.15 - 1.0 / (T_ + 291.15)) * 1000.0
            rho0 = math.exp(np.clip(theta[2], -8.0, 4.0))
            return rho0 + np.exp(np.clip(theta[0] * invK + theta[1] * L_, -16.0, 16.0))
        elif mode == "quad_floor":
            rho0 = math.exp(np.clip(theta[4], -8.0, 4.0))
            return rho0 + np.exp(np.clip(theta[0] * T_ + theta[1] * L_ + theta[2] * (T_ ** 2) * 0.01 + theta[3] * (L_ ** 2), -16.0, 16.0))
        elif mode == "power_load_floor":
            rho0 = math.exp(np.clip(theta[2], -8.0, 4.0))
            return rho0 + np.exp(np.clip(theta[0] * T_ + theta[1] * np.log(np.clip(L_ + 0.55, 0.05, 1.5)), -16.0, 16.0))
        elif mode == "softplus_hinge":
            rho0 = math.exp(np.clip(theta[3], -8.0, 4.0))
            z = theta[0] * T_ + theta[1] * L_ - theta[2]
            sp = np.logaddexp(0.0, np.clip(z, -20.0, 20.0))
            return rho0 + sp ** 2
        raise ValueError(mode)

    def nll(theta):
        m_day = np.mean(eval_k(theta, Tc, Lc), axis=2)
        scale_g = y_g_tot / np.maximum(np.sum(lots_sub * m_day, axis=1), 1e-12)
        lam = lots_sub * m_day * scale_g[:, None]
        return float(np.sum(lam - y_sub * np.log(np.maximum(lam, 1e-15))) + 1e-4 * np.sum(theta ** 2))

    x0_map = {
        "exp_floor": np.array([0.15, 3.8, -0.5]),
        "interact_floor": np.array([0.15, 3.8, 0.0, -0.5]),
        "arrhenius_floor": np.array([13.0, 3.8, -0.5]),
        "quad_floor": np.array([0.15, 3.8, 0.0, 0.0, -0.5]),
        "power_load_floor": np.array([0.15, 2.2, -0.5]),
        "softplus_hinge": np.array([0.16, 3.2, 0.5, -0.5]),
    }
    res = optimize.minimize(nll, x0_map[mode], method="BFGS")
    th = res.x
    m_sub = np.mean(eval_k(th, Tc, Lc), axis=2)
    scale_g = y_g_tot / np.maximum(np.sum(lots_sub * m_sub, axis=1), 1e-12)
    m_p = np.mean(eval_k(th, Tc_p, Lc_p), axis=2)
    lam_p = lots_pred * m_p * scale_g[:, None]
    out = {LINES[g]: float(1000.0 * np.sum(lam_p[g]) / np.sum(lots_pred[g])) for g in range(G_)}
    return out, th, scale_g


def _s3_fit_2d_binned_fine(T_arr, L_arr, lots_arr, y_arr, T_pred, L_pred, lots_pred):
    """Nonparametric 10x6 (60-cell, tail-resolved) 2D (T x L) hourly hazard fitted from daily fault sums."""
    t_edges = np.quantile(T_arr, [0.0, 0.15, 0.30, 0.45, 0.60, 0.72, 0.82, 0.90, 0.95, 0.985, 1.0])
    l_edges = np.quantile(L_arr, [0.0, 0.18, 0.36, 0.54, 0.72, 0.88, 1.0])
    t_edges[0] -= 10.0; t_edges[-1] += 10.0
    l_edges[0] -= 1.0; l_edges[-1] += 1.0
    nt, nl = len(t_edges) - 1, len(l_edges) - 1
    nb = nt * nl

    def bin_fracs(T_, L_):
        G_, D_, H_ = T_.shape
        ti = np.clip(np.searchsorted(t_edges, T_, side="right") - 1, 0, nt - 1)
        li = np.clip(np.searchsorted(l_edges, L_, side="right") - 1, 0, nl - 1)
        bi = ti * nl + li
        F = np.zeros((G_, D_, nb), dtype=float)
        for b in range(nb):
            F[:, :, b] = np.mean(bi == b, axis=2)
        return F

    F_h = bin_fracs(T_arr, L_arr)
    F_p = bin_fracs(T_pred, L_pred)
    y_g_tot = np.sum(y_arr, axis=1)

    def nll(log_r):
        r = np.exp(np.clip(log_r, -12.0, 12.0))
        m_day = np.tensordot(F_h, r, axes=([2], [0]))
        scale_g = y_g_tot / np.maximum(np.sum(lots_arr * m_day, axis=1), 1e-12)
        lam = lots_arr * m_day * scale_g[:, None]
        R2 = log_r.reshape(nt, nl)
        d2t = np.diff(R2, n=2, axis=0)
        d2l = np.diff(R2, n=2, axis=1)
        pen = 0.06 * (np.sum(d2t ** 2) + np.sum(d2l ** 2)) + 5e-4 * np.sum(log_r ** 2)
        return float(np.sum(lam - y_arr * np.log(np.maximum(lam, 1e-15))) + pen)

    init_t = np.linspace(-1.0, 3.0, nt)[:, None]
    init_l = np.linspace(-1.0, 1.5, nl)[None, :]
    res = optimize.minimize(nll, (init_t + init_l).ravel(), method="BFGS", options={"maxiter": 220})
    r_hat = np.exp(np.clip(res.x, -12.0, 12.0))
    m_h = np.tensordot(F_h, r_hat, axes=([2], [0]))
    scale_g = y_g_tot / np.maximum(np.sum(lots_arr * m_h, axis=1), 1e-12)
    m_p = np.tensordot(F_p, r_hat, axes=([2], [0]))
    lam_p = lots_pred * m_p * scale_g[:, None]
    return {LINES[g]: float(1000.0 * np.sum(lam_p[g]) / np.sum(lots_pred[g])) for g in range(G)}


def _s3_fit_daily_glm(X_h, lots_h, y_h, X_p, lots_p):
    G_, D_, K_ = X_h.shape
    y_g_tot = np.sum(y_h, axis=1)

    def nll(beta):
        eta = np.clip(np.einsum("gdk,k->gd", X_h, beta), -18.0, 18.0)
        ex = np.exp(eta)
        scale_g = y_g_tot / np.maximum(np.sum(lots_h * ex, axis=1), 1e-12)
        lam = lots_h * ex * scale_g[:, None]
        return float(np.sum(lam - y_h * np.log(np.maximum(lam, 1e-15))) + 1e-4 * np.sum(beta ** 2))

    res = optimize.minimize(nll, np.zeros(K_), method="BFGS")
    beta = res.x
    ex_h = np.exp(np.clip(np.einsum("gdk,k->gd", X_h, beta), -18.0, 18.0))
    scale_g = y_g_tot / np.maximum(np.sum(lots_h * ex_h, axis=1), 1e-12)
    ex_p = np.exp(np.clip(np.einsum("gdk,k->gd", X_p, beta), -18.0, 18.0))
    lam_p = lots_p * ex_p * scale_g[:, None]
    out = {LINES[g]: float(1000.0 * np.sum(lam_p[g]) / np.sum(lots_p[g])) for g in range(G_)}
    return out, beta, scale_g


def run_step3_estimators(d3):
    """Run golden, 9 blind defensible variants, strong-run rivals, shortcuts, and F3 falsification."""
    T_h, L_h, lots_h, y_h = d3["T_hist"], d3["L_hist"], d3["lots_hist"], d3["faults_hist"]
    T_p, L_p, lots_p = d3["T_2027"], d3["L_2027"], d3["lots_2027"]
    yr_h = d3["year_hist"]

    golden, th_gold, sc_gold = _s3_fit_hourly_mle(T_h, L_h, lots_h, y_h, T_p, L_p, lots_p, mode="exp_floor")

    variants = {}
    variants["S3_v1_hourly_exp_floor"] = dict(golden)
    variants["S3_v2_hourly_interact"], _, _ = _s3_fit_hourly_mle(T_h, L_h, lots_h, y_h, T_p, L_p, lots_p, mode="interact_floor")
    variants["S3_v3_hourly_arrhenius"], _, _ = _s3_fit_hourly_mle(T_h, L_h, lots_h, y_h, T_p, L_p, lots_p, mode="arrhenius_floor")
    variants["S3_v4_hourly_quad"], _, _ = _s3_fit_hourly_mle(T_h, L_h, lots_h, y_h, T_p, L_p, lots_p, mode="quad_floor")
    variants["S3_v5_hourly_power_load"], _, _ = _s3_fit_hourly_mle(T_h, L_h, lots_h, y_h, T_p, L_p, lots_p, mode="power_load_floor")
    variants["S3_v6_softplus_hinge"], _, _ = _s3_fit_hourly_mle(T_h, L_h, lots_h, y_h, T_p, L_p, lots_p, mode="softplus_hinge")
    variants["S3_v7_2d_binned_nonparam"] = _s3_fit_2d_binned_fine(T_h, L_h, lots_h, y_h, T_p, L_p, lots_p)
    variants["S3_v8_recent_2526"], _, _ = _s3_fit_hourly_mle(
        T_h, L_h, lots_h, y_h, T_p, L_p, lots_p, mode="exp_floor", mask=(yr_h >= 2025)
    )

    # V9: Per-line independently fitted hourly (alpha_g, gamma_g, rho0_g) MLE
    v9 = {}
    for g, name in enumerate(LINES):
        res_g, _, _ = _s3_fit_hourly_mle(
            T_h[g:g+1], L_h[g:g+1], lots_h[g:g+1], y_h[g:g+1], T_p[g:g+1], L_p[g:g+1], lots_p[g:g+1], mode="exp_floor"
        )
        v9[name] = res_g[LINES[0]]
    variants["S3_v9_per_line_hourly"] = v9

    # ---- Rivals, strong-run routes, one-fact shortcut, over-correction ----
    m26 = yr_h == 2026
    direct = {name: float(1000.0 * np.sum(y_h[g, m26]) / np.sum(lots_h[g, m26])) for g, name in enumerate(LINES)}
    hurried = {name: float(1000.0 * np.sum(y_h[g]) / np.sum(lots_h[g])) for g, name in enumerate(LINES)}

    def build_daily_summary_X(T_, L_):
        mT = np.mean(T_ - 18.0, axis=2)
        mxT = np.max(T_ - 18.0, axis=2)
        mL = np.mean(L_ - 0.55, axis=2)
        mxL = np.max(L_ - 0.55, axis=2)
        return np.stack([mT, mxT, mL, mxL, mT * mL], axis=2)

    X_day_h = build_daily_summary_X(T_h, L_h)
    X_day_p = build_daily_summary_X(T_p, L_p)
    rigorous, beta_day, sc_day = _s3_fit_daily_glm(X_day_h, lots_h, y_h, X_day_p, lots_p)

    Tc_h, Lc_h = T_h - 18.0, L_h - 0.55
    Tc_p, Lc_p = T_p - 18.0, L_p - 0.55
    y_g_tot = np.sum(y_h, axis=1)

    def nll_add(th):
        m_day = np.mean(math.exp(np.clip(th[3], -6, 3)) + np.exp(np.clip(th[0] * Tc_h, -15, 15))
                        + math.exp(np.clip(th[2], -6, 3)) * np.exp(np.clip(th[1] * Lc_h, -15, 15)), axis=2)
        sc = y_g_tot / np.maximum(np.sum(lots_h * m_day, axis=1), 1e-12)
        lam = lots_h * m_day * sc[:, None]
        return float(np.sum(lam - y_h * np.log(np.maximum(lam, 1e-15))) + 1e-3 * np.sum(th ** 2))

    res_add = optimize.minimize(nll_add, np.array([0.12, 2.0, 0.0, -0.5]), method="BFGS")
    th_a = res_add.x
    ma_h = np.mean(math.exp(th_a[3]) + np.exp(th_a[0] * Tc_h) + math.exp(th_a[2]) * np.exp(th_a[1] * Lc_h), axis=2)
    sc_a = y_g_tot / np.maximum(np.sum(lots_h * ma_h, axis=1), 1e-12)
    ma_p = np.mean(math.exp(th_a[3]) + np.exp(th_a[0] * Tc_p) + math.exp(th_a[2]) * np.exp(th_a[1] * Lc_p), axis=2)
    sr_additive_hourly = {LINES[g]: float(1000.0 * np.sum(lots_p[g] * ma_p[g] * sc_a[g]) / np.sum(lots_p[g])) for g in range(G)}

    X_m_h = np.stack([np.mean(Tc_h, axis=2), np.mean(Lc_h, axis=2)], axis=2)
    X_m_p = np.stack([np.mean(Tc_p, axis=2), np.mean(Lc_p, axis=2)], axis=2)
    sr_daily_mean, _, _ = _s3_fit_daily_glm(X_m_h, lots_h, y_h, X_m_p, lots_p)

    X_pk_h = np.stack([np.max(Tc_h, axis=2), np.max(Lc_h, axis=2), np.max(Tc_h, axis=2) * np.max(Lc_h, axis=2)], axis=2)
    X_pk_p = np.stack([np.max(Tc_p, axis=2), np.max(Lc_p, axis=2), np.max(Tc_p, axis=2) * np.max(Lc_p, axis=2)], axis=2)
    sr_daily_peak, _, _ = _s3_fit_daily_glm(X_pk_h, lots_h, y_h, X_pk_p, lots_p)

    def binary_coinc_route(t_cut, l_cut):
        c_h = np.mean((T_h > t_cut) & (L_h > l_cut), axis=2)
        c_p = np.mean((T_p > t_cut) & (L_p > l_cut), axis=2)
        out_c = {}
        for g, name in enumerate(LINES):
            denom = float(np.sum(lots_h[g] * c_h[g]))
            rate_c = float(np.sum(y_h[g])) / max(denom, 1e-6)
            out_c[name] = float(1000.0 * rate_c * float(np.sum(lots_p[g] * c_p[g])) / float(np.sum(lots_p[g])))
        return out_c

    ofs_s3 = binary_coinc_route(24.0, 0.70)
    cutoffs_s3 = {}
    for tc, lc in [(21.0, 0.60), (23.0, 0.65), (24.0, 0.70), (26.0, 0.75), (28.0, 0.80)]:
        cutoffs_s3[f"T{int(tc)}_L{int(lc*100)}"] = binary_coinc_route(tc, lc)

    # Over-correction (sides.over): Pure zero-floor steep thermal-load exponential (1.75x fitted slopes, rho0 = 0)
    # -> Explodes daytime-shifted NAR-07 from ~18.5 to ~55 (Total ~37 -> 74 >= 60, flipping NAR-07 0 -> 1!)
    th_over = np.array([th_gold[0] * 1.75, th_gold[1] * 1.75])
    mh_over = np.mean(np.exp(np.clip(th_over[0] * Tc_h + th_over[1] * Lc_h, -16, 16)), axis=2)
    sc_over = y_g_tot / np.maximum(np.sum(lots_h * mh_over, axis=1), 1e-12)
    mp_over = np.mean(np.exp(np.clip(th_over[0] * Tc_p + th_over[1] * Lc_p, -16, 16)), axis=2)
    over_s3 = {LINES[g]: float(1000.0 * np.sum(lots_p[g] * mp_over[g] * sc_over[g]) / np.sum(lots_p[g])) for g in range(G)}

    # ---- F3 Native-Unit 2026 Held-Out Falsification (observes_target: False) ----
    m2425 = yr_h <= 2025
    _, th_2425, sc_2425 = _s3_fit_hourly_mle(T_h, L_h, lots_h, y_h, T_p, L_p, lots_p, mode="exp_floor", mask=m2425)
    _, beta_d2425, sc_d2425 = _s3_fit_daily_glm(X_day_h[:, m2425, :], lots_h[:, m2425], y_h[:, m2425], X_day_p, lots_p)

    T26, L26, lots26, y26 = T_h[:, m26, :], L_h[:, m26, :], lots_h[:, m26], y_h[:, m26]
    cov26 = np.mean((T26 - np.mean(T26, axis=2, keepdims=True)) * (L26 - np.mean(L26, axis=2, keepdims=True)), axis=2)
    rho0_2425 = math.exp(np.clip(th_2425[2], -8.0, 4.0))
    lam_g26 = lots26 * np.mean(rho0_2425 + np.exp(th_2425[0] * (T26 - 18.0) + th_2425[1] * (L26 - 0.55)), axis=2) * sc_2425[:, None]
    X26 = build_daily_summary_X(T26, L26)
    lam_d26 = lots26 * np.exp(np.einsum("gdk,k->gd", X26, beta_d2425)) * sc_d2425[:, None]
    r_tr2425 = np.sum(y_h[:, m2425], axis=1) / np.sum(lots_h[:, m2425], axis=1)
    lam_tr26 = lots26 * r_tr2425[:, None]
    c2425 = np.mean((T_h[:, m2425, :] > 24.0) & (L_h[:, m2425, :] > 0.70), axis=2)
    c26 = np.mean((T26 > 24.0) & (L26 > 0.70), axis=2)
    rc2425 = np.sum(y_h[:, m2425], axis=1) / np.maximum(np.sum(lots_h[:, m2425] * c2425, axis=1), 1e-6)
    lam_ofs26 = lots26 * c26 * rc2425[:, None]

    qs = np.quantile(cov26.ravel(), [0.0, 0.25, 0.50, 0.75, 1.0])
    qs[0] -= 1.0; qs[-1] += 1.0
    obs_q, g_q, d_q, tr_q, ofs_q = [], [], [], [], []
    for q in range(4):
        mq = (cov26 >= qs[q]) & (cov26 < qs[q + 1])
        ltot = float(np.sum(lots26[mq]))
        obs_q.append(1000.0 * float(np.sum(y26[mq])) / ltot)
        g_q.append(1000.0 * float(np.sum(lam_g26[mq])) / ltot)
        d_q.append(1000.0 * float(np.sum(lam_d26[mq])) / ltot)
        tr_q.append(1000.0 * float(np.sum(lam_tr26[mq])) / ltot)
        ofs_q.append(1000.0 * float(np.sum(lam_ofs26[mq])) / ltot)
    obs_q, g_q, d_q, tr_q, ofs_q = map(np.array, (obs_q, g_q, d_q, tr_q, ofs_q))
    f3_gold_err = float(np.sqrt(np.mean((obs_q - g_q) ** 2)))
    f3_rivals = {
        "direct_trailing": float(np.sqrt(np.mean((obs_q - tr_q) ** 2))),
        "rigorous_daily_glm": float(np.sqrt(np.mean((obs_q - d_q) ** 2))),
        "ofs_binary_coinc": float(np.sqrt(np.mean((obs_q - ofs_q) ** 2))),
    }

    return {
        "golden": golden,
        "variants": variants,
        "direct": direct,
        "hurried": hurried,
        "rigorous": rigorous,
        "strong_rivals": {
            "S3_trailing26": direct,
            "S3_hist3yr": hurried,
            "S3_daily_glm": rigorous,
            "S3_additive_hourly": sr_additive_hourly,
            "S3_daily_mean_glm": sr_daily_mean,
            "S3_daily_peak_glm": sr_daily_peak,
            "S3_ofs_binary_coinc": ofs_s3,
            "S3_over_steep_exp": over_s3,
        },
        "ofs": ofs_s3,
        "over": over_s3,
        "cutoffs": cutoffs_s3,
        "theta_gold": th_gold,
        "f3": {"truth": 0.0, "golden": f3_gold_err, "rivals": f3_rivals, "quartiles": (obs_q, g_q, d_q)},
    }


# =============================================================================
# COMBINE, BATTERY, SETTING GRID, STRONG-RUN GRID & CORELIB SPEC
# =============================================================================
def _sum_maps(m1, m2, m3):
    return {name: float(m1[name] + m2[name] + m3[name]) for name in LINES}


def _call_vec(tot_map):
    return tuple(1 if tot_map[name] >= THRESHOLD else 0 for name in LINES)


def build_core():
    d1 = simulate_step1(np.random.default_rng(SEED + 1))
    d2 = simulate_step2(np.random.default_rng(SEED + 2))
    d3 = simulate_step3(np.random.default_rng(SEED + 3))

    r1 = run_step1_estimators(d1)
    r2 = run_step2_estimators(d2)
    r3 = run_step3_estimators(d3)

    truth_tot = _sum_maps(d1["truth"], d2["truth"], d3["truth"])
    gold_tot = _sum_maps(r1["golden"], r2["golden"], r3["golden"])
    gcall = _call_vec(gold_tot)

    v1_list = list(r1["variants"].values())
    v2_list = list(r2["variants"].values())
    v3_list = list(r3["variants"].values())

    fam_tot = {name: [] for name in LINES}
    fam_s1 = {name: [] for name in LINES}
    fam_s2 = {name: [] for name in LINES}
    fam_s3 = {name: [] for name in LINES}

    def add_var(a1, a2, a3):
        t = _sum_maps(a1, a2, a3)
        for nm in LINES:
            fam_tot[nm].append(t[nm])
            fam_s1[nm].append(a1[nm])
            fam_s2[nm].append(a2[nm])
            fam_s3[nm].append(a3[nm])

    for a1 in v1_list:
        add_var(a1, r2["golden"], r3["golden"])
    for a2 in v2_list:
        add_var(r1["golden"], a2, r3["golden"])
    for a3 in v3_list:
        add_var(r1["golden"], r2["golden"], a3)
    for k in range(len(v1_list)):
        add_var(v1_list[k], v2_list[k], v3_list[k])

    cart_flips = 0
    worst_cart_margin = float("inf")
    worst_cart_line = None
    for a1, a2, a3 in itertools.product(v1_list, v2_list, v3_list):
        t = _sum_maps(a1, a2, a3)
        if _call_vec(t) != gcall:
            cart_flips += 1
        for nm in LINES:
            m_dist = abs(t[nm] - THRESHOLD)
            if m_dist < worst_cart_margin:
                worst_cart_margin = m_dist
                worst_cart_line = nm

    lat_s1 = _sum_maps(r1["rigorous"], r2["golden"], r3["golden"])
    lat_s2 = _sum_maps(r1["golden"], r2["rigorous"], r3["golden"])
    lat_s3 = _sum_maps(r1["golden"], r2["golden"], r3["rigorous"])
    lat_s12 = _sum_maps(r1["rigorous"], r2["rigorous"], r3["golden"])
    lat_s13 = _sum_maps(r1["rigorous"], r2["golden"], r3["rigorous"])
    lat_s23 = _sum_maps(r1["golden"], r2["rigorous"], r3["rigorous"])
    lat_all = _sum_maps(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    direct_tot = _sum_maps(r1["direct"], r2["direct"], r3["direct"])
    rigorous_tot = dict(lat_all)

    generous_s1, generous_s2, generous_s3 = r1["over"], r2["over"], r3["over"]
    generous_tot = _sum_maps(generous_s1, generous_s2, generous_s3)

    hedge_s1 = {nm: 0.85 * r1["hurried"][nm] + 0.15 * r1["golden"][nm] for nm in LINES}
    hedge_s2 = {nm: 0.85 * r2["direct"][nm] + 0.15 * r2["golden"][nm] for nm in LINES}
    hedge_s3 = {nm: 0.85 * r3["direct"][nm] + 0.15 * r3["golden"][nm] for nm in LINES}
    hedge_tot = _sum_maps(hedge_s1, hedge_s2, hedge_s3)

    hedge_50_tot = _sum_maps(
        {nm: 0.50 * r1["rigorous"][nm] + 0.50 * r1["golden"][nm] for nm in LINES},
        {nm: 0.50 * r2["rigorous"][nm] + 0.50 * r2["golden"][nm] for nm in LINES},
        {nm: 0.50 * r3["rigorous"][nm] + 0.50 * r3["golden"][nm] for nm in LINES},
    )
    hedge_30_tot = _sum_maps(
        {nm: 0.70 * r1["rigorous"][nm] + 0.30 * r1["golden"][nm] for nm in LINES},
        {nm: 0.70 * r2["rigorous"][nm] + 0.30 * r2["golden"][nm] for nm in LINES},
        {nm: 0.70 * r3["rigorous"][nm] + 0.30 * r3["golden"][nm] for nm in LINES},
    )

    cutoff_s1 = r1["cutoffs"]["trim_10"]
    cutoff_s2 = r2["cutoffs"]["gap_ge_4"]
    cutoff_s3 = r3["cutoffs"]["T24_L70"]
    cutoff_tot = _sum_maps(cutoff_s1, cutoff_s2, cutoff_s3)

    run_routes = {
        "generous": generous_tot,
        "calibrated": {"none": "Zero shipped files observe 2027 outcomes or noise-free latent lot/surveillance/hourly parameters."},
        "hedge": hedge_tot,
        "hedge:50_50": hedge_50_tot,
        "hedge:70_30": hedge_30_tot,
        "cutoff": cutoff_tot,
        "cutoff:trim5_gap2_T21": _sum_maps(r1["cutoffs"]["trim_5"], r2["cutoffs"]["gap_ge_2"], r3["cutoffs"]["T21_L60"]),
        "cutoff:trim15_gap5_T26": _sum_maps(r1["cutoffs"]["trim_15"], r2["cutoffs"]["gap_ge_5"], r3["cutoffs"]["T26_L75"]),
        "cutoff:trim20_gap6_T28": _sum_maps(r1["cutoffs"]["trim_20"], r2["cutoffs"]["gap_ge_6"], r3["cutoffs"]["T28_L80"]),
        "cutoff:trim25_gap10_T23": _sum_maps(r1["cutoffs"]["trim_25"], r2["cutoffs"]["gap_ge_10"], r3["cutoffs"]["T23_L65"]),
    }

    e1_g = max(abs(r1["f1"]["golden"] - r1["f1"]["truth"]), 1e-4)
    e2_g = max(r2["f2"]["golden"], 1e-4)
    e3_g = max(r3["f3"]["golden"], 1e-4)
    fal_rivals = {
        "direct": float((abs(r1["f1"]["rivals"]["direct"] - r1["f1"]["truth"]) / e1_g
                         + r2["f2"]["rivals"]["direct_flat"] / e2_g
                         + r3["f3"]["rivals"]["direct_trailing"] / e3_g) / 3.0),
        "rigorous": float((abs(r1["f1"]["rivals"]["rigorous_1way_eb"] - r1["f1"]["truth"]) / e1_g
                           + r2["f2"]["rivals"]["rigorous_grade_glm"] / e2_g
                           + r3["f3"]["rivals"]["rigorous_daily_glm"] / e3_g) / 3.0),
        "one_fact_shortcuts": float((abs(r1["f1"]["rivals"]["ofs_raw_ep_sub"] - r1["f1"]["truth"]) / e1_g
                                     + r2["f2"]["rivals"]["ofs_prev1_ipw"] / e2_g
                                     + r3["f3"]["rivals"]["ofs_binary_coinc"] / e3_g) / 3.0),
    }

    # Three distinct-regime graded lines per step, spanning opposite ends of each step's bias spectrum:
    #   S1: OSA-01 (ratio 6.6x), SAK-05 (ratio 3.0x), HIM-04 (ratio 1.6x, guard)
    #   S2: KYO-02 (ratio 5.7x), SAK-05 (ratio 2.9x, guard), OSA-01 (ratio 1.4x)
    #   S3: KOB-03 (Gold/Rigor 0.43), OSA-01 (Gold/Rigor 0.64), AMA-06 (Gold/Rigor 2.16)
    s1_graded = ["OSA-01", "HIM-04", "SAK-05"]
    s2_graded = ["KYO-02", "SAK-05", "OSA-01"]
    s3_graded = ["KOB-03", "OSA-01", "AMA-06"]

    figures = []
    for nm in s1_graded:
        figures.append({
            "id": f"S1_{nm}",
            "step": "Step1",
            "sentence": "S1_A" if nm == "OSA-01" else "S1_B",
            "weight": 1.0,
            "golden": r1["golden"][nm],
            "family": fam_s1[nm],
            "lattice": {
                "S1": r1["rigorous"][nm], "S2": r1["golden"][nm], "S3": r1["golden"][nm],
                "S1+S2": r1["rigorous"][nm], "S1+S3": r1["rigorous"][nm], "S2+S3": r1["golden"][nm],
                "S1+S2+S3": r1["rigorous"][nm],
            },
            "routes": {
                "direct": r1["direct"][nm], "rigorous": r1["rigorous"][nm],
                "generous": generous_s1[nm], "hedge": hedge_s1[nm], "cutoff": cutoff_s1[nm],
            },
        })
    for nm in s2_graded:
        figures.append({
            "id": f"S2_{nm}",
            "step": "Step2",
            "sentence": "S2_A" if nm == "KYO-02" else "S2_B",
            "weight": 1.0,
            "golden": r2["golden"][nm],
            "family": fam_s2[nm],
            "lattice": {
                "S1": r2["golden"][nm], "S2": r2["rigorous"][nm], "S3": r2["golden"][nm],
                "S1+S2": r2["rigorous"][nm], "S1+S3": r2["golden"][nm], "S2+S3": r2["rigorous"][nm],
                "S1+S2+S3": r2["rigorous"][nm],
            },
            "routes": {
                "direct": r2["direct"][nm], "rigorous": r2["rigorous"][nm],
                "generous": generous_s2[nm], "hedge": hedge_s2[nm], "cutoff": cutoff_s2[nm],
            },
        })
    for nm in s3_graded:
        figures.append({
            "id": f"S3_{nm}",
            "step": "Step3",
            "sentence": "S3_A" if nm == "KOB-03" else "S3_B",
            "weight": 1.0,
            "golden": r3["golden"][nm],
            "family": fam_s3[nm],
            "lattice": {
                "S1": r3["golden"][nm], "S2": r3["golden"][nm], "S3": r3["rigorous"][nm],
                "S1+S2": r3["golden"][nm], "S1+S3": r3["rigorous"][nm], "S2+S3": r3["rigorous"][nm],
                "S1+S2+S3": r3["rigorous"][nm],
            },
            "routes": {
                "direct": r3["direct"][nm], "rigorous": r3["rigorous"][nm],
                "generous": generous_s3[nm], "hedge": hedge_s3[nm], "cutoff": cutoff_s3[nm],
            },
        })

    members = {}
    for nm in LINES:
        members[nm] = {
            "lines": [THRESHOLD],
            "truth": truth_tot[nm],
            "golden": gold_tot[nm],
            "family": fam_tot[nm],
            "routes": {"direct": direct_tot[nm], "rigorous": rigorous_tot[nm]},
        }

    spec = {
        "task": "task6 architecture 9 (seed %d)" % SEED,
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "OSA-01",
                "said_out_loud": (
                    "Analytical ICP-MS calibration resets logged in the separate analyzer service table add a "
                    "zero-mean random multiplicative gain offset per calibration epoch that cancels inside "
                    "same-epoch lot replicates and inflates upper-tail assay non-conformance counts."
                ),
                "steps_left": 4,
                "precedents": ["L56", "L57", "L60"],
                "sides": {"over": _sum_maps(r1["over"], r2["golden"], r3["golden"])},
                "one_fact_shortcut": {
                    "members": _sum_maps(r1["ofs"], r2["golden"], r3["golden"]),
                    "figures": {f"S1_{nm}": r1["ofs"][nm] for nm in s1_graded},
                },
            },
            "S2": {
                "axis": "who",
                "opens": "KYO-02",
                "said_out_loud": (
                    "Visual QC inspections follow a stochastic continuous sampling schedule whose inspection "
                    "probability surges after rejected lots during autocorrelated process excursions, "
                    "inflating inspected defect rates across both product grades."
                ),
                "steps_left": 4,
                "precedents": ["L14", "L44", "L60"],
                "sides": {"over": _sum_maps(r1["golden"], r2["over"], r3["golden"])},
                "one_fact_shortcut": {
                    "members": _sum_maps(r1["golden"], r2["ofs"], r3["golden"]),
                    "figures": {f"S2_{nm}": r2["ofs"][nm] for nm in s2_graded},
                },
            },
            "S3": {
                "axis": "when",
                "opens": "KOB-03",
                "said_out_loud": (
                    "Daily burn-in stress faults integrate an hourly multiplicative ambient-temperature and "
                    "operating-load hazard (above a baseline floor) whose diurnal phase correlation reverses "
                    "under approved 2027 shift schedules even though daily marginal summaries remain unchanged."
                ),
                "steps_left": 4,
                "precedents": ["L88", "L94", "L114"],
                "sides": {"over": _sum_maps(r1["golden"], r2["golden"], r3["over"])},
                "one_fact_shortcut": {
                    "members": _sum_maps(r1["golden"], r2["golden"], r3["ofs"]),
                    "figures": {f"S3_{nm}": r3["ofs"][nm] for nm in s3_graded},
                },
            },
        },
        "lattice": {
            "S1": lat_s1, "S2": lat_s2, "S3": lat_s3,
            "S1+S2": lat_s12, "S1+S3": lat_s13, "S2+S3": lat_s23,
            "S1+S2+S3": lat_all,
        },
        "steps": {
            "Step1": {"title": "2027 expected assay out-of-spec lots per 1,000 lots (S1)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2027 expected visual-inspection rejected lots per 1,000 lots (S2)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 expected burn-in thermal-stress fault lots per 1,000 lots (S3)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "run_routes": run_routes,
        "falsification": {
            "check": (
                "Composite normalized held-out 2026 native-unit error ratio across F1 (same-epoch cross-lot "
                "assay ICC), F2 (clean-streak visual inspection & reject calibration), and F3 (diurnal-phase "
                "quartile burn-in fault RMSE); zero 2027 target outcomes observed."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": fal_rivals,
        },
    }

    return spec, d1, d2, d3, r1, r2, r3, {
        "cart_flips": cart_flips,
        "worst_cart_margin": worst_cart_margin,
        "worst_cart_line": worst_cart_line,
        "fam_s1": fam_s1,
        "fam_s2": fam_s2,
        "fam_s3": fam_s3,
        "fam_tot": fam_tot,
        "s1_graded": s1_graded,
        "s2_graded": s2_graded,
        "s3_graded": s3_graded,
    }


def check_extra_grids(spec, r1, r2, r3, diag):
    figs, _ = corelib._figures(spec, {_k: _v for _k, _v in spec["lattice"].items()})
    f_by_id = {f["id"]: f for f in figs}
    gcall = _call_vec({nm: spec["members"][nm]["golden"] for nm in LINES})

    s1_g, s2_g, s3_g = diag["s1_graded"], diag["s2_graded"], diag["s3_graded"]

    max_s1_mult = max(
        sum(1 for nm in s1_g if corelib._earned_v6(f_by_id[f"S1_{nm}"], mult * r1["rigorous"][nm]))
        for mult in np.linspace(0.05, 1.15, 56)
    )
    max_s1_trim = max(
        sum(1 for nm in s1_g if corelib._earned_v6(f_by_id[f"S1_{nm}"], mp[nm]))
        for mp in r1["cutoffs"].values()
    )

    max_s2_mult = max(
        sum(1 for nm in s2_g if corelib._earned_v6(f_by_id[f"S2_{nm}"], mult * r2["rigorous"][nm]))
        for mult in np.linspace(0.15, 1.10, 48)
    )
    max_s2_gap = max(
        sum(1 for nm in s2_g if corelib._earned_v6(f_by_id[f"S2_{nm}"], mp[nm]))
        for mp in r2["cutoffs"].values()
    )

    max_s3_mult = max(
        sum(1 for nm in s3_g if corelib._earned_v6(f_by_id[f"S3_{nm}"], mult * r3["rigorous"][nm]))
        for mult in np.linspace(0.15, 2.80, 54)
    )
    max_s3_bin = max(
        sum(1 for nm in s3_g if corelib._earned_v6(f_by_id[f"S3_{nm}"], mp[nm]))
        for mp in r3["cutoffs"].values()
    )

    sr1, sr2, sr3 = r1["strong_rivals"], r2["strong_rivals"], r3["strong_rivals"]
    single_land = []
    for k, mp in sr1.items():
        if _call_vec(_sum_maps(mp, r2["golden"], r3["golden"])) == gcall:
            single_land.append(k)
    for k, mp in sr2.items():
        if _call_vec(_sum_maps(r1["golden"], mp, r3["golden"])) == gcall:
            single_land.append(k)
    for k, mp in sr3.items():
        if _call_vec(_sum_maps(r1["golden"], r2["golden"], mp)) == gcall:
            single_land.append(k)

    pair_total = 0
    pair_land = []
    for k1, m1 in sr1.items():
        for k2, m2 in sr2.items():
            pair_total += 1
            if _call_vec(_sum_maps(m1, m2, r3["golden"])) == gcall:
                pair_land.append(f"{k1}+{k2}")
    for k1, m1 in sr1.items():
        for k3, m3 in sr3.items():
            pair_total += 1
            if _call_vec(_sum_maps(m1, r2["golden"], m3)) == gcall:
                pair_land.append(f"{k1}+{k3}")
    for k2, m2 in sr2.items():
        for k3, m3 in sr3.items():
            pair_total += 1
            if _call_vec(_sum_maps(r1["golden"], m2, m3)) == gcall:
                pair_land.append(f"{k2}+{k3}")

    print("\n=== ARCHITECT EXTRA GATES ===")
    print(f"Cartesian 729 combinations: flips = {diag['cart_flips']} / 729, worst margin = {diag['worst_cart_margin']:.2f} ({diag['worst_cart_line']})")
    print(f"F1 (2026 same-epoch cross-lot ICC): obs={r1['f1']['truth']:.4f}, gold={r1['f1']['golden']:.4f}, rivals={r1['f1']['rivals']}")
    print(f"F2 (2026 clean-streak RMSE):        gold={r2['f2']['golden']:.4f}, rivals={r2['f2']['rivals']}")
    print(f"F3 (2026 diurnal-phase RMSE):       gold={r3['f3']['golden']:.4f}, rivals={r3['f3']['rivals']}")
    oq, gq, dq = r3["f3"]["quartiles"]
    print("F3 quartile rates (obs / gold / daily_glm):")
    for i in range(4):
        print(f"  Q{i+1}: obs={oq[i]:5.2f}  gold={gq[i]:5.2f}  daily_glm={dq[i]:5.2f}")
    print("Setting grid max landed (out of 3 graded lines per step; MUST be <= 1):")
    print(f"  S1: flat_mult={max_s1_mult}/3, trim_cut={max_s1_trim}/3")
    print(f"  S2: flat_mult={max_s2_mult}/3, gap_cut={max_s2_gap}/3")
    print(f"  S3: flat_mult={max_s3_mult}/3, bin_coinc={max_s3_bin}/3")
    for pref, rr, gs in [("S1", r1, s1_g), ("S2", r2, s2_g), ("S3", r3, s3_g)]:
        for ck, mp in rr["cutoffs"].items():
            hits = [nm for nm in gs if corelib._earned_v6(f_by_id[f"{pref}_{nm}"], mp[nm])]
            if len(hits) >= 2:
                print(f"    cutoff detail: {pref} {ck} hit {hits}")
    print(f"Strong-run grid: singles landing golden={single_land}; pairs landing golden={len(pair_land)}/{pair_total} ({pair_land[:5]})")

    print("\n=== PER-STEP GOLDEN / BAND / RIGOROUS / DIRECT / OFS / OVER ===")
    for prefix, label, rr, fm in [
        ("S1", "Step 1 (Assay OOS / 1k lots)", r1, diag["fam_s1"]),
        ("S2", "Step 2 (Visual Reject / 1k lots)", r2, diag["fam_s2"]),
        ("S3", "Step 3 (Burn-In Fault / 1k lots)", r3, diag["fam_s3"]),
    ]:
        print(f"\n{label}:")
        print(f"  {'Line':8s} {'Gold':>7s} {'FamMin':>7s} {'FamMax':>7s} {'Direct':>7s} {'Rigor':>7s} {'OFS':>7s} {'Over':>7s} {'Graded':>7s}")
        for nm in LINES:
            fid = f"{prefix}_{nm}"
            fmin, fmax = min(fm[nm]), max(fm[nm])
            grd = "YES" if fid in f_by_id else "-"
            print(f"  {nm:8s} {rr['golden'][nm]:7.2f} {fmin:7.2f} {fmax:7.2f} {rr['direct'][nm]:7.2f} "
                  f"{rr['rigorous'][nm]:7.2f} {rr['ofs'][nm]:7.2f} {rr['over'][nm]:7.2f} {grd:>7s}")

    print("\n=== MARGIN / FAMILY SPREAD CHECK ===")
    min_ratio = float("inf")
    for nm in LINES:
        g = spec["members"][nm]["golden"]
        sp = max(abs(v - g) for v in spec["members"][nm]["family"])
        margin = abs(g - THRESHOLD)
        ratio = margin / max(sp, 1e-9)
        min_ratio = min(min_ratio, ratio)
        cls = "REMEDIATE" if g >= THRESHOLD else "RENEW"
        print(f"  {nm:8s} total={g:6.2f} ({cls:9s}) margin={margin:5.2f} spread={sp:5.2f} ratio={ratio:5.2f}x")
    print(f"  Nearest margin/spread ratio = {min_ratio:.2f}x (target >= 2.5x)")

    extra_ok = (
        diag["cart_flips"] == 0
        and len(pair_land) == 0
        and max_s1_mult <= 1 and max_s1_trim <= 1
        and max_s2_mult <= 1 and max_s2_gap <= 1
        and max_s3_mult <= 1 and max_s3_bin <= 1
        and min_ratio >= 2.5
    )
    print(f"EXTRA GATES: {'PASS' if extra_ok else 'NEEDS TUNING'}")
    return extra_ok


def main():
    spec, d1, d2, d3, r1, r2, r3, diag = build_core()
    rc = corelib.run(spec)
    extra_ok = check_extra_grids(spec, r1, r2, r3, diag)
    if rc == 0 and not extra_ok:
        print("NOTE: corelib passed, check extra_ok above for tuning targets.")
    return rc


if __name__ == "__main__":
    sys.exit(main())
