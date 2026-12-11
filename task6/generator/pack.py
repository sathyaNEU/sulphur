#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 13): Deterministic tabular pack generator for
Boreal Intermodal Freight Corp. (BIF, Canada, CAD, seed 61301).

Generates 11 tabular files under task6/target/ (complementing the 2 narrative documents from docs.py):
  1. terminal_code_crosswalk.csv
  2. terminal_operating_plan_2027.xlsx (APPROVED_2027 + superseded DRAFT_2026; postprocessed)
  3. import_container_dwell_2024_2026.csv (42,000 clean + 312 exact dups; Q1 2024 legacy codes)
  4. priority_lane_activations_2024_2026.csv (mid-stay + Day-0 activation event timestamps)
  5. yard_turnaround_events_2024_2026.csv (42,000 clean + 286 exact dups; Q1 2024 legacy codes)
  6. shipper_service_agreements_2024_2026.csv (4,200 contract-year agreements; balanced ~+3% comp)
  7. terminal_gate_volumes_2024_2026.csv (23,016 clean + 194 exact dups; long daily x window, no fee col)
  8. gate_surcharge_tariffs_2024_2026.csv (effective-dated tariff schedules across 2024-2026)
  9. cn_cpkc_locomotive_diesel_index_2024_2026.csv (unlabelled distractor 1)
 10. provincial_drayage_bridge_tolls_2024_2026.csv (unlabelled distractor 2)
 11. terminal_winter_snow_removal_ledger_2024_2026.xlsx (unlabelled distractor 3; postprocessed)

Zero synthetic/planted/decoy tokens, non-constant ID increments (H37), all historical dates <= 2026-12-31.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core             # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD      # noqa: E402

F = WD.FILES
TERMINALS = WD.TERMINALS
META = WD.TERMINAL_META
START_DATE = dt.date(2024, 1, 1)


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)


def _style_sheet(ws):
    fill = PatternFill("solid", fgColor="1E3A5F")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in ws[1]:
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"
    for col in ws.columns:
        letter = col[0].column_letter
        mx = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[letter].width = min(max(mx + 3, 12), 34)


def _maybe_legacy(g, iso_date):
    if iso_date <= "2024-03-31":
        return META[g]["legacy"]
    return g


def _make_ids(prefix, n, rng, start=100140):
    steps = rng.integers(1, 8, size=n)
    nums = start + np.cumsum(steps)
    return [f"{prefix}-{int(v):07d}" for v in nums]


def write_crosswalk(target_dir):
    rows = []
    for g in TERMINALS:
        m = META[g]
        rows.append([
            m["legacy"], g, m["name"], m["province"], m["corridor"],
            m["rail_partner"], m["annual_lifts_k"],
        ])
    _write_csv(
        os.path.join(target_dir, F["crosswalk"]),
        ["legacy_q1_2024_code", "terminal_code", "terminal_name", "province",
         "freight_corridor", "rail_partner", "baseline_annual_lifts_k"],
        rows,
    )


