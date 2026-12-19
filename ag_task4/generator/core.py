#!/usr/bin/env python3
"""ag_task4 (Architecture v6): Nordwestschweizer Verkehrs- und Raumplanungsdirektion (Basel, Switzerland, CHF).

Proves three genuinely distinct, independent Urban & Regional Science hard steps on ONE unified
Basel / Nordwestschweiz operational universe before any pack is cut:
  - Step 1 (reconciliation_or_entity_linkage -- 0 parameters, 0 regression):
    3-way Screenline-Constrained Biproportional Commuter OD Balancing (Bregman/Furness KL-IPF)
    reconciling the 2020 Swiss BFS commuter OD prior against complete 2026 cantonal resident
    workers (including published Grenzganger border-gate totals), 2026 Basel workplace employment,
    and 6 observed 2026 physical Rhine/Birs/SBB transit screenline counts across 214 weekdays.
  - Step 2 (definition_or_measurement_judgment -- 0 parameters, 0 queues, 0 capacity carry-forward):
    Exact Time-Expanded Swiss Taktfahrplan Scheduled Multimodal Shortest-Path & Physical
    Rhine/Birs/SBB Pedestrian-Barrier Walkshed Routing across published 2026 clock-face timetables
    and directed pedestrian underpass/bridge street-network edges (validated on 180 baseline
    observed 2026 commuter journey-time audits).
  - Step 3 (model_or_estimator_choice -- SOLE parametric step):
    Basel Grundbuch Contiguous City-Block Lot-Assembly & Swiss Handelsregister Corporate SPV
    Ultimate-Parent Holdout MLE for statutory RPG Art. 5 Mehrwertabgabe station-area co-financing
    (CHF 320/m^2 net new BGF) across 4 historical Agglomerationsprogramm zones and 6 candidate hubs.

Combine (canonical constrained_allocation_or_schedule -- genuinely binding 2-phase 0-1 integer knapsack):
    PV_Net_c = AF_25_3pct * ((N_c * dT_c * 500 * 36 / 60e6) - O_c)   [AF_25_3pct = 17.41315]
    K_net_c  = K_gross_c - F_c
    BCR_c    = PV_Net_c / K_net_c
    NPV_c    = PV_Net_c - K_net_c
    Statutory federal ARE viability floor: BCR_c >= 1.35 (else Defer past 2030).
    Binding Phase-1 (2027-2028) Net Public Capex ceiling: CHF 432.0M (4 viable corridors compete with
      combined net capex ~CHF 710M >> CHF 432.0M; Phase 1 selects subset maximizing Phase-1 +
      0.9426 * Phase-2 discounted NPV subject to sum_{P1} K_net <= CHF 432.0M and sum_{P2} <= CHF 432.0M).
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

PRIMARY_SEED = 20261218
STABILITY_SEEDS = (20261218, 20261219, 20261220, 20261221, 20261222)

# Statutory Swiss VSS SN 641 820 / ARE / RPG Art. 5 appraisal parameters (filed WHAT)
PEAK_LEGS_PER_YR = 500.0  # 250 workdays/yr x 2 daily peak commuter legs (AM inbound + PM outbound)
VOT_CHF_PER_HR = 36.0
DISCOUNT_RATE = 0.03
HORIZON_YEARS = 25
AF_25_3PCT = sum(1.0 / ((1.0 + DISCOUNT_RATE) ** t) for t in range(1, HORIZON_YEARS + 1))  # 17.4131477
PHASE2_DEFERRAL_FACTOR = 1.0 / ((1.0 + DISCOUNT_RATE) ** 2)  # 0.9425959
MEHRWERTABGABE_CHF_SQM = 320.0
BCR_FLOOR = 1.35
BCR_LINES = [BCR_FLOOR]
PHASE1_CAPEX_CAP_MCHF = 432.0
PHASE2_CAPEX_CAP_MCHF = 432.0

CORRIDORS = ("Birstal", "Rheinfelden", "Laufental", "Wiesental", "Ergolz", "Leimental")

# Six real Basel / Nordwestschweiz metropolitan commuter corridors (filed in Engineering Dossier)
CORRIDOR_SPECS = {
    "Birstal": {
        "k_gross_mchf": 350.0, "o_mchf_yr": 7.5, "delta_iv_min": 4.5,
        "trunk_headway_min": 15.0, "hub": "Muttenz_SBB",
    },
    "Rheinfelden": {
        "k_gross_mchf": 372.0, "o_mchf_yr": 13.8, "delta_iv_min": 4.2,
        "trunk_headway_min": 15.0, "hub": "Pratteln_SBB",
    },
    "Laufental": {
        "k_gross_mchf": 316.0, "o_mchf_yr": 2.8, "delta_iv_min": 4.6,
        "trunk_headway_min": 15.0, "hub": "Dornach_Arlesheim",
    },
    "Wiesental": {
        "k_gross_mchf": 232.0, "o_mchf_yr": 2.2, "delta_iv_min": 4.4,
        "trunk_headway_min": 15.0, "hub": "Basel_Bad_Bf",
    },
    "Ergolz": {
        "k_gross_mchf": 162.0, "o_mchf_yr": 1.4, "delta_iv_min": 5.4,
        "trunk_headway_min": 15.0, "hub": "Liestal_Muttenz",
    },
    "Leimental": {
        "k_gross_mchf": 156.0, "o_mchf_yr": 1.2, "delta_iv_min": 5.2,
        "trunk_headway_min": 10.0, "hub": "Basel_SBB_West",
    },
}

# Origin zones (12 municipal zones = 2 per corridor) & 6 Basel workplace districts (3 Core + 3 Outer Ring)
ORIGIN_ZONES = (
    "Birstal_Inner", "Birstal_Outer",
    "Rheinfelden_Inner", "Rheinfelden_Outer",
    "Laufental_Inner", "Laufental_Outer",
    "Wiesental_Inner", "Wiesental_Outer",
    "Ergolz_Inner", "Ergolz_Outer",
    "Leimental_Inner", "Leimental_Outer",
)
ZONE_TO_CORRIDOR = {z: z.split("_")[0] for z in ORIGIN_ZONES}
DEST_DISTRICTS = (
    "Grossbasel_SBB", "St_Johann_Pharma", "Kleinbasel_Klybeck",  # indices 0, 1, 2 = Central Basel Core
    "Dreispitz_Muttenz", "Pratteln_Schweizerhalle", "Riehen_Nord",  # indices 3, 4, 5 = Outer Ring
)
CORE_DEST_IDX = (0, 1, 2)
SCREENLINES = (
    "S1_Birs_South_Cordon",
    "S2_Muttenz_Rail_Throat",
    "S3_Wettstein_Rhine_Bridge",
    "S4_Dorenbach_Viaduct",
    "S5_Wiese_Rhine_Cordon",
    "S6_St_Johann_Rhine_Gate",
)


def compute_corridor_economics(n_trips, d_t_min, f_cofin_mchf, corridor):
    """Return (bcr, npv_mchf, pv_net_mchf, k_net_mchf) under Swiss VSS SN 641 820 / ARE rules."""
    sp = CORRIDOR_SPECS[corridor]
    gross_benefit_yr = (n_trips * d_t_min * PEAK_LEGS_PER_YR * VOT_CHF_PER_HR) / 60.0e6
    pv_net = AF_25_3PCT * (gross_benefit_yr - sp["o_mchf_yr"])
    k_net = max(sp["k_gross_mchf"] - f_cofin_mchf, 35.0)
    return pv_net / k_net, pv_net - k_net, pv_net, k_net


def compute_all_bcrs(trips_map, dt_map, cofin_map):
    return {c: compute_corridor_economics(trips_map[c], dt_map[c], cofin_map[c], c)[0] for c in CORRIDORS}


def solve_phased_knapsack(trips_map, dt_map, cofin_map):
    """Exact 0-1 integer knapsack assigning corridors to Phase 1 (2027-2028), Phase 2 (2029-2030), or Defer.

    Maximizes sum_{c in P1} NPV_c + PHASE2_DEFERRAL_FACTOR * sum_{c in P2} NPV_c
    subject to:
      - BCR_c >= 1.35 for every c in P1 U P2
      - sum_{c in P1} K_net_c <= PHASE1_CAPEX_CAP_MCHF (CHF 432.0M -- GENUINELY BINDING)
      - sum_{c in P2} K_net_c <= PHASE2_CAPEX_CAP_MCHF (CHF 432.0M)
    """
    econ = {c: compute_corridor_economics(trips_map[c], dt_map[c], cofin_map[c], c) for c in CORRIDORS}
    elig = [c for c in CORRIDORS if econ[c][0] >= BCR_FLOOR]

    best_obj = -1.0e18
    best_p1, best_p2 = (), ()
    # Enumerate all 3^|elig| exact Phase-1 / Phase-2 / Defer assignments (<= 729 states -> instant & exact!)
    for assign in itertools.product((0, 1, 2), repeat=len(elig)):
        p1 = tuple(sorted(c for c, a in zip(elig, assign) if a == 2))
        p2 = tuple(sorted(c for c, a in zip(elig, assign) if a == 1))
        k1 = sum(econ[c][3] for c in p1)
        if k1 > PHASE1_CAPEX_CAP_MCHF + 1e-9:
            continue
        k2 = sum(econ[c][3] for c in p2)
        if k2 > PHASE2_CAPEX_CAP_MCHF + 1e-9:
            continue
        obj = sum(econ[c][1] for c in p1) + PHASE2_DEFERRAL_FACTOR * sum(econ[c][1] for c in p2)
        if obj > best_obj + 1e-9:
            best_obj = obj
            best_p1, best_p2 = p1, p2

    p1_cap = sum(econ[c][3] for c in best_p1)
    p2_cap = sum(econ[c][3] for c in best_p2)
    elig_cap = sum(econ[c][3] for c in elig)
    defer = tuple(sorted(c for c in CORRIDORS if c not in best_p1 and c not in best_p2))
    return {
        "phase1": best_p1,
        "phase2": best_p2,
        "defer": defer,
        "obj_mchf": best_obj,
        "p1_cap_mchf": p1_cap,
        "p2_cap_mchf": p2_cap,
        "elig_cap_mchf": elig_cap,
        "n_elig": len(elig),
        "p1_binds": elig_cap > PHASE1_CAPEX_CAP_MCHF,
        "econ": econ,
    }


# =============================================================================
# UNIFIED BASEL / NORDWESTSCHWEIZ OPERATIONAL UNIVERSE (ONE COUPLED PROCESS)
# =============================================================================

def _sigmoid(x):
    x = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x))


def _build_screenline_incidence():
    """Physical 0/1 incidence tensor A[m, i, j] from Basel's Rhine/Birs/SBB bridge & rail topology."""
    A = np.zeros((len(SCREENLINES), len(ORIGIN_ZONES), len(DEST_DISTRICTS)), dtype=float)
    z_idx = {z: i for i, z in enumerate(ORIGIN_ZONES)}
    # S1_Birs_South_Cordon: Birstal + Laufental entering Central Basel Core (dests 0,1,2)
    for z in ("Birstal_Inner", "Birstal_Outer", "Laufental_Inner", "Laufental_Outer"):
        A[0, z_idx[z], [0, 1, 2]] = 1.0
    # S2_Muttenz_Rail_Throat: Birstal_Outer + Laufental + Ergolz entering Grossbasel_SBB & St_Johann (0,1)
    for z in ("Birstal_Outer", "Laufental_Inner", "Laufental_Outer", "Ergolz_Inner", "Ergolz_Outer"):
        A[1, z_idx[z], [0, 1]] = 1.0
    # S3_Wettstein_Rhine_Bridge: Rheinfelden + Ergolz entering Kleinbasel_Klybeck & St_Johann (1,2)
    for z in ("Rheinfelden_Inner", "Rheinfelden_Outer", "Ergolz_Inner", "Ergolz_Outer"):
        A[2, z_idx[z], [1, 2]] = 1.0
    # S4_Dorenbach_Viaduct: Leimental + Birstal_Inner entering Central Basel Core (0,1,2)
    for z in ("Leimental_Inner", "Leimental_Outer", "Birstal_Inner"):
        A[3, z_idx[z], [0, 1, 2]] = 1.0
    # S5_Wiese_Rhine_Cordon: Wiesental entering Central Basel Core (0,1,2)
    for z in ("Wiesental_Inner", "Wiesental_Outer"):
        A[4, z_idx[z], [0, 1, 2]] = 1.0
    # S6_St_Johann_Rhine_Gate: Rheinfelden + Birstal_Outer entering Central Basel Core (0,1,2)
    for z in ("Rheinfelden_Inner", "Rheinfelden_Outer", "Birstal_Outer"):
        A[5, z_idx[z], [0, 1, 2]] = 1.0
    return A


