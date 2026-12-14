#!/usr/bin/env python3
"""Process-native world layer for task22 Architecture 16 (Baltijos Tinklo Operavimas AB, Lithuania).

Builds deterministic entity registries, non-sequential irregular IDs, weekly calendar-aligned splits,
NDJSON provisional/settled inverter revisions, XML 110 kV protection-bay register, real Europe/Vilnius
winter peak-cycle timestamps with pre-cutover kW-to-MW load scaling, and authentic non-admin Baltic
energy distractors directly around core.simulate_world(seed=22161) with zero drift on every core array.
"""
import calendar
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

COUNTIES = [
    ("Vilnius", "VNO"),
    ("Kaunas", "KNS"),
    ("Klaipeda", "KLP"),
    ("Siauliai", "SIA"),
    ("Panevezys", "PNV"),
    ("Alytus", "ALY"),
    ("Utena", "UTN"),
    ("Marijampole", "MRJ"),
]

N_BUSES_110KV = 96

SEVERITY_CODES = {
    0: "NONE",
    1: "TRANSIENT_AUTO_RECLOSE",
    2: "SUSTAINED_ELEMENT_TRIP",
    3: "SEVERE_BUSBAR_LOCKOUT",
}

# Personas drawn via guard.py names --geo lithuania --seed 22141
PERSONAS = {
    "ot_lead": "Ignas Kairys",
    "adequacy_director": "Saulius Urbonas",
    "grid_engineer": "Armandas Gagys",
    "compliance_officer": "Milana Pocius",
    "market_analyst": "Jolanta Jankauskas",
    "thermal_dispatch": "Marija Kalvaitis",
    "planning_lead": "Kristupas Kazlauskas",
    "senior_analyst": "Dominykas Kavaliauskas",
}

VILNIUS_TZ = ZoneInfo("Europe/Vilnius")
UTC_TZ = ZoneInfo("UTC")


def _irregular_codes(rng, n, lo, hi):
    """Draw n distinct irregular integer suffixes with no constant step or sorted run."""
    pool = rng.choice(np.arange(lo, hi), size=n, replace=False)
    return [int(x) for x in pool]


