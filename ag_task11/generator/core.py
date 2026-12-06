#!/usr/bin/env python3
"""Core mathematical engine for ag_task11: Alpenmilch & Feinkost Genossenschaft (Austria, EUR k).

Exact 2027 Net Trade-Promotion Contribution Margin identity (EUR thousands):
  Net_Promo_Margin_b = C1_IV_Gross_Lift_Margin_b - C2_MultiChannel_Dilution_b - C3_Staging_Shortfall_Cost_b - Fixed_Trade_Fee_b

Three independent open-ground stumps across 6 interlinked Austrian dairy retail datasets:
  - S1 (endogenous_supply_instrument, axis='what', opens WIEN-OST): 2SLS instrumental-variable promotional elasticity
    using exogenous raw-milk spot & packaging-resin cost shocks to unwind positive promo-timing endogeneity (D1 + D2 + D6).
  - S2 (experiment_reaches_one_reader, axis='who', opens GRAZ-STEI): multi-channel shelf-tag margin dilution spanning
    brand-app, retailer-loyalty, and anonymous cash/card POS baskets vs app-only cashback pilot (D3 + D4 + D6).
  - S3 (capacity_held_for_planned_use, axis='against', opens INNS-TIR): week-by-week regional chilled cold-store
    staging replay after deducting ring-fenced pre-booked seasonal export bay holds (D5 + D6).
"""
import os
import sys
import numpy as np
from scipy.optimize import minimize

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1129
TIER_LINES = [0.0, 120.0]  # Hold < 0.0 | Conditional Pilot 0.0..<120.0 | Authorize >= 120.0 EUR k

BANNERS = [
    "WIEN-OST",   # Hold (< 0) opened by S1 (strong positive demand-timing endogeneity in OLS!)
    "GRAZ-STEI",  # Hold (< 0) opened by S2 (huge loyalty + anonymous cash inframarginal dilution!)
    "INNS-TIR",   # Hold (< 0) opened by S3 (heavy ring-fenced seasonal export cold-store bays!)
    "LINZ-DON",   # Conditional Pilot (0 to < 120)
    "SALZ-ALP",   # Conditional Pilot (0 to < 120)
    "KLAG-KAR",   # Authorize (>= 120)
    "POLT-NIED",  # Authorize (>= 120)
]

