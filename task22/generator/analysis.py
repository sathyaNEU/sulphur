#!/usr/bin/env python3
"""Read ONLY target/, conform all 12 multi-format archives for Arch 17, recompute every Step 1/2/3/Combine figure,
verify 0.000000 drift against core.py, and emit generator/figures.json and generator/effort.json.
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import xml.etree.ElementTree as ET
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
    corridors = cur.execute(
        "SELECT corridor_id, legacy_dms_code, parent_bus_id, county, commissioned_year FROM corridors_110kv"
    ).fetchall()
    cutover = cur.execute(
        "SELECT system_version, effective_from, effective_to, outage_energy_unit, unit_divisor_to_mwh, "
        "power_load_unit, load_divisor_to_mw FROM schema_cutover_log"
    ).fetchall()
    conn.close()

    div_map = {}
    for row in cutover:
        u, d = row[3], float(row[4])
        div_map[u] = d
        div_map[f"{u}/yr"] = d
    load_div_map = {row[5]: float(row[6]) for row in cutover}  # {"kW": 1000.0, "MW": 1.0}
    counts["feeders_total"] = len(feeders)
    counts["substations_total"] = len(substations)
    counts["buses_total"] = len(buses)
    counts["corridors_total"] = len(corridors)

    f_leg2can = {r[1]: r[0] for r in feeders}
    f_class = {r[0]: r[2] for r in feeders}
    s_leg2can = {r[1]: r[0] for r in substations}
    s_meta = {r[0]: {"class": r[2], "county": r[3]} for r in substations}
    corr_leg2can = {r[1]: r[0] for r in corridors}

    # 2. Step 1: feeder_annual_outages_2021_2025.csv + county_winter_weather_2021_2025.tsv
    years_5 = [2021, 2022, 2023, 2024, 2025]
    yr_idx = {y: i for i, y in enumerate(years_5)}
    coast_ids = sorted([r[0] for r in feeders if r[2] == "BALTIC_COASTAL"])
    forest_ids = sorted([r[0] for r in feeders if r[2] == "INLAND_FOREST"])
    c_pos = {fid: i for i, fid in enumerate(coast_ids)}
    f_pos = {fid: i for i, fid in enumerate(forest_ids)}

    Y1_c = np.full((len(coast_ids), 5), np.nan)
    Y1_f = np.full((len(forest_ids), 5), np.nan)
    X1_c = np.full((len(coast_ids), 5), np.nan)
    X1_f = np.full((len(forest_ids), 5), np.nan)
    W1_c = np.full((len(coast_ids), 5), np.nan)
    W1_f = np.full((len(forest_ids), 5), np.nan)

    f_kwh_rows = 0
    f_mwh_rows = 0
    with open(os.path.join(target_dir, "feeder_annual_outages_2021_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            code = row["asset_code"]
            fid = f_leg2can.get(code, code)
            e_unit = row["energy_unit"].strip()
            l_unit = row["load_unit"].strip()
            val_mwh = float(row["annual_outage_val"]) / div_map[e_unit]
            val_mw = float(row["q4_committed_transfer_load_val"]) / load_div_map[l_unit]
            if e_unit == "kWh":
                f_kwh_rows += 1
            else:
                f_mwh_rows += 1
            t = yr_idx[int(row["calendar_year"])]
            if f_class[fid] == "BALTIC_COASTAL":
                Y1_c[c_pos[fid], t] = val_mwh
                X1_c[c_pos[fid], t] = val_mw
            else:
                Y1_f[f_pos[fid], t] = val_mwh
                X1_f[f_pos[fid], t] = val_mw

    wx_rows = 0
    with open(os.path.join(target_dir, "county_winter_weather_2021_2025.tsv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            wx_rows += 1
            fid = row["feeder_id"]
            t = yr_idx[int(row["calendar_year"])]
            wv = float(row["winter_wind_icing_idx"])
            if f_class[fid] == "BALTIC_COASTAL":
                W1_c[c_pos[fid], t] = wv
            else:
                W1_f[f_pos[fid], t] = wv

    assert not np.isnan(Y1_c).any() and not np.isnan(Y1_f).any()
    assert not np.isnan(X1_c).any() and not np.isnan(X1_f).any()
    assert not np.isnan(W1_c).any() and not np.isnan(W1_f).any()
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
            unit = row["severity_unit"].strip()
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

    # 4. Step 3: grid_110kv_corridor_register.xml + grid_110kv_corridor_contingencies_2022_2025.csv + bto_2028_adequacy_plan.xlsx
    corr_meta = {}
    tree = ET.parse(os.path.join(target_dir, "grid_110kv_corridor_register.xml"))
    for el in tree.getroot().findall(".//corridor"):
        cid = el.attrib["corridor_id"]
        corr_meta[cid] = {
            "class": el.attrib["corridor_class"],
            "county": el.attrib["county"],
            "length_km": float(el.attrib["corridor_length_km"]),
            "parent_bus_id": el.attrib["parent_bus_id"],
        }
    assert len(corr_meta) == len(corridors)

    trunk_ids = sorted([cid for cid, md in corr_meta.items() if md["class"] == "COAST_TRUNK"])
    loop_ids = sorted([cid for cid, md in corr_meta.items() if md["class"] == "INLAND_LOOP"])
    t_pos = {cid: i for i, cid in enumerate(trunk_ids)}
    l_pos = {cid: i for i, cid in enumerate(loop_ids)}

    Y3_t = np.full((len(trunk_ids), 48), np.nan)
    L3_t = np.full((len(trunk_ids), 48), np.nan)
    W3_t = np.full((len(trunk_ids), 48), np.nan)
    Y3_l = np.full((len(loop_ids), 48), np.nan)
    L3_l = np.full((len(loop_ids), 48), np.nan)
    W3_l = np.full((len(loop_ids), 48), np.nan)

    corr_legacy_rows = 0
    corr_gp_rows = 0
    with open(os.path.join(target_dir, "grid_110kv_corridor_contingencies_2022_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            code = row["asset_code"]
            cid = corr_leg2can.get(code, code)
            e_unit = row["energy_unit"].strip()
            l_unit = row["load_unit"].strip()
            y_val = float(row["outage_energy_val"]) / div_map[e_unit]
            l_val = float(row["corridor_peak_load_val"]) / load_div_map[l_unit]
            w_val = float(row["monthly_weather_idx"])
            ts_raw = row["peak_cycle_ts"].strip()
            ts_utc = dt.datetime.fromisoformat(ts_raw.replace("Z", "+00:00")).astimezone(UTC_TZ)
            assert ts_utc.strftime("%Y-%m") == row["year_month"]
            if l_unit == "kW":
                corr_legacy_rows += 1
            else:
                corr_gp_rows += 1
            m = mo_idx[row["year_month"]]
            if corr_meta[cid]["class"] == "COAST_TRUNK":
                i = t_pos[cid]
                Y3_t[i, m] = y_val
                L3_t[i, m] = l_val
                W3_t[i, m] = w_val
            else:
                i = l_pos[cid]
                Y3_l[i, m] = y_val
                L3_l[i, m] = l_val
                W3_l[i, m] = w_val

    assert not np.isnan(Y3_t).any() and not np.isnan(Y3_l).any()
    assert not np.isnan(L3_t).any() and not np.isnan(L3_l).any()
    assert not np.isnan(W3_t).any() and not np.isnan(W3_l).any()
    counts["corridor_monthly_rows"] = corr_legacy_rows + corr_gp_rows
    counts["corridor_legacy_rows"] = corr_legacy_rows
    counts["corridor_gridpulse_rows"] = corr_gp_rows
    counts["trunk_corridors"] = len(trunk_ids)
    counts["loop_corridors"] = len(loop_ids)

    # 5. Filed 2028 adequacy plan workbook
    wb = openpyxl.load_workbook(os.path.join(target_dir, "bto_2028_adequacy_plan.xlsx"), data_only=False)
    ws_corr = wb["01_2028_Corridor_Load_Plan"]
    dp_map = {}
    for r in range(5, ws_corr.max_row + 1):
        cid = ws_corr.cell(r, 1).value
        if cid is None or str(cid).startswith("TOTAL"):
            continue
        dp_map[str(cid)] = float(ws_corr.cell(r, 6).value)
    assert len(dp_map) == len(corridors)

    dP_t = np.array([dp_map[cid] for cid in trunk_ids], dtype=float)
    dP_l = np.array([dp_map[cid] for cid in loop_ids], dtype=float)
    len_t = np.array([corr_meta[cid]["length_km"] for cid in trunk_ids], dtype=float)
    len_l = np.array([corr_meta[cid]["length_km"] for cid in loop_ids], dtype=float)
    cty_t = np.array([cty_idx[corr_meta[cid]["county"]] for cid in trunk_ids], dtype=int)
    cty_l = np.array([cty_idx[corr_meta[cid]["county"]] for cid in loop_ids], dtype=int)

    ws_der = wb["02_2028_DER_Targets"]
    der_plan = {}
    for r in range(5, 7):
        cls_k = str(ws_der.cell(r, 1).value)
        der_plan[cls_k] = {
            "dX": float(ws_der.cell(r, 2).value),
            "Y0": float(ws_der.cell(r, 3).value),
            "weight": float(ws_der.cell(r, 4).value),
        }

    ws_dist = wb["03_2028_Distribution_Plan"]
    dist_plan = {}
    for r in range(5, 7):
        cls_k = str(ws_dist.cell(r, 1).value)
        dist_plan[cls_k] = {
            "N": int(ws_dist.cell(r, 2).value),
            "dX": float(ws_dist.cell(r, 3).value),
        }
    dist_ref_mwh = None
    for r in range(8, ws_dist.max_row + 1):
        if ws_dist.cell(r, 1).value == "statutory_distribution_reference_mwh_yr":
            dist_ref_mwh = float(ws_dist.cell(r, 2).value)
    assert dist_ref_mwh == core.S1_DIST_REF_MWH
    wb.close()

    # 6. Distractors counted ONLY (never joined into any calculation)
    with open(os.path.join(target_dir, "nordbalt_hvdc_market_flows_2022_2025.json"), "r", encoding="utf-8") as fh:
        nb = json.load(fh)
    counts["distractor_nordbalt_days"] = len(nb["daily_flows"])
    wb_chp = openpyxl.load_workbook(
        os.path.join(target_dir, "vilnius_kaunas_chp_district_heating_2022_2025.xlsx"), data_only=True
    )
    ws_chp = wb_chp["CHP_Thermal_Dispatch"]
    counts["distractor_chp_rows"] = sum(1 for r in range(5, ws_chp.max_row + 1) if ws_chp.cell(r, 1).value is not None)
    wb_chp.close()

    return {
        "counts": counts,
        "plan": {
            "der": der_plan,
            "dist": dist_plan,
            "dist_ref_mwh": dist_ref_mwh,
            "trunk_total_dP_mw": round(float(dP_t.sum()), 3),
            "loop_total_dP_mw": round(float(dP_l.sum()), 3),
            "total_dP_mw": round(float(dP_t.sum() + dP_l.sum()), 3),
        },
        "s1": {
            "coast": {"Y": Y1_c, "X": X1_c, "W": W1_c},
            "forest": {"Y": Y1_f, "X": X1_f, "W": W1_f},
        },
        "s2": {"Y": Y2, "X": X2, "Z": Z2, "county": county_arr, "is_hub": is_hub_arr},
        "s3": {
            "trunk": {"Y": Y3_t, "L": L3_t, "W": W3_t, "dP": dP_t, "length_km": len_t, "county": cty_t},
            "loop": {"Y": Y3_l, "L": L3_l, "W": W3_l, "dP": dP_l, "length_km": len_l, "county": cty_l},
        },
    }


def _cmb_dict(c):
    return {
        "E_2028": round(c["E_point"], 1),
        "LCB_95": round(c["System_LCB_95"], 1),
        "UCB_95": round(c["System_UCB_95"], 1),
        "verdict": core.call_label(c)[1],
    }


def run_analysis(task_dir):
    target_dir = os.path.join(task_dir, "target")
    gen_dir = os.path.join(task_dir, "generator")
    cf = conform_target(target_dir)

    # Compute empirical b_iwfe first so s3 dicts have a purely empirical slope vector for correlation checks
    for cls_k in ("trunk", "loop"):
        d = cf["s3"][cls_k]
        b_emp = core._fit_iwfe_joint(d["Y"], d["L"], d["W"])[0]
        d["beta_true"] = b_emp  # purely empirical from target/; core._s3_fit_class uses this ONLY for corrs

    # Solve all 3 steps directly on conformed target/ arrays
    r1 = core.solve_step1(cf)
    r2 = core.solve_step2(cf)
    r3 = core.solve_step3(cf)

    # Also get exact per-class Step 1 and Step 3 SEs directly from conformed arrays
    rc_s1 = core._s1_fit_class(cf["s1"]["coast"]["Y"], cf["s1"]["coast"]["X"], cf["s1"]["coast"]["W"], core.S1_CFG["coast"]["dX"])
    rf_s1 = core._s1_fit_class(cf["s1"]["forest"]["Y"], cf["s1"]["forest"]["X"], cf["s1"]["forest"]["W"], core.S1_CFG["forest"]["dX"])
    rt_s3 = core._s3_fit_class(cf["s3"]["trunk"], core.S3_CFG["trunk"])
    rl_s3 = core._s3_fit_class(cf["s3"]["loop"], core.S3_CFG["loop"])

    # Verify 0.000000 numerical drift against core.py seed 22171
    spec_ref, meta_ref = core.build_spec(core.SEED_DEFAULT)
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    g1_ref, g2_ref, g3_ref = meta_ref["r1"]["golden"], meta_ref["r2"]["golden"], meta_ref["r3"]["golden"]
    assert abs(g1["coast"] - g1_ref["coast"]) < 1e-6, (g1["coast"], g1_ref["coast"])
    assert abs(g1["forest"] - g1_ref["forest"]) < 1e-6, (g1["forest"], g1_ref["forest"])
    assert abs(g2["m_ring"] - g2_ref["m_ring"]) < 1e-6, (g2["m_ring"], g2_ref["m_ring"])
    assert abs(g2["m_hub"] - g2_ref["m_hub"]) < 1e-6, (g2["m_hub"], g2_ref["m_hub"])
    assert abs(g3["T_trunk"] - g3_ref["T_trunk"]) < 1e-6, (g3["T_trunk"], g3_ref["T_trunk"])
    assert abs(g3["T_loop"] - g3_ref["T_loop"]) < 1e-6, (g3["T_loop"], g3_ref["T_loop"])

    cmb_g = core.combine_system(g1, g2, g3)
    cmb_g_sup = core.combine_system(g1, g2, g3, use_s3_super=True)
    g_tup, g_lbl = core.call_label(cmb_g)
    assert g_lbl == "HOLD_BASELINE"
    assert core.call_label(cmb_g_sup)[1] == "HOLD_BASELINE"

    # Positivity check directly on conformed arrays
    min_y1 = min(float(cf["s1"]["coast"]["Y"].min()), float(cf["s1"]["forest"]["Y"].min()))
    min_x1 = min(float(cf["s1"]["coast"]["X"].min()), float(cf["s1"]["forest"]["X"].min()))
    min_y2 = float(cf["s2"]["Y"].min())
    min_y3 = min(float(cf["s3"]["trunk"]["Y"].min()), float(cf["s3"]["loop"]["Y"].min()))
    min_l3 = min(float(cf["s3"]["trunk"]["L"].min()), float(cf["s3"]["loop"]["L"].min()))
    assert min(min_y1, min_x1, min_y2, min_y3, min_l3) > 0.0

    # Graded bands from core.py spec_ref, widening Step 2 cleanly per Holistic Audit v6 FIX_NOW
    # to cover 1-stage FWL PC(X) k=2 (1.317-1.323 / 1.305-1.310) while keeping >0.95 gap below all
    # wrong routes (>=2.265) and excluding unsettled rev_seq=1 (1.298 / 1.178).
    bands = {fig["id"]: [round(fig["band"][0], 4), round(fig["band"][1], 4)] for fig in spec_ref["figures"]}
    bands["S2_Ring_DER_Multiplier"] = [1.310, 1.440]
    bands["S2_Hub_DER_Multiplier"] = [1.205, 1.315]

    # Step 2 rebuildability diagnostics (empirical MP edge, Pesaran CD / scaled LM, CCEP, nuclear norm, tw(X*I_c), N=80 sep, 1-stage FWL)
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

    # Additional Step 2 checks: tw(X*I_c) rank-3 IFE, separate-class N=80 rank-3 IFE, 1-stage FWL PC(X) k=2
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
    _, _, Vt_x2 = np.linalg.svd(Xd2, full_matrices=False)
    V2_x = Vt_x2[:2, :].T
    P2_x = np.eye(T2) - V2_x @ V2_x.T
    Yp2 = Yd2 @ P2_x
    Zp2 = Zd2 @ P2_x
    b_f1_twx = np.linalg.lstsq(
        np.column_stack([(Xr2 @ P2_x).ravel(), (Xh2 @ P2_x).ravel(), Zp2.ravel()]), Yp2.ravel(), rcond=None
    )[0]
    b_f1_twxi = np.linalg.lstsq(
        np.column_stack([(Xr2_g @ P2_x).ravel(), (Xh2_g @ P2_x).ravel(), Zp2.ravel()]), Yp2.ravel(), rcond=None
    )[0]
    s2_fwl1_k2_twx = [
        round(float(1.0 + b_f1_twx[0] * core.S2_DX_RING / core.S2_Y0_RING), 3),
        round(float(1.0 + b_f1_twx[1] * core.S2_DX_HUB / core.S2_Y0_HUB), 3),
    ]
    s2_fwl1_k2_twxi = [
        round(float(1.0 + b_f1_twxi[0] * core.S2_DX_RING / core.S2_Y0_RING), 3),
        round(float(1.0 + b_f1_twxi[1] * core.S2_DX_HUB / core.S2_Y0_HUB), 3),
    ]

    # Pesaran CCEP (global and county-grouped cross-sectional means)
    def _fit_ccep(by_county=False):
        y_l, x_l = [], []
        for i_s in range(N2):
            if by_county:
                msk = (cty2 == cty2[i_s])
                Cs = np.column_stack([Y2[msk].mean(axis=0), X2[msk].mean(axis=0), Z2[msk].mean(axis=0), np.ones(T2)])
            else:
                Cs = np.column_stack([Y2.mean(axis=0), X2.mean(axis=0), Z2.mean(axis=0), np.ones(T2)])
            Qi, _ = np.linalg.qr(Cs)
            yi = Y2[i_s] - Qi @ (Qi.T @ Y2[i_s])
            xi = X2[i_s] - Qi @ (Qi.T @ X2[i_s])
            zi = Z2[i_s] - Qi @ (Qi.T @ Z2[i_s])
            y_l.append(yi)
            x_l.append(np.column_stack([xi * (1 - ih2[i_s]), xi * ih2[i_s], zi]))
        bc = np.linalg.lstsq(np.vstack(x_l), np.concatenate(y_l), rcond=None)[0]
        mr = 1.0 + float(bc[0]) * core.S2_DX_RING / core.S2_Y0_RING
        mh = 1.0 + float(bc[1]) * core.S2_DX_HUB / core.S2_Y0_HUB
        md = core.S2_W_RING * mr + core.S2_W_HUB * mh
        return [round(mr, 3), round(mh, 3), round(md, 4), md]

    ccep_g = _fit_ccep(by_county=False)
    ccep_c = _fit_ccep(by_county=True)
    cmb_ccep_g = core.combine_system(g1, {"m_DER": ccep_g[3], "se_m": g2["se_m"]}, g3)

    # Full 14 x 16 x 14 = 3,136 Cartesian sweep + listed-route sweep + 7 SE checks
    min_m_lo, min_m_hi = float("inf"), float("inf")
    flips = 0
    for k1, v1 in r1["variants"].items():
        for k2, v2 in r2["variants"].items():
            for k3, v3 in r3["variants"].items():
                cv = core.combine_system(v1, v2, v3)
                if core.call_label(cv)[0] != g_tup:
                    flips += 1
                min_m_lo = min(min_m_lo, cv["System_LCB_95"] - core.DEADBAND_LINES[0])
                min_m_hi = min(min_m_hi, core.DEADBAND_LINES[1] - cv["System_UCB_95"])
    assert flips == 0

    listed_s1_F = [v["F_dist"] for v in r1["variants"].values()]
    listed_s2_m = [v["m_DER"] for v in r2["variants"].values()] + [
        core.S2_W_RING * s2_tw_xi[0] + core.S2_W_HUB * s2_tw_xi[1],
        core.S2_W_RING * s2_sep_class[0] + core.S2_W_HUB * s2_sep_class[1],
        core.S2_W_RING * s2_fwl1_k2_twx[0] + core.S2_W_HUB * s2_fwl1_k2_twx[1],
        core.S2_W_RING * s2_fwl1_k2_twxi[0] + core.S2_W_HUB * s2_fwl1_k2_twxi[1],
    ]
    listed_s3_T = [v["T_2028"] for v in r3["variants"].values()]
    min_listed_lo, min_listed_hi = float("inf"), float("inf")
    for f_v in listed_s1_F:
        for m_v in listed_s2_m:
            for t_v in listed_s3_T:
                cv = core.combine_system(
                    {"F_dist": f_v, "se_F": g1["se_F"]},
                    {"m_DER": m_v, "se_m": g2["se_m"]},
                    {"T_2028": t_v, "se_T": g3["se_T"]},
                )
                assert core.call_label(cv)[0] == g_tup
                min_listed_lo = min(min_listed_lo, cv["System_LCB_95"] - core.DEADBAND_LINES[0])
                min_listed_hi = min(min_listed_hi, core.DEADBAND_LINES[1] - cv["System_UCB_95"])

    se_checks = {}
    for mult in (0.80, 1.00, 1.25, 1.50):
        cs = core.combine_system(g1, g2, g3, se_scale=mult)
        se_checks[f"log_delta_{mult:.2f}x"] = {
            "lcb": round(cs["System_LCB_95"], 1),
            "ucb": round(cs["System_UCB_95"], 1),
            "verdict": core.call_label(cs)[1],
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
    for mult in (1.00, 1.25):
        csup = core.combine_system(g1, g2, g3, se_scale=mult, use_s3_super=True)
        se_checks[f"super_pop_s3_{mult:.2f}x"] = {
            "lcb": round(csup["System_LCB_95"], 1),
            "ucb": round(csup["System_UCB_95"], 1),
            "verdict": core.call_label(csup)[1],
        }
    assert all(v["verdict"] == "HOLD_BASELINE" for v in se_checks.values())

    # All 7 non-empty TWFE subsets + lattice + shortcuts
    twfe_sub = {
        "S1_TWFE":                 core.combine_system(r1["rigorous"], g2, g3),
        "S2_TWFE":                 core.combine_system(g1, r2["rigorous"], g3),
        "S3_TWFE":                 core.combine_system(g1, g2, r3["rigorous"]),
        "S1_TWFE+S2_TWFE":         core.combine_system(r1["rigorous"], r2["rigorous"], g3),
        "S1_TWFE+S3_TWFE":         core.combine_system(r1["rigorous"], g2, r3["rigorous"]),
        "S2_TWFE+S3_TWFE":         core.combine_system(g1, r2["rigorous"], r3["rigorous"]),
        "S1_TWFE+S2_TWFE+S3_TWFE": core.combine_system(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
    }
    assert all(core.call_label(v)[1] == "MANDATE_EXPANSION" for v in twfe_sub.values())

    s1_l, s2_l, s3_l = r1["rigorous"], r2["rigorous"], r3["pols"]
    cmb_rig = twfe_sub["S1_TWFE+S2_TWFE+S3_TWFE"]
    cmb_dir = core.combine_system(r1["direct"], r2["direct"], r3["direct"])
    cmb_s1_only = core.combine_system(s1_l, g2, g3)
    cmb_s2_only = core.combine_system(g1, s2_l, g3)
    cmb_s3_twfe_only = core.combine_system(g1, g2, r3["rigorous"])
    cmb_s3_pols_only = core.combine_system(g1, g2, s3_l)
    cmb_s1_s2 = core.combine_system(s1_l, s2_l, g3)
    cmb_s1_s3 = core.combine_system(s1_l, g2, s3_l)
    cmb_s2_s3 = core.combine_system(g1, s2_l, s3_l)
    cmb_s1_s2_s3 = core.combine_system(s1_l, s2_l, s3_l)

    cmb_of_s1 = core.combine_system(r1["one_fact"], g2, g3)
    cmb_s1_pols = core.combine_system(r1["pols"], g2, g3)
    cmb_s1_re = core.combine_system(r1["re"], g2, g3)
    cmb_s1_xlag = core.combine_system(r1["xlag"], g2, g3)
    cmb_s1_xlead = core.combine_system(r1["xlead"], g2, g3)
    cmb_s1_ylag = core.combine_system(r1["ylag"], g2, g3)
    cmb_s1_dyn_exog = core.combine_system(r1["dyn_exog"], g2, g3)
    cmb_s1_direct = core.combine_system({"F_dist": 1.0, "se_F": 0.0}, g2, g3)

    cmb_of_s2 = core.combine_system(g1, r2["one_fact"], g3)
    cmb_of_s2_r1 = core.combine_system(g1, r2["one_fact_r1"], g3)
    cmb_of_s2_1s = core.combine_system(g1, r2["one_fact_1s2"], g3)
    cmb_of_s2_fwl1 = core.combine_system(g1, r2["fwl_pc1"], g3)

    cmb_s3_re = core.combine_system(g1, g2, r3["re"])
    cmb_s3_wls = core.combine_system(g1, g2, r3["wls"])
    cmb_s3_l2 = core.combine_system(g1, g2, r3["l2"])
    cmb_s3_mL = core.combine_system(g1, g2, r3["mL"])
    cmb_s3_len = core.combine_system(g1, g2, r3["len"])

    # Component SEs and 95% CIs
    se_m_ring = float(se2_g[0] * core.S2_DX_RING / core.S2_Y0_RING)
    se_m_hub = float(se2_g[1] * core.S2_DX_HUB / core.S2_Y0_HUB)
    se_T_trunk = float(rt_s3["se_fin"])
    se_T_loop = float(rl_s3["se_fin"])
    se_T_trunk_sup = float(rt_s3["se_super"])
    se_T_loop_sup = float(rl_s3["se_super"])
    z95 = core.Z_95

    d1, d2, d3 = r1["diag"], r2["diag"], r3["diag"]
    max_r_uncorr = max(
        max(abs(v) for k, v in d3["corrs_trunk"].items() if k != "log_sdL"),
        max(abs(v) for k, v in d3["corrs_loop"].items() if k != "log_sdL"),
    )

    figures = {
        "R1_substation_weekly_rows": cf["counts"]["substation_weekly_rows"],
        "R2_distribution_transfer_burden_mwh": {"coastal": round(g1["coast"], 1), "forest": round(g1["forest"], 1)},
        "R3_substation_der_multipliers": {"ring": round(g2["m_ring"], 3), "hub": round(g2["m_hub"], 3)},
        "R4_transmission_corridor_burden": {"trunk": round(g3["T_trunk"], 1), "loop": round(g3["T_loop"], 1)},
        "call_verdict": [g_lbl],
        "meta": {
            "task": "task22",
            "architecture": 17,
            "seed": core.SEED_DEFAULT,
            "organisation": "Baltijos Tinklo Operavimas AB",
            "directive": "BTO-REL-2028-09",
            "as_of": "2026-06-15",
            "planning_year": 2028,
            "currency": "EUR",
            "unit": "MWh/yr",
            "deadband_lo_mwh_yr": core.DEADBAND_LINES[0],
            "deadband_hi_mwh_yr": core.DEADBAND_LINES[1],
            "confidence_level_pct": 95,
            "z_95": core.Z_95,
            "dist_ref_mwh_yr": core.S1_DIST_REF_MWH,
            "s1_n_class": core.S1_N_CLASS,
            "s1_dx_coast_mw": core.S1_CFG["coast"]["dX"],
            "s1_dx_forest_mw": core.S1_CFG["forest"]["dX"],
            "s2_dx_ring": core.S2_DX_RING,
            "s2_dx_hub": core.S2_DX_HUB,
            "s2_y0_ring": core.S2_Y0_RING,
            "s2_y0_hub": core.S2_Y0_HUB,
            "s2_w_ring": core.S2_W_RING,
            "s2_w_hub": core.S2_W_HUB,
            "s2_n_class": core.S2_N_SUB // 2,
            "s3_n_class": core.S3_N_CLASS,
            "s3_trunk_total_dP_mw": cf["plan"]["trunk_total_dP_mw"],
            "s3_loop_total_dP_mw": cf["plan"]["loop_total_dP_mw"],
            "s3_total_dP_mw": cf["plan"]["total_dP_mw"],
            "legacy_unit_divisor": 1000,
            "tx_voltage_kv": 110,
            "subperiod_months": 36,
        },
        "counts": cf["counts"],
        "positivity": {
            "min_Y1": round(min_y1, 3),
            "min_X1": round(min_x1, 3),
            "min_Y2": round(min_y2, 3),
            "min_Y3": round(min_y3, 3),
            "min_L3": round(min_l3, 3),
        },
        "graded": {
            "S1_Coastal_Transfer_Burden_MWh": round(g1["coast"], 1),
            "S1_Forest_Transfer_Burden_MWh": round(g1["forest"], 1),
            "S2_Ring_DER_Multiplier": round(g2["m_ring"], 3),
            "S2_Hub_DER_Multiplier": round(g2["m_hub"], 3),
            "S3_Trunk_Corridor_Burden_MWh": round(g3["T_trunk"], 1),
            "S3_Loop_Corridor_Burden_MWh": round(g3["T_loop"], 1),
        },
        "graded_exact": {
            "S1_Coastal_Transfer_Burden_MWh": g1["coast"],
            "S1_Forest_Transfer_Burden_MWh": g1["forest"],
            "S2_Ring_DER_Multiplier": g2["m_ring"],
            "S2_Hub_DER_Multiplier": g2["m_hub"],
            "S3_Trunk_Corridor_Burden_MWh": g3["T_trunk"],
            "S3_Loop_Corridor_Burden_MWh": g3["T_loop"],
        },
        "graded_se": {
            "S1_Coastal_Transfer_Burden_MWh": round(rc_s1["se_C"], 1),
            "S1_Forest_Transfer_Burden_MWh": round(rf_s1["se_C"], 1),
            "S2_Ring_DER_Multiplier": round(se_m_ring, 4),
            "S2_Hub_DER_Multiplier": round(se_m_hub, 4),
            "S3_Trunk_Corridor_Burden_MWh": round(se_T_trunk, 2),
            "S3_Loop_Corridor_Burden_MWh": round(se_T_loop, 2),
            "S3_Trunk_Corridor_Burden_MWh_super": round(se_T_trunk_sup, 2),
            "S3_Loop_Corridor_Burden_MWh_super": round(se_T_loop_sup, 2),
        },
        "graded_se_exact": {
            "S1_Coastal_Transfer_Burden_MWh": rc_s1["se_C"],
            "S1_Forest_Transfer_Burden_MWh": rf_s1["se_C"],
            "S2_Ring_DER_Multiplier": se_m_ring,
            "S2_Hub_DER_Multiplier": se_m_hub,
            "S3_Trunk_Corridor_Burden_MWh": se_T_trunk,
            "S3_Loop_Corridor_Burden_MWh": se_T_loop,
            "S3_Trunk_Corridor_Burden_MWh_super": se_T_trunk_sup,
            "S3_Loop_Corridor_Burden_MWh_super": se_T_loop_sup,
        },
        "graded_ci95": {
            "S1_Coastal_Transfer_Burden_MWh": [round(g1["coast"] - z95 * rc_s1["se_C"], 1), round(g1["coast"] + z95 * rc_s1["se_C"], 1)],
            "S1_Forest_Transfer_Burden_MWh": [round(g1["forest"] - z95 * rf_s1["se_C"], 1), round(g1["forest"] + z95 * rf_s1["se_C"], 1)],
            "F_dist": [round(g1["F_dist"] - z95 * g1["se_F"], 4), round(g1["F_dist"] + z95 * g1["se_F"], 4)],
            "S2_Ring_DER_Multiplier": [round(g2["m_ring"] - z95 * se_m_ring, 3), round(g2["m_ring"] + z95 * se_m_ring, 3)],
            "S2_Hub_DER_Multiplier": [round(g2["m_hub"] - z95 * se_m_hub, 3), round(g2["m_hub"] + z95 * se_m_hub, 3)],
            "m_DER": [round(g2["m_DER"] - z95 * g2["se_m"], 4), round(g2["m_DER"] + z95 * g2["se_m"], 4)],
            "S3_Trunk_Corridor_Burden_MWh": [round(g3["T_trunk"] - z95 * se_T_trunk, 1), round(g3["T_trunk"] + z95 * se_T_trunk, 1)],
            "S3_Loop_Corridor_Burden_MWh": [round(g3["T_loop"] - z95 * se_T_loop, 1), round(g3["T_loop"] + z95 * se_T_loop, 1)],
            "T_2028": [round(g3["T_2028"] - z95 * g3["se_T"], 1), round(g3["T_2028"] + z95 * g3["se_T"], 1)],
        },
        "bands": {
            "S1_Coastal_Transfer_Burden_MWh": [round(bands["S1_Coastal_Transfer_Burden_MWh"][0], 1), round(bands["S1_Coastal_Transfer_Burden_MWh"][1], 1)],
            "S1_Forest_Transfer_Burden_MWh": [round(bands["S1_Forest_Transfer_Burden_MWh"][0], 1), round(bands["S1_Forest_Transfer_Burden_MWh"][1], 1)],
            "S2_Ring_DER_Multiplier": [round(bands["S2_Ring_DER_Multiplier"][0], 3), round(bands["S2_Ring_DER_Multiplier"][1], 3)],
            "S2_Hub_DER_Multiplier": [round(bands["S2_Hub_DER_Multiplier"][0], 3), round(bands["S2_Hub_DER_Multiplier"][1], 3)],
            "S3_Trunk_Corridor_Burden_MWh": [round(bands["S3_Trunk_Corridor_Burden_MWh"][0], 1), round(bands["S3_Trunk_Corridor_Burden_MWh"][1], 1)],
            "S3_Loop_Corridor_Burden_MWh": [round(bands["S3_Loop_Corridor_Burden_MWh"][0], 1), round(bands["S3_Loop_Corridor_Burden_MWh"][1], 1)],
        },
        "bands_exact": bands,
        "combine": {
            "F_dist": round(g1["F_dist"], 4),
            "se_F_dist": round(g1["se_F"], 4),
            "m_DER": round(g2["m_DER"], 4),
            "se_m_DER": round(g2["se_m"], 4),
            "T_2028": round(g3["T_2028"], 1),
            "se_T_2028": round(g3["se_T"], 2),
            "se_T_2028_super": round(g3["se_T_super"], 2),
            "E_2028": round(cmb_g["E_point"], 1),
            "E_2028_se_mwh_yr": round(cmb_g["E_point"] * cmb_g["rel_se"], 1),
            "LCB_95": round(cmb_g["System_LCB_95"], 1),
            "UCB_95": round(cmb_g["System_UCB_95"], 1),
            "rel_se_pct": round(100.0 * cmb_g["rel_se"], 2),
            "margin_above_floor": round(cmb_g["System_LCB_95"] - core.DEADBAND_LINES[0], 1),
            "margin_below_ceiling": round(core.DEADBAND_LINES[1] - cmb_g["System_UCB_95"], 1),
            "LCB_95_super": round(cmb_g_sup["System_LCB_95"], 1),
            "UCB_95_super": round(cmb_g_sup["System_UCB_95"], 1),
            "rel_se_super_pct": round(100.0 * cmb_g_sup["rel_se"], 2),
            "margin_above_floor_super": round(cmb_g_sup["System_LCB_95"] - core.DEADBAND_LINES[0], 1),
            "margin_below_ceiling_super": round(core.DEADBAND_LINES[1] - cmb_g_sup["System_UCB_95"], 1),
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
            "F_dist": g1["F_dist"],
            "se_F_dist": g1["se_F"],
            "m_DER": g2["m_DER"],
            "se_m_DER": g2["se_m"],
            "T_2028": g3["T_2028"],
            "se_T_2028": g3["se_T"],
            "se_T_2028_super": g3["se_T_super"],
            "E_2028": cmb_g["E_point"],
            "E_2028_se_mwh_yr": cmb_g["E_point"] * cmb_g["rel_se"],
            "LCB_95": cmb_g["System_LCB_95"],
            "UCB_95": cmb_g["System_UCB_95"],
            "rel_se": cmb_g["rel_se"],
            "LCB_95_super": cmb_g_sup["System_LCB_95"],
            "UCB_95_super": cmb_g_sup["System_UCB_95"],
            "rel_se_super": cmb_g_sup["rel_se"],
        },
        "step_details": {
            "s1_beta_coast": round(d1["beta_g"][0], 4),
            "s1_beta_forest": round(d1["beta_g"][1], 4),
            "s1_beta_coast_exact": float(d1["beta_g"][0]),
            "s1_beta_forest_exact": float(d1["beta_g"][1]),
            "s1_se_beta_coast": round(d1["se_beta"][0], 4),
            "s1_se_beta_forest": round(d1["se_beta"][1], 4),
            "s1_twfe_beta_coast": round(d1["beta_twfe"][0], 4),
            "s1_twfe_beta_forest": round(d1["beta_twfe"][1], 4),
            "s1_twfe_bias_pct": [
                round(100.0 * (r1["rigorous"]["coast"] / g1["coast"] - 1.0), 1),
                round(100.0 * (r1["rigorous"]["forest"] / g1["forest"] - 1.0), 1),
            ],
            "s1_r2_twfe": [round(d1["r2_twfe"][0], 3), round(d1["r2_twfe"][1], 3)],
            "s1_t_twfe": [round(d1["t_twfe"][0], 1), round(d1["t_twfe"][1], 1)],
            "s1_t_lead": [round(d1["t_lead"][0], 1), round(d1["t_lead"][1], 1)],
            "s1_J_ab2": [round(d1["J_ab2"][0], 2), round(d1["J_ab2"][1], 2)],
            "s1_df_ab2": [int(rc_s1["df_ab2"]), int(rf_s1["df_ab2"])],
            "s1_p_ab2": [round(d1["p_ab2"][0], 3), round(d1["p_ab2"][1], 3)],
            "s1_p_fod2": [round(rc_s1["p_fod2"], 3), round(rf_s1["p_fod2"], 3)],
            "s1_p_bb2": [round(rc_s1["p_bb2"], 3), round(rf_s1["p_bb2"], 3)],
            "s1_J_dyn_exog": [round(d1["J_dyn_exog"][0], 1), round(d1["J_dyn_exog"][1], 1)],
            "s1_dyn_pred_rho": [round(d1["dyn_pred_rho"][0], 3), round(d1["dyn_pred_rho"][1], 3)],
            "s1_z_golden": round(d1["z_g"], 2),
            "s1_z_twfe": round(d1["z_twfe"], 1),
            "s1_z_fd": round(d1["z_fd"], 1),
            "s1_variants": {k: [round(v["coast"], 1), round(v["forest"], 1), round(v["F_dist"], 4)] for k, v in r1["variants"].items()},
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
            "s3_b_mean_trunk": round(d3["b_mean"][0], 4),
            "s3_b_mean_loop": round(d3["b_mean"][1], 4),
            "s3_b_tw_trunk": round(d3["b_tw"][0], 4),
            "s3_b_tw_loop": round(d3["b_tw"][1], 4),
            "s3_b_pols_trunk": round(d3["b_pols"][0], 4),
            "s3_b_pols_loop": round(d3["b_pols"][1], 4),
            "s3_twfe_bias_pct": [round(d3["twfe_bias_pct"][0], 1), round(d3["twfe_bias_pct"][1], 1)],
            "s3_r2_tw": [round(d3["r2_tw"][0], 3), round(d3["r2_tw"][1], 3)],
            "s3_t_tw": [round(d3["t_tw"][0], 1), round(d3["t_tw"][1], 1)],
            "s3_F_hom": [round(d3["F_hom"][0], 1), round(d3["F_hom"][1], 1)],
            "s3_F_fe": [round(d3["F_fe"][0], 1), round(d3["F_fe"][1], 1)],
            "s3_z_gsu_cond": [round(d3["z_gsu_cond"][0], 1), round(d3["z_gsu_cond"][1], 1)],
            "s3_z_gsu_sup": [round(d3["z_gsu_sup"][0], 1), round(d3["z_gsu_sup"][1], 1)],
            "s3_r_logsd": [round(d3["corrs_trunk"]["log_sdL"], 3), round(d3["corrs_loop"]["log_sdL"], 3)],
            "s3_max_abs_r_uncorr": round(max_r_uncorr, 4),
            "s3_variants": {k: [round(v["T_trunk"], 1), round(v["T_loop"], 1), round(v["T_2028"], 1)] for k, v in r3["variants"].items()},
        },
        "shortcuts": {
            "s1_twfe": [round(r1["rigorous"]["coast"], 1), round(r1["rigorous"]["forest"], 1), round(r1["rigorous"]["F_dist"], 4)],
            "s1_pols": [round(r1["pols"]["coast"], 1), round(r1["pols"]["forest"], 1), round(r1["pols"]["F_dist"], 4)],
            "s1_re_gls": [round(r1["re"]["coast"], 1), round(r1["re"]["forest"], 1), round(r1["re"]["F_dist"], 4)],
            "s1_fd_ols": [round(r1["one_fact"]["coast"], 1), round(r1["one_fact"]["forest"], 1), round(r1["one_fact"]["F_dist"], 4)],
            "s1_xlag": [round(r1["xlag"]["coast"], 1), round(r1["xlag"]["forest"], 1), round(r1["xlag"]["F_dist"], 4)],
            "s1_xlead": [round(r1["xlead"]["coast"], 1), round(r1["xlead"]["forest"], 1), round(r1["xlead"]["F_dist"], 4)],
            "s1_ylag": [round(r1["ylag"]["coast"], 1), round(r1["ylag"]["forest"], 1), round(r1["ylag"]["F_dist"], 4)],
            "s1_dyn_exog": [round(r1["dyn_exog"]["coast"], 1), round(r1["dyn_exog"]["forest"], 1), round(r1["dyn_exog"]["F_dist"], 4)],
            "s1_direct": [0.0, 0.0, 1.0],
            "s2_twfe_ctym": [round(r2["rigorous"]["m_ring"], 3), round(r2["rigorous"]["m_hub"], 3), round(r2["rigorous"]["m_DER"], 4)],
            "s2_plain_twfe": [round(r2["direct"]["m_ring"], 3), round(r2["direct"]["m_hub"], 3), round(r2["direct"]["m_DER"], 4)],
            "s2_rank1": [round(r2["one_fact_r1"]["m_ring"], 3), round(r2["one_fact_r1"]["m_hub"], 3), round(r2["one_fact_r1"]["m_DER"], 4)],
            "s2_rank2": [round(r2["one_fact"]["m_ring"], 3), round(r2["one_fact"]["m_hub"], 3), round(r2["one_fact"]["m_DER"], 4)],
            "s2_1shot3pc": [round(r2["one_fact_1s2"]["m_ring"], 3), round(r2["one_fact_1s2"]["m_hub"], 3), round(r2["one_fact_1s2"]["m_DER"], 4)],
            "s2_fwl_pc1": [round(r2["fwl_pc1"]["m_ring"], 3), round(r2["fwl_pc1"]["m_hub"], 3), round(r2["fwl_pc1"]["m_DER"], 4)],
            "s3_twfe": [round(r3["rigorous"]["T_trunk"], 1), round(r3["rigorous"]["T_loop"], 1), round(r3["rigorous"]["T_2028"], 1)],
            "s3_re_gls": [round(r3["re"]["T_trunk"], 1), round(r3["re"]["T_loop"], 1), round(r3["re"]["T_2028"], 1)],
            "s3_wls": [round(r3["wls"]["T_trunk"], 1), round(r3["wls"]["T_loop"], 1), round(r3["wls"]["T_2028"], 1)],
            "s3_l2": [round(r3["l2"]["T_trunk"], 1), round(r3["l2"]["T_loop"], 1), round(r3["l2"]["T_2028"], 1)],
            "s3_mL": [round(r3["mL"]["T_trunk"], 1), round(r3["mL"]["T_loop"], 1), round(r3["mL"]["T_2028"], 1)],
            "s3_len": [round(r3["len"]["T_trunk"], 1), round(r3["len"]["T_loop"], 1), round(r3["len"]["T_2028"], 1)],
            "s3_pols": [round(r3["pols"]["T_trunk"], 1), round(r3["pols"]["T_loop"], 1), round(r3["pols"]["T_2028"], 1)],
            "combine_rigorous": _cmb_dict(cmb_rig),
            "combine_direct": _cmb_dict(cmb_dir),
            "combine_s1_lost": _cmb_dict(cmb_s1_only),
            "combine_s2_lost": _cmb_dict(cmb_s2_only),
            "combine_s3_twfe_lost": _cmb_dict(cmb_s3_twfe_only),
            "combine_s3_pols_lost": _cmb_dict(cmb_s3_pols_only),
            "combine_s1_s2_lost": _cmb_dict(cmb_s1_s2),
            "combine_s1_s3_lost": _cmb_dict(cmb_s1_s3),
            "combine_s2_s3_lost": _cmb_dict(cmb_s2_s3),
            "combine_s1_s2_s3_lost": _cmb_dict(cmb_s1_s2_s3),
            "combine_of_s1": _cmb_dict(cmb_of_s1),
            "combine_s1_pols": _cmb_dict(cmb_s1_pols),
            "combine_s1_re": _cmb_dict(cmb_s1_re),
            "combine_s1_xlag": _cmb_dict(cmb_s1_xlag),
            "combine_s1_xlead": _cmb_dict(cmb_s1_xlead),
            "combine_s1_ylag": _cmb_dict(cmb_s1_ylag),
            "combine_s1_dyn_exog": _cmb_dict(cmb_s1_dyn_exog),
            "combine_s1_direct": _cmb_dict(cmb_s1_direct),
            "combine_of_s2": _cmb_dict(cmb_of_s2),
            "combine_of_s2_r1": _cmb_dict(cmb_of_s2_r1),
            "combine_of_s2_1s": _cmb_dict(cmb_of_s2_1s),
            "combine_of_s2_fwl1": _cmb_dict(cmb_of_s2_fwl1),
            "combine_ccep_global": _cmb_dict(cmb_ccep_g),
            "combine_s3_re": _cmb_dict(cmb_s3_re),
            "combine_s3_wls": _cmb_dict(cmb_s3_wls),
            "combine_s3_l2": _cmb_dict(cmb_s3_l2),
            "combine_s3_mL": _cmb_dict(cmb_s3_mL),
            "combine_s3_len": _cmb_dict(cmb_s3_len),
            "twfe_subsets": {k: _cmb_dict(v) for k, v in twfe_sub.items()},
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
                "title": "2028 incremental distribution transfer outage burden (MWh/yr)",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "2028 local substation-specific DER reverse-power-flow severity multipliers",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "2028 110 kV transmission corridor contingency burden by corridor class (MWh/yr)",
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
                        "why": "Skips DMS-Legacy kWh/kW unit cutover, legacy ID crosswalk, XML corridor register, or NDJSON rev_seq settlement",
                    },
                    "careful": cf["counts"]["substation_weekly_rows"],
                    "thorough": cf["counts"]["substation_weekly_rows"],
                },
            },
            {
                "id": "R2",
                "name": "2028 incremental distribution transfer outage burden (S1)",
                "graded_as": "Ask 1",
                "step": "Step1",
                "figure": "R2_distribution_transfer_burden_mwh",
                "depends": ["R1"],
                "golden": {
                    "coastal": round(g1["coast"], 1),
                    "forest": round(g1["forest"], 1),
                },
                "bands": {
                    "coastal": figures["bands"]["S1_Coastal_Transfer_Burden_MWh"],
                    "forest": figures["bands"]["S1_Forest_Transfer_Burden_MWh"],
                },
                "precedent": ["L140", "L141", "L153"],
                "passes": {
                    "quick": {"coastal": 0.0, "forest": 0.0},
                    "careful": {"coastal": round(r1["rigorous"]["coast"], 1), "forest": round(r1["rigorous"]["forest"], 1)},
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
                    "careful": {"ring": round(r2["rigorous"]["m_ring"], 3), "hub": round(r2["rigorous"]["m_hub"], 3)},
                    "thorough": {"ring": round(g2["m_ring"], 3), "hub": round(g2["m_hub"], 3)},
                },
            },
            {
                "id": "R4",
                "name": "2028 110 kV transmission corridor contingency burden by corridor class (S3)",
                "graded_as": "Ask 3",
                "step": "Step3",
                "figure": "R4_transmission_corridor_burden",
                "depends": ["R1"],
                "golden": {
                    "trunk": round(g3["T_trunk"], 1),
                    "loop": round(g3["T_loop"], 1),
                },
                "bands": {
                    "trunk": figures["bands"]["S3_Trunk_Corridor_Burden_MWh"],
                    "loop": figures["bands"]["S3_Loop_Corridor_Burden_MWh"],
                },
                "precedent": ["L147", "L148", "L150"],
                "passes": {
                    "quick": {"trunk": round(r3["direct"]["T_trunk"], 1), "loop": round(r3["direct"]["T_loop"], 1)},
                    "careful": {"trunk": round(r3["rigorous"]["T_trunk"], 1), "loop": round(r3["rigorous"]["T_loop"], 1)},
                    "thorough": {"trunk": round(g3["T_trunk"], 1), "loop": round(g3["T_loop"], 1)},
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
                        "why": f"Rigorous all-TWFE standard routes inflate 95% CI to [{cmb_rig['System_LCB_95']:.1f}, {cmb_rig['System_UCB_95']:.1f}] MWh/yr and file {core.call_label(cmb_rig)[1]}",
                    },
                    "thorough": [g_lbl],
                },
            },
        ],
        "hints": [
            {
                "sentence": "In the 5-year 10 kV feeder panel, Q4-committed backup-transfer loading X_it is sequentially exogenous (predetermined) with negative post-outage derating feedback violating strict exogeneity; estimate via predetermined-X FD-GMM, Arellano-Bover FOD-GMM, FOD-2SLS, FD-2SLS, or Blundell-Bond System GMM",
                "rescues": ["R2"],
            },
            {
                "sentence": "Substation DER telemetry carries rank-3 county-demeaned interactive latent factors (two shared with DER exports plus one dominant orthogonal factor); fit rank-3 Bai interactive fixed effects or debiased nuclear-norm regularization",
                "rescues": ["R3"],
            },
            {
                "sentence": "In the 48-month 110 kV corridor panel, heterogeneous corridor thermal sensitivities correlate with within-corridor load volatility so PanelOLS TWFE variance-weights high-volatility corridors upward while Pooled OLS collapses downward; fit joint IWFE, Mean Group, Swamy Random Coefficients, MixedLM REML, Empirical Bayes BLUP, or inverse-load-variance-weighted FE",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {
                "name": "Golden (AB2 Predetermined-X FD-GMM + Bai Rank-3 IFE + Joint IWFE)",
                "answer": [g_lbl],
                "golden": True,
            },
            {
                "name": "Direct (Zero-transfer + Plain TWFE + Pooled OLS)",
                "answer": [core.call_label(cmb_dir)[1]],
            },
            {
                "name": "Rigorous standard (PanelOLS TWFE on all three steps)",
                "answer": [core.call_label(cmb_rig)[1]],
            },
            {
                "name": "S1 lost alone (PanelOLS TWFE predetermined-feedback bias)",
                "answer": [core.call_label(cmb_s1_only)[1]],
            },
            {
                "name": "S2 lost alone (TWFE + County x Month FE)",
                "answer": [core.call_label(cmb_s2_only)[1]],
            },
            {
                "name": "S3 lost alone (PanelOLS TWFE variance-weighting bias)",
                "answer": [core.call_label(cmb_s3_twfe_only)[1]],
            },
            {
                "name": "S3 lost alone (Pooled OLS omitted corridor hardening)",
                "answer": [core.call_label(cmb_s3_pols_only)[1]],
            },
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": [g_lbl],
            "golden_family": [
                {"name": "AB2_BaiR3_IWFE", "answer": [g_lbl]},
                {"name": "FOD2_BaiR4_SwamyRC", "answer": [core.call_label(core.combine_system(r1["variants"]["fod2_gmm"], r2["variants"]["bai_ife_r4"], r3["variants"]["swamy_rc_gls"]))[1]]},
                {"name": "BB2_NucDeb_MixedLM", "answer": [core.call_label(core.combine_system(r1["variants"]["bb2_sys_gmm"], r2["variants"]["nuc_deb_105"], r3["variants"]["mixedlm_reml"]))[1]]},
                {"name": "FD2SLS_xtm2_HuberR3_EB", "answer": [core.call_label(core.combine_system(r1["variants"]["fd_2sls_xtm2"], r2["variants"]["huber_ife_r3"], r3["variants"]["eb_blup"]))[1]]},
                {"name": "FOD2SLS_xtm1_FWL2_IVWFE", "answer": [core.call_label(core.combine_system(r1["variants"]["fod_2sls_xtm1"], r2["variants"]["fwl_x_pc2"], r3["variants"]["ivw_fe_loadvar"]))[1]]},
            ],
            "shortcuts": [
                {"name": "rigorous_all_twfe", "answer": [core.call_label(cmb_rig)[1]]},
                {"name": "s1_twfe_only", "answer": [core.call_label(cmb_s1_only)[1]]},
                {"name": "s1_fd_ols_only", "answer": [core.call_label(cmb_of_s1)[1]]},
                {"name": "s1_dyn_exog_only", "answer": [core.call_label(cmb_s1_dyn_exog)[1]]},
                {"name": "s2_twfe_ctym_only", "answer": [core.call_label(cmb_s2_only)[1]]},
                {"name": "s2_rank2_only", "answer": [core.call_label(cmb_of_s2)[1]]},
                {"name": "s2_ccep_only", "answer": [core.call_label(cmb_ccep_g)[1]]},
                {"name": "s3_twfe_only", "answer": [core.call_label(cmb_s3_twfe_only)[1]]},
                {"name": "s3_pols_only", "answer": [core.call_label(cmb_s3_pols_only)[1]]},
                {"name": "s3_re_gls_only", "answer": [core.call_label(cmb_s3_re)[1]]},
            ],
            "perturbations": [
                {"input": "Step 1 transfer burden +8%", "answer": [core.call_label(core.combine_system({"F_dist": 1.0 + 1.08 * (g1["coast"] + g1["forest"]) / core.S1_DIST_REF_MWH, "se_F": g1["se_F"]}, g2, g3))[1]]},
                {"input": "Step 1 transfer burden -8%", "answer": [core.call_label(core.combine_system({"F_dist": 1.0 + 0.92 * (g1["coast"] + g1["forest"]) / core.S1_DIST_REF_MWH, "se_F": g1["se_F"]}, g2, g3))[1]]},
                {"input": "Step 2 DER excess +15%", "answer": [core.call_label(core.combine_system(g1, {"m_DER": 1.0 + 1.15 * (g2["m_DER"] - 1.0), "se_m": g2["se_m"]}, g3))[1]]},
                {"input": "Step 2 DER excess -15%", "answer": [core.call_label(core.combine_system(g1, {"m_DER": 1.0 + 0.85 * (g2["m_DER"] - 1.0), "se_m": g2["se_m"]}, g3))[1]]},
                {"input": "Step 3 corridor burden +8%", "answer": [core.call_label(core.combine_system(g1, g2, {"T_2028": 1.08 * g3["T_2028"], "se_T": g3["se_T"]}))[1]]},
                {"input": "Step 3 corridor burden -8%", "answer": [core.call_label(core.combine_system(g1, g2, {"T_2028": 0.92 * g3["T_2028"], "se_T": g3["se_T"]}))[1]]},
            ],
        },
        "factorial": {
            "golden_answer": [g_lbl],
            "reflex_route": {"answer": [core.call_label(cmb_rig)[1]]},
            "judgments": [
                {
                    "id": "J0",
                    "name": "Conforming DMS-Legacy kWh/kW unit cutover, SQLite ID crosswalk, NDJSON rev_seq, and XML 110 kV corridor register",
                    "kind": "reflex",
                    "precedent": ["R198"],
                },
                {
                    "id": "S1",
                    "name": "Sequential-exogeneity predetermined-regressor feedback GMM/2SLS on 5-year 10 kV feeder transfer burden",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L140", "L141", "L153"],
                    "dropped": {"answer": [core.call_label(twfe_sub["S1_TWFE"])[1]], "results_moved": ["R2", "R5"]},
                    "alone": {"answer": [core.call_label(twfe_sub["S2_TWFE+S3_TWFE"])[1]], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Rank-3 county-demeaned Bai interactive fixed effects on local substation-specific DER multipliers",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L93", "L148", "L150"],
                    "dropped": {"answer": [core.call_label(twfe_sub["S2_TWFE"])[1]], "results_moved": ["R3", "R5"]},
                    "alone": {"answer": [core.call_label(twfe_sub["S1_TWFE+S3_TWFE"])[1]], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Heterogeneous-slope IWFE / Mean Group / Swamy RC correction for TWFE within-corridor load-variance weighting",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L147", "L148", "L150"],
                    "dropped": {"answer": [core.call_label(twfe_sub["S3_TWFE"])[1]], "results_moved": ["R4", "R5"]},
                    "alone": {"answer": [core.call_label(twfe_sub["S1_TWFE+S2_TWFE"])[1]], "results_rescued": ["R4"]},
                },
            ],
        },
    }

    with open(os.path.join(gen_dir, "effort.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")

    return figures


if __name__ == "__main__":
    task_dir = os.path.abspath(os.path.join(HERE, ".."))
    figs = run_analysis(task_dir)
    c = figs["combine"]
    g = figs["graded"]
    print(
        f"analysis.py OK (Arch 17): E_2028={c['E_2028']} [{c['LCB_95']}, {c['UCB_95']}] "
        f"(super [{c['LCB_95_super']}, {c['UCB_95_super']}]) -> {c['verdict']}"
    )
    print(f"  Graded: {g}")
    print(f"  Bands:  {figs['bands']}")
    print(f"  Cartesian {c['n_cart_total']} min margins: +{c['min_cart_margin_above_floor']} / +{c['min_cart_margin_below_ceiling']}")
