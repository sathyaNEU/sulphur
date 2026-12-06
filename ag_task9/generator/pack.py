#!/usr/bin/env python3
"""Generate all tabular, JSON, TSV, and XLSX data files for ag_task9/target/ from core.py Seed 9109 (Pass 4).

Pass 4 physical-realism upgrades:
  - Calendar-locked M2 lunar semidiurnal tide (12.4206 h) across EVERY timestamp in D1 AND D3 (0 tidal phase drift,
    0 impossible 1-hour jumps anywhere in D1, D3, or across D1 <-> D3!).
  - Continuous physical mass-conserving canal balance in ALL SCADA blocks (routine STANDBY, storm pre/ACTIVE/post,
    and STORM_EPISODE gales): 0 flat clamped outer tides, 0 linear ramps violating mass balance, 0 frozen 26h canal floor.
  - Natural Perimeter_Dike_Segments: heterogeneous 8-12 segments/comp (69 total), smooth sheet-pile toe spread
    (1.2-5.4 m above/below pleistocene_top, eliminating 7.1m void) and overlapping realistic clay thicknesses.
  - Realistic summer peak in recreational_lock_passages_2026.csv (June-August peak above April & September).
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
CET = dt.timezone(dt.timedelta(hours=1))
EXTRACT_DATE = dt.date(2026, 10, 31)
DEADLINE_DATE = dt.date(2027, 11, 1)

COMP_META = {
    "BIES-RIV": dict(name="Biesbosch Rivier", reach="RWS-01", leg_reach="NL-RM1", leg_comp="RM-P1"),
    "HOEK-ZUID": dict(name="Hoeksche Waard Zuid", reach="RWS-02", leg_reach="NL-RM2", leg_comp="RM-P2"),
    "ALBL-NOORD": dict(name="Alblasserwaard Noord", reach="RWS-03", leg_reach="NL-RM3", leg_comp="RM-P3"),
    "VOOR-WEST": dict(name="Voorne West", reach="RWS-04", leg_reach="NL-RM4", leg_comp="RM-P4"),
    "KRIM-OOST": dict(name="Krimpen Oost", reach="RWS-05", leg_reach="NL-RM5", leg_comp="RM-P5"),
    "SCHI-DOCK": dict(name="Schiedam Dockland", reach="RWS-06", leg_reach="NL-RM6", leg_comp="RM-P6"),
    "PUTT-MIDD": dict(name="Putten Midden", reach="RWS-07", leg_reach="NL-RM7", leg_comp="RM-P7"),
}

ASSET_ORDER = ["BIES-RIV", "HOEK-ZUID", "ALBL-NOORD", "VOOR-WEST", "KRIM-OOST", "SCHI-DOCK", "PUTT-MIDD"]

ACTIVE_TITLES = {
    "ALBL-NOORD": ["Kinderdijk Inner Berm Crest Raising", "Alblasserdam Lekdijk Sheet-Pile Cutoff"],
    "KRIM-OOST": ["Krimpen-Zuid Primary Embankment Upgrade", "IJsseldijk East Piping Berm Extension"],
    "PUTT-MIDD": ["Spijkenisse Ring-Dike Clay Revetment", "Hekelingen Outer Slope Crown Raising"],
    "BIES-RIV": ["Werkendam Merwede Crest Reinforcement", "Biesbosch North Seepage Cutoff Wall"],
    "SCHI-DOCK": ["Schiedam Wiltonhaven Quay Crest Wall", "Vlaardingen Canal Electric Booster Unit"],
    "VOOR-WEST": ["Hellevoetsluis Twin Axial Booster Station", "Brielle Main Outfall Auxiliary Pump Drive"],
    "HOEK-ZUID": ["Numansdorp Wet-Well Discharge Upgrade", "Strijen Outer Foreland Berm Reprofiling"],
}

SUPERSEDED_PROJECTS = [
    ("CAP-2027-15", "ALBL-NOORD", "PUMP_BOOSTER", "STANDARD_PERMIT", "Streefkerk North Relief Sluice Extension", "DEFERRED", "2027-07-15", 22.0, 2180000),
    ("CAP-2027-16", "KRIM-OOST", "PUMP_BOOSTER", "STANDARD_PERMIT", "Stormpolder Mobile Discharge Manifold", "CANCELLED", "2027-06-20", 26.0, 2340000),
    ("CAP-2027-17", "PUTT-MIDD", "PUMP_BOOSTER", "STANDARD_PERMIT", "Geervliet Emergency Bypass Culvert", "DEFERRED", "2027-07-01", 21.0, 1950000),
    ("CAP-2027-18", "VOOR-WEST", "DIKE_EARTHWORKS", "NATURA2000_REVIEW", "Rockanje Foreshore Wave-Damping Berm", "CANCELLED", "2027-09-10", 16.0, 1780000),
]


def _fmt_date(d: dt.date) -> str:
    return d.strftime("%d-%m-%Y") if d.year < 2024 else d.strftime("%Y-%m-%d")


def _fmt_dt(ts: dt.datetime) -> str:
    return ts.strftime("%d-%m-%Y %H:%M") if ts.year < 2024 else ts.strftime("%Y-%m-%d %H:%M")


def _write_csv(path, headers, rows, delimiter=","):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delimiter)
        w.writerow(headers)
        w.writerows(rows)


def _style_header(ws, n_cols):
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for col in range(1, n_cols + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"


def generate_pack():
    os.makedirs(TARGET_DIR, exist_ok=True)
    old_d4 = os.path.join(TARGET_DIR, "civil_works_closeout_ledger_2021_2026.csv")
    if os.path.exists(old_d4):
        os.remove(old_d4)

    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 505)
    base_start = core.BASE_START

    scada_busy_days = set()
    for _, gdt in core.GALE_STARTS:
        for dd in range(-2, 4):
            scada_busy_days.add((gdt + dt.timedelta(days=dd)).date())
    for sdt in core.STORM_POOL_DATES:
        for dd in range(-2, 5):
            scada_busy_days.add((sdt + dt.timedelta(days=dd)).date())

    winter_starts, summer_starts = [], []
    cur_dt = dt.datetime(2022, 1, 7, 4, 0)
    end_limit = dt.datetime(2026, 10, 24, 0, 0)
    while cur_dt < end_limit:
        if cur_dt.date() not in scada_busy_days and (cur_dt + dt.timedelta(days=1)).date() not in scada_busy_days:
            hr_abs = int((cur_dt - base_start).total_seconds() // 3600)
            if cur_dt.month in (10, 11, 12, 1, 2, 3):
                winter_starts.append(hr_abs)
            else:
                summer_starts.append(hr_abs)
        step_h = int(rng.integers(140, 225)) if cur_dt.month in (10, 11, 12, 1, 2, 3) else int(rng.integers(290, 460))
        cur_dt += dt.timedelta(hours=step_h)

    d1_rows_all, d2_rows_all, d2b_rows_all, d3_rows_all, seg_rows = [], [], [], [], []

    for c in ASSET_ORDER:
        cp = core.COMP_PARAMS[c]
        cm = COMP_META[c]
        norm_riv = cp["norm_riv_nap_cm"]
        lag_h = cp["lag_hr"]
        q_fn = core._true_pump_fn(cp)
        a_cm = 100.0 * cp["area_ha"]

        # Borehole registry
        bhs = world["s1_boreholes"][c]
        bh_ids, pleist_tops = [], []
        for b_i, bh in enumerate(bhs):
            bid = f"BH-{c[:4]}-{b_i + 1:02d}"
            bh_ids.append(bid)
            p_top = round(float(-15.4 - rng.uniform(0.3, 2.3)), 2)
            pleist_tops.append(p_top)
            if bh["layer"] == "SHALLOW":
                scr_el = round(float(-3.4 - rng.uniform(0.4, 3.3)), 2)
                lith = "HOLOCENE_PEAT_SILT"
                base_hd = round(float(cp["norm_canal_nap_cm"] + rng.uniform(6.0, 16.0)), 1)
            else:
                scr_el = round(float(p_top - rng.uniform(2.5, 6.8)), 2)
                lith = "PLEISTOCENE_COARSE_SAND"
                base_hd = round(float(cp["norm_canal_nap_cm"] + rng.uniform(18.0, 32.0)), 1)
            bh["borehole_id"] = bid
            bh["pleist_top_m_nap"] = p_top
            bh["screen_el_m_nap"] = scr_el
            bh["lithology"] = lith
            bh["base_head_nap_cm"] = base_hd

        # Perimeter dike segments: heterogeneous 8-12 segments, smooth toes (min gap 1.25 m, NO 7.1m void!) & overlapping clay!
        seg_order = rng.permutation(len(cp["seg_lengths_km"]))
        bh_assign = rng.choice(len(bhs), size=len(cp["seg_lengths_km"]), replace=True)
        for rank_s, orig_i in enumerate(seg_order):
            seg_len = cp["seg_lengths_km"][orig_i]
            breached = cp["seg_breached"][orig_i]
            ref_b = int(bh_assign[rank_s])
            p_top = pleist_tops[ref_b]
            if breached == 1:
                toe = round(p_top + float(rng.uniform(1.35, 5.45)), 2)
                clay_m = round(float(rng.uniform(0.85, 3.85)), 2)
            else:
                toe = round(p_top - float(rng.uniform(1.35, 5.65)), 2)
                clay_m = round(float(rng.uniform(2.65, 7.85)), 2)
            seg_rows.append([f"SEG-{c[:4]}-{rank_s + 1:02d}", c, round(seg_len, 2), toe, clay_m, bh_ids[ref_b]])

        d1_by_ts, d3_by_ts = {}, {}
        comp_d2, comp_d2b = [], []

        # PART A: 6 Winter Gale Episodes (STORM_EPISODE) strictly calendar-locked to M2 tide & synced across D3 + D1!
        for ep in world["s2_hist_storms"][c]:
            ep_id = ep["ep_id"]
            ep_dt0 = ep["dt0"]
            vol = 0.0
            raw_rises, q_sl_list, q_pmp_list = [], [], []
            for h_i in range(24):
                zt = float(ep["ext_tide"][h_i])
                qin = float(ep["inflow"][h_i])
                z_in = cp["norm_canal_nap_cm"] + vol / a_cm
                sluice_open = zt < cp["sluice_lock_nap_cm"]
                q_sl_cap = cp["q_sluice_m3s"] if sluice_open else 0.0
                if sluice_open and vol <= 1e-6 and qin <= q_sl_cap:
                    q_sl = min(q_sl_cap, max(0.4, qin))
                    q_pmp = 0.0
                else:
                    q_sl = min(q_sl_cap, max(0.0, qin + vol / 3600.0)) if sluice_open else 0.0
                    if (not sluice_open) or (qin > q_sl_cap):
                        q_cap_p = q_fn(max(0.0, zt - z_in))
                        q_pmp = min(q_cap_p, max(0.0, qin - q_sl + vol / 3600.0))
                    else:
                        q_pmp = 0.0
                vol = max(0.0, vol + 3600.0 * (qin - q_sl - q_pmp))
                raw_rises.append(vol / a_cm)
                q_sl_list.append(q_sl)
                q_pmp_list.append(q_pmp)
            scale_obs = ep["obs_rise_cm"] / max(0.1, max(raw_rises))
            wind_val = 14.5 + float(rng.normal(0.0, 1.8))
            for h_i in range(24):
                ts = ep_dt0 + dt.timedelta(hours=h_i)
                zt = round(float(ep["ext_tide"][h_i]), 1)
                if abs(zt) < 0.05:
                    zt = 0.0
                qin = round(float(ep["inflow"][h_i]), 2)
                z_in = round(cp["norm_canal_nap_cm"] + raw_rises[h_i] * scale_obs, 2)
                q_sl = round(max(0.0, q_sl_list[h_i] + (float(rng.normal(0.0, 0.16)) if q_sl_list[h_i] > 0.8 else 0.0)), 2)
                q_pmp_obs = round(max(0.2, q_pmp_list[h_i] + float(rng.normal(0.0, 0.25))), 2) if q_pmp_list[h_i] > 0.1 else 0.0
                d3_by_ts[ts] = (ts, c, cm["reach"], zt, z_in, qin, q_sl, q_pmp_obs, "STORM_EPISODE", ep_id)
                wind_t = 12.0 + 0.04 * max(0.0, zt - norm_riv)
                wind_val = 0.85 * wind_val + 0.15 * wind_t + float(rng.normal(0.0, 0.7))
                d1_by_ts[ts] = (cm["reach"], round(zt + float(rng.normal(0.0, 0.35)), 2), round(float(np.clip(wind_val, 5.0, 27.5)), 1))

        # PART B: Continuous Physical Forward Mass-Balance Storm Runs (from core.py) written synchronously to D3 + D1!
        for run in world["s2_scada"][c]["runs"]:
            wind_val = 10.0 + float(rng.normal(0.0, 1.4))
            for ts, zt, z_in, qin, qsl, qp, pstat in zip(
                run["ts"], run["ext_tide"], run["z_in"], run["inflow"], run["q_sl"], run["q_pmp"], run["status"]
            ):
                is_leg = ts.year < 2024
                cc = cm["leg_comp"] if is_leg else c
                sc = cm["leg_reach"] if is_leg else cm["reach"]
                zt_v = 0.0 if abs(float(zt)) < 0.05 else round(float(zt), 1)
                d3_by_ts[ts] = (ts, cc, sc, zt_v, round(float(z_in), 2), round(float(qin), 2), round(float(qsl), 2), round(float(qp), 2), pstat, "")
                wind_t = 9.5 + 0.042 * max(0.0, zt_v - norm_riv)
                wind_val = 0.85 * wind_val + 0.15 * wind_t + float(rng.normal(0.0, 0.65))
                d1_by_ts[ts] = (sc, round(zt_v + float(rng.normal(0.0, 0.35)), 2), round(float(np.clip(wind_val, 3.0, 27.0)), 1))

        # PART C: High-water Borehole (D2) + Chloride (D2b) Events locked strictly to M2 lunar tide clock!
        cl_data = world["s1_chloride"][c]
        ev_list = [("BH", i, float(bhs[0]["de"][i])) for i in range(cp["n_ev_bh"])] + [
            ("CL", i, float(cl_data["de"][i])) for i in range(cp["n_ev_cl"])
        ]
        ev_list.sort(key=lambda x: x[2], reverse=True)

        w_pool = list(rng.permutation(winter_starts))
        s_pool = list(rng.permutation(summer_starts))
        assigned_events = []
        for ev_kind, ev_idx, peak_de in ev_list:
            if peak_de >= 170.0 and w_pool:
                wh = int(w_pool.pop()) + lag_h + int(rng.integers(0, 5))
            elif s_pool:
                wh = int(s_pool.pop()) + lag_h + int(rng.integers(0, 5))
            elif w_pool:
                wh = int(w_pool.pop()) + lag_h + int(rng.integers(0, 5))
            else:
                wh = int(rng.integers(100, 41500))
            assigned_events.append((wh, ev_kind, ev_idx, peak_de))
        assigned_events.sort(key=lambda x: x[0])

        for win_start_hr, ev_kind, ev_idx, peak_de in assigned_events:
            win_dur = int(rng.integers(26, 35))
            while True:
                cand_ts = [base_start + dt.timedelta(hours=win_start_hr + h) for h in range(-6, win_dur + 6)]
                if all((t not in d1_by_ts) and (t not in d3_by_ts) and t <= dt.datetime(2026, 10, 28, 22, 0) for t in cand_ts):
                    break
                win_start_hr += 40
                if base_start + dt.timedelta(hours=win_start_hr + win_dur) > dt.datetime(2026, 10, 28, 20, 0):
                    win_start_hr = int(rng.integers(120, 38000))

            mid_range = range(win_dur // 2 - 6, win_dur // 2 + 7)
            peak_local = max(mid_range, key=lambda ho: core.astro_tide(base_start + dt.timedelta(hours=win_start_hr + ho), lag_h))
            astro_pk = core.astro_tide(base_start + dt.timedelta(hours=win_start_hr + peak_local), lag_h)
            peak_setup = max(8.0, peak_de - astro_pk)
            wind_mean = 7.0 + 0.048 * peak_de
            wind_val = wind_mean + float(rng.normal(0.0, 1.4))

            for h_off in range(win_dur):
                ts = base_start + dt.timedelta(hours=win_start_hr + h_off)
                is_leg = ts.year < 2024
                st_code = cm["leg_reach"] if is_leg else cm["reach"]
                env = float(np.exp(-0.5 * ((h_off - peak_local) / 6.6) ** 2))
                astro = core.astro_tide(ts, lag_h, amp=68.0)
                if h_off == peak_local:
                    stage = round(norm_riv + peak_de, 2)
                else:
                    raw_s = norm_riv + peak_setup * env + astro + float(rng.normal(0.0, 1.15))
                    stage = round(min(norm_riv + peak_de - 0.8, raw_s), 2)
                wind_target = 5.2 + (wind_mean - 5.2) * env
                wind_val = 0.86 * wind_val + 0.14 * wind_target + float(rng.normal(0.0, 0.72))
                wind_out = round(float(np.clip(wind_val, 2.0, 26.8)), 1)
                d1_by_ts[ts] = (st_code, stage, wind_out)

                if h_off == peak_local and ev_kind == "BH":
                    comp_code = cm["leg_comp"] if is_leg else c
                    for bh in bhs:
                        dh_val = float(bh["dh"][ev_idx])
                        comp_d2.append((
                            ts, bh["borehole_id"], comp_code, st_code,
                            bh["screen_el_m_nap"], bh["pleist_top_m_nap"], bh["lithology"],
                            bh["base_head_nap_cm"], round(bh["base_head_nap_cm"] + dh_val, 2),
                        ))
                elif h_off == peak_local and ev_kind == "CL":
                    comp_code = cm["leg_comp"] if is_leg else c
                    cl_val = round(core.CL_FRESH_MGL + float(cl_data["cl_spike"][ev_idx]), 1)
                    ec_val = round(285.0 + 3.05 * cl_val + float(rng.normal(0.0, 28.0)), 0)
                    comp_d2b.append((ts, comp_code, st_code, "HIGH_WATER", cl_val, int(max(180, ec_val))))

        # PART D: Organic Non-Uniform STANDBY Tidal Blocks with calendar-locked M2 tide & TRUE physical canal mass balance!
        target_standby_hrs = int(rng.integers(2750, 3250))
        added_standby = 0
        cand_dt = dt.datetime(2022, 1, 6, int(rng.integers(0, 12)), 0)
        while added_standby < target_standby_hrs:
            blk_len = int(rng.integers(20, 31))
            if added_standby + blk_len > target_standby_hrs:
                blk_len = max(12, target_standby_hrs - added_standby)
            tries, placed = 0, False
            while tries < 25:
                buf_ts = [cand_dt + dt.timedelta(hours=h) for h in range(-6, blk_len + 6)]
                if all((t not in d3_by_ts) and (t not in d1_by_ts) and t <= dt.datetime(2026, 10, 28, 22, 0) for t in buf_ts):
                    placed = True
                    break
                cand_dt += dt.timedelta(days=1)
                if cand_dt > dt.datetime(2026, 10, 25, 0, 0):
                    cand_dt = dt.datetime(2022, 1, 8, int(rng.integers(0, 24)), 0)
                tries += 1
            if not placed:
                cand_dt = dt.datetime(2022, 1, 10, 0, 0) + dt.timedelta(hours=int(rng.integers(0, 40000)))
                continue

            vol = float(rng.uniform(0.0, 0.8) * a_cm)
            for h_i in range(blk_len):
                ts = cand_dt + dt.timedelta(hours=h_i)
                zt = round(norm_riv + core.astro_tide(ts, lag_h, amp=68.0) + float(rng.normal(0.0, 1.8)), 1)
                if abs(zt) < 0.05:
                    zt = 0.0
                qin = round(float(rng.uniform(1.4, 3.8)), 2)
                z_in = cp["norm_canal_nap_cm"] + vol / a_cm
                if zt < cp["sluice_lock_nap_cm"]:
                    head_grav = max(1.0, z_in - zt)
                    q_cap_h = cp["q_sluice_m3s"] * min(1.0, float(np.sqrt(head_grav / 24.0)))
                    q_sl_phys = min(q_cap_h, max(0.0, qin + vol / 3600.0))
                    q_sl_obs = round(max(0.0, q_sl_phys + (float(rng.normal(0.0, 0.12)) if q_sl_phys > 1.0 else 0.0)), 2)
                else:
                    q_sl_phys = 0.0
                    q_sl_obs = 0.0
                is_leg = ts.year < 2024
                cc = cm["leg_comp"] if is_leg else c
                sc = cm["leg_reach"] if is_leg else cm["reach"]
                d3_by_ts[ts] = (ts, cc, sc, zt, round(z_in, 2), qin, q_sl_obs, 0.0, "STANDBY", "")
                vol = max(0.0, vol + 3600.0 * (qin - q_sl_phys))

            added_standby += blk_len
            cand_dt += dt.timedelta(days=int(rng.integers(9, 17)), hours=int(rng.integers(-5, 6)))
            if cand_dt > dt.datetime(2026, 10, 25, 0, 0):
                cand_dt = dt.datetime(2022, 1, 9, int(rng.integers(0, 24)), 0) + dt.timedelta(days=int(rng.integers(0, 12)))

        # PART E: Routine Daytime Gauge Checks + Baseline Chloride Samples strictly locked to M2 lunar tide!
        n_routine = int(rng.integers(430, 520))
        routine_ts = []
        day_cur = dt.date(2022, 1, 6)
        while len(routine_ts) < n_routine:
            hr_pick = int(rng.integers(8, 17))
            ts_c = dt.datetime(day_cur.year, day_cur.month, day_cur.day, hr_pick, 0)
            buf_r = [ts_c + dt.timedelta(hours=h) for h in range(-4, 5)]
            if all((t not in d1_by_ts) and (t not in d3_by_ts) for t in buf_r) and day_cur <= dt.date(2026, 10, 27):
                routine_ts.append(ts_c)
            day_cur += dt.timedelta(days=int(rng.integers(2, 5)))
            if day_cur > dt.date(2026, 10, 27):
                day_cur = dt.date(2022, 1, 7) + dt.timedelta(days=int(rng.integers(0, 5)))

        n_base_cl = cp["n_ev_cl"] + int(rng.integers(-2, 3))
        base_pick = set(np.linspace(0, len(routine_ts) - 1, max(35, n_base_cl), dtype=int).tolist())
        for idx_r, ts in enumerate(routine_ts):
            is_leg = ts.year < 2024
            st_code = cm["leg_reach"] if is_leg else cm["reach"]
            stage = round(norm_riv + core.astro_tide(ts, lag_h, amp=68.0) + float(rng.normal(0.0, 5.5)), 2)
            if abs(stage) < 0.005:
                stage = 0.0
            wind_out = round(float(rng.uniform(2.5, 8.8)), 1)
            d1_by_ts[ts] = (st_code, stage, wind_out)
            if idx_r in base_pick:
                comp_code = cm["leg_comp"] if is_leg else c
                cl_b = round(max(45.0, core.CL_FRESH_MGL + float(rng.normal(0.0, 12.0))), 1)
                ec_b = round(285.0 + 3.05 * cl_b + float(rng.normal(0.0, 22.0)), 0)
                comp_d2b.append((ts, comp_code, st_code, "BASELINE", cl_b, int(max(180, ec_b))))

        for ts in sorted(d1_by_ts.keys()):
            st_c, stg, wnd = d1_by_ts[ts]
            d1_rows_all.append((ts, st_c, stg, wnd))
        comp_d2.sort(key=lambda r: (r[0], r[1]))
        comp_d2b.sort(key=lambda r: r[0])
        d2_rows_all.extend(comp_d2)
        d2b_rows_all.extend(comp_d2b)
        for ts in sorted(d3_by_ts.keys()):
            d3_rows_all.append(d3_by_ts[ts])

    d1_rows = [[f"RG-{i + 1:06d}", r[1], _fmt_dt(r[0]), f"{r[2]:.2f}", f"{r[3]:.1f}"] for i, r in enumerate(d1_rows_all)]
    d2_rows = [
        [f"PZ-{i + 1:05d}", r[1], r[2], r[3], _fmt_dt(r[0]), r[4], r[5], r[6], r[7], r[8]]
        for i, r in enumerate(d2_rows_all)
    ]
    d2b_rows = [
        [f"WQ-{i + 1:05d}", r[1], r[2], _fmt_dt(r[0]), r[3], r[4], r[5]]
        for i, r in enumerate(d2b_rows_all)
    ]
    d3_rows = [
        [
            f"SC-{i + 1:06d}", r[1], r[2], _fmt_dt(r[0]),
            f"{(0.0 if abs(r[3]) < 0.05 else r[3]):.1f}",
            f"{r[4]:.2f}", f"{r[5]:.2f}", f"{r[6]:.2f}", f"{r[7]:.2f}", r[8], r[9],
        ]
        for i, r in enumerate(d3_rows_all)
    ]

    _write_csv(
        os.path.join(TARGET_DIR, "estuary_river_gauge_hydrographs_2022_2026.csv"),
        ["reading_id", "station_code", "observation_datetime", "river_stage_nap_cm", "wind_speed_ms"],
        d1_rows,
    )
    _write_csv(
        os.path.join(TARGET_DIR, "borehole_piezometer_stratigraphy_2022_2026.csv"),
        [
            "piezo_obs_id", "borehole_id", "compartment_code", "station_code",
            "observation_datetime", "screen_elevation_m_nap", "pleistocene_top_m_nap",
            "lithology_code", "baseline_head_nap_cm", "piezo_head_nap_cm",
        ],
        d2_rows,
    )
    _write_csv(
        os.path.join(TARGET_DIR, "ditch_salinity_conductivity_2022_2026.tsv"),
        [
            "sample_id", "compartment_code", "station_code", "sample_datetime",
            "sampling_regime", "chloride_mgl", "conductivity_us_cm",
        ],
        d2b_rows,
        delimiter="\t",
    )
    _write_csv(
        os.path.join(TARGET_DIR, "hourly_sluice_pump_scada_2022_2026.csv"),
        [
            "scada_id", "compartment_code", "station_code", "timestamp_local",
            "ext_tide_nap_cm", "inner_canal_nap_cm", "inflow_runoff_m3s",
            "sluice_discharge_m3s", "pump_discharge_m3s", "pump_status", "storm_episode_id",
        ],
        d3_rows,
    )

    # D4: civil_works_closeout_ledger_2023_2026.csv
    contractors = [
        "Van Oord Waterbouw BV", "Boskalis Nederland", "Heijmans Infra",
        "Dura Vermeer Kustwerken", "VolkerWessels Waterbouw", "Strukton Civiel",
    ]
    contractor_probs = [0.23, 0.21, 0.17, 0.15, 0.13, 0.11]

    d4_raw = []
    for rec in world["s3_contracts"]:
        comp = ASSET_ORDER[int(rng.integers(0, len(ASSET_ORDER)))]
        cm = COMP_META[comp]
        fu_days = int(round(rec["avail_fu"]))
        planned_dt = EXTRACT_DATE - dt.timedelta(days=fu_days)
        comp_code = cm["leg_comp"] if planned_dt.year < 2024 else comp
        if rec["event"] == 1:
            status = "COMMISSIONED"
            act_dt = min(EXTRACT_DATE, planned_dt + dt.timedelta(days=int(round(rec["obs_t"]))))
            act_str = _fmt_date(act_dt)
        else:
            status = "IN_PROGRESS"
            act_str = ""
        contractor = str(rng.choice(contractors, p=contractor_probs))
        val_eur = int(round(rng.uniform(4.5e5, 2.35e6), -3))
        d4_raw.append((planned_dt, comp_code, rec["work_class"], rec["permit_regime"], contractor, _fmt_date(planned_dt), status, act_str, val_eur))

    d4_raw.sort(key=lambda r: (r[0], r[1]))
    yr_seq = {}
    d4_rows = []
    for r in d4_raw:
        yr = r[0].year
        yr_seq[yr] = yr_seq.get(yr, 0) + 1
        cid = f"CW-{yr}-{yr_seq[yr]:03d}"
        d4_rows.append([cid, r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8]])

    _write_csv(
        os.path.join(TARGET_DIR, "civil_works_closeout_ledger_2023_2026.csv"),
        [
            "contract_id", "compartment_code", "work_class", "permit_regime",
            "contractor_name", "planned_completion_date", "contract_status",
            "commission_date", "contract_value_eur",
        ],
        d4_rows,
    )

    # D5a: capital_works_schedule_2026_2027.csv
    d5_rows = []
    p_seq = 1
    for c in ASSET_ORDER:
        cp = core.COMP_PARAMS[c]
        for j_i, (wc, pr, g_cm, sl_d) in enumerate(cp["projects"]):
            plan_dt = DEADLINE_DATE - dt.timedelta(days=int(sl_d))
            d5_rows.append([
                f"CAP-2027-{p_seq:02d}", c, wc, pr, ACTIVE_TITLES[c][j_i],
                "ACTIVE", plan_dt.strftime("%Y-%m-%d"), round(float(g_cm), 1),
                int(round(rng.uniform(1.25e6, 3.85e6), -3)),
            ])
            p_seq += 1
    d5_rows.extend(SUPERSEDED_PROJECTS)
    _write_csv(
        os.path.join(TARGET_DIR, "capital_works_schedule_2026_2027.csv"),
        [
            "project_id", "compartment_code", "work_class", "permit_regime",
            "project_title", "schedule_status", "planned_completion_date",
            "certified_freeboard_gain_cm", "approved_budget_eur",
        ],
        d5_rows,
    )

    # D5b: storm_design_hydrograph_72h.csv
    d5b_rows = []
    for c in ASSET_ORDER:
        cp = core.COMP_PARAMS[c]
        hrs, ext_t, q_in = core.design_hydrograph_72h(cp)
        for h_i in range(72):
            d5b_rows.append([c, COMP_META[c]["reach"], int(hrs[h_i]), round(float(ext_t[h_i]), 1), round(float(q_in[h_i]), 2)])
    _write_csv(
        os.path.join(TARGET_DIR, "storm_design_hydrograph_72h.csv"),
        ["compartment_code", "station_code", "design_hour", "ext_tide_nap_cm", "inflow_runoff_m3s"],
        d5b_rows,
    )

    # D6: polder_hydraulic_asset_register.xlsx
    wb = Workbook()
    ws1 = wb.active
    ws1.title = "Compartment_Assets"
    h1 = [
        "compartment_code", "compartment_name", "station_code", "register_status",
        "crest_nap_cm", "design_datum_nap_cm", "normal_river_datum_nap_cm",
        "design_surge_excess_cm", "open_water_area_ha", "norm_canal_nap_cm",
        "sluice_lockout_nap_cm", "sluice_rated_m3s", "pump_rated_m3s", "pump_nominal_head_cm",
    ]
    ws1.append(h1)
    for c in ASSET_ORDER:
        cp = core.COMP_PARAMS[c]
        cm = COMP_META[c]
        ws1.append([
            c, cm["name"], cm["reach"], "ACTIVE",
            cp["crest_nap_cm"], cp["design_datum_nap_cm"], cp["norm_riv_nap_cm"],
            cp["design_surge_excess_cm"], cp["area_ha"], cp["norm_canal_nap_cm"],
            cp["sluice_lock_nap_cm"], cp["q_sluice_m3s"], cp["q_pump_rated_m3s"], cp["h_nom_cm"],
        ])
    for c_d, delta_cr, delta_ar in [("BIES-RIV", 14.0, 20.0), ("ALBL-NOORD", 18.0, 25.0), ("KRIM-OOST", 15.0, 35.0), ("PUTT-MIDD", 14.0, 22.0)]:
        cp = core.COMP_PARAMS[c_d]
        cm = COMP_META[c_d]
        ws1.append([
            c_d, cm["name"], cm["reach"], "DRAFT_2026",
            cp["crest_nap_cm"] + delta_cr, cp["design_datum_nap_cm"], cp["norm_riv_nap_cm"],
            cp["design_surge_excess_cm"], cp["area_ha"] + delta_ar, cp["norm_canal_nap_cm"],
            cp["sluice_lock_nap_cm"], cp["q_sluice_m3s"], cp["q_pump_rated_m3s"], cp["h_nom_cm"],
        ])
    _style_header(ws1, len(h1))

    ws2 = wb.create_sheet("Perimeter_Dike_Segments")
    h2 = ["segment_id", "compartment_code", "segment_length_km", "sheet_pile_toe_m_nap", "clay_blanket_thickness_m", "nearest_borehole_id"]
    ws2.append(h2)
    for r in seg_rows:
        ws2.append(r)
    _style_header(ws2, len(h2))

    ws3 = wb.create_sheet("Gauge_Code_Crosswalk")
    h3 = ["legacy_station_code", "canonical_station_code", "legacy_compartment_code", "canonical_compartment_code", "cutover_date"]
    ws3.append(h3)
    for c in ASSET_ORDER:
        cm = COMP_META[c]
        ws3.append([cm["leg_reach"], cm["reach"], cm["leg_comp"], c, "2024-01-01"])
    _style_header(ws3, len(h3))

    for ws in (ws1, ws2, ws3):
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 30)

    xlsx_path = os.path.join(TARGET_DIR, "polder_hydraulic_asset_register.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, "Anouk Vermeer", "Pieter van Dijk",
        "2026-10-18T08:15:00Z", "2026-10-29T13:20:00Z",
        excel=True, company="Rijn-Maas Waterschap",
    )

    # 3 Unlabelled Distractors (with realistic seasonal July-August peak in recreational lock traffic!)
    lock_rows = []
    locks = ["SLUIS-KINDERDIJK", "SLUIS-SCHOONHOVEN", "SLUIS-MIDDELHARNIS", "SLUIS-HELLEVOET"]
    # Realistic seasonal pleasure-craft baseline by month (peaks cleanly in Jul-Aug!)
    month_scale = {1: 65, 2: 80, 3: 180, 4: 680, 5: 1240, 6: 1920, 7: 2680, 8: 2540, 9: 1180, 10: 360}
    for m_i in range(1, 11):
        for lk in locks:
            pleasure = int(round(month_scale[m_i] * rng.uniform(0.82, 1.18)))
            comm = int(rng.integers(95, 235))
            lock_rows.append([f"2026-{m_i:02d}", lk, pleasure, comm, round(float(rng.uniform(4.2, 8.9)), 1)])
    _write_csv(
        os.path.join(TARGET_DIR, "recreational_lock_passages_2026.csv"),
        ["month_ym", "navigation_lock", "pleasure_craft_passages", "commercial_barge_passages", "avg_lockage_minutes"],
        lock_rows,
    )

    mow_rows = []
    for c in ASSET_ORDER:
        dt_cur = dt.date(2026, 4, int(rng.integers(3, 14)))
        n_mow_max = int(rng.integers(9, 15))
        for insp_i in range(1, n_mow_max + 1):
            if dt_cur > dt.date(2026, 10, 24):
                break
            th = round(float(rng.uniform(6.2, 15.6)), 1)
            grade = "RE_MOW" if th > 13.5 else "PASS"
            clover = round(float(rng.uniform(18.0, 36.5)), 1)
            mow_rows.append([f"MOW-2026-{c[:4]}-{insp_i:02d}", c, dt_cur.strftime("%Y-%m-%d"), th, grade, clover])
            dt_cur += dt.timedelta(days=int(rng.integers(12, 22)))
    _write_csv(
        os.path.join(TARGET_DIR, "dike_grass_mowing_inspection_2026.csv"),
        ["inspection_id", "compartment_code", "inspection_date", "turf_height_cm", "turf_grade", "clover_cover_pct"],
        mow_rows,
    )

    crop_by_comp = {
        "ALBL-NOORD": ["dairy_pasture", "silage_maize"],
        "KRIM-OOST": ["dairy_pasture", "reed_meadow"],
        "PUTT-MIDD": ["arable_potatoes", "winter_wheat", "sugar_beet"],
        "BIES-RIV": ["arable_potatoes", "orchard_pears", "winter_wheat"],
        "SCHI-DOCK": ["greenhouse_horticulture", "nursery_ornamentals"],
        "VOOR-WEST": ["greenhouse_horticulture", "arable_potatoes", "onion_bulbs"],
        "HOEK-ZUID": ["arable_potatoes", "sugar_beet", "orchard_pears"],
    }
    irr_comps = rng.choice(ASSET_ORDER, size=37, replace=True)
    irr_data = {
        "water_board": "Rijn-Maas Waterschap",
        "season": "Summer 2026 Agricultural Intake Permits",
        "compiled_by": "Willem Mulder",
        "compiled_date": "2026-10-15",
        "permits": [
            {
                "permit_id": f"IRR-2026-{i:03d}", "compartment_code": str(c_p),
                "crop_type": str(rng.choice(crop_by_comp[str(c_p)])),
                "authorized_m3_per_day": int(rng.integers(180, 920)),
                "summer_abstraction_days": int(rng.integers(24, 78)),
            }
            for i, c_p in enumerate(irr_comps, start=1)
        ],
    }
    with open(os.path.join(TARGET_DIR, "agricultural_irrigation_permits_2026.json"), "w", encoding="utf-8") as f:
        json.dump(irr_data, f, indent=2)

    print(
        f"Generated ag_task9 Pass 4 pack: D1={len(d1_rows)}, D2={len(d2_rows)}, D2b={len(d2b_rows)}, "
        f"D3={len(d3_rows)}, D4={len(d4_rows)}, D5a={len(d5_rows)}, D5b={len(d5b_rows)}, D6=3 tabs ({len(seg_rows)} segs) + 3 distractors."
    )


if __name__ == "__main__":
    generate_pack()
