#!/usr/bin/env python3
"""
task22/generator/world.py -- Architecture 12
Expands core.simulate_world(seed) deterministically into record-level operational
datasets for Steiermark Netzbetrieb GmbH (Styria, Austria, 2022-2026 archives,
as-of 2027-06-18, planning year 2028) while preserving 100% numeric identity
with core.py's arrays and full depot-level turnover attribution.
"""
import calendar
import datetime as dt
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402

SEED = 22121
AS_OF = "2027-06-18"

SUBSTATION_DISTRICTS = {
    "Graz-West": "Graz-Umgebung", "Graz-Ost": "Graz", "Leoben": "Leoben",
    "Bruck": "Bruck-Muerzzuschlag", "Kapfenberg": "Bruck-Muerzzuschlag",
    "Liezen": "Liezen", "Judenburg": "Murtal", "Murau": "Murau",
    "Weiz": "Weiz", "Feldbach": "Suedoststeiermark", "Leibnitz": "Leibnitz",
    "Deutschlandsberg": "Deutschlandsberg", "Voitsberg": "Voitsberg",
    "Hartberg": "Hartberg-Fuerstenfeld", "Knittelfeld": "Murtal",
    "Schladming": "Liezen", "Bad Aussee": "Liezen", "Frohnleiten": "Graz-Umgebung",
    "Gleisdorf": "Weiz", "Fuerstenfeld": "Hartberg-Fuerstenfeld",
    "Muerzzuschlag": "Bruck-Muerzzuschlag", "Zeltweg": "Murtal",
    "Koeflach": "Voitsberg", "Rottenmann": "Liezen",
    "Radkersburg": "Suedoststeiermark", "Kindberg": "Bruck-Muerzzuschlag",
    "Eisenerz": "Leoben", "Admont": "Liezen", "Stainz": "Deutschlandsberg",
    "Pischelsdorf": "Weiz", "Fehring": "Suedoststeiermark", "Wildon": "Leibnitz",
}

DEPOT_HUB_DISTRICT = {
    "Graz-Nord": "Graz-Umgebung", "Graz-Sued": "Graz", "Leoben-Ost": "Leoben",
    "Bruck-Mur": "Bruck-Muerzzuschlag", "Liezen-Enns": "Liezen",
    "Judenburg-Murtal": "Murtal", "Murau-West": "Murau", "Weiz-Ost": "Weiz",
    "Feldbach-Raab": "Suedoststeiermark", "Leibnitz-Sued": "Leibnitz",
    "Deutschlandsberg": "Deutschlandsberg", "Voitsberg-West": "Voitsberg",
    "Hartberg-Ost": "Hartberg-Fuerstenfeld", "Schladming-Dachstein": "Liezen",
    "Muerzzuschlag-Semmering": "Bruck-Muerzzuschlag", "Radkersburg-Mur": "Suedoststeiermark",
}


def _seasonal_causes(cls, mo):
    """Authentic Styrian seasonal outage cause distributions (no summer snow, no winter agriculture)."""
    if cls == "ALPINE_OVERHEAD":
        if mo in (11, 12, 1, 2, 3):
            return ["WET_SNOW_ICE", "WIND_TIMBER", "INSULATOR_FLASH", "EQUIPMENT_AGE"], [0.52, 0.28, 0.12, 0.08]
        if mo in (5, 6, 7, 8, 9):
            return ["LIGHTNING", "WIND_TIMBER", "INSULATOR_FLASH", "EQUIPMENT_AGE"], [0.48, 0.30, 0.14, 0.08]
        return ["WIND_TIMBER", "INSULATOR_FLASH", "LIGHTNING", "EQUIPMENT_AGE"], [0.44, 0.24, 0.18, 0.14]
    if cls == "VALLEY_OVERHEAD":
        if mo in (4, 5, 6, 7, 8, 9, 10):
            return ["LIGHTNING", "WIND_TIMBER", "AGRICULTURAL_CONTACT", "EQUIPMENT_AGE"], [0.36, 0.28, 0.20, 0.16]
        return ["WIND_TIMBER", "EQUIPMENT_AGE", "INSULATOR_FLASH", "WET_SNOW_ICE"], [0.40, 0.28, 0.18, 0.14]
    if mo in (6, 7, 8):
        return ["CABLE_JOINT_THERMAL", "EXCAVATION_THIRD_PARTY", "SWITCHGEAR_FAULT", "MOISTURE_INGRESS"], [0.50, 0.24, 0.16, 0.10]
    return ["CABLE_JOINT_THERMAL", "EXCAVATION_THIRD_PARTY", "SWITCHGEAR_FAULT", "MOISTURE_INGRESS"], [0.38, 0.26, 0.22, 0.14]


