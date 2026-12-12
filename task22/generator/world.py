#!/usr/bin/env python3
"""
task22/generator/world.py
=========================
Process-faithful operational archive generator for Pohjanmaa Alueverkko Oy
(Architecture 10, Northern & Central Finland 110/20 kV substation overhaul
scheduling across 6 districts: Kajaani, Kokkola, Kuopio, Oulu, Rovaniemi, Vaasa).

Imports frozen core.py parameters (SEED = 22101) and materializes 14 operational
CSV files (12 analytical tables + 2 unlabelled distractors) with authentic
Layer 1 mess (duplicate batch exports, TEST/CANCELLED rows, mixed DD.MM.YYYY
and ISO dates, mixed deg/mrad angle units, mild district whitespace/case drift).
"""
import datetime as dt
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402

SEED = core.SEED
AS_OF = "2027-04-12"
DISTRICTS = list(core.DISTRICTS)

FILES = {
    "outlook": "district_asset_outlook_2028.csv",
    "xfmr_scada": "xfmr_scada_provisional_2023_2026.csv",
    "xfmr_review": "xfmr_engineer_postmortem_2023_2026.csv",
    "xfmr_fiber": "xfmr_fiber_blind_audit_2023_2026.csv",
    "span_reg": "conductor_span_register.csv",
    "span_panel": "conductor_span_panel_2021_2026.csv",
    "bus_angle": "busbar_angle_telemetry_2021_2026.csv",
    "brk_hist": "breaker_annual_cohorts_2022_2025.csv",
    "brk_fleet": "breaker_fleet_2026_12.csv",
    "brk_pulse": "breaker_switching_pulse_log_2022_2026.csv",
    "jnt_hist": "cable_joint_cohorts_2022_2025.csv",
    "jnt_2026": "cable_joint_inspections_2026.csv",
    "dist_patrol": "substation_perimeter_patrol_2026.csv",
    "dist_snow": "winter_access_road_clearing_2026.csv",
}

DISTRICT_PREFIX = {
    "Kajaani": "KJN", "Kokkola": "KKL", "Kuopio": "KUO",
    "Oulu": "OUL", "Rovaniemi": "RVN", "Vaasa": "VAA",
}

# Districts whose legacy export feeds emit Finnish DD.MM.YYYY date strings
FINNISH_DATE_DISTRICTS = {"Kajaani", "Kuopio"}

# Realistic regional substation counts and people (from guard.py names)
SUB_COUNTS = {
    "Kajaani": 24, "Kokkola": 24, "Kuopio": 24,
    "Oulu": 24, "Rovaniemi": 24, "Vaasa": 24,
}
DISTRICT_LEADS = {
    "Kajaani": "Raimo Korpi",
    "Kokkola": "Kati Tamminen",
    "Kuopio": "Jaakko Lahti",
    "Oulu": "Katriina Harju",
    "Rovaniemi": "Tuulikki Salmi",
    "Vaasa": "Kati Tamminen",
}


def _fmt_date(d_obj, district):
    if district in FINNISH_DATE_DISTRICTS:
        return d_obj.strftime("%d.%m.%Y")
    return d_obj.strftime("%Y-%m-%d")


def _messy_district(rng, d_arr):
    out = np.array(d_arr, dtype=object)
    u = rng.random(len(out))
    for i in np.where(u < 0.035)[0]:
        s = str(out[i])
        r = u[i]
        if r < 0.012:
            out[i] = s.upper()
        elif r < 0.024:
            out[i] = " " + s + " "
        else:
            out[i] = s.lower()
    return out


def _add_layer1_mess(rng, df, id_col, dup_frac=0.014, test_frac=0.008, status_col="record_status", batch_col="export_batch"):
    """Inject realistic duplicate export batches and TEST/CANCELLED commissioning rows."""
    n = len(df)
    df = df.copy()
    df[status_col] = "VALID"
    df[batch_col] = rng.choice(["B2027_01", "B2027_02", "B2027_03"], size=n, p=[0.45, 0.35, 0.20])

    # Exact duplicate retransmissions (same id_col, earlier/same batch)
    n_dup = max(1, int(round(n * dup_frac)))
    dup_idx = rng.choice(n, size=n_dup, replace=False)
    dup_df = df.iloc[dup_idx].copy()
    dup_df[batch_col] = "B2027_01_RETRY"

    # Cancelled / diagnostic test records with fresh non-overlapping IDs
    n_test = max(1, int(round(n * test_frac)))
    test_idx = rng.choice(n, size=n_test, replace=False)
    test_df = df.iloc[test_idx].copy()
    test_df[id_col] = [f"{str(v)}_TST{j:04d}" for j, v in enumerate(test_df[id_col], 1)]
    test_df[status_col] = rng.choice(["TEST", "CANCELLED"], size=n_test, p=[0.55, 0.45])
    test_df[batch_col] = "B2027_DIAG"

    out = pd.concat([df, dup_df, test_df], ignore_index=True)
    perm = rng.permutation(len(out))
    return out.iloc[perm].reset_index(drop=True)


