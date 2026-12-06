#!/usr/bin/env python3
"""Core mathematical engine and v4-hardened corelib verification for ag_task9 (Pass 4).

Pass 4 physical-realism upgrades:
  - Calendar-locked M2 lunar semidiurnal tide (12.4206 h period) shared continuously across D1 river gauges and D3 SCADA.
  - Zero flat-clamped tide floors, zero linear ramps, zero frozen 26h canal floors, zero 1.04x upper pump clip.
  - True physical forward hourly canal mass balance simulated continuously across pre-storm STANDBY, ACTIVE pumping,
    and post-storm STANDBY wings in every SCADA storm run.
  - Heterogeneous perimeter segment counts (8 to 12 segments per compartment, 69 total) preserving exact breached shares.
"""
import datetime as dt
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import erf, erfc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 9109
TIER_LINES = [25.0, 55.0]
M2_PERIOD_H = 12.4206
BASE_START = dt.datetime(2022, 1, 5, 0, 0)

COMPARTMENTS = [
    "ALBL-NOORD",
    "KRIM-OOST",
    "PUTT-MIDD",
    "BIES-RIV",
    "SCHI-DOCK",
    "VOOR-WEST",
    "HOEK-ZUID",
]

# Physical compartment parameters on unified Rhine-Meuse NAP vertical datum (heterogeneous 8-12 segments/comp!)
COMP_PARAMS = {
    "ALBL-NOORD": dict(
        crest_nap_cm=417.0, design_datum_nap_cm=330.0,  # M_static = 87.0 cm
        norm_riv_nap_cm=10.0, surge_peak_nap_cm=336.0, design_surge_excess_cm=326.0,
        beta_sh=0.035, beta_dp=0.188,
        # 11 segments: 5 long rural primary reaches (84.8% length) + 6 shorter urban/quay sheet-piled reaches (15.2%)
        seg_lengths_km=[2.86, 2.64, 2.52, 2.41, 2.27, 0.34, 0.42, 0.37, 0.44, 0.31, 0.40],
        seg_breached=[1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
        n_bh_sh=4, n_bh_dp=2, n_ev_bh=92, n_ev_cl=47, n_scada_storms=21, lag_hr=2,
        area_ha=255.0, norm_canal_nap_cm=-36.0, sluice_lock_nap_cm=-41.0,
        q_sluice_m3s=11.5, q_pump_rated_m3s=15.0, h_nom_cm=175.0, gamma_hq=0.00235,
        peak_inflow_m3s=20.0,
        projects=[
            ("DIKE_EARTHWORKS", "NATURA2000_REVIEW", 20.0, 224),
            ("DIKE_EARTHWORKS", "NATURA2000_REVIEW", 16.0, 198),
        ],
    ),
    "KRIM-OOST": dict(
        crest_nap_cm=402.0, design_datum_nap_cm=324.0,  # M_static = 78.0 cm
        norm_riv_nap_cm=6.0, surge_peak_nap_cm=364.0, design_surge_excess_cm=358.0,
        beta_sh=0.036, beta_dp=0.182,
        # 12 segments: 3 breached (22.0% length) + 9 sealed
        seg_lengths_km=[1.04, 0.88, 0.78, 1.18, 1.06, 1.24, 0.98, 1.12, 1.09, 1.02, 0.94, 0.94],
        seg_breached=[1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        n_bh_sh=3, n_bh_dp=3, n_ev_bh=87, n_ev_cl=43, n_scada_storms=22, lag_hr=2,
        area_ha=240.0, norm_canal_nap_cm=-42.0, sluice_lock_nap_cm=-47.0,
        q_sluice_m3s=16.5, q_pump_rated_m3s=17.5, h_nom_cm=160.0, gamma_hq=0.00315,
        peak_inflow_m3s=25.0,
        projects=[
            ("DIKE_EARTHWORKS", "NATURA2000_REVIEW", 19.0, 218),
            ("DIKE_EARTHWORKS", "NATURA2000_REVIEW", 15.0, 192),
        ],
    ),
    "PUTT-MIDD": dict(
        crest_nap_cm=402.0, design_datum_nap_cm=334.0,  # M_static = 68.0 cm
        norm_riv_nap_cm=-2.0, surge_peak_nap_cm=318.0, design_surge_excess_cm=320.0,
        beta_sh=0.035, beta_dp=0.186,
        # 9 segments: 4 breached (62.0% length) + 5 sealed
        seg_lengths_km=[2.58, 2.26, 2.09, 1.92, 1.16, 1.04, 1.12, 1.02, 1.09],
        seg_breached=[1, 1, 1, 1, 0, 0, 0, 0, 0],
        n_bh_sh=4, n_bh_dp=2, n_ev_bh=95, n_ev_cl=49, n_scada_storms=19, lag_hr=1,
        area_ha=260.0, norm_canal_nap_cm=-40.0, sluice_lock_nap_cm=-45.0,
        q_sluice_m3s=12.0, q_pump_rated_m3s=15.5, h_nom_cm=180.0, gamma_hq=0.00215,
        peak_inflow_m3s=19.8,
        projects=[
            ("DIKE_EARTHWORKS", "NATURA2000_REVIEW", 30.0, 252),
            ("DIKE_EARTHWORKS", "NATURA2000_REVIEW", 26.0, 228),
        ],
    ),
    "BIES-RIV": dict(
        crest_nap_cm=416.0, design_datum_nap_cm=324.0,  # M_static = 92.0 cm
        norm_riv_nap_cm=14.0, surge_peak_nap_cm=338.0, design_surge_excess_cm=324.0,
        beta_sh=0.035, beta_dp=0.184,
        # 10 segments: 4 breached (55.0% length) + 6 sealed
        seg_lengths_km=[2.24, 1.96, 1.84, 1.66, 1.18, 0.94, 1.12, 0.99, 1.08, 0.99],
        seg_breached=[1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
        n_bh_sh=4, n_bh_dp=2, n_ev_bh=84, n_ev_cl=42, n_scada_storms=20, lag_hr=2,
        area_ha=240.0, norm_canal_nap_cm=-32.0, sluice_lock_nap_cm=-37.0,
        q_sluice_m3s=13.0, q_pump_rated_m3s=15.0, h_nom_cm=175.0, gamma_hq=0.00225,
        peak_inflow_m3s=19.6,
        projects=[
            ("DIKE_EARTHWORKS", "STANDARD_PERMIT", 12.0, 146),
            ("DIKE_EARTHWORKS", "NATURA2000_REVIEW", 20.0, 205),
        ],
    ),
    "SCHI-DOCK": dict(
        crest_nap_cm=411.0, design_datum_nap_cm=326.0,  # M_static = 85.0 cm
        norm_riv_nap_cm=2.0, surge_peak_nap_cm=350.0, design_surge_excess_cm=348.0,
        beta_sh=0.035, beta_dp=0.180,
        # 8 segments: 2 breached (15.0% length) + 6 sealed
        seg_lengths_km=[0.81, 0.66, 1.48, 1.29, 1.44, 1.32, 1.42, 1.38],
        seg_breached=[1, 1, 0, 0, 0, 0, 0, 0],
        n_bh_sh=3, n_bh_dp=3, n_ev_bh=89, n_ev_cl=46, n_scada_storms=23, lag_hr=1,
        area_ha=205.0, norm_canal_nap_cm=-44.0, sluice_lock_nap_cm=-49.0,
        q_sluice_m3s=15.5, q_pump_rated_m3s=16.5, h_nom_cm=165.0, gamma_hq=0.00295,
        peak_inflow_m3s=22.8,
        projects=[
            ("DIKE_EARTHWORKS", "STANDARD_PERMIT", 10.0, 138),
            ("PUMP_BOOSTER", "NATURA2000_REVIEW", 12.0, 134),
        ],
    ),
    "VOOR-WEST": dict(
        crest_nap_cm=398.0, design_datum_nap_cm=324.0,  # M_static = 74.0 cm
        norm_riv_nap_cm=-6.0, surge_peak_nap_cm=304.0, design_surge_excess_cm=310.0,
        beta_sh=0.035, beta_dp=0.182,
        # 10 segments: 3 breached (20.0% length) + 7 sealed
        seg_lengths_km=[1.02, 0.89, 0.79, 1.72, 1.38, 1.64, 1.41, 1.59, 1.47, 1.59],
        seg_breached=[1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
        n_bh_sh=3, n_bh_dp=3, n_ev_bh=91, n_ev_cl=44, n_scada_storms=18, lag_hr=0,
        area_ha=270.0, norm_canal_nap_cm=-42.0, sluice_lock_nap_cm=-47.0,
        q_sluice_m3s=12.5, q_pump_rated_m3s=16.5, h_nom_cm=185.0, gamma_hq=0.00195,
        peak_inflow_m3s=20.2,
        projects=[
            ("PUMP_BOOSTER", "STANDARD_PERMIT", 20.0, 142),
            ("PUMP_BOOSTER", "STANDARD_PERMIT", 14.0, 118),
        ],
    ),
    "HOEK-ZUID": dict(
        crest_nap_cm=416.0, design_datum_nap_cm=320.0,  # M_static = 96.0 cm
        norm_riv_nap_cm=-8.0, surge_peak_nap_cm=296.0, design_surge_excess_cm=304.0,
        beta_sh=0.034, beta_dp=0.186,
        # 9 segments: 1 breached (5.7% length) + 8 sealed
        seg_lengths_km=[0.85, 1.94, 1.68, 1.86, 1.62, 1.89, 1.71, 1.82, 1.63],
        seg_breached=[1, 0, 0, 0, 0, 0, 0, 0, 0],
        n_bh_sh=2, n_bh_dp=4, n_ev_bh=86, n_ev_cl=41, n_scada_storms=20, lag_hr=0,
        area_ha=285.0, norm_canal_nap_cm=-44.0, sluice_lock_nap_cm=-49.0,
        q_sluice_m3s=13.5, q_pump_rated_m3s=17.5, h_nom_cm=190.0, gamma_hq=0.00175,
        peak_inflow_m3s=20.0,
        projects=[
            ("PUMP_BOOSTER", "STANDARD_PERMIT", 9.0, 126),
            ("DIKE_EARTHWORKS", "STANDARD_PERMIT", 8.0, 132),
        ],
    ),
}

# Smooth, zero-spike 2023-2026 contract ledger (~120 contracts/year across all 4 strata)
TRUE_S3_STRATA = {
    ("PUMP_BOOSTER", "STANDARD_PERMIT"): dict(scale=36.0, shape=1.75, n=102, beta_b=1.15),
    ("DIKE_EARTHWORKS", "STANDARD_PERMIT"): dict(scale=88.0, shape=1.68, n=108, beta_b=1.20),
    ("PUMP_BOOSTER", "NATURA2000_REVIEW"): dict(scale=138.0, shape=1.65, n=104, beta_b=1.25),
    ("DIKE_EARTHWORKS", "NATURA2000_REVIEW"): dict(scale=640.0, shape=1.52, n=168, beta_b=1.70),
}

# Shared regional storm start timestamps (25 autumn/winter events across 2022-2026, strictly disjoint from gales!)
STORM_POOL_DATES = [
    dt.datetime(2022, 1, 22, 4, 0), dt.datetime(2022, 2, 17, 10, 0), dt.datetime(2022, 3, 12, 6, 0),
    dt.datetime(2022, 10, 26, 12, 0), dt.datetime(2022, 11, 19, 8, 0), dt.datetime(2022, 12, 15, 2, 0),
    dt.datetime(2023, 1, 16, 14, 0), dt.datetime(2023, 2, 21, 5, 0), dt.datetime(2023, 3, 22, 11, 0),
    dt.datetime(2023, 10, 19, 9, 0), dt.datetime(2023, 11, 12, 15, 0), dt.datetime(2023, 12, 21, 3, 0),
    dt.datetime(2024, 1, 24, 11, 0), dt.datetime(2024, 2, 18, 7, 0), dt.datetime(2024, 3, 9, 13, 0),
    dt.datetime(2024, 10, 29, 6, 0), dt.datetime(2024, 11, 15, 4, 0), dt.datetime(2024, 12, 11, 10, 0),
    dt.datetime(2025, 3, 5, 6, 0), dt.datetime(2025, 10, 24, 15, 0), dt.datetime(2025, 12, 9, 12, 0),
    dt.datetime(2026, 1, 28, 8, 0), dt.datetime(2026, 2, 6, 4, 0), dt.datetime(2026, 3, 28, 9, 0),
    dt.datetime(2026, 10, 14, 5, 0),
]

GALE_STARTS = [
    ("GALE-2025-01", dt.datetime(2025, 1, 18, 3, 0)),
    ("GALE-2025-02", dt.datetime(2025, 2, 14, 7, 0)),
    ("GALE-2025-03", dt.datetime(2025, 11, 21, 14, 0)),
    ("GALE-2026-01", dt.datetime(2026, 1, 11, 5, 0)),
    ("GALE-2026-02", dt.datetime(2026, 2, 19, 11, 0)),
    ("GALE-2026-03", dt.datetime(2026, 3, 14, 16, 0)),
]

CL_FRESH_MGL = 115.0
CL_DEEP_FACTOR = 21.5


def astro_tide(ts: dt.datetime, lag_hr: float, amp: float = 68.0) -> float:
    """Global calendar-locked M2 lunar semidiurnal tide (12.4206 h) synchronized across ALL D1 and D3 records."""
    t_hr = (ts - BASE_START).total_seconds() / 3600.0
    return float(amp * np.sin(2.0 * np.pi * (t_hr - lag_hr) / M2_PERIOD_H))


def _norm_cdf(x):
    return 0.5 * (1.0 + erf(x / np.sqrt(2.0)))


def _norm_sf(x):
    return 0.5 * erfc(x / np.sqrt(2.0))


def _pava_decreasing(y_means, weights):
    blocks = [[float(y_means[i]), float(weights[i]), i, i] for i in range(len(y_means))]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] < blocks[i + 1][0]:
            w_tot = blocks[i][1] + blocks[i + 1][1]
            y_avg = (blocks[i][0] * blocks[i][1] + blocks[i + 1][0] * blocks[i + 1][1]) / max(1e-12, w_tot)
            blocks[i] = [y_avg, w_tot, blocks[i][2], blocks[i + 1][3]]
            blocks.pop(i + 1)
            if i > 0:
                i -= 1
        else:
            i += 1
    out = np.zeros(len(y_means), dtype=float)
    for val, _, lo, hi in blocks:
        out[lo : hi + 1] = val
    return out


def design_hydrograph_72h(cp):
    """Deterministic 72-hour 1-in-100-year statutory design storm hydrograph on unified NAP datum."""
    hrs = np.arange(1, 73, dtype=float)
    # Realistic M2 semidiurnal tide (12.4206h) with slight non-symmetric phase + faster rising / slower receding surge & runoff
    astro = 72.0 * np.cos(2.0 * np.pi * (hrs - 36.0) / M2_PERIOD_H)
    base_tide = cp["norm_riv_nap_cm"]
    s_sig = np.where(hrs <= 36.0, 12.2, 15.0)
    surge_setup = (cp["surge_peak_nap_cm"] - (base_tide + 72.0)) * np.exp(-0.5 * ((hrs - 36.0) / s_sig) ** 2)
    ext_tide = np.round(base_tide + astro + surge_setup, 1)

    base_inflow = 0.28 * cp["peak_inflow_m3s"]
    q_sig = np.where(hrs <= 34.0, 11.4, 15.2)
    storm_inflow = (cp["peak_inflow_m3s"] - base_inflow) * np.exp(-0.5 * ((hrs - 34.0) / q_sig) ** 2)
    inflow = np.round(base_inflow + storm_inflow, 2)
    return hrs, ext_tide, inflow


def replay_polder_storage(ext_tide, inflow, cp, q_pump_fn, step_sub=1, sluice_mode="exact"):
    """Replay unsteady polder open-water mass balance; returns peak storage rise (cm)."""
    n_hrs = len(ext_tide)
    vol_m3 = 0.0
    max_rise_cm = 0.0
    area_m2_per_cm = 100.0 * cp["area_ha"]
    dt_s = 3600.0 / step_sub

    for h in range(n_hrs):
        t0 = ext_tide[h]
        t1 = ext_tide[h + 1] if h + 1 < n_hrs else ext_tide[h]
        q0 = inflow[h]
        q1 = inflow[h + 1] if h + 1 < n_hrs else inflow[h]
        for s in range(step_sub):
            frac = (s + 0.5) / step_sub if step_sub > 1 else 0.0
            zt = t0 + frac * (t1 - t0)
            qin = q0 + frac * (q1 - q0)
            z_inner = cp["norm_canal_nap_cm"] + vol_m3 / area_m2_per_cm

            if sluice_mode == "exact":
                q_sl = cp["q_sluice_m3s"] if zt < cp["sluice_lock_nap_cm"] else 0.0
            elif sluice_mode == "dynamic_inner":
                q_sl = cp["q_sluice_m3s"] if zt < (z_inner - 5.0) else 0.0
            else:
                q_sl = cp["q_sluice_m3s"]

            head_cm = max(0.0, zt - z_inner)
            q_pmp = float(q_pump_fn(head_cm))
            net_q = qin - q_sl - q_pmp
            vol_m3 = max(0.0, vol_m3 + dt_s * net_q)
            rise_cm = vol_m3 / area_m2_per_cm
            if rise_cm > max_rise_cm:
                max_rise_cm = rise_cm
    return float(max_rise_cm)


def _true_pump_fn(cp):
    return lambda h, _cp=cp: _cp["q_pump_rated_m3s"] * float(
        np.clip(
            1.0 - _cp["gamma_hq"] * max(0.0, h - _cp["h_nom_cm"])
            - 1.2e-6 * (max(0.0, h - _cp["h_nom_cm"]) ** 2),
            0.05, 1.0,
        )
    )


def true_components():
    c1_t, c2_t, c3_t = {}, {}, {}
    for c in COMPARTMENTS:
        cp = COMP_PARAMS[c]
        w_dp = float(np.dot(cp["seg_lengths_km"], cp["seg_breached"]) / np.sum(cp["seg_lengths_km"]))
        c1_t[c] = float((w_dp * cp["beta_dp"] + (1.0 - w_dp) * cp["beta_sh"]) * cp["design_surge_excess_cm"])

        _, ext_tide, inflow = design_hydrograph_72h(cp)
        c2_t[c] = replay_polder_storage(ext_tide, inflow, cp, _true_pump_fn(cp), step_sub=1, sluice_mode="exact")

        tot_c3 = 0.0
        for wc, pr, g_cm, sl_d in cp["projects"]:
            sp = TRUE_S3_STRATA[(wc, pr)]
            p_true = float(1.0 - np.exp(-((sl_d / sp["scale"]) ** sp["shape"])))
            tot_c3 += g_cm * p_true
        c3_t[c] = float(tot_c3)
    return c1_t, c2_t, c3_t


def simulate_world(seed=SEED):
    """Simulate all six interlinked Rijn-Maas Waterschap datasets with calendar-locked M2 tide & physical canal mass balance."""
    rng = np.random.default_rng(seed)

    s1_boreholes = {}
    s1_chloride = {}
    for c in COMPARTMENTS:
        cp = COMP_PARAMS[c]
        n_ev = cp["n_ev_bh"]
        de_events = rng.uniform(75.0, 325.0, size=n_ev)
        bh_rows = []
        for _ in range(cp["n_bh_sh"]):
            mult = 1.0 + rng.normal(0.0, 0.025)
            head_rise = np.clip(cp["beta_sh"] * mult * de_events + rng.normal(0.0, 1.45, size=n_ev), 0.2, None)
            bh_rows.append(dict(layer="SHALLOW", de=de_events, dh=head_rise))
        for _ in range(cp["n_bh_dp"]):
            mult = 1.0 + rng.normal(0.0, 0.025)
            head_rise = np.clip(cp["beta_dp"] * mult * de_events + rng.normal(0.0, 3.10, size=n_ev), 0.5, None)
            bh_rows.append(dict(layer="DEEP", de=de_events, dh=head_rise))
        s1_boreholes[c] = bh_rows

        w_deep = float(np.dot(cp["seg_lengths_km"], cp["seg_breached"]) / np.sum(cp["seg_lengths_km"]))
        n_cl = cp["n_ev_cl"]
        cl_de = rng.uniform(195.0, 315.0, size=n_cl)
        deep_head_ev = w_deep * cp["beta_dp"] * cl_de
        sh_head_ev = (1.0 - w_deep) * cp["beta_sh"] * cl_de
        cl_spike = np.clip(CL_DEEP_FACTOR * deep_head_ev + 1.2 * sh_head_ev + rng.normal(0.0, 26.0, size=n_cl), 4.0, None)
        s1_chloride[c] = dict(de=cl_de, cl_spike=cl_spike, w_deep=w_deep)

    # S2: Continuous 42-48 hour calendar-locked North Sea storm blocks with TRUE physical forward canal mass balance!
    # Every historical storm stays strictly >=32 cm below primary dike crest while covering full H-Q head range!
    s2_scada = {}
    s2_hist_storms = {}
    for c in COMPARTMENTS:
        cp = COMP_PARAMS[c]
        q_fn = _true_pump_fn(cp)
        n_st = cp["n_scada_storms"]
        picked_idx = sorted(rng.choice(len(STORM_POOL_DATES), size=n_st, replace=False).tolist())
        max_setup = min(302.0, cp["crest_nap_cm"] - cp["norm_riv_nap_cm"] - 102.0)
        surge_setups = np.linspace(115.0, max_setup, n_st) + rng.normal(0.0, 5.0, size=n_st)
        rng.shuffle(surge_setups)

        runs = []
        all_heads, all_q = [], []
        a_cm = 100.0 * cp["area_ha"]
        for s_idx, pk_setup in zip(picked_idx, surge_setups):
            dt0 = STORM_POOL_DATES[s_idx] + dt.timedelta(hours=cp["lag_hr"])
            tot_dur = int(rng.integers(42, 49))
            pk_hr = float(rng.uniform(0.45 * tot_dur, 0.56 * tot_dur))
            width_t = float(rng.uniform(7.5, 9.8))
            pk_q = float(cp["q_pump_rated_m3s"] * rng.uniform(0.95, 1.32))
            pk_q_hr = pk_hr + float(rng.uniform(-2.0, 1.8))
            width_q = float(rng.uniform(7.0, 9.5))

            ts_list, ext_arr, zin_arr, qin_arr, qsl_arr, qpmp_arr, stat_arr = [], [], [], [], [], [], []
            vol = float(rng.uniform(0.0, 1.8) * a_cm)
            pump_on = False
            for h_i in range(tot_dur):
                ts = dt0 + dt.timedelta(hours=h_i)
                env = float(np.exp(-0.5 * ((h_i - pk_hr) / width_t) ** 2))
                zt_raw = cp["norm_riv_nap_cm"] + astro_tide(ts, cp["lag_hr"], amp=68.0) + pk_setup * env + float(rng.normal(0.0, 1.1))
                zt = round(min(cp["crest_nap_cm"] - 32.0, zt_raw), 1)
                if abs(zt) < 0.05:
                    zt = 0.0
                q_env = float(np.exp(-0.5 * ((h_i - pk_q_hr) / width_q) ** 2))
                qin = round(float(2.4 + (pk_q - 2.4) * q_env + rng.uniform(-0.3, 0.3)), 2)

                z_in = cp["norm_canal_nap_cm"] + vol / a_cm
                sluice_open = zt < cp["sluice_lock_nap_cm"]

                if (not sluice_open) and (vol / a_cm >= 2.0):
                    pump_on = True
                elif sluice_open or (vol / a_cm <= 0.35 and qin < 0.75 * q_fn(max(0.0, zt - z_in))):
                    pump_on = False

                if sluice_open:
                    q_sl_phys = min(cp["q_sluice_m3s"], max(0.0, qin + vol / 3600.0))
                    q_sl_obs = round(max(0.0, q_sl_phys + (float(rng.normal(0.0, 0.16)) if q_sl_phys > 1.5 else 0.0)), 2)
                    q_pmp_phys = 0.0
                    q_pmp_obs = 0.0
                    pstat = "STANDBY"
                elif pump_on:
                    q_sl_phys = 0.0
                    q_sl_obs = 0.0
                    head = max(0.0, zt - z_in)
                    q_pmp_phys = q_fn(head)
                    q_pmp_obs = round(max(0.2, q_pmp_phys + float(rng.normal(0.0, 0.48))), 2)
                    pstat = "ACTIVE"
                    all_heads.append(round(head, 2))
                    all_q.append(q_pmp_obs)
                else:
                    q_sl_phys = 0.0
                    q_sl_obs = 0.0
                    q_pmp_phys = 0.0
                    q_pmp_obs = 0.0
                    pstat = "STANDBY"

                ts_list.append(ts)
                ext_arr.append(zt)
                zin_arr.append(round(z_in, 2))
                qin_arr.append(qin)
                qsl_arr.append(q_sl_obs)
                qpmp_arr.append(q_pmp_obs)
                stat_arr.append(pstat)

                vol = max(0.0, vol + 3600.0 * (qin - q_sl_phys - q_pmp_phys))

            runs.append(dict(
                ts=ts_list, ext_tide=np.array(ext_arr), z_in=np.array(zin_arr),
                inflow=np.array(qin_arr), q_sl=np.array(qsl_arr), q_pmp=np.array(qpmp_arr), status=stat_arr,
            ))

        s2_scada[c] = dict(head_cm=np.array(all_heads, dtype=float), q_obs=np.array(all_q, dtype=float), runs=runs)

        # 6 held-out 2025-2026 winter gales strictly locked to the global M2 lunar tide!
        hist_eps = []
        for (ep_id, ep_dt0_sea) in GALE_STARTS:
            ep_dt0 = ep_dt0_sea + dt.timedelta(hours=cp["lag_hr"])
            hrs_ep = np.arange(24, dtype=float)
            scale_surge = rng.uniform(0.84, 0.96)
            scale_inflow = rng.uniform(0.86, 0.98)
            pk_t_hr = rng.uniform(9.5, 14.5)
            pk_q_hr = pk_t_hr + rng.uniform(-2.0, 1.5)
            base_t = cp["norm_riv_nap_cm"]
            peak_setup = scale_surge * (cp["surge_peak_nap_cm"] - (base_t + 72.0))
            ext_ep = np.array([
                round(base_t + astro_tide(ep_dt0 + dt.timedelta(hours=int(h)), cp["lag_hr"], amp=68.0)
                      + peak_setup * float(np.exp(-0.5 * ((h - pk_t_hr) / 5.5) ** 2)), 1)
                for h in range(24)
            ])
            q_in_ep = np.round(
                0.30 * cp["peak_inflow_m3s"]
                + (scale_inflow * cp["peak_inflow_m3s"] - 0.30 * cp["peak_inflow_m3s"])
                * np.exp(-0.5 * ((hrs_ep - pk_q_hr) / 5.5) ** 2),
                2,
            )
            obs_rise = replay_polder_storage(ext_ep, q_in_ep, cp, q_fn, step_sub=2) + rng.normal(0.0, 0.72)
            hist_eps.append(dict(ep_id=ep_id, dt0=ep_dt0, ext_tide=ext_ep, inflow=q_in_ep, obs_rise_cm=max(0.5, float(obs_rise))))
        s2_hist_storms[c] = hist_eps

    # S3: Smooth zero-spike 2023-2026 civil-works closeout ledger (avail_fu in [14, 1395] days)
    rng_s3 = np.random.default_rng(seed + 2)
    s3_contracts = []
    for (wcls, preg), sp in TRUE_S3_STRATA.items():
        n = sp["n"]
        fu = 14.0 + rng_s3.beta(1.0, sp["beta_b"], size=n) * (1395.0 - 14.0)
        t_true = np.maximum(3.0, np.round(sp["scale"] * ((-np.log(np.clip(rng_s3.random(n), 1e-9, 1.0))) ** (1.0 / sp["shape"]))))
        for i in range(n):
            ev = 1 if t_true[i] <= fu[i] else 0
            obs_t = float(t_true[i] if ev == 1 else np.round(fu[i]))
            s3_contracts.append(dict(
                work_class=wcls, permit_regime=preg, is_mature=1 if fu[i] >= 730.0 else 0,
                avail_fu=float(np.round(fu[i])), obs_t=max(1.0, obs_t), event=ev,
            ))

    return dict(
        s1_boreholes=s1_boreholes,
        s1_chloride=s1_chloride,
        s2_scada=s2_scada,
        s2_hist_storms=s2_hist_storms,
        s3_contracts=s3_contracts,
    )


def _fit_slope(de, dh, method="ols_origin"):
    de = np.asarray(de, dtype=float)
    dh = np.asarray(dh, dtype=float)
    if method == "ols_origin":
        return float(np.dot(de, dh) / np.dot(de, de)), 0.0
    elif method == "ols_intercept":
        X = np.column_stack([np.ones_like(de), de])
        b = np.linalg.lstsq(X, dh, rcond=None)[0]
        return float(b[1]), float(b[0])
    elif method == "wls_inv_de":
        w = 1.0 / np.maximum(10.0, de)
        return float(np.sum(w * de * dh) / np.sum(w * de * de)), 0.0
    elif method == "median_ratio":
        return float(np.median(dh / de)), 0.0
    elif method == "huber":
        def loss(p):
            r = dh - (p[0] + p[1] * de)
            delta = 2.5
            abs_r = np.abs(r)
            return float(np.sum(np.where(abs_r <= delta, 0.5 * r * r, delta * (abs_r - 0.5 * delta))))
        res = minimize(loss, [0.0, float(np.dot(de, dh) / np.dot(de, de))], method="BFGS")
        return float(res.x[1]), float(res.x[0])
    elif method == "high_surge_only":
        m = de >= 180.0
        return float(np.dot(de[m], dh[m]) / np.dot(de[m], de[m])), 0.0
    raise ValueError(method)


def estimate_s1(world, mode="golden"):
    all_sh_de, all_sh_dh, all_dp_de, all_dp_dh = [], [], [], []
    for c in COMPARTMENTS:
        for bh in world["s1_boreholes"][c]:
            if bh["layer"] == "SHALLOW":
                all_sh_de.append(bh["de"])
                all_sh_dh.append(bh["dh"])
            else:
                all_dp_de.append(bh["de"])
                all_dp_dh.append(bh["dh"])
    net_sh_slope, _ = _fit_slope(np.concatenate(all_sh_de), np.concatenate(all_sh_dh), "ols_origin")
    net_dp_slope, _ = _fit_slope(np.concatenate(all_dp_de), np.concatenate(all_dp_dh), "ols_origin")

    seep_cm, eff_deep_beta, eff_sh_beta = {}, {}, {}
    for c in COMPARTMENTS:
        cp = COMP_PARAMS[c]
        de_design = cp["design_surge_excess_cm"]
        w_deep_km = float(np.dot(cp["seg_lengths_km"], cp["seg_breached"]) / np.sum(cp["seg_lengths_km"]))
        w_deep_cnt = float(np.mean(cp["seg_breached"]))

        sh_de = np.concatenate([bh["de"] for bh in world["s1_boreholes"][c] if bh["layer"] == "SHALLOW"])
        sh_dh = np.concatenate([bh["dh"] for bh in world["s1_boreholes"][c] if bh["layer"] == "SHALLOW"])
        dp_de = np.concatenate([bh["de"] for bh in world["s1_boreholes"][c] if bh["layer"] == "DEEP"])
        dp_dh = np.concatenate([bh["dh"] for bh in world["s1_boreholes"][c] if bh["layer"] == "DEEP"])
        all_de = np.concatenate([sh_de, dp_de])
        all_dh = np.concatenate([sh_dh, dp_dh])

        if mode in ("golden", "ols_origin", "ols_intercept", "wls_inv_de", "median_ratio", "huber", "high_surge_only"):
            m_key = "ols_origin" if mode == "golden" else mode
            b_sh, a_sh = _fit_slope(sh_de, sh_dh, m_key)
            b_dp, a_dp = _fit_slope(dp_de, dp_dh, m_key)
            seep_cm[c] = float(w_deep_km * (a_dp + b_dp * de_design) + (1.0 - w_deep_km) * (a_sh + b_sh * de_design))
            eff_deep_beta[c] = w_deep_km * b_dp
            eff_sh_beta[c] = (1.0 - w_deep_km) * b_sh
        elif mode == "pooled_by_layer":
            seep_cm[c] = float((w_deep_km * net_dp_slope + (1.0 - w_deep_km) * net_sh_slope) * de_design)
            eff_deep_beta[c] = w_deep_km * net_dp_slope
            eff_sh_beta[c] = (1.0 - w_deep_km) * net_sh_slope
        elif mode == "direct":
            seep_cm[c], eff_deep_beta[c], eff_sh_beta[c] = 0.0, 0.0, 0.0
        elif mode == "pooled_bh":
            b_all, _ = _fit_slope(all_de, all_dh, "ols_origin")
            seep_cm[c] = float(b_all * de_design)
            bh_dp_share = cp["n_bh_dp"] / float(cp["n_bh_sh"] + cp["n_bh_dp"])
            eff_deep_beta[c] = bh_dp_share * (b_all / max(0.05, bh_dp_share + 0.2 * (1.0 - bh_dp_share)))
            eff_sh_beta[c] = max(0.0, b_all - eff_deep_beta[c])
        elif mode == "ofs_count_share":
            b_sh, _ = _fit_slope(sh_de, sh_dh, "ols_origin")
            b_dp, _ = _fit_slope(dp_de, dp_dh, "ols_origin")
            seep_cm[c] = float((w_deep_cnt * b_dp + (1.0 - w_deep_cnt) * b_sh) * de_design)
            eff_deep_beta[c] = w_deep_cnt * b_dp
            eff_sh_beta[c] = (1.0 - w_deep_cnt) * b_sh
        elif mode == "over_s1":
            b_dp, _ = _fit_slope(dp_de, dp_dh, "ols_origin")
            seep_cm[c] = float(1.12 * b_dp * de_design)
            eff_deep_beta[c] = 1.12 * b_dp
            eff_sh_beta[c] = 0.0
        else:
            raise ValueError(mode)

    sq_errs = []
    for c in COMPARTMENTS:
        cl = world["s1_chloride"][c]
        pred_cl = CL_DEEP_FACTOR * (eff_deep_beta[c] * cl["de"]) + 1.2 * (eff_sh_beta[c] * cl["de"])
        sq_errs.append((float(np.mean(pred_cl)) - float(np.mean(cl["cl_spike"]))) ** 2)
    return seep_cm, float(np.sqrt(np.mean(sq_errs)))


def _fit_pump_curve(heads, q_obs, cp, method="hinge_quad"):
    h_nom = cp["h_nom_cm"]
    q_rated = cp["q_pump_rated_m3s"]
    ex = np.maximum(0.0, heads - h_nom)

    if method in ("golden", "hinge_quad"):
        X = np.column_stack([np.ones_like(ex), ex, ex ** 2])
        b = np.linalg.lstsq(X, q_obs, rcond=None)[0]
        return lambda h, _b=b, _hn=h_nom, _qr=q_rated: float(
            np.clip(_b[0] + _b[1] * max(0.0, h - _hn) + _b[2] * (max(0.0, h - _hn) ** 2), 0.0, _qr)
        )
    elif method == "hinge_linear":
        X = np.column_stack([np.ones_like(ex), ex])
        b = np.linalg.lstsq(X, q_obs, rcond=None)[0]
        return lambda h, _b=b, _hn=h_nom, _qr=q_rated: float(
            np.clip(_b[0] + _b[1] * max(0.0, h - _hn), 0.0, _qr)
        )
    elif method == "poly2_full":
        X = np.column_stack([np.ones_like(heads), heads, heads ** 2])
        b = np.linalg.lstsq(X, q_obs, rcond=None)[0]
        return lambda h, _b=b, _qr=q_rated: float(np.clip(_b[0] + _b[1] * h + _b[2] * (h ** 2), 0.0, _qr))
    elif method == "huber_quad":
        def loss(p):
            r = q_obs - (p[0] + p[1] * ex + p[2] * (ex ** 2))
            d = 0.8
            ar = np.abs(r)
            return float(np.sum(np.where(ar <= d, 0.5 * r * r, d * (ar - 0.5 * d))))
        X = np.column_stack([np.ones_like(ex), ex, ex ** 2])
        b0 = np.linalg.lstsq(X, q_obs, rcond=None)[0]
        b = minimize(loss, b0, method="BFGS").x
        return lambda h, _b=b, _hn=h_nom, _qr=q_rated: float(
            np.clip(_b[0] + _b[1] * max(0.0, h - _hn) + _b[2] * (max(0.0, h - _hn) ** 2), 0.0, _qr)
        )
    elif method == "binned_empirical":
        edges = np.linspace(110.0, 440.0, 14)
        centers = 0.5 * (edges[:-1] + edges[1:])
        means = []
        for i in range(len(centers)):
            m = (heads >= edges[i]) & (heads < edges[i + 1] + (1e-6 if i == len(centers) - 1 else 0.0))
            means.append(float(np.mean(q_obs[m])) if np.any(m) else q_rated)
        means = np.asarray(means)
        return lambda h, _c=centers, _m=means, _qr=q_rated: float(np.clip(np.interp(h, _c, _m), 0.0, _qr))
    elif method == "isotonic_pava":
        edges = np.linspace(110.0, 440.0, 17)
        centers = 0.5 * (edges[:-1] + edges[1:])
        means, wts = [], []
        for i in range(len(centers)):
            m = (heads >= edges[i]) & (heads < edges[i + 1] + (1e-6 if i == len(centers) - 1 else 0.0))
            means.append(float(np.mean(q_obs[m])) if np.any(m) else q_rated)
            wts.append(float(np.sum(m)) if np.any(m) else 1.0)
        iso = _pava_decreasing(means, wts)
        return lambda h, _c=centers, _m=iso, _qr=q_rated: float(np.clip(np.interp(h, _c, _m), 0.0, _qr))
    elif method == "nameplate":
        return lambda h, _qr=q_rated: float(_qr)
    elif method == "zero_pump":
        return lambda h: 0.0
    raise ValueError(method)


def estimate_s2(world, mode="golden"):
    storage_cm, sq_errs = {}, []
    for c in COMPARTMENTS:
        cp = COMP_PARAMS[c]
        sc = world["s2_scada"][c]
        _, ext_tide, inflow = design_hydrograph_72h(cp)

        if mode in ("golden", "hinge_quad", "hinge_linear", "poly2_full", "huber_quad", "binned_empirical", "isotonic_pava"):
            q_fn = _fit_pump_curve(sc["head_cm"], sc["q_obs"], cp, mode)
            storage_cm[c] = replay_polder_storage(ext_tide, inflow, cp, q_fn, step_sub=1, sluice_mode="exact")
            for ep in world["s2_hist_storms"][c]:
                pred = replay_polder_storage(ep["ext_tide"], ep["inflow"], cp, q_fn, step_sub=1, sluice_mode="exact")
                sq_errs.append((pred - ep["obs_rise_cm"]) ** 2)
        elif mode == "substep_15min":
            q_fn = _fit_pump_curve(sc["head_cm"], sc["q_obs"], cp, "hinge_quad")
            storage_cm[c] = replay_polder_storage(ext_tide, inflow, cp, q_fn, step_sub=4, sluice_mode="exact")
            for ep in world["s2_hist_storms"][c]:
                pred = replay_polder_storage(ep["ext_tide"], ep["inflow"], cp, q_fn, step_sub=4, sluice_mode="exact")
                sq_errs.append((pred - ep["obs_rise_cm"]) ** 2)
        elif mode == "dynamic_sluice":
            q_fn = _fit_pump_curve(sc["head_cm"], sc["q_obs"], cp, "hinge_quad")
            storage_cm[c] = replay_polder_storage(ext_tide, inflow, cp, q_fn, step_sub=1, sluice_mode="dynamic_inner")
            for ep in world["s2_hist_storms"][c]:
                pred = replay_polder_storage(ep["ext_tide"], ep["inflow"], cp, q_fn, step_sub=1, sluice_mode="dynamic_inner")
                sq_errs.append((pred - ep["obs_rise_cm"]) ** 2)
        elif mode == "direct":
            q_fn = _fit_pump_curve(sc["head_cm"], sc["q_obs"], cp, "nameplate")
            storage_cm[c] = replay_polder_storage(ext_tide, inflow, cp, q_fn, step_sub=1, sluice_mode="always_open")
            for ep in world["s2_hist_storms"][c]:
                pred = replay_polder_storage(ep["ext_tide"], ep["inflow"], cp, q_fn, step_sub=1, sluice_mode="always_open")
                sq_errs.append((pred - ep["obs_rise_cm"]) ** 2)
        elif mode == "mean_tide":
            q_fn = _fit_pump_curve(sc["head_cm"], sc["q_obs"], cp, "hinge_quad")
            mean_h = float(np.mean(ext_tide) - cp["norm_canal_nap_cm"])
            open_frac = float(np.mean(ext_tide < cp["sluice_lock_nap_cm"]))
            q_eff_const = q_fn(mean_h) + open_frac * cp["q_sluice_m3s"]
            vol, mx = 0.0, 0.0
            a_cm = 100.0 * cp["area_ha"]
            for qin in inflow:
                vol = max(0.0, vol + 3600.0 * (qin - q_eff_const))
                mx = max(mx, vol / a_cm)
            storage_cm[c] = float(mx)
            for ep in world["s2_hist_storms"][c]:
                mh = float(np.mean(ep["ext_tide"]) - cp["norm_canal_nap_cm"])
                of = float(np.mean(ep["ext_tide"] < cp["sluice_lock_nap_cm"]))
                qc = q_fn(mh) + of * cp["q_sluice_m3s"]
                v, m_e = 0.0, 0.0
                for qin in ep["inflow"]:
                    v = max(0.0, v + 3600.0 * (qin - qc))
                    m_e = max(m_e, v / a_cm)
                sq_errs.append((m_e - ep["obs_rise_cm"]) ** 2)
        elif mode == "ofs_lockout_only":
            q_fn = _fit_pump_curve(sc["head_cm"], sc["q_obs"], cp, "nameplate")
            storage_cm[c] = replay_polder_storage(ext_tide, inflow, cp, q_fn, step_sub=1, sluice_mode="exact")
            for ep in world["s2_hist_storms"][c]:
                pred = replay_polder_storage(ep["ext_tide"], ep["inflow"], cp, q_fn, step_sub=1, sluice_mode="exact")
                sq_errs.append((pred - ep["obs_rise_cm"]) ** 2)
        elif mode == "over_s2":
            q_fn = _fit_pump_curve(sc["head_cm"], sc["q_obs"], cp, "zero_pump")
            storage_cm[c] = replay_polder_storage(ext_tide, inflow, cp, q_fn, step_sub=1, sluice_mode="exact")
            for ep in world["s2_hist_storms"][c]:
                pred = replay_polder_storage(ep["ext_tide"], ep["inflow"], cp, q_fn, step_sub=1, sluice_mode="exact")
                sq_errs.append((pred - ep["obs_rise_cm"]) ** 2)
        else:
            raise ValueError(mode)
    return storage_cm, float(np.sqrt(np.mean(sq_errs)))


def _km_cdf(times, events, t_query):
    t = np.asarray(times, dtype=float)
    e = np.asarray(events, dtype=int)
    surv = 1.0
    for tt in np.unique(t[e == 1]):
        if tt > t_query:
            break
        n_r = float(np.sum(t >= tt))
        d_t = float(np.sum((t == tt) & (e == 1)))
        if n_r > 0:
            surv *= 1.0 - d_t / n_r
    return float(1.0 - surv)


def _fit_aft_mle(t, e, X, dist="weibull"):
    p = X.shape[1]

    def nll(theta):
        beta = theta[:p]
        sig = np.exp(float(np.clip(theta[p], -2.5, 2.0)))
        z = (np.log(t) - X @ beta) / sig
        if dist == "weibull":
            zc = np.clip(z, -25.0, 25.0)
            ez = np.exp(zc)
            ll = e * (zc - np.log(sig) - ez) + (1 - e) * (-ez)
        elif dist == "lognormal":
            sf = np.clip(_norm_sf(z), 1e-15, 1.0)
            ll = e * (-0.5 * z * z - 0.5 * np.log(2.0 * np.pi) - np.log(sig)) + (1 - e) * np.log(sf)
        elif dist == "loglogistic":
            zc = np.clip(z, -30.0, 30.0)
            log1p_ez = np.logaddexp(0.0, zc)
            ll = e * (zc - np.log(sig) - 2.0 * log1p_ez) + (1 - e) * (-log1p_ez)
        else:
            raise ValueError(dist)
        return float(-np.sum(ll))

    init = np.zeros(p + 1)
    init[0] = float(np.log(np.median(t)))
    init[p] = -0.4
    res = minimize(nll, init, method="BFGS")
    beta = res.x[:p]
    sig = float(np.exp(np.clip(res.x[p], -2.5, 2.0)))

    def cdf_fn(x_row, t_q):
        z = (np.log(max(1.0, t_q)) - float(np.dot(x_row, beta))) / sig
        if dist == "weibull":
            return float(1.0 - np.exp(-np.exp(np.clip(z, -25.0, 25.0))))
        elif dist == "lognormal":
            return float(_norm_cdf(z))
        elif dist == "loglogistic":
            return float(1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0))))
        raise ValueError(dist)

    return cdf_fn


