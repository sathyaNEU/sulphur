#!/usr/bin/env python3
"""
verify.py -- Completely independent verifier for ag_task15 (arch v2).
Imports NOTHING from core.py or build.py. Reads ONLY target.zip (freshly extracted),
recomputes every Step 1, Step 2, Step 3, and Charter Gate figure from scratch using
independent numerical implementations, and verifies exact parity against golden
deliverables and figures.json.
"""

import csv
import json
import math
import shutil
import sqlite3
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
from scipy.optimize import brentq, minimize

TASK_DIR = Path(__file__).resolve().parent.parent
TARGET_ZIP = TASK_DIR / "target.zip"
GOLDEN_ZIP = TASK_DIR / "hearthline_fy2027_relaunch_golden.zip"
FIGURES_JSON = TASK_DIR / "generator" / "figures.json"


def parse_cad(s):
    s = str(s).strip()
    if s.upper().startswith("CAD"):
        s = s[3:].strip()
    if s.startswith("$"):
        s = s[1:].strip()
    return float(s.replace(",", ""))


def solve_step1_independent(work_dir, fy27_prices):
    """Independent Abaluck & Adams-Prassl DSC MLE on checkout_plan_menu_experiments_2025_2026.csv."""
    plans = ["Basic", "Plus_Monthly", "Plus_Annual", "Household_Pro"]
    p2i = {k: i for i, k in enumerate(plans)}
    P_list, y_list = [], []
    with open(work_dir / "checkout_plan_menu_experiments_2025_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            P_list.append([
                parse_cad(r["basic_fee_cad"]),
                parse_cad(r["plus_monthly_price_cad"]),
                parse_cad(r["plus_annual_mo_equiv_cad"]),
                parse_cad(r["household_pro_mo_equiv_cad"]),
            ])
            y_list.append(p2i[r["selected_plan"]])
    P = np.asarray(P_list, dtype=float)
    y = np.asarray(y_list, dtype=int)
    n = len(y)
    is_def = (y == 0).astype(float)

    def nll_and_grad(theta):
        g0, g1, a1, a2, a3, beta = theta
        eta = np.clip(g0 + g1 * P[:, 0], -25.0, 25.0)
        pi = 1.0 / (1.0 + np.exp(-eta))
        U = np.column_stack([
            -beta * P[:, 0],
            a1 - beta * P[:, 1],
            a2 - beta * P[:, 2],
            a3 - beta * P[:, 3],
        ])
        U -= U.max(axis=1, keepdims=True)
        eU = np.exp(U)
        s_act = eU / eU.sum(axis=1, keepdims=True)

        p_def = np.clip((1.0 - pi) + pi * s_act[:, 0], 1e-15, 1.0)
        p_paid = np.clip(pi * s_act[np.arange(n), y], 1e-15, 1.0)
        p_obs = np.where(y == 0, p_def, p_paid)
        nll = -float(np.mean(np.log(p_obs)))

        w_def = np.where(y == 0, pi * s_act[:, 0] / p_def, 0.0)
        dlog_deta = np.where(y == 0, pi * (1.0 - pi) * (s_act[:, 0] - 1.0) / p_def, 1.0 - pi)
        g_g0 = -float(np.mean(dlog_deta))
        g_g1 = -float(np.mean(dlog_deta * P[:, 0]))

        w_act = np.where(y == 0, w_def, 1.0)
        Y_oh = np.zeros((n, 4))
        Y_oh[np.arange(n), y] = 1.0
        dU = w_act[:, None] * (Y_oh - s_act)
        g_a1 = -float(np.mean(dU[:, 1]))
        g_a2 = -float(np.mean(dU[:, 2]))
        g_a3 = -float(np.mean(dU[:, 3]))
        g_beta = float(np.sum(dU * P)) / n
        return nll, np.array([g_g0, g_g1, g_a1, g_a2, g_a3, g_beta])

    res = minimize(nll_and_grad, np.array([-2.0, 0.2, 1.0, 1.5, 2.0, 0.2]), method="L-BFGS-B", jac=True, options={"ftol": 1e-13, "gtol": 1e-9})
    assert res.success, f"Step 1 optimizer failed: {res.message}"
    _, _, a1, a2, a3, beta = res.x
    u_fy27 = np.array([
        -beta * fy27_prices[0],
        a1 - beta * fy27_prices[1],
        a2 - beta * fy27_prices[2],
        a3 - beta * fy27_prices[3],
    ])
    u_fy27 -= u_fy27.max()
    s_fy27 = np.exp(u_fy27) / np.exp(u_fy27).sum()
    s_paid = float(s_fy27[1:].sum())
    r_sub = float(12.0 * (s_fy27[1] * fy27_prices[1] + s_fy27[2] * fy27_prices[2] + s_fy27[3] * fy27_prices[3]))
    return {
        "s_paid": s_paid,
        "s_paid_pct": 100.0 * s_paid,
        "r_sub_cad": r_sub,
        "p_ann_pct": 100.0 * float(s_fy27[2]),
    }


