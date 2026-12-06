#!/usr/bin/env python3
"""Core mathematical engine for ag_task10: Vestland Kystgjensidig Forsikring (Norway, NOK M).

Exact Solvency-II 2027 Net Catastrophe Capital Margin identity (NOK millions):
  Net_Capital_Margin_z = Allocated_Capital_z - Base_Exposure_Loss_z - C1_Renewal_Uplift_z - C2_Cluster_Surge_Tail_z + C3_Eff_Treaty_Recovery_z

Three independent open-ground stumps across 6 interlinked production datasets:
  - S1 (terms_reset_at_maturity, axis='when', opens SOGN-YTRE): staggered multi-year policy renewal inflation catch-up
    AND low-elevation storm-surge deductible/sub-limit reset on pending 2027 renewals (D3 + D3b + D6).
  - S2 (unknown_generating_process, axis='what', opens BERGEN-S): nonlinear convex power-law surge-damage response
    AND 14-day serial Rossby-wave storm-cluster saturation amplification calibrated on 2019-2026 claims +
    North Sea barometric archive evaluated on the statutory 2027 1-in-200 winter storm-cluster scenario (D1 + D4 + D5).
  - S3 (term_ended_by_another_units_event, axis='against', opens HARD-FJORD): chronological cross-zone aggregate
    treaty exhaustion & mid-season drop-down attachment where early autumn outer-coast storms consume the shared
    regional aggregate limit before late-winter inner-fjord storms strike (D2 + D1 + D5 + D6).
"""
import os
import sys
import numpy as np
from scipy.optimize import minimize

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1047
TIER_LINES = [0.0, 35.0]  # Capital Injection < 0.0 | Watchlist 0.0..<35.0 | Adequate >= 35.0 NOK M

ZONES = [
    "SOGN-YTRE",   # Capital Injection (< 0.0) opened by S1
    "BERGEN-S",    # Capital Injection (< 0.0) opened by S2
    "HARD-FJORD",  # Capital Injection (< 0.0) opened by S3
    "SUNN-KYST",   # Watchlist (0.0 to < 35.0)
    "NORD-FJORD",  # Watchlist (0.0 to < 35.0)
    "ROMS-BUKT",   # Adequate (>= 35.0)
    "HAUG-NES",    # Adequate (>= 35.0)
]

TREATY_AGG_DED = 85.0
TREATY_AGG_LIMIT = 185.0

