#!/usr/bin/env python3
"""Independent end-to-end pack-native analysis for ag_task10 v2 (reads strictly from shipped target/ files)."""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from scipy.optimize import minimize

ZONES = ["BERGEN-S", "HARD-FJORD", "HAUG-NES", "NORD-FJORD", "ROMS-BUKT", "SOGN-YTRE", "SUNN-KYST"]
N_ZONES = len(ZONES)
Z_IDX = {z: i for i, z in enumerate(ZONES)}
HURDLE_INJ = 0.0
HURDLE_ADQ = 35.0


def parse_date(s):
    s = s.strip()
    if len(s) == 10 and s[2] == "-":
        return dt.datetime.strptime(s, "%d-%m-%Y").date()
    return dt.datetime.strptime(s, "%Y-%m-%d").date()


def tier_name(v):
    if v >= HURDLE_ADQ:
        return "Adequate"
    if v >= HURDLE_INJ:
        return "Watchlist"
    return "Capital Injection"


def load_pack(target_dir):
    # 1. Master workbook
    wb = openpyxl.load_workbook(os.path.join(target_dir, "zone_underwriting_register.xlsx"), data_only=True)
    ws_xw = wb["Zone_Code_Crosswalk"]
    zmap = {}
    zone_names = {}
    zone_gauges = {}
    for row in ws_xw.iter_rows(min_row=2, values_only=True):
        leg, can, zname, gcode, _ = row
        zmap[leg] = can
        zmap[can] = can
        zone_names[can] = zname
        zone_gauges[can] = gcode

    ws_reg = wb["Zone_Capital_Register"]
    alloc_cap = {}
    design_h200 = {}
    design_nao = None
    reg_insured_ksqm = {}
    reg_active_pols = {}
    draft_excluded = 0
    for row in ws_reg.iter_rows(min_row=2, values_only=True):
        zc, _, _, _, status, eff_yr, n_pol, ksqm, si_m, cap_m, h200, nao200 = row
        if status != "ACTIVE" or int(eff_yr) != 2027:
            draft_excluded += 1
            continue
        alloc_cap[zc] = float(cap_m)
        design_h200[zc] = float(h200)
        design_nao = float(nao200)
        reg_insured_ksqm[zc] = float(ksqm)
        reg_active_pols[zc] = int(n_pol)

    ws_sd = wb["Stage_Damage_Schedule"]
    band_order = []
    band_thresh, band_slope, band_cap = [], [], []
    for row in ws_sd.iter_rows(min_row=2, values_only=True):
        bcode, _, th, sl, cp, _ = row
        band_order.append(bcode)
        band_thresh.append(float(th))
        band_slope.append(float(sl))
        band_cap.append(float(cp))
    band_thresh = np.array(band_thresh)
    band_slope = np.array(band_slope)
    band_cap = np.array(band_cap)

    ws_tr = wb["Treaty_Layer_Terms"]
    treaty_attach, treaty_limit = None, None
    expired_treaties = 0
    for row in ws_tr.iter_rows(min_row=2, values_only=True):
        _, status, eff_yr, _, att, lim, _ = row
        if status == "ACTIVE" and int(eff_yr) == 2027:
            treaty_attach = float(att)
            treaty_limit = float(lim)
        else:
            expired_treaties += 1

    # 2. Policy register (active 2026-10-31 insured floor sqm per zone)
    pol_total_rows = 0
    pol_legacy_rows = 0
    pol_active_counts = {z: 0 for z in ZONES}
    insured_ksqm = {z: 0.0 for z in ZONES}
    active_si_m = {z: 0.0 for z in ZONES}
    with open(os.path.join(target_dir, "active_policy_register_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pol_total_rows += 1
            raw_z = r["zone_code"]
            if raw_z.startswith("VK-"):
                pol_legacy_rows += 1
            zc = zmap[raw_z]
            sd = parse_date(r["snapshot_date"])
            if r["policy_status"] == "ACTIVE" and sd == dt.date(2026, 10, 31):
                pol_active_counts[zc] += 1
                insured_ksqm[zc] += float(r["insured_floor_sqm"]) / 1000.0
                active_si_m[zc] += float(r["sum_insured_nok_k"]) / 1000.0

    # 3. Storm surge gauges
    storm_ids = []
    storm_idx = {}
    storm_years = []
    H_dict = {}
    gauge_legacy_rows = 0
    gauge_rows = 0
    with open(os.path.join(target_dir, "coastal_storm_surge_gauges_2014_2025.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            gauge_rows += 1
            raw_z = r["zone_code"]
            if raw_z.startswith("VK-"):
                gauge_legacy_rows += 1
            zc = zmap[raw_z]
            sid = r["storm_id"]
            sd = parse_date(r["storm_date"])
            if sid not in storm_idx:
                storm_idx[sid] = len(storm_ids)
                storm_ids.append(sid)
                storm_years.append(sd.year)
            H_dict[(storm_idx[sid], Z_IDX[zc])] = float(r["peak_surge_m"])

    n_storms = len(storm_ids)
    storm_years = np.array(storm_years, dtype=int)
    H_mat = np.zeros((n_storms, N_ZONES))
    for (si, zi), val in H_dict.items():
        H_mat[si, zi] = val

    # 4. Historical storm claims (sum repaired_sqm and settled_claim_nok_k per storm-zone)
    dmg_sqm_mat = np.zeros((n_storms, N_ZONES))
    cost_k_mat = np.zeros((n_storms, N_ZONES))
    claim_total_rows = 0
    claim_legacy_rows = 0
    with open(os.path.join(target_dir, "historical_storm_claims_2014_2025.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            claim_total_rows += 1
            raw_z = r["zone_code"]
            if raw_z.startswith("VK-"):
                claim_legacy_rows += 1
            zc = zmap[raw_z]
            si = storm_idx[r["storm_id"]]
            zi = Z_IDX[zc]
            dmg_sqm_mat[si, zi] += float(r["repaired_sqm"])
            cost_k_mat[si, zi] += float(r["settled_claim_nok_k"])

    dmg_ksqm = dmg_sqm_mat / 1000.0
    unit_cost_mat = np.where(dmg_sqm_mat > 50.0, cost_k_mat / np.maximum(1.0, dmg_sqm_mat), 0.0)
    gross_loss_mat = cost_k_mat / 1000.0  # NOK M
    R_storm = dmg_ksqm.sum(axis=1)

    # 5. Municipal cadastre elevation footprint (all-insurer building stock shares)
    cad_sqm = {z: np.zeros(3) for z in ZONES}
    b_idx = {b: i for i, b in enumerate(band_order)}
    cad_rows = 0
    with open(os.path.join(target_dir, "municipal_cadastre_elevation_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cad_rows += 1
            cad_sqm[r["zone_code"]][b_idx[r["elevation_band"]]] += float(r["all_insurer_floor_sqm"])
    cadastre_w = {z: cad_sqm[z] / np.sum(cad_sqm[z]) for z in ZONES}

    # 6. North Atlantic NAO monthly archive -> DJF winter mean per underwriting year
    nao_by_uy = {}
    nao_rows = 0
    with open(os.path.join(target_dir, "north_atlantic_nao_monthly_2008_2026.tsv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            nao_rows += 1
            if r["season_tag"] == "DJF_WINTER":
                nao_by_uy.setdefault(r["underwriting_year"], []).append(float(r["nao_index"]))

    # 7. Autumn/early-winter inland peril claims -> sum NOK M per underwriting year
    inland_by_uy = {}
    inland_rows = 0
    inland_legacy_rows = 0
    with open(os.path.join(target_dir, "inland_peril_claims_2008_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            inland_rows += 1
            if r["zone_code"].startswith("VK-"):
                inland_legacy_rows += 1
            uy = r["underwriting_year"]
            inland_by_uy[uy] = inland_by_uy.get(uy, 0.0) + float(r["settled_loss_nok_k"]) / 1000.0

    uys_sorted = sorted(nao_by_uy.keys())
    nao_18 = np.array([float(np.mean(nao_by_uy[uy])) for uy in uys_sorted])
    inland_18 = np.array([float(inland_by_uy[uy]) for uy in uys_sorted])

    return {
        "zone_names": zone_names,
        "zone_gauges": zone_gauges,
        "alloc_cap": alloc_cap,
        "design_h200": design_h200,
        "design_nao": design_nao,
        "treaty_attach": treaty_attach,
        "treaty_limit": treaty_limit,
        "band_thresh": band_thresh,
        "band_slope": band_slope,
        "band_cap": band_cap,
        "insured_ksqm": insured_ksqm,
        "active_si_m": active_si_m,
        "pol_active_counts": pol_active_counts,
        "n_storms": n_storms,
        "storm_years": storm_years,
        "H_mat": H_mat,
        "dmg_ksqm": dmg_ksqm,
        "R_storm": R_storm,
        "unit_cost_mat": unit_cost_mat,
        "gross_loss_mat": gross_loss_mat,
        "cadastre_w": cadastre_w,
        "uys_sorted": uys_sorted,
        "nao_18": nao_18,
        "inland_18": inland_18,
        "controls": {
            "pol_total_rows": pol_total_rows,
            "pol_active_total": sum(pol_active_counts.values()),
            "pol_legacy_rows": pol_legacy_rows,
            "claim_total_rows": claim_total_rows,
            "claim_legacy_rows": claim_legacy_rows,
            "gauge_rows": gauge_rows,
            "gauge_legacy_rows": gauge_legacy_rows,
            "cad_rows": cad_rows,
            "nao_rows": nao_rows,
            "inland_rows": inland_rows,
            "inland_legacy_rows": inland_legacy_rows,
            "n_storms": n_storms,
            "n_uys": len(uys_sorted),
            "draft_zones_excluded": draft_excluded,
            "expired_treaties_excluded": expired_treaties,
            "active_zones": len(alloc_cap),
        },
    }


def stage_damage_matrix(H, d):
    H = np.asarray(H, dtype=float)
    out = np.zeros((len(H), 3), dtype=float)
    for b in range(3):
        out[:, b] = np.minimum(d["band_cap"][b], d["band_slope"][b] * np.maximum(0.0, H - d["band_thresh"][b]))
    return out


def fit_s1(d, mode="nls"):
    H_mat = d["H_mat"]
    dmg = d["dmg_ksqm"]
    yrs = d["storm_years"]
    est_w = {}
    dmg200 = {}
    if mode == "cadastre":
        for z in ZONES:
            d200 = stage_damage_matrix([d["design_h200"][z]], d)[0]
            dmg200[z] = float(d["insured_ksqm"][z] * (d200 @ d["cadastre_w"][z]))
        return dmg200, d["cadastre_w"]
    if mode == "linear_ols":
        for zi, z in enumerate(ZONES):
            m = dmg[:, zi] > 0.05
            X = np.column_stack([np.ones(m.sum()), H_mat[m, zi]])
            b, *_ = np.linalg.lstsq(X, dmg[m, zi], rcond=None)
            dmg200[z] = float(max(0.1, b[0] + b[1] * d["design_h200"][z]))
        return dmg200, None
    if mode == "pooled_deconv":
        Ds, ys = [], []
        for zi, z in enumerate(ZONES):
            m = dmg[:, zi] > 0.05
            Ds.append(stage_damage_matrix(H_mat[m, zi], d))
            ys.append(dmg[m, zi] / d["insured_ksqm"][z])
        D = np.vstack(Ds)
        y = np.concatenate(ys)
        res = minimize(
            lambda p: float(np.sum((D @ np.array([p[0], p[1], 1.0 - p[0] - p[1]]) - y) ** 2)),
            x0=[0.33, 0.34], method="SLSQP",
            bounds=[(0.0, 1.0), (0.0, 1.0)],
            constraints={"type": "ineq", "fun": lambda p: 1.0 - p[0] - p[1]},
        )
        wp = np.array([res.x[0], res.x[1], max(0.0, 1.0 - res.x[0] - res.x[1])])
        for z in ZONES:
            d200 = stage_damage_matrix([d["design_h200"][z]], d)[0]
            dmg200[z] = float(d["insured_ksqm"][z] * (d200 @ wp))
        return dmg200, {z: wp for z in ZONES}
    if mode == "over":
        w_ov = np.array([0.95, 0.05, 0.0])
        for z in ZONES:
            dmg200[z] = float(d["insured_ksqm"][z] * (stage_damage_matrix([d["design_h200"][z]], d)[0] @ w_ov))
        return dmg200, {z: w_ov for z in ZONES}

    for zi, z in enumerate(ZONES):
        m = dmg[:, zi] > 0.05
        if mode == "recent_2017":
            m = m & (yrs >= 2017)
        D = stage_damage_matrix(H_mat[m, zi], d)
        y = dmg[m, zi] / d["insured_ksqm"][z]

        def loss_fn(w_vec):
            r = D @ w_vec - y
            if mode == "huber":
                dl = 0.015
                return float(np.sum(np.where(np.abs(r) <= dl, 0.5 * r ** 2, dl * (np.abs(r) - 0.5 * dl))))
            if mode == "weighted":
                return float(np.sum(np.maximum(0.05, y) * r ** 2))
            if mode == "soft_l1":
                return float(np.sum(np.sqrt(1.0 + (r / 0.015) ** 2) - 1.0))
            if mode == "trimmed":
                sq = np.sort(r ** 2)
                return float(np.sum(sq[:max(5, int(0.92 * len(sq)))]))
            return float(np.sum(r ** 2))

        res = minimize(
            loss_fn, x0=np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]), method="SLSQP",
            bounds=[(0.0, 1.0)] * 3,
            constraints={"type": "eq", "fun": lambda w_vec: float(np.sum(w_vec) - 1.0), "jac": lambda w_vec: np.ones(3)},
            options={"ftol": 1e-13, "maxiter": 500},
        )
        wh = np.clip(res.x, 0.0, 1.0)
        wh = wh / np.sum(wh)
        est_w[z] = wh
        d200 = stage_damage_matrix([d["design_h200"][z]], d)[0]
        dmg200[z] = float(d["insured_ksqm"][z] * (d200 @ wh))
    return dmg200, est_w


def fit_s2(d, R_200_total, mode="hinge_nls", dmg200_for_local=None):
    dmg = d["dmg_ksqm"]
    uc = d["unit_cost_mat"]
    R_s = d["R_storm"]
    yrs = d["storm_years"]

    if mode == "zone_mean":
        out = {}
        for zi, z in enumerate(ZONES):
            m = dmg[:, zi] > 0.05
            out[z] = float(np.average(uc[m, zi], weights=dmg[m, zi]))
        return out, None
    if mode == "local_reg":
        out = {}
        for zi, z in enumerate(ZONES):
            m = dmg[:, zi] > 0.05
            X = np.column_stack([np.ones(m.sum()), dmg[m, zi]])
            b, *_ = np.linalg.lstsq(X, uc[m, zi], rcond=None)
            out[z] = float(np.mean(uc[m, zi])) if b[1] < 0 else float(b[0] + b[1] * dmg200_for_local[z])
        return out, None
    if mode == "cutoff_basin":
        out = {}
        mb = R_s >= 55.0
        for zi, z in enumerate(ZONES):
            mm = mb & (dmg[:, zi] > 0.05)
            out[z] = float(np.mean(uc[mm, zi]))
        return out, None

    obs_z, obs_R, obs_uc, obs_w = [], [], [], []
    for s in range(d["n_storms"]):
        if mode == "recent_2017" and yrs[s] < 2017:
            continue
        if mode == "recent_2018" and yrs[s] < 2018:
            continue
        for zi in range(N_ZONES):
            if dmg[s, zi] > 0.05:
                obs_z.append(zi)
                obs_R.append(R_s[s])
                obs_uc.append(uc[s, zi])
                obs_w.append(dmg[s, zi])
    obs_z = np.array(obs_z, dtype=int)
    obs_R = np.array(obs_R)
    obs_uc = np.array(obs_uc)
    obs_w = np.array(obs_w)

    def pred_fn(p, R_arr, z_arr):
        bases = p[:N_ZONES]
        if mode == "smooth_power":
            K, beta, pwr = p[N_ZONES], p[N_ZONES + 1], p[N_ZONES + 2]
            mult = 1.0 + beta * (np.maximum(0.0, R_arr - K) / max(1.0, K)) ** pwr
        else:
            K, beta = p[N_ZONES], p[N_ZONES + 1]
            mult = 1.0 + beta * np.maximum(0.0, R_arr - K) / max(1.0, K)
        return bases[z_arr] * mult

    def loss_fn(p):
        r = pred_fn(p, obs_R, obs_z) - obs_uc
        if mode == "huber":
            dl = 0.12
            return float(np.sum(np.where(np.abs(r) <= dl, 0.5 * r ** 2, dl * (np.abs(r) - 0.5 * dl))))
        if mode == "lad":
            return float(np.sum(np.sqrt(r ** 2 + 1e-6)))
        if mode == "weighted":
            return float(np.sum(obs_w * r ** 2))
        if mode == "log_nls":
            rl = np.log(np.maximum(0.1, pred_fn(p, obs_R, obs_z))) - np.log(obs_uc)
            return float(np.sum(rl ** 2))
        return float(np.sum(r ** 2))

    x0 = [4.7] * N_ZONES + ([20.0, 0.20, 1.0] if mode == "smooth_power" else [20.0, 0.20])
    bnds = [(2.0, 10.0)] * N_ZONES + ([(10.0, 40.0), (0.0, 1.5), (0.85, 1.25)] if mode == "smooth_power" else [(10.0, 40.0), (0.0, 1.5)])
    res = minimize(loss_fn, x0=x0, method="L-BFGS-B", bounds=bnds)
    p_hat = res.x
    if mode == "over":
        return {z: float(p_hat[Z_IDX[z]] * 2.20) for z in ZONES}, p_hat
    uc200 = {z: float(pred_fn(p_hat, np.array([R_200_total]), np.array([Z_IDX[z]]))[0]) for z in ZONES}
    return uc200, p_hat


def fit_s3(d, mode="power_hinge"):
    nao = d["nao_18"]
    inl = d["inland_18"]
    if mode == "uncond_mean":
        return float(np.mean(inl)), None
    if mode == "linear_nao":
        X = np.column_stack([np.ones(len(nao)), nao])
        b, *_ = np.linalg.lstsq(X, inl, rcond=None)
        return float(b[0] + b[1] * d["design_nao"]), b
    if mode == "cutoff_nao":
        return float(np.mean(inl[nao > 1.0])), None
    if mode == "over":
        return float(d["treaty_attach"] + d["treaty_limit"] + 35.0), None

    if mode == "drop_oldest3":
        nao, inl = nao[3:], inl[3:]

    def pred(p, x):
        if mode == "piecewise_linear":
            return p[0] + p[1] * np.maximum(0.0, x + 0.4) + p[2] * np.maximum(0.0, x - p[3])
        if mode == "quadratic_pos":
            xp = np.maximum(0.0, x + 0.5)
            return p[0] + p[1] * xp + p[2] * xp ** 2
        if mode == "exp_curve":
            return p[0] + p[1] * np.exp(p[2] * x)
        return p[0] + p[1] * np.maximum(0.0, x + 0.4) + p[2] * np.maximum(0.0, x - 0.90) ** 1.35

    def loss(p):
        r = pred(p, nao) - inl
        if mode == "huber":
            dl = 8.0
            return float(np.sum(np.where(np.abs(r) <= dl, 0.5 * r ** 2, dl * (np.abs(r) - 0.5 * dl))))
        return float(np.sum(r ** 2))

    if mode == "piecewise_linear":
        res = minimize(loss, x0=[50.0, 25.0, 90.0, 0.9], method="L-BFGS-B", bounds=[(10, 120), (0, 80), (0, 250), (0.3, 1.5)])
    elif mode == "quadratic_pos":
        res = minimize(loss, x0=[50.0, 10.0, 20.0], method="L-BFGS-B", bounds=[(10, 120), (0, 100), (0, 100)])
    elif mode == "exp_curve":
        res = minimize(loss, x0=[40.0, 25.0, 0.8], method="L-BFGS-B", bounds=[(0, 120), (1, 100), (0.1, 1.8)])
    else:
        res = minimize(loss, x0=[50.0, 25.0, 80.0], method="L-BFGS-B", bounds=[(10, 120), (0, 80), (0, 250)])
    return float(pred(res.x, np.array([d["design_nao"]]))[0]), res.x


def assemble(d, dmg200, uc200, e_inland):
    gross = {z: float(dmg200[z] * uc200[z]) for z in ZONES}
    tot_gross = sum(gross.values())
    A, L = d["treaty_attach"], d["treaty_limit"]
    tot_pay = min(L, max(0.0, e_inland + tot_gross - A))
    inl_pay = min(L, max(0.0, e_inland - A))
    rem_pool = float(max(0.0, tot_pay - inl_pay))
    margins, treaty_z, tiers = {}, {}, {}
    for z in ZONES:
        tz = rem_pool * (gross[z] / tot_gross) if tot_gross > 0 else 0.0
        treaty_z[z] = float(tz)
        margins[z] = float(d["alloc_cap"][z] - gross[z] + tz)
        tiers[z] = tier_name(margins[z])
    figs = {
        "C1_sogn_dmg_ksqm": float(dmg200["SOGN-YTRE"]),
        "C2_bergen_unit_cost_k": float(uc200["BERGEN-S"]),
        "C3_remaining_treaty_m": float(rem_pool),
    }
    for z in ZONES:
        figs[f"A_{z.replace('-', '_')}"] = margins[z]
    figs["A_portfolio_mean_margin_m"] = float(np.mean([margins[z] for z in ZONES]))
    figs["A_total_shortfall_m"] = float(sum(max(0.0, -margins[z]) for z in ZONES))
    return {
        "dmg200": dmg200, "uc200": uc200, "gross": gross, "tot_gross": tot_gross,
        "e_inland": float(e_inland), "rem_pool": rem_pool, "treaty_z": treaty_z,
        "margins": margins, "tiers": tiers, "figures": figs,
    }


def falsify(d, s1_type, s2_type, s3_type):
    sogn_i = Z_IDX["SOGN-YTRE"]
    m1 = d["H_mat"][:, sogn_i] >= 2.30
    D1 = stage_damage_matrix(d["H_mat"][m1, sogn_i], d)
    obs1 = d["dmg_ksqm"][m1, sogn_i]
    if s1_type == "golden":
        _, est_w = fit_s1(d, "nls")
        pred1 = d["insured_ksqm"]["SOGN-YTRE"] * (D1 @ est_w["SOGN-YTRE"])
    elif s1_type == "cadastre":
        pred1 = d["insured_ksqm"]["SOGN-YTRE"] * (D1 @ d["cadastre_w"]["SOGN-YTRE"])
    elif s1_type == "pooled":
        _, wp = fit_s1(d, "pooled_deconv")
        pred1 = d["insured_ksqm"]["SOGN-YTRE"] * (D1 @ wp["SOGN-YTRE"])
    elif s1_type == "linear":
        ms = d["dmg_ksqm"][:, sogn_i] > 0.05
        X = np.column_stack([np.ones(ms.sum()), d["H_mat"][ms, sogn_i]])
        b, *_ = np.linalg.lstsq(X, d["dmg_ksqm"][ms, sogn_i], rcond=None)
        pred1 = b[0] + b[1] * d["H_mat"][m1, sogn_i]
    else:
        pred1 = d["insured_ksqm"]["SOGN-YTRE"] * (D1 @ np.array([0.95, 0.05, 0.0]))
    f1 = float(100.0 * np.mean(np.abs(pred1 - obs1)) / np.mean(obs1))

    m2_s = d["R_storm"] >= 55.0
    errs2 = []
    if s2_type == "golden":
        _, p_hat = fit_s2(d, 80.0, "hinge_nls")
        bases, K, beta = p_hat[:N_ZONES], p_hat[N_ZONES], p_hat[N_ZONES + 1]
        for s in np.where(m2_s)[0]:
            mult = 1.0 + beta * max(0.0, d["R_storm"][s] - K) / K
            for zi in range(N_ZONES):
                if d["dmg_ksqm"][s, zi] > 0.05:
                    errs2.append(abs(bases[zi] * mult - d["unit_cost_mat"][s, zi]) / d["unit_cost_mat"][s, zi])
    elif s2_type == "mean":
        zm, _ = fit_s2(d, 80.0, "zone_mean")
        for s in np.where(m2_s)[0]:
            for zi, z in enumerate(ZONES):
                if d["dmg_ksqm"][s, zi] > 0.05:
                    errs2.append(abs(zm[z] - d["unit_cost_mat"][s, zi]) / d["unit_cost_mat"][s, zi])
    elif s2_type == "local":
        for zi, z in enumerate(ZONES):
            m = d["dmg_ksqm"][:, zi] > 0.05
            X = np.column_stack([np.ones(m.sum()), d["dmg_ksqm"][m, zi]])
            b, *_ = np.linalg.lstsq(X, d["unit_cost_mat"][m, zi], rcond=None)
            for s in np.where(m2_s)[0]:
                if d["dmg_ksqm"][s, zi] > 0.05:
                    p = (b[0] + b[1] * d["dmg_ksqm"][s, zi]) if b[1] > 0 else np.mean(d["unit_cost_mat"][m, zi])
                    errs2.append(abs(p - d["unit_cost_mat"][s, zi]) / d["unit_cost_mat"][s, zi])
    else:
        _, p_hat = fit_s2(d, 80.0, "hinge_nls")
        for s in np.where(m2_s)[0]:
            for zi in range(N_ZONES):
                if d["dmg_ksqm"][s, zi] > 0.05:
                    errs2.append(abs(p_hat[zi] * 2.20 - d["unit_cost_mat"][s, zi]) / d["unit_cost_mat"][s, zi])
    f2 = float(100.0 * np.mean(errs2))

    m3 = d["nao_18"] >= 1.70
    obs3 = d["inland_18"][m3]
    if s3_type == "golden":
        _, p3 = fit_s3(d, "power_hinge")
        pred3 = p3[0] + p3[1] * np.maximum(0.0, d["nao_18"][m3] + 0.4) + p3[2] * np.maximum(0.0, d["nao_18"][m3] - 0.90) ** 1.35
    elif s3_type == "uncond":
        pred3 = np.full(m3.sum(), float(np.mean(d["inland_18"])))
    elif s3_type == "linear":
        _, b = fit_s3(d, "linear_nao")
        pred3 = b[0] + b[1] * d["nao_18"][m3]
    else:
        pred3 = np.full(m3.sum(), d["treaty_attach"] + d["treaty_limit"] + 35.0)
    f3 = float(100.0 * np.mean(np.abs(pred3 - obs3)) / np.mean(obs3))
    return {"f1": f1, "f2": f2, "f3": f3, "sum": f1 + f2 + f3}


def run_all(target_dir):
    d = load_pack(target_dir)
    dmg_g, est_w = fit_s1(d, "nls")
    R200_g = sum(dmg_g.values())
    uc_g, s2_params = fit_s2(d, R200_g, "hinge_nls")
    e_inl_g, s3_params = fit_s3(d, "power_hinge")
    r_gold = assemble(d, dmg_g, uc_g, e_inl_g)

    dmg_cad, _ = fit_s1(d, "cadastre")
    uc_mean, _ = fit_s2(d, R200_g, "zone_mean")
    e_inl_unc, _ = fit_s3(d, "uncond_mean")
    r_ref = assemble(d, dmg_cad, uc_mean, e_inl_unc)

    dmg_lin, _ = fit_s1(d, "linear_ols")
    uc_loc, _ = fit_s2(d, R200_g, "local_reg", dmg200_for_local=dmg_lin)
    e_inl_lin, _ = fit_s3(d, "linear_nao")
    r_rig = assemble(d, dmg_lin, uc_loc, e_inl_lin)

    dmg_pool, _ = fit_s1(d, "pooled_deconv")
    uc_loc_g, _ = fit_s2(d, R200_g, "local_reg", dmg200_for_local=dmg_g)
    r_ofs1 = assemble(d, dmg_pool, uc_g, e_inl_g)
    r_ofs2 = assemble(d, dmg_g, uc_loc_g, e_inl_g)
    r_ofs3 = assemble(d, dmg_g, uc_g, e_inl_lin)

    uc_g_cad, _ = fit_s2(d, sum(dmg_cad.values()), "hinge_nls")
    r_d1 = assemble(d, dmg_cad, uc_g_cad, e_inl_g)
    r_d2 = assemble(d, dmg_g, uc_mean, e_inl_g)
    r_d3 = assemble(d, dmg_g, uc_g, e_inl_unc)
    r_f1 = assemble(d, dmg_g, uc_mean, e_inl_unc)
    r_f2 = assemble(d, dmg_cad, uc_g_cad, e_inl_unc)
    r_f3 = assemble(d, dmg_cad, uc_mean, e_inl_g)

    dmg_ov, _ = fit_s1(d, "over")
    uc_ov, _ = fit_s2(d, R200_g, "over")
    e_inl_ov, _ = fit_s3(d, "over")
    r_gen = assemble(d, dmg_ov, uc_ov, e_inl_ov)
    r_ov1 = assemble(d, dmg_ov, uc_g, e_inl_g)
    r_ov2 = assemble(d, dmg_g, uc_ov, e_inl_g)
    r_ov3 = assemble(d, dmg_g, uc_g, e_inl_ov)

    uc_cut, _ = fit_s2(d, R200_g, "cutoff_basin")
    e_inl_cut, _ = fit_s3(d, "cutoff_nao")
    r_cut = assemble(d, dmg_lin, uc_cut, e_inl_cut)

    # Direct raw historical mean loss
    dir_m = {}
    for zi, z in enumerate(ZONES):
        m = d["dmg_ksqm"][:, zi] > 0.05
        avg_loss = float(np.mean(d["gross_loss_mat"][m, zi]))
        dir_m[z] = float(d["alloc_cap"][z] - avg_loss + d["treaty_limit"] / N_ZONES)
    r_dir = {
        "margins": dir_m,
        "tiers": {z: tier_name(dir_m[z]) for z in ZONES},
        "figures": {
            "C1_sogn_dmg_ksqm": float(np.mean(d["dmg_ksqm"][d["dmg_ksqm"][:, Z_IDX["SOGN-YTRE"]] > 0.05, Z_IDX["SOGN-YTRE"]])),
            "C2_bergen_unit_cost_k": uc_mean["BERGEN-S"],
            "C3_remaining_treaty_m": d["treaty_limit"],
            **{f"A_{z.replace('-', '_')}": dir_m[z] for z in ZONES},
            "A_portfolio_mean_margin_m": float(np.mean([dir_m[z] for z in ZONES])),
            "A_total_shortfall_m": float(sum(max(0.0, -dir_m[z]) for z in ZONES)),
        },
    }

    # 216-combo Cartesian variant battery
    s1_modes = ["nls", "huber", "weighted", "soft_l1", "recent_2017", "trimmed"]
    s2_modes = ["hinge_nls", "huber", "lad", "weighted", "recent_2018", "smooth_power"]
    s3_modes = ["power_hinge", "huber", "piecewise_linear", "quadratic_pos", "exp_curve", "drop_oldest3"]
    s1_c = {m: fit_s1(d, m)[0] for m in s1_modes}
    s3_c = {m: fit_s3(d, m)[0] for m in s3_modes}

    oat_variants = {}
    for m1 in s1_modes:
        oat_variants[f"S1_{m1}"] = assemble(d, s1_c[m1], fit_s2(d, sum(s1_c[m1].values()), "hinge_nls")[0], e_inl_g)
    for m2 in s2_modes:
        oat_variants[f"S2_{m2}"] = assemble(d, dmg_g, fit_s2(d, R200_g, m2)[0], e_inl_g)
    for m3 in s3_modes:
        oat_variants[f"S3_{m3}"] = assemble(d, dmg_g, uc_g, s3_c[m3])

    cart_figs = {k: [] for k in r_gold["figures"]}
    cart_flips = 0
    cart_rank_swaps = 0
    gold_rank = sorted(ZONES, key=lambda z: -r_gold["margins"][z])
    for m1 in s1_modes:
        R_m1 = sum(s1_c[m1].values())
        s2_c = {m2: fit_s2(d, R_m1, m2)[0] for m2 in s2_modes}
        for m2 in s2_modes:
            for m3 in s3_modes:
                vr = assemble(d, s1_c[m1], s2_c[m2], s3_c[m3])
                for k, val in vr["figures"].items():
                    cart_figs[k].append(val)
                if vr["tiers"] != r_gold["tiers"]:
                    cart_flips += 1
                if sorted(ZONES, key=lambda z: -vr["margins"][z]) != gold_rank:
                    cart_rank_swaps += 1

    # 6 fitted-input perturbations (+/- 4% on S1/S2, +/- 5% on S3)
    perturbations = {}
    for pname, d_sc, u_sc, e_sc in [
        ("S1_-4pct", 0.96, 1.0, 1.0), ("S1_+4pct", 1.04, 1.0, 1.0),
        ("S2_-4pct", 1.0, 0.96, 1.0), ("S2_+4pct", 1.0, 1.04, 1.0),
        ("S3_-5pct", 1.0, 1.0, 0.95), ("S3_+5pct", 1.0, 1.0, 1.05),
    ]:
        pr = assemble(
            d,
            {z: dmg_g[z] * d_sc for z in ZONES},
            {z: uc_g[z] * u_sc for z in ZONES},
            e_inl_g * e_sc,
        )
        n_flips = sum(1 for z in ZONES if pr["tiers"][z] != r_gold["tiers"][z])
        perturbations[pname] = {"margins": {z: round(pr["margins"][z], 2) for z in ZONES}, "n_flips": n_flips}

    fal = {
        "golden": falsify(d, "golden", "golden", "golden"),
        "rigorous": falsify(d, "linear", "local", "linear"),
        "reflex": falsify(d, "cadastre", "mean", "uncond"),
        "ofs": falsify(d, "pooled", "local", "linear"),
        "cutoff": falsify(d, "linear", "mean", "uncond"),
        "over": falsify(d, "over", "over", "over"),
    }

    return {
        "data": d,
        "est_w": est_w,
        "s2_params": s2_params,
        "s3_params": s3_params,
        "R200_g": R200_g,
        "routes": {
            "golden": r_gold, "reflex": r_ref, "rigorous": r_rig, "direct": r_dir,
            "drop_S1": r_d1, "drop_S2": r_d2, "drop_S3": r_d3,
            "fix_S1": r_f1, "fix_S2": r_f2, "fix_S3": r_f3,
            "ofs_S1": r_ofs1, "ofs_S2": r_ofs2, "ofs_S3": r_ofs3,
            "generous": r_gen, "cutoff": r_cut,
            "over_S1": r_ov1, "over_S2": r_ov2, "over_S3": r_ov3,
        },
        "oat_variants": oat_variants,
        "cart_figs": cart_figs,
        "cart_n": len(s1_modes) * len(s2_modes) * len(s3_modes),
        "cart_flips": cart_flips,
        "cart_rank_swaps": cart_rank_swaps,
        "perturbations": perturbations,
        "falsification": fal,
    }


if __name__ == "__main__":
    out = run_all(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target"))
    print("Golden margins:", {z: round(out["routes"]["golden"]["margins"][z], 2) for z in ZONES})
    print("Cart flips:", out["cart_flips"], "rank swaps:", out["cart_rank_swaps"], "pert flips:", {k: v["n_flips"] for k, v in out["perturbations"].items()})
    print("Falsification:", {k: round(v["sum"], 2) for k, v in out["falsification"].items()})
