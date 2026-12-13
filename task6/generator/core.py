#!/usr/bin/env python3
"""
Task 6 (Architecture 17) — Core Stump Proof on corelib.py (v6, Level 5).

World: Krakowskie Zaklady Optyki Precyzyjnej S.A. (KZOP, Krakow, Poland, PLN).
Decision (rank_n_name_one / top_k k=1, profile='each'):
  Select the SINGLE precision optical-glass production line (1 of 6) carrying
  the highest projected 2026 expected non-conformance burden B_g (PLN k per 1,000
  finished optical blanks) to receive KZOP's sole 2026 metrology overhaul slot:
    B_g = 0.48 * M1_g + 0.55 * M2_g + 0.50 * M3_g + 0.48 * M4_g

Four independent all-hard, never-built-before mathematical-statistics steps
(17.5 pts each = 70.0 + 15.0 Rec + 10.0 IF; any 2 lost = 45 <= 45):
  R1 (S1, asymmetric_response): Shared-kiln-chamber zero-mean-shift asymmetric
     quench variance explosion (beta_up > 0, beta_dn = 0; sigma^2 = sig0^2 + phi*u_dn^2),
     balanced so Corr(I(Y>18), Delta T) ~ 0. Opens Krakow Crown.
  R2 (S2, response_at_crossing_point): Ductile-to-brittle slurry crossing
     (v > v_crit from slurry certificates) with ADDITIVE brittle crack convolution
     (Y = Y_duc + I(v>v_c)*Delta_brit) vs multiplicative log(Y) regression (L142)
     and non-interacted binary logit. Opens Tarnow Flint.
  R3 (S3, record_algorithm_inversion): CompMax-24h + deadband exception-reported
     wavefront historian censored-Markov AR(1) inversion for 3-hour sustained
     wavefront exceedance P(X_t>43, X_{t+1}>43, X_{t+2}>43) vs ffill/ZOH,
     linear interpolation, heartbeat-only, raw events, and uncensored OU MLE.
     Opens Gdansk Fluorite.
  R4 (S4, propagation_source_vs_victim): Shared slurry-loop common-mode-stripped
     per-line z-score onset attribution vs self-confirming sensitive-alarm victim log
     (L137), falsified via scheduled-maintenance shutdown clearance. Opens Poznan Barium.
Golden #1 overhaul line: Wroclaw Silica (Wroclaw Fused Silica).
"""

import math
import os
import sys
import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib

SEED = 61701

LINES = ["Krakow Crown", "Tarnow Flint", "Wroclaw Silica", "Gdansk Fluorite", "Poznan Barium", "Lublin Zinc"]
LINE_META = {
    "Krakow Crown": {"site": "Krakow-Czyzyny", "glass": "BK7P Borosilicate Crown", "chamber": "Kiln A"},
    "Tarnow Flint": {"site": "Tarnow", "glass": "LF4P Lanthanum Flint", "chamber": "Kiln B"},
    "Wroclaw Silica": {"site": "Wroclaw", "glass": "FS9P Fused Silica", "chamber": "Kiln A"},
    "Gdansk Fluorite": {"site": "Gdansk", "glass": "FC2P Fluorite Crown", "chamber": "Kiln B"},
    "Poznan Barium": {"site": "Poznan", "glass": "BF6P Heavy Barium Flint", "chamber": "Kiln C"},
    "Lublin Zinc": {"site": "Lublin", "glass": "ZC5P Zinc Crown", "chamber": "Kiln C"},
}
CHAMBERS = {
    "Kiln A": ("Krakow Crown", "Wroclaw Silica"),
    "Kiln B": ("Tarnow Flint", "Gdansk Fluorite"),
    "Kiln C": ("Poznan Barium", "Lublin Zinc"),
}

# Unit non-conformance rework/scrap costs (PLN k per 1,000 finished blanks)
W1, W2, W3, W4 = 0.48, 0.55, 0.50, 0.48

# Contractual physical specification ceilings (pinned in Charter PDF)
C1_BIREF = 18.0   # nm/cm annealing birefringence ceiling
C2_CRACK = 12.0   # um grinding sub-surface crack depth ceiling
C3_WAVE  = 43.0   # nm sustained 3-hour laser wavefront-RMS ceiling


def norm_sf(z):
    return 0.5 * special.erfc(np.asarray(z, dtype=float) / math.sqrt(2.0))


# =============================================================================
# STEP 1 (S1): SHARED-KILN-CHAMBER ASYMMETRIC QUENCH VARIANCE EXPLOSION
# =============================================================================
# Keep mu < 18.0 on ALL lines so expanding variance ALWAYS increases P(Y > 18.0)!
# Krakow Crown: 2023-25 has ~48% deep quenches -> pooled SD ~ 3.55; 2026 has warm-ups only (u_dn=0 -> sig0=1.45)!
#   True Krakow Crown 2026 M1 ~ 55; Homoskedastic & sym-|dT| & lin_dt_logit predict ~220-250 (+170 -> +82 PLN k -> FLIPS #1 TO Krakow Crown!)
# Wroclaw Silica: 2023-25 has ~18% deep quenches -> pooled SD ~ 2.40; 2026 has 100% quenches (u_dn~58 -> sig=5.5)!
#   True Wroclaw Silica 2026 M1 ~ 210; Homoskedastic & within-line drop Wroclaw Silica to ~35 (-175 -> -84 PLN k!)
S1_PARAMS = {
    "Krakow Crown": {"mu0": 12.15, "beta_up": 0.032, "sig0": 1.45, "phi_dn": 0.0085},
    "Tarnow Flint": {"mu0": 12.90, "beta_up": 0.030, "sig0": 1.65, "phi_dn": 0.0055},
    "Wroclaw Silica": {"mu0": 13.70, "beta_up": 0.030, "sig0": 1.45, "phi_dn": 0.0088},
    "Gdansk Fluorite": {"mu0": 15.65, "beta_up": 0.030, "sig0": 1.65, "phi_dn": 0.0055},
    "Poznan Barium": {"mu0": 13.10, "beta_up": 0.030, "sig0": 1.65, "phi_dn": 0.0055},
    "Lublin Zinc": {"mu0": 12.30, "beta_up": 0.028, "sig0": 1.55, "phi_dn": 0.0048},
}
S1_ALPHA_T = 0.028
S1_ALPHA_D = -0.10


