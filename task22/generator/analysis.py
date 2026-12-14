#!/usr/bin/env python3
"""Read ONLY target/, conform all multi-format archives, recompute every Step 1/2/3/Combine figure,
verify 0.000 drift against core.py, and emit generator/figures.json and generator/effort.json.
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

UTC_TZ = ZoneInfo("UTC")


def conform_target(target_dir):
    """Parse and conform all operational archives directly from target/ (never importing core world)."""
    counts = {}

    # 1. SQLite asset registry & cutover log
    conn = sqlite3.connect(os.path.join(target_dir, "bto_asset_registry.sqlite"))
    cur = conn.cursor()
    feeders = cur.execute(
        "SELECT feeder_id, legacy_dms_code, feeder_class, county, line_km, served_customers, commissioned_year FROM feeders"
    ).fetchall()
    substations = cur.execute(
        "SELECT substation_id, legacy_dms_code, substation_class, county, rated_mva, der_interconnected_mw, primary_kv FROM substations"
    ).fetchall()
    buses = cur.execute(
        "SELECT bus_id, legacy_dms_code, county, voltage_kv, thermal_rating_mw, commissioned_year FROM buses_110kv"
    ).fetchall()
    bays = cur.execute(
        "SELECT bay_id, legacy_dms_code, parent_bus_id, county, commissioned_year FROM bays_110kv"
    ).fetchall()
    cutover = cur.execute(
        "SELECT system_version, effective_from, effective_to, outage_energy_unit, unit_divisor_to_mwh, "
        "power_load_unit, load_divisor_to_mw FROM schema_cutover_log"
    ).fetchall()
    conn.close()

    div_map = {row[3]: float(row[4]) for row in cutover}        # {"kWh": 1000.0, "MWh": 1.0}
    load_div_map = {row[5]: float(row[6]) for row in cutover}   # {"kW": 1000.0, "MW": 1.0}
    counts["feeders_total"] = len(feeders)
    counts["substations_total"] = len(substations)
    counts["buses_total"] = len(buses)
    counts["bays_total"] = len(bays)

    f_leg2can = {r[1]: r[0] for r in feeders}
    f_class = {r[0]: r[2] for r in feeders}
    s_leg2can = {r[1]: r[0] for r in substations}
    s_meta = {r[0]: {"class": r[2], "county": r[3]} for r in substations}
    bay_leg2can = {r[1]: r[0] for r in bays}

    # 2. Step 1: feeder_annual_outages_2021_2025.csv + county_winter_weather_2021_2025.tsv
    years_5 = [2021, 2022, 2023, 2024, 2025]
    yr_idx = {y: i for i, y in enumerate(years_5)}
    coast_ids = sorted([r[0] for r in feeders if r[2] == "BALTIC_COASTAL"])
    forest_ids = sorted([r[0] for r in feeders if r[2] == "INLAND_FOREST"])
    c_pos = {fid: i for i, fid in enumerate(coast_ids)}
    f_pos = {fid: i for i, fid in enumerate(forest_ids)}

    Y1_c = np.full((len(coast_ids), 5), np.nan)
    Y1_f = np.full((len(forest_ids), 5), np.nan)
    W1_c = np.full((len(coast_ids), 5), np.nan)
    W1_f = np.full((len(forest_ids), 5), np.nan)
    FR1_c = np.full((len(coast_ids), 5), np.nan)
    FR1_f = np.full((len(forest_ids), 5), np.nan)
    PG1_c = np.full((len(coast_ids), 5), np.nan)
    PG1_f = np.full((len(forest_ids), 5), np.nan)

    f_kwh_rows = 0
    f_mwh_rows = 0
    with open(os.path.join(target_dir, "feeder_annual_outages_2021_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            code = row["asset_code"]
            fid = f_leg2can.get(code, code)
            unit = row["energy_unit"]
            val_mwh = float(row["outage_energy_val"]) / div_map[unit]
            if unit == "kWh":
                f_kwh_rows += 1
            else:
                f_mwh_rows += 1
            t = yr_idx[int(row["calendar_year"])]
            if f_class[fid] == "BALTIC_COASTAL":
                Y1_c[c_pos[fid], t] = val_mwh
            else:
                Y1_f[f_pos[fid], t] = val_mwh

    wx_rows = 0
    with open(os.path.join(target_dir, "county_winter_weather_2021_2025.tsv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            wx_rows += 1
            fid = row["feeder_id"]
            t = yr_idx[int(row["calendar_year"])]
            wv = float(row["winter_wind_icing_idx"])
            frv = float(row["freezing_rain_hours"])
            pgv = float(row["peak_gust_ms"])
            if f_class[fid] == "BALTIC_COASTAL":
                W1_c[c_pos[fid], t] = wv
                FR1_c[c_pos[fid], t] = frv
                PG1_c[c_pos[fid], t] = pgv
            else:
                W1_f[f_pos[fid], t] = wv
                FR1_f[f_pos[fid], t] = frv
                PG1_f[f_pos[fid], t] = pgv

    assert not np.isnan(Y1_c).any() and not np.isnan(Y1_f).any()
    assert not np.isnan(W1_c).any() and not np.isnan(W1_f).any()
    assert not np.isnan(FR1_c).any() and not np.isnan(FR1_f).any()
    counts["feeder_annual_rows"] = f_kwh_rows + f_mwh_rows
    counts["feeder_legacy_kwh_rows"] = f_kwh_rows
    counts["feeder_gridpulse_mwh_rows"] = f_mwh_rows
    counts["weather_tsv_rows"] = wx_rows
    counts["coastal_feeders"] = len(coast_ids)
    counts["forest_feeders"] = len(forest_ids)

    # 3. Step 2: substation_weekly_der_outages_2022_2025.csv + der_inverter_reverse_flow_2022_2025.jsonl
    months_48 = [f"{y:04d}-{m:02d}" for y in range(2022, 2026) for m in range(1, 13)]
    mo_idx = {ym: i for i, ym in enumerate(months_48)}
    sub_ids = sorted(s_meta.keys())
    s_pos = {sid: i for i, sid in enumerate(sub_ids)}
    county_names = sorted({s_meta[sid]["county"] for sid in sub_ids})
    cty_idx = {c: i for i, c in enumerate(county_names)}
    county_arr = np.array([cty_idx[s_meta[sid]["county"]] for sid in sub_ids], dtype=int)
    is_hub_arr = np.array([1 if s_meta[sid]["class"] == "REGIONAL_HUB" else 0 for sid in sub_ids], dtype=int)

    Y2_sum = np.zeros((len(sub_ids), 48))
    Z2_sum = np.zeros((len(sub_ids), 48))
    wk_cnt = np.zeros((len(sub_ids), 48), dtype=int)
    sub_wk_kwh = 0
    sub_wk_mwh = 0
    with open(os.path.join(target_dir, "substation_weekly_der_outages_2022_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            code = row["asset_code"]
            sid = s_leg2can.get(code, code)
            ym = row["year_month"]
            assert row["period_start_date"][:7] == ym and row["period_end_date"][:7] == ym
            unit = row["severity_unit"]
            val_mwh = float(row["outage_severity_val"]) / div_map[unit]
            if unit == "kWh":
                sub_wk_kwh += 1
            else:
                sub_wk_mwh += 1
            i, m = s_pos[sid], mo_idx[ym]
            Y2_sum[i, m] += val_mwh
            Z2_sum[i, m] += float(row["weather_load_idx"])
            wk_cnt[i, m] += 1
    assert np.all(wk_cnt == 4)
    Y2 = np.round(Y2_sum, 3)
    Z2 = np.round(Z2_sum / 4.0, 4)

    # Collapse NDJSON to max(rev_seq) per (substation_id, year_month)
    ndjson_lines = 0
    ndjson_provisional = 0
    best_rev = {}
    with open(os.path.join(target_dir, "der_inverter_reverse_flow_2022_2025.jsonl"), "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            ndjson_lines += 1
            rec = json.loads(line)
            if rec["settlement_status"] == "PROVISIONAL":
                ndjson_provisional += 1
            key = (rec["substation_id"], rec["year_month"])
            prev = best_rev.get(key)
            if prev is None or int(rec["rev_seq"]) > prev[0]:
                best_rev[key] = (int(rec["rev_seq"]), float(rec["der_export_index"]))
    X2 = np.full((len(sub_ids), 48), np.nan)
    for (sid, ym), (_, xv) in best_rev.items():
        X2[s_pos[sid], mo_idx[ym]] = xv
    assert not np.isnan(X2).any()
    counts["substation_weekly_rows"] = sub_wk_kwh + sub_wk_mwh
    counts["substation_legacy_kwh_rows"] = sub_wk_kwh
    counts["substation_gridpulse_mwh_rows"] = sub_wk_mwh
    counts["substation_monthly_cells"] = len(sub_ids) * 48
    counts["ndjson_total_lines"] = ndjson_lines
    counts["ndjson_superseded_provisional"] = ndjson_provisional
    counts["ndjson_settled_cells"] = len(best_rev)

    # 4. Step 3: grid_110kv_bay_protection_register.xml + grid_110kv_bay_contingencies_2023_2025.csv + bto_2028_adequacy_plan.xlsx
    bay_class_map = {}
    tree = ET.parse(os.path.join(target_dir, "grid_110kv_bay_protection_register.xml"))
    for el in tree.getroot().findall(".//bay"):
        bay_class_map[el.attrib["bay_id"]] = el.attrib["bay_class"]
    assert len(bay_class_map) == len(bays)

    line_bay_ids = sorted([bid for bid, cls in bay_class_map.items() if cls == "LINE_BAY"])
    xfmr_bay_ids = sorted([bid for bid, cls in bay_class_map.items() if cls == "XFMR_BAY"])
    lb_pos = {bid: i for i, bid in enumerate(line_bay_ids)}
    xb_pos = {bid: i for i, bid in enumerate(xfmr_bay_ids)}
    winters_3 = [2023, 2024, 2025]
    w_idx = {y: i for i, y in enumerate(winters_3)}

    S3_l = np.full((len(line_bay_ids), 3), -1, dtype=int)
    X3_l = np.full((len(line_bay_ids), 3), np.nan)
    Z3_l = np.full((len(line_bay_ids), 3), np.nan)
    S3_x = np.full((len(xfmr_bay_ids), 3), -1, dtype=int)
    X3_x = np.full((len(xfmr_bay_ids), 3), np.nan)
    Z3_x = np.full((len(xfmr_bay_ids), 3), np.nan)

    bay_csv_rows = 0
    bay_legacy_kw_rows = 0
    bay_gridpulse_mw_rows = 0
    with open(os.path.join(target_dir, "grid_110kv_bay_contingencies_2023_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            bay_csv_rows += 1
            code = row["asset_code"]
            bid = bay_leg2can.get(code, code)
            unit = row["load_unit"]
            load_mw = float(row["bay_peak_load_val"]) / load_div_map[unit]
            if unit == "kW":
                bay_legacy_kw_rows += 1
            else:
                bay_gridpulse_mw_rows += 1
            # Validate ISO/Europe-Vilnius -> UTC timestamp parsing
            dt_utc = dt.datetime.fromisoformat(row["peak_cycle_ts"].replace("Z", "+00:00")).astimezone(UTC_TZ)
            wyr = int(row["winter_year"])
            assert dt_utc.year == wyr
            t = w_idx[wyr]
            sev = int(row["contingency_severity_tier"])
            zv = float(row["winter_ice_load_idx"])
            if bay_class_map[bid] == "LINE_BAY":
                i = lb_pos[bid]
                S3_l[i, t] = sev
                X3_l[i, t] = load_mw
                Z3_l[i, t] = zv
            else:
                i = xb_pos[bid]
                S3_x[i, t] = sev
                X3_x[i, t] = load_mw
                Z3_x[i, t] = zv
    assert (S3_l >= 0).all() and (S3_x >= 0).all()
    assert not np.isnan(X3_l).any() and not np.isnan(X3_x).any()
    assert not np.isnan(Z3_l).any() and not np.isnan(Z3_x).any()

    # Read 2028 adequacy plan workbook
    wb = openpyxl.load_workbook(os.path.join(target_dir, "bto_2028_adequacy_plan.xlsx"), data_only=False)
    ws_tx = wb["01_2028_Transmission_Plan"]
    tx_plan = {}
    for r in (5, 6):
        cls_lbl = ws_tx.cell(r, 1).value
        tx_plan[cls_lbl] = {
            "n_bays_2028": int(ws_tx.cell(r, 2).value),
            "dL_mw": float(ws_tx.cell(r, 3).value),
            "cum_p0": [float(ws_tx.cell(r, 4).value), float(ws_tx.cell(r, 5).value), float(ws_tx.cell(r, 6).value)],
        }
    tier_mwh = [float(ws_tx.cell(r, 3).value) for r in range(11, 15)]
    assert np.allclose(tier_mwh, core.S3_TIER_MWH)
    assert tx_plan["LINE_BAY"]["n_bays_2028"] == core.S3_CFG["line"]["n_bays_2028"]
    assert tx_plan["XFMR_BAY"]["n_bays_2028"] == core.S3_CFG["xfmr"]["n_bays_2028"]

    ws_der = wb["02_2028_DER_Targets"]
    der_plan = {}
    for r in (5, 6):
        der_plan[ws_der.cell(r, 1).value] = {
            "delta_x": float(ws_der.cell(r, 2).value),
            "y0": float(ws_der.cell(r, 3).value),
            "weight": float(ws_der.cell(r, 4).value),
        }
    ws_dist = wb["03_Distribution_Reference"]
    e_dist_ref = float(ws_dist.cell(4, 2).value)
    ws_db = wb["04_Statutory_Deadband"]
    db_lo = float(ws_db.cell(4, 2).value)
    db_hi = float(ws_db.cell(5, 2).value)
    wb.close()

    counts["bay_contingency_rows"] = bay_csv_rows
    counts["bay_legacy_kw_rows"] = bay_legacy_kw_rows
    counts["bay_gridpulse_mw_rows"] = bay_gridpulse_mw_rows
    counts["line_bays"] = len(line_bay_ids)
    counts["xfmr_bays"] = len(xfmr_bay_ids)
    counts["xml_protection_bays"] = len(bay_class_map)

    # Also record distractor row counts (excluded from estimation)
    nb_data = json.load(open(os.path.join(target_dir, "nordbalt_hvdc_market_flows_2022_2025.json"), "r", encoding="utf-8"))
    counts["distractor_nordbalt_days"] = len(nb_data["daily_flows"])
    wb_chp = openpyxl.load_workbook(os.path.join(target_dir, "vilnius_kaunas_chp_district_heating_2022_2025.xlsx"), read_only=True)
    counts["distractor_chp_rows"] = sum(1 for _ in wb_chp["Monthly_Thermal_Dispatch"].iter_rows(min_row=5))
    wb_chp.close()

    return {
        "counts": counts,
        "s1": {
            "coast": {"Y": Y1_c, "W": W1_c, "FR": FR1_c, "PG": PG1_c},
            "forest": {"Y": Y1_f, "W": W1_f, "FR": FR1_f, "PG": PG1_f},
        },
        "s2": {"Y": Y2, "X": X2, "Z": Z2, "county": county_arr, "is_hub": is_hub_arr},
        "s3": {
            "line": {"S": S3_l, "X": X3_l, "Z": Z3_l},
            "xfmr": {"S": S3_x, "X": X3_x, "Z": Z3_x},
        },
        "plan": {
            "tx": tx_plan,
            "tier_mwh": tier_mwh,
            "der": der_plan,
            "e_dist_ref": e_dist_ref,
            "deadband": [db_lo, db_hi],
        },
    }


def run_analysis(task_dir):
    target_dir = os.path.join(task_dir, "target")
    gen_dir = os.path.join(task_dir, "generator")
    cf = conform_target(target_dir)

    # Run core estimators strictly on conformed target/ arrays!
    r1 = core.solve_step1(cf)
    r2 = core.solve_step2(cf)
    r3 = core.solve_step3(cf)

    # Verify ZERO drift against core.build_spec(SEED_DEFAULT)
    spec_ref, meta_ref = core.build_spec(core.SEED_DEFAULT)
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    g1_ref, g2_ref, g3_ref = meta_ref["r1"]["golden"], meta_ref["r2"]["golden"], meta_ref["r3"]["golden"]
    assert abs(g1["coast"] - g1_ref["coast"]) < 1e-6, f"S1 coast drift: {g1['coast']} vs {g1_ref['coast']}"
    assert abs(g1["forest"] - g1_ref["forest"]) < 1e-6, f"S1 forest drift: {g1['forest']} vs {g1_ref['forest']}"
    assert abs(g2["m_ring"] - g2_ref["m_ring"]) < 1e-8, f"S2 ring drift: {g2['m_ring']} vs {g2_ref['m_ring']}"
    assert abs(g2["m_hub"] - g2_ref["m_hub"]) < 1e-8, f"S2 hub drift: {g2['m_hub']} vs {g2_ref['m_hub']}"
    assert abs(g3["T_line"] - g3_ref["T_line"]) < 1e-6, f"S3 T_line drift: {g3['T_line']} vs {g3_ref['T_line']}"
    assert abs(g3["T_xfmr"] - g3_ref["T_xfmr"]) < 1e-6, f"S3 T_xfmr drift: {g3['T_xfmr']} vs {g3_ref['T_xfmr']}"
    assert abs(g3["T_2028"] - g3_ref["T_2028"]) < 1e-6, f"S3 T_2028 drift: {g3['T_2028']} vs {g3_ref['T_2028']}"

    cmb_g = core.combine_system(g1, g2, g3)
    g_tup, g_lbl = core.call_label(cmb_g)
    assert g_lbl == "HOLD_BASELINE"

    # Full 16 x 16 x 13 = 3,328 Cartesian sweep on cut pack
    flips = 0
    total_cart = 0
    min_m_lo = float("inf")
    min_m_hi = float("inf")
    for k1, v1 in r1["variants"].items():
        for k2, v2 in r2["variants"].items():
            for k3, v3 in r3["variants"].items():
                cv = core.combine_system(v1, v2, v3)
                total_cart += 1
                if core.call_label(cv)[0] != g_tup:
                    flips += 1
                min_m_lo = min(min_m_lo, cv["System_LCB_95"] - core.DEADBAND_LINES[0])
                min_m_hi = min(min_m_hi, core.DEADBAND_LINES[1] - cv["System_UCB_95"])
    assert flips == 0 and total_cart == 3328, f"flips={flips} total_cart={total_cart}"

    # SE robustness checks (0.80x..1.50x + linear Delta)
    se_checks = {}
    for mult_se in (0.80, 1.00, 1.25, 1.50):
        c_se = core.combine_system(g1, g2, g3, se_scale=mult_se)
        se_checks[f"log_delta_{mult_se:.2f}x"] = {
            "lcb": round(c_se["System_LCB_95"], 1),
            "ucb": round(c_se["System_UCB_95"], 1),
            "verdict": core.call_label(c_se)[1],
        }
    c_lin = {
        "System_LCB_95": cmb_g["E_point"] * (1.0 - core.Z_95 * cmb_g["rel_se"]),
        "System_UCB_95": cmb_g["E_point"] * (1.0 + core.Z_95 * cmb_g["rel_se"]),
    }
    se_checks["linear_delta_1.00x"] = {
        "lcb": round(c_lin["System_LCB_95"], 1),
        "ucb": round(c_lin["System_UCB_95"], 1),
        "verdict": core.call_label(c_lin)[1],
    }
    assert all(v["verdict"] == "HOLD_BASELINE" for v in se_checks.values())

    # 1a. Canonical single-IV Anderson-Hsiao Diff-IV (IV = y_{t-2} alone)
    s1_ah_single = {}
    for cls_k in ("coast", "forest"):
        Yk, Wk = cf["s1"][cls_k]["Y"], cf["s1"][cls_k]["W"]
        Ymk = core._year_dm(Yk)
        dY1k = core._year_dm(np.diff(Yk[:, 1:], axis=1))
        dYlk = core._year_dm(np.diff(Yk[:, :-1], axis=1))
        dW1k = core._year_dm(np.diff(Wk[:, 1:], axis=1))
        Z1k = np.column_stack([Ymk[:, :-2].ravel(), dW1k.ravel()])
        X1k = np.column_stack([dYlk.ravel(), dW1k.ravel()])
        b1k = np.linalg.lstsq(Z1k @ np.linalg.lstsq(Z1k, X1k, rcond=None)[0], dY1k.ravel(), rcond=None)[0]
        s1_ah_single[cls_k] = round(float(core._s1_carryover(Yk, Wk, *b1k)[0]), 1)

    # 1b. T=2 TWFE distributed-lag OLS on freezing_rain_hours (decoupled from feeder W -> RELEASE_STANDBY)
    s1_frz_dl = {}
    for cls_k in ("coast", "forest"):
        Yk, Wk, FRk, PGk = cf["s1"][cls_k]["Y"], cf["s1"][cls_k]["W"], cf["s1"][cls_k]["FR"], cf["s1"][cls_k]["PG"]
        dy = Yk[:, 4] - Yk[:, 3]
        d_fr0, d_fr1, d_fr2, d_fr3 = FRk[:, 4] - FRk[:, 3], FRk[:, 3] - FRk[:, 2], FRk[:, 2] - FRk[:, 1], FRk[:, 1] - FRk[:, 0]
        d_w0, d_p0 = Wk[:, 4] - Wk[:, 3], PGk[:, 4] - PGk[:, 3]
        X_fr = np.column_stack([np.ones(len(dy)), d_fr0, d_fr1, d_fr2, d_fr3, d_w0, d_p0])
        b_fr = np.linalg.lstsq(X_fr, dy, rcond=None)[0]
        fr_exc = float(np.sum(FRk[:, 4] - np.mean(FRk[:, 1:4], axis=1)))
        c_fr = float(max(0.0, (fr_exc / 3.0) * (b_fr[2] + b_fr[3] + b_fr[4])))
        s1_frz_dl[cls_k] = round(c_fr, 1)
    f_frz = 1.0 + (s1_frz_dl["coast"] + s1_frz_dl["forest"]) / core.S1_DIST_REF_MWH
    cmb_frz_dl = core.combine_system({"F_carry": f_frz, "se_F": g1["se_F"] * 0.6}, g2, g3)

    # 1b-ii. Canonical textbook y-lags-only AB2 Diff-GMM, collapsed-weather AB2, COMFAC test (L153), and shock basis
    s1_ab2_yonly = {}
    s1_ab2_collapsed_w = {}
    s1_shock_innov = {}
    s1_shock_raw = {}
    s1_raw_carry = {}
    s1_comfac_z = {}
    for cls_k, rho_g_k in [("coast", r1["diag"]["rho_g"][0]), ("forest", r1["diag"]["rho_g"][1])]:
        Yk, Wk = cf["s1"][cls_k]["Y"], cf["s1"][cls_k]["W"]
        Nk = Yk.shape[0]
        dY1k = core._year_dm(np.diff(Yk[:, 1:], axis=1))
        dYlk = core._year_dm(np.diff(Yk[:, :-1], axis=1))
        dW1k = core._year_dm(np.diff(Wk[:, 1:], axis=1))
        dWlk = core._year_dm(np.diff(Wk[:, :-1], axis=1))
        Ymk = core._year_dm(Yk)
        Wmk = core._year_dm(Wk)
        eq_Z = [
            np.column_stack([Ymk[:, 0], dW1k[:, 0]]),
            np.column_stack([Ymk[:, 0], Ymk[:, 1], dW1k[:, 1]]),
            np.column_stack([Ymk[:, 0], Ymk[:, 1], Ymk[:, 2], dW1k[:, 2]]),
        ]
        cols_z = [z.shape[1] for z in eq_Z]
        Kz = sum(cols_z)
        Zx = np.zeros((Kz, 2))
        Zy = np.zeros(Kz)
        H1 = np.zeros((Kz, Kz))
        off = 0
        for t_i, Zt in enumerate(eq_Z):
            k_i = Zt.shape[1]
            Xt_i = np.column_stack([dYlk[:, t_i], dW1k[:, t_i]])
            Zx[off:off+k_i] = Zt.T @ Xt_i
            Zy[off:off+k_i] = Zt.T @ dY1k[:, t_i]
            H1[off:off+k_i, off:off+k_i] = 2.0 * (Zt.T @ Zt)
            if t_i > 0:
                Zp = eq_Z[t_i - 1]
                kp = Zp.shape[1]
                H1[off:off+k_i, off-kp:off] = -(Zt.T @ Zp)
                H1[off-kp:off, off:off+k_i] = -(Zp.T @ Zt)
            off += k_i
        W1m = np.linalg.pinv(H1)
        b1_y = np.linalg.solve(Zx.T @ W1m @ Zx, Zx.T @ W1m @ Zy)
        g_i = np.zeros((Nk, Kz))
        off = 0
        for t_i, Zt in enumerate(eq_Z):
            k_i = Zt.shape[1]
            e_t = dY1k[:, t_i] - b1_y[0] * dYlk[:, t_i] - b1_y[1] * dW1k[:, t_i]
            g_i[:, off:off+k_i] = Zt * e_t[:, None]
            off += k_i
        S_mom = g_i.T @ g_i
        W2m = np.linalg.pinv(S_mom)
        b2_y = np.linalg.solve(Zx.T @ W2m @ Zx, Zx.T @ W2m @ Zy)
        c_yonly, _ = core._s1_carryover(Yk, Wk, b2_y[0], b2_y[1])
        s1_ab2_yonly[cls_k] = round(float(c_yonly), 1)

        # Collapsed weather instruments (6 lagged-Y cols + 3 shared weather cols W_{t-2}, W_{t-1}, dW_t)
        H_cw = 2.0 * np.eye(3) - np.eye(3, k=1) - np.eye(3, k=-1)
        Zi_cw = np.zeros((Nk, 3, 9))
        Zi_cw[:, 0, 0] = Ymk[:, 0]
        Zi_cw[:, 1, 1] = Ymk[:, 0]; Zi_cw[:, 1, 2] = Ymk[:, 1]
        Zi_cw[:, 2, 3] = Ymk[:, 0]; Zi_cw[:, 2, 4] = Ymk[:, 1]; Zi_cw[:, 2, 5] = Ymk[:, 2]
        for t_i in range(3):
            Zi_cw[:, t_i, 6] = Wmk[:, t_i]
            Zi_cw[:, t_i, 7] = Wmk[:, t_i + 1]
            Zi_cw[:, t_i, 8] = dW1k[:, t_i]
        ZX_cw = np.zeros((9, 2)); Zy_cw = np.zeros(9); ZHZ_cw = np.zeros((9, 9))
        for i_f in range(Nk):
            Zi = Zi_cw[i_f]
            Xi = np.column_stack([dYlk[i_f], dW1k[i_f]])
            ZX_cw += Zi.T @ Xi
            Zy_cw += Zi.T @ dY1k[i_f]
            ZHZ_cw += Zi.T @ H_cw @ Zi
        W1_cw = np.linalg.pinv(ZHZ_cw)
        b1_cw = np.linalg.solve(ZX_cw.T @ W1_cw @ ZX_cw, ZX_cw.T @ W1_cw @ Zy_cw)
        Om_cw = np.zeros((9, 9))
        for i_f in range(Nk):
            ei = dY1k[i_f] - b1_cw[0] * dYlk[i_f] - b1_cw[1] * dW1k[i_f]
            gi = Zi_cw[i_f].T @ ei
            Om_cw += np.outer(gi, gi)
        W2_cw = np.linalg.pinv(Om_cw)
        b2_cw = np.linalg.solve(ZX_cw.T @ W2_cw @ ZX_cw, ZX_cw.T @ W2_cw @ Zy_cw)
        c_cw, _ = core._s1_carryover(Yk, Wk, b2_cw[0], b2_cw[1])
        s1_ab2_collapsed_w[cls_k] = round(float(c_cw), 1)

        # Sargan-Hendry COMFAC test (H0: b_wlag + rho * b_w = 0 under static FE + AR(1)-error model)
        X_cf = np.column_stack([dYlk.ravel(), dW1k.ravel(), dWlk.ravel()])
        Z_cf = np.column_stack([Ymk[:, :-2].ravel(), Wmk[:, :-2].ravel(), dW1k.ravel(), dWlk.ravel()])
        PzX = Z_cf @ np.linalg.lstsq(Z_cf, X_cf, rcond=None)[0]
        b_cf = np.linalg.lstsq(PzX, dY1k.ravel(), rcond=None)[0]
        e_cf = (dY1k.ravel() - X_cf @ b_cf).reshape(Nk, 3)
        bread = np.linalg.inv(PzX.T @ PzX)
        meat = np.zeros((3, 3))
        for i_f in range(Nk):
            sc_i = PzX[i_f * 3:(i_f + 1) * 3].T @ e_cf[i_f]
            meat += np.outer(sc_i, sc_i)
        V_cf = bread @ meat @ bread
        g_cf = float(b_cf[2] + b_cf[0] * b_cf[1])
        dg = np.array([b_cf[1], b_cf[0], 1.0])
        s1_comfac_z[cls_k] = round(float(abs(g_cf) / np.sqrt(max(float(dg @ V_cf @ dg), 1e-12))), 2)

        mult_g_k = float(rho_g_k + rho_g_k**2 + rho_g_k**3)
        s1_shock_innov[cls_k] = round(float(3.0 * g1[cls_k] / mult_g_k), 1)
        raw_s = float(np.sum(Yk[:, 4] - np.mean(Yk[:, 1:4], axis=1)))
        s1_shock_raw[cls_k] = round(raw_s, 1)
        s1_raw_carry[cls_k] = round(float((mult_g_k / 3.0) * raw_s), 1)

    # Graded bands from core.py spec_ref (ensure >= 3.1% each side and cover single-IV AH and y-lags-only AB2)
    bands = {fig["id"]: [round(fig["band"][0], 4), round(fig["band"][1], 4)] for fig in spec_ref["figures"]}
    bands["S1_Coastal_Carryover_MWh"] = [
        round(min(bands["S1_Coastal_Carryover_MWh"][0], s1_ah_single["coast"] - 30.0, s1_ab2_yonly["coast"] - 30.0, g1["coast"] * 0.968), 1),
        round(max(bands["S1_Coastal_Carryover_MWh"][1], s1_ah_single["coast"] + 30.0, s1_ab2_yonly["coast"] + 30.0, g1["coast"] * 1.032, 4480.0), 1),
    ]
    bands["S1_Forest_Carryover_MWh"] = [
        round(min(bands["S1_Forest_Carryover_MWh"][0], s1_ah_single["forest"] - 30.0, s1_ab2_yonly["forest"] - 30.0, g1["forest"] * 0.968), 1),
        round(max(bands["S1_Forest_Carryover_MWh"][1], s1_ah_single["forest"] + 30.0, s1_ab2_yonly["forest"] + 30.0, g1["forest"] * 1.032), 1),
    ]

    # 1c. Strict 2021-2023-trained 2024 out-of-sample Coastal 1-step RMSE (TWFE vs AB)
    Yc, Wc = cf["s1"]["coast"]["Y"], cf["s1"]["coast"]["W"]
    Ytr, Wtr = Yc[:, :3], Wc[:, :3]
    c_tw_tr = np.linalg.lstsq(
        np.column_stack([core._tw_dm(Ytr[:, :-1]).ravel(), core._tw_dm(Wtr[:, 1:]).ravel()]),
        core._tw_dm(Ytr[:, 1:]).ravel(), rcond=None,
    )[0]
    Ymt, Wmt = core._year_dm(Ytr), core._year_dm(Wtr)
    dY1t, dYlt, dW1t = core._year_dm(Ytr[:, 2] - Ytr[:, 1]), core._year_dm(Ytr[:, 1] - Ytr[:, 0]), core._year_dm(Wtr[:, 2] - Wtr[:, 1])
    Zt_tr = np.column_stack([Ymt[:, 0], Wmt[:, 0], Wmt[:, 1], dW1t])
    Xt_tr = np.column_stack([dYlt, dW1t])
    b_ab_tr = np.linalg.lstsq(Zt_tr @ np.linalg.lstsq(Zt_tr, Xt_tr, rcond=None)[0], dY1t, rcond=None)[0]
    a_tw_tr = (Ytr[:, 1:] - c_tw_tr[0] * Ytr[:, :-1] - c_tw_tr[1] * Wtr[:, 1:]).mean(axis=1)
    a_ab_tr = (Ytr[:, 1:] - b_ab_tr[0] * Ytr[:, :-1] - b_ab_tr[1] * Wtr[:, 1:]).mean(axis=1)
    err_oos_tw = Yc[:, 3] - (a_tw_tr + c_tw_tr[0] * Yc[:, 2] + c_tw_tr[1] * Wc[:, 3])
    err_oos_ab = Yc[:, 3] - (a_ab_tr + b_ab_tr[0] * Yc[:, 2] + b_ab_tr[1] * Wc[:, 3])
    s1_oos_twfe_2024 = round(float(np.sqrt(np.mean((err_oos_tw - err_oos_tw.mean()) ** 2))), 3)
    s1_oos_ab2_2024 = round(float(np.sqrt(np.mean((err_oos_ab - err_oos_ab.mean()) ** 2))), 3)

    # 2a. Rank-3 Bai IFE empirical Marchenko-Pastur edge, CD_abs, signed CD, Pesaran scaled LM, small-lambda nuclear norm, Pesaran CCEP
    Y2, X2, Z2, cty2, ih2 = cf["s2"]["Y"], cf["s2"]["X"], cf["s2"]["Z"], cf["s2"]["county"], cf["s2"]["is_hub"]
    N2, T2 = Y2.shape
    Ycm2, Xcm2, Zcm2 = core._cty_month_dm(Y2, cty2), core._cty_month_dm(X2, cty2), core._cty_month_dm(Z2, cty2)
    Acm2 = np.column_stack([(Xcm2 * (ih2 == 0)[:, None]).ravel(), (Xcm2 * (ih2 == 1)[:, None]).ravel(), Zcm2.ravel()])
    bcm2 = np.linalg.lstsq(Acm2, Ycm2.ravel(), rcond=None)[0]
    R_cm2 = Ycm2 - (Acm2 @ bcm2).reshape(N2, T2)
    Yd2, Xd2, Zd2 = core._tw_dm(Y2), core._tw_dm(X2), core._tw_dm(Z2)
    _, se2_g, R_g2, _, _ = core._bai_ife(Yd2, Xd2, Zd2, ih2, rank=3)
    s2_mp_edge_emp = round(float(R_g2.std(ddof=1) * (np.sqrt(N2) + np.sqrt(T2))), 1)

    def _cs_diag(R):
        Rn = R - R.mean(axis=1, keepdims=True)
        Rn = Rn / np.maximum(np.linalg.norm(Rn, axis=1, keepdims=True), 1e-12)
        C = Rn @ Rn.T
        r_up = C[np.triu_indices(N2, 1)]
        cd_abs = float(np.sqrt(2.0 * T2 / (N2 * (N2 - 1))) * np.sum(np.abs(r_up)))
        cd_sgn = float(np.sqrt(2.0 * T2 / (N2 * (N2 - 1))) * np.sum(r_up))
        lm_sc = float(np.sqrt(1.0 / (N2 * (N2 - 1))) * np.sum(T2 * (r_up ** 2) - 1.0))
        return round(cd_abs, 1), round(cd_sgn, 2), round(lm_sc, 1 if lm_sc > 50 else 2)

    cd_abs_twfe, cd_sgn_twfe, lm_sc_twfe = _cs_diag(R_cm2)
    cd_abs_gold, cd_sgn_gold, lm_sc_gold = _cs_diag(R_g2)

    # Small-penalty (lambda=3.0) top-3 subspace debiased nuclear-norm IFE
    Xr2, Xh2 = Xd2 * (ih2 == 0)[:, None], Xd2 * (ih2 == 1)[:, None]
    Ad2 = np.column_stack([Xr2.ravel(), Xh2.ravel(), Zd2.ravel()])
    bn2 = np.linalg.lstsq(Ad2, Yd2.ravel(), rcond=None)[0]
    Ln2 = np.zeros((N2, T2))
    for _ in range(140):
        un, sn, vtn = np.linalg.svd(Yd2 - (Ad2 @ bn2).reshape(N2, T2), full_matrices=False)
        Ln2 = (un * np.maximum(sn - 3.0, 0.0)) @ vtn
        bn2 = np.linalg.lstsq(Ad2, (Yd2 - Ln2).ravel(), rcond=None)[0]
    un, _, vtn = np.linalg.svd(Ln2, full_matrices=False)
    Uk3, Vk3 = un[:, :3], vtn[:3, :].T
    def _proj_o3(M):
        t = M - Uk3 @ (Uk3.T @ M)
        return t - (t @ Vk3) @ Vk3.T
    Ap3 = np.column_stack([_proj_o3(Xr2).ravel(), _proj_o3(Xh2).ravel(), _proj_o3(Zd2).ravel()])
    b_nuc_sm = np.linalg.lstsq(Ap3, _proj_o3(Yd2).ravel(), rcond=None)[0]
    s2_nuc_small = [
        round(float(1.0 + b_nuc_sm[0] * core.S2_DX_RING / core.S2_Y0_RING), 3),
        round(float(1.0 + b_nuc_sm[1] * core.S2_DX_HUB / core.S2_Y0_HUB), 3),
    ]

    # Additional Step 2 rebuildability checks: global tw(X*I_c) rank-3 IFE, separate-class N=80 rank-3 IFE, and 1-stage FWL PC(X) k=2
    Xr2_g, Xh2_g = core._tw_dm(X2 * (ih2 == 0)[:, None]), core._tw_dm(X2 * (ih2 == 1)[:, None])
    Ad2_g = np.column_stack([Xr2_g.ravel(), Xh2_g.ravel(), Zd2.ravel()])
    bg_xi = np.linalg.lstsq(Ad2_g, Yd2.ravel(), rcond=None)[0]
    for _ in range(160):
        ug, sg, vtg = np.linalg.svd(Yd2 - (Ad2_g @ bg_xi).reshape(N2, T2), full_matrices=False)
        Lg = (ug[:, :3] * sg[:3]) @ vtg[:3, :]
        bg_xi = np.linalg.lstsq(Ad2_g, (Yd2 - Lg).ravel(), rcond=None)[0]
    s2_tw_xi = [
        round(float(1.0 + bg_xi[0] * core.S2_DX_RING / core.S2_Y0_RING), 3),
        round(float(1.0 + bg_xi[1] * core.S2_DX_HUB / core.S2_Y0_HUB), 3),
    ]
    b_sep = []
    for cls_v in (0, 1):
        msk = (ih2 == cls_v)
        Ys, Xs, Zs = core._tw_dm(Y2[msk]), core._tw_dm(X2[msk]), core._tw_dm(Z2[msk])
        As = np.column_stack([Xs.ravel(), Zs.ravel()])
        bs = np.linalg.lstsq(As, Ys.ravel(), rcond=None)[0]
        for _ in range(160):
            us, ss, vts = np.linalg.svd(Ys - (As @ bs).reshape(Ys.shape), full_matrices=False)
            Ls = (us[:, :3] * ss[:3]) @ vts[:3, :]
            bs = np.linalg.lstsq(As, (Ys - Ls).ravel(), rcond=None)[0]
        b_sep.append(float(bs[0]))
    s2_sep_class = [
        round(float(1.0 + b_sep[0] * core.S2_DX_RING / core.S2_Y0_RING), 3),
        round(float(1.0 + b_sep[1] * core.S2_DX_HUB / core.S2_Y0_HUB), 3),
    ]
    _, _, vt_x2 = np.linalg.svd(Xd2, full_matrices=False)
    Vx2 = vt_x2[:2, :].T
    def _px2(M):
        return M - (M @ Vx2) @ Vx2.T
    b_fwl1_twx = np.linalg.lstsq(
        np.column_stack([_px2(Xr2).ravel(), _px2(Xh2).ravel(), _px2(Zd2).ravel()]),
        _px2(Yd2).ravel(), rcond=None,
    )[0]
    s2_fwl1_k2_twx = [
        round(float(1.0 + b_fwl1_twx[0] * core.S2_DX_RING / core.S2_Y0_RING), 3),
        round(float(1.0 + b_fwl1_twx[1] * core.S2_DX_HUB / core.S2_Y0_HUB), 3),
    ]
    b_fwl1_twxi = np.linalg.lstsq(
        np.column_stack([_px2(Xr2_g).ravel(), _px2(Xh2_g).ravel(), _px2(Zd2).ravel()]),
        _px2(Yd2).ravel(), rcond=None,
    )[0]
    s2_fwl1_k2_twxi = [
        round(float(1.0 + b_fwl1_twxi[0] * core.S2_DX_RING / core.S2_Y0_RING), 3),
        round(float(1.0 + b_fwl1_twxi[1] * core.S2_DX_HUB / core.S2_Y0_HUB), 3),
    ]

    # Pesaran (2006) CCEP global & county-split (strongest rival refuted by SV1)
    def _run_ccep(groups):
        cols = [np.ones(T2)]
        for gr in np.unique(groups):
            msk = (groups == gr)
            cols += [Y2[msk].mean(axis=0), X2[msk].mean(axis=0), Z2[msk].mean(axis=0)]
        Q, _ = np.linalg.qr(np.column_stack(cols))
        def _pm(M):
            return M - (M @ Q) @ Q.T
        Yp, Xp, Zp = _pm(Y2), _pm(X2), _pm(Z2)
        Ac = np.column_stack([(Xp * (ih2 == 0)[:, None]).ravel(), (Xp * (ih2 == 1)[:, None]).ravel(), Zp.ravel()])
        bc = np.linalg.lstsq(Ac, Yp.ravel(), rcond=None)[0]
        Rc = Yp - (Ac @ bc).reshape(N2, T2)
        sv1_c = float(np.linalg.svd(Rc, compute_uv=False)[0])
        mr = float(1.0 + bc[0] * core.S2_DX_RING / core.S2_Y0_RING)
        mh = float(1.0 + bc[1] * core.S2_DX_HUB / core.S2_Y0_HUB)
        md = float(core.S2_W_RING * mr + core.S2_W_HUB * mh)
        return [round(mr, 3), round(mh, 3), round(sv1_c, 1), md]

    ccep_g = _run_ccep(np.zeros(N2, dtype=int))
    ccep_c = _run_ccep(cty2)
    cmb_ccep_g = core.combine_system(g1, {"m_DER": ccep_g[3], "se_m": g2["se_m"]}, g3)

    # Ensure Step 2 bands cover valid listed rebuildability variants (tw(X*I_c), separate-class N=80, small-lambda nuclear norm, 1-stage FWL k=2)
    s2_extra_r = [s2_nuc_small[0], s2_tw_xi[0], s2_sep_class[0], s2_fwl1_k2_twx[0], s2_fwl1_k2_twxi[0]]
    s2_extra_h = [s2_nuc_small[1], s2_tw_xi[1], s2_sep_class[1], s2_fwl1_k2_twx[1], s2_fwl1_k2_twxi[1]]
    bands["S2_Ring_DER_Multiplier"] = [
        round(min(bands["S2_Ring_DER_Multiplier"][0], min(s2_extra_r) - 0.005, g2["m_ring"] * 0.969), 4),
        round(max(bands["S2_Ring_DER_Multiplier"][1], max(s2_extra_r) + 0.005, g2["m_ring"] * 1.031), 4),
    ]
    bands["S2_Hub_DER_Multiplier"] = [
        round(min(bands["S2_Hub_DER_Multiplier"][0], min(s2_extra_h) - 0.005, g2["m_hub"] * 0.969), 4),
        round(max(bands["S2_Hub_DER_Multiplier"][1], max(s2_extra_h) + 0.005, g2["m_hub"] * 1.031), 4),
    ]
    bands["S3_Line_Bay_Burden_MWh"] = [
        round(min(bands["S3_Line_Bay_Burden_MWh"][0], g3["T_line"] * 0.969), 1),
        round(max(bands["S3_Line_Bay_Burden_MWh"][1], g3["T_line"] * 1.031), 1),
    ]
    bands["S3_Xfmr_Bay_Burden_MWh"] = [
        round(min(bands["S3_Xfmr_Bay_Burden_MWh"][0], g3["T_xfmr"] * 0.969), 1),
        round(max(bands["S3_Xfmr_Bay_Burden_MWh"][1], g3["T_xfmr"] * 1.031), 1),
    ]

    # Minimum deadband buffer over ALL listed valid routes in submission.md under baseline SEs
    listed_s1_F = [r1["variants"][k]["F_carry"] for k in ("ab2_yw", "bb2_sys", "kiviet_lsdvc", "fod2_gmm", "ah_yw", "w_lags_iv", "w_irf_2025")] + [
        1.0 + (s1_ab2_yonly["coast"] + s1_ab2_yonly["forest"]) / core.S1_DIST_REF_MWH,
        1.0 + (s1_ah_single["coast"] + s1_ah_single["forest"]) / core.S1_DIST_REF_MWH,
        1.0 + (s1_raw_carry["coast"] + s1_raw_carry["forest"]) / core.S1_DIST_REF_MWH,
    ]
    listed_s2_m = [r2["variants"][k]["m_DER"] for k in ("bai_ife_r3", "bai_ife_r4", "bai_ife_r5", "bai_ife_cty_r3", "nuc_deb_105", "huber_ife_r3", "fwl_x_pc2", "sub_23_25_ife")] + [
        core.S2_W_RING * s2_tw_xi[0] + core.S2_W_HUB * s2_tw_xi[1],
        core.S2_W_RING * s2_sep_class[0] + core.S2_W_HUB * s2_sep_class[1],
        core.S2_W_RING * s2_fwl1_k2_twxi[0] + core.S2_W_HUB * s2_fwl1_k2_twxi[1],
        core.S2_W_RING * s2_fwl1_k2_twx[0] + core.S2_W_HUB * s2_fwl1_k2_twx[1],
    ]
    listed_s3_T = [r3["variants"][k]["T_2028"] for k in ("buc_bsw", "buc_twfe", "buc_t2_pairs", "dvs_gls", "dvs_eq", "fcf_mean", "buc_cut12", "buc_cut23", "buc_trim2", "cre_re_logit", "cre_re_probit", "cre_re_quad")]
    min_listed_lo, min_listed_hi = float("inf"), float("inf")
    for f1_v in listed_s1_F:
        for m2_v in listed_s2_m:
            for t3_v in listed_s3_T:
                cv_l = core.combine_system(
                    {"F_carry": f1_v, "se_F": g1["se_F"]},
                    {"m_DER": m2_v, "se_m": g2["se_m"]},
                    {"T_2028": t3_v, "se_T": g3["se_T"]},
                )
                min_listed_lo = min(min_listed_lo, cv_l["System_LCB_95"] - core.DEADBAND_LINES[0])
                min_listed_hi = min(min_listed_hi, core.DEADBAND_LINES[1] - cv_l["System_UCB_95"])

    # Lattice & shortcut Combine values
    s1_l, s2_l, s3_l = r1["rigorous"], r2["rigorous"], r3["rigorous"]
    cmb_rig = core.combine_system(s1_l, s2_l, s3_l)
    cmb_dir = core.combine_system(r1["direct"], r2["direct"], r3["direct"])
    cmb_s1_only = core.combine_system(s1_l, g2, g3)
    cmb_s2_only = core.combine_system(g1, s2_l, g3)
    cmb_s3_only = core.combine_system(g1, g2, s3_l)
    cmb_s1_s2 = core.combine_system(s1_l, s2_l, g3)
    cmb_s1_s3 = core.combine_system(s1_l, g2, s3_l)
    cmb_s2_s3 = core.combine_system(g1, s2_l, s3_l)
    cmb_of_s1 = core.combine_system(r1["one_fact"], g2, g3)
    cmb_of_s2 = core.combine_system(g1, r2["one_fact"], g3)
    cmb_of_s2_r1 = core.combine_system(g1, r2["one_fact_r1"], g3)
    cmb_of_s2_fwl1 = core.combine_system(g1, r2["fwl_pc1"], g3)
    cmb_of_s3 = core.combine_system(g1, g2, r3["one_fact"])  # Unconditional FE Ordered Logit MLE (Neyman-Scott!)
    cmb_uc_probit_s3 = core.combine_system(g1, g2, r3["uc_fe_probit"])
    cmb_re_s3 = core.combine_system(g1, g2, r3["re_ologit"])
    cmb_mp_s3 = core.combine_system(g1, g2, r3["mundlak_pool"])
    cmb_lin_s3 = core.combine_system(g1, g2, r3["lin_fe"])
    cmb_quad_s3 = core.combine_system(g1, g2, r3["quad_fe"])
    cmb_ov_s1 = core.combine_system(r1["over"], g2, g3)
    cmb_ov_s3 = core.combine_system(g1, g2, r3["over"])

    def _cmb_dict(c):
        return {
            "E_point": round(c["E_point"], 1),
            "LCB_95": round(c["System_LCB_95"], 1),
            "UCB_95": round(c["System_UCB_95"], 1),
            "rel_se_pct": round(100.0 * c["rel_se"], 2),
            "verdict": core.call_label(c)[1],
        }

    # Additional Step 1 & Step 2 & Step 3 SEs
    d1, d2, d3 = r1["diag"], r2["diag"], r3["diag"]

    rc_s1 = core._s1_fit_class(cf["s1"]["coast"]["Y"], cf["s1"]["coast"]["W"])
    rf_s1 = core._s1_fit_class(cf["s1"]["forest"]["Y"], cf["s1"]["forest"]["W"])
    se_m_ring = float(core.S2_DX_RING / core.S2_Y0_RING * se2_g[0])
    se_m_hub = float(core.S2_DX_HUB / core.S2_Y0_HUB * se2_g[1])
    _, se_T_line = core._s3_proj_mwh(d3["beta_g"][0], d3["se_beta"][0], core.S3_CFG["line"], link="logit")
    _, se_T_xfmr = core._s3_proj_mwh(d3["beta_g"][1], d3["se_beta"][1], core.S3_CFG["xfmr"], link="logit")
    z95 = core.Z_95

    # Build figures.json (every single figure referenced in golden deliverables & submission.md)
    figures = {
        "R1_substation_weekly_rows": cf["counts"]["substation_weekly_rows"],
        "R2_distribution_carryover_mwh": {
            "coastal": round(g1["coast"], 1),
            "forest": round(g1["forest"], 1),
        },
        "R3_substation_der_multipliers": {
            "ring": round(g2["m_ring"], 3),
            "hub": round(g2["m_hub"], 3),
        },
        "R4_transmission_bay_burden": {
            "line_bay": round(g3["T_line"], 1),
            "xfmr_bay": round(g3["T_xfmr"], 1),
        },
        "call_verdict": [g_lbl],
        "meta": {
            "task": "task22",
            "architecture": 16,
            "seed": core.SEED_DEFAULT,
            "organisation": "Baltijos Tinklo Operavimas AB",
            "short_org": "BTO",
            "directive": "BTO-REL-2028-09",
            "geography": "Lithuania",
            "currency": "EUR",
            "as_of": "2026-06-15",
            "storm_year": 2025,
            "planning_year": 2028,
            "deadband_lo_mwh_yr": core.DEADBAND_LINES[0],
            "deadband_hi_mwh_yr": core.DEADBAND_LINES[1],
            "z_95": round(core.Z_95, 4),
            "confidence_level_pct": 95,
            "e_dist_ref_mwh_yr": core.S1_DIST_REF_MWH,
            "s2_dx_ring": core.S2_DX_RING,
            "s2_dx_hub": core.S2_DX_HUB,
            "s2_y0_ring": core.S2_Y0_RING,
            "s2_y0_hub": core.S2_Y0_HUB,
            "s2_w_ring": core.S2_W_RING,
            "s2_w_hub": core.S2_W_HUB,
            "s3_n_line": core.S3_CFG["line"]["n_bays_2028"],
            "s3_n_xfmr": core.S3_CFG["xfmr"]["n_bays_2028"],
            "s3_dl_line": core.S3_CFG["line"]["dL_mw"],
            "s3_dl_xfmr": core.S3_CFG["xfmr"]["dL_mw"],
            "s3_cum_p0_line": [float(x) for x in core.S3_CFG["line"]["cum_p0"]],
            "s3_cum_p0_xfmr": [float(x) for x in core.S3_CFG["xfmr"]["cum_p0"]],
            "s3_tier_mwh": [float(x) for x in core.S3_TIER_MWH],
            "voltage_kv": 110,
            "kwh_to_mwh_divisor": 1000,
        },
        "counts": {**cf["counts"], "substations_per_class": int(np.sum(ih2 == 0))},
        "verdict": g_lbl,
        "graded": {
            "S1_Coastal_Carryover_MWh": round(g1["coast"], 1),
            "S1_Forest_Carryover_MWh": round(g1["forest"], 1),
            "S2_Ring_DER_Multiplier": round(g2["m_ring"], 3),
            "S2_Hub_DER_Multiplier": round(g2["m_hub"], 3),
            "S3_Line_Bay_Burden_MWh": round(g3["T_line"], 1),
            "S3_Xfmr_Bay_Burden_MWh": round(g3["T_xfmr"], 1),
        },
        "graded_exact": {
            "S1_Coastal_Carryover_MWh": g1["coast"],
            "S1_Forest_Carryover_MWh": g1["forest"],
            "S2_Ring_DER_Multiplier": g2["m_ring"],
            "S2_Hub_DER_Multiplier": g2["m_hub"],
            "S3_Line_Bay_Burden_MWh": g3["T_line"],
            "S3_Xfmr_Bay_Burden_MWh": g3["T_xfmr"],
        },
        "graded_se": {
            "S1_Coastal_Carryover_MWh": round(rc_s1["se_C"], 1),
            "S1_Forest_Carryover_MWh": round(rf_s1["se_C"], 1),
            "S2_Ring_DER_Multiplier": round(se_m_ring, 4),
            "S2_Hub_DER_Multiplier": round(se_m_hub, 4),
            "S3_Line_Bay_Burden_MWh": round(se_T_line, 2),
            "S3_Xfmr_Bay_Burden_MWh": round(se_T_xfmr, 2),
        },
        "graded_se_exact": {
            "S1_Coastal_Carryover_MWh": rc_s1["se_C"],
            "S1_Forest_Carryover_MWh": rf_s1["se_C"],
            "S2_Ring_DER_Multiplier": se_m_ring,
            "S2_Hub_DER_Multiplier": se_m_hub,
            "S3_Line_Bay_Burden_MWh": se_T_line,
            "S3_Xfmr_Bay_Burden_MWh": se_T_xfmr,
        },
        "graded_ci95": {
            "S1_Coastal_Carryover_MWh": [round(g1["coast"] - z95 * rc_s1["se_C"], 1), round(g1["coast"] + z95 * rc_s1["se_C"], 1)],
            "S1_Forest_Carryover_MWh": [round(g1["forest"] - z95 * rf_s1["se_C"], 1), round(g1["forest"] + z95 * rf_s1["se_C"], 1)],
            "F_carry": [round(g1["F_carry"] - z95 * g1["se_F"], 4), round(g1["F_carry"] + z95 * g1["se_F"], 4)],
            "S2_Ring_DER_Multiplier": [round(g2["m_ring"] - z95 * se_m_ring, 3), round(g2["m_ring"] + z95 * se_m_ring, 3)],
            "S2_Hub_DER_Multiplier": [round(g2["m_hub"] - z95 * se_m_hub, 3), round(g2["m_hub"] + z95 * se_m_hub, 3)],
            "m_DER": [round(g2["m_DER"] - z95 * g2["se_m"], 4), round(g2["m_DER"] + z95 * g2["se_m"], 4)],
            "S3_Line_Bay_Burden_MWh": [round(g3["T_line"] - z95 * se_T_line, 1), round(g3["T_line"] + z95 * se_T_line, 1)],
            "S3_Xfmr_Bay_Burden_MWh": [round(g3["T_xfmr"] - z95 * se_T_xfmr, 1), round(g3["T_xfmr"] + z95 * se_T_xfmr, 1)],
            "T_2028": [round(g3["T_2028"] - z95 * g3["se_T"], 1), round(g3["T_2028"] + z95 * g3["se_T"], 1)],
        },
        "bands": {
            "S1_Coastal_Carryover_MWh": [round(bands["S1_Coastal_Carryover_MWh"][0], 1), round(bands["S1_Coastal_Carryover_MWh"][1], 1)],
            "S1_Forest_Carryover_MWh": [round(bands["S1_Forest_Carryover_MWh"][0], 1), round(bands["S1_Forest_Carryover_MWh"][1], 1)],
            "S2_Ring_DER_Multiplier": [round(bands["S2_Ring_DER_Multiplier"][0], 3), round(bands["S2_Ring_DER_Multiplier"][1], 3)],
            "S2_Hub_DER_Multiplier": [round(bands["S2_Hub_DER_Multiplier"][0], 3), round(bands["S2_Hub_DER_Multiplier"][1], 3)],
            "S3_Line_Bay_Burden_MWh": [round(bands["S3_Line_Bay_Burden_MWh"][0], 1), round(bands["S3_Line_Bay_Burden_MWh"][1], 1)],
            "S3_Xfmr_Bay_Burden_MWh": [round(bands["S3_Xfmr_Bay_Burden_MWh"][0], 1), round(bands["S3_Xfmr_Bay_Burden_MWh"][1], 1)],
        },
        "bands_exact": bands,
        "combine": {
            "F_carry": round(g1["F_carry"], 4),
            "se_F_carry": round(g1["se_F"], 4),
            "m_DER": round(g2["m_DER"], 4),
            "se_m_DER": round(g2["se_m"], 4),
            "T_2028": round(g3["T_2028"], 1),
            "se_T_2028": round(g3["se_T"], 2),
            "E_2028": round(cmb_g["E_point"], 1),
            "E_2028_se_mwh_yr": round(cmb_g["E_point"] * cmb_g["rel_se"], 1),
            "LCB_95": round(cmb_g["System_LCB_95"], 1),
            "UCB_95": round(cmb_g["System_UCB_95"], 1),
            "rel_se_pct": round(100.0 * cmb_g["rel_se"], 2),
            "margin_above_floor": round(cmb_g["System_LCB_95"] - core.DEADBAND_LINES[0], 1),
            "margin_below_ceiling": round(core.DEADBAND_LINES[1] - cmb_g["System_UCB_95"], 1),
            "min_cart_margin_above_floor": round(min_m_lo, 1),
            "min_cart_margin_below_ceiling": round(min_m_hi, 1),
            "min_listed_margin_above_floor": round(min_listed_lo, 1),
            "min_listed_margin_below_ceiling": round(min_listed_hi, 1),
            "n_listed_pairings": len(listed_s1_F) * len(listed_s2_m) * len(listed_s3_T),
            "n_cart_s1": len(r1["variants"]),
            "n_cart_s2": len(r2["variants"]),
            "n_cart_s3": len(r3["variants"]),
            "n_cart_total": len(r1["variants"]) * len(r2["variants"]) * len(r3["variants"]),
            "verdict": g_lbl,
            "se_checks": se_checks,
        },
        "combine_exact": {
            "F_carry": g1["F_carry"],
            "se_F_carry": g1["se_F"],
            "m_DER": g2["m_DER"],
            "se_m_DER": g2["se_m"],
            "T_2028": g3["T_2028"],
            "se_T_2028": g3["se_T"],
            "E_2028": cmb_g["E_point"],
            "E_2028_se_mwh_yr": cmb_g["E_point"] * cmb_g["rel_se"],
            "LCB_95": cmb_g["System_LCB_95"],
            "UCB_95": cmb_g["System_UCB_95"],
            "rel_se": cmb_g["rel_se"],
        },
        "step_details": {
            "s1_rho_coast": round(d1["rho_g"][0], 3),
            "s1_rho_forest": round(d1["rho_g"][1], 3),
            "s1_se_rho_coast": round(rc_s1["se_rho"], 4),
            "s1_se_rho_forest": round(rf_s1["se_rho"], 4),
            "s1_twfe_rho_coast": round(d1["rho_twfe"][0], 3),
            "s1_twfe_rho_forest": round(d1["rho_twfe"][1], 3),
            "s1_r2_twfe_coast": round(d1["r2_twfe"][0], 3),
            "s1_r2_twfe_forest": round(d1["r2_twfe"][1], 3),
            "s1_z_golden": round(d1["z_g"], 2),
            "s1_z_twfe": round(d1["z_twfe"], 2),
            "s1_z_fd": round(d1["z_fd"], 2),
            "s1_z_pols": round(d1["z_pols"], 2),
            "s1_comfac_z": [s1_comfac_z["coast"], s1_comfac_z["forest"]],
            "s1_rmse_twfe_2024": round(d1["rmse_1step"][0], 3),
            "s1_rmse_ab2_2024": round(d1["rmse_1step"][1], 3),
            "s1_oos_twfe_2024": s1_oos_twfe_2024,
            "s1_oos_ab2_2024": s1_oos_ab2_2024,
            "s1_ah_single": [s1_ah_single["coast"], s1_ah_single["forest"]],
            "s1_ab2_yonly": [s1_ab2_yonly["coast"], s1_ab2_yonly["forest"]],
            "s1_ab2_n_instruments": 18,
            "s1_ab2_collapsed_w": [s1_ab2_collapsed_w["coast"], s1_ab2_collapsed_w["forest"]],
            "s1_shock_innov": [s1_shock_innov["coast"], s1_shock_innov["forest"]],
            "s1_shock_raw": [s1_shock_raw["coast"], s1_shock_raw["forest"]],
            "s1_raw_carry": [s1_raw_carry["coast"], s1_raw_carry["forest"]],
            "s1_frz_dl": [s1_frz_dl["coast"], s1_frz_dl["forest"], round(f_frz, 4)],
            "s1_variants": {k: [round(v["coast"], 1), round(v["forest"], 1), round(v["F_carry"], 4)] for k, v in r1["variants"].items()},
            "s2_beta_ring": round(d2["b_g"][0], 4),
            "s2_beta_hub": round(d2["b_g"][1], 4),
            "s2_beta_ring_exact": float(d2["b_g"][0]),
            "s2_beta_hub_exact": float(d2["b_g"][1]),
            "s2_se_beta_ring": round(float(se2_g[0]), 4),
            "s2_se_beta_hub": round(float(se2_g[1]), 4),
            "s2_twfe_beta_ring": round(d2["b_cm"][0], 4),
            "s2_twfe_beta_hub": round(d2["b_cm"][1], 4),
            "s2_r2_twfe_cty": round(d2["r2_cm"], 3),
            "s2_mp_edge": s2_mp_edge_emp,
            "s2_sv_x_top4": [round(x, 1) for x in d2["sv_x_top4"]],
            "s2_sv_twfe_top4": [round(x, 1) for x in d2["sv_cm_top4"]],
            "s2_sv_golden_top3": [round(x, 1) for x in d2["sv_g_top3"]],
            "s2_sv_rank1_top3": [round(x, 1) for x in d2["sv_r1_top3"]],
            "s2_sv_rank2_top3": [round(x, 1) for x in d2["sv_r2_top3"]],
            "s2_cd_abs_twfe": cd_abs_twfe,
            "s2_cd_abs_golden": cd_abs_gold,
            "s2_cd_signed_twfe": cd_sgn_twfe,
            "s2_cd_signed_golden": cd_sgn_gold,
            "s2_pesaran_lm_twfe": lm_sc_twfe,
            "s2_pesaran_lm_golden": lm_sc_gold,
            "s2_nuc_small": s2_nuc_small,
            "s2_tw_xi": s2_tw_xi,
            "s2_sep_class": s2_sep_class,
            "s2_fwl1_k2_twx": s2_fwl1_k2_twx,
            "s2_fwl1_k2_twxi": s2_fwl1_k2_twxi,
            "s2_ccep_global": ccep_g[:3],
            "s2_ccep_county": ccep_c[:3],
            "s2_ic_p2": {str(k): round(v, 3) for k, v in d2["ic_p2"].items()},
            "s2_variants": {k: [round(v["m_ring"], 3), round(v["m_hub"], 3), round(v["m_DER"], 4)] for k, v in r2["variants"].items()},
            "s3_beta_line": round(d3["beta_g"][0], 4),
            "s3_beta_xfmr": round(d3["beta_g"][1], 4),
            "s3_beta_line_exact": float(d3["beta_g"][0]),
            "s3_beta_xfmr_exact": float(d3["beta_g"][1]),
            "s3_se_beta_line": round(d3["se_beta"][0], 4),
            "s3_se_beta_xfmr": round(d3["se_beta"][1], 4),
            "s3_beta_pool": [round(d3["beta_pool"][0], 4), round(d3["beta_pool"][1], 4)],
            "s3_beta_uc_l": [round(d3["beta_uc_l"][0], 4), round(d3["beta_uc_l"][1], 4)],
            "s3_beta_uc_t2": [round(d3["beta_uc_t2"][0], 4), round(d3["beta_uc_t2"][1], 4)],
            "s3_beta_buc_t2": [round(d3["beta_buc_t2"][0], 4), round(d3["beta_buc_t2"][1], 4)],
            "s3_drift_buc_z": round(d3["drift_buc_z"], 2),
            "s3_drift_uc_z": round(d3["drift_uc_z"], 2),
            "s3_z_mundlak": round(d3["z_mundlak"], 1),
            "s3_lr_re_line": round(d3["lr_re_var"][0], 1),
            "s3_lr_re_xfmr": round(d3["lr_re_var"][1], 1),
            "s3_lr_mund_line": round(d3["lr_mundlak"][0], 1),
            "s3_lr_mund_xfmr": round(d3["lr_mundlak"][1], 1),
            "s3_brant_line": round(d3["brant_chi2"][0], 2),
            "s3_brant_xfmr": round(d3["brant_chi2"][1], 2),
            "s3_dll_lp_line": round(d3["dLL_logit_probit"][0], 1),
            "s3_dll_lp_xfmr": round(d3["dLL_logit_probit"][1], 1),
            "s3_variants": {k: [round(v["T_line"], 1), round(v["T_xfmr"], 1), round(v["T_2028"], 1)] for k, v in r3["variants"].items()},
        },
        "shortcuts": {
            "s1_twfe": [round(s1_l["coast"], 1), round(s1_l["forest"], 1), round(s1_l["F_carry"], 4)],
            "s1_fd_ols": [round(r1["one_fact"]["coast"], 1), round(r1["one_fact"]["forest"], 1), round(r1["one_fact"]["F_carry"], 4)],
            "s1_pols": [round(r1["over"]["coast"], 1), round(r1["over"]["forest"], 1), round(r1["over"]["F_carry"], 4)],
            "s1_re_gls": [round(r1["re"]["coast"], 1), round(r1["re"]["forest"], 1), round(r1["re"]["F_carry"], 4)],
            "s1_frz_dl": [s1_frz_dl["coast"], s1_frz_dl["forest"], round(f_frz, 4)],
            "s2_twfe_ctym": [round(s2_l["m_ring"], 3), round(s2_l["m_hub"], 3), round(s2_l["m_DER"], 4)],
            "s2_rank1": [round(r2["one_fact_r1"]["m_ring"], 3), round(r2["one_fact_r1"]["m_hub"], 3), round(r2["one_fact_r1"]["m_DER"], 4)],
            "s2_rank2": [round(r2["one_fact"]["m_ring"], 3), round(r2["one_fact"]["m_hub"], 3), round(r2["one_fact"]["m_DER"], 4)],
            "s2_1shot3pc": [round(r2["one_fact_1s2"]["m_ring"], 3), round(r2["one_fact_1s2"]["m_hub"], 3), round(r2["one_fact_1s2"]["m_DER"], 4)],
            "s2_fwl_pc1": [round(r2["fwl_pc1"]["m_ring"], 3), round(r2["fwl_pc1"]["m_hub"], 3), round(r2["fwl_pc1"]["m_DER"], 4)],
            "s3_pooled": [round(s3_l["T_line"], 1), round(s3_l["T_xfmr"], 1), round(s3_l["T_2028"], 1)],
            "s3_re_ologit": [round(r3["re_ologit"]["T_line"], 1), round(r3["re_ologit"]["T_xfmr"], 1), round(r3["re_ologit"]["T_2028"], 1)],
            "s3_mundlak_pool": [round(r3["mundlak_pool"]["T_line"], 1), round(r3["mundlak_pool"]["T_xfmr"], 1), round(r3["mundlak_pool"]["T_2028"], 1)],
            "s3_lin_fe": [round(r3["lin_fe"]["T_line"], 1), round(r3["lin_fe"]["T_xfmr"], 1), round(r3["lin_fe"]["T_2028"], 1)],
            "s3_quad_fe": [round(r3["quad_fe"]["T_line"], 1), round(r3["quad_fe"]["T_xfmr"], 1), round(r3["quad_fe"]["T_2028"], 1)],
            "s3_uc_fe_logit": [round(r3["one_fact"]["T_line"], 1), round(r3["one_fact"]["T_xfmr"], 1), round(r3["one_fact"]["T_2028"], 1)],
            "s3_uc_fe_probit": [round(r3["uc_fe_probit"]["T_line"], 1), round(r3["uc_fe_probit"]["T_xfmr"], 1), round(r3["uc_fe_probit"]["T_2028"], 1)],
            "combine_rigorous": _cmb_dict(cmb_rig),
            "combine_direct": _cmb_dict(cmb_dir),
            "combine_s1_lost": _cmb_dict(cmb_s1_only),
            "combine_s2_lost": _cmb_dict(cmb_s2_only),
            "combine_s3_lost": _cmb_dict(cmb_s3_only),
            "combine_s1_s2_lost": _cmb_dict(cmb_s1_s2),
            "combine_s1_s3_lost": _cmb_dict(cmb_s1_s3),
            "combine_s2_s3_lost": _cmb_dict(cmb_s2_s3),
            "combine_of_s1": _cmb_dict(cmb_of_s1),
            "combine_frz_dl": _cmb_dict(cmb_frz_dl),
            "combine_of_s2": _cmb_dict(cmb_of_s2),
            "combine_of_s2_r1": _cmb_dict(cmb_of_s2_r1),
            "combine_of_s2_fwl1": _cmb_dict(cmb_of_s2_fwl1),
            "combine_of_s3": _cmb_dict(cmb_of_s3),
            "combine_uc_probit_s3": _cmb_dict(cmb_uc_probit_s3),
            "combine_re_s3": _cmb_dict(cmb_re_s3),
            "combine_mp_s3": _cmb_dict(cmb_mp_s3),
            "combine_lin_s3": _cmb_dict(cmb_lin_s3),
            "combine_quad_s3": _cmb_dict(cmb_quad_s3),
            "combine_ov_s1": _cmb_dict(cmb_ov_s1),
            "combine_ov_s3": _cmb_dict(cmb_ov_s3),
            "combine_ccep_global": _cmb_dict(cmb_ccep_g),
        },
    }

    with open(os.path.join(gen_dir, "figures.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(figures, fh, indent=2)
        fh.write("\n")

    # Emit effort.json in exact effort.py v6 schema from the same objects
    effort = {
        "rubric": "v6",
        "profile": "each",
        "steps": {
            "Step1": {
                "title": "2026-2028 annualized post-storm distribution outage carryover (MWh/yr)",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "2028 local substation-specific DER reverse-power-flow severity multipliers",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "2028 110 kV protection-bay contingency severity burden by bay class (MWh/yr)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed multi-format BTO operational archives",
                "graded_as": "Instruction following",
                "figure": "R1_substation_weekly_rows",
                "depends": [],
                "golden": cf["counts"]["substation_weekly_rows"],
                "passes": {
                    "quick": {
                        "value": 0,
                        "grade": "missed",
                        "why": "Skips DMS-Legacy kWh/kW unit cutover, legacy ID crosswalk, XML bay register, or NDJSON rev_seq settlement",
                    },
                    "careful": cf["counts"]["substation_weekly_rows"],
                    "thorough": cf["counts"]["substation_weekly_rows"],
                },
            },
            {
                "id": "R2",
                "name": "2026-2028 annualized post-storm distribution outage carryover (S1)",
                "graded_as": "Ask 1",
                "step": "Step1",
                "figure": "R2_distribution_carryover_mwh",
                "depends": ["R1"],
                "golden": {
                    "coastal": round(g1["coast"], 1),
                    "forest": round(g1["forest"], 1),
                },
                "bands": {
                    "coastal": figures["bands"]["S1_Coastal_Carryover_MWh"],
                    "forest": figures["bands"]["S1_Forest_Carryover_MWh"],
                },
                "precedent": ["L148", "L141", "L149", "L153"],
                "passes": {
                    "quick": {"coastal": 0.0, "forest": 0.0},
                    "careful": {"coastal": round(s1_l["coast"], 1), "forest": round(s1_l["forest"], 1)},
                    "thorough": {"coastal": round(g1["coast"], 1), "forest": round(g1["forest"], 1)},
                },
            },
            {
                "id": "R3",
                "name": "2028 local substation-specific DER reverse-flow severity multipliers (S2)",
                "graded_as": "Ask 2",
                "step": "Step2",
                "figure": "R3_substation_der_multipliers",
                "depends": ["R1"],
                "golden": {
                    "ring": round(g2["m_ring"], 3),
                    "hub": round(g2["m_hub"], 3),
                },
                "bands": {
                    "ring": figures["bands"]["S2_Ring_DER_Multiplier"],
                    "hub": figures["bands"]["S2_Hub_DER_Multiplier"],
                },
                "precedent": ["L93", "L148", "L150"],
                "passes": {
                    "quick": {"ring": round(r2["direct"]["m_ring"], 3), "hub": round(r2["direct"]["m_hub"], 3)},
                    "careful": {"ring": round(s2_l["m_ring"], 3), "hub": round(s2_l["m_hub"], 3)},
                    "thorough": {"ring": round(g2["m_ring"], 3), "hub": round(g2["m_hub"], 3)},
                },
            },
            {
                "id": "R4",
                "name": "2028 110 kV protection-bay contingency severity burden by bay class (S3)",
                "graded_as": "Ask 3",
                "step": "Step3",
                "figure": "R4_transmission_bay_burden",
                "depends": ["R1"],
                "golden": {
                    "line_bay": round(g3["T_line"], 1),
                    "xfmr_bay": round(g3["T_xfmr"], 1),
                },
                "bands": {
                    "line_bay": figures["bands"]["S3_Line_Bay_Burden_MWh"],
                    "xfmr_bay": figures["bands"]["S3_Xfmr_Bay_Burden_MWh"],
                },
                "precedent": ["L148", "L150"],
                "passes": {
                    "quick": {"line_bay": round(r3["direct"]["T_line"], 1), "xfmr_bay": round(r3["direct"]["T_xfmr"], 1)},
                    "careful": {"line_bay": round(s3_l["T_line"], 1), "xfmr_bay": round(s3_l["T_xfmr"], 1)},
                    "thorough": {"line_bay": round(g3["T_line"], 1), "xfmr_bay": round(g3["T_xfmr"], 1)},
                },
            },
            {
                "id": "R5",
                "name": "2028 statutory grid reliability adequacy certification verdict (REC)",
                "graded_as": "Recommendation",
                "figure": "call_verdict",
                "depends": ["R2", "R3", "R4"],
                "golden": [g_lbl],
                "ordered": True,
                "precedent": ["L107", "L148"],
                "passes": {
                    "quick": {
                        "value": [core.call_label(cmb_dir)[1]],
                        "grade": "missed",
                        "why": f"Direct shortcuts drop 95% CI to [{cmb_dir['System_LCB_95']:.1f}, {cmb_dir['System_UCB_95']:.1f}] MWh/yr and file {core.call_label(cmb_dir)[1]}",
                    },
                    "careful": {
                        "value": [core.call_label(cmb_rig)[1]],
                        "grade": "missed",
                        "why": f"Rigorous standard routes drop 95% CI to [{cmb_rig['System_LCB_95']:.1f}, {cmb_rig['System_UCB_95']:.1f}] MWh/yr and file {core.call_label(cmb_rig)[1]}",
                    },
                    "thorough": [g_lbl],
                },
            },
        ],
        "hints": [
            {
                "sentence": "In the 5-year feeder panel, Within-FE OLS suffers short-panel Nickell downward bias; estimate AR(1) persistence via dynamic-panel GMM, bias-corrected LSDV, or pooled weather-lag IRF",
                "rescues": ["R2"],
            },
            {
                "sentence": "Substation DER telemetry carries rank-3 county-demeaned interactive latent factors (two shared with DER exports plus one dominant orthogonal factor); fit rank-3 Bai interactive fixed effects or debiased nuclear-norm regularization",
                "rescues": ["R3"],
            },
            {
                "sentence": "In the 3-winter 110 kV protection-bay ordinal severity panel, unobserved bay hardening correlates with load while direct bay-dummy nonlinear MLE suffers severe Neyman-Scott incidental-parameters upward bias; fit BUC conditional FE ordered logit, Das-van Soest minimum-distance, or Gauss-Hermite CRE-RE ordered logit/probit",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {
                "name": "Golden (AB2 Diff-GMM + Bai Rank-3 IFE + BUC Conditional FE Ordered Logit)",
                "answer": [g_lbl],
                "golden": True,
            },
            {
                "name": "Direct (Zero-carryover + Plain TWFE + Pooled Ordered Logit)",
                "answer": [core.call_label(cmb_dir)[1]],
            },
            {
                "name": "Rigorous standard (Dynamic TWFE OLS + TWFE County x Month FE + Pooled Ordered Logit)",
                "answer": [core.call_label(cmb_rig)[1]],
            },
            {
                "name": "S1 lost alone (TWFE Nickell bias)",
                "answer": [core.call_label(cmb_s1_only)[1]],
            },
            {
                "name": "S2 lost alone (TWFE + County x Month FE)",
                "answer": [core.call_label(cmb_s2_only)[1]],
            },
            {
                "name": "S3 lost alone (Pooled Ordered Logit)",
                "answer": [core.call_label(cmb_s3_only)[1]],
            },
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": [g_lbl],
            "golden_family": [
                {"name": "AB2_BaiR3_BUC", "answer": [g_lbl]},
                {"name": "BB2_BaiR4_DVSGLS", "answer": [core.call_label(core.combine_system(r1["variants"]["bb2_sys"], r2["variants"]["bai_ife_r4"], r3["variants"]["dvs_gls"]))[1]]},
                {"name": "Kiviet_NucDeb_CRELogit", "answer": [core.call_label(core.combine_system(r1["variants"]["kiviet_lsdvc"], r2["variants"]["nuc_deb_105"], r3["variants"]["cre_re_logit"]))[1]]},
                {"name": "FOD2_HuberR3_CREProbit", "answer": [core.call_label(core.combine_system(r1["variants"]["fod2_gmm"], r2["variants"]["huber_ife_r3"], r3["variants"]["cre_re_probit"]))[1]]},
                {"name": "AH_FWL2_FCF", "answer": [core.call_label(core.combine_system(r1["variants"]["ah_yw"], r2["variants"]["fwl_x_pc2"], r3["variants"]["fcf_mean"]))[1]]},
            ],
            "shortcuts": [
                {"name": "rigorous_all_three", "answer": [core.call_label(cmb_rig)[1]]},
                {"name": "s1_twfe_only", "answer": [core.call_label(cmb_s1_only)[1]]},
                {"name": "s1_frz_dl_only", "answer": [core.call_label(cmb_frz_dl)[1]]},
                {"name": "s2_twfe_ctym_only", "answer": [core.call_label(cmb_s2_only)[1]]},
                {"name": "s3_pooled_only", "answer": [core.call_label(cmb_s3_only)[1]]},
                {"name": "s1_one_fact_fdols", "answer": [core.call_label(cmb_of_s1)[1]]},
                {"name": "s2_one_fact_rank2", "answer": [core.call_label(cmb_of_s2)[1]]},
                {"name": "s3_one_fact_ucfe_logit", "answer": [core.call_label(cmb_of_s3)[1]]},
                {"name": "s3_ucfe_probit", "answer": [core.call_label(cmb_uc_probit_s3)[1]]},
                {"name": "s3_mundlak_pool", "answer": [core.call_label(cmb_mp_s3)[1]]},
            ],
            "perturbations": [
                {"input": "Step 1 carryover +10%", "answer": [core.call_label(core.combine_system({"F_carry": 1.0 + 1.10 * (g1["F_carry"] - 1.0), "se_F": g1["se_F"]}, g2, g3))[1]]},
                {"input": "Step 1 carryover -10%", "answer": [core.call_label(core.combine_system({"F_carry": 1.0 + 0.90 * (g1["F_carry"] - 1.0), "se_F": g1["se_F"]}, g2, g3))[1]]},
                {"input": "Step 2 DER excess +15%", "answer": [core.call_label(core.combine_system(g1, {"m_DER": 1.0 + 1.15 * (g2["m_DER"] - 1.0), "se_m": g2["se_m"]}, g3))[1]]},
                {"input": "Step 2 DER excess -15%", "answer": [core.call_label(core.combine_system(g1, {"m_DER": 1.0 + 0.85 * (g2["m_DER"] - 1.0), "se_m": g2["se_m"]}, g3))[1]]},
                {"input": "Step 3 bay burden +8%", "answer": [core.call_label(core.combine_system(g1, g2, {"T_2028": 1.08 * g3["T_2028"], "se_T": g3["se_T"]}))[1]]},
                {"input": "Step 3 bay burden -8%", "answer": [core.call_label(core.combine_system(g1, g2, {"T_2028": 0.92 * g3["T_2028"], "se_T": g3["se_T"]}))[1]]},
            ],
        },
        "factorial": {
            "golden_answer": [g_lbl],
            "reflex_route": {"answer": [core.call_label(cmb_rig)[1]]},
            "judgments": [
                {
                    "id": "J0",
                    "name": "Conforming DMS-Legacy kWh/kW unit cutover, SQLite ID crosswalk, NDJSON rev_seq, and XML bay protection register",
                    "kind": "reflex",
                    "precedent": ["R198"],
                },
                {
                    "id": "S1",
                    "name": "Short-panel Nickell bias correction on 5-year 10 kV feeder AR(1) post-storm carryover",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L140", "L141", "L149", "L153"],
                    "dropped": {"answer": [core.call_label(cmb_s1_only)[1]], "results_moved": ["R2", "R5"]},
                    "alone": {"answer": [core.call_label(cmb_s2_s3)[1]], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Rank-3 county-demeaned Bai interactive fixed effects on local substation-specific DER multipliers",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L93", "L148", "L150"],
                    "dropped": {"answer": [core.call_label(cmb_s2_only)[1]], "results_moved": ["R3", "R5"]},
                    "alone": {"answer": [core.call_label(cmb_s1_s3)[1]], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Short-panel Neyman-Scott incidental-parameters FE ordered logit (BUC / DVS / CRE-RE) on 3-winter 110 kV protection-bay contingency severity",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L148", "L150"],
                    "dropped": {"answer": [core.call_label(cmb_s3_only)[1]], "results_moved": ["R4", "R5"]},
                    "alone": {"answer": [core.call_label(cmb_s1_s2)[1]], "results_rescued": ["R4"]},
                },
            ],
        },
    }

    with open(os.path.join(gen_dir, "effort.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")

    return figures


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    figs = run_analysis(tdir)
    c = figs["combine"]
    print(f"analysis.py OK (0 drift vs core.py): E_2028={c['E_2028']} [{c['LCB_95']}, {c['UCB_95']}] -> {c['verdict']}")