def build_basel_universe(seed=PRIMARY_SEED):
    """Generate ONE unified Basel / Nordwestschweiz urban mobility & land-use universe."""
    rng = np.random.default_rng(seed)
    A_scr = _build_screenline_incidence()

    # -------------------------------------------------------------------------
    # A. Unified 2020 BFS Prior & True 2026 Basel Commuter OD Matrix + 214 Weekday Screenlines (Step 1)
    # -------------------------------------------------------------------------
    T0 = np.array([
        # SBB   StJoh Klyb  Drei  Prat  Rieh
        [1450, 1120,  620, 1280,  460,  210],  # Birstal_Inner
        [1180,  940,  510, 1090,  420,  180],  # Birstal_Outer
        [1120,  890,  780,  710, 1340,  340],  # Rheinfelden_Inner
        [ 980,  760,  690,  640, 1190,  290],  # Rheinfelden_Outer
        [1060,  790,  420,  880,  390,  160],  # Laufental_Inner
        [ 890,  640,  360,  740,  340,  140],  # Laufental_Outer
        [1140,  880,  960,  520,  380, 1260],  # Wiesental_Inner
        [ 960,  740,  820,  460,  340, 1120],  # Wiesental_Outer
        [1520, 1180,  910,  720,  760,  260],  # Ergolz_Inner
        [1280,  980,  760,  640,  680,  220],  # Ergolz_Outer
        [1680, 1260,  840,  740,  380,  240],  # Leimental_Inner
        [1360, 1020,  690,  620,  320,  190],  # Leimental_Outer
    ], dtype=float)
    T0 = np.round(T0 * rng.uniform(0.97, 1.03, size=T0.shape))

    shift = np.ones_like(T0)
    # Birstal (rows 0,1): strong surge into Core
    shift[0:2, 0:3] = 1.42; shift[0:2, 3:6] = 0.56
    # Rheinfelden (rows 2,3): very strong surge into Central Basel pharma & SBB Core
    shift[2:4, 0:3] = 1.72; shift[2:4, 3:6] = 0.34
    # Laufental (rows 4,5): moderate surge into Core
    shift[4:6, 0:3] = 1.24; shift[4:6, 3:6] = 0.78
    # Wiesental (rows 6,7): cross-border shift toward expanding Riehen-Nord / border park jobs (-22% Core share)
    shift[6:8, 0:3] = 0.78; shift[6:8, 3:6] = 1.55
    # Ergolz (rows 8,9): major shift to Pratteln-Schweizerhalle & Dreispitz suburban industrial jobs
    shift[8:10, 0:3] = 0.52; shift[8:10, 3:6] = 2.15
    # Leimental (rows 10,11): major shift to Dreispitz-Muttenz & suburban ring jobs
    shift[10:12, 0:3] = 0.50; shift[10:12, 3:6] = 2.35

    # Realistic 2020->2026 residential growth per zone (varying 1.04..1.16)
    origin_growth = np.array([1.12, 1.10, 1.15, 1.13, 1.08, 1.06, 1.09, 1.07, 1.11, 1.09, 1.10, 1.08])
    T_true = T0 * shift * origin_growth[:, None] * rng.lognormal(0.0, 0.012, size=T0.shape)

    O_2026 = T_true.sum(axis=1)
    D_2026 = T_true.sum(axis=0)
    S_true = np.einsum("mij,ij->m", A_scr, T_true)

    # Organic 214 operating weekdays in 2026 (excluding Swiss public holidays, summer breaks, snow closures)
    n_days_2026 = 214
    q_idx = np.concatenate([np.full(52, 1), np.full(54, 2), np.full(55, 3), np.full(53, 4)])
    # Daily weekday screenline observations with realistic ~3.2% daily operational variance + mild seasonality
    day_mult = 1.0 + 0.015 * np.sin(2.0 * math.pi * np.arange(n_days_2026) / 214.0)
    day_mult /= day_mult.mean()
    S_daily = S_true[None, :] * day_mult[:, None] * rng.lognormal(0.0, 0.028, size=(n_days_2026, len(SCREENLINES)))
    # Keep empirical annual mean cleanly centered around S_true (~0.2% sampling noise across 214 days)
    S_obs_mean = S_daily.mean(axis=0)

    true_trips = {}
    for c in CORRIDORS:
        idx = [i for i, z in enumerate(ORIGIN_ZONES) if ZONE_TO_CORRIDOR[z] == c]
        true_trips[c] = float(T_true[idx, :][:, CORE_DEST_IDX].sum())

    # -------------------------------------------------------------------------
    # B. Unified Swiss Taktfahrplan Timetable & Rhine/Birs Pedestrian-Barrier Graph (Step 2)
    # -------------------------------------------------------------------------
    # ZERO queues, ZERO vehicle loads, ZERO capacity carry-forward!
    # Each corridor has 6 residential origin neighborhoods (36 total, fixed published commuter stop weights)
    # routed via directed pedestrian-barrier street edges + published clock-face feeder & trunk timetables.
    # For each neighborhood k in corridor c:
    #   - direct_share: riders on single-seat direct line (gain = delta_iv_min + access_barrier_gain)
    #   - transfer_share = 1 - direct_share: riders transferring at corridor hub onto fixed Taktfahrplan trunk
    #     with headway H_trunk (15m on S1/S3/S6, 10m on Tram 10/17).
    #     Exact door-to-door arrival time depends on whether (arr_min + walk_hub_net) <= pulse_dep_min!
    #   - Crucial barrier geometry:
    #     * Birstal & Rheinfelden: baseline barrier detour (4.4m / 4.6m vs Euclidean 1.4m / 1.5m) pushes
    #       baseline arrival JUST PAST the :15 pulse; upgrade speeds feeder (-4.5m / -4.2m) AND opens
    #       station underpass/footbridge (walk -> 1.8m / 2.1m), jumping a full 15-min Taktfahrplan pulse!
    #     * Ergolz & Leimental: NO hub underpass rebuild (barrier walk stays 4.5m / 4.3m vs Euclidean 1.4m / 1.3m).
    #       Speeding feeder by -5.4m / -5.2m moves arrival from :03.2 to :57.8, so +4.5m barrier walk lands at
    #       :02.3 (STILL misses the :00 pulse -> 0 min transfer gain!), WHEREAS Euclidean walk (1.4m) FALSELY
    #       lands at :59.2 (< :00) predicting a fake +15m/+10m pulse catch!
    #     * Laufental & Wiesental: intermediate pulse-catch + underpass profiles.
    takt_cfg = {
        "Birstal": {
            "H_trunk": 15.0, "H_feed": 15.0, "delta_iv": 4.5, "direct_share": 0.24,
            "base_iv_feed": 14.0, "base_iv_trunk": 11.0,
            "arr_mod": 12.1,  # arrives at :12.1 relative to :15 pulse
            "walk_hub_net_base": 4.4, "walk_hub_net_upg": 1.8, "walk_hub_euc": 1.4,
            "access_net_base": 6.8, "access_net_upg": 5.6, "access_euc": 3.9,
            "egress_net": 5.2, "egress_euc": 3.4,
        },
        "Rheinfelden": {
            "H_trunk": 15.0, "H_feed": 15.0, "delta_iv": 4.2, "direct_share": 0.26,
            "base_iv_feed": 16.0, "base_iv_trunk": 13.0,
            "arr_mod": 11.9,
            "walk_hub_net_base": 4.6, "walk_hub_net_upg": 2.1, "walk_hub_euc": 1.5,
            "access_net_base": 7.1, "access_net_upg": 6.0, "access_euc": 4.1,
            "egress_net": 5.4, "egress_euc": 3.6,
        },
        "Laufental": {
            "H_trunk": 15.0, "H_feed": 15.0, "delta_iv": 4.6, "direct_share": 0.44,
            "base_iv_feed": 18.0, "base_iv_trunk": 15.0,
            "arr_mod": 12.2,
            "walk_hub_net_base": 4.2, "walk_hub_net_upg": 2.0, "walk_hub_euc": 1.5,
            "access_net_base": 6.4, "access_net_upg": 6.1, "access_euc": 4.0,
            "egress_net": 5.0, "egress_euc": 3.5,
        },
        "Wiesental": {
            "H_trunk": 15.0, "H_feed": 15.0, "delta_iv": 4.4, "direct_share": 0.48,
            "base_iv_feed": 13.0, "base_iv_trunk": 10.0,
            "arr_mod": 12.0,
            "walk_hub_net_base": 4.3, "walk_hub_net_upg": 2.2, "walk_hub_euc": 1.6,
            "access_net_base": 6.2, "access_net_upg": 5.7, "access_euc": 3.8,
            "egress_net": 4.8, "egress_euc": 3.3,
        },
        "Ergolz": {
            "H_trunk": 15.0, "H_feed": 15.0, "delta_iv": 5.4, "direct_share": 0.36,
            "base_iv_feed": 15.0, "base_iv_trunk": 12.0,
            "arr_mod": 3.2,  # baseline :03.2 + 4.5 = :07.7 (catches :15); upg -5.4 -> :57.8 + 4.5 = :02.3 (misses :00!)
            "walk_hub_net_base": 4.5, "walk_hub_net_upg": 4.5, "walk_hub_euc": 1.4,
            "access_net_base": 6.5, "access_net_upg": 6.5, "access_euc": 4.1,
            "egress_net": 5.1, "egress_euc": 3.5,
        },
        "Leimental": {
            "H_trunk": 10.0, "H_feed": 10.0, "delta_iv": 5.2, "direct_share": 0.34,
            "base_iv_feed": 13.0, "base_iv_trunk": 11.0,
            "arr_mod": 2.4,  # baseline :02.4 + 4.3 = :06.7 (catches :10); upg -5.2 -> :57.2 + 4.3 = :01.5 (misses :00!)
            "walk_hub_net_base": 4.3, "walk_hub_net_upg": 4.3, "walk_hub_euc": 1.3,
            "access_net_base": 6.0, "access_net_upg": 6.0, "access_euc": 3.7,
            "egress_net": 4.9, "egress_euc": 3.3,
        },
    }

    # Build 6 distinct neighborhoods per corridor (36 total) with organic small variations in walk & feeder offset
    takt_nodes = {}
    for c, tc in takt_cfg.items():
        n_nb = 6
        w_nb = rng.dirichlet(np.full(n_nb, 6.0))  # fixed published stop-catchment shares summing to 1.0
        nb_list = []
        for k in range(n_nb):
            # Keep every neighborhood safely inside its corridor's physical barrier regime (+/-0.35m jitter)
            u_arr = float(rng.uniform(-0.35, 0.35))
            u_wh_b = float(rng.uniform(-0.20, 0.20))
            u_wh_u = float(rng.uniform(-0.15, 0.15))
            u_wh_e = float(rng.uniform(-0.12, 0.12))
            u_ac_b = float(rng.uniform(-0.45, 0.45))
            u_ac_u = float(rng.uniform(-0.45, 0.45))
            u_ac_e = float(rng.uniform(-0.35, 0.35))
            u_eg_b = float(rng.uniform(-0.30, 0.30))
            u_eg_e = float(rng.uniform(-0.25, 0.25))
            wh_base = tc["walk_hub_net_base"] + u_wh_b
            ac_base = tc["access_net_base"] + u_ac_b
            if tc["walk_hub_net_upg"] < tc["walk_hub_net_base"]:
                dh = tc["walk_hub_net_base"] - tc["walk_hub_net_upg"]
                da = tc["access_net_base"] - tc["access_net_upg"]
                wh_upg = max(1.0, wh_base - dh + 0.25 * u_wh_u)
                ac_upg = max(1.5, ac_base - da + 0.20 * u_ac_u)
            else:
                wh_upg = wh_base
                ac_upg = ac_base
            nb_list.append({
                "weight": float(w_nb[k]),
                "arr_mod": tc["arr_mod"] + u_arr,
                "walk_hub_net_base": wh_base,
                "walk_hub_net_upg": wh_upg,
                "walk_hub_euc": tc["walk_hub_euc"] + u_wh_e,
                "access_net_base": ac_base,
                "access_net_upg": ac_upg,
                "access_euc": tc["access_euc"] + u_ac_e,
                "egress_net": tc["egress_net"] + u_eg_b,
                "egress_euc": tc["egress_euc"] + u_eg_e,
            })
        takt_nodes[c] = {"cfg": tc, "nb": nb_list}

    # Non-target Baseline 2026 Commuter Journey-Time Audit (180 baseline station-pair timings BEFORE any upgrade!)
    audit_obs = []
    for c in CORRIDORS:
        tc = takt_nodes[c]["cfg"]
        H = tc["H_trunk"]
        for nb in takt_nodes[c]["nb"]:
            for rep in range(5):  # 6 corridors x 6 neighborhoods x 5 morning-peak epochs = 180 baseline timings
                t0 = 15.0 * rep + float(rng.uniform(0.5, 12.0))
                # True baseline transfer journey time on exact Taktfahrplan + pedestrian barrier graph
                t_at_feed = t0 + nb["access_net_base"]
                # Feeder departs at t_dep_feed such that arrival at hub is on (m*H + arr_mod)
                dep_phase = (nb["arr_mod"] - tc["base_iv_feed"]) % H
                k_f = math.ceil((t_at_feed - dep_phase - 1e-9) / H)
                t_dep_f = k_f * H + dep_phase
                t_arr_h = t_dep_f + tc["base_iv_feed"]
                t_ready_tr = t_arr_h + nb["walk_hub_net_base"]
                k_tr = math.ceil((t_ready_tr - 1e-9) / H)
                t_dep_tr = k_tr * H
                t_total_true = (t_dep_tr + tc["base_iv_trunk"] + nb["egress_net"]) - t0
                t_obs = t_total_true + float(rng.normal(0.0, 0.32))  # ~0.32 min GPS/mystery-rider timing noise
                audit_obs.append((c, nb, t0, t_total_true, t_obs))

    # -------------------------------------------------------------------------
    # C. Unified Basel Grundbuch Cadastre & Swiss Handelsregister SPV Ownership Tree (Step 3)
    # -------------------------------------------------------------------------
    # Certified virgin Brooks-Lutz urban land-assembly holdout mechanism (SOLE parametric step!)
    beta_true = np.array([-0.05, 0.72, -1.10, 0.65, -1.85])
    a0_true, aw_true = 1900.0, 140.0

    def _gen_zone_parcels(zone_specs, is_historical):
        rows = []
        block_uid = 0
        for zname, n_blocks, k_ult_mu, k_ult_sd, spv_prob, small_share, far_mu in zone_specs:
            for _ in range(n_blocks):
                block_uid += 1
                n_p = int(rng.integers(5, 11))
                k_ult = int(np.clip(np.round(rng.normal(k_ult_mu, k_ult_sd)), 1, n_p))
                if k_ult == 1:
                    ult_ids = np.zeros(n_p, dtype=int)
                else:
                    base_ids = np.arange(k_ult)
                    extra = rng.integers(0, k_ult, size=n_p - k_ult)
                    ult_ids = np.concatenate([base_ids, extra])
                    rng.shuffle(ult_ids)
                raw_ids = []
                spv_counter = 0
                for u in ult_ids:
                    if rng.random() < spv_prob:
                        spv_counter += 1
                        raw_ids.append(f"CHE_{zname}_{block_uid}_SPV_{u}_{spv_counter}")
                    else:
                        raw_ids.append(f"CHE_{zname}_{block_uid}_PAR_{u}")
                k_raw = len(set(raw_ids))
                counts = np.bincount(ult_ids)
                hhi_ult = float(np.sum((counts / float(n_p)) ** 2))
                block_dist = float(np.clip(rng.uniform(110.0, 740.0), 80.0, 790.0))
                block_shock = float(rng.normal(0.0, 0.42)) if is_historical else 0.0

                for j in range(n_p):
                    is_small = rng.random() < small_share
                    if is_small:
                        lot_area = float(np.clip(rng.lognormal(math.log(1120.0), 0.34), 460.0, 2600.0))
                    else:
                        lot_area = float(np.clip(rng.lognormal(math.log(2550.0), 0.28), 1350.0, 4800.0))
                    zoned_far = float(np.clip(rng.normal(far_mu, 0.30), 1.4, 3.5))
                    util_ratio = float(rng.uniform(0.20, 0.54))
                    max_bgf = lot_area * zoned_far
                    existing_bgf = max_bgf * util_ratio
                    unused_bgf = max_bgf - existing_bgf
                    dist_m = float(np.clip(block_dist + rng.normal(0.0, 32.0), 65.0, 795.0))
                    bldg_age = float(np.clip(rng.normal(48.0, 14.0), 15.0, 88.0))
                    log_head = math.log(max(unused_bgf, 100.0) / (existing_bgf + 200.0))
                    s_need = float(_sigmoid((a0_true - lot_area) / aw_true))
                    lin = (
                        beta_true[0]
                        + beta_true[1] * log_head
                        + beta_true[2] * (dist_m / 1000.0)
                        + beta_true[3] * (bldg_age / 50.0)
                        + beta_true[4] * s_need * math.log(float(k_ult))
                    )
                    p_true = float(_sigmoid(lin))
                    p_real = float(_sigmoid(lin + (s_need * block_shock)))
                    redev = int(rng.random() < p_real) if is_historical else -1
                    rows.append((
                        zname, block_uid, int(ult_ids[j]), k_ult, k_raw, hhi_ult,
                        lot_area, existing_bgf, zoned_far, unused_bgf, dist_m, bldg_age,
                        log_head, s_need, p_true, redev,
                    ))
        return rows

    # 4 Historical 2016-2024 Basel Agglomerationsprogramm hub zones (~4,100 Grundbuch parcels)
    hist_specs = [
        ("Dreispitz",         142, 1.8, 1.1, 0.74, 0.76, 2.55),
        ("St_Johann_Bahnhof", 138, 2.5, 1.7, 0.60, 0.74, 2.40),
        ("Muttenz_Polyfeld",  134, 6.2, 2.4, 0.18, 0.78, 2.25),
        ("Pratteln_Bahnhof",  134, 7.2, 2.5, 0.14, 0.80, 2.30),
    ]
    hist_rows = _gen_zone_parcels(hist_specs, is_historical=True)

    # 6 Candidate 2027-2030 Basel Corridor Hub 800m Verdichtungszonen:
    # - Birstal, Rheinfelden, Laufental, Wiesental: consolidated industrial/rail-adjacent blocks behind Swiss SPV AGs!
    # - Ergolz, Leimental: heavily fragmented suburban small-parcel blocks (K_ult ~ 8.6-9.4)!
    cand_specs = [
        ("Birstal",     58, 1.3, 0.5, 0.84, 0.86, 2.50),
        ("Rheinfelden", 54, 1.4, 0.6, 0.80, 0.84, 2.45),
        ("Laufental",   62, 1.1, 0.4, 0.88, 0.90, 2.55),
        ("Wiesental",   38, 1.5, 0.6, 0.76, 0.82, 2.40),
        ("Ergolz",      54, 8.8, 1.5, 0.12, 0.88, 2.45),
        ("Leimental",   56, 9.4, 1.4, 0.10, 0.90, 2.50),
    ]
    cand_rows = _gen_zone_parcels(cand_specs, is_historical=False)

    def _to_arrays(rows):
        return {
            "zone": np.array([r[0] for r in rows]),
            "block": np.array([r[1] for r in rows], dtype=int),
            "ult_id": np.array([r[2] for r in rows], dtype=int),
            "k_ult": np.array([r[3] for r in rows], dtype=float),
            "k_raw": np.array([r[4] for r in rows], dtype=float),
            "hhi_ult": np.array([r[5] for r in rows], dtype=float),
            "lot_area": np.array([r[6] for r in rows], dtype=float),
            "existing_bgf": np.array([r[7] for r in rows], dtype=float),
            "zoned_far": np.array([r[8] for r in rows], dtype=float),
            "unused_bgf": np.array([r[9] for r in rows], dtype=float),
            "dist_m": np.array([r[10] for r in rows], dtype=float),
            "bldg_age": np.array([r[11] for r in rows], dtype=float),
            "log_head": np.array([r[12] for r in rows], dtype=float),
            "s_need": np.array([r[13] for r in rows], dtype=float),
            "p_true": np.array([r[14] for r in rows], dtype=float),
            "redev": np.array([r[15] for r in rows], dtype=float),
        }

    hist_p = _to_arrays(hist_rows)
    cand_p = _to_arrays(cand_rows)
    true_cofin = {}
    for c in CORRIDORS:
        mc = cand_p["zone"] == c
        true_cofin[c] = float(np.sum(cand_p["p_true"][mc] * cand_p["unused_bgf"][mc]) * MEHRWERTABGABE_CHF_SQM / 1.0e6)

    return {
        "seed": seed,
        "A_scr": A_scr,
        "T0": T0,
        "T_true": T_true,
        "O_2026": O_2026,
        "D_2026": D_2026,
        "S_true": S_true,
        "S_daily": S_daily,
        "S_obs_mean": S_obs_mean,
        "q_idx": q_idx,
        "true_trips": true_trips,
        "takt_nodes": takt_nodes,
        "audit_obs": audit_obs,
        "hist_p": hist_p,
        "cand_p": cand_p,
        "true_cofin": true_cofin,
        "beta_true": beta_true,
    }


