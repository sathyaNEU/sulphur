#!/usr/bin/env python3
"""
task22/generator/world.py
=========================
Generates the exact raw operational datasets for Redes Eletricas do Tejo e Norte,
S.A. (RETN, mainland Portugal 60/15 kV, as-of 2027-05-14) from core.py's frozen
seed 22111 physics.

Fixes applied from Stage 4 isolated leak-reader audit:
  - Strictly chronological ID assignment after sorting for all event/transaction logs
    (zero district/corridor/event-type ID blocking).
  - Overlapping relay_trip_code distributions across local and propagated 60 kV outages.
  - Full 2024 leap-year coverage in hourly bus voltage (2024-01-01 00:00 .. 2026-12-31 23:00,
    1,096 days = 26,304 hours = 157,824 active rows).
  - Exact kW/m^2 header unit (`ghi_kwm2`), Portuguese seasonal rank-matched outage calendar
    dates so outdoor_temp_c matches season, and seasonal solar daylight windows.
  - Randomized bay commissioning years and realistic DG installation jitter.
"""
import datetime as dt
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

DISTRICTS = core.DISTRICTS
D_IDX = core.D_IDX
PLAN_2028 = core.PLAN_2028
SEED = core.SEED

DIST_ABBR = {
    "Aveiro": "AVR",
    "Braga": "BRG",
    "Coimbra": "COI",
    "Evora": "EVR",
    "Leiria": "LRA",
    "Setubal": "STB",
}

DISTRICT_META = {
    "Aveiro":  {"served_pods": 294500, "line_km_60kv": 412.6, "substations_60_15": 8, "mv_feeders": 124},
    "Braga":   {"served_pods": 348200, "line_km_60kv": 468.3, "substations_60_15": 8, "mv_feeders": 136},
    "Coimbra": {"served_pods": 276800, "line_km_60kv": 438.9, "substations_60_15": 8, "mv_feeders": 128},
    "Evora":   {"served_pods": 168400, "line_km_60kv": 524.1, "substations_60_15": 8, "mv_feeders": 112},
    "Leiria":  {"served_pods": 259100, "line_km_60kv": 389.4, "substations_60_15": 8, "mv_feeders": 118},
    "Setubal": {"served_pods": 362900, "line_km_60kv": 445.7, "substations_60_15": 8, "mv_feeders": 142},
}