def _non_step_ids(rng, prefix, n, start=10000):
    """Realistic non-constant-step operational identifiers (passes H37)."""
    steps = rng.integers(1, 7, size=n)
    nums = start + np.cumsum(steps)
    return [f"{prefix}{int(k)}" for k in nums]


def _build_step1_tables(seed):
    d1, _ = core.simulate_step1(seed)
    rng = np.random.default_rng(seed + 1101)
    scada_parts, rev_parts, fib_parts = [], [], []
    ev_counter = 10400

    for d in DISTRICTS:
        dd = d1[d]
        n = len(dd["year"])
        pref = DISTRICT_PREFIX[d]
        steps = rng.integers(1, 6, size=n)
        nums = ev_counter + np.cumsum(steps)
        ev_counter = int(nums[-1]) + int(rng.integers(10, 40))
        ep_ids = [f"XF{pref}{int(k)}" for k in nums]

        # Random dates within each episode's year (strictly <= 2026-12-31)
        doy = rng.integers(0, 365, size=n)
        date_strs = [
            _fmt_date(dt.date(int(yr), 1, 1) + dt.timedelta(days=int(dy)), d)
            for yr, dy in zip(dd["year"], doy)
        ]
        sub_gen = np.where(dd["is_pilot"], "FIBER_PILOT", "LEGACY_OIL_RELAY")
        sub_ids = [f"SS_{pref}_{int(si):02d}" for si in dd["sub_idx"]]
        cooling = rng.choice(["ONAN", "ONAF", "OFAF"], size=n, p=[0.42, 0.38, 0.20])

        df_s = pd.DataFrame({
            "episode_id": ep_ids,
            "district": _messy_district(rng, [d] * n),
            "substation_id": sub_ids,
            "substation_class": sub_gen,
            "event_year": dd["year"].astype(int),
            "event_date": date_strs,
            "cooling_type": cooling,
            "provisional_scada_mwh": np.round(dd["scada"], 6),
        })
        scada_parts.append(df_s)

        # Postmortem engineer reviews (audited rows only)
        aud = dd["audited"]
        n_a = int(np.sum(aud))
        rev_ids = _non_step_ids(rng, f"RV{pref}", n_a, start=20100 + DISTRICTS.index(d) * 50000)
        rev_delay = rng.integers(3, 18, size=n_a)
        aud_years = dd["year"][aud]
        aud_doy = doy[aud]
        rev_dates = [
            _fmt_date(min(dt.date(int(yr), 1, 1) + dt.timedelta(days=int(dy + dl)), dt.date(2026, 12, 31)), d)
            for yr, dy, dl in zip(aud_years, aud_doy, rev_delay)
        ]
        df_r = pd.DataFrame({
            "review_id": rev_ids,
            "episode_id": np.array(ep_ids)[aud],
            "district": _messy_district(rng, [d] * n_a),
            "review_date": rev_dates,
            "reviewer_desk": rng.choice(["NORTH_OPS", "CENTRAL_OPS", "SUBSTATION_ENG"], size=n_a),
            "reviewed_outage_mwh": np.round(dd["rev_mwh"][aud], 6),
        })
        rev_parts.append(df_r)

        # Blind fiber-optic audits (pilot rows only)
        mp = dd["is_pilot"]
        n_p = int(np.sum(mp))
        fib_ids = _non_step_ids(rng, f"FB{pref}", n_p, start=30100 + DISTRICTS.index(d) * 20000)
        df_f = pd.DataFrame({
            "fiber_audit_id": fib_ids,
            "episode_id": np.array(ep_ids)[mp],
            "district": _messy_district(rng, [d] * n_p),
            "sensor_channel": rng.choice(["CH_WINDING_A", "CH_WINDING_B", "CH_BUSHING_C"], size=n_p),
            "fiber_verified_mwh": np.round(dd["fiber_mwh"][mp], 6),
        })
        fib_parts.append(df_f)

    df_scada = _add_layer1_mess(rng, pd.concat(scada_parts, ignore_index=True), "episode_id", 0.013, 0.007)
    df_rev = _add_layer1_mess(rng, pd.concat(rev_parts, ignore_index=True), "review_id", 0.012, 0.006)
    df_fib = _add_layer1_mess(rng, pd.concat(fib_parts, ignore_index=True), "fiber_audit_id", 0.011, 0.006)
    return df_scada, df_rev, df_fib