def sim_step1(rng):
    """Simulate 3 shared kiln chambers across 2023-2025 (312 runs/chamber) + 2026 (104 runs/chamber)."""
    hist_runs = []
    sched_2026 = []
    blanks_per_run = 30

    for ch, (la, lb) in CHAMBERS.items():
        seq = []
        for yr_idx in range(3):
            order_yr = []
            if ch == "Kiln A":
                # 13 cycles of 8 runs = 104 runs (52 Krakow Crown + 52 Wroclaw Silica exact)
                # Krakow Crown alternates 594C <-> 536C (~25 quenches/yr, ~27 warmups/yr)
                # Wroclaw Silica runs in 4-run blocks at 534C (~8 quenches/yr following KRA 594C, ~44 steady/mild!)
                for b in range(13):
                    if b % 2 == 0:
                        order_yr += [
                            (la, 594.0), (la, 536.0), (la, 536.0), (la, 594.0),
                            (lb, 534.0), (lb, 534.0), (lb, 534.0), (lb, 534.0),
                        ]
                    else:
                        order_yr += [
                            (la, 594.0), (la, 536.0), (la, 594.0), (la, 536.0),
                            (lb, 534.0), (lb, 534.0), (lb, 534.0), (lb, 534.0),
                        ]
            else:
                # Kiln B (Tarnow Flint, Gdansk Fluorite) and Kiln C (Poznan Barium, Lublin Zinc): balanced moderate step-ups/step-downs
                for b in range(13):
                    if b % 2 == 0:
                        order_yr += [
                            (la, 576.0), (la, 538.0), (lb, 576.0), (lb, 538.0),
                            (la, 562.0), (la, 540.0), (lb, 562.0), (lb, 540.0),
                        ]
                    else:
                        order_yr += [
                            (lb, 576.0), (lb, 538.0), (la, 576.0), (la, 538.0),
                            (lb, 562.0), (lb, 540.0), (la, 562.0), (la, 540.0),
                        ]
            for idx_in_yr, (ln, t_base) in enumerate(order_yr):
                t_val = round(float(t_base + rng.normal(0.0, 2.0)), 2)
                d_val = round(float(12.0 + rng.uniform(-3.0, 3.0)), 2)
                seq.append((yr_idx, idx_in_yr, ln, t_val, d_val))

        prev_t = 540.0
        for run_seq, (yr_idx, idx_in_yr, ln, t_val, d_val) in enumerate(seq):
            dt = t_val - prev_t
            u_up = max(dt, 0.0)
            u_dn = max(-dt, 0.0)
            p = S1_PARAMS[ln]
            mu = p["mu0"] + S1_ALPHA_T * (t_val - 540.0) + S1_ALPHA_D * (d_val - 12.0) + p["beta_up"] * u_up
            sig = math.sqrt(p["sig0"] ** 2 + p["phi_dn"] * (u_dn ** 2))
            y = rng.normal(mu, sig, size=blanks_per_run)
            hist_runs.append({
                "chamber": ch, "run_seq": run_seq, "year": 2023 + yr_idx,
                "line": ln, "T": t_val, "D": d_val, "prev_T": prev_t,
                "dt": dt, "u_up": u_up, "u_dn": u_dn,
                "true_mu": mu, "true_sig": sig, "y": y,
            })
            prev_t = t_val

        # 2026 ratified chamber schedule (104 runs: 52 each line)
        # Balanced deterministic campaign dwell schedule (mean=12.0h, SD~0.89h, zero rng impact)
        dwell_cycle = (10.6, 11.4, 12.0, 12.6, 13.4, 12.8, 11.2, 12.0)
        ch_off = 0 if ch == "Kiln A" else (2 if ch == "Kiln B" else 5)
        prev_t26 = prev_t
        for r26 in range(104):
            d_val = dwell_cycle[(r26 // 2 + ch_off + (r26 % 2)) % len(dwell_cycle)]
            if ch == "Kiln A":
                if r26 % 2 == 0:
                    ln = la  # Krakow Crown: warm-ups (+58C, u_dn=0 -> sig=1.45, mu~15.5 -> M1~44!)
                    t_val = 592.0
                else:
                    ln = lb  # Wroclaw Silica: quenches (-58C, u_dn=58 -> sig=5.63, mu~13.5 -> M1~215!)
                    t_val = 534.0
            else:
                if r26 % 2 == 0:
                    ln = la
                    t_val = 568.0 if (r26 % 4 == 0) else 540.0
                else:
                    ln = lb
                    t_val = 568.0 if (r26 % 4 == 1) else 540.0
            dt = t_val - prev_t26
            u_up = max(dt, 0.0)
            u_dn = max(-dt, 0.0)
            p = S1_PARAMS[ln]
            mu = p["mu0"] + S1_ALPHA_T * (t_val - 540.0) + S1_ALPHA_D * (d_val - 12.0) + p["beta_up"] * u_up
            sig = math.sqrt(p["sig0"] ** 2 + p["phi_dn"] * (u_dn ** 2))
            p_exc = float(norm_sf((C1_BIREF - mu) / sig))
            sched_2026.append({
                "chamber": ch, "run_seq": r26, "line": ln,
                "T": t_val, "D": d_val, "prev_T": prev_t26,
                "dt": dt, "u_up": u_up, "u_dn": u_dn,
                "true_p": p_exc,
            })
            prev_t26 = t_val

    return hist_runs, sched_2026


def fit_step1_all(hist_runs, sched_2026):
    """Fit golden asymmetric location-scale MLE, 12 honest variants, shortcuts, and F1 2025 check."""
    def pack_runs(runs, line):
        sub = [r for r in runs if r["line"] == line]
        n_b = len(sub[0]["y"])
        T = np.repeat([r["T"] - 540.0 for r in sub], n_b)
        D = np.repeat([r["D"] - 12.0 for r in sub], n_b)
        up = np.repeat([r["u_up"] for r in sub], n_b)
        dn = np.repeat([r["u_dn"] for r in sub], n_b)
        dt = np.repeat([r["dt"] for r in sub], n_b)
        y = np.concatenate([r["y"] for r in sub])
        prev_tl = 540.0
        dt_line_list = []
        for r in sub:
            dt_line_list.append(r["T"] - prev_tl)
            prev_tl = r["T"]
        dt_line = np.repeat(dt_line_list, n_b)
        return T, D, up, dn, dt, dt_line, y, sub

    def fit_asym_mle(runs, line, use_student_t=False, df_t=18.0, allow_beta_dn=False,
                     var_mode="quad", huber_mean=False, pooled_alpha=None, quad_up_var=False):
        T, D, up, dn, dt, _, y, _ = pack_runs(runs, line)
        if pooled_alpha is None:
            X = np.column_stack([np.ones_like(T), T, D, up] + ([dn] if allow_beta_dn else []))
        else:
            y = y - pooled_alpha[0] * T - pooled_alpha[1] * D
            X = np.column_stack([np.ones_like(T), up] + ([dn] if allow_beta_dn else []))
        if huber_mean:
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            for _ in range(10):
                e = y - X @ b
                s = 1.4826 * np.median(np.abs(e)) + 1e-6
                w = np.where(np.abs(e) <= 1.345 * s, 1.0, 1.345 * s / (np.abs(e) + 1e-12))
                b = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
            e0 = y - X @ b
        else:
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            e0 = y - X @ b

        if var_mode == "wls_quad":
            Z = np.column_stack([np.ones_like(dn), dn * dn] + ([up * up] if quad_up_var else []))
            g = np.maximum(np.linalg.lstsq(Z, e0 * e0, rcond=None)[0], 1e-6)
            v = np.maximum(Z @ g, 0.25)
            w = 1.0 / v
            b = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
            e1 = y - X @ b
            g = np.maximum(np.linalg.lstsq(Z * np.sqrt(w)[:, None], (e1 * e1) * np.sqrt(w), rcond=None)[0], 1e-6)
            return b, g, pooled_alpha, "quad", allow_beta_dn, quad_up_var

        if var_mode == "gamma_glm":
            def nll_v(th):
                v = math.exp(th[0]) + math.exp(th[1]) * (dn * dn)
                return 0.5 * float(np.sum(np.log(v) + (e0 * e0) / v))
            res = optimize.minimize(nll_v, [math.log(2.5), math.log(0.005)], method="L-BFGS-B",
                                    bounds=[(-2.0, 5.0), (-12.0, 1.0)])
            g = np.array([math.exp(res.x[0]), math.exp(res.x[1])])
            w = 1.0 / (g[0] + g[1] * dn * dn)
            b = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
            e1 = y - X @ b
            res2 = optimize.minimize(
                lambda th: 0.5 * float(np.sum(np.log(math.exp(th[0]) + math.exp(th[1]) * dn * dn) +
                                              (e1 * e1) / (math.exp(th[0]) + math.exp(th[1]) * dn * dn))),
                res.x, method="L-BFGS-B", bounds=[(-2.0, 5.0), (-12.0, 1.0)]
            )
            return b, np.array([math.exp(res2.x[0]), math.exp(res2.x[1])]), pooled_alpha, "quad", allow_beta_dn, False

        if var_mode == "log_quad":
            Z = np.column_stack([np.ones_like(dn), dn / 50.0, (dn / 50.0) ** 2])
            res = optimize.minimize(
                lambda th: 0.5 * float(np.sum(np.clip(Z @ th, -3.0, 6.0) + (e0 * e0) / np.exp(np.clip(Z @ th, -3.0, 6.0)))),
                [math.log(2.5), 0.5, 0.5], method="BFGS"
            )
            w = 1.0 / np.exp(np.clip(Z @ res.x, -3.0, 6.0))
            b = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
            e1 = y - X @ b
            res2 = optimize.minimize(
                lambda th: 0.5 * float(np.sum(np.clip(Z @ th, -3.0, 6.0) + (e1 * e1) / np.exp(np.clip(Z @ th, -3.0, 6.0)))),
                res.x, method="BFGS"
            )
            return b, res2.x, pooled_alpha, "log_quad", allow_beta_dn, False

        if var_mode == "run_var_ols":
            sub = [r for r in runs if r["line"] == line]
            s2 = np.array([np.var(r["y"], ddof=1) for r in sub])
            udn_r = np.array([r["u_dn"] for r in sub])
            g = np.maximum(np.linalg.lstsq(np.column_stack([np.ones_like(udn_r), udn_r * udn_r]), s2, rcond=None)[0], 1e-6)
            return b, g, pooled_alpha, "quad", allow_beta_dn, False

        k_b = X.shape[1]
        x0 = np.concatenate([b, [math.log(max(np.var(e0), 1.0)), math.log(0.005)] + ([math.log(1e-5)] if quad_up_var else [])])
        bounds = [(None, None)] * k_b + [(-2.0, 5.0), (-12.0, 1.0)] + ([(-14.0, 0.0)] if quad_up_var else [])

        def nll(th):
            beta = th[:k_b]
            v = math.exp(th[k_b]) + math.exp(th[k_b + 1]) * (dn * dn) + (math.exp(th[k_b + 2]) * (up * up) if quad_up_var else 0.0)
            e = y - X @ beta
            if use_student_t:
                sc2 = v * (df_t - 2.0) / df_t
                return 0.5 * float(np.sum(np.log(sc2) + (df_t + 1.0) * np.log1p((e * e) / (df_t * sc2))))
            return 0.5 * float(np.sum(np.log(v) + (e * e) / v))

        res = optimize.minimize(nll, x0, method="L-BFGS-B", bounds=bounds)
        beta = res.x[:k_b]
        g = np.array([math.exp(res.x[k_b]), math.exp(res.x[k_b + 1])] +
                     ([math.exp(res.x[k_b + 2])] if quad_up_var else []))
        return beta, g, pooled_alpha, ("student_t" if use_student_t else "quad"), allow_beta_dn, quad_up_var

    def predict_asym(model, target_runs, line, df_t=18.0, emp_std_res=None):
        beta, g, pooled_alpha, vmode, allow_bdn, qup = model
        sub = [r for r in target_runs if r["line"] == line]
        T = np.array([r["T"] - 540.0 for r in sub])
        D = np.array([r["D"] - 12.0 for r in sub])
        up = np.array([r["u_up"] for r in sub])
        dn = np.array([r["u_dn"] for r in sub])
        if pooled_alpha is None:
            X = np.column_stack([np.ones_like(T), T, D, up] + ([dn] if allow_bdn else []))
            mu = X @ beta
        else:
            X = np.column_stack([np.ones_like(T), up] + ([dn] if allow_bdn else []))
            mu = X @ beta + pooled_alpha[0] * T + pooled_alpha[1] * D
        if vmode == "log_quad":
            Z = np.column_stack([np.ones_like(dn), dn / 50.0, (dn / 50.0) ** 2])
            sig = np.sqrt(np.exp(np.clip(Z @ g, -3.0, 6.0)))
        else:
            v = g[0] + g[1] * (dn * dn) + (g[2] * (up * up) if qup else 0.0)
            sig = np.sqrt(np.maximum(v, 1e-4))
        z = (C1_BIREF - mu) / sig
        if emp_std_res is not None:
            probs = np.mean(emp_std_res[None, :] > z[:, None], axis=1)
        elif vmode == "student_t":
            sc = sig * math.sqrt((df_t - 2.0) / df_t)
            probs = stats.t.sf((C1_BIREF - mu) / sc, df=df_t)
        else:
            probs = norm_sf(z)
        return float(1000.0 * np.mean(probs)), probs

    all_T, all_D, all_y, all_cols = [], [], [], []
    for li, ln in enumerate(LINES):
        T, D, up, dn, _, _, y, _ = pack_runs(hist_runs, ln)
        all_T.append(T); all_D.append(D); all_y.append(y)
        oh = np.zeros((len(y), len(LINES) * 2))
        oh[:, li] = 1.0; oh[:, len(LINES) + li] = up
        all_cols.append(oh)
    X_pool = np.column_stack([np.vstack(all_cols), np.concatenate(all_T), np.concatenate(all_D)])
    b_pool = np.linalg.lstsq(X_pool, np.concatenate(all_y), rcond=None)[0]
    pooled_alpha = (float(b_pool[-2]), float(b_pool[-1]))

    truth = {ln: float(1000.0 * np.mean([r["true_p"] for r in sched_2026 if r["line"] == ln])) for ln in LINES}
    golden_models = {ln: fit_asym_mle(hist_runs, ln) for ln in LINES}
    golden = {ln: predict_asym(golden_models[ln], sched_2026, ln)[0] for ln in LINES}

    variants = {}
    variants["v01_free_beta_dn_mle"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, allow_beta_dn=True), sched_2026, ln)[0] for ln in LINES}
    variants["v02_both_var_terms_mle"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, quad_up_var=True), sched_2026, ln)[0] for ln in LINES}
    variants["v03_full_free_asym_mle"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, allow_beta_dn=True, quad_up_var=True), sched_2026, ln)[0] for ln in LINES}
    variants["v04_pooled_Td_mle"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, pooled_alpha=pooled_alpha), sched_2026, ln)[0] for ln in LINES}
    variants["v05_wls_e2"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, var_mode="wls_quad"), sched_2026, ln)[0] for ln in LINES}
    variants["v06_wls_e2_both"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, var_mode="wls_quad", quad_up_var=True), sched_2026, ln)[0] for ln in LINES}
    variants["v07_gamma_glm_var"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, var_mode="gamma_glm"), sched_2026, ln)[0] for ln in LINES}
    variants["v08_gamlss_log_var"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, var_mode="log_quad"), sched_2026, ln)[0] for ln in LINES}
    variants["v09_run_var_ols"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, var_mode="run_var_ols"), sched_2026, ln)[0] for ln in LINES}
    variants["v10_huber_wls"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, var_mode="wls_quad", huber_mean=True), sched_2026, ln)[0] for ln in LINES}
    variants["v11_student_t18"] = {ln: predict_asym(fit_asym_mle(hist_runs, ln, use_student_t=True, df_t=18.0), sched_2026, ln, df_t=18.0)[0] for ln in LINES}
    emp_v = {}
    for ln in LINES:
        T, D, up, dn, _, _, y, _ = pack_runs(hist_runs, ln)
        b, g, _, _, _, _ = golden_models[ln]
        X = np.column_stack([np.ones_like(T), T, D, up])
        std_r = (y - X @ b) / np.sqrt(g[0] + g[1] * dn * dn)
        emp_v[ln] = predict_asym(golden_models[ln], sched_2026, ln, emp_std_res=std_r)[0]
    variants["v12_empirical_std_resid"] = emp_v
    h2425 = [r for r in hist_runs if r["year"] >= 2024]
    variants["v13_window_24_25"] = {ln: predict_asym(fit_asym_mle(h2425, ln), sched_2026, ln)[0] for ln in LINES}

    direct, mean_only, sym_var, within_line, linear_dt_logit = {}, {}, {}, {}, {}
    diag_corr_dt, diag_beta_dn_t = {}, {}

    for ln in LINES:
        T, D, up, dn, dt, dt_line, y, sub = pack_runs(hist_runs, ln)
        sub26 = [r for r in sched_2026 if r["line"] == ln]
        T26 = np.array([r["T"] - 540.0 for r in sub26])
        D26 = np.array([r["D"] - 12.0 for r in sub26])
        up26 = np.array([r["u_up"] for r in sub26])
        dn26 = np.array([r["u_dn"] for r in sub26])
        dt26 = np.array([r["dt"] for r in sub26])

        exc_bin = (y > C1_BIREF).astype(float)
        diag_corr_dt[ln] = float(np.corrcoef(exc_bin, dt)[0, 1]) if np.std(dt) > 0 else 0.0
        X_m = np.column_stack([np.ones_like(T), T, D, up, dn])
        bm = np.linalg.lstsq(X_m, y, rcond=None)[0]
        em = y - X_m @ bm
        cov_m = np.linalg.inv(X_m.T @ X_m) * (np.sum(em * em) / (len(y) - 5))
        diag_beta_dn_t[ln] = float(bm[4] / math.sqrt(cov_m[4, 4]))

        # Direct: homoskedastic OLS(T, D)
        Xd = np.column_stack([np.ones_like(T), T, D])
        bd = np.linalg.lstsq(Xd, y, rcond=None)[0]
        sd = float(np.std(y - Xd @ bd, ddof=3))
        mu26_d = np.column_stack([np.ones_like(T26), T26, D26]) @ bd
        direct[ln] = float(1000.0 * np.mean(norm_sf((C1_BIREF - mu26_d) / sd)))

        # Mean-only piecewise (T, D, u_up, u_dn) + pooled homoskedastic SD
        sm = float(np.std(em, ddof=5))
        mu26_m = np.column_stack([np.ones_like(T26), T26, D26, up26, dn26]) @ bm
        mean_only[ln] = float(1000.0 * np.mean(norm_sf((C1_BIREF - mu26_m) / sm)))

        # Symmetric |Delta T|^2 variance MLE (over-corrects Krakow Crown warm-up!)
        Xs = np.column_stack([np.ones_like(T), T, D, up])
        bs = np.linalg.lstsq(Xs, y, rcond=None)[0]
        es = y - Xs @ bs
        res_sym = optimize.minimize(
            lambda th: 0.5 * float(np.sum(np.log(math.exp(th[0]) + math.exp(th[1]) * dt * dt) +
                                          (es * es) / (math.exp(th[0]) + math.exp(th[1]) * dt * dt))),
            [math.log(2.5), math.log(0.004)], method="L-BFGS-B", bounds=[(-2.0, 5.0), (-12.0, 1.0)]
        )
        mu26_s = np.column_stack([np.ones_like(T26), T26, D26, up26]) @ bs
        sig26_s = np.sqrt(math.exp(res_sym.x[0]) + math.exp(res_sym.x[1]) * dt26 * dt26)
        sym_var[ln] = float(1000.0 * np.mean(norm_sf((C1_BIREF - mu26_s) / sig26_s)))

        # Within-line lagged Delta T_line (ignores chamber interleaving)
        up_l, dn_l = np.maximum(dt_line, 0.0), np.maximum(-dt_line, 0.0)
        Xl = np.column_stack([np.ones_like(T), T, D, up_l])
        bl = np.linalg.lstsq(Xl, y, rcond=None)[0]
        el = y - Xl @ bl
        res_wl = optimize.minimize(
            lambda th: 0.5 * float(np.sum(np.log(math.exp(th[0]) + math.exp(th[1]) * dn_l * dn_l) +
                                          (el * el) / (math.exp(th[0]) + math.exp(th[1]) * dn_l * dn_l))),
            [math.log(2.5), math.log(0.004)], method="L-BFGS-B", bounds=[(-2.0, 5.0), (-12.0, 1.0)]
        )
        prev_l26 = sub[-1]["T"]
        dt_l26 = []
        for r in sub26:
            dt_l26.append(r["T"] - prev_l26)
            prev_l26 = r["T"]
        dt_l26 = np.array(dt_l26)
        mu26_l = np.column_stack([np.ones_like(T26), T26, D26, np.maximum(dt_l26, 0.0)]) @ bl
        sig26_l = np.sqrt(math.exp(res_wl.x[0]) + math.exp(res_wl.x[1]) * np.maximum(-dt_l26, 0.0) ** 2)
        within_line[ln] = float(1000.0 * np.mean(norm_sf((C1_BIREF - mu26_l) / sig26_l)))

        # Direct binary Logit on signed linear Delta T
        Xlg = np.column_stack([np.ones_like(T), T / 20.0, D / 3.0, dt / 40.0])
        rlg = optimize.minimize(
            lambda th: float(np.sum(np.logaddexp(0.0, np.clip(Xlg @ th, -20, 20)) - exc_bin * np.clip(Xlg @ th, -20, 20)) + 0.01 * np.sum(th[1:] ** 2)),
            [-2.5, 0.2, -0.1, 0.0], method="BFGS"
        )
        Xlg26 = np.column_stack([np.ones_like(T26), T26 / 20.0, D26 / 3.0, dt26 / 40.0])
        linear_dt_logit[ln] = float(1000.0 * np.mean(1.0 / (1.0 + np.exp(-np.clip(Xlg26 @ rlg.x, -20, 20)))))

    # F1: 2025 Held-Out Ramp-Regime Exceedance RMSE (train 2023-24 -> score 2025)
    tr = [r for r in hist_runs if r["year"] <= 2024]
    te = [r for r in hist_runs if r["year"] == 2025]
    errs_g, errs_hom, errs_sym, errs_wl = [], [], [], []
    for ln in LINES:
        m_g = fit_asym_mle(tr, ln)
        _, p_g = predict_asym(m_g, te, ln)
        sub_te = [r for r in te if r["line"] == ln]
        obs = np.array([np.mean(r["y"] > C1_BIREF) for r in sub_te])
        errs_g.append(p_g - obs)
        T, D, up, dn, dt, dt_line, y, sub_tr = pack_runs(tr, ln)
        Xm = np.column_stack([np.ones_like(T), T, D, up, dn])
        bm = np.linalg.lstsq(Xm, y, rcond=None)[0]
        sm = float(np.std(y - Xm @ bm, ddof=5))
        Tte = np.array([r["T"] - 540.0 for r in sub_te])
        Dte = np.array([r["D"] - 12.0 for r in sub_te])
        upte = np.array([r["u_up"] for r in sub_te])
        dnte = np.array([r["u_dn"] for r in sub_te])
        dtte = np.array([r["dt"] for r in sub_te])
        errs_hom.append(norm_sf((C1_BIREF - np.column_stack([np.ones_like(Tte), Tte, Dte, upte, dnte]) @ bm) / sm) - obs)
        Xs = np.column_stack([np.ones_like(T), T, D, up])
        bs = np.linalg.lstsq(Xs, y, rcond=None)[0]
        es = y - Xs @ bs
        rs = optimize.minimize(
            lambda th: 0.5 * float(np.sum(np.log(math.exp(th[0]) + math.exp(th[1]) * dt * dt) +
                                          (es * es) / (math.exp(th[0]) + math.exp(th[1]) * dt * dt))),
            [math.log(2.5), math.log(0.004)], method="L-BFGS-B", bounds=[(-2.0, 5.0), (-12.0, 1.0)]
        )
        errs_sym.append(norm_sf((C1_BIREF - np.column_stack([np.ones_like(Tte), Tte, Dte, upte]) @ bs) /
                                np.sqrt(math.exp(rs.x[0]) + math.exp(rs.x[1]) * dtte * dtte)) - obs)
        up_l, dn_l = np.maximum(dt_line, 0.0), np.maximum(-dt_line, 0.0)
        Xl = np.column_stack([np.ones_like(T), T, D, up_l])
        bl = np.linalg.lstsq(Xl, y, rcond=None)[0]
        el = y - Xl @ bl
        rwl = optimize.minimize(
            lambda th: 0.5 * float(np.sum(np.log(math.exp(th[0]) + math.exp(th[1]) * dn_l * dn_l) +
                                          (el * el) / (math.exp(th[0]) + math.exp(th[1]) * dn_l * dn_l))),
            [math.log(2.5), math.log(0.004)], method="L-BFGS-B", bounds=[(-2.0, 5.0), (-12.0, 1.0)]
        )
        prev_tl = sub_tr[-1]["T"]
        dt_lte = []
        for r in sub_te:
            dt_lte.append(r["T"] - prev_tl)
            prev_tl = r["T"]
        dt_lte = np.array(dt_lte)
        errs_wl.append(norm_sf((C1_BIREF - np.column_stack([np.ones_like(Tte), Tte, Dte, np.maximum(dt_lte, 0.0)]) @ bl) /
                               np.sqrt(math.exp(rwl.x[0]) + math.exp(rwl.x[1]) * np.maximum(-dt_lte, 0.0) ** 2)) - obs)

    def regime_rmse(err_list):
        cells = []
        for li, ln in enumerate(LINES):
            sub_te = [r for r in te if r["line"] == ln]
            e = err_list[li]
            for reg in ("quench", "warmup", "steady"):
                mask = np.array([(r["u_dn"] >= 20.0) if reg == "quench" else
                                 ((r["u_up"] >= 20.0) if reg == "warmup" else (r["u_dn"] < 20.0 and r["u_up"] < 20.0))
                                 for r in sub_te])
                if np.sum(mask) >= 3:
                    cells.append(1000.0 * float(np.mean(e[mask])))
        return float(np.sqrt(np.mean(np.square(cells))))

    f1 = {
        "golden_rmse": regime_rmse(errs_g),
        "homoskedastic_rmse": regime_rmse(errs_hom),
        "symmetric_var_rmse": regime_rmse(errs_sym),
        "within_line_rmse": regime_rmse(errs_wl),
    }

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "direct": direct, "mean_only": mean_only, "sym_var": sym_var,
        "within_line": within_line, "linear_dt_logit": linear_dt_logit,
        "over": sym_var, "one_fact": sym_var, "rigorous": mean_only,
        "diag_corr_dt": diag_corr_dt, "diag_beta_dn_t": diag_beta_dn_t, "f1": f1,
    }