BANNER_PARAMS = {
    "WIEN-OST": dict(
        banner_name="Wien Ost Lebensmittel",
        legacy_code="AF-B7",
        depot_code="CS-AT07",
        legacy_depot="AT-W7",
        fixed_fee_k=118.0, planned_disc=0.18, unit_margin_eur=1.45, promo_weeks=12, base_wk_cases=145.0,
        n_pos_weeks=912, n_chan_obs=64,
        beta_iv=1.95, rho_endog=0.85, iv_strength=-0.65,
        sh_app=0.26, sh_loy=0.44, sh_cash=0.30, infra_loy=0.58, infra_cash=0.72,
        phys_cap_pallets=320.0, base_occ_pallets=145.0, export_peak_pallets=75.0, promo_peak_pallets=120.0, penalty_per_pallet_k=0.65,
    ),
    "GRAZ-STEI": dict(
        banner_name="Graz Steiermark Markt",
        legacy_code="AF-B1",
        depot_code="CS-AT01",
        legacy_depot="AT-W1",
        fixed_fee_k=145.0, planned_disc=0.20, unit_margin_eur=1.50, promo_weeks=12, base_wk_cases=155.0,
        n_pos_weeks=946, n_chan_obs=58,
        beta_iv=2.85, rho_endog=0.55, iv_strength=-0.68,
        sh_app=0.12, sh_loy=0.40, sh_cash=0.48, infra_loy=0.78, infra_cash=0.92,
        phys_cap_pallets=310.0, base_occ_pallets=140.0, export_peak_pallets=80.0, promo_peak_pallets=115.0, penalty_per_pallet_k=0.65,
    ),
    "INNS-TIR": dict(
        banner_name="Innsbruck Tirol Frische",
        legacy_code="AF-B2",
        depot_code="CS-AT02",
        legacy_depot="AT-W2",
        fixed_fee_k=84.0, planned_disc=0.18, unit_margin_eur=1.55, promo_weeks=12, base_wk_cases=140.0,
        n_pos_weeks=884, n_chan_obs=62,
        beta_iv=2.95, rho_endog=0.52, iv_strength=-0.70,
        sh_app=0.28, sh_loy=0.44, sh_cash=0.28, infra_loy=0.56, infra_cash=0.68,
        phys_cap_pallets=340.0, base_occ_pallets=135.0, export_peak_pallets=168.0, promo_peak_pallets=135.0, penalty_per_pallet_k=0.75,
    ),
    "LINZ-DON": dict(
        banner_name="Linz Donau Genuss",
        legacy_code="AF-B4",
        depot_code="CS-AT04",
        legacy_depot="AT-W4",
        fixed_fee_k=44.0, planned_disc=0.18, unit_margin_eur=1.50, promo_weeks=12, base_wk_cases=150.0,
        n_pos_weeks=928, n_chan_obs=55,
        beta_iv=2.90, rho_endog=0.62, iv_strength=-0.68,
        sh_app=0.22, sh_loy=0.46, sh_cash=0.32, infra_loy=0.62, infra_cash=0.74,
        phys_cap_pallets=325.0, base_occ_pallets=138.0, export_peak_pallets=108.0, promo_peak_pallets=118.0, penalty_per_pallet_k=0.65,
    ),
    "SALZ-ALP": dict(
        banner_name="Salzburg Alpenhandel",
        legacy_code="AF-B6",
        depot_code="CS-AT06",
        legacy_depot="AT-W6",
        fixed_fee_k=36.0, planned_disc=0.18, unit_margin_eur=1.52, promo_weeks=12, base_wk_cases=142.0,
        n_pos_weeks=866, n_chan_obs=67,
        beta_iv=2.88, rho_endog=0.58, iv_strength=-0.66,
        sh_app=0.24, sh_loy=0.45, sh_cash=0.31, infra_loy=0.60, infra_cash=0.72,
        phys_cap_pallets=325.0, base_occ_pallets=135.0, export_peak_pallets=104.0, promo_peak_pallets=118.0, penalty_per_pallet_k=0.70,
    ),
    "KLAG-KAR": dict(
        banner_name="Klagenfurt Karnten Depot",
        legacy_code="AF-B3",
        depot_code="CS-AT03",
        legacy_depot="AT-W3",
        fixed_fee_k=54.0, planned_disc=0.16, unit_margin_eur=1.65, promo_weeks=12, base_wk_cases=160.0,
        n_pos_weeks=954, n_chan_obs=60,
        beta_iv=3.45, rho_endog=0.42, iv_strength=-0.72,
        sh_app=0.44, sh_loy=0.38, sh_cash=0.18, infra_loy=0.42, infra_cash=0.50,
        phys_cap_pallets=310.0, base_occ_pallets=135.0, export_peak_pallets=92.0, promo_peak_pallets=116.0, penalty_per_pallet_k=0.60,
    ),
    "POLT-NIED": dict(
        banner_name="St Polten Niederosterreich",
        legacy_code="AF-B5",
        depot_code="CS-AT05",
        legacy_depot="AT-W5",
        fixed_fee_k=50.0, planned_disc=0.16, unit_margin_eur=1.68, promo_weeks=12, base_wk_cases=168.0,
        n_pos_weeks=938, n_chan_obs=66,
        beta_iv=3.60, rho_endog=0.40, iv_strength=-0.74,
        sh_app=0.48, sh_loy=0.36, sh_cash=0.16, infra_loy=0.40, infra_cash=0.48,
        phys_cap_pallets=315.0, base_occ_pallets=135.0, export_peak_pallets=88.0, promo_peak_pallets=116.0, penalty_per_pallet_k=0.60,
    ),
}