# =============================================================================
# STEP 1: 3-WAY SCREENLINE-CONSTRAINED BIPROPORTIONAL OD RECONCILIATION (0-PARAM)
# =============================================================================

def _aggregate_corridor_core_trips(T_mat):
    out = {}
    for c in CORRIDORS:
        idx = [i for i, z in enumerate(ORIGIN_ZONES) if ZONE_TO_CORRIDOR[z] == c]
        out[c] = float(T_mat[idx, :][:, CORE_DEST_IDX].sum())
    return out


def _ipf_2way(T_init, O_tar, D_tar, max_iter=300, tol=1e-10):
    T = np.maximum(T_init.astype(float).copy(), 1e-9)
    for _ in range(max_iter):
        rs = T.sum(axis=1)
        T *= (O_tar / np.maximum(rs, 1e-12))[:, None]
        cs = T.sum(axis=0)
        T *= (D_tar / np.maximum(cs, 1e-12))[None, :]
        if max(np.max(np.abs(T.sum(axis=1) - O_tar)), np.max(np.abs(T.sum(axis=0) - D_tar))) < tol:
            break
    return T


def _ipf_3way_kl(T_init, O_tar, D_tar, A_scr, S_tar, relax=1.0, max_iter=3000, tol=1e-10):
    """Exact 3-way cyclic Bregman / Furness KL-IPF satisfying O, D, and all 6 screenlines S."""
    T = np.maximum(T_init.astype(float).copy(), 1e-9)
    n_scr = len(S_tar)
    for _ in range(max_iter):
        rs = T.sum(axis=1)
        T *= ((O_tar / np.maximum(rs, 1e-12)) ** relax)[:, None]
        cs = T.sum(axis=0)
        T *= ((D_tar / np.maximum(cs, 1e-12)) ** relax)[None, :]
        for m in range(n_scr):
            mask = A_scr[m] > 0.5
            sm = float(T[mask].sum())
            if sm > 1e-12:
                T[mask] *= (S_tar[m] / sm) ** relax
        err_o = float(np.max(np.abs(T.sum(axis=1) - O_tar)))
        err_d = float(np.max(np.abs(T.sum(axis=0) - D_tar)))
        err_s = float(np.max(np.abs(np.einsum("mij,ij->m", A_scr, T) - S_tar)))
        if max(err_o, err_d, err_s) < tol:
            break
    return T