# =============================================================================
# STEP 2 (S2): DUCTILE-TO-BRITTLE SLURRY CROSSING + ADDITIVE CRACK CONVOLUTION
# =============================================================================
# Balanced across lines so golden M2 sits in ~120..460:
# Tarnow Flint: high downfeed f26=21.5 -> E[Y_duc]~8.4 um (P(cr=0)~12%), modest additive mu_b=2.6 -> true M2~390,
#   while multiplicative log(Y) jumps Tarnow Flint to ~720 (+330 -> +181 PLN k -> FLIPS #1 TO Tarnow Flint!),
#   AND non-interacted binary logit ALSO overshoots Tarnow Flint!
# Wroclaw Silica: low downfeed f26=10.0 -> E[Y_duc]~4.0 um, severe additive mu_b=7.0 -> true M2~445,
#   while multiplicative log(Y) & no-crossing crush Wroclaw Silica down to ~200-230!
S2_PARAMS = {
    "Krakow Crown": {"a0": 1.62, "sig_d": 0.22, "mu_b": 4.20, "kappa": 0.30, "sig_b": 0.72, "f26": 16.5, "v26": 21.0, "vc26": 19.5},
    "Tarnow Flint": {"a0": 1.46, "sig_d": 0.22, "mu_b": 2.40, "kappa": 0.20, "sig_b": 0.68, "f26": 21.8, "v26": 21.0, "vc26": 19.5},
    "Wroclaw Silica": {"a0": 1.46, "sig_d": 0.21, "mu_b": 6.32, "kappa": 0.50, "sig_b": 0.78, "f26": 10.2, "v26": 21.8, "vc26": 19.0},
    "Gdansk Fluorite": {"a0": 1.66, "sig_d": 0.22, "mu_b": 4.30, "kappa": 0.30, "sig_b": 0.72, "f26": 16.5, "v26": 21.0, "vc26": 19.5},
    "Poznan Barium": {"a0": 1.63, "sig_d": 0.22, "mu_b": 4.20, "kappa": 0.30, "sig_b": 0.72, "f26": 16.5, "v26": 21.0, "vc26": 19.5},
    "Lublin Zinc": {"a0": 1.48, "sig_d": 0.22, "mu_b": 3.50, "kappa": 0.25, "sig_b": 0.70, "f26": 14.5, "v26": 20.2, "vc26": 19.5},
}
S2_AF = 0.080
S2_AV = 0.018

GH_X, GH_W = np.polynomial.hermite.hermgauss(60)
GH_Z = GH_X * math.sqrt(2.0)
GH_P = GH_W / math.sqrt(math.pi)


def conv_exceed_prob(mu_d, sig_d, mu_b, sig_b, crossed, thresh=C2_CRACK):
    mu_d = np.asarray(mu_d, dtype=float)
    mu_b = np.asarray(mu_b, dtype=float)
    crossed = np.asarray(crossed, dtype=bool)
    out = np.empty_like(mu_d)
    if np.any(~crossed):
        out[~crossed] = norm_sf((math.log(thresh) - mu_d[~crossed]) / sig_d)
    if np.any(crossed):
        yd = np.exp(mu_d[crossed, None] + sig_d * GH_Z[None, :])
        p_b = norm_sf((thresh - yd - mu_b[crossed, None]) / sig_b)
        out[crossed] = p_b @ GH_P
    return out


def sim_step2(rng):
    lots = {f"SL{lid:04d}": round(float(rng.uniform(15.0, 23.5)), 2) for lid in range(1, 181)}
    data, sched26 = {}, {}
    n_per_line = 3650
    for ln in LINES:
        p = S2_PARAMS[ln]
        years = np.repeat([2023, 2024, 2025], [1216, 1218, 1216])
        lot_ids = rng.choice(list(lots.keys()), size=n_per_line)
        vc = np.array([lots[k] for k in lot_ids])
        f = np.round(rng.uniform(6.0, 23.0, size=n_per_line), 2)
        v = np.round(rng.uniform(14.0, 24.5, size=n_per_line), 2)
        crossed = v > vc
        exc_v = np.maximum(v - vc, 0.0)
        mu_d = p["a0"] + S2_AF * (f - 12.0) + S2_AV * (v - 18.0)
        y_duc = np.exp(rng.normal(mu_d, p["sig_d"]))
        mu_b = p["mu_b"] + p["kappa"] * exc_v
        delta_b = np.maximum(rng.normal(mu_b, p["sig_b"]), 0.25)
        y = y_duc + np.where(crossed, delta_b, 0.0)
        data[ln] = {"year": years, "lot_id": lot_ids, "vc": vc, "f": f, "v": v, "crossed": crossed, "y": y}

        q_rows = []
        for q in range(4):
            fq = round(p["f26"] + [-0.6, 0.3, 0.6, -0.3][q], 2)
            vq = round(p["v26"] + [-0.3, 0.2, 0.4, -0.3][q], 2)
            vcq = round(p["vc26"] + [0.0, -0.2, 0.2, 0.0][q], 2)
            if ln in ("Krakow Crown", "Gdansk Fluorite", "Poznan Barium", "Lublin Zinc") and q in (0, 3):
                vcq = round(vq + 1.2, 2)
            cr = vq > vcq
            md = p["a0"] + S2_AF * (fq - 12.0) + S2_AV * (vq - 18.0)
            mb = p["mu_b"] + p["kappa"] * max(vq - vcq, 0.0)
            tp = float(conv_exceed_prob(np.array([md]), p["sig_d"], np.array([mb]), p["sig_b"], np.array([cr]))[0])
            q_rows.append({"q": q + 1, "f": fq, "v": vq, "vc": vcq, "crossed": cr, "true_p": tp})
        sched26[ln] = q_rows
    return lots, data, sched26