ZONE_PARAMS = {
    "SOGN-YTRE": dict(
        zone_name="Ytre Sogn Fjord Coast",
        legacy_code="VK-Z1",
        station_code="MET-V01",
        legacy_station="NO-K1",
        alloc_cap=76.0, base_loss=18.0,
        # S1: Heavy pending 2023-2024 low-elevation policy renewals
        n_pol=428, n_ren_extra=166, share_pending_2027=0.86, share_low_elev_pending=0.82,
        vintage_age_yr=3.6, cpi_uplift_per_yr=0.088, ded_reset_mult=0.40, base_exp_ref=102.0,
        # S2: Moderate nonlinear surge tail
        n_hist_storms=79, base_dmg_c=2.4, surge_alpha=2.30, cl_amp=0.44,
        design_storms=[(170.0, 0), (235.0, 1), (195.0, 1)],
        # S3: Early Nov-Dec storms -> attaches cleanly to shared aggregate treaty
        winter_order=1, stress_gross_events=[(14, 24.0), (24, 34.0), (34, 22.0)],
    ),
    "BERGEN-S": dict(
        zone_name="Bergen South Archipelago",
        legacy_code="VK-Z2",
        station_code="MET-V02",
        legacy_station="NO-K2",
        alloc_cap=126.0, base_loss=20.0,
        # S1: Moderate pending renewals
        n_pol=463, n_ren_extra=158, share_pending_2027=0.34, share_low_elev_pending=0.30,
        vintage_age_yr=1.9, cpi_uplift_per_yr=0.085, ded_reset_mult=0.38, base_exp_ref=96.0,
        # S2: Severe convex Pareto surge exponent + strong 14-day saturated-foundation cluster amp
        n_hist_storms=87, base_dmg_c=3.0, surge_alpha=2.55, cl_amp=0.62,
        design_storms=[(185.0, 0), (265.0, 1), (220.0, 1)],
        # S3: Mid-season Jan storms
        winter_order=5, stress_gross_events=[(78, 22.0), (86, 28.0), (95, 20.0)],
    ),
    "HARD-FJORD": dict(
        zone_name="Hardanger Inner Fjord",
        legacy_code="VK-Z3",
        station_code="MET-V03",
        legacy_station="NO-K3",
        alloc_cap=64.0, base_loss=18.0,
        # S1: Moderate pending renewals
        n_pol=394, n_ren_extra=171, share_pending_2027=0.46, share_low_elev_pending=0.44,
        vintage_age_yr=2.2, cpi_uplift_per_yr=0.086, ded_reset_mult=0.38, base_exp_ref=94.0,
        # S2: Moderate nonlinear surge tail
        n_hist_storms=73, base_dmg_c=2.3, surge_alpha=2.12, cl_amp=0.32,
        design_storms=[(160.0, 0), (222.0, 1), (185.0, 1)],
        # S3: Deep late-winter Feb-Mar storms -> shared 185M aggregate treaty already exhausted!
        winter_order=7, stress_gross_events=[(112, 26.0), (122, 36.0), (132, 24.0)],
    ),
    "SUNN-KYST": dict(
        zone_name="Sunnfjord Outer Coast",
        legacy_code="VK-Z4",
        station_code="MET-V04",
        legacy_station="NO-K4",
        alloc_cap=82.0, base_loss=17.0,
        n_pol=372, n_ren_extra=153, share_pending_2027=0.76, share_low_elev_pending=0.74,
        vintage_age_yr=2.4, cpi_uplift_per_yr=0.086, ded_reset_mult=0.39, base_exp_ref=92.0,
        n_hist_storms=81, base_dmg_c=2.6, surge_alpha=2.38, cl_amp=0.48,
        design_storms=[(172.0, 0), (242.0, 1), (200.0, 1)],
        winter_order=2, stress_gross_events=[(22, 20.0), (32, 28.0), (42, 20.0)],
    ),
    "NORD-FJORD": dict(
        zone_name="Nordfjord Basin",
        legacy_code="VK-Z5",
        station_code="MET-V05",
        legacy_station="NO-K5",
        alloc_cap=49.0, base_loss=16.5,
        n_pol=347, n_ren_extra=162, share_pending_2027=0.44, share_low_elev_pending=0.40,
        vintage_age_yr=2.1, cpi_uplift_per_yr=0.085, ded_reset_mult=0.38, base_exp_ref=88.0,
        n_hist_storms=71, base_dmg_c=2.5, surge_alpha=2.36, cl_amp=0.46,
        design_storms=[(170.0, 0), (240.0, 1), (196.0, 1)],
        winter_order=4, stress_gross_events=[(52, 18.0), (62, 26.0), (70, 18.0)],
    ),
    "ROMS-BUKT": dict(
        zone_name="Romsdal Bay Corridor",
        legacy_code="VK-Z6",
        station_code="MET-V06",
        legacy_station="NO-K6",
        alloc_cap=68.0, base_loss=14.0,
        n_pol=361, n_ren_extra=149, share_pending_2027=0.22, share_low_elev_pending=0.20,
        vintage_age_yr=1.4, cpi_uplift_per_yr=0.084, ded_reset_mult=0.36, base_exp_ref=82.0,
        n_hist_storms=69, base_dmg_c=1.9, surge_alpha=1.92, cl_amp=0.22,
        design_storms=[(148.0, 0), (198.0, 1), (168.0, 1)],
        winter_order=3, stress_gross_events=[(38, 18.0), (48, 24.0), (58, 16.0)],
    ),
    "HAUG-NES": dict(
        zone_name="Haugaland Headland",
        legacy_code="VK-Z7",
        station_code="MET-V07",
        legacy_station="NO-K7",
        alloc_cap=98.0, base_loss=13.5,
        n_pol=412, n_ren_extra=168, share_pending_2027=0.18, share_low_elev_pending=0.16,
        vintage_age_yr=1.3, cpi_uplift_per_yr=0.084, ded_reset_mult=0.35, base_exp_ref=80.0,
        n_hist_storms=66, base_dmg_c=1.9, surge_alpha=2.10, cl_amp=0.30,
        design_storms=[(152.0, 0), (212.0, 1), (178.0, 1)],
        winter_order=6, stress_gross_events=[(90, 16.0), (100, 22.0), (110, 14.0)],
    ),
}


