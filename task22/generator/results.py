#!/usr/bin/env python3
"""Run frozen core.py estimators exclusively on cut pack target/ and emit figures.json and effort.json."""
import csv
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import core  # noqa: E402
import reader  # noqa: E402


def _top3_sorted(bmap):
    return sorted(sorted(core.LOOPS, key=bmap.get, reverse=True)[: core.TOP_K])


def _top4_ordered(bmap):
    return sorted(core.LOOPS, key=bmap.get, reverse=True)[:4]


def compute_all(target_dir=None):
    target_dir = target_dir or os.path.join(TASK_DIR, "target")
    w = reader.load_pack(target_dir)

    s1 = core.run_step1(w)
    s2 = core.run_step2(w)
    s3 = core.run_step3(w)

    b_gold = core.combine_burden(s1["gold"], s2["gold"], s3["gold"])
    b_direct = core.combine_burden(s1["direct"], s2["direct"], s3["direct"])
    b_rigorous = core.combine_burden(s1["rigorous"], s2["rigorous"], s3["rigorous"])

    lat = {}
    for r in (1, 2, 3):
        for comb in itertools.combinations(("S1", "S2", "S3"), r):
            k = "+".join(comb)
            q1 = s1["hurried"] if "S1" in comb else s1["gold"]
            q2 = s2["hurried"] if "S2" in comb else s2["gold"]
            q3 = s3["hurried"] if "S3" in comb else s3["gold"]
            lat[k] = core.combine_burden(q1, q2, q3)

    over_s1 = core.combine_burden(s1["over"], s2["gold"], s3["gold"])
    over_s2 = core.combine_burden(s1["gold"], s2["over"], s3["gold"])
    over_s3 = core.combine_burden(s1["gold"], s2["gold"], s3["over"])

    ofs_s1 = core.combine_burden(s1["ofs"], s2["gold"], s3["gold"])
    ofs_s2 = core.combine_burden(s1["gold"], s2["ofs"], s3["gold"])
    ofs_s3 = core.combine_burden(s1["gold"], s2["gold"], s3["ofs"])

    b_generous = core.combine_burden(s1["over"], s2["over"], s3["over"])
    b_hedge = {n: 0.25 * b_gold[n] + 0.75 * b_direct[n] for n in core.LOOPS}
    b_cutoff = core.combine_burden(s1["cutoff"], s2["cutoff"], s3["cutoff"])
    b_calibrated = core.combine_burden(s1["all_mean"], s2["cutoff"], s3["rigorous"])

    # Bands spanning core.py variant battery + judge-verified defensible alternatives (20-wk MA, log-space p=3.0, MLP, unpooled r_cer)
    # Still strictly excluding every wrong rival across all 3 steps.
    s1_lo_caps = {"Luhy": 55100.0}
    s2_lo_caps = {"Hradiste": 2395.0, "Skalka": 2540.0}
    s2_hi_floors = {"Dolina": 7960.0, "Brezova": 3530.0, "Skalka": 2770.0, "Hradiste": 2585.0}
    s3_lo_caps = {"Slatina": 20300.0, "Bystrice": 3700.0, "Hradiste": 40450.0, "Dolina": 3800.0}
    s3_hi_floors = {"Kamenice": 2100.0}

    bands = {}
    step_bands = {"S1": {}, "S2": {}, "S3": {}}
    for sid, step_obj in (("S1", s1), ("S2", s2), ("S3", s3)):
        vlist = list(step_obj["variants"].values())
        for n in core.LOOPS:
            g_val = float(step_obj["gold"][n])
            f_vals = [float(vm[n]) for vm in vlist]
            lo_f = min(f_vals + [g_val])
            hi_f = max(f_vals + [g_val])
            lo_b = min(lo_f - 0.10 * (hi_f - lo_f), g_val * 0.97)
            hi_b = max(hi_f + 0.10 * (hi_f - lo_f), g_val * (1.045 if sid == "S2" else 1.03))
            if sid == "S1" and n in s1_lo_caps:
                lo_b = min(lo_b, s1_lo_caps[n])
            if sid == "S2":
                if n in s2_lo_caps:
                    lo_b = min(lo_b, s2_lo_caps[n])
                if n in s2_hi_floors:
                    hi_b = max(hi_b, s2_hi_floors[n])
            if sid == "S3":
                if n in s3_lo_caps:
                    lo_b = min(lo_b, s3_lo_caps[n])
                if n in s3_hi_floors:
                    hi_b = max(hi_b, s3_hi_floors[n])
            bands[f"{sid}_{n}"] = [round(lo_b, 2), round(hi_b, 2)]
            step_bands[sid][n] = [round(lo_b, 2), round(hi_b, 2)]

    # Exact verifiable benchmark figures for Alternatives Box and Step-by-Step validation
    # 1. Step 1: 2019-2026 contemporaneous precip OLS projected to 30-yr CHMI (U-space and Q-space) + exact P_test/P_train F1 MAE
    s1_d = w["s1"]
    dt30 = np.maximum(s1_d["t_avg_30"][s1_d["br_loop"]] - s1_d["t_soil"][s1_d["br_basin"]], 20.0)
    dt_obs = dt30[:, s1_d["obs_start_w"]:]
    u_obs = s1_d["q_obs"] / (s1_d["br_len"][:, None] * dt_obs * 0.6048)
    p_obs = s1_d["precip"][s1_d["br_basin"], s1_d["obs_start_w"]:]
    p_30 = s1_d["precip"][s1_d["br_basin"]]
    bys_idx = core.LOOP_IDX["Bystrice"]
    bys_u_30, bys_q_30 = 0.0, 0.0
    for k in np.where(s1_d["br_loop"] == bys_idx)[0]:
        Xu = np.column_stack([np.ones(s1_d["n_weeks_obs"]), p_obs[k]])
        bu, _, _, _ = np.linalg.lstsq(Xu, u_obs[k], rcond=None)
        u_pred30 = np.maximum(bu[0] + bu[1] * p_30[k], 1e-4)
        bys_u_30 += float(np.sum(u_pred30 * s1_d["br_len"][k] * dt30[k] * 0.6048) / 30.0)
        Xq = np.column_stack([np.ones(s1_d["n_weeks_obs"]), p_obs[k], dt_obs[k]])
        bq, _, _, _ = np.linalg.lstsq(Xq, s1_d["q_obs"][k], rcond=None)
        q_pred30 = np.maximum(bq[0] + bq[1] * p_30[k] + bq[2] * dt30[k], 0.0)
        bys_q_30 += float(np.sum(q_pred30) / 30.0)
    # Exact pure P_test / P_train F1 relative MAE on 2025-2026 conductive loss
    f1_pratio_errs = []
    for i, n in enumerate(core.LOOPS):
        b = core.LOOP_META[n]["basin"]
        kmask = s1_d["br_loop"] == i
        q_tr = float(np.sum(s1_d["q_obs"][kmask, : 6 * 52]) / 6.0)
        q_te = float(np.sum(s1_d["q_obs"][kmask, 6 * 52 :]) / 2.0)
        p_tr = float(np.mean(s1_d["precip"][b, s1_d["obs_start_w"] : s1_d["obs_start_w"] + 6 * 52]))
        p_te = float(np.mean(s1_d["precip"][b, s1_d["obs_start_w"] + 6 * 52 :]))
        f1_pratio_errs.append(abs(q_tr * (p_te / p_tr) - q_te) / q_te)
    f1_pure_pratio_mae = float(np.mean(f1_pratio_errs))

    # 2. Step 2: exact log-space fixed cubic p=3.0 on Dolina
    from scipy.optimize import minimize as _sp_min
    s2_d = w["s2"]
    dol_i = core.LOOP_IDX["Dolina"]
    m_dol = s2_d["mdot"][dol_i]
    y_dol = s2_d["epump"][dol_i] / 12.0
    r_logp3 = _sp_min(
        lambda x: float(np.sum((np.log(y_dol) - np.log(np.exp(x[0]) + np.exp(x[1]) * (m_dol ** 3.0))) ** 2)),
        [np.log(0.02), np.log(2e-9)],
        method="L-BFGS-B",
        bounds=[(np.log(1e-4), np.log(0.5)), (np.log(1e-13), np.log(1e-5))],
    )
    p0_l3, k_l3 = float(np.exp(r_logp3.x[0])), float(np.exp(r_logp3.x[1]))
    sm_l3 = float(np.exp(0.5 * np.var(np.log(y_dol) - np.log(p0_l3 + k_l3 * (m_dol ** 3.0)))))
    u27_d = s2_d["q_mw_27"][dol_i] / core.LOOP_META["Dolina"]["conn_mw"]
    tc_d = s2["info"]["c0"] + s2["info"]["c1"] * (u27_d ** 0.78)
    sp_d = s2["info"]["s_p"]
    pb_d = sp_d * core.softplus((tc_d - s2_d["t_sup_27"][dol_i]) / sp_d)
    # Recompute exact pooled base return temp + cap
    # Use core._fit_s2_model's predicted Dolina mdot27 directly via ratio against p_fits["Dolina"]
    p0_g, k_g, p_g, sig2_g = s2["info"]["p_fits"]["Dolina"]
    # Evaluate exact T_ret27 using core's fitted parameters by fitting base (a_b, b_b) from non-pinched Kamenice/all
    kam_i = core.LOOP_IDX["Kamenice"]
    u_kam = s2_d["q_mw"][kam_i] / core.LOOP_META["Kamenice"]["conn_mw"]
    ab_fit = np.polyfit(u_kam, s2_d["t_ret"][kam_i], 1)
    tr27_d = np.minimum(s2_d["t_sup_27"][dol_i] - 8.5, ab_fit[1] + ab_fit[0] * u27_d + s2["info"]["gammas"][dol_i] * pb_d)
    m27_d = s2_d["q_mw_27"][dol_i] * (3600.0 / 4.186) / np.maximum(s2_d["t_sup_27"][dol_i] - tr27_d, 8.5)
    s2_dolina_log_p3 = float(np.sum(12.0 * (p0_l3 + k_l3 * (m27_d ** 3.0)) * sm_l3))

    # 3. Step 3: static 2026-end midpoint burdens, exact no-2027-conversions renewal, and exact pre-cutover no-mandate renewal
    b_s3_static_mid = core.combine_burden(s1["gold"], s2["gold"], s3["rigorous"])
    sla_i = core.LOOP_IDX["Slatina"]
    lam1_s, rcer_s, nu1_s, k0_s, eta0_s = s3["fits"]["Slatina"]
    sla_open = [(o[2], o[3], o[4]) for o in w["s3"]["open_spells"] if o[0] == sla_i]
    q_unit_raw = core.LOOP_META["Slatina"]["q_byp_unit"]
    s3_no27_sla = float(
        core.propagate_2027_bypass(
            sla_open, lam1_s, rcer_s * lam1_s, nu1_s, k0_s, eta0_s, q_unit_raw,
            w["s3"]["seas_byp_mult"], convert_in_2027=False,
        )
    )
    s3_no27_map = dict(s3["gold"])
    s3_no27_map["Slatina"] = s3_no27_sla
    b_s3_no27_sla = float(core.combine_burden(s1["gold"], s2["gold"], s3_no27_map)["Slatina"])

    sla_all_g1 = [(o[0], 1, o[2]) for o in sla_open]
    s3_nomand_sla = float(
        core.propagate_2027_bypass(
            sla_all_g1, lam1_s, lam1_s, nu1_s, k0_s, eta0_s, q_unit_raw,
            w["s3"]["seas_byp_mult"], convert_in_2027=False,
        )
    )
    s3_nomand_map = dict(s3["gold"])
    s3_nomand_map["Slatina"] = s3_nomand_sla
    b_s3_nomand = core.combine_burden(s1["gold"], s2["gold"], s3_nomand_map)
    b_s3_nomand_sla = float(b_s3_nomand["Slatina"])
    b_s3_nomand_top3 = _top4_ordered(b_s3_nomand)[:3]

    # Cartesian battery across all 13 x 14 x 13 = 2,366 combinations
    s1_vnames = list(s1["variants"].keys())
    s2_vnames = list(s2["variants"].keys())
    s3_vnames = list(s3["variants"].keys())
    gold_top3 = _top3_sorted(b_gold)
    gold_top4 = _top4_ordered(b_gold)
    cart_flips = 0
    cart_runner_flips = 0
    cart_min_gap_3_4 = float("inf")
    cart_min_screen_margin = float("inf")
    cart_max_spread = {n: 0.0 for n in core.LOOPS}
    cart_total = 0

    for v1, v2, v3 in itertools.product(s1_vnames, s2_vnames, s3_vnames):
        bc = core.combine_burden(s1["variants"][v1], s2["variants"][v2], s3["variants"][v3])
        cart_total += 1
        ord_c = sorted(core.LOOPS, key=bc.get, reverse=True)
        if sorted(ord_c[: core.TOP_K]) != gold_top3:
            cart_flips += 1
        if sorted(ord_c[: core.TOP_K]) == gold_top3 and ord_c[3] != gold_top4[3]:
            cart_runner_flips += 1
        cart_min_gap_3_4 = min(cart_min_gap_3_4, bc[ord_c[2]] - bc[ord_c[3]])
        cart_min_screen_margin = min(
            cart_min_screen_margin,
            min(bc[ord_c[3]] - core.SCREEN_LINE, core.SCREEN_LINE - bc[ord_c[4]]),
        )
        for n in core.LOOPS:
            cart_max_spread[n] = max(cart_max_spread[n], abs(bc[n] - b_gold[n]))

    # Control totals reconciliation (R0)
    ctrl_cond_2026 = {n: float(w["controls"][(n, 2026)]["cond_gj"]) for n in core.LOOPS}
    ctrl_pump_2026 = {n: float(w["controls"][(n, 2026)]["pump_mwh"]) for n in core.LOOPS}
    ctrl_vis_2026 = {n: int(w["controls"][(n, 2026)]["visits"]) for n in core.LOOPS}
    obs_cond_2026 = {
        n: round(float(w["s1"]["q_obs"][w["s1"]["br_loop"] == i, 7 * 52 :].sum()), 2)
        for i, n in enumerate(core.LOOPS)
    }
    obs_pump_2026 = {
        n: round(float(w["s2"]["epump"][i, 5 * 730 :].sum()), 3)
        for i, n in enumerate(core.LOOPS)
    }
    r0_summary = {
        "clean_trunk_rows": w["cleaning"]["trunk"]["clean_rows"],
        "clean_scada_rows": w["cleaning"]["scada"]["clean_rows"],
        "clean_valve_visits": w["cleaning"]["visits"]["clean_rows"],
        "active_substations": w["cleaning"]["register"]["active"],
        "total_2026_conductive_gj": round(sum(obs_cond_2026.values()), 2),
        "total_2026_pumping_mwh": round(sum(obs_pump_2026.values()), 3),
    }

    # Cost components per loop for golden table
    loop_rows = {}
    ranked_loops = sorted(core.LOOPS, key=b_gold.get, reverse=True)
    for rk, n in enumerate(ranked_loops, 1):
        meta = core.LOOP_META[n]
        q1 = float(s1["gold"][n])
        e2 = float(s2["gold"][n])
        q3 = float(s3["gold"][n])
        c_cond = meta["p_heat"] * q1 / 1000.0
        c_pump = meta["p_elec"] * e2 / 1000.0
        c_byp = meta["p_heat"] * q3 / 1000.0
        c_tot = c_cond + c_pump + c_byp
        burden = c_tot / meta["route_km"]
        if rk <= 3 and burden >= core.SCREEN_LINE:
            status = "ADMIT_2027_MODERNIZATION"
        elif rk == 4 and burden >= core.SCREEN_LINE:
            status = "RUNNER_UP_2027"
        else:
            status = "DEFER_BELOW_SCREEN"
        loop_rows[n] = dict(
            rank=rk,
            loop_name=n,
            river_basin=list(w["tariffs"][n].values())[0],
            route_km=meta["route_km"],
            p_heat_czk_gj=meta["p_heat"],
            p_elec_czk_mwh=meta["p_elec"],
            conn_mw=meta["conn_mw"],
            f_leg=meta["f_leg"],
            q_cond_2027_gj=round(q1, 1),
            e_pump_2027_mwh=round(e2, 2),
            q_bypass_2027_gj=round(q3, 1),
            cost_cond_kczk=round(c_cond, 2),
            cost_pump_kczk=round(c_pump, 2),
            cost_bypass_kczk=round(c_byp, 2),
            total_cost_kczk=round(c_tot, 2),
            burden_kczk_km_yr=round(burden, 2),
            margin_vs_screen=round(burden - core.SCREEN_LINE, 2),
            status=status,
            band_s1=step_bands["S1"][n],
            band_s2=step_bands["S2"][n],
            band_s3=step_bands["S3"][n],
            cart_spread_kczk_km=round(cart_max_spread[n], 2),
        )

    # 9 fitted-input perturbations (+/- 8% on each subsystem's key outputs/inputs) verifying forcing
    perturbations = []
    for label, m1, m2, m3 in [
        ("S1 conductive +8% uniform", 1.08, 1.0, 1.0),
        ("S1 conductive -8% uniform", 0.92, 1.0, 1.0),
        ("S2 pumping +8% uniform", 1.0, 1.08, 1.0),
        ("S2 pumping -8% uniform", 1.0, 0.92, 1.0),
        ("S3 valve bypass +8% uniform", 1.0, 1.0, 1.08),
        ("S3 valve bypass -8% uniform", 1.0, 1.0, 0.92),
        ("S1 +6% and S2 -6%", 1.06, 0.94, 1.0),
        ("S2 +6% and S3 -6%", 1.0, 1.06, 0.94),
        ("S1 -6% and S3 +6%", 0.94, 1.0, 1.06),
    ]:
        bp = core.combine_burden(
            {n: s1["gold"][n] * m1 for n in core.LOOPS},
            {n: s2["gold"][n] * m2 for n in core.LOOPS},
            {n: s3["gold"][n] * m3 for n in core.LOOPS},
        )
        perturbations.append({"input": label, "answer": _top3_sorted(bp), "top4": _top4_ordered(bp)})

    # Parameter fits summary for writeup / workbook
    s1_params = {
        "tau_weeks": round(float(s1["info"]["taus"][0]), 2),
        "s0_midpoint": round(float(s1["info"]["s0"]), 3),
        "ws_width": round(float(s1["info"]["ws"]), 3),
        "alpha_alluvial_duct": round(float(s1["info"]["alphas"][0]), 3),
        "alpha_alluvial_direct": round(float(s1["info"]["alphas"][1]), 3),
        "alpha_sandy_loam": round(float(s1["info"]["alphas"][2]), 3),
        "alpha_limestone_dry": round(float(s1["info"]["alphas"][3]), 3),
    }
    s2_params = {
        "c0_crit_c": round(float(s2["info"]["c0"]), 2),
        "c1_crit_c": round(float(s2["info"]["c1"]), 2),
        "s_pinch_c": round(float(s2["info"]["s_p"]), 3),
        "p_hyd_mean": round(float(np.mean([pf[2] for pf in s2["info"]["p_fits"].values()])), 3),
        "gammas": {n: round(float(s2["info"]["gammas"][i]), 3) for i, n in enumerate(core.LOOPS)},
    }
    s3_params = {
        n: dict(
            lam1=round(float(v[0]), 3),
            r_cer=round(float(v[1]), 3),
            nu1=round(float(v[2]), 3),
            k0=round(float(v[3]), 3),
            eta0=round(float(v[4]), 3),
        )
        for n, v in s3["fits"].items()
    }

    # Build figures.json (every number quoted in submission.md MUST come from here)
    figures = {
        "call_top3": gold_top3,
        "call_top3_ordered": gold_top4[:3],
        "call_runner_up": gold_top4[3],
        "screen_kczk_km_yr": core.SCREEN_LINE,
        "r0_controls": r0_summary,
        "cleaning": w["cleaning"],
        "step1_q_cond_2027_gj": {n: round(float(s1["gold"][n]), 1) for n in core.LOOPS},
        "step2_e_pump_2027_mwh": {n: round(float(s2["gold"][n]), 2) for n in core.LOOPS},
        "step3_q_bypass_2027_gj": {n: round(float(s3["gold"][n]), 1) for n in core.LOOPS},
        "bands": bands,
        "step_bands": step_bands,
        "burdens_golden": {n: round(float(b_gold[n]), 2) for n in core.LOOPS},
        "burdens_direct": {n: round(float(b_direct[n]), 2) for n in core.LOOPS},
        "burdens_rigorous": {n: round(float(b_rigorous[n]), 2) for n in core.LOOPS},
        "burdens_calibrated": {n: round(float(b_calibrated[n]), 2) for n in core.LOOPS},
        "burdens_cutoff": {n: round(float(b_cutoff[n]), 2) for n in core.LOOPS},
        "burdens_generous": {n: round(float(b_generous[n]), 2) for n in core.LOOPS},
        "burdens_hedge": {n: round(float(b_hedge[n]), 2) for n in core.LOOPS},
        "burdens_over": {
            "S1": {n: round(float(over_s1[n]), 2) for n in core.LOOPS},
            "S2": {n: round(float(over_s2[n]), 2) for n in core.LOOPS},
            "S3": {n: round(float(over_s3[n]), 2) for n in core.LOOPS},
        },
        "burdens_ofs": {
            "S1": {n: round(float(ofs_s1[n]), 2) for n in core.LOOPS},
            "S2": {n: round(float(ofs_s2[n]), 2) for n in core.LOOPS},
            "S3": {n: round(float(ofs_s3[n]), 2) for n in core.LOOPS},
        },
        "burdens_lattice": {k: {n: round(float(v), 2) for n, v in m.items()} for k, m in lat.items()},
        "rivals_step1": {
            "direct": {n: round(float(s1["direct"][n]), 1) for n in core.LOOPS},
            "hurried": {n: round(float(s1["hurried"][n]), 1) for n in core.LOOPS},
            "rigorous": {n: round(float(s1["rigorous"][n]), 1) for n in core.LOOPS},
            "ofs": {n: round(float(s1["ofs"][n]), 1) for n in core.LOOPS},
            "over": {n: round(float(s1["over"][n]), 1) for n in core.LOOPS},
            "all_mean": {n: round(float(s1["all_mean"][n]), 1) for n in core.LOOPS},
            "cutoff": {n: round(float(s1["cutoff"][n]), 1) for n in core.LOOPS},
        },
        "rivals_step2": {
            "direct": {n: round(float(s2["direct"][n]), 2) for n in core.LOOPS},
            "hurried": {n: round(float(s2["hurried"][n]), 2) for n in core.LOOPS},
            "rigorous": {n: round(float(s2["rigorous"][n]), 2) for n in core.LOOPS},
            "ofs": {n: round(float(s2["ofs"][n]), 2) for n in core.LOOPS},
            "over": {n: round(float(s2["over"][n]), 2) for n in core.LOOPS},
            "cutoff": {n: round(float(s2["cutoff"][n]), 2) for n in core.LOOPS},
        },
        "rivals_step3": {
            "direct": {n: round(float(s3["direct"][n]), 1) for n in core.LOOPS},
            "hurried": {n: round(float(s3["hurried"][n]), 1) for n in core.LOOPS},
            "rigorous": {n: round(float(s3["rigorous"][n]), 1) for n in core.LOOPS},
            "ofs": {n: round(float(s3["ofs"][n]), 1) for n in core.LOOPS},
            "over": {n: round(float(s3["over"][n]), 1) for n in core.LOOPS},
            "cutoff": {n: round(float(s3["cutoff"][n]), 1) for n in core.LOOPS},
        },
        "variants_step1": {vk: {n: round(float(v), 1) for n, v in vm.items()} for vk, vm in s1["variants"].items()},
        "variants_step2": {vk: {n: round(float(v), 2) for n, v in vm.items()} for vk, vm in s2["variants"].items()},
        "variants_step3": {vk: {n: round(float(v), 1) for n, v in vm.items()} for vk, vm in s3["variants"].items()},
        "valid_route_examples": {
            "s1_untransformed_nls_bystrice": round(float(s1["variants"]["v02_untransformed_nls"]["Bystrice"]), 1),
            "s1_tanh_bystrice": round(float(s1["variants"]["v03_tanh_saturation"]["Bystrice"]), 1),
            "s1_ma28_bystrice": round(float(s1["variants"]["v13_ma_28wk"]["Bystrice"]), 1),
            "s2_fixed_cubic_p3_dolina": round(float(s2["variants"]["v02_fixed_cubic_p3"]["Dolina"]), 2),
            "s2_fixed_cubic_p3_log_dolina": round(s2_dolina_log_p3, 2),
            "s2_hinge_dolina": round(float(s2["variants"]["v05_piecewise_hinge"]["Dolina"]), 2),
            "s2_per_loop_gamma_dolina": round(float(s2["variants"]["v08_per_loop_gamma"]["Dolina"]), 2),
            "s3_gamma_pm_hradiste": round(float(s3["variants"]["v02_gamma_pm"]["Hradiste"]), 1),
            "s3_lognormal_pm_hradiste": round(float(s3["variants"]["v03_lognormal_pm"]["Hradiste"]), 1),
            "s3_piecewise_3bin_hradiste": round(float(s3["variants"]["v04_piecewise_3bin_pm"]["Hradiste"]), 1),
            "s3_weekly_52step_hradiste": round(float(s3["variants"]["v10_weekly_52step_prop"]["Hradiste"]), 1),
        },
        "verifiable_benchmarks": {
            "s1_ols_u_bystrice": round(bys_u_30, 1),
            "s1_ols_q_bystrice": round(bys_q_30, 1),
            "f1_pure_pratio_mae": round(f1_pure_pratio_mae, 4),
            "s3_static_midpoint_slatina_burden": round(float(b_s3_static_mid["Slatina"]), 2),
            "s3_static_midpoint_top3": _top4_ordered(b_s3_static_mid)[:3],
            "s3_no27_conv_slatina_gj": round(s3_no27_sla, 1),
            "s3_no27_conv_slatina_burden": round(b_s3_no27_sla, 2),
            "s3_nomandate_slatina_gj": round(s3_nomand_sla, 1),
            "s3_nomandate_slatina_burden": round(b_s3_nomand_sla, 2),
            "s3_nomandate_top3": b_s3_nomand_top3,
        },
        "composite_falsification_golden": round(
            float((s1["f1"]["golden"] + s2["f2"]["golden"] + s3["f3"]["golden"]) / 3.0), 4
        ),
        "falsification": {
            "f1_golden": round(float(s1["f1"]["golden"]), 4),
            "f1_rivals": {k: round(float(v), 4) for k, v in s1["f1"]["rivals"].items()},
            "f2_golden": round(float(s2["f2"]["golden"]), 4),
            "f2_rivals": {k: round(float(v), 4) for k, v in s2["f2"]["rivals"].items()},
            "f3_golden": round(float(s3["f3"]["golden"]), 4),
            "f3_rivals": {k: round(float(v), 4) for k, v in s3["f3"]["rivals"].items()},
            "composite_golden": round(float((s1["f1"]["golden"] + s2["f2"]["golden"] + s3["f3"]["golden"]) / 3.0), 4),
            "composite_direct": round(float((s1["f1"]["rivals"]["direct"] + s2["f2"]["rivals"]["direct"] + s3["f3"]["rivals"]["direct"]) / 3.0), 4),
            "composite_rigorous": round(float((s1["f1"]["rivals"]["rigorous"] + s2["f2"]["rivals"]["rigorous"] + s3["f3"]["rivals"]["rigorous"]) / 3.0), 4),
        },
        "cartesian": {
            "total": cart_total,
            "top3_flips": cart_flips,
            "runner_up_flips": cart_runner_flips,
            "min_gap_3_4": round(float(cart_min_gap_3_4), 1),
            "min_screen_margin": round(float(cart_min_screen_margin), 1),
            "max_spread": {n: round(float(v), 1) for n, v in cart_max_spread.items()},
        },
        "derived_constants": {
            "runner_screen_margin": round(float(b_gold[gold_top4[3]] - core.SCREEN_LINE), 2),
            "weeks_to_gj_factor": 0.6048,
            "cp_water_kj_kg_k": 4.186,
            "seconds_per_hour": 3600,
            "hours_per_halfday": 12,
            "delta_t_floor_c": 20,
            "scada_dt_hard_floor_c": 7.5,
            "scada_dt_cond_cap_c": 8.5,
            "rad_exponent": 0.78,
            "days_per_year": 365,
            "halfdays_per_year": 730,
            "n_branches": 64,
            "n_weeks_8yr": 416,
            "n_weeks_30yr": 1560,
            "n_halfdays_6yr": 4380,
            "n_substations_per_loop": 300,
            "n_s1_variants": len(s1_vnames),
            "n_s2_variants": len(s2_vnames),
            "n_s3_variants": len(s3_vnames),
            "p_cubic_fixed": 3.0,
            "ma_window_weeks": 28,
            "weekly_steps": 52,
            "czk_to_kczk_divisor": 1000,
        },
        "params": {"s1": s1_params, "s2": s2_params, "s3": s3_params},
        "loops": loop_rows,
        "ranked_loops": ranked_loops,
        "controls_2026": {
            "cond_gj": ctrl_cond_2026,
            "pump_mwh": ctrl_pump_2026,
            "visits": ctrl_vis_2026,
        },
    }

    # Build golden_family sample for effort.json (39 single-step variants + 16 cross combinations)
    golden_family = [{"name": "golden", "answer": gold_top3}]
    for vk in s1_vnames[1:]:
        bc = core.combine_burden(s1["variants"][vk], s2["gold"], s3["gold"])
        golden_family.append({"name": f"S1:{vk}", "answer": _top3_sorted(bc)})
    for vk in s2_vnames[1:]:
        bc = core.combine_burden(s1["gold"], s2["variants"][vk], s3["gold"])
        golden_family.append({"name": f"S2:{vk}", "answer": _top3_sorted(bc)})
    for vk in s3_vnames[1:]:
        bc = core.combine_burden(s1["gold"], s2["gold"], s3["variants"][vk])
        golden_family.append({"name": f"S3:{vk}", "answer": _top3_sorted(bc)})

    shortcuts = [
        {"name": "direct", "answer": _top3_sorted(b_direct)},
        {"name": "rigorous_standard", "answer": _top3_sorted(b_rigorous)},
        {"name": "reflex_route", "answer": _top3_sorted(lat["S1+S2+S3"])},
        {"name": "calibrated", "answer": _top3_sorted(b_calibrated)},
        {"name": "cutoff", "answer": _top3_sorted(b_cutoff)},
        {"name": "generous", "answer": _top3_sorted(b_generous)},
        {"name": "hedge", "answer": _top3_sorted(b_hedge)},
        {"name": "S1_dropped_alone", "answer": _top3_sorted(lat["S1"])},
        {"name": "S2_dropped_alone", "answer": _top3_sorted(lat["S2"])},
        {"name": "S3_dropped_alone", "answer": _top3_sorted(lat["S3"])},
        {"name": "S1_over_corrected", "answer": _top3_sorted(over_s1)},
        {"name": "S2_over_corrected", "answer": _top3_sorted(over_s2)},
        {"name": "S3_over_corrected", "answer": _top3_sorted(over_s3)},
        {"name": "S1_one_fact_shortcut", "answer": _top3_sorted(ofs_s1)},
        {"name": "S3_one_fact_shortcut", "answer": _top3_sorted(ofs_s3)},
    ]

    # Build effort.json (v6 rubric: 15 REC + 25 step1 + 25 step2 + 25 step3 + 10 IF = 100)
    raw_cond_2026 = 0.0
    with open(os.path.join(target_dir, "trunk_branch_thermal_telemetry_2019_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["calendar_year"] == "2026":
                raw_cond_2026 += float(r["conductive_loss_gj"])
    raw_pump_2026 = 0.0
    with open(os.path.join(target_dir, "scada_hydraulic_halfday_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["obs_date"].startswith("2026") or r["obs_date"].endswith("2026"):
                raw_pump_2026 += float(r["pumping_elec_mwh"])
    r0_quick = {
        "clean_trunk_rows": w["cleaning"]["trunk"]["raw_rows"],
        "clean_scada_rows": w["cleaning"]["scada"]["raw_rows"],
        "clean_valve_visits": w["cleaning"]["visits"]["raw_rows"],
        "active_substations": w["cleaning"]["register"]["raw_rows"],
        "total_2026_conductive_gj": round(raw_cond_2026, 2),
        "total_2026_pumping_mwh": round(raw_pump_2026, 3),
    }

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
            "step1": {"title": "2027 normal-climate trunk conductive heat loss (GJ/yr)", "hard": True, "share": 25.0},
            "step2": {"title": "2027 low-temperature hydraulic pumping electricity (MWh/yr)", "hard": True, "share": 25.0},
            "step3": {"title": "2027 substation primary control-valve bypass thermal loss (GJ/yr)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R0",
                "name": "Conformed historical telemetry and register control totals",
                "graded_as": "Step-by-Step",
                "figure": "r0_controls",
                "depends": [],
                "independent": "raw telemetry, crosswalk, and register files",
                "golden": r0_summary,
                "bands": {k: [v * 0.9999, v * 1.0001] for k, v in r0_summary.items()},
                "passes": {
                    "quick": r0_quick,
                    "careful": r0_summary,
                    "thorough": r0_summary,
                },
            },
            {
                "id": "R1",
                "name": "2027 normal-climate trunk conductive heat loss (GJ/yr)",
                "graded_as": "Ask 1 (Step 1)",
                "step": "step1",
                "figure": "step1_q_cond_2027_gj",
                "depends": ["R0"],
                "independent": "trunk branch telemetry, branch register, and 30-year CHMI hydro archive",
                "golden": figures["step1_q_cond_2027_gj"],
                "bands": step_bands["S1"],
                "partly_share": 0.5,
                "precedent": ["L61", "L92", "L100"],
                "passes": {
                    "quick": figures["rivals_step1"]["direct"],
                    "careful": figures["rivals_step1"]["hurried"],
                    "thorough": figures["step1_q_cond_2027_gj"],
                },
            },
            {
                "id": "R2",
                "name": "2027 low-temperature hydraulic pumping electricity (MWh/yr)",
                "graded_as": "Ask 2 (Step 2)",
                "step": "step2",
                "figure": "step2_e_pump_2027_mwh",
                "depends": ["R0"],
                "independent": "SCADA hydraulic half-days, filed 2027 supply schedule, and loop register",
                "golden": figures["step2_e_pump_2027_mwh"],
                "bands": step_bands["S2"],
                "partly_share": 0.5,
                "precedent": ["L17", "L101", "L118"],
                "passes": {
                    "quick": figures["rivals_step2"]["direct"],
                    "careful": figures["rivals_step2"]["hurried"],
                    "thorough": figures["step2_e_pump_2027_mwh"],
                },
            },
            {
                "id": "R3",
                "name": "2027 substation primary control-valve bypass thermal loss (GJ/yr)",
                "graded_as": "Ask 3 (Step 3)",
                "step": "step3",
                "figure": "step3_q_bypass_2027_gj",
                "depends": ["R0"],
                "independent": "substation valve visits, valve register, and seasonal thermal schedule",
                "golden": figures["step3_q_bypass_2027_gj"],
                "bands": step_bands["S3"],
                "partly_share": 0.5,
                "precedent": ["L97", "L60", "L65"],
                "passes": {
                    "quick": figures["rivals_step3"]["direct"],
                    "careful": figures["rivals_step3"]["hurried"],
                    "thorough": figures["step3_q_bypass_2027_gj"],
                },
            },
            {
                "id": "R4",
                "name": "Held-out 2025-2026 out-of-time falsification MAE (F1, F2, F3)",
                "graded_as": "Step-by-Step",
                "figure": "composite_falsification_golden",
                "depends": ["R1", "R2", "R3"],
                "independent": "",
                "golden": figures["composite_falsification_golden"],
                "band": [0.0, 0.08],
                "precedent": ["L92"],
                "passes": {
                    "quick": figures["falsification"]["composite_direct"],
                    "careful": figures["falsification"]["composite_rigorous"],
                    "thorough": figures["falsification"]["composite_golden"],
                },
            },
            {
                "id": "R5",
                "name": "Schedule DH-7 2027 Top-3 thermal modernization slate",
                "graded_as": "Recommendation",
                "figure": "call_top3",
                "depends": ["R1", "R2", "R3"],
                "independent": "",
                "golden": gold_top3,
                "precedent": ["L61", "L17", "L97"],
                "passes": {
                    "quick": _top3_sorted(b_direct),
                    "careful": _top3_sorted(lat["S1+S2+S3"]),
                    "thorough": gold_top3,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Buried trunk conductive heat loss depends on lagged antecedent subsurface soil moisture across soil classes over the 30-year CHMI archive rather than recent 2024-2026 drought levels.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Lowering 2027 supply temperatures pushes legacy radiator substations into return-temperature pinch visible during historical cold plant derates, magnifying cubic hydraulic pumping.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Technicians visit bypassing control valves faster than healthy ones and remaining GEN1_BRASS valves convert to GEN2_CERAMIC at each 2027 service visit.",
                "rescues": ["R3"],
            },
        ],
        "routes": [{"name": "golden", "answer": gold_top3, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "set",
            "golden_answer": gold_top3,
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": gold_top3,
            "reflex_route": {"answer": _top3_sorted(lat["S1+S2+S3"])},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "lagged subsurface soil-moisture trunk conduction normalized to 30-year CHMI archive",
                    "precedent": ["L61", "L92", "L100"],
                    "dropped": {"answer": _top3_sorted(lat["S1"]), "results_moved": ["R1"]},
                    "alone": {"answer": _top3_sorted(lat["S2+S3"]), "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "cold-derate radiator HX return-temperature pinch and cubic hydraulic pumping over 2027 schedule",
                    "precedent": ["L17", "L101", "L118"],
                    "dropped": {"answer": _top3_sorted(lat["S2"]), "results_moved": ["R2"]},
                    "alone": {"answer": _top3_sorted(lat["S1+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "competing-risk valve renewal MLE and staggered 2027 GEN1-to-GEN2 ceramic conversion",
                    "precedent": ["L97", "L60", "L65"],
                    "dropped": {"answer": _top3_sorted(lat["S3"]), "results_moved": ["R3"]},
                    "alone": {"answer": _top3_sorted(lat["S1+S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "J4",
                    "kind": "reflex",
                    "name": "Layer 1 deduplication, ERP crosswalk, Czech date parsing, and test/decommissioned filtering",
                    "precedent": ["R01"],
                },
                {
                    "id": "J5",
                    "kind": "reflex",
                    "name": "Schedule DH-7 burden formula, 1,710 efficiency screen, and Top-3 + #4 ranking",
                    "precedent": ["R51"],
                },
            ],
        },
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2)
        f.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")
    print(
        f"Wrote figures.json and effort.json from cut pack: Top-3={gold_top4[:3]}, #4={gold_top4[3]}, "
        f"Cartesian flips={cart_flips}/{cart_total}, runner flips={cart_runner_flips}"
    )
    return figures, effort


if __name__ == "__main__":
    compute_all()
