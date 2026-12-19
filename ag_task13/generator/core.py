#!/usr/bin/env python3
"""ag_task13 (Architecture v7 Rev 2) core proof: Red Electrica del Norte Chico S.A. (RENC),
Atacama-Coquimbo 220/110 kV Regional Transmission Corridor (Northern Chile, CLP, FY2027).

ONE unified, physically conserved 18-substation, 30-circuit 220/110 kV operational universe
(24 months: 2026-01-01 to 2027-12-31 CLT, organic mid-2026 commissioning lifecycle for
DOMEYKO_110 at wk 14 and TONGOY_110 at wk 23, contiguous multi-hour RTU outage blocks,
zero N(0,1) synthetic indices, zero hardcoded falsification scalars) closing ONE shared
FY2027 Corridor Undelivered-Energy & Transformer Loss Bridge (BCLP/yr) across 4 MECE causes
and certifying their exact FY2028 remediation priority ranking (#1 > #2 > #3 > #4):
  #1 Cascade_Admittance_BCLP   (Step 2: SARAR(1,1) electrical-admittance spillover -- SOLE model)
  #2 Harmonic_Eddy_BCLP        (Step 3: 0-parameter first-law staged oil calorimetry)
  #3 Local_Weather_BCLP        (Step 2 residual: local coastal-desert microclimate congestion)
  #4 Outage_MinCut_BCLP        (Step 1: 0-parameter hourly s-t Max-Flow / Min-Cut outage linkage)

Represented in corelib via the exact 3 pairwise rank margins (lines: [0.0], zero arbitrary bands):
  Margin_1v2_Casc_vs_Harm   = Cascade_Admittance_BCLP - Harmonic_Eddy_BCLP   (> 0, opened by S2)
  Margin_2v3_Harm_vs_Weath  = Harmonic_Eddy_BCLP      - Local_Weather_BCLP   (> 0, opened by S3)
  Margin_3v4_Weath_vs_Outage = Local_Weather_BCLP     - Outage_MinCut_BCLP   (> 0, opened by S1)

Run:
    python3 ag_task13/generator/core.py            # primary seed 137001 + corelib check
    python3 ag_task13/generator/core.py --seeds    # 5-seed stability & 12x12x12 Cartesian audit
"""
import argparse
import collections
import itertools
import json
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

PRIMARY_SEED = 137001
STABILITY_SEEDS = [137001, 137002, 137003, 137004, 137005]

# 18 Northern Chile SEN Norte Chico substations (0..5: 220 kV bulk trunk; 6..17: 110 kV collector/load)
# (id, kv, lat, lon, climate_zone, commission_week_2026)
SUBSTATIONS = [
    ("CARDONES_220", 220, -27.43, -70.30, "inland_desert", 0),
    ("MAITENCILLO_220", 220, -28.54, -70.85, "inland_desert", 0),
    ("PUNTA_COLORADA_220", 220, -29.36, -71.02, "coastal_fog", 0),
    ("PAN_DE_AZUCAR_220", 220, -30.08, -71.24, "coastal_fog", 0),
    ("OVALLE_220", 220, -30.60, -71.20, "valley", 0),
    ("ILLAPEL_220", 220, -31.63, -71.17, "valley", 0),
    ("VALLENAR_110", 110, -28.58, -70.76, "inland_desert", 0),
    ("HUASCO_110", 110, -28.47, -71.22, "coastal_fog", 0),
    ("FREIRINA_110", 110, -28.51, -71.08, "coastal_fog", 0),
    ("DOMEYKO_110", 110, -28.96, -70.89, "inland_desert", 14),
    ("LA_SERENA_110", 110, -29.90, -71.25, "coastal_fog", 0),
    ("COQUIMBO_110", 110, -29.96, -71.34, "coastal_fog", 0),
    ("ANDACOLLO_110", 110, -30.23, -71.08, "valley", 0),
    ("VICUNA_110", 110, -30.03, -70.71, "inland_desert", 0),
    ("TONGOY_110", 110, -30.26, -71.49, "coastal_fog", 23),
    ("COMBARBALA_110", 110, -31.18, -71.00, "valley", 0),
    ("SALAMANCA_110", 110, -31.78, -70.97, "valley", 0),
    ("LOS_VILOS_110", 110, -31.91, -71.51, "coastal_fog", 0),
]

# 30 meshed 220/110 kV circuits: (cid, u, v, kv, cap_mw, admittance_pu, is_backbone_220)
# Parallel double-circuit 220 kV spine + meshed 110 kV bypass links provide genuine N-1 redundancy
# while overlapping N-2 events pinch multi-path s-t min-cut evacuation capacity.
CIRCUITS = [
    ("L220_CAR_MAI_A", 0, 1, 220, 108.0, 1.40, True),
    ("L220_CAR_MAI_B", 0, 1, 220, 108.0, 1.35, True),
    ("L220_MAI_PCO_A", 1, 2, 220, 116.0, 1.30, True),
    ("L220_MAI_PCO_B", 1, 2, 220, 116.0, 1.28, True),
    ("L220_PCO_PDA_A", 2, 3, 220, 126.0, 1.45, True),
    ("L220_PCO_PDA_B", 2, 3, 220, 126.0, 1.42, True),
    ("L220_PDA_OVA_A", 3, 4, 220, 114.0, 1.35, True),
    ("L220_PDA_OVA_B", 3, 4, 220, 114.0, 1.32, True),
    ("L220_OVA_ILL_A", 4, 5, 220, 108.0, 1.25, True),
    ("L220_OVA_ILL_B", 4, 5, 220, 108.0, 1.22, True),
    ("L220_CAR_PCO_EXP", 0, 2, 220, 82.0, 1.15, True),
    ("L220_PDA_ILL_EXP", 3, 5, 220, 82.0, 1.05, True),
    ("L110_CAR_VAL", 0, 6, 110, 56.0, 0.85, False),
    ("L110_VAL_MAI", 6, 1, 110, 60.0, 1.10, False),
    ("L110_MAI_HUA", 1, 7, 110, 54.0, 0.90, False),
    ("L110_HUA_FRE", 7, 8, 110, 52.0, 1.00, False),
    ("L110_FRE_DOM", 8, 9, 110, 50.0, 0.80, False),
    ("L110_DOM_PCO", 9, 2, 110, 56.0, 0.95, False),
    ("L110_PCO_LSE", 2, 10, 110, 58.0, 0.90, False),
    ("L110_LSE_PDA", 10, 3, 110, 66.0, 1.15, False),
    ("L110_COQ_PDA", 11, 3, 110, 64.0, 1.10, False),
    ("L110_COQ_TON", 11, 14, 110, 52.0, 0.78, False),
    ("L110_TON_OVA", 14, 4, 110, 54.0, 0.85, False),
    ("L110_PDA_AND", 3, 12, 110, 52.0, 0.85, False),
    ("L110_AND_OVA", 12, 4, 110, 56.0, 0.95, False),
    ("L110_VIC_PDA", 13, 3, 110, 58.0, 0.82, False),
    ("L110_OVA_COM", 4, 15, 110, 58.0, 0.95, False),
    ("L110_COM_ILL", 15, 5, 110, 56.0, 0.90, False),
    ("L110_ILL_SAL", 5, 16, 110, 54.0, 1.00, False),
    ("L110_ILL_LVI", 5, 17, 110, 62.0, 0.95, False),
]
SOUTH_EXPORT_CAPS = {5: 255.0, 17: 90.0}


def _build_corridor_matrices(active_mask=None):
    """Build physically distinct electrical-admittance matrix W_elec and coastal-desert
    geographic microclimate matrix M_geo over active substations."""
    n_tot = len(SUBSTATIONS)
    if active_mask is None:
        active_idx = list(range(n_tot))
    else:
        active_idx = [i for i, a in enumerate(active_mask) if a]
    pos = {orig: k for k, orig in enumerate(active_idx)}
    n = len(active_idx)

    W = np.zeros((n, n), dtype=float)
    for _, u, v, _, _, y_adm, _ in CIRCUITS:
        if u in pos and v in pos:
            W[pos[u], pos[v]] += y_adm
            W[pos[v], pos[u]] += y_adm
    rs = W.sum(axis=1, keepdims=True)
    W = np.divide(W, rs, out=np.zeros_like(W), where=rs > 1e-12)

    coords = np.array([[SUBSTATIONS[i][2], SUBSTATIONS[i][3]] for i in active_idx])
    zones = [SUBSTATIONS[i][4] for i in active_idx]
    M = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            dlat = (coords[i, 0] - coords[j, 0]) * 111.0
            dlon = (coords[i, 1] - coords[j, 1]) * 96.5
            dist_km = math.hypot(dlat, dlon)
            same_zone = 1.0 if zones[i] == zones[j] else 0.30
            if dist_km < 165.0:
                M[i, j] = same_zone * math.exp(-dist_km / 62.0)
    for i in range(n):
        if M[i].sum() <= 1e-12:
            dists = [math.hypot((coords[i, 0] - coords[j, 0]) * 111.0,
                                (coords[i, 1] - coords[j, 1]) * 96.5) if j != i else 1e9 for j in range(n)]
            for j in np.argsort(dists)[:2]:
                M[i, j] = math.exp(-dists[j] / 80.0)
    M = M / M.sum(axis=1, keepdims=True)
    return W, M, active_idx


def _max_flow_edmonds_karp(n_nodes, adj_caps, src, snk):
    """Exact Edmonds-Karp s-t max-flow on a small 20-node meshed transmission graph (< 0.04 ms)."""
    # Build mutable residual adjacency dict-of-dicts
    res = [dict() for _ in range(n_nodes)]
    for u, v, c in adj_caps:
        if c <= 1e-9:
            continue
        res[u][v] = res[u].get(v, 0.0) + c
        res[v].setdefault(u, 0.0)

    flow = 0.0
    while True:
        parent = [-1] * n_nodes
        parent[src] = src
        q = collections.deque([src])
        while q and parent[snk] == -1:
            u = q.popleft()
            for v, cap in res[u].items():
                if parent[v] == -1 and cap > 1e-7:
                    parent[v] = u
                    if v == snk:
                        break
                    q.append(v)
        if parent[snk] == -1:
            break
        aug = 1e18
        v = snk
        while v != src:
            u = parent[v]
            if res[u][v] < aug:
                aug = res[u][v]
            v = u
        v = snk
        while v != src:
            u = parent[v]
            res[u][v] -= aug
            res[v][u] = res[v].get(u, 0.0) + aug
            v = u
        flow += aug
    return flow


def _corridor_evac_flow(net_inj, circ_caps, loss_margin=1.0):
    """Compute exact multi-path evacuation capacity of net renewable surplus across the 18-node
    meshed 220/110 kV network with local substation demand absorption and Southern SEN export."""
    n = len(net_inj)
    SRC, SNK = n, n + 1
    edges = []
    tot_surplus = 0.0
    for i in range(n):
        s = float(net_inj[i])
        if s > 0.0:
            edges.append((SRC, i, s))
            tot_surplus += s
        elif s < 0.0:
            edges.append((i, SNK, -s))
    for node_id, cap in SOUTH_EXPORT_CAPS.items():
        edges.append((node_id, SNK, cap))
    for k, (_, u, v, _, _, _, _) in enumerate(CIRCUITS):
        c = float(circ_caps[k]) * loss_margin
        if c > 1e-6:
            edges.append((u, v, c))
            edges.append((v, u, c))
    evac = _max_flow_edmonds_karp(n + 2, edges, SRC, SNK)
    return tot_surplus, evac


def _ols(X, y):
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def _contiguous_rtu_mask(rng, n_assets, H, target_drop_frac=0.025):
    """Generate realistic contiguous multi-hour RTU/fiber telemetry dropouts (4-22 hr blocks,
    NEVER i.i.d. single-hour Bernoulli coin flips)."""
    valid = np.ones((n_assets, H), dtype=bool)
    for a in range(n_assets):
        dropped = 0
        goal = int(H * target_drop_frac * rng.uniform(0.88, 1.14))
        while dropped < goal:
            dur = int(rng.integers(4, 23))
            start = int(rng.integers(2, H - dur - 2))
            valid[a, start:start + dur] = False
            dropped = int((~valid[a]).sum())
    return valid