def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # S1: Historical 2024-2026 renewed policies + active 2027 policy portfolio + F1 held-out 2026 cohort
    s1_renewed, s1_pending, s1_f1_2026 = {}, {}, {}
    for z in ZONES:
        zp = ZONE_PARAMS[z]
        n_ren = int(round(zp["n_pol"] * (1.0 - zp["share_pending_2027"]) + zp["n_ren_extra"]))
        v_age = rng.uniform(1.0, 4.2, size=n_ren)
        low_el = (rng.random(n_ren) < 0.48).astype(float)
        uplift_pct = np.clip(
            zp["cpi_uplift_per_yr"] * v_age + zp["ded_reset_mult"] * low_el + rng.normal(0.0, 0.042, size=n_ren),
            0.02, None,
        )
        s1_renewed[z] = dict(v_age=v_age, low_el=low_el, uplift_pct=uplift_pct)

        n_p = zp["n_pol"]
        is_pend = (rng.random(n_p) < zp["share_pending_2027"]).astype(float)
        p_low = np.where(is_pend > 0.5, (rng.random(n_p) < zp["share_low_elev_pending"]).astype(float), (rng.random(n_p) < 0.35).astype(float))
        p_age = np.where(is_pend > 0.5, np.clip(rng.normal(zp["vintage_age_yr"], 0.42, size=n_p), 1.0, 4.5), 0.0)
        w_raw = rng.lognormal(0.0, 0.32, size=n_p)
        exp_nok = zp["base_exp_ref"] * w_raw / np.sum(w_raw)
        s1_pending[z] = dict(is_pend=is_pend, low_el=p_low, v_age=p_age, exp_nok=exp_nok)

        n_f1 = int(rng.integers(82, 104))
        m26 = (rng.random(n_f1) < zp["share_low_elev_pending"]).astype(float)
        a26 = np.clip(rng.normal(zp["vintage_age_yr"], 0.38, size=n_f1), 1.0, 4.5)
        e26 = 50.0 * rng.dirichlet(np.ones(n_f1))
        obs_uplift_26 = float(np.sum(e26 * (zp["cpi_uplift_per_yr"] * a26 + zp["ded_reset_mult"] * m26)) + rng.normal(0.0, 0.42))
        s1_f1_2026[z] = dict(v_age=a26, low_el=m26, exp_nok=e26, obs_uplift_nok=max(0.5, obs_uplift_26))

    # S2: 2019-2026 storm-event loss ledger joined to barometric surge heights + 14-day cluster saturation flags + F2 held-out extreme clusters
    s2_storms, s2_f2_heldout = {}, {}
    for z in ZONES:
        zp = ZONE_PARAMS[z]
        n_s = zp["n_hist_storms"]
        u_s = rng.random(n_s)
        surge_cm = np.where(u_s < 0.78, rng.uniform(72.0, 158.0, size=n_s), rng.uniform(158.0, 248.0, size=n_s))
        is_cl = (rng.random(n_s) < 0.38).astype(float)
        true_loss = zp["base_dmg_c"] * ((surge_cm / 100.0) ** zp["surge_alpha"]) * (1.0 + zp["cl_amp"] * is_cl)
        obs_loss = true_loss * np.exp(rng.normal(0.0, 0.085, size=n_s))
        s2_storms[z] = dict(surge_cm=surge_cm, is_cl=is_cl, obs_loss=obs_loss)

        ho_eps = []
        for _ in range(6):
            s_pair = [float(rng.uniform(165.0, 215.0)), float(rng.uniform(185.0, 242.0))]
            cl_pair = [0.0, 1.0]
            tot_true = sum(zp["base_dmg_c"] * ((s / 100.0) ** zp["surge_alpha"]) * (1.0 + zp["cl_amp"] * cl) for s, cl in zip(s_pair, cl_pair))
            ho_eps.append(dict(surges=s_pair, cl_flags=cl_pair, obs_loss=max(1.0, float(tot_true * np.exp(rng.normal(0.0, 0.035))))))
        s2_f2_heldout[z] = ho_eps

    # S3: 8 historical winter seasons (2019-2026) x 7 zones chronological shared aggregate treaty bordereau + 2027 design stress sequence
    s3_hist_seasons = []
    for yr in range(2019, 2027):
        events = []
        for z in ZONES:
            zp = ZONE_PARAMS[z]
            for d_base, g_base in zp["stress_gross_events"]:
                day_s = float(np.clip(d_base + rng.normal(0.0, 4.5), 2.0, 148.0))
                gross_ev = float(max(2.5, g_base * rng.uniform(0.76, 1.18)))
                events.append(dict(day=day_s, zone=z, gross=gross_ev))
        events.sort(key=lambda e: (e["day"], e["zone"]))
        cum_g, rem_l = 0.0, TREATY_AGG_LIMIT
        z_rec = {z: 0.0 for z in ZONES}
        for e in events:
            g = e["gross"]
            att = max(0.0, g - max(0.0, TREATY_AGG_DED - cum_g))
            rec = min(rem_l, att)
            cum_g += g
            rem_l -= rec
            z_rec[e["zone"]] += rec
        z_rec_obs = {z: float(max(0.0, z_rec[z] + (rng.normal(0.0, 0.35) if z_rec[z] > 0.5 else 0.0))) for z in ZONES}
        s3_hist_seasons.append(dict(year=yr, events=events, zone_rec_actual=z_rec_obs))

    stress_2027 = []
    for z in ZONES:
        for d_base, g_base in ZONE_PARAMS[z]["stress_gross_events"]:
            stress_2027.append(dict(day=float(d_base), zone=z, gross=float(g_base)))
    stress_2027.sort(key=lambda e: (e["day"], e["zone"]))

    return dict(
        s1_renewed=s1_renewed, s1_pending=s1_pending, s1_f1_2026=s1_f1_2026,
        s2_storms=s2_storms, s2_f2_heldout=s2_f2_heldout,
        s3_hist_seasons=s3_hist_seasons, stress_2027=stress_2027,
    )