def fit_step2_all(data, sched26):
    def fit_add(d, mask=None, brittle_dist="normal", use_mle=True, huber=False,
                pooled_duc=None, trim_frac=0.0, spline_f=False):
        if mask is None:
            mask = np.ones(len(d["y"]), dtype=bool)
        f, v, vc, cr, y = d["f"][mask], d["v"][mask], d["vc"][mask], d["crossed"][mask], d["y"][mask]
        m0, m1 = ~cr, cr
        f0, v0, ly0 = f[m0] - 12.0, v[m0] - 18.0, np.log(y[m0])
        if pooled_duc is not None:
            a_f, a_v = pooled_duc
            a0 = float(np.mean(ly0 - a_f * f0 - a_v * v0))
            b_d = np.array([a0, a_f, a_v])
            e0 = ly0 - (a0 + a_f * f0 + a_v * v0)
        else:
            X0 = np.column_stack([np.ones_like(f0), f0, v0] + ([(f0 ** 2) / 50.0] if spline_f else []))
            b_d = np.linalg.lstsq(X0, ly0, rcond=None)[0]
            e0 = ly0 - X0 @ b_d
        sig_d = float(np.std(e0, ddof=len(b_d)))

        f1, v1, vc1, y1 = f[m1] - 12.0, v[m1] - 18.0, vc[m1], y[m1]
        ex1 = v[m1] - vc1
        X1_d = np.column_stack([np.ones_like(f1), f1, v1] + ([(f1 ** 2) / 50.0] if spline_f else []))
        mu_d1 = X1_d @ b_d
        ey_duc1 = np.exp(mu_d1 + 0.5 * sig_d * sig_d)
        vy_duc1 = (np.exp(sig_d * sig_d) - 1.0) * np.exp(2.0 * mu_d1 + sig_d * sig_d)
        resid_b = y1 - ey_duc1
        Xb = np.column_stack([np.ones_like(ex1), ex1])

        if huber:
            bb = np.linalg.lstsq(Xb, resid_b, rcond=None)[0]
            for _ in range(10):
                eb = resid_b - Xb @ bb
                s = 1.4826 * np.median(np.abs(eb)) + 1e-6
                w = np.where(np.abs(eb) <= 1.345 * s, 1.0, 1.345 * s / (np.abs(eb) + 1e-12))
                bb = np.linalg.lstsq(Xb * w[:, None], resid_b * w, rcond=None)[0]
        elif trim_frac > 0.0:
            bb0 = np.linalg.lstsq(Xb, resid_b, rcond=None)[0]
            eb0 = np.abs(resid_b - Xb @ bb0)
            keep = eb0 <= np.quantile(eb0, 1.0 - trim_frac)
            bb = np.linalg.lstsq(Xb[keep], resid_b[keep], rcond=None)[0]
        else:
            w = 1.0 / (vy_duc1 + 0.6)
            bb = np.linalg.lstsq(Xb * np.sqrt(w)[:, None], resid_b * np.sqrt(w), rcond=None)[0]

        eb = resid_b - Xb @ bb
        sig_b = math.sqrt(max(float(np.mean(eb * eb - vy_duc1)), 0.16))

        if use_mle and brittle_dist == "normal":
            yd_grid = np.exp(mu_d1[:, None] + sig_d * GH_Z[None, :])
            diff_base = y1[:, None] - yd_grid
            log_gp = np.log(GH_P)[None, :]
            def nll_conv(th):
                mb = th[0] + th[1] * ex1
                sb = math.exp(th[2])
                u = (diff_base - mb[:, None]) / sb
                log_terms = -0.5 * u * u - math.log(sb * math.sqrt(2.0 * math.pi)) + log_gp
                m_max = np.max(log_terms, axis=1)
                return -float(np.sum(m_max + np.log(np.sum(np.exp(log_terms - m_max[:, None]), axis=1))))
            res = optimize.minimize(nll_conv, [bb[0], bb[1], math.log(sig_b)], method="L-BFGS-B",
                                    bounds=[(0.5, 15.0), (-0.5, 3.0), (math.log(0.2), math.log(3.0))])
            bb = res.x[:2]
            sig_b = math.exp(res.x[2])

        return {"b_d": b_d, "sig_d": sig_d, "bb": bb, "sig_b": sig_b, "dist": brittle_dist,
                "spline_f": spline_f, "emp_e0": e0}

    def pred_add(m, q_rows):
        f = np.array([r["f"] - 12.0 for r in q_rows])
        v = np.array([r["v"] - 18.0 for r in q_rows])
        vc = np.array([r["vc"] for r in q_rows])
        cr = np.array([r["crossed"] for r in q_rows], dtype=bool)
        ex = np.maximum(np.array([r["v"] for r in q_rows]) - vc, 0.0)
        X_d = np.column_stack([np.ones_like(f), f, v] + ([(f ** 2) / 50.0] if m["spline_f"] else []))
        mu_d = X_d @ m["b_d"]
        mu_b = np.maximum(m["bb"][0] + m["bb"][1] * ex, 0.3)
        if m["dist"] == "normal":
            probs = conv_exceed_prob(mu_d, m["sig_d"], mu_b, m["sig_b"], cr)
        elif m["dist"] == "gamma":
            probs = np.empty_like(mu_d)
            for i in range(len(mu_d)):
                if not cr[i]:
                    probs[i] = float(norm_sf((math.log(C2_CRACK) - mu_d[i]) / m["sig_d"]))
                else:
                    yd = np.exp(mu_d[i] + m["sig_d"] * GH_Z)
                    shape = (mu_b[i] ** 2) / (m["sig_b"] ** 2)
                    scale = (m["sig_b"] ** 2) / mu_b[i]
                    probs[i] = float(stats.gamma.sf(np.maximum(C2_CRACK - yd, 0.0), a=shape, scale=scale) @ GH_P)
        elif m["dist"] == "lognormal":
            probs = np.empty_like(mu_d)
            for i in range(len(mu_d)):
                if not cr[i]:
                    probs[i] = float(norm_sf((math.log(C2_CRACK) - mu_d[i]) / m["sig_d"]))
                else:
                    yd = np.exp(mu_d[i] + m["sig_d"] * GH_Z)
                    v_ln = math.log1p((m["sig_b"] / mu_b[i]) ** 2)
                    m_ln = math.log(mu_b[i]) - 0.5 * v_ln
                    rem = np.maximum(C2_CRACK - yd, 1e-9)
                    probs[i] = float(np.where(C2_CRACK <= yd, 1.0, norm_sf((np.log(rem) - m_ln) / math.sqrt(v_ln))) @ GH_P)
        elif m["dist"] == "emp_conv":
            probs = np.empty_like(mu_d)
            e0 = m["emp_e0"]
            for i in range(len(mu_d)):
                yd = np.exp(mu_d[i] + e0)
                probs[i] = float(np.mean(yd > C2_CRACK)) if not cr[i] else float(np.mean(norm_sf((C2_CRACK - yd - mu_b[i]) / m["sig_b"])))
        elif m["dist"] == "mc_conv":
            rng_mc = np.random.default_rng(77123)
            probs = np.empty_like(mu_d)
            for i in range(len(mu_d)):
                yd = np.exp(rng_mc.normal(mu_d[i], m["sig_d"], size=40000))
                if not cr[i]:
                    probs[i] = float(np.mean(yd > C2_CRACK))
                else:
                    db = np.maximum(rng_mc.normal(mu_b[i], m["sig_b"], size=40000), 0.1)
                    probs[i] = float(np.mean((yd + db) > C2_CRACK))
        return float(1000.0 * np.mean(probs)), probs

    f0_all, v0_all, ly0_all, oh_all = [], [], [], []
    for li, ln in enumerate(LINES):
        d = data[ln]; m0 = ~d["crossed"]
        f0_all.append(d["f"][m0] - 12.0); v0_all.append(d["v"][m0] - 18.0); ly0_all.append(np.log(d["y"][m0]))
        oh = np.zeros((int(np.sum(m0)), len(LINES))); oh[:, li] = 1.0; oh_all.append(oh)
    Xp = np.column_stack([np.vstack(oh_all), np.concatenate(f0_all), np.concatenate(v0_all)])
    bp = np.linalg.lstsq(Xp, np.concatenate(ly0_all), rcond=None)[0]
    pooled_duc = (float(bp[-2]), float(bp[-1]))

    truth = {ln: float(1000.0 * np.mean([r["true_p"] for r in sched26[ln]])) for ln in LINES}
    golden_m = {ln: fit_add(data[ln], use_mle=True) for ln in LINES}
    golden = {ln: pred_add(golden_m[ln], sched26[ln])[0] for ln in LINES}

    variants = {
        "v01_wls_mom_conv": {ln: pred_add(fit_add(data[ln], use_mle=False), sched26[ln])[0] for ln in LINES},
        "v02_gamma_brittle": {ln: pred_add(fit_add(data[ln], use_mle=False, brittle_dist="gamma"), sched26[ln])[0] for ln in LINES},
        "v03_lognormal_brittle": {ln: pred_add(fit_add(data[ln], use_mle=False, brittle_dist="lognormal"), sched26[ln])[0] for ln in LINES},
        "v04_emp_duc_conv": {ln: pred_add(fit_add(data[ln], use_mle=False, brittle_dist="emp_conv"), sched26[ln])[0] for ln in LINES},
        "v05_mc_40k_conv": {ln: pred_add(fit_add(data[ln], use_mle=True, brittle_dist="mc_conv"), sched26[ln])[0] for ln in LINES},
        "v06_huber_add": {ln: pred_add(fit_add(data[ln], use_mle=False, huber=True), sched26[ln])[0] for ln in LINES},
        "v07_trimmed5_add": {ln: pred_add(fit_add(data[ln], use_mle=False, trim_frac=0.05), sched26[ln])[0] for ln in LINES},
        "v08_pooled_duc_mle": {ln: pred_add(fit_add(data[ln], use_mle=True, pooled_duc=pooled_duc), sched26[ln])[0] for ln in LINES},
        "v09_pooled_duc_wls": {ln: pred_add(fit_add(data[ln], use_mle=False, pooled_duc=pooled_duc), sched26[ln])[0] for ln in LINES},
        "v10_spline_f_mle": {ln: pred_add(fit_add(data[ln], use_mle=True, spline_f=True), sched26[ln])[0] for ln in LINES},
        "v11_window_24_25": {ln: pred_add(fit_add(data[ln], mask=(data[ln]["year"] >= 2024), use_mle=True), sched26[ln])[0] for ln in LINES},
        "v12_gamma_pooled": {ln: pred_add(fit_add(data[ln], use_mle=False, brittle_dist="gamma", pooled_duc=pooled_duc), sched26[ln])[0] for ln in LINES},
    }

    no_cross, log_mult, logit_noint = {}, {}, {}
    for ln in LINES:
        d = data[ln]
        f, v, vc, cr, y = d["f"] - 12.0, d["v"] - 18.0, d["vc"], d["crossed"], d["y"]
        ex = np.maximum(d["v"] - vc, 0.0)
        ly = np.log(y)
        q_rows = sched26[ln]
        fq = np.array([r["f"] - 12.0 for r in q_rows])
        vq = np.array([r["v"] - 18.0 for r in q_rows])
        vcq = np.array([r["vc"] for r in q_rows])
        crq = np.array([r["crossed"] for r in q_rows], dtype=float)
        exq = np.maximum(np.array([r["v"] for r in q_rows]) - vcq, 0.0)

        Xn = np.column_stack([np.ones_like(f), f, v, (v ** 2) / 25.0])
        bn = np.linalg.lstsq(Xn, ly, rcond=None)[0]
        sn = float(np.std(ly - Xn @ bn, ddof=4))
        muq_n = np.column_stack([np.ones_like(fq), fq, vq, (vq ** 2) / 25.0]) @ bn
        no_cross[ln] = float(1000.0 * np.mean(norm_sf((math.log(C2_CRACK) - muq_n) / sn)))

        Xm = np.column_stack([np.ones_like(f), f, v, cr.astype(float), ex])
        bm = np.linalg.lstsq(Xm, ly, rcond=None)[0]
        em = ly - Xm @ bm
        sm0, sm1 = float(np.std(em[~cr], ddof=3)), float(np.std(em[cr], ddof=3))
        muq_m = np.column_stack([np.ones_like(fq), fq, vq, crq, exq]) @ bm
        log_mult[ln] = float(1000.0 * np.mean(norm_sf((math.log(C2_CRACK) - muq_m) / np.where(crq > 0.5, sm1, sm0))))

        yb = (y > C2_CRACK).astype(float)
        Xlg = np.column_stack([np.ones_like(f), f / 5.0, v / 3.0, cr.astype(float), ex / 3.0])
        rlg = optimize.minimize(
            lambda th: float(np.sum(np.logaddexp(0.0, np.clip(Xlg @ th, -20, 20)) - yb * np.clip(Xlg @ th, -20, 20)) + 0.01 * np.sum(th[1:] ** 2)),
            [-3.0, 0.5, 0.2, 2.0, 0.4], method="BFGS"
        )
        Xlgq = np.column_stack([np.ones_like(fq), fq / 5.0, vq / 3.0, crq, exq / 3.0])
        logit_noint[ln] = float(1000.0 * np.mean(1.0 / (1.0 + np.exp(-np.clip(Xlgq @ rlg.x, -20, 20)))))

    # F2: 2025 Held-Out Crossing Downfeed-Quartile Exceedance RMSE
    c_gold, c_logm, c_noc = [], [], []
    for ln in LINES:
        d = data[ln]
        tr_m = d["year"] <= 2024
        te_m = (d["year"] == 2025) & d["crossed"]
        mg = fit_add(d, mask=tr_m, use_mle=True)
        te_rows = [{"f": d["f"][i], "v": d["v"][i], "vc": d["vc"][i], "crossed": True} for i in np.where(te_m)[0]]
        _, p_g = pred_add(mg, te_rows)
        obs = (d["y"][te_m] > C2_CRACK).astype(float)
        f_te = d["f"][te_m]
        f_tr, v_tr, vc_tr, cr_tr, ly_tr = d["f"][tr_m] - 12.0, d["v"][tr_m] - 18.0, d["vc"][tr_m], d["crossed"][tr_m], np.log(d["y"][tr_m])
        ex_tr = np.maximum(d["v"][tr_m] - vc_tr, 0.0)
        Xm = np.column_stack([np.ones_like(f_tr), f_tr, v_tr, cr_tr.astype(float), ex_tr])
        bm = np.linalg.lstsq(Xm, ly_tr, rcond=None)[0]
        sm1 = float(np.std((ly_tr - Xm @ bm)[cr_tr], ddof=3))
        Xte_m = np.column_stack([np.ones(np.sum(te_m)), d["f"][te_m] - 12.0, d["v"][te_m] - 18.0,
                                 np.ones(np.sum(te_m)), d["v"][te_m] - d["vc"][te_m]])
        p_lm = norm_sf((math.log(C2_CRACK) - Xte_m @ bm) / sm1)
        Xn = np.column_stack([np.ones_like(f_tr), f_tr, v_tr, (v_tr ** 2) / 25.0])
        bn = np.linalg.lstsq(Xn, ly_tr, rcond=None)[0]
        sn = float(np.std(ly_tr - Xn @ bn, ddof=4))
        Xte_n = np.column_stack([np.ones(np.sum(te_m)), d["f"][te_m] - 12.0, d["v"][te_m] - 18.0, ((d["v"][te_m] - 18.0) ** 2) / 25.0])
        p_nc = norm_sf((math.log(C2_CRACK) - Xte_n @ bn) / sn)

        qs = np.quantile(f_te, [0.0, 0.25, 0.5, 0.75, 1.0])
        qs[-1] += 1e-6
        for qi in range(4):
            qm = (f_te >= qs[qi]) & (f_te < qs[qi + 1])
            if np.sum(qm) >= 5:
                c_gold.append(1000.0 * float(np.mean(p_g[qm] - obs[qm])))
                c_logm.append(1000.0 * float(np.mean(p_lm[qm] - obs[qm])))
                c_noc.append(1000.0 * float(np.mean(p_nc[qm] - obs[qm])))

    f2 = {
        "golden_rmse": float(np.sqrt(np.mean(np.square(c_gold)))),
        "log_mult_rmse": float(np.sqrt(np.mean(np.square(c_logm)))),
        "no_cross_rmse": float(np.sqrt(np.mean(np.square(c_noc)))),
    }

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "direct": no_cross, "log_mult": log_mult, "logit_noint": logit_noint,
        "over": log_mult, "one_fact": log_mult, "rigorous": log_mult,
        "f2": f2,
    }