def write_operating_plan_xlsx(target_dir):
    wb = openpyxl.Workbook()
    ws_app = wb.active
    ws_app.title = "APPROVED_2027"
    ws_drf = wb.create_sheet("DRAFT_2026")

    headers = [
        "terminal_code", "terminal_name", "province", "crew_weeks_required",
        "wave1_national_cap_weeks", "window_compression_2027_pct",
        "share_express_reefer_2027", "share_standard_domestic_2027", "share_heavy_bulk_2027",
        "base_fee_peak_day_cad", "base_fee_evening_cad", "base_fee_overnight_cad",
        "plan_fee_peak_day_2027_cad", "plan_fee_evening_2027_cad", "plan_fee_overnight_2027_cad",
        "s1_weight_cad_k", "s2_crane_rate_cad_per_hr", "s3_margin_loss_cad_per_teu",
    ]
    ws_app.append(headers)
    ws_drf.append(headers)

    for g in TERMINALS:
        m = META[g]
        p2 = core.S2_PARAMS[g]
        p3 = core.S3_PARAMS[g]
        ws_app.append([
            g, m["name"], m["province"], m["crew_weeks"], WD.WAVE1_CAP_WEEKS,
            float(p2["comp_2027"]),
            float(p2["mix_2027"][0]), float(p2["mix_2027"][1]), float(p2["mix_2027"][2]),
            float(p3["base_fee"][0]), float(p3["base_fee"][1]), float(p3["base_fee"][2]),
            float(p3["plan_fee"][0]), float(p3["plan_fee"][1]), float(p3["plan_fee"][2]),
            WD.W1, WD.S2_RATE_CAD_PER_HR, WD.S3_MARGIN_CAD_PER_TEU,
        ])
        ws_drf.append([
            g, m["name"], m["province"], m["crew_weeks"], WD.WAVE1_CAP_WEEKS,
            float(m["draft_comp_2027"]),
            float(m["draft_mix_2027"][0]), float(m["draft_mix_2027"][1]), float(m["draft_mix_2027"][2]),
            float(p3["base_fee"][0]), float(p3["base_fee"][1]), float(p3["base_fee"][2]),
            float(m["draft_plan_fee"][0]), float(m["draft_plan_fee"][1]), float(m["draft_plan_fee"][2]),
            WD.W1, WD.S2_RATE_CAD_PER_HR, WD.S3_MARGIN_CAD_PER_TEU,
        ])

    for ws in (ws_app, ws_drf):
        _style_sheet(ws)

    out_path = os.path.join(target_dir, F["plan_xlsx"])
    wb.save(out_path)
    creator, last_by, created, modified = WD.XLSX_STAMPS[F["plan_xlsx"]]
    PP.normalize_ooxml(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Boreal Intermodal Freight Corp. 2027 Terminal Operating Plan",
        excel=True,
        company=WD.ORG,
    )