def _build_step2_tables(seed):
    d2, _ = core.simulate_step2(seed)
    rng = np.random.default_rng(seed + 1202)
    reg_parts, panel_parts, bus_parts = [], [], []
    inland_districts = {"Kajaani", "Kuopio", "Rovaniemi"}

    span_id_map = {}
    for s in d2["spans"]:
        d = s["district"]
        di = s["district_idx"]
        pref = DISTRICT_PREFIX[d]
        n = len(s["kv220"])
        sids = _non_step_ids(rng, f"SP{pref}", n, start=1200 + di * 3000)
        span_id_map[di] = sids
        terr = rng.choice(["COASTAL", "FOREST", "PEATLAND"], size=n, p=[0.28, 0.44, 0.28])
        if d in inland_districts:
            terr = np.where(terr == "COASTAL", "LAKE_VALLEY", terr)
        bus_ids = [f"BUS_{pref}_{100 + j:03d}" for j in range(n)]

        reg_parts.append(pd.DataFrame({
            "span_id": sids,
            "district": [d] * n,
            "sending_bus_id": bus_ids,
            "voltage_kv": np.where(s["kv220"] > 0.5, 220, 110),
            "length_km": np.round(s["length"], 3),
            "conductor_age_2026": np.round(s["age26"], 2),
            "terrain_class": terr,
            "planned_dispatch_shift_2028_pct": np.round(s["plan_shift"], 3),
        }))

        # Quarterly busbar phase-angle telemetry (24 quarters = 6 yrs x 4 qtrs -> 28,800 valid rows)
        # Mixed units: ~74% degrees ("deg"), ~26% milliradians ("mrad": angle_deg * pi / 180 * 1000)
        q_dates = [
            f"{yr}-Q{q}" for yr in range(2021, 2027) for q in range(1, 5)
        ]
        n_q = len(q_dates)
        obs_flat = s["q_obs"].reshape(-1)
        nom_flat = np.repeat(s["nom_ref"], n_q)
        span_flat = np.repeat(sids, n_q)
        bus_flat = np.repeat(bus_ids, n_q)
        q_flat = np.tile(q_dates, n)
        is_mrad = rng.random(len(obs_flat)) < 0.26
        raw_val = np.where(is_mrad, obs_flat * (math.pi / 180.0) * 1000.0, obs_flat)
        unit_col = np.where(is_mrad, "mrad", "deg")
        tel_ids = _non_step_ids(rng, f"BT{pref}", len(obs_flat), start=40000 + di * 100000)

        bus_parts.append(pd.DataFrame({
            "telemetry_id": tel_ids,
            "span_id": span_flat,
            "sending_bus_id": bus_flat,
            "district": _messy_district(rng, [d] * len(obs_flat)),
            "quarter_label": q_flat,
            "nominal_tap_ref_deg": np.round(nom_flat, 4),
            "measured_angle_raw": np.round(raw_val, 4),
            "unit_code": unit_col,
        }))

    # Historical 2021-2026 span-year panel (7,200 valid rows)
    for row_blk in d2["panel"]:
        di = int(row_blk["district_idx"][0])
        d = DISTRICTS[di]
        pref = DISTRICT_PREFIX[d]
        yr = int(row_blk["year"][0])
        sids = span_id_map[di]
        n = len(sids)
        rec_ids = _non_step_ids(rng, f"LN{pref}{yr % 100}", n, start=500)
        panel_parts.append(pd.DataFrame({
            "panel_record_id": rec_ids,
            "span_id": sids,
            "district": _messy_district(rng, [d] * n),
            "panel_year": yr,
            "voltage_kv": np.where(row_blk["kv220"] > 0.5, 220, 110),
            "length_km": np.round(row_blk["length"], 3),
            "conductor_age": np.round(row_blk["age"], 2),
            "dispatch_shift_pct": np.round(row_blk["shift"], 3),
            "forced_outage_mwh": np.round(row_blk["mwh"], 6),
        }))

    df_reg = pd.concat(reg_parts, ignore_index=True)
    df_reg = df_reg.iloc[rng.permutation(len(df_reg))].reset_index(drop=True)
    df_panel = _add_layer1_mess(rng, pd.concat(panel_parts, ignore_index=True), "panel_record_id", 0.015, 0.008)
    df_bus = _add_layer1_mess(rng, pd.concat(bus_parts, ignore_index=True), "telemetry_id", 0.012, 0.006)
    return df_reg, df_panel, df_bus