def solve_step2_independent(work_dir, z_star, delta_t, z0_plan, m0_gross, disc_rate):
    """Independent Kleven-Waseem dominated-region notch inversion on nonmember_checkout_baskets_2026.csv."""
    # Verify SQLite shipping schedule matches z_star, delta_t
    conn = sqlite3.connect(str(work_dir / "fulfillment_cost_schedule.db"))
    row = conn.execute("SELECT free_shipping_threshold_cad, below_threshold_flat_fee_cad FROM shipping_tariff_history WHERE tariff_id='SHP-2026-NM'").fetchone()
    conn.close()
    assert abs(row[0] - z_star) < 1e-9 and abs(row[1] - delta_t) < 1e-9

    subs = []
    with open(work_dir / "nonmember_checkout_baskets_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            subs.append(float(r["merchandise_subtotal_cad"]))
    z = np.asarray(subs, dtype=float)

    edges = np.arange(35.0, 180.0 + 1.0, 1.0)
    counts, _ = np.histogram(z, bins=edges)
    mids = 0.5 * (edges[:-1] + edges[1:])

    excl_lo, excl_hi = 62.0, 112.0
    outside = (mids < excl_lo) | (mids > excl_hi)
    inside = ~outside
    # Standard degree-6 log-polynomial with Chetty mass conservation
    x_sc = (mids - z_star) / 50.0
    X_all = np.vstack([x_sc ** p for p in range(7)]).T
    fit_mask = outside & (counts > 0)
    coef, *_ = np.linalg.lstsq(X_all[fit_mask], np.log(counts[fit_mask]), rcond=None)
    h0 = np.exp(X_all @ coef)
    # Enforce exact mass conservation over the excluded window
    obs_in = float(counts[inside].sum())
    h0_in = float(h0[inside].sum())
    h0[inside] *= (obs_in / h0_in)

    dom_mask = (mids >= z_star - delta_t) & (mids < z_star)
    dom_obs = float(counts[dom_mask].sum())
    dom_h0 = float(h0[dom_mask].sum())
    a_fric = dom_obs / dom_h0

    bunch_mask = (mids >= z_star) & (mids <= excl_hi)
    B_excess = float(np.sum(counts[bunch_mask] - h0[bunch_mask]))
    B_struct = B_excess / (1.0 - a_fric)

    # Integrate counterfactual mass leftward from z_star to recover dz*
    below_idx = np.where(mids < z_star)[0][::-1]
    acc = 0.0
    dz_star = 0.0
    for idx in below_idx:
        if acc + h0[idx] >= B_struct:
            frac = (B_struct - acc) / h0[idx]
            dz_star += frac * 1.0
            break
        acc += h0[idx]
        dz_star += 1.0

    # Exact consumer constant-elasticity utility u(z; z_L) = (z_L / (1 - 1/eps)) * ((z/z_L)^(1 - 1/eps) - 1) - (z - z_L) - T(z)
    # whose interior FOC gives demand z(p) = z_L * p^(-eps), matching Charter Section 3's (1 - d)^(-eps).
    # Indifference between organic basket z_L (paying fee delta_t) and notch z_star (paying 0 fee):
    # u_gross(z_star; z_L) + delta_t = 0
    z_L = z_star - dz_star

    def indiff_gap(eps):
        if abs(eps - 1.0) < 1e-6:
            du = z_L * math.log(z_star / z_L) - (z_star - z_L)
        else:
            p = 1.0 - 1.0 / eps
            du = (z_L / p) * ((z_star / z_L) ** p - 1.0) - (z_star - z_L)
        return du + delta_t

    eps_star = float(brentq(indiff_gap, 0.02, 5.0))
    vol_mult = (1.0 - disc_rate) ** (-eps_star)
    delta_m = z0_plan * (vol_mult * (m0_gross - disc_rate) - m0_gross)
    offset_pct = 100.0 * ((vol_mult - 1.0) * (m0_gross - disc_rate) / disc_rate)
    return {
        "a_friction_pct": 100.0 * a_fric,
        "eps_struct": eps_star,
        "offset_ratio_pct": offset_pct,
        "delta_m_disc_cad": delta_m,
    }


def solve_choo_siow_fixed_point(M, F, Phi):
    """Independent damped fixed-point solver for 3x3 Choo-Siow bilateral matching equilibrium."""
    K = np.exp(Phi)
    m0 = M * 0.45
    f0 = F * 0.45
    for _ in range(5000):
        sq_m = np.sqrt(np.maximum(m0, 1e-12))
        sq_f = np.sqrt(np.maximum(f0, 1e-12))
        # Solve quadratic for each i: m0_i + sqrt(m0_i) * sum_j K_ij sqrt(f0_j) = M_i
        b_m = K @ sq_f
        sq_m_new = (-b_m + np.sqrt(b_m ** 2 + 4.0 * M)) / 2.0
        m0_new = sq_m_new ** 2
        b_f = K.T @ sq_m_new
        sq_f_new = (-b_f + np.sqrt(b_f ** 2 + 4.0 * F)) / 2.0
        f0_new = sq_f_new ** 2
        if max(np.max(np.abs(m0_new - m0)), np.max(np.abs(f0_new - f0))) < 1e-11:
            m0, f0 = m0_new, f0_new
            break
        m0, f0 = m0_new, f0_new
    mu = K * np.outer(np.sqrt(m0), np.sqrt(f0))
    return mu


def solve_step3_independent(work_dir, exp_mult):
    """Independent Choo-Siow 48-metro surplus estimation and 12-metro FY27 equilibrium replay."""
    b_tiers = ["Design_Enthusiast", "Everyday_Home", "Value_Shopper"]
    m_tiers = ["Verified_Artisan", "Curated_Boutique", "Standard_Catalog"]
    bi_map = {k: i for i, k in enumerate(b_tiers)}
    mj_map = {k: j for j, k in enumerate(m_tiers)}

    slug2i, name2i, launch = {}, {}, []
    metro_names = []
    with open(work_dir / "metro_directory_2026.tsv", encoding="utf-8") as f:
        for idx, r in enumerate(csv.DictReader(f, delimiter="\t")):
            slug2i[r["metro_slug"]] = idx
            name2i[r["metro_name"]] = idx
            metro_names.append(r["metro_name"])
            if r["fy2027_launch_metro"] == "YES":
                launch.append(idx)
    nm = len(metro_names)
    M_ann = np.zeros((nm, 3))
    F_ann = np.zeros((nm, 3))
    mu_ann = np.zeros((nm, 3, 3))

    with open(work_dir / "metro_active_participants_2026.ndjson", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            mi = slug2i[rec["metro_slug"]]
            for k, bi in bi_map.items():
                M_ann[mi, bi] += float(rec["active_buyers"][k])
            for k, mj in mj_map.items():
                F_ann[mi, mj] += float(rec["active_merchant_slots"][k])

    with open(work_dir / "regional_marketplace_matches_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            mi = name2i[r["metro_name"]]
            mu_ann[mi, bi_map[r["buyer_segment"]], mj_map[r["merchant_tier"]]] += float(r["matched_orders"])

    m0_ann = M_ann - mu_ann.sum(axis=2)
    f0_ann = F_ann - mu_ann.sum(axis=1)

    # Match-weighted structural surplus Phi_ij = log(mu_ij / sqrt(m0_i * f0_j))
    Phi_hat = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            vals = np.log(mu_ann[:, i, j] / np.sqrt(m0_ann[:, i] * f0_ann[:, j]))
            w = mu_ann[:, i, j]
            Phi_hat[i, j] = float(np.sum(w * vals) / np.sum(w))

    q_base_tot = q_new_tot = dq_art_tot = dq_std_tot = 0.0
    per_metro = {}
    for mi in launch:
        M_k = M_ann[mi]
        F0_k = F_ann[mi]
        F1_k = F0_k.copy()
        F1_k[0] = F0_k[0] * exp_mult
        mu0 = solve_choo_siow_fixed_point(M_k, F0_k, Phi_hat)
        mu1 = solve_choo_siow_fixed_point(M_k, F1_k, Phi_hat)
        q0, q1 = float(mu0.sum()), float(mu1.sum())
        q_base_tot += q0
        q_new_tot += q1
        dq_art_tot += float(mu1[:, 0].sum() - mu0[:, 0].sum())
        dq_std_tot += float(mu1[:, 2].sum() - mu0[:, 2].sum())
        per_metro[metro_names[mi]] = (q0, q1, q1 - q0)

    return {
        "q_base": q_base_tot,
        "q_new": q_new_tot,
        "dq_tot_k": (q_new_tot - q_base_tot) / 1000.0,
        "dq_art_k": dq_art_tot / 1000.0,
        "dq_std_k": dq_std_tot / 1000.0,
        "per_metro": per_metro,
    }


def main():
    work_dir = Path(tempfile.mkdtemp(prefix="verify-ag15-"))
    gold_dir = Path(tempfile.mkdtemp(prefix="verify-ag15-gold-"))
    try:
        with zipfile.ZipFile(TARGET_ZIP) as z:
            z.extractall(work_dir)
        with zipfile.ZipFile(GOLDEN_ZIP) as z:
            z.extractall(gold_dir)

        # Read Charter constants from fy2027_relaunch_parameters.xlsx and shipping tariff from fulfillment_cost_schedule.db
        wb_p = openpyxl.load_workbook(work_dir / "fy2027_relaunch_parameters.xlsx", data_only=True)
        ws_pr = wb_p["Plan_Pricing_FY27"]
        fy27_prices = [float(ws_pr.cell(r, 4).value) for r in range(2, 6)]
        ws_ch = wb_p["Charter_Hurdles"]
        ch = {ws_ch.cell(r, 1).value: ws_ch.cell(r, 3).value for r in range(2, ws_ch.max_row + 1)}
        ws_tm = wb_p["Target_Launch_Metros"]
        exp_mult = float(ws_tm.cell(2, 5).value)

        conn = sqlite3.connect(str(work_dir / "fulfillment_cost_schedule.db"))
        z_star, delta_t = conn.execute(
            "SELECT free_shipping_threshold_cad, below_threshold_flat_fee_cad FROM shipping_tariff_history WHERE tariff_id='SHP-2026-NM'"
        ).fetchone()
        conn.close()

        n_buyers = float(ch["target_metro_registered_buyers"])
        z0_plan = float(ch["baseline_order_value_cad"])
        m0_gross = float(ch["pre_discount_gross_margin_rate"])
        disc_rate = float(ch["member_merchandise_discount_rate"])
        c_mem = float(ch["membership_fixed_cost_cad_m"])
        c_fix = float(ch["total_program_fixed_cost_cad_m"])

        r1 = solve_step1_independent(work_dir, fy27_prices)
        r2 = solve_step2_independent(work_dir, z_star, delta_t, z0_plan, m0_gross, disc_rate)
        r3 = solve_step3_independent(work_dir, exp_mult)

        sub_rev_m = (n_buyers * r1["r_sub_cad"]) / 1e6
        inc_margin_m = ((r3["q_new"] - r3["q_base"]) * z0_plan * m0_gross) / 1e6
        disc_impact_m = (r3["q_new"] * r1["s_paid"] * r2["delta_m_disc_cad"]) / 1e6

        g1_val = sub_rev_m + disc_impact_m - c_mem
        g2_val = r2["offset_ratio_pct"]
        g3_val = sub_rev_m + inc_margin_m + disc_impact_m - c_fix

        g1_pass = g1_val >= float(ch["gate1_pass_floor_cad_m"])
        g2_pass = float(ch["gate2_pass_floor_pct"]) <= g2_val < float(ch["gate2_upper_cap_pct"])
        if g1_pass and g2_pass and g3_val >= float(ch["gate3_go_floor_cad_m"]):
            verdict = "GO (Full National Launch)"
        elif g1_pass and g2_pass and g3_val >= float(ch["gate3_pilot_floor_cad_m"]):
            verdict = "HOLD (Staged Regional Pilot)"
        else:
            verdict = "STOP (Cancel Relaunch)"

        figs = json.loads(FIGURES_JSON.read_text(encoding="utf-8"))

        # Assert independent recomputation matches figures.json cleanly
        assert verdict == figs["verdict"], f"verdict {verdict} != {figs['verdict']}"
        assert abs(r1["s_paid_pct"] - figs["step1"]["s_paid_pct"]) < 0.02
        assert abs(r1["r_sub_cad"] - figs["step1"]["r_sub_cad"]) < 0.03
        assert abs(r1["p_ann_pct"] - figs["step1"]["p_ann_pct"]) < 0.02
        assert abs(r2["a_friction_pct"] - figs["step2"]["a_friction_pct"]) < 0.02
        assert abs(r2["eps_struct"] - figs["step2"]["eps_struct"]) < 0.0005
        assert abs(r2["offset_ratio_pct"] - figs["step2"]["offset_ratio_pct"]) < 0.02
        assert abs(r3["dq_tot_k"] - figs["step3"]["dq_tot_k"]) < 0.02
        assert abs(r3["dq_art_k"] - figs["step3"]["dq_art_k"]) < 0.02
        assert abs(r3["dq_std_k"] - figs["step3"]["dq_std_k"]) < 0.02
        assert abs(g1_val - figs["combine"]["gate1_mem_net_m"]) < 0.02
        assert abs(g2_val - figs["combine"]["gate2_offset_pct"]) < 0.02
        assert abs(g3_val - figs["combine"]["gate3_prog_net_m"]) < 0.02

        # Assert parity against golden CSV inside golden ZIP
        with open(gold_dir / "hearthline_fy2027_metro_equilibrium.csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 12
        for row in rows:
            q0, q1, dq = r3["per_metro"][row["metro_name"]]
            assert abs(float(row["baseline_fy2026_matched_orders"]) - q0) < 0.15
            assert abs(float(row["projected_fy2027_matched_orders"]) - q1) < 0.15
            assert abs(float(row["incremental_matched_orders"]) - dq) < 0.15

        print("VERIFY PASS (independent recomputation from target.zip)")
        print(f"  Verdict: {verdict}")
        print(f"  Step 1:  S_paid={r1['s_paid_pct']:.2f}%, R_sub=CAD {r1['r_sub_cad']:.2f}, P_Annual={r1['p_ann_pct']:.2f}%")
        print(f"  Step 2:  a*={r2['a_friction_pct']:.2f}%, eps*={r2['eps_struct']:.4f}, offset={r2['offset_ratio_pct']:.2f}%")
        print(f"  Step 3:  dQ_tot=+{r3['dq_tot_k']:.2f}k, Artisan=+{r3['dq_art_k']:.2f}k, Std={r3['dq_std_k']:.2f}k")
        print(f"  Gates:   G1=+CAD {g1_val:.2f}M, G2={g2_val:.2f}%, G3=+CAD {g3_val:.2f}M")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)
        shutil.rmtree(gold_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