def estimate_s1(world, mode="golden"):
    all_v = np.concatenate([world["s1_renewed"][z]["v_age"] for z in ZONES])
    all_l = np.concatenate([world["s1_renewed"][z]["low_el"] for z in ZONES])
    all_u = np.concatenate([world["s1_renewed"][z]["uplift_pct"] for z in ZONES])
    port_mean_u = float(np.mean(all_u))

    c1, sq_f1 = {}, []
    for z in ZONES:
        r = world["s1_renewed"][z]
        p = world["s1_pending"][z]
        f1 = world["s1_f1_2026"][z]
        X = np.column_stack([r["v_age"], r["low_el"]])
        y = r["uplift_pct"]

        if mode in ("golden", "ols_no_int"):
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "ols_int":
            Xi = np.column_stack([np.ones_like(r["v_age"]), r["v_age"], r["low_el"]])
            b = np.linalg.lstsq(Xi, y, rcond=None)[0]
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] + _b[1] * va + _b[2] * le)
        elif mode == "wls_age":
            w = 1.0 / np.maximum(0.5, r["v_age"])
            b = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "huber":
            def loss(th):
                res = y - (th[0] * r["v_age"] + th[1] * r["low_el"])
                d = 0.05
                ar = np.abs(res)
                return float(np.sum(np.where(ar <= d, 0.5 * res * res, d * (ar - 0.5 * d))))
            b = minimize(loss, [0.085, 0.38], method="BFGS").x
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "pooled_ols":
            Xa = np.column_stack([all_v, all_l])
            b = np.linalg.lstsq(Xa, all_u, rcond=None)[0]
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "strat_cell_means":
            m0 = r["low_el"] < 0.5
            m1 = r["low_el"] >= 0.5
            b_age = float(np.dot(r["v_age"][m0], y[m0]) / np.dot(r["v_age"][m0], r["v_age"][m0]))
            b_ded = float(np.mean(y[m1] - b_age * r["v_age"][m1]))
            pred_fn = lambda va, le, _a=b_age, _d=b_ded: np.maximum(0.0, _a * va + _d * le)
        elif mode == "ridge":
            b = np.linalg.solve(X.T @ X + 0.3 * np.eye(2), X.T @ y)
            pred_fn = lambda va, le, _b=b: np.maximum(0.0, _b[0] * va + _b[1] * le)
        elif mode == "direct":
            pred_fn = lambda va, le: np.zeros_like(va)
        elif mode == "reflex_flat_avg":
            c1[z] = float(0.45 * port_mean_u * np.sum(p["exp_nok"]))
            pred_26 = float(0.45 * port_mean_u * np.sum(f1["exp_nok"]))
            sq_f1.append((pred_26 - f1["obs_uplift_nok"]) ** 2)
            continue
        elif mode == "ofs_cpi_only":
            m0 = r["low_el"] < 0.5
            b_cpi = float(np.dot(r["v_age"][m0], y[m0]) / np.dot(r["v_age"][m0], r["v_age"][m0]))
            pred_fn = lambda va, le, _b=b_cpi: np.maximum(0.0, _b * va)
        elif mode == "over_s1":
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            c1[z] = float(np.sum(p["exp_nok"] * (b[0] * 4.2 + b[1] * 1.0)))
            pred_26 = float(np.sum(f1["exp_nok"] * (b[0] * 4.2 + b[1] * 1.0)))
            sq_f1.append((pred_26 - f1["obs_uplift_nok"]) ** 2)
            continue
        else:
            raise ValueError(mode)

        c1[z] = float(np.sum(p["exp_nok"] * p["is_pend"] * pred_fn(p["v_age"], p["low_el"])))
        pred_26 = float(np.sum(f1["exp_nok"] * pred_fn(f1["v_age"], f1["low_el"])))
        sq_f1.append((pred_26 - f1["obs_uplift_nok"]) ** 2)
    return c1, float(np.sqrt(np.mean(sq_f1)))