# =============================================================================
# STEP 3 (S3): COMPMAX-24H + DEADBAND HISTORIAN -> 3-HOUR SUSTAINED EXCEEDANCE
# =============================================================================
# Target M3_g = 1000 * P(X_t > 43.0, X_{t+1} > 43.0, X_{t+2} > 43.0)
# Gdansk Fluorite (S3 opener!): low persistence rho=0.22, wide deadband delta=10.8, mu=39.2, sig_stat=6.7
#   -> True 3-hr sustained rate ~ 24 / 1,000, while ffill/ZOH holds spikes flat -> ~210 / 1,000 (+186 -> +93 PLN k -> FLIPS #1 TO Gdansk Fluorite!)
#   AND uncensored OU MLE inflates sig_stat + biases rho -> ~160 / 1,000 (+136 -> ALSO FLIPS #1 TO Gdansk Fluorite!)
# Wroclaw Silica (Golden #1!): high persistence rho=0.88, moderate deadband delta=7.2, mu=38.8, sig_stat=6.8
#   -> True 3-hr sustained rate ~ 190 / 1,000!
S3_PARAMS = {
    "Krakow Crown": {"mu": 40.6, "rho": 0.80, "sig_stat": 6.40, "delta": 7.4},
    "Tarnow Flint": {"mu": 38.6, "rho": 0.72, "sig_stat": 6.35, "delta": 7.4},
    "Wroclaw Silica": {"mu": 38.6, "rho": 0.88, "sig_stat": 6.80, "delta": 5.4},
    "Gdansk Fluorite": {"mu": 40.4, "rho": 0.14, "sig_stat": 6.80, "delta": 13.5},
    "Poznan Barium": {"mu": 40.2, "rho": 0.78, "sig_stat": 6.40, "delta": 7.5},
    "Lublin Zinc": {"mu": 36.8, "rho": 0.68, "sig_stat": 6.10, "delta": 7.2},
}
COMP_MAX = 24

GL_X, GL_W = np.polynomial.legendre.leggauss(64)


def sustained_3h_prob(mu, rho, ss, thresh=C3_WAVE):
    """Exact 1D Gauss-Legendre integral for stationary Gaussian AR(1) P(X_0>C, X_1>C, X_2>C)."""
    se = ss * math.sqrt(max(1.0 - rho * rho, 1e-8))
    # Integrate x1 over [thresh, mu + 10*ss]
    lo = thresh
    hi = max(mu + 10.0 * ss, thresh + 8.0 * ss)
    mid = 0.5 * (lo + hi)
    half = 0.5 * (hi - lo)
    x1 = mid + half * GL_X
    w1 = half * GL_W
    pdf1 = np.exp(-0.5 * ((x1 - mu) / ss) ** 2) / (ss * math.sqrt(2.0 * math.pi))
    p_cond = norm_sf((thresh - (mu + rho * (x1 - mu))) / se)
    return float(np.sum(w1 * pdf1 * p_cond * p_cond))


def sim_step3(rng):
    n_hrs = 1096 * 24
    events, latent_summary = {}, {}
    for ln in LINES:
        p = S3_PARAMS[ln]
        mu, rho, ss, delta = p["mu"], p["rho"], p["sig_stat"], p["delta"]
        se = ss * math.sqrt(1.0 - rho * rho)
        z = rng.normal(0.0, 1.0, size=n_hrs)
        x = np.empty(n_hrs, dtype=float)
        x[0] = mu + ss * z[0]
        for t in range(1, n_hrs):
            x[t] = mu + rho * (x[t - 1] - mu) + se * z[t]
        ts_list = [0]
        val_list = [round(float(x[0]), 3)]
        anchor, t_last = val_list[0], 0
        for t in range(1, n_hrs):
            xv = round(float(x[t]), 3)
            if abs(xv - anchor) >= delta or (t - t_last) >= COMP_MAX:
                ts_list.append(t)
                val_list.append(xv)
                anchor, t_last = xv, t
        events[ln] = {"t": np.array(ts_list, dtype=np.int64), "y": np.array(val_list, dtype=float), "n_hrs": n_hrs}
        ex_m = x > C3_WAVE
        emp_3h = float(1000.0 * np.mean(ex_m[:-2] & ex_m[1:-1] & ex_m[2:]))
        latent_summary[ln] = {"true_p": 1000.0 * sustained_3h_prob(mu, rho, ss), "emp_latent_p": emp_3h}
    return events, latent_summary


def deadband_markov_nll(mu, rho, sig_eps, y_prev, y_curr, gaps, delta, nodes_u, weights_u):
    inv_se = 1.0 / sig_eps
    log_norm = -0.5 * math.log(2.0 * math.pi) - math.log(sig_eps)
    nll = 0.0
    m1 = gaps == 1
    if np.any(m1):
        z1 = (y_curr[m1] - (mu + rho * (y_prev[m1] - mu))) * inv_se
        nll -= float(np.sum(log_norm - 0.5 * z1 * z1))

    m2 = gaps >= 2
    if not np.any(m2):
        return nll
    yp, yc, gp = y_prev[m2], y_curr[m2], gaps[m2]
    n2 = len(yp)
    c_all = (1.0 - rho) * (mu - yp)
    dy_all = yc - yp
    chunk = 1000
    diff_ab = nodes_u[None, :] - rho * nodes_u[:, None]
    w_row = weights_u[None, :]

    for st in range(0, n2, chunk):
        en = min(st + chunk, n2)
        c, dy, g = c_all[st:en], dy_all[st:en], gp[st:en]
        B = en - st
        z0 = (nodes_u[None, :] - c[:, None]) * inv_se
        alpha = np.exp(-0.5 * z0 * z0) * (inv_se / math.sqrt(2.0 * math.pi)) * w_row
        row_scale = np.maximum(np.sum(alpha, axis=1), 1e-300)
        log_acc = np.log(row_scale)
        alpha = alpha / row_scale[:, None]

        max_g = int(np.max(g))
        final_prob = np.zeros(B, dtype=float)
        done2 = g == 2
        if np.any(done2):
            zf = (dy[done2, None] - c[done2, None] - rho * nodes_u[None, :]) * inv_se
            kf = np.exp(-0.5 * zf * zf) * (inv_se / math.sqrt(2.0 * math.pi))
            final_prob[done2] = np.sum(alpha[done2] * kf, axis=1)

        active_idx = np.where(g > 2)[0]
        if len(active_idx) > 0:
            c_act = c[active_idx]
            z_step = (diff_ab[None, :, :] - c_act[:, None, None]) * inv_se
            K_act = np.exp(-0.5 * z_step * z_step) * (inv_se / math.sqrt(2.0 * math.pi)) * weights_u[None, None, :]
            a_act = alpha[active_idx]
            g_act = g[active_idx]
            dy_act = dy[active_idx]
            la_act = log_acc[active_idx]
            fp_act = np.zeros(len(active_idx), dtype=float)
            alive = np.arange(len(active_idx))

            for s in range(2, max_g):
                a_new = (a_act[alive, None, :] @ K_act[alive])[:, 0, :]
                rs = np.maximum(np.sum(a_new, axis=1), 1e-300)
                la_act[alive] += np.log(rs)
                a_act[alive] = a_new / rs[:, None]

                fin_mask = g_act[alive] == (s + 1)
                if np.any(fin_mask):
                    fi = alive[fin_mask]
                    zf = (dy_act[fi, None] - c_act[fi, None] - rho * nodes_u[None, :]) * inv_se
                    kf = np.exp(-0.5 * zf * zf) * (inv_se / math.sqrt(2.0 * math.pi))
                    fp_act[fi] = np.sum(a_act[fi] * kf, axis=1)
                    alive = alive[~fin_mask]
                    if len(alive) == 0:
                        break
            log_acc[active_idx] = la_act
            final_prob[active_idx] = fp_act

        nll -= float(np.sum(log_acc + np.log(np.maximum(final_prob, 1e-300))))

    return nll


