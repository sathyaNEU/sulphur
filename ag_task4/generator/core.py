#!/usr/bin/env python3
"""Stump core for ag_task4 (v2) -- Moreton Bay Metropolitan Transport & Infrastructure Commission (MBMTIC).

Domain: Urban & Regional Science / municipal-service-demand-resource-allocation / opportunity-sizing-decision
World: Moreton Bay Metropolitan Transport & Infrastructure Commission (Brisbane / South East Queensland, Australia, AUD)
Decision: Ranked 2027 capital funding slate across 6 PROPOSED_2027 metropolitan corridor upgrade packages
  under a hard AUD 190.0M capital cap (fitting exactly 3 packages) and inclusive AUD 14.00M/yr net value floor.
  Net_Annualized_Value (AUD M/yr) = S1_Net_Corridor_Time_Relief + S2_Net_Rebate_Shift_Value - S3_Subsurface_Renewal_Cost.

Three strictly independent, multi-layered hard steps on three zero-build open lessons & three distinct axes:
  Step 1 (against -> displacement_netting):
    SUTVA-clean DiD against distant controls + convex BPR volume-capacity spillover onto adjacent local feeders.
  Step 2 (who -> adverse_selection_into_option):
    Einav-Finkelstein / Heckman MTE selection-on-unobservables via randomized municipal rebate tiers Z.
  Step 3 (when -> left_truncated_ages):
    Pre-2019 tri-council CMMS left-truncation + interval-censored CCTV inspections + soil-zone wear-out hazard.
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib

SEED = 4021
CAP_BUDGET_AUD_M = 190.0
MIN_NET_FLOOR_AUD_M = 17.0
VOT_AUD_PER_HR = 32.0
PEAK_HRS_PER_YR = 500.0
TRIP_SOCIAL_VAL_AUD = 24.0

PRECINCTS = ["REDC-PEN", "WYNN-PRT", "SPRI-GRW", "IPSW-COR", "LOGA-HUB", "CABA-INT"]

PRECINCT_SPECS = {
    "REDC-PEN": {
        "name": "Redcliffe Peninsula Mobility Corridor",
        "legacy": "SEQ-P1",
        "capex_m": 62.0,
        # Step 1: strong arterial demand, wide spare parallel feeders (V/C 0.40 -> 0.53)
        "art_commuters_k": 30.0, "art_len_km": 3.4, "art_base_veh": 1150.0,
        "feed_cap_veh": 2000.0, "feed_base_vc": 0.40, "feed_len_km": 3.2, "feed_t0_min_km": 1.45,
        # Step 2: moderate rebate R=600
        "rebate_2027": 600.0, "emp_2027": 13500, "dist_mean": 1.65,
        # Step 3: newer inland/clay mix
        "soil_mix": (0.08, 0.34, 0.58), "age_cohort": "young", "n_assets": 680, "rep_cost_k": 148.0,
    },
    "WYNN-PRT": {
        "name": "Wynnum Port Freight-Commuter Corridor",
        "legacy": "SEQ-P2",
        "capex_m": 64.0,
        # Step 1: moderate arterial & moderate feeder load
        "art_commuters_k": 24.5, "art_len_km": 3.1, "art_base_veh": 1060.0,
        "feed_cap_veh": 1750.0, "feed_base_vc": 0.49, "feed_len_km": 2.9, "feed_t0_min_km": 1.45,
        # Step 2: low-moderate targeted rebate R=400 on large commercial base -> high MTE, vulnerable to linear 2SLS!
        "rebate_2027": 400.0, "emp_2027": 26500, "dist_mean": 1.55,
        # Step 3: moderate clay/sandstone
        "soil_mix": (0.10, 0.42, 0.48), "age_cohort": "mid", "n_assets": 680, "rep_cost_k": 150.0,
    },
    "SPRI-GRW": {
        "name": "Springfield Lakes Growth Precinct",
        "legacy": "SEQ-P3",
        "capex_m": 60.0,
        # Step 1: strong arterial, moderate feeder
        "art_commuters_k": 31.5, "art_len_km": 3.3, "art_base_veh": 1080.0,
        "feed_cap_veh": 1780.0, "feed_base_vc": 0.48, "feed_len_km": 3.0, "feed_t0_min_km": 1.45,
        # Step 2: moderate rebate R=640
        "rebate_2027": 640.0, "emp_2027": 12200, "dist_mean": 1.80,
        # Step 3: predominantly post-2021 greenfield INLAND_SANDSTONE (a_entry=0 -> ~1.01x RC ratio vs CABA-INT 1.69x!)
        "soil_mix": (0.00, 0.02, 0.98), "age_cohort": "young", "n_assets": 1050, "rep_cost_k": 215.0,
    },
    "IPSW-COR": {
        "name": "Ipswich Rail-Bus Interchange",
        "legacy": "SEQ-P4",
        "capex_m": 61.0,
        # Step 1 TRAP: huge arterial gross savings (+34M), tight feeders pushed V/C 0.78 -> 1.11 (BPR cliff!)
        "art_commuters_k": 44.5, "art_len_km": 3.9, "art_base_veh": 1520.0,
        "feed_cap_veh": 1360.0, "feed_base_vc": 0.78, "feed_len_km": 3.6, "feed_t0_min_km": 1.55,
        # Step 2: healthy moderate rebate R=620
        "rebate_2027": 620.0, "emp_2027": 13500, "dist_mean": 1.70,
        # Step 3: moderate clay/sandstone
        "soil_mix": (0.09, 0.44, 0.47), "age_cohort": "mid", "n_assets": 660, "rep_cost_k": 146.0,
    },
    "LOGA-HUB": {
        "name": "Logan Central Transit Precinct",
        "legacy": "SEQ-P5",
        "capex_m": 63.0,
        # Step 1: solid arterial, moderate feeder
        "art_commuters_k": 25.0, "art_len_km": 3.1, "art_base_veh": 1060.0,
        "feed_cap_veh": 1750.0, "feed_base_vc": 0.50, "feed_len_km": 2.9, "feed_t0_min_km": 1.45,
        # Step 2 TRAP: high rebate R=1760 attracts ~87% take-up -> negative net value vs +20M OLS/PSM illusion (and >0 under linear 2SLS)!
        "rebate_2027": 1760.0, "emp_2027": 12400, "dist_mean": 1.50,
        # Step 3: moderate
        "soil_mix": (0.10, 0.43, 0.47), "age_cohort": "mid", "n_assets": 680, "rep_cost_k": 148.0,
    },
    "CABA-INT": {
        "name": "Caboolture Arterial & Drainage Upgrade",
        "legacy": "SEQ-P6",
        "capex_m": 59.0,
        # Step 1: strong arterial, moderate feeder
        "art_commuters_k": 38.5, "art_len_km": 3.55, "art_base_veh": 1080.0,
        "feed_cap_veh": 1780.0, "feed_base_vc": 0.49, "feed_len_km": 3.0, "feed_t0_min_km": 1.45,
        # Step 2: healthy moderate rebate R=600
        "rebate_2027": 600.0, "emp_2027": 15000, "dist_mean": 1.65,
        # Step 3 TRAP: aging 1997-2012 COASTAL_SULFATE trunk culverts on coastal floodplain -> massive 2027 renewal cost under LT+IC vs tiny under naive RC!
        "soil_mix": (0.90, 0.10, 0.00), "age_cohort": "old", "n_assets": 1550, "rep_cost_k": 230.0,
    },
}

S1_ART_SAVE_MIN_KM = 0.78
S1_DIVERT_SHARE = 0.29
S1_BPR_ALPHA = 0.85
S1_BPR_GAMMA = 4.10
S1_FEED_OCC = 1.24

S2_REBATE_TIERS = np.array([0.0, 300.0, 600.0, 950.0, 1400.0, 1900.0])
S2_SECTORS = ["OFFICE_PARK", "RETAIL_HUB", "LIGHT_INDUSTRIAL", "LOGISTICS"]
S2_SECTOR_BASE_TRIPS = np.array([185.0, 205.0, 225.0, 245.0])
S2_SECTOR_TAKEUP_SHIFT = np.array([0.22, 0.06, -0.08, -0.22])
S2_MTE_A = 205.0
S2_MTE_LAM = 3.15

S3_SOILS = ["COASTAL_SULFATE", "ALLUVIAL_CLAY", "INLAND_SANDSTONE"]
S3_CMMS_MIGRATION_YR = 2021.0
S3_TRUE_K = 2.35
S3_TRUE_ETA = {"COASTAL_SULFATE": 14.2, "ALLUVIAL_CLAY": 24.5, "INLAND_SANDSTONE": 21.5}


def select_funded_slate(net_map):
    eligible = [p for p in PRECINCTS if net_map[p] >= MIN_NET_FLOOR_AUD_M]
    eligible.sort(key=lambda p: (-net_map[p], p))
    funded = []
    spent = 0.0
    for p in eligible:
        cx = PRECINCT_SPECS[p]["capex_m"]
        if spent + cx <= CAP_BUDGET_AUD_M + 1e-9:
            funded.append(p)
            spent += cx
    return funded


def slate_key(funded_list):
    return tuple(sorted(funded_list))


# =============================================================================
# STEP 1: CORRIDOR TRAFFIC & ADJACENT FEEDER BPR DISPLACEMENT
# =============================================================================

def generate_step1(rng):
    n_weeks = 208
    weeks = np.arange(n_weeks)
    week_macro = 0.08 * np.sin(2.0 * np.pi * weeks / 52.0) + 0.00055 * weeks + rng.normal(0.0, 0.025, n_weeks)

    links = []
    lid = 0
    for pi, p in enumerate(PRECINCTS):
        sp = PRECINCT_SPECS[p]
        act_weeks = [26, 44, 62, 84, 106, 128, 152, 174, 999, 999]
        for k in range(10):
            art_id = lid; lid += 1
            feed_id = lid; lid += 1
            a_len = sp["art_len_km"] * rng.uniform(0.88, 1.12)
            a_comm = (sp["art_commuters_k"] / 10.0) * rng.uniform(0.90, 1.10)
            a_veh = sp["art_base_veh"] * rng.uniform(0.88, 1.12)
            f_len = sp["feed_len_km"] * rng.uniform(0.90, 1.10)
            f_cap = sp["feed_cap_veh"] * rng.uniform(0.90, 1.10)
            f_vc_2027 = sp["feed_base_vc"] * rng.uniform(0.94, 1.06)
            if p == "IPSW-COR" and k < 8:
                f_vc_hist = rng.uniform(0.52, 0.86) if k < 6 else rng.uniform(0.80, 0.92)
            elif p == "REDC-PEN":
                f_vc_hist = rng.uniform(0.36, 0.66)
            else:
                f_vc_hist = rng.uniform(0.42, 0.88)
            f_t0 = sp["feed_t0_min_km"] * rng.uniform(0.94, 1.06)
            links.append({
                "link_id": art_id, "precinct": pi, "role": "ARTERIAL", "paired_id": feed_id,
                "len_km": a_len, "comm_k_2027": a_comm, "veh_2027": a_veh, "veh_hist": a_veh * rng.uniform(0.94, 1.02),
                "cap_veh": a_veh * 1.35, "t0_min_km": 1.65 * rng.uniform(0.94, 1.06),
                "act_week": act_weeks[k],
            })
            links.append({
                "link_id": feed_id, "precinct": pi, "role": "ADJACENT_FEEDER", "paired_id": art_id,
                "len_km": f_len, "comm_k_2027": 0.0, "veh_2027": f_vc_2027 * f_cap,
                "veh_hist": f_vc_hist * f_cap, "cap_veh": f_cap, "t0_min_km": f_t0,
                "act_week": act_weeks[k],
            })

    for k in range(24):
        pi = k % len(PRECINCTS)
        is_art = (k < 12)
        f_cap = rng.uniform(1350.0, 1950.0)
        f_vc = rng.uniform(0.40, 0.95)
        links.append({
            "link_id": lid, "precinct": pi, "role": "DISTANT_ART" if is_art else "DISTANT_FEED",
            "paired_id": -1, "len_km": rng.uniform(2.5, 3.8),
            "comm_k_2027": 0.0, "veh_2027": f_vc * f_cap, "veh_hist": f_vc * f_cap,
            "cap_veh": f_cap, "t0_min_km": 1.65 if is_art else 1.48, "act_week": 999,
        })
        lid += 1

    n_links = len(links)
    n_obs = n_links * n_weeks
    obs_link = np.repeat(np.arange(n_links), n_weeks)
    obs_week = np.tile(weeks, n_links)
    obs_year = 2023 + (obs_week // 52)
    obs_role = np.array([links[i]["role"] for i in obs_link])
    obs_prec = np.array([links[i]["precinct"] for i in obs_link])
    obs_t0 = np.array([links[i]["t0_min_km"] for i in obs_link])
    obs_cap = np.array([links[i]["cap_veh"] for i in obs_link])
    obs_len = np.array([links[i]["len_km"] for i in obs_link])
    obs_act = np.array([links[i]["act_week"] for i in obs_link])
    obs_treated = (obs_week >= obs_act).astype(np.float64)

    link_fe_tt = rng.normal(0.0, 0.12, n_links)
    link_base_veh = np.array([l["veh_hist"] for l in links])

    w_dem = np.clip(1.0 + 0.07 * np.sin(2.0 * np.pi * obs_week / 52.0) + rng.normal(0.0, 0.075, n_obs), 0.72, 1.28)
    art_veh_raw = link_base_veh[obs_link] * w_dem

    is_art = (obs_role == "ARTERIAL")
    is_feed = (obs_role == "ADJACENT_FEEDER")
    is_dist_art = (obs_role == "DISTANT_ART")
    is_dist_feed = (obs_role == "DISTANT_FEED")

    divert_veh = np.zeros(n_obs)
    art_flow_mat = art_veh_raw.reshape(n_links, n_weeks)
    for i, l in enumerate(links):
        if l["role"] == "ADJACENT_FEEDER":
            p_id = l["paired_id"]
            sl = slice(i * n_weeks, (i + 1) * n_weeks)
            tr = (weeks >= l["act_week"]).astype(np.float64)
            divert_veh[sl] = tr * S1_DIVERT_SHARE * art_flow_mat[p_id]

    obs_veh = art_veh_raw.copy()
    obs_veh[is_art] = art_veh_raw[is_art] * (1.0 - S1_DIVERT_SHARE * obs_treated[is_art])
    obs_veh[is_feed] = art_veh_raw[is_feed] + divert_veh[is_feed]
    obs_vc = obs_veh / obs_cap

    obs_tt = np.zeros(n_obs)
    m_art_all = is_art | is_dist_art
    obs_tt[m_art_all] = (
        obs_t0[m_art_all] * 1.38
        + link_fe_tt[obs_link[m_art_all]]
        + week_macro[obs_week[m_art_all]]
        - S1_ART_SAVE_MIN_KM * obs_treated[m_art_all]
        + rng.normal(0.0, 0.065, np.sum(m_art_all))
    )
    m_feed_all = is_feed | is_dist_feed
    obs_tt[m_feed_all] = (
        obs_t0[m_feed_all] * (1.0 + S1_BPR_ALPHA * (obs_vc[m_feed_all] ** S1_BPR_GAMMA))
        + link_fe_tt[obs_link[m_feed_all]]
        + week_macro[obs_week[m_feed_all]]
        + rng.normal(0.0, 0.055, np.sum(m_feed_all))
    )

    # Exact structural truth per precinct
    truth = _s1_project_precincts(
        {"links": links}, S1_ART_SAVE_MIN_KM, S1_DIVERT_SHARE,
        lambda t0_q, vc_q: t0_q * S1_BPR_ALPHA * (vc_q ** S1_BPR_GAMMA)
    )

    return {
        "links": links, "link_id": obs_link, "week": obs_week, "year": obs_year,
        "role": obs_role, "precinct": obs_prec, "t0": obs_t0, "cap": obs_cap,
        "len_km": obs_len, "treated": obs_treated, "veh": obs_veh, "vc": obs_vc,
        "tt_min_km": obs_tt, "n_links": n_links, "n_weeks": n_weeks, "truth": truth,
    }


def _s1_est_arterial_and_diversion(d, mask=None, use_adj_as_ctrl=False):
    if mask is None:
        mask = np.ones(len(d["week"]), dtype=bool)
    if use_adj_as_ctrl:
        m_a = mask & ((d["role"] == "ARTERIAL") | (d["role"] == "ADJACENT_FEEDER") | (d["role"] == "DISTANT_ART"))
        tr_a = ((d["role"] == "ARTERIAL") & (d["treated"] > 0.5)).astype(np.float64)[m_a]
    else:
        m_a = mask & ((d["role"] == "ARTERIAL") | (d["role"] == "DISTANT_ART"))
        tr_a = d["treated"][m_a]

    lid_a, wk_a, y_a = d["link_id"][m_a], d["week"][m_a], d["tt_min_km"][m_a]
    _, inv_l = np.unique(lid_a, return_inverse=True)
    _, inv_w = np.unique(wk_a, return_inverse=True)
    yt, xt = y_a.copy(), tr_a.copy()
    for _ in range(8):
        yt -= (np.bincount(inv_l, yt) / np.maximum(1, np.bincount(inv_l)))[inv_l]
        xt -= (np.bincount(inv_l, xt) / np.maximum(1, np.bincount(inv_l)))[inv_l]
        yt -= (np.bincount(inv_w, yt) / np.maximum(1, np.bincount(inv_w)))[inv_w]
        xt -= (np.bincount(inv_w, xt) / np.maximum(1, np.bincount(inv_w)))[inv_w]
    art_save = -float(np.dot(xt, yt) / max(1e-12, np.dot(xt, xt)))

    m_f = mask & ((d["role"] == "ADJACENT_FEEDER") | (d["role"] == "DISTANT_FEED"))
    lid_f, wk_f, veh_f = d["link_id"][m_f], d["week"][m_f], d["veh"][m_f]
    art_pre_mean = {}
    for l in d["links"]:
        if l["role"] == "ARTERIAL":
            ml = mask & (d["link_id"] == l["link_id"]) & (d["treated"] < 0.5)
            art_pre_mean[l["link_id"]] = float(np.mean(d["veh"][ml])) if np.any(ml) else float(np.mean(d["veh"][mask & (d["link_id"] == l["link_id"])]))
    x_div = np.zeros(np.sum(m_f))
    idx_f = np.where(m_f)[0]
    for k_i, gi in enumerate(idx_f):
        l = d["links"][d["link_id"][gi]]
        if l["role"] == "ADJACENT_FEEDER" and d["treated"][gi] > 0.5:
            x_div[k_i] = art_pre_mean[l["paired_id"]]
    _, inv_lf = np.unique(lid_f, return_inverse=True)
    _, inv_wf = np.unique(wk_f, return_inverse=True)
    yf, xf = veh_f.copy(), x_div.copy()
    for _ in range(8):
        yf -= (np.bincount(inv_lf, yf) / np.maximum(1, np.bincount(inv_lf)))[inv_lf]
        xf -= (np.bincount(inv_lf, xf) / np.maximum(1, np.bincount(inv_lf)))[inv_lf]
        yf -= (np.bincount(inv_wf, yf) / np.maximum(1, np.bincount(inv_wf)))[inv_wf]
        xf -= (np.bincount(inv_wf, xf) / np.maximum(1, np.bincount(inv_wf)))[inv_wf]
    theta = float(np.dot(xf, yf) / max(1e-12, np.dot(xf, xf)))
    return art_save, theta


def _s1_fit_bpr_curve(d, mask=None, method="bpr_nls", huber=False):
    if mask is None:
        mask = np.ones(len(d["week"]), dtype=bool)
    m = mask & ((d["role"] == "ADJACENT_FEEDER") | (d["role"] == "DISTANT_FEED"))
    vc, t0, y, lid, wk = d["vc"][m], d["t0"][m], d["tt_min_km"][m], d["link_id"][m], d["week"][m]
    _, inv_l = np.unique(lid, return_inverse=True)
    _, inv_w = np.unique(wk, return_inverse=True)

    def _dm(vec):
        v = vec.copy()
        for _ in range(5):
            v -= (np.bincount(inv_l, v) / np.maximum(1, np.bincount(inv_l)))[inv_l]
            v -= (np.bincount(inv_w, v) / np.maximum(1, np.bincount(inv_w)))[inv_w]
        return v

    y_dm = _dm(y)

    if method == "bpr_nls":
        def resid(p): return y_dm - _dm(t0 * p[0] * (vc ** p[1]))
        res = optimize.least_squares(resid, [0.80, 3.80], bounds=([0.05, 1.2], [5.0, 8.0]),
                                     loss=("huber" if huber else "linear"), f_scale=0.10)
        a, g = float(res.x[0]), float(res.x[1])
        return lambda t0_q, vc_q: t0_q * a * (vc_q ** g), {"alpha": a, "gamma": g}

    if method == "bpr_fixed_g4":
        fb = _dm(t0 * (vc ** 4.0))
        a = float(np.dot(fb, y_dm) / max(1e-12, np.dot(fb, fb)))
        return lambda t0_q, vc_q: t0_q * a * (vc_q ** 4.0), {"alpha": a, "gamma": 4.0}

    if method == "bpr_fixed_g38":
        fb = _dm(t0 * (vc ** 3.8))
        a = float(np.dot(fb, y_dm) / max(1e-12, np.dot(fb, fb)))
        return lambda t0_q, vc_q: t0_q * a * (vc_q ** 3.8), {"alpha": a, "gamma": 3.8}

    if method.startswith("poly_"):
        deg = int(method.split("_")[1])
        X = np.column_stack([_dm(t0 * (vc ** p)) for p in range(1, deg + 1)])
        b, _, _, _ = np.linalg.lstsq(X, y_dm, rcond=None)
        def _pred(t0_q, vc_q, bb=b, dd=deg):
            out = np.zeros_like(vc_q, dtype=np.float64)
            for idx_p, p in enumerate(range(1, dd + 1)): out += bb[idx_p] * t0_q * (vc_q ** p)
            return out
        return _pred, {"poly_deg": deg}

    if method.startswith("spline_"):
        knots = [0.50, 0.68, 0.82, 0.94, 1.04] if "5" in method else [0.55, 0.75, 0.90, 1.02]
        cols = [t0 * vc] + [t0 * np.maximum(0.0, vc - kn) ** 2 for kn in knots]
        X = np.column_stack([_dm(c) for c in cols])
        l2 = 1e-3 if "ridge" in method else 0.0
        b = np.linalg.solve(X.T @ X + l2 * np.eye(X.shape[1]), X.T @ y_dm)
        def _pred(t0_q, vc_q, bb=b, kns=knots):
            out = bb[0] * t0_q * vc_q
            for idx_k, kn in enumerate(kns): out += bb[idx_k + 1] * t0_q * (np.maximum(0.0, vc_q - kn) ** 2)
            return out
        return _pred, {"knots": knots}

    if method == "cubic_spline":
        knots = [0.55, 0.72, 0.86, 0.98]
        cols = [t0 * vc, t0 * (vc ** 2), t0 * (vc ** 3)] + [t0 * np.maximum(0.0, vc - kn) ** 3 for kn in knots]
        X = np.column_stack([_dm(c) for c in cols])
        b = np.linalg.solve(X.T @ X + 1e-4 * np.eye(X.shape[1]), X.T @ y_dm)
        def _pred(t0_q, vc_q, bb=b, kns=knots):
            out = bb[0] * t0_q * vc_q + bb[1] * t0_q * (vc_q ** 2) + bb[2] * t0_q * (vc_q ** 3)
            for idx_k, kn in enumerate(kns): out += bb[idx_k + 3] * t0_q * (np.maximum(0.0, vc_q - kn) ** 3)
            return out
        return _pred, {"cubic_knots": knots}

    if method == "exp_curve":
        def resid(p): return y_dm - _dm(t0 * p[0] * (np.exp(p[1] * vc) - 1.0))
        res = optimize.least_squares(resid, [0.04, 3.2], bounds=([1e-4, 0.5], [2.0, 8.0]))
        a, b_e = float(res.x[0]), float(res.x[1])
        return lambda t0_q, vc_q: t0_q * a * (np.exp(b_e * vc_q) - 1.0), {"a": a, "b": b_e}

    if method == "linear":
        X = _dm(t0 * vc)[:, None]
        b = float(np.linalg.lstsq(X, y_dm, rcond=None)[0][0])
        return lambda t0_q, vc_q, bb=b: bb * t0_q * vc_q, {"b_lin": b}

    raise ValueError(method)


def _s1_project_precincts(d, art_save, theta, bpr_fn, spill_mult=1.0, flat_spill_frac=None):
    out = {}
    for pi, p in enumerate(PRECINCTS):
        art_m, feed_pen_m = 0.0, 0.0
        for l in d["links"]:
            if l["precinct"] != pi:
                continue
            if l["role"] == "ARTERIAL":
                hrs_per_pk = (art_save * l["len_km"] / 60.0) * (l["comm_k_2027"] * 1000.0)
                art_m += (hrs_per_pk * PEAK_HRS_PER_YR * VOT_AUD_PER_HR) / 1e6
            elif l["role"] == "ADJACENT_FEEDER":
                p_art = d["links"][l["paired_id"]]
                v_pre = l["veh_2027"]
                v_post = v_pre + theta * p_art["veh_2027"]
                t0 = np.array([l["t0_min_km"]])
                dt = float(bpr_fn(t0, np.array([v_post / l["cap_veh"]]))[0] - bpr_fn(t0, np.array([v_pre / l["cap_veh"]]))[0])
                hrs_pen_pk = (dt * l["len_km"] / 60.0) * (v_post * S1_FEED_OCC)
                feed_pen_m += (hrs_pen_pk * PEAK_HRS_PER_YR * VOT_AUD_PER_HR) / 1e6
        out[p] = float(art_m * (1.0 - flat_spill_frac)) if flat_spill_frac is not None else float(art_m - spill_mult * feed_pen_m)
    return out


def solve_step1(d):
    art_g, theta_g = _s1_est_arterial_and_diversion(d)
    f_bpr_g, p_bpr = _s1_fit_bpr_curve(d, method="bpr_nls")
    golden = _s1_project_precincts(d, art_g, theta_g, f_bpr_g)

    m2426, m2526 = d["year"] >= 2024, d["year"] >= 2025
    art_24, th_24 = _s1_est_arterial_and_diversion(d, mask=m2426)
    art_25, th_25 = _s1_est_arterial_and_diversion(d, mask=m2526)

    variants = {
        "V_S1_bpr_nls": golden,
        "V_S1_bpr_huber": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="bpr_nls", huber=True)[0]),
        "V_S1_bpr_g4": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="bpr_fixed_g4")[0]),
        "V_S1_bpr_g38": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="bpr_fixed_g38")[0]),
        "V_S1_poly3": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="poly_3")[0]),
        "V_S1_poly4": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="poly_4")[0]),
        "V_S1_poly5": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="poly_5")[0]),
        "V_S1_spline4": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="spline_4")[0]),
        "V_S1_spline5": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="spline_5")[0]),
        "V_S1_spline5_ridge": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="spline_5_ridge")[0]),
        "V_S1_cubic_spline": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="cubic_spline")[0]),
        "V_S1_exp_curve": _s1_project_precincts(d, art_g, theta_g, _s1_fit_bpr_curve(d, method="exp_curve")[0]),
        "V_S1_bpr_2426": _s1_project_precincts(d, art_24, th_24, _s1_fit_bpr_curve(d, mask=m2426, method="bpr_nls")[0]),
        "V_S1_bpr_2526": _s1_project_precincts(d, art_25, th_25, _s1_fit_bpr_curve(d, mask=m2526, method="bpr_nls")[0]),
    }

    direct = _s1_project_precincts(d, art_g, theta_g, f_bpr_g, spill_mult=0.0)
    art_sutva, _ = _s1_est_arterial_and_diversion(d, use_adj_as_ctrl=True)
    sutva_wrong = _s1_project_precincts(d, art_sutva, theta_g, f_bpr_g, spill_mult=0.0)
    f_lin, _ = _s1_fit_bpr_curve(d, method="linear")
    rigorous = _s1_project_precincts(d, art_g, theta_g, f_lin)
    ofs = _s1_project_precincts(d, art_g, theta_g, f_bpr_g, flat_spill_frac=0.36)
    over = _s1_project_precincts(d, art_g, theta_g, f_bpr_g, flat_spill_frac=0.56)

    tr = d["year"] < 2026
    te = (d["year"] == 2026) & (d["role"] == "ADJACENT_FEEDER") & (d["treated"] > 0.5) & (d["vc"] >= 0.86)
    f_g_tr, _ = _s1_fit_bpr_curve(d, mask=tr, method="bpr_nls")
    f_lin_tr, _ = _s1_fit_bpr_curve(d, mask=tr, method="linear")
    m_tr_f = tr & ((d["role"] == "ADJACENT_FEEDER") | (d["role"] == "DISTANT_FEED"))

    def _f1_mae(fn, zero_spill=False, flat_mult=None):
        l_int = {}
        for i in np.unique(d["link_id"][m_tr_f]):
            mi = m_tr_f & (d["link_id"] == i)
            base_f = np.zeros(np.sum(mi)) if zero_spill else fn(d["t0"][mi], d["vc"][mi])
            l_int[i] = float(np.mean(d["tt_min_km"][mi] - base_f))
        te_idx = np.where(te)[0]
        pred = np.array([
            l_int[d["link_id"][gi]] + (0.0 if zero_spill else (
                flat_mult * float(f_g_tr(np.array([d["t0"][gi]]), np.array([d["vc"][gi]]))[0])
                if flat_mult is not None else float(fn(np.array([d["t0"][gi]]), np.array([d["vc"][gi]]))[0])
            ))
            for gi in te_idx
        ])
        y_te, vc_te = d["tt_min_km"][te_idx], d["vc"][te_idx]
        edges = np.quantile(vc_te, [0.0, 0.25, 0.50, 0.75, 1.0])
        edges[0] -= 1e-9; edges[-1] += 1e-9
        return float(np.mean([
            abs(float(np.mean(pred[(vc_te >= edges[q]) & (vc_te < edges[q + 1])])
                      - np.mean(y_te[(vc_te >= edges[q]) & (vc_te < edges[q + 1])])))
            for q in range(4)
        ]))

    f1 = {
        "golden": _f1_mae(f_g_tr),
        "direct": _f1_mae(f_g_tr, zero_spill=True),
        "rigorous": _f1_mae(f_lin_tr),
        "ofs": _f1_mae(f_g_tr, flat_mult=0.45),
        "cutoff": _f1_mae(f_lin_tr),
        "over": _f1_mae(f_g_tr, flat_mult=1.55),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "sutva_wrong": sutva_wrong, "ofs": ofs, "cutoff": rigorous, "over": over, "f1": f1,
        "params": {"art_save_min_km": art_g, "theta_divert": theta_g, **p_bpr},
    }


# =============================================================================
# STEP 2: VOLUNTARY COMMERCIAL REBATE -- ADVERSE SELECTION & MTE (LOCAL IV)
# =============================================================================

def generate_step2(rng):
    """Generate 36,000 parcel-half-year records (6,000 commercial parcels x 6 semi-annual waves, 2024-2026)."""
    n_parcels = 6000
    n_waves = 6
    n_obs = n_parcels * n_waves

    p_prec = np.repeat(np.arange(len(PRECINCTS)), n_parcels // len(PRECINCTS))
    p_sec = rng.integers(0, len(S2_SECTORS), size=n_parcels)
    p_dist = np.zeros(n_parcels)
    for pi, p in enumerate(PRECINCTS):
        m = p_prec == pi
        p_dist[m] = np.clip(rng.normal(PRECINCT_SPECS[p]["dist_mean"], 0.85, np.sum(m)), 0.25, 4.50)
    p_emp = np.clip(np.round(np.exp(rng.normal(math.log(36.0), 0.48, n_parcels))).astype(np.int64), 8, 220)

    # Unobserved latent car-dependence / inflexibility U_i ~ Uniform(0, 1) (strictly orthogonal to Z and X)
    p_U = rng.uniform(0.0, 1.0, size=n_parcels)

    # Randomized trial rebate tiers across parcels
    tier_probs = [0.16, 0.17, 0.17, 0.17, 0.17, 0.16]
    p_tier_idx = rng.choice(len(S2_REBATE_TIERS), size=n_parcels, p=tier_probs)
    p_Z = S2_REBATE_TIERS[p_tier_idx]

    pid = np.repeat(np.arange(n_parcels), n_waves)
    wave = np.tile(np.arange(n_waves), n_parcels)
    yr = 2024 + (wave // 2)
    prec = p_prec[pid]
    sec = p_sec[pid]
    dist = p_dist[pid]
    emp = p_emp[pid].astype(np.float64)
    Z = p_Z[pid]
    U = p_U[pid]

    lin_idx = -1.42 + 1.55 * (Z / 1000.0) - 0.18 * dist + S2_SECTOR_TAKEUP_SHIFT[sec]
    p_true = np.where(Z <= 0.0, 0.0, stats.norm.cdf(lin_idx))
    D = (U <= p_true).astype(np.float64)

    # Strong positive selection on unobserved U (175 * (U-0.5)) + steep declining MTE (S2_MTE_A * exp(-S2_MTE_LAM * U))
    half_season = np.array([2.5, -2.5])[wave % 2]
    y0 = S2_SECTOR_BASE_TRIPS[sec] + 18.0 * dist + half_season + 175.0 * (U - 0.5)
    delta_U = S2_MTE_A * np.exp(-S2_MTE_LAM * U)
    y = y0 - D * delta_U + rng.normal(0.0, 10.5, size=n_obs)

    sched_2027 = {}
    truth = {}
    for pi, p in enumerate(PRECINCTS):
        sp = PRECINCT_SPECS[p]
        m = p_prec == pi
        e_raw = p_emp[m].astype(np.float64)
        e_2027 = e_raw * (sp["emp_2027"] / np.sum(e_raw))
        sched_2027[p] = {"sec": p_sec[m], "dist": p_dist[m], "emp": e_2027, "rebate": sp["rebate_2027"]}
        li = -1.42 + 1.55 * (sp["rebate_2027"] / 1000.0) - 0.18 * p_dist[m] + S2_SECTOR_TAKEUP_SHIFT[p_sec[m]]
        ph = stats.norm.cdf(li)
        k_tr = S2_MTE_A * (1.0 - np.exp(-S2_MTE_LAM * ph)) / S2_MTE_LAM
        truth[p] = float(np.sum(e_2027 * (TRIP_SOCIAL_VAL_AUD * k_tr - ph * sp["rebate_2027"])) / 1e6)

    return {
        "pid": pid, "wave": wave, "year": yr, "precinct": prec, "sec": sec,
        "dist": dist, "emp": emp, "Z": Z, "D": D, "y": y,
        "sched_2027": sched_2027, "truth": truth,
    }


def _s2_fit_propensity(d, mask, link="probit"):
    m = mask & (d["Z"] > 0.0)
    use_quad = (link == "probit_quad")
    def _X(z_v, d_v, s_v):
        cols = [np.ones(len(z_v)), z_v / 1000.0]
        if use_quad: cols.append((z_v / 1000.0) ** 2)
        cols.append(d_v)
        for k in range(1, len(S2_SECTORS)): cols.append((s_v == k).astype(np.float64))
        return np.column_stack(cols)
    X = _X(d["Z"][m], d["dist"][m], d["sec"][m])
    y_d = d["D"][m]
    def _cdf(eta):
        return stats.norm.cdf(np.clip(eta, -8.0, 8.0)) if "probit" in link else special.expit(np.clip(eta, -12.0, 12.0))
    def nll(b):
        p = np.clip(_cdf(X @ b), 1e-7, 1.0 - 1e-7)
        return -float(np.sum(y_d * np.log(p) + (1.0 - y_d) * np.log(1.0 - p)))
    b = optimize.minimize(nll, np.zeros(X.shape[1]), method="BFGS").x
    return (lambda z_v, d_v, s_v: np.where(z_v <= 0.0, 0.0, _cdf(_X(z_v, d_v, s_v) @ b))), b


def _s2_eval_mte(d, mask, link="probit", mte_form="poly2", weighted=False):
    pred_p, _ = _s2_fit_propensity(d, mask, link=link)
    p_hat = pred_p(d["Z"][mask], d["dist"][mask], d["sec"][mask])
    y, dist, sec, wv = d["y"][mask], d["dist"][mask], d["sec"][mask], d["wave"][mask] % 2
    w = d["emp"][mask] if weighted else np.ones(len(y))
    sw = np.sqrt(w)
    X_ctrl = np.column_stack(
        [np.ones(len(y)), dist, (wv == 1).astype(np.float64)]
        + [(sec == k).astype(np.float64) for k in range(1, len(S2_SECTORS))]
    )

    if mte_form == "exp_mte":
        def _sse(lam):
            X = np.column_stack([X_ctrl, -(1.0 - np.exp(-lam * p_hat)) / lam])
            b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
            r = (y - X @ b) * sw
            return float(np.dot(r, r))
        lam_h = float(optimize.minimize_scalar(_sse, bounds=(0.15, 6.0), method="bounded").x)
        X = np.column_stack([X_ctrl, -(1.0 - np.exp(-lam_h * p_hat)) / lam_h])
        b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        A_h = float(b[-1])
        return pred_p, (lambda pv: A_h * (1.0 - np.exp(-lam_h * pv)) / lam_h), b[:X_ctrl.shape[1]], {"A": A_h, "lam": lam_h}

    if mte_form == "poly2":
        _Kb = lambda pv: np.column_stack([pv, pv ** 2])
    elif mte_form == "poly3":
        _Kb = lambda pv: np.column_stack([pv, pv ** 2, pv ** 3])
    elif mte_form == "spline_3":
        _Kb = lambda pv: np.column_stack([pv, np.maximum(0.0, pv - 0.30) ** 2, np.maximum(0.0, pv - 0.60) ** 2])
    elif mte_form == "spline_4":
        _Kb = lambda pv: np.column_stack([pv, np.maximum(0.0, pv - 0.25) ** 2, np.maximum(0.0, pv - 0.50) ** 2, np.maximum(0.0, pv - 0.72) ** 2])
    elif mte_form == "heckman_norm":
        def _phi_inv(pv):
            out = np.zeros_like(pv, dtype=np.float64)
            pos = (pv > 1e-6) & (pv < 1.0 - 1e-6)
            out[pos] = stats.norm.pdf(stats.norm.ppf(pv[pos]))
            return out
        _Kb = lambda pv: np.column_stack([pv, _phi_inv(pv)])
    elif mte_form == "linear_2sls":
        _Kb = lambda pv: pv[:, None]
    else:
        raise ValueError(mte_form)

    X = np.column_stack([X_ctrl, -_Kb(p_hat)])
    b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    b_ctrl, b_k = b[:X_ctrl.shape[1]], b[X_ctrl.shape[1]:]
    return pred_p, (lambda pv: _Kb(pv) @ b_k), b_ctrl, {"b_k": b_k.tolist()}


def _s2_project(d, pred_p, K_fn):
    out = {}
    for p in PRECINCTS:
        sc = d["sched_2027"][p]
        ph = pred_p(np.full(len(sc["emp"]), sc["rebate"]), sc["dist"], sc["sec"])
        net_aud = np.sum(sc["emp"] * (TRIP_SOCIAL_VAL_AUD * K_fn(ph) - ph * sc["rebate"]))
        out[p] = float(net_aud / 1e6)
    return out


def _s2_eval_binned_itt(d, mask):
    pred_p, _ = _s2_fit_propensity(d, mask, link="probit")
    y, Z, dist, sec, wv = d["y"][mask], d["Z"][mask], d["dist"][mask], d["sec"][mask], d["wave"][mask] % 2
    X_ctrl = np.column_stack(
        [np.ones(len(y)), dist, (wv == 1).astype(np.float64)]
        + [(sec == k).astype(np.float64) for k in range(1, len(S2_SECTORS))]
    )
    Z_dums = np.column_stack([(Z == zt).astype(np.float64) for zt in S2_REBATE_TIERS[1:]])
    X = np.column_stack([X_ctrl, -Z_dums])
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    itt_k = np.concatenate([[0.0], b[X_ctrl.shape[1]:]])
    p_knots = np.array([0.0] + [float(np.mean(d["D"][mask & (d["Z"] == zt)])) for zt in S2_REBATE_TIERS[1:]])
    return pred_p, (lambda pv: np.interp(pv, p_knots, itt_k)), b[:X_ctrl.shape[1]]


def _s2_eval_observational(d, mask, adjust_X=True):
    pred_p, _ = _s2_fit_propensity(d, mask, link="probit")
    y, D = d["y"][mask], d["D"][mask]
    if not adjust_X:
        eff = float(np.mean(y[D < 0.5]) - np.mean(y[D > 0.5]))
        b_ctrl = None
    else:
        dist, sec, wv = d["dist"][mask], d["sec"][mask], d["wave"][mask] % 2
        X = np.column_stack(
            [np.ones(len(y)), dist, (wv == 1).astype(np.float64)]
            + [(sec == k).astype(np.float64) for k in range(1, len(S2_SECTORS))]
            + [-D]
        )
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        eff, b_ctrl = float(b[-1]), b[:-1]
    return pred_p, (lambda pv: eff * pv), b_ctrl, eff


def solve_step2(d):
    m_all = np.ones(len(d["year"]), dtype=bool)
    m2526, m26 = d["year"] >= 2025, d["year"] == 2026

    p_g, k_g, _, par_g = _s2_eval_mte(d, m_all, link="probit", mte_form="poly2")
    golden = _s2_project(d, p_g, k_g)

    variants = {
        "V_S2_liv_poly2_probit": golden,
        "V_S2_liv_poly2_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="poly2")[:2]),
        "V_S2_liv_poly2_quadp": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit_quad", mte_form="poly2")[:2]),
        "V_S2_liv_poly2_w": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="poly2", weighted=True)[:2]),
        "V_S2_liv_poly3_probit": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="poly3")[:2]),
        "V_S2_liv_poly3_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="poly3")[:2]),
        "V_S2_liv_spline3": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="spline_3")[:2]),
        "V_S2_liv_spline3_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="spline_3")[:2]),
        "V_S2_liv_spline4": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="spline_4")[:2]),
        "V_S2_liv_exp_mte": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="exp_mte")[:2]),
        "V_S2_liv_exp_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="exp_mte")[:2]),
        "V_S2_heckman_norm": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="heckman_norm")[:2]),
        "V_S2_heckman_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="heckman_norm")[:2]),
        "V_S2_binned_itt": _s2_project(d, *_s2_eval_binned_itt(d, m_all)[:2]),
        "V_S2_liv_2526": _s2_project(d, *_s2_eval_mte(d, m2526, link="probit", mte_form="poly2")[:2]),
        "V_S2_liv_2026": _s2_project(d, *_s2_eval_mte(d, m26, link="probit", mte_form="poly2")[:2]),
    }

    p_dir, k_dir, _, eff_dir = _s2_eval_observational(d, m_all, adjust_X=False)
    direct = _s2_project(d, p_dir, k_dir)
    p_rig, k_rig, _, eff_rig = _s2_eval_observational(d, m_all, adjust_X=True)
    rigorous = _s2_project(d, p_rig, k_rig)
    p_2sls, k_2sls, _, par_2sls = _s2_eval_mte(d, m_all, link="probit", mte_form="linear_2sls")
    over = _s2_project(d, p_2sls, k_2sls)
    p_2sls_pos, k_2sls_pos, _, _ = _s2_eval_mte(d, d["Z"] > 0.0, link="probit", mte_form="linear_2sls")
    ofs = _s2_project(d, p_2sls_pos, k_2sls_pos)

    tr, te = d["year"] < 2026, d["year"] == 2026
    te_dist, te_sec, te_wv = d["dist"][te], d["sec"][te], d["wave"][te] % 2
    X_te = np.column_stack(
        [np.ones(np.sum(te)), te_dist, (te_wv == 1).astype(np.float64)]
        + [(te_sec == k).astype(np.float64) for k in range(1, len(S2_SECTORS))]
    )
    y_te, Z_te = d["y"][te], d["Z"][te]

    def _f2_mae(pred_p_fn, K_fn, b_c, raw_y0=None):
        ph_te = pred_p_fn(Z_te, te_dist, te_sec)
        y0_hat = np.full(len(y_te), raw_y0) if b_c is None else (X_te @ b_c)
        y_pred = y0_hat - K_fn(ph_te)
        obs_z0 = float(np.mean(y_te[Z_te == 0.0]))
        prd_z0 = float(np.mean(y_pred[Z_te == 0.0]))
        return float(np.mean([
            abs((float(np.mean(y_pred[Z_te == zt])) - prd_z0) - (float(np.mean(y_te[Z_te == zt])) - obs_z0))
            for zt in S2_REBATE_TIERS[1:]
        ]))

    pg_t, kg_t, bcg_t, _ = _s2_eval_mte(d, tr, link="probit", mte_form="poly2")
    pd_t, kd_t, _, _ = _s2_eval_observational(d, tr, adjust_X=False)
    pr_t, kr_t, bcr_t, _ = _s2_eval_observational(d, tr, adjust_X=True)
    p2_t, k2_t, bc2_t, _ = _s2_eval_mte(d, tr, link="probit", mte_form="linear_2sls")
    p2p_t, k2p_t, bc2p_t, _ = _s2_eval_mte(d, tr & (d["Z"] > 0.0), link="probit", mte_form="linear_2sls")
    y0_raw_tr = float(np.mean(d["y"][tr & (d["Z"] == 0.0)]))

    f2 = {
        "golden": _f2_mae(pg_t, kg_t, bcg_t),
        "direct": _f2_mae(pd_t, kd_t, None, raw_y0=y0_raw_tr),
        "rigorous": _f2_mae(pr_t, kr_t, bcr_t),
        "ofs": _f2_mae(p2p_t, k2p_t, bc2p_t),
        "cutoff": _f2_mae(p2_t, k2_t, bc2_t),
        "over": _f2_mae(p2_t, k2_t, bc2_t),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": over, "over": over, "f2": f2,
        "params": {"poly2_bk": par_g["b_k"], "obs_eff": eff_rig, "dir_eff": eff_dir, "late_2sls": par_2sls["b_k"][0]},
    }


# =============================================================================
# STEP 3: SUBSURFACE CULVERT RENEWAL -- LEFT-TRUNCATION + INTERVAL CENSORING
# =============================================================================

def generate_step3(rng):
    records = []
    aid = 0
    for pi, p in enumerate(PRECINCTS):
        sp = PRECINCT_SPECS[p]
        soil_probs = sp["soil_mix"]
        n_target = sp["n_assets"]
        got = 0
        while got < n_target:
            soil_idx = int(rng.choice(3, p=soil_probs))
            soil = S3_SOILS[soil_idx]
            if sp["age_cohort"] == "old":
                inst_yr = float(rng.choice([
                    rng.uniform(1997.0, 2012.0), rng.uniform(2010.0, 2020.0), rng.uniform(2018.0, 2025.5)
                ], p=[0.74, 0.16, 0.10]))
            elif soil == "INLAND_SANDSTONE":
                # Post-merger greenfield inland sandstone growth corridors (2021.0-2025.5, a_entry = 0.0 identically)
                inst_yr = float(rng.uniform(2021.0, 2025.5))
            elif sp["age_cohort"] == "young":
                inst_yr = float(rng.uniform(2012.0, 2025.5))
            else:
                inst_yr = float(rng.uniform(2002.0, 2025.5))

            cmms_entry = max(S3_CMMS_MIGRATION_YR, inst_yr)
            a_entry = cmms_entry - inst_yr

            eta = S3_TRUE_ETA[soil]
            u_draw = rng.uniform(1e-7, 1.0 - 1e-7)
            t_fail_age = eta * ((-math.log(u_draw)) ** (1.0 / S3_TRUE_K))

            if t_fail_age <= a_entry:
                continue

            fail_cal = inst_yr + t_fail_age
            t_cur = cmms_entry + rng.uniform(0.30, 1.15)
            insp_dates = []
            failed = False
            a_L = a_entry
            a_R = None
            while t_cur < 2026.98:
                insp_dates.append(t_cur)
                if fail_cal <= t_cur:
                    failed = True
                    a_R = t_cur - inst_yr
                    break
                else:
                    a_L = t_cur - inst_yr
                t_cur += rng.uniform(1.00, 2.00)

            if not failed:
                a_last_intact = a_L
                if len(insp_dates) == 0:
                    t_i = min(2026.90, cmms_entry + 0.50)
                    insp_dates.append(t_i)
                    if fail_cal <= t_i:
                        failed = True
                        a_R = t_i - inst_yr
                    else:
                        a_last_intact = t_i - inst_yr
            else:
                a_last_intact = a_L

            rep_cost = sp["rep_cost_k"] * rng.uniform(0.78, 1.24)
            records.append({
                "asset_id": aid, "precinct": pi, "soil": soil_idx,
                "inst_yr": inst_yr, "cmms_entry": cmms_entry, "a_entry": a_entry,
                "failed": 1 if failed else 0, "a_L": a_L,
                "a_R": (a_R if failed else a_last_intact),
                "a_cmms_L": max(0.0, a_L - a_entry),
                "a_cmms_R": max(0.05, (a_R if failed else a_last_intact) - a_entry),
                "age_2027": 2027.0 - inst_yr, "cmms_age_2027": 2027.0 - cmms_entry,
                "fail_cal": (insp_dates[-1] if failed else 9999.0),
                "rep_cost_k": rep_cost, "insp_dates": insp_dates,
            })
            aid += 1
            got += 1

    keys = ["asset_id", "precinct", "soil", "inst_yr", "cmms_entry", "a_entry",
            "failed", "a_L", "a_R", "a_cmms_L", "a_cmms_R", "age_2027", "cmms_age_2027",
            "fail_cal", "rep_cost_k"]
    out = {k: np.array([r[k] for r in records]) for k in keys}
    out["records"] = records
    true_par = {0: (S3_TRUE_K, S3_TRUE_ETA["COASTAL_SULFATE"]),
                1: (S3_TRUE_K, S3_TRUE_ETA["ALLUVIAL_CLAY"]),
                2: (S3_TRUE_K, S3_TRUE_ETA["INLAND_SANDSTONE"])}
    out["truth"] = _s3_project_2027(out, "weibull", true_par)
    return out


def _surv_fn(t, family, params):
    t = np.maximum(t, 1e-6)
    if family == "weibull":
        k, eta = params
        return np.exp(-((t / eta) ** k))
    if family == "lognormal":
        mu, sig = params
        return stats.norm.sf((np.log(t) - mu) / sig)
    if family == "loglogistic":
        k, eta = params
        return 1.0 / (1.0 + (t / eta) ** k)
    if family == "gamma":
        k, theta = params
        return stats.gamma.sf(t, a=k, scale=theta)
    if family == "piecewise":
        knots, rates = params
        edges = [0.0] + list(knots) + [1e9]
        H = np.zeros_like(t, dtype=np.float64)
        for j, r in enumerate(rates):
            H += r * np.clip(t - edges[j], 0.0, edges[j + 1] - edges[j])
        return np.exp(-H)
    raise ValueError(family)


def _fit_s3_soil_family(a_en, a_L, a_R, failed, soil, family="weibull",
                        left_trunc=True, interval_cens=True, pooled_soil=False,
                        common_shape=True, use_midpoint=False, knots=None, weights=None):
    w_all = np.ones_like(a_en) if weights is None else weights / np.mean(weights)

    def _fit_one(en, L, R, fl, w):
        if family == "weibull":
            def nll(p):
                k, eta = math.exp(p[0]), math.exp(p[1])
                S_en = _surv_fn(en, "weibull", (k, eta)) if left_trunc else np.ones_like(en)
                if interval_cens:
                    lik_f = np.clip((_surv_fn(L, "weibull", (k, eta)) - _surv_fn(R, "weibull", (k, eta))) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                    lik_c = np.clip(_surv_fn(R, "weibull", (k, eta)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                else:
                    t_e = np.maximum(0.5 * (L + R) if use_midpoint else R, en + 1e-4 if left_trunc else 1e-4)
                    S_t = _surv_fn(t_e, "weibull", (k, eta))
                    h_t = (k / eta) * ((t_e / eta) ** (k - 1.0))
                    lik_f = np.clip((h_t * S_t) / np.maximum(S_en, 1e-12), 1e-12, 1e6)
                    lik_c = np.clip(_surv_fn(R, "weibull", (k, eta)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                return -float(np.sum(w * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c))))
            res = optimize.minimize(nll, [math.log(2.6), math.log(24.0)], method="Nelder-Mead", options={"maxiter": 2000})
            return (math.exp(res.x[0]), math.exp(res.x[1]))

        if family == "lognormal":
            def nll(p):
                mu, sig = p[0], math.exp(p[1])
                S_en = _surv_fn(en, "lognormal", (mu, sig)) if left_trunc else np.ones_like(en)
                lik_f = np.clip((_surv_fn(L, "lognormal", (mu, sig)) - _surv_fn(R, "lognormal", (mu, sig))) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                lik_c = np.clip(_surv_fn(R, "lognormal", (mu, sig)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                return -float(np.sum(w * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c))))
            res = optimize.minimize(nll, [math.log(24.0), math.log(0.40)], method="Nelder-Mead", options={"maxiter": 2000})
            return (float(res.x[0]), math.exp(res.x[1]))

        if family == "loglogistic":
            def nll(p):
                k, eta = math.exp(p[0]), math.exp(p[1])
                S_en = _surv_fn(en, "loglogistic", (k, eta)) if left_trunc else np.ones_like(en)
                lik_f = np.clip((_surv_fn(L, "loglogistic", (k, eta)) - _surv_fn(R, "loglogistic", (k, eta))) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                lik_c = np.clip(_surv_fn(R, "loglogistic", (k, eta)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                return -float(np.sum(w * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c))))
            res = optimize.minimize(nll, [math.log(3.8), math.log(24.0)], method="Nelder-Mead", options={"maxiter": 2000})
            return (math.exp(res.x[0]), math.exp(res.x[1]))

        if family == "gamma":
            def nll(p):
                k, th = math.exp(p[0]), math.exp(p[1])
                S_en = _surv_fn(en, "gamma", (k, th)) if left_trunc else np.ones_like(en)
                lik_f = np.clip((_surv_fn(L, "gamma", (k, th)) - _surv_fn(R, "gamma", (k, th))) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                lik_c = np.clip(_surv_fn(R, "gamma", (k, th)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                return -float(np.sum(w * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c))))
            res = optimize.minimize(nll, [math.log(6.0), math.log(4.0)], method="Nelder-Mead", options={"maxiter": 2500})
            return (math.exp(res.x[0]), math.exp(res.x[1]))

        if family == "piecewise":
            n_k = int(knots) if isinstance(knots, int) else len(knots or [1, 2, 3, 4])
            f_ages = R[fl > 0.5]
            qs = np.linspace(0.0, 1.0, n_k + 2)[1:-1]
            kns = sorted(set(round(float(x), 3) for x in np.quantile(f_ages, qs)))
            def nll(p):
                rates = np.exp(np.clip(p, -9.0, 1.5))
                S_en = _surv_fn(en, "piecewise", (kns, rates)) if left_trunc else np.ones_like(en)
                lik_f = np.clip((_surv_fn(L, "piecewise", (kns, rates)) - _surv_fn(R, "piecewise", (kns, rates))) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                lik_c = np.clip(_surv_fn(R, "piecewise", (kns, rates)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                return -float(np.sum(w * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c)))) + 0.01 * float(np.sum(np.diff(p) ** 2))
            res = optimize.minimize(nll, np.linspace(-5.2, -2.0, len(kns) + 1), method="BFGS")
            return (kns, np.exp(np.clip(res.x, -9.0, 1.5)).tolist())

        raise ValueError(family)

    if common_shape and (not pooled_soil) and family in ("weibull", "lognormal", "loglogistic"):
        def nll_joint(p):
            shape_v = math.exp(p[0])
            tot = 0.0
            for s in range(3):
                ms = soil == s
                en, L, R, fl, ww = a_en[ms], a_L[ms], a_R[ms], failed[ms], w_all[ms]
                sc_v = p[1 + s] if family == "lognormal" else math.exp(p[1 + s])
                par = (sc_v, shape_v) if family == "lognormal" else (shape_v, sc_v)
                S_en = _surv_fn(en, family, par) if left_trunc else np.ones_like(en)
                if interval_cens:
                    lik_f = np.clip((_surv_fn(L, family, par) - _surv_fn(R, family, par)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                    lik_c = np.clip(_surv_fn(R, family, par) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                else:
                    t_e = np.maximum(0.5 * (L + R) if use_midpoint else R, en + 1e-4 if left_trunc else 1e-4)
                    S_t = _surv_fn(t_e, family, par)
                    h_t = (shape_v / sc_v) * ((t_e / sc_v) ** (shape_v - 1.0)) if family == "weibull" else (
                        (_surv_fn(t_e - 1e-3, family, par) - _surv_fn(t_e + 1e-3, family, par)) / (2e-3 * np.maximum(S_t, 1e-12))
                    )
                    lik_f = np.clip((h_t * S_t) / np.maximum(S_en, 1e-12), 1e-12, 1e6)
                    lik_c = np.clip(_surv_fn(R, family, par) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                tot -= float(np.sum(ww * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c))))
            return tot
        p0 = [math.log(0.40 if family == "lognormal" else 2.7), math.log(16.0), math.log(28.0), math.log(42.0)]
        res = optimize.minimize(nll_joint, p0, method="BFGS")
        sh = math.exp(res.x[0])
        return {s: ((float(res.x[1 + s]), sh) if family == "lognormal" else (sh, math.exp(res.x[1 + s]))) for s in range(3)}

    if pooled_soil:
        par = _fit_one(a_en, a_L, a_R, failed, w_all)
        return {0: par, 1: par, 2: par}
    return {s: _fit_one(a_en[soil == s], a_L[soil == s], a_R[soil == s], failed[soil == s], w_all[soil == s]) for s in range(3)}


def _s3_project_2027(d, family, soil_params, use_cmms_age=False):
    active = d["failed"] == 0
    ages = d["cmms_age_2027"] if use_cmms_age else d["age_2027"]
    out = {}
    for pi, p in enumerate(PRECINCTS):
        m = active & (d["precinct"] == pi)
        tot_k = 0.0
        for s in range(3):
            ms = m & (d["soil"] == s)
            if not np.any(ms): continue
            a_now = ages[ms]
            S_now = _surv_fn(a_now, family, soil_params[s])
            S_nxt = _surv_fn(a_now + 1.0, family, soil_params[s])
            p_fail = np.clip(1.0 - S_nxt / np.maximum(S_now, 1e-12), 0.0, 1.0)
            tot_k += float(np.sum(p_fail * d["rep_cost_k"][ms]))
        out[p] = float(tot_k / 1000.0)
    return out


def solve_step3(d):
    a_en, a_L, a_R, fl, soil, rc = d["a_entry"], d["a_L"], d["a_R"], d["failed"], d["soil"], d["rep_cost_k"]

    par_g = _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "weibull", True, True, False, True)
    golden = _s3_project_2027(d, "weibull", par_g)

    m22 = (~((fl == 1) & (d["fail_cal"] < 2022.0)))
    en22 = np.maximum(2022.0, d["inst_yr"][m22]) - d["inst_yr"][m22]
    L22 = np.maximum(en22, a_L[m22])
    R22 = np.maximum(en22 + 0.05, a_R[m22])
    fl22, soil22 = fl[m22], soil[m22]

    variants = {
        "V_S3_weib_aft_lt_ic": golden,
        "V_S3_weib_strat_lt_ic": _s3_project_2027(d, "weibull", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "weibull", True, True, False, False)),
        "V_S3_weib_aft_lt_w": _s3_project_2027(d, "weibull", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "weibull", True, True, False, True, weights=rc)),
        "V_S3_weib_strat_lt_w": _s3_project_2027(d, "weibull", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "weibull", True, True, False, False, weights=rc)),
        "V_S3_weib_aft_lt_mid": _s3_project_2027(d, "weibull", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "weibull", True, False, False, True, use_midpoint=True)),
        "V_S3_weib_strat_lt_mid": _s3_project_2027(d, "weibull", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "weibull", True, False, False, False, use_midpoint=True)),
        "V_S3_pw5_lt_w": _s3_project_2027(d, "piecewise", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=[4.0, 9.0, 14.0, 19.0, 24.0], weights=rc)),
        "V_S3_gamma_strat_lt_ic": _s3_project_2027(d, "gamma", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "gamma", True, True, False, False)),
        "V_S3_gamma_strat_w": _s3_project_2027(d, "gamma", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "gamma", True, True, False, False, weights=rc)),
        "V_S3_pw4_lt_ic": _s3_project_2027(d, "piecewise", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=[4.0, 10.0, 16.0, 22.0])),
        "V_S3_pw5_lt_ic": _s3_project_2027(d, "piecewise", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=[4.0, 9.0, 14.0, 19.0, 24.0])),
        "V_S3_pw6_lt_ic": _s3_project_2027(d, "piecewise", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=[3.5, 7.5, 12.0, 16.5, 21.0, 25.5])),
        "V_S3_pw4_lt_w": _s3_project_2027(d, "piecewise", _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=[4.0, 10.0, 16.0, 22.0], weights=rc)),
        "V_S3_gamma_2226_lt_ic": _s3_project_2027(d, "gamma", _fit_s3_soil_family(en22, L22, R22, fl22, soil22, "gamma", True, True, False, False)),
    }

    # direct: naive CMMS-entry-date pooled Weibull (ignores cadastral install dates AND soil corrosion stratification!)
    par_dir = _fit_s3_soil_family(np.zeros_like(a_en), d["a_cmms_L"], d["a_cmms_R"], fl, soil, "weibull", False, True, True, False)
    direct = _s3_project_2027(d, "weibull", par_dir, use_cmms_age=True)
    # rigorous: stratified-by-soil right-censored Weibull using true install dates + CCTV intervals, omitting left-truncation S(A_entry)
    par_rig = _fit_s3_soil_family(np.zeros_like(a_en), a_L, a_R, fl, soil, "weibull", False, True, False, False)
    rigorous = _s3_project_2027(d, "weibull", par_rig)
    par_rc_ic = par_rig
    rc_ic = rigorous
    # ofs: left-truncated + interval-censored Weibull POOLED across soil zones!
    par_ofs = _fit_s3_soil_family(a_en, a_L, a_R, fl, soil, "weibull", True, True, True, False)
    ofs = _s3_project_2027(d, "weibull", par_ofs)
    # over: applies coastal sulfate LT+IC curve uniformly across all precincts!
    over = _s3_project_2027(d, "weibull", {0: par_g[0], 1: par_g[0], 2: par_g[0]})

    # F3 native-unit historical falsification: train 2021-2024, predict 2025-2026 failures across soil x age>=15 cells
    tr_fl = ((fl == 1) & (d["fail_cal"] < 2025.0)).astype(np.int64)
    tr_L, tr_R = np.zeros_like(a_L), np.zeros_like(a_R)
    for idx_i, r in enumerate(d["records"]):
        ins24 = [t for t in r["insp_dates"] if t < 2025.0]
        if tr_fl[idx_i] == 1:
            tr_L[idx_i], tr_R[idx_i] = r["a_L"], r["a_R"]
        else:
            last_t = ins24[-1] if ins24 else r["cmms_entry"]
            tr_L[idx_i] = max(r["a_entry"], last_t - r["inst_yr"])
            tr_R[idx_i] = max(r["a_entry"] + 0.05, last_t - r["inst_yr"])
    m_tr_in = d["inst_yr"] < 2025.0
    pg_tr = _fit_s3_soil_family(a_en[m_tr_in], tr_L[m_tr_in], tr_R[m_tr_in], tr_fl[m_tr_in], soil[m_tr_in], "weibull", True, True, False, True)
    pd_tr = _fit_s3_soil_family(np.zeros(np.sum(m_tr_in)), np.maximum(0.0, tr_L[m_tr_in] - a_en[m_tr_in]),
                                np.maximum(0.05, tr_R[m_tr_in] - a_en[m_tr_in]), tr_fl[m_tr_in], soil[m_tr_in], "weibull", False, True, True, False)
    pr_tr = _fit_s3_soil_family(np.zeros(np.sum(m_tr_in)), tr_L[m_tr_in], tr_R[m_tr_in], tr_fl[m_tr_in], soil[m_tr_in], "weibull", False, True, False, False)
    po_tr = _fit_s3_soil_family(a_en[m_tr_in], tr_L[m_tr_in], tr_R[m_tr_in], tr_fl[m_tr_in], soil[m_tr_in], "weibull", True, True, True, False)
    pov_tr = {0: pg_tr[0], 1: pg_tr[0], 2: pg_tr[0]}

    te_idx = [i for i, r in enumerate(d["records"]) if m_tr_in[i] and tr_fl[i] == 0 and any(t >= 2025.0 for t in r["insp_dates"])]
    def _f3_mae(sp_map, use_cmms=False):
        errs = []
        for s in range(3):
            for age_hi in (False, True):
                sub = [i for i in te_idx if soil[i] == s and ((2025.0 - d["inst_yr"][i] >= 15.0) == age_hi)]
                if len(sub) < 15: continue
                obs_rate = 100.0 * float(np.mean([fl[i] for i in sub]))
                preds = []
                for i in sub:
                    r = d["records"][i]
                    a0 = (tr_L[i] - r["a_entry"]) if use_cmms else tr_L[i]
                    a1 = (r["a_R"] - r["a_entry"]) if use_cmms else r["a_R"]
                    S0 = float(_surv_fn(np.array([max(a0, 1e-4)]), "weibull", sp_map[s])[0])
                    S1 = float(_surv_fn(np.array([max(a1, a0 + 0.05)]), "weibull", sp_map[s])[0])
                    preds.append(np.clip(1.0 - S1 / max(S0, 1e-12), 0.0, 1.0))
                errs.append(abs(100.0 * float(np.mean(preds)) - obs_rate))
        return float(np.mean(errs))

    f3 = {
        "golden": _f3_mae(pg_tr),
        "direct": _f3_mae(pd_tr, use_cmms=True),
        "rigorous": _f3_mae(pr_tr),
        "ofs": _f3_mae(po_tr),
        "cutoff": _f3_mae(pr_tr),
        "over": _f3_mae(pov_tr),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "rc_ic": rc_ic, "ofs": ofs, "cutoff": rigorous, "over": over, "f3": f3,
        "params": {
            "weib_k": par_g[0][0], "eta_coastal": par_g[0][1], "eta_clay": par_g[1][1], "eta_inland": par_g[2][1],
            "rc_k": par_rig[0][0], "rc_eta_coastal": par_rig[0][1], "pooled_eta": par_ofs[0][1],
        },
    }


def combine_net(m1, m2, m3):
    return {p: float(m1[p] + m2[p] - m3[p]) for p in PRECINCTS}


def run_core():
    rng = np.random.default_rng(SEED)
    d1 = generate_step1(rng)
    d2 = generate_step2(rng)
    d3 = generate_step3(rng)

    r1 = solve_step1(d1)
    r2 = solve_step2(d2)
    r3 = solve_step3(d3)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_net(d1["truth"], d2["truth"], d3["truth"])
    gold_mem = combine_net(g1, g2, g3)
    dir_mem = combine_net(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_net(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    gold_slate = select_funded_slate(gold_mem)
    gold_set = slate_key(gold_slate)

    print("=== AG_TASK4 v2 CORE DIAGNOSTICS ===")
    print("S1 params:", {k: round(v, 3) for k, v in r1["params"].items()})
    print("S2 params:", r2["params"])
    print("S3 params:", {k: round(v, 3) for k, v in r3["params"].items()})
    print("\nPrecinct |  S1_g (S1_r, S1_d, S1_ov) |  S2_g (S2_r, S2_d, S2_ov) |  S3_g (S3_r, S3_rcic, S3_d, S3_ofs, S3_ov) | Net_g (Truth) | Call")
    for p in sorted(PRECINCTS, key=lambda x: -gold_mem[x]):
        tag = f"FUNDED #{gold_slate.index(p)+1}" if p in gold_slate else "DEFERRED"
        print(
            f"{p:8s} | {g1[p]:5.2f} ({r1['rigorous'][p]:5.2f},{r1['direct'][p]:5.2f},{r1['over'][p]:5.2f}) "
            f"| {g2[p]:5.2f} ({r2['rigorous'][p]:5.2f},{r2['direct'][p]:5.2f},{r2['over'][p]:5.2f}) "
            f"| {g3[p]:5.2f} ({r3['rigorous'][p]:5.2f},{r3['rc_ic'][p]:5.2f},{r3['direct'][p]:5.2f},{r3['ofs'][p]:5.2f},{r3['over'][p]:5.2f}) "
            f"| {gold_mem[p]:+6.2f} ({truth_mem[p]:+6.2f}) | {tag}"
        )

    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    v1_maps = list(r1["variants"].values())
    v2_maps = list(r2["variants"].values())
    v3_maps = list(r3["variants"].values())

    fam_list = []
    for vn in v1n: fam_list.append(combine_net(r1["variants"][vn], g2, g3))
    for vn in v2n: fam_list.append(combine_net(g1, r2["variants"][vn], g3))
    for vn in v3n: fam_list.append(combine_net(g1, g2, r3["variants"][vn]))

    cart_flips, cart_min_gap = 0, 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_net(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        sl = select_funded_slate(nm)
        if slate_key(sl) != gold_set:
            cart_flips += 1
        min_f = min(nm[p] for p in gold_slate)
        max_d = max(nm[p] for p in PRECINCTS if p not in gold_slate)
        cart_min_gap = min(cart_min_gap, min_f - max_d)

    print(f"\nCartesian ({len(v1n)}x{len(v2n)}x{len(v3n)}={len(v1n)*len(v2n)*len(v3n)}): set_flips={cart_flips}, min_top3_vs_4th_gap={cart_min_gap:.3f}M")
    for st, vm in [("S1", r1["variants"]), ("S2", r2["variants"]), ("S3", r3["variants"])]:
        sp_s = {p: round(max(v[p] for v in vm.values()) - min(v[p] for v in vm.values()), 3) for p in PRECINCTS}
        print(f"  {st} spread: {sp_s}")

    # Falsification
    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    def comp_ratio(k):
        return (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0
    print("\nFalsification:")
    for nm, fd in [("F1 (min/km)", f1), ("F2 (trips/emp)", f2), ("F3 (fail %)", f3)]:
        print(f"  {nm}: " + ", ".join(f"{k}={v:.3f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite: direct={comp_ratio('direct'):.2f}x, rigorous={comp_ratio('rigorous'):.2f}x, ofs={comp_ratio('ofs'):.2f}x, over={comp_ratio('over'):.2f}x")

    # Lattice
    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        m1 = r1["rigorous"] if bits[0] else g1
        m2 = r2["rigorous"] if bits[1] else g2
        m3 = r3["rigorous"] if bits[2] else g3
        lattice[key] = combine_net(m1, m2, m3)

    print("\nLattice slates:")
    for k, nm in lattice.items():
        sl = select_funded_slate(nm)
        print(f"  {k:10s}: {sl}  same={slate_key(sl)==gold_set}  nets=" + ", ".join(f"{p[:4]}:{nm[p]:+.1f}" for p in PRECINCTS))

    # ae23e84 guard
    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, ps):
        bands = {}
        for p in ps:
            vs = [m[p] for m in fam_maps]
            lo, hi = min(vs + [g_map[p]]), max(vs + [g_map[p]])
            pad = max(0.25 * (hi - lo), 0.30)
            bands[p] = (lo - pad, hi + pad)
        max_in = max(sum(1 for p in ps if bands[p][0] <= sc * base_map[p] <= bands[p][1]) for sc in grid_scales)
        print(f"  {label:28s}: max_in = {max_in} / {len(ps)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    for lbl, rm, gm, fm, ps in [
        ("S1_direct_scale", r1["direct"], g1, v1_maps, ["IPSW-COR", "REDC-PEN"]),
        ("S1_rigorous_lin_scale", r1["rigorous"], g1, v1_maps, ["IPSW-COR", "REDC-PEN"]),
        ("S1_ofs_flat_scale", r1["ofs"], g1, v1_maps, ["IPSW-COR", "REDC-PEN"]),
        ("S1_over_flat_scale", r1["over"], g1, v1_maps, ["IPSW-COR", "REDC-PEN"]),
        ("S2_direct_scale", r2["direct"], g2, v2_maps, ["LOGA-HUB", "WYNN-PRT"]),
        ("S2_rigorous_obs_scale", r2["rigorous"], g2, v2_maps, ["LOGA-HUB", "WYNN-PRT"]),
        ("S2_ofs_2sls_pos_scale", r2["ofs"], g2, v2_maps, ["LOGA-HUB", "WYNN-PRT"]),
        ("S2_over_2sls_scale", r2["over"], g2, v2_maps, ["LOGA-HUB", "WYNN-PRT"]),
        ("S3_direct_cmms_scale", r3["direct"], g3, v3_maps, ["CABA-INT", "SPRI-GRW"]),
        ("S3_rigorous_rc_scale", r3["rigorous"], g3, v3_maps, ["CABA-INT", "SPRI-GRW"]),
        ("S3_ofs_pooled_scale", r3["ofs"], g3, v3_maps, ["CABA-INT", "SPRI-GRW"]),
        ("S3_over_coastal_scale", r3["over"], g3, v3_maps, ["CABA-INT", "SPRI-GRW"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, ps) <= 1)
    print(f"  ae23e84 overall: {'PASS' if ae_ok else 'FAIL'}\n")

    over_m_s1 = combine_net(r1["over"], g2, g3)
    over_m_s2 = combine_net(g1, r2["over"], g3)
    over_m_s3 = combine_net(g1, g2, r3["over"])

    def avg_all(m): return float(np.mean([m[p] for p in PRECINCTS]))

    gen_s1 = {p: 0.70 * r1["direct"][p] + 0.30 * g1[p] for p in PRECINCTS}
    gen_s2 = {p: 0.70 * r2["direct"][p] + 0.30 * g2[p] for p in PRECINCTS}
    gen_s3 = {p: 0.70 * r3["direct"][p] + 0.30 * g3[p] for p in PRECINCTS}
    hedge_s1 = {p: 0.50 * r1["rigorous"][p] + 0.50 * g1[p] for p in PRECINCTS}
    hedge_s2 = {p: 0.50 * r2["rigorous"][p] + 0.50 * g2[p] for p in PRECINCTS}
    hedge_s3 = {p: 0.50 * r3["rigorous"][p] + 0.50 * g3[p] for p in PRECINCTS}

    def make_step_fig(fid, step_name, extract_fn, g_map, fam_maps, rig_map, dir_map, gen_map, hedge_map, cut_map, sid, pad_floor=0.25):
        g_val = extract_fn(g_map)
        vs = [extract_fn(m) for m in fam_maps]
        lo, hi = min(vs + [g_val]), max(vs + [g_val])
        pad = max(0.25 * (hi - lo), pad_floor)
        lat_vals = {}
        for bits in itertools.product([False, True], repeat=3):
            dropped = [s for s, fl in zip(["S1", "S2", "S3"], bits) if fl]
            key = "+".join(dropped) if dropped else "none"
            lat_vals[key] = extract_fn(rig_map) if (sid in dropped) else g_val
        return {
            "id": fid, "step": step_name, "golden": g_val,
            "band": [round(lo - pad, 3), round(hi + pad, 3)],
            "family": vs, "lattice": lat_vals,
            "routes": {
                "direct": extract_fn(dir_map), "rigorous": extract_fn(rig_map),
                "generous": extract_fn(gen_map), "hedge": extract_fn(hedge_map), "cutoff": extract_fn(cut_map),
            },
        }

    def sum_all(m): return float(sum(m[p] for p in PRECINCTS))

    figures = [
        make_step_fig("S1_IPSW_net_m", "Step1", lambda m: m["IPSW-COR"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", 0.30),
        make_step_fig("S1_PORT_tot_m", "Step1", sum_all, g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", 0.80),
        make_step_fig("S2_LOGA_net_m", "Step2", lambda m: m["LOGA-HUB"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", 0.30),
        make_step_fig("S2_PORT_tot_m", "Step2", sum_all, g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", 0.90),
        make_step_fig("S3_CABA_cost_m", "Step3", lambda m: m["CABA-INT"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", 0.35),
        make_step_fig("S3_PORT_tot_m", "Step3", sum_all, g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", 0.60),
    ]

    spec = {
        "task": "ag_task4",
        "rubric": "v6",
        "call": "lines",
        "members": {
            p: {
                "lines": [MIN_NET_FLOOR_AUD_M],
                "truth": truth_mem[p],
                "golden": gold_mem[p],
                "family": [fm[p] for fm in fam_list],
                "routes": {"direct": dir_mem[p], "rigorous": rig_mem[p]},
            }
            for p in PRECINCTS
        },
        "stumps": {
            "S1": {
                "axis": "against",
                "opens": "IPSW-COR",
                "said_out_loud": "Upgrading arterial corridors diverts through-traffic onto paired adjacent local feeders whose travel time escalates nonlinearly under a convex BPR volume-capacity curve, erasing IPSW-COR's arterial savings while sparing wide-capacity REDC-PEN.",
                "steps_left": 4,
                "precedents": ["L23", "L118", "L17"],
                "sides": {"over": over_m_s1},
                "one_fact_shortcut": {
                    "members": combine_net(r1["ofs"], g2, g3),
                    "figures": {"S1_IPSW_net_m": r1["ofs"]["IPSW-COR"], "S1_PORT_tot_m": sum_all(r1["ofs"])},
                },
            },
            "S2": {
                "axis": "who",
                "opens": "LOGA-HUB",
                "said_out_loud": "Voluntary employer mobility rebate opt-in is driven by unobserved baseline car dependence and a steeply declining marginal treatment effect across take-up, so high-rebate LOGA-HUB attracts inframarginal takers while low-rebate WYNN-PRT captures high-elasticity shifters.",
                "steps_left": 4,
                "precedents": ["L13", "L82", "L14"],
                "sides": {"over": over_m_s2},
                "one_fact_shortcut": {
                    "members": combine_net(g1, r2["ofs"], g3),
                    "figures": {"S2_LOGA_net_m": r2["ofs"]["LOGA-HUB"], "S2_PORT_tot_m": sum_all(r2["ofs"])},
                },
            },
            "S3": {
                "axis": "when",
                "opens": "CABA-INT",
                "said_out_loud": "Pre-2021 subsurface culverts only entered the unified tri-council CMMS if they survived intact to 2021 and are detected on periodic CCTV intervals across heterogeneous soil corrosion zones, so omitting left-truncation and soil stratification understates aging coastal CABA-INT renewal costs.",
                "steps_left": 4,
                "precedents": ["L21", "L39", "L03"],
                "sides": {"over": over_m_s3},
                "one_fact_shortcut": {
                    "members": combine_net(g1, g2, r3["ofs"]),
                    "figures": {"S3_CABA_cost_m": r3["ofs"]["CABA-INT"], "S3_PORT_tot_m": sum_all(r3["ofs"])},
                },
            },
        },
        "steps": {
            "Step1": {"title": "Net 2027 Corridor & Adjacent Feeder Travel-Time Relief (AUD M/yr)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Net 2027 Voluntary Commercial Mobility Rebate Value (AUD M/yr)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Expected 2027 Subsurface Culvert Renewal Cost (AUD M/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-time falsification across 2026 high-load feeder delay (F1), 2026 randomized rebate-tier ITT drops (F2), and 2025-2026 soil-by-age culvert failure rates (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {
                "direct": comp_ratio("direct"),
                "rigorous": comp_ratio("rigorous"),
                "ofs": comp_ratio("ofs"),
                "over": comp_ratio("over"),
            },
        },
        "run_routes": {
            "generous": combine_net(gen_s1, gen_s2, gen_s3),
            "calibrated": {"none": "Zero shipped files observe 2027 corridor travel times, 2027 commercial rebate uptake, or 2027 culvert failures; all validation checks are out-of-time historical slices."},
            "hedge": combine_net(hedge_s1, hedge_s2, hedge_s3),
            "hedge:40_60": {p: 0.40 * rig_mem[p] + 0.60 * gold_mem[p] for p in PRECINCTS},
            "hedge:60_40": {p: 0.60 * rig_mem[p] + 0.40 * gold_mem[p] for p in PRECINCTS},
            "cutoff": combine_net(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
            "cutoff:flat_2sls_pooled": combine_net(r1["over"], r2["over"], r3["ofs"]),
        },
    }

    rc = corelib.run(spec)
    sp_by_p = {p: max(abs(fm[p] - gold_mem[p]) for fm in fam_list) for p in PRECINCTS}
    min_margin = min(abs(gold_mem[p] - MIN_NET_FLOOR_AUD_M) for p in PRECINCTS)
    min_ratio = min(abs(gold_mem[p] - MIN_NET_FLOOR_AUD_M) / max(1e-9, sp_by_p[p]) for p in PRECINCTS)
    cart_min_margin = min(
        min(abs(combine_net(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])[p] - MIN_NET_FLOOR_AUD_M) for p in PRECINCTS)
        for n1, n2, n3 in itertools.product(v1n, v2n, v3n)
    )
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and cart_min_margin >= 1.50)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  rc={rc}, cart_flips={cart_flips}, min_margin={min_margin:.3f}M, cart_min_margin={cart_min_margin:.3f}M, min_ratio={min_ratio:.2f}x, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    run_core()