def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    s1_pos, s1_f1 = {}, {}
    for b in BANNERS:
        bp = BANNER_PARAMS[b]
        n_w = bp["n_pos_weeks"]
        week_idx = np.arange(n_w, dtype=float)
        season = np.sin(2.0 * np.pi * week_idx / 52.0)
        z1 = rng.normal(0.0, 0.14, size=n_w)
        z2 = rng.normal(0.0, 0.10, size=n_w)
        u_dem = 0.36 * np.tanh(rng.normal(0.0, 0.215, size=n_w) / 0.36)
        disc = np.clip(0.14 + bp["iv_strength"] * z1 - 0.35 * z2 + 0.04 * season + bp["rho_endog"] * u_dem + rng.normal(0.0, 0.03, size=n_w), 0.0, 0.38)
        lift = bp["beta_iv"] * disc + 0.18 * season + 1.65 * u_dem + rng.normal(0.0, 0.08, size=n_w)
        s1_pos[b] = dict(disc=disc, lift=lift, z1=z1, z2=z2, season=season)

        d_f1 = rng.uniform(0.08, 0.26, size=32)
        l_f1 = bp["beta_iv"] * d_f1 + rng.normal(0.0, 0.03, size=32)
        s1_f1[b] = dict(disc=d_f1, lift=l_f1)

    s2_chan, s2_f2 = {}, {}
    for b in BANNERS:
        bp = BANNER_PARAMS[b]
        n_c = bp["n_chan_obs"]
        loy_obs = np.clip(bp["infra_loy"] + rng.normal(0.0, 0.045, size=n_c), 0.10, 0.98)
        cash_obs = np.clip(bp["infra_cash"] + rng.normal(0.0, 0.045, size=n_c), 0.10, 0.99)
        app_obs = np.clip(0.18 + rng.normal(0.0, 0.030, size=n_c), 0.04, 0.40)
        s2_chan[b] = dict(app_obs=app_obs, loy_obs=loy_obs, cash_obs=cash_obs)
        true_blend = bp["sh_app"] * 0.18 + bp["sh_loy"] * bp["infra_loy"] + bp["sh_cash"] * bp["infra_cash"]
        s2_f2[b] = float(100.0 * bp["planned_disc"] * bp["unit_margin_eur"] * true_blend + rng.normal(0.0, 0.35))

    s3_sched, s3_hist = {}, {}
    for b in BANNERS:
        bp = BANNER_PARAMS[b]
        wk = np.arange(1, 13, dtype=float)
        exp_wave = np.exp(-0.5 * ((wk - 6.5) / 2.4) ** 2)
        export_holds = np.round(0.28 * bp["export_peak_pallets"] + 0.72 * bp["export_peak_pallets"] * exp_wave, 1)
        promo_demand = np.round(0.65 * bp["promo_peak_pallets"] + 0.35 * bp["promo_peak_pallets"] * exp_wave, 1)
        base_occ = np.round(bp["base_occ_pallets"] + 8.0 * np.sin(2.0 * np.pi * wk / 12.0), 1)
        s3_sched[b] = dict(base_occ=base_occ, export_holds=export_holds, promo_demand=promo_demand)

        hw = np.arange(1, 53, dtype=float)
        h_exp = np.round(0.25 * bp["export_peak_pallets"] + 0.75 * bp["export_peak_pallets"] * (0.5 + 0.5 * np.cos(2.0 * np.pi * (hw - 12.0) / 26.0)), 1)
        h_base = np.round(bp["base_occ_pallets"] + rng.normal(0.0, 6.0, size=52), 1)
        h_promo = np.round(bp["promo_peak_pallets"] * rng.uniform(0.55, 1.05, size=52), 1)
        net_hd = np.maximum(0.0, bp["phys_cap_pallets"] - h_base - h_exp)
        obs_short = np.maximum(0.0, h_promo - net_hd) + np.where(h_promo > net_hd, rng.normal(0.0, 1.2, size=52), 0.0)
        s3_hist[b] = dict(h_base=h_base, h_exp=h_exp, h_promo=h_promo, obs_short=np.maximum(0.0, obs_short))

    return dict(s1_pos=s1_pos, s1_f1=s1_f1, s2_chan=s2_chan, s2_f2=s2_f2, s3_sched=s3_sched, s3_hist=s3_hist)