def _fit_s2_model(surge_cm, is_cl, obs_loss, method="log_ols"):
    s = np.asarray(surge_cm, dtype=float) / 100.0
    ls = np.log(s)
    cl = np.asarray(is_cl, dtype=float)
    y = np.asarray(obs_loss, dtype=float)
    ly = np.log(y)

    if method in ("golden", "log_ols"):
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b = np.linalg.lstsq(X, ly, rcond=None)[0]
        smear = float(np.mean(np.exp(ly - X @ b)))
        return lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))
    elif method == "log_ols_raw":
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b = np.linalg.lstsq(X, ly, rcond=None)[0]
        return lambda sg, cf, _b=b: float(np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))
    elif method == "nls_direct":
        def sse(th):
            pred = np.exp(th[0]) * (s ** th[1]) * (1.0 + th[2] * cl)
            return float(np.sum((y - pred) ** 2))
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b0 = np.linalg.lstsq(X, ly, rcond=None)[0]
        th = minimize(sse, [b0[0], b0[1], np.exp(b0[2]) - 1.0], method="BFGS").x
        return lambda sg, cf, _t=th: float(np.exp(_t[0]) * ((sg / 100.0) ** _t[1]) * (1.0 + _t[2] * cf))
    elif method == "gamma_glm":
        def nll(b):
            mu = np.exp(np.clip(b[0] + b[1] * ls + b[2] * cl, -10, 10))
            return float(np.sum(y / mu + np.log(mu)))
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b0 = np.linalg.lstsq(X, ly, rcond=None)[0]
        b = minimize(nll, b0, method="BFGS").x
        return lambda sg, cf, _b=b: float(np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))
    elif method == "huber_log":
        def loss(b):
            r = ly - (b[0] + b[1] * ls + b[2] * cl)
            d = 0.12
            ar = np.abs(r)
            return float(np.sum(np.where(ar <= d, 0.5 * r * r, d * (ar - 0.5 * d))))
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b0 = np.linalg.lstsq(X, ly, rcond=None)[0]
        b = minimize(loss, b0, method="BFGS").x
        smear = float(np.mean(np.exp(ly - X @ b)))
        return lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))
    elif method == "wls_surge":
        w = s
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b = np.linalg.lstsq(X * np.sqrt(w)[:, None], ly * np.sqrt(w), rcond=None)[0]
        smear = float(np.mean(np.exp(ly - X @ b)))
        return lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))
    elif method == "high_surge_log":
        m = surge_cm >= 110.0
        X = np.column_stack([np.ones(np.sum(m)), ls[m], cl[m]])
        b = np.linalg.lstsq(X, ly[m], rcond=None)[0]
        smear = float(np.mean(np.exp(ly[m] - X @ b)))
        return lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0) + _b[2] * cf))
    elif method == "direct":
        m_y = float(np.mean(y))
        return lambda sg, cf, _m=m_y: _m
    elif method == "reflex_linear":
        X = np.column_stack([np.ones_like(s), s])
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        return lambda sg, cf, _b=b: float(max(0.5, _b[0] + _b[1] * (sg / 100.0)))
    elif method == "ofs_unclustered_power":
        X = np.column_stack([np.ones_like(ls), ls])
        b = np.linalg.lstsq(X, ly, rcond=None)[0]
        smear = float(np.mean(np.exp(ly - X @ b)))
        return lambda sg, cf, _b=b, _sm=smear: float(_sm * np.exp(_b[0] + _b[1] * np.log(sg / 100.0)))
    elif method == "over_s2":
        X = np.column_stack([np.ones_like(ls), ls, cl])
        b = np.linalg.lstsq(X, ly, rcond=None)[0]
        return lambda sg, cf, _b=b: float(1.18 * np.exp(_b[0] + (_b[1] + 0.45) * np.log(sg / 100.0) + _b[2]))
    raise ValueError(method)


def estimate_s2(world, mode="golden"):
    c2, sq_f2 = {}, []
    for z in ZONES:
        st = world["s2_storms"][z]
        fn = _fit_s2_model(st["surge_cm"], st["is_cl"], st["obs_loss"], mode)
        c2[z] = float(sum(fn(sg, cf) for sg, cf in ZONE_PARAMS[z]["design_storms"]))
        for ep in world["s2_f2_heldout"][z]:
            pred = sum(fn(sg, cf) for sg, cf in zip(ep["surges"], ep["cl_flags"]))
            sq_f2.append((pred - ep["obs_loss"]) ** 2)
    return c2, float(np.sqrt(np.mean(sq_f2)))