def _build_od_constraints(n_i, n_j, O_tar, D_tar, A_scr, S_tar):
    rows_c, rhs = [], []
    for i in range(n_i):
        r = np.zeros((n_i, n_j)); r[i, :] = 1.0
        rows_c.append(r.ravel()); rhs.append(O_tar[i])
    for j in range(n_j - 1):
        r = np.zeros((n_i, n_j)); r[:, j] = 1.0
        rows_c.append(r.ravel()); rhs.append(D_tar[j])
    for m in range(len(S_tar)):
        rows_c.append(A_scr[m].ravel()); rhs.append(S_tar[m])
    return np.vstack(rows_c), np.array(rhs, dtype=float)


def _reconcile_chi2_gls(T_init, O_tar, D_tar, A_scr, S_tar):
    """Exact non-negative weighted GLS / Chi-square QP: min 0.5 sum (T - T0)^2 / T0 s.t. C t = b, T >= 0."""
    n_i, n_j = T_init.shape
    t0 = np.maximum(T_init.astype(float).ravel(), 1.0)
    C, b = _build_od_constraints(n_i, n_j, O_tar, D_tar, A_scr, S_tar)
    free = np.ones(len(t0), dtype=bool)
    t = t0.copy()
    for _ in range(30):
        Cf = C[:, free]
        wf = t0[free]
        rhs = b - Cf @ t0[free]
        M = (Cf * wf[None, :]) @ Cf.T
        lam = np.linalg.solve(M, rhs)
        t = np.zeros_like(t0)
        t[free] = t0[free] + wf * (Cf.T @ lam)
        neg = np.where(free & (t < -1e-10))[0]
        if len(neg) > 0:
            free[neg[np.argmin(t[neg])]] = False
            continue
        grad = (t - t0) / t0 - C.T @ lam
        viol = np.where((~free) & (grad < -1e-10))[0]
        if len(viol) > 0:
            free[viol[np.argmin(grad[viol])]] = True
            continue
        break
    return np.maximum(t, 0.0).reshape(n_i, n_j)


def _reconcile_hellinger(T_init, O_tar, D_tar, A_scr, S_tar):
    """Exact convex Minimum Hellinger-Distance reconciliation: min sum (sqrt(T) - sqrt(T0))^2 s.t. C t = b, T >= 0."""
    n_i, n_j = T_init.shape
    t0 = np.maximum(T_init.astype(float).ravel(), 1.0)
    s0 = np.sqrt(t0)
    C, b = _build_od_constraints(n_i, n_j, O_tar, D_tar, A_scr, S_tar)
    x_init = np.maximum(_ipf_3way_kl(T_init, O_tar, D_tar, A_scr, S_tar).ravel(), 1.0)
    scale = 1.0e3

    def obj(t):
        st = np.sqrt(np.maximum(t, 1e-9))
        d = st - s0
        return float(np.sum(d * d) / scale)

    def jac(t):
        st = np.sqrt(np.maximum(t, 1e-9))
        return (1.0 - s0 / st) / scale

    res = minimize(
        obj, x_init, jac=jac, method="SLSQP",
        bounds=[(1e-4, None)] * len(t0),
        constraints={"type": "eq", "fun": lambda t: (C @ t - b) / scale, "jac": lambda t: C / scale},
        options={"ftol": 1e-12, "maxiter": 400},
    )
    t_hat = np.maximum(res.x, 0.0) if res.success else np.maximum(x_init, 0.0)
    return t_hat.reshape(n_i, n_j)


def evaluate_step1_od(uni, mode="golden", **kw):
    """Reconcile 2026 morning-peak Basel Core commuter trips for all 6 corridors."""
    T0, O, D, A_scr = uni["T0"], uni["O_2026"], uni["D_2026"], uni["A_scr"]
    S_vec = kw.get("S_vec", uni["S_obs_mean"])

    if mode == "golden":
        T_hat = _ipf_3way_kl(T0, O, D, A_scr, S_vec, relax=kw.get("relax", 1.0))
    elif mode == "chi2_gls":
        T_hat = _reconcile_chi2_gls(T0, O, D, A_scr, S_vec)
    elif mode == "hellinger":
        T_hat = _reconcile_hellinger(T0, O, D, A_scr, S_vec)
    elif mode == "laplace_ipf":
        T_hat = _ipf_3way_kl(T0 + kw.get("add", 10.0), O, D, A_scr, S_vec)
    elif mode == "power_ipf":
        T_hat = _ipf_3way_kl(T0 ** kw.get("pwr", 0.94), O, D, A_scr, S_vec)
    elif mode == "reflex_2way_ipf":
        # Standard 2-way (O_i, D_j) Furness IPF -- matches O & D to 0.00%, ignores Rhine/Birs screenlines!
        T_hat = _ipf_2way(T0, O, D)
    elif mode == "direct_origin_growth":
        # Scales 2020 BFS OD rows purely by 2026 origin growth O_2026 / O_2020
        T_hat = T0 * (O / T0.sum(axis=1))[:, None]
    elif mode == "rigorous_2way_ipf":
        # Textbook 2-way Furness IPF with destination-constrained damping
        T_hat = _ipf_2way(T0, O, D)
    elif mode == "ofs_corridor_prorata_ratio":
        # One-fact shortcut: scales each corridor's 2-way IPF Core volume by its primary screenline ratio
        # S_m / S_m^(2way) WITHOUT joint 3-way (O, D, S) rebalancing (breaks O/D & conflates shared screenlines!)
        T2 = _ipf_2way(T0, O, D)
        S2 = np.einsum("mij,ij->m", A_scr, T2)
        ratios = S_vec / np.maximum(S2, 1.0)
        # Primary screenline map per corridor (shared screenlines distort Ergolz, Rheinfelden, Birstal, Laufental!)
        prim = {"Birstal": 0, "Laufental": 1, "Rheinfelden": 2, "Ergolz": 1, "Leimental": 3, "Wiesental": 4}
        base_trips = _aggregate_corridor_core_trips(T2)
        out = {c: base_trips[c] * float(ratios[prim[c]]) for c in CORRIDORS}
        # Compute screenline MAPE + origin breach on this broken shortcut
        return out, {"scr_mape": float(np.mean(np.abs(S2 - S_vec) / S_vec))}
    elif mode == "generous_screenline_only":
        # Over-corrected: over-extrapolates the 2-way-to-3-way screenline shift by 2.2x without
        # holding marginal (O, D) equilibrium (overshoots Wiesental's downward screenline shift!)
        T2 = _ipf_2way(T0, O, D)
        T3 = _ipf_3way_kl(T0, O, D, A_scr, S_vec)
        T_hat = np.maximum(T2 + 2.2 * (T3 - T2), 25.0)
    elif mode.startswith("cutoff_drop"):
        # Drops shared screenlines (keeping only dedicated S4 & S5) or drops small prior cells < C before 2-way IPF
        tag = mode.split("drop")[1]
        if tag == "shared":
            T_hat = _ipf_3way_kl(T0, O, D, A_scr[[3, 4]], S_vec[[3, 4]])
        else:
            cut_v = float(tag)
            T_sub = np.where(T0 >= cut_v, T0, 0.0)
            T_hat = _ipf_2way(T_sub, O, D)
    elif mode.startswith("hedge_"):
        alpha = float(mode.split("_")[1])
        T2 = _ipf_2way(T0, O, D)
        T_over, _ = evaluate_step1_od(uni, mode="generous_screenline_only")
        c2 = _aggregate_corridor_core_trips(T2)
        out = {c: (1.0 - alpha) * c2[c] + alpha * T_over[c] for c in CORRIDORS}
        return out, {"scr_mape": 0.14}
    else:
        raise ValueError(f"Unknown step1 mode: {mode}")

    S_hat = np.einsum("mij,ij->m", A_scr, T_hat)
    scr_mape = float(np.mean(np.abs(S_hat - S_vec) / S_vec))
    return _aggregate_corridor_core_trips(T_hat), {"scr_mape": scr_mape, "T_hat": T_hat}


# =============================================================================
# STEP 2: TIME-EXPANDED SWISS TAKTFAHRPLAN & PEDESTRIAN-BARRIER ROUTING (0-QUEUE!)
# =============================================================================

def _door_to_door_transfer_time(t0, arr_mod, iv_feed, iv_trunk, H_trunk, walk_acc, walk_hub, walk_egr,
                                safety_min=0.0):
    """Exact deterministic Taktfahrplan scheduled transfer door-to-door time (ZERO queues!)."""
    t_at_feed = t0 + walk_acc
    dep_phase = (arr_mod - iv_feed) % H_trunk
    k_f = math.ceil((t_at_feed - dep_phase - 1e-9) / H_trunk)
    t_dep_f = k_f * H_trunk + dep_phase
    t_arr_h = t_dep_f + iv_feed
    t_ready_tr = t_arr_h + walk_hub + safety_min
    k_tr = math.ceil((t_ready_tr - 1e-9) / H_trunk)
    t_dep_tr = k_tr * H_trunk
    return (t_dep_tr + iv_trunk + walk_egr) - t0