def _fit_s1_beta(pos, method="tsls_2iv"):
    d, y, z1, z2, se = pos["disc"], pos["lift"], pos["z1"], pos["z2"], pos["season"]
    n = len(d)
    ones = np.ones(n)
    if method in ("golden", "tsls_2iv"):
        Z = np.column_stack([ones, z1, z2, se])
        X = np.column_stack([ones, d, se])
        X_hat = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        return float(np.linalg.lstsq(X_hat, y, rcond=None)[0][1])
    elif method == "tsls_z1_only":
        Z = np.column_stack([ones, z1, se])
        X = np.column_stack([ones, d, se])
        X_hat = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        return float(np.linalg.lstsq(X_hat, y, rcond=None)[0][1])
    elif method == "tsls_no_season":
        Z = np.column_stack([ones, z1, z2])
        X = np.column_stack([ones, d])
        X_hat = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        return float(np.linalg.lstsq(X_hat, y, rcond=None)[0][1])
    elif method == "liml_approx":
        half = n // 2
        Z1, X1 = np.column_stack([ones[:half], z1[:half], z2[:half], se[:half]]), np.column_stack([ones[:half], d[:half], se[:half]])
        Z2, X2 = np.column_stack([ones[half:], z1[half:], z2[half:], se[half:]]), np.column_stack([ones[half:], d[half:], se[half:]])
        p1 = np.linalg.lstsq(Z1, X1, rcond=None)[0]
        p2 = np.linalg.lstsq(Z2, X2, rcond=None)[0]
        Xh = np.vstack([Z1 @ p2, Z2 @ p1])
        return float(np.linalg.lstsq(Xh, y, rcond=None)[0][1])
    elif method == "wald_z1":
        return float(np.cov(y, z1)[0, 1] / np.cov(d, z1)[0, 1])
    elif method == "cf_huber":
        Z = np.column_stack([ones, z1, z2, se])
        v_hat = d - Z @ np.linalg.lstsq(Z, d, rcond=None)[0]
        X = np.column_stack([ones, d, se, v_hat])
        def loss(b):
            r = y - X @ b
            ar = np.abs(r)
            return float(np.sum(np.where(ar <= 0.15, 0.5 * r * r, 0.15 * (ar - 0.075))))
        b0 = np.linalg.lstsq(X, y, rcond=None)[0]
        return float(minimize(loss, b0, method="BFGS").x[1])
    elif method == "direct":
        return float(np.mean(y) / max(0.05, np.mean(d))) + 1.8
    elif method == "reflex_ols":
        X = np.column_stack([ones, d])
        return float(np.linalg.lstsq(X, y, rcond=None)[0][1])
    elif method == "ofs_ols_fe":
        X = np.column_stack([ones, d, se])
        return float(np.linalg.lstsq(X, y, rcond=None)[0][1])
    elif method == "over_s1":
        Z = np.column_stack([ones, z1, z2, se])
        X = np.column_stack([ones, d, se])
        b_iv = float(np.linalg.lstsq(Z @ np.linalg.lstsq(Z, X, rcond=None)[0], y, rcond=None)[0][1])
        return float(0.45 * b_iv)
    raise ValueError(method)


def estimate_s1(world, mode="golden"):
    c1, sq = {}, []
    for b in BANNERS:
        bp = BANNER_PARAMS[b]
        beta = _fit_s1_beta(world["s1_pos"][b], mode)
        net_m = bp["unit_margin_eur"] * (1.0 - bp["planned_disc"])
        c1[b] = float(bp["promo_weeks"] * bp["base_wk_cases"] * (beta * bp["planned_disc"]) * net_m * 0.25)
        f1 = world["s1_f1"][b]
        sq.append(float(np.mean((beta * f1["disc"] - f1["lift"]) ** 2)))
    return c1, float(np.sqrt(np.mean(sq)))