def fit_step3_all(events, latent_summary):
    def infer_delta(t, y):
        gaps = np.diff(t)
        return float(np.min(np.abs(np.diff(y))[gaps < COMP_MAX]))

    def quad_grid(delta, M=21, kind="gauss"):
        if kind == "midpoint":
            h = 2.0 * delta / M
            return -delta + (np.arange(M) + 0.5) * h, np.full(M, h)
        elif kind == "gauss":
            x, wt = np.polynomial.legendre.leggauss(M)
            return delta * x, delta * wt
        elif kind == "simpson":
            if M % 2 == 0:
                M += 1
            u = np.linspace(-delta, delta, M)
            h = 2.0 * delta / (M - 1)
            w = np.full(M, h / 3.0); w[1:-1:2] *= 4.0; w[2:-2:2] *= 2.0
            return u, w

    def fit_censored_ar1(t, y, M=21, kind="gauss", delta_override=None, clip_resid=False, init=None):
        delta = delta_override if delta_override is not None else infer_delta(t, y)
        u, w = quad_grid(delta, M=M, kind=kind)
        yp, yc, gp = y[:-1], y[1:], np.diff(t)
        mu0 = float(np.sum(yp * gp) / np.sum(gp))
        x0 = np.array(init if init is not None else [mu0, 0.60, 4.5], dtype=float)
        def obj(th):
            val = deadband_markov_nll(float(th[0]), float(th[1]), float(th[2]), yp, yc, gp, delta, u, w)
            if clip_resid:
                val += 0.05 * (th[1] - 0.5) ** 2
            return val
        res = optimize.minimize(obj, x0, method="L-BFGS-B",
                                bounds=[(20.0, 55.0), (0.02, 0.975), (0.6, 20.0)],
                                options={"ftol": 1e-7, "eps": 1e-4, "maxiter": 60})
        mu_h, rho_h, se_h = float(res.x[0]), float(res.x[1]), float(res.x[2])
        ss_h = se_h / math.sqrt(1.0 - rho_h * rho_h)
        rate = 1000.0 * sustained_3h_prob(mu_h, rho_h, ss_h)
        return {"mu": mu_h, "rho": rho_h, "se": se_h, "ss": ss_h, "delta": delta, "rate": rate, "nll": float(res.fun)}

    def fit_uncensored_ou(t, y):
        yp, yc, dt = y[:-1], y[1:], np.diff(t).astype(float)
        mu0 = float(np.sum(yp * dt) / np.sum(dt))
        def nll_ou(th):
            mu, theta, ss = th[0], math.exp(th[1]), math.exp(th[2])
            e_dt = np.exp(-theta * dt)
            m = mu + e_dt * (yp - mu)
            v = np.maximum((ss * ss) * (1.0 - e_dt * e_dt), 1e-6)
            return 0.5 * float(np.sum(np.log(v) + ((yc - m) ** 2) / v))
        res = optimize.minimize(nll_ou, [mu0, math.log(0.4), math.log(6.5)], method="L-BFGS-B",
                                bounds=[(20.0, 55.0), (math.log(0.01), math.log(5.0)), (math.log(1.0), math.log(25.0))])
        mu_h, theta_h, ss_h = float(res.x[0]), math.exp(res.x[1]), math.exp(res.x[2])
        rho_h = math.exp(-theta_h)
        se_h = ss_h * math.sqrt(1.0 - rho_h * rho_h)
        return {"mu": mu_h, "rho": rho_h, "se": se_h, "ss": ss_h, "rate": 1000.0 * sustained_3h_prob(mu_h, rho_h, ss_h)}

    def sim_wait_check(mu, rho, se, delta, y_init, n_rep=8, seed=991):
        rng_w = np.random.default_rng(seed)
        n = len(y_init)
        tot_w = np.zeros(n)
        for _ in range(n_rep):
            cur = y_init.copy()
            alive = np.ones(n, dtype=bool)
            w_len = np.zeros(n)
            for s in range(1, COMP_MAX + 1):
                cur[alive] = mu + rho * (cur[alive] - mu) + se * rng_w.normal(0.0, 1.0, size=int(np.sum(alive)))
                w_len[alive] = s
                if s < COMP_MAX:
                    alive = alive & (np.abs(cur - y_init) < delta)
                    if not np.any(alive):
                        break
            tot_w += w_len
        return tot_w / n_rep

    truth = {ln: latent_summary[ln]["true_p"] for ln in LINES}
    golden_fit = {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=21, kind="gauss") for ln in LINES}
    golden = {ln: golden_fit[ln]["rate"] for ln in LINES}
    g_init = {ln: [golden_fit[ln]["mu"], golden_fit[ln]["rho"], golden_fit[ln]["se"]] for ln in LINES}

    variants = {
        "v01_mid_M17": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=17, kind="midpoint", init=g_init[ln])["rate"] for ln in LINES},
        "v02_mid_M25": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=25, kind="midpoint", init=g_init[ln])["rate"] for ln in LINES},
        "v03_gauss_M15": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=15, kind="gauss", init=g_init[ln])["rate"] for ln in LINES},
        "v04_gauss_M19": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=19, kind="gauss", init=g_init[ln])["rate"] for ln in LINES},
        "v05_gauss_M27": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=27, kind="gauss", init=g_init[ln])["rate"] for ln in LINES},
        "v06_simpson_M17": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=17, kind="simpson", init=g_init[ln])["rate"] for ln in LINES},
        "v07_simpson_M25": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=25, kind="simpson", init=g_init[ln])["rate"] for ln in LINES},
        "v08_delta_round_01": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=19, kind="gauss",
                                                    delta_override=round(golden_fit[ln]["delta"], 1), init=g_init[ln])["rate"] for ln in LINES},
        "v09_delta_minus_002": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=19, kind="gauss",
                                                     delta_override=golden_fit[ln]["delta"] - 0.02, init=g_init[ln])["rate"] for ln in LINES},
        "v10_reg_rho": {ln: fit_censored_ar1(events[ln]["t"], events[ln]["y"], M=19, kind="gauss", clip_resid=True, init=g_init[ln])["rate"] for ln in LINES},
    }
    # V11: Monte-Carlo 100k AR(1) simulation of 3-hour sustained exceedance from golden_fit
    v11 = {}
    for li, ln in enumerate(LINES):
        rmc = np.random.default_rng(88100 + li)
        f = golden_fit[ln]
        x1 = rmc.normal(f["mu"], f["ss"], size=120000)
        x0 = f["mu"] + f["rho"] * (x1 - f["mu"]) + f["se"] * rmc.normal(0.0, 1.0, size=120000)
        x2 = f["mu"] + f["rho"] * (x1 - f["mu"]) + f["se"] * rmc.normal(0.0, 1.0, size=120000)
        v11[ln] = float(1000.0 * np.mean((x0 > C3_WAVE) & (x1 > C3_WAVE) & (x2 > C3_WAVE)))
    variants["v11_mc_ar1_3h"] = v11
    # V12: 2024-2025 recent 2-year window
    v12 = {}
    for ln in LINES:
        m24 = events[ln]["t"] >= 365 * 24
        v12[ln] = fit_censored_ar1(events[ln]["t"][m24], events[ln]["y"][m24], M=19, kind="gauss", init=g_init[ln])["rate"]
    variants["v12_window_24_25"] = v12

    # --- SHORTCUTS & ADVERSARIAL ATTACKS ON 3-HOUR SUSTAINED EXCEEDANCE ---
    raw_events, ffill_zoh, lin_interp, uncens_ou, over_ffill_ar1 = {}, {}, {}, {}, {}
    for ln in LINES:
        t, y, n_hrs = events[ln]["t"], events[ln]["y"], events[ln]["n_hrs"]
        gaps = np.diff(t)
        dur = np.append(gaps, n_hrs - t[-1])
        # 1. Forward-fill / ZOH onto 1-hour grid -> empirical 3 consecutive hours > C3_WAVE! (SCADA industry default!)
        y_ff = np.repeat(y, dur)
        ex_ff = y_ff > C3_WAVE
        ffill_zoh[ln] = float(1000.0 * np.mean(ex_ff[:-2] & ex_ff[1:-1] & ex_ff[2:]))
        # 2. Linear interpolation onto 1-hour grid -> empirical 3 consecutive hours > C3_WAVE!
        y_lin = np.interp(np.arange(n_hrs), t, y)
        ex_lin = y_lin > C3_WAVE
        lin_interp[ln] = float(1000.0 * np.mean(ex_lin[:-2] & ex_lin[1:-1] & ex_lin[2:]))
        # 3. Raw logged events 3-consecutive logged rows > C3_WAVE
        ex_raw = y > C3_WAVE
        raw_events[ln] = float(1000.0 * np.mean(ex_raw[:-2] & ex_raw[1:-1] & ex_raw[2:]))
        # 4. Uncensored irregular-time OU MLE -> 3-hour sustained prob (one-fact shortcut!)
        uncens_ou[ln] = fit_uncensored_ou(t, y)["rate"]
        # 5. Over-corrected persistence (assuming rho -> 1 on ffill series: marginal P(y_ff > 43) taken as sustained!)
        over_ffill_ar1[ln] = float(1000.0 * np.mean(ex_ff))

    # F3: 2025 Held-Out Inter-Event Wait Duration RMSE (train 2023-24 -> score 2025)
    cut25 = (365 + 366) * 24
    w_gold, w_ou, w_ff = [], [], []
    for ln in LINES:
        t, y = events[ln]["t"], events[ln]["y"]
        m_tr, m_te = t < cut25, t >= cut25
        t_tr, y_tr, t_te, y_te = t[m_tr], y[m_tr], t[m_te], y[m_te]
        fg = fit_censored_ar1(t_tr, y_tr, M=19, kind="gauss", init=g_init[ln])
        fou = fit_uncensored_ou(t_tr, y_tr)
        y_ff_tr = np.repeat(y_tr, np.append(np.diff(t_tr), cut25 - t_tr[-1]))
        mu_ff, ss_ff = float(np.mean(y_ff_tr)), float(np.std(y_ff_tr, ddof=1))
        rho_ff = float(np.corrcoef(y_ff_tr[:-1], y_ff_tr[1:])[0, 1])
        se_ff = ss_ff * math.sqrt(max(1.0 - rho_ff * rho_ff, 1e-4))

        obs_g = np.diff(t_te).astype(float)
        yp_te = y_te[:-1]
        pred_g = sim_wait_check(fg["mu"], fg["rho"], fg["se"], fg["delta"], yp_te, n_rep=8, seed=101)
        pred_ou = sim_wait_check(fou["mu"], fou["rho"], fou["se"], fg["delta"], yp_te, n_rep=8, seed=102)
        pred_ff = sim_wait_check(mu_ff, rho_ff, se_ff, fg["delta"], yp_te, n_rep=8, seed=103)

        dist = np.abs(yp_te - fg["mu"])
        qs = np.quantile(dist, [0.0, 0.25, 0.5, 0.75, 1.0])
        qs[-1] += 1e-6
        for qi in range(4):
            qm = (dist >= qs[qi]) & (dist < qs[qi + 1])
            if np.sum(qm) >= 5:
                w_gold.append(float(np.mean(pred_g[qm] - obs_g[qm])))
                w_ou.append(float(np.mean(pred_ou[qm] - obs_g[qm])))
                w_ff.append(float(np.mean(pred_ff[qm] - obs_g[qm])))

    f3 = {
        "golden_wait_rmse": float(np.sqrt(np.mean(np.square(w_gold)))),
        "uncens_ou_wait_rmse": float(np.sqrt(np.mean(np.square(w_ou)))),
        "ffill_ar1_wait_rmse": float(np.sqrt(np.mean(np.square(w_ff)))),
    }

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "direct": ffill_zoh, "ffill_zoh": ffill_zoh, "raw_events": raw_events,
        "lin_interp": lin_interp, "uncens_ou": uncens_ou,
        "over": over_ffill_ar1, "one_fact": uncens_ou, "rigorous": ffill_zoh,
        "f3": f3, "golden_fit": golden_fit,
    }


# =============================================================================
# STEP 4 (S4): SHARED SLURRY-LOOP COMMON-MODE-STRIPPED Z-SCORE ONSET ATTRIBUTION
# =============================================================================
S4_LINE_BG = {
    "Krakow Crown": {"mu_bg": 210.0, "sig_bg": 16.0, "alarm": 360.0, "rate_yr": 24.0, "sev": 36.0, "plan_k": 2.6},
    "Tarnow Flint": {"mu_bg": 235.0, "sig_bg": 17.0, "alarm": 370.0, "rate_yr": 17.0, "sev": 35.0, "plan_k": 3.2},
    "Wroclaw Silica": {"mu_bg": 115.0, "sig_bg": 10.0, "alarm": 280.0, "rate_yr": 29.0, "sev": 38.0, "plan_k": 4.2},
    "Gdansk Fluorite": {"mu_bg": 180.0, "sig_bg": 15.0, "alarm": 310.0, "rate_yr": 25.0, "sev": 36.0, "plan_k": 2.45},
    "Poznan Barium": {"mu_bg": 415.0, "sig_bg": 18.0, "alarm": 470.0, "rate_yr": 22.0, "sev": 36.0, "plan_k": 2.4},
    "Lublin Zinc": {"mu_bg": 335.0, "sig_bg": 22.0, "alarm": 425.0, "rate_yr": 12.0, "sev": 33.0, "plan_k": 4.2},
}