def generate_world(seed=SEED):
    """Build all clean raw operational tables with exact core.py seed 22111 parity."""
    world = {}
    rng_id = np.random.default_rng(seed + 555)

    # ------------------------------------------------------------------
    # 0. Operating plan 2028
    # ------------------------------------------------------------------
    op_rows = []
    for d in DISTRICTS:
        m = DISTRICT_META[d]
        p = PLAN_2028[d]
        op_rows.append({
            "district": d,
            "scale_60kv": p["scale_60kv"],
            "scale_mv": p["scale_mv"],
            "scale_dist": p["scale_dist"],
            "served_pods_2028": m["served_pods"],
            "line_km_60kv": m["line_km_60kv"],
            "substations_60_15": m["substations_60_15"],
            "mv_feeders_active": m["mv_feeders"],
            "dist_circuits_total": 200,
        })
    world["operating_plan_2028"] = op_rows

    # ------------------------------------------------------------------
    # 1. Step 1 (E1): Tie-transformer bookings, substation busbar metering,
    #    historical N-1 contingencies, bay thermal register, 2028 bookings
    # ------------------------------------------------------------------
    rng1 = np.random.default_rng(seed + 101)
    n_dist = len(DISTRICTS)
    n_sub_per_d = 8
    n_bay_per_sub = 3
    n_bays_d = n_sub_per_d * n_bay_per_sub
    n_occ_per_d = 10
    n_weeks = 130  # bi-weekly periods 2022-01-03 .. 2026-12-14

    phi_base = np.array([0.11, 0.15, 0.19, 0.23, 0.46, 0.55, 0.83, 0.88, 0.92, 0.96])
    phi_true = np.zeros((n_dist, n_occ_per_d))
    for di in range(n_dist):
        phi_true[di] = np.clip(phi_base + rng1.normal(0.0, 0.012, n_occ_per_d), 0.08, 0.98)

    rating = np.zeros((n_dist, n_bays_d))
    lam_bay = np.zeros((n_dist, n_bays_d))
    base_lam = {"Aveiro": 1.65, "Braga": 2.38, "Coimbra": 1.00, "Evora": 2.02, "Leiria": 1.95, "Setubal": 1.62}
    for di, d in enumerate(DISTRICTS):
        rating[di] = np.round(rng1.uniform(44.0, 56.0, n_bays_d), 2)
        lam_bay[di] = np.round(base_lam[d] * rng1.uniform(0.88, 1.12, n_bays_d), 4)

    hist_occ_weights = {
        "Aveiro":  np.array([0.09, 0.09, 0.09, 0.09, 0.10, 0.10, 0.11, 0.11, 0.11, 0.11]),
        "Braga":   np.array([0.08, 0.08, 0.09, 0.09, 0.10, 0.10, 0.12, 0.11, 0.12, 0.11]),
        "Coimbra": np.array([0.09, 0.09, 0.09, 0.09, 0.10, 0.10, 0.11, 0.11, 0.11, 0.11]),
        "Evora":   np.array([0.08, 0.08, 0.08, 0.09, 0.10, 0.11, 0.12, 0.12, 0.11, 0.11]),
        "Leiria":  np.array([0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10]),
        "Setubal": np.array([0.08, 0.08, 0.09, 0.09, 0.10, 0.10, 0.12, 0.11, 0.12, 0.11]),
    }

    start_wk = dt.date(2022, 1, 3)
    period_dates = [start_wk + dt.timedelta(days=14 * t) for t in range(n_weeks)]
    t_grid = np.arange(n_weeks)
    season_temp = 17.5 + 9.5 * np.sin(2.0 * np.pi * (t_grid % 26) / 26.0 - 1.1)
    sub_alpha = rng1.uniform(115.0, 165.0, (n_dist, n_sub_per_d))

    bay_reg_rows = []
    booking_rows = []
    busbar_rows = []
    cont_rows = []

    for di, d in enumerate(DISTRICTS):
        ab = DIST_ABBR[d]
        w_p = hist_occ_weights[d]
        for si in range(n_sub_per_d):
            sub_id = f"SUB_{ab}_{si + 1:02d}"
            temp_st = np.round(season_temp + rng1.normal(0.0, 2.8, n_weeks), 2)
            ind_st = np.round(1.0 + 0.14 * np.cos(2.0 * np.pi * t_grid / 26.0) + rng1.normal(0.0, 0.10, n_weeks), 4)
            live_sub = np.zeros(n_weeks)

            for bi_loc in range(n_bay_per_sub):
                bi = si * n_bay_per_sub + bi_loc
                bay_id = f"BAY_{ab}_{bi + 1:02d}"
                R_b = float(rating[di, bi])
                l_b = float(lam_bay[di, bi])
                comm_yr = int(rng_id.integers(1998, 2022))
                bay_reg_rows.append({
                    "bay_id": bay_id,
                    "substation_id": sub_id,
                    "district": d,
                    "thermal_rating_mw": R_b,
                    "expected_2028_n1_events": l_b,
                    "commissioning_year": comm_yr,
                })

                util = np.clip(rng1.normal(0.76, 0.11, n_weeks), 0.42, 0.98)
                tot_b = util * R_b
                bay_X = np.zeros((n_weeks, n_occ_per_d))
                for t in range(n_weeks):
                    chosen = rng1.choice(n_occ_per_d, size=3, replace=False, p=w_p)
                    shares = rng1.dirichlet([1.6, 1.6, 1.6])
                    allocs = np.round(tot_b[t] * shares, 3)
                    bay_X[t, chosen] = allocs
                    for ci_k, occ_idx in enumerate(chosen):
                        booking_rows.append({
                            "bay_id": bay_id,
                            "substation_id": sub_id,
                            "district": d,
                            "period_date": period_dates[t].isoformat(),
                            "occupant_id": f"PRT_{ab}_{int(occ_idx) + 1:02d}",
                            "booked_mw": float(allocs[ci_k]),
                            "record_status": "ACTIVE",
                        })
                live_bay = bay_X @ phi_true[di]
                live_sub += live_bay

                n_ev = int(rng1.poisson(l_b * 5.0))
                if n_ev > 0:
                    ts = rng1.integers(0, n_weeks, size=n_ev)
                    surges = np.round(rng1.gamma(shape=10.5, scale=2.15, size=n_ev), 3)
                    durs = np.round(rng1.gamma(shape=4.2, scale=0.45, size=n_ev), 3)
                    for k_i in range(n_ev):
                        tt = int(ts[k_i])
                        ov = max(0.0, float(live_bay[tt]) + float(surges[k_i]) - R_b)
                        noise = math.exp(float(rng1.normal(0.0, 0.055))) if ov > 0 else 1.0
                        eue = round(ov * float(durs[k_i]) * noise, 4)
                        cont_rows.append({
                            "bay_id": bay_id,
                            "substation_id": sub_id,
                            "district": d,
                            "period_date": period_dates[tt].isoformat(),
                            "surge_mw": float(surges[k_i]),
                            "duration_hr": float(durs[k_i]),
                            "unserved_mwh": eue,
                            "record_status": "ACTIVE",
                        })

            native = sub_alpha[di, si] + 2.35 * np.abs(temp_st - 18.0) + 28.0 * ind_st
            mw_obs = np.round(native + live_sub + rng1.normal(0.0, 2.2, n_weeks), 3)
            for t in range(n_weeks):
                busbar_rows.append({
                    "substation_id": sub_id,
                    "district": d,
                    "period_date": period_dates[t].isoformat(),
                    "outdoor_temp_c": float(temp_st[t]),
                    "industrial_activity_idx": float(ind_st[t]),
                    "metered_busbar_mw": float(mw_obs[t]),
                    "record_status": "ACTIVE",
                })

    # Assign chronological IDs after sorting for bookings, busbar metering, and contingency events
    booking_rows.sort(key=lambda r: (r["period_date"], r["bay_id"], r["occupant_id"]))
    bk_seq = 10421
    for r in booking_rows:
        bk_seq += int(rng_id.integers(1, 5))
        r["booking_id"] = f"BK{bk_seq:07d}"

    busbar_rows.sort(key=lambda r: (r["period_date"], r["substation_id"]))
    mt_seq = 20117
    for r in busbar_rows:
        mt_seq += int(rng_id.integers(1, 5))
        r["meter_id"] = f"BM{mt_seq:07d}"

    cont_rows.sort(key=lambda r: (r["period_date"], r["bay_id"], r["surge_mw"]))
    ev_seq = 30809
    for r in cont_rows:
        ev_seq += int(rng_id.integers(1, 7))
        r["event_id"] = f"N1E{ev_seq:07d}"

    # 2028 Planned Bay Bookings
    plan_profiles = {
        "Aveiro":  (0.93, np.array([0.22, 0.22, 0.20, 0.17, 0.04, 0.04, 0.03, 0.03, 0.03, 0.02])),
        "Braga":   (0.74, np.array([0.04, 0.04, 0.05, 0.05, 0.08, 0.09, 0.16, 0.16, 0.17, 0.16])),
        "Coimbra": (0.79, np.array([0.01, 0.01, 0.01, 0.02, 0.05, 0.06, 0.21, 0.21, 0.21, 0.21])),
        "Evora":   (0.73, np.array([0.04, 0.04, 0.05, 0.05, 0.08, 0.09, 0.16, 0.16, 0.17, 0.16])),
        "Leiria":  (0.72, np.array([0.11, 0.11, 0.11, 0.11, 0.10, 0.10, 0.09, 0.09, 0.09, 0.09])),
        "Setubal": (0.74, np.array([0.04, 0.05, 0.05, 0.05, 0.09, 0.09, 0.16, 0.16, 0.16, 0.15])),
    }
    plan_28_rows = []
    for di, d in enumerate(DISTRICTS):
        ab = DIST_ABBR[d]
        mu_u, wp = plan_profiles[d]
        wp = wp / wp.sum()
        for bi in range(n_bays_d):
            si = bi // n_bay_per_sub
            bay_id = f"BAY_{ab}_{bi + 1:02d}"
            sub_id = f"SUB_{ab}_{si + 1:02d}"
            R_b = float(rating[di, bi])
            for m in range(1, 13):
                u = float(np.clip(rng1.normal(mu_u, 0.04), 0.50, 0.98))
                tot_b = u * R_b
                chosen = rng1.choice(n_occ_per_d, size=3, replace=False, p=wp)
                shares = rng1.dirichlet([2.2, 2.2, 2.2])
                allocs = np.round(tot_b * shares, 3)
                for ci_k, occ_idx in enumerate(chosen):
                    plan_28_rows.append({
                        "bay_id": bay_id,
                        "substation_id": sub_id,
                        "district": d,
                        "plan_month": f"2028-{m:02d}",
                        "occupant_id": f"PRT_{ab}_{int(occ_idx) + 1:02d}",
                        "planned_booked_mw": float(allocs[ci_k]),
                    })

    plan_28_rows.sort(key=lambda r: (r["plan_month"], r["bay_id"], r["occupant_id"]))
    pl_seq = 50103
    for r in plan_28_rows:
        pl_seq += int(rng_id.integers(1, 4))
        r["plan_row_id"] = f"P28_{pl_seq:06d}"

    world["bay_thermal_register"] = bay_reg_rows
    world["bay_occupant_bookings_2022_2026"] = booking_rows
    world["substation_busbar_metering_2022_2026"] = busbar_rows
    world["tie_contingency_events_2022_2026"] = cont_rows
    world["planned_bay_bookings_2028"] = plan_28_rows

    # ------------------------------------------------------------------
    # 2. Step 2 (E2): 60 kV sub-transmission corridors, outages, hourly bus voltage
    # ------------------------------------------------------------------
    rng2 = np.random.default_rng(seed + 202)
    n_years_s2 = 3
    n_hours_core = 24 * 365 * n_years_s2  # 26,280 core hours (preserving exact seed 22111 RNG stream)
    n_hours_full = 24 * 1096              # 26,304 full calendar hours (2024 leap year through 2026-12-31 23:00)
    t0_dt = dt.datetime(2024, 1, 1, 0, 0)

    edges = [
        ("COR_60_01", "Coimbra", "Braga",   60, 118.4, 180),
        ("COR_60_02", "Coimbra", "Evora",   60, 146.2, 160),
        ("COR_60_03", "Aveiro",  "Coimbra", 60,  64.8, 220),
        ("COR_60_04", "Leiria",  "Aveiro",  60,  94.5, 190),
        ("COR_60_05", "Leiria",  "Braga",   60, 152.0, 160),
        ("COR_60_06", "Aveiro",  "Setubal", 60, 168.5, 180),
        ("COR_60_07", "Evora",   "Setubal", 60,  88.7, 170),
    ]
    corridor_rows = [
        {
            "corridor_id": cid, "upstream_district": u, "downstream_district": v,
            "voltage_kv": kv, "line_length_km": km, "tie_mva": mva,
        }
        for cid, u, v, kv, km, mva in edges
    ]

    sigma_d = np.array([0.48, 1.15, 0.34, 0.76, 0.36, 0.90])
    S_grid = np.zeros(n_hours_core)
    eps_g = rng2.normal(0.0, 2.75 * math.sqrt(1.0 - 0.85**2), n_hours_core)
    for t in range(1, n_hours_core):
        S_grid[t] = 0.85 * S_grid[t - 1] + eps_g[t]
    V_core = S_grid[None, :] + sigma_d[:, None] * rng2.normal(0.0, 1.0, (n_dist, n_hours_core))

    local_counts = {"Aveiro": 148, "Braga": 50, "Coimbra": 32, "Evora": 122, "Leiria": 58, "Setubal": 118}
    cascade_counts = {
        ("Coimbra", "Braga"):   92,
        ("Coimbra", "Evora"):   20,
        ("Aveiro",  "Coimbra"): 14,
        ("Leiria",  "Aveiro"):  44,
        ("Leiria",  "Braga"):   16,
        ("Aveiro",  "Setubal"): 18,
        ("Evora",   "Setubal"): 10,
    }
    total_eps = sum(local_counts.values()) + sum(cascade_counts.values())
    slot_grid = np.linspace(24, n_hours_core - 24, total_eps, dtype=int)
    slot_grid = slot_grid + rng2.integers(-5, 6, size=total_eps)
    rng2.shuffle(slot_grid)

    outage_60_rows = []
    # Shared overlapping relay code pool (never 100% separable between local and cascade!)
    relay_pool = ["21_DIST", "51_OC", "67_DIR", "27_UV", "59_OV"]
    p_local_relay = [0.28, 0.24, 0.18, 0.18, 0.12]
    p_casc_relay = [0.18, 0.14, 0.12, 0.34, 0.22]
    ptr = 0

    for d in DISTRICTS:
        di = D_IDX[d]
        for _ in range(local_counts[d]):
            t_ev = int(slot_grid[ptr]); ptr += 1
            mwh = round(float(rng2.gamma(shape=6.5, scale=0.76)), 4)
            V_core[di, t_ev] -= float(rng2.uniform(6.8, 9.2))
            V_core[di, t_ev - 1] -= float(rng2.uniform(4.2, 5.6)) * float(sigma_d[di])
            ev_ts = (t0_dt + dt.timedelta(hours=t_ev)).strftime("%Y-%m-%d %H:00:00")
            outage_60_rows.append({
                "event_hour_ts": ev_ts,
                "recorded_district": d,
                "customer_mwh_lost": mwh,
                "relay_trip_code": str(rng_id.choice(relay_pool, p=p_local_relay)),
                "restoration_hr": round(float(rng_id.uniform(0.6, 3.8)), 2),
                "trip_category": "CUSTOMER_OUTAGE",
                "record_status": "ACTIVE",
            })

    for (u, v), cnt in cascade_counts.items():
        ui, vi = D_IDX[u], D_IDX[v]
        for _ in range(cnt):
            t_ev = int(slot_grid[ptr]); ptr += 1
            mwh = round(float(rng2.gamma(shape=7.0, scale=0.80)), 4)
            lag = int(rng2.choice([2, 3, 4], p=[0.25, 0.50, 0.25]))
            amp_u = float(rng2.uniform(7.4, 9.2)) * float(sigma_d[ui])
            V_core[ui, t_ev - lag] -= amp_u
            V_core[ui, t_ev - lag + 1] -= 0.78 * amp_u
            V_core[vi, t_ev] -= float(rng2.uniform(7.5, 10.2))
            dual = bool(rng2.random() < 0.25)
            up_t = (t_ev + 1) if (dual and rng2.random() < 0.85) else ((t_ev - 1) if dual else None)
            ev_ts = (t0_dt + dt.timedelta(hours=t_ev)).strftime("%Y-%m-%d %H:00:00")
            outage_60_rows.append({
                "event_hour_ts": ev_ts,
                "recorded_district": v,
                "customer_mwh_lost": mwh,
                "relay_trip_code": str(rng_id.choice(relay_pool, p=p_casc_relay)),
                "restoration_hr": round(float(rng_id.uniform(0.8, 4.4)), 2),
                "trip_category": "CUSTOMER_OUTAGE",
                "record_status": "ACTIVE",
            })
            if dual and up_t is not None:
                up_ts = (t0_dt + dt.timedelta(hours=int(up_t))).strftime("%Y-%m-%d %H:00:00")
                outage_60_rows.append({
                    "event_hour_ts": up_ts,
                    "recorded_district": u,
                    "customer_mwh_lost": 0.0,
                    "relay_trip_code": "50_BACKUP",
                    "restoration_hr": 0.0,
                    "trip_category": "BACKUP_RELAY_ALARM",
                    "record_status": "ACTIVE",
                })

    # CRITICAL FIX: Sort strictly chronologically BEFORE assigning disturbance_id (zero ID blocking!)
    outage_60_rows.sort(key=lambda r: (r["event_hour_ts"], r["recorded_district"], r["trip_category"], r["customer_mwh_lost"]))
    dist_seq = 61003
    for r in outage_60_rows:
        dist_seq += int(rng_id.integers(2, 9))
        r["disturbance_id"] = f"D60_{dist_seq:06d}"

    # Extend hourly bus voltage by 24 quiet hours through 2026-12-31 23:00:00 (2024 leap year complete!)
    n_ext = n_hours_full - n_hours_core  # 24 hours
    S_ext = np.zeros(n_ext)
    prev_s = float(S_grid[-1])
    eps_ext = rng_id.normal(0.0, 2.75 * math.sqrt(1.0 - 0.85**2), n_ext)
    for k_e in range(n_ext):
        prev_s = 0.85 * prev_s + float(eps_ext[k_e])
        S_ext[k_e] = prev_s
    V_ext = S_ext[None, :] + sigma_d[:, None] * rng_id.normal(0.0, 1.0, (n_dist, n_ext))
    V_full = np.hstack([V_core, V_ext])
    V_ship = np.round(V_full, 4)

    world["subtransmission_corridors"] = corridor_rows
    world["subtransmission_outage_log_2024_2026"] = outage_60_rows
    world["voltage_matrix"] = V_ship
    world["voltage_t0"] = t0_dt

    # ------------------------------------------------------------------
    # 3. Step 3 (E3): 15 kV MV feeder outage & breaker reclose log + export DG register
    # ------------------------------------------------------------------
    rng3 = np.random.default_rng(seed + 303)
    years_s3 = np.arange(2022, 2027)
    n_per_dy = 600
    c0_true, tau_true, ct_true = 0.48, 1.35, 0.065

    d_cfg = {
        "Aveiro":  (0.325, 1.48,  7.5, 0.032, 0.055, 0.115),
        "Braga":   (0.305, 1.50,  8.0, 0.030, 0.050, 0.105),
        "Coimbra": (0.285, 1.25,  4.8, 0.036, 0.440, 0.720),
        "Evora":   (0.130, 3.05, 16.5, 0.025, 0.030, 0.060),
        "Leiria":  (0.220, 1.38,  6.8, 0.026, 0.065, 0.125),
        "Setubal": (0.235, 1.42,  7.6, 0.030, 0.050, 0.105),
    }

    mv_rows = []
    export_reg_rows = []

    for d in DISTRICTS:
        ab = DIST_ABBR[d]
        n_f = DISTRICT_META[d]["mv_feeders"]
        mu_mw, mu_dur, t_sd, exp26, z22, z26 = d_cfg[d]
        for yi, y in enumerate(years_s3):
            frac = yi / 4.0
            exp_y = round(exp26 * (0.65 + 0.35 * frac), 4)
            zexp_y = z22 + (z26 - z22) * (frac ** 1.15)
            theta_y = exp_y + zexp_y

            inst_jitter = int(rng_id.integers(-7, 11))
            cap_factor = float(rng_id.uniform(0.84, 1.04))
            export_reg_rows.append({
                "district": d,
                "year": int(y),
                "registered_export_mw_per_kwm2": exp_y,
                "registered_export_installations": max(12, int(round(exp_y * 2800 + (y - 2021) * 14 + inst_jitter))),
                "nominal_export_nameplate_mw": round(exp_y * n_f * cap_factor, 2),
            })

            dur = np.round(np.clip(rng3.gamma(shape=3.4, scale=mu_dur / 3.4, size=n_per_dy), 0.25, 8.0), 3)
            temp = np.round(np.clip(17.5 + rng3.normal(0.0, t_sd, size=n_per_dy), -3.0, 42.0), 2)
            is_day = rng3.random(n_per_dy) < 0.62
            ghi = np.round(np.where(is_day, rng3.beta(2.4, 1.6, size=n_per_dy) * 0.94, 0.0), 4)

            gross = np.clip(
                rng3.gamma(shape=14.0, scale=mu_mw / 14.0, size=n_per_dy)
                * (1.0 + 0.012 * np.abs(temp - 18.0))
                * np.where(is_day, 1.15, 0.88),
                0.08, 1.60,
            )
            btm = theta_y * ghi * np.exp(rng3.normal(0.0, 0.045, size=n_per_dy))
            gross = np.maximum(gross, btm + 0.055)
            net_mw = np.round((gross - btm) * np.exp(rng3.normal(0.0, 0.018, size=n_per_dy)), 4)

            clpu = 1.0 + c0_true * (1.0 - np.exp(-dur / tau_true)) * (1.0 + ct_true * np.abs(temp - 18.0))
            rec_mw = np.round(gross * clpu * np.exp(rng3.normal(0.0, 0.032, size=n_per_dy)), 4)

            # Portuguese seasonal rank-matched DOY assignment: preserves 100% exact temp/ghi/E3 math
            # while guaranteeing realistic winter cold, summer heat, and solar daylight windows!
            n_days_yr = 366 if (int(y) % 4 == 0) else 365
            cand_doys = rng_id.integers(0, n_days_yr, size=n_per_dy)
            # Peak summer around doy 205 (late July), coldest around doy 22 (late Jan)
            season_score = np.sin(2.0 * np.pi * (cand_doys - 114.0) / n_days_yr) + rng_id.normal(0.0, 0.16, size=n_per_dy)
            doy_sorted = cand_doys[np.argsort(season_score)]
            temp_rank = np.argsort(np.argsort(temp))
            assigned_doys = doy_sorted[temp_rank]

            fids = rng_id.integers(1, n_f + 1, size=n_per_dy)
            for k_i in range(n_per_dy):
                doy_i = int(assigned_doys[k_i])
                if ghi[k_i] > 0:
                    # Realistic Portugal solar window by season & irradiance level
                    is_winter = (doy_i < 60 or doy_i > 305)
                    is_summer = (135 <= doy_i <= 245)
                    if ghi[k_i] > 0.65:
                        hr = int(rng_id.integers(11, 16)) if is_winter else int(rng_id.integers(10, 17))
                    elif is_winter:
                        hr = int(rng_id.integers(10, 16))
                    elif is_summer:
                        hr = int(rng_id.integers(8, 19))
                    else:
                        hr = int(rng_id.integers(9, 17))
                else:
                    hr = int(rng_id.choice([0, 1, 2, 3, 4, 5, 21, 22, 23]))
                mn = int(rng_id.integers(0, 60))
                ts_dt = dt.datetime(int(y), 1, 1, 0, 0) + dt.timedelta(days=doy_i, hours=hr, minutes=mn)
                mv_rows.append({
                    "district": d,
                    "feeder_id": f"FD_{ab}_{int(fids[k_i]):03d}",
                    "outage_start_ts": ts_dt.strftime("%Y-%m-%d %H:%M"),
                    "duration_hr": float(dur[k_i]),
                    "outdoor_temp_c": float(temp[k_i]),
                    "ghi_kwm2": float(ghi[k_i]),
                    "pre_trip_net_mw": float(net_mw[k_i]),
                    "reclose_2min_mw": float(rec_mw[k_i]),
                    "scada_net_mwh": round(float(net_mw[k_i]) * float(dur[k_i]), 5),
                    "record_status": "ACTIVE",
                })

    # Chronological-first ID assignment across all 18,000 MV outages
    mv_rows.sort(key=lambda r: (r["outage_start_ts"], r["feeder_id"], r["duration_hr"]))
    mv_seq = 80107
    for r in mv_rows:
        mv_seq += int(rng_id.integers(1, 6))
        r["outage_id"] = f"MVO_{mv_seq:07d}"

    world["mv_feeder_outage_reclose_2022_2026"] = mv_rows
    world["grid_export_dg_registry_2022_2026"] = export_reg_rows

    # ------------------------------------------------------------------
    # 4. Step 4 (E4): Circuit & segment automation panels (2022-2026)
    # ------------------------------------------------------------------
    rng4 = np.random.default_rng(seed + 404)
    n_pilot = 40
    n_roll = 160
    n_seg = 8
    h_floor_true = 4.20
    alpha_true = 0.88
    beta_true = 3.0

    roll_cfg = {
        "Aveiro":  ("bimodal", 0.615, 0.33, 0.85, 11.40),
        "Braga":   ("uniform", 0.340, 0.50, 3.85,  4.55),
        "Coimbra": ("uniform", 0.365, 0.50, 4.15,  4.65),
        "Evora":   ("uniform", 0.315, 0.50, 3.90,  4.60),
        "Leiria":  ("bimodal", 0.365, 0.32, 0.90, 11.20),
        "Setubal": ("bimodal", 0.945, 0.36, 0.65, 11.10),
    }

    circ_rows = []
    seg_rows = []

    for di, d in enumerate(DISTRICTS):
        ab = DIST_ABBR[d]
        for ci in range(n_pilot):
            cid = f"CKT_{ab}_{ci + 1:03d}"
            h_true_pre = np.concatenate([rng4.uniform(0.8, 4.1, 5), rng4.uniform(4.4, 13.0, 3)])
            mw_s = np.round(rng4.uniform(0.015, 0.042, n_seg), 5)
            h_22_23 = np.round(h_true_pre[:, None] * np.exp(rng4.normal(0.0, 0.08, (n_seg, 2))), 4)
            h_true_post = np.maximum(0.3, h_true_pre - alpha_true * core._softplus(h_true_pre - h_floor_true, beta_true))
            h_24_26 = np.round(h_true_post[:, None] * np.exp(rng4.normal(0.0, 0.08, (n_seg, 3))), 4)
            h_all = np.hstack([h_22_23, h_24_26])
            for yi, yr in enumerate(range(2022, 2027)):
                auto_f = 1 if yr >= 2024 else 0
                c_mwh = 0.0
                for si_k in range(n_seg):
                    seg_id = f"{cid}_S{si_k + 1}"
                    h_val = float(h_all[si_k, yi])
                    mw_val = float(mw_s[si_k])
                    mwh_val = round(mw_val * h_val, 6)
                    c_mwh += mwh_val
                    seg_rows.append({
                        "segment_id": seg_id,
                        "circuit_id": cid,
                        "district": d,
                        "year": yr,
                        "rollout_cohort": "PILOT_2024",
                        "segment_load_mw": mw_val,
                        "segment_outage_hours": h_val,
                        "segment_outage_mwh": mwh_val,
                        "sectionalizer_active": auto_f,
                        "record_status": "ACTIVE",
                    })
                circ_rows.append({
                    "circuit_id": cid,
                    "district": d,
                    "year": yr,
                    "rollout_cohort": "PILOT_2024",
                    "circuit_load_mw": round(float(np.sum(mw_s)), 5),
                    "circuit_outage_mwh": round(c_mwh, 6),
                    "sectionalizer_active": auto_f,
                    "record_status": "ACTIVE",
                })

        mode, tot_mw_c, hi_frac, lo_h, hi_h = roll_cfg[d]
        for ci in range(n_roll):
            cid = f"CKT_{ab}_{n_pilot + ci + 1:03d}"
            c_mw = tot_mw_c * float(rng4.uniform(0.86, 1.14))
            if mode == "uniform":
                h_true_pre = rng4.uniform(lo_h, hi_h, n_seg)
                mw_s = np.round(c_mw * rng4.dirichlet(np.full(n_seg, 4.0)), 5)
            else:
                h_lo = np.clip(rng4.normal(lo_h, 0.15, 5), 0.45, 2.5)
                h_hi = np.clip(rng4.normal(hi_h, 0.80, 3), 6.0, 16.5)
                h_true_pre = np.concatenate([h_lo, h_hi])
                w_lo = (1.0 - hi_frac) * rng4.dirichlet(np.full(5, 5.0))
                w_hi = hi_frac * rng4.dirichlet(np.full(3, 5.0))
                mw_s = np.round(c_mw * np.concatenate([w_lo, w_hi]), 5)
            h_22_26 = np.round(h_true_pre[:, None] * np.exp(rng4.normal(0.0, 0.08, (n_seg, 5))), 4)
            for yi, yr in enumerate(range(2022, 2027)):
                c_mwh = 0.0
                for si_k in range(n_seg):
                    seg_id = f"{cid}_S{si_k + 1}"
                    h_val = float(h_22_26[si_k, yi])
                    mw_val = float(mw_s[si_k])
                    mwh_val = round(mw_val * h_val, 6)
                    c_mwh += mwh_val
                    seg_rows.append({
                        "segment_id": seg_id,
                        "circuit_id": cid,
                        "district": d,
                        "year": yr,
                        "rollout_cohort": "ROLLOUT_2028",
                        "segment_load_mw": mw_val,
                        "segment_outage_hours": h_val,
                        "segment_outage_mwh": mwh_val,
                        "sectionalizer_active": 0,
                        "record_status": "ACTIVE",
                    })
                circ_rows.append({
                    "circuit_id": cid,
                    "district": d,
                    "year": yr,
                    "rollout_cohort": "ROLLOUT_2028",
                    "circuit_load_mw": round(float(np.sum(mw_s)), 5),
                    "circuit_outage_mwh": round(c_mwh, 6),
                    "sectionalizer_active": 0,
                    "record_status": "ACTIVE",
                })

    # Chronological-first panel IDs by (year, circuit_id / segment_id)
    circ_rows.sort(key=lambda r: (r["year"], r["circuit_id"]))
    c_seq = 90011
    for r in circ_rows:
        c_seq += int(rng_id.integers(1, 5))
        r["panel_id"] = f"CP{c_seq:06d}"

    seg_rows.sort(key=lambda r: (r["year"], r["segment_id"]))
    s_seq = 400103
    for r in seg_rows:
        s_seq += int(rng_id.integers(1, 5))
        r["seg_row_id"] = f"SG{s_seq:07d}"

    world["circuit_automation_panel_2022_2026"] = circ_rows
    world["segment_outage_panel_2022_2026"] = seg_rows

    # ------------------------------------------------------------------
    # 5. Two realistic unlabelled operational distractors (chronological IDs!)
    # ------------------------------------------------------------------
    rng_d = np.random.default_rng(seed + 909)
    contractors = [
        "SilvaVerde Florestal Lda", "EixoNorte Servicos Tecnicos",
        "TagusMatos Gestao Ambiental", "SerraLimpa Manutencao SA",
        "Atlantide Podas Industriais", "BeiraTrilho Limpeza Lda",
    ]
    veg_rows = []
    for d in DISTRICTS:
        n_c = int(round(DISTRICT_META[d]["line_km_60kv"] * 0.16))
        for _ in range(n_c):
            d_dt = dt.date(2026, 1, 1) + dt.timedelta(days=int(rng_d.integers(4, 355)))
            ha = round(float(rng_d.gamma(3.2, 4.1)), 2)
            rate = round(float(rng_d.uniform(410.0, 680.0)), 2)
            veg_rows.append({
                "district": d,
                "contractor_name": str(rng_d.choice(contractors)),
                "completion_date": d_dt.isoformat(),
                "corridor_hectares": ha,
                "invoice_eur": round(ha * rate, 2),
                "compliance_status": str(rng_d.choice(["CLEARED", "CLEARED", "CLEARED", "REINSPECT"])),
            })
    veg_rows.sort(key=lambda r: (r["completion_date"], r["district"], r["contractor_name"]))
    v_seq = 7102
    for r in veg_rows:
        v_seq += int(rng_d.integers(2, 11))
        r["contract_ref"] = f"VEG26_{v_seq:05d}"
    world["substation_vegetation_contracts_2026"] = veg_rows

    depots = {
        "Aveiro": ["Dep_Aveiro_Norte", "Dep_Agueda"],
        "Braga": ["Dep_Braga_Sul", "Dep_Guimaraes"],
        "Coimbra": ["Dep_Coimbra_Centro", "Dep_Figueira"],
        "Evora": ["Dep_Evora_Leste", "Dep_Estremoz"],
        "Leiria": ["Dep_Leiria_Oeste", "Dep_Pombal"],
        "Setubal": ["Dep_Setubal_Porto", "Dep_Almada"],
    }
    fleet_rows = []
    for d in DISTRICTS:
        n_v = int(round(DISTRICT_META[d]["mv_feeders"] * 0.50))
        for _ in range(n_v):
            m_idx = int(rng_d.integers(1, 13))
            liters = round(float(rng_d.gamma(12.0, 38.0)), 1)
            km = round(liters * float(rng_d.uniform(6.4, 9.2)), 1)
            fleet_rows.append({
                "district": d,
                "depot_name": str(rng_d.choice(depots[d])),
                "billing_month": f"2026-{m_idx:02d}",
                "diesel_liters": liters,
                "distance_km": km,
                "fuel_spend_eur": round(liters * float(rng_d.uniform(1.56, 1.78)), 2),
            })
    fleet_rows.sort(key=lambda r: (r["billing_month"], r["district"], r["depot_name"], r["diesel_liters"]))
    f_seq = 88101
    for r in fleet_rows:
        f_seq += int(rng_d.integers(3, 13))
        r["log_id"] = f"FLT26_{f_seq:06d}"
    world["regional_fleet_fuel_log_2026"] = fleet_rows

    return world


if __name__ == "__main__":
    w = generate_world(SEED)
    for k, v in w.items():
        if isinstance(v, list):
            print(f"{k:42s}: {len(v):7d} rows")
        elif hasattr(v, "shape"):
            print(f"{k:42s}: array {v.shape}")