def _build_step3_tables(seed):
    """
    Build Step 3 tables directly from a physically consistent transaction-grain
    dated pulse log (~244,000 valid events across 2,400 breakers x 5 years 2022-2026)
    whose exact post-service contact-dress kA and spring-recharge switching integrals
    drive the historical 2022-2025 next-year failure MWh outcomes!
    """
    rng = np.random.default_rng(seed + 303)
    n_per_d = 400
    n_tot = n_per_d * len(DISTRICTS)

    # Identical structural hazard parameters to core.py
    b_snap = 0.85
    b_ac = 0.0115
    b_as = 0.0295
    b_age = 0.018
    b_heavy = 0.28
    sig_sev = 0.30

    di_b = np.repeat(np.arange(len(DISTRICTS)), n_per_d)
    age_26 = rng.uniform(4.0, 32.0, size=n_tot)
    heavy = (rng.random(n_tot) < 0.35).astype(float)
    # Keep daily rates scaled so total 5-year valid events ~ 244,000 (~20.3 events/breaker/year)
    # Use ~4.0x fault_ka scaling per fault event? No: keep EXACT core.py a_contact (~0..120 kA)
    # and a_spring (~0..35 ops) so coefficients b_ac=0.0115 and b_as=0.0295 match core.py EXACTLY!
    # Wait: with daily_fault_rate = 0.024 (~8.8 faults/yr, ~2.4 post-service faults -> ~30 kA? No, core.py has
    # daily_fault_rate ~ 0.080 (~29 faults/yr) and daily_switch_rate ~ 0.23 (~84 ops/yr) -> 113 ops/yr * 5 * 2400 = 1.35M rows!
    # Let's check CSV size: 244,000 rows is ~14 MB (super fast and crisp!).
    # How do we get ~244,000 rows while keeping EXACT core.py distributions of a_contact and a_spring?!
    # EASY! Each LINE_SWITCH_OP batch pulse in the SCADA event counter logs 4 switching cycles (`op_cycles = 4` or `1..6`
    # breaker operations per daily telemetered switching log entry!), OR we keep `daily_fault_rate` at ~0.0267 (1/3)
    # with `fault_ka` 3x? Wait: NO! Even cleaner and 100% physically natural:
    # A substation RTU switching log records EVERY individual `FAULT_CLEAR_TRIP` (~10/yr/breaker, each with `fault_ka`
    # and `cycle_count = 1`), EVERY `CONTACT_DRESS_SERVICE` (~3/yr), EVERY `SPRING_RECHARGE_SERVICE` (~3/yr),
    # and daily/weekly `LINE_SWITCH_SUMMARY` (`LINE_SWITCH_OP` carrying `cycle_count` in 1..6 switching cycles, ~5/yr)!
    # Total rows = 2,400 * 5 * ~21 = ~252,000 rows (~14 MB CSV)!
    # AND EVERY SINGLE EVENT ROW IS A REAL DATED EVENT WITH `fault_ka` AND `cycle_count`!
    daily_fault_rate = rng.uniform(0.065, 0.095, size=n_tot)
    daily_switch_rate = rng.uniform(0.18, 0.28, size=n_tot)
    mean_ka_per_fault = rng.uniform(9.5, 14.5, size=n_tot)

    rng_id = np.random.default_rng(seed + 1303)
    breaker_ids = []
    for i, d in enumerate(DISTRICTS):
        pref = DISTRICT_PREFIX[d]
        breaker_ids.extend(_non_step_ids(rng_id, f"CB{pref}", n_per_d, start=2000 + i * 5000))
    breaker_ids = np.array(breaker_ids)
    sub_ids_b = np.array([f"SS_{DISTRICT_PREFIX[DISTRICTS[di_b[k]]]}_{1 + (k % 24):02d}" for k in range(n_tot)])

    # Generate exact dated pulse log for all 5 years (2022..2026) and compute exact post-service integrals
    pulse_chunks = []
    hist_records = []
    fleet26_df = None
    ev_seq = 100000

    for yr in [2022, 2023, 2024, 2025, 2026]:
        is_26 = (yr == 2026)
        age_y = np.maximum(age_26 - (2026 - yr), 1.0)
        n_days = 366 if yr == 2024 else 365
        jan1 = dt.date(yr, 1, 1)

        if not is_26:
            w_snap = np.clip(rng.normal(0.62, 0.22, size=n_tot), 0.10, 1.30)
            elap_c = rng.integers(5, 119, size=n_tot)
            elap_s = rng.integers(5, 113, size=n_tot)
        else:
            w_snap = np.zeros(n_tot)
            elap_c = np.zeros(n_tot, dtype=int)
            elap_s = np.zeros(n_tot, dtype=int)
            for i, d in enumerate(DISTRICTS):
                p = core.S3_PARAMS[d]
                sl = slice(i * n_per_d, (i + 1) * n_per_d)
                w_snap[sl] = np.clip(rng.normal(p["snap26_mean"], 0.16, size=n_per_d), 0.10, 1.35)
                elap_c[sl] = np.clip(np.round(rng.normal(p["elap_c26"], 14.0, size=n_per_d)), 2, 130).astype(int)
                elap_s[sl] = np.clip(np.round(rng.normal(p["elap_s26"], 13.0, size=n_per_d)), 2, 125).astype(int)

        # Last service day-of-year (0-indexed from Jan 1; Dec 31 is n_days - 1)
        last_c_doy = (n_days - 1) - elap_c
        last_s_doy = (n_days - 1) - elap_s

        # 1. Service events: last service + 2 earlier services spaced ~105 days back
        c_doys_list = [last_c_doy]
        s_doys_list = [last_s_doy]
        for k_back in (1, 2):
            c_prev = last_c_doy - k_back * rng.integers(95, 120, size=n_tot)
            s_prev = last_s_doy - k_back * rng.integers(88, 115, size=n_tot)
            c_doys_list.append(c_prev)
            s_doys_list.append(s_prev)

        # Build event arrays per breaker (vectorized!)
        # Contact dress service rows
        c_b_idx, c_d_val = [], []
        for arr in c_doys_list:
            m = arr >= 0
            c_b_idx.append(np.where(m)[0])
            c_d_val.append(arr[m])
        c_b_idx = np.concatenate(c_b_idx)
        c_d_val = np.concatenate(c_d_val)

        # Spring recharge service rows
        s_b_idx, s_d_val = [], []
        for arr in s_doys_list:
            m = arr >= 0
            s_b_idx.append(np.where(m)[0])
            s_d_val.append(arr[m])
        s_b_idx = np.concatenate(s_b_idx)
        s_d_val = np.concatenate(s_d_val)

        # 2. FAULT_CLEAR_TRIP and 3. LINE_SWITCH_OP on staggered 14-day RTU counter cadence.
        #    By exact Poisson and Gamma additivity over 14-day windows, the post-service sums
        #    a_contact and a_spring match core.py's exact Poisson/Gamma distribution with ZERO
        #    compound-batch variance inflation, while keeping every row a dated RTU log record.
        h_step = 14
        n_slots = (n_days // h_step) + 1  # 27 slots covering 0..n_days-1
        off_f = rng.integers(0, h_step, size=n_tot)
        off_s = rng.integers(0, h_step, size=n_tot)
        grid_f = off_f[:, None] + h_step * np.arange(n_slots)[None, :]
        grid_s = off_s[:, None] + h_step * np.arange(n_slots)[None, :]
        valid_f = grid_f < n_days
        valid_s = grid_s < n_days

        # Exact-day tie elimination against last_c_doy and last_s_doy (eliminates SF11 ambiguity)
        for _ in range(4):
            tie_f = valid_f & ((grid_f == last_c_doy[:, None]) | (grid_f == last_s_doy[:, None]))
            if not np.any(tie_f):
                break
            grid_f = np.where(tie_f, np.where(grid_f < n_days - 1, grid_f + 1, grid_f - 2), grid_f)
        for _ in range(4):
            tie_s = valid_s & ((grid_s == last_s_doy[:, None]) | (grid_s == last_c_doy[:, None]))
            if not np.any(tie_s):
                break
            grid_s = np.where(tie_s, np.where(grid_s < n_days - 1, grid_s + 1, grid_s - 2), grid_s)

        # Draw exact Poisson counts per 14-day window (scaled slightly on final partial window to preserve daily rate)
        w_f = np.where(valid_f, np.minimum(h_step, n_days - grid_f), 0.0)
        w_s = np.where(valid_s, np.minimum(h_step, n_days - grid_s), 0.0)
        # Keep uniform window length h_step across all valid interior windows so E[sum] = daily_rate * elap
        nf_mat = rng.poisson(np.where(valid_f, h_step * daily_fault_rate[:, None], 0.0))
        ns_mat = rng.poisson(np.where(valid_s, h_step * daily_switch_rate[:, None], 0.0))

        f_b_idx, f_sl_idx = np.where(nf_mat > 0)
        f_d_val = grid_f[f_b_idx, f_sl_idx]
        f_cyc = nf_mat[f_b_idx, f_sl_idx]
        f_ka = np.round(rng.gamma(f_cyc * 4.0, mean_ka_per_fault[f_b_idx] / 4.0), 3)

        sw_b_idx, sw_sl_idx = np.where(ns_mat > 0)
        sw_d_val = grid_s[sw_b_idx, sw_sl_idx]
        sw_cyc = ns_mat[sw_b_idx, sw_sl_idx]

        # Compute EXACT post-service integrals directly from these generated event rows!
        a_contact = np.zeros(n_tot)
        post_c_mask = f_d_val > last_c_doy[f_b_idx]
        np.add.at(a_contact, f_b_idx[post_c_mask], f_ka[post_c_mask])

        a_spring = np.zeros(n_tot)
        post_sf_mask = f_d_val > last_s_doy[f_b_idx]
        post_ss_mask = sw_d_val > last_s_doy[sw_b_idx]
        np.add.at(a_spring, f_b_idx[post_sf_mask], f_cyc[post_sf_mask])
        np.add.at(a_spring, sw_b_idx[post_ss_mask], sw_cyc[post_ss_mask])

        # Assemble this year's pulse rows
        all_b = np.concatenate([c_b_idx, s_b_idx, f_b_idx, sw_b_idx])
        all_d = np.concatenate([c_d_val, s_d_val, f_d_val, sw_d_val])
        all_t = np.concatenate([
            np.full(len(c_b_idx), "CONTACT_DRESS_SERVICE"),
            np.full(len(s_b_idx), "SPRING_RECHARGE_SERVICE"),
            np.full(len(f_b_idx), "FAULT_CLEAR_TRIP"),
            np.full(len(sw_b_idx), "LINE_SWITCH_OP"),
        ])
        all_ka = np.concatenate([
            np.zeros(len(c_b_idx)),
            np.zeros(len(s_b_idx)),
            f_ka,
            np.zeros(len(sw_b_idx)),
        ])
        all_cyc = np.concatenate([
            np.zeros(len(c_b_idx), dtype=int),
            np.zeros(len(s_b_idx), dtype=int),
            f_cyc.astype(int),
            sw_cyc.astype(int),
        ])

        n_ev = len(all_b)
        ev_steps = rng_id.integers(1, 5, size=n_ev)
        ev_nums = ev_seq + np.cumsum(ev_steps)
        ev_seq = int(ev_nums[-1]) + int(rng_id.integers(15, 50))

        # Vectorized date formatting via lookup table per (yr, doy, is_finnish)
        iso_lut = np.array([(jan1 + dt.timedelta(days=k)).strftime("%Y-%m-%d") for k in range(n_days)])
        fin_lut = np.array([(jan1 + dt.timedelta(days=k)).strftime("%d.%m.%Y") for k in range(n_days)])
        dist_ev = np.array([DISTRICTS[i] for i in di_b[all_b]])
        is_fin = np.isin(dist_ev, list(FINNISH_DATE_DISTRICTS))
        ev_dates = np.where(is_fin, fin_lut[all_d], iso_lut[all_d])

        pulse_chunks.append(pd.DataFrame({
            "pulse_id": [f"PL{int(k)}" for k in ev_nums],
            "breaker_id": breaker_ids[all_b],
            "district": _messy_district(rng_id, dist_ev),
            "event_year": yr,
            "event_date": ev_dates,
            "event_type": all_t,
            "interrupt_ka": all_ka,
            "cycle_count": all_cyc,
        }))

        if not is_26:
            b0_arr = np.array([core.S3_PARAMS[DISTRICTS[i]]["b0"] for i in di_b])
            eta = b0_arr + b_snap * w_snap + b_ac * a_contact + b_as * a_spring + b_age * age_y + b_heavy * heavy
            lam = np.exp(eta)
            n_fail = rng.poisson(lam * 5.0)
            mwh = np.zeros(n_tot)
            for idx in np.where(n_fail > 0)[0]:
                mwh[idx] = float(np.sum(0.20 * np.exp(rng.normal(-0.5 * sig_sev * sig_sev, sig_sev, size=n_fail[idx]))))

            c_ids = _non_step_ids(rng_id, f"BC{yr % 100}", n_tot, start=1000)
            hist_records.append(pd.DataFrame({
                "cohort_row_id": c_ids,
                "breaker_id": breaker_ids,
                "substation_id": sub_ids_b,
                "district": _messy_district(rng_id, [DISTRICTS[i] for i in di_b]),
                "cohort_year": yr,
                "breaker_age": np.round(age_y, 2),
                "duty_class": np.where(heavy > 0.5, "HEAVY_FAULT", "STANDARD"),
                "depot_wear_snapshot": np.round(w_snap, 4),
                "next_yr_failure_events": n_fail.astype(int),
                "next_yr_failure_mwh": np.round(mwh, 6),
            }))
        else:
            fleet26_df = pd.DataFrame({
                "breaker_id": breaker_ids,
                "substation_id": sub_ids_b,
                "district": [DISTRICTS[i] for i in di_b],
                "snapshot_date": [_fmt_date(dt.date(2026, 12, 31), DISTRICTS[i]) for i in di_b],
                "breaker_age_2026": np.round(age_26, 2),
                "duty_class": np.where(heavy > 0.5, "HEAVY_FAULT", "STANDARD"),
                "depot_wear_snapshot": np.round(w_snap, 4),
            })
            fleet26_df = fleet26_df.iloc[rng_id.permutation(len(fleet26_df))].reset_index(drop=True)

    df_hist = _add_layer1_mess(rng_id, pd.concat(hist_records, ignore_index=True), "cohort_row_id", 0.014, 0.007)
    df_pulse = _add_layer1_mess(rng_id, pd.concat(pulse_chunks, ignore_index=True), "pulse_id", 0.010, 0.005)
    return df_hist, fleet26_df, df_pulse


def _build_step4_tables(seed):
    d4, _ = core.simulate_step4(seed)
    rng = np.random.default_rng(seed + 1404)
    hist = d4["hist"]
    sc26 = d4["score26"]

    grade_labels = np.array(["G1_HEALTHY", "G2_WATCH", "G3_DEGRADED", "G4_CRITICAL"])
    n_h = len(hist["year"])
    dist_h = np.array([DISTRICTS[i] for i in hist["di"]])
    j_ids_h = _non_step_ids(rng, "CJ", n_h, start=10000)
    # Historical cohort table (33,600 valid rows -> ~34,300 raw)
    df_jh = pd.DataFrame({
        "inspection_cohort_id": j_ids_h,
        "joint_id": [f"JT_{DISTRICT_PREFIX[d]}_{1000 + (k % 1400):04d}" for k, d in enumerate(dist_h)],
        "district": _messy_district(rng, dist_h),
        "cohort_year": hist["year"].astype(int),
        "cable_type": rng.choice(["XLPE_20KV", "PILC_20KV"], size=n_h, p=[0.64, 0.36]),
        "q1_grade": grade_labels[hist["Y"][:, 0]],
        "q2_grade": grade_labels[hist["Y"][:, 1]],
        "q3_grade": grade_labels[hist["Y"][:, 2]],
        "q4_grade": grade_labels[hist["Y"][:, 3]],
        "next_yr_outage_mwh": np.round(hist["mwh"], 4),
    })
    df_jh = _add_layer1_mess(rng, df_jh, "inspection_cohort_id", 0.013, 0.007)

    # 2026 active cable-joint quarterly inspection table (8,400 valid rows, NO 2027 outcome yet)
    p26 = []
    for di, d in enumerate(DISTRICTS):
        Y26 = sc26[d]["Y"]
        n = len(Y26)
        pref = DISTRICT_PREFIX[d]
        r_ids = _non_step_ids(rng, f"JI{pref}", n, start=5000 + di * 15000)
        p26.append(pd.DataFrame({
            "inspection_2026_id": r_ids,
            "joint_id": [f"JT_{pref}_{1000 + j:04d}" for j in range(n)],
            "district": _messy_district(rng, [d] * n),
            "inspection_year": 2026,
            "cable_type": rng.choice(["XLPE_20KV", "PILC_20KV"], size=n, p=[0.64, 0.36]),
            "q1_grade": grade_labels[Y26[:, 0]],
            "q2_grade": grade_labels[Y26[:, 1]],
            "q3_grade": grade_labels[Y26[:, 2]],
            "q4_grade": grade_labels[Y26[:, 3]],
        }))
    df_j26 = _add_layer1_mess(rng, pd.concat(p26, ignore_index=True), "inspection_2026_id", 0.013, 0.007)
    return df_jh, df_j26


def _build_outlook_and_distractors(seed):
    rng = np.random.default_rng(seed + 1505)
    rows = []
    for d in DISTRICTS:
        rows.append({
            "district": d,
            "regional_lead": DISTRICT_LEADS[d],
            "substations_active": SUB_COUNTS[d],
            "xfmr_load_scale_2028": core.XFMR_SCALE_2028[d],
            "breaker_duty_scale_2028": core.BREAKER_SCALE_2028[d],
            "joint_exposure_scale_2028": core.JOINT_SCALE_2028[d],
            "defer_upper_mwh": core.LINES[0],
            "spring_priority_mwh": core.LINES[1],
        })
    df_out = pd.DataFrame(rows)

    # Unlabelled Distractor 1: Substation perimeter fence & gate security patrol logs (540 rows)
    n1 = 540
    d1_dist = rng.choice(DISTRICTS, size=n1)
    d1_doy = rng.integers(0, 365, size=n1)
    g_hrs = np.round(rng.uniform(1.2, 3.8, size=n1), 2)
    f_stat = rng.choice(["OK", "MINOR_REPAIR", "GATE_LATCH_SERVICED"], size=n1, p=[0.84, 0.11, 0.05])
    rep_add = np.where(f_stat == "MINOR_REPAIR", 95.0, np.where(f_stat == "GATE_LATCH_SERVICED", 55.0, 0.0))
    fee1 = np.round(58.0 + 74.0 * g_hrs + rep_add + rng.normal(0.0, 14.0, size=n1), 2)
    df_patrol = pd.DataFrame({
        "patrol_log_id": _non_step_ids(rng, "PT", n1, start=7000),
        "district": d1_dist,
        "substation_id": [f"SS_{DISTRICT_PREFIX[d]}_{int(rng.integers(1, 25)):02d}" for d in d1_dist],
        "patrol_date": [_fmt_date(dt.date(2026, 1, 1) + dt.timedelta(days=int(k)), d) for d, k in zip(d1_dist, d1_doy)],
        "fence_integrity": f_stat,
        "guard_hours": g_hrs,
        "contractor_fee_eur": np.maximum(fee1, 95.0),
    })
    df_patrol = df_patrol.iloc[rng.permutation(n1)].reset_index(drop=True)

    # Unlabelled Distractor 2: Winter substation access-road snow clearing invoices (420 rows)
    n2 = 420
    d2_dist = rng.choice(DISTRICTS, size=n2)
    winter_days = np.concatenate([np.arange(0, 105), np.arange(305, 365)])
    d2_doy = rng.choice(winter_days, size=n2)
    p_km = np.round(rng.uniform(1.5, 14.2, size=n2), 2)
    g_tn = np.round(np.clip(0.18 * p_km + rng.normal(0.35, 0.30, size=n2), 0.3, 4.2), 2)
    fee2 = np.round(135.0 + 68.0 * p_km + 92.0 * g_tn + rng.normal(0.0, 32.0, size=n2), 2)
    df_snow = pd.DataFrame({
        "invoice_ref": _non_step_ids(rng, "SN", n2, start=9000),
        "district": d2_dist,
        "substation_id": [f"SS_{DISTRICT_PREFIX[d]}_{int(rng.integers(1, 25)):02d}" for d in d2_dist],
        "service_date": [_fmt_date(dt.date(2026, 1, 1) + dt.timedelta(days=int(k)), d) for d, k in zip(d2_dist, d2_doy)],
        "plowed_km": p_km,
        "grit_tonnes": g_tn,
        "invoice_amount_eur": np.maximum(fee2, 180.0),
    })
    df_snow = df_snow.iloc[rng.permutation(n2)].reset_index(drop=True)

    return df_out, df_patrol, df_snow


def generate_world(seed=SEED):
    df_scada, df_rev, df_fib = _build_step1_tables(seed)
    df_reg, df_panel, df_bus = _build_step2_tables(seed)
    df_bh, df_bf, df_bp = _build_step3_tables(seed)
    df_jh, df_j26 = _build_step4_tables(seed)
    df_out, df_patrol, df_snow = _build_outlook_and_distractors(seed)

    shipped = {
        "outlook": df_out,
        "xfmr_scada": df_scada,
        "xfmr_review": df_rev,
        "xfmr_fiber": df_fib,
        "span_reg": df_reg,
        "span_panel": df_panel,
        "bus_angle": df_bus,
        "brk_hist": df_bh,
        "brk_fleet": df_bf,
        "brk_pulse": df_bp,
        "jnt_hist": df_jh,
        "jnt_2026": df_j26,
        "dist_patrol": df_patrol,
        "dist_snow": df_snow,
    }
    return {"shipped": shipped, "seed": seed}


if __name__ == "__main__":
    w = generate_world(SEED)
    for k, df in w["shipped"].items():
        print(f"{FILES[k]:44s} {len(df):8d} rows  {list(df.columns)}")
