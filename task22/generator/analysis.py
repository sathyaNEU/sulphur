#!/usr/bin/env python3
"""Cut-pack analytical engine for task22 Architecture 13 (Jysk-Fynsk Elnet A/S).

Reads ONLY from the shipped files under target/ (never from in-memory core.py arrays),
recomputes every Step 1, Step 2, Step 3, Combine, 12-variant battery, 1,728-way Cartesian
sweep, shortcut, run route, diagnostic, and +/-20% forcing perturbation, and emits
generator/figures.json and generator/effort.json from the exact same computed objects.
"""
import csv
import datetime as dt
import itertools
import json
import os
import sqlite3
import sys
import xml.etree.ElementTree as ET

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402


def load_pack_arrays(target_dir):
    """Read and conform all 11 operational files from target_dir (ignoring the 2 distractors)."""
    counts = {}

    # 1. SQLite registers
    db_path = os.path.join(target_dir, "jfen_grid_telemetry.sqlite")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute(
        "SELECT substation_id, substation_name, region, zone_class, feeder_a_id, feeder_b_id, "
        "single_bank_rating_mw, transformer_age_years, targeted_rural_scope "
        "FROM substation_transformer_register"
    )
    sub_rows = cur.fetchall()
    # Keep deterministic canonical order by substation_id lookup
    sub_info = {}
    sub_ids = []
    for r in sub_rows:
        sid = r[0]
        sub_ids.append(sid)
        sub_info[sid] = {
            "id": sid, "name": r[1], "region": r[2], "zone_class": r[3],
            "feeder_a": r[4], "feeder_b": r[5], "rating_mw": float(r[6]),
            "age_years": float(r[7]), "targeted": (r[8] == "YES"),
        }
    sub_idx_map = {sid: idx for idx, sid in enumerate(sub_ids)}
    counts["sqlite_substations"] = len(sub_rows)

    cur.execute(
        "SELECT feeder_code, municipality_code, municipality_name, corridor_class, "
        "line_km, connected_customers, commissioning_year FROM corridor_feeder_register"
    )
    fdr_rows = cur.fetchall()
    fdr_info = {}
    for r in fdr_rows:
        fdr_info[r[0]] = {
            "feeder_code": r[0], "municipality_code": r[1], "municipality_name": r[2],
            "corridor_class": r[3], "line_km": float(r[4]), "customers": int(r[5]),
            "commissioning_year": int(r[6]),
        }
    counts["sqlite_corridor_feeders"] = len(fdr_rows)

    cur.execute(
        "SELECT effective_date, prior_system, new_system, unit_divisor_to_mwh "
        "FROM dms_schema_cutover_log"
    )
    cutover_row = cur.fetchone()
    cutover_date = cutover_row[0]
    cutover_divisor = float(cutover_row[3])
    conn.close()

    # 2. 2028 Restructuring Plan XLSX
    wb = openpyxl.load_workbook(os.path.join(target_dir, "jfen_2028_restructuring_plan.xlsx"), data_only=True)
    ws_prop = wb["2028 Proposal Schedule"]
    prop_rows = list(ws_prop.iter_rows(min_row=2, values_only=True))
    proposals_cfg = {}
    for pr in prop_rows:
        proposals_cfg[str(pr[0])] = {
            "name": str(pr[1]),
            "capex_saving": float(pr[3]),
            "opex_or_lease": float(pr[4]),
            "net_cash_flow": float(pr[5]),
            "voll": float(pr[6]),
            "reject_below": float(pr[7]),
            "approve_at": float(pr[8]),
            "overlap_coeff": float(pr[9]),
        }

    ws_specs = wb["Mobile GenSet Fleet Specs"]
    fleet_specs = {str(r[0]): float(r[1]) for r in ws_specs.iter_rows(min_row=2, values_only=True) if r[0]}

    ws_maint_plan = wb["2028 Maintenance Expansion"]
    maint_plan = {}
    for r in ws_maint_plan.iter_rows(min_row=2, values_only=True):
        if r[0]:
            maint_plan[str(r[0])] = {
                "active_feeders": int(r[1]),
                "hrs_per_fdr_qtr": float(r[2]),
                "annual_hrs": float(r[3]),
                "annual_100hr_units": float(r[4]),
                "opex_dkk_m": float(r[5]),
            }

    ws_bt_plan = wb["2028 Bus-Tie Load Forecast"]
    p28_raw = list(ws_bt_plan.iter_rows(min_row=2, values_only=True))
    counts["plan_2028_bustie_rows"] = len(p28_raw)

    # Pair feeders A & B per (substation_id, planned_date) to recover L_joint = (load_A + load_B) / R_s
    p28_pair_load = {}
    for r in p28_raw:
        key = (str(r[0]), str(r[2]))
        p28_pair_load[key] = p28_pair_load.get(key, 0.0) + float(r[4])

    p28_sub, p28_own_u, p28_sib_u, p28_lj, p28_temp, p28_wind, p28_doy, p28_targ = [], [], [], [], [], [], [], []
    for r in p28_raw:
        sid = str(r[0])
        pdate = str(r[2])
        d_cal = int(r[3]) - 1
        load_mw = float(r[4])
        rating = sub_info[sid]["rating_mw"]
        tot_mw = p28_pair_load[(sid, pdate)]
        own_u = load_mw / rating
        sib_u = (tot_mw - load_mw) / rating
        p28_sub.append(sub_idx_map[sid])
        p28_own_u.append(own_u)
        p28_sib_u.append(sib_u)
        p28_lj.append(tot_mw / rating)
        p28_temp.append(float(r[5]))
        p28_wind.append(float(r[6]))
        p28_doy.append(d_cal)
        p28_targ.append(str(r[7]) == "YES")

    plan_2028 = {
        "sub_id": np.array(p28_sub, dtype=int),
        "own_u": np.array(p28_own_u, dtype=float),
        "sib_u": np.array(p28_sib_u, dtype=float),
        "l_joint": np.array(p28_lj, dtype=float),
        "temp": np.array(p28_temp, dtype=float),
        "wind": np.array(p28_wind, dtype=float),
        "doy": np.array(p28_doy, dtype=int),
    }
    is_targ_plan = np.array(p28_targ, dtype=bool)
    wb.close()

    # 3. Append-only NDJSON bus-tie switching journal (collapse to max journal_rev per switch_event_id)
    raw_ndjson_lines = 0
    latest_rev = {}
    with open(os.path.join(target_dir, "substation_bus_tie_journal_2021_2025.jsonl"), "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            raw_ndjson_lines += 1
            obj = json.loads(line)
            ev_id = obj["switch_event_id"]
            rev = int(obj["journal_rev"])
            if ev_id not in latest_rev or rev > latest_rev[ev_id]["journal_rev"]:
                latest_rev[ev_id] = obj
    closed_tie_keys = set()
    cancelled_orders = 0
    for obj in latest_rev.values():
        if obj["breaker_state"] == "CLOSED":
            closed_tie_keys.add((obj["substation_id"], obj["switch_date"]))
        else:
            cancelled_orders += 1
    counts["ndjson_raw_lines"] = raw_ndjson_lines
    counts["ndjson_unique_events"] = len(latest_rev)
    counts["ndjson_settled_closed_substation_days"] = len(closed_tie_keys)
    counts["ndjson_cancelled_preliminary_orders"] = cancelled_orders

    # 4. Large messy CSV #1: feeder_daily_outage_telemetry_2021_2025.csv
    fdr_daily_rows = []
    pair_load_hist = {}
    dms_kwh_rows = 0
    netctrl_mwh_rows = 0
    with open(os.path.join(target_dir, "feeder_daily_outage_telemetry_2021_2025.csv"), "r", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            rec_date = row["record_date"]
            sid = row["substation_id"]
            src = row["source_system"]
            load_mw = float(row["feeder_peak_load_mw"])
            temp_c = float(row["substation_air_c"])
            wind_ms = float(row["substation_wind_ms"])
            raw_val = float(row["outage_energy_val"])
            if rec_date < cutover_date:
                out_mwh = raw_val / cutover_divisor
                dms_kwh_rows += 1
            else:
                out_mwh = raw_val
                netctrl_mwh_rows += 1
            pair_load_hist[(sid, rec_date)] = pair_load_hist.get((sid, rec_date), 0.0) + load_mw
            fdr_daily_rows.append((rec_date, sid, row["feeder_id"], load_mw, temp_c, wind_ms, out_mwh))

    counts["feeder_daily_rows"] = len(fdr_daily_rows)
    counts["dms_classic_kwh_rows"] = dms_kwh_rows
    counts["netcontrol_v5_mwh_rows"] = netctrl_mwh_rows

    start_d = dt.date(2021, 1, 1)
    n1 = len(fdr_daily_rows)
    s1_sub = np.empty(n1, dtype=int)
    s1_yr = np.empty(n1, dtype=int)
    s1_doy = np.empty(n1, dtype=int)
    s1_doy_mod = np.empty(n1, dtype=int)
    s1_own_u = np.empty(n1, dtype=float)
    s1_sib_u = np.empty(n1, dtype=float)
    s1_lj = np.empty(n1, dtype=float)
    s1_tie = np.empty(n1, dtype=int)
    s1_temp = np.empty(n1, dtype=float)
    s1_wind = np.empty(n1, dtype=float)
    s1_y = np.empty(n1, dtype=float)

    for i, (rec_date, sid, fid, load_mw, temp_c, wind_ms, out_mwh) in enumerate(fdr_daily_rows):
        d_obj = dt.date.fromisoformat(rec_date)
        d_idx = (d_obj - start_d).days
        rating = sub_info[sid]["rating_mw"]
        tot_mw = pair_load_hist[(sid, rec_date)]
        s1_sub[i] = sub_idx_map[sid]
        s1_yr[i] = d_obj.year - 2021
        s1_doy[i] = d_obj.timetuple().tm_yday - 1
        s1_doy_mod[i] = d_idx % 365
        s1_own_u[i] = load_mw / rating
        s1_sib_u[i] = (tot_mw - load_mw) / rating
        s1_lj[i] = tot_mw / rating
        s1_tie[i] = 1 if (sid, rec_date) in closed_tie_keys else 0
        s1_temp[i] = temp_c
        s1_wind[i] = wind_ms
        s1_y[i] = out_mwh

    d1 = {
        "sub_id": s1_sub, "yr_id": s1_yr, "doy": s1_doy, "doy_mod": s1_doy_mod,
        "own_u": s1_own_u, "sib_u": s1_sib_u, "l_joint": s1_lj, "bus_tie": s1_tie,
        "temp": s1_temp, "wind": s1_wind, "outage_mwh": s1_y,
        "plan_2028": plan_2028, "is_targ_plan": is_targ_plan,
    }

    # 5. XML municipal permits + quarterly corridor maintenance CSV
    xml_tree = ET.parse(os.path.join(target_dir, "municipal_corridor_permits_2021_2025.xml"))
    xml_root = xml_tree.getroot()
    permits_map = {}
    permits_access_map = {}
    mun_codes_seen = []
    qtrs_seen = []
    for el in xml_root.findall("PermitQuarter"):
        mc = el.findtext("municipality_code")
        q = el.findtext("quarter")
        if mc not in mun_codes_seen:
            mun_codes_seen.append(mc)
        if q not in qtrs_seen:
            qtrs_seen.append(q)
        permits_map[(mc, q)] = float(el.findtext("permit_clearance_index"))
        permits_access_map[(mc, q)] = float(el.findtext("approved_corridor_access_days"))
    qtrs_sorted = sorted(qtrs_seen)
    mun_idx_map = {mc: i for i, mc in enumerate(mun_codes_seen)}
    qtr_idx_map = {q: i for i, q in enumerate(qtrs_sorted)}
    counts["xml_permit_quarters"] = len(permits_map)

    maint_rows = []
    fdr_order = []
    fdr_seen = set()
    with open(os.path.join(target_dir, "quarterly_corridor_maintenance_2021_2025.csv"), "r", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            fc = row["feeder_code"]
            if fc not in fdr_seen:
                fdr_seen.add(fc)
                fdr_order.append(fc)
            maint_rows.append(row)
    counts["quarterly_maintenance_rows"] = len(maint_rows)

    n_fdr = len(fdr_order)
    n_qtr = len(qtrs_sorted)
    fdr_idx_map = {fc: i for i, fc in enumerate(fdr_order)}
    Y_mat = np.zeros((n_fdr, n_qtr))
    M_mat = np.zeros((n_fdr, n_qtr))
    W_mat = np.zeros((n_fdr, n_qtr))
    Z_mat = np.zeros((n_fdr, n_qtr))
    Z_acc_mat = np.zeros((n_fdr, n_qtr))
    is_coast = np.zeros(n_fdr, dtype=bool)
    is_inland = np.zeros(n_fdr, dtype=bool)
    is_ug = np.zeros(n_fdr, dtype=bool)
    mun_of_fdr = np.zeros(n_fdr, dtype=int)

    for row in maint_rows:
        fi = fdr_idx_map[row["feeder_code"]]
        qi = qtr_idx_map[row["quarter"]]
        mc = row["municipality_code"]
        cc = row["corridor_class"]
        Y_mat[fi, qi] = float(row["corridor_outage_mwh"])
        M_mat[fi, qi] = float(row["maint_crew_hrs"]) / 100.0
        W_mat[fi, qi] = float(row["weather_stress_idx"])
        Z_mat[fi, qi] = permits_map[(mc, row["quarter"])]
        Z_acc_mat[fi, qi] = permits_access_map[(mc, row["quarter"])]
        is_coast[fi] = (cc == "COASTAL_OVERHEAD")
        is_inland[fi] = (cc == "INLAND_OVERHEAD")
        is_ug[fi] = (cc == "UNDERGROUND_CABLE")
        mun_of_fdr[fi] = mun_idx_map[mc]

    d2 = {
        "Y": Y_mat, "M": M_mat, "Z_fdr": Z_mat, "Z_acc_fdr": Z_acc_mat, "W": W_mat,
        "is_coast": is_coast, "is_inland": is_inland, "is_ug": is_ug,
        "mun_of_fdr": mun_of_fdr,
    }

    # 6. Large messy CSV #2: feeder_hourly_storm_weather_2021_2025.csv -> daily S_gale & S_sleet
    daily_max_gust = {}
    daily_sum_sleet = {}
    hourly_rows_cnt = 0
    with open(os.path.join(target_dir, "feeder_hourly_storm_weather_2021_2025.csv"), "r", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            hourly_rows_cnt += 1
            d_str = row["timestamp_local"][:10]
            g = float(row["west_jutland_gust_ms"])
            sl = float(row["kattegat_sleet_mm_hr"])
            if d_str not in daily_max_gust or g > daily_max_gust[d_str]:
                daily_max_gust[d_str] = g
            daily_sum_sleet[d_str] = daily_sum_sleet.get(d_str, 0.0) + sl
    counts["hourly_weather_rows"] = hourly_rows_cnt

    # 7. Storm regulatory ledger CSV (3,652 rows)
    storm_dates = sorted(daily_max_gust.keys())
    n_days = len(storm_dates)
    d_idx_map = {ds: i for i, ds in enumerate(storm_dates)}
    S_gale = np.array([max(0.0, daily_max_gust[ds] - 14.0) for ds in storm_dates], dtype=float)
    S_sleet = np.array([max(0.0, daily_sum_sleet[ds]) for ds in storm_dates], dtype=float)
    act_gale = S_gale > 1e-6
    act_sleet = S_sleet > 1e-6

    R_gale = np.zeros(n_days)
    R_sleet = np.zeros(n_days)
    load_idx = np.zeros(n_days)
    trailers = np.zeros(n_days)
    yr_arr = np.array([int(ds[:4]) - 2021 for ds in storm_dates], dtype=int)
    storm_ledger_cnt = 0
    with open(os.path.join(target_dir, "storm_outage_regulatory_ledger_2021_2025.csv"), "r", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            storm_ledger_cnt += 1
            di = d_idx_map[row["storm_date"]]
            load_idx[di] = float(row["connected_load_index"])
            trailers[di] = float(row["active_leased_trailers"])
            if row["storm_corridor"] == "WEST_GALE":
                R_gale[di] = float(row["reported_storm_ens_mwh"])
            elif row["storm_corridor"] == "KATTEGAT_SLEET":
                R_sleet[di] = float(row["reported_storm_ens_mwh"])
    counts["storm_ledger_rows"] = storm_ledger_cnt

    # 8. Mobile GenSet TSV run ledger (2021-01-01 .. 2026-01-01)
    emerg_term_g_settled = np.zeros(n_days)
    emerg_term_s_settled = np.zeros(n_days)
    emerg_deliv_g_settled = np.zeros(n_days)
    emerg_deliv_s_settled = np.zeros(n_days)
    exercise_term_g = np.zeros(n_days)
    exercise_term_s = np.zeros(n_days)
    last_day_term_g = 0.0
    last_day_deliv_g = 0.0
    last_day_term_s = 0.0
    last_day_deliv_s = 0.0

    tsv_total = 0
    tsv_emerg = 0
    tsv_exercise = 0
    tsv_bypass = 0
    with open(os.path.join(target_dir, "mobile_genset_run_ledger_2021_2025.tsv"), "r", encoding="utf-8") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        for row in rd:
            tsv_total += 1
            sd = row["settlement_date"]
            corr = row["storm_corridor"]
            mode = row["run_mode"]
            tmwh = float(row["terminal_mwh"])
            eff = float(row["delivery_eff"])
            dmwh = tmwh * eff
            if mode == "EMERGENCY_ISLANDING":
                tsv_emerg += 1
                if sd == "2026-01-01":
                    if corr == "WEST_GALE":
                        last_day_term_g += tmwh
                        last_day_deliv_g += dmwh
                    else:
                        last_day_term_s += tmwh
                        last_day_deliv_s += dmwh
                elif sd in d_idx_map:
                    di = d_idx_map[sd]
                    if corr == "WEST_GALE":
                        emerg_term_g_settled[di] += tmwh
                        emerg_deliv_g_settled[di] += dmwh
                    else:
                        emerg_term_s_settled[di] += tmwh
                        emerg_deliv_s_settled[di] += dmwh
            else:
                if mode == "LOAD_BANK_EXERCISE":
                    tsv_exercise += 1
                else:
                    tsv_bypass += 1
                if sd in d_idx_map:
                    di = d_idx_map[sd]
                    if corr == "WEST_GALE":
                        exercise_term_g[di] += tmwh
                    else:
                        exercise_term_s[di] += tmwh

    counts["genset_tsv_total_tickets"] = tsv_total
    counts["genset_tsv_emergency_tickets"] = tsv_emerg
    counts["genset_tsv_exercise_tickets"] = tsv_exercise
    counts["genset_tsv_bypass_tickets"] = tsv_bypass

    emerg_eff_g_settled = np.where(emerg_term_g_settled > 1e-9, emerg_deliv_g_settled / np.maximum(emerg_term_g_settled, 1e-9), core.GENSET_DELIV_EFF_MEAN)
    emerg_eff_s_settled = np.where(emerg_term_s_settled > 1e-9, emerg_deliv_s_settled / np.maximum(emerg_term_s_settled, 1e-9), core.GENSET_DELIV_EFF_MEAN)

    d3 = {
        "yr": yr_arr, "load_idx": load_idx, "trailers": trailers,
        "act_gale": act_gale, "act_sleet": act_sleet, "S_gale": S_gale, "S_sleet": S_sleet,
        "R_gale": R_gale, "R_sleet": R_sleet,
        "emerg_term_g_settled": emerg_term_g_settled, "emerg_term_s_settled": emerg_term_s_settled,
        "emerg_eff_g_settled": emerg_eff_g_settled, "emerg_eff_s_settled": emerg_eff_s_settled,
        "last_day_term_g": last_day_term_g,
        "last_day_eff_g": (last_day_deliv_g / last_day_term_g) if last_day_term_g > 1e-9 else core.GENSET_DELIV_EFF_MEAN,
        "last_day_term_s": last_day_term_s,
        "last_day_eff_s": (last_day_deliv_s / last_day_term_s) if last_day_term_s > 1e-9 else core.GENSET_DELIV_EFF_MEAN,
        "exercise_term_g": exercise_term_g, "exercise_term_s": exercise_term_s,
    }

    return d1, d2, d3, counts, proposals_cfg, fleet_specs, maint_plan, sub_info


def run_analysis(target_dir, gen_dir=HERE):
    """Run full analytical solution from cut target_dir and emit figures.json + effort.json."""
    d1, d2, d3, counts, proposals_cfg, fleet_specs, maint_plan, sub_info = load_pack_arrays(target_dir)

    # Check calendar doy vs core.py mod-365 doy sensitivity before settling primary
    r1 = core.solve_step1(d1)
    d1_mod = dict(d1)
    d1_mod["doy"] = d1["doy_mod"]
    r1_mod = core.solve_step1(d1_mod)

    r2 = core.solve_step2(d2)
    # Also verify exact invariance when instrumenting with approved_corridor_access_days
    d2_acc = dict(d2)
    d2_acc["Z_fdr"] = d2["Z_acc_fdr"]
    r2_acc = core.solve_step2(d2_acc)

    r3 = core.solve_step3(d3)

    golden_props = core.combine_proposals(r1["golden"], r2["golden"], r3["golden"])
    g_calls = {k: core._verdict(v) for k, v in golden_props.items()}
    g_verdict_list = [f"{k}:{g_calls[k]}" for k in sorted(g_calls)]

    # Full 1,728-way Cartesian product across all 12 x 12 x 12 defensible variants
    v1_keys = list(r1["variants"].keys())
    v2_keys = list(r2["variants"].keys())
    v3_keys = list(r3["variants"].keys())
    cart_flips = 0
    cart_min_margin = {m: float("inf") for m in golden_props}
    cart_ranges = {m: [float("inf"), float("-inf")] for m in golden_props}
    for k1, k2, k3 in itertools.product(v1_keys, v2_keys, v3_keys):
        cp = core.combine_proposals(r1["variants"][k1], r2["variants"][k2], r3["variants"][k3])
        if {m: core._verdict(cp[m]) for m in cp} != g_calls:
            cart_flips += 1
        for m, val in cp.items():
            mg = min(abs(val - L) for L in core.LINES_DKKM)
            if mg < cart_min_margin[m]:
                cart_min_margin[m] = mg
            cart_ranges[m][0] = min(cart_ranges[m][0], val)
            cart_ranges[m][1] = max(cart_ranges[m][1], val)

    # Bands directly from the 12-variant per-step families with 3% floor
    fam_s1_full = [r1["variants"][k][0] for k in v1_keys]
    fam_s1_targ = [r1["variants"][k][1] for k in v1_keys]
    fam_s2_coast = [r2["variants"][k][0] for k in v2_keys]
    fam_s2_inland = [r2["variants"][k][1] for k in v2_keys]
    fam_s3_gale = [r3["variants"][k][0] for k in v3_keys]
    fam_s3_sleet = [r3["variants"][k][1] for k in v3_keys]
    fam_s3_off28 = [r3["variants"][k][2] for k in v3_keys]

    bands = {
        "S1_Full_Coupled_MWh": core._band_with_floor(r1["golden"][0], fam_s1_full, 0.03),
        "S1_Targeted_Coupled_MWh": core._band_with_floor(r1["golden"][1], fam_s1_targ, 0.03),
        "S2_Avoided_Coast_MWh": core._band_with_floor(r2["golden"][0], fam_s2_coast, 0.03),
        "S2_Avoided_Inland_MWh": core._band_with_floor(r2["golden"][1], fam_s2_inland, 0.03),
        "S3_Gross_Gale_MWh": core._band_with_floor(r3["golden"][0], fam_s3_gale, 0.03),
        "S3_Gross_Sleet_MWh": core._band_with_floor(r3["golden"][1], fam_s3_sleet, 0.03),
        "S3_Offset_28_MWh": core._band_with_floor(r3["golden"][2], fam_s3_off28, 0.03),
    }

    # Combine & route proposal vectors
    def _vlist(pdict):
        return [f"{k}:{core._verdict(pdict[k])}" for k in sorted(pdict)]

    direct_props = core.combine_proposals(r1["direct"], r2["direct"], r3["direct"])
    rig_props = core.combine_proposals(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    generous_props = core.combine_proposals(r1["over"], r2["rigorous"], r3["over"])
    hedge_props = core.combine_proposals(r1["hedge"], r2["hedge"], r3["hedge"])
    cutoff_props = core.combine_proposals(r1["cutoff"], r2["cutoff"], r3["cutoff"])

    drop_s1 = core.combine_proposals(r1["rigorous"], r2["golden"], r3["golden"])
    drop_s2 = core.combine_proposals(r1["golden"], r2["rigorous"], r3["golden"])
    drop_s3 = core.combine_proposals(r1["golden"], r2["golden"], r3["rigorous"])
    alone_s1 = core.combine_proposals(r1["golden"], r2["rigorous"], r3["rigorous"])
    alone_s2 = core.combine_proposals(r1["rigorous"], r2["golden"], r3["rigorous"])
    alone_s3 = core.combine_proposals(r1["rigorous"], r2["rigorous"], r3["golden"])

    of_s1 = core.combine_proposals(r1["one_fact"], r2["golden"], r3["golden"])
    of_s2 = core.combine_proposals(r1["golden"], r2["one_fact"], r3["golden"])
    of_s3 = core.combine_proposals(r1["golden"], r2["golden"], r3["one_fact"])

    over_s1 = core.combine_proposals(r1["over"], r2["golden"], r3["golden"])
    over_s2 = core.combine_proposals(r1["golden"], r2["over"], r3["golden"])
    over_s3 = core.combine_proposals(r1["golden"], r2["golden"], r3["over"])

    # +/- 15% and +/- 20% fitted-input perturbations on each step
    perturbations = []
    for lbl, mult1, mult2, mult3 in [
        ("Step 1 coupled overload +20%", 1.20, 1.00, 1.00),
        ("Step 1 coupled overload -20%", 0.80, 1.00, 1.00),
        ("Step 2 causal maintenance +20%", 1.00, 1.20, 1.00),
        ("Step 2 causal maintenance -20%", 1.00, 0.80, 1.00),
        ("Step 3 storm exposure & offset +10%", 1.00, 1.00, 1.10),
        ("Step 3 storm exposure & offset -10%", 1.00, 1.00, 0.90),
    ]:
        p_s1 = (r1["golden"][0] * mult1, r1["golden"][1] * mult1)
        p_s2 = (r2["golden"][0] * mult2, r2["golden"][1] * mult2)
        p_s3 = (r3["golden"][0] * mult3, r3["golden"][1] * mult3, r3["golden"][2] * mult3, r3["golden"][3] * mult3)
        pp = core.combine_proposals(p_s1, p_s2, p_s3)
        perturbations.append({"input": lbl, "answer": _vlist(pp), "values": {k: round(v, 2) for k, v in pp.items()}})

    # Compute P4 intermediate economics for workbook and CSV
    av_maint = r2["golden"][0] + r2["golden"][1]
    gross_storm = r3["golden"][0] + r3["golden"][1]
    p4_overlap = float(np.clip(core.P4_OVERLAP_COEFF * (av_maint / gross_storm), 0.0, 0.40))
    p4_off18_net = r3["golden"][3] * (1.0 - p4_overlap)
    p4_net_mwh = av_maint + p4_off18_net - r1["golden"][1]

    # Step 2 individual lag coefficients for workbook display
    def _get_s2_lags(fdr_mask):
        y, M_l, Z_l, w, u_i, t_i, _, n_u, t_len = core._step2_zone_arrays(d2, fdr_mask, t_start=2, n_lags=3)
        y_d = core._demean_twfe(y, u_i, t_i, n_u, t_len)
        M_d = core._demean_twfe(M_l, u_i, t_i, n_u, t_len)
        Z_d = core._demean_twfe(Z_l, u_i, t_i, n_u, t_len)
        W_d = core._demean_twfe(w, u_i, t_i, n_u, t_len)[:, None]
        b_iv, _ = core._iv_2sls(y_d, M_d, W_d, Z_d)
        b_ols = core._ols(np.hstack([M_d, W_d]), y_d)
        return [float(x) for x in b_iv[:3]], [float(x) for x in b_ols[:3]]

    s2_coast_iv_lags, s2_coast_ols_lags = _get_s2_lags(d2["is_coast"])
    s2_inland_iv_lags, s2_inland_ols_lags = _get_s2_lags(d2["is_inland"])

    # Compute nearest hurdle margins for each proposal
    def _margin_vs_nearest(val):
        if val < 0.0:
            return val - 0.0
        if val < 22.0:
            return min(val - 0.0, 22.0 - val)
        return val - 22.0

    # Assemble figures.json (every number printed in submission.md, CSV, XLSX, PPTX lives here!)
    figures = {
        "meta": {
            "task": "task22",
            "architecture": 13,
            "seed": core.DEFAULT_SEED,
            "as_of": "2026-09-14",
            "voll_dkk_m_per_mwh": core.VOLL_DKKM_PER_MWH,
            "reject_below_dkk_m": core.LINES_DKKM[0],
            "approve_at_dkk_m": core.LINES_DKKM[1],
            "p4_overlap_coeff": core.P4_OVERLAP_COEFF,
            "load_idx_2028": core.LOAD_IDX_2028,
            "trailer_cap_mwh": core.TRAILER_CAP_PER_UNIT_ZONE,
            "islanding_reach_cap": core.ISLANDING_REACH_CAP,
            "dispatch_avail_mean": core.GENSET_DISPATCH_AVAIL_MEAN,
            "p1_capex_saving": core.P1_CAPEX_SAVING,
            "p2_maint_opex": core.P2_MAINT_OPEX,
            "p3_genset28_lease": core.P3_GENSET28_LEASE,
            "p4_targeted_capex_saving": core.P4_TARGETED_CAPEX_SAVING,
            "p4_genset18_lease": core.P4_GENSET18_LEASE,
            "p4_net_cash_flow": core.P4_TARGETED_CAPEX_SAVING - core.P2_MAINT_OPEX - core.P4_GENSET18_LEASE,
            "plan_coupled_days_2028": core.PLAN_COUPLED_DAYS_2028,
            "plan_maint_coast_hrs": 9600,
            "plan_maint_inland_hrs": 9600,
            "plan_maint_total_hrs": 19200,
            "plan_trailers_p3": core.PLAN_TRAILERS_P3,
            "plan_trailers_p4": core.PLAN_TRAILERS_P4,
            "kwh_to_mwh_divisor": 1000,
            "hi_load_check_cutoff": 1.00,
            "n_coast_feeders": core.N_COAST,
            "n_inland_feeders": core.N_INLAND,
            "n_ug_feeders": core.N_UG,
            "gale_threshold_ms": 14.0,
            "cutover_year": 2024,
            "excluded_tx_kv": 400,
            "replay_years": 5,
            "p1_voll_abs_dkk_m": round(abs(-core.VOLL_DKKM_PER_MWH * r1["golden"][0]), 2),
            "cv_seed": 42,
            "s1_center_lj": 0.70,
            "s1_center_temp_c": 10.0,
            "s3_days_per_year": 365.25,
            "s3_total_days": core.N_DAYS,
            "s3_quadrature_pts": 19,
        },
        "counts": counts,
        "graded": {
            "S1_Full_Coupled_MWh": round(r1["golden"][0], 1),
            "S1_Full_Coupled_MWh_raw": r1["golden"][0],
            "S1_Targeted_Coupled_MWh": round(r1["golden"][1], 1),
            "S1_Targeted_Coupled_MWh_raw": r1["golden"][1],
            "S2_Avoided_Coast_MWh": round(r2["golden"][0], 1),
            "S2_Avoided_Coast_MWh_raw": r2["golden"][0],
            "S2_Avoided_Inland_MWh": round(r2["golden"][1], 1),
            "S2_Avoided_Inland_MWh_raw": r2["golden"][1],
            "S3_Gross_Gale_MWh": round(r3["golden"][0], 1),
            "S3_Gross_Gale_MWh_raw": r3["golden"][0],
            "S3_Gross_Sleet_MWh": round(r3["golden"][1], 1),
            "S3_Gross_Sleet_MWh_raw": r3["golden"][1],
            "S3_Offset_28_MWh": round(r3["golden"][2], 1),
            "S3_Offset_28_MWh_raw": r3["golden"][2],
            "S3_Offset_18_MWh": round(r3["golden"][3], 1),
            "S3_Offset_18_MWh_raw": r3["golden"][3],
        },
        "bands": {k: [round(v[0], 1), round(v[1], 1)] for k, v in bands.items()},
        "bands_exact": bands,
        "proposals": {
            "P1_BusTie_Consolidation": {
                "verdict": g_calls["P1_BusTie_Consolidation"],
                "net_value_dkk_m": round(golden_props["P1_BusTie_Consolidation"], 2),
                "net_value_raw": golden_props["P1_BusTie_Consolidation"],
                "margin_dkk_m": round(_margin_vs_nearest(golden_props["P1_BusTie_Consolidation"]), 2),
                "outage_mwh": round(-r1["golden"][0], 1),
                "voll_impact_dkk_m": round(-core.VOLL_DKKM_PER_MWH * r1["golden"][0], 2),
                "net_cash_flow_dkk_m": core.P1_CAPEX_SAVING,
                "min_cart_margin": round(cart_min_margin["P1_BusTie_Consolidation"], 2),
                "cart_range": [round(cart_ranges["P1_BusTie_Consolidation"][0], 2),
                               round(cart_ranges["P1_BusTie_Consolidation"][1], 2)],
            },
            "P2_Corridor_Maintenance": {
                "verdict": g_calls["P2_Corridor_Maintenance"],
                "net_value_dkk_m": round(golden_props["P2_Corridor_Maintenance"], 2),
                "net_value_raw": golden_props["P2_Corridor_Maintenance"],
                "margin_dkk_m": round(_margin_vs_nearest(golden_props["P2_Corridor_Maintenance"]), 2),
                "outage_mwh": round(av_maint, 1),
                "voll_impact_dkk_m": round(core.VOLL_DKKM_PER_MWH * av_maint, 2),
                "net_cash_flow_dkk_m": -core.P2_MAINT_OPEX,
                "min_cart_margin": round(cart_min_margin["P2_Corridor_Maintenance"], 2),
                "cart_range": [round(cart_ranges["P2_Corridor_Maintenance"][0], 2),
                               round(cart_ranges["P2_Corridor_Maintenance"][1], 2)],
            },
            "P3_GenSet_Renewal": {
                "verdict": g_calls["P3_GenSet_Renewal"],
                "net_value_dkk_m": round(golden_props["P3_GenSet_Renewal"], 2),
                "net_value_raw": golden_props["P3_GenSet_Renewal"],
                "margin_dkk_m": round(_margin_vs_nearest(golden_props["P3_GenSet_Renewal"]), 2),
                "outage_mwh": round(r3["golden"][2], 1),
                "voll_impact_dkk_m": round(core.VOLL_DKKM_PER_MWH * r3["golden"][2], 2),
                "net_cash_flow_dkk_m": -core.P3_GENSET28_LEASE,
                "min_cart_margin": round(cart_min_margin["P3_GenSet_Renewal"], 2),
                "cart_range": [round(cart_ranges["P3_GenSet_Renewal"][0], 2),
                               round(cart_ranges["P3_GenSet_Renewal"][1], 2)],
            },
            "P4_Integrated_Package": {
                "verdict": g_calls["P4_Integrated_Package"],
                "net_value_dkk_m": round(golden_props["P4_Integrated_Package"], 2),
                "net_value_raw": golden_props["P4_Integrated_Package"],
                "margin_dkk_m": round(_margin_vs_nearest(golden_props["P4_Integrated_Package"]), 2),
                "outage_mwh": round(p4_net_mwh, 1),
                "voll_impact_dkk_m": round(core.VOLL_DKKM_PER_MWH * p4_net_mwh, 2),
                "net_cash_flow_dkk_m": core.P4_TARGETED_CAPEX_SAVING - core.P2_MAINT_OPEX - core.P4_GENSET18_LEASE,
                "overlap_fraction": round(p4_overlap, 4),
                "overlap_pct": round(p4_overlap * 100.0, 2),
                "off18_after_overlap_mwh": round(p4_off18_net, 1),
                "min_cart_margin": round(cart_min_margin["P4_Integrated_Package"], 2),
                "cart_range": [round(cart_ranges["P4_Integrated_Package"][0], 2),
                               round(cart_ranges["P4_Integrated_Package"][1], 2)],
            },
        },
        "step_details": {
            "s1_mod365_check": [round(r1_mod["golden"][0], 1), round(r1_mod["golden"][1], 1)],
            "s2_access_days_iv_check": [round(r2_acc["golden"][0], 1), round(r2_acc["golden"][1], 1)],
            "s2_coast_iv_lags": [round(x, 4) for x in s2_coast_iv_lags],
            "s2_coast_ols_lags": [round(x, 4) for x in s2_coast_ols_lags],
            "s2_inland_iv_lags": [round(x, 4) for x in s2_inland_iv_lags],
            "s2_inland_ols_lags": [round(x, 4) for x in s2_inland_ols_lags],
            "s2_total_avoided_mwh": round(av_maint, 1),
            "s3_total_gross_mwh": round(gross_storm, 1),
            "s1_variants": {k: [round(v[0], 1), round(v[1], 1)] for k, v in r1["variants"].items()},
            "s2_variants": {k: [round(v[0], 1), round(v[1], 1)] for k, v in r2["variants"].items()},
            "s3_variants": {k: [round(v[0], 1), round(v[1], 1), round(v[2], 1), round(v[3], 1)] for k, v in r3["variants"].items()},
        },
        "diagnostics": {
            "s1_r2_own": round(r1["diag"]["r2_own"], 3),
            "s1_cv_r2_own": round(r1["diag"]["cv_r2_own"], 3),
            "s1_raw_open_mean": round(r1["diag"]["raw_open_mean"], 4),
            "s1_raw_tie_mean": round(r1["diag"]["raw_tie_mean"], 4),
            "s1_open_sib_placebo_t": round(r1["diag"]["open_sib_placebo_t"], 2),
            "s1_hi_bias_golden": round(r1["diag"]["g_hi_bias"], 4),
            "s1_hi_bias_rigorous": round(r1["diag"]["rig_hi_bias"], 4),
            "s1_hi_bias_one_fact": round(r1["diag"]["one_fact_hi_bias"], 4),
            "s2_r2_within_coast": round(r2["diag"]["r2_within_coast"], 3),
            "s2_r2_within_inland": round(r2["diag"]["r2_within_inland"], 3),
            "s2_fs_f_coast": round(r2["diag"]["fs_f_coast"], 1),
            "s2_fs_f_inland": round(r2["diag"]["fs_f_inland"], 1),
            "s2_wh_t_coast": round(r2["diag"]["wh_t_coast"], 2),
            "s2_wh_t_inland": round(r2["diag"]["wh_t_inland"], 2),
            "s2_ug_placebo_t": round(r2["diag"]["ug_placebo_t"], 2),
            "s2_rf_err_golden": round(r2["diag"]["rf_g_err"], 4),
            "s2_rf_err_rigorous": round(r2["diag"]["rf_rig_err"], 4),
            "s2_rf_err_one_fact": round(r2["diag"]["rf_of_err"], 4),
            "s3_r2_net_gale": round(r3["diag"]["r2_net_gale_21_25"], 3),
            "s3_r2_net_gale_21_25": round(r3["diag"]["r2_net_gale_21_25"], 3),
            "s3_r2_net_gale_23_25": round(r3["diag"]["r2_net_gale_23_25"], 3),
            "s3_clock_corr_same": round(r3["diag"]["clock_corr_same"], 3),
            "s3_clock_corr_next": round(r3["diag"]["clock_corr_next"], 3),
            "s3_era_ratio_gross": round(r3["diag"]["gross_era_ratio"], 3),
            "s3_era_ratio_net": round(r3["diag"]["net_era_ratio"], 3),
            "s3_era_ratio_raw": round(r3["diag"]["raw_era_ratio"], 3),
            "cart_total": len(v1_keys) * len(v2_keys) * len(v3_keys),
            "cart_flips": cart_flips,
        },
        "shortcuts": {
            "s1_rigorous_full": round(r1["rigorous"][0], 1),
            "s1_rigorous_targ": round(r1["rigorous"][1], 1),
            "s1_one_fact_full": round(r1["one_fact"][0], 1),
            "s1_one_fact_targ": round(r1["one_fact"][1], 1),
            "s1_over_full": round(r1["over"][0], 1),
            "s1_over_targ": round(r1["over"][1], 1),
            "s2_rigorous_coast": round(r2["rigorous"][0], 1),
            "s2_rigorous_inland": round(r2["rigorous"][1], 1),
            "s2_direct_coast": round(r2["direct"][0], 1),
            "s2_direct_inland": round(r2["direct"][1], 1),
            "s2_one_fact_coast": round(r2["one_fact"][0], 1),
            "s2_one_fact_inland": round(r2["one_fact"][1], 1),
            "s3_rigorous_gale": round(r3["rigorous"][0], 1),
            "s3_rigorous_sleet": round(r3["rigorous"][1], 1),
            "s3_rigorous_off28": round(r3["rigorous"][2], 1),
            "s3_one_fact_gale": round(r3["one_fact"][0], 1),
            "s3_one_fact_sleet": round(r3["one_fact"][1], 1),
            "s3_one_fact_off28": round(r3["one_fact"][2], 1),
            "rigorous_proposals": {k: round(v, 2) for k, v in rig_props.items()},
            "direct_proposals": {k: round(v, 2) for k, v in direct_props.items()},
            "of_s1_p1": round(of_s1["P1_BusTie_Consolidation"], 2),
            "of_s2_p2": round(of_s2["P2_Corridor_Maintenance"], 2),
            "of_s2_p4": round(of_s2["P4_Integrated_Package"], 2),
            "of_s3_p3": round(of_s3["P3_GenSet_Renewal"], 2),
            "over_s1_p4": round(over_s1["P4_Integrated_Package"], 2),
            "drop_s1_p1": round(drop_s1["P1_BusTie_Consolidation"], 2),
            "drop_s2_p2": round(drop_s2["P2_Corridor_Maintenance"], 2),
            "drop_s3_p3": round(drop_s3["P3_GenSet_Renewal"], 2),
            "drop_s3_p4": round(drop_s3["P4_Integrated_Package"], 2),
        },
        "R1_feeder_daily_rows": counts["feeder_daily_rows"],
        "R2_coupled_overload_mwh": {
            "full_12": round(r1["golden"][0], 1),
            "targeted_4": round(r1["golden"][1], 1),
        },
        "R3_maintenance_avoided_mwh": {
            "coastal": round(r2["golden"][0], 1),
            "inland": round(r2["golden"][1], 1),
        },
        "R4_storm_and_genset_mwh": {
            "gross_gale": round(r3["golden"][0], 1),
            "gross_sleet": round(r3["golden"][1], 1),
            "offset_28": round(r3["golden"][2], 1),
        },
        "call_verdict_list": g_verdict_list,
    }

    # Build effort.json (v6 rubric matching effort.py --check-note and DESIGN_NOTE.md exact)
    effort = {
        "rubric": "v6",
        "profile": "each",
        "steps": {
            "Step1": {
                "title": "FY2028 coupled-bus single-transformer overload exposure (MWh/yr)",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "FY2028 causal 3-quarter preventive corridor-maintenance savings (MWh/yr)",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "FY2028 gross unmitigated storm exposure and 28-trailer Mobile GenSet offset (MWh/yr)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed Jutland-Funen archives",
                "graded_as": "Instruction following",
                "figure": "R1_feeder_daily_rows",
                "depends": [],
                "golden": counts["feeder_daily_rows"],
                "passes": {
                    "quick": {"value": 0, "grade": "missed", "why": "Leaves pre-April-2024 kWh unscaled and ignores NDJSON journal_rev supersession"},
                    "careful": counts["feeder_daily_rows"],
                    "thorough": counts["feeder_daily_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Coupled-bus thermal overload exposure (S1)",
                "graded_as": "Ask 1",
                "step": "Step1",
                "figure": "R2_coupled_overload_mwh",
                "depends": ["R1"],
                "golden": {
                    "full_12": round(r1["golden"][0], 1),
                    "targeted_4": round(r1["golden"][1], 1),
                },
                "bands": {
                    "full_12": [round(bands["S1_Full_Coupled_MWh"][0], 1), round(bands["S1_Full_Coupled_MWh"][1], 1)],
                    "targeted_4": [round(bands["S1_Targeted_Coupled_MWh"][0], 1), round(bands["S1_Targeted_Coupled_MWh"][1], 1)],
                },
                "precedent": ["L93", "L94", "N51", "L140"],
                "passes": {
                    "quick": {"full_12": round(r1["direct"][0], 1), "targeted_4": round(r1["direct"][1], 1)},
                    "careful": {"full_12": round(r1["rigorous"][0], 1), "targeted_4": round(r1["rigorous"][1], 1)},
                    "thorough": {"full_12": round(r1["golden"][0], 1), "targeted_4": round(r1["golden"][1], 1)},
                },
            },
            {
                "id": "R3",
                "name": "Causal 3-quarter corridor maintenance savings (S2)",
                "graded_as": "Ask 2",
                "step": "Step2",
                "figure": "R3_maintenance_avoided_mwh",
                "depends": ["R1"],
                "golden": {
                    "coastal": round(r2["golden"][0], 1),
                    "inland": round(r2["golden"][1], 1),
                },
                "bands": {
                    "coastal": [round(bands["S2_Avoided_Coast_MWh"][0], 1), round(bands["S2_Avoided_Coast_MWh"][1], 1)],
                    "inland": [round(bands["S2_Avoided_Inland_MWh"][0], 1), round(bands["S2_Avoided_Inland_MWh"][1], 1)],
                },
                "precedent": ["L147", "L75", "L76"],
                "passes": {
                    "quick": {"coastal": round(r2["direct"][0], 1), "inland": round(r2["direct"][1], 1)},
                    "careful": {"coastal": round(r2["rigorous"][0], 1), "inland": round(r2["rigorous"][1], 1)},
                    "thorough": {"coastal": round(r2["golden"][0], 1), "inland": round(r2["golden"][1], 1)},
                },
            },
            {
                "id": "R4",
                "name": "Gross storm exposure and 28-trailer GenSet offset (S3)",
                "graded_as": "Ask 3",
                "step": "Step3",
                "figure": "R4_storm_and_genset_mwh",
                "depends": ["R1"],
                "golden": {
                    "gross_gale": round(r3["golden"][0], 1),
                    "gross_sleet": round(r3["golden"][1], 1),
                    "offset_28": round(r3["golden"][2], 1),
                },
                "bands": {
                    "gross_gale": [round(bands["S3_Gross_Gale_MWh"][0], 1), round(bands["S3_Gross_Gale_MWh"][1], 1)],
                    "gross_sleet": [round(bands["S3_Gross_Sleet_MWh"][0], 1), round(bands["S3_Gross_Sleet_MWh"][1], 1)],
                    "offset_28": [round(bands["S3_Offset_28_MWh"][0], 1), round(bands["S3_Offset_28_MWh"][1], 1)],
                },
                "precedent": ["L115", "L61"],
                "passes": {
                    "quick": {
                        "gross_gale": round(r3["direct"][0], 1),
                        "gross_sleet": round(r3["direct"][1], 1),
                        "offset_28": round(r3["direct"][2], 1),
                    },
                    "careful": {
                        "gross_gale": round(r3["rigorous"][0], 1),
                        "gross_sleet": round(r3["rigorous"][1], 1),
                        "offset_28": round(r3["rigorous"][2], 1),
                    },
                    "thorough": {
                        "gross_gale": round(r3["golden"][0], 1),
                        "gross_sleet": round(r3["golden"][1], 1),
                        "offset_28": round(r3["golden"][2], 1),
                    },
                },
            },
            {
                "id": "R5",
                "name": "2028 four-proposal Go/Hold/Reject verdicts (REC)",
                "graded_as": "Recommendation",
                "figure": "call_verdict_list",
                "depends": ["R2", "R3", "R4"],
                "golden": g_verdict_list,
                "ordered": True,
                "precedent": ["L140", "L93", "L147", "L115"],
                "passes": {
                    "quick": {"value": _vlist(direct_props), "grade": "missed", "why": "Direct shortcuts flip P1 to APPROVE, P2 to APPROVE, and P3 to REJECT"},
                    "careful": {"value": _vlist(rig_props), "grade": "missed", "why": "Rigorous standard routes flip P1 to HOLD, P2 to APPROVE, and P3 to REJECT"},
                    "thorough": g_verdict_list,
                },
            },
        ],
        "hints": [
            {
                "sentence": "2028 single-bank substation bus-tie consolidation activates convex cross-feeder thermal overload on joint bus loading that routine split-bus CV and shoulder-season averages mask",
                "rescues": ["R2"],
            },
            {
                "sentence": "Emergency storm repairs crowd out preventive overhead corridor maintenance on stressed feeders, so 3-quarter cumulative savings require distributed-lag 2SLS using municipal permits",
                "rescues": ["R3"],
            },
            {
                "sentence": "Reported 2021-2025 regulatory storm ENS already nets out T+1 settled emergency islanding from the expanding Mobile GenSet fleet",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "Golden (cubic coupled-bus + 3-lag permit 2SLS + T+1 GenSet empirical replay)", "answer": g_verdict_list, "golden": True},
            {"name": "Direct (zero coupled overload + lag-0 OLS + net regulatory storm ENS)", "answer": _vlist(direct_props)},
            {"name": "Rigorous standard (pooled L_sib split-bus CV + 3-lag TWFE OLS + 2023-25 net ENS)", "answer": _vlist(rig_props)},
            {"name": "Generous / over-corrected (peak-rate tie + OLS maint + raw TSV add-back)", "answer": _vlist(generous_props)},
            {"name": "Cutoff (L>=1.05 tie indicator + trimmed OLS + 2021-22 net ENS)", "answer": _vlist(cutoff_props)},
            {"name": "Hedge (50% flat tie + midpoint OLS + 30% storm add-back)", "answer": _vlist(hedge_props)},
            {"name": "One-fact S1 only (flat bus_tie dummy)", "answer": _vlist(of_s1)},
            {"name": "One-fact S2 only (same-period lag-0 2SLS)", "answer": _vlist(of_s2)},
            {"name": "One-fact S3 only (raw same-date unstripped TSV add-back)", "answer": _vlist(of_s3)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "cubic_ols + twfe_2sls_3lag + empirical_replay", "answer": g_verdict_list},
                {"name": "cubic_wls + liml_3lag + noint_quad_norm", "answer": _vlist(core.combine_proposals(r1["variants"]["cubic_wls"], r2["variants"]["liml_3lag"], r3["variants"]["noint_quad_norm"]))},
                {"name": "log_open_2stage + gmm_cluster + gamma_glm_addback", "answer": _vlist(core.combine_proposals(r1["variants"]["log_open_2stage"], r2["variants"]["gmm_cluster"], r3["variants"]["gamma_glm_addback"]))},
                {"name": "linw_cubic_linT + twfe_2sls_4lag + gamma_glm_quad", "answer": _vlist(core.combine_proposals(r1["variants"]["linw_cubic_linT"], r2["variants"]["twfe_2sls_4lag"], r3["variants"]["gamma_glm_quad"]))},
                {"name": "two_stage_resid + first_diff_2sls + log_duan_addback", "answer": _vlist(core.combine_proposals(r1["variants"]["two_stage_resid"], r2["variants"]["first_diff_2sls"], r3["variants"]["log_duan_addback"]))},
            ],
            "shortcuts": [
                {"name": "Drop S1 (pooled L_sib split-bus CV)", "answer": _vlist(drop_s1)},
                {"name": "Drop S2 (3-lag TWFE OLS)", "answer": _vlist(drop_s2)},
                {"name": "Drop S3 (2023-25 net regulatory storm ENS)", "answer": _vlist(drop_s3)},
                {"name": "Over-correct S1 (uniform peak-load excess rate)", "answer": _vlist(over_s1)},
                {"name": "Over-correct S2 (same-period lag-0 2SLS)", "answer": _vlist(over_s2)},
                {"name": "Over-correct S3 (raw same-date TSV add-back)", "answer": _vlist(over_s3)},
            ],
            "perturbations": [{"input": p["input"], "answer": p["answer"]} for p in perturbations],
        },
        "factorial": {
            "golden_answer": g_verdict_list,
            "reflex_route": {"answer": _vlist(rig_props)},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Conforming April 2024 kWh->MWh cutover, NDJSON journal_rev, XML permits, and hourly weather rollup",
                    "kind": "reflex",
                    "precedent": ["R192"],
                },
                {
                    "id": "J2",
                    "name": "Convex coupled-bus thermal overload under 2028 substation consolidation (S1)",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L93", "L94", "N51", "L140"],
                    "dropped": {"answer": _vlist(drop_s1), "results_moved": ["R2", "R5"]},
                    "alone": {"answer": _vlist(alone_s1), "results_rescued": ["R2"]},
                },
                {
                    "id": "J3",
                    "name": "3-quarter distributed-lag IV via municipal permits correcting reactive crew crowd-out (S2)",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L147", "L75", "L76"],
                    "dropped": {"answer": _vlist(drop_s2), "results_moved": ["R3", "R5"]},
                    "alone": {"answer": _vlist(alone_s2), "results_rescued": ["R3"]},
                },
                {
                    "id": "J4",
                    "name": "T+1 settlement-aligned Mobile GenSet emergency islanding add-back and fleet-capped replay (S3)",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L115", "L61"],
                    "dropped": {"answer": _vlist(drop_s3), "results_moved": ["R4", "R5"]},
                    "alone": {"answer": _vlist(alone_s3), "results_rescued": ["R4"]},
                },
            ],
        },
    }

    with open(os.path.join(gen_dir, "figures.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(figures, fh, indent=2)
        fh.write("\n")
    with open(os.path.join(gen_dir, "effort.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")

    return figures, effort


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "target")
    figs, _ = run_analysis(tdir)
    print("Cut-pack analysis complete:")
    print("  Graded:", figs["graded"])
    print("  Proposals:", {k: (v["net_value_dkk_m"], v["verdict"]) for k, v in figs["proposals"].items()})
    print("  Cartesian flips:", figs["diagnostics"]["cart_flips"], "of", figs["diagnostics"]["cart_total"])
    print("  S1 mod365 check:", figs["step_details"]["s1_mod365_check"])
    print("  S2 access-days IV check:", figs["step_details"]["s2_access_days_iv_check"])
