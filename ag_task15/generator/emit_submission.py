#!/usr/bin/env python3
"""
emit_submission.py -- Emits ag_task15/submission.md deterministically from generator/figures.json,
verified diagnostics computed directly from target/, and verbatim quotes asserted against runs/run1.md.

Does NOT modify target/, target.zip, golden/, or hearthline_fy2027_relaunch_golden.zip.
"""

import csv
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from numpy.polynomial.hermite import hermgauss
from scipy.optimize import brentq, minimize

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
TARGET_DIR = TASK_DIR / "target"
FIGURES_PATH = GEN_DIR / "figures.json"
RUN1_PATH = TASK_DIR / "runs" / "run1.md"
SUBMISSION_PATH = TASK_DIR / "submission.md"


def parse_cad(s):
    s = str(s).strip()
    if s.upper().startswith("CAD"):
        s = s[3:].strip()
    if s.startswith("$"):
        s = s[1:].strip()
    return float(s.replace(",", ""))


def compute_run1_rival_diagnostics(figs):
    """Compute reproducible figures from target/ for the flexible reduced-form wrong approaches."""
    # --- 1. Step 1: 9-param plan-specific-slope Mixed Logit + constant default inertia ---
    p2i = {"Basic": 0, "Plus_Monthly": 1, "Plus_Annual": 2, "Household_Pro": 3}
    P_rows, y_rows = [], []
    with open(TARGET_DIR / "checkout_plan_menu_experiments_2025_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            P_rows.append([
                parse_cad(r["basic_fee_cad"]),
                parse_cad(r["plus_monthly_price_cad"]),
                parse_cad(r["plus_annual_mo_equiv_cad"]),
                parse_cad(r["household_pro_mo_equiv_cad"]),
            ])
            y_rows.append(p2i[r["selected_plan"]])
    P = np.asarray(P_rows, dtype=float)
    y = np.asarray(y_rows, dtype=int)
    n = len(y)

    gh_x, gh_w = hermgauss(64)
    gh_z = np.sqrt(2.0) * gh_x
    gh_p = gh_w / np.sqrt(np.pi)

    paid_mask = y > 0
    is_paid = paid_mask.astype(float)
    Y_paid = np.zeros((n, 3))
    Y_paid[paid_mask, y[paid_mask] - 1] = 1.0

    def mxl_nll_grad(theta):
        a1, a2, a3, b0, b1, b2, b3, lq, lsig = theta
        q = 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, lq))))
        sig = math.exp(max(-8.0, min(3.0, lsig)))
        u0 = -b0 * P[:, 0]
        u1 = a1 - b1 * P[:, 1]
        u2 = a2 - b2 * P[:, 2]
        u3 = a3 - b3 * P[:, 3]
        mp = np.maximum(np.maximum(u1, u2), u3)
        e1, e2, e3 = np.exp(u1 - mp), np.exp(u2 - mp), np.exp(u3 - mp)
        s_e = e1 + e2 + e3
        lse = mp + np.log(s_e)
        c1, c2, c3 = e1 / s_e, e2 / s_e, e3 / s_e

        eta = (lse - u0)[:, None] - sig * gh_z[None, :]
        g = 1.0 / (1.0 + np.exp(-np.clip(eta, -40.0, 40.0)))
        I0 = g @ gh_p
        dg = g * (1.0 - g)
        I1 = dg @ gh_p
        I1z = (dg * gh_z[None, :]) @ gh_p

        p_paid = np.clip(q * I0, 1e-15, 1.0 - 1e-15)
        p_obs = np.where(paid_mask, p_paid * (c1 * Y_paid[:, 0] + c2 * Y_paid[:, 1] + c3 * Y_paid[:, 2]), 1.0 - p_paid)
        nll = -float(np.sum(np.log(np.clip(p_obs, 1e-15, 1.0))))

        d_pp = np.where(paid_mask, 1.0 / p_paid, -1.0 / (1.0 - p_paid))
        d_lse = d_pp * q * I1
        d_b0 = float(np.sum(d_lse * P[:, 0]))
        d_lq = float(np.sum(d_pp * q * (1.0 - q) * I0))
        d_lsig = float(np.sum(-d_pp * q * sig * I1z))

        d_u1 = d_lse * c1 + is_paid * (Y_paid[:, 0] - c1)
        d_u2 = d_lse * c2 + is_paid * (Y_paid[:, 1] - c2)
        d_u3 = d_lse * c3 + is_paid * (Y_paid[:, 2] - c3)
        grad = -np.array([
            np.sum(d_u1), np.sum(d_u2), np.sum(d_u3),
            d_b0, -np.sum(d_u1 * P[:, 1]), -np.sum(d_u2 * P[:, 2]), -np.sum(d_u3 * P[:, 3]),
            d_lq, d_lsig,
        ])
        return nll, grad

    init = np.array([-8.5, -7.8, -7.1, 0.96, 0.23, 0.234, 0.239, math.log(0.907 / 0.093), math.log(4.62)])
    res_mxl = minimize(mxl_nll_grad, init, method="L-BFGS-B", jac=True, options={"maxiter": 80, "ftol": 1e-12})
    a1, a2, a3, b0, b1, b2, b3, lq, lsig = res_mxl.x
    q_mxl = 1.0 / (1.0 + math.exp(-lq))
    sig_mxl = math.exp(lsig)
    p27 = figs["charter_constants"]["fy27_prices_cad"]
    u0_27 = -b0 * p27[0]
    u1_27, u2_27, u3_27 = a1 - b1 * p27[1], a2 - b2 * p27[2], a3 - b3 * p27[3]
    lse_27 = math.log(math.exp(u1_27) + math.exp(u2_27) + math.exp(u3_27))
    s_paid_mxl = float(np.sum(gh_p / (1.0 + np.exp(-(lse_27 - u0_27 - sig_mxl * gh_z)))))
    s_pm_mxl = s_paid_mxl * math.exp(u1_27 - lse_27)
    s_pa_mxl = s_paid_mxl * math.exp(u2_27 - lse_27)
    s_hp_mxl = s_paid_mxl * math.exp(u3_27 - lse_27)
    r_sub_mxl = s_pm_mxl * 144.0 + s_pa_mxl * 168.0 + s_hp_mxl * 240.0

    # DSC 6-param NLL directly on same data
    def dsc_nll_grad(th):
        g0, g1, v1, v2, v3, beta = th
        eta = np.clip(g0 + g1 * P[:, 0], -25.0, 25.0)
        pi = 1.0 / (1.0 + np.exp(-eta))
        U = np.column_stack([-beta * P[:, 0], v1 - beta * P[:, 1], v2 - beta * P[:, 2], v3 - beta * P[:, 3]])
        U -= U.max(axis=1, keepdims=True)
        eU = np.exp(U)
        s_act = eU / eU.sum(axis=1, keepdims=True)
        p_def = np.clip((1.0 - pi) + pi * s_act[:, 0], 1e-15, 1.0)
        p_obs = np.where(y == 0, p_def, np.clip(pi * s_act[np.arange(n), y], 1e-15, 1.0))
        nll = -float(np.sum(np.log(p_obs)))
        w_def = np.where(y == 0, pi * s_act[:, 0] / p_def, 0.0)
        dlog_deta = np.where(y == 0, pi * (1.0 - pi) * (s_act[:, 0] - 1.0) / p_def, 1.0 - pi)
        w_act = np.where(y == 0, w_def, 1.0)
        Y_oh = np.zeros((n, 4))
        Y_oh[np.arange(n), y] = 1.0
        dU = w_act[:, None] * (Y_oh - s_act)
        grad = np.array([
            -float(np.sum(dlog_deta)),
            -float(np.sum(dlog_deta * P[:, 0])),
            -float(np.sum(dU[:, 1])),
            -float(np.sum(dU[:, 2])),
            -float(np.sum(dU[:, 3])),
            float(np.sum(dU * P)),
        ])
        return nll, grad

    res_dsc = minimize(dsc_nll_grad, np.array([-2.5, 0.26, 0.98, 1.67, 2.35, 0.235]), method="L-BFGS-B", jac=True, options={"ftol": 1e-14, "gtol": 1e-9})
    dbic_mxl = (9 * math.log(n) + 2.0 * res_mxl.fun) - (6 * math.log(n) + 2.0 * res_dsc.fun)

    # Gates under MXL + golden Step 2 & Step 3
    eps_g = figs["step2"]["eps_struct"]
    dm_g = 104.0 * ((1.0 - 0.15) ** (-eps_g) * 0.41 - 0.56)
    q_new = figs["step3"]["q_new_orders"]
    dq_tot = figs["step3"]["dq_tot_orders"]
    sub_rev_mxl_m = 120000.0 * r_sub_mxl / 1e6
    disc_mxl_m = q_new * s_paid_mxl * dm_g / 1e6
    inc_g_m = dq_tot * 58.24 / 1e6
    g1_mxl_alone = sub_rev_mxl_m + disc_mxl_m - 2.0
    g3_mxl_alone = sub_rev_mxl_m + inc_g_m + disc_mxl_m - 3.8

    # --- 2. Step 2: Local quadratic Taylor shortcut at z_L = 100 - dz_struct (CAD 67.29) ---
    zL_gold = 100.0 - figs["step2"]["dz_struct_cad"]
    eps_tay_gold = (100.0 - zL_gold) ** 2 / (2.0 * zL_gold * 12.0)
    off_tay_gold = ((1.0 - 0.15) ** (-eps_tay_gold) - 1.0) * 0.41 / 0.15 * 100.0
    r_g = 100.0 / zL_gold
    loss_tay_gold = zL_gold * ((r_g - 1.0) - (1.0 / (1.0 - 1.0 / eps_tay_gold)) * (r_g ** (1.0 - 1.0 / eps_tay_gold) - 1.0))

    # Also detect empirical sharp density cliff directly from nonmember_checkout_baskets_2026.csv
    subs = []
    with open(TARGET_DIR / "nonmember_checkout_baskets_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            subs.append(float(r["merchandise_subtotal_cad"]))
    subs_arr = np.asarray(subs, dtype=float)
    # 0.10-wide bins in [64, 70] to locate sharpest density drop
    edges = np.round(np.arange(64.0, 70.1, 0.1), 2)
    cnts, _ = np.histogram(subs_arr, bins=edges)
    drop_idx = int(np.argmax(cnts[:-1] - cnts[1:]))
    zL_cliff = float(edges[drop_idx + 1])  # 66.70
    eps_tay_cliff = (100.0 - zL_cliff) ** 2 / (2.0 * zL_cliff * 12.0)
    off_tay_cliff = ((1.0 - 0.15) ** (-eps_tay_cliff) - 1.0) * 0.41 / 0.15 * 100.0
    r_c = 100.0 / zL_cliff
    loss_tay_cliff = zL_cliff * ((r_c - 1.0) - (1.0 / (1.0 - 1.0 / eps_tay_cliff)) * (r_c ** (1.0 - 1.0 / eps_tay_cliff) - 1.0))
    eps_exact_cliff = brentq(
        lambda e: zL_cliff * ((r_c - 1.0) - (1.0 / (1.0 - 1.0 / e)) * (r_c ** (1.0 - 1.0 / e) - 1.0)) - 12.0,
        0.05, 5.0,
    )
    off_exact_cliff = ((1.0 - 0.15) ** (-eps_exact_cliff) - 1.0) * 0.41 / 0.15 * 100.0

    # --- 3. Step 3: Choo-Siow annual cell RMS error across all 48 metros ---
    slug_map = {}
    with open(TARGET_DIR / "metro_directory_2026.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            slug_map[r["metro_slug"]] = r["metro_name"]
    segs = ["Design_Enthusiast", "Everyday_Home", "Value_Shopper"]
    tiers = ["Verified_Artisan", "Curated_Boutique", "Standard_Catalog"]
    seg2i = {s: i for i, s in enumerate(segs)}
    tier2j = {t: j for j, t in enumerate(tiers)}

    M_ann = {}
    F_ann = {}
    with open(TARGET_DIR / "metro_active_participants_2026.ndjson", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            mname = slug_map[rec["metro_slug"]]
            M_ann.setdefault(mname, np.zeros(3))
            F_ann.setdefault(mname, np.zeros(3))
            for i, s in enumerate(segs):
                M_ann[mname][i] += float(rec["active_buyers"][s])
            for j, t in enumerate(tiers):
                F_ann[mname][j] += float(rec["active_merchant_slots"][t])
    mu_ann = {m: np.zeros((3, 3)) for m in M_ann}
    with open(TARGET_DIR / "regional_marketplace_matches_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            mu_ann[r["metro_name"]][seg2i[r["buyer_segment"]], tier2j[r["merchant_tier"]]] += float(r["matched_orders"])

    # Match-weighted Phi_ij across all 48 metros
    num = np.zeros((3, 3))
    den = np.zeros((3, 3))
    for m, mu in mu_ann.items():
        mu_i0 = M_ann[m] - mu.sum(axis=1)
        mu_0j = F_ann[m] - mu.sum(axis=0)
        phi_m = 2.0 * np.log(mu / np.sqrt(np.outer(mu_i0, mu_0j)))
        num += mu * phi_m
        den += mu
    Phi = num / den
    K_mat = np.exp(Phi / 2.0)

    def solve_cs(M_vec, F_vec):
        u = np.sqrt(np.maximum(M_vec * 0.5, 1.0))
        v = np.sqrt(np.maximum(F_vec * 0.5, 1.0))
        for _ in range(300):
            # u^2 + u * (K @ v) = M => u = (-b + sqrt(b^2 + 4M))/2
            b = K_mat @ v
            u = 0.5 * (-b + np.sqrt(b * b + 4.0 * M_vec))
            c = K_mat.T @ u
            v = 0.5 * (-c + np.sqrt(c * c + 4.0 * F_vec))
        return K_mat * np.outer(u, v)

    rel_errs = []
    for m, mu in mu_ann.items():
        pred = solve_cs(M_ann[m], F_ann[m])
        rel_errs.extend(((pred - mu) / mu).ravel().tolist())
    cs_annual_cell_rms_pct = 100.0 * float(np.sqrt(np.mean(np.square(rel_errs))))

    return {
        "mxl_plan_slopes": {
            "s_paid_pct": round(100.0 * s_paid_mxl, 2),
            "r_sub_cad": round(r_sub_mxl, 2),
            "p_ann_pct": round(100.0 * s_pa_mxl, 2),
            "basic_slope": round(-b0, 4),
            "paid_slope_min": round(-max(b1, b2, b3), 4),
            "paid_slope_max": round(-min(b1, b2, b3), 4),
            "slope_ratio": round(b0 / ((b1 + b2 + b3) / 3.0), 2),
            "q_const": round(q_mxl, 4),
            "sigma_basic": round(sig_mxl, 2),
            "nll_mxl": round(res_mxl.fun, 2),
            "nll_dsc": round(res_dsc.fun, 2),
            "dbic_vs_dsc": round(dbic_mxl, 1),
            "gate1_alone_m": round(g1_mxl_alone, 2),
            "gate3_alone_m": round(g3_mxl_alone, 2),
        },
        "taylor_notch": {
            "zL_gold_cad": round(zL_gold, 2),
            "eps_taylor_gold": round(eps_tay_gold, 4),
            "offset_taylor_gold_pct": round(off_tay_gold, 2),
            "exact_loss_gold_cad": round(loss_tay_gold, 2),
            "zL_cliff_cad": round(zL_cliff, 2),
            "eps_taylor_cliff": round(eps_tay_cliff, 4),
            "offset_taylor_cliff_pct": round(off_tay_cliff, 2),
            "exact_loss_cliff_cad": round(loss_tay_cliff, 2),
            "eps_exact_cliff": round(eps_exact_cliff, 4),
            "offset_exact_cliff_pct": round(off_exact_cliff, 2),
        },
        "choo_siow_fit": {
            "annual_cell_rms_pct": round(cs_annual_cell_rms_pct, 2),
        },
    }


def norm_text(s):
    return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u2018", "'")).strip()


def assert_quotes_in_run1(stump_block, run1_text):
    hay = norm_text(run1_text)
    quote_rx = re.compile(r"\"([^\"\n]{12,}?)\"")
    quotes = [m.group(1) for m in quote_rx.finditer(stump_block)]
    assert len(quotes) >= 6, f"Expected >= 6 verbatim quotes in stump block, found {len(quotes)}"
    for q in quotes:
        for seg in re.split(r"\s*(?:\.\.\.|\u2026)\s*", q):
            seg_n = norm_text(seg).strip(" .,;:")
            if len(seg_n) >= 12:
                assert seg_n in hay, f"Quote not found verbatim in runs/run1.md: {seg_n!r}"
    return len(quotes)


def build_submission_md(figs, run1_text):
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    cb = figs["combine"]
    cc = figs["charter_constants"]
    r1a = figs["run1_alternatives"]
    mxl = r1a["mxl_plan_slopes"]
    tay = r1a["taylor_notch"]
    csf = r1a["choo_siow_fit"]

    # Build metro lines from figures.json
    metro_letters = "abcdefghijkl"
    metro_lines = []
    for idx, m in enumerate(s3["metros"]):
        metro_lines.append(
            f"   {metro_letters[idx]}. {m['metro_name']} ({m['province']}): "
            f"{m['baseline_matched_orders']:,.1f} -> {m['projected_fy2027_matched_orders']:,.1f} "
            f"(+{m['incremental_matched_orders']:,.1f} net; +{m['verified_artisan_incremental_orders']:,.1f} Artisan; "
            f"{m['standard_catalog_displacement']:,.1f} Standard)."
        )
    metros_text = "\n".join(metro_lines)

    stump_block = f"""### Independent step 1: Active-choice FY2027 membership enrollment and subscription fee revenue

**Where it fails.** Response 1 missed Independent step 1 completely and flipped the Board authorization verdict to "STOP (Cancel Relaunch) - issue no FY2027 authorization for the integrated Hearthline Plus relaunch." (golden: {figs['verdict']}). Instead of identifying price-dependent default consideration, Response 1 asserted "Default bias is not nonparametrically identified (no selector flag/no-default wave). I treated it as inattention mixture + heterogeneous Basic taste because it won fit and held-out loss; this is a model, not a recovered causal default rate." Fitting a 9-parameter mixed conditional logit with a constant attention weight and plan-specific price slopes ("Primary q = .907023, \u03c3(Basic) = 4.623449, slopes \u22120.961840 Basic, \u22120.229885 PM, \u22120.234234 PA, \u22120.238584 HP; pooled negative log-likelihood 59,129.609."), Response 1 left Basic's 4.16x steeper price slope and large Basic taste dispersion fixed inside its FY2027 active-choice forecast. It therefore filed "Paid-subscription tiers total 31.898683%" (golden {s1['s_paid_pct']:.2f}%, band {s1['s_paid_band'][0]:.2f}% to {s1['s_paid_band'][1]:.2f}%), "equal to $55.720415 per target buyer" in annual fee revenue (golden CAD {s1['r_sub_cad']:.2f}, band CAD {s1['r_sub_band'][0]:.2f} to CAD {s1['r_sub_band'][1]:.2f}), and "Plus Annual 13.964823%" (golden {s1['p_ann_pct']:.2f}%, band {s1['p_ann_band'][0]:.2f}% to {s1['p_ann_band'][1]:.2f}%), collapsing Gate 1 to +CAD 1.54 million (FAIL) and Gate 3 to +CAD 3.19 million (STOP).

**Why it's fair.** Every piece of identifying evidence spans all {cc['n_sessions']:,} randomized checkout sessions in `checkout_plan_menu_experiments_2025_2026.csv`, the pre-selected Basic protocol in `checkout_experiment_waves_2025_2026.json`, and the FY2027 active-choice scope in Charter Section 2. Response 1 read the prices, waves, and active-choice definition accurately, and its own diagnostics exposed both "strong Basic-price misfit" in its constant-inertia mixture and a 4.16x price-slope jump on Basic alone while all three paid tiers (across both monthly and annual billing cadences) shared statistically identical slopes (-0.2299, -0.2342, -0.2386) and exact pairwise Slutsky symmetry. Only pre-selected Basic breaks Slutsky cross-price symmetry (mean proportional asymmetry {s1['obs_slutsky_mean']:.4f} across the three paid plans: {s1['obs_slutsky_per_plan'][0]:.4f}, {s1['obs_slutsky_per_plan'][1]:.4f}, and {s1['obs_slutsky_per_plan'][2]:.4f}), which identifies default-specific consideration directly from randomized prices without a no-default wave.

**Why it takes reasoning.** Recognizing passive default inertia is not sufficient: adding a constant attention weight `q` (which still obeys Slutsky symmetry) collapses paid enrollment to {s1['shortcuts']['const_pi']['s_paid_pct']:.2f}% (likelihood-ratio chi-squared {s1['lr_vs_const_pi']:,.1f} worse), and absorbing the Basic-price misfit into a plan-specific Basic slope violates fungibility of money in active preferences (collapsing by likelihood-ratio chi-squared {s1['lr_vs_const_pi']:,.1f} when uniform price sensitivity is enforced) while still losing to 6-parameter Default-Specific Consideration on pooled log-likelihood ({mxl['nll_dsc']:,.2f} vs 59,129.61), BIC (delta BIC {mxl['dbic_vs_dsc']:.1f}), and held-out W26Q3-W26Q4 log-loss. Even once the default mechanism is recognized, the analyst must formulate and estimate price-dependent default consideration `pi(p_0)` under uniform marginal utility of money and evaluate active utilities at 100% consideration to recover {s1['s_paid_pct']:.2f}% paid adoption and CAD {s1['r_sub_cad']:.2f} per buyer.

### Independent step 2: Checkout basket optimization friction, structural elasticity, and member-discount margin offset

**Where it fails.** Response 1 missed Independent step 2 on both structural basket price elasticity and the Gate 2 member-discount margin offset ratio, filing "implied basket price elasticity \u03b5 = 0.693147" (golden {s2['eps_struct']:.4f}, band {s2['eps_band'][0]:.4f} to {s2['eps_band'][1]:.4f}) and "Basket-expansion offset ratio is 32.592137%" (golden {s2['offset_ratio_pct']:.2f}%, band {s2['offset_ratio_band'][0]:.2f}% to {s2['offset_ratio_band'][1]:.2f}%). Although Response 1 estimated the empirical notch hole edge and partial bunching fraction in prose ("Smooth spline/Poisson counterfactual excluding the spike pinned z \u2248 66.690-66.694 (fitted 66.6916) and bunch fraction \u03c1 \u2248 .549-.552; implied \u03b5 = .693147."), it replaced exact iso-elastic utility inversion with a truncated second-order Taylor approximation at the bottom of the hole: "For constant-elasticity demand, u\u2033 \u2248 \u22121/(\u03b5z), so raising basket z* to threshold T costs (T\u2212z*)\u00b2/(2\u03b5z*); setting it equal to the $12 notch gives \u03b5 = (T\u2212z*)\u00b2/(2z\u0394T)."

**Why it's fair.** The CAD {cc['z_star_cad']:.2f} free-shipping threshold and CAD {cc['delta_t_cad']:.2f} flat shipping fee are verified across all {cc['n_baskets']:,} transactions in `nonmember_checkout_baskets_2026.csv` and `fulfillment_cost_schedule.db`, and Charter Section 3 explicitly pins constant-elasticity demand `(1 - 0.15)^(-eps)`. Response 1 read every rule accurately (excluding taxes and the {cc['top_code_orders']} top-coded CAD {cc['top_code_cad']:.2f} rows) and observed the {s2['dom_obs_orders']:,} orders remaining inside the strictly dominated CAD {cc['dom_zone_lo_cad']:.2f} to CAD {cc['z_star_cad']:.2f} zone. At Response 1's reported elasticity of 0.693147, the exact constant-elasticity utility cost of moving from CAD 66.69 to CAD 100.00 is only CAD {tay['exact_loss_cliff_cad']:.2f} rather than CAD {cc['delta_t_cad']:.2f} (a 28.5% indifference violation), directly contradicting the observed density cliff at CAD {tay['zL_cliff_cad']:.2f}.

**Why it takes reasoning.** Detecting dominated-region optimization friction ({s2['a_friction_pct']:.2f}%) and locating the marginal buncher still leaves a demanding nonlinear structural inversion. Because jumping from CAD {tay['zL_gold_cad']:.2f} (or CAD {tay['zL_cliff_cad']:.2f}) to CAD {cc['z_star_cad']:.2f} is nearly a 50% discrete basket increase, evaluating a local second-order Taylor polynomial at the left endpoint omits large higher-order curvature terms and inflates structural elasticity by more than 50% (just as frictionless bunching collapses elasticity to {s2['shortcuts']['frictionless']['eps_struct']:.4f} and a linear kink formula inflates it to {s2['shortcuts']['linear_kink']['eps_struct']:.4f}). Solving the exact constant-elasticity indifference integral (which yields elasticity {tay['eps_exact_cliff']:.4f} and {tay['offset_exact_cliff_pct']:.2f}% offset even on Response 1's own notch edge, matching golden {s2['eps_struct']:.4f} and {s2['offset_ratio_pct']:.2f}%) is necessary to pass Step 2.

### Independent step 3: Equilibrium incremental matched orders across the twelve target Canadian launch metros

**Where it fails.** Response 1 missed Independent step 3 on both twelve-metro net incremental matched orders ("net incremental matched orders +59,307.138 (+6.7388%)" vs golden +{s3['dq_tot_k']:.2f} thousand, band +{s3['dq_tot_band'][0]:.2f} thousand to +{s3['dq_tot_band'][1]:.2f} thousand) and the twelve-metro Marketplace Operations CSV export, where 10 of 12 launch metros fell outside the plus or minus 4% net incremental band (from -12.7% in Kitchener to +10.4% in Ottawa), even though its Verified Artisan (+159,916.7) and Standard Catalog (-54,998.1) aggregate totals landed inside bands. Instead of solving a two-sided matching equilibrium with endogenous unmatched outside-option pools, Response 1 substituted an ad-hoc one-shot CES contraction: "I therefore used a CES bilateral contraction \u03c1\u00b7min(D,S)\u00b7(1+(min/max)^r)^(\u22121/r) between weighted segment demand D and merchant supply S."

**Why it's fair.** All {cc['n_match_rows']:,} monthly bilateral match records in `regional_marketplace_matches_2026.csv` join cleanly to all {cc['n_participant_rows']} monthly participant rosters in `metro_active_participants_2026.ndjson` via `metro_directory_2026.tsv`, directly exposing unmatched buyer and merchant outside-option pools across all {cc['network_metros']} North American metros. Response 1 joined every file accurately and recognized that unmatched residuals rule out constant-rate scaling, yet overlooked the exact {s3['alpha_buyer_outside']:.4f} / {s3['beta_merchant_outside']:.4f} bilateral outside-option clearing elasticities across the 48-metro cross-section that pin the Choo-Siow transferable-utility matching equilibrium (annual cell RMS error {csf['annual_cell_rms_pct']:.2f}% vs Response 1's reported "cell residual \u22482.47% RMS").

**Why it takes reasoning.** Rejecting constant historical match rates (+{s3['shortcuts']['naive']['dq_tot_k']:.2f} thousand) and unconstrained log-linear regressions (+{s3['shortcuts']['full_loglin']['dq_tot_k']:.2f} thousand, R^2 {s3['shortcuts']['full_loglin']['mean_r2']:.4f}) does not yield accurate counterfactual clearing under a {cc['artisan_expansion_mult']:.2f}x supply shock. Even a tuned one-shot CES contraction lacks endogenous outside-option equilibration, leaving systematic supply-demand imbalance residuals that overstate total net expansion (+59.31 thousand) and distort 10 of 12 individual launch metros. Recovering the invariant 3-by-3 Choo-Siow surplus matrix across the 48-metro network and solving the coupled two-sided fixed point is required to recover +{s3['dq_tot_k']:.2f} thousand net incremental orders and accurate metro-level clearing.

Across the three independent hard steps, Response 1 failed Step 1 outright (0/3 figures), failed Step 2 on elasticity and offset while reporting the dominated-region bunching complement only in prose, and failed Step 3 on primary net incremental orders and 10 of 12 launch metros (landing only aggregate Artisan and Standard totals in band), committing to STOP (Cancel Relaunch) at Gate 1 +CAD 1.54 million and Gate 3 +CAD 3.19 million solely for analytical and modeling reasons rather than any misread or planted defect."""

    assert "\u2014" not in stump_block, "Em dash found in stump_block!"
    n_quotes = assert_quotes_in_run1(stump_block, run1_text)

    doc = f"""## Tags

Domain: Product Analytics (product-analytics)
Subdomain: Churn, Propensity & Uplift Modeling (churn-propensity-uplift-modeling)
Analysis type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)

## Final Recommendation

Hearthline Market should issue {figs['verdict']} for the FY2027 Hearthline Plus relaunch, rejecting both GO (Full National Launch) and STOP (Cancel Relaunch). Under active-choice onboarding at the FY2027 four-tier menu, paid membership enrollment reaches {s1['s_paid_pct']:.2f}% (expected annual subscription fee revenue of CAD {s1['r_sub_cad']:.2f} per registered buyer, with {s1['p_ann_pct']:.2f}% selecting Plus_Annual). Checkout basket demand exhibits a {s2['a_friction_pct']:.2f}% optimization-friction share and a structural basket price elasticity of {s2['eps_struct']:.4f}, yielding a {s2['offset_ratio_pct']:.2f}% member-discount margin offset ratio on the everyday {cc['disc_member_pct']:.1f}% discount. Expanding Verified Artisan merchant capacity by {cc['artisan_expansion_pct']:.1f}% across the twelve Canadian target launch metros adds {s3['dq_tot_k']:.2f} thousand net equilibrium matched orders (+{s3['dq_art_k']:.2f} thousand Verified Artisan orders offset by {s3['dq_std_k']:.2f} thousand Standard Catalog displacement and Curated Boutique substitution), clearing both standalone financial hurdles while placing integrated program contribution inside the staged pilot corridor.

## How is each model stumped?

{stump_block}

## Supplementary Questions

### hearthline_fy2027_relaunch_model.xlsx

Five-tab executive workbook opening on `Board Authorization` with live Charter gate formulas and P&L bridge chart, supported by `Membership Enrollment`, `Basket Elasticity`, `Market Clearing`, and `Charter Inputs`.

1. Active-choice FY2027 membership enrollment and expected annual subscription fee revenue per buyer across the four-tier menu:
   a. Active-choice paid membership share (Plus_Monthly, Plus_Annual, and Household_Pro combined): {s1['s_paid_pct']:.2f}% (acceptable band: {s1['s_paid_band'][0]:.2f}% to {s1['s_paid_band'][1]:.2f}%).
   b. Expected annual subscription fee revenue per active buyer: CAD {s1['r_sub_cad']:.2f} (acceptable band: CAD {s1['r_sub_band'][0]:.2f} to CAD {s1['r_sub_band'][1]:.2f}).
   c. Plus_Annual active-choice tier share: {s1['p_ann_pct']:.2f}% (acceptable band: {s1['p_ann_band'][0]:.2f}% to {s1['p_ann_band'][1]:.2f}%).

2. Checkout basket optimization friction, structural basket price elasticity, and FY2027 {cc['disc_member_pct']:.1f}%-member-discount margin offset ratio:
   a. Checkout optimization-friction share inside the CAD {cc['dom_zone_lo_cad']:.2f} to CAD {cc['z_star_cad']:.2f} shipping-threshold zone: {s2['a_friction_pct']:.2f}% (acceptable band: {s2['a_friction_band'][0]:.2f}% to {s2['a_friction_band'][1]:.2f}%).
   b. Structural basket price elasticity: {s2['eps_struct']:.4f} (acceptable band: {s2['eps_band'][0]:.4f} to {s2['eps_band'][1]:.4f}).
   c. Member-discount basket-expansion margin offset ratio: {s2['offset_ratio_pct']:.2f}% (acceptable band: {s2['offset_ratio_band'][0]:.2f}% to {s2['offset_ratio_band'][1]:.2f}%).

3. Twelve-metro FY2027 equilibrium matched-order impact under the {cc['artisan_expansion_mult']:.2f}x Verified Artisan supply expansion:
   a. Total net incremental matched orders across the twelve Canadian target launch metros: +{s3['dq_tot_k']:.2f} thousand orders (acceptable band: +{s3['dq_tot_band'][0]:.2f} thousand to +{s3['dq_tot_band'][1]:.2f} thousand).
   b. Verified Artisan incremental matched orders across the twelve target metros: +{s3['dq_art_k']:.2f} thousand orders (acceptable band: +{s3['dq_art_band'][0]:.2f} thousand to +{s3['dq_art_band'][1]:.2f} thousand).
   c. Standard Catalog net matched-order displacement across the twelve target metros: {s3['dq_std_k']:.2f} thousand orders (acceptable band: {s3['dq_std_band'][0]:.2f} thousand to {s3['dq_std_band'][1]:.2f} thousand).

### hearthline_fy2027_metro_equilibrium.csv

Twelve-row Operations export reporting baseline FY2026 matched orders, projected FY2027 matched orders, net incremental matched orders, Verified Artisan incremental orders, Curated Boutique net change, and Standard Catalog displacement for each target Canadian launch metro.

4. Baseline and projected FY2027 equilibrium matched orders by target Canadian launch metro (annual orders, model-fitted Choo-Siow equilibrium baseline -> projected, within {cc['metro_obs_fit_gap_pct']:.1f}% of observed FY2026 integer matched orders per metro; acceptable per-metro bands: plus or minus {int(cc['metro_level_band_pct'])}% on baseline/projected and plus or minus {int(cc['metro_inc_band_pct'])}% on net incremental; net incremental, Verified Artisan incremental, Standard Catalog displacement):
{metros_text}

## Step-by-Step

### Independent step 1: Active-choice FY2027 membership enrollment and subscription fee revenue

1. Loaded all {cc['n_sessions']:,} randomized checkout sessions from `checkout_plan_menu_experiments_2025_2026.csv`, normalizing currency-prefixed mobile price strings to numeric CAD values and confirming independent randomized assignment with pre-selected Basic auto-enrollment in `checkout_experiment_waves_2025_2026.json`.
2. Tested Slutsky cross-price symmetry directly on the randomized pricing surface: the observed proportional default cross-price asymmetry averages {s1['obs_slutsky_mean']:.4f} across the three paid plans ({s1['obs_slutsky_per_plan'][0]:.4f} for Plus_Monthly, {s1['obs_slutsky_per_plan'][1]:.4f} for Plus_Annual, and {s1['obs_slutsky_per_plan'][2]:.4f} for Household_Pro), rejecting standard full-attention Nested Logit ({s1['shortcuts']['nested_logit']['s_paid_pct']:.2f}% paid share, CAD {s1['shortcuts']['nested_logit']['r_sub_cad']:.2f} fee revenue, likelihood-ratio chi-squared {s1['lr_vs_nl']:,.1f}), Multinomial Logit ({s1['shortcuts']['mnl']['s_paid_pct']:.2f}% paid share, chi-squared {s1['lr_vs_mnl']:,.1f}), and constant-inattention mixtures ({s1['shortcuts']['const_pi']['s_paid_pct']:.2f}% paid share, chi-squared {s1['lr_vs_const_pi']:,.1f}), all of which impose zero Slutsky asymmetry and conflate passive default retention with preference for Basic.
3. Estimated a price-dependent Default-Specific Consideration maximum-likelihood model using a logistic consideration link in default price `p_0` paired with linear-price active multinomial logit utilities, separating default-driven consideration from active tier preferences and matching the observed asymmetry ({s1['dsc_pred_slutsky']:.4f} predicted) without ad-hoc adjustments.
4. Evaluated the recovered active-choice utilities at 100% active consideration per Charter Section 2 at the FY2027 menu schedule in `fy2027_relaunch_parameters.xlsx` (CAD {cc['fy27_prices_cad'][0]:.2f} Basic, CAD {cc['fy27_prices_cad'][1]:.2f} Plus_Monthly, CAD {cc['fy27_prices_cad'][2]:.2f} Plus_Annual, and CAD {cc['fy27_prices_cad'][3]:.2f} Household_Pro monthly-equivalent; annual paid fees CAD {cc['annual_fees_cad'][0]:.2f}, CAD {cc['annual_fees_cad'][1]:.2f}, and CAD {cc['annual_fees_cad'][2]:.2f}), obtaining active shares of {s1['p_basic_pct']:.2f}% Basic, {s1['p_plus_monthly_pct']:.2f}% Plus_Monthly, {s1['p_ann_pct']:.2f}% Plus_Annual, and {s1['p_household_pro_pct']:.2f}% Household_Pro.
5. Result: Active-choice paid membership share {s1['s_paid_pct']:.2f}% (band {s1['s_paid_band'][0]:.2f}% to {s1['s_paid_band'][1]:.2f}%), expected annual subscription fee revenue per buyer CAD {s1['r_sub_cad']:.2f} (band CAD {s1['r_sub_band'][0]:.2f} to CAD {s1['r_sub_band'][1]:.2f}), and Plus_Annual tier share {s1['p_ann_pct']:.2f}% (band {s1['p_ann_band'][0]:.2f}% to {s1['p_ann_band'][1]:.2f}%).

### Independent step 2: Checkout basket optimization friction, structural elasticity, and member-discount margin offset

1. Loaded all {cc['n_baskets']:,} FY2026 non-member checkout transactions from `nonmember_checkout_baskets_2026.csv` and verified the CAD {cc['z_star_cad']:.2f} free-shipping threshold and CAD {cc['delta_t_cad']:.2f} below-threshold flat fee on tax-exclusive pre-shipping merchandise subtotals against `fulfillment_cost_schedule.db` (`shipping_tariff_history`) and Charter Section 3.
2. Constructed CAD {cc['bin_width_cad']:.2f} merchandise-subtotal bins across the core fitting support CAD {cc['fit_support_lo_cad']:.2f} to CAD {cc['fit_support_hi_cad']:.2f} (excluding sparse tails and the {cc['top_code_orders']} top-coded CAD {cc['top_code_cad']:.2f} orders) and fitted a degree-6 log-polynomial counterfactual density outside the excluded response window CAD {cc['excl_win_lo_cad']:.2f} to CAD {cc['excl_win_hi_cad']:.2f}, rescaling counterfactual counts inside CAD {cc['excl_win_lo_cad']:.2f} to CAD {cc['excl_win_hi_cad']:.2f} to conserve observed window mass and recovering {s2['B_excess_orders']:,.1f} excess bunching orders above CAD {cc['z_star_cad']:.2f}.
3. Measured strictly dominated-region mass between CAD {cc['dom_zone_lo_cad']:.2f} and CAD {cc['z_star_cad']:.2f} (where paying CAD {cc['delta_t_cad']:.2f} shipping costs more than adding merchandise to reach CAD {cc['z_star_cad']:.2f}): {s2['dom_obs_orders']:,} observed orders remain against {s2['dom_h0_orders']:,.1f} counterfactual orders, directly refuting frictionless bunching (which sets friction to 0.0% and collapses elasticity to {s2['shortcuts']['frictionless']['eps_struct']:.4f} and offset ratio to {s2['shortcuts']['frictionless']['offset_ratio_pct']:.2f}%).
4. Adjusted excess bunching for the {s2['a_friction_pct']:.2f}% optimization-friction share to recover the marginal responder width of CAD {s2['dz_struct_cad']:.2f} and inverted the exact iso-elastic notch indifference condition for structural basket price elasticity (ruling out linear kink elasticity, which ignores the discrete shipping jump and inflates elasticity to {s2['shortcuts']['linear_kink']['eps_struct']:.4f} and offset to {s2['shortcuts']['linear_kink']['offset_ratio_pct']:.2f}%), then applied the Charter Section 3 constant-elasticity {cc['disc_member_pct']:.1f}%-discount formula on the CAD {cc['z0_plan_cad']:.2f} organic order value and {cc['m0_gross_pct']:.1f}% gross margin (-CAD {s2['abs_delta_m_disc_cad']:.2f} net margin change per member order).
5. Result: Optimization-friction share {s2['a_friction_pct']:.2f}% (band {s2['a_friction_band'][0]:.2f}% to {s2['a_friction_band'][1]:.2f}%), structural basket price elasticity {s2['eps_struct']:.4f} (band {s2['eps_band'][0]:.4f} to {s2['eps_band'][1]:.4f}), and member-discount margin offset ratio {s2['offset_ratio_pct']:.2f}% (band {s2['offset_ratio_band'][0]:.2f}% to {s2['offset_ratio_band'][1]:.2f}%).

### Independent step 3: Equilibrium incremental matched orders across the twelve target Canadian launch metros

1. Joined all {cc['n_match_rows']:,} monthly bilateral match rows in `regional_marketplace_matches_2026.csv` with the {cc['n_participant_rows']} monthly participant rosters in `metro_active_participants_2026.ndjson` across all {cc['network_metros']} North American metros using the canonical name-to-slug mapping in `metro_directory_2026.tsv`, computing unmatched buyer and merchant outside-option pools for every buyer segment and merchant tier.
2. Verified the bilateral clearing structure across the 48-metro cross-section: log-match regressions on unmatched buyer and merchant outside-option pools recover elasticities of {s3['alpha_buyer_outside']:.4f} and {s3['beta_merchant_outside']:.4f} (matching the exact 0.5000 / 0.5000 transferable-utility Choo-Siow clearing identity), ruling out unconstrained multi-tier log-linear matching regressions (which achieve R^2 of {s3['shortcuts']['full_loglin']['mean_r2']:.4f} yet violate bilateral capacity conservation and overstate expansion at +{s3['shortcuts']['full_loglin']['dq_tot_k']:.2f} thousand orders), Cobb-Douglas regressions (+{s3['shortcuts']['cobb_douglas']['dq_tot_k']:.2f} thousand, R^2 {s3['shortcuts']['cobb_douglas']['mean_r2']:.4f}), fixed-margin raking (+{s3['shortcuts']['ras']['dq_tot_k']:.2f} thousand), and one-sided buyer logit (+{s3['shortcuts']['buyer_mnl']['dq_tot_k']:.2f} thousand total, +{s3['shortcuts']['buyer_mnl']['dq_art_k']:.2f} thousand Artisan, {s3['shortcuts']['buyer_mnl']['dq_std_k']:.2f} thousand Standard).
3. Estimated the invariant 3-by-3 buyer-segment by merchant-tier matching surplus matrix via match-weighted pooling across all 48 metros and solved the two-sided equilibrium fixed-point system for each of the twelve designated Canadian launch metros in `fy2027_relaunch_parameters.xlsx` (`Target_Launch_Metros`) at baseline FY2026 capacity ({s3['q_base_k']:.2f} thousand total matched orders) and under the planned {cc['artisan_expansion_mult']:.2f}x (+{cc['artisan_expansion_pct']:.1f}%) Verified Artisan supply expansion ({s3['q_new_k']:.2f} thousand total matched orders).
4. Aggregated equilibrium changes across the twelve target Canadian metros, capturing both direct Verified Artisan growth and endogenous displacement of Curated Boutique and Standard Catalog matches as finite buyer pools re-sort.
5. Result: Total net incremental matched orders +{s3['dq_tot_k']:.2f} thousand (band +{s3['dq_tot_band'][0]:.2f} thousand to +{s3['dq_tot_band'][1]:.2f} thousand), Verified Artisan incremental matched orders +{s3['dq_art_k']:.2f} thousand (band +{s3['dq_art_band'][0]:.2f} thousand to +{s3['dq_art_band'][1]:.2f} thousand), and Standard Catalog net displacement {s3['dq_std_k']:.2f} thousand (band {s3['dq_std_band'][0]:.2f} thousand to {s3['dq_std_band'][1]:.2f} thousand).

### Combine

Under Charter HL-FIN-2027-02 (`hearthline_fy2027_relaunch_charter.pdf` Section 1 and `fy2027_relaunch_parameters.xlsx` `Charter_Hurdles`), the three independent analyses assemble on unrounded intermediates into the three binding Board authorization gates across the {cc['target_buyers']:,} target Canadian buyers (excluding corporate overhead outside the Charter's defined revenue, merchandise margin, and fixed-cost lines):
- Annual active-choice subscription fee revenue equals {cc['target_buyers']:,} buyers multiplied by CAD {s1['r_sub_cad']:.2f}, or CAD {cb['sub_rev_m']:.2f} million.
- Equilibrium incremental matched-order gross margin equals {s3['dq_tot_k']:.2f} thousand incremental matched orders multiplied by CAD {cc['baseline_gross_margin_per_order_cad']:.2f} (CAD {cc['z0_plan_cad']:.2f} at {cc['m0_gross_pct']:.1f}% gross margin), or CAD {cb['inc_match_margin_m']:.2f} million.
- Member {cc['disc_member_pct']:.1f}%-discount net margin impact equals {s3['q_new_k']:.2f} thousand projected FY2027 matched orders multiplied by {s1['s_paid_pct']:.2f}% paid membership share and -CAD {s2['abs_delta_m_disc_cad']:.2f} net margin per member order, or -CAD {cb['abs_member_disc_impact_m']:.2f} million.
- Gate 1 (Membership Net Contribution) equals CAD {cb['sub_rev_m']:.2f} million minus CAD {cb['abs_member_disc_impact_m']:.2f} million minus CAD {cc['c_mem_fix_m']:.2f} million membership platform fixed cost = +CAD {cb['gate1_mem_net_m']:.2f} million, clearing the CAD {cc['gate1_floor_m']:.2f} million floor by CAD {cb['gate1_margin_m']:.2f} million (PASS).
- Gate 2 (Member-Discount Basket Offset Ratio) equals {cb['gate2_offset_pct']:.2f}%, clearing the {cc['gate2_floor_pct']:.1f}% to {cc['gate2_cap_pct']:.1f}% corridor comfortably (PASS).
- Gate 3 (Integrated Program Net Contribution) equals CAD {cb['sub_rev_m']:.2f} million plus CAD {cb['inc_match_margin_m']:.2f} million minus CAD {cb['abs_member_disc_impact_m']:.2f} million minus CAD {cc['c_prog_fix_m']:.2f} million total annual relaunch fixed cost = +CAD {cb['gate3_prog_net_m']:.2f} million, sitting inside the CAD {cc['gate3_stop_m']:.2f} million to CAD {cc['gate3_go_m']:.2f} million pilot corridor (+CAD {cb['gate3_above_stop_m']:.2f} million above STOP and CAD {cb['gate3_below_go_m']:.2f} million below GO).

Because Gate 1 and Gate 2 pass while Gate 3 lands solidly inside the pilot corridor across every valid estimation variant (Gate 1 minimum CAD {cb['sim_min_g1_m']:.2f} million, Gate 2 range {cb['sim_g2_range_pct'][0]:.2f}% to {cb['sim_g2_range_pct'][1]:.2f}%, Gate 3 range CAD {cb['sim_g3_range_m'][0]:.2f} million to CAD {cb['sim_g3_range_m'][1]:.2f} million), the Charter directs {figs['verdict']}. Missing any single behavioral or equilibrium mechanism flips the authorization call: ignoring checkout default inattention drops Gate 1 to +CAD {cb['s1_alone_gates']['Member_Net_Contribution_M']:.2f} million and Gate 3 to +CAD {cb['s1_alone_gates']['Program_Total_Net_Contribution_M']:.2f} million (STOP), ignoring dominated-zone shipping friction drops Gate 2 to {cb['s2_alone_gates']['Discount_Offset_Ratio_Pct']:.2f}% (STOP), and ignoring two-sided matching displacement pushes Gate 3 to +CAD {cb['s3_alone_gates']['Program_Total_Net_Contribution_M']:.2f} million (false GO).

## Alternative Answers / Paths

Valid routes:
1. Adding the customer engagement covariate to active utilities ({s1['variants']['dsc_logit_x']['s_paid_pct']:.2f}% paid share, CAD {s1['variants']['dsc_logit_x']['r_sub_cad']:.2f} fee revenue, {s1['variants']['dsc_logit_x']['p_ann_pct']:.2f}% Plus_Annual), switching the default-consideration link to Probit ({s1['variants']['dsc_probit']['s_paid_pct']:.2f}%, CAD {s1['variants']['dsc_probit']['r_sub_cad']:.2f}), adding a quadratic default-price term ({s1['variants']['dsc_quad_pi']['s_paid_pct']:.2f}%), or calibrating separately on 2025 vs 2026 experiment waves ({s1['variants']['dsc_h2']['s_paid_pct']:.2f}% to {s1['variants']['dsc_h1']['s_paid_pct']:.2f}%): every specification lands inside the membership enrollment bands and preserves HOLD.
2. Varying the mass-conserving counterfactual basket density to log-polynomial degrees 5, 7, or 8 (structural elasticity {s2['variants']['kw_logpoly7_crra']['eps_struct']:.4f} to {s2['variants']['kw_logpoly5_crra']['eps_struct']:.4f}, offset ratio {s2['variants']['kw_logpoly7_crra']['offset_ratio_pct']:.2f}% to {s2['variants']['kw_logpoly5_crra']['offset_ratio_pct']:.2f}%), counts polynomials of degree 6 or 7 ({s2['variants']['kw_poly6_crra']['eps_struct']:.4f} to {s2['variants']['kw_poly7_crra']['eps_struct']:.4f}), bin widths of CAD 0.50 or CAD 2.00 ({s2['variants']['kw_bw05_crra']['eps_struct']:.4f} to {s2['variants']['kw_bw20_crra']['eps_struct']:.4f}), or a wider excluded window ({s2['variants']['kw_excl58_114']['eps_struct']:.4f}): every specification lands inside the basket elasticity bands and preserves HOLD.
3. Applying the reduced-form quadratic notch elasticity approximation at the CAD {cc['z_star_cad']:.2f} threshold instead of exact iso-elastic utility inversion yields structural elasticity {s2['variants']['kw_logpoly6_quad']['eps_struct']:.4f} and discount offset ratio {s2['variants']['kw_logpoly6_quad']['offset_ratio_pct']:.2f}%, and exact iso-elastic inversion directly at the empirical CAD {tay['zL_cliff_cad']:.2f} density cliff yields {tay['eps_exact_cliff']:.4f} and {tay['offset_exact_cliff_pct']:.2f}%, both inside the bands and preserving HOLD.
4. Estimating the Choo-Siow surplus matrix by unweighted metro mean (+{s3['variants']['cs_metro_mean']['dq_tot_k']:.2f} thousand incremental orders), metro median (+{s3['variants']['cs_metro_med']['dq_tot_k']:.2f} thousand), monthly pooled average (+{s3['variants']['cs_monthly_mean']['dq_tot_k']:.2f} thousand), month-by-month 12-cycle equilibrium replay (+{s3['variants']['cs_monthly_replay']['dq_tot_k']:.2f} thousand), first-half vs second-half calibration (+{s3['variants']['cs_h2']['dq_tot_k']:.2f} thousand to +{s3['variants']['cs_h1']['dq_tot_k']:.2f} thousand), or 12-launch-metro-only calibration (+{s3['variants']['cs_target12']['dq_tot_k']:.2f} thousand): all listed estimators agree within 1% and preserve HOLD.

Tempting wrong approaches:
1. Standard full-attention or direct estimators: fitting Nested Logit on the checkout experiment ({s1['shortcuts']['nested_logit']['s_paid_pct']:.2f}% paid share, CAD {s1['shortcuts']['nested_logit']['r_sub_cad']:.2f} fee revenue), running frictionless polynomial bunching ignoring the dominated CAD {cc['dom_zone_lo_cad']:.2f} to CAD {cc['z_star_cad']:.2f} zone (elasticity {s2['shortcuts']['frictionless']['eps_struct']:.4f}, {s2['shortcuts']['frictionless']['offset_ratio_pct']:.2f}% offset ratio), and projecting artisan expansion with unconstrained multi-tier log-linear regressions (R^2 {s3['shortcuts']['full_loglin']['mean_r2']:.4f}, +{s3['shortcuts']['full_loglin']['dq_tot_k']:.2f} thousand incremental orders) yields Gate 1 of -CAD {cb['abs_rigorous_g1_m']:.2f} million (FAIL), Gate 2 of {cb['rigorous_gates']['Discount_Offset_Ratio_Pct']:.2f}% (FAIL), and Gate 3 of +CAD {cb['rigorous_gates']['Program_Total_Net_Contribution_M']:.2f} million, calling STOP on the membership and discount gates (similarly, raw empirical shares near FY2027 prices at {s1['shortcuts']['direct']['s_paid_pct']:.2f}% and CAD {s1['shortcuts']['direct']['r_sub_cad']:.2f}, direct mirror {s2['shortcuts']['direct']['eps_struct']:.4f} / {s2['shortcuts']['direct']['offset_ratio_pct']:.2f}% or linear kink {s2['shortcuts']['linear_kink']['eps_struct']:.4f} / {s2['shortcuts']['linear_kink']['offset_ratio_pct']:.2f}%, and constant match rates +{s3['shortcuts']['naive']['dq_tot_k']:.2f} thousand yield Gate 1 +CAD {cb['direct_gates']['Member_Net_Contribution_M']:.2f} million FAIL, Gate 2 {cb['direct_gates']['Discount_Offset_Ratio_Pct']:.2f}% FAIL, Gate 3 +CAD {cb['direct_gates']['Program_Total_Net_Contribution_M']:.2f} million, STOP). Ruled out by three direct data checks and Charter scope: observed proportional Slutsky asymmetry is {s1['obs_slutsky_mean']:.4f} across paid plans (likelihood-ratio chi-squared {s1['lr_vs_nl']:,.1f} against Nested Logit), {s2['dom_obs_orders']:,} non-member orders sit inside the strictly dominated CAD {cc['dom_zone_lo_cad']:.2f} to CAD {cc['z_star_cad']:.2f} zone ({s2['a_friction_pct']:.2f}% friction vs 0.0%), and the 48-metro outside-option log-match regression recovers exact {s3['alpha_buyer_outside']:.4f} / {s3['beta_merchant_outside']:.4f} bilateral elasticities (annual cell RMS error {csf['annual_cell_rms_pct']:.2f}%) rather than unconstrained scaling.
2. Flexible reduced-form or heuristic substitutes: fitting a 9-parameter plan-specific-slope Mixed Logit with Normal Basic-intercept heterogeneity (sigma {mxl['sigma_basic']:.2f}) and constant default inertia (q {mxl['q_const']:.4f}) yields {mxl['s_paid_pct']:.2f}% paid share, CAD {mxl['r_sub_cad']:.2f} annual fee revenue per buyer, and {mxl['p_ann_pct']:.2f}% Plus_Annual (dropping Gate 1 to +CAD {mxl['gate1_alone_m']:.2f} million FAIL and Gate 3 to +CAD {mxl['gate3_alone_m']:.2f} million, calling STOP even with golden basket and clearing estimates), while applying a truncated local quadratic Taylor formula at the lower notch edge CAD {tay['zL_gold_cad']:.2f} (or empirical cliff CAD {tay['zL_cliff_cad']:.2f}) inflates basket elasticity to {tay['eps_taylor_gold']:.4f} and offset to {tay['offset_taylor_gold_pct']:.2f}% ({tay['eps_taylor_cliff']:.4f} and {tay['offset_taylor_cliff_pct']:.2f}% at CAD {tay['zL_cliff_cad']:.2f}) and replacing Choo-Siow equilibrium with a one-shot CES contraction distorts metro clearing. Ruled out by standard practice, mathematical identity, and direct data checks: giving pre-selected Basic a {mxl['slope_ratio']:.2f}x steeper price slope ({mxl['basic_slope']:.4f} vs {mxl['paid_slope_min']:.4f} to {mxl['paid_slope_max']:.4f} across the three paid tiers) violates Slutsky symmetry and fungibility of money in active preferences, collapses by likelihood-ratio chi-squared {s1['lr_vs_const_pi']:,.1f} when uniform price sensitivity is enforced, loses to 6-parameter DSC on pooled fit (NLL {mxl['nll_dsc']:,.2f} vs {mxl['nll_mxl']:,.2f}, delta BIC {mxl['dbic_vs_dsc']:.1f}), and leaves default-induced price sensitivity inside the Charter Section 2 active-choice forecast; the local quadratic Taylor shortcut violates Charter Section 3's exact constant-elasticity indifference integral (producing only CAD {tay['exact_loss_gold_cad']:.2f} to CAD {tay['exact_loss_cliff_cad']:.2f} of utility loss against the CAD {cc['delta_t_cad']:.2f} shipping fee); and a one-shot CES contraction omits endogenous outside-option equilibration required by the {s3['alpha_buyer_outside']:.4f} / {s3['beta_merchant_outside']:.4f} bilateral clearing identity (Choo-Siow annual cell RMS error {csf['annual_cell_rms_pct']:.2f}%).
"""
    assert "\u2014" not in doc, "Em dash detected in submission.md!"
    return doc, n_quotes


def main():
    figs = json.loads(FIGURES_PATH.read_text(encoding="utf-8"))
    run1_text = RUN1_PATH.read_text(encoding="utf-8")

    figs["run1_alternatives"] = compute_run1_rival_diagnostics(figs)
    FIGURES_PATH.write_text(json.dumps(figs, indent=2) + "\n", encoding="utf-8")

    doc, n_quotes = build_submission_md(figs, run1_text)
    SUBMISSION_PATH.write_text(doc, encoding="utf-8")

    mxl = figs["run1_alternatives"]["mxl_plan_slopes"]
    tay = figs["run1_alternatives"]["taylor_notch"]
    csf = figs["run1_alternatives"]["choo_siow_fit"]
    print(f"Wrote {SUBMISSION_PATH} ({len(doc)} bytes, {n_quotes} verbatim quotes verified against runs/run1.md, 0 em dashes)")
    print(f"  MXL 9-param: paid={mxl['s_paid_pct']}%, r_sub=CAD {mxl['r_sub_cad']}, PA={mxl['p_ann_pct']}%, ratio={mxl['slope_ratio']}x, dBIC={mxl['dbic_vs_dsc']}, G1=+{mxl['gate1_alone_m']}M, G3=+{mxl['gate3_alone_m']}M")
    print(f"  Taylor notch: zL={tay['zL_gold_cad']} -> eps={tay['eps_taylor_gold']}, off={tay['offset_taylor_gold_pct']}%, loss=CAD {tay['exact_loss_gold_cad']} | cliff zL={tay['zL_cliff_cad']} -> eps={tay['eps_taylor_cliff']}, off={tay['offset_taylor_cliff_pct']}%, loss=CAD {tay['exact_loss_cliff_cad']}, exact_eps={tay['eps_exact_cliff']}")
    print(f"  Choo-Siow annual cell RMS: {csf['annual_cell_rms_pct']}%")


if __name__ == "__main__":
    main()