def evaluate_step2_taktfahrplan(uni, mode="golden", **kw):
    """Evaluate mean door-to-door scheduled travel-time saving (min/trip) -- ZERO queues, ZERO OS-49."""
    step_min = kw.get("step_min", 1.0)
    t_start = kw.get("t_start", 0.0)
    t_end = kw.get("t_end", 90.0)
    walk_scale = kw.get("walk_scale", 1.0)  # speed sensitivity (e.g., 4.3 vs 4.5 vs 4.7 km/h)
    safety_min = kw.get("safety_min", 0.0)
    epochs = np.arange(t_start, t_end, step_min)

    out = {}
    for c in CORRIDORS:
        tn = uni["takt_nodes"][c]
        tc = tn["cfg"]
        H = tc["H_trunk"]
        d_iv = tc["delta_iv"]
        d_sh = tc["direct_share"]
        iv_f = tc["base_iv_feed"]
        iv_t = tc["base_iv_trunk"]

        if mode == "golden":
            # Exact time-expanded Taktfahrplan shortest-path + physical Rhine/Birs/SBB pedestrian barrier graph
            tot_save = 0.0
            for nb in tn["nb"]:
                acc_b = nb["access_net_base"] * walk_scale
                acc_u = nb["access_net_upg"] * walk_scale
                wh_b = nb["walk_hub_net_base"] * walk_scale
                wh_u = nb["walk_hub_net_upg"] * walk_scale
                egr = nb["egress_net"] * walk_scale
                am_b = nb["arr_mod"]
                am_u = am_b - d_iv
                # Direct single-seat riders: save exact line-haul delta_iv + access barrier improvement
                save_direct = d_iv + (acc_b - acc_u)
                # Transfer riders: exact scheduled Taktfahrplan arrival difference across morning-peak epochs
                # Notice: feeder departure time shifts along with feeder runtime reduction (arr_mod -> arr_mod - d_iv)
                diffs = []
                for t0 in epochs:
                    tb = _door_to_door_transfer_time(t0, am_b, iv_f, iv_t, H, acc_b, wh_b, egr, safety_min)
                    tu = _door_to_door_transfer_time(t0, am_u, iv_f - d_iv, iv_t, H, acc_u, wh_u, egr, safety_min)
                    diffs.append(tb - tu)
                save_xfer = float(np.mean(diffs))
                tot_save += nb["weight"] * (d_sh * save_direct + (1.0 - d_sh) * save_xfer)
            out[c] = tot_save
        elif mode == "reflex_linehaul":
            # Direct/Reflex: nominal line-haul runtime reduction only (ignores Taktfahrplan pulses & barrier walks)
            out[c] = d_iv
        elif mode == "rigorous_freq_dijkstra_euc":
            # Textbook frequency-based IVT + H/2 Dijkstra + Euclidean straight-line walk access:
            # H/2 is unchanged when H_trunk is unchanged, and Euclidean distance sees ZERO underpass barrier gain!
            out[c] = d_iv
        elif mode == "ofs_taktfahrplan_euclidean":
            # One-fact shortcut: runs exact time-expanded Taktfahrplan routing on transit legs ONLY,
            # substituting straight-line Euclidean walk times instead of pedestrian_network_edges.csv!
            tot_save = 0.0
            for nb in tn["nb"]:
                acc_e = nb["access_euc"]
                wh_e = nb["walk_hub_euc"]
                egr_e = nb["egress_euc"]
                am_b = nb["arr_mod"]
                am_u = am_b - d_iv
                diffs = []
                for t0 in epochs:
                    tb = _door_to_door_transfer_time(t0, am_b, iv_f, iv_t, H, acc_e, wh_e, egr_e, 0.0)
                    tu = _door_to_door_transfer_time(t0, am_u, iv_f - d_iv, iv_t, H, acc_e, wh_e, egr_e, 0.0)
                    diffs.append(tb - tu)
                tot_save += nb["weight"] * (d_sh * d_iv + (1.0 - d_sh) * float(np.mean(diffs)))
            out[c] = tot_save
        elif mode == "generous_full_pulse_credit":
            # Over-corrected: assumes every corridor's transfer leg gains a full half-to-full pulse jump (+0.55*H)
            out[c] = d_iv + (1.0 - d_sh) * (0.55 * H)
        elif mode.startswith("cutoff_walk"):
            # Caps transfer walk penalty at W_cap min (ignoring long barrier detours > W_cap!)
            w_cap = float(mode.split("walk")[1])
            tot_save = 0.0
            for nb in tn["nb"]:
                acc_b = min(nb["access_net_base"], w_cap + 2.0)
                acc_u = min(nb["access_net_upg"], w_cap + 2.0)
                wh_b = min(nb["walk_hub_net_base"], w_cap)
                wh_u = min(nb["walk_hub_net_upg"], w_cap)
                egr = nb["egress_net"]
                am_b = nb["arr_mod"]
                am_u = am_b - d_iv
                diffs = []
                for t0 in epochs:
                    tb = _door_to_door_transfer_time(t0, am_b, iv_f, iv_t, H, acc_b, wh_b, egr, 0.0)
                    tu = _door_to_door_transfer_time(t0, am_u, iv_f - d_iv, iv_t, H, acc_u, wh_u, egr, 0.0)
                    diffs.append(tb - tu)
                tot_save += nb["weight"] * (d_sh * (d_iv + acc_b - acc_u) + (1.0 - d_sh) * float(np.mean(diffs)))
            out[c] = tot_save
        elif mode.startswith("hedge_"):
            alpha = float(mode.split("_")[1])
            g_over, _ = evaluate_step2_taktfahrplan(uni, mode="generous_full_pulse_credit")
            out[c] = (1.0 - alpha) * d_iv + alpha * g_over[c]
        else:
            raise ValueError(f"Unknown step2 mode: {mode}")

    # Non-target Baseline 2026 Audit RMSE (180 observed 2026 baseline station-pair timings -- BEFORE any upgrade!)
    audit_rmse = {}
    if mode == "golden":
        err_g, err_rig, err_ofs = [], [], []
        for c, nb, t0, t_true, t_obs in uni["audit_obs"]:
            tc = uni["takt_nodes"][c]["cfg"]
            H = tc["H_trunk"]
            iv_f, iv_t = tc["base_iv_feed"], tc["base_iv_trunk"]
            pred_g = _door_to_door_transfer_time(t0, nb["arr_mod"], iv_f, iv_t, H,
                                                 nb["access_net_base"], nb["walk_hub_net_base"], nb["egress_net"])
            # Rigorous frequency-based IVT + H/2 + Euclidean walk (ignores exact Taktfahrplan & barriers!)
            pred_rig = nb["access_euc"] + 0.5 * H + iv_f + nb["walk_hub_euc"] + 0.5 * H + iv_t + nb["egress_euc"]
            # OFS: Time-expanded Taktfahrplan with Euclidean walks
            pred_ofs = _door_to_door_transfer_time(t0, nb["arr_mod"], iv_f, iv_t, H,
                                                   nb["access_euc"], nb["walk_hub_euc"], nb["egress_euc"])
            err_g.append((pred_g - t_obs) ** 2)
            err_rig.append((pred_rig - t_obs) ** 2)
            err_ofs.append((pred_ofs - t_obs) ** 2)
        audit_rmse = {
            "golden": float(math.sqrt(np.mean(err_g))),
            "rigorous_freq_euc": float(math.sqrt(np.mean(err_rig))),
            "ofs_takt_euc": float(math.sqrt(np.mean(err_ofs))),
        }

    return out, {"audit_rmse": audit_rmse}


# =============================================================================
# STEP 3: BASEL GRUNDBUCH BLOCK ASSEMBLY & HANDELSREGISTER SPV HOLDOUT MLE
# =============================================================================

def _fit_logistic_mle(X, y, link="logit", l2=1e-6):
    n, p = X.shape

    def _prob(eta):
        eta = np.clip(eta, -25.0, 25.0)
        if link == "logit":
            return 1.0 / (1.0 + np.exp(-eta))
        elif link == "probit":
            from scipy.special import ndtr
            return np.clip(ndtr(eta), 1e-12, 1.0 - 1e-12)
        elif link == "cloglog":
            return np.clip(1.0 - np.exp(-np.exp(np.clip(eta, -25.0, 4.0))), 1e-12, 1.0 - 1e-12)
        raise ValueError(link)

    def nll(b):
        pr = np.clip(_prob(X @ b), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr)) + 0.5 * l2 * np.dot(b, b))

    def grad(b):
        eta = np.clip(X @ b, -25.0, 25.0)
        pr = _prob(eta)
        if link == "logit":
            return X.T @ (pr - y) + l2 * b
        g = np.zeros(p)
        eps = 1e-6
        for j in range(p):
            e = np.zeros(p); e[j] = eps
            g[j] = (nll(b + e) - nll(b - e)) / (2.0 * eps)
        return g

    res = minimize(nll, np.zeros(p), jac=grad, method="BFGS", options={"gtol": 1e-9})
    b_hat = res.x
    if link == "logit":
        pr = _prob(X @ b_hat)
        H = (X.T * (pr * (1.0 - pr))) @ X + l2 * np.eye(p)
        eig = np.linalg.eigvalsh(H)
        cond = float(eig[-1] / max(eig[0], 1e-12))
    else:
        cond = 1.0
    return b_hat, cond, _prob


def _fit_joint_sigmoid_mle(hp_arr, mask=None, do_multistart=True, aw_k=0.14, k_col="k_ult"):
    """Jointly estimate [b0, b1, b2, b3, gamma, a0_k] with exact analytic gradient & 6-start check."""
    m = np.ones(len(hp_arr["redev"]), dtype=bool) if mask is None else mask
    lh = hp_arr["log_head"][m]
    dk = hp_arr["dist_m"][m] / 1000.0
    ag = hp_arr["bldg_age"][m] / 50.0
    la_k = hp_arr["lot_area"][m] / 1000.0
    lk = np.log(hp_arr[k_col][m])
    y = hp_arr["redev"][m]

    def nll_and_grad(th):
        b0, b1, b2, b3, gam, a0_k = th
        s = _sigmoid((a0_k - la_k) / aw_k)
        eta = b0 + b1 * lh + b2 * dk + b3 * ag + gam * s * lk
        pr = np.clip(_sigmoid(eta), 1e-12, 1.0 - 1e-12)
        val = float(-np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr)) + 1e-5 * np.dot(th, th))
        diff = pr - y
        ds_da0 = s * (1.0 - s) / aw_k
        g = np.array([
            np.sum(diff),
            np.dot(diff, lh),
            np.dot(diff, dk),
            np.dot(diff, ag),
            np.dot(diff, s * lk),
            np.dot(diff, gam * lk * ds_da0),
        ]) + 2e-5 * th
        return val, g

    starts = [
        np.array([0.0, 0.5, -0.5, 0.5, -1.0, 1.8]),
        np.array([-0.5, 1.0, -1.5, 0.2, -2.0, 2.2]),
        np.array([0.4, 0.2, -0.8, 1.0, -0.6, 1.5]),
        np.array([-0.2, 0.8, -1.2, 0.7, -1.5, 2.0]),
        np.array([0.2, 0.4, -0.3, 0.3, -1.2, 1.7]),
        np.array([-0.8, 1.2, -1.8, 0.9, -1.8, 2.4]),
    ] if do_multistart else [np.array([-0.05, 0.70, -1.05, 0.65, -1.80, 1.90])]

    sols = []
    for st in starts:
        r = minimize(nll_and_grad, st, jac=True, method="BFGS", options={"gtol": 1e-8})
        sols.append((r.fun, r.x))
    sols.sort(key=lambda z: z[0])
    best_th = sols[0][1]
    max_diff = float(max(np.max(np.abs(s[1] - best_th)) for s in sols))

    p = len(best_th)
    H = np.zeros((p, p))
    eps = 1e-5
    for i in range(p):
        ei = np.zeros(p); ei[i] = eps
        _, gp = nll_and_grad(best_th + ei)
        _, gm = nll_and_grad(best_th - ei)
        H[:, i] = (gp - gm) / (2.0 * eps)
    H = 0.5 * (H + H.T)
    eig = np.linalg.eigvalsh(H)
    cond = float(eig[-1] / max(eig[0], 1e-12)) if eig[0] > 0 else float("inf")
    return best_th, cond, max_diff