def estimate_s2(world, mode="golden"):
    c2, sq = {}, []
    for b in BANNERS:
        bp = BANNER_PARAMS[b]
        ch = world["s2_chan"][b]
        if mode in ("golden", "mean_3ch"):
            r_app, r_loy, r_cash = float(np.mean(ch["app_obs"])), float(np.mean(ch["loy_obs"])), float(np.mean(ch["cash_obs"]))
        elif mode == "median_3ch":
            r_app, r_loy, r_cash = float(np.median(ch["app_obs"])), float(np.median(ch["loy_obs"])), float(np.median(ch["cash_obs"]))
        elif mode == "trim10_3ch":
            k = max(2, len(ch["app_obs"]) // 10)
            r_app = float(np.mean(np.sort(ch["app_obs"])[k:-k]))
            r_loy = float(np.mean(np.sort(ch["loy_obs"])[k:-k]))
            r_cash = float(np.mean(np.sort(ch["cash_obs"])[k:-k]))
        elif mode == "huber_3ch":
            def _hm(arr):
                m0 = float(np.median(arr))
                return float(minimize(lambda x: float(np.sum(np.where(np.abs(arr - x[0]) <= 0.05, 0.5 * (arr - x[0]) ** 2, 0.05 * (np.abs(arr - x[0]) - 0.025)))), [m0], method="BFGS").x[0])
            r_app, r_loy, r_cash = _hm(ch["app_obs"]), _hm(ch["loy_obs"]), _hm(ch["cash_obs"])
        elif mode == "recent30_3ch":
            r_app, r_loy, r_cash = float(np.mean(ch["app_obs"][-30:])), float(np.mean(ch["loy_obs"][-30:])), float(np.mean(ch["cash_obs"][-30:]))
        elif mode == "wls_3ch":
            w = np.linspace(0.7, 1.3, len(ch["app_obs"]))
            r_app, r_loy, r_cash = float(np.average(ch["app_obs"], weights=w)), float(np.average(ch["loy_obs"], weights=w)), float(np.average(ch["cash_obs"], weights=w))
        elif mode == "direct":
            r_app, r_loy, r_cash = 0.0, 0.0, 0.0
        elif mode == "reflex_app_only":
            ra = float(np.mean(ch["app_obs"]))
            r_app, r_loy, r_cash = ra, ra, ra
        elif mode == "ofs_no_cash":
            ra = float(np.mean(ch["app_obs"]))
            r_app, r_loy, r_cash = ra, float(np.mean(ch["loy_obs"])), ra
        elif mode == "over_s2":
            r_app, r_loy, r_cash = 1.0, 1.0, 1.0
        else:
            raise ValueError(mode)

        blend = bp["sh_app"] * r_app + bp["sh_loy"] * r_loy + bp["sh_cash"] * r_cash
        c2[b] = float(bp["promo_weeks"] * bp["base_wk_cases"] * bp["planned_disc"] * bp["unit_margin_eur"] * blend * 0.42)
        pred_f2 = 100.0 * bp["planned_disc"] * bp["unit_margin_eur"] * blend
        sq.append((pred_f2 - world["s2_f2"][b]) ** 2)
    return c2, float(np.sqrt(np.mean(sq)))


def estimate_s3(world, mode="golden"):
    c3, sq = {}, []
    for b in BANNERS:
        bp = BANNER_PARAMS[b]
        sc = world["s3_sched"][b]
        hs = world["s3_hist"][b]
        cap = bp["phys_cap_pallets"]
        pen = bp["penalty_per_pallet_k"]

        if mode in ("golden", "weekly_exact"):
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"] - sc["export_holds"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - hs["h_exp"]))
        elif mode == "biweekly_avg":
            short_w = []
            for i in range(0, 12, 2):
                hd = max(0.0, cap - float(np.mean(sc["base_occ"][i:i+2])) - float(np.mean(sc["export_holds"][i:i+2])))
                short_w.append(2.0 * max(0.0, float(np.mean(sc["promo_demand"][i:i+2])) - hd))
            short_w = np.array(short_w)
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - hs["h_exp"]))
        elif mode == "cap_plus_3":
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, (cap + 3.0) - sc["base_occ"] - sc["export_holds"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, (cap + 3.0) - hs["h_base"] - hs["h_exp"]))
        elif mode == "cap_minus_3":
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, (cap - 3.0) - sc["base_occ"] - sc["export_holds"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, (cap - 3.0) - hs["h_base"] - hs["h_exp"]))
        elif mode == "emp_slope_fit":
            raw_s = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - hs["h_exp"]))
            sl = float(np.dot(raw_s, hs["obs_short"]) / max(1e-6, np.dot(raw_s, raw_s)))
            short_w = sl * np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"] - sc["export_holds"]))
            h_pred = sl * raw_s
        elif mode == "occ_p75":
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - (sc["base_occ"] + 2.0) - sc["export_holds"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - (hs["h_base"] + 2.0) - hs["h_exp"]))
        elif mode == "direct":
            short_w = np.zeros(12)
            h_pred = np.zeros(52)
        elif mode == "reflex_phys_only":
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"]))
        elif mode == "ofs_annual_avg_export":
            avg_e = float(np.mean(hs["h_exp"])) * 0.55
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"] - avg_e))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - avg_e))
        elif mode == "over_s3":
            mx_e = float(np.max(sc["export_holds"])) * 1.45
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"] - mx_e))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - mx_e))
        else:
            raise ValueError(mode)

        c3[b] = float(np.sum(short_w) * pen)
        sq.append(float(np.mean((h_pred - hs["obs_short"]) ** 2)))
    return c3, float(np.sqrt(np.mean(sq)))