def _easter_sunday(year):
    """Anonymous Gregorian algorithm returning Easter Sunday date for a given calendar year."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month = (h + el - 7 * m + 114) // 31
    day = ((h + el - 7 * m + 114) % 31) + 1
    return dt.date(year, month, day)


def _austrian_public_holidays(year):
    """Return exact set of all 13 statutory Austrian public holiday dates for `year`."""
    easter = _easter_sunday(year)
    return {
        dt.date(year, 1, 1),    # Neujahr
        dt.date(year, 1, 6),    # Heilige Drei Koenige
        easter + dt.timedelta(days=1),   # Ostermontag
        dt.date(year, 5, 1),    # Staatsfeiertag
        easter + dt.timedelta(days=39),  # Christi Himmelfahrt
        easter + dt.timedelta(days=50),  # Pfingstmontag
        easter + dt.timedelta(days=60),  # Fronleichnam
        dt.date(year, 8, 15),   # Mariae Himmelfahrt
        dt.date(year, 10, 26),  # Nationalfeiertag
        dt.date(year, 11, 1),   # Allerheiligen
        dt.date(year, 12, 8),   # Mariae Empfaengnis
        dt.date(year, 12, 25),  # Christtag
        dt.date(year, 12, 26),  # Stefanitag
    }


def _ym_list(start_yr=2022, end_yr=2026):
    out = []
    for y in range(start_yr, end_yr + 1):
        for m in range(1, 13):
            out.append((y, m, f"{y:04d}-{m:02d}"))
    return out


def _allocate_int_vector(total_int, weights, rng):
    """Deterministically allocate an exact integer sum across buckets using residual rounding."""
    total_int = int(total_int)
    w = np.asarray(weights, dtype=float)
    w = np.maximum(w, 1e-6)
    p = w / w.sum()
    if total_int <= 0:
        return np.zeros(len(w), dtype=int)
    raw = p * total_int
    base = np.floor(raw).astype(int)
    rem = total_int - int(base.sum())
    if rem > 0:
        frac = raw - base
        order = np.argsort(-(frac + rng.uniform(0.0, 1e-4, size=len(w))))
        base[order[:rem]] += 1
    return base


def build_world_records(seed=SEED):
    """Expand core.simulate_world(seed) into all record-level datasets."""
    w = core.simulate_world(seed)
    rng = np.random.default_rng(seed + 7001)
    yms = _ym_list(2022, 2026)

    # ------------------------------------------------------------------
    # 1. SQLite tables: substation_circuit_inventory, scada_monthly_trips, oms_adms_fault_tickets
    # ------------------------------------------------------------------
    inv_rows = []
    scada_rows = []
    ticket_rows = []

    # Exact rounded circuit-km so reading from SQLite reproduces L_hist to 1e-5
    L_km = np.round(w["L_hist"] * 100.0, 3)  # (32, 60, 3)
    L_plan_2028_raw = L_km[:, -1, :].copy()
    L_plan_2028_km = L_plan_2028_raw * ((core.PLAN_KM_TOTALS_2028 * 100.0) / L_plan_2028_raw.sum(axis=0))
    # Adjust last substation per class so 32-substation sums equal exact 10800.0 / 10400.0 / 9600.0 km
    L_plan_2028_km = np.round(L_plan_2028_km, 3)
    for ci in range(3):
        diff = round(float(core.PLAN_KM_TOTALS_2028[ci] * 100.0) - float(L_plan_2028_km[:, ci].sum()), 3)
        L_plan_2028_km[-1, ci] = round(float(L_plan_2028_km[-1, ci]) + diff, 3)

    tkt_counter = 10411
    for t, (yr, mo, ym_str) in enumerate(yms):
        ndays = calendar.monthrange(yr, mo)[1]
        for i, sub in enumerate(core.SUBSTATIONS):
            inv_rows.append((
                sub,
                SUBSTATION_DISTRICTS[sub],
                ym_str,
                float(L_km[i, t, 0]),
                float(L_km[i, t, 1]),
                float(L_km[i, t, 2]),
                110,  # All 32 operated 110/20 kV substations have 110 kV primary bus
            ))
            sustained = int(w["Y_scada"][i, t])
            momentary = int(rng.poisson(max(2.0, 0.65 * sustained)))
            uptime = round(float(np.clip(rng.normal(99.84, 0.09), 99.31, 99.99)), 2)
            scada_rows.append((
                sub,
                ym_str,
                sustained + momentary,
                momentary,
                sustained,
                uptime,
            ))
            for ci, cls in enumerate(core.CLASSES):
                cnt = int(w["N_adms"][i, t, ci])
                causes, cprobs = _seasonal_causes(cls, mo)
                for _ in range(cnt):
                    tkt_counter += int(rng.integers(3, 19))
                    day = int(rng.integers(1, ndays + 1))
                    hr = int(rng.integers(0, 24))
                    mn = int(rng.integers(0, 60))
                    sc = int(rng.integers(0, 60))
                    dur_min = round(float(np.clip(rng.gamma(4.2, 48.0), 22.0, 960.0)), 1)
                    cust = int(np.clip(rng.lognormal(4.8, 0.9), 8, 4200))
                    cause = str(rng.choice(causes, p=cprobs))
                    if (yr, mo) < (2024, 7):
                        src = "OMS_LEGACY"
                        ts_str = f"{yr:04d}-{mo:02d}-{day:02d} {hr:02d}:{mn:02d}"
                        dur_val = dur_min
                        tid = f"OMS-{yr}-{tkt_counter:06d}"
                    else:
                        src = "ADMS_V4"
                        ts_str = f"{yr:04d}-{mo:02d}-{day:02d}T{hr:02d}:{mn:02d}:{sc:02d}Z"
                        dur_val = int(round(dur_min * 60.0))
                        tid = f"ADMS-{yr}-{tkt_counter:06d}"
                    ticket_rows.append((
                        tid, sub, ts_str, cls, src, dur_val, cust, cause,
                    ))

    # Shuffle ticket rows deterministically so they aren't sorted by substation/class
    tkt_order = rng.permutation(len(ticket_rows))
    ticket_rows = [ticket_rows[idx] for idx in tkt_order]

    # ------------------------------------------------------------------
    # 2. Work orders: 2022-2023 CSV + 2024-2026 append-only NDJSON revisions
    #    Chronological per-year work_order_id ordering + 2-decimal (0.01 hr) labor rounding
    # ------------------------------------------------------------------
    n_wo = len(w["wo_yr"])
    wo_days = np.zeros(n_wo, dtype=int)
    for idx in range(n_wo):
        yr = int(w["wo_yr"][idx])
        mo = int(w["wo_mo"][idx]) + 1
        ndays = calendar.monthrange(yr, mo)[1]
        wo_days[idx] = int(rng.integers(1, ndays + 1))

    # Sort chronologically by (year, month, day, tie-break) so IDs increase strictly within each year
    wo_tie = rng.random(n_wo)
    wo_order = sorted(range(n_wo), key=lambda idx: (int(w["wo_yr"][idx]), int(w["wo_mo"][idx]), int(wo_days[idx]), float(wo_tie[idx])))

    wo_2223 = []
    wo_2426_events = []
    wo_seq_by_yr = {2022: 10114, 2023: 10207, 2024: 10083, 2025: 10152, 2026: 10069}

    for idx in wo_order:
        yr = int(w["wo_yr"][idx])
        mo = int(w["wo_mo"][idx]) + 1
        day = int(wo_days[idx])
        dep = core.DEPOTS[int(w["wo_dep"][idx])]
        cls = core.CLASSES[int(w["wo_cls"][idx])]
        hrs = round(float(w["wo_hrs"][idx]), 2)
        wind = round(float(w["wo_wind"][idx]), 1)
        snow = round(float(w["wo_snow"][idx]), 1)
        cust = int(round(float(w["wo_cust"][idx])))
        rfi = int(round(float(w["D_used"][idx])))

        wo_seq_by_yr[yr] += int(rng.integers(2, 9))
        d_str = f"{yr:04d}-{mo:02d}-{day:02d}"
        wo_id = f"STNB-WO-{yr}-{wo_seq_by_yr[yr]:06d}"

        if yr <= 2023:
            wo_2223.append({
                "work_order_id": wo_id,
                "dispatch_date": d_str,
                "depot_name": dep,
                "feeder_class": cls,
                "crew_hours_actual": hrs,
                "wind_gust_kmh": wind,
                "snow_load_mm": snow,
                "customers_out": cust,
                "rfi_kit_used": rfi,
                "closure_status": "SETTLED",
            })
        else:
            has_rev = (rng.random() < 0.22)
            base_dt = dt.datetime(yr, mo, day, int(rng.integers(6, 22)), int(rng.integers(0, 60)), int(rng.integers(0, 60)))
            if has_rev:
                prelim_hrs = round(max(1.0, hrs * float(rng.uniform(0.80, 1.24))), 2)
                rev1_dt = base_dt + dt.timedelta(hours=int(rng.integers(4, 30)))
                wo_2426_events.append({
                    "work_order_id": wo_id,
                    "revision_seq": 1,
                    "revision_state": "PRELIMINARY_ESTIMATE",
                    "dispatch_date": d_str,
                    "depot_name": dep,
                    "feeder_class": cls,
                    "crew_hours_actual": prelim_hrs,
                    "wind_gust_kmh": wind,
                    "snow_load_mm": snow,
                    "customers_out": cust,
                    "rfi_kit_used": rfi,
                    "updated_utc": rev1_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                })
                n_revs = 3 if (rng.random() < 0.18) else 2
                if n_revs == 3:
                    mid_hrs = round(max(1.0, hrs * float(rng.uniform(0.92, 1.09))), 2)
                    rev2_dt = rev1_dt + dt.timedelta(days=int(rng.integers(2, 9)))
                    wo_2426_events.append({
                        "work_order_id": wo_id,
                        "revision_seq": 2,
                        "revision_state": "SUPERVISOR_REVIEW",
                        "dispatch_date": d_str,
                        "depot_name": dep,
                        "feeder_class": cls,
                        "crew_hours_actual": mid_hrs,
                        "wind_gust_kmh": wind,
                        "snow_load_mm": snow,
                        "customers_out": cust,
                        "rfi_kit_used": rfi,
                        "updated_utc": rev2_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    })
                    final_dt = rev2_dt + dt.timedelta(days=int(rng.integers(2, 12)))
                else:
                    final_dt = rev1_dt + dt.timedelta(days=int(rng.integers(3, 14)))
                final_seq = n_revs
            else:
                final_dt = base_dt + dt.timedelta(days=int(rng.integers(1, 10)))
                final_seq = 1
            cap_dt = dt.datetime(2027, 1, 25, 18, 0, 0)
            if final_dt > cap_dt:
                final_dt = cap_dt - dt.timedelta(hours=int(rng.integers(1, 72)))
            wo_2426_events.append({
                "work_order_id": wo_id,
                "revision_seq": final_seq,
                "revision_state": "SETTLED",
                "dispatch_date": d_str,
                "depot_name": dep,
                "feeder_class": cls,
                "crew_hours_actual": hrs,
                "wind_gust_kmh": wind,
                "snow_load_mm": snow,
                "customers_out": cust,
                "rfi_kit_used": rfi,
                "updated_utc": final_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            })

    # Interleave NDJSON stream naturally by updated_utc
    wo_2426_events.sort(key=lambda r: (r["updated_utc"], r["work_order_id"], r["revision_seq"]))

    # ------------------------------------------------------------------
    # 3. Depot Roster Transfers TSV (2021-12 baseline + 2022-01..2026-12 across 16 depots)
    #    & Field Crew Timesheets CSV (Large messy CSV #1: ~35,700 rows)
    #    LOCAL DEPOT TURNOVER ATTRIBUTION: each depot bears 100% of its own hire/lag1/exit drag
    #    while summing identically to core.py's cap_obs_hist[t] every month!
    # ------------------------------------------------------------------
    n_dep = len(core.DEPOTS)
    dep_weights = rng.uniform(0.80, 1.25, size=n_dep)
    dec21_total_fte = int(round(float(w["fte_hist"][0] - w["hires_hist"][0] + w["exits_hist"][0])))
    dep_fte = _allocate_int_vector(dec21_total_fte, dep_weights, rng)

    # Zero-sum depot baseline capacity effects (absorbed by depot FE, sum = 0 across 16 depots)
    dep_fe_cap = rng.normal(0.0, 18.0, size=n_dep)
    dep_fe_cap -= dep_fe_cap.mean()

    roster_rows = []
    dec21_hires = _allocate_int_vector(4, dep_weights, rng)
    dec21_exits = _allocate_int_vector(3, dep_weights, rng)
    for di, dep in enumerate(core.DEPOTS):
        op = int(dep_fte[di] - dec21_hires[di] + dec21_exits[di])
        roster_rows.append({
            "year_month": "2021-12",
            "depot_name": dep,
            "opening_fte": op,
            "external_hires": int(dec21_hires[di]),
            "external_departures": int(dec21_exits[di]),
            "internal_transfers_in": 0,
            "internal_transfers_out": 0,
            "closing_fte": int(dep_fte[di]),
            "hr_extract_date": "2022-01-12",
        })

    prev_h_vec = dec21_hires.copy()
    timesheet_rows = []
    ts_counter = 51001
    for t, (yr, mo, ym_str) in enumerate(yms):
        tot_h = int(w["hires_hist"][t])
        tot_ex = int(w["exits_hist"][t])
        # Allocate hires and exits smoothly across depots weighted by current FTE
        h_vec = _allocate_int_vector(tot_h, np.maximum(dep_fte, 6) * rng.uniform(0.75, 1.25, size=n_dep), rng)
        ex_vec = _allocate_int_vector(tot_ex, np.maximum(dep_fte - 4, 2) * rng.uniform(0.75, 1.25, size=n_dep), rng)

        # Ensure every depot stays >= 7 FTE and >= 180 net emergency hours after local turnover drag
        for _ in range(30):
            cand_fte = dep_fte + h_vec - ex_vec
            cand_cap = (
                core.TRUE_BETA_FTE * cand_fte
                + (core.SEASON_CAP_ADJ[mo - 1] / n_dep)
                + dep_fe_cap
                - core.TRUE_C_H0 * h_vec
                - core.TRUE_C_H1 * prev_h_vec
                - core.TRUE_C_EX * ex_vec
            )
            bad = np.where((cand_fte < 7) | (cand_cap < 180.0))[0]
            if len(bad) == 0:
                break
            di = int(bad[0])
            donor = int(np.argmax(cand_cap))
            if donor == di:
                break
            if h_vec[di] > 0:
                h_vec[di] -= 1
                h_vec[donor] += 1
            elif ex_vec[di] > 0:
                ex_vec[di] -= 1
                ex_vec[donor] += 1
            else:
                break

        # Internal depot-to-depot transfers: net to 0 system-wide, zero external churn drag!
        n_xfer = int(rng.integers(2, 7))
        tin = np.zeros(n_dep, dtype=int)
        tout = np.zeros(n_dep, dtype=int)
        for _ in range(n_xfer):
            src = int(rng.integers(0, n_dep))
            dst = int(rng.integers(0, n_dep))
            if src != dst and (dep_fte[src] + h_vec[src] - ex_vec[src] - tout[src] > 8):
                tout[src] += 1
                tin[dst] += 1

        open_fte = dep_fte.copy()
        dep_fte = open_fte + h_vec - ex_vec + tin - tout
        assert int(dep_fte.sum()) == int(w["fte_hist"][t]), f"FTE mismatch at {ym_str}"
        assert int(tin.sum()) == int(tout.sum())
        assert int(h_vec.sum()) == tot_h and int(ex_vec.sum()) == tot_ex

        post_yr = yr + (1 if mo == 12 else 0)
        post_mo = 1 if mo == 12 else mo + 1
        extract_date = f"{post_yr:04d}-{post_mo:02d}-{int(rng.integers(8, 16)):02d}"

        for di, dep in enumerate(core.DEPOTS):
            roster_rows.append({
                "year_month": ym_str,
                "depot_name": dep,
                "opening_fte": int(open_fte[di]),
                "external_hires": int(h_vec[di]),
                "external_departures": int(ex_vec[di]),
                "internal_transfers_in": int(tin[di]),
                "internal_transfers_out": int(tout[di]),
                "closing_fte": int(dep_fte[di]),
                "hr_extract_date": extract_date,
            })

        # Compute exact local depot available emergency hours summing identically to core cap_obs_hist[t]
        dep_cap_true = (
            core.TRUE_BETA_FTE * dep_fte
            + (core.SEASON_CAP_ADJ[mo - 1] / n_dep)
            + dep_fe_cap
            - core.TRUE_C_H0 * h_vec
            - core.TRUE_C_H1 * prev_h_vec
            - core.TRUE_C_EX * ex_vec
        )
        sys_cap_true = float(dep_cap_true.sum())
        target_cap_sys = round(float(w["cap_obs_hist"][t]), 2)
        sys_eps = target_cap_sys - sys_cap_true

        raw_eps = rng.normal(0.0, 12.0, size=n_dep)
        dep_eps = raw_eps - raw_eps.mean() + (sys_eps / n_dep)
        dep_cap_obs = np.round(dep_cap_true + dep_eps, 2)
        # Preserve exact cent sum across the 16 depots
        max_di = int(np.argmax(dep_cap_obs))
        dep_cap_obs[max_di] = round(float(dep_cap_obs[max_di]) + (target_cap_sys - float(dep_cap_obs.sum())), 2)
        assert float(dep_cap_obs.min()) >= 120.0, f"Low depot capacity at {ym_str}: {dep_cap_obs.min()}"
        assert abs(float(dep_cap_obs.sum()) - target_cap_sys) < 1e-6

        shift_names = (["TAG_A", "NACHT_B", "BEREITSCHAFT_W"] if yr <= 2024 else ["S1_DAY", "S2_NIGHT", "S3_ONCALL"])
        # Allocate each depot's own dep_cap_obs[di] across its 36 entries (4 wks x 3 shifts x 3 squads)
        for di, dep in enumerate(core.DEPOTS):
            d_fte = float(dep_fte[di])
            d_target = float(dep_cap_obs[di])
            sub_w = []
            sub_meta = []
            for wk in range(1, 5):
                for si, sh in enumerate(shift_names):
                    sh_mult = 1.25 if si == 0 else (0.85 if si == 1 else 0.90)
                    for sq in range(1, 4):
                        sub_w.append(sh_mult * float(rng.uniform(0.84, 1.16)))
                        sub_meta.append((wk, sh, sq))
            sub_w = np.array(sub_w)
            sub_hrs = np.round(d_target * (sub_w / sub_w.sum()), 2)
            sub_hrs[-1] = round(float(sub_hrs[-1]) + (d_target - float(sub_hrs.sum())), 2)
            assert abs(float(sub_hrs.sum()) - d_target) < 1e-6

            fte_share = round(d_fte / 36.0, 4)
            for idx_e, (wk, sh, sq) in enumerate(sub_meta):
                ts_counter += int(rng.integers(1, 7))
                tid = f"TS-{yr}{mo:02d}-{ts_counter:07d}"
                avail_h = float(sub_hrs[idx_e])
                other_h = round(float(rng.uniform(12.0, 40.0)), 2)
                paid_h = round(avail_h + other_h, 2)
                if rng.random() < 0.035:
                    old_avail = round(max(0.5, avail_h * float(rng.uniform(0.84, 1.18))), 2)
                    old_other = round(float(rng.uniform(12.0, 40.0)), 2)
                    old_paid = round(old_avail + old_other, 2)
                    timesheet_rows.append({
                        "timesheet_id": tid,
                        "entry_revision": 1,
                        "depot_name": dep,
                        "year_month": ym_str,
                        "week_of_month": wk,
                        "shift_tier": sh,
                        "crew_squad": f"SQ{sq}",
                        "depot_fte_allocated": fte_share,
                        "total_paid_crew_hrs": old_paid,
                        "emergency_restoration_available_hrs": old_avail,
                        "planned_maintenance_and_overhead_hrs": old_other,
                        "payroll_posted_date": f"{post_yr:04d}-{post_mo:02d}-04",
                    })
                    rev = 2
                    pdate = f"{post_yr:04d}-{post_mo:02d}-{int(rng.integers(12, 22)):02d}"
                else:
                    rev = 1
                    pdate = f"{post_yr:04d}-{post_mo:02d}-{int(rng.integers(4, 12)):02d}"
                timesheet_rows.append({
                    "timesheet_id": tid,
                    "entry_revision": rev,
                    "depot_name": dep,
                    "year_month": ym_str,
                    "week_of_month": wk,
                    "shift_tier": sh,
                    "crew_squad": f"SQ{sq}",
                    "depot_fte_allocated": fte_share,
                    "total_paid_crew_hrs": paid_h,
                    "emergency_restoration_available_hrs": avail_h,
                    "planned_maintenance_and_overhead_hrs": other_h,
                    "payroll_posted_date": pdate,
                })

        prev_h_vec = h_vec.copy()

    # ------------------------------------------------------------------
    # 4. Large messy CSV #2: feeder_hourly_weather_load_2022_2026.csv (43,824 hourly rows)
    #    Single composite reference station (Graz-Thalerhof), smooth AR(1) weather & load,
    #    strictly zero May-Sep snow, pre-2025 kVA apparent power -> post-2025 MW real power
    # ------------------------------------------------------------------
    start_dt = dt.datetime(2022, 1, 1, 0, 0, 0)
    end_dt = dt.datetime(2027, 1, 1, 0, 0, 0)
    n_hrs = int((end_dt - start_dt).total_seconds() // 3600)
    assert n_hrs == 43824  # 2024 leap year

    hrs_arr = np.arange(n_hrs)
    doy = (hrs_arr // 24) % 365
    hod = hrs_arr % 24

    # Smooth AR(1) anomalies so hour-to-hour temperature deltas stay <= 2.4 C
    t_anom = np.zeros(n_hrs)
    w_anom = np.zeros(n_hrs)
    l_anom = np.zeros(n_hrs)
    eps_t = np.clip(rng.normal(0.0, 0.42, size=n_hrs), -1.3, 1.3)
    eps_w = rng.normal(0.0, 2.8, size=n_hrs)
    eps_l = rng.normal(0.0, 7.5, size=n_hrs)
    for k in range(1, n_hrs):
        t_anom[k] = 0.975 * t_anom[k - 1] + eps_t[k]
        w_anom[k] = 0.88 * w_anom[k - 1] + eps_w[k]
        l_anom[k] = 0.92 * l_anom[k - 1] + eps_l[k]

    temp_arr = (
        9.4 - 10.6 * np.cos(2.0 * math.pi * (doy - 18) / 365.0)
        - 3.6 * np.cos(2.0 * math.pi * (hod - 4) / 24.0)
        + np.clip(t_anom, -9.5, 9.5)
    )
    wind_base = 18.0 + 5.5 * np.cos(2.0 * math.pi * (doy - 320) / 365.0)
    wind_arr = np.clip(wind_base + w_anom, 2.0, 118.0)
    mw_arr = (
        585.0
        + 95.0 * np.cos(2.0 * math.pi * (doy - 15) / 365.0)
        + 115.0 * np.sin(2.0 * math.pi * (hod - 7) / 24.0)
        + 0.0008 * hrs_arr
        + l_anom
    )
    pf_arr = np.clip(rng.normal(0.942, 0.012, size=n_hrs), 0.900, 0.985)

    weather_rows = []
    cur = start_dt
    snow_state = 0.0
    for k in range(n_hrs):
        yr = cur.year
        mo_c = cur.month
        tc = round(float(temp_arr[k]), 1)
        if mo_c in (5, 6, 7, 8, 9) or tc >= 1.2:
            snow_state = 0.0
        else:
            if rng.random() < 0.08:
                snow_state = float(np.clip(rng.exponential(2.2), 0.2, 18.0))
            else:
                snow_state = max(0.0, snow_state * 0.68 - 0.15)
        pf = round(float(pf_arr[k]), 4)
        mw = float(mw_arr[k])
        if yr <= 2024:
            unit = "kVA"
            val = round((mw * 1000.0) / pf, 1)
        else:
            unit = "MW"
            val = round(mw, 3)
        weather_rows.append((
            cur.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "Graz-Thalerhof",
            tc,
            round(float(wind_arr[k]), 1),
            round(snow_state, 2),
            val,
            unit,
            pf,
        ))
        cur += dt.timedelta(hours=1)

    # ------------------------------------------------------------------
    # 5. Austrian Shift Calendar (2022-01..2028-12 = 84 monthly rows)
    #    Exact real movable Austrian public holidays; only weekday holidays deducted!
    # ------------------------------------------------------------------
    cal_rows = []
    for yr in range(2022, 2029):
        yr_hols = _austrian_public_holidays(yr)
        for mo in range(1, 13):
            nd = calendar.monthrange(yr, mo)[1]
            wkdays = sum(1 for d in range(1, nd + 1) if dt.date(yr, mo, d).weekday() < 5)
            mo_hols = [d for d in yr_hols if d.month == mo]
            wkday_hols = sum(1 for d in mo_hols if d.weekday() < 5)
            wkends = nd - wkdays
            cal_rows.append({
                "year_month": f"{yr:04d}-{mo:02d}",
                "calendar_days": nd,
                "styria_public_holidays": len(mo_hols),
                "net_working_days": wkdays - wkday_hols,
                "weekend_standby_shifts": wkends * 2,
                "seasonal_leave_tier": "PEAK_LEAVE" if mo in (7, 8, 12) else ("MODERATE" if mo in (1, 2, 11) else "STANDARD"),
            })

    # ------------------------------------------------------------------
    # 6. Operating Plan 2028 workbook tables
    # ------------------------------------------------------------------
    plan_sub_rows = []
    for i, sub in enumerate(core.SUBSTATIONS):
        plan_sub_rows.append({
            "substation_name": sub,
            "municipality_district": SUBSTATION_DISTRICTS[sub],
            "alpine_overhead_km": float(L_plan_2028_km[i, 0]),
            "valley_overhead_km": float(L_plan_2028_km[i, 1]),
            "urban_cable_km": float(L_plan_2028_km[i, 2]),
            "total_circuit_km": round(float(L_plan_2028_km[i].sum()), 3),
        })

    plan_roster_rows = [
        {
            "year_month": "2027-12",
            "planned_fte": int(core.PLAN_FTE_DEC2027),
            "planned_external_hires": int(core.PLAN_HIRES_DEC2027),
            "planned_external_departures": 4,
            "plan_note": "Year-end 2027 baseline closing headcount and Dec onboarding intake",
        }
    ]
    for m_idx in range(12):
        note = "Standard monthly intake"
        if m_idx == 9:
            note = "Autumn intake cohort ahead of winter standby"
        elif m_idx == 10:
            note = "Statutory Q4 generational retirement window and apprentice onboarding cohort"
        elif m_idx == 11:
            note = "Year-end completion of 2028 staffing target"
        plan_roster_rows.append({
            "year_month": f"2028-{m_idx + 1:02d}",
            "planned_fte": int(core.PLAN_FTE_2028[m_idx]),
            "planned_external_hires": int(core.PLAN_HIRES_2028[m_idx]),
            "planned_external_departures": int(core.PLAN_EXITS_2028[m_idx]),
            "plan_note": note,
        })

    wave_dates = {1: "2024-01-01", 2: "2025-01-01", 3: "2026-01-01", 4: "2028-01-01"}
    plan_wave_rows = []
    for di, dep in enumerate(core.DEPOTS):
        wv = int(w["depot_wave"][di])
        plan_wave_rows.append({
            "depot_name": dep,
            "hub_district": DEPOT_HUB_DISTRICT[dep],
            "procurement_lot": f"LOT_{wave_dates[wv][:4]}_{wv}",
            "lot_delivery_date": wave_dates[wv],
            "allocation_basis": "Framework tender lot schedule (STNB-PROC-2023-88, Oct 2023)",
            "mandatory_full_rollout_date": "2028-01-01",
            "eligible_classes": "ALPINE_OVERHEAD, VALLEY_OVERHEAD",
        })

    return {
        "seed": seed,
        "core_world": w,
        "inv_rows": inv_rows,
        "scada_rows": scada_rows,
        "ticket_rows": ticket_rows,
        "wo_2223": wo_2223,
        "wo_2426_events": wo_2426_events,
        "roster_rows": roster_rows,
        "timesheet_rows": timesheet_rows,
        "weather_rows": weather_rows,
        "cal_rows": cal_rows,
        "plan_sub_rows": plan_sub_rows,
        "plan_roster_rows": plan_roster_rows,
        "plan_wave_rows": plan_wave_rows,
        "L_plan_2028_km": L_plan_2028_km,
    }


if __name__ == "__main__":
    data = build_world_records(SEED)
    print(
        f"World built: inv={len(data['inv_rows'])}, scada={len(data['scada_rows'])}, "
        f"tickets={len(data['ticket_rows'])}, wo2223={len(data['wo_2223'])}, "
        f"wo2426_lines={len(data['wo_2426_events'])}, roster={len(data['roster_rows'])}, "
        f"timesheets={len(data['timesheet_rows'])}, weather={len(data['weather_rows'])}"
    )