def evaluate_step3_cofin(uni, mode="golden", hist_mask=None, a_cut=1900.0, link="logit", do_multistart=False, aw_k=0.14):
    """Estimate expected 2027-2030 RPG Art. 5 Mehrwertabgabe co-financing (MCHF) per corridor."""
    hp = uni["hist_p"]
    cp = uni["cand_p"]
    m = np.ones(len(hp["redev"]), dtype=bool) if hist_mask is None else hist_mask
    y = hp["redev"][m]

    def _design(arr, spec, mask=None):
        mm = np.ones(len(arr["lot_area"]), dtype=bool) if mask is None else mask
        ones = np.ones(int(mm.sum()))
        lh = arr["log_head"][mm]
        dk = arr["dist_m"][mm] / 1000.0
        ag = arr["bldg_age"][mm] / 50.0
        la = arr["lot_area"][mm]
        if spec == "golden_step":
            small = (la < a_cut).astype(float)
            return np.column_stack([ones, lh, dk, ag, small * np.log(arr["k_ult"][mm])])
        elif spec == "golden_hinge":
            defic = np.clip((a_cut + 220.0 - la) / 440.0, 0.0, 1.0)
            return np.column_stack([ones, lh, dk, ag, defic * np.log(arr["k_ult"][mm])])
        elif spec == "golden_hhi":
            s_w = _sigmoid((a_cut - la) / (aw_k * 1000.0))
            return np.column_stack([ones, lh, dk, ag, s_w * (1.0 - arr["hhi_ult"][mm]), s_w * np.log(arr["k_ult"][mm])])
        elif spec == "golden_spline_area":
            s1 = (la < 1500.0).astype(float)
            s2 = ((la >= 1500.0) & (la < 2050.0)).astype(float)
            return np.column_stack([ones, lh, dk, ag, np.log(la / 1000.0), s1 * np.log(arr["k_ult"][mm]), s2 * np.log(arr["k_ult"][mm])])
        elif spec == "parcel_only_rigorous":
            la_k = la / 1000.0
            return np.column_stack([
                ones, lh, dk, dk ** 2, ag, la_k, np.log(la_k), (la < 1900.0).astype(float),
                arr["zoned_far"][mm], np.log(arr["unused_bgf"][mm] + 100.0),
            ])
        elif spec == "ofs_raw_k":
            small = (la < a_cut).astype(float)
            return np.column_stack([ones, lh, dk, ag, small * np.log(arr["k_raw"][mm])])
        raise ValueError(spec)

    info = {}
    if mode in ("golden", "ofs_raw_k"):
        kc = "k_ult" if mode == "golden" else "k_raw"
        th, cond, mdiff = _fit_joint_sigmoid_mle(hp, mask=m, do_multistart=do_multistart, aw_k=aw_k, k_col=kc)
        info["cond"] = cond
        info["multistart_max_diff"] = mdiff
        info["a0_hat"] = float(th[5] * 1000.0)
        info["gamma_hat"] = float(th[4])
        def _pred(arr):
            s = _sigmoid((th[5] * 1000.0 - arr["lot_area"]) / (aw_k * 1000.0))
            eta = th[0] + th[1] * arr["log_head"] + th[2] * (arr["dist_m"] / 1000.0) + th[3] * (arr["bldg_age"] / 50.0) + th[4] * s * np.log(arr[kc])
            return _sigmoid(eta)
        p_cand = _pred(cp)
        p_hist = _pred(hp)
    elif mode in ("golden_step", "golden_hinge", "golden_hhi", "golden_spline_area", "parcel_only_rigorous"):
        Xh = _design(hp, mode, mask=m)
        b_hat, cond, prob_fn = _fit_logistic_mle(Xh, y, link=link)
        info["cond"] = cond
        p_cand = prob_fn(_design(cp, mode) @ b_hat)
        p_hist = prob_fn(_design(hp, mode) @ b_hat)
    elif mode == "reflex_zoned_rate":
        agg_rate = float(np.sum(hp["redev"][m] * hp["unused_bgf"][m]) / np.sum(hp["unused_bgf"][m]))
        p_cand = np.full(len(cp["lot_area"]), agg_rate)
        p_hist = np.full(len(hp["lot_area"]), agg_rate)
    elif mode == "direct_size_band":
        r_sm = float(hp["redev"][m & (hp["lot_area"] < 1800.0)].mean())
        r_lg = float(hp["redev"][m & (hp["lot_area"] >= 1800.0)].mean())
        p_cand = np.where(cp["lot_area"] < 1800.0, r_sm, r_lg)
        p_hist = np.where(hp["lot_area"] < 1800.0, r_sm, r_lg)
    elif mode == "generous_standalone_only":
        r_lg = float(hp["redev"][m & (hp["lot_area"] >= 2000.0)].mean())
        p_cand = np.where(cp["lot_area"] >= 2000.0, r_lg, 0.0)
        p_hist = np.where(hp["lot_area"] >= 2000.0, r_lg, 0.0)
    elif mode.startswith("cutoff_k"):
        c_cap = float(mode.split("_k")[1])
        r_all = float(hp["redev"][m].mean())
        p_cand = np.where(cp["k_ult"] <= c_cap, r_all, 0.0)
        p_hist = np.where(hp["k_ult"] <= c_cap, r_all, 0.0)
    elif mode.startswith("hedge_"):
        alpha = float(mode.split("_")[1])
        agg_rate = float(np.sum(hp["redev"][m] * hp["unused_bgf"][m]) / np.sum(hp["unused_bgf"][m]))
        r_lg = float(hp["redev"][m & (hp["lot_area"] >= 2000.0)].mean())
        p_stand = np.where(cp["lot_area"] >= 2000.0, r_lg, 0.0)
        p_cand = (1.0 - alpha) * agg_rate + alpha * p_stand
        p_hist = (1.0 - alpha) * agg_rate + alpha * np.where(hp["lot_area"] >= 2000.0, r_lg, 0.0)
    else:
        raise ValueError(f"Unknown step3 mode: {mode}")

    out = {}
    for c in CORRIDORS:
        mc = cp["zone"] == c
        out[c] = float(np.sum(p_cand[mc] * cp["unused_bgf"][mc]) * MEHRWERTABGABE_CHF_SQM / 1.0e6)

    m_spv1 = (hp["lot_area"] < 1600.0) & (hp["k_raw"] >= 3) & (hp["k_ult"] == 1)
    m_frag = (hp["lot_area"] < 1600.0) & (hp["k_raw"] >= 3) & (hp["k_ult"] >= 5)
    info["spv_vs_frag_obs_gap"] = float(hp["redev"][m_spv1].mean() - hp["redev"][m_frag].mean())
    info["spv_vs_frag_pred_gap"] = float(p_hist[m_spv1].mean() - p_hist[m_frag].mean())
    return out, info


# =============================================================================
# BUILD FULL CORELIB SPEC + BINDING KNAPSACK & CARTESIAN AUDIT
# =============================================================================