def assemble(c1, c2, c3):
    vals = {b: float(c1[b] - c2[b] - c3[b] - BANNER_PARAMS[b]["fixed_fee_k"]) for b in BANNERS}
    figs = {
        "C1_wien_iv_promo_margin_eur_k": float(c1["WIEN-OST"]),
        "C2_graz_shelftag_dilution_eur_k": float(c2["GRAZ-STEI"]),
        "C3_inns_staging_shortfall_eur_k": float(c3["INNS-TIR"]),
    }
    for b in BANNERS:
        figs[f"A_{b.replace('-', '_')}"] = vals[b]
    figs["A_hold_group_mean_eur_k"] = float(np.mean([vals[b] for b in ("WIEN-OST", "GRAZ-STEI", "INNS-TIR")]))
    figs["A_authorize_group_mean_eur_k"] = float(np.mean([vals[b] for b in ("KLAG-KAR", "POLT-NIED")]))
    figs["A_chain_mean_margin_eur_k"] = float(np.mean([vals[b] for b in BANNERS]))
    figs["A_authorized_chain_profit_eur_k"] = float(sum(max(0.0, vals[b]) for b in BANNERS))
    return vals, figs


def tier_of(v):
    if v < TIER_LINES[0]:
        return "Hold"
    elif v < TIER_LINES[1]:
        return "Conditional Pilot"
    return "Authorize"


def call_fn(mv):
    return tuple((b, tier_of(mv[b])) for b in BANNERS)