def build_world(seed=core.SEED_DEFAULT):
    w = core.simulate_world(seed)
    rng = np.random.default_rng(seed + 909)

    # 1. Step 1 Feeders (2,400: 1,200 BALTIC_COASTAL + 1,200 INLAND_FOREST)
    # Assign counties realistically (coastal weighted toward Klaipeda/Siauliai/Marijampole; inland across interior)
    coastal_probs = np.array([0.05, 0.08, 0.34, 0.21, 0.08, 0.06, 0.04, 0.14])
    inland_probs = np.array([0.22, 0.19, 0.04, 0.09, 0.15, 0.11, 0.13, 0.07])
    f_nums = _irregular_codes(rng, 2 * core.S1_N_CLASS, 1013, 9897)
    leg_f_nums = _irregular_codes(rng, 2 * core.S1_N_CLASS, 11041, 89917)

    feeders = []
    f_idx = 0
    for cls_key, cls_label, cprobs in [
        ("coast", "BALTIC_COASTAL", coastal_probs),
        ("forest", "INLAND_FOREST", inland_probs),
    ]:
        cty_draw = rng.choice(len(COUNTIES), size=core.S1_N_CLASS, p=cprobs)
        for j in range(core.S1_N_CLASS):
            cname, ccode = COUNTIES[int(cty_draw[j])]
            shape = f_idx % 3
            num = f_nums[f_idx]
            if shape == 0:
                fid = f"LT-{ccode}-10K-{num}"
            elif shape == 1:
                fid = f"BTO.{ccode}.MV{num}"
            else:
                fid = f"FD-{ccode}{num:04d}"
            leg_id = f"DMS-F-{leg_f_nums[f_idx]}"
            line_km = round(float(rng.gamma(4.2, 6.1) + 4.3), 2)
            served = int(rng.integers(240, 2380))
            comm_yr = int(rng.integers(1974, 2019))
            feeders.append({
                "cls_key": cls_key,
                "cls_idx": j,
                "feeder_id": fid,
                "legacy_dms_code": leg_id,
                "feeder_class": cls_label,
                "county": cname,
                "line_km": line_km,
                "served_customers": served,
                "commissioned_year": comm_yr,
            })
            f_idx += 1

    # 2. Step 2 Substations (160: 10 INDUSTRIAL_RING + 10 REGIONAL_HUB per county matching core.py)
    s_nums = _irregular_codes(rng, core.S2_N_SUB, 107, 983)
    leg_s_nums = _irregular_codes(rng, core.S2_N_SUB, 2103, 7981)
    substations = []
    s2_county = w["s2"]["county"]
    s2_hub = w["s2"]["is_hub"]
    for i in range(core.S2_N_SUB):
        c_idx = int(s2_county[i])
        cname, ccode = COUNTIES[c_idx]
        s_cls = "REGIONAL_HUB" if int(s2_hub[i]) == 1 else "INDUSTRIAL_RING"
        shape = i % 3
        num = s_nums[i]
        if shape == 0:
            sid = f"LT-SUB-{ccode}-{num}"
        elif shape == 1:
            sid = f"BTO-PS-{ccode}{num}"
        else:
            sid = f"PS.{ccode}.{num:03d}"
        leg_id = f"DMS-S-{leg_s_nums[i]}"
        rated_mva = round(float(rng.choice([25.0, 32.0, 40.0, 50.0, 63.0]) + rng.uniform(-0.8, 0.8)), 1)
        der_mw = round(float(rng.uniform(4.2, 26.8) if s_cls == "INDUSTRIAL_RING" else rng.uniform(2.8, 19.4)), 2)
        substations.append({
            "sub_idx": i,
            "substation_id": sid,
            "legacy_dms_code": leg_id,
            "substation_class": s_cls,
            "county": cname,
            "rated_mva": rated_mva,
            "der_interconnected_mw": der_mw,
            "primary_kv": 110,
        })

    # 3. Parent 110 kV Transmission Buses (96 buses across 8 counties) + 8,000 Protection Bays (4,000 LINE_BAY + 4,000 XFMR_BAY)
    b_nums = _irregular_codes(rng, N_BUSES_110KV, 111, 977)
    leg_b_nums = _irregular_codes(rng, N_BUSES_110KV, 304, 896)
    bus_cty_probs = np.array([0.17, 0.16, 0.14, 0.12, 0.11, 0.10, 0.10, 0.10])
    bus_ctys = rng.choice(len(COUNTIES), size=N_BUSES_110KV, p=bus_cty_probs)
    buses = []
    for i in range(N_BUSES_110KV):
        cname, ccode = COUNTIES[int(bus_ctys[i])]
        shape = i % 3
        num = b_nums[i]
        if shape == 0:
            bid = f"BTO-110-{ccode}-{num}"
        elif shape == 1:
            bid = f"HV110.{ccode}.{num}"
        else:
            bid = f"LT110-{ccode}{num:03d}"
        leg_id = f"BUS_LT_OLD_{leg_b_nums[i]}"
        therm_mw = round(float(rng.uniform(95.0, 210.0)), 1)
        comm_yr = int(rng.integers(1968, 2020))
        buses.append({
            "bus_idx": i,
            "bus_id": bid,
            "legacy_dms_code": leg_id,
            "county": cname,
            "county_code": ccode,
            "voltage_kv": 110,
            "thermal_rating_mw": therm_mw,
            "commissioned_year": comm_yr,
        })

    n_bays_tot = 2 * core.S3_N_CLASS
    bay_nums = _irregular_codes(rng, n_bays_tot, 10011, 98993)
    leg_bay_nums = _irregular_codes(rng, n_bays_tot, 110013, 899971)
    relay_gens = ["ABB-REL670", "Siemens-7SL87", "SEL-421-Dual", "GE-D60-Legacy"]
    bays = []
    bay_pos = 0
    for cls_key, cls_label in [("line", "LINE_BAY"), ("xfmr", "XFMR_BAY")]:
        parent_draws = rng.integers(0, N_BUSES_110KV, size=core.S3_N_CLASS)
        for j in range(core.S3_N_CLASS):
            pbus = buses[int(parent_draws[j])]
            ccode = pbus["county_code"]
            shape = bay_pos % 3
            num = bay_nums[bay_pos]
            if shape == 0:
                bay_id = f"LT-110B-{ccode}-{num}"
            elif shape == 1:
                bay_id = f"BTO.BAY.{ccode}{num}"
            else:
                bay_id = f"PB110-{ccode}-{num:05d}"
            leg_id = f"BAY_OLD_{leg_bay_nums[bay_pos]}"
            rated_mva = round(float(rng.choice([125.0, 140.0, 160.0, 180.0, 200.0]) + rng.uniform(-2.4, 2.4)), 1)
            comm_yr = int(rng.integers(1975, 2021))
            bays.append({
                "cls_key": cls_key,
                "cls_idx": j,
                "bay_id": bay_id,
                "legacy_dms_code": leg_id,
                "bay_class": cls_label,
                "parent_bus_id": pbus["bus_id"],
                "county": pbus["county"],
                "rated_mva": rated_mva,
                "relay_generation": relay_gens[int(rng.integers(0, len(relay_gens)))],
                "commissioned_year": comm_yr,
            })
            bay_pos += 1

    # 4. Step 2 calendar-aligned 4 weekly settlement periods per month (48 x 4 = 192 periods -> 30,720 rows)
    # Every period date sits strictly inside its calendar month (days 1-7, 8-14, 15-21, 22-end)
    months_48 = [f"{yr:04d}-{mo:02d}" for yr in range(2022, 2026) for mo in range(1, 13)]
    Y2 = w["s2"]["Y"]
    Z2 = w["s2"]["Z"]
    sub_weekly_rows = []
    seq_ids = _irregular_codes(rng, core.S2_N_SUB * 48 * 4, 100001, 989999)
    sq_pos = 0
    for m_idx, ym in enumerate(months_48):
        yr, mo = int(ym[:4]), int(ym[5:7])
        last_day = calendar.monthrange(yr, mo)[1]
        week_spans = [
            (1, f"{yr:04d}-{mo:02d}-01", f"{yr:04d}-{mo:02d}-07"),
            (2, f"{yr:04d}-{mo:02d}-08", f"{yr:04d}-{mo:02d}-14"),
            (3, f"{yr:04d}-{mo:02d}-15", f"{yr:04d}-{mo:02d}-21"),
            (4, f"{yr:04d}-{mo:02d}-22", f"{yr:04d}-{mo:02d}-{last_day:02d}"),
        ]
        is_legacy = (yr < 2023) or (yr == 2023 and mo < 7)
        for i in range(core.S2_N_SUB):
            y_mo = float(Y2[i, m_idx])  # rounded to 3 decimals in core.py, min > 9.14 MWh
            z_mo = float(Z2[i, m_idx])  # rounded to 4 decimals in core.py
            # Draw 4 strictly positive weekly shares summing exactly to 1.0, min share >= 0.16
            raw_w = rng.dirichlet([9.0, 9.0, 9.0, 9.0])
            raw_w = np.clip(raw_w, 0.16, 0.36)
            raw_w = raw_w / raw_w.sum()
            # Split integer kWh (milli-MWh) so 4 weekly values sum EXACTLY to int(round(y_mo * 1000))
            total_kwh = int(round(y_mo * 1000.0))
            parts_kwh = [int(round(total_kwh * raw_w[k])) for k in range(3)]
            parts_kwh.append(total_kwh - sum(parts_kwh))
            assert min(parts_kwh) >= 500, f"Weekly kWh too small: {min(parts_kwh)}"
            assert sum(parts_kwh) == total_kwh

            # Split Z2 into 4 weekly values whose exact arithmetic mean equals z_mo (to 4 decimals)
            total_z4 = int(round(z_mo * 40000.0))  # 4 * 10000 * z_mo
            z_jit = rng.normal(0.0, 0.22, size=3)
            z_parts4 = [int(round((z_mo + z_jit[k]) * 10000.0)) for k in range(3)]
            z_parts4.append(total_z4 - sum(z_parts4))
            assert sum(z_parts4) == total_z4

            sub = substations[i]
            asset_code = sub["legacy_dms_code"] if is_legacy else sub["substation_id"]
            src_sys = "DMS-Legacy" if is_legacy else "GridPulse v4"
            sev_unit = "kWh" if is_legacy else "MWh"
            # Realistic archive pull date strictly before as_of 2026-06-15
            pull_d = f"2026-02-{int(rng.integers(10, 24)):02d}"
            for k, (wk_no, d0, d1) in enumerate(week_spans):
                val = parts_kwh[k] if is_legacy else round(parts_kwh[k] / 1000.0, 3)
                sub_weekly_rows.append({
                    "telemetry_seq": f"TLM-{seq_ids[sq_pos]}",
                    "asset_code": asset_code,
                    "year_month": ym,
                    "week_period": f"W{wk_no}",
                    "period_start_date": d0,
                    "period_end_date": d1,
                    "outage_severity_val": val,
                    "severity_unit": sev_unit,
                    "weather_load_idx": round(z_parts4[k] / 10000.0, 4),
                    "source_system": src_sys,
                    "pull_date": pull_d,
                })
                sq_pos += 1
    rng.shuffle(sub_weekly_rows)

    # 5. Step 2 append-only NDJSON inverter export revisions (~9,830 lines)
    X2 = w["s2"]["X"]
    ndjson_records = []
    msg_ctr = _irregular_codes(rng, core.S2_N_SUB * 48 * 2, 100007, 998991)
    mpos = 0
    for m_idx, ym in enumerate(months_48):
        yr, mo = int(ym[:4]), int(ym[5:7])
        # Posting date: early next month (for 2025-12 -> 2026-01, strictly < 2026-06-15)
        nxt_yr = yr + (1 if mo == 12 else 0)
        nxt_mo = 1 if mo == 12 else (mo + 1)
        for i in range(core.S2_N_SUB):
            sub = substations[i]
            x_true = float(X2[i, m_idx])
            n_inv = int(rng.integers(14, 94) + (18 if sub["substation_class"] == "INDUSTRIAL_RING" else 0))
            has_rev2 = rng.random() < 0.285
            d1_day = int(rng.integers(2, 7))
            h1 = int(rng.integers(6, 20))
            mn1 = int(rng.integers(0, 59))
            ts1 = f"{nxt_yr:04d}-{nxt_mo:02d}-{d1_day:02d}T{h1:02d}:{mn1:02d}:00Z"
            if has_rev2:
                # Provisional rev_seq=1 carries calibration/telemetry drift before settlement
                drift = float(rng.choice([-1.0, 1.0]) * rng.uniform(0.35, 0.95))
                x_prov = round(x_true + drift, 4)
                ndjson_records.append({
                    "msg_id": f"INV-{msg_ctr[mpos]}",
                    "substation_id": sub["substation_id"],
                    "year_month": ym,
                    "rev_seq": 1,
                    "settlement_status": "PROVISIONAL",
                    "der_export_index": x_prov,
                    "active_inverters": n_inv,
                    "posted_utc": ts1,
                })
                mpos += 1
                d2_day = d1_day + int(rng.integers(4, 15))
                h2 = int(rng.integers(7, 21))
                mn2 = int(rng.integers(0, 59))
                ts2 = f"{nxt_yr:04d}-{nxt_mo:02d}-{d2_day:02d}T{h2:02d}:{mn2:02d}:00Z"
                ndjson_records.append({
                    "msg_id": f"INV-{msg_ctr[mpos]}",
                    "substation_id": sub["substation_id"],
                    "year_month": ym,
                    "rev_seq": 2,
                    "settlement_status": "SETTLED",
                    "der_export_index": round(x_true, 4),
                    "active_inverters": n_inv,
                    "posted_utc": ts2,
                })
                mpos += 1
            else:
                ndjson_records.append({
                    "msg_id": f"INV-{msg_ctr[mpos]}",
                    "substation_id": sub["substation_id"],
                    "year_month": ym,
                    "rev_seq": 1,
                    "settlement_status": "SETTLED",
                    "der_export_index": round(x_true, 4),
                    "active_inverters": n_inv,
                    "posted_utc": ts1,
                })
                mpos += 1
    # Sort chronologically by posted_utc with irregular tie-break (authentic append-only log)
    ndjson_records.sort(key=lambda r: (r["posted_utc"], r["msg_id"]))

    # 6. Step 3 24,000 bay-winter ordinal contingency records (8,000 bays x 3 winter cycles: 2023, 2024, 2025)
    # Winter 2023 (Jan-Feb 2023) sits before July 1, 2023 DMS-Legacy cutover -> BAY_OLD_*, kW (*1000), Europe/Vilnius (+02:00)
    # Winters 2024 & 2025 sit after cutover -> canonical bay_id, MW, UTC (Z)
    ev_nums = _irregular_codes(rng, len(bays) * core.S3_T_WINTERS, 100003, 989987)
    ev_pos = 0
    winter_years = [2023, 2024, 2025]
    bay_winter_rows = []
    for bay in bays:
        cls_k = bay["cls_key"]
        j = bay["cls_idx"]
        S_arr = w["s3"][cls_k]["S"][j]
        X_arr = w["s3"][cls_k]["X"][j]
        Z_arr = w["s3"][cls_k]["Z"][j]
        for t_idx, wyr in enumerate(winter_years):
            is_legacy = (wyr == 2023)
            # Peak winter stress day in mid-Jan to mid-Feb
            day_off = int(rng.integers(0, 38))
            d_peak = dt.date(wyr, 1, 10) + dt.timedelta(days=day_off)
            hr_local = int(rng.integers(16, 20))
            mn_local = int(rng.choice([0, 15, 30, 45]))
            dt_local = dt.datetime(d_peak.year, d_peak.month, d_peak.day, hr_local, mn_local, 0, tzinfo=VILNIUS_TZ)
            dt_utc = dt_local.astimezone(UTC_TZ)
            ts_str = dt_local.isoformat(sep=" ") if is_legacy else dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
            x_mw = float(X_arr[t_idx])
            load_val = int(round(x_mw * 1000.0)) if is_legacy else round(x_mw, 3)
            sev_tier = int(S_arr[t_idx])
            exp_d = f"2026-02-{int(rng.integers(11, 26)):02d}"
            bay_winter_rows.append({
                "event_record_id": f"BCT-{ev_nums[ev_pos]}",
                "winter_year": wyr,
                "peak_cycle_ts": ts_str,
                "asset_code": bay["legacy_dms_code"] if is_legacy else bay["bay_id"],
                "bay_peak_load_val": load_val,
                "load_unit": "kW" if is_legacy else "MW",
                "winter_ice_load_idx": round(float(Z_arr[t_idx]), 4),
                "contingency_severity_tier": sev_tier,
                "severity_code": SEVERITY_CODES[sev_tier],
                "source_system": "DMS-Legacy" if is_legacy else "GridPulse v4",
                "export_date": exp_d,
            })
            ev_pos += 1
    rng.shuffle(bay_winter_rows)

    # 7. Step 3 XML protection register ordering (non-alphabetical organic order)
    bays_xml = list(bays)
    rng.shuffle(bays_xml)

    # 8. Step 1 annual feeder rows (12,000) and TSV weather rows (12,000)
    f_annual_rows = []
    f_weather_rows = []
    rec_nums = _irregular_codes(rng, 2 * core.S1_N_CLASS * core.S1_T_YEARS, 100013, 989977)
    obs_nums = _irregular_codes(rng, 2 * core.S1_N_CLASS * core.S1_T_YEARS, 200019, 979963)
    rpos = 0
    stations = ["LHMT-Klaipeda", "LHMT-Kaunas", "LHMT-Vilnius", "LHMT-Siauliai", "LHMT-Panevezys", "LHMT-Utena", "LHMT-Lazdijai"]
    cty_frz_yr = {}
    for cname, _ in COUNTIES:
        for yr in range(2021, 2026):
            cty_frz_yr[(cname, yr)] = float(14.0 + (26.0 if yr == 2025 else 0.0) + rng.normal(0.0, 2.8))
    for f in feeders:
        Y_arr = w["s1"][f["cls_key"]]["Y"][f["cls_idx"]]
        W_arr = w["s1"][f["cls_key"]]["W"][f["cls_idx"]]
        for t_idx, yr in enumerate(range(2021, 2026)):
            is_legacy = yr <= 2022
            y_val = float(Y_arr[t_idx])
            w_val = float(W_arr[t_idx])
            out_val = int(round(y_val * 1000.0)) if is_legacy else round(y_val, 3)
            int_cnt = max(2, int(round(y_val * 0.42 + rng.normal(0.0, 2.2))))
            exp_d = f"2026-02-{int(rng.integers(12, 22)):02d}"
            f_annual_rows.append({
                "record_id": f"FEO-{rec_nums[rpos]}",
                "asset_code": f["legacy_dms_code"] if is_legacy else f["feeder_id"],
                "calendar_year": yr,
                "outage_energy_val": out_val,
                "energy_unit": "kWh" if is_legacy else "MWh",
                "interruption_count": int_cnt,
                "source_system": "DMS-Legacy" if is_legacy else "GridPulse v4",
                "export_stamp": exp_d,
            })
            peak_gust = round(float(max(11.4, 21.8 + 3.4 * w_val + rng.normal(0.0, 1.9))), 1)
            frz_hrs = round(float(max(0.0, cty_frz_yr[(f["county"], yr)] + rng.normal(0.0, 3.2))), 1)
            f_weather_rows.append({
                "obs_key": f"WX-{obs_nums[rpos]}",
                "feeder_id": f["feeder_id"],
                "county": f["county"],
                "calendar_year": yr,
                "winter_wind_icing_idx": round(w_val, 4),
                "peak_gust_ms": peak_gust,
                "freezing_rain_hours": frz_hrs,
                "station_network": stations[int(rng.integers(0, len(stations)))],
            })
            rpos += 1
    rng.shuffle(f_annual_rows)
    rng.shuffle(f_weather_rows)

    # 9. Distractor #1: NordBalt 700 MW subsea HVDC cross-border flows & Nord Pool LT spot prices (2022-2025 daily)
    d0 = dt.date(2022, 1, 1)
    d_end = dt.date(2025, 12, 31)
    n_days = (d_end - d0).days + 1
    nordbalt_days = []
    for k in range(n_days):
        day = d0 + dt.timedelta(days=k)
        seas = np.cos(2.0 * np.pi * (day.timetuple().tm_yday - 20) / 365.25)
        yr_base = {2022: 229.0, 2023: 94.0, 2024: 87.0, 2025: 82.0}[day.year]
        spot = round(float(max(8.5, yr_base + 24.0 * seas + rng.normal(0.0, 28.0))), 2)
        imp_mw = round(float(np.clip(515.0 + 75.0 * seas + rng.normal(0.0, 95.0), -280.0, 700.0)), 1)
        avail_pct = round(float(np.clip(97.2 + rng.normal(0.0, 2.5), 42.0, 100.0)), 2)
        nordbalt_days.append({
            "trade_date": day.isoformat(),
            "bidding_zone": "LT-SE4",
            "nordbalt_net_import_mw": imp_mw,
            "nord_pool_lt_spot_eur_mwh": spot,
            "cable_availability_pct": avail_pct,
        })

    # 10. Distractor #2: Vilnius & Kaunas municipal CHP district heating monthly thermal dispatch (2022-2025)
    chp_plants = [
        ("Vilnius CHP-2", "Vilnius", 360.0),
        ("Vilnius CHP-3 Biomass", "Vilnius", 229.0),
        ("Kaunas Petrasiunai CHP", "Kaunas", 195.0),
        ("Kaunas Biomass Boilerhouse", "Kaunas", 118.0),
    ]
    chp_rows = []
    for ym in months_48:
        yr, mo = int(ym[:4]), int(ym[5:7])
        heat_mult = {1: 1.52, 2: 1.44, 3: 1.18, 4: 0.78, 5: 0.34, 6: 0.21,
                     7: 0.19, 8: 0.20, 9: 0.38, 10: 0.86, 11: 1.24, 12: 1.48}[mo]
        for pname, cty_name, cap_mwth in chp_plants:
            th_gj = round(float(cap_mwth * 3.6 * 320.0 * heat_mult * rng.uniform(0.84, 1.14)), 1)
            sup_c = round(float(68.0 + 31.0 * (heat_mult / 1.52) + rng.normal(0.0, 2.2)), 1)
            ret_c = round(float(sup_c - rng.uniform(18.0, 32.0)), 1)
            bio_share = round(float(np.clip(0.74 + rng.normal(0.0, 0.08), 0.38, 0.96)), 3)
            chp_rows.append({
                "year_month": ym,
                "plant_name": pname,
                "municipality": cty_name,
                "thermal_output_gj": th_gj,
                "flow_water_celsius": sup_c,
                "return_water_celsius": ret_c,
                "biomass_fuel_share": bio_share,
            })

    # 11. 2028 Transmission Bay Expansion Plan & Severity Tier Energy Schedule (directly from core.S3_CFG)
    plan_tx_rows = [
        {
            "bay_class": "LINE_BAY",
            "expansion_bay_count_2028": int(core.S3_CFG["line"]["n_bays_2028"]),
            "scheduled_load_addition_mw_per_bay": float(core.S3_CFG["line"]["dL_mw"]),
            "baseline_p_ge_tier1": float(core.S3_CFG["line"]["cum_p0"][0]),
            "baseline_p_ge_tier2": float(core.S3_CFG["line"]["cum_p0"][1]),
            "baseline_p_ge_tier3": float(core.S3_CFG["line"]["cum_p0"][2]),
        },
        {
            "bay_class": "XFMR_BAY",
            "expansion_bay_count_2028": int(core.S3_CFG["xfmr"]["n_bays_2028"]),
            "scheduled_load_addition_mw_per_bay": float(core.S3_CFG["xfmr"]["dL_mw"]),
            "baseline_p_ge_tier1": float(core.S3_CFG["xfmr"]["cum_p0"][0]),
            "baseline_p_ge_tier2": float(core.S3_CFG["xfmr"]["cum_p0"][1]),
            "baseline_p_ge_tier3": float(core.S3_CFG["xfmr"]["cum_p0"][2]),
        },
    ]
    plan_tier_rows = [
        {
            "severity_tier": 0,
            "severity_code": "NONE",
            "expected_outage_energy_mwh_per_event": float(core.S3_TIER_MWH[0]),
            "operational_definition": "No protection relay trip or customer outage interruption",
        },
        {
            "severity_tier": 1,
            "severity_code": "TRANSIENT_AUTO_RECLOSE",
            "expected_outage_energy_mwh_per_event": float(core.S3_TIER_MWH[1]),
            "operational_definition": "Transient 110 kV fault cleared by high-speed automatic reclose",
        },
        {
            "severity_tier": 2,
            "severity_code": "SUSTAINED_ELEMENT_TRIP",
            "expected_outage_energy_mwh_per_event": float(core.S3_TIER_MWH[2]),
            "operational_definition": "Sustained single-element trip requiring manual switching restoration",
        },
        {
            "severity_tier": 3,
            "severity_code": "SEVERE_BUSBAR_LOCKOUT",
            "expected_outage_energy_mwh_per_event": float(core.S3_TIER_MWH[3]),
            "operational_definition": "Severe busbar lockout or multi-breaker protection isolation",
        },
    ]

    return {
        "core_world": w,
        "feeders": feeders,
        "substations": substations,
        "buses": buses,
        "bays": bays,
        "bays_xml": bays_xml,
        "f_annual_rows": f_annual_rows,
        "f_weather_rows": f_weather_rows,
        "sub_weekly_rows": sub_weekly_rows,
        "ndjson_records": ndjson_records,
        "bay_winter_rows": bay_winter_rows,
        "plan_tx_rows": plan_tx_rows,
        "plan_tier_rows": plan_tier_rows,
        "nordbalt_days": nordbalt_days,
        "chp_rows": chp_rows,
    }


if __name__ == "__main__":
    bw = build_world()
    print(
        f"world OK: feeders={len(bw['feeders'])}, f_ann={len(bw['f_annual_rows'])}, "
        f"sub_wk={len(bw['sub_weekly_rows'])}, ndjson={len(bw['ndjson_records'])}, "
        f"bays={len(bw['bays'])}, bay_winters={len(bw['bay_winter_rows'])}"
    )