def _fit_cox_breslow(t, e, X):
    p = X.shape[1]

    def neg_pl(beta):
        lp = np.clip(X @ beta, -20.0, 20.0)
        el = np.exp(lp)
        ll = 0.0
        for tt in np.unique(t[e == 1]):
            ev_m = (t == tt) & (e == 1)
            ll += float(np.sum(lp[ev_m])) - float(np.sum(ev_m)) * np.log(max(1e-15, float(np.sum(el[t >= tt]))))
        return -ll

    beta = minimize(neg_pl, np.zeros(p), method="BFGS").x
    el = np.exp(np.clip(X @ beta, -20.0, 20.0))
    ev_times = np.unique(t[e == 1])
    dh0 = np.array([
        float(np.sum((t == tt) & (e == 1))) / max(1e-15, float(np.sum(el[t >= tt])))
        for tt in ev_times
    ])

    def cdf_fn(x_row, t_q):
        h0 = float(np.sum(dh0[ev_times <= t_q]))
        hr = float(np.exp(np.clip(np.dot(x_row, beta), -20.0, 20.0)))
        return float(1.0 - np.exp(-h0 * hr))

    return cdf_fn


def estimate_s3(world, mode="golden"):
    rows = world["s3_contracts"]
    t_all = np.array([r["obs_t"] for r in rows], dtype=float)
    e_all = np.array([r["event"] for r in rows], dtype=int)
    x_dike = np.array([1.0 if r["work_class"] == "DIKE_EARTHWORKS" else 0.0 for r in rows])
    x_nat = np.array([1.0 if r["permit_regime"] == "NATURA2000_REVIEW" else 0.0 for r in rows])
    X_int = np.column_stack([np.ones_like(x_dike), x_dike, x_nat, x_dike * x_nat])
    X_add = np.column_stack([np.ones_like(x_dike), x_dike, x_nat])
    X_cox = np.column_stack([x_dike, x_nat, x_dike * x_nat])

    if mode in ("golden", "weibull_int"):
        cdf_model = _fit_aft_mle(t_all, e_all, X_int, "weibull")
        p_fn = lambda wc, pr, sl: cdf_model([1.0, float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW"),
                                             float(wc == "DIKE_EARTHWORKS" and pr == "NATURA2000_REVIEW")], sl)
    elif mode == "weibull_add":
        cdf_model = _fit_aft_mle(t_all, e_all, X_add, "weibull")
        p_fn = lambda wc, pr, sl: cdf_model([1.0, float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW")], sl)
    elif mode == "lognormal_int":
        cdf_model = _fit_aft_mle(t_all, e_all, X_int, "lognormal")
        p_fn = lambda wc, pr, sl: cdf_model([1.0, float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW"),
                                             float(wc == "DIKE_EARTHWORKS" and pr == "NATURA2000_REVIEW")], sl)
    elif mode == "loglogistic_int":
        cdf_model = _fit_aft_mle(t_all, e_all, X_int, "loglogistic")
        p_fn = lambda wc, pr, sl: cdf_model([1.0, float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW"),
                                             float(wc == "DIKE_EARTHWORKS" and pr == "NATURA2000_REVIEW")], sl)
    elif mode == "cox_breslow":
        cdf_model = _fit_cox_breslow(t_all, e_all, X_cox)
        p_fn = lambda wc, pr, sl: cdf_model([float(wc == "DIKE_EARTHWORKS"), float(pr == "NATURA2000_REVIEW"),
                                             float(wc == "DIKE_EARTHWORKS" and pr == "NATURA2000_REVIEW")], sl)
    elif mode == "stratum_km":
        def p_fn(wc, pr, sl):
            m = np.array([(r["work_class"] == wc) and (r["permit_regime"] == pr) for r in rows])
            return _km_cdf(t_all[m], e_all[m], sl)
    elif mode == "mature_empirical":
        def p_fn(wc, pr, sl):
            m = np.array([(r["is_mature"] == 1) and (r["work_class"] == wc) and (r["permit_regime"] == pr) for r in rows])
            return float(np.mean((e_all[m] == 1) & (t_all[m] <= sl)))
    elif mode == "direct":
        p_fn = lambda wc, pr, sl: 1.0
    elif mode == "pooled_km":
        p_fn = lambda wc, pr, sl: _km_cdf(t_all, e_all, sl)
    elif mode == "ofs_closed_only":
        def p_fn(wc, pr, sl):
            m = np.array([(r["event"] == 1) and (r["work_class"] == wc) and (r["permit_regime"] == pr) for r in rows])
            return float(np.mean(t_all[m] <= sl))
    elif mode == "over_s3":
        p_fn = lambda wc, pr, sl: 0.0
    else:
        raise ValueError(mode)

    capex_cm = {}
    for c in COMPARTMENTS:
        capex_cm[c] = float(sum(g_cm * p_fn(wc, pr, sl_d) for wc, pr, g_cm, sl_d in COMP_PARAMS[c]["projects"]))

    sq_errs = []
    for (wc, pr) in TRUE_S3_STRATA:
        m = np.array([(r["is_mature"] == 1) and (r["work_class"] == wc) and (r["permit_regime"] == pr) for r in rows])
        obs_180 = 100.0 * float(np.mean((e_all[m] == 1) & (t_all[m] <= 180.0)))
        pred_180 = 100.0 * p_fn(wc, pr, 180.0)
        sq_errs.append((pred_180 - obs_180) ** 2)
    return capex_cm, float(np.sqrt(np.mean(sq_errs)))


def assemble(c1_map, c2_map, c3_map):
    vals = {}
    for c in COMPARTMENTS:
        cp = COMP_PARAMS[c]
        vals[c] = float((cp["crest_nap_cm"] - cp["design_datum_nap_cm"]) - c1_map[c] - c2_map[c] + c3_map[c])
    figs = {
        "C1_albl_seepage_head_cm": float(c1_map["ALBL-NOORD"]),
        "C2_krim_pump_storage_cm": float(c2_map["KRIM-OOST"]),
        "C3_voor_minus_putt_capex_spread_cm": float(c3_map["VOOR-WEST"] - c3_map["PUTT-MIDD"]),
    }
    for c in COMPARTMENTS:
        figs[f"A_{c.replace('-', '_')}"] = vals[c]
    figs["A_emergency_group_mean_cm"] = float(np.mean([vals[c] for c in ("ALBL-NOORD", "KRIM-OOST", "PUTT-MIDD")]))
    figs["A_compliant_group_mean_cm"] = float(np.mean([vals[c] for c in ("VOOR-WEST", "HOEK-ZUID")]))
    figs["A_network_mean_freeboard_cm"] = float(np.mean([vals[c] for c in COMPARTMENTS]))
    figs["A_total_compliance_deficit_cm"] = float(sum(max(0.0, 55.0 - vals[c]) for c in COMPARTMENTS))
    return vals, figs


def tier_of(fb):
    if fb < TIER_LINES[0]:
        return "Emergency"
    elif fb < TIER_LINES[1]:
        return "Scheduled"
    return "Compliant"


def call_fn(member_vals):
    return tuple((c, tier_of(member_vals[c])) for c in COMPARTMENTS)


def run_variant_battery(world, return_cartesian=False):
    s1_vars = ["ols_origin", "ols_intercept", "wls_inv_de", "median_ratio", "huber", "high_surge_only", "pooled_by_layer"]
    s2_vars = ["hinge_quad", "hinge_linear", "poly2_full", "huber_quad", "binned_empirical", "isotonic_pava", "substep_15min", "dynamic_sluice"]
    s3_vars = ["weibull_int", "weibull_add", "lognormal_int", "loglogistic_int", "cox_breslow", "stratum_km", "mature_empirical"]

    s1_c = {m: estimate_s1(world, m)[0] for m in s1_vars}
    s2_c = {m: estimate_s2(world, m)[0] for m in s2_vars}
    s3_c = {m: estimate_s3(world, m)[0] for m in s3_vars}

    out = {}
    for m in s1_vars:
        v, f = assemble(s1_c[m], s2_c["hinge_quad"], s3_c["weibull_int"])
        out[f"s1_{m}"] = {"vals": v, "figs": f}
    for m in s2_vars:
        v, f = assemble(s1_c["ols_origin"], s2_c[m], s3_c["weibull_int"])
        out[f"s2_{m}"] = {"vals": v, "figs": f}
    for m in s3_vars:
        v, f = assemble(s1_c["ols_origin"], s2_c["hinge_quad"], s3_c[m])
        out[f"s3_{m}"] = {"vals": v, "figs": f}

    if not return_cartesian:
        return out
    cart = [
        assemble(s1_c[m1], s2_c[m2], s3_c[m3])
        for m1 in s1_vars for m2 in s2_vars for m3 in s3_vars
    ]
    return out, cart


def build_spec():
    world = simulate_world(SEED)
    tc1, tc2, tc3 = true_components()
    truth_vals, _ = assemble(tc1, tc2, tc3)

    c1_g, f1_g = estimate_s1(world, "golden")
    c2_g, f2_g = estimate_s2(world, "golden")
    c3_g, f3_g = estimate_s3(world, "golden")
    gold_vals, gold_figs = assemble(c1_g, c2_g, c3_g)

    c1_dir, f1_dir = estimate_s1(world, "direct")
    c1_rig, f1_rig = estimate_s1(world, "pooled_bh")
    c1_ofs, f1_ofs = estimate_s1(world, "ofs_count_share")
    c1_ovr, f1_ovr = estimate_s1(world, "over_s1")

    c2_dir, f2_dir = estimate_s2(world, "direct")
    c2_rig, f2_rig = estimate_s2(world, "mean_tide")
    c2_ofs, f2_ofs = estimate_s2(world, "ofs_lockout_only")
    c2_ovr, f2_ovr = estimate_s2(world, "over_s2")

    c3_dir, f3_dir = estimate_s3(world, "direct")
    c3_rig, f3_rig = estimate_s3(world, "pooled_km")
    c3_ofs, f3_ofs = estimate_s3(world, "ofs_closed_only")
    c3_ovr, f3_ovr = estimate_s3(world, "over_s3")

    variants, cart = run_variant_battery(world, return_cartesian=True)
    v_list = list(variants.values())

    gold_call = call_fn(gold_vals)
    gold_order = tuple(sorted(COMPARTMENTS, key=lambda x: gold_vals[x]))
    cart_flips = sum(1 for v, _ in cart if call_fn(v) != gold_call)
    rank_swaps = sum(1 for v, _ in cart if tuple(sorted(COMPARTMENTS, key=lambda x: v[x])) != gold_order)

    pert_flips = 0
    for ps in range(6):
        w2 = simulate_world(SEED + 101 * (ps + 1))
        v2, _ = assemble(estimate_s1(w2, "golden")[0], estimate_s2(w2, "golden")[0], estimate_s3(w2, "golden")[0])
        if call_fn(v2) != gold_call:
            pert_flips += 1

    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_vals, lattice_figs = {}, {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = assemble(c1_rig if l1 else c1_g, c2_rig if l2 else c2_g, c3_rig if l3 else c3_g)
        lattice_vals[lk] = v
        lattice_figs[lk] = f

    direct_vals, _ = assemble(c1_dir, c2_dir, c3_dir)
    rig_vals, rig_figs = lattice_vals["S1+S2+S3"], lattice_figs["S1+S2+S3"]

    s1_over_vals, _ = assemble(c1_ovr, c2_g, c3_g)
    s2_over_vals, _ = assemble(c1_g, c2_ovr, c3_g)
    s3_over_vals, _ = assemble(c1_g, c2_g, c3_ovr)

    ofs1_vals, ofs1_figs = assemble(c1_ofs, c2_g, c3_g)
    ofs2_vals, ofs2_figs = assemble(c1_g, c2_ofs, c3_g)
    ofs3_vals, ofs3_figs = assemble(c1_g, c2_g, c3_ofs)

    gen_vals, gen_figs = assemble(c1_dir, c2_dir, c3_dir)
    cut_vals, cut_figs = assemble(c1_ovr, c2_ovr, c3_ovr)

    def _blend(a):
        return assemble(
            {c: a * c1_g[c] + (1.0 - a) * c1_rig[c] for c in COMPARTMENTS},
            {c: a * c2_g[c] + (1.0 - a) * c2_rig[c] for c in COMPARTMENTS},
            {c: a * c3_g[c] + (1.0 - a) * c3_rig[c] for c in COMPARTMENTS},
        )
    hdg35_vals, hdg35_figs = _blend(0.35)
    hdg20_vals, hdg20_figs = _blend(0.20)
    hdg50_vals, hdg50_figs = _blend(0.50)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / max(0.5, f1_g), f2 / max(0.2, f2_g), f3 / max(0.5, f3_g)]))

    print("=== ag_task9 Pass 4 Calendar-Locked M2 + Physical Mass-Balance Diagnostic ===")
    print("Comp        Truth   Gold     C1     C2    +C3  |   Dir   Rig   -S1   -S2   -S3 | OFS1  OFS2  OFS3")
    for c in COMPARTMENTS:
        print(
            f"{c:10s} {truth_vals[c]:6.2f} {gold_vals[c]:6.2f} {c1_g[c]:6.2f} {c2_g[c]:6.2f} {c3_g[c]:6.2f} | "
            f"{direct_vals[c]:6.2f} {rig_vals[c]:6.2f} {lattice_vals['S1'][c]:6.2f} "
            f"{lattice_vals['S2'][c]:6.2f} {lattice_vals['S3'][c]:6.2f} | "
            f"{ofs1_vals[c]:5.1f} {ofs2_vals[c]:5.1f} {ofs3_vals[c]:5.1f}"
        )
    print(f"Cartesian tier flips: {cart_flips}/{len(cart)} | Rank swaps: {rank_swaps}/{len(cart)} | Pert flips: {pert_flips}/6")

    members_spec = {
        c: {
            "lines": list(TIER_LINES), "truth": truth_vals[c], "golden": gold_vals[c],
            "family": [v["vals"][c] for v in v_list], "routes": {"direct": direct_vals[c], "rigorous": rig_vals[c]},
        }
        for c in COMPARTMENTS
    }
    stumps_spec = {
        "S1": {
            "axis": "what", "opens": "ALBL-NOORD",
            "said_out_loud": "Subsurface storm-surge seepage enters each polder compartment in proportion to the perimeter dike length breaching the clay aquitard into the deep Pleistocene sand aquifer across D1+D2+D6.",
            "steps_left": 4, "precedents": ["L02", "L09", "L10"], "sides": {"over": s1_over_vals},
            "one_fact_shortcut": {"members": ofs1_vals, "component": ofs1_figs["C1_albl_seepage_head_cm"]},
        },
        "S2": {
            "axis": "against", "opens": "KRIM-OOST",
            "said_out_loud": "Estuarine storm surges lock gravity outfall sluices shut for consecutive peak hours while pushing pumping stations down their empirical total-dynamic-head derating curves across D1+D3+D6.",
            "steps_left": 4, "precedents": ["L39", "L34", "N31"], "sides": {"over": s2_over_vals},
            "one_fact_shortcut": {"members": ofs2_vals, "component": ofs2_figs["C2_krim_pump_storage_cm"]},
        },
        "S3": {
            "axis": "when", "opens": "PUTT-MIDD",
            "said_out_loud": "Scheduled 2027 levee and booster-pump works face heterogeneous right-censored completion slippage across Natura-2000 earthworks versus standard pump contracts prior to 1 November 2027 across D4+D5.",
            "steps_left": 4, "precedents": ["N03", "N22", "L21"], "sides": {"over": s3_over_vals},
            "one_fact_shortcut": {"members": ofs3_vals, "component": ofs3_figs["C3_voor_minus_putt_capex_spread_cm"]},
        },
    }
    run_routes_spec = {
        "generous": gen_vals,
        "calibrated": {"none": "No shipped file observes projected 2027 1-in-100-year compartment net freeboard margins; forcing rests on native-unit 2022-2026 hydrological and 2023-2026 closeout falsification F1 to F3."},
        "hedge": hdg35_vals, "hedge:50_50": hdg50_vals, "hedge:20_80": hdg20_vals, "cutoff": cut_vals,
    }
    def _nm(fid, block, sentence=None, ecf=None):
        d_rec = {
            "id": fid, "block": block, "sentence": sentence or fid, "golden": gold_figs[fid],
            "family": [v["figs"][fid] for v in v_list], "lattice": {lk: lattice_figs[lk][fid] for lk in lattice_figs},
            "routes": {"rigorous": rig_figs[fid], "generous": gen_figs[fid], "hedge": hdg35_figs[fid],
                       "hedge:50_50": hdg50_figs[fid], "hedge:20_80": hdg20_figs[fid], "cutoff": cut_figs[fid]},
        }
        if ecf is not None: d_rec["ecf"] = ecf
        return d_rec
    figures_spec = [
        _nm("C1_albl_seepage_head_cm", "component"),
        _nm("C2_krim_pump_storage_cm", "component"),
        _nm("C3_voor_minus_putt_capex_spread_cm", "component"),
    ] + [{"id": f"A_{c.replace('-', '_')}", "block": "ask", "member": c, "ecf": False} for c in COMPARTMENTS] + [
        _nm("A_emergency_group_mean_cm", "ask", "Ask2_emerg_mean", ecf=False),
        _nm("A_compliant_group_mean_cm", "ask", "Ask2_comp_mean", ecf=False),
        _nm("A_network_mean_freeboard_cm", "ask", "Ask2_net_mean", ecf=True),
        _nm("A_total_compliance_deficit_cm", "ask", "Ask2_tot_deficit", ecf=True),
    ]
    spec = {
        "task": "ag_task9", "v4_hardened": True, "call": "lines",
        "members": members_spec, "stumps": stumps_spec, "lattice": lattice_vals,
        "falsification": {
            "check": "Three native-unit 2022-2026 hydrological & 2023-2026 closeout falsification checks F1-F3.",
            "observes_target": False, "truth": 0.0, "golden": 1.0,
            "rivals": {"rigorous": f_idx(f1_rig, f2_rig, f3_rig), "direct": f_idx(f1_dir, f2_dir, f3_dir),
                       "cutoff": f_idx(f1_ovr, f2_ovr, f3_ovr), "ofs_all": f_idx(f1_ofs, f2_ofs, f3_ofs)},
        },
        "run_routes": run_routes_spec, "figures": figures_spec,
    }
    return spec, world


if __name__ == "__main__":
    spec, _ = build_spec()
    sys.exit(corelib.run(spec))
