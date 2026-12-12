#!/usr/bin/env python3
"""task34 Architecture 5 core model (Svealand Kredit- och Handelsbank AB, Sweden, SEK).

Surgical Step-1-only legal upgrade over Architecture 4 (preserving proven 0/25 open Steps 2 and 3
100% byte-for-byte). Proves three strictly independent all-hard open analytical stumps
(Level 5: 25/25/25 + 15 REC + 10 IF) for 2027 SME credit-expansion capital allocation
(SEK 900M budget in three equal SEK 300M regional sleeves clearing a 200 bps net spread hurdle):

  Step 1 (S1, axis='unit'): Working-Capital SME overdraft book 2027 PD via cycle-rebuilt off-ledger
                            supplier-batch and Skatteverket VAT clearing accruals
                            (open lesson: uncounted_state_rebuilt_from_own_cycle).
  Step 2 (S2, axis='what'): SME Term-Loan portfolio PD via 4-state Hidden Markov deconvolution of
                            2022-2025 latent credit dynamics and diverging 2026 regional symmetric
                            ordinal rating misclassification noise (FROZEN byte-for-byte from Arch 4).
  Step 3 (S3, axis='when'): Commercial Real Estate SPV portfolio PD via parent-group cross-default
                            pre-maturity refinancing shortfall peaking 3-15 months before debt maturity
                            (FROZEN byte-for-byte from Arch 4).

Ends on sys.exit(corelib.run(spec)). Stage 3 imports world_wc, world_tl, world_cre directly.
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import erf, erfinv, expit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping")))
import corelib

SEED = 3404
REGIONS = ("UPP", "LNK", "MLM", "UME", "ORB", "JNK", "KRL")
REGION_NAMES = {
    "UPP": "Uppsala",
    "LNK": "Linkoping",
    "MLM": "Malmo",
    "UME": "Umea",
    "ORB": "Orebro",
    "JNK": "Jonkoping",
    "KRL": "Karlstad",
}

# Filed policy parameters (SKH_2027_SME_Credit_Allocation_Brief.pdf and book_parameters_2027.xlsx)
BUDGET_SEKM = 900.0
SLEEVE_SEKM = 300.0
TOP_K = 3
HURDLE_BPS = 200.0
W_WC, W_TL, W_CRE = 0.35, 0.35, 0.30
LGD_WC, LGD_TL, LGD_CRE = 0.65, 0.60, 0.56

# Target 2027 Risk-Adjusted Net Credit Spread (bps) used once to place realistic filed regional lending margins
TARGET_NET_SPREAD = {
    "UPP": 268.0,
    "LNK": 264.0,
    "MLM": 260.0,
    "UME": 216.0,
    "ORB": 184.0,
    "JNK": 176.0,
    "KRL": 182.0,
}


def norm_cdf(x):
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=float) / math.sqrt(2.0)))


def norm_ppf(p):
    p_clip = np.clip(np.asarray(p, dtype=float), 1e-6, 1.0 - 1e-6)
    return math.sqrt(2.0) * erfinv(2.0 * p_clip - 1.0)


# =============================================================================
# STEP 1: SME WORKING-CAPITAL OVERDRAFT BOOK (WC, Archive 1, Axis='unit')
# Open lesson: uncounted_state_rebuilt_from_own_cycle
# Year-end net operating-account overdraft snapshots omit off-ledger accrued
# trade-supplier batch and Skatteverket VAT/payroll liabilities accumulated
# since each borrower's own recurring clearing dates.
# =============================================================================

WC_SNAP_YEARS = (2022, 2023, 2024, 2025)
# Macro credit-stress index keyed by performance_year = snapshot_year + 1 (2023-2026 closed; 2027 baseline 0.00)
WC_MACRO_PERF = {2023: 0.32, 2024: 0.42, 2025: 0.06, 2026: -0.18, 2027: 0.00}

WC_N_HIST = {
    "UPP": 820,
    "LNK": 790,
    "MLM": 810,
    "UME": 760,
    "ORB": 800,
    "JNK": 810,
    "KRL": 780,
}

WC_N_2027 = {
    "UPP": 1120,
    "LNK": 1060,
    "MLM": 1090,
    "UME": 980,
    "ORB": 1140,
    "JNK": 1080,
    "KRL": 1040,
}

# Active 2026Q4 regional profiles: (u_true_mean, phi_sup_a, phi_sup_b, phi_tax_a, phi_tax_b, turn_scale)
# UPP: safe true leverage (0.72), late-Dec cleared (phi~0.11) -> high visible u_snap (~0.65)
# ORB: stretched true leverage (1.08), mid-Oct cleared (phi~0.87) & high clearing turnover -> low visible u_snap (~0.40)
# UME: safe true leverage (0.76), mid-Oct cleared (phi~0.81) BUT low turnover (0.32x) -> foils raw elapsed-days shortcut
WC_2027_PROF = {
    "UPP": (0.72, 1.15, 9.20, 1.15, 9.20, 1.00),
    "LNK": (0.87, 2.60, 4.40, 2.60, 4.40, 0.96),
    "MLM": (0.93, 4.00, 4.00, 4.00, 4.00, 1.00),
    "UME": (0.76, 7.60, 1.80, 7.60, 1.80, 0.32),
    "ORB": (1.08, 8.80, 1.35, 8.80, 1.35, 1.58),
    "JNK": (1.02, 5.40, 2.50, 5.40, 2.50, 1.12),
    "KRL": (0.97, 4.70, 3.30, 4.70, 3.30, 1.04),
}

WC_B0 = -3.88
WC_B_U = 2.30
WC_B_UC = -0.25
WC_B_EQ = -0.17
WC_B_MACRO = 0.44


def _sim_clearing_events(rng, n, limit_sek, c_days, s_days, r_daily_L, yr_days, noise_sd=0.055, collect=False):
    """Simulate recurring integer-SEK clearing batches over a snapshot year ending Dec 31.
    Every firm has >= 3 events (c_sup in {45,60,90}, c_tax in {60,90,120}), guaranteeing >= 2 inter-event gaps.
    When collect=True, returns exact (dates, batches_sek) lists so Stage 3 CSVs reproduce core.py to 0.000%.
    """
    ann_rate_L = np.zeros(n, dtype=float)
    gap_rate_L = np.zeros(n, dtype=float)
    last_rate_L = np.zeros(n, dtype=float)
    med_rate_L = np.zeros(n, dtype=float)
    dec_out_L = np.zeros(n, dtype=float)
    n_events = np.zeros(n, dtype=float)
    mean_batch_L = np.zeros(n, dtype=float)
    ev_dates = [] if collect else None
    ev_batches = [] if collect else None

    for i in range(n):
        c = int(c_days[i])
        s = int(s_days[i])
        r = float(r_daily_L[i])
        L = float(limit_sek[i])
        dates = []
        d = yr_days - s
        while d >= 1:
            dates.append(d)
            d -= c
        dates.reverse()
        if len(dates) >= 3:
            jit = rng.integers(-1, 2, size=len(dates) - 1)
            for k in range(len(dates) - 1):
                dates[k] = max(1, min(dates[k + 1] - 10, dates[k] + int(jit[k])))
        gaps = [float(c)] + [float(dates[k] - dates[k - 1]) for k in range(1, len(dates))]
        batches_sek = [float(round(r * g * L * float(np.exp(rng.normal(0.0, noise_sd))))) for g in gaps]
        batches = [b / L for b in batches_sek]
        n_ev = len(dates)
        n_events[i] = n_ev
        tot = sum(batches)
        ann_rate_L[i] = tot / float(yr_days)
        mean_batch_L[i] = tot / n_ev
        dec_out_L[i] = sum(b for dt, b in zip(dates, batches) if dt > yr_days - 31)
        span = float(dates[-1] - dates[0])
        gap_rate_L[i] = sum(batches[1:]) / span
        ratios = [batches[k] / gaps[k] for k in range(1, n_ev)]
        last_rate_L[i] = ratios[-1]
        med_rate_L[i] = float(np.median(ratios))
        if collect:
            ev_dates.append(dates)
            ev_batches.append(batches_sek)

    return ann_rate_L, gap_rate_L, last_rate_L, med_rate_L, dec_out_L, n_events, mean_batch_L, ev_dates, ev_batches


def world_wc(seed=SEED, return_events=False):
    rng = np.random.default_rng(seed + 101)

    def gen_block(is_2027):
        cols = [
            "reg_idx", "snap_yr", "perf_yr", "limit_sek", "net_drawn_sek",
            "u_snap", "u_true", "uc", "eq", "macro",
            "s_sup", "s_tax", "c_sup", "c_tax",
            "a_sup_gap", "a_tax_gap", "a_sup_ann", "a_tax_ann",
            "a_sup_last", "a_tax_last", "a_sup_med", "a_tax_med",
            "ann_sup_L", "ann_tax_L", "n_sup", "n_tax", "mb_sup_L", "mb_tax_L", "dec_out_L",
            "y", "p_true",
        ]
        buf = {k: [] for k in cols}
        sup_ev_all = [] if return_events else None
        tax_ev_all = [] if return_events else None
        snap_years = (2026,) if is_2027 else WC_SNAP_YEARS

        for syr in snap_years:
            pyr = syr + 1
            yr_days = 366 if syr == 2024 else 365
            for ri, reg in enumerate(REGIONS):
                n = WC_N_2027[reg] if is_2027 else WC_N_HIST[reg]
                limit_sek = np.round(np.clip(rng.lognormal(math.log(4.5e6), 0.48, n), 1.2e6, 16.0e6), -3)
                uc = np.round(rng.normal(0.0, 1.0, n), 4)
                eq = np.round(rng.normal(0.0, 1.0, n), 4)
                c_sup = rng.choice([45, 60, 90], size=n, p=[0.24, 0.34, 0.42])
                c_tax = rng.choice([60, 90, 120], size=n, p=[0.22, 0.56, 0.22])
                if not is_2027:
                    phi_sup = rng.uniform(0.04, 0.96, n)
                    phi_tax = rng.uniform(0.04, 0.96, n)
                    turn = np.clip(rng.lognormal(0.0, 0.42, n), 0.24, 2.50)
                    u_true = np.clip(rng.normal(0.90, 0.19, n), 0.32, 1.55)
                else:
                    um, as1, bs1, at1, bt1, ts = WC_2027_PROF[reg]
                    phi_sup = np.clip(rng.beta(as1, bs1, n), 0.03, 0.97)
                    phi_tax = np.clip(rng.beta(at1, bt1, n), 0.03, 0.97)
                    turn = np.clip(ts * rng.lognormal(0.0, 0.24, n), 0.20, 2.50)
                    u_true = np.clip(rng.normal(um, 0.17, n), 0.32, 1.55)

                r_sup_L = (0.0038 * turn) * rng.uniform(0.85, 1.15, n)
                r_tax_L = (0.0027 * turn) * rng.uniform(0.85, 1.15, n)
                s_sup = np.clip(np.round(phi_sup * c_sup), 1, c_sup - 1).astype(int)
                s_tax = np.clip(np.round(phi_tax * c_tax), 1, c_tax - 1).astype(int)
                u_snap_raw = u_true - (r_sup_L * s_sup + r_tax_L * s_tax) + rng.normal(0.0, 0.020, n)
                net_drawn_sek = np.round(u_snap_raw * limit_sek)
                u_snap = net_drawn_sek / limit_sek

                ann_s, gap_s, last_s, med_s, dec_s, n_s, mb_s, sd_s, sb_s = _sim_clearing_events(
                    rng, n, limit_sek, c_sup, s_sup, r_sup_L, yr_days, collect=return_events
                )
                ann_t, gap_t, last_t, med_t, dec_t, n_t, mb_t, sd_t, sb_t = _sim_clearing_events(
                    rng, n, limit_sek, c_tax, s_tax, r_tax_L, yr_days, collect=return_events
                )
                if return_events:
                    for ds, bs in zip(sd_s, sb_s):
                        sup_ev_all.append((ds, bs))
                    for dt, bt in zip(sd_t, sb_t):
                        tax_ev_all.append((dt, bt))

                eta = WC_B0 + WC_B_U * u_true + WC_B_UC * uc + WC_B_EQ * eq + WC_B_MACRO * WC_MACRO_PERF[pyr]
                p_true = norm_cdf(eta)
                y = (rng.random(n) < p_true).astype(int)

                vals = {
                    "reg_idx": np.full(n, ri, dtype=int),
                    "snap_yr": np.full(n, syr, dtype=int),
                    "perf_yr": np.full(n, pyr, dtype=int),
                    "limit_sek": limit_sek,
                    "net_drawn_sek": net_drawn_sek,
                    "u_snap": u_snap,
                    "u_true": u_true,
                    "uc": uc,
                    "eq": eq,
                    "macro": np.full(n, WC_MACRO_PERF[pyr], dtype=float),
                    "s_sup": s_sup.astype(float),
                    "s_tax": s_tax.astype(float),
                    "c_sup": c_sup.astype(float),
                    "c_tax": c_tax.astype(float),
                    "a_sup_gap": gap_s * s_sup,
                    "a_tax_gap": gap_t * s_tax,
                    "a_sup_ann": ann_s * s_sup,
                    "a_tax_ann": ann_t * s_tax,
                    "a_sup_last": last_s * s_sup,
                    "a_tax_last": last_t * s_tax,
                    "a_sup_med": med_s * s_sup,
                    "a_tax_med": med_t * s_tax,
                    "ann_sup_L": ann_s * float(yr_days),
                    "ann_tax_L": ann_t * float(yr_days),
                    "n_sup": n_s,
                    "n_tax": n_t,
                    "mb_sup_L": mb_s,
                    "mb_tax_L": mb_t,
                    "dec_out_L": dec_s + dec_t,
                    "y": y,
                    "p_true": p_true,
                }
                for k, v in vals.items():
                    buf[k].append(v)

        out = {k: np.concatenate(v) for k, v in buf.items()}
        if return_events:
            out["sup_events"] = sup_ev_all
            out["tax_events"] = tax_ev_all
        return out

    hist = gen_block(False)
    book27 = gen_block(True)
    true_pd27 = {
        reg: 100.0 * float(book27["p_true"][book27["reg_idx"] == ri].mean())
        for ri, reg in enumerate(REGIONS)
    }
    return {"hist": hist, "book27": book27, "true_pd27": true_pd27}



def _fit_glm_binary(X, y, link="probit", l2=1e-4):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    p = X.shape[1]

    def nll_and_grad(beta):
        eta = np.clip(X @ beta, -12.0, 12.0)
        if link == "probit":
            mu = np.clip(norm_cdf(eta), 1e-12, 1.0 - 1e-12)
            dmu = np.exp(-0.5 * eta * eta) / math.sqrt(2.0 * math.pi)
        elif link == "logit":
            mu = np.clip(expit(eta), 1e-12, 1.0 - 1e-12)
            dmu = mu * (1.0 - mu)
        else:
            e_eta = np.exp(np.clip(eta, -12.0, 3.2))
            mu = np.clip(1.0 - np.exp(-e_eta), 1e-12, 1.0 - 1e-12)
            dmu = e_eta * np.exp(-e_eta)
        nll = -np.sum(y * np.log(mu) + (1.0 - y) * np.log(1.0 - mu)) + 0.5 * l2 * np.sum(beta[1:] ** 2)
        w = (mu - y) * dmu / (mu * (1.0 - mu))
        grad = X.T @ w
        grad[1:] += l2 * beta[1:]
        return float(nll), grad

    beta0 = np.zeros(p)
    beta0[0] = -2.0
    return minimize(nll_and_grad, beta0, jac=True, method="BFGS", options={"gtol": 1e-6, "maxiter": 200}).x


def _predict_binary(X, beta, link="probit"):
    eta = np.clip(np.asarray(X, dtype=float) @ beta, -12.0, 12.0)
    if link == "probit":
        return norm_cdf(eta)
    if link == "logit":
        return expit(eta)
    return 1.0 - np.exp(-np.exp(np.clip(eta, -12.0, 3.2)))


def _wc_f1_stat(p_vec, h):
    """Native closed-archive (2022-2025 snapshots) high-accrual (a_tot >= 0.50) vs low-accrual (a_tot <= 0.15)
    12-month default gap (pp) matched inside the same observed overdraft-utilization band (0.20 <= u_snap <= 0.80)."""
    a_tot = h["a_sup_gap"] + h["a_tax_gap"]
    ms = (h["u_snap"] >= 0.20) & (h["u_snap"] <= 0.80)
    hi = ms & (a_tot >= 0.50)
    lo = ms & (a_tot <= 0.15)
    return 100.0 * (float(p_vec[hi].mean()) - float(p_vec[lo].mean()))


def _wc_design(d, rate_mode="gap", spec_mode="combined", sl=slice(None), include_reg=False):
    u = d["u_snap"][sl]
    as_ = d[f"a_sup_{rate_mode}"][sl]
    at_ = d[f"a_tax_{rate_mode}"][sl]
    u_reb = u + as_ + at_
    cols = [np.ones(len(u), dtype=float)]
    if spec_mode == "combined":
        cols.append(u_reb)
    elif spec_mode == "free2":
        cols.extend([u, as_ + at_])
    elif spec_mode == "free3":
        cols.extend([u, as_, at_])
    elif spec_mode == "quad":
        cols.extend([u_reb, u_reb ** 2])
    elif spec_mode == "spline":
        cols.extend([u_reb, np.maximum(0.0, u_reb - 0.80), np.maximum(0.0, u_reb - 1.05)])
    cols.extend([d["uc"][sl], d["eq"][sl], d["macro"][sl]])
    if include_reg:
        for ri in range(1, len(REGIONS)):
            cols.append((d["reg_idx"][sl] == ri).astype(float))
    return np.column_stack(cols)


def fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="combined", start_yr=2022, include_reg=False):
    h, b27 = w["hist"], w["book27"]
    mask = h["snap_yr"] >= start_yr
    X_h = _wc_design(h, rate_mode=rate_mode, spec_mode=spec_mode, sl=mask, include_reg=include_reg)
    beta = _fit_glm_binary(X_h, h["y"][mask], link=link)
    X_27 = _wc_design(b27, rate_mode=rate_mode, spec_mode=spec_mode, include_reg=include_reg)
    p27 = _predict_binary(X_27, beta, link=link)
    preds = {reg: 100.0 * float(p27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    X_all = _wc_design(h, rate_mode=rate_mode, spec_mode=spec_mode, include_reg=include_reg)
    p_all = _predict_binary(X_all, beta, link=link)
    return preds, beta, _wc_f1_stat(p_all, h)


def wc_routes_and_variants(w):
    h, b27 = w["hist"], w["book27"]
    golden, b_g, f1_golden = fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="combined", start_yr=2022)
    f1_obs = _wc_f1_stat(h["y"].astype(float), h)

    variants = [
        ("probit_comb_gap_22_25", golden),
        ("logit_comb_gap_22_25", fit_wc_golden(w, link="logit", rate_mode="gap", spec_mode="combined")[0]),
        ("cloglog_comb_gap_22_25", fit_wc_golden(w, link="cloglog", rate_mode="gap", spec_mode="combined")[0]),
        ("probit_free2_gap_22_25", fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="free2")[0]),
        ("probit_free3_gap_22_25", fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="free3")[0]),
        ("logit_free3_gap_22_25", fit_wc_golden(w, link="logit", rate_mode="gap", spec_mode="free3")[0]),
        ("probit_comb_ann_22_25", fit_wc_golden(w, link="probit", rate_mode="ann", spec_mode="combined")[0]),
        ("probit_comb_last_22_25", fit_wc_golden(w, link="probit", rate_mode="last", spec_mode="combined")[0]),
        ("logit_comb_last_22_25", fit_wc_golden(w, link="logit", rate_mode="last", spec_mode="combined")[0]),
        ("probit_comb_med_22_25", fit_wc_golden(w, link="probit", rate_mode="med", spec_mode="combined")[0]),
        ("probit_comb_regFE", fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="combined", include_reg=True)[0]),
        ("probit_free3_regFE", fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="free3", include_reg=True)[0]),
        ("probit_comb_23_25", fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="combined", start_yr=2023)[0]),
        ("probit_quad_gap_22_25", fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="quad")[0]),
        ("probit_spline_gap_22_25", fit_wc_golden(w, link="probit", rate_mode="gap", spec_mode="spline")[0]),
    ]

    direct = {reg: 100.0 * float(h["y"][h["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    p_dir = np.array([direct[REGIONS[ri]] / 100.0 for ri in h["reg_idx"]])
    f1_direct = _wc_f1_stat(p_dir, h)

    X_ref_h = np.column_stack([np.ones(len(h["y"])), h["u_snap"], h["uc"], h["eq"], h["macro"]])
    X_ref_27 = np.column_stack([np.ones(len(b27["y"])), b27["u_snap"], b27["uc"], b27["eq"], b27["macro"]])
    b_ref = _fit_glm_binary(X_ref_h, h["y"], link="logit")
    p_ref_h, p_ref_27 = _predict_binary(X_ref_h, b_ref, "logit"), _predict_binary(X_ref_27, b_ref, "logit")
    reflex = {reg: 100.0 * float(p_ref_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f1_reflex = _wc_f1_stat(p_ref_h, h)

    def rig_X(d):
        cols = [
            np.ones(len(d["y"]), dtype=float),
            d["u_snap"], d["uc"], d["eq"], d["macro"],
            d["ann_sup_L"], d["ann_tax_L"], d["n_sup"], d["n_tax"],
            d["mb_sup_L"], d["mb_tax_L"], d["dec_out_L"],
        ]
        for ri in range(1, len(REGIONS)):
            cols.append((d["reg_idx"] == ri).astype(float))
        return np.column_stack(cols)

    X_rig_h, X_rig_27 = rig_X(h), rig_X(b27)
    b_rig = _fit_glm_binary(X_rig_h, h["y"], link="logit")
    p_rig_h, p_rig_27 = _predict_binary(X_rig_h, b_rig, "logit"), _predict_binary(X_rig_27, b_rig, "logit")
    rigorous = {reg: 100.0 * float(p_rig_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f1_rigorous = _wc_f1_stat(p_rig_h, h)

    # Coded one-fact shortcut: solver adds raw elapsed days (s_sup, s_tax) without rebuilding firm daily accrual rate / limit
    X_of_h = np.column_stack([np.ones(len(h["y"])), h["u_snap"], h["s_sup"] / 30.0, h["s_tax"] / 30.0, h["uc"], h["eq"], h["macro"]])
    X_of_27 = np.column_stack([np.ones(len(b27["y"])), b27["u_snap"], b27["s_sup"] / 30.0, b27["s_tax"] / 30.0, b27["uc"], b27["eq"], b27["macro"]])
    b_of = _fit_glm_binary(X_of_h, h["y"], link="probit")
    p_of_h, p_of_27 = _predict_binary(X_of_h, b_of, "probit"), _predict_binary(X_of_27, b_of, "probit")
    one_fact = {reg: 100.0 * float(p_of_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f1_one_fact = _wc_f1_stat(p_of_h, h)

    # Secondary partial-rebuild check: supplier accrual rebuilt, Skatteverket VAT accrual omitted
    X_sup_h = np.column_stack([np.ones(len(h["y"])), h["u_snap"] + h["a_sup_gap"], h["uc"], h["eq"], h["macro"]])
    X_sup_27 = np.column_stack([np.ones(len(b27["y"])), b27["u_snap"] + b27["a_sup_gap"], b27["uc"], b27["eq"], b27["macro"]])
    b_sup = _fit_glm_binary(X_sup_h, h["y"], link="probit")
    p_sup_27 = _predict_binary(X_sup_27, b_sup, "probit")
    sup_only = {reg: 100.0 * float(p_sup_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}

    # Over-corrected side: adding FULL cycle batch bills onto u_snap (double-counting already-settled balances on UPP)
    u_over_h = h["u_snap"] + h["mb_sup_L"] + h["mb_tax_L"]
    u_over_27 = b27["u_snap"] + b27["mb_sup_L"] + b27["mb_tax_L"]
    p_over_h = _predict_binary(np.column_stack([np.ones(len(h["y"])), u_over_h, h["uc"], h["eq"], h["macro"]]), b_g, "probit")
    p_over_27 = _predict_binary(np.column_stack([np.ones(len(b27["y"])), u_over_27, b27["uc"], b27["eq"], b27["macro"]]), b_g, "probit")
    over = {reg: 100.0 * float(p_over_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f1_over = _wc_f1_stat(p_over_h, h)

    m25 = h["snap_yr"] == 2025
    m2425 = h["snap_yr"] >= 2024
    calibrated, cal_2425 = {}, {}
    for ri, reg in enumerate(REGIONS):
        r25 = 100.0 * float(h["y"][(h["reg_idx"] == ri) & m25].mean())
        r2425 = 100.0 * float(h["y"][(h["reg_idx"] == ri) & m2425].mean())
        p25_hat = 100.0 * float(p_ref_h[(h["reg_idx"] == ri) & m25].mean())
        p2425_hat = 100.0 * float(p_ref_h[(h["reg_idx"] == ri) & m2425].mean())
        calibrated[reg] = reflex[reg] * (r25 / max(p25_hat, 0.1))
        cal_2425[reg] = reflex[reg] * (r2425 / max(p2425_hat, 0.1))

    def make_cutoff(thresh, bump):
        flag = ((b27["s_sup"] + b27["s_tax"]) >= thresh).astype(float)
        return {reg: reflex[reg] + bump * float(flag[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}

    cutoff, cutoff_tight, cutoff_loose = make_cutoff(100.0, 2.0), make_cutoff(80.0, 1.4), make_cutoff(120.0, 2.8)
    hedge = dict(reflex)
    hedge_25 = {r: 0.75 * reflex[r] + 0.25 * one_fact[r] for r in REGIONS}
    hedge_45 = {r: 0.55 * reflex[r] + 0.45 * one_fact[r] for r in REGIONS}

    a_tot_h = h["a_sup_gap"] + h["a_tax_gap"]
    cons_slope = float(np.cov(a_tot_h, h["u_snap"])[0, 1] / np.var(a_tot_h))

    return {
        "golden": golden, "truth": w["true_pd27"], "variants": variants,
        "direct": direct, "reflex": reflex, "rigorous": rigorous, "one_fact": one_fact,
        "sup_only": sup_only, "over": over,
        "calibrated": calibrated, "calibrated:2526": cal_2425,
        "cutoff": cutoff, "cutoff:tight": cutoff_tight, "cutoff:loose": cutoff_loose,
        "hedge": hedge, "hedge:w25": hedge_25, "hedge:w45": hedge_45,
        "f1": {"obs": f1_obs, "golden": f1_golden, "direct": f1_direct, "reflex": f1_reflex,
               "rigorous": f1_rigorous, "one_fact": f1_one_fact, "generous": f1_over},
        "cons_slope": cons_slope,
    }



# =============================================================================
# STEP 2: SME TERM-LOAN & EQUIPMENT BOOK (TL, Archive 2, Axis='what')
# =============================================================================

TL_T_TRUE = np.array([
    [0.946, 0.044, 0.008, 0.0015, 0.0005],
    [0.036, 0.902, 0.052, 0.0080, 0.0020],
    [0.006, 0.056, 0.858, 0.0705, 0.0095],
    [0.001, 0.010, 0.088, 0.8210, 0.0800],
    [0.000, 0.000, 0.000, 0.0000, 1.0000],
], dtype=float)

TL_TRUE_4Q_PD = np.linalg.matrix_power(TL_T_TRUE, 4)[:4, 4]


def emission_symmetric(eps, decay=0.50):
    e = np.clip(float(eps), 1e-5, 0.72)
    d = np.clip(float(decay), 0.05, 0.98)
    M = np.zeros((4, 4), dtype=float)
    for z in range(4):
        w = np.array([0.0 if y == z else (d ** abs(y - z)) for y in range(4)], dtype=float)
        w /= w.sum()
        M[z] = e * w
        M[z, z] = 1.0 - e
    return M


TL_EPS_HIST = 0.035
TL_DECAY_TRUE = 0.50

TL_EPS_2026 = {
    "UPP": 0.14,
    "LNK": 0.59,
    "MLM": 0.12,
    "UME": 0.44,
    "ORB": 0.04,
    "JNK": 0.56,
    "KRL": 0.05,
}

TL_LOANS_N = {
    "UPP": 4042,
    "LNK": 4326,
    "MLM": 4118,
    "UME": 3814,
    "ORB": 3884,
    "JNK": 4162,
    "KRL": 3928,
}

TL_PI_2026Q1 = {
    "UPP": np.array([0.52, 0.31, 0.12, 0.05]),
    "LNK": np.array([0.66, 0.24, 0.07, 0.03]),
    "MLM": np.array([0.48, 0.32, 0.14, 0.06]),
    "UME": np.array([0.46, 0.29, 0.15, 0.10]),
    "ORB": np.array([0.38, 0.34, 0.17, 0.11]),
    "JNK": np.array([0.09, 0.14, 0.22, 0.55]),
    "KRL": np.array([0.36, 0.34, 0.18, 0.12]),
}

TL_PI_HIST = np.array([0.40, 0.32, 0.17, 0.11])

_PATHS = np.array(list(itertools.product(range(4), repeat=4)), dtype=int)
_P0, _P1, _P2, _P3 = _PATHS[:, 0], _PATHS[:, 1], _PATHS[:, 2], _PATHS[:, 3]


def _sim_tl_cohort_counts(rng, n_loans, pi_init, T, M_emit, with_next_yr_default=True):
    z1 = rng.choice(4, size=n_loans, p=pi_init)
    alive = np.ones(n_loans, dtype=bool)
    z_hist = np.zeros((n_loans, 4), dtype=int)
    z_hist[:, 0] = z1
    for q in range(1, 4):
        prev = z_hist[:, q - 1]
        u = rng.random(n_loans)
        nxt = np.full(n_loans, 4, dtype=int)
        for st in range(4):
            m = alive & (prev == st)
            if np.any(m):
                nxt[m] = np.searchsorted(np.cumsum(T[st]), u[m])
        alive &= (nxt < 4)
        z_hist[:, q] = nxt

    z_surv = z_hist[alive]
    n_surv = len(z_surv)
    y_surv = np.empty((n_surv, 4), dtype=int)
    for q in range(4):
        u = rng.random(n_surv)
        for st in range(4):
            m = z_surv[:, q] == st
            if np.any(m):
                y_surv[m, q] = np.searchsorted(np.cumsum(M_emit[st]), u[m])

    path_idx = y_surv[:, 0] * 64 + y_surv[:, 1] * 16 + y_surv[:, 2] * 4 + y_surv[:, 3]
    counts_256 = np.bincount(path_idx, minlength=256)
    p_def_next = TL_TRUE_4Q_PD[z_surv[:, 3]]
    true_pd_pct = 100.0 * float(p_def_next.mean())
    if with_next_yr_default:
        y_def = (rng.random(n_surv) < p_def_next).astype(int)
        def_256 = np.bincount(path_idx, weights=y_def, minlength=256).astype(int)
    else:
        def_256 = None
    return counts_256, def_256, true_pd_pct


def world_tl(seed=SEED):
    rng = np.random.default_rng(seed + 23)
    M_hist = emission_symmetric(TL_EPS_HIST, decay=TL_DECAY_TRUE)

    hist_counts, hist_defs = {}, {}
    for yr in (2022, 2023, 2024, 2025):
        for reg in REGIONS:
            tilt = rng.normal(0.0, 0.015, size=4)
            pi_r = np.clip(TL_PI_HIST + tilt, 0.04, 0.65)
            pi_r /= pi_r.sum()
            c256, d256, _ = _sim_tl_cohort_counts(rng, TL_LOANS_N[reg], pi_r, TL_T_TRUE, M_hist, with_next_yr_default=True)
            hist_counts[(yr, reg)] = c256
            hist_defs[(yr, reg)] = d256

    c2026, true_pd27 = {}, {}
    for reg in REGIONS:
        M_26 = emission_symmetric(TL_EPS_2026[reg], decay=TL_DECAY_TRUE)
        n_start = int(round(TL_LOANS_N[reg] * 1.06))
        c256, _, tpd = _sim_tl_cohort_counts(rng, n_start, TL_PI_2026Q1[reg], TL_T_TRUE, M_26, with_next_yr_default=False)
        c2026[reg] = c256
        true_pd27[reg] = tpd

    return {"hist_counts": hist_counts, "hist_defs": hist_defs, "c2026": c2026, "true_pd27": true_pd27}


def _hmm_path_probs_and_z4_post(pi1, T4_surv, M):
    a1 = pi1[None, :] * M[:, _P0].T
    a2 = (a1 @ T4_surv) * M[:, _P1].T
    a3 = (a2 @ T4_surv) * M[:, _P2].T
    a4 = (a3 @ T4_surv) * M[:, _P3].T
    p_path = np.clip(a4.sum(axis=1), 1e-15, 1.0)
    post_z4 = a4 / p_path[:, None]
    return p_path, post_z4


def _ck_excess_diag(counts_256):
    c = np.asarray(counts_256, dtype=float)
    P1 = np.zeros((4, 4), dtype=float)
    for pa, pb in ((_P0, _P1), (_P1, _P2), (_P2, _P3)):
        for i in range(4):
            for j in range(4):
                P1[i, j] += float(c[(pa == i) & (pb == j)].sum())
    P1 /= np.clip(P1.sum(axis=1, keepdims=True), 1e-12, None)
    P2 = np.zeros((4, 4), dtype=float)
    for pa, pb in ((_P0, _P2), (_P1, _P3)):
        for i in range(4):
            for j in range(4):
                P2[i, j] += float(c[(pa == i) & (pb == j)].sum())
    P2 /= np.clip(P2.sum(axis=1, keepdims=True), 1e-12, None)
    return 100.0 * float(np.mean(np.diag(P2) - np.diag(P1 @ P1)))


def _unpack_t4_surv(params):
    logits = np.zeros((4, 4), dtype=float)
    idx = 0
    for i in range(4):
        for j in range(4):
            if i != j:
                logits[i, j] = params[idx]
                idx += 1
    logits -= logits.max(axis=1, keepdims=True)
    e = np.exp(logits)
    return e / e.sum(axis=1, keepdims=True)


def fit_tl_hmm_hist(w, start_yr=2022, decay=0.50, free_decay=True):
    tot_c = np.zeros(256, dtype=float)
    tot_d = np.zeros(256, dtype=float)
    for yr in range(start_yr, 2026):
        for reg in REGIONS:
            tot_c += w["hist_counts"][(yr, reg)]
            tot_d += w["hist_defs"][(yr, reg)]
    tot_s = tot_c - tot_d

    def nll(theta):
        T4 = _unpack_t4_surv(theta[:12])
        pi_log = np.concatenate([[0.0], theta[12:15]])
        pi_log -= pi_log.max()
        pi1 = np.exp(pi_log); pi1 /= pi1.sum()
        eps = float(expit(theta[15])) * 0.70
        dec = 0.08 + float(expit(theta[20])) * 0.85 if free_decay else decay
        M = emission_symmetric(eps, decay=dec)
        d_lat = expit(np.clip(theta[16:20], -9.0, 4.0))
        p_path, post_z4 = _hmm_path_probs_and_z4_post(pi1, T4, M)
        p_def_path = np.clip(post_z4 @ d_lat, 1e-12, 1.0 - 1e-12)
        return float(-(np.sum(tot_c * np.log(p_path)) + np.sum(tot_d * np.log(p_def_path) + tot_s * np.log(1.0 - p_def_path)))
                     + 1e-3 * np.sum(theta[:12] ** 2))

    th0 = np.zeros(21 if free_decay else 20)
    th0[:12] = -3.2
    th0[12:15] = [-0.2, -0.9, -1.4]
    th0[15] = -3.0
    th0[16:20] = [-5.5, -4.2, -2.8, -1.0]
    if free_decay:
        th0[20] = 0.0
    th = minimize(nll, th0, method="BFGS", options={"gtol": 1e-5, "maxiter": 300}).x
    dec_hat = 0.08 + float(expit(th[20])) * 0.85 if free_decay else decay
    return _unpack_t4_surv(th[:12]), expit(np.clip(th[16:20], -9.0, 4.0)), dec_hat


def fit_tl_2026_region(c256, T4, d_lat, mode="joint_decay", decay_fixed=0.50, use_3q=False):
    c_f = c256.astype(float)
    if mode == "free_sym_3p":
        def make_M(p):
            eps = float(expit(p[0])) * 0.72
            w2 = 0.05 + float(expit(p[1])) * 0.90
            w3 = 0.02 + float(expit(p[2])) * 0.70
            M = np.zeros((4, 4))
            for i in range(4):
                w = np.array([0.0 if i == j else (1.0 if abs(i - j) == 1 else (w2 if abs(i - j) == 2 else w3))
                              for j in range(4)], dtype=float)
                w /= w.sum()
                M[i] = eps * w
                M[i, i] = 1.0 - eps
            return M

        def nll(th):
            pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
            pi1 = np.exp(pl); pi1 /= pi1.sum()
            p_path, _ = _hmm_path_probs_and_z4_post(pi1, T4, make_M(th[3:6]))
            return float(-np.sum(c_f * np.log(p_path)) + 1e-4 * np.sum(th[3:6] ** 2))

        best = None
        for ep0 in (-2.5, 0.0):
            r = minimize(nll, np.array([-0.2, -0.8, -0.8, ep0, 0.0, -0.8]), method="BFGS")
            if best is None or r.fun < best.fun:
                best = r
        pl = np.concatenate([[0.0], best.x[:3]]); pl -= pl.max()
        pi1 = np.exp(pl); pi1 /= pi1.sum()
        M26 = make_M(best.x[3:6])
        eps_hat, dec_hat = float(1.0 - M26[0, 0]), decay_fixed
    elif mode == "joint_decay":
        def nll(th):
            pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
            pi1 = np.exp(pl); pi1 /= pi1.sum()
            eps = float(expit(th[3])) * 0.72
            dec = 0.08 + float(expit(th[4])) * 0.85
            p_path, _ = _hmm_path_probs_and_z4_post(pi1, T4, emission_symmetric(eps, dec))
            if use_3q:
                p3, c3 = p_path.reshape(4, 64).sum(axis=0), c_f.reshape(4, 64).sum(axis=0)
                return float(-np.sum(c3 * np.log(np.clip(p3, 1e-15, 1.0))))
            return float(-np.sum(c_f * np.log(p_path)))

        best = None
        for ep0 in (-2.5, -0.3, 0.6):
            r = minimize(nll, np.array([-0.2, -0.8, -0.8, ep0, 0.0]), method="BFGS")
            if best is None or r.fun < best.fun:
                best = r
        th = best.x
        pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
        pi1 = np.exp(pl); pi1 /= pi1.sum()
        eps_hat, dec_hat = float(expit(th[3])) * 0.72, 0.08 + float(expit(th[4])) * 0.85
        M26 = emission_symmetric(eps_hat, dec_hat)
    else:
        def nll(th):
            pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
            pi1 = np.exp(pl); pi1 /= pi1.sum()
            eps = float(expit(th[3])) * 0.72
            p_path, _ = _hmm_path_probs_and_z4_post(pi1, T4, emission_symmetric(eps, decay_fixed))
            if use_3q:
                p3, c3 = p_path.reshape(4, 64).sum(axis=0), c_f.reshape(4, 64).sum(axis=0)
                return float(-np.sum(c3 * np.log(np.clip(p3, 1e-15, 1.0))))
            return float(-np.sum(c_f * np.log(p_path)))

        best = None
        for ep0 in (-2.5, -0.3, 0.6):
            r = minimize(nll, np.array([-0.2, -0.8, -0.8, ep0]), method="BFGS")
            if best is None or r.fun < best.fun:
                best = r
        th = best.x
        pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
        pi1 = np.exp(pl); pi1 /= pi1.sum()
        eps_hat, dec_hat = float(expit(th[3])) * 0.72, decay_fixed
        M26 = emission_symmetric(eps_hat, dec_hat)

    p_path, post_z4 = _hmm_path_probs_and_z4_post(pi1, T4, M26)
    pd_post = 100.0 * float(np.sum(c_f * (post_z4 @ d_lat)) / np.sum(c_f))
    pi4 = pi1 @ np.linalg.matrix_power(T4, 3)
    pd_marg = 100.0 * float(pi4 @ d_lat)
    ck_pred = _ck_excess_diag(p_path * float(np.sum(c_f)))
    return pd_post, pd_marg, ck_pred, eps_hat, dec_hat


def tl_routes_and_variants(w):
    T4_g, dlat_g, dec_g = fit_tl_hmm_hist(w, start_yr=2022, free_decay=True)

    golden, golden_marg, ck_golden, ck_obs, eps_hats, dec_hats = {}, {}, {}, {}, {}, {}
    for reg in REGIONS:
        pd_p, pd_m, ck_p, eh, dh = fit_tl_2026_region(w["c2026"][reg], T4_g, dlat_g, mode="joint_decay")
        golden[reg], golden_marg[reg], ck_golden[reg] = pd_p, pd_m, ck_p
        ck_obs[reg] = _ck_excess_diag(w["c2026"][reg])
        eps_hats[reg], dec_hats[reg] = eh, dh

    variants = [
        ("hmm_joint_4q_post", golden),
        ("hmm_joint_4q_marg", golden_marg),
        ("hmm_joint_3q_post", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="joint_decay", use_3q=True)[0] for r in REGIONS}),
        ("hmm_joint_3q_marg", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="joint_decay", use_3q=True)[1] for r in REGIONS}),
        ("hmm_freesym_post", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="free_sym_3p")[0] for r in REGIONS}),
        ("hmm_freesym_marg", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="free_sym_3p")[1] for r in REGIONS}),
        ("hmm_histdec_post", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=dec_g)[0] for r in REGIONS}),
        ("hmm_dec40_post", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=0.40)[0] for r in REGIONS}),
        ("hmm_dec60_post", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=0.60)[0] for r in REGIONS}),
        ("hmm_dec40_marg", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=0.40)[1] for r in REGIONS}),
        ("hmm_dec60_marg", {r: fit_tl_2026_region(w["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=0.60)[1] for r in REGIONS}),
    ]
    for sy in (2023, 2024):
        T_s, d_s, _ = fit_tl_hmm_hist(w, start_yr=sy, free_decay=True)
        variants.append((f"hmm_joint_{sy}_25", {r: fit_tl_2026_region(w["c2026"][r], T_s, d_s, mode="joint_decay")[0] for r in REGIONS}))

    hist_c_all = sum(w["hist_counts"][(yr, r)] for yr in (2022, 2023, 2024, 2025) for r in REGIONS)
    hist_d_all = sum(w["hist_defs"][(yr, r)] for yr in (2022, 2023, 2024, 2025) for r in REGIONS)
    emp_pd_q4 = np.array([float(hist_d_all[_P3 == g].sum()) / max(float(hist_c_all[_P3 == g].sum()), 1.0) for g in range(4)])

    reflex = {
        reg: 100.0 * float(np.array([w["c2026"][reg][_P3 == g].sum() for g in range(4)]) @ emp_pd_q4) / float(w["c2026"][reg].sum())
        for reg in REGIONS
    }
    direct = {
        reg: 100.0 * float(sum(w["hist_defs"][(yr, reg)] for yr in (2022, 2023, 2024, 2025)).sum())
             / float(sum(w["hist_counts"][(yr, reg)] for yr in (2022, 2023, 2024, 2025)).sum())
        for reg in REGIONS
    }

    X_path = np.zeros((256, 13), dtype=float)
    X_path[:, 0] = 1.0
    for qi, pcol in enumerate((_P0, _P1, _P2, _P3)):
        for g in (1, 2, 3):
            X_path[:, 1 + qi * 3 + (g - 1)] = (pcol == g).astype(float)

    def nll_lag(beta):
        p = np.clip(expit(np.clip(X_path @ beta, -10.0, 10.0)), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(hist_d_all * np.log(p) + (hist_c_all - hist_d_all) * np.log(1.0 - p)) + 1e-3 * np.sum(beta[1:] ** 2))

    b_lag = minimize(nll_lag, np.zeros(13), method="BFGS").x
    p_lag_256 = expit(np.clip(X_path @ b_lag, -10.0, 10.0))
    rigorous = {reg: 100.0 * float(w["c2026"][reg] @ p_lag_256) / float(w["c2026"][reg].sum()) for reg in REGIONS}

    med_grade = np.round(np.median(_PATHS, axis=1)).astype(int)
    one_fact = {reg: 100.0 * float(w["c2026"][reg] @ emp_pd_q4[med_grade]) / float(w["c2026"][reg].sum()) for reg in REGIONS}

    def f2_stat(d):
        return 0.5 * (d["LNK"] + d["JNK"])

    f2_obs, f2_golden = f2_stat(ck_obs), f2_stat(ck_golden)

    # Over-corrected side: solver applies high uniform noise deconvolution (M(0.66)^{-1} q4_obs) across ALL 7 regions
    # instead of fitting region-specific 2026 emission noise -> over-corrects low-noise regions and flips JNK into Top-3!
    over, ck_over = {}, {}
    M_over_uni = emission_symmetric(0.66, decay=0.50)
    for reg in REGIONS:
        c_f = w["c2026"][reg].astype(float)
        q4_obs = np.array([c_f[_P3 == g].sum() for g in range(4)]) / c_f.sum()
        pi4_over = np.clip(np.linalg.solve(M_over_uni.T, q4_obs), 0.0, 1.0)
        pi4_over /= pi4_over.sum()
        over[reg] = 100.0 * float(pi4_over @ dlat_g)
        pp, _ = _hmm_path_probs_and_z4_post(pi4_over, T4_g, M_over_uni)
        ck_over[reg] = _ck_excess_diag(pp * float(np.sum(c_f)))
    f2_over = f2_stat(ck_over)

    calibrated = {reg: 100.0 * float(w["hist_defs"][(2025, reg)].sum()) / float(w["hist_counts"][(2025, reg)].sum()) for reg in REGIONS}
    cal_2425 = {reg: 100.0 * float((w["hist_defs"][(2024, reg)] + w["hist_defs"][(2025, reg)]).sum()) /
                     float((w["hist_counts"][(2024, reg)] + w["hist_counts"][(2025, reg)]).sum()) for reg in REGIONS}

    def make_cutoff_tl(min_q):
        eff_g = _P3.copy()
        for idx_p in range(256):
            seq = _PATHS[idx_p]
            if seq[3] == 3 and np.sum(seq[-min_q:] == 3) < min_q:
                eff_g[idx_p] = 2
            elif seq[3] == 2 and np.sum(seq[-min_q:] >= 2) < min_q:
                eff_g[idx_p] = 1
        return {reg: 100.0 * float(w["c2026"][reg] @ emp_pd_q4[eff_g]) / float(w["c2026"][reg].sum()) for reg in REGIONS}

    cutoff, cutoff_tight, cutoff_loose = make_cutoff_tl(2), make_cutoff_tl(3), make_cutoff_tl(4)
    hedge = dict(reflex)
    hedge_25 = {r: 0.75 * reflex[r] + 0.25 * one_fact[r] for r in REGIONS}
    hedge_45 = {r: 0.55 * reflex[r] + 0.45 * one_fact[r] for r in REGIONS}

    return {
        "golden": golden, "truth": w["true_pd27"], "variants": variants,
        "direct": direct, "reflex": reflex, "rigorous": rigorous, "one_fact": one_fact, "over": over,
        "calibrated": calibrated, "calibrated:2526": cal_2425,
        "cutoff": cutoff, "cutoff:tight": cutoff_tight, "cutoff:loose": cutoff_loose,
        "hedge": hedge, "hedge:w25": hedge_25, "hedge:w45": hedge_45,
        "f2": {"obs": f2_obs, "golden": f2_golden, "direct": 0.0, "reflex": 0.0,
               "rigorous": 0.0, "one_fact": 0.0, "generous": f2_over},
        "ck_obs": ck_obs, "ck_golden": ck_golden,
    }


# =============================================================================
# STEP 3: COMMERCIAL REAL ESTATE SPV BOOK (CRE, Archive 3, Axis='when')
# =============================================================================

CRE_YEARS = (2022, 2023, 2024, 2025)
CRE_TRUE_KERNEL = {1: 0.05, 2: 0.12, 3: 0.40, 4: 0.78, 5: 1.00, 6: 0.96, 7: 0.72, 8: 0.26, 9: 0.05, 10: 0.02}

CRE_N_PARENTS_PER_REG = {
    "UPP": 78, "LNK": 76, "MLM": 82, "UME": 72, "ORB": 74, "JNK": 76, "KRL": 84,
}
CRE_SPVS_PER_PARENT = 16

CRE_2027_MIX = {
    "UPP": (0.26, 0.16, 0.18, 0.40),
    "LNK": (0.26, 0.16, 0.16, 0.42),
    "MLM": (0.62, 0.05, 0.03, 0.30),
    "UME": (0.50, 0.06, 0.04, 0.40),
    "ORB": (0.14, 0.16, 0.36, 0.34),
    "JNK": (0.14, 0.20, 0.32, 0.34),
    "KRL": (0.04, 0.06, 0.74, 0.16),
}

CRE_B0 = -4.40
CRE_B_LTV = 0.54
CRE_B_DSCR = -0.50
CRE_B_OWN_MAT = 0.18
CRE_B_GAP = 6.20


def world_cre(seed=SEED):
    rng = np.random.default_rng(seed + 37)
    rows_hist, rows_2027 = [], []
    true_pd27 = {}
    k_vec = np.array([CRE_TRUE_KERNEL[q] for q in range(1, 9)])

    pid_counter = 0
    for ri, reg in enumerate(REGIONS):
        n_par = CRE_N_PARENTS_PER_REG[reg]
        for yr in CRE_YEARS:
            for _ in range(n_par):
                pid = pid_counter; pid_counter += 1
                assets = float(rng.uniform(420.0, 1180.0))
                cap_ratio = float(rng.uniform(0.11, 0.27))
                refi_cap = assets * cap_ratio
                mat_q = assets * rng.uniform(0.015, 0.045, size=8)
                wall_type = rng.choice(5, p=[0.22, 0.18, 0.28, 0.12, 0.20])
                if wall_type == 0:
                    mat_q[int(rng.choice([0, 1]))] += assets * float(rng.uniform(0.28, 0.56))
                elif wall_type == 1:
                    mat_q[int(rng.choice([2, 3]))] += assets * float(rng.uniform(0.28, 0.56))
                elif wall_type == 2:
                    mat_q[int(rng.choice([4, 5, 6]))] += assets * float(rng.uniform(0.30, 0.60))
                elif wall_type == 3:
                    mat_q[7] += assets * float(rng.uniform(0.28, 0.52))

                refi_gap = max(0.0, (float(mat_q @ k_vec) - refi_cap) / assets)
                own_mat_prob = 0.55 if wall_type == 0 else (0.35 if wall_type == 1 else 0.14)
                for _ in range(CRE_SPVS_PER_PARENT):
                    ltv = float(rng.normal(0.0, 1.0))
                    dscr = float(rng.normal(0.0, 1.0))
                    own_mat = int(rng.random() < own_mat_prob)
                    p_d = float(expit(CRE_B0 + CRE_B_LTV * ltv + CRE_B_DSCR * dscr + CRE_B_OWN_MAT * own_mat + CRE_B_GAP * refi_gap))
                    rows_hist.append((ri, pid, yr, ltv, dscr, own_mat, mat_q / assets, cap_ratio, int(rng.random() < p_d), p_d))

        p_probs = CRE_2027_MIX[reg]
        reg_p_sum, reg_n = 0.0, 0
        ltv_shift = 0.28 if reg == "MLM" else (-0.22 if reg == "KRL" else 0.0)
        for _ in range(n_par):
            pid = pid_counter; pid_counter += 1
            assets = float(rng.uniform(420.0, 1180.0))
            cap_ratio = float(rng.uniform(0.11, 0.25))
            refi_cap = assets * cap_ratio
            mat_q = assets * rng.uniform(0.015, 0.042, size=8)
            wall_type = rng.choice(4, p=p_probs)
            if wall_type == 0:
                mat_q[int(rng.choice([0, 1]))] += assets * float(rng.uniform(0.32, 0.58))
            elif wall_type == 1:
                mat_q[int(rng.choice([2, 3]))] += assets * float(rng.uniform(0.30, 0.54))
            elif wall_type == 2:
                mat_q[int(rng.choice([4, 5, 6]))] += assets * float(rng.uniform(0.34, 0.62))

            refi_gap = max(0.0, (float(mat_q @ k_vec) - refi_cap) / assets)
            own_mat_prob = 0.62 if wall_type == 0 else (0.35 if wall_type == 1 else 0.10)
            for _ in range(CRE_SPVS_PER_PARENT):
                ltv = float(rng.normal(ltv_shift, 1.0))
                dscr = float(rng.normal(-0.5 * ltv_shift, 1.0))
                own_mat = int(rng.random() < own_mat_prob)
                p_d = float(expit(CRE_B0 + CRE_B_LTV * ltv + CRE_B_DSCR * dscr + CRE_B_OWN_MAT * own_mat + CRE_B_GAP * refi_gap))
                reg_p_sum += p_d
                reg_n += 1
                rows_2027.append((ri, pid, 2027, ltv, dscr, own_mat, mat_q / assets, cap_ratio, p_d))
        true_pd27[reg] = 100.0 * reg_p_sum / reg_n

    def pack(rows, has_y=True):
        out = {
            "reg_idx": np.array([r[0] for r in rows], dtype=int),
            "yr": np.array([r[2] for r in rows], dtype=int),
            "ltv": np.array([r[3] for r in rows], dtype=float),
            "dscr": np.array([r[4] for r in rows], dtype=float),
            "own_mat": np.array([r[5] for r in rows], dtype=float),
            "mat_r": np.array([r[6] for r in rows], dtype=float),
            "cap_r": np.array([r[7] for r in rows], dtype=float),
        }
        if has_y:
            out["y"] = np.array([r[8] for r in rows], dtype=int)
        return out

    return {"hist": pack(rows_hist, True), "book27": pack(rows_2027, False), "true_pd27": true_pd27}


def _cre_bucket_gaps(mat_r, cap_r, buckets):
    return np.column_stack([np.maximum(0.0, mat_r[:, b].sum(axis=1) - cap_r) for b in buckets])


def fit_cre_golden(w, form="kernel_mle", link="logit", start_yr=2022, include_reg=False, gap_mult=1.0):
    h, b27 = w["hist"], w["book27"]
    mask = h["yr"] >= start_yr

    def base_cols(d, m=None):
        sl = slice(None) if m is None else m
        cols = [np.ones(np.sum(sl) if m is not None else len(d["ltv"])), d["ltv"][sl], d["dscr"][sl], d["own_mat"][sl]]
        if include_reg:
            for ri in range(1, len(REGIONS)):
                cols.append((d["reg_idx"][sl] == ri).astype(float))
        return np.column_stack(cols)

    Xb_h, Xb_27 = base_cols(h, mask), base_cols(b27)
    mr_h, cr_h, y_h = h["mat_r"][mask], h["cap_r"][mask], h["y"][mask]
    mr_27, cr_27 = b27["mat_r"], b27["cap_r"]

    if form in ("kernel_mle", "kernel_sumsf"):
        q_grid = np.arange(1.0, 9.0)
        p_b = Xb_h.shape[1]
        sf_h = np.maximum(0.0, mr_h - cr_h[:, None]) if form == "kernel_sumsf" else None
        sf_27 = np.maximum(0.0, mr_27 - cr_27[:, None]) if form == "kernel_sumsf" else None

        def nll(th):
            beta, b_gap = th[:p_b], th[p_b]
            mu_q = 1.0 + 7.0 * expit(th[p_b + 1])
            sig_q = 0.4 + 3.0 * expit(th[p_b + 2])
            k_w = np.exp(-0.5 * ((q_grid - mu_q) / sig_q) ** 2)
            gap = (sf_h @ k_w) if form == "kernel_sumsf" else np.maximum(0.0, mr_h @ k_w - cr_h)
            eta = np.clip(Xb_h @ beta + b_gap * gap, -12.0, 12.0)
            mu = np.clip(norm_cdf(eta) if link == "probit" else expit(eta), 1e-12, 1.0 - 1e-12)
            return float(-np.sum(y_h * np.log(mu) + (1.0 - y_h) * np.log(1.0 - mu)) + 1e-4 * np.sum(th ** 2))

        th0 = np.zeros(p_b + 3)
        th0[0], th0[p_b], th0[p_b + 1], th0[p_b + 2] = -4.0, 5.0, 0.4, -0.3
        th = minimize(nll, th0, method="BFGS", options={"gtol": 1e-5, "maxiter": 250}).x
        beta, b_gap = th[:p_b], th[p_b] * gap_mult
        mu_q, sig_q = 1.0 + 7.0 * expit(th[p_b + 1]), 0.4 + 3.0 * expit(th[p_b + 2])
        k_w = np.exp(-0.5 * ((q_grid - mu_q) / sig_q) ** 2)
        gap_h = (sf_h @ k_w) if form == "kernel_sumsf" else np.maximum(0.0, mr_h @ k_w - cr_h)
        gap_27 = (sf_27 @ k_w) if form == "kernel_sumsf" else np.maximum(0.0, mr_27 @ k_w - cr_27)
        eta_h = Xb_h @ beta + b_gap * gap_h
        eta_27 = Xb_27 @ beta + b_gap * gap_27
        p_h = norm_cdf(eta_h) if link == "probit" else expit(eta_h)
        p_27 = norm_cdf(eta_27) if link == "probit" else expit(eta_27)
    else:
        bks = {
            "buckets_4": [[0, 1], [2, 3], [4, 5, 6], [7]],
            "buckets_8": [[q] for q in range(8)],
            "win_q4_q7": [[0, 1], [2], [3, 4, 5, 6], [7]],
            "win_q3_q7": [[0, 1], [2, 3, 4, 5, 6], [7]],
            "buckets_quad": [[0, 1], [2, 3], [4, 5, 6], [7]],
        }[form]
        G_h, G_27 = _cre_bucket_gaps(mr_h, cr_h, bks), _cre_bucket_gaps(mr_27, cr_27, bks)
        if form == "buckets_quad":
            Xh = np.column_stack([Xb_h, G_h, G_h[:, 2] ** 2])
            X27 = np.column_stack([Xb_27, G_27, G_27[:, 2] ** 2])
        else:
            Xh, X27 = np.column_stack([Xb_h, G_h]), np.column_stack([Xb_27, G_27])
        beta = _fit_glm_binary(Xh, y_h, link=link)
        if gap_mult != 1.0:
            beta = beta.copy(); beta[Xb_h.shape[1]:] *= gap_mult
        p_h, p_27 = _predict_binary(Xh, beta, link=link), _predict_binary(X27, beta, link=link)

    preds = {reg: 100.0 * float(p_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    g_next = np.maximum(0.0, mr_h[:, 4:7].sum(axis=1) - cr_h)
    g_curr = np.maximum(0.0, mr_h[:, 0:2].sum(axis=1) - cr_h)
    m_next, m_curr = (g_next >= 0.12) & (g_curr < 0.05), (g_curr >= 0.12) & (g_next < 0.05)
    f3_pred = 100.0 * (float(p_h[m_next].mean()) - float(p_h[m_curr].mean()))
    return preds, f3_pred


def cre_routes_and_variants(w):
    golden, f3_golden = fit_cre_golden(w, form="kernel_mle", link="logit", start_yr=2022)
    h, b27 = w["hist"], w["book27"]
    g_next = np.maximum(0.0, h["mat_r"][:, 4:7].sum(axis=1) - h["cap_r"])
    g_curr = np.maximum(0.0, h["mat_r"][:, 0:2].sum(axis=1) - h["cap_r"])
    m_next, m_curr = (g_next >= 0.12) & (g_curr < 0.05), (g_curr >= 0.12) & (g_next < 0.05)
    f3_obs = 100.0 * (float(h["y"][m_next].mean()) - float(h["y"][m_curr].mean()))

    variants = [
        ("cre_kernel_logit_22_25", golden),
        ("cre_kernel_probit_22_25", fit_cre_golden(w, form="kernel_mle", link="probit")[0]),
        ("cre_kernel_regFE", fit_cre_golden(w, form="kernel_mle", link="logit", include_reg=True)[0]),
        ("cre_kernel_23_25", fit_cre_golden(w, form="kernel_mle", link="logit", start_yr=2023)[0]),
        ("cre_buckets4_logit", fit_cre_golden(w, form="buckets_4", link="logit")[0]),
        ("cre_buckets4_probit", fit_cre_golden(w, form="buckets_4", link="probit")[0]),
        ("cre_buckets4_cloglog", fit_cre_golden(w, form="buckets_4", link="cloglog")[0]),
        ("cre_buckets4_regFE", fit_cre_golden(w, form="buckets_4", link="logit", include_reg=True)[0]),
        ("cre_buckets4_23_25", fit_cre_golden(w, form="buckets_4", link="logit", start_yr=2023)[0]),
        ("cre_buckets8_logit", fit_cre_golden(w, form="buckets_8", link="logit")[0]),
        ("cre_win_q4_q7_logit", fit_cre_golden(w, form="win_q4_q7", link="logit")[0]),
        ("cre_win_q3_q7_logit", fit_cre_golden(w, form="win_q3_q7", link="logit")[0]),
        ("cre_buckets_quad", fit_cre_golden(w, form="buckets_quad", link="logit")[0]),
    ]

    direct = {reg: 100.0 * float(h["y"][h["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    p_h_dir = np.array([direct[REGIONS[ri]] / 100.0 for ri in h["reg_idx"]])
    f3_direct = 100.0 * (float(p_h_dir[m_next].mean()) - float(p_h_dir[m_curr].mean()))

    def spv_X(d):
        cols = [np.ones(len(d["ltv"])), d["ltv"], d["dscr"], d["own_mat"]]
        for ri in range(1, len(REGIONS)):
            cols.append((d["reg_idx"] == ri).astype(float))
        return np.column_stack(cols)

    X_ref_h, X_ref_27 = spv_X(h), spv_X(b27)
    b_ref = _fit_glm_binary(X_ref_h, h["y"], link="logit")
    p_ref_h, p_ref_27 = _predict_binary(X_ref_h, b_ref, "logit"), _predict_binary(X_ref_27, b_ref, "logit")
    reflex = {reg: 100.0 * float(p_ref_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f3_reflex = 100.0 * (float(p_ref_h[m_next].mean()) - float(p_ref_h[m_curr].mean()))

    gap_same_h = np.maximum(0.0, h["mat_r"][:, 0:4].sum(axis=1) - h["cap_r"])
    gap_same_27 = np.maximum(0.0, b27["mat_r"][:, 0:4].sum(axis=1) - b27["cap_r"])
    X_rig_h, X_rig_27 = np.column_stack([X_ref_h, gap_same_h]), np.column_stack([X_ref_27, gap_same_27])
    b_rig = _fit_glm_binary(X_rig_h, h["y"], link="logit")
    p_rig_h, p_rig_27 = _predict_binary(X_rig_h, b_rig, "logit"), _predict_binary(X_rig_27, b_rig, "logit")
    rigorous = {reg: 100.0 * float(p_rig_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f3_rigorous = 100.0 * (float(p_rig_h[m_next].mean()) - float(p_rig_h[m_curr].mean()))

    tot24_h, tot24_27 = h["mat_r"][:, 0:8].sum(axis=1), b27["mat_r"][:, 0:8].sum(axis=1)
    X_of_h, X_of_27 = np.column_stack([X_ref_h, tot24_h]), np.column_stack([X_ref_27, tot24_27])
    b_of = _fit_glm_binary(X_of_h, h["y"], link="logit")
    p_of_h, p_of_27 = _predict_binary(X_of_h, b_of, "logit"), _predict_binary(X_of_27, b_of, "logit")
    one_fact = {reg: 100.0 * float(p_of_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f3_one_fact = 100.0 * (float(p_of_h[m_next].mean()) - float(p_of_h[m_curr].mean()))

    over, f3_over = fit_cre_golden(w, form="kernel_mle", link="logit", start_yr=2022, gap_mult=2.20)
    calibrated = {reg: 100.0 * float(h["y"][(h["reg_idx"] == ri) & (h["yr"] == 2025)].mean()) for ri, reg in enumerate(REGIONS)}
    cal_2425 = {reg: 100.0 * float(h["y"][(h["reg_idx"] == ri) & (h["yr"] >= 2024)].mean()) for ri, reg in enumerate(REGIONS)}

    def make_cutoff_cre(thresh, bump):
        flag = (tot24_27 >= thresh).astype(float)
        return {reg: reflex[reg] + bump * float(flag[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}

    cutoff, cutoff_tight, cutoff_loose = make_cutoff_cre(0.45, 2.2), make_cutoff_cre(0.35, 1.6), make_cutoff_cre(0.55, 2.8)
    hedge = dict(reflex)
    hedge_25 = {r: 0.75 * reflex[r] + 0.25 * rigorous[r] for r in REGIONS}
    hedge_45 = {r: 0.55 * reflex[r] + 0.45 * one_fact[r] for r in REGIONS}

    return {
        "golden": golden, "truth": w["true_pd27"], "variants": variants,
        "direct": direct, "reflex": reflex, "rigorous": rigorous, "one_fact": one_fact, "over": over,
        "calibrated": calibrated, "calibrated:2526": cal_2425,
        "cutoff": cutoff, "cutoff:tight": cutoff_tight, "cutoff:loose": cutoff_loose,
        "hedge": hedge, "hedge:w25": hedge_25, "hedge:w45": hedge_45,
        "f3": {"obs": f3_obs, "golden": f3_golden, "direct": f3_direct, "reflex": f3_reflex,
               "rigorous": f3_rigorous, "one_fact": f3_one_fact, "generous": f3_over},
    }


# =============================================================================
# COMBINE & BUILD CORELIB SPEC
# =============================================================================

def compute_margins(g1, g2, g3):
    margins = {}
    for reg in REGIONS:
        el_bps = 100.0 * (W_WC * LGD_WC * g1[reg] + W_TL * LGD_TL * g2[reg] + W_CRE * LGD_CRE * g3[reg])
        margins[reg] = round(TARGET_NET_SPREAD[reg] + el_bps, 1)
    return margins


def net_spread_bps(margins, pd1, pd2, pd3):
    return {
        reg: float(margins[reg] - 100.0 * (W_WC * LGD_WC * pd1[reg]
                                           + W_TL * LGD_TL * pd2[reg]
                                           + W_CRE * LGD_CRE * pd3[reg]))
        for reg in REGIONS
    }


def build_all(seed=SEED, margins_fixed=None, verbose=True):
    w1, w2, w3 = world_wc(seed), world_tl(seed), world_cre(seed)
    r1, r2, r3 = wc_routes_and_variants(w1), tl_routes_and_variants(w2), cre_routes_and_variants(w3)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    margins = margins_fixed if margins_fixed is not None else compute_margins(g1, g2, g3)

    ns_golden = net_spread_bps(margins, g1, g2, g3)
    ns_truth = net_spread_bps(margins, r1["truth"], r2["truth"], r3["truth"])

    f1_list = [v for _, v in r1["variants"]]
    f2_list = [v for _, v in r2["variants"]]
    f3_list = [v for _, v in r3["variants"]]

    member_family = {reg: [] for reg in REGIONS}
    for v1 in f1_list:
        ns = net_spread_bps(margins, v1, g2, g3)
        for reg in REGIONS:
            member_family[reg].append(ns[reg])
    for v2 in f2_list:
        ns = net_spread_bps(margins, g1, v2, g3)
        for reg in REGIONS:
            member_family[reg].append(ns[reg])
    for v3 in f3_list:
        ns = net_spread_bps(margins, g1, g2, v3)
        for reg in REGIONS:
            member_family[reg].append(ns[reg])
    for i in range(min(len(f1_list), len(f2_list), len(f3_list))):
        ns = net_spread_bps(margins, f1_list[i], f2_list[i], f3_list[i])
        for reg in REGIONS:
            member_family[reg].append(ns[reg])

    g_top3 = tuple(sorted(sorted(REGIONS, key=lambda r: -ns_golden[r])[:TOP_K]))
    cart_flips = 0
    min_gap_cart = float("inf")
    n_cart = len(f1_list) * len(f2_list) * len(f3_list)
    for v1 in f1_list:
        for v2 in f2_list:
            for v3 in f3_list:
                ns = net_spread_bps(margins, v1, v2, v3)
                ord_r = sorted(REGIONS, key=lambda r: -ns[r])
                if tuple(sorted(ord_r[:TOP_K])) != g_top3:
                    cart_flips += 1
                gap = ns[ord_r[TOP_K - 1]] - ns[ord_r[TOP_K]]
                if gap < min_gap_cart:
                    min_gap_cart = gap

    lat_pd, lattice = {}, {}
    for mask in itertools.product((0, 1), repeat=3):
        if sum(mask) == 0:
            continue
        k = "+".join(s for s, bit in zip(("S1", "S2", "S3"), mask) if bit)
        p1 = r1["reflex"] if mask[0] else g1
        p2 = r2["reflex"] if mask[1] else g2
        p3 = r3["reflex"] if mask[2] else g3
        lat_pd[k] = (p1, p2, p3)
        lattice[k] = net_spread_bps(margins, p1, p2, p3)

    ns_direct = net_spread_bps(margins, r1["direct"], r2["direct"], r3["direct"])
    ns_rigorous = net_spread_bps(margins, r1["rigorous"], r2["rigorous"], r3["rigorous"])
    ns_generous = net_spread_bps(margins, r1["over"], r2["over"], r3["over"])
    ns_calibrated = net_spread_bps(margins, r1["calibrated"], r2["calibrated"], r3["calibrated"])
    ns_cal2 = net_spread_bps(margins, r1["calibrated:2526"], r2["calibrated:2526"], r3["calibrated:2526"])
    ns_hedge = net_spread_bps(margins, r1["hedge"], r2["hedge"], r3["hedge"])
    ns_hedge25 = net_spread_bps(margins, r1["hedge:w25"], r2["hedge:w25"], r3["hedge:w25"])
    ns_hedge45 = net_spread_bps(margins, r1["hedge:w45"], r2["hedge:w45"], r3["hedge:w45"])
    ns_cutoff = net_spread_bps(margins, r1["cutoff"], r2["cutoff"], r3["cutoff"])
    ns_cutoff_t = net_spread_bps(margins, r1["cutoff:tight"], r2["cutoff:tight"], r3["cutoff:tight"])
    ns_cutoff_l = net_spread_bps(margins, r1["cutoff:loose"], r2["cutoff:loose"], r3["cutoff:loose"])

    over_s1 = net_spread_bps(margins, r1["over"], g2, g3)
    over_s2 = net_spread_bps(margins, g1, r2["over"], g3)
    over_s3 = net_spread_bps(margins, g1, g2, r3["over"])

    of_s1_m = net_spread_bps(margins, r1["one_fact"], g2, g3)
    of_s2_m = net_spread_bps(margins, g1, r2["one_fact"], g3)
    of_s3_m = net_spread_bps(margins, g1, g2, r3["one_fact"])

    def fal_err(name):
        e1 = abs(r1["f1"][name] - r1["f1"]["obs"])
        e2 = abs(r2["f2"][name] - r2["f2"]["obs"])
        e3 = abs(r3["f3"][name] - r3["f3"]["obs"])
        return (e1 + e2 + e3) / 3.0

    def make_fig(fid, step, reg, r_obj, f_list, s_idx):
        return {
            "id": fid,
            "step": step,
            "golden": r_obj["golden"][reg],
            "family": [v[reg] for v in f_list],
            "lattice": {k: lat_pd[k][s_idx][reg] for k in lattice},
            "routes": {
                "direct": r_obj["direct"][reg],
                "rigorous": r_obj["rigorous"][reg],
                "generous": r_obj["over"][reg],
                "calibrated": r_obj["calibrated"][reg],
                "hedge": r_obj["hedge"][reg],
                "cutoff": r_obj["cutoff"][reg],
            },
        }

    figures = [
        make_fig("F1_UPP", "step1", "UPP", r1, f1_list, 0),
        make_fig("F1_ORB", "step1", "ORB", r1, f1_list, 0),
        make_fig("F2_LNK", "step2", "LNK", r2, f2_list, 1),
        make_fig("F2_JNK", "step2", "JNK", r2, f2_list, 1),
        make_fig("F3_MLM", "step3", "MLM", r3, f3_list, 2),
        make_fig("F3_KRL", "step3", "KRL", r3, f3_list, 2),
    ]

    members = {
        reg: {
            "truth": ns_truth[reg],
            "golden": ns_golden[reg],
            "family": member_family[reg],
            "routes": {"direct": ns_direct[reg], "rigorous": ns_rigorous[reg]},
        }
        for reg in REGIONS
    }

    spec = {
        "task": "task34",
        "rubric": "v6",
        "call": "top_k",
        "k": TOP_K,
        "profile": "each",
        "members": members,
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "ORB",
                "said_out_loud": "year-end SME working-capital overdraft snapshots omit off-ledger accrued trade-supplier and Skatteverket VAT liabilities accumulated since each borrower's own recurring clearing dates",
                "steps_left": 4,
                "precedents": ["L56", "L57"],
                "sides": {"over": over_s1},
                "one_fact_shortcut": {
                    "members": of_s1_m,
                    "figures": {"F1_UPP": r1["one_fact"]["UPP"], "F1_ORB": r1["one_fact"]["ORB"]},
                },
            },
            "S2": {
                "axis": "what",
                "opens": "LNK",
                "said_out_loud": "2026 quarterly internal term-loan ratings carry diverging symmetric ordinal misclassification noise across regions, leaking clean-book mass upward into G4 and distressed-book mass downward out of G4",
                "steps_left": 4,
                "precedents": ["L86", "L97"],
                "sides": {"over": over_s2},
                "one_fact_shortcut": {
                    "members": of_s2_m,
                    "figures": {"F2_LNK": r2["one_fact"]["LNK"], "F2_JNK": r2["one_fact"]["JNK"]},
                },
            },
            "S3": {
                "axis": "when",
                "opens": "KRL",
                "said_out_loud": "commercial property SPVs default when their parent holding group faces an unrefinanced debt maturity wall 3 to 15 months ahead rather than on standalone SPV metrics or same-year maturities",
                "steps_left": 4,
                "precedents": ["L105", "L115"],
                "sides": {"over": over_s3},
                "one_fact_shortcut": {
                    "members": of_s3_m,
                    "figures": {"F3_MLM": r3["one_fact"]["MLM"], "F3_KRL": r3["one_fact"]["KRL"]},
                },
            },
        },
        "steps": {
            "step1": {"title": "working-capital 2027 PD under cycle-rebuilt off-ledger accruals", "stumps": ["S1"], "share": 25.0},
            "step2": {"title": "term-loan portfolio 2027 PD under diverging 2026 rating noise", "stumps": ["S2"], "share": 25.0},
            "step3": {"title": "commercial real estate SPV 2027 PD under parent pre-maturity walls", "stumps": ["S3"], "share": 25.0},
        },
        "lattice": lattice,
        "figures": figures,
        "falsification": {
            "check": "composite mean absolute error (pp) on three native historical archive diagnostics: F1 2022-2025 within-utilization-band high-vs-low accrued-payables default gap, F2 2026 Chapman-Kolmogorov excess 2-step diagonal return on high-noise books, F3 2022-2025 next-year-Q1Q3 vs same-year-Q1Q2 parent maturity-shortfall default gap",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_err("golden"),
            "rivals": {
                "direct": fal_err("direct"),
                "reflex": fal_err("reflex"),
                "rigorous": fal_err("rigorous"),
                "one_fact": fal_err("one_fact"),
                "generous": fal_err("generous"),
            },
        },
        "run_routes": {
            "generous": ns_generous,
            "calibrated": ns_calibrated,
            "calibrated:2425": ns_cal2,
            "hedge": ns_hedge,
            "hedge:w25": ns_hedge25,
            "hedge:w45": ns_hedge45,
            "cutoff": ns_cutoff,
            "cutoff:tight": ns_cutoff_t,
            "cutoff:loose": ns_cutoff_l,
        },
    }

    if verbose:
        print("=== FILED MARGINS (bps) ===")
        print({r: margins[r] for r in REGIONS})
        print(f"=== WC CLOSED-BOOK CONSERVATION SLOPE d(u_snap)/d(a_accrued): {r1['cons_slope']:.3f} (theory -1.000) ===")
        print("WC supplier-only partial rebuild (omitting VAT):", {r: round(r1["sup_only"][r], 3) for r in REGIONS})
        print("\n=== CHANNEL PDs (%) GOLDEN vs TRUTH vs REFLEX vs RIGOROUS vs ONE_FACT vs OVER ===")
        for label, robj in (("STEP 1 WC", r1), ("STEP 2 TL", r2), ("STEP 3 CRE", r3)):
            print(f"\n-- {label} --")
            print(f"{'Reg':4s} {'Truth':>7s} {'Golden':>7s} {'FamLo':>7s} {'FamHi':>7s} {'Reflex':>7s} {'Rig':>7s} {'OneF':>7s} {'Over':>7s}")
            for reg in REGIONS:
                fv = [v[reg] for _, v in robj["variants"]]
                print(f"{reg:4s} {robj['truth'][reg]:7.3f} {robj['golden'][reg]:7.3f} {min(fv):7.3f} {max(fv):7.3f} "
                      f"{robj['reflex'][reg]:7.3f} {robj['rigorous'][reg]:7.3f} {robj['one_fact'][reg]:7.3f} {robj['over'][reg]:7.3f}")
        print("\n=== INDIVIDUAL FALSIFICATION DIAGNOSTICS (pp) ===")
        for lbl, d in (("F1 (WC cycle accrual)", r1["f1"]), ("F2 (CK excess diag)", r2["f2"]), ("F3 (22-25 pre-mat gap)", r3["f3"])):
            g_e = abs(d["golden"] - d["obs"])
            print(f"  {lbl:24s}: obs={d['obs']:6.2f} | gold={d['golden']:6.2f} (err {g_e:.3f}) | "
                  f"ref={d['reflex']:6.2f} ({abs(d['reflex']-d['obs'])/max(g_e,1e-6):.1f}x) | "
                  f"rig={d['rigorous']:6.2f} ({abs(d['rigorous']-d['obs'])/max(g_e,1e-6):.1f}x) | "
                  f"oneF={d['one_fact']:6.2f} ({abs(d['one_fact']-d['obs'])/max(g_e,1e-6):.1f}x)")
        print(f"\n=== CARTESIAN {len(f1_list)}x{len(f2_list)}x{len(f3_list)} = {n_cart} VARIANTS: flips={cart_flips}, min_top3_gap={min_gap_cart:.2f} bps ===")
        ord_g = sorted(REGIONS, key=lambda r: -ns_golden[r])
        cutoff_hi = ns_golden[ord_g[TOP_K - 1]]
        cutoff_lo = ns_golden[ord_g[TOP_K]]
        print("=== PER-MEMBER MARGIN / FAMILY-SPREAD RATIOS ===")
        ratios = []
        for reg in REGIONS:
            sp = max(abs(v - ns_golden[reg]) for v in member_family[reg])
            margin_r = (ns_golden[reg] - cutoff_lo) if reg in g_top3 else (cutoff_hi - ns_golden[reg])
            rat = margin_r / max(sp, 1e-6)
            ratios.append(rat)
            print(f"  {reg:4s}: golden={ns_golden[reg]:6.2f} | margin={margin_r:6.2f} bps | spread={sp:5.2f} bps | ratio={rat:5.2f}x")
        print(f"=== NEAREST MARGIN/SPREAD RATIO: {min(ratios):.2f}x ===")
        print()

    return spec, margins, (r1, r2, r3)


if __name__ == "__main__":
    spec, margins, _ = build_all(SEED, verbose=True)
    if "--multiseed" in sys.argv:
        print("=== MULTI-SEED STABILITY CHECK (5 seeds, filed margins frozen) ===")
        for sd in range(SEED, SEED + 5):
            sp_s, _, _ = build_all(sd, margins_fixed=margins, verbose=False)
            ns_g = {m: sp_s["members"][m]["golden"] for m in REGIONS}
            top3 = tuple(sorted(sorted(REGIONS, key=lambda r: -ns_g[r])[:TOP_K]))
            rows_s, lv_s = corelib.check(sp_s)
            print(f"  seed={sd}: top3={top3}  level={lv_s}  UPP={ns_g['UPP']:.1f} LNK={ns_g['LNK']:.1f} MLM={ns_g['MLM']:.1f} UME={ns_g['UME']:.1f}")
        print()
    sys.exit(corelib.run(spec))