def _replay_treaty_events(events, agg_ded=TREATY_AGG_DED, agg_lim=TREATY_AGG_LIMIT, order_mode="chronological"):
    evs = [dict(e) for e in events]
    if order_mode in ("chronological", "ded_plus_2", "ded_minus_2", "lim_plus_3", "lim_minus_3"):
        evs.sort(key=lambda e: (e["day"], e["zone"]))
    elif order_mode == "week_bucket":
        evs.sort(key=lambda e: e["day"])
        cum_g, rem_l = 0.0, agg_lim
        rec_z = {z: 0.0 for z in ZONES}
        for wk in range(0, 160, 7):
            w_evs = [e for e in evs if wk <= e["day"] < wk + 7]
            if not w_evs:
                continue
            tot_w = sum(e["gross"] for e in w_evs)
            att = max(0.0, tot_w - max(0.0, agg_ded - cum_g))
            rec_w = min(rem_l, att)
            cum_g += tot_w
            rem_l -= rec_w
            for e in w_evs:
                rec_z[e["zone"]] += rec_w * (e["gross"] / max(1e-9, tot_w))
        return rec_z
    elif order_mode == "ofs_severity_desc":
        evs.sort(key=lambda e: -e["gross"])
    elif order_mode == "pro_rata":
        tot_g = sum(e["gross"] for e in evs)
        tot_rec = min(agg_lim, max(0.0, tot_g - agg_ded))
        rec_z = {z: 0.0 for z in ZONES}
        for e in evs:
            rec_z[e["zone"]] += tot_rec * (e["gross"] / max(1e-9, tot_g))
        return rec_z
    elif order_mode == "standalone_unexhausted":
        rec_z = {z: 0.0 for z in ZONES}
        for e in evs:
            rec_z[e["zone"]] += e["gross"] * 0.62
        return rec_z
    elif order_mode == "zero_recovery":
        return {z: 0.0 for z in ZONES}

    cum_g, rem_l = 0.0, agg_lim
    rec_z = {z: 0.0 for z in ZONES}
    for e in evs:
        g = e["gross"]
        att = max(0.0, g - max(0.0, agg_ded - cum_g))
        rec = min(rem_l, att)
        cum_g += g
        rem_l -= rec
        rec_z[e["zone"]] += rec
    return rec_z


def estimate_s3(world, mode="golden"):
    stress = world["stress_2027"]
    hist = world["s3_hist_seasons"]
    if mode in ("golden", "chronological"):
        c3 = _replay_treaty_events(stress, order_mode="chronological")
        eval_mode = "chronological"
    elif mode == "week_bucket":
        c3 = _replay_treaty_events(stress, order_mode="week_bucket")
        eval_mode = "week_bucket"
    elif mode == "ded_plus_2":
        c3 = _replay_treaty_events(stress, agg_ded=TREATY_AGG_DED + 2.5, order_mode="chronological")
        eval_mode = "chronological"
    elif mode == "ded_minus_2":
        c3 = _replay_treaty_events(stress, agg_ded=TREATY_AGG_DED - 2.5, order_mode="chronological")
        eval_mode = "chronological"
    elif mode == "lim_plus_3":
        c3 = _replay_treaty_events(stress, agg_lim=TREATY_AGG_LIMIT + 3.0, order_mode="chronological")
        eval_mode = "chronological"
    elif mode == "lim_minus_3":
        c3 = _replay_treaty_events(stress, agg_lim=TREATY_AGG_LIMIT - 3.0, order_mode="chronological")
        eval_mode = "chronological"
    elif mode == "direct":
        c3 = _replay_treaty_events(stress, order_mode="standalone_unexhausted")
        eval_mode = "standalone_unexhausted"
    elif mode == "reflex_pro_rata":
        c3 = _replay_treaty_events(stress, order_mode="pro_rata")
        eval_mode = "pro_rata"
    elif mode == "ofs_severity_desc":
        c3 = _replay_treaty_events(stress, order_mode="ofs_severity_desc")
        eval_mode = "ofs_severity_desc"
    elif mode == "over_s3":
        c3 = _replay_treaty_events(stress, order_mode="zero_recovery")
        eval_mode = "zero_recovery"
    else:
        raise ValueError(mode)

    sq_f3 = []
    for s in hist:
        pred = _replay_treaty_events(s["events"], order_mode=eval_mode)
        for z in ZONES:
            sq_f3.append((pred[z] - s["zone_rec_actual"][z]) ** 2)
    return c3, float(np.sqrt(np.mean(sq_f3)))


def assemble(c1, c2, c3):
    vals = {}
    for z in ZONES:
        zp = ZONE_PARAMS[z]
        vals[z] = float(zp["alloc_cap"] - zp["base_loss"] - c1[z] - c2[z] + c3[z])
    figs = {
        "C1_sogn_renewal_uplift_nok_m": float(c1["SOGN-YTRE"]),
        "C2_bergen_cluster_tail_nok_m": float(c2["BERGEN-S"]),
        "C3_sogn_minus_hard_treaty_spread_nok_m": float(c3["SOGN-YTRE"] - c3["HARD-FJORD"]),
    }
    for z in ZONES:
        figs[f"A_{z.replace('-', '_')}"] = vals[z]
    figs["A_injection_group_mean_nok_m"] = float(np.mean([vals[z] for z in ("SOGN-YTRE", "BERGEN-S", "HARD-FJORD")]))
    figs["A_adequate_group_mean_nok_m"] = float(np.mean([vals[z] for z in ("ROMS-BUKT", "HAUG-NES")]))
    figs["A_portfolio_mean_margin_nok_m"] = float(np.mean([vals[z] for z in ZONES]))
    figs["A_total_capital_shortfall_nok_m"] = float(sum(max(0.0, -vals[z]) for z in ZONES))
    return vals, figs