def write_step1_csvs(target_dir, s1_data):
    rng = np.random.default_rng(WD.SEED + 101)
    total_clean = len(TERMINALS) * core.S1_N_SPELLS
    spell_ids = _make_ids("BIF-SPL", total_clean, rng, start=410200)
    act_rng = np.random.default_rng(WD.SEED + 102)

    dwell_rows = []
    act_rows = []
    channels = ("EDI_BROKER_UPGRADE", "RAIL_DESK_DISPATCH", "PORT_PORTAL_REQUEST")
    pos = 0
    act_seq = 800120

    def _insert_delayed_dups(rows_sorted, dup_indices, rng_loc, min_lag=12, max_lag=90):
        """Insert exact duplicate EDI retransmission rows at realistic delayed batch offsets."""
        out_rows = list(rows_sorted)
        inserts = []
        n0 = len(out_rows)
        for k in sorted(dup_indices):
            lag = int(rng_loc.integers(min_lag, max_lag))
            pos_ins = min(n0, int(k) + lag)
            inserts.append((pos_ins, list(rows_sorted[k])))
        for offset, (pos_ins, dup_row) in enumerate(sorted(inserts, key=lambda x: x[0])):
            out_rows.insert(pos_ins + offset, dup_row)
        return out_rows

    for g in TERMINALS:
        d = s1_data[g]
        N = len(d["year"])
        for j in range(N):
            yr = int(d["year"][j])
            is_leap = (yr == 2024)
            dh = float(d["dwell_hrs"][j])
            is_winter = int(round(float(d["w4"][j]))) == 1
            if is_winter:
                # Jan 1..Mar 31 (days 0..90/89) or Dec 1..Dec 30 (capped in 2026 so exit_ts <= 2026-12-31 23:55)
                q1_end = 91 if is_leap else 90
                dec_start = 335 if is_leap else 334
                yr_end = dt.datetime(yr, 12, 31, 23, 55, 0)
                latest_dis = yr_end - dt.timedelta(seconds=int(round(dh * 3600.0)) + 3600)
                dec_end = min(366 if is_leap else 365, (latest_dis.date() - dt.date(yr, 1, 1)).days + 1)
                win_days = list(range(0, q1_end)) + list(range(dec_start, max(dec_start + 1, dec_end)))
                doy = int(win_days[int(rng.integers(0, len(win_days)))])
            else:
                # Apr 1..Nov 30
                apr_start = 91 if is_leap else 90
                nov_end = 335 if is_leap else 334
                doy = int(rng.integers(apr_start, nov_end))
            hr0 = int(rng.integers(0, 24))
            mn0 = int(rng.integers(0, 60))
            sec0 = int(rng.integers(0, 60))
            dis_dt = dt.datetime(yr, 1, 1, hr0, mn0, sec0) + dt.timedelta(days=doy)
            if yr == 2026:
                cap_dt = dt.datetime(2026, 12, 31, 23, 55, 0) - dt.timedelta(seconds=int(round(dh * 3600.0)))
                if dis_dt > cap_dt:
                    dis_dt = cap_dt - dt.timedelta(minutes=int(rng.integers(1, 180)))
            ex_dt = dis_dt + dt.timedelta(seconds=int(round(dh * 3600.0)))
            iso_d = dis_dt.strftime("%Y-%m-%d")
            tcode = _maybe_legacy(g, iso_d)
            sid = spell_ids[pos]
            pos += 1

            ah = float(d["act_hrs"][j])
            is_act = not np.isnan(ah)
            final_lane = "PRIORITY_LANE" if is_act else "STANDARD"
            out_lbl = WD.OUTCOME_LABELS[int(d["outcome"][j])]
            crisk = WD.CUSTOMS_RISK_BASE + WD.CUSTOMS_RISK_SCALE * float(d["w1"][j])
            vdel = WD.VESSEL_DELAY_BASE_HRS + WD.VESSEL_DELAY_SCALE_HRS * float(d["w2"][j])
            reefer = "REEFER" if int(round(float(d["w3"][j]))) == 1 else "DRY"
            wqtr = "WINTER" if is_winter else "NON_WINTER"
            pen = float(d["penalty"][j])

            dwell_rows.append([
                sid, tcode, dis_dt.strftime("%Y-%m-%d %H:%M:%S"),
                ex_dt.strftime("%Y-%m-%d %H:%M:%S"),
                f"{dh:.4f}", final_lane, out_lbl, f"{pen:.2f}",
                f"{crisk:.4f}", f"{vdel:.4f}", reefer, wqtr,
            ])

            if is_act:
                act_seq += int(act_rng.integers(1, 7))
                aid = f"BIF-ACT-{act_seq:07d}"
                act_dt = dis_dt + dt.timedelta(seconds=int(round(ah * 3600.0)))
                ch = channels[int(act_rng.integers(0, len(channels)))]
                act_rows.append([
                    aid, sid, tcode, act_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    f"{ah:.4f}", ch,
                ])

    # Sort clean rows chronologically, then inject 312 exact duplicate EDI retransmission rows at realistic replay lags
    dwell_rows.sort(key=lambda r: (r[2], r[0]))
    dup_idx = rng.choice(len(dwell_rows), size=312, replace=False)
    dwell_rows = _insert_delayed_dups(dwell_rows, dup_idx, rng, min_lag=14, max_lag=95)
    act_rows.sort(key=lambda r: (r[3], r[0]))

    _write_csv(
        os.path.join(target_dir, F["dwell_csv"]),
        ["spell_id", "terminal_code", "discharge_ts", "exit_ts", "dwell_hours",
         "final_lane", "exit_outcome", "penalty_cad", "customs_risk_score",
         "vessel_delay_hrs", "container_equipment", "operating_season"],
        dwell_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["activations_csv"]),
        ["activation_id", "spell_id", "terminal_code", "activated_ts",
         "hours_since_discharge", "activation_channel"],
        act_rows,
    )