def build_spec(seed=PRIMARY_SEED, run_cartesian=True):
    uni = build_basel_universe(seed=seed)

    truth_s1 = dict(uni["true_trips"])
    gold_s1, gold_s1_info = evaluate_step1_od(uni, mode="golden")
    gold_s2, gold_s2_info = evaluate_step2_taktfahrplan(uni, mode="golden")
    gold_s3, gold_s3_info = evaluate_step3_cofin(uni, mode="golden", do_multistart=True)
    truth_s2 = dict(gold_s2)
    truth_s3 = dict(uni["true_cofin"])

    truth_bcr = compute_all_bcrs(truth_s1, truth_s2, truth_s3)
    gold_bcr = compute_all_bcrs(gold_s1, gold_s2, gold_s3)
    gold_knap = solve_phased_knapsack(gold_s1, gold_s2, gold_s3)
    truth_knap = solve_phased_knapsack(truth_s1, truth_s2, truth_s3)

    # -------------------------------------------------------------------------
    # 12 Defensible Methodological Variants Per Independent Step (ZERO regression in S1 & S2!)
    # -------------------------------------------------------------------------
    Sd = uni["S_daily"]
    qi = uni["q_idx"]
    # 95%-trimmed weekday screenline mean
    tot_d = Sd.sum(axis=1)
    m_trim = (tot_d >= np.percentile(tot_d, 2.5)) & (tot_d <= np.percentile(tot_d, 97.5))
    s1_variants = [
        evaluate_step1_od(uni, mode="golden")[0],
        evaluate_step1_od(uni, mode="chi2_gls")[0],
        evaluate_step1_od(uni, mode="hellinger")[0],
        evaluate_step1_od(uni, mode="golden", relax=0.65)[0],
        evaluate_step1_od(uni, mode="laplace_ipf", add=8.0)[0],
        evaluate_step1_od(uni, mode="power_ipf", pwr=0.95)[0],
        evaluate_step1_od(uni, mode="power_ipf", pwr=1.05)[0],
        evaluate_step1_od(uni, mode="golden", S_vec=Sd[:107].mean(axis=0))[0],
        evaluate_step1_od(uni, mode="golden", S_vec=Sd[107:].mean(axis=0))[0],
        evaluate_step1_od(uni, mode="golden", S_vec=Sd[qi <= 3].mean(axis=0))[0],
        evaluate_step1_od(uni, mode="golden", S_vec=Sd[qi >= 2].mean(axis=0))[0],
        evaluate_step1_od(uni, mode="golden", S_vec=Sd[m_trim].mean(axis=0))[0],
    ]

    # Step 2 variants (12 defensible Taktfahrplan + pedestrian-barrier routing choices, ZERO queues!)
    s2_variants = [
        evaluate_step2_taktfahrplan(uni, mode="golden", step_min=1.0)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", step_min=0.5)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", step_min=2.0)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", step_min=2.5)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", t_start=15.0, t_end=75.0)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", t_start=0.0, t_end=120.0)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", walk_scale=0.96)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", walk_scale=1.04)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", safety_min=0.20)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", safety_min=0.40)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", walk_scale=0.98, safety_min=0.25)[0],
        evaluate_step2_taktfahrplan(uni, mode="golden", walk_scale=1.02, step_min=1.5)[0],
    ]

    # Step 3 variants (12 defensible Grundbuch block-assembly specs)
    hp_blk = uni["hist_p"]["block"]
    a0_est = gold_s3_info["a0_hat"]
    s3_variants = [
        evaluate_step3_cofin(uni, mode="golden", aw_k=0.14)[0],
        evaluate_step3_cofin(uni, mode="golden", aw_k=0.10)[0],
        evaluate_step3_cofin(uni, mode="golden", aw_k=0.20)[0],
        evaluate_step3_cofin(uni, mode="golden_step", a_cut=a0_est)[0],
        evaluate_step3_cofin(uni, mode="golden_step", a_cut=a0_est, link="probit")[0],
        evaluate_step3_cofin(uni, mode="golden_step", a_cut=a0_est, link="cloglog")[0],
        evaluate_step3_cofin(uni, mode="golden_hinge", a_cut=a0_est)[0],
        evaluate_step3_cofin(uni, mode="golden_hhi", a_cut=a0_est)[0],
        evaluate_step3_cofin(uni, mode="golden_spline_area")[0],
        evaluate_step3_cofin(uni, mode="golden", hist_mask=((hp_blk % 5) != 0))[0],
        evaluate_step3_cofin(uni, mode="golden", hist_mask=((hp_blk % 5) != 1))[0],
        evaluate_step3_cofin(uni, mode="golden", hist_mask=((hp_blk % 5) != 2))[0],
    ]

    bcr_family = {c: [] for c in CORRIDORS}
    for i in range(12):
        bi = compute_all_bcrs(s1_variants[i], s2_variants[i], s3_variants[i])
        for c in CORRIDORS:
            bcr_family[c].append(bi[c])

    # Full 12x12x12 = 1,728 Cartesian sweep on BOTH BCR viability AND exact binding 0-1 integer knapsack schedule!
    gold_sched = (gold_knap["phase1"], gold_knap["phase2"], gold_knap["defer"])
    cart_knap_flips = 0
    cart_nonbinding = 0
    cart_total = 0
    if run_cartesian:
        for v1, v2, v3 in itertools.product(s1_variants, s2_variants, s3_variants):
            cart_total += 1
            kn = solve_phased_knapsack(v1, v2, v3)
            if (kn["phase1"], kn["phase2"], kn["defer"]) != gold_sched:
                cart_knap_flips += 1
            if not kn["p1_binds"]:
                cart_nonbinding += 1

    # Hurried, Direct, Rigorous, Over-corrected, OFS
    h_s1, h_s1_info = evaluate_step1_od(uni, mode="reflex_2way_ipf")
    h_s2, _ = evaluate_step2_taktfahrplan(uni, mode="reflex_linehaul")
    h_s3, _ = evaluate_step3_cofin(uni, mode="reflex_zoned_rate")

    dir_s1, dir_s1_info = evaluate_step1_od(uni, mode="direct_origin_growth")
    dir_s2, _ = evaluate_step2_taktfahrplan(uni, mode="reflex_linehaul")
    dir_s3, _ = evaluate_step3_cofin(uni, mode="direct_size_band")

    rig_s1, rig_s1_info = evaluate_step1_od(uni, mode="rigorous_2way_ipf")
    rig_s2, _ = evaluate_step2_taktfahrplan(uni, mode="rigorous_freq_dijkstra_euc")
    rig_s3, rig_s3_info = evaluate_step3_cofin(uni, mode="parcel_only_rigorous")

    over_s1, _ = evaluate_step1_od(uni, mode="generous_screenline_only")
    over_s2, _ = evaluate_step2_taktfahrplan(uni, mode="generous_full_pulse_credit")
    over_s3, _ = evaluate_step3_cofin(uni, mode="generous_standalone_only")

    ofs_s1, _ = evaluate_step1_od(uni, mode="ofs_corridor_prorata_ratio")
    ofs_s2, _ = evaluate_step2_taktfahrplan(uni, mode="ofs_taktfahrplan_euclidean")
    ofs_s3, ofs_s3_info = evaluate_step3_cofin(uni, mode="ofs_raw_k")

    # Run routes + sweeps
    gen_bcr = compute_all_bcrs(over_s1, over_s2, over_s3)
    hedge_s1, _ = evaluate_step1_od(uni, mode="hedge_0.50")
    hedge_s2, _ = evaluate_step2_taktfahrplan(uni, mode="hedge_0.50")
    hedge_s3, _ = evaluate_step3_cofin(uni, mode="hedge_0.50")
    hedge_bcr = compute_all_bcrs(hedge_s1, hedge_s2, hedge_s3)

    cut_s1, _ = evaluate_step1_od(uni, mode="cutoff_dropshared")
    cut_s2, _ = evaluate_step2_taktfahrplan(uni, mode="cutoff_walk2.0")
    cut_s3, _ = evaluate_step3_cofin(uni, mode="cutoff_k3")
    cut_bcr = compute_all_bcrs(cut_s1, cut_s2, cut_s3)

    run_routes = {
        "generous": gen_bcr,
        "calibrated": {"none": "No shipped file directly observes 2026 true corridor-to-Core OD flows, counterfactual upgraded door-to-door journey times, or 2027-2030 redevelopment yields; every step is verified strictly through non-target baseline operational checks."},
        "hedge": hedge_bcr,
        "cutoff": cut_bcr,
    }
    for cv in ("300", "500", "700"):
        cs1, _ = evaluate_step1_od(uni, mode=f"cutoff_drop{cv}")
        run_routes[f"cutoff:s1_cell{cv}"] = compute_all_bcrs(cs1, cut_s2, cut_s3)
    for wc in (1.5, 2.5, 3.0):
        cs2, _ = evaluate_step2_taktfahrplan(uni, mode=f"cutoff_walk{wc:.1f}")
        run_routes[f"cutoff:s2_w{wc:.1f}"] = compute_all_bcrs(cut_s1, cs2, cut_s3)
    for kc in (2, 4, 5):
        cs3, _ = evaluate_step3_cofin(uni, mode=f"cutoff_k{kc}")
        run_routes[f"cutoff:s3_k{kc}"] = compute_all_bcrs(cut_s1, cut_s2, cs3)
    for ah in (0.25, 0.75):
        hs1, _ = evaluate_step1_od(uni, mode=f"hedge_{ah:.2f}")
        hs2, _ = evaluate_step2_taktfahrplan(uni, mode=f"hedge_{ah:.2f}")
        hs3, _ = evaluate_step3_cofin(uni, mode=f"hedge_{ah:.2f}")
        run_routes[f"hedge:{int(ah*100)}pct"] = compute_all_bcrs(hs1, hs2, hs3)

    lat = {
        "S1":       compute_all_bcrs(h_s1,    gold_s2, gold_s3),
        "S2":       compute_all_bcrs(gold_s1, h_s2,    gold_s3),
        "S3":       compute_all_bcrs(gold_s1, gold_s2, h_s3),
        "S1+S2":    compute_all_bcrs(h_s1,    h_s2,    gold_s3),
        "S1+S3":    compute_all_bcrs(h_s1,    gold_s2, h_s3),
        "S2+S3":    compute_all_bcrs(gold_s1, h_s2,    h_s3),
        "S1+S2+S3": compute_all_bcrs(h_s1,    h_s2,    h_s3),
    }

    # Verify exact binding 0-1 integer knapsack ALSO flips on every single-step drop, 2-step drop, OFS, & run route!
    knap_checks = {
        "S1_drop": solve_phased_knapsack(h_s1, gold_s2, gold_s3),
        "S2_drop": solve_phased_knapsack(gold_s1, h_s2, gold_s3),
        "S3_drop": solve_phased_knapsack(gold_s1, gold_s2, h_s3),
        "S1_over": solve_phased_knapsack(over_s1, gold_s2, gold_s3),
        "S2_over": solve_phased_knapsack(gold_s1, over_s2, gold_s3),
        "S3_over": solve_phased_knapsack(gold_s1, gold_s2, over_s3),
        "S1_ofs":  solve_phased_knapsack(ofs_s1, gold_s2, gold_s3),
        "S2_ofs":  solve_phased_knapsack(gold_s1, ofs_s2, gold_s3),
        "S3_ofs":  solve_phased_knapsack(gold_s1, gold_s2, ofs_s3),
        "reflex":  solve_phased_knapsack(h_s1, h_s2, h_s3),
        "rigorous": solve_phased_knapsack(rig_s1, rig_s2, rig_s3),
        "direct":  solve_phased_knapsack(dir_s1, dir_s2, dir_s3),
    }

    dir_bcr = compute_all_bcrs(dir_s1, dir_s2, dir_s3)
    rig_bcr = compute_all_bcrs(rig_s1, rig_s2, rig_s3)

    members = {}
    for c in CORRIDORS:
        members[c] = {
            "lines": list(BCR_LINES),
            "truth": truth_bcr[c],
            "golden": gold_bcr[c],
            "family": bcr_family[c],
            "routes": {"direct": dir_bcr[c], "rigorous": rig_bcr[c]},
        }

    def _s1_fig(fid, corr):
        return {
            "id": fid, "step": "Step1", "weight": 1.0,
            "golden": gold_s1[corr],
            "family": [v[corr] for v in s1_variants],
            "lattice": {
                "S1": h_s1[corr], "S2": gold_s1[corr], "S3": gold_s1[corr],
                "S1+S2": h_s1[corr], "S1+S3": h_s1[corr], "S2+S3": gold_s1[corr],
                "S1+S2+S3": h_s1[corr],
            },
            "routes": {
                "direct": dir_s1[corr], "rigorous": rig_s1[corr],
                "generous": over_s1[corr], "hedge": hedge_s1[corr], "cutoff": cut_s1[corr],
            },
        }

    def _s2_fig(fid, corr):
        return {
            "id": fid, "step": "Step2", "weight": 1.0,
            "golden": gold_s2[corr],
            "family": [v[corr] for v in s2_variants],
            "lattice": {
                "S1": gold_s2[corr], "S2": h_s2[corr], "S3": gold_s2[corr],
                "S1+S2": h_s2[corr], "S1+S3": gold_s2[corr], "S2+S3": h_s2[corr],
                "S1+S2+S3": h_s2[corr],
            },
            "routes": {
                "direct": dir_s2[corr], "rigorous": rig_s2[corr],
                "generous": over_s2[corr], "hedge": hedge_s2[corr], "cutoff": cut_s2[corr],
            },
        }

    def _s3_fig(fid, corr):
        return {
            "id": fid, "step": "Step3", "weight": 1.0,
            "golden": gold_s3[corr],
            "family": [v[corr] for v in s3_variants],
            "lattice": {
                "S1": gold_s3[corr], "S2": gold_s3[corr], "S3": h_s3[corr],
                "S1+S2": gold_s3[corr], "S1+S3": h_s3[corr], "S2+S3": h_s3[corr],
                "S1+S2+S3": h_s3[corr],
            },
            "routes": {
                "direct": dir_s3[corr], "rigorous": rig_s3[corr],
                "generous": over_s3[corr], "hedge": hedge_s3[corr], "cutoff": cut_s3[corr],
            },
        }

    figures = [
        _s1_fig("F1a_Rheinfelden_trips", "Rheinfelden"),
        _s1_fig("F1b_Ergolz_trips", "Ergolz"),
        _s1_fig("F1c_Leimental_trips", "Leimental"),
        _s2_fig("F2a_Birstal_dT", "Birstal"),
        _s2_fig("F2b_Rheinfelden_dT", "Rheinfelden"),
        _s2_fig("F2c_Ergolz_dT", "Ergolz"),
        _s3_fig("F3a_Laufental_cofin", "Laufental"),
        _s3_fig("F3b_Ergolz_cofin", "Ergolz"),
        _s3_fig("F3c_Birstal_cofin", "Birstal"),
    ]

    stumps = {
        "S1": {
            "axis": "who",
            "opens": "Rheinfelden",
            "said_out_loud": "2020-to-2026 interior Basel commuter circulation shifts leave cantonal origin and destination totals balanced while altering flows across six physical Rhine/Birs transit screenlines, so 2-way Furness IPF violates observed screenline counts by ~20%.",
            "steps_left": 3,
            "precedents": ["L144", "N30"],
            "sides": {"over": compute_all_bcrs(over_s1, gold_s2, gold_s3)},
            "one_fact_shortcut": {
                "members": compute_all_bcrs(ofs_s1, gold_s2, gold_s3),
                "figures": {
                    "F1a_Rheinfelden_trips": ofs_s1["Rheinfelden"],
                    "F1b_Ergolz_trips": ofs_s1["Ergolz"],
                    "F1c_Leimental_trips": ofs_s1["Leimental"],
                },
            },
        },
        "S2": {
            "axis": "when",
            "opens": "Birstal",
            "said_out_loud": "Door-to-door Basel commuter travel times are governed by discrete Swiss Taktfahrplan clock-face transfer pulses combined with physical Rhine/Birs/SBB pedestrian-barrier underpass detours, so frequency-based H/2 Dijkstra and Euclidean walk distances miss both pulse catches and non-saving pulse traps.",
            "steps_left": 3,
            "precedents": ["L146", "N24"],
            "sides": {"over": compute_all_bcrs(gold_s1, over_s2, gold_s3)},
            "one_fact_shortcut": {
                "members": compute_all_bcrs(gold_s1, ofs_s2, gold_s3),
                "figures": {
                    "F2a_Birstal_dT": ofs_s2["Birstal"],
                    "F2b_Rheinfelden_dT": ofs_s2["Rheinfelden"],
                    "F2c_Ergolz_dT": ofs_s2["Ergolz"],
                },
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "Laufental",
            "said_out_loud": "Small Basel Grundbuch station-area parcels below standalone buildable lot footprints require contiguous city-block land assembly whose redevelopment yield collapses with distinct ultimate-parent owner fragmentation after consolidating Swiss Handelsregister SPV subsidiaries.",
            "steps_left": 3,
            "precedents": ["L136", "N01"],
            "sides": {"over": compute_all_bcrs(gold_s1, gold_s2, over_s3)},
            "one_fact_shortcut": {
                "members": compute_all_bcrs(gold_s1, gold_s2, ofs_s3),
                "figures": {
                    "F3a_Laufental_cofin": ofs_s3["Laufental"],
                    "F3b_Ergolz_cofin": ofs_s3["Ergolz"],
                    "F3c_Birstal_cofin": ofs_s3["Birstal"],
                },
            },
        },
    }

    steps = {
        "Step1": {"title": "3-way screenline-constrained biproportional commuter OD reconciliation", "stumps": ["S1"], "share": 25.0},
        "Step2": {"title": "Time-expanded Swiss Taktfahrplan pulse and pedestrian-barrier walkshed routing", "stumps": ["S2"], "share": 25.0},
        "Step3": {"title": "Basel Grundbuch contiguous city-block assembly and Handelsregister SPV holdout model", "stumps": ["S3"], "share": 25.0},
    }

    spec = {
        "task": "ag_task4 (v6: Basel-Nordwestschweiz Corridor Hub Capital Phasing)",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lat,
        "steps": steps,
        "figures": figures,
        "run_routes": run_routes,
        "falsification": {
            "check": "Historical 2016-2024 Agglomerationsprogramm small-parcel (<1,600 sqm) redevelopment gap: multi-SPV single-ultimate-parent blocks (K_raw>=3, K_ult=1) minus fragmented multi-parent blocks (K_raw>=3, K_ult>=5)",
            "observes_target": False,
            "truth": gold_s3_info["spv_vs_frag_obs_gap"],
            "golden": gold_s3_info["spv_vs_frag_pred_gap"],
            "rivals": {
                "parcel_only_rigorous": rig_s3_info["spv_vs_frag_pred_gap"],
                "raw_spv_ofs": ofs_s3_info["spv_vs_frag_pred_gap"],
                "zoned_rate_reflex": 0.0,
            },
        },
    }

    diag = {
        "seed": seed,
        "gold_s1": gold_s1, "h_s1": h_s1, "rig_s1": rig_s1, "ofs_s1": ofs_s1,
        "s1_scr_mape_gold": gold_s1_info["scr_mape"], "s1_scr_mape_rig": rig_s1_info["scr_mape"],
        "gold_s2": gold_s2, "h_s2": h_s2, "rig_s2": rig_s2, "ofs_s2": ofs_s2,
        "s2_audit_rmse": gold_s2_info["audit_rmse"],
        "gold_s3": gold_s3, "h_s3": h_s3, "rig_s3": rig_s3, "ofs_s3": ofs_s3,
        "s3_cond": gold_s3_info["cond"], "s3_multistart_diff": gold_s3_info["multistart_max_diff"],
        "s3_a0_hat": gold_s3_info["a0_hat"], "s3_gamma_hat": gold_s3_info["gamma_hat"],
        "gold_bcr": gold_bcr, "truth_bcr": truth_bcr,
        "gold_knap": gold_knap, "truth_knap": truth_knap, "knap_checks": knap_checks,
        "cart_knap_flips": cart_knap_flips, "cart_nonbinding": cart_nonbinding, "cart_total": cart_total,
        "n_hist_parcels": len(uni["hist_p"]["redev"]), "n_cand_parcels": len(uni["cand_p"]["redev"]),
    }
    return spec, diag


def main():
    spec, diag = build_spec(PRIMARY_SEED, run_cartesian=True)
    gk = diag["gold_knap"]
    print("=== BASEL / NORDWESTSCHWEIZ (CHF) UNIFIED DIAGNOSTICS (PRIMARY SEED %d) ===" % PRIMARY_SEED)
    print("Step 1 (0-param 3-way KL-IPF) screenline MAPE: golden=%.5f%% vs 2-way IPF rigorous=%.2f%%" % (
        100.0 * diag["s1_scr_mape_gold"], 100.0 * diag["s1_scr_mape_rig"]))
    print("Step 2 (0-queue Taktfahrplan + barrier graph) baseline 2026 audit RMSE: golden=%.3f min vs H/2+Euc=%.3f min vs Takt+Euc OFS=%.3f min" % (
        diag["s2_audit_rmse"]["golden"], diag["s2_audit_rmse"]["rigorous_freq_euc"], diag["s2_audit_rmse"]["ofs_takt_euc"]))
    print("Step 3 (SOLE MLE, 6 multi-starts): cond(H)=%.2f | max_param_diff=%.2e | a0_hat=%.1f sqm | gamma_hat=%.4f" % (
        diag["s3_cond"], diag["s3_multistart_diff"], diag["s3_a0_hat"], diag["s3_gamma_hat"]))
    print("Grundbuch inventory: %d historical parcels, %d candidate 2027-2030 parcels" % (
        diag["n_hist_parcels"], diag["n_cand_parcels"]))
    print("Binding 0-1 Knapsack Schedule: P1=%s (CHF %.1fM / %.0fM cap = %.1f%% util; %d viable total CHF %.1fM >> %.0fM) | P2=%s (CHF %.1fM / %.0fM) | Defer=%s" % (
        list(gk["phase1"]), gk["p1_cap_mchf"], PHASE1_CAPEX_CAP_MCHF, 100.0 * gk["p1_cap_mchf"] / PHASE1_CAPEX_CAP_MCHF,
        gk["n_elig"], gk["elig_cap_mchf"], PHASE1_CAPEX_CAP_MCHF,
        list(gk["phase2"]), gk["p2_cap_mchf"], PHASE2_CAPEX_CAP_MCHF, list(gk["defer"])))
    print("Full Cartesian sweep (%d valid triples): %d knapsack schedule flips, %d non-binding Phase-1 cap cases" % (
        diag["cart_total"], diag["cart_knap_flips"], diag["cart_nonbinding"]))
    gold_sched = (gk["phase1"], gk["phase2"], gk["defer"])
    knap_wrong = [k for k, v in diag["knap_checks"].items() if (v["phase1"], v["phase2"], v["defer"]) == gold_sched]
    print("Binding Knapsack drop/route flips: %d/%d wrong (leaks=%s)" % (
        len(diag["knap_checks"]) - len(knap_wrong), len(diag["knap_checks"]), knap_wrong or "none"))
    for k, v in diag["knap_checks"].items():
        print(f"    {k:10s} -> P1={list(v['phase1'])} (CHF {v['p1_cap_mchf']:.0f}M) | P2={list(v['phase2'])} | Defer={list(v['defer'])}")

    print("\n--- CORRIDOR COMPONENT SUMMARY (GOLDEN vs HURRIED vs RIGOROUS vs OFS) ---")
    for c in CORRIDORS:
        ph = "Phase 1" if c in gk["phase1"] else ("Phase 2" if c in gk["phase2"] else "Defer")
        kn_c = gk["econ"][c][3]
        print(f"  {c:12s} [{ph:7s}] BCR={diag['gold_bcr'][c]:.3f} (truth {diag['truth_bcr'][c]:.3f}) K_net={kn_c:5.1f}M | "
              f"S1={diag['gold_s1'][c]:6.0f} (h={diag['h_s1'][c]:6.0f}, ofs={diag['ofs_s1'][c]:6.0f}) | "
              f"S2={diag['gold_s2'][c]:5.2f} (h={diag['h_s2'][c]:5.2f}, rig={diag['rig_s2'][c]:5.2f}, ofs={diag['ofs_s2'][c]:5.2f}) | "
              f"S3={diag['gold_s3'][c]:5.1f} (h={diag['h_s3'][c]:5.1f}, rig={diag['rig_s3'][c]:5.1f}, ofs={diag['ofs_s3'][c]:5.1f})")

    rc = corelib.run(spec)
    if knap_wrong or diag["cart_knap_flips"] > 0 or not gk["p1_binds"]:
        rc = 1
    if "--seeds" in sys.argv:
        print("\n=== 5-SEED STABILITY AUDIT ===")
        all_ok = (rc == 0)
        for sd in STABILITY_SEEDS:
            sp_s, dg_s = build_spec(sd, run_cartesian=False)
            rows_s, lvl_s = corelib.check(sp_s)
            fails_s = [r for r in rows_s if r[1] == "FAIL"]
            ks = dg_s["gold_knap"]
            ts = dg_s["truth_knap"]
            sched_match = (ks["phase1"], ks["phase2"], ks["defer"]) == gold_sched == (ts["phase1"], ts["phase2"], ts["defer"])
            ok_s = (lvl_s == 5 and not fails_s and ks["p1_binds"] and sched_match and dg_s["s3_multistart_diff"] < 1e-4)
            all_ok &= ok_s
            print(f"  seed={sd}: level={lvl_s} fails={len(fails_s)} P1={list(ks['phase1'])}({ks['p1_cap_mchf']:.0f}M) "
                  f"P2={list(ks['phase2'])} binds={ks['p1_binds']} condH={dg_s['s3_cond']:.1f} mdiff={dg_s['s3_multistart_diff']:.1e}")
            if fails_s:
                for fr in fails_s:
                    print("    FAIL:", fr)
        print("5-SEED AUDIT:", "PASS (5/5)" if all_ok else "FAIL")
        return 0 if all_ok else 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