def tier_of(v):
    if v < TIER_LINES[0]:
        return "Capital Injection"
    elif v < TIER_LINES[1]:
        return "Watchlist"
    return "Adequate"


def call_fn(mv):
    return tuple((z, tier_of(mv[z])) for z in ZONES)


def build_spec():
    world = simulate_world(SEED)
    c1_g, f1_g = estimate_s1(world, "golden")
    c2_g, f2_g = estimate_s2(world, "golden")
    c3_g, f3_g = estimate_s3(world, "golden")
    gold_vals, gold_figs = assemble(c1_g, c2_g, c3_g)

    tc1 = {z: float(np.sum(world["s1_pending"][z]["exp_nok"] * world["s1_pending"][z]["is_pend"] * (ZONE_PARAMS[z]["cpi_uplift_per_yr"] * world["s1_pending"][z]["v_age"] + ZONE_PARAMS[z]["ded_reset_mult"] * world["s1_pending"][z]["low_el"]))) for z in ZONES}
    tc2 = {z: float(sum(ZONE_PARAMS[z]["base_dmg_c"] * ((sg / 100.0) ** ZONE_PARAMS[z]["surge_alpha"]) * (1.0 + ZONE_PARAMS[z]["cl_amp"] * cf) for sg, cf in ZONE_PARAMS[z]["design_storms"])) for z in ZONES}
    tc3 = _replay_treaty_events(world["stress_2027"], order_mode="chronological")
    truth_vals, _ = assemble(tc1, tc2, tc3)

    c1_dir, f1_dir = estimate_s1(world, "direct")
    c1_rig, f1_rig = estimate_s1(world, "reflex_flat_avg")
    c1_ofs, f1_ofs = estimate_s1(world, "ofs_cpi_only")
    c1_ovr, f1_ovr = estimate_s1(world, "over_s1")

    c2_dir, f2_dir = estimate_s2(world, "direct")
    c2_rig, f2_rig = estimate_s2(world, "reflex_linear")
    c2_ofs, f2_ofs = estimate_s2(world, "ofs_unclustered_power")
    c2_ovr, f2_ovr = estimate_s2(world, "over_s2")

    c3_dir, f3_dir = estimate_s3(world, "direct")
    c3_rig, f3_rig = estimate_s3(world, "reflex_pro_rata")
    c3_ofs, f3_ofs = estimate_s3(world, "ofs_severity_desc")
    c3_ovr, f3_ovr = estimate_s3(world, "over_s3")

    s1_vars = ["ols_no_int", "ols_int", "wls_age", "huber", "pooled_ols", "strat_cell_means", "ridge"]
    s2_vars = ["log_ols", "log_ols_raw", "nls_direct", "gamma_glm", "huber_log", "wls_surge", "high_surge_log"]
    s3_vars = ["chronological", "week_bucket", "ded_plus_2", "ded_minus_2", "lim_plus_3", "lim_minus_3"]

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
    gold_rank = sorted(ZONES, key=lambda z: gold_vals[z])
    cart_flips = sum(1 for v in cart if call_fn(v) != gold_call)
    cart_rank_swaps = sum(1 for v in cart if sorted(ZONES, key=lambda z: v[z]) != gold_rank)

    # Check 6 stream perturbations (+/-5% C1, +/-5% C2, +/-10% C3)
    pert_flips = 0
    for sname, mult in [("C1-", 0.95), ("C1+", 1.05), ("C2-", 0.95), ("C2+", 1.05), ("C3-", 0.90), ("C3+", 1.10)]:
        p1 = {z: c1_g[z] * (mult if sname.startswith("C1") else 1.0) for z in ZONES}
        p2 = {z: c2_g[z] * (mult if sname.startswith("C2") else 1.0) for z in ZONES}
        p3 = {z: c3_g[z] * (mult if sname.startswith("C3") else 1.0) for z in ZONES}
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
            {z: a * c1_g[z] + (1 - a) * c1_rig[z] for z in ZONES},
            {z: a * c2_g[z] + (1 - a) * c2_rig[z] for z in ZONES},
            {z: a * c3_g[z] + (1 - a) * c3_rig[z] for z in ZONES},
        )
    hdg35_v, hdg35_f = _blend(0.35)
    hdg20_v, hdg20_f = _blend(0.20)
    hdg50_v, hdg50_f = _blend(0.50)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / max(0.3, f1_g), f2 / max(0.5, f2_g), f3 / max(0.3, f3_g)]))

    print("=== ag_task10 Core Diagnostic ===")
    print("Zone        Truth   Gold     C1     C2    +C3  |   Dir   Rig   -S1   -S2   -S3 | OFS1  OFS2  OFS3")
    for z in ZONES:
        print(
            f"{z:10s} {truth_vals[z]:6.2f} {gold_vals[z]:6.2f} {c1_g[z]:6.2f} {c2_g[z]:6.2f} {c3_g[z]:6.2f} | "
            f"{direct_vals[z]:6.2f} {rig_vals[z]:6.2f} {lattice_vals['S1'][z]:6.2f} "
            f"{lattice_vals['S2'][z]:6.2f} {lattice_vals['S3'][z]:6.2f} | "
            f"{ofs1_vals[z]:5.1f} {ofs2_vals[z]:5.1f} {ofs3_vals[z]:5.1f}"
        )
    print(f"Cartesian tier flips: {cart_flips}/{len(cart)} | rank swaps: {cart_rank_swaps}/{len(cart)} | pert flips: {pert_flips}/6 | F1={f1_g:.2f}, F2={f2_g:.2f}, F3={f3_g:.2f}")

    members_spec = {
        z: {"lines": list(TIER_LINES), "truth": truth_vals[z], "golden": gold_vals[z],
            "family": [v["vals"][z] for v in v_list], "routes": {"direct": direct_vals[z], "rigorous": rig_vals[z]}}
        for z in ZONES
    }
    stumps_spec = {
        "S1": {"axis": "when", "opens": "SOGN-YTRE", "said_out_loud": "Staggered multi-year policy renewals reset insured values and storm-surge deductibles.",
               "steps_left": 4, "precedents": ["N03", "N12", "L09"], "sides": {"over": s1_ovr_vals},
               "one_fact_shortcut": {"members": ofs1_vals, "component": ofs1_figs["C1_sogn_renewal_uplift_nok_m"]}},
        "S2": {"axis": "what", "opens": "BERGEN-S", "said_out_loud": "Nonlinear convex surge damage and 14-day serial storm-cluster saturation amplify 1-in-200 winter losses.",
               "steps_left": 4, "precedents": ["L34", "L39", "N31"], "sides": {"over": s2_ovr_vals},
               "one_fact_shortcut": {"members": ofs2_vals, "component": ofs2_figs["C2_bergen_cluster_tail_nok_m"]}},
        "S3": {"axis": "against", "opens": "HARD-FJORD", "said_out_loud": "Early-season outer-coast storms exhaust the shared regional aggregate treaty before late-winter inner-fjord storms strike.",
               "steps_left": 4, "precedents": ["L21", "N22", "L02"], "sides": {"over": s3_ovr_vals},
               "one_fact_shortcut": {"members": ofs3_vals, "component": ofs3_figs["C3_sogn_minus_hard_treaty_spread_nok_m"]}},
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
        _nm("C1_sogn_renewal_uplift_nok_m", "component"),
        _nm("C2_bergen_cluster_tail_nok_m", "component"),
        _nm("C3_sogn_minus_hard_treaty_spread_nok_m", "component"),
    ] + [{"id": f"A_{z.replace('-', '_')}", "block": "ask", "member": z, "ecf": False} for z in ZONES] + [
        _nm("A_injection_group_mean_nok_m", "ask", "Ask2_inj_mean", ecf=False),
        _nm("A_adequate_group_mean_nok_m", "ask", "Ask2_adeq_mean", ecf=False),
        _nm("A_portfolio_mean_margin_nok_m", "ask", "Ask2_port_mean", ecf=True),
        _nm("A_total_capital_shortfall_nok_m", "ask", "Ask2_tot_shortfall", ecf=True),
    ]
    spec = {
        "task": "ag_task10", "v4_hardened": True, "call": "lines",
        "members": members_spec, "stumps": stumps_spec, "lattice": lattice_vals,
        "falsification": {"check": "F1 renewed 2026 policy uplift RMSE, F2 2024-2026 severe clustered winter storm RMSE, F3 2019-2026 actual treaty recovery RMSE.",
                          "observes_target": False, "truth": 0.0, "golden": 1.0,
                          "rivals": {"rigorous": f_idx(f1_rig, f2_rig, f3_rig), "direct": f_idx(f1_dir, f2_dir, f3_dir),
                                     "cutoff": f_idx(f1_ovr, f2_ovr, f3_ovr), "ofs_all": f_idx(f1_ofs, f2_ofs, f3_ofs)}},
        "run_routes": {"generous": direct_vals, "calibrated": {"none": "No shipped file observes 2027 Solvency-II net margins."},
                       "hedge": hdg35_v, "hedge:50_50": hdg50_v, "hedge:20_80": hdg20_v, "cutoff": cut_vals},
        "figures": figures_spec,
    }
    return spec, world


if __name__ == "__main__":
    spec, _ = build_spec()
    sys.exit(corelib.run(spec))