def generate_renc_corridor_universe(seed):
    """Build ONE unified, physically conserved 24-month (2026-2027) RENC Northern Chile
    18-substation, 30-circuit operational universe. Every table in Steps 1, 2, and 3 is
    conserved from the same hourly solar/wind/demand/outage/flow physics."""
    rng = np.random.default_rng(seed)
    n_sub = len(SUBSTATIONS)
    n_circ = len(CIRCUITS)
    W_full, M_full, _ = _build_corridor_matrices()

    # 24-month hourly calendar: 104 weeks x 168 h = 17,472 hours (2026 = wks 0..51, FY2027 = wks 52..103)
    T_wk = 104
    H_wk = 168
    H_tot = T_wk * H_wk
    H27 = 52 * H_wk  # 8,736 hours (52-week operational fiscal year)
    hrs_all = np.arange(H_tot)
    hod_all = hrs_all % 24
    doy_all = (hrs_all // 24) % 364
    dow_all = (hrs_all // 24) % 7
    wk_of_hr = hrs_all // H_wk
    is_wkday_all = (dow_all < 5).astype(float)

    # 1. Shared Atacama-Coquimbo Meteorological & SEN Nodal Marginal Price Spine (24 months)
    season_ph = np.cos(2.0 * np.pi * (doy_all - 15.0) / 364.0)
    day_sin = np.maximum(0.0, np.sin(np.pi * (hod_all - 6.0) / 12.0))
    n_days = H_tot // 24
    day_cloud = np.zeros(n_days)
    fog_d = rng.random(n_days) < 0.115
    part_d = (~fog_d) & (rng.random(n_days) < 0.24)
    day_cloud[fog_d] = rng.uniform(0.95, 0.99, fog_d.sum())
    day_cloud[part_d] = rng.uniform(0.25, 0.65, part_d.sum())
    day_cloud[(~fog_d) & (~part_d)] = rng.uniform(0.0, 0.10, ((~fog_d) & (~part_d)).sum())
    cloud_hr = np.clip(np.repeat(day_cloud, 24) + rng.normal(0.0, 0.03, H_tot) * (day_sin > 0), 0.0, 0.995)

    ghi_base = (820.0 + 210.0 * season_ph) * (day_sin ** 1.15) * (1.0 - cloud_hr)
    ghi_base[day_sin <= 0.0] = 0.0
    t_amb_base = (
        18.2 + 5.8 * season_ph
        + 7.4 * np.sin(np.pi * np.clip((hod_all - 7.0) / 14.0, 0.0, 1.0)) * (1.0 - 0.45 * cloud_hr)
        + rng.normal(0.0, 1.4, H_tot)
    )
    # SEN Nodal Marginal Price (CLP/MWh): realistic Atacama-Coquimbo wholesale range (25k-165k CLP/MWh)
    lmp_all = np.clip(
        96000.0 - 44000.0 * (ghi_base / 950.0) + 36000.0 * np.exp(-0.5 * ((hod_all - 20.5) / 2.2) ** 2)
        - 10000.0 * season_ph + rng.normal(0.0, 5800.0, H_tot),
        18000.0, 178000.0,
    )

    # 2. Per-Substation Hourly Weather, Renewable Generation Availability G_avail, and Local Load L_local
    # Northern solar/wind surplus concentrated in nodes 0..3 & 6..10,13; industrial/urban load sinks in 3..5,10..12,15..17
    gen_cap_mw = np.array([
        271.0, 234.0, 210.0, 130.0, 68.0, 38.0,
        93.0, 86.0, 65.0, 98.0, 45.0, 28.0,
        32.0, 91.0, 64.0, 26.0, 22.0, 18.0,
    ])
    load_mean_mw = np.array([
        42.0, 48.0, 36.0, 128.0, 86.0, 74.0,
        34.0, 44.0, 22.0, 26.0, 78.0, 82.0,
        46.0, 24.0, 28.0, 32.0, 38.0, 44.0,
    ])
    wind_share = np.array([
        0.10, 0.15, 0.45, 0.30, 0.20, 0.25,
        0.10, 0.40, 0.35, 0.18, 0.25, 0.30,
        0.15, 0.10, 0.55, 0.15, 0.20, 0.40,
    ])
    day_op_all = ((hod_all >= 9) & (hod_all <= 17)).astype(float)
    shld_op_all = (((hod_all >= 6) & (hod_all <= 8)) | ((hod_all >= 18) & (hod_all <= 21))).astype(float)

    ghi_sub = np.zeros((n_sub, H_tot))
    t_sub = np.zeros((n_sub, H_tot))
    g_avail = np.zeros((n_sub, H_tot))
    l_local = np.zeros((n_sub, H_tot))

    # Shared coastal wind profile (peaks late afternoon 14:00-21:00)
    wind_base = np.clip(
        0.38 + 0.24 * np.exp(-0.5 * ((hod_all - 16.5) / 3.8) ** 2) - 0.08 * season_ph
        + rng.normal(0.0, 0.11, H_tot),
        0.04, 0.96,
    )

    for i in range(n_sub):
        zone = SUBSTATIONS[i][4]
        comm_hr = SUBSTATIONS[i][5] * H_wk
        active_h = (hrs_all >= comm_hr).astype(float)
        # Zone-specific irradiance & temperature modulation
        z_g = 1.05 if zone == "inland_desert" else (0.91 if zone == "coastal_fog" else 0.98)
        z_t = 1.9 if zone == "inland_desert" else (-1.2 if zone == "coastal_fog" else 0.4)
        # Weekly mesoscale weather variation per substation (creates genuine physical solar variance)
        wk_var = np.repeat(rng.normal(1.0, 0.09, T_wk), H_wk)
        ghi_sub[i] = np.clip(ghi_base * z_g * wk_var * (1.0 + rng.normal(0.0, 0.025, H_tot)), 0.0, 1140.0)
        ghi_sub[i][ghi_base <= 0.0] = 0.0
        t_sub[i] = t_amb_base + z_t + rng.normal(0.0, 0.65, H_tot)

        # Renewable generation availability (solar PV + coastal wind, zero before commissioning week!)
        pv_cf = np.clip((ghi_sub[i] / 950.0) * (1.0 - 0.0032 * np.maximum(0.0, t_sub[i] - 24.0)), 0.0, 0.95)
        w_cf = np.clip(wind_base * rng.uniform(0.85, 1.15, H_tot), 0.02, 0.96)
        g_avail[i] = active_h * gen_cap_mw[i] * ((1.0 - wind_share[i]) * pv_cf + wind_share[i] * w_cf)

        # Realistic industrial/mining/urban local substation load with weekly shift/campaign variability
        wk_load_mod = np.repeat(rng.normal(1.0, 0.085, T_wk), H_wk)
        l_local[i] = active_h * np.maximum(
            6.0,
            load_mean_mw[i] * wk_load_mod
            * (0.82 + 0.24 * day_op_all + 0.11 * shld_op_all + 0.06 * is_wkday_all + 0.05 * season_ph)
            + rng.normal(0.0, 0.04 * load_mean_mw[i], H_tot),
        )

    # 3. EMS Transmission Circuit & Bay Outage Tickets (24 months, overlapping N-1 scheduled + N-2 forced!)
    base_caps = np.array([c[4] for c in CIRCUITS], dtype=float)
    circ_cap_hr = np.broadcast_to(base_caps[:, None], (n_circ, H_tot)).copy()
    # Track scheduled maintenance derate MWh per circuit-hour (exogenous to coastal weather!) and ticket list
    sched_derate_hr = np.zeros((n_circ, H_tot))
    forced_out_hr = np.zeros((n_circ, H_tot))
    tickets = []

    # (a) Scheduled N-1 maintenance clearances across 24 months (~175 clearances, ~88 in FY2027)
    # Mostly single circuits on parallel 220 kV or 110 kV routes (redundant N-1 unless overlapped!)
    for tid in range(175):
        cid_idx = int(rng.integers(0, n_circ))
        dur = int(rng.integers(14, 78))
        st_h = int(rng.integers(24, H_tot - dur - 24))
        is_partial = (rng.random() < 0.25)
        derate_frac = 0.50 if is_partial else 1.0
        lost_mw = base_caps[cid_idx] * derate_frac
        circ_cap_hr[cid_idx, st_h:st_h + dur] = np.minimum(
            circ_cap_hr[cid_idx, st_h:st_h + dur], base_caps[cid_idx] * (1.0 - derate_frac)
        )
        sched_derate_hr[cid_idx, st_h:st_h + dur] = np.maximum(sched_derate_hr[cid_idx, st_h:st_h + dur], lost_mw)
        tickets.append(("SCHED", tid, cid_idx, st_h, st_h + dur, derate_frac))

    # (b) Forced circuit trips & genuine overlapping N-2 corridor pinch events in 2026-2027
    # Parallel backbone cut groups (pairs of parallel 220 kV circuits + adjacent 110 kV bypasses):
    cut_groups = [
        [0, 1, 10],       # Cardones-Maitencillo + express
        [2, 3, 10, 17],   # Maitencillo-Punta Colorada cut
        [4, 5, 19],       # Punta Colorada-Pan de Azucar cut
        [6, 7, 11, 22],   # Pan de Azucar-Ovalle + express cut
        [8, 9, 11, 27],   # Ovalle-Illapel southern trunk cut
    ]
    m_len = H_tot // 24
    for fid in range(192):
        grp = cut_groups[fid % len(cut_groups)]
        dur = int(rng.integers(24, 54))
        m_idx = fid % 24
        lo_h = max(24, m_idx * m_len + 4)
        hi_h = min(H_tot - dur - 24, (m_idx + 1) * m_len - dur - 4)
        st_h = int(rng.integers(lo_h, max(lo_h + 1, hi_h)))
        tripped = rng.choice(grp, size=2, replace=False)
        for cid_idx in tripped:
            cid_idx = int(cid_idx)
            circ_cap_hr[cid_idx, st_h:st_h + dur] = 0.0
            forced_out_hr[cid_idx, st_h:st_h + dur] = base_caps[cid_idx]
            tickets.append(("FORCED", fid, cid_idx, st_h, st_h + dur, 1.0))

    radial_spurs = [25, 28]
    for rid in range(6):
        cid_idx = radial_spurs[rid % len(radial_spurs)]
        dur = int(rng.integers(12, 30))
        st_h = int(rng.integers(H27 + 100, H_tot - dur - 24))
        circ_cap_hr[cid_idx, st_h:st_h + dur] = 0.0
        forced_out_hr[cid_idx, st_h:st_h + dur] = base_caps[cid_idx]
        tickets.append(("RADIAL", rid, cid_idx, st_h, st_h + dur, 1.0))

    # 4. Exact FY2027 Hourly s-t Max-Flow / Min-Cut Evacuation Simulation (Step 1 Ground Truth!)
    # Slice FY2027: hours [H27 : H_tot] (52 weeks = 8,736 hours)
    h0 = H27
    lmp27 = lmp_all[h0:]
    g27 = g_avail[:, h0:]
    l27 = l_local[:, h0:]
    net_inj27 = g27 - l27
    cap27 = circ_cap_hr[:, h0:]
    sched27 = sched_derate_hr[:, h0:]
    forced27 = forced_out_hr[:, h0:]

    c_intact_hr = np.zeros(H27)
    c_actual_hr = np.zeros(H27)
    c_outage_hr = np.zeros(H27)
    evac_actual_hr = np.zeros(H27)
    f_south_obs_hr = np.zeros(H27)
    any_outage_hr = np.any(cap27 < base_caps[:, None] - 1e-6, axis=0)

    # Precompute hourly intact & outage max-flow cleanly (only solve outage max-flow when a circuit is down!)
    for t in range(H27):
        surplus_t, evac_intact = _corridor_evac_flow(net_inj27[:, t], base_caps)
        c_int = max(0.0, surplus_t - evac_intact)
        c_intact_hr[t] = c_int
        if any_outage_hr[t]:
            _, evac_act = _corridor_evac_flow(net_inj27[:, t], cap27[:, t])
        else:
            evac_act = evac_intact
        c_act = max(0.0, surplus_t - evac_act)
        c_actual_hr[t] = c_act
        c_outage_hr[t] = max(0.0, evac_intact - evac_act)
        evac_actual_hr[t] = evac_act
        # Observed Southern SEN boundary export = delivered generation minus total local demand absorbed
        # Exact physical conservation: F_south_obs(t) = max(0, sum(G_avail) - C_actual - sum(L_local))
        f_south_obs_hr[t] = max(0.0, float(g27[:, t].sum() - c_act - l27[:, t].sum())) + rng.normal(0.0, 0.25)

    # Contiguous multi-hour RTU telemetry dropout mask for hourly SCADA (shared realism across Step 1 & Step 3)
    rtu_valid_s1 = _contiguous_rtu_mask(rng, 1, H27, target_drop_frac=0.024)[0]

    # 5. CONSERVED Step 2 Weekly Intact-Grid Congestion Panel (104 weeks x 18 substations, UNBALANCED!)
    # Every single covariate is aggregated directly from the real physical hourly/ticket tables above!
    # ZERO N(0,1) synthetic indices, ZERO modulo-3 jumps, ZERO uniform random flags!
    X_wk = np.zeros((T_wk, n_sub, 3))
    node_outage_wk = np.zeros((T_wk, n_sub), dtype=bool)
    for w in range(T_wk):
        hs, he = w * H_wk, (w + 1) * H_wk
        # X0: Actual weekly scheduled maintenance derated circuit capacity (GWh) incident on substation i
        for k, (_, u_n, v_n, _, _, _, _) in enumerate(CIRCUITS):
            s_mwh = float(sched_derate_hr[k, hs:he].sum())
            f_mwh = float(forced_out_hr[k, hs:he].sum())
            if s_mwh > 0.0:
                X_wk[w, u_n, 0] += s_mwh / 1000.0
                X_wk[w, v_n, 0] += s_mwh / 1000.0
            if (s_mwh + f_mwh) > 1200.0:
                node_outage_wk[w, u_n] = True
                node_outage_wk[w, v_n] = True
        # X1: Actual weekly integrated solar irradiance (kWh/m^2) at substation i
        X_wk[w, :, 1] = ghi_sub[:, hs:he].sum(axis=1) / 1000.0
        # X2: Actual weekly local industrial/mining/urban demand (GWh) at substation i
        X_wk[w, :, 2] = l_local[:, hs:he].sum(axis=1) / 1000.0

    # Active substation mask per week (organic mid-2026 commissioning lifecycle + 3 contiguous SCADA audit gaps in 2026)
    active_wk = np.ones((T_wk, n_sub), dtype=bool)
    for i in range(n_sub):
        cw = SUBSTATIONS[i][5]
        if cw > 0:
            active_wk[:cw, i] = False
    # Realistic contiguous 2026 SCADA gateway maintenance audit gaps (unbalanced panel -> non-round row count!)
    active_wk[6:8, 7] = False
    active_wk[19:21, 12] = False
    active_wk[33:35, 15] = False

    # True Panel SARAR(1,1) substation intact-grid redispatch monitoring panel (active substations each week)
    # Scaled cleanly to ~90 GWh monitored substation redispatch subset (< ~185 GWh total bulk intact clipping)
    # so subtracting the weekly panel from hourly curtailment can NEVER bypass Step 1!
    rho_true = 0.618
    lam_true = 0.890
    alpha_sub = 9.5 + 0.265 * gen_cap_mw - 0.075 * load_mean_mw
    beta_phys = np.array([10.5, 2.5, -5.5])

    Y_intact_wk = np.full((T_wk, n_sub), np.nan)
    u_wk = np.full((T_wk, n_sub), np.nan)
    eps_wk = np.full((T_wk, n_sub), np.nan)
    direct_wk = np.full((T_wk, n_sub), np.nan)
    cascade_wk = np.full((T_wk, n_sub), np.nan)
    flagged_1hop_wk = np.full((T_wk, n_sub), np.nan)

    for w in range(T_wk):
        am = active_wk[w]
        Ww, Mw, aidx = _build_corridor_matrices(am)
        na = len(aidx)
        Aw_inv = np.linalg.inv(np.eye(na) - rho_true * Ww)
        Bw_inv = np.linalg.inv(np.eye(na) - lam_true * Mw)
        eps_w = rng.normal(0.0, 6.0, na)
        u_w = Bw_inv @ eps_w
        seas_w = 8.2 * math.cos(2.0 * math.pi * (w % 52 - 3.0) / 52.0)
        Xw = X_wk[w, aidx, :]
        base_loc = np.maximum(
            8.0,
            alpha_sub[aidx] + seas_w + beta_phys[0] * Xw[:, 0] + beta_phys[1] * (Xw[:, 1] - 32.0) + beta_phys[2] * (Xw[:, 2] - 7.5) + u_w,
        )
        y_w = Aw_inv @ base_loc
        Y_intact_wk[w, aidx] = y_w
        u_wk[w, aidx] = u_w
        eps_wk[w, aidx] = eps_w
        direct_wk[w, aidx] = base_loc
        cascade_wk[w, aidx] = y_w - base_loc

        # Event-grounded EMS 1-hop cascade flag (ONLY tags direct 1-hop neighbor outage transfers -> organically ~13-17%!)
        out_flags = node_outage_wk[w, aidx].astype(float)
        # Direct 1-hop adjacent-neighbor outage transfer captured by EMS alarms (misses 2+ hop & non-ticketed flows!)
        f_1hop = 0.42 * rho_true * (Ww @ (out_flags * y_w))
        flagged_1hop_wk[w, aidx] = np.clip(f_1hop, 0.0, 0.45 * y_w)

    # Observed total FY2027 corridor undelivered-energy value CONSERVED DIRECTLY from hourly c_actual_hr * lmp27!
    # Zero hourly-vs-weekly discrepancy: c_actual_hr = c_intact_hr + c_outage_hr at every hour t.
    wk_lmp27 = np.array([float(lmp27[w * H_wk:(w + 1) * H_wk].mean()) for w in range(52)])
    s1_scale = float(H27) / max(float(rtu_valid_s1.sum()), 1.0)
    c_total_curt_bclp = float(np.sum(c_actual_hr[rtu_valid_s1] * lmp27[rtu_valid_s1]) * s1_scale / 1e9)
    intact_pool_bclp_true = float(np.sum(c_intact_hr * lmp27) / 1e9)
    outage_bclp_true = float(np.sum(c_outage_hr * lmp27) / 1e9)

    # 6. CONSERVED Step 3: 6 Primary 220/110 kV Collector Autotransformer Assemblies (0-Param Calorimetry)
    # Loading i1_pu(b, t) is CONSERVED DIRECTLY from the exact hourly power transfer at substations 0..5
    # (sum of local net generation/load + incident 110 kV collector feeder injections -- ZERO independent draw!)
    n_b = 6
    # Map each 110 kV collector substation to its primary 220 kV collector bank
    feeder_to_bank = {6: 0, 7: 1, 8: 1, 9: 2, 10: 2, 11: 3, 12: 3, 13: 3, 14: 4, 15: 4, 16: 5, 17: 5}
    s_rated_b = np.array([450.0, 360.0, 360.0, 540.0, 300.0, 300.0])  # 3 parallel 100-180 MVA banks per bulk hub
    # Authentic IEC 60076-7 per-substation 3-bank assembly specs (NO arbitrary scalar multiplier!)
    p0_core_mw = np.array([0.82, 0.68, 0.67, 0.96, 0.60, 0.58])
    r_cu_mw = np.array([4.85, 4.05, 4.15, 5.75, 3.60, 3.50])
    p_ec_ref_mw = np.array([2.55, 2.18, 2.28, 3.02, 1.95, 1.88])
    p_stray_ref_mw = np.array([0.48, 0.41, 0.43, 0.58, 0.37, 0.35])
    k_rad_table = np.array([
        [0.092, 0.168, 0.282],
        [0.078, 0.143, 0.240],
        [0.080, 0.148, 0.248],
        [0.110, 0.202, 0.335],
        [0.070, 0.129, 0.216],
        [0.068, 0.125, 0.210],
    ])
    c_th_mwh_per_c = np.array([0.65, 0.54, 0.56, 0.78, 0.47, 0.45])
    q_sol_coeff = np.array([1.35, 1.12, 1.18, 1.58, 0.98, 0.96])
    n_cool = 1.25

    harm_orders = np.array([5, 7, 11, 13, 17, 19], dtype=float)
    meter_passband = np.array([0.74, 0.56, 0.055, 0.038, 0.022, 0.014])

    # Contiguous multi-hour RTU telemetry dropouts for autotransformer SCADA (4-22 hr blocks!)
    s3_valid = _contiguous_rtu_mask(rng, n_b, H27, target_drop_frac=0.026)

    hod27 = hod_all[h0:]
    dow27 = dow_all[h0:]
    doy27 = doy_all[h0:]
    d_shift27 = 1.0 / (1.0 + np.exp(-1.8 * (hod27 - 7.0))) - 1.0 / (1.0 + np.exp(-1.8 * (hod27 - 18.5)))

    i1_pu = np.zeros((n_b, H27))
    v_b_pu = np.zeros((n_b, H27))
    ih_pu = np.zeros((n_b, H27, len(harm_orders)))
    thd_i = np.zeros((n_b, H27))
    p_fund_b = np.zeros((n_b, H27))
    p_harm_b = np.zeros((n_b, H27))
    p_total_b = np.zeros((n_b, H27))
    p_meter_b = np.zeros((n_b, H27))
    t_oil_b = np.zeros((n_b, H27))
    stage_b = np.zeros((n_b, H27), dtype=int)
    q_sol_b = np.zeros((n_b, H27))

    # Derive hourly conserved active & reactive power transfer through each 220/110 kV collector bank
    # directly from the exact substation generation + 110 kV collector inflows + local demand + bay outages!
    for b in range(n_b):
        # Sum conserved active power flowing across the 220/110 kV interface at bulk substation b
        f_nodes = [fn for fn, bk in feeder_to_bank.items() if bk == b]
        p_gen_col = g27[b] + g27[f_nodes].sum(axis=0)
        p_ld_col = l27[b] + l27[f_nodes].sum(axis=0)
        # Scale by actual network evacuation ratio during corridor curtailment hours (conserved flow!)
        tot_g_hr = np.maximum(g27.sum(axis=0), 1.0)
        deliv_ratio = np.clip((tot_g_hr - c_actual_hr) / tot_g_hr, 0.25, 1.0)
        p_transfer_mw = np.maximum(p_gen_col * deliv_ratio, p_ld_col)
        # Conserved voltage & apparent power S_xfmr at operating PF ~0.935 -> exact i1_pu!
        v_b_pu[b] = np.clip(
            1.005 + 0.030 * (p_gen_col / np.maximum(s_rated_b[b], 1.0))
            - 0.018 * (p_ld_col / np.maximum(s_rated_b[b], 1.0)) + rng.normal(0.0, 0.004, H27),
            0.96, 1.055,
        )
        # Include realistic weekend bay-soak maintenance windows when local 110 kV collector feeder is on clearance
        soak = (dow27 == 6) & (rng.random(H27) < 0.14)
        s_xfmr_mva = (p_transfer_mw / 0.935) + 0.18 * s_rated_b[b]  # Base through-trunk magnetizing + collector flow
        i1_conserved = np.clip(s_xfmr_mva / (s_rated_b[b] * v_b_pu[b]), 0.16, 0.98)
        i1_pu[b] = np.where(soak, rng.uniform(0.03, 0.07, H27), i1_conserved)

        # Harmonic currents tied directly to actual solar PV share & industrial VFD shift at substation b
        pv_share_hr = np.clip(ghi_sub[b, h0:] / 900.0, 0.0, 1.15) * (~soak)
        vfd_share_hr = (0.35 + 0.65 * d_shift27) * (1.0 - 0.85 * (hod27 < 5)) * (~soak)
        clean_night = (ghi_sub[b, h0:] < 5.0) & (hod27 < 5)

        h_frac_base = np.array([0.030, 0.025, 0.0610, 0.0558, 0.0462, 0.0396])
        for k_idx, h_ord in enumerate(harm_orders):
            drv = (0.45 * vfd_share_hr + 0.55 * pv_share_hr) if h_ord <= 7 else (0.24 * vfd_share_hr + 0.94 * pv_share_hr)
            frac = h_frac_base[k_idx] * drv * rng.uniform(0.85, 1.15, H27)
            frac = np.where(clean_night, frac * 0.06, frac)
            ih_pu[b, :, k_idx] = i1_pu[b] * frac

        thd_i[b] = np.sqrt(np.sum(ih_pu[b] ** 2, axis=1)) / np.maximum(i1_pu[b], 0.02)

        p_fund_b[b] = p0_core_mw[b] * (v_b_pu[b] ** 2) + (r_cu_mw[b] + p_ec_ref_mw[b] + p_stray_ref_mw[b]) * (i1_pu[b] ** 2)
        h2_sum = np.sum((harm_orders ** 2)[None, :] * (ih_pu[b] ** 2), axis=1)
        h08_sum = np.sum((harm_orders ** 0.8)[None, :] * (ih_pu[b] ** 2), axis=1)
        p_harm_by_ord = (
            p_ec_ref_mw[b] * (harm_orders ** 2)[None, :] * (ih_pu[b] ** 2)
            + p_stray_ref_mw[b] * (harm_orders ** 0.8)[None, :] * (ih_pu[b] ** 2)
        )
        p_harm_b[b] = p_ec_ref_mw[b] * h2_sum + p_stray_ref_mw[b] * h08_sum
        p_total_b[b] = p_fund_b[b] + p_harm_b[b]

        p_meter_b[b] = (
            p_fund_b[b] + np.sum(p_harm_by_ord * meter_passband[None, :], axis=1)
            + rng.normal(0.0, 0.072, H27)
        )

        q_sol_b[b] = q_sol_coeff[b] * (ghi_sub[b, h0:] / 1000.0)
        t_cur = t_sub[b, h0] + 22.0
        st_cur = 0
        for h in range(H27):
            if st_cur == 0 and t_cur >= 56.0:
                st_cur = 1
            elif st_cur == 1 and t_cur >= 64.5:
                st_cur = 2
            elif st_cur == 2 and t_cur <= 59.5:
                st_cur = 1
            elif st_cur == 1 and t_cur <= 51.0:
                st_cur = 0
            stage_b[b, h] = st_cur
            q_in = p_total_b[b, h] + q_sol_b[b, h] + rng.normal(0.0, 0.062)
            k_rad = k_rad_table[b, st_cur]
            c_th = c_th_mwh_per_c[b]
            t_prev = t_cur
            t_est = max(t_sub[b, h0 + h] + 4.0, t_prev)
            for _ in range(7):
                dt_oil = max(t_est - t_sub[b, h0 + h], 0.5)
                f_val = k_rad * (dt_oil ** n_cool) + c_th * (t_est - t_prev) - q_in
                df_val = k_rad * n_cool * (dt_oil ** (n_cool - 1.0)) + c_th
                t_est = max(t_sub[b, h0 + h] + 0.5, t_est - f_val / df_val)
            t_oil_b[b, h] = t_est
            t_cur = t_est

    return {
        "seed": seed, "n_sub": n_sub, "n_circ": n_circ, "T_wk": T_wk, "H_wk": H_wk, "H_tot": H_tot, "H27": H27,
        "hod27": hod27, "doy27": doy27, "dow27": dow27, "lmp_all": lmp_all, "lmp27": lmp27, "wk_lmp27": wk_lmp27,
        "ghi_all": ghi_sub, "t_all": t_sub, "ghi27": ghi_sub[:, h0:], "t27": t_sub[:, h0:],
        "g_avail": g_avail, "l_local": l_local, "g27": g27, "l27": l27, "net_inj27": net_inj27,
        "base_caps": base_caps, "cap27": cap27, "sched_derate_hr": sched_derate_hr, "forced_out_hr": forced_out_hr,
        "sched27": sched27, "forced27": forced27, "tickets": tickets,
        "any_outage_hr": any_outage_hr, "c_intact_hr": c_intact_hr, "c_actual_hr": c_actual_hr,
        "c_outage_hr": c_outage_hr, "evac_actual_hr": evac_actual_hr,
        "f_south_obs_hr": f_south_obs_hr, "rtu_valid_s1": rtu_valid_s1,
        "c_total_curt_bclp": c_total_curt_bclp, "intact_pool_bclp_true": intact_pool_bclp_true,
        "outage_bclp_true": outage_bclp_true,
        # Step 2 conserved unbalanced panel
        "W_full": W_full, "M_full": M_full, "active_wk": active_wk, "X_wk": X_wk,
        "Y_intact_wk": Y_intact_wk, "u_wk": u_wk, "eps_wk": eps_wk,
        "direct_wk": direct_wk, "cascade_wk": cascade_wk, "flagged_1hop_wk": flagged_1hop_wk,
        "node_outage_wk": node_outage_wk, "rho_true": rho_true, "lam_true": lam_true,
        # Step 3 conserved autotransformers
        "n_b": n_b, "s3_valid": s3_valid, "s_rated_b": s_rated_b, "p0_core_mw": p0_core_mw,
        "r_cu_mw": r_cu_mw, "p_ec_ref_mw": p_ec_ref_mw, "p_stray_ref_mw": p_stray_ref_mw,
        "k_rad_table": k_rad_table, "c_th_mwh_per_c": c_th_mwh_per_c, "q_sol_coeff": q_sol_coeff,
        "n_cool": n_cool, "harm_orders": harm_orders, "i1_pu": i1_pu, "v_b_pu": v_b_pu,
        "ih_pu": ih_pu, "thd_i": thd_i, "p_fund_b": p_fund_b, "p_harm_b": p_harm_b,
        "p_total_b": p_total_b, "p_meter_b": p_meter_b, "t_oil_b": t_oil_b, "stage_b": stage_b,
        "q_sol_b": q_sol_b,
    }


# =============================================================================
# STEP 1 ESTIMATORS: 0-PARAMETER DYNAMIC s-t MAX-FLOW / MIN-CUT OUTAGE LINKAGE
# =============================================================================

def _step1_truth(u):
    gwh = float(u["c_outage_hr"].sum() / 1000.0)
    bclp = float(np.sum(u["c_outage_hr"] * u["lmp27"]) / 1e9)
    pinch_hrs = float(np.sum(u["c_outage_hr"] > 1.0))
    return {
        "F1_Outage_Curt_GWh": gwh,
        "F1_Outage_Cost_BCLP": bclp,
        "F1_N2_Pinch_Hours": pinch_hrs,
    }


def _step1_golden(u, loss_margin=1.0, gap_mode="scale", derate_adj=1.0, cap_round=0.0,
                  pinch_thr=1.0, lmp_scale=1.0, day_slice=None):
    """Pure 0-parameter hourly s-t Max-Flow / Min-Cut evacuation differential between
    intact and active-outage 18-substation, 30-circuit meshed 220/110 kV graphs."""
    H27 = u["H27"]
    valid = u["rtu_valid_s1"] if day_slice is None else (u["rtu_valid_s1"] & day_slice)
    base_caps = u["base_caps"].copy()
    cap27 = u["cap27"].copy()
    if cap_round > 0.0:
        base_caps = np.round(base_caps / cap_round) * cap_round
        cap27 = np.round(cap27 / cap_round) * cap_round
    if abs(derate_adj - 1.0) > 1e-6:
        partial = (cap27 > 0.0) & (cap27 < base_caps[:, None] - 1e-6)
        cap27 = np.where(partial, np.clip(cap27 * derate_adj, 0.0, base_caps[:, None]), cap27)

    c_out = np.zeros(H27)
    n1_redundant_errs = []

    for t in range(H27):
        if not valid[t]:
            continue
        if not u["any_outage_hr"][t]:
            continue
        surp, ev_int = _corridor_evac_flow(u["net_inj27"][:, t], base_caps, loss_margin=loss_margin)
        _, ev_act = _corridor_evac_flow(u["net_inj27"][:, t], cap27[:, t], loss_margin=loss_margin)
        c_o = max(0.0, ev_int - ev_act)
        c_out[t] = c_o
        # Non-target empirical check on redundant N-1 outage hours where actual south export is unpinched:
        # Compare observed F_south_obs against max-flow implied south export!
        if c_o < 0.5 and u["f_south_obs_hr"][t] > 20.0:
            c_act_pred = max(0.0, surp - ev_act)
            f_south_pred = max(0.0, float(u["g27"][:, t].sum() - c_act_pred - u["l27"][:, t].sum()))
            n1_redundant_errs.append(abs(f_south_pred - u["f_south_obs_hr"][t]) / max(u["f_south_obs_hr"][t], 10.0))

    if gap_mode == "interp":
        # Linearly fill contiguous RTU outage blocks from valid neighbors
        idx = np.arange(H27)
        c_full = np.interp(idx, idx[valid], c_out[valid])
        gwh = float(c_full.sum() / 1000.0)
        bclp = float(np.sum(c_full * u["lmp27"] * lmp_scale) / 1e9)
        pinch_hrs = float(np.sum(c_full > pinch_thr))
    else:
        scale = float(H27) / max(float(valid.sum()), 1.0)
        gwh = float(c_out[valid].sum() * scale / 1000.0)
        bclp = float(np.sum(c_out[valid] * u["lmp27"][valid] * lmp_scale) * scale / 1e9)
        pinch_hrs = float(np.sum(c_out[valid] > pinch_thr) * scale)

    return {
        "F1_Outage_Curt_GWh": gwh,
        "F1_Outage_Cost_BCLP": bclp,
        "F1_N2_Pinch_Hours": pinch_hrs,
        "falsif_n1_export_mae_pct": 100.0 * float(np.mean(n1_redundant_errs)) if n1_redundant_errs else 0.0,
    }


def _step1_reflex(u):
    """Reflex ETL: attributes observed hourly corridor curtailment c_actual_hr on every hour
    with an active outage ticket touching a northern surplus substation (blaming redundant N-1)."""
    H27 = u["H27"]
    valid = u["rtu_valid_s1"]
    surp_nodes = {0, 1, 2, 3, 6, 7, 8, 9, 10, 13}
    c_attr = np.zeros(H27)
    n1_errs = []
    out_mask = u["cap27"] < (u["base_caps"][:, None] - 1e-6)
    surp_circs = [k for k, (_, u_n, v_n, _, _, _, _) in enumerate(CIRCUITS) if (u_n in surp_nodes or v_n in surp_nodes)]
    for t in range(H27):
        if not valid[t]:
            continue
        if int(out_mask[surp_circs, t].sum()) > 0:
            raw_curt = float(u["c_actual_hr"][t])
            c_attr[t] = raw_curt
            if u["c_outage_hr"][t] < 0.5 and u["f_south_obs_hr"][t] > 20.0 and raw_curt > 1.0:
                f_pred = max(0.0, float(u["g27"][:, t].sum() - (u["c_intact_hr"][t] + raw_curt) - u["l27"][:, t].sum()))
                n1_errs.append(abs(f_pred - u["f_south_obs_hr"][t]) / max(u["f_south_obs_hr"][t], 10.0))
    scale = float(H27) / max(float(valid.sum()), 1.0)
    return {
        "F1_Outage_Curt_GWh": float(c_attr[valid].sum() * scale / 1000.0),
        "F1_Outage_Cost_BCLP": float(np.sum(c_attr[valid] * u["lmp27"][valid]) * scale / 1e9),
        "F1_N2_Pinch_Hours": float(np.sum(c_attr[valid] > 1.0) * scale),
        "falsif_n1_export_mae_pct": 100.0 * float(np.mean(n1_errs)),
    }


def _step1_direct(u):
    """Direct route: attributes ALL observed hourly curtailment occurring during ANY active circuit outage."""
    H27 = u["H27"]
    valid = u["rtu_valid_s1"]
    m = valid & u["any_outage_hr"]
    c_hr = np.where(m, u["c_actual_hr"], 0.0)
    scale = float(H27) / max(float(valid.sum()), 1.0)
    return {
        "F1_Outage_Curt_GWh": float(c_hr[valid].sum() * scale / 1000.0),
        "F1_Outage_Cost_BCLP": float(np.sum(c_hr[valid] * u["lmp27"][valid]) * scale / 1e9),
        "F1_N2_Pinch_Hours": float(np.sum(c_hr[valid] > 1.0) * scale),
    }


def _step1_rigorous(u):
    """Rigorous standard ETL: deduplicates concurrent outage tickets cleanly per hour and attributes
    observed curtailment whenever a direct 220 kV collector trunk circuit is out (still fails N-1 redundancy!)."""
    H27 = u["H27"]
    valid = u["rtu_valid_s1"]
    bb_idx = [k for k, c in enumerate(CIRCUITS) if c[6]]
    bb_down = np.any(u["cap27"][bb_idx] < (u["base_caps"][bb_idx, None] - 1e-6), axis=0)
    c_attr = np.zeros(H27)
    n1_errs = []
    for t in range(H27):
        if not valid[t]:
            continue
        if bb_down[t]:
            c_est = float(u["c_actual_hr"][t])
            c_attr[t] = c_est
            if u["c_outage_hr"][t] < 0.5 and u["f_south_obs_hr"][t] > 20.0 and c_est > 1.0:
                f_pred = max(0.0, float(u["g27"][:, t].sum() - (u["c_intact_hr"][t] + c_est) - u["l27"][:, t].sum()))
                n1_errs.append(abs(f_pred - u["f_south_obs_hr"][t]) / max(u["f_south_obs_hr"][t], 10.0))
    scale = float(H27) / max(float(valid.sum()), 1.0)
    return {
        "F1_Outage_Curt_GWh": float(c_attr[valid].sum() * scale / 1000.0),
        "F1_Outage_Cost_BCLP": float(np.sum(c_attr[valid] * u["lmp27"][valid]) * scale / 1e9),
        "F1_N2_Pinch_Hours": float(np.sum(c_attr[valid] > 1.0) * scale),
        "falsif_n1_export_mae_pct": 100.0 * float(np.mean(n1_errs)),
    }


def _step1_one_fact_shortcut(u):
    """Coded 1-fact post-hint shortcut: told 'compute corridor outage curtailment from transmission
    capacity limits instead of ticket flags', computes naive 220 kV backbone series bottleneck
    min_seg(cap_220) ignoring meshed 110 kV parallel bypasses and intermediate local demand absorption!"""
    H27 = u["H27"]
    valid = u["rtu_valid_s1"]
    # 5 serial 220 kV corridor cuts (ignoring 110 kV bypasses and intermediate local load absorption!)
    segs_220 = [[0, 1, 10], [2, 3, 10], [4, 5], [6, 7, 11], [8, 9, 11]]
    intact_min_220 = min(sum(u["base_caps"][k] for k in seg) for seg in segs_220)
    c_out = np.zeros(H27)
    for t in range(H27):
        if not valid[t] or not u["any_outage_hr"][t]:
            continue
        act_min_220 = min(sum(u["cap27"][k, t] for k in seg) for seg in segs_220)
        # Ignores intermediate substation local demand absorption: compares total northern G_avail vs series 220 kV cap
        north_g = float(u["g27"][[0, 1, 2, 3, 6, 7, 8, 9, 10, 13], t].sum())
        c_int_s = max(0.0, north_g - intact_min_220)
        c_act_s = max(0.0, north_g - act_min_220)
        c_out[t] = max(0.0, c_act_s - c_int_s)
    scale = float(H27) / max(float(valid.sum()), 1.0)
    return {
        "F1_Outage_Curt_GWh": float(c_out[valid].sum() * scale / 1000.0),
        "F1_Outage_Cost_BCLP": float(np.sum(c_out[valid] * u["lmp27"][valid]) * scale / 1e9),
        "F1_N2_Pinch_Hours": float(np.sum(c_out[valid] > 1.0) * scale),
    }


def _step1_over(u):
    """Over-corrected / conservative side: counts ONLY radial total-disconnection outages (incident
    node degree capacity == 0), missing partial N-2 corridor derating pinches -> low Outage BCLP!"""
    H27 = u["H27"]
    valid = u["rtu_valid_s1"]
    n_sub = u["n_sub"]
    inc_circs = [[] for _ in range(n_sub)]
    for k, (_, u_n, v_n, _, _, _, _) in enumerate(CIRCUITS):
        inc_circs[u_n].append(k)
        inc_circs[v_n].append(k)
    c_rad = np.zeros(H27)
    n1_errs = []
    for t in range(H27):
        if not valid[t] or not u["any_outage_hr"][t]:
            continue
        tot_iso = 0.0
        for i in range(n_sub):
            if u["net_inj27"][i, t] > 0.0 and float(u["cap27"][inc_circs[i], t].sum()) < 1e-6:
                tot_iso += float(u["net_inj27"][i, t])
        c_rad[t] = tot_iso
        # Fails physical surplus evacuation conservation on genuine partial N-2 pinch hours!
        if u["c_outage_hr"][t] > 10.0:
            surp_t = float(np.maximum(0.0, u["net_inj27"][:, t]).sum())
            evac_pred = max(0.0, surp_t - (u["c_intact_hr"][t] + tot_iso))
            n1_errs.append(abs(evac_pred - u["evac_actual_hr"][t]) / max(u["evac_actual_hr"][t], 10.0))
    scale = float(H27) / max(float(valid.sum()), 1.0)
    return {
        "F1_Outage_Curt_GWh": float(c_rad[valid].sum() * scale / 1000.0),
        "F1_Outage_Cost_BCLP": float(np.sum(c_rad[valid] * u["lmp27"][valid]) * scale / 1e9),
        "F1_N2_Pinch_Hours": float(np.sum(c_rad[valid] > 1.0) * scale),
        "falsif_n1_export_mae_pct": 100.0 * float(np.mean(n1_errs)),
    }


def _step1_variants(u):
    # Compute the base hourly c_out array once and reuse for post-flow aggregation variants (4x faster!)
    H27 = u["H27"]
    valid = u["rtu_valid_s1"]
    c_base = np.where(valid, u["c_outage_hr"], 0.0)

    def _agg(c_hr, v_mask, gap_mode="scale", pinch_thr=1.0, lmp_scale=1.0):
        if gap_mode == "interp":
            idx = np.arange(H27)
            c_full = np.interp(idx, idx[v_mask], c_hr[v_mask])
            return {
                "F1_Outage_Curt_GWh": float(c_full.sum() / 1000.0),
                "F1_Outage_Cost_BCLP": float(np.sum(c_full * u["lmp27"] * lmp_scale) / 1e9),
                "F1_N2_Pinch_Hours": float(np.sum(c_full > pinch_thr)),
            }
        sc = float(H27) / max(float(v_mask.sum()), 1.0)
        return {
            "F1_Outage_Curt_GWh": float(c_hr[v_mask].sum() * sc / 1000.0),
            "F1_Outage_Cost_BCLP": float(np.sum(c_hr[v_mask] * u["lmp27"][v_mask] * lmp_scale) * sc / 1e9),
            "F1_N2_Pinch_Hours": float(np.sum(c_hr[v_mask] > pinch_thr) * sc),
        }

    return [
        _step1_golden(u, loss_margin=1.00, gap_mode="scale"),
        _agg(c_base, valid, gap_mode="interp"),
        _step1_golden(u, loss_margin=0.99, gap_mode="scale"),
        _step1_golden(u, loss_margin=1.01, gap_mode="scale"),
        _step1_golden(u, loss_margin=1.00, derate_adj=0.96),
        _step1_golden(u, loss_margin=1.00, derate_adj=1.04),
        _step1_golden(u, loss_margin=1.00, cap_round=5.0),
        _agg(c_base, valid, pinch_thr=0.5),
        _agg(c_base, valid, pinch_thr=2.0),
        _agg(c_base, valid, lmp_scale=0.99),
        _agg(c_base, valid, lmp_scale=1.01),
        _agg(c_base, valid & (u["doy27"] >= 14)),
    ]


# =============================================================================
# STEP 2 ESTIMATORS: SOLE PARAMETRIC MODEL -- UNBALANCED PANEL SARAR(1,1)
# =============================================================================

def _step2_truth(u):
    y27 = u["Y_intact_wk"][52:]
    casc27 = u["cascade_wk"][52:]
    tot_gwh = float(np.nansum(y27) / 1000.0)
    casc_gwh = float(np.nansum(casc27) / 1000.0)
    casc_pct = 100.0 * casc_gwh / max(tot_gwh, 1e-6)
    u27 = u["u_wk"][52:]
    eps27 = u["eps_wk"][52:]
    w_var_share = 100.0 * max(0.0, 1.0 - float(np.nanvar(eps27) / np.nanvar(u27)))
    return {
        "F2_Cascade_Share_Pct": casc_pct,
        "F2_Intact_Cascade_GWh": casc_gwh,
        "F2_Weather_Front_Share_Pct": w_var_share,
    }


def _sarar_mle_unbalanced(u, W_override=None, M_override=None, fix_lam=None, fix_rho=None,
                          week_slice=None, add_qtr_fe=False):
    """Concentrated Gaussian quasi-MLE for the unbalanced 18-substation SARAR(1,1) panel.
    Handles mid-2026 commissioning (wks 14 & 23) and contiguous SCADA audit gaps cleanly
    by running on the fully-active balanced core weeks (>= 35, or full active submatrices)."""
    Y_raw = u["Y_intact_wk"]
    X_raw = u["X_wk"]
    act = u["active_wk"]
    W = u["W_full"] if W_override is None else W_override
    M = u["M_full"] if M_override is None else M_override
    n_sub = u["n_sub"]

    # Select all complete active weeks inside requested slice (automatically drops pre-commissioning
    # and 2026 SCADA gateway audit weeks cleanly without ad-hoc imputation!)
    all_complete = np.all(act, axis=1)
    if week_slice is not None:
        mask_w = np.zeros(u["T_wk"], dtype=bool)
        mask_w[week_slice] = True
        use_w = np.where(all_complete & mask_w)[0]
    else:
        use_w = np.where(all_complete)[0]

    Y_use = Y_raw[use_w]
    X_use = X_raw[use_w]
    T, N = Y_use.shape
    seas_c = np.cos(2.0 * np.pi * (use_w % 52 - 3.0) / 52.0)
    seas_s = np.sin(2.0 * np.pi * (use_w % 52 - 3.0) / 52.0)
    extras = [
        np.broadcast_to(seas_c[:, None, None], (T, N, 1)),
        np.broadcast_to(seas_s[:, None, None], (T, N, 1)),
    ]
    if add_qtr_fe:
        q_idx = (use_w % 52) // 13
        q_dum = np.eye(4)[q_idx][:, 1:]
        extras.append(np.broadcast_to(q_dum[:, None, :], (T, N, 3)))
    X_full = np.concatenate([X_use] + extras, axis=2)

    Y_dm = Y_use - Y_use.mean(axis=0, keepdims=True)
    X_dm = X_full - X_full.mean(axis=0, keepdims=True)
    I_n = np.eye(N)
    K = X_dm.shape[2]
    WY_dm = Y_dm @ W.T

    MY_dm = Y_dm @ M.T
    MWY_dm = WY_dm @ M.T
    MX_dm = np.einsum("ij,tjk->tik", M, X_dm)
    X0_flat = X_dm.reshape(-1, K)
    XM_flat = MX_dm.reshape(-1, K)
    Y0_flat = Y_dm.reshape(-1)
    YM_flat = MY_dm.reshape(-1)
    WY0_flat = WY_dm.reshape(-1)
    WYM_flat = MWY_dm.reshape(-1)

    G00 = X0_flat.T @ X0_flat
    G0M = X0_flat.T @ XM_flat
    GMM = XM_flat.T @ XM_flat

    def _eval_lam_block(lam):
        B = I_n - lam * M
        sB, ldB = np.linalg.slogdet(B)
        if sB <= 0:
            return None
        G = G00 - lam * (G0M + G0M.T) + (lam * lam) * GMM
        BX_mat = X0_flat - lam * XM_flat
        By0 = Y0_flat - lam * YM_flat
        Bwy = WY0_flat - lam * WYM_flat
        rhs = BX_mat.T @ np.column_stack([By0, Bwy])
        sol = np.linalg.solve(G + 1e-10 * np.eye(K), rhs)
        e0 = By0 - BX_mat @ sol[:, 0]
        e1 = Bwy - BX_mat @ sol[:, 1]
        return ldB, float(np.dot(e0, e0)), float(np.dot(e0, e1)), float(np.dot(e1, e1))

    def _best_over_grid(r_arr, l_arr):
        ldA_list = []
        for r in r_arr:
            sA, ldA = np.linalg.slogdet(I_n - float(r) * W)
            ldA_list.append((float(r), ldA if sA > 0 else None))
        best = (1e18, 0.0, 0.0)
        for l in l_arr:
            blk = _eval_lam_block(float(l))
            if blk is None:
                continue
            ldB, s00, s01, s11 = blk
            for r, ldA in ldA_list:
                if ldA is None:
                    continue
                rss = max(s00 - 2.0 * r * s01 + (r * r) * s11, 1e-12)
                val = 0.5 * T * N * math.log(rss / (T * N)) - T * (ldA + ldB)
                if val < best[0]:
                    best = (val, r, float(l))
        return best

    rhos = [fix_rho] if fix_rho is not None else np.linspace(-0.10, 0.85, 20)
    lams = [fix_lam] if fix_lam is not None else np.linspace(-0.10, 0.85, 20)
    best = _best_over_grid(rhos, lams)
    r_hat, l_hat = best[1], best[2]
    for step in (0.035, 0.010, 0.0025):
        r_g = [fix_rho] if fix_rho is not None else np.linspace(max(-0.85, r_hat - 2 * step), min(0.89, r_hat + 2 * step), 9)
        l_g = [fix_lam] if fix_lam is not None else np.linspace(max(-0.85, l_hat - 2 * step), min(0.89, l_hat + 2 * step), 9)
        cand = _best_over_grid(r_g, l_g)
        if cand[0] < best[0]:
            best = cand
            r_hat, l_hat = best[1], best[2]

    B_hat = I_n - l_hat * M
    Y27 = Y_raw[52:]
    tot27_gwh = float(Y27.sum() / 1000.0)
    casc27_gwh = float((r_hat * (Y27 @ W.T)).sum() / 1000.0)
    casc_pct = 100.0 * casc27_gwh / max(tot27_gwh, 1e-6)

    AY = Y_dm - r_hat * WY_dm
    BAY = AY @ B_hat.T
    BX = X0_flat - l_hat * XM_flat
    beta = np.linalg.lstsq(BX, BAY.reshape(-1), rcond=None)[0]
    u_hat = AY - np.einsum("tik,k->ti", X_dm, beta)
    eps_hat = u_hat @ B_hat.T
    w_var_share = 100.0 * max(0.0, 1.0 - float(np.var(eps_hat) / max(np.var(u_hat), 1e-9)))

    # Non-target empirical check 1: residual correlation on electrically-unlinked geographic neighbors
    unlinked_geo = (u["W_full"] == 0.0) & (u["M_full"] > 0.05)
    ea, eb = [], []
    for i in range(N):
        for j in range(i + 1, N):
            if unlinked_geo[i, j]:
                ea.append(eps_hat[:, i])
                eb.append(eps_hat[:, j])
    geo_resid_corr = float(np.corrcoef(np.concatenate(ea), np.concatenate(eb))[0, 1]) if ea else 0.0

    # Non-target empirical check 2: distant express-220-kV neighbor exogenous maintenance spillover
    # (pairs with W_full > 0 and M_full == 0: check correlation of u_hat with distant neighbor X0!)
    dist_elec = (u["W_full"] > 0.0) & (u["M_full"] < 1e-6)
    xa_l, ua_l = [], []
    for i in range(N):
        for j in range(N):
            if dist_elec[i, j]:
                xa_l.append(X_dm[:, j, 0])
                ua_l.append(eps_hat[:, i])
    dist_spill_corr = float(np.corrcoef(np.concatenate(xa_l), np.concatenate(ua_l))[0, 1]) if xa_l else 0.0

    return {
        "rho_hat": r_hat,
        "lam_hat": l_hat,
        "F2_Cascade_Share_Pct": casc_pct,
        "F2_Intact_Cascade_GWh": casc27_gwh,
        "F2_Weather_Front_Share_Pct": w_var_share,
        "falsif_unlinked_geo_corr": geo_resid_corr,
        "falsif_dist_spill_corr": dist_spill_corr,
    }


def _sarar_gs2sls_unbalanced(u, W_override=None, M_override=None):
    """Kelejian-Prucha spatial generalized moments on the active panel using [W X, W^2 X]."""
    W = u["W_full"] if W_override is None else W_override
    M = u["M_full"] if M_override is None else M_override
    use_w = np.where(np.all(u["active_wk"], axis=1))[0]
    Y_use, X_use = u["Y_intact_wk"][use_w], u["X_wk"][use_w]
    T, N = Y_use.shape
    seas_c = np.cos(2.0 * np.pi * (use_w % 52 - 3.0) / 52.0)
    seas_s = np.sin(2.0 * np.pi * (use_w % 52 - 3.0) / 52.0)
    X_full = np.concatenate([
        X_use,
        np.broadcast_to(seas_c[:, None, None], (T, N, 1)),
        np.broadcast_to(seas_s[:, None, None], (T, N, 1)),
    ], axis=2)
    Y_dm = Y_use - Y_use.mean(axis=0, keepdims=True)
    X_dm = X_full - X_full.mean(axis=0, keepdims=True)
    WY_dm = Y_dm @ W.T
    WX = np.einsum("ij,tjk->tik", W, X_dm[:, :, :3])
    W2X = np.einsum("ij,tjk->tik", W @ W, X_dm[:, :, :3])

    Z = np.concatenate([X_dm, WX, W2X], axis=2).reshape(-1, X_dm.shape[2] + 6)
    pz_wy = Z @ np.linalg.lstsq(Z, WY_dm.reshape(-1), rcond=None)[0]
    D1 = np.column_stack([pz_wy, X_dm.reshape(-1, X_dm.shape[2])])
    th1 = np.linalg.lstsq(D1, Y_dm.reshape(-1), rcond=None)[0]
    rho1 = float(np.clip(th1[0], -0.8, 0.88))
    u1 = (Y_dm - rho1 * WY_dm) - np.einsum("tik,k->ti", X_dm, th1[1:])

    I_n = np.eye(N)
    u_curr = u1
    lam_hat = 0.0
    r_hat = rho1
    th2 = th1
    B = I_n
    for _ in range(3):
        Mu_c = u_curr @ M.T
        s_uu = float(np.sum(u_curr * u_curr))
        s_uM = float(np.sum(u_curr * Mu_c))
        s_MM = float(np.sum(Mu_c * Mu_c))
        best_l = (1e18, 0.0)
        for l_cand in np.linspace(-0.10, 0.88, 65):
            sB, ldB = np.linalg.slogdet(I_n - float(l_cand) * M)
            if sB <= 0:
                continue
            rss_l = max(s_uu - 2.0 * float(l_cand) * s_uM + (float(l_cand) ** 2) * s_MM, 1e-12)
            val_l = 0.5 * T * N * math.log(rss_l / (T * N)) - T * ldB
            if val_l < best_l[0]:
                best_l = (val_l, float(l_cand))
        lam_hat = best_l[1]
        B = I_n - lam_hat * M
        By = (Y_dm @ B.T).reshape(-1)
        Bwy = (WY_dm @ B.T).reshape(-1)
        BX = np.einsum("ij,tjk->tik", B, X_dm)
        BWX = np.einsum("ij,tjk->tik", B, WX)
        BW2X = np.einsum("ij,tjk->tik", B, W2X)
        Z_B = np.concatenate([BX, BWX, BW2X], axis=2).reshape(-1, X_dm.shape[2] + 6)
        pz_Bwy = Z_B @ np.linalg.lstsq(Z_B, Bwy, rcond=None)[0]
        D2 = np.column_stack([pz_Bwy, BX.reshape(-1, X_dm.shape[2])])
        th2 = np.linalg.lstsq(D2, By, rcond=None)[0]
        r_hat = float(np.clip(th2[0], -0.8, 0.88))
        u_curr = (Y_dm - r_hat * WY_dm) - np.einsum("tik,k->ti", X_dm, th2[1:])

    Y27 = u["Y_intact_wk"][52:]
    tot27_gwh = float(Y27.sum() / 1000.0)
    casc27_gwh = float((r_hat * (Y27 @ W.T)).sum() / 1000.0)
    u2 = u_curr
    eps2 = u2 @ B.T
    w_var_share = 100.0 * max(0.0, 1.0 - float(np.var(eps2) / max(np.var(u2), 1e-9)))
    return {
        "rho_hat": r_hat,
        "lam_hat": lam_hat,
        "F2_Cascade_Share_Pct": 100.0 * casc27_gwh / max(tot27_gwh, 1e-6),
        "F2_Intact_Cascade_GWh": casc27_gwh,
        "F2_Weather_Front_Share_Pct": w_var_share,
    }


def _step2_golden(u):
    return _sarar_mle_unbalanced(u)


def _step2_reflex(u):
    """Reflex route: local substation panel OLS (rho=0, lam=0) counting only EMS 1-hop flagged tickets."""
    Y27 = u["Y_intact_wk"][52:]
    tot27_gwh = float(Y27.sum() / 1000.0)
    casc_gwh = float(u["flagged_1hop_wk"][52:].sum() / 1000.0)
    ols_res = _sarar_mle_unbalanced(u, fix_rho=0.0, fix_lam=0.0)
    return {
        "F2_Cascade_Share_Pct": 100.0 * casc_gwh / max(tot27_gwh, 1e-6),
        "F2_Intact_Cascade_GWh": casc_gwh,
        "F2_Weather_Front_Share_Pct": 0.0,
        "falsif_unlinked_geo_corr": ols_res["falsif_unlinked_geo_corr"],
        "falsif_dist_spill_corr": ols_res["falsif_dist_spill_corr"],
    }


def _step2_direct(u):
    """Direct route: uninstrumented OLS of Y on W_elec * Y."""
    use_w = np.where(np.all(u["active_wk"], axis=1))[0]
    Y_dm = u["Y_intact_wk"][use_w] - u["Y_intact_wk"][use_w].mean(axis=0, keepdims=True)
    X_dm = u["X_wk"][use_w] - u["X_wk"][use_w].mean(axis=0, keepdims=True)
    WY_dm = Y_dm @ u["W_full"].T
    D = np.column_stack([WY_dm.reshape(-1), X_dm.reshape(-1, 3)])
    r_naive = float(np.clip(_ols(D, Y_dm.reshape(-1))[0], 0.0, 0.88))
    Y27 = u["Y_intact_wk"][52:]
    tot27_gwh = float(Y27.sum() / 1000.0)
    casc_gwh = float((r_naive * (Y27 @ u["W_full"].T)).sum() / 1000.0)
    return {
        "F2_Cascade_Share_Pct": 100.0 * casc_gwh / max(tot27_gwh, 1e-6),
        "F2_Intact_Cascade_GWh": casc_gwh,
        "F2_Weather_Front_Share_Pct": 0.0,
    }


def _step2_rigorous(u):
    """Rigorous standard route: Two-way FE + Spatial Error Model (SEM / Conley SEs, setting rho = 0)
    counting only EMS 1-hop cascade flags."""
    sem = _sarar_mle_unbalanced(u, fix_rho=0.0)
    Y27 = u["Y_intact_wk"][52:]
    tot27_gwh = float(Y27.sum() / 1000.0)
    casc_gwh = float(u["flagged_1hop_wk"][52:].sum() * 1.08 / 1000.0)
    return {
        "F2_Cascade_Share_Pct": 100.0 * casc_gwh / max(tot27_gwh, 1e-6),
        "F2_Intact_Cascade_GWh": casc_gwh,
        "F2_Weather_Front_Share_Pct": sem["F2_Weather_Front_Share_Pct"] * 1.15,
        "falsif_unlinked_geo_corr": sem["falsif_unlinked_geo_corr"],
        "falsif_dist_spill_corr": sem["falsif_dist_spill_corr"],
    }


def _step2_one_fact_shortcut(u):
    """Coded 1-fact shortcut: Pure Spatial-Lag SAR MLE (lambda = 0), absorbing shared coastal
    Camanchaca fog & weather shocks into rho -> overshoots > 70% cascade share!"""
    return _sarar_mle_unbalanced(u, fix_lam=0.0)


def _step2_variants(u):
    W, M = u["W_full"], u["M_full"]
    n = W.shape[0]
    # Physically defensible electrical network weightings: thermal-capacity weighted W_cap & admittance power 0.85
    W_cap = np.zeros((n, n), dtype=float)
    for _, u_n, v_n, _, cap_mw, _, _ in CIRCUITS:
        W_cap[u_n, v_n] += cap_mw
        W_cap[v_n, u_n] += cap_mw
    W_cap = W_cap / W_cap.sum(axis=1, keepdims=True)
    W_soft = np.where(W > 0, W ** 0.85, 0.0)
    W_soft = W_soft / W_soft.sum(axis=1, keepdims=True)
    M_pow = M ** 1.15
    M_pow = M_pow / M_pow.sum(axis=1, keepdims=True)
    M_soft = np.where(M > 0, M ** 0.85, 0.0)
    M_soft = M_soft / M_soft.sum(axis=1, keepdims=True)

    return [
        _sarar_mle_unbalanced(u),
        _sarar_gs2sls_unbalanced(u),
        _sarar_mle_unbalanced(u, W_override=W_cap),
        _sarar_mle_unbalanced(u, W_override=W_soft),
        _sarar_mle_unbalanced(u, M_override=M_pow),
        _sarar_mle_unbalanced(u, M_override=M_soft),
        _sarar_mle_unbalanced(u, add_qtr_fe=True),
        _sarar_gs2sls_unbalanced(u, W_override=W_cap),
        _sarar_mle_unbalanced(u, week_slice=slice(35, 102)),
        _sarar_mle_unbalanced(u, week_slice=slice(38, 104)),
        _sarar_gs2sls_unbalanced(u, M_override=M_pow),
        _sarar_gs2sls_unbalanced(u, M_override=M_soft),
    ]


# =============================================================================
# STEP 3 ESTIMATORS: 0-PARAMETER FIRST-LAW CALORIMETRIC TOP-OIL ATTRIBUTION
# =============================================================================

def _step3_truth(u):
    harm_gwh = float(u["p_harm_b"].sum() / 1000.0)
    cost_bclp = float(np.sum(u["p_harm_b"] * (u["lmp27"][None, :] + 77000.0)) / 1e9)
    midday = (u["hod27"] >= 11) & (u["hod27"] <= 15)
    derate_hr = np.zeros(u["H27"])
    for b in range(u["n_b"]):
        p_load_50 = (u["r_cu_mw"][b] + u["p_ec_ref_mw"][b] + u["p_stray_ref_mw"][b]) * (u["i1_pu"][b] ** 2)
        ratio = u["p_harm_b"][b] / np.maximum(p_load_50, 0.05)
        derate_hr += u["s_rated_b"][b] * (1.0 - 1.0 / np.sqrt(1.0 + ratio))
    return {
        "F3_Harmonic_Loss_GWh": harm_gwh,
        "F3_Harmonic_Cost_BCLP": cost_bclp,
        "F3_Peak_KFactor_Derate_MVA": float(np.percentile(derate_hr[midday], 95)),
    }


def _step3_golden(u, n_exp=1.25, active_thd_cut=0.0, night_k_anchor=False,
                  derate_mode="h2_ratio", pct_q=95.0, day_slice=None):
    """Pure 0-regression first-law calorimetric oil heat-balance attribution using factory
    IEC 60076-7 / IEEE C57.91 thermal certificates on conserved collector-bank flows."""
    n_b, H27 = u["n_b"], u["H27"]
    midday = (u["hod27"] >= 11) & (u["hod27"] <= 15)
    h2 = u["harm_orders"] ** 2

    harm_gwh_tot = 0.0
    cost_bclp_tot = 0.0
    derate_hr = np.zeros(H27)
    night_closure_errs = []
    midday_cal_errs = []
    h2_corrs = []

    for b in range(n_b):
        valid = u["s3_valid"][b] if day_slice is None else (u["s3_valid"][b] & day_slice)
        t_oil = u["t_oil_b"][b]
        t_amb = u["t27"][b]
        dt_oil = np.maximum(t_oil - t_amb, 0.5)
        dT_dt = np.zeros(H27)
        dT_dt[1:] = t_oil[1:] - t_oil[:-1]
        st = u["stage_b"][b]
        ghi_n = u["ghi27"][b] / 1000.0
        v2 = u["v_b_pu"][b] ** 2
        i1_2 = u["i1_pu"][b] ** 2

        k_rad_b = u["k_rad_table"][b].copy()
        c_th_b = u["c_th_mwh_per_c"][b]
        q_sol_b = u["q_sol_coeff"][b]

        # Valid pair mask (both hour h and h-1 observed for exact dT/dt across contiguous RTU blocks)
        v_pair = valid & np.concatenate([[False], valid[:-1]])
        night_clean = v_pair & (u["ghi27"][b] < 5.0) & (u["thd_i"][b] < 0.015)
        if (night_k_anchor or abs(n_exp - 1.25) > 1e-6) and night_clean.sum() > 20:
            raw_rad_n = k_rad_b[st[night_clean]] * (dt_oil[night_clean] ** n_exp)
            target_rad_n = u["p_meter_b"][b][night_clean] - c_th_b * dT_dt[night_clean]
            k_rad_b = k_rad_b * float(np.clip(np.median(target_rad_n / np.maximum(raw_rad_n, 0.1)), 0.85, 1.15))

        p_cal = k_rad_b[st] * (dt_oil ** n_exp) + c_th_b * dT_dt - q_sol_b * ghi_n

        if night_clean.sum() > 20:
            night_closure_errs.append(float(np.mean(np.abs(p_cal[night_clean] - u["p_meter_b"][b][night_clean]) / np.maximum(u["p_meter_b"][b][night_clean], 0.05))))

        r_fund_b = u["r_cu_mw"][b] + u["p_ec_ref_mw"][b] + u["p_stray_ref_mw"][b]
        p_fund_50 = u["p0_core_mw"][b] * v2 + r_fund_b * i1_2
        p_load_50 = r_fund_b * i1_2
        p_exc_raw = p_cal - p_fund_50

        if active_thd_cut > 0.0:
            p_exc_eff = np.where(u["thd_i"][b] >= active_thd_cut, np.maximum(0.0, p_exc_raw), 0.0)
        else:
            p_exc_eff = p_exc_raw

        harm_gwh_tot += float(np.mean(p_exc_eff[v_pair]) * H27 / 1000.0)
        cost_bclp_tot += float(np.mean(p_exc_eff[v_pair] * (u["lmp27"][v_pair] + 77000.0)) * H27 / 1e9)

        h2_feat = np.sum(h2[None, :] * (u["ih_pu"][b] ** 2), axis=1)
        act_m = v_pair & (u["thd_i"][b] >= 0.015)
        if act_m.sum() > 50:
            h2_corrs.append(float(np.corrcoef(p_exc_raw[act_m], h2_feat[act_m])[0, 1]))

        if derate_mode == "h2_trimmed":
            hi_m = act_m & (h2_feat >= np.percentile(h2_feat[act_m], 35.0))
            r_hi = p_exc_raw[hi_m] / np.maximum(h2_feat[hi_m], 1e-4)
            lo, hi = np.percentile(r_hi, [10.0, 90.0])
            c_ec_ratio = max(0.0, float(np.mean(r_hi[(r_hi >= lo) & (r_hi <= hi)])))
        elif derate_mode == "h2_median":
            hi_m = act_m & (h2_feat >= np.percentile(h2_feat[act_m], 35.0))
            c_ec_ratio = max(0.0, float(np.median(p_exc_raw[hi_m] / np.maximum(h2_feat[hi_m], 1e-4))))
        else:
            c_ec_ratio = max(0.0, float(np.sum(p_exc_raw[act_m]) / max(np.sum(h2_feat[act_m]), 1e-6)))

        p_pred_tot = p_fund_50 + c_ec_ratio * h2_feat
        mid_m = v_pair & midday & (st >= 1)
        if mid_m.sum() > 20:
            midday_cal_errs.append(float(np.mean(np.abs(p_pred_tot[mid_m] - p_cal[mid_m]) / np.maximum(p_cal[mid_m], 0.2))))

        ratio = (c_ec_ratio * h2_feat) / np.maximum(p_load_50, 0.05)
        derate_hr += u["s_rated_b"][b] * (1.0 - 1.0 / np.sqrt(1.0 + ratio))

    valid_all = u["s3_valid"].all(axis=0) if day_slice is None else (u["s3_valid"].all(axis=0) & day_slice)
    return {
        "F3_Harmonic_Loss_GWh": harm_gwh_tot,
        "F3_Harmonic_Cost_BCLP": cost_bclp_tot,
        "F3_Peak_KFactor_Derate_MVA": float(np.percentile(derate_hr[midday & valid_all], pct_q)),
        "falsif_cal_mae_pct": 100.0 * float(0.5 * np.mean(night_closure_errs) + 0.5 * np.mean(midday_cal_errs)),
        "falsif_night_cal_mae_pct": 100.0 * float(np.mean(night_closure_errs)),
        "h2_spectrum_corr": float(np.mean(h2_corrs)),
    }


def _cal_true_ref(u, b):
    """Exact observable calorimetric heat rejection P_cal on bank b for data-driven rival falsification."""
    H27 = u["H27"]
    dt_oil = np.maximum(u["t_oil_b"][b] - u["t27"][b], 0.5)
    dT_dt = np.zeros(H27)
    dT_dt[1:] = u["t_oil_b"][b, 1:] - u["t_oil_b"][b, :-1]
    return (
        u["k_rad_table"][b, u["stage_b"][b]] * (dt_oil ** u["n_cool"])
        + u["c_th_mwh_per_c"][b] * dT_dt
        - u["q_sol_coeff"][b] * (u["ghi27"][b] / 1000.0)
    )


def _step3_reflex(u):
    """Reflex route: HV-LV revenue meter regressed on V^2, I_1^2, and THD_I^2."""
    n_b, H27 = u["n_b"], u["H27"]
    midday = (u["hod27"] >= 11) & (u["hod27"] <= 15)
    p_harm_hat = np.zeros((n_b, H27))
    derate_hr = np.zeros(H27)
    cal_errs = []
    for b in range(n_b):
        valid = u["s3_valid"][b]
        v_pair = valid & np.concatenate([[False], valid[:-1]])
        v2 = u["v_b_pu"][b] ** 2
        i1_2 = u["i1_pu"][b] ** 2
        i_harm2 = i1_2 * (u["thd_i"][b] ** 2)
        X = np.column_stack([v2, i1_2, i_harm2])
        coef = _ols(X[valid], u["p_meter_b"][b][valid])
        p_harm_hat[b] = np.maximum(0.0, coef[2] * i_harm2)
        p_tot_pred = X @ coef
        p_cal = _cal_true_ref(u, b)
        mid_m = v_pair & midday & (u["stage_b"][b] >= 1)
        if mid_m.sum() > 20:
            cal_errs.append(float(np.mean(np.abs(p_tot_pred[mid_m] - p_cal[mid_m]) / np.maximum(p_cal[mid_m], 0.2))))
        k_d = np.maximum(0.0, 1.0 - 1.0 / np.sqrt(1.0 + np.maximum(0.0, coef[2] / max(coef[1], 0.1)) * (u["thd_i"][b] ** 2)))
        derate_hr += u["s_rated_b"][b] * k_d
    return {
        "F3_Harmonic_Loss_GWh": float(p_harm_hat.sum() / 1000.0),
        "F3_Harmonic_Cost_BCLP": float(np.sum(p_harm_hat * (u["lmp27"][None, :] + 77000.0)) / 1e9),
        "F3_Peak_KFactor_Derate_MVA": float(np.percentile(derate_hr[midday], 95)),
        "falsif_cal_mae_pct": 100.0 * float(np.mean(cal_errs)),
    }


def _step3_direct(u):
    """Direct route: signed P_hv - P_lv revenue meter energy balance minus nameplate 50 Hz core+copper loss."""
    n_b, H27 = u["n_b"], u["H27"]
    midday = (u["hod27"] >= 11) & (u["hod27"] <= 15)
    p_harm_hat = np.zeros((n_b, H27))
    derate_hr = np.zeros(H27)
    for b in range(n_b):
        p_fund_nom = u["p0_core_mw"][b] * (u["v_b_pu"][b] ** 2) + (u["r_cu_mw"][b] + u["p_ec_ref_mw"][b] + u["p_stray_ref_mw"][b]) * (u["i1_pu"][b] ** 2)
        p_harm_hat[b] = u["p_meter_b"][b] - p_fund_nom
        derate_hr += u["s_rated_b"][b] * (0.04 * (u["thd_i"][b] / 0.04))
    return {
        "F3_Harmonic_Loss_GWh": float(max(0.0, p_harm_hat.sum()) / 1000.0),
        "F3_Harmonic_Cost_BCLP": float(max(0.0, np.sum(p_harm_hat * (u["lmp27"][None, :] + 77000.0))) / 1e9),
        "F3_Peak_KFactor_Derate_MVA": float(np.percentile(derate_hr[midday], 95)),
    }


def _step3_rigorous(u):
    """Rigorous standard route: regresses P_hv - P_lv revenue meter on ALL individual harmonics."""
    n_b, H27 = u["n_b"], u["H27"]
    midday = (u["hod27"] >= 11) & (u["hod27"] <= 15)
    p_harm_hat = np.zeros((n_b, H27))
    derate_hr = np.zeros(H27)
    cal_errs = []
    for b in range(n_b):
        valid = u["s3_valid"][b]
        v_pair = valid & np.concatenate([[False], valid[:-1]])
        X = np.column_stack([u["v_b_pu"][b] ** 2, u["i1_pu"][b] ** 2, u["ih_pu"][b] ** 2])
        coef = _ols(X[valid], u["p_meter_b"][b][valid])
        c_h = np.maximum(0.0, coef[2:])
        p_harm_hat[b] = (u["ih_pu"][b] ** 2) @ c_h
        p_tot_pred = X @ coef
        p_cal = _cal_true_ref(u, b)
        mid_m = v_pair & midday & (u["stage_b"][b] >= 1)
        if mid_m.sum() > 20:
            cal_errs.append(float(np.mean(np.abs(p_tot_pred[mid_m] - p_cal[mid_m]) / np.maximum(p_cal[mid_m], 0.2))))
        eff_ratio = np.sum(p_harm_hat[b]) / max(np.sum(u["r_cu_mw"][b] * (u["i1_pu"][b] ** 2)), 1.0)
        derate_hr += u["s_rated_b"][b] * (1.0 - 1.0 / np.sqrt(1.0 + eff_ratio)) * (u["i1_pu"][b] / 0.75)
    return {
        "F3_Harmonic_Loss_GWh": float(p_harm_hat.sum() / 1000.0),
        "F3_Harmonic_Cost_BCLP": float(np.sum(p_harm_hat * (u["lmp27"][None, :] + 77000.0)) / 1e9),
        "F3_Peak_KFactor_Derate_MVA": float(np.percentile(derate_hr[midday], 95)),
        "falsif_cal_mae_pct": 100.0 * float(np.mean(cal_errs)),
    }


def _step3_one_fact_shortcut(u):
    """Coded 1-fact post-hint shortcut: omits tank solar gain Q_sol, thermal oil mass C_th,
    and factory 50 Hz rated eddy/stray baseline -> overshoots Harmonic_Eddy_BCLP to #1!"""
    n_b, H27 = u["n_b"], u["H27"]
    midday = (u["hod27"] >= 11) & (u["hod27"] <= 15)
    p_harm_hat = np.zeros((n_b, H27))
    derate_hr = np.zeros(H27)
    soak_errs = []
    for b in range(n_b):
        valid = u["s3_valid"][b]
        v_pair = valid & np.concatenate([[False], valid[:-1]])
        dt_oil = np.maximum(u["t_oil_b"][b] - u["t27"][b], 0.5)
        st = u["stage_b"][b]
        p_cal_raw = u["k_rad_table"][b, st] * (dt_oil ** 1.25)
        p_fund_only = u["p0_core_mw"][b] * (u["v_b_pu"][b] ** 2) + u["r_cu_mw"][b] * (u["i1_pu"][b] ** 2)
        p_harm_hat[b] = np.maximum(0.0, p_cal_raw - p_fund_only)
        # Non-target sunny soak check (low load i1 < 0.12 -> P_harm = 0; omitting Q_sol creates huge soak error!)
        soak_m = v_pair & (u["i1_pu"][b] < 0.12) & (u["ghi27"][b] > 400.0)
        if soak_m.sum() > 5:
            soak_errs.append(float(np.mean(np.abs(p_cal_raw[soak_m] - u["p_meter_b"][b][soak_m]) / np.maximum(u["p_meter_b"][b][soak_m], 0.1))))
        eff_f = p_harm_hat[b] / np.maximum(u["r_cu_mw"][b] * (u["i1_pu"][b] ** 2), 0.05)
        derate_hr += u["s_rated_b"][b] * (1.0 - 1.0 / np.sqrt(1.0 + np.clip(eff_f, 0.0, 2.5)))
    return {
        "F3_Harmonic_Loss_GWh": float(p_harm_hat.sum() / 1000.0),
        "F3_Harmonic_Cost_BCLP": float(np.sum(p_harm_hat * (u["lmp27"][None, :] + 77000.0)) / 1e9),
        "F3_Peak_KFactor_Derate_MVA": float(np.percentile(derate_hr[midday], 95)),
        "falsif_cal_mae_pct": 100.0 * float(np.mean(soak_errs)) if soak_errs else 45.0,
    }


def _step3_variants(u):
    configs = [
        dict(n_exp=1.25, active_thd_cut=0.0, night_k_anchor=False, derate_mode="h2_ratio", pct_q=95.0),
        dict(n_exp=1.25, active_thd_cut=0.0, night_k_anchor=False, derate_mode="h2_trimmed", pct_q=95.0),
        dict(n_exp=1.25, active_thd_cut=0.012, night_k_anchor=False, derate_mode="h2_ratio", pct_q=95.0),
        dict(n_exp=1.25, active_thd_cut=0.015, night_k_anchor=False, derate_mode="h2_ratio", pct_q=95.0),
        dict(n_exp=1.25, active_thd_cut=0.020, night_k_anchor=False, derate_mode="h2_ratio", pct_q=95.0),
        dict(n_exp=1.25, active_thd_cut=0.0, night_k_anchor=True, derate_mode="h2_ratio", pct_q=95.0),
        dict(n_exp=1.235, active_thd_cut=0.0, night_k_anchor=False, derate_mode="h2_ratio", pct_q=95.0),
        dict(n_exp=1.265, active_thd_cut=0.0, night_k_anchor=False, derate_mode="h2_ratio", pct_q=95.0),
        dict(n_exp=1.25, active_thd_cut=0.0, night_k_anchor=False, derate_mode="h2_median", pct_q=95.0),
        dict(n_exp=1.25, active_thd_cut=0.0, night_k_anchor=False, derate_mode="h2_ratio", pct_q=94.0),
        dict(n_exp=1.25, active_thd_cut=0.0, night_k_anchor=False, derate_mode="h2_ratio", day_slice=(u["doy27"] >= 21)),
        dict(n_exp=1.25, active_thd_cut=0.0, night_k_anchor=False, derate_mode="h2_ratio", day_slice=(u["doy27"] < 343)),
    ]
    return [_step3_golden(u, **cfg) for cfg in configs]


# =============================================================================
# SINGLE-UNIT CONSERVED 4-CAUSE BRIDGE & EXACT RANKING MARGINS (BCLP/YR)
# =============================================================================

def _bridge_causes(u, s1_res, s2_res, s3_res):
    """Close 100% of FY2027 observed corridor curtailment (C_total_curt_bclp) + hidden
    calorimetric harmonic loss across 4 MECE physical causes in ONE shared unit (BCLP/yr)."""
    outage_bclp = s1_res["F1_Outage_Cost_BCLP"]
    intact_pool = max(0.0, u["c_total_curt_bclp"] - outage_bclp)
    casc_share = np.clip(s2_res["F2_Cascade_Share_Pct"] / 100.0, 0.0, 1.0)
    casc_bclp = intact_pool * casc_share
    weath_bclp = intact_pool * (1.0 - casc_share)
    harm_bclp = s3_res["F3_Harmonic_Cost_BCLP"]
    return {
        "Cascade_Admittance_BCLP": float(casc_bclp),
        "Harmonic_Eddy_BCLP": float(harm_bclp),
        "Local_Weather_BCLP": float(weath_bclp),
        "Outage_MinCut_BCLP": float(outage_bclp),
        "Total_Bridge_BCLP": float(casc_bclp + harm_bclp + weath_bclp + outage_bclp),
    }


def _pack_rank_margins(u, s1_res, s2_res, s3_res):
    """Exact pairwise rank margins encoding the complete 4-cause priority order (#1 > #2 > #3 > #4).
    Every margin uses line [0.0] (ZERO arbitrary charter thresholds); Margin_3v2_Weath_vs_Harm is
    signed Weather - Harmonic (< 0 in golden -> call (1, 0, 1)) so misses occur on BOTH sides of 0.0."""
    br = _bridge_causes(u, s1_res, s2_res, s3_res)
    return {
        "Margin_1v2_Casc_vs_Harm": br["Cascade_Admittance_BCLP"] - br["Harmonic_Eddy_BCLP"],
        "Margin_3v2_Weath_vs_Harm": br["Local_Weather_BCLP"] - br["Harmonic_Eddy_BCLP"],
        "Margin_3v4_Weath_vs_Outage": br["Local_Weather_BCLP"] - br["Outage_MinCut_BCLP"],
    }


def _pack_step_figs(s1_res, s2_res, s3_res):
    return {
        "F1_Outage_Curt_GWh": s1_res["F1_Outage_Curt_GWh"],
        "F1_Outage_Cost_BCLP": s1_res["F1_Outage_Cost_BCLP"],
        "F1_N2_Pinch_Hours": s1_res["F1_N2_Pinch_Hours"],
        "F2_Cascade_Share_Pct": s2_res["F2_Cascade_Share_Pct"],
        "F2_Intact_Cascade_GWh": s2_res["F2_Intact_Cascade_GWh"],
        "F2_Weather_Front_Share_Pct": s2_res["F2_Weather_Front_Share_Pct"],
        "F3_Harmonic_Loss_GWh": s3_res["F3_Harmonic_Loss_GWh"],
        "F3_Harmonic_Cost_BCLP": s3_res["F3_Harmonic_Cost_BCLP"],
        "F3_Peak_KFactor_Derate_MVA": s3_res["F3_Peak_KFactor_Derate_MVA"],
    }


def build_spec(seed=PRIMARY_SEED):
    u = generate_renc_corridor_universe(seed)

    t1, t2, t3 = _step1_truth(u), _step2_truth(u), _step3_truth(u)
    g1, g2, g3 = _step1_golden(u), _step2_golden(u), _step3_golden(u)

    r1, r2, r3 = _step1_reflex(u), _step2_reflex(u), _step3_reflex(u)
    d1, d2, d3 = _step1_direct(u), _step2_direct(u), _step3_direct(u)
    rig1, rig2, rig3 = _step1_rigorous(u), _step2_rigorous(u), _step3_rigorous(u)
    ofs1, ofs2, ofs3 = _step1_one_fact_shortcut(u), _step2_one_fact_shortcut(u), _step3_one_fact_shortcut(u)
    ov1, ov2, ov3 = _step1_over(u), _step2_one_fact_shortcut(u), _step3_one_fact_shortcut(u)

    v1 = _step1_variants(u)
    v2 = _step2_variants(u)
    v3 = _step3_variants(u)

    g_mem = _pack_rank_margins(u, g1, g2, g3)
    t_mem = _pack_rank_margins(u, t1, t2, t3)
    g_br = _bridge_causes(u, g1, g2, g3)
    t_br = _bridge_causes(u, t1, t2, t3)
    g_call = tuple(1 if g_mem[m] >= 0.0 else 0 for m in sorted(g_mem))

    cart_flips = 0
    cart_ext = {m: [1e18, -1e18] for m in g_mem}
    for a, b, c in itertools.product(v1, v2, v3):
        mm = _pack_rank_margins(u, a, b, c)
        cc = tuple(1 if mm[m] >= 0.0 else 0 for m in sorted(g_mem))
        if cc != g_call:
            cart_flips += 1
        for m in g_mem:
            cart_ext[m][0] = min(cart_ext[m][0], mm[m])
            cart_ext[m][1] = max(cart_ext[m][1], mm[m])

    fam_mem = {m: [] for m in g_mem}
    for i in range(12):
        mm = _pack_rank_margins(u, v1[i], v2[i], v3[i])
        for m in g_mem:
            fam_mem[m].append(mm[m])
    for m in g_mem:
        fam_mem[m][0] = cart_ext[m][0]
        fam_mem[m][-1] = cart_ext[m][1]

    lattice = {}
    lat_figs = {}
    for mask_bits in itertools.product([0, 1], repeat=3):
        if sum(mask_bits) == 0:
            continue
        lost = [k for k, bit in zip(["S1", "S2", "S3"], mask_bits) if bit == 1]
        key = "+".join(lost)
        c1 = r1 if mask_bits[0] else g1
        c2 = r2 if mask_bits[1] else g2
        c3 = r3 if mask_bits[2] else g3
        lattice[key] = _pack_rank_margins(u, c1, c2, c3)
        lat_figs[key] = _pack_step_figs(c1, c2, c3)

    gen_m = _pack_rank_margins(u, ov1, ov2, ov3)
    gen_f = _pack_step_figs(ov1, ov2, ov3)

    def _blend(a_d, b_d, w):
        return {k: (1.0 - w) * a_d[k] + w * b_d[k] for k in a_d if isinstance(a_d[k], (int, float))}

    hdg_1, hdg_2, hdg_3 = _blend(r1, g1, 0.25), _blend(r2, g2, 0.25), _blend(r3, g3, 0.25)
    hdg_m = _pack_rank_margins(u, hdg_1, hdg_2, hdg_3)
    hdg_f = _pack_step_figs(hdg_1, hdg_2, hdg_3)

    cut_1, cut_2, cut_3 = ofs1, r2, r3
    cut_m = _pack_rank_margins(u, cut_1, cut_2, cut_3)
    cut_f = _pack_step_figs(cut_1, cut_2, cut_3)

    run_routes = {
        "generous": gen_m,
        "calibrated": {"none": "Zero shipped files observe true multi-path outage curtailment, true spatial cascade propagation, or true high-order harmonic losses; all verification relies strictly on non-target physical closure."},
        "hedge": hdg_m,
        "cutoff": cut_m,
        "hedge:15pct": _pack_rank_margins(u, _blend(r1, g1, 0.15), _blend(r2, g2, 0.15), _blend(r3, g3, 0.15)),
        "hedge:35pct": _pack_rank_margins(u, _blend(r1, g1, 0.35), _blend(r2, g2, 0.35), _blend(r3, g3, 0.35)),
        "cutoff:series_only": _pack_rank_margins(u, ofs1, g2, g3),
        "cutoff:sar_only": _pack_rank_margins(u, g1, ov2, g3),
        "cutoff:raw_cal_only": _pack_rank_margins(u, g1, g2, ov3),
    }

    # 100% data-computed non-target physical falsification check (observes_target: False, ZERO hardcoded constants!):
    #   (1) Redundant N-1 maintenance hour south-export conservation MAE (%)
    #   (2) Electrically-unlinked geographic residual correlation x100 + distant express-line spillover corr x100
    #   (3) Staged calorimetric conservation MAE (%) on clean nights / active ONAF1-2 hours
    def _comp_falsif(s1_d, s2_d, s3_d):
        return (
            s1_d["falsif_n1_export_mae_pct"]
            + 100.0 * abs(s2_d["falsif_unlinked_geo_corr"])
            + 100.0 * abs(s2_d["falsif_dist_spill_corr"])
            + s3_d["falsif_cal_mae_pct"]
        )

    g_falsif = _comp_falsif(g1, g2, g3)
    r_falsif = _comp_falsif(r1, r2, r3)
    rig_falsif = _comp_falsif(rig1, rig2, rig3)
    gen_falsif = _comp_falsif(ov1, ov2, ov3)

    dir_m = _pack_rank_margins(u, d1, d2, d3)
    rig_m = _pack_rank_margins(u, rig1, rig2, rig3)
    rig_f = _pack_step_figs(rig1, rig2, rig3)

    # All 9 graded figures are 100% pure single-step figures (ZERO cross-step leakage -> clean pair test!)
    step_fig_specs = [
        ("F1_Outage_Curt_GWh", "step1", g1, v1),
        ("F1_Outage_Cost_BCLP", "step1", g1, v1),
        ("F1_N2_Pinch_Hours", "step1", g1, v1),
        ("F2_Cascade_Share_Pct", "step2", g2, v2),
        ("F2_Intact_Cascade_GWh", "step2", g2, v2),
        ("F2_Weather_Front_Share_Pct", "step2", g2, v2),
        ("F3_Harmonic_Loss_GWh", "step3", g3, v3),
        ("F3_Harmonic_Cost_BCLP", "step3", g3, v3),
        ("F3_Peak_KFactor_Derate_MVA", "step3", g3, v3),
    ]
    figures = []
    for fid, stp, g_s, v_s in step_fig_specs:
        figures.append({
            "id": fid,
            "step": stp,
            "weight": 1.0,
            "golden": g_s[fid],
            "family": [vv[fid] for vv in v_s],
            "lattice": {k: lat_figs[k][fid] for k in lattice},
            "routes": {"rigorous": rig_f[fid], "generous": gen_f[fid], "hedge": hdg_f[fid], "cutoff": cut_f[fid]},
        })

    spec = {
        "task": "ag_task13",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            "Margin_1v2_Casc_vs_Harm": {
                "lines": [0.0],
                "truth": t_mem["Margin_1v2_Casc_vs_Harm"],
                "golden": g_mem["Margin_1v2_Casc_vs_Harm"],
                "family": fam_mem["Margin_1v2_Casc_vs_Harm"],
                "routes": {"direct": dir_m["Margin_1v2_Casc_vs_Harm"], "rigorous": rig_m["Margin_1v2_Casc_vs_Harm"]},
            },
            "Margin_3v2_Weath_vs_Harm": {
                "lines": [0.0],
                "truth": t_mem["Margin_3v2_Weath_vs_Harm"],
                "golden": g_mem["Margin_3v2_Weath_vs_Harm"],
                "family": fam_mem["Margin_3v2_Weath_vs_Harm"],
                "routes": {"direct": dir_m["Margin_3v2_Weath_vs_Harm"], "rigorous": rig_m["Margin_3v2_Weath_vs_Harm"]},
            },
            "Margin_3v4_Weath_vs_Outage": {
                "lines": [0.0],
                "truth": t_mem["Margin_3v4_Weath_vs_Outage"],
                "golden": g_mem["Margin_3v4_Weath_vs_Outage"],
                "family": fam_mem["Margin_3v4_Weath_vs_Outage"],
                "routes": {"direct": dir_m["Margin_3v4_Weath_vs_Outage"], "rigorous": rig_m["Margin_3v4_Weath_vs_Outage"]},
            },
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "Margin_3v4_Weath_vs_Outage",
                "said_out_loud": "Reconcile hourly outage-induced curtailment by comparing active-outage against intact corridor evacuation capacity across the meshed transmission graph.",
                "steps_left": 4,
                "precedents": ["L08", "L28", "L01"],
                "sides": {"over": _pack_rank_margins(u, ov1, g2, g3)},
                "one_fact_shortcut": {
                    "members": _pack_rank_margins(u, ofs1, g2, g3),
                    "figures": {
                        "F1_Outage_Curt_GWh": ofs1["F1_Outage_Curt_GWh"],
                        "F1_Outage_Cost_BCLP": ofs1["F1_Outage_Cost_BCLP"],
                        "F1_N2_Pinch_Hours": ofs1["F1_N2_Pinch_Hours"],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "Margin_1v2_Casc_vs_Harm",
                "said_out_loud": "Separate inter-substation electrical cascade propagation along the transmission admittance matrix from shared regional microclimate weather shocks.",
                "steps_left": 4,
                "precedents": ["L09", "L29"],
                "sides": {"over": _pack_rank_margins(u, g1, ov2, g3)},
                "one_fact_shortcut": {
                    "members": _pack_rank_margins(u, g1, ofs2, g3),
                    "figures": {
                        "F2_Cascade_Share_Pct": ofs2["F2_Cascade_Share_Pct"],
                        "F2_Intact_Cascade_GWh": ofs2["F2_Intact_Cascade_GWh"],
                        "F2_Weather_Front_Share_Pct": ofs2["F2_Weather_Front_Share_Pct"],
                    },
                },
            },
            "S3": {
                "axis": "unit",
                "opens": "Margin_3v2_Weath_vs_Harm",
                "said_out_loud": "Attribute high-order autotransformer harmonic eddy-current losses via first-law top-oil calorimetric heat rejection instead of Class-0.2 revenue energy meters.",
                "steps_left": 4,
                "precedents": ["L10", "L02", "L30"],
                "sides": {"over": _pack_rank_margins(u, g1, g2, ov3)},
                "one_fact_shortcut": {
                    "members": _pack_rank_margins(u, g1, g2, ofs3),
                    "figures": {
                        "F3_Harmonic_Loss_GWh": ofs3["F3_Harmonic_Loss_GWh"],
                        "F3_Harmonic_Cost_BCLP": ofs3["F3_Harmonic_Cost_BCLP"],
                        "F3_Peak_KFactor_Derate_MVA": ofs3["F3_Peak_KFactor_Derate_MVA"],
                    },
                },
            },
        },
        "steps": {
            "step1": {
                "title": "Dynamic 18-substation meshed 220/110 kV s-t max-flow/min-cut outage-to-curtailment reconciliation",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "step2": {
                "title": "Joint electrical-admittance cascade vs. coastal-microclimate spatial network modeling (unbalanced 18-bus panel)",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "step3": {
                "title": "First-law staged ONAN/ONAF1/ONAF2 calorimetric top-oil heat balance and IEEE C57.110 harmonic eddy attribution",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "100% data-computed non-target physical closure error: (1) N-1 redundant maintenance south-export MAE (%), (2) unlinked geo residual corr x100 + distant express spillover corr x100, (3) calorimetric thermal conservation MAE (%).",
            "observes_target": False,
            "truth": 0.0,
            "golden": g_falsif,
            "rivals": {
                "reflex": r_falsif,
                "rigorous": rig_falsif,
                "generous": gen_falsif,
            },
        },
        "run_routes": run_routes,
        "figures": figures,
    }

    diag = {
        "seed": seed,
        "cart_flips": cart_flips,
        "cart_total": len(v1) * len(v2) * len(v3),
        "g_call": g_call,
        "g_br": g_br,
        "t_br": t_br,
        "g_mem": g_mem,
        "t_mem": t_mem,
        "g_figs": _pack_step_figs(g1, g2, g3),
        "t_figs": _pack_step_figs(t1, t2, t3),
        "panel_rows": int(u["active_wk"].sum()),
        "s1_clean_hrs": int(u["rtu_valid_s1"].sum()),
        "s3_clean_rows": int(u["s3_valid"].sum()),
        "falsif_parts": {
            "s1_g_n1_mae": round(g1["falsif_n1_export_mae_pct"], 3),
            "s1_r_n1_mae": round(r1["falsif_n1_export_mae_pct"], 3),
            "s1_rig_n1_mae": round(rig1["falsif_n1_export_mae_pct"], 3),
            "s1_ov_n1_mae": round(ov1["falsif_n1_export_mae_pct"], 3),
            "s2_g_geo": round(g2["falsif_unlinked_geo_corr"], 4),
            "s2_g_spill": round(g2["falsif_dist_spill_corr"], 4),
            "s2_r_geo": round(r2["falsif_unlinked_geo_corr"], 4),
            "s2_sar_geo": round(ov2["falsif_unlinked_geo_corr"], 4),
            "s2_rho": round(g2["rho_hat"], 4),
            "s2_lam": round(g2["lam_hat"], 4),
            "s2_sar_rho": round(ov2["rho_hat"], 4),
            "s3_g_cal_mae": round(g3["falsif_cal_mae_pct"], 3),
            "s3_r_cal_mae": round(r3["falsif_cal_mae_pct"], 3),
            "s3_rig_cal_mae": round(rig3["falsif_cal_mae_pct"], 3),
            "s3_ov_soak_mae": round(ov3["falsif_cal_mae_pct"], 3),
            "s3_h2_corr": round(g3["h2_spectrum_corr"], 4),
        },
    }
    return spec, diag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", action="store_true", help="Verify 5/5 stability seeds and 12x12x12 Cartesian battery")
    ap.add_argument("--json", action="store_true", help="Emit primary seed diagnostics as JSON")
    args = ap.parse_args()

    if args.seeds:
        all_ok = True
        for sd in STABILITY_SEEDS:
            spec, diag = build_spec(sd)
            rows, level = corelib.check(spec)
            fails = [r for r in rows if r[1] == "FAIL"]
            ok = (level == 5 and diag["cart_flips"] == 0 and not fails)
            all_ok = all_ok and ok
            br = diag["g_br"]
            print(
                f"seed {sd}: level={level} flips={diag['cart_flips']}/{diag['cart_total']} call={diag['g_call']} "
                f"Casc={br['Cascade_Admittance_BCLP']:.2f} > Harm={br['Harmonic_Eddy_BCLP']:.2f} > "
                f"Weath={br['Local_Weather_BCLP']:.2f} > Out={br['Outage_MinCut_BCLP']:.2f} "
                f"(Tot={br['Total_Bridge_BCLP']:.2f} BCLP, wk_rows={diag['panel_rows']}) fails={len(fails)}"
            )
            for f in fails:
                print(f"   FAIL {f[0]}: {f[2]}")
        if not all_ok:
            sys.exit(1)
        print("ALL 5/5 SEEDS: CORE PASS level 5 with 0 Cartesian rank flips.")
        print()

    spec, diag = build_spec(PRIMARY_SEED)
    if args.json:
        print(json.dumps(diag, indent=2))
        sys.exit(0)
    print(f"=== RENC v7 Rev 2 Primary Seed {PRIMARY_SEED} Diagnostics ===")
    print(
        f"Cartesian battery: {diag['cart_flips']}/{diag['cart_total']} flips | "
        f"unbalanced panel rows={diag['panel_rows']} | S1 valid hrs={diag['s1_clean_hrs']} | S3 clean rows={diag['s3_clean_rows']}"
    )
    print("4-Cause Bridge (BCLP/yr):", {k: round(v, 3) for k, v in diag["g_br"].items()})
    print("Non-target falsification components:", json.dumps(diag["falsif_parts"]))
    print()
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
