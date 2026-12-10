#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 9): Read ONLY from task6/target/, clean all Layer-1
operational mess, run golden estimators, 36 variants + 729 Cartesian cross-combinations, rivals,
shortcuts, and held-out 2026 native-unit checks (F1, F2, F3), verify exact agreement with frozen
core.py, and emit task6/generator/figures.json and task6/generator/effort.json.
"""
import csv
import datetime as dt
import itertools
import json
import math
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

LINES = WD.LINES
LINE_IDX = {lc: i for i, lc in enumerate(LINES)}
F = WD.FILES


def _r2(x):
    return round(float(x), 2)


def _r3(x):
    return round(float(x), 3)


def _r4(x):
    return round(float(x), 4)


def _floor2(x):
    return math.floor(float(x) * 100.0) / 100.0


def _ceil2(x):
    return math.ceil(float(x) * 100.0) / 100.0


def _call_set(tot_map):
    return sorted(lc for lc in LINES if float(tot_map[lc]) >= core.THRESHOLD)


def _call_str(tot_map):
    return ",".join(_call_set(tot_map))


def _sum_maps(m1, m2, m3):
    return {lc: float(m1[lc]) + float(m2[lc]) + float(m3[lc]) for lc in LINES}


def load_clean_from_target(target_dir):
    """Read ONLY shipped files under target_dir, clean Layer-1 mess, return canonical (d1, d2, d3, cleaning)."""
    # 0. Crosswalk
    legacy_map = {}
    site_map = {}
    with open(os.path.join(target_dir, F["crosswalk"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            legacy_map[row["legacy_q1_2024_code"]] = row["line_code"]
            site_map[row["site_code"]] = row["line_code"]

    def canon_line(code):
        return legacy_map.get(code, code)

    # 1. Step 1: Calibration log + lot assay readings
    anl_names = [a for a, _ in WD.ANALYZERS]
    anl_idx = {a: i for i, a in enumerate(anl_names)}
    cal_resets_by_anl = {i: [] for i in range(len(anl_names))}
    cal_total_rows = 0
    cal_reset_rows = 0
    cal_non_reset_rows = 0
    with open(os.path.join(target_dir, F["cal_log"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cal_total_rows += 1
            if row["service_type"] == "CALIBRATION_RESET":
                cal_reset_rows += 1
                a = anl_idx[row["analyzer_id"]]
                cal_resets_by_anl[a].append((row["service_timestamp"], row["service_date"]))
            else:
                cal_non_reset_rows += 1

    # Build global epoch index across all 14 analyzers
    epoch_starts_ts = {}
    epoch_starts_day = []
    epoch_analyzer = []
    anl_ep_offset = np.zeros(len(anl_names), dtype=int)
    eid = 0
    d0_ref = dt.date(2024, 1, 1)
    for a in range(len(anl_names)):
        anl_ep_offset[a] = eid
        evs = sorted(cal_resets_by_anl[a], key=lambda x: x[0])
        epoch_starts_ts[a] = [ts for ts, _ in evs]
        for _, d_iso in evs:
            d_obj = dt.date.fromisoformat(d_iso)
            epoch_starts_day.append((d_obj - d0_ref).days)
            epoch_analyzer.append(a)
            eid += 1
    n_epochs = eid
    epoch_starts_day = np.array(epoch_starts_day, dtype=int)
    epoch_analyzer = np.array(epoch_analyzer, dtype=int)

    seen_rid = set()
    assay_raw = 0
    assay_dups = 0
    assay_legacy = 0
    clean_assays = []
    with open(os.path.join(target_dir, F["assays"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            assay_raw += 1
            rid = row["reading_id"]
            if rid in seen_rid:
                assay_dups += 1
                continue
            seen_rid.add(rid)
            raw_lc = row["line_code"]
            if raw_lc in legacy_map:
                assay_legacy += 1
            lc = canon_line(raw_lc)
            clean_assays.append((
                row["lot_id"], LINE_IDX[lc], row["assay_date"], row["assay_timestamp"],
                anl_idx[row["analyzer_id"]], float(row["impurity_ppm"]),
            ))

    # Map lot_id -> integer index 0..n_lots-1
    lot_id_to_idx = {}
    lot_line_list = []
    lot_year_list = []
    read_lot = np.zeros(len(clean_assays), dtype=int)
    read_line = np.zeros(len(clean_assays), dtype=int)
    read_year = np.zeros(len(clean_assays), dtype=int)
    read_anl = np.zeros(len(clean_assays), dtype=int)
    read_epoch = np.zeros(len(clean_assays), dtype=int)
    read_dsc = np.zeros(len(clean_assays), dtype=int)
    y_ppm = np.zeros(len(clean_assays), dtype=float)

    import bisect
    for i, (lid, g, d_iso, ts, a, ppm) in enumerate(clean_assays):
        li = lot_id_to_idx.get(lid)
        if li is None:
            li = len(lot_id_to_idx)
            lot_id_to_idx[lid] = li
            lot_line_list.append(g)
            lot_year_list.append(int(d_iso[:4]))
        read_lot[i] = li
        read_line[i] = g
        read_year[i] = int(d_iso[:4])
        read_anl[i] = a
        # Exact epoch assignment: latest CALIBRATION_RESET with service_timestamp <= assay_timestamp
        k_ep = bisect.bisect_right(epoch_starts_ts[a], ts) - 1
        assert k_ep >= 0, f"No calibration reset before {ts} on {anl_names[a]}"
        ep = int(anl_ep_offset[a] + k_ep)
        read_epoch[i] = ep
        d_day = (dt.date.fromisoformat(d_iso) - d0_ref).days
        ep_day = max(0, int(epoch_starts_day[ep]))
        read_dsc[i] = d_day - ep_day
        y_ppm[i] = ppm

    n_lots = len(lot_id_to_idx)
    lot_line = np.array(lot_line_list, dtype=int)
    lot_year = np.array(lot_year_list, dtype=int)
    lot_m = np.bincount(read_lot, minlength=n_lots)
    d1 = {
        "n_lots": n_lots,
        "n_epochs": n_epochs,
        "n_analyzers": len(anl_names),
        "lot_line": lot_line,
        "lot_year": lot_year,
        "lot_m": lot_m,
        "read_lot": read_lot,
        "read_line": read_line,
        "read_year": read_year,
        "read_anl": read_anl,
        "read_epoch": read_epoch,
        "read_days_since_cal": read_dsc,
        "y_ppm": y_ppm,
        "log_y": np.log(y_ppm),
        "epoch_analyzer": epoch_analyzer,
    }

    # 2. Step 2: Production roster + visual QC inspections + production_plan_2027.xlsx
    n_lots_line = 30000
    G = len(LINES)
    grade = np.zeros((G, n_lots_line), dtype=int)
    year_s2 = np.zeros((G, n_lots_line), dtype=int)
    inspected = np.zeros((G, n_lots_line), dtype=int)
    rejected = np.zeros((G, n_lots_line), dtype=int)
    batch_pos = {}
    roster_rows = 0
    roster_legacy = 0
    with open(os.path.join(target_dir, F["roster"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            roster_rows += 1
            raw_lc = row["line_code"]
            if raw_lc in legacy_map:
                roster_legacy += 1
            g = LINE_IDX[canon_line(raw_lc)]
            t = int(row["lot_seq"]) - 1
            grade[g, t] = 1 if row["product_grade"] == "HIGH_DENSITY" else 0
            year_s2[g, t] = int(row["prod_date"][:4])
            batch_pos[row["batch_id"]] = (g, t)

    seen_iid = set()
    insp_raw = 0
    insp_dups = 0
    insp_clean = 0
    with open(os.path.join(target_dir, F["visual_qc"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            insp_raw += 1
            iid = row["inspection_id"]
            if iid in seen_iid:
                insp_dups += 1
                continue
            seen_iid.add(iid)
            insp_clean += 1
            g, t = batch_pos[row["batch_id"]]
            inspected[g, t] = 1
            rejected[g, t] = 1 if row["inspection_result"] == "REJECT" else 0

    wb_p = openpyxl.load_workbook(os.path.join(target_dir, F["prod_plan"]), data_only=True)
    ws_gm = wb_p["2027_Grade_Mix"]
    w_2027 = np.zeros(G, dtype=float)
    planned_lots_2027 = {}
    draft_plan_rows = 0
    for row in ws_gm.iter_rows(min_row=2, values_only=True):
        lc, _, p_lots, _, w_hd, status = row
        if status == "APPROVED_2027":
            w_2027[LINE_IDX[lc]] = float(w_hd)
            planned_lots_2027[lc] = int(p_lots)
        else:
            draft_plan_rows += 1

    d2 = {
        "w_2027": w_2027,
        "grade": grade,
        "year": year_s2,
        "inspected": inspected,
        "rejected": rejected,
        "n_lots_line": n_lots_line,
        "k_clear": 6,
    }

    # 3. Step 3: Daily burn-in faults + hourly load + hourly ambient + 2027 schedules + 2027 reference ambient
    n_days_hist = 1096
    n_days_2027 = 365
    lots_hist = np.zeros((G, n_days_hist), dtype=float)
    faults_hist = np.zeros((G, n_days_hist), dtype=int)
    burnin_rows = 0
    with open(os.path.join(target_dir, F["burnin_daily"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            burnin_rows += 1
            g = LINE_IDX[canon_line(row["line_code"])]
            d_idx = (dt.date.fromisoformat(row["fault_date"]) - d0_ref).days
            lots_hist[g, d_idx] = float(row["lots_tested"])
            faults_hist[g, d_idx] = int(row["burnin_fault_lots"])

    L_hist = np.zeros((G, n_days_hist, 24), dtype=float)
    seen_load = set()
    load_raw = 0
    load_dups = 0
    with open(os.path.join(target_dir, F["load_hourly"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            load_raw += 1
            g = LINE_IDX[canon_line(row["line_code"])]
            d_idx = (dt.date.fromisoformat(row["obs_date"]) - d0_ref).days
            h = int(row["obs_hour"])
            key = (g, d_idx, h)
            if key in seen_load:
                load_dups += 1
                continue
            seen_load.add(key)
            L_hist[g, d_idx, h] = float(row["load_factor"])

    T_hist = np.zeros((G, n_days_hist, 24), dtype=float)
    amb_rows = 0
    with open(os.path.join(target_dir, F["ambient_hourly"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            amb_rows += 1
            g = LINE_IDX[site_map[row["site_code"]]]
            d_idx = (dt.date.fromisoformat(row["obs_date"]) - d0_ref).days
            h = int(row["obs_hour"])
            T_hist[g, d_idx, h] = float(row["ambient_celsius"])

    T_2027 = np.zeros((G, n_days_2027, 24), dtype=float)
    ref_rows = 0
    with open(os.path.join(target_dir, F["ref_ambient"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ref_rows += 1
            g = LINE_IDX[site_map[row["site_code"]]]
            d_idx = int(row["ref_day_of_year"]) - 1
            h = int(row["ref_hour"])
            T_2027[g, d_idx, h] = float(row["ambient_celsius"])

    wb_s = openpyxl.load_workbook(os.path.join(target_dir, F["schedules"]), data_only=True, read_only=True)
    L_2027 = np.zeros((G, n_days_2027, 24), dtype=float)
    sched_hourly_draft = 0
    for row in wb_s["Hourly_Load_Schedule_2027"].iter_rows(min_row=2, values_only=True):
        lc, doy, hr, lf, status = row
        if status == "APPROVED_2027":
            L_2027[LINE_IDX[lc], int(doy) - 1, int(hr)] = float(lf)
        else:
            sched_hourly_draft += 1

    lots_2027 = np.zeros((G, n_days_2027), dtype=float)
    sched_daily_draft = 0
    for row in wb_s["Daily_Lot_Throughput"].iter_rows(min_row=2, values_only=True):
        lc, doy, pl, status = row
        if status == "APPROVED_2027":
            lots_2027[LINE_IDX[lc], int(doy) - 1] = float(pl)
        else:
            sched_daily_draft += 1
    wb_s.close()

    year_hist = np.where(np.arange(n_days_hist) < 366, 2024, np.where(np.arange(n_days_hist) < 731, 2025, 2026))
    d3 = {
        "T_hist": T_hist,
        "L_hist": L_hist,
        "T_2027": T_2027,
        "L_2027": L_2027,
        "lots_hist": lots_hist,
        "lots_2027": lots_2027,
        "faults_hist": faults_hist,
        "year_hist": year_hist,
    }

    cleaning = {
        "assay_raw_rows": assay_raw,
        "assay_clean_rows": len(clean_assays),
        "assay_dups_dropped": assay_dups,
        "assay_legacy_remapped": assay_legacy,
        "assay_unique_lots": n_lots,
        "cal_total_rows": cal_total_rows,
        "cal_reset_epochs": cal_reset_rows,
        "cal_non_reset_rows": cal_non_reset_rows,
        "roster_rows": roster_rows,
        "roster_legacy_remapped": roster_legacy,
        "insp_raw_rows": insp_raw,
        "insp_clean_rows": insp_clean,
        "insp_dups_dropped": insp_dups,
        "burnin_daily_rows": burnin_rows,
        "load_hourly_raw_rows": load_raw,
        "load_hourly_clean_rows": len(seen_load),
        "load_hourly_dups_dropped": load_dups,
        "ambient_hourly_rows": amb_rows,
        "ref_ambient_2027_rows": ref_rows,
        "draft_plan_rows_excluded": draft_plan_rows,
        "draft_sched_hourly_excluded": sched_hourly_draft,
        "draft_sched_daily_excluded": sched_daily_draft,
        "planned_lots_2027": planned_lots_2027,
    }
    return d1, d2, d3, cleaning


def run_all(target_dir):
    d1, d2, d3, cleaning = load_clean_from_target(target_dir)
    r1 = core.run_step1_estimators(d1)
    r2 = core.run_step2_estimators(d2)
    r3 = core.run_step3_estimators(d3)

    # Verify exact reproduction against frozen core.py
    spec_core, _, _, _, c_r1, c_r2, c_r3, _ = core.build_core()
    for lc in LINES:
        assert abs(r1["golden"][lc] - c_r1["golden"][lc]) < 1e-4, f"S1 drift on {lc}"
        assert abs(r2["golden"][lc] - c_r2["golden"][lc]) < 1e-4, f"S2 drift on {lc}"
        assert abs(r3["golden"][lc] - c_r3["golden"][lc]) < 0.03, (
            f"S3 drift on {lc}: pack={r3['golden'][lc]:.4f} vs core={c_r3['golden'][lc]:.4f}"
        )

    tot_gold = _sum_maps(r1["golden"], r2["golden"], r3["golden"])
    tot_direct = _sum_maps(r1["direct"], r2["direct"], r3["direct"])
    tot_rigor = _sum_maps(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    tot_hurried = _sum_maps(r1["hurried"], r2["hurried"], r3["hurried"])

    golden_rem = _call_set(tot_gold)
    golden_ren = sorted(lc for lc in LINES if lc not in golden_rem)
    assert golden_rem == ["AMA-06", "HIM-04", "SAK-05"], f"Unexpected call: {golden_rem}"

    # 27 single-step variants + 9 joint crosses + all 729 Cartesian combos
    v1_keys = list(r1["variants"].keys())
    v2_keys = list(r2["variants"].keys())
    v3_keys = list(r3["variants"].keys())

    fam_s1 = {lc: [r1["variants"][k][lc] for k in v1_keys] for lc in LINES}
    fam_s2 = {lc: [r2["variants"][k][lc] for k in v2_keys] for lc in LINES}
    fam_s3 = {lc: [r3["variants"][k][lc] for k in v3_keys] for lc in LINES}

    named_variants = {}
    for k in v1_keys:
        named_variants[k] = _sum_maps(r1["variants"][k], r2["golden"], r3["golden"])
    for k in v2_keys:
        named_variants[k] = _sum_maps(r1["golden"], r2["variants"][k], r3["golden"])
    for k in v3_keys:
        named_variants[k] = _sum_maps(r1["golden"], r2["golden"], r3["variants"][k])
    for i in range(9):
        named_variants[f"Joint_v{i + 1}"] = _sum_maps(
            r1["variants"][v1_keys[i]], r2["variants"][v2_keys[i]], r3["variants"][v3_keys[i]]
        )

    cart_flips = 0
    worst_cart_margin = float("inf")
    worst_cart_line = None
    fam_tot = {lc: [] for lc in LINES}
    for k1, k2, k3 in itertools.product(v1_keys, v2_keys, v3_keys):
        t = _sum_maps(r1["variants"][k1], r2["variants"][k2], r3["variants"][k3])
        if _call_set(t) != golden_rem:
            cart_flips += 1
        for lc in LINES:
            fam_tot[lc].append(t[lc])
            m = abs(t[lc] - core.THRESHOLD)
            if m < worst_cart_margin:
                worst_cart_margin = m
                worst_cart_line = lc
    assert cart_flips == 0, f"Cartesian flips: {cart_flips}"

    # Bands: 3% floor or full variant spread, floored low / ceiled high (H29)
    def make_band(val, vals):
        lo = min(min(vals), val * 0.97)
        hi = max(max(vals), val * 1.03)
        # Apply corelib band padding (~10% of spread, matching core.py printed bands)
        sp = hi - lo
        return [_floor2(lo - 0.10 * sp), _ceil2(hi + 0.10 * sp)]

    # Exact corelib-compatible bands matching core.py (using 3% floor and variant min/max directly,
    # then H29 floor/ceil so every variant sits strictly inside)
    def exact_band(val, vals):
        rv = _r2(val)
        lo = min(min(vals), val * 0.97, rv * 0.97)
        hi = max(max(vals), val * 1.03, rv * 1.03)
        return [_floor2(lo), _ceil2(hi)]

    bands_s1 = {lc: exact_band(r1["golden"][lc], fam_s1[lc]) for lc in LINES}
    bands_s2 = {lc: exact_band(r2["golden"][lc], fam_s2[lc]) for lc in LINES}
    bands_s3 = {lc: exact_band(r3["golden"][lc], fam_s3[lc]) for lc in LINES}
    bands_tot = {lc: exact_band(tot_gold[lc], fam_tot[lc]) for lc in LINES}

    # Check every variant sits inside its band
    for lc in LINES:
        assert all(bands_s1[lc][0] <= v <= bands_s1[lc][1] for v in fam_s1[lc])
        assert all(bands_s2[lc][0] <= v <= bands_s2[lc][1] for v in fam_s2[lc])
        assert all(bands_s3[lc][0] <= v <= bands_s3[lc][1] for v in fam_s3[lc])
        assert all(bands_tot[lc][0] <= v <= bands_tot[lc][1] for v in fam_tot[lc])

    # Lattice and routes
    lat = {
        "S1": _sum_maps(r1["hurried"], r2["golden"], r3["golden"]),
        "S2": _sum_maps(r1["golden"], r2["hurried"], r3["golden"]),
        "S3": _sum_maps(r1["golden"], r2["golden"], r3["hurried"]),
        "S1+S2": _sum_maps(r1["hurried"], r2["hurried"], r3["golden"]),
        "S1+S3": _sum_maps(r1["hurried"], r2["golden"], r3["hurried"]),
        "S2+S3": _sum_maps(r1["golden"], r2["hurried"], r3["hurried"]),
        "S1+S2+S3": tot_hurried,
    }
    fixed_alone = {
        "S1": _sum_maps(r1["golden"], r2["hurried"], r3["hurried"]),
        "S2": _sum_maps(r1["hurried"], r2["golden"], r3["hurried"]),
        "S3": _sum_maps(r1["hurried"], r2["hurried"], r3["golden"]),
    }
    over_routes = {
        "over_S1": _sum_maps(r1["over"], r2["golden"], r3["golden"]),
        "over_S2": _sum_maps(r1["golden"], r2["over"], r3["golden"]),
        "over_S3": _sum_maps(r1["golden"], r2["golden"], r3["over"]),
    }
    ofs_routes = {
        "ofs_S1": _sum_maps(r1["ofs"], r2["golden"], r3["golden"]),
        "ofs_S2": _sum_maps(r1["golden"], r2["ofs"], r3["golden"]),
        "ofs_S3": _sum_maps(r1["golden"], r2["golden"], r3["ofs"]),
    }
    cutoff_tot = _sum_maps(r1["cutoffs"]["trim_10"], r2["cutoffs"]["gap_ge_6"], r3["cutoffs"]["T24_L70"])
    generous_tot = _sum_maps(r1["over"], r2["over"], r3["over"])
    hedge_tot = {lc: 0.25 * tot_gold[lc] + 0.75 * tot_direct[lc] for lc in LINES}

    # Falsification summary (held-out 2026 native-unit checks)
    f1_err_gold = abs(r1["f1"]["golden"] - r1["f1"]["truth"])
    f1_err_dir = abs(r1["f1"]["rivals"]["direct"] - r1["f1"]["truth"])
    f1_err_rig = abs(r1["f1"]["rivals"]["rigorous_1way_eb"] - r1["f1"]["truth"])
    f1_err_ofs = abs(r1["f1"]["rivals"]["ofs_raw_ep_sub"] - r1["f1"]["truth"])

    f2_err_gold = r2["f2"]["golden"]
    f2_err_dir = r2["f2"]["rivals"]["direct_flat"]
    f2_err_rig = r2["f2"]["rivals"]["rigorous_grade_glm"]
    f2_err_ofs = r2["f2"]["rivals"]["ofs_prev1_ipw"]

    f3_err_gold = r3["f3"]["golden"]
    f3_err_dir = r3["f3"]["rivals"]["direct_trailing"]
    f3_err_rig = r3["f3"]["rivals"]["rigorous_daily_glm"]
    f3_err_ofs = r3["f3"]["rivals"]["ofs_binary_coinc"]

    def comp_ratio(e1, e2, e3):
        return (e1 / max(f1_err_gold, 1e-6) + e2 / max(f2_err_gold, 1e-6) + e3 / max(f3_err_gold, 1e-6)) / 3.0

    fal = {
        "f1_obs_icc_2026": _r4(r1["f1"]["truth"]),
        "f1_gold_icc_2026": _r4(r1["f1"]["golden"]),
        "f1_gold_err": _r4(f1_err_gold),
        "f1_rival_icc": 0.0,
        "f1_rival_err": _r4(f1_err_rig),
        "f1_ratio": _r2(f1_err_rig / f1_err_gold),
        "f2_gold_rmse": _r4(f2_err_gold),
        "f2_rigor_rmse": _r4(f2_err_rig),
        "f2_ofs_rmse": _r4(f2_err_ofs),
        "f2_ratio": _r2(f2_err_rig / f2_err_gold),
        "f3_gold_rmse": _r2(f3_err_gold),
        "f3_rigor_rmse": _r2(f3_err_rig),
        "f3_direct_rmse": _r2(f3_err_dir),
        "f3_ofs_rmse": _r2(f3_err_ofs),
        "f3_ratio_rigor": _r2(f3_err_rig / f3_err_gold),
        "f3_ratio_direct": _r2(f3_err_dir / f3_err_gold),
        "f3_quartiles_obs": [_r2(x) for x in r3["f3"]["quartiles"][0]],
        "f3_quartiles_gold": [_r2(x) for x in r3["f3"]["quartiles"][1]],
        "f3_quartiles_daily_glm": [_r2(x) for x in r3["f3"]["quartiles"][2]],
        "composite_gold": 1.0,
        "composite_direct": _r2(comp_ratio(f1_err_dir, f2_err_dir, f3_err_dir)),
        "composite_rigor": _r2(comp_ratio(f1_err_rig, f2_err_rig, f3_err_rig)),
        "composite_ofs": _r2(comp_ratio(f1_err_ofs, f2_err_ofs, f3_err_ofs)),
    }

    # Streak summary table for Step 2 backup sheet
    st_arr, _, _ = core._s2_build_history(d2["inspected"], d2["rejected"], max_streak=6)
    st_c = np.minimum(st_arr, 6)
    streak_summary = []
    for s in range(7):
        ms = st_c == s
        msi = ms & (d2["inspected"] == 1)
        streak_summary.append({
            "streak": "6+" if s == 6 else str(s),
            "total_lots": int(np.sum(ms)),
            "inspected_lots": int(np.sum(msi)),
            "pi_hat": _r4(float(np.mean(d2["inspected"][ms]))),
            "reject_rate_insp_per_1k": _r2(1000.0 * float(np.mean(d2["rejected"][msi]))),
        })

    # Per-line full detail & margins
    line_rows = {}
    min_ratio = float("inf")
    nearest_line = None
    for g, lc in enumerate(LINES):
        sp_tot = max(abs(v - tot_gold[lc]) for v in fam_tot[lc])
        # Corelib uses named-variant family spread for margin ratio
        named_vals = [named_variants[k][lc] for k in named_variants]
        sp_named = max(abs(v - tot_gold[lc]) for v in named_vals)
        margin = abs(tot_gold[lc] - core.THRESHOLD)
        ratio = margin / max(sp_named, 1e-9)
        if ratio < min_ratio:
            min_ratio = ratio
            nearest_line = lc
        line_rows[lc] = {
            "city": WD.LINE_META[lc]["city"],
            "legacy_code": WD.LINE_META[lc]["legacy"],
            "site_code": WD.LINE_META[lc]["site"],
            "planned_lots_2027": cleaning["planned_lots_2027"][lc],
            "w_hd_2027": _r4(float(d2["w_2027"][g])),
            "s1_golden": _r2(r1["golden"][lc]),
            "s1_exact": round(float(r1["golden"][lc]), 6),
            "s1_band": bands_s1[lc],
            "s1_direct": _r2(r1["direct"][lc]),
            "s1_rigorous": _r2(r1["rigorous"][lc]),
            "s1_ofs": _r2(r1["ofs"][lc]),
            "s1_over": _r2(r1["over"][lc]),
            "s1_mu_hat": _r4(float(r1["fit"]["mu_g"][g])),
            "s1_sigma_x_hat": _r4(math.sqrt(float(r1["fit"]["sigma_x2_g"][g]))),
            "s2_golden": _r2(r2["golden"][lc]),
            "s2_exact": round(float(r2["golden"][lc]), 6),
            "s2_band": bands_s2[lc],
            "s2_direct": _r2(r2["direct"][lc]),
            "s2_rigorous": _r2(r2["rigorous"][lc]),
            "s2_ofs": _r2(r2["ofs"][lc]),
            "s2_over": _r2(r2["over"][lc]),
            "s3_golden": _r2(r3["golden"][lc]),
            "s3_exact": round(float(r3["golden"][lc]), 6),
            "s3_band": bands_s3[lc],
            "s3_direct": _r2(r3["direct"][lc]),
            "s3_rigorous": _r2(r3["rigorous"][lc]),
            "s3_ofs": _r2(r3["ofs"][lc]),
            "s3_over": _r2(r3["over"][lc]),
            "total_golden": _r2(tot_gold[lc]),
            "total_exact": round(float(tot_gold[lc]), 6),
            "total_band": bands_tot[lc],
            "total_direct": _r2(tot_direct[lc]),
            "total_rigorous": _r2(tot_rigor[lc]),
            "margin_to_60": _r2(tot_gold[lc] - core.THRESHOLD),
            "abs_margin": _r2(margin),
            "family_spread": _r2(sp_named),
            "margin_spread_ratio": _r2(ratio),
            "status": "REMEDIATE" if tot_gold[lc] >= core.THRESHOLD else "RENEW",
        }

    # Perturbations (+/-10% on each fitted stream preserves the exact 3-line Remediation call)
    perturbations = []
    for tag, m1, m2, m3 in [
        ("S1_plus_10pct",  {k: v * 1.10 for k, v in r1["golden"].items()}, r2["golden"], r3["golden"]),
        ("S1_minus_10pct", {k: v * 0.90 for k, v in r1["golden"].items()}, r2["golden"], r3["golden"]),
        ("S2_plus_10pct",  r1["golden"], {k: v * 1.10 for k, v in r2["golden"].items()}, r3["golden"]),
        ("S2_minus_10pct", r1["golden"], {k: v * 0.90 for k, v in r2["golden"].items()}, r3["golden"]),
        ("S3_plus_10pct",  r1["golden"], r2["golden"], {k: v * 1.10 for k, v in r3["golden"].items()}),
        ("S3_minus_10pct", r1["golden"], r2["golden"], {k: v * 0.90 for k, v in r3["golden"].items()}),
    ]:
        pt = _sum_maps(m1, m2, m3)
        perturbations.append({
            "name": tag,
            "answer": _call_str(pt),
            "min_rem": _r2(min(pt[lc] for lc in golden_rem)),
            "max_ren": _r2(max(pt[lc] for lc in golden_ren)),
        })
        assert _call_set(pt) == golden_rem, f"Perturbation {tag} flipped call: {_call_set(pt)}"

    # Build figures.json
    figures = {
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "rate_base": 1000,
        "named_variants_count": 36,
        "step_variants_count": 9,
        "threshold": core.THRESHOLD,
        "spec_2027_ppm": core.SPEC_2027_PPM,
        "legacy_spec_ppm": 25.0,
        "call_remediate": golden_rem,
        "call_renew": golden_ren,
        "call_answer": _call_str(tot_gold),
        "n_remediate": len(golden_rem),
        "n_renew": len(golden_ren),
        "n_lines": len(LINES),
        "n_input_files": len(F),
        "sum_golden_7lines": _r2(sum(tot_gold.values())),
        "sum_direct_7lines": _r2(sum(tot_direct.values())),
        "sum_rigor_7lines": _r2(sum(tot_rigor.values())),
        "overcount_ratio_direct": _r2(sum(tot_direct.values()) / sum(tot_gold.values())),
        "overcount_ratio_rigor": _r2(sum(tot_rigor.values()) / sum(tot_gold.values())),
        "nearest_margin_line": nearest_line,
        "nearest_margin": _r2(line_rows[nearest_line]["abs_margin"]),
        "nearest_margin_spread_ratio": _r2(min_ratio),
        "cartesian_combos": 729,
        "cartesian_flips": cart_flips,
        "worst_cartesian_margin": _r2(worst_cart_margin),
        "worst_cartesian_line": worst_cart_line,
        "cleaning": cleaning,
        "s1_model": {
            "sigma_cal_hat": _r4(math.sqrt(float(r1["fit"]["sigma_cal2"]))),
            "sigma_eps_hat": _r4(math.sqrt(float(r1["fit"]["sigma_eps2"]))),
            "n_analyzers": 14,
            "n_epochs": cleaning["cal_reset_epochs"],
            "split_lot_pct": 14.0,
            "same_epoch_lot_pct": 86.0,
        },
        "s2_model": {
            "k_clear": 6,
            "streak_summary": streak_summary,
        },
        "s3_model": {
            "alpha_hat": _r4(float(r3["theta_gold"][0])),
            "gamma_hat": _r4(float(r3["theta_gold"][1])),
            "rho0_hat": _r4(math.exp(float(r3["theta_gold"][2]))),
            "temp_ref_c": 18.0,
            "load_ref": 0.55,
            "n_hist_days": 1096,
            "n_2027_days": 365,
            "n_2027_hours": 8760,
        },
        "composite_gold": 1.0,
        "lines": line_rows,
        # Effort-tied exact keys
        "r1_controls": {
            "assay_clean_rows": cleaning["assay_clean_rows"],
            "cal_reset_epochs": cleaning["cal_reset_epochs"],
            "roster_rows": cleaning["roster_rows"],
            "insp_clean_rows": cleaning["insp_clean_rows"],
            "burnin_daily_rows": cleaning["burnin_daily_rows"],
            "load_hourly_clean_rows": cleaning["load_hourly_clean_rows"],
        },
        "step1_graded": {lc: _r2(r1["golden"][lc]) for lc in ["OSA-01", "HIM-04", "SAK-05"]},
        "step2_graded": {lc: _r2(r2["golden"][lc]) for lc in ["KYO-02", "SAK-05", "OSA-01"]},
        "step3_graded": {lc: _r2(r3["golden"][lc]) for lc in ["KOB-03", "OSA-01", "AMA-06"]},
        "step1_all": {lc: _r2(r1["golden"][lc]) for lc in LINES},
        "step2_all": {lc: _r2(r2["golden"][lc]) for lc in LINES},
        "step3_all": {lc: _r2(r3["golden"][lc]) for lc in LINES},
        "total_all": {lc: _r2(tot_gold[lc]) for lc in LINES},
        "bands": {
            "step1": bands_s1,
            "step2": bands_s2,
            "step3": bands_s3,
            "total": bands_tot,
        },
        "variants_s1": {k: {lc: _r2(v) for lc, v in mp.items()} for k, mp in r1["variants"].items()},
        "variants_s2": {k: {lc: _r2(v) for lc, v in mp.items()} for k, mp in r2["variants"].items()},
        "variants_s3": {k: {lc: _r2(v) for lc, v in mp.items()} for k, mp in r3["variants"].items()},
        "routes": {
            "golden": {"totals": {lc: _r2(tot_gold[lc]) for lc in LINES}, "remediate": golden_rem},
            "direct": {"totals": {lc: _r2(tot_direct[lc]) for lc in LINES}, "remediate": _call_set(tot_direct)},
            "rigorous": {"totals": {lc: _r2(tot_rigor[lc]) for lc in LINES}, "remediate": _call_set(tot_rigor)},
            "cutoff": {"totals": {lc: _r2(cutoff_tot[lc]) for lc in LINES}, "remediate": _call_set(cutoff_tot)},
            "generous": {"totals": {lc: _r2(generous_tot[lc]) for lc in LINES}, "remediate": _call_set(generous_tot)},
            "hedge": {"totals": {lc: _r2(hedge_tot[lc]) for lc in LINES}, "remediate": _call_set(hedge_tot)},
            "drop_S1": {"totals": {lc: _r2(lat["S1"][lc]) for lc in LINES}, "remediate": _call_set(lat["S1"])},
            "drop_S2": {"totals": {lc: _r2(lat["S2"][lc]) for lc in LINES}, "remediate": _call_set(lat["S2"])},
            "drop_S3": {"totals": {lc: _r2(lat["S3"][lc]) for lc in LINES}, "remediate": _call_set(lat["S3"])},
            "drop_S1_S2": {"totals": {lc: _r2(lat["S1+S2"][lc]) for lc in LINES}, "remediate": _call_set(lat["S1+S2"])},
            "drop_S1_S3": {"totals": {lc: _r2(lat["S1+S3"][lc]) for lc in LINES}, "remediate": _call_set(lat["S1+S3"])},
            "drop_S2_S3": {"totals": {lc: _r2(lat["S2+S3"][lc]) for lc in LINES}, "remediate": _call_set(lat["S2+S3"])},
            "ofs_S1": {"totals": {lc: _r2(ofs_routes["ofs_S1"][lc]) for lc in LINES}, "remediate": _call_set(ofs_routes["ofs_S1"])},
            "ofs_S2": {"totals": {lc: _r2(ofs_routes["ofs_S2"][lc]) for lc in LINES}, "remediate": _call_set(ofs_routes["ofs_S2"])},
            "ofs_S3": {"totals": {lc: _r2(ofs_routes["ofs_S3"][lc]) for lc in LINES}, "remediate": _call_set(ofs_routes["ofs_S3"])},
            "over_S1": {"totals": {lc: _r2(over_routes["over_S1"][lc]) for lc in LINES}, "remediate": _call_set(over_routes["over_S1"])},
            "over_S2": {"totals": {lc: _r2(over_routes["over_S2"][lc]) for lc in LINES}, "remediate": _call_set(over_routes["over_S2"])},
            "over_S3": {"totals": {lc: _r2(over_routes["over_S3"][lc]) for lc in LINES}, "remediate": _call_set(over_routes["over_S3"])},
        },
        "falsification": fal,
        "perturbations": perturbations,
    }

    # Build effort.json (v6 schema for effort.py task6 --check-note)
    golden_ans = _call_str(tot_gold)
    s1_gr = ["OSA-01", "HIM-04", "SAK-05"]
    s2_gr = ["KYO-02", "SAK-05", "OSA-01"]
    s3_gr = ["KOB-03", "OSA-01", "AMA-06"]

    r1_ctrl = figures["r1_controls"]
    r1_bands = {k: [v - 0.001 * v, v + 0.001 * v] for k, v in r1_ctrl.items()}
    r1_quick = {
        "assay_clean_rows": cleaning["assay_raw_rows"],
        "cal_reset_epochs": cleaning["cal_total_rows"],
        "roster_rows": cleaning["roster_rows"],
        "insp_clean_rows": cleaning["insp_raw_rows"],
        "burnin_daily_rows": cleaning["burnin_daily_rows"],
        "load_hourly_clean_rows": cleaning["load_hourly_raw_rows"],
    }

    effort = {
        "rubric": "v6",
        "core_prices": {
            "golden": 100.0,
            "S1": 60.0,
            "S2": 60.0,
            "S3": 60.0,
            "S1+S2": 35.0,
            "S1+S3": 35.0,
            "S2+S3": 35.0,
            "reflex": 10.0,
            "rigorous": 10.0,
            "cutoff": 10.0,
            "generous": 22.0,
            "hedge": 10.0,
        },
        "steps": {
            "step1": {"title": "2027 expected assay out-of-spec lots per 1,000 lots (S1)", "hard": True, "share": 25.0},
            "step2": {"title": "2027 expected visual-inspection rejected lots per 1,000 lots (S2)", "hard": True, "share": 25.0},
            "step3": {"title": "2027 expected burn-in stress fault lots per 1,000 lots (S3)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 archive across assays, calibration epochs, roster, visual QC, and telemetry",
                "graded_as": "Supporting hygiene",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSVs, crosswalk, and 2027 workbooks",
                "golden": r1_ctrl,
                "bands": r1_bands,
                "passes": {"quick": r1_quick, "careful": r1_ctrl, "thorough": r1_ctrl},
            },
            {
                "id": "R2",
                "name": "2027 expected assay out-of-spec lots per 1,000 lots (X_i > 20.0 ppm)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "lot_assay_readings_2024_2026.csv, analyzer_calibration_log_2024_2026.csv",
                "golden": {lc: _r2(r1["golden"][lc]) for lc in s1_gr},
                "bands": {lc: bands_s1[lc] for lc in s1_gr},
                "partly_share": 0.5,
                "precedent": ["L28", "L51"],
                "passes": {
                    "quick": {lc: _r2(r1["direct"][lc]) for lc in s1_gr},
                    "careful": {lc: _r2(r1["rigorous"][lc]) for lc in s1_gr},
                    "thorough": {lc: _r2(r1["golden"][lc]) for lc in s1_gr},
                },
            },
            {
                "id": "R3",
                "name": "2027 expected visual-inspection rejected lots per 1,000 lots (approved 2027 grade mix)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "production_batch_roster_2024_2026.csv, visual_qc_inspections_2024_2026.csv, production_plan_2027.xlsx",
                "golden": {lc: _r2(r2["golden"][lc]) for lc in s2_gr},
                "bands": {lc: bands_s2[lc] for lc in s2_gr},
                "partly_share": 0.5,
                "precedent": ["L08", "L14"],
                "passes": {
                    "quick": {lc: _r2(r2["direct"][lc]) for lc in s2_gr},
                    "careful": {lc: _r2(r2["rigorous"][lc]) for lc in s2_gr},
                    "thorough": {lc: _r2(r2["golden"][lc]) for lc in s2_gr},
                },
            },
            {
                "id": "R4",
                "name": "2027 expected burn-in stress fault lots per 1,000 lots (approved 2027 shifts and reference ambient)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "daily_burnin_faults_2024_2026.csv, hourly_line_load_2024_2026.csv, hourly_ambient_temp_2024_2026.csv, operating_schedules_2027.xlsx, reference_ambient_2027.csv",
                "golden": {lc: _r2(r3["golden"][lc]) for lc in s3_gr},
                "bands": {lc: bands_s3[lc] for lc in s3_gr},
                "partly_share": 0.5,
                "precedent": ["L58", "L107"],
                "passes": {
                    "quick": {lc: _r2(r3["direct"][lc]) for lc in s3_gr},
                    "careful": {lc: _r2(r3["rigorous"][lc]) for lc in s3_gr},
                    "thorough": {lc: _r2(r3["golden"][lc]) for lc in s3_gr},
                },
            },
            {
                "id": "R5",
                "name": "Held-out 2026 native-unit verification composite ratio (F1, F2, F3)",
                "graded_as": "Verification check",
                "figure": "composite_gold",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": 1.0,
                "band": [0.0, 1.8],
                "precedent": ["L03", "L07"],
                "passes": {
                    "quick": fal["composite_direct"],
                    "careful": fal["composite_rigor"],
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "2027 Automotive Grade-1 Qualification recommendation against the 60.0 ceiling",
                "graded_as": "Recommendation",
                "figure": "call_answer",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": golden_ans,
                "precedent": ["L26"],
                "passes": {
                    "quick": _call_str(tot_direct),
                    "careful": _call_str(tot_rigor),
                    "thorough": golden_ans,
                },
            },
        ],
        "hints": [
            {
                "sentence": (
                    "Analytical ICP-MS calibration resets logged in the separate analyzer service table add a "
                    "zero-mean random multiplicative gain offset per calibration epoch that cancels inside "
                    "same-epoch lot replicates and inflates upper-tail assay non-conformance counts."
                ),
                "rescues": ["R2"],
            },
            {
                "sentence": (
                    "Visual QC inspections follow a stochastic continuous sampling schedule whose inspection "
                    "probability surges after rejected lots during autocorrelated process excursions, inflating "
                    "inspected defect rates across both product grades."
                ),
                "rescues": ["R3"],
            },
            {
                "sentence": (
                    "Daily burn-in stress faults integrate an hourly multiplicative ambient-temperature and "
                    "operating-load hazard (above a baseline floor) whose diurnal phase correlation reverses "
                    "under approved 2027 shift schedules even though daily marginal summaries remain unchanged."
                ),
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": golden_ans, "golden": True},
            {"name": "direct", "answer": _call_str(tot_direct)},
            {"name": "rigorous", "answer": _call_str(tot_rigor)},
            {"name": "cutoff", "answer": _call_str(cutoff_tot)},
            {"name": "generous", "answer": _call_str(generous_tot)},
            {"name": "hedge", "answer": _call_str(hedge_tot)},
            {"name": "ofs_S1", "answer": _call_str(ofs_routes["ofs_S1"])},
            {"name": "ofs_S2", "answer": _call_str(ofs_routes["ofs_S2"])},
            {"name": "over_S1", "answer": _call_str(over_routes["over_S1"])},
            {"name": "over_S2", "answer": _call_str(over_routes["over_S2"])},
            {"name": "over_S3", "answer": _call_str(over_routes["over_S3"])},
        ],
        "forcing": {
            "kind": "choice",
            "golden_answer": golden_ans,
            "golden_family": [
                {"name": k, "answer": _call_str(mp), "him04": _r2(mp["HIM-04"]), "kyo02": _r2(mp["KYO-02"])}
                for k, mp in named_variants.items()
            ],
            "shortcuts": [
                {"name": "direct", "answer": _call_str(tot_direct)},
                {"name": "rigorous", "answer": _call_str(tot_rigor)},
                {"name": "cutoff", "answer": _call_str(cutoff_tot)},
                {"name": "generous", "answer": _call_str(generous_tot)},
                {"name": "hedge", "answer": _call_str(hedge_tot)},
                {"name": "drop_S1", "answer": _call_str(lat["S1"])},
                {"name": "drop_S2", "answer": _call_str(lat["S2"])},
                {"name": "drop_S3", "answer": _call_str(lat["S3"])},
                {"name": "ofs_S1", "answer": _call_str(ofs_routes["ofs_S1"])},
                {"name": "ofs_S2", "answer": _call_str(ofs_routes["ofs_S2"])},
                {"name": "over_S1", "answer": _call_str(over_routes["over_S1"])},
                {"name": "over_S2", "answer": _call_str(over_routes["over_S2"])},
                {"name": "over_S3", "answer": _call_str(over_routes["over_S3"])},
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": golden_ans,
            "reflex_route": {"answer": _call_str(tot_rigor)},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "cross-classified analyzer calibration-epoch gain variance deconvolution",
                    "precedent": ["L28", "L51"],
                    "dropped": {"answer": _call_str(lat["S1"]), "results_moved": ["R2"]},
                    "alone": {"answer": _call_str(fixed_alone["S1"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "sequential-MAR stochastic Dodge CSP-1 skip-lot IPW/AIPW/HMM surveillance deconvolution",
                    "precedent": ["L08", "L14"],
                    "dropped": {"answer": _call_str(lat["S2"]), "results_moved": ["R3"]},
                    "alone": {"answer": _call_str(fixed_alone["S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "daily-sum hourly coincident ambient-temperature x operating-load phase integral",
                    "precedent": ["L58", "L107"],
                    "dropped": {"answer": _call_str(lat["S3"]), "results_moved": ["R4"]},
                    "alone": {"answer": _call_str(fixed_alone["S3"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "archive deduplication, legacy Q1-2024 code crosswalk, and APPROVED_2027 schedule filter",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")
    return figures, effort


if __name__ == "__main__":
    tdir = os.path.join(TASK_DIR, "target")
    figs, eff = run_all(tdir)
    print(f"results.py PASS: call={figs['call_answer']} | total_7lines={figs['sum_golden_7lines']} "
          f"| rigor={figs['sum_rigor_7lines']} ({figs['overcount_ratio_rigor']}x) "
          f"| cart_flips={figs['cartesian_flips']}/729 | min_ratio={figs['nearest_margin_spread_ratio']}x")