def sim_step4(rng):
    n_ticks = 1096 * 12
    rho_c, ss_c = 0.95, 34.0
    se_c = ss_c * math.sqrt(1.0 - rho_c * rho_c)
    C = np.empty(n_ticks, dtype=float)
    C[0] = rng.normal(0.0, ss_c)
    for t in range(1, n_ticks):
        C[t] = rho_c * C[t - 1] + se_c * rng.normal(0.0, 1.0)

    P = np.empty((len(LINES), n_ticks), dtype=float)
    for i, ln in enumerate(LINES):
        bg = S4_LINE_BG[ln]
        P[i] = bg["mu_bg"] + C + rng.normal(0.0, bg["sig_bg"], size=n_ticks)

    ep_sources = []
    for ln in LINES:
        # Exact Poisson counts around 3 * rate_yr
        n_ep = int(rng.poisson(3.0 * S4_LINE_BG[ln]["rate_yr"]))
        ep_sources.extend([ln] * n_ep)
    rng.shuffle(ep_sources)
    n_total = len(ep_sources)

    slots = np.linspace(30, n_ticks - 40, n_total)
    onset_ticks = np.clip((slots + rng.uniform(-5, 5, size=n_total)).astype(int), 20, n_ticks - 35)
    onset_ticks.sort()

    episodes, maint_events = [], []
    idx_of = {ln: i for i, ln in enumerate(LINES)}

    for ep_id, (t0, src) in enumerate(zip(onset_ticks, ep_sources), start=1):
        si = idx_of[src]
        bg_s = S4_LINE_BG[src]
        year = min(2023 + int(t0 // (365.333 * 12)), 2025)
        dur = int(rng.integers(11, 17))
        amp_s = rng.uniform(7.5, 10.5) * bg_s["sig_bg"]
        for dt in range(dur):
            ramp = min(1.0, (dt + 1) / 2.0)
            P[si, t0 + dt] += amp_s * ramp

        lag = int(rng.integers(3, 6))
        victims = [ln for ln in LINES if ln != src]
        if src == "Wroclaw Silica":
            aff = ["Poznan Barium", "Lublin Zinc"] if rng.random() < 0.90 else ["Gdansk Fluorite", "Poznan Barium"]
        else:
            aff = list(rng.choice(victims, size=2, replace=False))
            if "Poznan Barium" not in aff and rng.random() < 0.65:
                aff[0] = "Poznan Barium"

        for vln in aff:
            vi = idx_of[vln]
            amp_v = rng.uniform(85.0, 120.0)
            for dt in range(lag, dur):
                ramp = min(1.0, (dt - lag + 1) / 2.0)
                P[vi, t0 + dt] += amp_v * ramp

        alarm_tick, initial_alarm_line = None, None
        for dt in range(dur):
            tt = t0 + dt
            tripped = [ln for i, ln in enumerate(LINES) if P[i, tt] >= S4_LINE_BG[ln]["alarm"]]
            if tripped:
                initial_alarm_line = max(tripped, key=lambda ln: P[idx_of[ln], tt] - S4_LINE_BG[ln]["alarm"])
                alarm_tick = tt
                break
        if initial_alarm_line is None:
            v_main = aff[0]
            vi = idx_of[v_main]
            alarm_tick = t0 + lag + 1
            P[vi, alarm_tick:t0 + dur] += max(0.0, S4_LINE_BG[v_main]["alarm"] + 25.0 - P[vi, alarm_tick])
            initial_alarm_line = v_main

        if dur >= lag + 6 and rng.random() < 0.50:
            shut_tick = t0 + lag + 3
            if rng.random() < 0.50:
                shut_line = src
                for dt in range(lag + 4, dur):
                    P[si, t0 + dt] = S4_LINE_BG[src]["mu_bg"] + C[t0 + dt] + rng.normal(0.0, S4_LINE_BG[src]["sig_bg"])
                for vln in aff:
                    vi = idx_of[vln]
                    for dt in range(lag + 4, dur):
                        P[vi, t0 + dt] = S4_LINE_BG[vln]["mu_bg"] + C[t0 + dt] + rng.normal(0.0, S4_LINE_BG[vln]["sig_bg"])
            else:
                shut_line = initial_alarm_line if initial_alarm_line != src else aff[0]
                vi_s = idx_of[shut_line]
                for dt in range(lag + 4, dur):
                    P[vi_s, t0 + dt] = S4_LINE_BG[shut_line]["mu_bg"] + C[t0 + dt] + rng.normal(0.0, S4_LINE_BG[shut_line]["sig_bg"])
            maint_events.append({
                "ep_id": ep_id, "year": year, "shut_line": shut_line,
                "shut_tick": shut_tick, "true_src": src, "alarm_line": initial_alarm_line,
                "affected": [src] + aff,
            })

        scrap = float(max(8.0, rng.gamma(shape=14.0, scale=bg_s["sev"] / 14.0)))
        episodes.append({
            "ep_id": ep_id, "year": year, "t0": int(t0), "alarm_tick": int(alarm_tick),
            "dur": dur, "true_src": src, "initial_alarm_line": initial_alarm_line,
            "affected": sorted(set([src] + aff)), "scrap": round(scrap, 2),
        })

    return P, episodes, maint_events


def fit_step4_all(P, episodes, maint_events):
    idx_of = {ln: i for i, ln in enumerate(LINES)}
    n_ticks = P.shape[1]
    quiet = np.ones(n_ticks, dtype=bool)
    for ep in episodes:
        quiet[max(0, ep["alarm_tick"] - 12):min(n_ticks, ep["alarm_tick"] + 16)] = False

    def compute_z(cm_mode="median", scale_mode="mad"):
        med_q = np.median(P[:, quiet], axis=1, keepdims=True)
        P_c = P - med_q
        if cm_mode == "median":
            C_hat = np.median(P_c, axis=0, keepdims=True)
        elif cm_mode == "trimmed_mean":
            srt = np.sort(P_c, axis=0)
            C_hat = np.mean(srt[1:-1, :], axis=0, keepdims=True)
        elif cm_mode == "mean":
            C_hat = np.mean(P_c, axis=0, keepdims=True)
        elif cm_mode == "pca1":
            Pq = P_c[:, quiet]
            u, _, _ = np.linalg.svd(Pq @ Pq.T)
            v1 = u[:, 0:1]
            if np.mean(v1) < 0:
                v1 = -v1
            v1 = v1 / np.mean(v1)
            C_hat = (v1.T @ P_c) / float((v1.T @ v1).item()) * v1
        elif cm_mode == "min2":
            srt = np.sort(P_c, axis=0)
            C_hat = np.mean(srt[1:3, :], axis=0, keepdims=True)
        else:
            C_hat = np.zeros((1, n_ticks))

        R = P_c - C_hat
        mu_r = np.median(R[:, quiet], axis=1, keepdims=True)
        Rq = R[:, quiet] - mu_r
        if scale_mode == "mad":
            sig = 1.4826 * np.median(np.abs(Rq), axis=1, keepdims=True)
        elif scale_mode == "sd":
            sig = np.std(Rq, axis=1, ddof=1, keepdims=True)
        elif scale_mode == "iqr":
            sig = (np.quantile(Rq, 0.75, axis=1, keepdims=True) - np.quantile(Rq, 0.25, axis=1, keepdims=True)) / 1.34898
        elif scale_mode == "trimmed_sd":
            lo = np.quantile(Rq, 0.05, axis=1, keepdims=True)
            hi = np.quantile(Rq, 0.95, axis=1, keepdims=True)
            sig = np.array([[float(np.std(Rq[i][(Rq[i] >= lo[i, 0]) & (Rq[i] <= hi[i, 0])], ddof=1)) / 0.875] for i in range(len(LINES))])
        return (R - mu_r) / np.maximum(sig, 1.0)

    def assign_sources(Z, eps, z_thresh=3.5, lookback=10, sustain=2):
        assigned = []
        for ep in eps:
            t_al = ep["alarm_tick"]
            t_lo = max(0, t_al - lookback)
            t_hi = min(n_ticks - 1, t_al + 2)
            best_t, best_ln, best_z = 10 ** 9, ep["initial_alarm_line"], -1e9
            for i, ln in enumerate(LINES):
                seg = Z[i, t_lo:t_hi + 1]
                onset_rel = None
                for k in range(len(seg) - sustain + 1):
                    if np.all(seg[k:k + sustain] >= z_thresh):
                        onset_rel = k
                        break
                if onset_rel is not None:
                    z_peak = float(np.max(seg[onset_rel:min(len(seg), onset_rel + 4)]))
                    if onset_rel < best_t or (onset_rel == best_t and z_peak > best_z):
                        best_t, best_ln, best_z = onset_rel, ln, z_peak
            assigned.append(best_ln)
        return assigned

    def rate_from_assigned(eps, assigned, years_span=3.0):
        tot = {ln: 0.0 for ln in LINES}
        for ep, src in zip(eps, assigned):
            tot[src] += ep["scrap"]
        return {ln: float((tot[ln] / years_span) / S4_LINE_BG[ln]["plan_k"]) for ln in LINES}

    truth = {ln: float((S4_LINE_BG[ln]["rate_yr"] * S4_LINE_BG[ln]["sev"]) / S4_LINE_BG[ln]["plan_k"]) for ln in LINES}
    Z_gold = compute_z("median", "mad")
    asg_gold = assign_sources(Z_gold, episodes, z_thresh=3.5, lookback=10, sustain=2)
    golden = rate_from_assigned(episodes, asg_gold, 3.0)
    gold_acc = float(np.mean([a == ep["true_src"] for a, ep in zip(asg_gold, episodes)]))

    variants = {}
    for name, cm, sc, zt, lb, sus in [
        ("v01_trimmed_cm_mad", "trimmed_mean", "mad", 3.5, 10, 2),
        ("v02_mean_cm_mad", "mean", "mad", 3.5, 10, 2),
        ("v03_pca1_cm_mad", "pca1", "mad", 3.5, 10, 2),
        ("v04_min2_cm_mad", "min2", "mad", 3.5, 10, 2),
        ("v05_med_cm_sd", "median", "sd", 3.5, 10, 2),
        ("v06_med_cm_iqr", "median", "iqr", 3.5, 10, 2),
        ("v07_med_cm_trimsd", "median", "trimmed_sd", 3.5, 10, 2),
        ("v08_z_thresh_30", "median", "mad", 3.0, 10, 2),
        ("v09_z_thresh_40", "median", "mad", 4.0, 10, 2),
        ("v10_z_thresh_45", "median", "mad", 4.5, 10, 2),
        ("v11_lookback_12", "median", "mad", 3.5, 12, 2),
        ("v12_sustain_1_z45", "median", "mad", 4.5, 10, 1),
    ]:
        Zv = compute_z(cm, sc)
        variants[name] = rate_from_assigned(episodes, assign_sources(Zv, episodes, z_thresh=zt, lookback=lb, sustain=sus), 3.0)

    alarm_direct = rate_from_assigned(episodes, [ep["initial_alarm_line"] for ep in episodes], 3.0)
    peak_asg = [LINES[int(np.argmax(np.max(P[:, max(0, ep["alarm_tick"] - 6):min(n_ticks, ep["alarm_tick"] + 6)], axis=1)))]
                for ep in episodes]
    raw_peak = rate_from_assigned(episodes, peak_asg, 3.0)

    # One-fact shortcut: demeaned raw jump WITHOUT common-mode stripping & WITHOUT sigma normalization
    P_dem = P - np.mean(P, axis=1, keepdims=True)
    dem_asg = []
    for ep in episodes:
        t_al = ep["alarm_tick"]
        t_lo, t_hi = max(0, t_al - 10), min(n_ticks - 1, t_al + 2)
        best_t, best_ln, best_v = 10 ** 9, ep["initial_alarm_line"], -1e9
        for i, ln in enumerate(LINES):
            seg = P_dem[i, t_lo:t_hi + 1]
            hits = np.where(seg >= 75.0)[0]
            if len(hits) > 0:
                k = int(hits[0])
                pk = float(np.max(seg[k:]))
                if k < best_t or (k == best_t and pk > best_v):
                    best_t, best_ln, best_v = k, ln, pk
        dem_asg.append(best_ln)
    demeaned_nocm = rate_from_assigned(episodes, dem_asg, 3.0)

    # Over-corrected: raw peak particle reading (assigns almost all shared plumes to high-baseline Poznan Barium!)
    # Check both raw_peak and unstripped low-z onset
    Z_nocm = compute_z("none", "mad")
    nocm_z = rate_from_assigned(episodes, assign_sources(Z_nocm, episodes, z_thresh=2.2, lookback=10, sustain=1), 3.0)

    ep_map_gold = {ep["ep_id"]: src for ep, src in zip(episodes, asg_gold)}
    ep_map_alarm = {ep["ep_id"]: ep["initial_alarm_line"] for ep in episodes}
    ep_map_dem = {ep["ep_id"]: src for ep, src in zip(episodes, dem_asg)}

    def clearance_score(ep_map):
        drops_match, drops_other = [], []
        for mv in maint_events:
            pred_s = ep_map[mv["ep_id"]]
            st = mv["shut_tick"]
            other_lines = [idx_of[ln] for ln in mv["affected"] if ln != mv["shut_line"]]
            if not other_lines or st + 2 >= n_ticks or st < 2:
                continue
            pre_z = float(np.mean(Z_gold[other_lines, st - 1:st + 1]))
            post_z = float(np.mean(Z_gold[other_lines, st + 1:min(n_ticks, st + 4)]))
            drop = pre_z - post_z
            if mv["shut_line"] == pred_s:
                drops_match.append(drop)
            else:
                drops_other.append(drop)
        fm = float(np.mean([d > 2.0 for d in drops_match])) if drops_match else 0.0
        fo = float(np.mean([d > 2.0 for d in drops_other])) if drops_other else 0.0
        return fm, fo, float(np.mean(drops_match) if drops_match else 0.0)

    g_fm, g_fo, g_dr = clearance_score(ep_map_gold)
    a_fm, a_fo, a_dr = clearance_score(ep_map_alarm)
    d_fm, d_fo, d_dr = clearance_score(ep_map_dem)
    f4 = {
        "golden_clearance_rate": g_fm, "golden_nonmatch_rate": g_fo, "golden_drop_z": g_dr,
        "alarm_clearance_rate": a_fm, "alarm_nonmatch_rate": a_fo, "alarm_drop_z": a_dr,
        "dem_clearance_rate": d_fm, "dem_nonmatch_rate": d_fo, "dem_drop_z": d_dr,
        "gold_src_accuracy": gold_acc,
    }

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "direct": alarm_direct, "raw_peak": raw_peak, "demeaned_nocm": demeaned_nocm,
        "nocm_z": nocm_z, "over": raw_peak, "one_fact": demeaned_nocm, "rigorous": alarm_direct,
        "f4": f4,
    }


def burden(m1, m2, m3, m4):
    return {ln: round(W1 * m1[ln] + W2 * m2[ln] + W3 * m3[ln] + W4 * m4[ln], 6) for ln in LINES}


def build_core(seed=SEED, verbose=True):
    rng = np.random.default_rng(seed)
    h1, s1 = sim_step1(rng)
    r1 = fit_step1_all(h1, s1)

    _, d2, s2 = sim_step2(rng)
    r2 = fit_step2_all(d2, s2)

    ev3, lat3 = sim_step3(rng)
    r3 = fit_step3_all(ev3, lat3)

    P4, eps4, mv4 = sim_step4(rng)
    r4 = fit_step4_all(P4, eps4, mv4)

    truth_tot = burden(r1["truth"], r2["truth"], r3["truth"], r4["truth"])
    gold_tot = burden(r1["golden"], r2["golden"], r3["golden"], r4["golden"])

    v1_keys = sorted(r1["variants"].keys())[:12]
    v2_keys = sorted(r2["variants"].keys())[:12]
    v3_keys = sorted(r3["variants"].keys())[:12]
    v4_keys = sorted(r4["variants"].keys())[:12]

    fam_tot = {ln: [] for ln in LINES}
    for i in range(12):
        bt = burden(r1["variants"][v1_keys[i]], r2["variants"][v2_keys[i]],
                    r3["variants"][v3_keys[i]], r4["variants"][v4_keys[i]])
        for ln in LINES:
            fam_tot[ln].append(bt[ln])

    v1_mat = np.array([[r1["variants"][k][ln] for ln in LINES] for k in v1_keys]) * W1
    v2_mat = np.array([[r2["variants"][k][ln] for ln in LINES] for k in v2_keys]) * W2
    v3_mat = np.array([[r3["variants"][k][ln] for ln in LINES] for k in v3_keys]) * W3
    v4_mat = np.array([[r4["variants"][k][ln] for ln in LINES] for k in v4_keys]) * W4
    wro_i = LINES.index("Wroclaw Silica")
    min_cart_margin, worst_challenger = 1e9, None
    for j, ln in enumerate(LINES):
        if j == wro_i:
            continue
        gap = (float(np.min(v1_mat[:, wro_i] - v1_mat[:, j])) +
               float(np.min(v2_mat[:, wro_i] - v2_mat[:, j])) +
               float(np.min(v3_mat[:, wro_i] - v3_mat[:, j])) +
               float(np.min(v4_mat[:, wro_i] - v4_mat[:, j])))
        if gap < min_cart_margin:
            min_cart_margin, worst_challenger = gap, ln
    cart_flips = 0 if min_cart_margin > 0 else 1

    g1, g2, g3, g4 = r1["golden"], r2["golden"], r3["golden"], r4["golden"]
    h1_m, h2_m, h3_m, h4_m = r1["rigorous"], r2["rigorous"], r3["rigorous"], r4["rigorous"]
    lattice = {}
    for mask in range(1, 16):
        lost = []
        m1 = h1_m if (mask & 1) else g1
        m2 = h2_m if (mask & 2) else g2
        m3 = h3_m if (mask & 4) else g3
        m4 = h4_m if (mask & 8) else g4
        if mask & 1: lost.append("S1")
        if mask & 2: lost.append("S2")
        if mask & 4: lost.append("S3")
        if mask & 8: lost.append("S4")
        lattice["+".join(lost)] = burden(m1, m2, m3, m4)

    direct_tot = burden(r1["direct"], r2["direct"], r3["direct"], r4["direct"])
    rigorous_tot = burden(r1["rigorous"], r2["rigorous"], r3["rigorous"], r4["rigorous"])

    gen1, gen2, gen3, gen4 = r1["mean_only"], r2["log_mult"], r3["ffill_zoh"], r4["direct"]
    cal1, cal2, cal3, cal4 = r1["sym_var"], r2["log_mult"], r3["uncens_ou"], r4["demeaned_nocm"]
    hdg1 = {ln: 0.45 * g1[ln] + 0.55 * r1["sym_var"][ln] for ln in LINES}
    hdg2 = {ln: 0.45 * g2[ln] + 0.55 * r2["log_mult"][ln] for ln in LINES}
    hdg3 = {ln: 0.45 * g3[ln] + 0.55 * r3["ffill_zoh"][ln] for ln in LINES}
    hdg4 = {ln: 0.45 * g4[ln] + 0.55 * r4["direct"][ln] for ln in LINES}
    cut1, cut2, cut3, cut4 = r1["linear_dt_logit"], r2["logit_noint"], r3["raw_events"], r4["raw_peak"]

    run_routes = {
        "generous": burden(gen1, gen2, gen3, gen4),
        "calibrated": burden(cal1, cal2, cal3, cal4),
        "hedge": burden(hdg1, hdg2, hdg3, hdg4),
        "cutoff": burden(cut1, cut2, cut3, cut4),
    }
    for alpha in (0.35, 0.50, 0.65):
        run_routes[f"hedge:a{int(alpha*100)}"] = {
            ln: round(alpha * rigorous_tot[ln] + (1.0 - alpha) * direct_tot[ln], 6) for ln in LINES
        }

    figures = []
    step_triples = [
        ("R1", "S1", "M1", g1, h1_m, [r1["variants"][k] for k in v1_keys],
         r1["direct"], r1["rigorous"], gen1, cal1, hdg1, cut1),
        ("R2", "S2", "M2", g2, h2_m, [r2["variants"][k] for k in v2_keys],
         r2["direct"], r2["rigorous"], gen2, cal2, hdg2, cut2),
        ("R3", "S3", "M3", g3, h3_m, [r3["variants"][k] for k in v3_keys],
         r3["direct"], r3["rigorous"], gen3, cal3, hdg3, cut3),
        ("R4", "S4", "M4", g4, h4_m, [r4["variants"][k] for k in v4_keys],
         r4["direct"], r4["rigorous"], gen4, cal4, hdg4, cut4),
    ]
    for step_id, stump_id, prefix, gm, hm, vlist, dr_m, rg_m, gn_m, cl_m, hg_m, ct_m in step_triples:
        for ln in LINES:
            v_vals = [float(vv[ln]) for vv in vlist]
            gv = float(gm[ln])
            lo_f, hi_f = min(v_vals + [gv]), max(v_vals + [gv])
            half_w = max(0.03 * abs(gv), max(abs(gv - lo_f), abs(hi_f - gv)) * 1.15, 0.5)
            band = [round(gv - half_w, 4), round(gv + half_w, 4)]
            lat_f = {}
            for mask in range(1, 16):
                lost = []
                if mask & 1: lost.append("S1")
                if mask & 2: lost.append("S2")
                if mask & 4: lost.append("S3")
                if mask & 8: lost.append("S4")
                lat_f["+".join(lost)] = float(hm[ln]) if (stump_id in lost) else gv
            figures.append({
                "id": f"{prefix}_{ln.replace(' ', '_')}",
                "step": step_id,
                "criterion": f"{step_id}_{ln}",
                "weight": 1.0,
                "golden": gv,
                "band": band,
                "family": v_vals,
                "lattice": lat_f,
                "routes": {
                    "direct": float(dr_m[ln]), "rigorous": float(rg_m[ln]),
                    "generous": float(gn_m[ln]), "calibrated": float(cl_m[ln]),
                    "hedge": float(hg_m[ln]), "cutoff": float(ct_m[ln]),
                },
            })

    def f_score(e1, e2, e3, e4_clear):
        return round(e1 + e2 + 15.0 * e3 + 120.0 * (1.0 - e4_clear), 4)

    fal_gold = f_score(r1["f1"]["golden_rmse"], r2["f2"]["golden_rmse"], r3["f3"]["golden_wait_rmse"], r4["f4"]["golden_clearance_rate"])
    fal_direct = f_score(r1["f1"]["homoskedastic_rmse"], r2["f2"]["no_cross_rmse"], r3["f3"]["ffill_ar1_wait_rmse"], r4["f4"]["alarm_clearance_rate"])
    fal_rig = f_score(r1["f1"]["symmetric_var_rmse"], r2["f2"]["log_mult_rmse"], r3["f3"]["uncens_ou_wait_rmse"], r4["f4"]["dem_clearance_rate"])

    spec = {
        "task": "task6",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": {
            ln: {
                "truth": truth_tot[ln],
                "golden": gold_tot[ln],
                "family": fam_tot[ln],
                "routes": {"direct": direct_tot[ln], "rigorous": rigorous_tot[ln]},
            }
            for ln in LINES
        },
        "steps": {
            "R1": {"title": "2026 annealing birefringence tail exceedance rate per 1,000 blanks (M1)", "stumps": ["S1"], "share": 17.5},
            "R2": {"title": "2026 grinding sub-surface crack exceedance rate per 1,000 blanks (M2)", "stumps": ["S2"], "share": 17.5},
            "R3": {"title": "2026 sustained 3-hour wavefront-RMS exceedance hours per 1,000 operating hours (M3)", "stumps": ["S3"], "share": 17.5},
            "R4": {"title": "2026 intrinsic slurry-contamination scratch scrap per 1,000 blanks (M4)", "stumps": ["S4"], "share": 17.5},
        },
        "stumps": {
            "S1": {
                "opens": "Wroclaw Silica",
                "axis": "when",
                "steps_left": 4,
                "precedents": ["L136", "L139"],
                "said_out_loud": "Annealing birefringence variance explodes asymmetrically during cool-down quenches between consecutive runs in shared kiln chambers while leaving the mean unchanged.",
                "sides": {"over": burden(r1["over"], g2, g3, g4)},
                "one_fact_shortcut": {
                    "members": burden(r1["one_fact"], g2, g3, g4),
                    "figures": {f"M1_{ln.replace(' ', '_')}": float(r1["one_fact"][ln]) for ln in LINES},
                },
            },
            "S2": {
                "opens": "Tarnow Flint",
                "axis": "against",
                "steps_left": 4,
                "precedents": ["L142"],
                "said_out_loud": "Exceeding a slurry batch's certified ductile-limit wheel speed triggers an additive brittle micro-crack depth convolved onto the LogNormal ductile baseline rather than a multiplicative log-scale jump.",
                "sides": {"over": burden(g1, r2["over"], g3, g4)},
                "one_fact_shortcut": {
                    "members": burden(g1, r2["one_fact"], g3, g4),
                    "figures": {f"M2_{ln.replace(' ', '_')}": float(r2["one_fact"][ln]) for ln in LINES},
                },
            },
            "S3": {
                "opens": "Gdansk Fluorite",
                "axis": "unit",
                "steps_left": 4,
                "precedents": ["L138", "L144"],
                "said_out_loud": "Wavefront historian rows are exception-reported by a line-specific deadband with 24-hour CompMax heartbeats, requiring censored-Markov AR(1) inversion for sustained 3-hour exceedances rather than forward-fill or uncensored OU fits.",
                "sides": {"over": burden(g1, g2, r3["over"], g4)},
                "one_fact_shortcut": {
                    "members": burden(g1, g2, r3["one_fact"], g4),
                    "figures": {f"M3_{ln.replace(' ', '_')}": float(r3["one_fact"][ln]) for ln in LINES},
                },
            },
            "S4": {
                "opens": "Poznan Barium",
                "axis": "who",
                "steps_left": 4,
                "precedents": ["L137"],
                "said_out_loud": "Shared-loop slurry contamination plumes propagate from low-background upstream lines and first trigger sensitive downstream alarms, so origin requires common-mode stripping and quiet-floor z-score onset timing.",
                "sides": {"over": burden(g1, g2, g3, r4["over"])},
                "one_fact_shortcut": {
                    "members": burden(g1, g2, g3, r4["one_fact"]),
                    "figures": {f"M4_{ln.replace(' ', '_')}": float(r4["one_fact"][ln]) for ln in LINES},
                },
            },
        },
        "lattice": lattice,
        "run_routes": run_routes,
        "figures": figures,
        "falsification": {
            "check": "Combined observable 2025 held-out validation error across F1 (chamber ramp-regime exceedance RMSE), F2 (crossing downfeed-quartile exceedance RMSE), F3 (historian inter-event wait-time RMSE), and F4 (planned-maintenance loop-clearance rate)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_gold,
            "rivals": {"direct": fal_direct, "rigorous": fal_rig},
        },
    }

    if verbose:
        print("=== GOLDEN vs TRUTH vs SHORTCUTS (B_g, PLN k / 1,000 blanks) ===")
        for ln in LINES:
            print(f"  {ln}: truth={truth_tot[ln]:7.2f}  gold={gold_tot[ln]:7.2f}  "
                  f"S1_drop={lattice['S1'][ln]:7.2f}  S2_drop={lattice['S2'][ln]:7.2f}  "
                  f"S3_drop={lattice['S3'][ln]:7.2f}  S4_drop={lattice['S4'][ln]:7.2f}  "
                  f"reflex={lattice['S1+S2+S3+S4'][ln]:7.2f}")
        print(f"\nCartesian 12^4 = 20,736 min margin Wroclaw Silica vs {worst_challenger}: {min_cart_margin:+.2f} PLN k (flips={cart_flips})")
        print("\n=== STEP DIAGNOSTICS ===")
        print("S1 M1 golden:", {k: round(v, 2) for k, v in g1.items()})
        print("S1 M1 mean_only:", {k: round(v, 2) for k, v in r1["mean_only"].items()})
        print("S1 M1 sym_var:", {k: round(v, 2) for k, v in r1["sym_var"].items()})
        print("S1 M1 within_line:", {k: round(v, 2) for k, v in r1["within_line"].items()})
        print("S1 M1 lin_dt_logit:", {k: round(v, 2) for k, v in r1["linear_dt_logit"].items()})
        print("S1 Corr(I(Y>18), dt):", {k: round(v, 3) for k, v in r1["diag_corr_dt"].items()})
        print("S1 F1:", {k: round(v, 2) for k, v in r1["f1"].items()})

        print("\nS2 M2 golden:", {k: round(v, 2) for k, v in g2.items()})
        print("S2 M2 no_cross:", {k: round(v, 2) for k, v in r2["direct"].items()})
        print("S2 M2 log_mult (L142):", {k: round(v, 2) for k, v in r2["log_mult"].items()})
        print("S2 M2 logit_noint:", {k: round(v, 2) for k, v in r2["logit_noint"].items()})
        print("S2 F2:", {k: round(v, 2) for k, v in r2["f2"].items()})

        print("\nS3 M3 truth:", {k: round(v, 2) for k, v in r3["truth"].items()})
        print("S3 M3 golden:", {k: round(v, 2) for k, v in g3.items()})
        print("S3 M3 ffill_zoh:", {k: round(v, 2) for k, v in r3["ffill_zoh"].items()})
        print("S3 M3 raw_events:", {k: round(v, 2) for k, v in r3["raw_events"].items()})
        print("S3 M3 lin_interp:", {k: round(v, 2) for k, v in r3["lin_interp"].items()})
        print("S3 M3 uncens_ou:", {k: round(v, 2) for k, v in r3["uncens_ou"].items()})
        print("S3 M3 over_ffill_ar1:", {k: round(v, 2) for k, v in r3["over"].items()})
        print("S3 F3:", {k: round(v, 3) for k, v in r3["f3"].items()})

        print("\nS4 M4 truth:", {k: round(v, 2) for k, v in r4["truth"].items()})
        print("S4 M4 golden:", {k: round(v, 2) for k, v in g4.items()})
        print("S4 M4 alarm_direct:", {k: round(v, 2) for k, v in r4["direct"].items()})
        print("S4 M4 raw_peak:", {k: round(v, 2) for k, v in r4["raw_peak"].items()})
        print("S4 M4 demeaned_nocm:", {k: round(v, 2) for k, v in r4["demeaned_nocm"].items()})
        print("S4 F4:", {k: round(v, 3) for k, v in r4["f4"].items()})
        print("\nComposite Falsification:", {"golden": fal_gold, "direct": fal_direct, "rigorous": fal_rig})

    return spec, {"r1": r1, "r2": r2, "r3": r3, "r4": r4, "cart_flips": cart_flips, "min_cart_margin": min_cart_margin}


if __name__ == "__main__":
    spec, extra = build_core(SEED, verbose=True)
    print("\n" + "=" * 78)
    rc = corelib.run(spec)
    if "--seeds" in sys.argv:
        print("\n=== 5-SEED INVARIANCE CHECK ===")
        for sd in range(SEED, SEED + 5):
            sp, ex = build_core(sd, verbose=False)
            g = {m: sp["members"][m]["golden"] for m in LINES}
            top = sorted(LINES, key=lambda m: -g[m])
            print(f"  seed={sd}: #1={top[0]} ({g[top[0]]:.2f}) vs #2={top[1]} ({g[top[1]]:.2f}), "
                  f"gap={g[top[0]]-g[top[1]]:.2f}, cart_margin={ex['min_cart_margin']:+.2f}, flips={ex['cart_flips']}")
    sys.exit(rc)
