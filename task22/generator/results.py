#!/usr/bin/env python3
"""task22/generator/results.py (Architecture 7): Parse ONLY the cut pack under task22/target/,
run the complete golden estimators, 14 step variants per step, 3,375 Cartesian combinations,
wrong routes, falsification checks, and emit BOTH task22/generator/figures.json and
task22/generator/effort.json from the same computed objects.
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core        # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
ZONES = WD.ZONES
NZ = WD.NZ
Z_IDX = WD.Z_IDX
SEC_IDX = {s: i for i, s in enumerate(core.S3_SECTORS)}


def _parse_date(s):
    s = s.strip()
    if not s:
        return None
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def _ym_to_idx(ym_str):
    y, m = ym_str.strip().split("-")
    return (int(y) - 2021) * 12 + int(m)


def load_system1(target_dir):
    """Load and conform System 1 strictly from target/ CSVs (returning core-compatible dict + cleaning counts)."""
    # 1. Crosswalk
    xwalk = {}
    with open(os.path.join(target_dir, F["bay_xwalk"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            xwalk[r["legacy_bay_id"]] = r["canonical_bay_id"]

    # 2. Commissioning log (drop TEST_CANCELLED, latest export_date per spell_id)
    comm_raw = 0
    comm_test = 0
    comm_by_spell = {}
    with open(os.path.join(target_dir, F["acpu_log"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            comm_raw += 1
            if r["record_status"] != "ACTIVE":
                comm_test += 1
                continue
            sid = r["spell_id"]
            ed = r["export_date"]
            if sid not in comm_by_spell or ed > comm_by_spell[sid][0]:
                comm_by_spell[sid] = (ed, _parse_date(r["commissioning_date"]), r["bay_id"])
    comm_dups = comm_raw - comm_test - len(comm_by_spell)

    # 3. Watch spells (drop TEST_CANCELLED, latest export_date per spell_id, bridge legacy bay_id)
    sp_raw = 0
    sp_test = 0
    sp_by_id = {}
    with open(os.path.join(target_dir, F["watch_spells"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sp_raw += 1
            if r["record_status"] != "ACTIVE":
                sp_test += 1
                continue
            sid = r["spell_id"]
            ed = r["export_date"]
            if sid not in sp_by_id or ed > sp_by_id[sid][0]:
                sp_by_id[sid] = (ed, r)
    sp_dups = sp_raw - sp_test - len(sp_by_id)

    n = len(sp_by_id)
    z_arr = np.zeros(n, dtype=int)
    X = np.zeros((n, 5))
    entry_year = np.zeros(n, dtype=int)
    max_obs_m = np.zeros(n, dtype=int)
    comm_month = np.zeros(n, dtype=int)
    end_month = np.zeros(n, dtype=int)
    outcome = np.zeros(n, dtype=int)
    sev_mwh = np.zeros(n)
    legacy_bridged = 0

    for i, sid in enumerate(sorted(sp_by_id.keys())):
        r = sp_by_id[sid][1]
        bay = r["bay_id"]
        if bay in xwalk:
            bay = xwalk[bay]
            legacy_bridged += 1
        zi = Z_IDX[r["zone"]]
        z_arr[i] = zi
        age = float(r["age_yr"])
        load = float(r["loading_pct"])
        dga = float(r["dga_index"])
        vkv = int(r["voltage_kv"])
        X[i] = [
            (age - 20.0) / 10.0,
            (load - 70.0) / 12.0,
            (dga - 2.6) / 1.1,
            1.0 if vkv == 220 else 0.0,
            1.0 if vkv == 500 else 0.0,
        ]
        d_ent = _parse_date(r["entry_date"])
        d_end = _parse_date(r["end_date"])
        ey = d_ent.year
        em = d_ent.month
        entry_year[i] = ey
        max_obs_m[i] = 12 if ey < 2026 else (13 - em)
        oc_s = r["spell_outcome"]
        if oc_s == "FORCED_TRIP":
            outcome[i] = 1
            end_month[i] = (d_end.year - ey) * 12 + (d_end.month - em) + 1
            sev_mwh[i] = float(r["forced_outage_mwh"])
        elif oc_s == "CLEARED_NO_TRIP":
            outcome[i] = 2
            end_month[i] = (d_end.year - ey) * 12 + (d_end.month - em) + 1
        elif oc_s == "CYCLE_END_ACTIVE":
            outcome[i] = 0
            end_month[i] = (d_end.year - ey) * 12 + (d_end.month - em) + 1
        elif oc_s == "OPEN_ACTIVE":
            outcome[i] = 0
            end_month[i] = (2026 - ey) * 12 + (12 - em) + 1
        else:
            raise ValueError(f"Unknown spell_outcome: {oc_s}")

        if sid in comm_by_spell:
            _, d_comm, c_bay = comm_by_spell[sid]
            assert c_bay == bay, f"Crosswalk mismatch on {sid}: {c_bay} vs {bay}"
            comm_month[i] = (d_comm.year - ey) * 12 + (d_comm.month - em) + 1

    # 4. Watch fleet Dec 2026
    fl_rows = []
    with open(os.path.join(target_dir, F["watch_fleet"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            fl_rows.append(r)
    fl_rows.sort(key=lambda r: r["bay_id"])
    nf = len(fl_rows)
    z_fleet = np.zeros(nf, dtype=int)
    X_fleet = np.zeros((nf, 5))
    for i, r in enumerate(fl_rows):
        z_fleet[i] = Z_IDX[r["zone"]]
        vkv = int(r["voltage_kv"])
        X_fleet[i] = [
            (float(r["age_yr"]) - 20.0) / 10.0,
            (float(r["loading_pct"]) - 70.0) / 12.0,
            (float(r["dga_index"]) - 2.6) / 1.1,
            1.0 if vkv == 220 else 0.0,
            1.0 if vkv == 500 else 0.0,
        ]

    w1_rec = {
        "z": z_arr, "X": X, "entry_year": entry_year, "max_obs_m": max_obs_m,
        "comm_month": comm_month, "end_month": end_month, "outcome": outcome, "sev_mwh": sev_mwh,
        "z_fleet": z_fleet, "X_fleet": X_fleet,
    }
    stats = {
        "s1_spells_raw_rows": sp_raw,
        "s1_spells_test_dropped": sp_test,
        "s1_spells_dups_dropped": sp_dups,
        "s1_spells_clean_rows": n,
        "s1_legacy_bridged": legacy_bridged,
        "s1_crosswalk_rows": len(xwalk),
        "s1_comm_raw_rows": comm_raw,
        "s1_comm_test_dropped": comm_test,
        "s1_comm_dups_dropped": comm_dups,
        "s1_comm_clean_rows": len(comm_by_spell),
        "s1_fleet_total": nf,
        "s1_fleet_by_zone": {ZONES[zi]: int(np.sum(z_fleet == zi)) for zi in range(NZ)},
        "s1_forced_trips": int(np.sum(outcome == 1)),
        "s1_cleared_no_trip": int(np.sum(outcome == 2)),
        "s1_open_or_cycle_end": int(np.sum(outcome == 0)),
    }
    return w1_rec, stats


def load_system2(target_dir):
    """Load and conform System 2 strictly from target/ CSVs and XLSX."""
    # 1. Corridor asset register
    reg = {}
    with open(os.path.join(target_dir, F["corr_reg"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            reg[r["corridor_id"]] = r
    cids = sorted(reg.keys())
    cid_idx = {cid: i for i, cid in enumerate(cids)}
    n_c = len(cids)

    z_c = np.zeros(n_c, dtype=int)
    length_km = np.zeros(n_c)
    age_yr = np.zeros(n_c)
    volt_kv = np.zeros(n_c, dtype=int)
    rating_mw = np.zeros(n_c)
    for i, cid in enumerate(cids):
        r = reg[cid]
        z_c[i] = Z_IDX[r["zone"]]
        length_km[i] = float(r["length_km"])
        age_yr[i] = float(r["conductor_age_yr"])
        volt_kv[i] = int(r["voltage_kv"])
        rating_mw[i] = float(r["thermal_rating_mw"])

    # 2. Quarterly bus flows -> mean 2021-2026 (load - gen)/rating AND 2026-only check
    load_sum = np.zeros(n_c)
    gen_sum = np.zeros(n_c)
    q_cnt = np.zeros(n_c)
    load26_sum = np.zeros(n_c)
    gen26_sum = np.zeros(n_c)
    q26_cnt = np.zeros(n_c)
    flow_rows_n = 0
    with open(os.path.join(target_dir, F["bus_flows"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            flow_rows_n += 1
            ci = cid_idx[r["corridor_id"]]
            lm = float(r["mean_bus_load_mw"])
            gm = float(r["mean_bus_gen_mw"])
            load_sum[ci] += lm
            gen_sum[ci] += gm
            q_cnt[ci] += 1
            if int(r["year"]) == 2026:
                load26_sum[ci] += lm
                gen26_sum[ci] += gm
                q26_cnt[ci] += 1
    bus_load_base = load_sum / q_cnt
    bus_gen_base = gen_sum / q_cnt
    r_base = (bus_load_base - bus_gen_base) / rating_mw
    r_base_2026 = ((load26_sum / q26_cnt) - (gen26_sum / q26_cnt)) / rating_mw

    # 3. 2027 transfer plan XLSX
    delta_27 = np.zeros(n_c)
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["transfer_plan"]), data_only=True)
    ws = wb["Transfer_Plan_2027"]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        ci = cid_idx[str(row[0])]
        delta_27[ci] = float(row[2]) / 100.0
    wb.close()

    # 4. Historical corridor outage panel (drop TEST_CANCELLED, latest export_date per (corridor_id, year))
    pan_raw = 0
    pan_test = 0
    pan_by_key = {}
    with open(os.path.join(target_dir, F["corr_panel"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            pan_raw += 1
            if r["record_status"] != "ACTIVE":
                pan_test += 1
                continue
            key = (r["corridor_id"], int(r["year"]))
            ed = r["export_date"]
            if key not in pan_by_key or ed > pan_by_key[key][0]:
                pan_by_key[key] = (ed, r)
    pan_dups = pan_raw - pan_test - len(pan_by_key)

    n_p = len(pan_by_key)
    z_p = np.zeros(n_p, dtype=int)
    c_p = np.zeros(n_p, dtype=int)
    yr_p = np.zeros(n_p, dtype=int)
    len_p = np.zeros(n_p)
    age_p = np.zeros(n_p)
    v_p = np.zeros(n_p, dtype=int)
    rat_p = np.zeros(n_p)
    r_p = np.zeros(n_p)
    r_p_2026 = np.zeros(n_p)
    delta_p = np.zeros(n_p)
    y_p = np.zeros(n_p)

    for i, key in enumerate(sorted(pan_by_key.keys(), key=lambda x: (x[1], cid_idx[x[0]]))):
        r = pan_by_key[key][1]
        ci = cid_idx[key[0]]
        yr = key[1]
        z_p[i] = z_c[ci]
        c_p[i] = ci
        yr_p[i] = yr
        len_p[i] = length_km[ci]
        age_p[i] = age_yr[ci] + (yr - 2026)
        v_p[i] = volt_kv[ci]
        rat_p[i] = rating_mw[ci]
        r_p[i] = r_base[ci]
        r_p_2026[i] = r_base_2026[ci]
        delta_p[i] = float(r["annual_net_load_shift_pct"]) / 100.0
        y_p[i] = float(r["forced_outage_mwh"])

    w2_rec = {
        "z_c": z_c, "length_km": length_km, "age_yr": age_yr, "volt_kv": volt_kv,
        "rating_mw": rating_mw, "r_base": r_base, "r_base_2026": r_base_2026,
        "bus_load_base": bus_load_base, "bus_gen_base": bus_gen_base,
        "z_p": z_p, "c_p": c_p, "yr_p": yr_p, "len_p": len_p, "age_p": age_p, "v_p": v_p,
        "rat_p": rat_p, "r_p": r_p, "r_p_2026": r_p_2026, "delta_p": delta_p, "y_p": y_p,
        "delta_27": delta_27, "age_27": age_yr + 1.0,
    }
    stats = {
        "s2_corridors_total": n_c,
        "s2_corridors_by_zone": {ZONES[zi]: int(np.sum(z_c == zi)) for zi in range(NZ)},
        "s2_importing_by_zone": {ZONES[zi]: int(np.sum((z_c == zi) & (r_base > 0))) for zi in range(NZ)},
        "s2_exporting_by_zone": {ZONES[zi]: int(np.sum((z_c == zi) & (r_base < 0))) for zi in range(NZ)},
        "s2_panel_raw_rows": pan_raw,
        "s2_panel_test_dropped": pan_test,
        "s2_panel_dups_dropped": pan_dups,
        "s2_panel_clean_rows": n_p,
        "s2_bus_flow_rows": flow_rows_n,
        "s2_uncond_mean_by_zone": {ZONES[zi]: round(float(np.mean(y_p[z_p == zi])), 3) for zi in range(NZ)},
    }
    return w2_rec, stats


def load_system3(target_dir):
    """Load and conform System 3 strictly from target/ CSVs."""
    # 1. Permanent FFR enrollment register
    reg = {}
    with open(os.path.join(target_dir, F["ffr_reg"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            reg[r["facility_id"]] = r
    fids = sorted(reg.keys())
    fid_idx = {fid: i for i, fid in enumerate(fids)}
    n_tot = len(fids)

    z_arr = np.zeros(n_tot, dtype=int)
    sec_arr = np.zeros(n_tot, dtype=int)
    mw_arr = np.zeros(n_tot)
    enroll_m = np.zeros(n_tot, dtype=int)
    contract_end_m = np.zeros(n_tot, dtype=int)
    for i, fid in enumerate(fids):
        r = reg[fid]
        z_arr[i] = Z_IDX[r["zone"]]
        sec_arr[i] = SEC_IDX[r["sector"]]
        mw_arr[i] = float(r["contracted_mw"])
        enroll_m[i] = _ym_to_idx(r["enrollment_month"])
        contract_end_m[i] = _ym_to_idx(r["contract_end_month"])

    # 2. Monthly active settlement telemetry (drop TEST_CANCELLED, latest export_date per (facility_id, month))
    tel_raw = 0
    tel_test = 0
    tel_by_key = {}
    with open(os.path.join(target_dir, F["ffr_tel"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            tel_raw += 1
            if r["record_status"] != "ACTIVE":
                tel_test += 1
                continue
            key = (fid_idx[r["facility_id"]], _ym_to_idx(r["month"]))
            ed = r["export_date"]
            if key not in tel_by_key or ed > tel_by_key[key][0]:
                tel_by_key[key] = (ed, float(r["availability_ratio"]))
    tel_dups = tel_raw - tel_test - len(tel_by_key)

    # Reconstruct last_active_m, exited_early, active_dec26 directly from telemetry + register
    n_rows = len(tel_by_key)
    fac_rep = np.zeros(n_rows, dtype=int)
    cal_rep = np.zeros(n_rows, dtype=int)
    avail_obs = np.zeros(n_rows)
    last_active_m = np.zeros(n_tot, dtype=int)

    for k, (key, (_, av)) in enumerate(sorted(tel_by_key.items())):
        fi, cm = key
        fac_rep[k] = fi
        cal_rep[k] = cm
        avail_obs[k] = av
        if cm > last_active_m[fi]:
            last_active_m[fi] = cm

    ten_rep = cal_rep - enroll_m[fac_rep] + 1
    cmon_rep = ((cal_rep - 1) % 12) + 1

    exited_early = last_active_m < np.minimum(contract_end_m, core.S3_MONTHS_HIST)
    active_dec26 = last_active_m == core.S3_MONTHS_HIST

    # 3. Verify active_ffr_roster_2026_12.csv matches reconstructed roster_mask 1-to-1
    roster_fids = set()
    with open(os.path.join(target_dir, F["ffr_roster"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            roster_fids.add(r["facility_id"])
    roster_mask = active_dec26 & (contract_end_m >= 73)
    rec_fids = {fids[i] for i in np.where(roster_mask)[0]}
    assert roster_fids == rec_fids, f"Roster mismatch: {len(roster_fids)} vs {len(rec_fids)}"

    # 4. Verify peak_contingency_hours_2027.csv
    peak_hrs = np.zeros(12)
    with open(os.path.join(target_dir, F["peak_hrs"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            mo = int(r["month"].split("-")[1])
            peak_hrs[mo - 1] = float(r["expected_n1_contingency_hours"])
    assert np.allclose(peak_hrs, core.S3_PEAK_HRS_2027, atol=1e-6)

    w3_rec = {
        "z": z_arr, "sec": sec_arr, "mw": mw_arr, "enroll_m": enroll_m, "contract_end_m": contract_end_m,
        "last_active_m": last_active_m, "exited_early": exited_early, "active_dec26": active_dec26,
        "roster_mask": roster_mask,
        "fac_rep": fac_rep, "ten_rep": ten_rep, "cal_rep": cal_rep, "cmon_rep": cmon_rep, "avail_obs": avail_obs,
    }
    stats = {
        "s3_enrolled_total": n_tot,
        "s3_enrolled_per_zone": int(n_tot // NZ),
        "s3_tel_raw_rows": tel_raw,
        "s3_tel_test_dropped": tel_test,
        "s3_tel_dups_dropped": tel_dups,
        "s3_tel_clean_rows": n_rows,
        "s3_exited_early_total": int(np.sum(exited_early)),
        "s3_matured_pre_dec26": int(np.sum((~exited_early) & (~active_dec26))),
        "s3_matured_dec26": int(np.sum(active_dec26 & (~roster_mask))),
        "s3_matured_total": int(np.sum((~exited_early) & (~roster_mask))),
        "s3_roster_total": int(np.sum(roster_mask)),
        "s3_roster_by_zone": {ZONES[zi]: int(np.sum(roster_mask & (z_arr == zi))) for zi in range(NZ)},
        "s3_roster_mw_by_zone": {ZONES[zi]: round(float(np.sum(mw_arr[roster_mask & (z_arr == zi)])), 2) for zi in range(NZ)},
        "s3_peak_hours_total": round(float(np.sum(peak_hrs)), 2),
    }
    return w3_rec, stats


def _make_band(g_val, fam_vals):
    lo_f = float(min(list(fam_vals) + [g_val]))
    hi_f = float(max(list(fam_vals) + [g_val]))
    w_f = hi_f - lo_f
    lo = min(lo_f - 0.25 * w_f, g_val * 0.969)
    hi = max(hi_f + 0.25 * w_f, g_val * 1.031)
    return [round(lo, 2), round(hi, 2)]


def _call_vec(net_vec):
    return [1 if float(net_vec[i]) >= float(core.CEILING_MWH[i]) else 0 for i in range(NZ)]


def _standby_mwh(net_vec):
    return [int(round(core.STANDBY_BLOCK_MWH[i])) if float(net_vec[i]) >= float(core.CEILING_MWH[i]) else 0 for i in range(NZ)]


def compute_all(target_dir):
    w1, st1 = load_system1(target_dir)
    w2, st2 = load_system2(target_dir)
    w3, st3 = load_system3(target_dir)

    # Golden fits from cut pack (matching core.py lines 1450-1452 identically)
    g1 = core.s1_fit_tv(w1, link="logit", basis="month_dummies", sev_mode="pooled")
    g2 = core.s2_fit(w2, model="log_ols", feature="r_x_delta")
    g3 = core.s3_fit(w3, haz_model="cloglog_logten", av_model="wls")

    # Assert exact reproduction against frozen core.py worlds (< 0.05 MWh)
    w1_c, w2_c, w3_c = core.s1_world(), core.s2_world(), core.s3_world()
    g1_c = core.s1_fit_tv(w1_c, link="logit", basis="month_dummies", sev_mode="pooled")
    g2_c = core.s2_fit(w2_c, model="log_ols", feature="r_x_delta")
    g3_c = core.s3_fit(w3_c, haz_model="cloglog_logten", av_model="wls")
    assert np.max(np.abs(g1 - g1_c)) < 0.05, f"Step 1 drift vs core.py: {g1 - g1_c}"
    assert np.max(np.abs(g2 - g2_c)) < 0.05, f"Step 2 drift vs core.py: {g2 - g2_c}"
    assert np.max(np.abs(g3 - g3_c)) < 0.05, f"Step 3 drift vs core.py: {g3 - g3_c}"

    # Also test Step 2 using 2026-only quarterly bus flows (fork closure check!)
    w2_2026 = dict(w2)
    w2_2026["r_base"] = w2["r_base_2026"]
    w2_2026["r_p"] = w2["r_p_2026"]
    g2_r2026 = core.s2_fit(w2_2026, model="log_ols", feature="r_x_delta")

    # 14 step variants per step (exact same 14 specifications as core.py lines 1455-1502)
    v1_dict = {
        "v01_cloglog":          core.s1_fit_tv(w1, link="cloglog", basis="month_dummies"),
        "v02_piecewise_6":      core.s1_fit_tv(w1, link="logit",   basis="piecewise_6"),
        "v03_piecewise_4":      core.s1_fit_tv(w1, link="logit",   basis="piecewise_4"),
        "v04_poly3":            core.s1_fit_tv(w1, link="logit",   basis="poly3"),
        "v05_year_fe":          core.s1_fit_tv(w1, link="logit",   basis="month_dummies", year_fe=True),
        "v06_complete_21_25":   core.s1_fit_tv(w1, link="logit",   basis="month_dummies", only_complete=True),
        "v07_win_22_26":        core.s1_fit_tv(w1, link="logit",   basis="month_dummies", start_year=2022),
        "v08_sev_per_zone":     core.s1_fit_tv(w1, link="logit",   basis="month_dummies", sev_mode="per_zone"),
        "v09_sev_with_acpu":    core.s1_fit_tv(w1, link="logit",   basis="month_dummies", sev_mode="with_acpu"),
        "v10_sev_ols":          core.s1_fit_tv(w1, link="logit",   basis="month_dummies", sev_mode="ols"),
        "v11_clear_no_acpu":    core.s1_fit_tv(w1, link="logit",   basis="month_dummies", clear_acpu_free=False),
        "v12_cov_x_acpu":       core.s1_fit_tv(w1, link="logit",   basis="month_dummies", cov_x_acpu=True),
        "v13_cloglog_21_25":    core.s1_fit_tv(w1, link="cloglog", basis="piecewise_6",   only_complete=True),
        "v14_win_23_26":        core.s1_fit_tv(w1, link="logit",   basis="month_dummies", start_year=2023),
    }
    v2_dict = {
        "v01_wls":              core.s2_fit(w2, model="log_wls",     feature="r_x_delta"),
        "v02_huber":            core.s2_fit(w2, model="huber",       feature="r_x_delta"),
        "v03_ridge":            core.s2_fit(w2, model="ridge",       feature="r_x_delta"),
        "v04_gamma_glm":        core.s2_fit(w2, model="gamma_glm",   feature="r_x_delta"),
        "v05_poisson_glm":      core.s2_fit(w2, model="poisson_glm", feature="r_x_delta"),
        "v06_u_sq":             core.s2_fit(w2, model="log_ols",     feature="u_sq"),
        "v07_regime_sign":      core.s2_fit(w2, model="log_ols",     feature="regime_sign"),
        "v08_abs_u_diff":       core.s2_fit(w2, model="log_ols",     feature="abs_u_diff"),
        "v09_year_fe":          core.s2_fit(w2, model="log_ols",     feature="r_x_delta", year_fe=True),
        "v10_zone_slope":       core.s2_fit(w2, model="log_ols",     feature="r_x_delta", zone_slope=True),
        "v11_no_quad":          core.s2_fit(w2, model="log_ols",     feature="r_x_delta", quad_delta=False),
        "v12_win_22_26":        core.s2_fit(w2, model="log_ols",     feature="r_x_delta", start_year=2022),
        "v13_win_23_26":        core.s2_fit(w2, model="log_ols",     feature="r_x_delta", start_year=2023),
        "v14_gamma_usq":        core.s2_fit(w2, model="gamma_glm",   feature="u_sq"),
    }
    v3_dict = {
        "v01_logit_logten":     core.s3_fit(w3, haz_model="logit_logten",   av_model="wls"),
        "v02_piecewise_ten":    core.s3_fit(w3, haz_model="piecewise_ten",  av_model="wls"),
        "v03_poly_logten":      core.s3_fit(w3, haz_model="poly_logten",    av_model="wls"),
        "v04_km_zone_sec":      core.s3_fit(w3, haz_model="km_zone_sec",    av_model="wls"),
        "v05_per_zone_alpha":   core.s3_fit(w3, haz_model="cloglog_logten", av_model="wls", per_zone_alpha=True),
        "v06_year_fe":          core.s3_fit(w3, haz_model="cloglog_logten", av_model="wls", year_fe=True),
        "v07_mw_weighted":      core.s3_fit(w3, haz_model="cloglog_logten", av_model="wls", mw_weighted=True),
        "v08_av_ols":           core.s3_fit(w3, haz_model="cloglog_logten", av_model="ols"),
        "v09_av_wls_zone":      core.s3_fit(w3, haz_model="cloglog_logten", av_model="wls_zone"),
        "v10_av_flat_seas":     core.s3_fit(w3, haz_model="cloglog_logten", av_model="flat_season"),
        "v11_win_22_26":        core.s3_fit(w3, haz_model="cloglog_logten", av_model="wls", start_cal=13),
        "v12_win_23_26":        core.s3_fit(w3, haz_model="cloglog_logten", av_model="wls", start_cal=25),
        "v13_logit_pza":        core.s3_fit(w3, haz_model="logit_logten",   av_model="wls", per_zone_alpha=True),
        "v14_pw_av_zone":       core.s3_fit(w3, haz_model="piecewise_ten",  av_model="wls_zone"),
    }

    v1_list = list(v1_dict.values())
    v2_list = list(v2_dict.values())
    v3_list = list(v3_dict.values())

    f1_arr = np.vstack([g1] + v1_list)
    f2_arr = np.vstack([g2] + v2_list)
    f3_arr = np.vstack([g3] + v3_list)
    all_high_net = f1_arr.max(axis=0) + f2_arr.max(axis=0) - f3_arr.min(axis=0)
    all_low_net = f1_arr.min(axis=0) + f2_arr.min(axis=0) - f3_arr.max(axis=0)

    mem_fam = [v1_list[k] + v2_list[k] - v3_list[k] for k in range(14)] + [all_high_net, all_low_net]
    f1_fam16 = v1_list + [f1_arr.max(axis=0), f1_arr.min(axis=0)]
    f2_fam16 = v2_list + [f2_arr.max(axis=0), f2_arr.min(axis=0)]
    f3_fam16 = v3_list + [f3_arr.min(axis=0), f3_arr.max(axis=0)]

    g_net = g1 + g2 - g3
    g_call = _call_vec(g_net)
    g_blocks = _standby_mwh(g_net)
    assert g_call == [0, 1, 0, 1, 0, 1], f"Unexpected call: {g_call}"
    assert sum(g_blocks) == 1390, f"Unexpected standby total: {sum(g_blocks)}"

    # Full 3,375 Cartesian check (15 x 15 x 15) + worst corner margin
    cart_flips = 0
    worst_cart_margin = 1e9
    worst_cart_zone = ""
    for a in ([g1] + v1_list):
        for b in ([g2] + v2_list):
            for c in ([g3] + v3_list):
                net_abc = a + b - c
                if _call_vec(net_abc) != g_call:
                    cart_flips += 1
                for zi in range(NZ):
                    m_z = abs(float(net_abc[zi]) - float(core.CEILING_MWH[zi]))
                    if m_z < worst_cart_margin:
                        worst_cart_margin = m_z
                        worst_cart_zone = ZONES[zi]
    assert cart_flips == 0, f"Cartesian flips detected: {cart_flips}"

    # Wrong routes & falsification checks
    r1 = core.s1_routes(w1)
    r2 = core.s2_routes(w2)
    r3 = core.s3_routes(w3)
    fal1 = core.s1_falsification(w1)
    fal2 = core.s2_falsification(w2)
    fal3 = core.s3_falsification(w3)

    # Bands per step (3.0% strict floor + 0.25*family spread)
    bands = {"step1": {}, "step2": {}, "step3": {}}
    for i, z in enumerate(ZONES):
        bands["step1"][z] = _make_band(g1[i], [v[i] for v in f1_fam16])
        bands["step2"][z] = _make_band(g2[i], [v[i] for v in f2_fam16])
        bands["step3"][z] = _make_band(g3[i], [v[i] for v in f3_fam16])

    # Verify g2_r2026 inside every Step 2 band!
    for i, z in enumerate(ZONES):
        lo, hi = bands["step2"][z]
        assert lo <= g2_r2026[i] <= hi, f"2026-only r_base outside Step 2 band for {z}: {g2_r2026[i]} not in [{lo}, {hi}]"

    # Extract fitted headline model parameters for Step-by-Step and workbook tabs
    # Step 2 fitted kappa (on r_c * delta)
    Xp2 = np.hstack([
        np.eye(NZ)[w2["z_p"]],
        np.log(w2["len_p"] / 45.0)[:, None],
        (w2["age_p"] / 20.0)[:, None],
        (w2["v_p"] == 110).astype(float)[:, None],
        (w2["v_p"] == 220).astype(float)[:, None],
        np.abs(w2["r_p"])[:, None],
        (w2["r_p"] * w2["delta_p"])[:, None],
        w2["delta_p"][:, None],
        (w2["delta_p"] ** 2)[:, None],
    ])
    b2_ols = np.linalg.lstsq(Xp2, np.log(w2["y_p"]), rcond=None)[0]
    s2_kappa_hat = float(b2_ols[NZ + 5])
    s2_smear = float(np.mean(np.exp(np.log(w2["y_p"]) - Xp2 @ b2_ols)))

    # Step 3 fitted cloglog tenure slope & zone annual retention summary
    # Fit quick summary stats on Step 3 risk set
    max_risk_ten = np.where(w3["exited_early"], (w3["last_active_m"] - w3["enroll_m"] + 1) + 1, (w3["last_active_m"] - w3["enroll_m"] + 1))
    n_risk = np.maximum(max_risk_ten - 1, 0)
    tot_r = int(np.sum(n_risk))
    f_r = np.repeat(np.arange(len(w3["z"])), n_risk)
    ends = np.cumsum(n_risk)
    starts = ends - n_risk
    ten_r = np.arange(tot_r) - np.repeat(starts, n_risk) + 2
    is_last_r = ten_r == np.repeat(max_risk_ten, n_risk)
    ev_r = (is_last_r & w3["exited_early"][f_r]).astype(float)
    X3_haz = np.hstack([np.eye(NZ)[w3["z"][f_r]], np.eye(4)[w3["sec"][f_r]][:, 1:], np.log(ten_r / 12.0)[:, None]])
    b3_haz = core._fit_binary_glm(X3_haz, ev_r, link="cloglog", l2=1e-4)
    s3_ten_slope = float(b3_haz[-1])
    s3_zone_base_haz = {ZONES[zi]: round(float(1.0 - np.exp(-np.exp(b3_haz[zi]))), 4) for zi in range(NZ)}

    # Step 1 fitted ACPU log-odds coefficients per zone
    pm1 = core._s1_expand_person_months(w1)
    s1_acpu_coef = {}
    for zi in range(NZ):
        mz = pm1["z"] == zi
        TB = np.eye(core.S1_HORIZON)[pm1["m"][mz] - 1]
        Dt = np.hstack([TB, pm1["X"][mz], pm1["z_tv"][mz][:, None]])
        bt = core._fit_binary_glm(Dt, pm1["y_trip"][mz], link="logit", l2=1e-3)
        s1_acpu_coef[ZONES[zi]] = round(float(bt[-1]), 3)

    # Assemble per-zone summary dict
    zones_out = {}
    for i, z in enumerate(ZONES):
        fam_spread = float(max(abs(v[i] - g_net[i]) for v in mem_fam))
        margin = float(g_net[i] - core.CEILING_MWH[i])
        zones_out[z] = {
            "load_twh_2027": float(core.LOAD_TWH_2027[i]),
            "ceiling_mwh": float(core.CEILING_MWH[i]),
            "standby_block_mwh": int(round(core.STANDBY_BLOCK_MWH[i])),
            "s1_golden": round(float(g1[i]), 2),
            "s1_truth": round(float(w1_c["truth"][i]), 2),
            "s1_direct": round(float(r1["direct"][i]), 2),
            "s1_rigorous": round(float(r1["rigorous"][i]), 2),
            "s1_onefact": round(float(r1["onefact"][i]), 2),
            "s1_onefact_lm": round(float(r1["onefact_lm"][i]), 2),
            "s1_over": round(float(r1["over"][i]), 2),
            "s1_cutoff": round(float(r1["cutoff"][i]), 2),
            "s1_hedge": round(float(r1["hedge"][i]), 2),
            "s1_generous": round(float(r1["generous"][i]), 2),
            "s1_raw_all": round(float(r1["raw_all"][i]), 2),
            "s2_golden": round(float(g2[i]), 2),
            "s2_truth": round(float(w2_c["truth"][i]), 2),
            "s2_r2026": round(float(g2_r2026[i]), 2),
            "s2_direct": round(float(r2["direct"][i]), 2),
            "s2_rigorous": round(float(r2["rigorous"][i]), 2),
            "s2_per_zone_no_r": round(float(r2["per_zone_no_r"][i]), 2),
            "s2_onefact": round(float(r2["onefact"][i]), 2),
            "s2_over": round(float(r2["over"][i]), 2),
            "s2_cutoff": round(float(r2["cutoff"][i]), 2),
            "s2_hedge": round(float(r2["hedge"][i]), 2),
            "s2_generous": round(float(r2["generous"][i]), 2),
            "s3_golden": round(float(g3[i]), 2),
            "s3_truth": round(float(w3_c["truth"][i]), 2),
            "s3_direct": round(float(r3["direct"][i]), 2),
            "s3_rigorous": round(float(r3["rigorous"][i]), 2),
            "s3_onefact": round(float(r3["onefact"][i]), 2),
            "s3_over": round(float(r3["over"][i]), 2),
            "s3_cutoff": round(float(r3["cutoff"][i]), 2),
            "s3_cutoff_t6": round(float(r3["cutoff_t6"][i]), 2),
            "s3_hedge": round(float(r3["hedge"][i]), 2),
            "s3_generous": round(float(r3["generous"][i]), 2),
            "net_eue_mwh": round(float(g_net[i]), 1),
            "net_eue_exact": round(float(g_net[i]), 2),
            "margin_mwh": round(margin, 1),
            "abs_margin_mwh": round(abs(margin), 1),
            "family_spread_mwh": round(fam_spread, 1),
            "margin_to_spread": round(abs(margin) / fam_spread, 2),
            "breach": bool(g_call[i] == 1),
            "status": "BREACH" if g_call[i] == 1 else "COMPLIANT",
            "contracted_standby_mwh": int(g_blocks[i]),
        }

    def _route_summary(e1v, e2v, e3v):
        nv = e1v + e2v - e3v
        cv = _call_vec(nv)
        bv = _standby_mwh(nv)
        return {
            "net_eue": {ZONES[i]: round(float(nv[i]), 1) for i in range(NZ)},
            "call": cv,
            "standby_by_zone": {ZONES[i]: int(bv[i]) for i in range(NZ)},
            "total_standby_mwh": int(sum(bv)),
            "breach_zones": [ZONES[i] for i in range(NZ) if cv[i] == 1],
        }

    routes = {
        "golden":       _route_summary(g1, g2, g3),
        "direct":       _route_summary(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous":     _route_summary(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "reflex":       _route_summary(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "cutoff":       _route_summary(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "generous":     _route_summary(r1["generous"], r2["generous"], r3["generous"]),
        "hedge":        _route_summary(r1["hedge"], r2["hedge"], r3["hedge"]),
        "drop_s1":      _route_summary(r1["rigorous"], g2, g3),
        "drop_s2":      _route_summary(g1, r2["rigorous"], g3),
        "drop_s3":      _route_summary(g1, g2, r3["rigorous"]),
        "drop_s1_s2":   _route_summary(r1["rigorous"], r2["rigorous"], g3),
        "drop_s1_s3":   _route_summary(r1["rigorous"], g2, r3["rigorous"]),
        "drop_s2_s3":   _route_summary(g1, r2["rigorous"], r3["rigorous"]),
        "fix_s1_only":  _route_summary(g1, r2["rigorous"], r3["rigorous"]),
        "fix_s2_only":  _route_summary(r1["rigorous"], g2, r3["rigorous"]),
        "fix_s3_only":  _route_summary(r1["rigorous"], r2["rigorous"], g3),
        "over_s1":      _route_summary(r1["over"], g2, g3),
        "over_s2":      _route_summary(g1, r2["over"], g3),
        "over_s3":      _route_summary(g1, g2, r3["over"]),
        "onefact_s1":   _route_summary(r1["onefact"], g2, g3),
        "onefact_s2":   _route_summary(g1, r2["onefact"], g3),
        "onefact_s3":   _route_summary(g1, g2, r3["onefact"]),
        "cutoff_s1_m3": _route_summary(r1["cutoff_m3"], g2, g3),
        "cutoff_s1_m5": _route_summary(r1["cutoff_m5"], g2, g3),
        "cutoff_s2_10": _route_summary(g1, r2["cutoff_10pct"], g3),
        "cutoff_s2_18": _route_summary(g1, r2["cutoff_18pct"], g3),
        "cutoff_s3_t6": _route_summary(g1, g2, r3["cutoff_t6"]),
        "cutoff_s3_t18": _route_summary(g1, g2, r3["cutoff_t18"]),
    }

    obs_s3_hi = float(np.mean(fal3["obs_ret"][[1, 3, 5]]))
    gold_s3_hi = float(np.mean(fal3["gold_ret"][[1, 3, 5]]))
    pool_s3_hi = float(np.mean(fal3["pool_ret"][[1, 3, 5]]))

    falsification = {
        "s1_obs_grpB_minus_A": round(fal1["obs_grpB_minus_A"], 4),
        "s1_golden_grpB_minus_A": round(fal1["tv_grpB_minus_A"], 4),
        "s1_static_grpB_minus_A": round(fal1["static_grpB_minus_A"], 4),
        "s1_tv_mae": round(fal1["tv_mae"], 4),
        "s1_static_mae": round(fal1["static_mae"], 4),
        "s2_obs_gap": round(fal2["obs_gap"], 4),
        "s2_golden_gap": round(fal2["golden_gap"], 4),
        "s2_rigorous_gap": round(fal2["rigorous_gap"], 4),
        "s2_pooled_delta_t": round(fal2["pooled_delta_t"], 2),
        "s3_obs_ret_hi": round(obs_s3_hi, 4),
        "s3_golden_ret_hi": round(gold_s3_hi, 4),
        "s3_zero_ret_hi": 1.0000,
        "s3_hedge_ret_hi": 0.9000,
        "s3_pooled_ret_hi": round(pool_s3_hi, 4),
        "s3_gold_mae": round(fal3["gold_mae"], 4),
        "s3_zero_mae": round(fal3["zero_mae"], 4),
        "s3_pool_mae": round(fal3["pool_mae"], 4),
        "s3_obs_ret_by_zone": {ZONES[i]: round(float(fal3["obs_ret"][i]), 4) for i in range(NZ)},
        "s3_gold_ret_by_zone": {ZONES[i]: round(float(fal3["gold_ret"][i]), 4) for i in range(NZ)},
    }

    def _ans_str(net_vec):
        bv = _standby_mwh(net_vec)
        parts = ", ".join(f"{ZONES[i]}:{bv[i]}" for i in range(NZ))
        return f"Total {sum(bv)} MWh | {parts}"

    g_ans_str = _ans_str(g_net)
    s1_graded_map = {z: zones_out[z]["s1_golden"] for z in ZONES}
    s2_graded_map = {z: zones_out[z]["s2_golden"] for z in ZONES}
    s3_graded_map = {z: zones_out[z]["s3_golden"] for z in ZONES}

    figures = {
        "task": "task22",
        "architecture": 7,
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "call_answer": g_call,
        "call_answer_str": g_ans_str,
        "r1_fleet_counts": st1["s1_fleet_by_zone"],
        "r3_corridor_counts": st2["s2_corridors_by_zone"],
        "step1_graded": s1_graded_map,
        "step2_graded": s2_graded_map,
        "step3_graded": s3_graded_map,
        "total_standby_mwh": int(sum(g_blocks)),
        "total_e1_mwh": round(float(np.sum(g1)), 2),
        "total_e2_mwh": round(float(np.sum(g2)), 2),
        "total_e3_mwh": round(float(np.sum(g3)), 2),
        "total_net_eue_mwh": round(float(np.sum(g_net)), 1),
        "cartesian_combos": 3375,
        "cartesian_flips": int(cart_flips),
        "worst_cartesian_margin_mwh": round(float(worst_cart_margin), 1),
        "worst_cartesian_zone": worst_cart_zone,
        "min_margin_mwh": round(min(z["abs_margin_mwh"] for z in zones_out.values()), 1),
        "min_margin_to_spread": round(min(z["margin_to_spread"] for z in zones_out.values()), 2),
        "zones": zones_out,
        "bands": bands,
        "cleaning": {**st1, **st2, **st3},
        "models": {
            "s1_acpu_log_odds_by_zone": s1_acpu_coef,
            "s2_kappa_hat": round(s2_kappa_hat, 3),
            "s2_smear": round(s2_smear, 4),
            "s3_tenure_log_slope": round(s3_ten_slope, 3),
            "s3_zone_base_haz_12m": s3_zone_base_haz,
        },
        "variants_s1": {k: {ZONES[i]: round(float(v[i]), 2) for i in range(NZ)} for k, v in v1_dict.items()},
        "variants_s2": {k: {ZONES[i]: round(float(v[i]), 2) for i in range(NZ)} for k, v in v2_dict.items()},
        "variants_s3": {k: {ZONES[i]: round(float(v[i]), 2) for i in range(NZ)} for k, v in v3_dict.items()},
        "routes": routes,
        "falsification": falsification,
        "constants": {
            "hist_end_year": 2026,
            "s1_comm_month_min": 3,
            "s1_comm_month_max": 9,
            "s1_hazard_sum_cap": 0.99,
            "s1_piecewise_bin_edges": [1, 2, 3, 4, 5, 6, 7, 8, 9, 12],
            "s2_falsification_shift_min_pct": 10,
            "s2_falsification_shift_pos": 0.06,
            "s2_falsification_shift_neg": -0.06,
            "s2_voltage_kv_classes": [66, 110, 220, 500],
            "s3_hedge_haircut_pct": 10,
            "total_step_variants": 42,
        },
    }

    # Exact effort.py v6 schema
    s1_spread_vec = np.array([max(abs(v[i] - g1[i]) for v in f1_fam16) for i in range(NZ)])
    s2_spread_vec = np.array([max(abs(v[i] - g2[i]) for v in f2_fam16) for i in range(NZ)])
    s3_spread_vec = np.array([max(abs(v[i] - g3[i]) for v in f3_fam16) for i in range(NZ)])

    r1_quick_counts = {z: st1["s1_fleet_by_zone"][z] + 45 for z in ZONES}
    r3_quick_counts = {z: st2["s2_corridors_by_zone"][z] + 15 for z in ZONES}

    effort = {
        "task": "task22",
        "architecture": 7,
        "rubric": "v6",
        "steps": {
            "step1": {
                "title": "2027 HV substation condition-watch bay forced-outage MWh under Day-1 ACPU by zone",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "2027 transmission corridor forced-outage MWh under the 2027 load-transfer plan by zone",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "2027 deliverable industrial FFR firming relief MWh from the Dec 2026 active roster by zone",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Active Dec 2026 HV condition-watch fleet reconciled across 2024 bay ID migration",
                "graded_as": "Step-by-Step support (not graded)",
                "figure": "r1_fleet_counts",
                "depends": [],
                "independent": "watch_fleet_2026_12.csv, bay_id_migration_crosswalk_2024.csv, substation_watch_spells_2021_2026.csv",
                "golden": st1["s1_fleet_by_zone"],
                "bands": {z: [st1["s1_fleet_by_zone"][z], st1["s1_fleet_by_zone"][z]] for z in ZONES},
                "passes": {
                    "quick": r1_quick_counts,
                    "careful": st1["s1_fleet_by_zone"],
                    "thorough": st1["s1_fleet_by_zone"],
                },
            },
            {
                "id": "R2",
                "name": "2027 HV substation bay forced-outage MWh under Day-1 ACPU by zone",
                "graded_as": "Independent step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "substation_watch_spells_2021_2026.csv, acpu_commissioning_log_2021_2026.csv, watch_fleet_2026_12.csv",
                "golden": s1_graded_map,
                "bands": bands["step1"],
                "passes": {
                    "quick": {z: zones_out[z]["s1_direct"] for z in ZONES},
                    "careful": {z: zones_out[z]["s1_rigorous"] for z in ZONES},
                    "thorough": s1_graded_map,
                },
                "precedent": ["L123", "L115"],
            },
            {
                "id": "R3",
                "name": "982 HV transmission corridors conformed to sending/receiving bus flows and 2027 shifts",
                "graded_as": "Step-by-Step support (not graded)",
                "figure": "r3_corridor_counts",
                "depends": [],
                "independent": "corridor_asset_register.csv, substation_bus_flows_2021_2026.csv, grid_transfer_plan_2027.xlsx",
                "golden": st2["s2_corridors_by_zone"],
                "bands": {z: [st2["s2_corridors_by_zone"][z], st2["s2_corridors_by_zone"][z]] for z in ZONES},
                "passes": {
                    "quick": r3_quick_counts,
                    "careful": st2["s2_corridors_by_zone"],
                    "thorough": st2["s2_corridors_by_zone"],
                },
            },
            {
                "id": "R4",
                "name": "2027 transmission corridor forced-outage MWh under 2027 transfer plan by zone",
                "graded_as": "Independent step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R3"],
                "independent": "corridor_outage_panel_2021_2026.csv, corridor_asset_register.csv, substation_bus_flows_2021_2026.csv, grid_transfer_plan_2027.xlsx",
                "golden": s2_graded_map,
                "bands": bands["step2"],
                "passes": {
                    "quick": {z: zones_out[z]["s2_direct"] for z in ZONES},
                    "careful": {z: zones_out[z]["s2_rigorous"] for z in ZONES},
                    "thorough": s2_graded_map,
                },
                "precedent": ["L127", "L75"],
            },
            {
                "id": "R5",
                "name": "2027 deliverable industrial FFR firming relief MWh by zone",
                "graded_as": "Independent step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": [],
                "independent": "ffr_contract_register_2021_2026.csv, ffr_monthly_telemetry_2021_2026.csv, active_ffr_roster_2026_12.csv, peak_contingency_hours_2027.csv",
                "golden": s3_graded_map,
                "bands": bands["step3"],
                "passes": {
                    "quick": {z: zones_out[z]["s3_direct"] for z in ZONES},
                    "careful": {z: zones_out[z]["s3_rigorous"] for z in ZONES},
                    "thorough": s3_graded_map,
                },
                "precedent": ["L124", "L125"],
            },
            {
                "id": "R6",
                "name": "2027 mandatory N-1 standby reserve certification call",
                "graded_as": "Recommendation",
                "figure": "call_answer_str",
                "depends": ["R2", "R4", "R5"],
                "golden": g_ans_str,
                "passes": {
                    "quick": _ans_str(r1["direct"] + r2["direct"] - r3["direct"]),
                    "careful": _ans_str(r1["rigorous"] + r2["rigorous"] - r3["rigorous"]),
                    "thorough": g_ans_str,
                },
                "precedent": ["L123", "L127", "L124"],
            },
        ],
        "hints": [
            {
                "sentence": "Substation bays stay unprotected until staggered commissioning, so static ever-commissioned models suffer immortal-time bias from early self-clearances and early forced trips",
                "rescues": ["R2"],
            },
            {
                "sentence": "Net-importing thermal corridors and net-exporting renewable corridors respond in opposite directions to net-load shifts, cancelling out in unconditional zone averages and pooled regressions",
                "rescues": ["R4"],
            },
            {
                "sentence": "Active December 2026 FFR facilities are a survivor-selected roster that continues to suffer zone- and tenure-varying unscheduled contract attrition during 2027",
                "rescues": ["R5"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_ans_str, "golden": True},
            {"name": "direct", "answer": _ans_str(r1["direct"] + r2["direct"] - r3["direct"])},
            {"name": "rigorous", "answer": _ans_str(r1["rigorous"] + r2["rigorous"] - r3["rigorous"])},
            {"name": "cutoff", "answer": _ans_str(r1["cutoff"] + r2["cutoff"] - r3["cutoff"])},
            {"name": "generous", "answer": _ans_str(r1["generous"] + r2["generous"] - r3["generous"])},
            {"name": "hedge", "answer": _ans_str(r1["hedge"] + r2["hedge"] - r3["hedge"])},
        ],
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": f"aligned_v{k + 1:02d}", "answer": _ans_str(mem_fam[k])} for k in range(14)
            ] + [
                {"name": "all_high_corner", "answer": _ans_str(all_high_net)},
                {"name": "all_low_corner", "answer": _ans_str(all_low_net)},
            ],
            "shortcuts": [
                {"name": "direct", "answer": _ans_str(r1["direct"] + r2["direct"] - r3["direct"])},
                {"name": "rigorous", "answer": _ans_str(r1["rigorous"] + r2["rigorous"] - r3["rigorous"])},
                {"name": "cutoff", "answer": _ans_str(r1["cutoff"] + r2["cutoff"] - r3["cutoff"])},
                {"name": "generous", "answer": _ans_str(r1["generous"] + r2["generous"] - r3["generous"])},
                {"name": "hedge", "answer": _ans_str(r1["hedge"] + r2["hedge"] - r3["hedge"])},
                {"name": "drop_S1", "answer": _ans_str(r1["rigorous"] + g2 - g3)},
                {"name": "drop_S2", "answer": _ans_str(g1 + r2["rigorous"] - g3)},
                {"name": "drop_S3", "answer": _ans_str(g1 + g2 - r3["rigorous"])},
                {"name": "over_S1", "answer": _ans_str(r1["over"] + g2 - g3)},
                {"name": "over_S2", "answer": _ans_str(g1 + r2["over"] - g3)},
                {"name": "over_S3", "answer": _ans_str(g1 + g2 - r3["over"])},
                {"name": "onefact_S1", "answer": _ans_str(r1["onefact"] + g2 - g3)},
                {"name": "onefact_S2", "answer": _ans_str(g1 + r2["onefact"] - g3)},
            ],
            "perturbations": [
                {"input": "S1 minus 1x family spread", "answer": _ans_str((g1 - s1_spread_vec) + g2 - g3)},
                {"input": "S1 plus 1x family spread", "answer": _ans_str((g1 + s1_spread_vec) + g2 - g3)},
                {"input": "S2 minus 1x family spread", "answer": _ans_str(g1 + (g2 - s2_spread_vec) - g3)},
                {"input": "S2 plus 1x family spread", "answer": _ans_str(g1 + (g2 + s2_spread_vec) - g3)},
                {"input": "S3 minus 1x family spread", "answer": _ans_str(g1 + g2 - (g3 - s3_spread_vec))},
                {"input": "S3 plus 1x family spread", "answer": _ans_str(g1 + g2 - (g3 + s3_spread_vec))},
            ],
        },
        "factorial": {
            "golden_answer": g_ans_str,
            "reflex_route": {"answer": _ans_str(r1["rigorous"] + r2["rigorous"] - r3["rigorous"])},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "time-varying competing-risks hazard for Day-1 ACPU protection (net of immortal pre-commissioning time)",
                    "precedent": ["L123", "L115"],
                    "dropped": {"answer": _ans_str(r1["rigorous"] + g2 - g3), "results_moved": ["R2"]},
                    "alone": {"answer": _ans_str(g1 + r2["rigorous"] - r3["rigorous"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "directional corridor bus-flow regime interacted with 2027 net-load transfer shifts",
                    "precedent": ["L127", "L75"],
                    "dropped": {"answer": _ans_str(g1 + r2["rigorous"] - g3), "results_moved": ["R4"]},
                    "alone": {"answer": _ans_str(r1["rigorous"] + g2 - r3["rigorous"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "ongoing zone-by-sector tenure-dependent industrial FFR contract attrition",
                    "precedent": ["L124", "L125"],
                    "dropped": {"answer": _ans_str(g1 + g2 - r3["rigorous"]), "results_moved": ["R5"]},
                    "alone": {"answer": _ans_str(r1["rigorous"] + r2["rigorous"] - g3), "results_rescued": ["R5"]},
                },
                {
                    "id": "R_hyg",
                    "kind": "reflex",
                    "name": "2024 bay ID crosswalk bridging, re-export deduplication, and cancelled test order exclusion",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    return figures, effort


def main():
    tdir = os.path.join(TASK_DIR, "target")
    figures, effort = compute_all(tdir)
    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    with open(fig_path, "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)
        fh.write("\n")
    with open(eff_path, "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")
    print(f"Wrote {fig_path} and {eff_path} (call={figures['total_standby_mwh']} MWh, 0/{figures['cartesian_combos']} flips)")


if __name__ == "__main__":
    main()