def write_step2_csvs(target_dir, s2_data):
    rng = np.random.default_rng(WD.SEED + 201)
    agr_rows = []
    ev_rows = []
    tiers = ("TIER_A_ANCHOR", "TIER_B_REGIONAL", "TIER_C_SPOT_ANNUAL")

    agr_seq = 210050
    ev_seq = 610040
    for g in TERMINALS:
        d = s2_data[g]
        M = len(d["agr_yr"])
        agr_id_map = []
        for a in range(M):
            agr_seq += int(rng.integers(1, 6))
            aid = f"BIF-AGR-{agr_seq:06d}"
            agr_id_map.append(aid)
            yr = int(d["agr_yr"][a])
            cls_lbl = WD.SHIPPER_CLASSES[int(d["agr_cls"][a])]
            comp = float(d["agr_comp"][a])
            tier = tiers[int(rng.integers(0, len(tiers)))]
            agr_rows.append([aid, g, yr, cls_lbl, f"{comp:.4f}", tier])

        # Align calendar event_date within each year to Canadian seasonal temperature curve
        # without altering w1 (air_celsius), w2, Y, agreement_id, or year.
        E = len(d["Y"])
        ev_dates = [""] * E
        for yr in (2024, 2025, 2026):
            n_yr_days = 366 if yr == 2024 else 365
            valid_days = []
            for dy in range(n_yr_days):
                cd = dt.date(yr, 1, 1) + dt.timedelta(days=dy)
                if (cd.month, cd.day) not in ((1, 1), (12, 25), (12, 26)):
                    seas_score = float(np.cos(2.0 * np.pi * (dy - 200.0) / 365.25))
                    valid_days.append((seas_score, cd.isoformat()))
            valid_days.sort(key=lambda x: x[0])
            yr_idx = np.flatnonzero(d["year"] == yr)
            noisy_temp = d["w1"][yr_idx] + rng.normal(0.0, 0.32, len(yr_idx))
            order = np.argsort(noisy_temp)
            n_valid = len(valid_days)
            for rank_pos, loc_i in enumerate(order):
                day_slot = int(min(n_valid - 1, np.floor((rank_pos + 0.5) * n_valid / len(order))))
                ev_dates[int(yr_idx[loc_i])] = valid_days[day_slot][1]

        for j in range(E):
            ev_seq += int(rng.integers(1, 7))
            eid = f"BIF-TRN-{ev_seq:07d}"
            aid = agr_id_map[int(d["ev_agr"][j])]
            iso_d = ev_dates[j]
            tcode = _maybe_legacy(g, iso_d)
            cls_lbl = WD.SHIPPER_CLASSES[int(d["cls"][j])]
            temp_c = WD.AMBIENT_TEMP_BASE_C + WD.AMBIENT_TEMP_SCALE_C * float(d["w1"][j])
            util = WD.YARD_UTIL_BASE_PCT + WD.YARD_UTIL_SCALE_PCT * float(d["w2"][j])
            y_val = float(d["Y"][j])
            ev_rows.append([
                eid, aid, tcode, iso_d, cls_lbl,
                f"{temp_c:.4f}", f"{util:.4f}", f"{y_val:.3f}",
            ])

    # Sort clean rows chronologically, then inject 286 exact duplicate ingestion rows at realistic replay lags
    ev_rows.sort(key=lambda r: (r[3], r[0]))
    dup_idx = rng.choice(len(ev_rows), size=286, replace=False)
    inserts = []
    n0 = len(ev_rows)
    for k in sorted(dup_idx):
        pos_ins = min(n0, int(k) + int(rng.integers(10, 80)))
        inserts.append((pos_ins, list(ev_rows[k])))
    for offset, (pos_ins, dup_row) in enumerate(sorted(inserts, key=lambda x: x[0])):
        ev_rows.insert(pos_ins + offset, dup_row)

    _write_csv(
        os.path.join(target_dir, F["agreements_csv"]),
        ["agreement_id", "terminal_code", "contract_year", "shipper_class",
         "window_compression_pct", "contract_tier"],
        agr_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["turnaround_csv"]),
        ["turnaround_id", "agreement_id", "terminal_code", "event_date",
         "shipper_class", "air_celsius", "yard_util_pct", "rehandle_overrun_hrs_per_1k"],
        ev_rows,
    )


