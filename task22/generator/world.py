#!/usr/bin/env python3
"""Forward world simulator for task22 Architecture 13 (Jysk-Fynsk Elnet A/S).

Imports the frozen mathematical DGP directly from core.py (seed 22131) and attaches
authentic Danish 60/10 kV regional DSO identifiers, calendar dates, real Europe/Copenhagen
DST hourly weather diurnal curves, append-only NDJSON bus-tie journal revisions, XML
municipal permit attributes, physically constrained Mobile GenSet trailer run tickets,
and non-CSV bulk-energy distractors. Never modifies any frozen constant or random stream
from core.py.
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG_NAME = "Jysk-Fynsk Elnet A/S"
AS_OF_DATE = "2026-09-14"
ARCHIVE_START = dt.date(2021, 1, 1)
ARCHIVE_END = dt.date(2025, 12, 31)
CUTOVER_DATE = dt.date(2024, 4, 1)
CPH_TZ = ZoneInfo("Europe/Copenhagen")

# Personas strictly from guard.py names --geo denmark --seed 22131
PERSONAS = {
    "compliance": ("Marius Winther", "Chief Regulatory Compliance Officer"),
    "engineering": ("Benjamin Klausen", "Grid Asset Engineering Lead"),
    "ot_systems": ("Osvald Pedersen", "OT Systems and Telemetry Architect"),
    "operations": ("Elna Iversen", "Distribution Operations Manager"),
    "maintenance": ("Ellen Lassen", "Corridor Maintenance Superintendent"),
    "dispatch": ("Britt Olesen", "Emergency Dispatch Coordinator"),
    "capital": ("Benthe Nissen", "Capital Planning Director"),
}

# 12 authentic Jutland & Funen 60/10 kV dual-bank primary substations
# Indices 0..7: high-coincidence urban/industrial; indices 8..11: lower-coincidence rural (targeted P4)
SUBSTATIONS = [
    {"idx": 0, "id": "ESB-V60", "name": "Esbjerg-Vest", "region": "West-Jutland", "zone_class": "Urban-Industrial",
     "targeted": False, "rating_mw": 24.40, "feeders": ("ESB-10A", "ESB-10B"), "age_2023": 27.4},
    {"idx": 1, "id": "HER-N60", "name": "Herning-Nord", "region": "Central-Jutland", "zone_class": "Urban-Industrial",
     "targeted": False, "rating_mw": 21.80, "feeders": ("HER-10A", "HER-10B"), "age_2023": 23.1},
    {"idx": 2, "id": "VEJ-F60", "name": "Vejle-Fjord", "region": "East-Jutland", "zone_class": "Urban-Industrial",
     "targeted": False, "rating_mw": 23.60, "feeders": ("VEJ-10A", "VEJ-10B"), "age_2023": 29.8},
    {"idx": 3, "id": "AAR-S60", "name": "Aarhus-Syd", "region": "East-Jutland", "zone_class": "Urban-Industrial",
     "targeted": False, "rating_mw": 25.20, "feeders": ("AAR-10A", "AAR-10B"), "age_2023": 31.2},
    {"idx": 4, "id": "RAN-O60", "name": "Randers-Ost", "region": "East-Jutland", "zone_class": "Urban-Industrial",
     "targeted": False, "rating_mw": 20.90, "feeders": ("RAN-10A", "RAN-10B"), "age_2023": 21.5},
    {"idx": 5, "id": "HOR-H60", "name": "Horsens-Havne", "region": "East-Jutland", "zone_class": "Urban-Industrial",
     "targeted": False, "rating_mw": 22.70, "feeders": ("HOR-10A", "HOR-10B"), "age_2023": 26.3},
    {"idx": 6, "id": "KOL-I60", "name": "Kolding-Ind", "region": "South-Jutland", "zone_class": "Urban-Industrial",
     "targeted": False, "rating_mw": 24.10, "feeders": ("KOL-10A", "KOL-10B"), "age_2023": 24.7},
    {"idx": 7, "id": "ODE-M60", "name": "Odense-Midt", "region": "Funen", "zone_class": "Urban-Industrial",
     "targeted": False, "rating_mw": 24.90, "feeders": ("ODE-10A", "ODE-10B"), "age_2023": 32.6},
    {"idx": 8, "id": "TON-M60", "name": "Tonder-Mark", "region": "South-Jutland", "zone_class": "Rural-Agricultural",
     "targeted": True, "rating_mw": 19.30, "feeders": ("TON-10A", "TON-10B"), "age_2023": 18.9},
    {"idx": 9, "id": "RNG-E60", "name": "Ringkobing-Eng", "region": "West-Jutland", "zone_class": "Rural-Agricultural",
     "targeted": True, "rating_mw": 18.90, "feeders": ("RNG-10A", "RNG-10B"), "age_2023": 20.4},
    {"idx": 10, "id": "VIB-H60", "name": "Viborg-Hede", "region": "Central-Jutland", "zone_class": "Rural-Agricultural",
     "targeted": True, "rating_mw": 20.10, "feeders": ("VIB-10A", "VIB-10B"), "age_2023": 19.6},
    {"idx": 11, "id": "SVE-L60", "name": "Svendborg-Land", "region": "Funen", "zone_class": "Rural-Agricultural",
     "targeted": True, "rating_mw": 19.70, "feeders": ("SVE-10A", "SVE-10B"), "age_2023": 22.1},
]

# 16 Danish municipalities across Jutland and Funen (varied codes, non-alphabetical)
MUNICIPALITIES = [
    {"idx": 0, "code": "DK-561", "name": "Esbjerg Kommune", "region": "West-Jutland"},
    {"idx": 1, "code": "DK-573", "name": "Varde Kommune", "region": "West-Jutland"},
    {"idx": 2, "code": "DK-760", "name": "Ringkobing-Skjern Kommune", "region": "West-Jutland"},
    {"idx": 3, "code": "DK-657", "name": "Herning Kommune", "region": "Central-Jutland"},
    {"idx": 4, "code": "DK-661", "name": "Holstebro Kommune", "region": "West-Jutland"},
    {"idx": 5, "code": "DK-791", "name": "Viborg Kommune", "region": "Central-Jutland"},
    {"idx": 6, "code": "DK-730", "name": "Randers Kommune", "region": "East-Jutland"},
    {"idx": 7, "code": "DK-751", "name": "Aarhus Kommune", "region": "East-Jutland"},
    {"idx": 8, "code": "DK-615", "name": "Horsens Kommune", "region": "East-Jutland"},
    {"idx": 9, "code": "DK-630", "name": "Vejle Kommune", "region": "East-Jutland"},
    {"idx": 10, "code": "DK-621", "name": "Kolding Kommune", "region": "South-Jutland"},
    {"idx": 11, "code": "DK-510", "name": "Haderslev Kommune", "region": "South-Jutland"},
    {"idx": 12, "code": "DK-550", "name": "Tonder Kommune", "region": "South-Jutland"},
    {"idx": 13, "code": "DK-461", "name": "Odense Kommune", "region": "Funen"},
    {"idx": 14, "code": "DK-479", "name": "Svendborg Kommune", "region": "Funen"},
    {"idx": 15, "code": "DK-410", "name": "Middelfart Kommune", "region": "Funen"},
]

QUARTERS = [f"{y}Q{q}" for y in range(2021, 2026) for q in range(1, 5)]


def build_world(seed=core.DEFAULT_SEED):
    """Run core.py's exact simulation on seed 22131 and enrich with Danish DSO artifacts."""
    rng = np.random.default_rng(seed)
    d1 = core.simulate_step1(rng)
    d2 = core.simulate_step2(rng)
    d3 = core.simulate_step3(rng)

    # Separate auxiliary RNG so core.py's random streams are never perturbed
    aux = np.random.default_rng(seed * 100 + 7)

    # 1,826 historical dates: 2021-01-01 .. 2025-12-31
    dates = [ARCHIVE_START + dt.timedelta(days=i) for i in range(core.N_DAYS)]
    assert dates[-1] == ARCHIVE_END, f"Expected {ARCHIVE_END}, got {dates[-1]}"

    # Sync authentic substation ages from core d1
    sub_meta = []
    for s in SUBSTATIONS:
        row = dict(s)
        sl_start = s["idx"] * 2 * core.N_DAYS
        row["age_years"] = round(float(d1["age"][sl_start]), 2)
        sub_meta.append(row)

    # Build 240 corridor feeders (96 COASTAL_OVERHEAD, 96 INLAND_OVERHEAD, 48 UNDERGROUND_CABLE)
    mun_short = ["ESB", "VRD", "RKS", "HER", "HST", "VIB", "RAN", "AAR",
                 "HOR", "VEJ", "KOL", "HAD", "TON", "ODE", "SVE", "MID"]
    corridor_feeders = []
    per_mun_counter = {m: 103 + int(aux.integers(1, 17)) for m in range(core.N_MUN)}
    for i in range(core.N_COAST + core.N_INLAND + core.N_UG):
        m_idx = int(d2["mun_of_fdr"][i])
        if d2["is_coast"][i]:
            corridor = "COASTAL_OVERHEAD"
            tag = "OHC"
            km = round(float(aux.uniform(14.5, 38.2)), 2)
            cust = int(aux.integers(280, 960))
        elif d2["is_inland"][i]:
            corridor = "INLAND_OVERHEAD"
            tag = "OHI"
            km = round(float(aux.uniform(12.8, 34.6)), 2)
            cust = int(aux.integers(320, 1140))
        else:
            corridor = "UNDERGROUND_CABLE"
            tag = "KBL"
            km = round(float(aux.uniform(6.4, 21.8)), 2)
            cust = int(aux.integers(640, 2150))
        step = int(aux.integers(2, 9))
        per_mun_counter[m_idx] += step
        fcode = f"{mun_short[m_idx]}-{tag}-{per_mun_counter[m_idx]:03d}"
        corridor_feeders.append({
            "idx": i,
            "feeder_code": fcode,
            "municipality_code": MUNICIPALITIES[m_idx]["code"],
            "municipality_name": MUNICIPALITIES[m_idx]["name"],
            "corridor_class": corridor,
            "line_km": km,
            "connected_customers": cust,
            "commissioning_year": int(aux.integers(1979, 2016)),
        })

    # Reconstruct municipal permit Z_mun[16, 20] from d2["Z_fdr"]
    Z_mun = np.zeros((core.N_MUN, core.N_QTR))
    for m in range(core.N_MUN):
        Z_mun[m, :] = d2["Z_fdr"][m, :]

    # Build 320 XML permit records (16 municipalities x 20 quarters) with realistic 0.1-day precision
    permit_records = []
    for m in range(core.N_MUN):
        m_info = MUNICIPALITIES[m]
        for q_idx, q_str in enumerate(QUARTERS):
            z_val = float(Z_mun[m, q_idx])
            access_days = round(44.0 + 9.6 * z_val, 1)
            moratorium_days = round(max(0.0, 15.5 - 4.8 * z_val + float(aux.normal(0.0, 1.4))), 1)
            shelter_days = round(max(2.0, 18.0 + 3.9 * z_val + float(aux.normal(0.0, 1.2))), 1)
            permit_records.append({
                "permit_batch_id": f"KMT-{m_info['code'][3:]}-{q_str}",
                "municipality_code": m_info["code"],
                "municipality_name": m_info["name"],
                "quarter": q_str,
                "approved_corridor_access_days": access_days,
                "road_resurfacing_moratorium_days": moratorium_days,
                "shelterbelt_window_days": shelter_days,
                "permit_clearance_index": round(z_val, 4),
            })

    # Build genuine Europe/Copenhagen hourly weather (43,824 unique monotonic UTC hours)
    # Real DST transitions (last Sunday of March 23h, last Sunday of October 25h), smooth
    # midnight continuity, and asymmetric noisy sleet rainbands summing EXACTLY to S_sleet.
    utc_start = dt.datetime(2021, 1, 1, 0, 0, tzinfo=CPH_TZ).astimezone(dt.timezone.utc)
    utc_end = dt.datetime(2025, 12, 31, 23, 0, tzinfo=CPH_TZ).astimezone(dt.timezone.utc)
    hours_by_date = {d: [] for d in dates}
    cur_utc = utc_start
    while cur_utc <= utc_end:
        loc_dt = cur_utc.astimezone(CPH_TZ)
        hours_by_date[loc_dt.date()].append((loc_dt, cur_utc))
        cur_utc += dt.timedelta(hours=1)
    assert sum(len(v) for v in hours_by_date.values()) == core.N_DAYS * 24

    # Precompute daily mean temperature across the 12 substations as regional anchor
    temp_by_day = np.zeros(core.N_DAYS)
    for s in range(core.N_SUB):
        sl = slice(s * 2 * core.N_DAYS, s * 2 * core.N_DAYS + core.N_DAYS)
        temp_by_day += d1["temp"][sl]
    temp_by_day /= core.N_SUB

    # Precompute smooth daily gust & pressure baselines so midnight transitions stay realistic
    target_press = 1014.5 - 0.65 * d3["S_gale"] - 0.35 * d3["S_sleet"]
    hourly_weather = []
    prev_end_gust = 8.4
    prev_end_press = float(target_press[0])
    for d_idx, d_obj in enumerate(dates):
        day_slots = hours_by_date[d_obj]
        nh = len(day_slots)
        hrs = np.arange(nh, dtype=float)
        sg = float(d3["S_gale"][d_idx])
        ss = float(d3["S_sleet"][d_idx])
        t_mean = float(temp_by_day[d_idx])
        next_sg = float(d3["S_gale"][d_idx + 1]) if d_idx + 1 < core.N_DAYS else 0.0
        next_p = float(target_press[d_idx + 1]) if d_idx + 1 < core.N_DAYS else float(target_press[d_idx])

        # Asymmetric storm-front gust curve with smooth midnight entry/exit blending
        peak_hr = int(aux.integers(4, nh - 4))
        w_left = float(aux.uniform(2.2, 4.8))
        w_right = float(aux.uniform(2.8, 6.0))
        asym_bell = np.where(
            hrs <= peak_hr,
            np.exp(-0.5 * ((hrs - peak_hr) / w_left) ** 2),
            np.exp(-0.5 * ((hrs - peak_hr) / w_right) ** 2),
        )
        end_anchor = float(aux.uniform(9.5, 13.0)) if next_sg > 0.0 else float(aux.uniform(6.5, 10.2))
        if sg > 0.0:
            peak_gust = 14.0 + sg
            base_curve = prev_end_gust + (end_anchor - prev_end_gust) * (hrs / max(nh - 1, 1))
            gusts = base_curve + np.maximum(0.0, peak_gust - base_curve) * asym_bell + aux.normal(0.0, 0.55, size=nh)
            gusts[0] = prev_end_gust + float(aux.normal(0.0, 0.7))
            gusts[-1] = end_anchor + float(aux.normal(0.0, 0.7))
            gusts = np.clip(gusts, 3.8, peak_gust - 0.12)
            gusts[peak_hr] = peak_gust
        else:
            max_calm = min(13.45, max(prev_end_gust + 0.4, float(aux.uniform(7.5, 13.3))))
            base_curve = prev_end_gust + (end_anchor - prev_end_gust) * (hrs / max(nh - 1, 1))
            gusts = base_curve + np.maximum(0.0, max_calm - base_curve) * 0.65 * asym_bell + aux.normal(0.0, 0.42, size=nh)
            gusts[0] = min(13.70, prev_end_gust + float(aux.normal(0.0, 0.55)))
            gusts = np.clip(gusts, 2.6, 13.85)
        prev_end_gust = float(gusts[-1])

        # Asymmetric noisy precipitation rainband summing EXACTLY to S_sleet[d_idx]
        if ss > 0.0:
            s_peak = int(aux.integers(2, nh - 3))
            dur_l = float(aux.uniform(1.3, 3.6))
            dur_r = float(aux.uniform(2.0, 5.5))
            env = np.where(
                hrs <= s_peak,
                np.exp(-(np.maximum(0.0, s_peak - hrs) / dur_l) ** 1.4),
                np.exp(-(np.maximum(0.0, hrs - s_peak) / dur_r) ** 1.15),
            )
            turb = aux.gamma(shape=3.2, scale=1.0 / 3.2, size=nh)
            raw_w = env * turb
            raw_w = np.where(raw_w < 0.06, 0.0, raw_w)
            if float(np.sum(raw_w)) <= 1e-9:
                raw_w[s_peak] = 1.0
            raw_w = raw_w / float(np.sum(raw_w))
            sleets = np.round(ss * raw_w, 4)
            best_h = int(np.argmax(sleets))
            sleets[best_h] = round(float(sleets[best_h]) + (ss - float(np.sum(sleets))), 4)
            if sleets[best_h] < 0.0:
                sleets = np.zeros(nh)
                sleets[s_peak] = round(ss, 4)
        else:
            sleets = np.zeros(nh)

        diurnal_t = -2.4 * np.cos(2.0 * np.pi * (hrs - 4.0) / float(nh))
        temps = t_mean + diurnal_t + aux.normal(0.0, 0.38, size=nh)

        # Smooth barometric trough passing through day's minimum near peak_hr and blending to next day
        mid_p = float(target_press[d_idx])
        end_p = 0.5 * (mid_p + next_p)
        press_base = prev_end_press + (end_p - prev_end_press) * (hrs / max(nh - 1, 1))
        trough = (mid_p - 0.5 * (prev_end_press + end_p)) * asym_bell
        press = press_base + trough + aux.normal(0.0, 0.85, size=nh)
        prev_end_press = float(press[-1])

        for h_i, (loc_dt, utc_dt) in enumerate(day_slots):
            hourly_weather.append((
                loc_dt.isoformat(),
                utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                round(float(gusts[h_i]), 4),
                round(float(sleets[h_i]), 4),
                round(float(temps[h_i]), 2),
                round(float(press[h_i]), 1),
            ))

    # Build append-only NDJSON bus-tie switching journal with journal_rev superseding entries
    bus_tie_mat = np.zeros((core.N_SUB, core.N_DAYS), dtype=int)
    for s in range(core.N_SUB):
        sl = slice(s * 2 * core.N_DAYS, s * 2 * core.N_DAYS + core.N_DAYS)
        bus_tie_mat[s, :] = d1["bus_tie"][sl]

    operators = ["OP-MK04", "OP-TH11", "OP-SL07", "OP-JN19", "OP-KR02", "OP-BD15"]
    journal_entries = []
    ev_seq = 41002
    for d_idx, d_obj in enumerate(dates):
        doy = d_idx % 365
        is_shoulder = (95 <= doy <= 165) or (250 <= doy <= 305)
        for s in range(core.N_SUB):
            sub_id = sub_meta[s]["id"]
            is_closed = int(bus_tie_mat[s, d_idx]) == 1
            if is_closed:
                ev_seq += int(aux.integers(1, 6))
                ev_id = f"BTJ-{d_obj.year}-{ev_seq:06d}"
                op = operators[int(aux.integers(0, len(operators)))]
                op_code = "MAINT_TRANSFER" if (is_shoulder and aux.random() < 0.85) else "BANK_CONTINGENCY"
                hh = int(aux.integers(5, 19))
                mm = int(aux.integers(0, 60))
                ss_sec = int(aux.integers(0, 60))
                ts1_dt = dt.datetime(d_obj.year, d_obj.month, d_obj.day, hh, mm, ss_sec, tzinfo=dt.timezone.utc)
                ts1 = ts1_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
                if aux.random() < 0.14:
                    journal_entries.append({
                        "switch_event_id": ev_id,
                        "substation_id": sub_id,
                        "switch_date": d_obj.isoformat(),
                        "breaker_state": "CLOSED",
                        "operation_code": op_code,
                        "journal_rev": 1,
                        "revision_status": "PRELIMINARY",
                        "logged_at_utc": ts1,
                        "operator_id": op,
                    })
                    # Authentic non-integer-hour revision delay (minutes + seconds varied)
                    ts2_dt = ts1_dt + dt.timedelta(minutes=int(aux.integers(145, 1065)), seconds=int(aux.integers(5, 55)))
                    journal_entries.append({
                        "switch_event_id": ev_id,
                        "substation_id": sub_id,
                        "switch_date": d_obj.isoformat(),
                        "breaker_state": "CLOSED",
                        "operation_code": op_code,
                        "journal_rev": 2,
                        "revision_status": "SETTLED",
                        "logged_at_utc": ts2_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "operator_id": op,
                    })
                else:
                    journal_entries.append({
                        "switch_event_id": ev_id,
                        "substation_id": sub_id,
                        "switch_date": d_obj.isoformat(),
                        "breaker_state": "CLOSED",
                        "operation_code": op_code,
                        "journal_rev": 1,
                        "revision_status": "SETTLED",
                        "logged_at_utc": ts1,
                        "operator_id": op,
                    })
            else:
                if aux.random() < 0.035:
                    ev_seq += int(aux.integers(1, 6))
                    ev_id = f"BTJ-{d_obj.year}-{ev_seq:06d}"
                    op = operators[int(aux.integers(0, len(operators)))]
                    hh = int(aux.integers(6, 15))
                    mm = int(aux.integers(0, 60))
                    ss_sec = int(aux.integers(0, 60))
                    ts1_dt = dt.datetime(d_obj.year, d_obj.month, d_obj.day, hh, mm, ss_sec, tzinfo=dt.timezone.utc)
                    ts1 = ts1_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
                    ts2_dt = ts1_dt + dt.timedelta(minutes=int(aux.integers(52, 347)), seconds=int(aux.integers(5, 55)))
                    journal_entries.append({
                        "switch_event_id": ev_id,
                        "substation_id": sub_id,
                        "switch_date": d_obj.isoformat(),
                        "breaker_state": "CLOSED",
                        "operation_code": "MAINT_TRANSFER",
                        "journal_rev": 1,
                        "revision_status": "PRELIMINARY",
                        "logged_at_utc": ts1,
                        "operator_id": op,
                    })
                    journal_entries.append({
                        "switch_event_id": ev_id,
                        "substation_id": sub_id,
                        "switch_date": d_obj.isoformat(),
                        "breaker_state": "OPEN",
                        "operation_code": "CANCELLED_SWITCH_ORDER",
                        "journal_rev": 2,
                        "revision_status": "SETTLED",
                        "logged_at_utc": ts2_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "operator_id": op,
                    })

    # Build Mobile GenSet trailer run tickets (2021-01-01 .. 2026-01-01)
    # Fixed permanent home_depot per trailer_id, per-trailer total daily run_hours strictly <= 22.0h,
    # realistic ticket-level delivery_eff variation preserving exact daily delivered MWh!
    depots = ["DEP-ESB", "DEP-AAR", "DEP-ODE", "DEP-VIB", "DEP-VEJ"]
    trailer_ids = [f"MGT-{101 + k:03d}" for k in range(28)]
    depot_assign = [depots[k % len(depots)] for k in range(28)]
    aux.shuffle(depot_assign)
    trailer_home_depot = {tid: depot_assign[k] for k, tid in enumerate(trailer_ids)}

    genset_tickets = []
    tkt_seq = 120041

    def _emit_split_tickets(settle_date_obj, corridor, total_term_mwh, eff, mode_pool, max_trailers, day_hrs_used):
        nonlocal tkt_seq
        if total_term_mwh <= 1e-9:
            return
        avail_pool = trailer_ids[:max_trailers]
        # Realistic mobile 250-300 kW generator trailer outputs 0.14..0.24 MW average (~3.5 MWh max per 18h shift)
        min_k_energy = int(np.ceil(total_term_mwh / 1.40))
        k_t = int(np.clip(max(round(total_term_mwh / 0.45), min_k_energy, 2), 2, max_trailers))
        # Prefer trailers with zero or lowest hours used so far on this settlement date
        order = sorted(avail_pool, key=lambda t: (day_hrs_used.get(t, 0.0), float(aux.random())))
        chosen = order[:k_t]

        # Allocate terminal_mwh weights respecting remaining daily shift headroom per trailer
        headroom = np.array([max(1.5, 20.5 - day_hrs_used.get(t, 0.0)) for t in chosen])
        w = aux.dirichlet(np.ones(k_t) * 2.8) * headroom
        w = w / float(np.sum(w))
        parts = np.round(total_term_mwh * w, 5)
        parts[-1] = round(total_term_mwh - float(np.sum(parts[:-1])), 5)
        if parts[-1] <= 0.0 or np.any(parts <= 0.0):
            parts = np.full(k_t, round(total_term_mwh / k_t, 5))
            parts[-1] = round(total_term_mwh - float(np.sum(parts[:-1])), 5)

        # Realistic per-ticket delivery_eff jitter preserving exact sum(parts * effs) == total_term_mwh * eff
        target_deliv = total_term_mwh * eff
        effs = np.clip(eff + aux.normal(0.0, 0.006, size=k_t), 0.832, 0.928)
        effs = np.round(effs, 4)
        # Adjust the largest ticket's efficiency so delivered MWh matches core.py within 1e-5
        max_j = int(np.argmax(parts))
        other_deliv = float(np.sum(parts * effs) - parts[max_j] * effs[max_j])
        needed_eff = (target_deliv - other_deliv) / float(parts[max_j])
        if 0.820 <= needed_eff <= 0.940:
            effs[max_j] = round(needed_eff, 6)
        else:
            # Fallback: uniform tiny scale factor on all tickets
            cur_deliv = float(np.sum(parts * effs))
            effs = np.round(effs * (target_deliv / max(cur_deliv, 1e-9)), 6)

        for j in range(k_t):
            tkt_seq += int(aux.integers(1, 5))
            tid = str(chosen[j])
            mode = mode_pool[0] if len(mode_pool) == 1 else (mode_pool[0] if aux.random() < 0.65 else mode_pool[1])
            rem_hrs = max(1.5, 21.5 - day_hrs_used.get(tid, 0.0))
            # Physical 150-240 kW effective load -> realistic run_hours strictly <= min(16.5, rem_hrs)
            mw_rate = float(aux.uniform(0.145, 0.235))
            raw_hrs = float(parts[j]) / mw_rate
            run_hrs = round(float(np.clip(raw_hrs, 1.15, min(16.5, rem_hrs))), 2)
            day_hrs_used[tid] = day_hrs_used.get(tid, 0.0) + run_hrs
            fuel_l = round(float(parts[j]) * float(aux.uniform(268.0, 292.0)), 1)
            genset_tickets.append({
                "run_ticket_id": f"GSR-{settle_date_obj.year}-{tkt_seq:07d}",
                "settlement_date": settle_date_obj.isoformat(),
                "storm_corridor": corridor,
                "trailer_id": tid,
                "home_depot": trailer_home_depot[tid],
                "run_mode": mode,
                "run_hours": run_hrs,
                "terminal_mwh": round(float(parts[j]), 5),
                "delivery_eff": float(effs[j]),
                "diesel_liters": fuel_l,
            })

    for d_idx, d_obj in enumerate(dates):
        n_tr = int(d3["trailers"][d_idx])
        day_hrs_used = {}
        if d3["emerg_term_g_settled"][d_idx] > 1e-9:
            _emit_split_tickets(d_obj, "WEST_GALE", float(d3["emerg_term_g_settled"][d_idx]),
                                float(d3["emerg_eff_g_settled"][d_idx]), ["EMERGENCY_ISLANDING"], n_tr, day_hrs_used)
        if d3["emerg_term_s_settled"][d_idx] > 1e-9:
            _emit_split_tickets(d_obj, "KATTEGAT_SLEET", float(d3["emerg_term_s_settled"][d_idx]),
                                float(d3["emerg_eff_s_settled"][d_idx]), ["EMERGENCY_ISLANDING"], n_tr, day_hrs_used)
        if d3["exercise_term_g"][d_idx] > 1e-9:
            ex_eff = round(float(aux.uniform(0.85, 0.91)), 4)
            _emit_split_tickets(d_obj, "WEST_GALE", float(d3["exercise_term_g"][d_idx]),
                                ex_eff, ["LOAD_BANK_EXERCISE", "PLANNED_BYPASS"], n_tr, day_hrs_used)
        if d3["exercise_term_s"][d_idx] > 1e-9:
            ex_eff = round(float(aux.uniform(0.85, 0.91)), 4)
            _emit_split_tickets(d_obj, "KATTEGAT_SLEET", float(d3["exercise_term_s"][d_idx]),
                                ex_eff, ["LOAD_BANK_EXERCISE", "PLANNED_BYPASS"], n_tr, day_hrs_used)

    # T+1 closeout day 2026-01-01 for 2025-12-31 storm emergency dispatches
    closeout_date = dt.date(2026, 1, 1)
    closeout_hrs = {}
    if d3["last_day_term_g"] > 1e-9:
        _emit_split_tickets(closeout_date, "WEST_GALE", float(d3["last_day_term_g"]),
                            float(d3["last_day_eff_g"]), ["EMERGENCY_ISLANDING"], 28, closeout_hrs)
    if d3["last_day_term_s"] > 1e-9:
        _emit_split_tickets(closeout_date, "KATTEGAT_SLEET", float(d3["last_day_term_s"]),
                            float(d3["last_day_eff_s"]), ["EMERGENCY_ISLANDING"], 28, closeout_hrs)

    # Build 2028 Bus-Tie Load Forecast rows (5,040 rows spanning Jan-Mar, Jun-Aug, Oct-Dec 2028, 1-indexed day_of_year)
    p28 = d1["plan_2028"]
    plan_2028_rows = []
    for k in range(len(p28["sub_id"])):
        s_idx = int(p28["sub_id"][k])
        side = k % 2
        d_cal = int(p28["doy"][k])  # 0..364 in core.py; shift >= 59 by +1 for leap year 2028 so d_cal=364 -> 2028-12-31
        cal_offset = d_cal + (1 if d_cal >= 59 else 0)
        p_date = dt.date(2028, 1, 1) + dt.timedelta(days=cal_offset)
        s_info = sub_meta[s_idx]
        load_mw = round(float(p28["own_u"][k]) * s_info["rating_mw"], 5)
        plan_2028_rows.append({
            "substation_id": s_info["id"],
            "feeder_id": s_info["feeders"][side],
            "planned_date": p_date.isoformat(),
            "day_of_year": p_date.timetuple().tm_yday,  # 1-indexed 1..366 exact match to planned_date
            "forecast_peak_load_mw": load_mw,
            "ambient_temp_c": round(float(p28["temp"][k]), 3),
            "wind_gust_ms": round(float(p28["wind"][k]), 3),
            "targeted_rural_scope": "YES" if s_info["targeted"] else "NO",
        })

    # Distractor #1: 400 kV cross-border interconnectors + offshore wind radial export (2025 daily JSON)
    interconnectors = [
        {"link_id": "SKAGERRAK_NO_DK1", "counterparty": "Statnett-NO2", "voltage_kv": 400, "ntc_mw": 1632, "radial": False},
        {"link_id": "KONTISKAN_SE_DK1", "counterparty": "SvK-SE3", "voltage_kv": 400, "ntc_mw": 715, "radial": False},
        {"link_id": "KASSOE_DE_DK1", "counterparty": "TenneT-DE", "voltage_kv": 400, "ntc_mw": 2500, "radial": False},
        {"link_id": "HORNS_REV_400KV", "counterparty": "NorthSea-Offshore", "voltage_kv": 400, "ntc_mw": 1007, "radial": True},
    ]
    interconnector_records = []
    d2025 = [dt.date(2025, 1, 1) + dt.timedelta(days=i) for i in range(365)]
    for d_obj in d2025:
        for ic in interconnectors:
            if ic["radial"]:
                # Offshore wind radial link: predominantly positive generation export; tiny aux draw on calm days
                if aux.random() < 0.04:
                    net_mwh = round(-float(aux.uniform(6.0, 28.0)), 1)
                else:
                    net_mwh = round(min(ic["ntc_mw"] * 24.0 * 0.94, float(aux.gamma(2.1, 4600.0))), 1)
            else:
                net_mwh = round(float(aux.normal(0.18 * ic["ntc_mw"] * 24, 0.25 * ic["ntc_mw"] * 24)), 1)
            curt_mwh = round(max(0.0, float(aux.gamma(1.4, 38.0) - 25.0)), 1)
            interconnector_records.append({
                "delivery_date": d_obj.isoformat(),
                "interconnector_id": ic["link_id"],
                "voltage_kv": ic["voltage_kv"],
                "counterparty_tso": ic["counterparty"],
                "net_scheduled_exchange_mwh": net_mwh,
                "congestion_rent_dkk_k": round(abs(net_mwh) * float(aux.uniform(0.018, 0.062)), 1),
                "offshore_curtailment_mwh": curt_mwh,
            })

    # Distractor #2: Municipal district-heating CHP thermal dispatch (2025 monthly XLSX)
    chp_plants = [
        ("Esbjerg Fjernvarme CHP-2", "Esbjerg Kommune", "Biomass-Woodchip", 185.0),
        ("Aarhus Studstrup Varme", "Aarhus Kommune", "Straw-Pellet", 420.0),
        ("Odense Fynsvaerket Blok-8", "Odense Kommune", "Municipal-Waste-CHP", 310.0),
        ("Herning Kraftvarme Enhed-3", "Herning Kommune", "Wood-Pellet", 145.0),
        ("Randers Kraftvarme Nord", "Randers Kommune", "Biomass-CHP", 118.0),
        ("Kolding Skarbak Varme", "Kolding Kommune", "Woodchip-CHP", 265.0),
    ]
    chp_rows = []
    for m_num in range(1, 13):
        seas = 0.62 + 0.52 * np.cos(2.0 * np.pi * (m_num - 1) / 12.0)
        for plant, mun, fuel, cap_mwth in chp_plants:
            heat_mwhth = round(cap_mwth * 720.0 * seas * float(aux.uniform(0.42, 0.64)), 1)
            elec_mwhe = round(heat_mwhth * float(aux.uniform(0.28, 0.36)), 1)
            eff_pct = round(float(aux.uniform(86.2, 92.8)), 2)
            chp_rows.append({
                "month": f"2025-{m_num:02d}",
                "chp_facility": plant,
                "municipality": mun,
                "primary_fuel": fuel,
                "rated_thermal_mwth": cap_mwth,
                "district_heat_delivered_mwhth": heat_mwhth,
                "chp_electric_output_mwhe": elec_mwhe,
                "thermal_boiler_efficiency_pct": eff_pct,
                "heat_tariff_dkk_per_mwhth": round(float(aux.uniform(415.0, 565.0)), 2),
            })

    return {
        "seed": seed,
        "d1": d1,
        "d2": d2,
        "d3": d3,
        "dates": dates,
        "sub_meta": sub_meta,
        "corridor_feeders": corridor_feeders,
        "permit_records": permit_records,
        "hourly_weather": hourly_weather,
        "journal_entries": journal_entries,
        "genset_tickets": genset_tickets,
        "plan_2028_rows": plan_2028_rows,
        "interconnector_records": interconnector_records,
        "chp_rows": chp_rows,
        "aux_seed": seed * 100 + 7,
    }