def build_spec():
    world = simulate_world(SEED)
    c1_g, f1_g = estimate_s1(world, "golden")
    c2_g, f2_g = estimate_s2(world, "golden")
    c3_g, f3_g = estimate_s3(world, "golden")
    gold_vals, gold_figs = assemble(c1_g, c2_g, c3_g)

    tc1 = {b: float(BANNER_PARAMS[b]["promo_weeks"] * BANNER_PARAMS[b]["base_wk_cases"] * (BANNER_PARAMS[b]["beta_iv"] * BANNER_PARAMS[b]["planned_disc"]) * BANNER_PARAMS[b]["unit_margin_eur"] * (1 - BANNER_PARAMS[b]["planned_disc"]) * 0.25) for b in BANNERS}
    tc2 = {b: float(BANNER_PARAMS[b]["promo_weeks"] * BANNER_PARAMS[b]["base_wk_cases"] * BANNER_PARAMS[b]["planned_disc"] * BANNER_PARAMS[b]["unit_margin_eur"] * (BANNER_PARAMS[b]["sh_app"] * 0.18 + BANNER_PARAMS[b]["sh_loy"] * BANNER_PARAMS[b]["infra_loy"] + BANNER_PARAMS[b]["sh_cash"] * BANNER_PARAMS[b]["infra_cash"]) * 0.42) for b in BANNERS}
    tc3 = c3_g
    truth_vals, _ = assemble(tc1, tc2, tc3)

    c1_dir, f1_dir = estimate_s1(world, "direct")
    c1_rig, f1_rig = estimate_s1(world, "reflex_ols")
    c1_ofs, f1_ofs = estimate_s1(world, "ofs_ols_fe")
    c1_ovr, f1_ovr = estimate_s1(world, "over_s1")

    c2_dir, f2_dir = estimate_s2(world, "direct")
    c2_rig, f2_rig = estimate_s2(world, "reflex_app_only")
    c2_ofs, f2_ofs = estimate_s2(world, "ofs_no_cash")
    c2_ovr, f2_ovr = estimate_s2(world, "over_s2")

    c3_dir, f3_dir = estimate_s3(world, "direct")
    c3_rig, f3_rig = estimate_s3(world, "reflex_phys_only")
    c3_ofs, f3_ofs = estimate_s3(world, "ofs_annual_avg_export")
    c3_ovr, f3_ovr = estimate_s3(world, "over_s3")

    s1_vars = ["tsls_2iv", "tsls_z1_only", "tsls_no_season", "liml_approx", "wald_z1", "cf_huber"]
    s2_vars = ["mean_3ch", "median_3ch", "trim10_3ch", "huber_3ch", "recent30_3ch", "wls_3ch"]
    s3_vars = ["weekly_exact", "biweekly_avg", "cap_plus_3", "cap_minus_3", "emp_slope_fit", "occ_p75"]

    s1_c = {m: estimate_s1(world, m)[0] for m in s1_vars}
    s2_c = {m: estimate_s2(world, m)[0] for m in s2_vars}
    s3_c = {m: estimate_s3(world, m)[0] for m in s3_vars}

    v_list = []
    for m in s1_vars:
        v, f = assemble(s1_c[m], c2_g, c3_g); v_list.append({"vals": v, "figs": f})
    for m in s2_vars:
        v, f = assemble(c1_g, s2_c[m], c3_g); v_list.append({"vals": v, "figs": f})
    for m in s3_vars:
        v, f = assemble(c1_g, c2_g, s3_c[m]); v_list.append({"vals": v, "figs": f})

    cart = [assemble(s1_c[m1], s2_c[m2], s3_c[m3])[0] for m1 in s1_vars for m2 in s2_vars for m3 in s3_vars]
    gold_call = call_fn(gold_vals)
    gold_rank = sorted(BANNERS, key=lambda b: gold_vals[b], reverse=True)
    cart_flips = sum(1 for v in cart if call_fn(v) != gold_call)
    cart_rank_swaps = sum(1 for v in cart if sorted(BANNERS, key=lambda b: v[b], reverse=True) != gold_rank)

    pert_flips = 0
    for sname, mult in [("C1-", 0.95), ("C1+", 1.05), ("C2-", 0.95), ("C2+", 1.05), ("C3-", 0.90), ("C3+", 1.10)]:
        p1 = {b: c1_g[b] * (mult if sname.startswith("C1") else 1.0) for b in BANNERS}
        p2 = {b: c2_g[b] * (mult if sname.startswith("C2") else 1.0) for b in BANNERS}
        p3 = {b: c3_g[b] * (mult if sname.startswith("C3") else 1.0) for b in BANNERS}
        if call_fn(assemble(p1, p2, p3)[0]) != gold_call:
            pert_flips += 1

    lattice_keys = [("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
                    ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1)]
    lattice_vals, lattice_figs = {}, {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = assemble(c1_rig if l1 else c1_g, c2_rig if l2 else c2_g, c3_rig if l3 else c3_g)
        lattice_vals[lk] = v; lattice_figs[lk] = f

    direct_vals, direct_figs = assemble(c1_dir, c2_dir, c3_dir)
    rig_vals, rig_figs = lattice_vals["S1+S2+S3"], lattice_figs["S1+S2+S3"]
    ofs1_vals, ofs1_figs = assemble(c1_ofs, c2_g, c3_g)
    ofs2_vals, ofs2_figs = assemble(c1_g, c2_ofs, c3_g)
    ofs3_vals, ofs3_figs = assemble(c1_g, c2_g, c3_ofs)
    cut_vals, cut_figs = assemble(c1_ovr, c2_ovr, c3_ovr)
    s1_ovr_vals, _ = assemble(c1_ovr, c2_g, c3_g)
    s2_ovr_vals, _ = assemble(c1_g, c2_ovr, c3_g)
    s3_ovr_vals, _ = assemble(c1_g, c2_g, c3_ovr)

    def _blend(a):
        return assemble(
            {b: a * c1_g[b] + (1 - a) * c1_rig[b] for b in BANNERS},
            {b: a * c2_g[b] + (1 - a) * c2_rig[b] for b in BANNERS},
            {b: a * c3_g[b] + (1 - a) * c3_rig[b] for b in BANNERS},
        )
    hdg35_v, hdg35_f = _blend(0.35)
    hdg20_v, hdg20_f = _blend(0.20)
    hdg50_v, hdg50_f = _blend(0.50)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / max(0.02, f1_g), f2 / max(0.2, f2_g), f3 / max(0.4, f3_g)]))

    print("=== ag_task11 Core Diagnostic ===")
    print("Banner      Truth   Gold     C1    -C2    -C3  |   Dir   Rig   -S1   -S2   -S3 | OFS1  OFS2  OFS3")
    for b in BANNERS:
        print(
            f"{b:10s} {truth_vals[b]:6.2f} {gold_vals[b]:6.2f} {c1_g[b]:6.2f} {c2_g[b]:6.2f} {c3_g[b]:6.2f} | "
            f"{direct_vals[b]:6.2f} {rig_vals[b]:6.2f} {lattice_vals['S1'][b]:6.2f} "
            f"{lattice_vals['S2'][b]:6.2f} {lattice_vals['S3'][b]:6.2f} | "
            f"{ofs1_vals[b]:5.1f} {ofs2_vals[b]:5.1f} {ofs3_vals[b]:5.1f}"
        )
    print(f"Cartesian tier flips: {cart_flips}/{len(cart)} | rank swaps: {cart_rank_swaps}/{len(cart)} | pert flips: {pert_flips}/6 | F1={f1_g:.3f}, F2={f2_g:.2f}, F3={f3_g:.2f}")

    members_spec = {
        b: {"lines": list(TIER_LINES), "truth": truth_vals[b], "golden": gold_vals[b],
            "family": [v["vals"][b] for v in v_list], "routes": {"direct": direct_vals[b], "rigorous": rig_vals[b]}}
        for b in BANNERS
    }
    stumps_spec = {
        "S1": {"axis": "what", "opens": "WIEN-OST", "said_out_loud": "Endogenous promo timing biases OLS demand elasticity upward unless instrumented by commodity cost shocks.",
               "steps_left": 4, "precedents": ["L09", "L10", "N12"], "sides": {"over": s1_ovr_vals},
               "one_fact_shortcut": {"members": ofs1_vals, "component": ofs1_figs["C1_wien_iv_promo_margin_eur_k"]}},
        "S2": {"axis": "who", "opens": "GRAZ-STEI", "said_out_loud": "Store-wide shelf-tag promotions subsidize loyalty and anonymous cash shoppers omitted in the brand-app pilot.",
               "steps_left": 4, "precedents": ["L02", "N03", "L21"], "sides": {"over": s2_ovr_vals},
               "one_fact_shortcut": {"members": ofs2_vals, "component": ofs2_figs["C2_graz_shelftag_dilution_eur_k"]}},
        "S3": {"axis": "against", "opens": "INNS-TIR", "said_out_loud": "Regional cold stores ring-fence chilled staging bays for pre-booked seasonal exports capping peak promo fulfillment.",
               "steps_left": 4, "precedents": ["L34", "L39", "N31"], "sides": {"over": s3_ovr_vals},
               "one_fact_shortcut": {"members": ofs3_vals, "component": ofs3_figs["C3_inns_staging_shortfall_eur_k"]}},
    }

    def _nm(fid, block, sentence=None, ecf=None):
        d = {"id": fid, "block": block, "sentence": sentence or fid, "golden": gold_figs[fid],
             "family": [v["figs"][fid] for v in v_list], "lattice": {lk: lattice_figs[lk][fid] for lk in lattice_figs},
             "routes": {"rigorous": rig_figs[fid], "generous": direct_figs[fid], "hedge": hdg35_f[fid],
                        "hedge:50_50": hdg50_f[fid], "hedge:20_80": hdg20_f[fid], "cutoff": cut_figs[fid]}}
        if ecf is not None:
            d["ecf"] = ecf
        return d

    figures_spec = [
        _nm("C1_wien_iv_promo_margin_eur_k", "component"),
        _nm("C2_graz_shelftag_dilution_eur_k", "component"),
        _nm("C3_inns_staging_shortfall_eur_k", "component"),
    ] + [{"id": f"A_{b.replace('-', '_')}", "block": "ask", "member": b, "ecf": False} for b in BANNERS] + [
        _nm("A_hold_group_mean_eur_k", "ask", "Ask2_hold_mean", ecf=False),
        _nm("A_authorize_group_mean_eur_k", "ask", "Ask2_auth_mean", ecf=False),
        _nm("A_chain_mean_margin_eur_k", "ask", "Ask2_chain_mean", ecf=True),
        _nm("A_authorized_chain_profit_eur_k", "ask", "Ask2_auth_profit", ecf=True),
    ]
    spec = {
        "task": "ag_task11", "v4_hardened": True, "call": "lines",
        "members": members_spec, "stumps": stumps_spec, "lattice": lattice_vals,
        "falsification": {"check": "F1 exogenous cost-shock lift RMSE, F2 2026 shelf-tag control-store margin RMSE, F3 2025-2026 weekly cold-store stockout RMSE.",
                          "observes_target": False, "truth": 0.0, "golden": 1.0,
                          "rivals": {"rigorous": f_idx(f1_rig, f2_rig, f3_rig), "direct": f_idx(f1_dir, f2_dir, f3_dir),
                                     "cutoff": f_idx(f1_ovr, f2_ovr, f3_ovr), "ofs_all": f_idx(f1_ofs, f2_ofs, f3_ofs)}},
        "run_routes": {"generous": direct_vals, "calibrated": {"none": "No shipped file observes 2027 national shelf-tag promotional contribution margins."},
                       "hedge": hdg35_v, "hedge:50_50": hdg50_v, "hedge:20_80": hdg20_v, "cutoff": cut_vals},
        "figures": figures_spec,
    }
    return spec, world


if __name__ == "__main__":
    spec, _ = build_spec()
    sys.exit(corelib.run(spec))