def write_step3_csvs(target_dir, s3_data):
    rng = np.random.default_rng(WD.SEED + 301)
    vol_rows = []
    tar_rows = []
    v_seq = 730110
    t_seq = 190020

    for g in TERMINALS:
        d = s3_data[g]
        fees = d["fees"]
        vol = d["vol"]
        # Compress contiguous tariff levels into exact effective-dated schedule rows
        for k, w_lbl in enumerate(WD.GATE_WINDOWS):
            start_i = 0
            while start_i < core.S3_DAYS:
                val = float(fees[start_i, k])
                end_i = start_i
                while end_i + 1 < core.S3_DAYS and abs(float(fees[end_i + 1, k]) - val) < 1e-9:
                    end_i += 1
                t_seq += int(rng.integers(1, 5))
                d_from = (START_DATE + dt.timedelta(days=start_i)).isoformat()
                d_to = (START_DATE + dt.timedelta(days=end_i)).isoformat()
                ref = f"TN-{d_from[:4]}-{g[:3]}-{t_seq % 997:03d}"
                tar_rows.append([
                    f"BIF-TRF-{t_seq:06d}", g, w_lbl, d_from, d_to, f"{val:.2f}", ref,
                ])
                start_i = end_i + 1

        # Long-format daily terminal x window gate volumes (NO fee column!)
        for di in range(core.S3_DAYS):
            iso_d = (START_DATE + dt.timedelta(days=di)).isoformat()
            tcode = _maybe_legacy(g, iso_d)
            rfi = WD.RAIL_FREIGHT_IDX_BASE + WD.RAIL_FREIGHT_IDX_SCALE * float(d["freight"][di])
            hol = "STAT_HOLIDAY" if int(round(float(d["holiday"][di]))) == 1 else "REGULAR"
            for k, w_lbl in enumerate(WD.GATE_WINDOWS):
                v_seq += int(rng.integers(1, 6))
                vol_rows.append([
                    f"BIF-GTE-{v_seq:07d}", tcode, iso_d, w_lbl,
                    f"{float(vol[di, k]):.3f}", f"{rfi:.4f}", hol,
                ])

    # Sort clean rows chronologically, then inject 194 exact duplicate rows at realistic replay lags
    vol_rows.sort(key=lambda r: (r[2], r[0]))
    dup_idx = rng.choice(len(vol_rows), size=194, replace=False)
    inserts = []
    n0 = len(vol_rows)
    for k in sorted(dup_idx):
        pos_ins = min(n0, int(k) + int(rng.integers(9, 60)))
        inserts.append((pos_ins, list(vol_rows[k])))
    for offset, (pos_ins, dup_row) in enumerate(sorted(inserts, key=lambda x: x[0])):
        vol_rows.insert(pos_ins + offset, dup_row)
    tar_rows.sort(key=lambda r: (r[3], r[1], r[2]))

    _write_csv(
        os.path.join(target_dir, F["gate_vol_csv"]),
        ["gate_obs_id", "terminal_code", "obs_date", "gate_window",
         "teu_volume", "rail_freight_index", "holiday_status"],
        vol_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["tariffs_csv"]),
        ["tariff_schedule_id", "terminal_code", "gate_window",
         "effective_from", "effective_to", "surcharge_cad_per_teu", "tariff_notice_ref"],
        tar_rows,
    )


def write_distractors(target_dir):
    rng = np.random.default_rng(WD.SEED + 401)
    # 1. Monthly Canadian regional locomotive diesel index CSV (36 months x 7 terminals = 252 rows)
    d_rows = []
    d_seq = 500110
    base_price = {"BC": 1.64, "AB": 1.41, "MB": 1.46, "ON": 1.54, "QC": 1.61, "NS": 1.59}
    for yr in (2024, 2025, 2026):
        for mo in range(1, 13):
            ym = f"{yr}-{mo:02d}"
            seas = 0.06 * np.sin(2.0 * np.pi * (mo - 2) / 12.0)
            for g in TERMINALS:
                d_seq += int(rng.integers(1, 6))
                prov = META[g]["province"]
                p_l = base_price[prov] + seas + 0.03 * (yr - 2024) + float(rng.normal(0.0, 0.045))
                surch = max(0.08, 0.22 * (p_l - 1.05))
                d_rows.append([
                    f"BIF-DSL-{d_seq:06d}", g, prov, ym,
                    f"{p_l:.3f}", f"{surch:.3f}", META[g]["rail_partner"],
                ])
    _write_csv(
        os.path.join(target_dir, F["dist_diesel"]),
        ["diesel_idx_id", "terminal_code", "province", "obs_month",
         "rack_diesel_cad_per_l", "rail_fuel_surcharge_pct", "rail_partner"],
        d_rows,
    )

    # 2. Quarterly Canadian provincial drayage bridge/corridor tolls CSV (12 qtrs x 7 terminals = 84 rows)
    t_rows = []
    t_seq = 320080
    base_toll = {"VAN-01": 14.50, "PRU-02": 6.20, "CGY-03": 4.80, "WPG-04": 5.10, "TOR-05": 18.40, "MTL-06": 12.90, "HAL-07": 9.80}
    offpeak_ratio = {"VAN-01": 0.68, "PRU-02": 0.79, "CGY-03": 0.75, "WPG-04": 0.81, "TOR-05": 0.64, "MTL-06": 0.71, "HAL-07": 0.76}
    for yr in (2024, 2025, 2026):
        for q in range(1, 5):
            yq = f"{yr}-Q{q}"
            for g in TERMINALS:
                t_seq += int(rng.integers(1, 5))
                m = META[g]
                ax5 = base_toll[g] * (1.0 + 0.032 * (yr - 2024)) + float(rng.normal(0.0, 0.35))
                op_r = float(np.clip(offpeak_ratio[g] + rng.normal(0.0, 0.015), 0.58, 0.88))
                t_rows.append([
                    f"BIF-TOL-{t_seq:06d}", g, m["province"], m["bridge_corridor"],
                    yq, f"{ax5:.2f}", f"{ax5 * op_r:.2f}",
                ])
    _write_csv(
        os.path.join(target_dir, F["dist_tolls"]),
        ["toll_record_id", "terminal_code", "province", "bridge_corridor",
         "calendar_quarter", "five_axle_peak_toll_cad", "five_axle_offpeak_toll_cad"],
        t_rows,
    )

    # 3. Winter yard snow-removal contractor invoice ledger XLSX (postprocessed)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Snow_Removal_Ledger"
    ws.append([
        "invoice_id", "terminal_code", "province", "winter_season",
        "service_month", "snow_events_logged", "plow_crew_hours", "invoice_total_cad",
    ])
    s_seq = 880100
    snow_base = {"VAN-01": 2.4, "PRU-02": 4.1, "CGY-03": 8.6, "WPG-04": 10.4, "TOR-05": 7.8, "MTL-06": 11.2, "HAL-07": 7.5}
    for yr in (2024, 2025, 2026):
        for mo in (1, 2, 3, 11, 12):
            season = f"{yr - 1}-{str(yr)[2:]}" if mo <= 3 else f"{yr}-{str(yr + 1)[2:]}"
            for g in TERMINALS:
                s_seq += int(rng.integers(1, 6))
                ev = max(1, int(round(rng.poisson(snow_base[g]))))
                hrs = round(ev * float(rng.uniform(14.0, 26.0)), 1)
                cost = round(hrs * float(rng.uniform(215.0, 285.0)), 2)
                ws.append([
                    f"BIF-SNW-{s_seq:06d}", g, META[g]["province"], season,
                    f"{yr}-{mo:02d}", ev, hrs, cost,
                ])
    _style_sheet(ws)
    out_path = os.path.join(target_dir, F["dist_snow"])
    wb.save(out_path)
    creator, last_by, created, modified = WD.XLSX_STAMPS[F["dist_snow"]]
    PP.normalize_ooxml(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Boreal Intermodal Freight Corp. Winter Snow Removal Contractor Ledger",
        excel=True,
        company=WD.ORG,
    )


def write_all_tables(target_dir):
    s1_data = core.simulate_step1(WD.SEED + 1)
    s2_data = core.simulate_step2(WD.SEED + 2)
    s3_data = core.simulate_step3(WD.SEED + 3)

    write_crosswalk(target_dir)
    write_operating_plan_xlsx(target_dir)
    write_step1_csvs(target_dir, s1_data)
    write_step2_csvs(target_dir, s2_data)
    write_step3_csvs(target_dir, s3_data)
    write_distractors(target_dir)


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out_dir, exist_ok=True)
    write_all_tables(out_dir)
    print("Wrote 11 tabular files into", out_dir)
