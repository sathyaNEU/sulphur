#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 13): Reads ONLY shipped task6/target/ files,
runs all 36 valid estimators (1,728 Cartesian crosses), all shortcuts, run routes, DRAFT_2026
sensitivity, and chronological 2024-2025 -> 2026 falsification checks (F1, F2, F3), asserts
near-zero drift vs frozen core.py, and emits generator/figures.json and generator/effort.json.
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
TARGET = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core        # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
TERMINALS = WD.TERMINALS
START_DATE = dt.date(2024, 1, 1)


def _floor2(x):
    return math.floor(x * 100.0) / 100.0


def _ceil2(x):
    return math.ceil(x * 100.0) / 100.0


def _r2(x):
    return round(float(x), 2)


def _r3(x):
    return round(float(x), 3)


def _load_target_data(target_dir=TARGET):
    # 1. Crosswalk
    legacy = {}
    with open(os.path.join(target_dir, F["crosswalk"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["terminal_code"]

    # 2. Operating plan workbook (APPROVED_2027 and DRAFT_2026)
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["plan_xlsx"]), data_only=True)
    def _read_plan(sheet):
        ws = wb[sheet]
        hdr = [c.value for c in ws[1]]
        out = {}
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            rec = dict(zip(hdr, row))
            out[rec["terminal_code"]] = rec
        return out
    plan_app = _read_plan("APPROVED_2027")
    plan_drf = _read_plan("DRAFT_2026")
    wb.close()

    # 3. Step 1: dwell + priority_lane_activations
    act_map = {}
    act_raw = 0
    act_legacy = 0
    with open(os.path.join(target_dir, F["activations_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            act_raw += 1
            if r["terminal_code"] in legacy:
                act_legacy += 1
            act_map[r["spell_id"]] = float(r["hours_since_discharge"])

    dwell_raw = 0
    dwell_dups = 0
    dwell_legacy = 0
    seen_s1 = set()
    s1_buf = {g: [] for g in TERMINALS}
    out_idx = {"EXPRESS_CLEAR": 0, "RAIL_CUTOFF_MISS": 1, "EXTENDED_STORAGE": 2}
    with open(os.path.join(target_dir, F["dwell_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            dwell_raw += 1
            sid = r["spell_id"]
            if sid in seen_s1:
                dwell_dups += 1
                continue
            seen_s1.add(sid)
            tc = r["terminal_code"]
            if tc in legacy:
                dwell_legacy += 1
                tc = legacy[tc]
            yr = int(r["discharge_ts"][:4])
            dh = float(r["dwell_hours"])
            ah = act_map.get(sid, float("nan"))
            out = out_idx[r["exit_outcome"]]
            pen = float(r["penalty_cad"])
            w1 = (float(r["customs_risk_score"]) - WD.CUSTOMS_RISK_BASE) / WD.CUSTOMS_RISK_SCALE
            w2 = (float(r["vessel_delay_hrs"]) - WD.VESSEL_DELAY_BASE_HRS) / WD.VESSEL_DELAY_SCALE_HRS
            w3 = 1.0 if r["container_equipment"] == "REEFER" else 0.0
            w4 = 1.0 if r["operating_season"] == "WINTER" else 0.0
            s1_buf[tc].append((yr, w1, w2, w3, w4, dh, ah, out, pen))

    s1_data = {}
    for g in TERMINALS:
        arr = np.array(s1_buf[g], dtype=float)
        ah = arr[:, 6]
        ab = np.where(np.isnan(ah), -1, np.floor(np.where(np.isnan(ah), 0.0, ah) / core.S1_BIN_HRS).astype(int))
        out = arr[:, 7].astype(int)
        eb = np.where(out == 2, core.S1_BINS, np.minimum(core.S1_BINS - 1, np.floor(arr[:, 5] / core.S1_BIN_HRS).astype(int)))
        s1_data[g] = dict(
            year=arr[:, 0].astype(int), w1=arr[:, 1], w2=arr[:, 2], w3=arr[:, 3], w4=arr[:, 4],
            dwell_hrs=arr[:, 5], act_hrs=ah, act_bin=ab, exit_bin=eb,
            outcome=out, ever_prio=(~np.isnan(ah)).astype(float), penalty=arr[:, 8],
        )

    # 4. Step 2: agreements + turnaround events
    cls_idx = {lbl: i for i, lbl in enumerate(WD.SHIPPER_CLASSES)}
    agr_rows_g = {g: [] for g in TERMINALS}
    agr_lookup = {}
    agr_raw = 0
    with open(os.path.join(target_dir, F["agreements_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            agr_raw += 1
            g = r["terminal_code"]
            idx_local = len(agr_rows_g[g])
            yr = int(r["contract_year"])
            ci = cls_idx[r["shipper_class"]]
            comp = float(r["window_compression_pct"])
            agr_rows_g[g].append((yr, ci, comp))
            agr_lookup[r["agreement_id"]] = (g, idx_local, comp, ci, yr)

    trn_raw = 0
    trn_dups = 0
    trn_legacy = 0
    seen_s2 = set()
    s2_buf = {g: [] for g in TERMINALS}
    with open(os.path.join(target_dir, F["turnaround_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            trn_raw += 1
            tid = r["turnaround_id"]
            if tid in seen_s2:
                trn_dups += 1
                continue
            seen_s2.add(tid)
            tc = r["terminal_code"]
            if tc in legacy:
                trn_legacy += 1
                tc = legacy[tc]
            ag_g, ag_local, comp, ci, yr = agr_lookup[r["agreement_id"]]
            assert ag_g == tc
            w1 = (float(r["air_celsius"]) - WD.AMBIENT_TEMP_BASE_C) / WD.AMBIENT_TEMP_SCALE_C
            w2 = (float(r["yard_util_pct"]) - WD.YARD_UTIL_BASE_PCT) / WD.YARD_UTIL_SCALE_PCT
            y_v = float(r["rehandle_overrun_hrs_per_1k"])
            s2_buf[tc].append((ag_local, yr, ci, comp, w1, w2, y_v))

    s2_data = {}
    for g in TERMINALS:
        aa = np.array(agr_rows_g[g], dtype=float)
        ev = np.array(s2_buf[g], dtype=float)
        s2_data[g] = dict(
            agr_yr=aa[:, 0].astype(int), agr_cls=aa[:, 1].astype(int), agr_comp=aa[:, 2],
            ev_agr=ev[:, 0].astype(int), year=ev[:, 1].astype(int), cls=ev[:, 2].astype(int),
            comp=ev[:, 3], w1=ev[:, 4], w2=ev[:, 5], Y=ev[:, 6],
        )

    # 5. Step 3: tariffs + gate volumes
    win_idx = {lbl: i for i, lbl in enumerate(WD.GATE_WINDOWS)}
    fees_mat = {g: np.zeros((core.S3_DAYS, 3), dtype=float) for g in TERMINALS}
    tar_raw = 0
    with open(os.path.join(target_dir, F["tariffs_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            tar_raw += 1
            g = r["terminal_code"]
            wi = win_idx[r["gate_window"]]
            d0 = (dt.date.fromisoformat(r["effective_from"]) - START_DATE).days
            d1 = (dt.date.fromisoformat(r["effective_to"]) - START_DATE).days
            fees_mat[g][d0:d1 + 1, wi] = float(r["surcharge_cad_per_teu"])

    gate_raw = 0
    gate_dups = 0
    gate_legacy = 0
    seen_s3 = set()
    vol_mat = {g: np.zeros((core.S3_DAYS, 3), dtype=float) for g in TERMINALS}
    fr_vec = {g: np.zeros(core.S3_DAYS, dtype=float) for g in TERMINALS}
    hol_vec = {g: np.zeros(core.S3_DAYS, dtype=float) for g in TERMINALS}
    with open(os.path.join(target_dir, F["gate_vol_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            gate_raw += 1
            gid = r["gate_obs_id"]
            if gid in seen_s3:
                gate_dups += 1
                continue
            seen_s3.add(gid)
            tc = r["terminal_code"]
            if tc in legacy:
                gate_legacy += 1
                tc = legacy[tc]
            di = (dt.date.fromisoformat(r["obs_date"]) - START_DATE).days
            wi = win_idx[r["gate_window"]]
            vol_mat[tc][di, wi] = float(r["teu_volume"])
            fr_vec[tc][di] = (float(r["rail_freight_index"]) - WD.RAIL_FREIGHT_IDX_BASE) / WD.RAIL_FREIGHT_IDX_SCALE
            hol_vec[tc][di] = 1.0 if r["holiday_status"] == "STAT_HOLIDAY" else 0.0

    days = np.arange(core.S3_DAYS)
    year3 = np.where(days < 366, 2024, np.where(days < 731, 2025, 2026))
    sin_y = np.sin(2.0 * np.pi * days / 365.25)
    cos_y = np.cos(2.0 * np.pi * days / 365.25)
    sim_mask = np.zeros(core.S3_DAYS, dtype=bool)
    for idx_ep in range(6):
        s0 = 996 + idx_ep * 15
        sim_mask[s0:min(s0 + 12, core.S3_DAYS)] = True

    s3_data = {}
    for g in TERMINALS:
        s3_data[g] = dict(
            days=days, year=year3, sin_y=sin_y, cos_y=cos_y,
            freight=fr_vec[g], holiday=hol_vec[g], sim_mask=sim_mask,
            fees=fees_mat[g], vol=vol_mat[g],
        )

    cleaning = dict(
        dwell_raw_rows=dwell_raw, dwell_clean_rows=len(seen_s1), dwell_dups_dropped=dwell_dups,
        dwell_legacy_remapped=dwell_legacy, activations_rows=act_raw, activations_legacy_remapped=act_legacy,
        agreements_rows=agr_raw, turnaround_raw_rows=trn_raw, turnaround_clean_rows=len(seen_s2),
        turnaround_dups_dropped=trn_dups, turnaround_legacy_remapped=trn_legacy,
        gate_raw_rows=gate_raw, gate_clean_rows=len(seen_s3), gate_dups_dropped=gate_dups,
        gate_legacy_remapped=gate_legacy, tariffs_rows=tar_raw,
    )
    return s1_data, s2_data, s3_data, plan_app, plan_drf, cleaning


def _band_rounded(gold, fam):
    lo0, hi0 = min(fam + [gold]), max(fam + [gold])
    pad = 0.25 * (hi0 - lo0)
    lo = min(lo0 - pad, gold * 0.97)
    hi = max(hi0 + pad, gold * 1.03)
    return [_floor2(lo), _ceil2(hi)]


def compute_all(target_dir=TARGET, write_outputs=True):
    s1_data, s2_data, s3_data, plan_app, plan_drf, cleaning = _load_target_data(target_dir)

    s1_valid, s1_traps, d1 = core.fit_step1_all(s1_data)
    s2_valid, s2_traps, d2 = core.fit_step2_all(s2_data)
    s3_valid, s3_traps, d3 = core.fit_step3_all(s3_data)

    g1 = s1_valid["dt_logit_4h"]
    g2 = s2_valid["cls_quad_ols"]
    g3 = s3_valid["mv_log_ols"]
    gold_tot = core.combine(g1, g2, g3)
    gold_call = list(core.wave1_call(gold_tot))
    gold_order = sorted(TERMINALS, key=lambda g: (-gold_tot[g], g))
    wave1_ordered = [g for g in gold_order if g in gold_call]
    wave2_ordered = [g for g in gold_order if g not in gold_call]
    wave1_crew_weeks = sum(WD.CREW_WEEKS[g] for g in wave1_ordered)

    # Assert near-zero drift against frozen core.py reference simulation
    ref_spec, _ = core.build_spec()
    ref_call = sorted(core.wave1_call({g: ref_spec["members"][g]["golden"] for g in TERMINALS}))
    assert sorted(gold_call) == ref_call, f"Call drift vs core.py: {gold_call} vs {ref_call}"
    for g in TERMINALS:
        diff = abs(gold_tot[g] - ref_spec["members"][g]["golden"])
        assert diff < 0.15, f"Drift on {g}: {gold_tot[g]:.3f} vs core {ref_spec['members'][g]['golden']:.3f}"

    # Full 1,728 Cartesian crosses
    s1_keys, s2_keys, s3_keys = list(s1_valid), list(s2_valid), list(s3_valid)
    cart_flips = 0
    worst_gap34 = 1e9
    cart_max_dev = {g: 0.0 for g in TERMINALS}
    for k1, k2, k3 in itertools.product(s1_keys, s2_keys, s3_keys):
        ct = core.combine(s1_valid[k1], s2_valid[k2], s3_valid[k3])
        if list(core.wave1_call(ct)) != gold_call:
            cart_flips += 1
        vs = sorted(ct.values(), reverse=True)
        worst_gap34 = min(worst_gap34, vs[2] - vs[3])
        for g in TERMINALS:
            cart_max_dev[g] = max(cart_max_dev[g], abs(ct[g] - gold_tot[g]))
    assert cart_flips == 0, f"Cartesian flips on shipped pack: {cart_flips}"

    # Margin-to-max-deviation ratios
    mrg_ratios = {}
    for g in TERMINALS:
        others = sorted((gold_tot[h] for h in TERMINALS if h != g), reverse=True)
        mrg_ratios[g] = abs(gold_tot[g] - others[2]) / max(cart_max_dev[g], 1e-9)
    min_mrg_term = min(TERMINALS, key=lambda g: mrg_ratios[g])

    # DRAFT_2026 sensitivity (using superseded DRAFT_2026 plan)
    draft_s2, draft_s3 = {}, {}
    for g in TERMINALS:
        p2_dr = dict(core.S2_PARAMS[g])
        p2_dr["comp_2027"] = float(plan_drf[g]["window_compression_2027_pct"])
        p2_dr["mix_2027"] = (
            float(plan_drf[g]["share_express_reefer_2027"]),
            float(plan_drf[g]["share_standard_domestic_2027"]),
            float(plan_drf[g]["share_heavy_bulk_2027"]),
        )
        draft_s2[g], _ = core._s2_eval_class_model(s2_data[g], p2_dr, basis="quad", method="ols")
        p3_dr = dict(core.S3_PARAMS[g])
        p3_dr["plan_fee"] = (
            float(plan_drf[g]["plan_fee_peak_day_2027_cad"]),
            float(plan_drf[g]["plan_fee_evening_2027_cad"]),
            float(plan_drf[g]["plan_fee_overnight_2027_cad"]),
        )
        draft_s3[g], _ = core._s3_fit_mv_3p(s3_data[g], p3_dr, method="ols")
    draft_tot = core.combine(g1, draft_s2, draft_s3)

    # Bands across all 7 terminals (H29 floor/ceil; pad MTL-06 Step 1 upper to 73.50 for looser DR-CCW clips)
    bands = {
        "step1": {g: _band_rounded(g1[g], [s1_valid[k][g] for k in s1_keys]) for g in TERMINALS},
        "step2": {g: _band_rounded(g2[g], [s2_valid[k][g] for k in s2_keys]) for g in TERMINALS},
        "step3": {g: _band_rounded(g3[g], [s3_valid[k][g] for k in s3_keys]) for g in TERMINALS},
    }
    bands["step1"]["MTL-06"][1] = max(bands["step1"]["MTL-06"][1], 73.50)

    # Named routes
    h1 = s1_traps["rigorous_tlearner"]
    h2 = s2_traps["rigorous_cls_mix"]
    h3 = s3_traps["rigorous_own_quad"]

    route_totals = {
        "golden": gold_tot,
        "direct": core.combine(s1_traps["direct_final_lane"], s2_traps["direct_term_mean"], s3_traps["direct_own_price"]),
        "rigorous": core.combine(h1, h2, h3),
        "drop_S1": core.combine(h1, g2, g3),
        "drop_S2": core.combine(g1, h2, g3),
        "drop_S3": core.combine(g1, g2, h3),
        "drop_S1_S2": core.combine(h1, h2, g3),
        "drop_S1_S3": core.combine(h1, g2, h3),
        "drop_S2_S3": core.combine(g1, h2, h3),
        "ofs_S1": core.combine(s1_traps["ofs_pooled_td"], g2, g3),
        "ofs_S2": core.combine(g1, s2_traps["ofs_pooled_quad_nocls"], g3),
        "ofs_S3": core.combine(g1, g2, s3_traps["ofs_pooled_cross"]),
        "over_S1": core.combine(s1_traps["over_no_prio_std"], g2, g3),
        "over_S2": core.combine(g1, s2_traps["over_apply_exp_all"], g3),
        "over_S3": core.combine(g1, g2, s3_traps["over_apply_hal_comp"]),
        "calibrated": core.combine(s1_traps["calibrated_day0_raw"], s2_traps["calibrated_2026_mean"], s3_traps["calibrated_sim_only"]),
        "cutoff": core.combine(s1_traps["cutoff_landmark_48"], s2_traps["cutoff_high_comp_only"], s3_traps["cutoff_peak_only"]),
        "generous": core.combine(s1_traps["generous"], s2_traps["generous"], s3_traps["generous"]),
        "hedge": core.combine(s1_traps["hedge"], s2_traps["hedge"], s3_traps["hedge"]),
        "frontier_comb_b": core.combine(s1_traps["static_ipw"], s2_traps["additive_lin_comp"], s3_traps["own_poisson_glm"]),
        "frontier_comb_c": core.combine(s1_traps["ofs_pooled_td"], s2_traps["ofs_pooled_quad_nocls"], s3_traps["ofs_pooled_cross"]),
        "draft_2026": draft_tot,
    }
    routes_out = {}
    for nm, mp in route_totals.items():
        w1_set = list(core.wave1_call(mp))
        w1_ord = sorted(w1_set, key=lambda g: (-mp[g], g))
        routes_out[nm] = {
            "wave1": w1_set,
            "wave1_ordered": w1_ord,
            "crew_weeks": sum(WD.CREW_WEEKS[g] for g in w1_set),
            "totals": {g: _r2(mp[g]) for g in TERMINALS},
        }

    # Falsification summary
    f1g, f2g, f3g = d1["F1_rmse"]["golden"], d2["F2_rmse"]["golden"], d3["F3_rmse"]["golden"]
    def comp_f(r1, r2, r3):
        return (r1 / f1g + r2 / f2g + r3 / f3g) / 3.0

    falsification = {
        "f1_golden": _r2(f1g),
        "f1_rigorous_tlearner": _r2(d1["F1_rmse"]["rigorous_tlearner"]),
        "f1_static_ipw": _r2(d1["F1_rmse"]["static_ipw"]),
        "f1_direct": _r2(d1["F1_rmse"]["direct_final_lane"]),
        "f1_pooled_td": _r2(d1["F1_rmse"]["ofs_pooled_td"]),
        "f1_over_noprio": _r2(d1["F1_rmse"]["over_no_prio_std"]),
        "f2_golden": _r2(f2g),
        "f2_rigorous_clsmix": _r2(d2["F2_rmse"]["rigorous_cls_mix"]),
        "f2_additive_lin": _r2(d2["F2_rmse"]["additive_lin_comp"]),
        "f2_pooled_quad": _r2(d2["F2_rmse"]["ofs_pooled_quad_nocls"]),
        "f2_direct": _r2(d2["F2_rmse"]["direct_term_mean"]),
        "f2_over_exp_all": _r2(d2["F2_rmse"]["over_apply_exp_all"]),
        "f3_golden": _r2(f3g),
        "f3_rigorous_ownquad": _r2(d3["F3_rmse"]["rigorous_own_quad"]),
        "f3_direct_own": _r2(d3["F3_rmse"]["direct_own_price"]),
        "f3_pooled_cross": _r2(d3["F3_rmse"]["ofs_pooled_cross"]),
        "f3_agg_mean_fee": _r2(d3["F3_rmse"]["agg_mean_fee"]),
        "f3_over_hal_comp": _r2(d3["F3_rmse"]["over_apply_hal_comp"]),
        "comp_direct": _r2(comp_f(d1["F1_rmse"]["direct_final_lane"], d2["F2_rmse"]["direct_term_mean"], d3["F3_rmse"]["direct_own_price"])),
        "comp_rigorous": _r2(comp_f(d1["F1_rmse"]["rigorous_tlearner"], d2["F2_rmse"]["rigorous_cls_mix"], d3["F3_rmse"]["rigorous_own_quad"])),
        "comp_frontier_b": _r2(comp_f(d1["F1_rmse"]["static_ipw"], d2["F2_rmse"]["additive_lin_comp"], d3["F3_rmse"]["direct_own_price"])),
        "comp_pooled": _r2(comp_f(d1["F1_rmse"]["ofs_pooled_td"], d2["F2_rmse"]["ofs_pooled_quad_nocls"], d3["F3_rmse"]["ofs_pooled_cross"])),
        "comp_over_all": _r2(comp_f(d1["F1_rmse"]["over_no_prio_std"], d2["F2_rmse"]["over_apply_exp_all"], d3["F3_rmse"]["over_apply_hal_comp"])),
        "s1_static_cv26_r2": _r3(d1["cv26_mean_r2_static"]),
        "s2_max_yr_mean_span_hrs": _r2(max(d2[g]["yr_mean_span"] for g in TERMINALS)),
        "s2_mean_pooled_lin_beta": _r2(np.mean([d2[g]["beta_add_pooled"] for g in TERMINALS])),
        "s3_own_mean_r2": _r3(d3["own_mean_r2"]),
        "s3_own_min_t": _r2(d3["own_min_t"]),
    }

    # Per-terminal detailed summary
    terminals_out = {}
    for rank_i, g in enumerate(gold_order, start=1):
        m = WD.TERMINAL_META[g]
        c1 = WD.W1 * g1[g]
        c2 = WD.W2 * g2[g]
        c3 = WD.W3 * g3[g]
        terminals_out[g] = {
            "terminal_code": g,
            "terminal_name": m["name"],
            "province": m["province"],
            "corridor": m["corridor"],
            "crew_weeks": m["crew_weeks"],
            "rank_2027": rank_i,
            "wave_2027": "Wave 1 (2027)" if g in gold_call else "Wave 2 (2028)",
            "s1_golden": _r2(g1[g]),
            "s1_band": bands["step1"][g],
            "s1_direct": _r2(s1_traps["direct_final_lane"][g]),
            "s1_rigorous": _r2(h1[g]),
            "s1_static_ipw": _r2(s1_traps["static_ipw"][g]),
            "s1_ofs": _r2(s1_traps["ofs_pooled_td"][g]),
            "s1_over": _r2(s1_traps["over_no_prio_std"][g]),
            "s1_day0_raw": _r2(s1_traps["calibrated_day0_raw"][g]),
            "s1_ever_prio_share": _r3(d1[g]["ever_prio_share"]),
            "s1_day0_prio_share": _r3(d1[g]["day0_prio_share"]),
            "s1_b_clr_dt": _r3(d1[g]["b_clr_dt"]),
            "s1_b_cut_dt": _r3(d1[g]["b_cut_dt"]),
            "s2_golden": _r2(g2[g]),
            "s2_band": bands["step2"][g],
            "s2_direct": _r2(s2_traps["direct_term_mean"][g]),
            "s2_rigorous": _r2(h2[g]),
            "s2_additive": _r2(s2_traps["additive_lin_comp"][g]),
            "s2_ofs": _r2(s2_traps["ofs_pooled_quad_nocls"][g]),
            "s2_cls_lin": _r2(s2_traps["pooled_cls_lin_only"][g]),
            "s2_over": _r2(s2_traps["over_apply_exp_all"][g]),
            "s2_hist_comp_mean": _r2(d2[g]["hist_comp_mean"]),
            "s2_yr_span": _r2(d2[g]["yr_mean_span"]),
            "s2_plan_comp_2027": float(plan_app[g]["window_compression_2027_pct"]),
            "s3_golden": _r2(g3[g]),
            "s3_band": bands["step3"][g],
            "s3_direct": _r2(s3_traps["direct_own_price"][g]),
            "s3_rigorous": _r2(h3[g]),
            "s3_own_pois": _r2(s3_traps["own_poisson_glm"][g]),
            "s3_ofs": _r2(s3_traps["ofs_pooled_cross"][g]),
            "s3_over": _r2(s3_traps["over_apply_hal_comp"][g]),
            "s3_own_eta": _r3(d3[g]["own_eta"]),
            "s3_cross_eta": _r3(d3[g]["cross_eta"]),
            "comp1_cad_k": _r2(c1),
            "comp2_cad_k": _r2(c2),
            "comp3_cad_k": _r2(c3),
            "total_exposure_cad_k": _r2(gold_tot[g]),
            "total_exact": float(gold_tot[g]),
            "cart_max_dev": _r2(cart_max_dev[g]),
            "margin_to_dev_ratio": _r2(mrg_ratios[g]),
        }

    # Build figures.json
    figures = {
        "task": "task6",
        "architecture": 13,
        "seed": WD.SEED,
        "org": WD.ORG,
        "standard": WD.STANDARD_ID,
        "as_of": WD.AS_OF,
        "w1_cad_k_per_cad_k": WD.W1,
        "w2_cad_k_per_hr": WD.W2,
        "w3_cad_k_per_teu": WD.W3,
        "wave1_cap_crew_weeks": WD.WAVE1_CAP_WEEKS,
        "wave1_crew_weeks_used": wave1_crew_weeks,
        "wave1_crew_weeks_slack": WD.WAVE1_CAP_WEEKS - wave1_crew_weeks,
        "call_answer_list": gold_call,
        "wave1_ordered": wave1_ordered,
        "wave2_ordered": wave2_ordered,
        "golden_gap34_cad_k": _r2(gold_tot[wave1_ordered[-1]] - gold_tot[wave2_ordered[0]]),
        "cartesian_combos": len(s1_keys) * len(s2_keys) * len(s3_keys),
        "cartesian_flips": cart_flips,
        "worst_cartesian_margin": _r2(worst_gap34),
        "nearest_margin_terminal": min_mrg_term,
        "nearest_margin_ratio_maxdev": _r2(mrg_ratios[min_mrg_term]),
        "min_obs_s1_pen": _r2(min(d1[g]["min_pen"] for g in TERMINALS)),
        "min_obs_s2_hrs": _r2(min(d2[g]["min_Y"] for g in TERMINALS)),
        "min_obs_s3_vol": _r2(min(d3[g]["min_vol"] for g in TERMINALS)),
        "cleaning": cleaning,
        "r1_controls": {
            "dwell_clean_rows": cleaning["dwell_clean_rows"],
            "activations_rows": cleaning["activations_rows"],
            "turnaround_clean_rows": cleaning["turnaround_clean_rows"],
            "agreements_rows": cleaning["agreements_rows"],
            "gate_clean_rows": cleaning["gate_clean_rows"],
        },
        "step1_graded": {g: _r2(g1[g]) for g in core.S1_GRADED},
        "step2_graded": {g: _r2(g2[g]) for g in core.S2_GRADED},
        "step3_graded": {g: _r2(g3[g]) for g in core.S3_GRADED},
        "r5_verification": {
            "f1_rmse": falsification["f1_golden"],
            "f2_rmse": falsification["f2_golden"],
            "f3_rmse": falsification["f3_golden"],
        },
        "terminals": terminals_out,
        "bands": bands,
        "variants_s1": {nm: {g: _r2(s1_valid[nm][g]) for g in TERMINALS} for nm in s1_keys},
        "variants_s2": {nm: {g: _r2(s2_valid[nm][g]) for g in TERMINALS} for nm in s2_keys},
        "variants_s3": {nm: {g: _r2(s3_valid[nm][g]) for g in TERMINALS} for nm in s3_keys},
        "routes": routes_out,
        "falsification": falsification,
        "constants": {
            "per_lift_scale": 1000,
            "spells_per_terminal": core.S1_N_SPELLS,
            "tail_compression_cutoff_pct": 10.0,
            "verification_year": 2026,
            "l2_penalty": 0.0001,
            "lbfgs_maxiter": 85,
            "ccw_ps_lo": 0.01,
            "ccw_ps_hi": 0.99,
            "ccw_ipw_cap": 30,
            "fourier_year_days": 365.25,
            "s2_hist_comp_min_pct": round(min(float(np.min(s2_data[g]["agr_comp"])) for g in TERMINALS), 1),
            "s2_hist_comp_max_pct": round(max(float(np.max(s2_data[g]["agr_comp"])) for g in TERMINALS), 1),
            "s2_max_family_spread": round(max(
                max(s2_valid[nm][g] for nm in s2_keys) - min(s2_valid[nm][g] for nm in s2_keys)
                for g in TERMINALS
            ), 2),
        },
    }

    # Build effort.json (aligned 100% with DESIGN_NOTE.md Results chain + Effort test + precedents.json!)
    def _v6_score_for(r_s1, r_s2, r_s3, r_call):
        sc = 10.0 + (15.0 if sorted(r_call) == sorted(gold_call) else 0.0)
        for st_w, graded, vals, b_dict in (
            (25.0, core.S1_GRADED, r_s1, bands["step1"]),
            (25.0, core.S2_GRADED, r_s2, bands["step2"]),
            (25.0, core.S3_GRADED, r_s3, bands["step3"]),
        ):
            hits = sum(1 for g in graded if b_dict[g][0] <= vals[g] <= b_dict[g][1])
            sc += st_w * (hits / len(graded))
        return round(sc, 1)

    v6_scores = {
        "golden": 100.0,
        "S1": _v6_score_for(h1, g2, g3, routes_out["drop_S1"]["wave1"]),
        "S2": _v6_score_for(g1, h2, g3, routes_out["drop_S2"]["wave1"]),
        "S3": _v6_score_for(g1, g2, h3, routes_out["drop_S3"]["wave1"]),
        "S1+S2": _v6_score_for(h1, h2, g3, routes_out["drop_S1_S2"]["wave1"]),
        "S1+S3": _v6_score_for(h1, g2, h3, routes_out["drop_S1_S3"]["wave1"]),
        "S2+S3": _v6_score_for(g1, h2, h3, routes_out["drop_S2_S3"]["wave1"]),
        "reflex": _v6_score_for(h1, h2, h3, routes_out["rigorous"]["wave1"]),
        "rigorous": _v6_score_for(h1, h2, h3, routes_out["rigorous"]["wave1"]),
        "calibrated": _v6_score_for(s1_traps["calibrated_day0_raw"], s2_traps["calibrated_2026_mean"], s3_traps["calibrated_sim_only"], routes_out["calibrated"]["wave1"]),
        "cutoff": _v6_score_for(s1_traps["cutoff_landmark_48"], s2_traps["cutoff_high_comp_only"], s3_traps["cutoff_peak_only"], routes_out["cutoff"]["wave1"]),
        "generous": _v6_score_for(s1_traps["generous"], s2_traps["generous"], s3_traps["generous"], routes_out["generous"]["wave1"]),
        "hedge": _v6_score_for(s1_traps["hedge"], s2_traps["hedge"], s3_traps["hedge"], routes_out["hedge"]["wave1"]),
        "frontier_comb_b": _v6_score_for(s1_traps["static_ipw"], s2_traps["additive_lin_comp"], s3_traps["own_poisson_glm"], routes_out["frontier_comb_b"]["wave1"]),
        "frontier_comb_c": _v6_score_for(s1_traps["ofs_pooled_td"], s2_traps["ofs_pooled_quad_nocls"], s3_traps["ofs_pooled_cross"], routes_out["frontier_comb_c"]["wave1"]),
    }

    # Live perturbation stability checks on the cut pack (every fitted input perturbed by +/-10% and adversarial boundary +/-10%)
    def _pert_call(s1_d, s2_d, s3_d):
        return list(core.wave1_call(core.combine(s1_d, s2_d, s3_d)))

    perturbations = [
        {"input": "Step 1 all terminals +10%", "answer": _pert_call({g: g1[g] * 1.10 for g in TERMINALS}, g2, g3)},
        {"input": "Step 1 all terminals -10%", "answer": _pert_call({g: g1[g] * 0.90 for g in TERMINALS}, g2, g3)},
        {"input": "Step 2 all terminals +10%", "answer": _pert_call(g1, {g: g2[g] * 1.10 for g in TERMINALS}, g3)},
        {"input": "Step 2 all terminals -10%", "answer": _pert_call(g1, {g: g2[g] * 0.90 for g in TERMINALS}, g3)},
        {"input": "Step 3 all terminals +10%", "answer": _pert_call(g1, g2, {g: g3[g] * 1.10 for g in TERMINALS})},
        {"input": "Step 3 all terminals -10%", "answer": _pert_call(g1, g2, {g: g3[g] * 0.90 for g in TERMINALS})},
        {"input": "Adversarial PRU-02 S1 -10% & MTL-06 S1 +10%", "answer": _pert_call({g: g1[g] * (0.90 if g == "PRU-02" else (1.10 if g == "MTL-06" else 1.0)) for g in TERMINALS}, g2, g3)},
        {"input": "Adversarial TOR-05 S2 -10% & MTL-06 S2 +10%", "answer": _pert_call(g1, {g: g2[g] * (0.90 if g == "TOR-05" else (1.10 if g == "MTL-06" else 1.0)) for g in TERMINALS}, g3)},
        {"input": "Adversarial HAL-07 S3 -10% & MTL-06 S3 +10%", "answer": _pert_call(g1, g2, {g: g3[g] * (0.90 if g == "HAL-07" else (1.10 if g == "MTL-06" else 1.0)) for g in TERMINALS})},
    ]
    for p_item in perturbations:
        assert sorted(p_item["answer"]) == sorted(gold_call), f"Perturbation flipped call: {p_item}"

    effort = {
        "task": "task6",
        "architecture": 13,
        "rubric": "v6",
        "v6_scores": v6_scores,
        "steps": {
            "step1": {"title": "2027 Day-0 PRIORITY_LANE residual demurrage and rail-cutoff penalty (CAD k/1k lifts)", "hard": True, "share": 25.0},
            "step2": {"title": "2027 yard crane rehandle-overrun hours per 1,000 lifts under approved compression and mix", "hard": True, "share": 25.0},
            "step3": {"title": "2027 diverted gate TEU volume per 1,000 baseline lifts under approved simultaneous surcharges", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024 to 2026 operational archives and APPROVED_2027 schedule",
                "graded_as": "Step-by-Step only",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSVs, terminal_code_crosswalk.csv, terminal_operating_plan_2027.xlsx",
                "golden": figures["r1_controls"],
                "bands": {k: [v, v] for k, v in figures["r1_controls"].items()},
                "passes": {
                    "quick": {
                        "dwell_clean_rows": cleaning["dwell_raw_rows"],
                        "activations_rows": cleaning["activations_rows"],
                        "turnaround_clean_rows": cleaning["turnaround_raw_rows"],
                        "agreements_rows": cleaning["agreements_rows"],
                        "gate_clean_rows": cleaning["gate_raw_rows"],
                    },
                    "careful": figures["r1_controls"],
                    "thorough": figures["r1_controls"],
                },
            },
            {
                "id": "R2",
                "name": "Step 1 expected 2027 Day-0 PRIORITY_LANE residual penalty (CAD k / 1,000 lifts)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "import_container_dwell_2024_2026.csv, priority_lane_activations_2024_2026.csv",
                "golden": figures["step1_graded"],
                "bands": {g: bands["step1"][g] for g in core.S1_GRADED},
                "precedent": ["L123", "L115"],
                "passes": {
                    "quick": {g: _r2(s1_traps["direct_final_lane"][g]) for g in core.S1_GRADED},
                    "careful": {g: _r2(h1[g]) for g in core.S1_GRADED},
                    "thorough": figures["step1_graded"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 expected 2027 yard crane rehandle-overrun hours per 1,000 lifts",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "yard_turnaround_events_2024_2026.csv, shipper_service_agreements_2024_2026.csv, terminal_operating_plan_2027.xlsx",
                "golden": figures["step2_graded"],
                "bands": {g: bands["step2"][g] for g in core.S2_GRADED},
                "precedent": ["L127", "L45"],
                "passes": {
                    "quick": {g: _r2(s2_traps["direct_term_mean"][g]) for g in core.S2_GRADED},
                    "careful": {g: _r2(h2[g]) for g in core.S2_GRADED},
                    "thorough": figures["step2_graded"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 expected 2027 diverted gate TEU volume per 1,000 baseline lifts",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "terminal_gate_volumes_2024_2026.csv, gate_surcharge_tariffs_2024_2026.csv, terminal_operating_plan_2027.xlsx",
                "golden": figures["step3_graded"],
                "bands": {g: bands["step3"][g] for g in core.S3_GRADED},
                "precedent": ["L118", "L16"],
                "passes": {
                    "quick": {g: _r2(s3_traps["direct_own_price"][g]) for g in core.S3_GRADED},
                    "careful": {g: _r2(h3[g]) for g in core.S3_GRADED},
                    "thorough": figures["step3_graded"],
                },
            },
            {
                "id": "R5",
                "name": "Chronological 2024-2025 -> 2026 observable falsification suite (F1, F2, F3)",
                "graded_as": "Step-by-Step only",
                "figure": "r5_verification",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": figures["r5_verification"],
                "bands": {"f1_rmse": [0.0, 15.0], "f2_rmse": [0.0, 12.0], "f3_rmse": [0.0, 15.0]},
                "precedent": ["L01", "L02"],
                "passes": {
                    "quick": {"f1_rmse": falsification["f1_direct"], "f2_rmse": falsification["f2_direct"], "f3_rmse": falsification["f3_direct_own"]},
                    "careful": {"f1_rmse": falsification["f1_rigorous_tlearner"], "f2_rmse": falsification["f2_rigorous_clsmix"], "f3_rmse": falsification["f3_rigorous_ownquad"]},
                    "thorough": figures["r5_verification"],
                },
            },
            {
                "id": "R6",
                "name": "Final 2027 Wave-1 modernization sequence under 110 crew-week capacity cap",
                "graded_as": "Recommendation",
                "figure": "call_answer_list",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": gold_call,
                "precedent": ["L11", "L32"],
                "passes": {
                    "quick": routes_out["direct"]["wave1"],
                    "careful": routes_out["rigorous"]["wave1"],
                    "thorough": gold_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Historical priority-lane activations occur mid-stay only on containers still in the yard, so static covariate-adjusted models conditioned on final lane suffer two-way immortal-time bias when projecting Day-0 enrollment.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Train-block crane rehandle overruns follow opposite-signed curved shipper-class responses to contract-year window compression stored in a separate agreement register whose historical terminal means sit tightly balanced near +3%.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Gate volume demand across daily windows carries terminal-specific cross-window substitution and dual-turn complementarity that single-window own-price elasticities miss under simultaneous asymmetric 2027 surcharge changes.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": nm, "answer": info["wave1"], **({"golden": True} if nm == "golden" else {})}
            for nm, info in routes_out.items()
            if nm != "draft_2026"
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": gold_call,
            "golden_family": [
                {"name": "Golden (DT-4h Multinom + Per-Class Quad OLS + MV 3x3 Log-Log OLS)", "answer": gold_call},
                {"name": "AG-Cox TD + Per-Class Cubic B-Spline + MV 3x3 Poisson GLM", "answer": list(core.wave1_call(core.combine(s1_valid["ag_cox_td"], s2_valid["cls_bspline_ols"], s3_valid["poisson_glm_3p"])))},
                {"name": "PWE-TD MLE + Agreement-Grain Quad OLS + MV 3x3 Gamma GLM", "answer": list(core.wave1_call(core.combine(s1_valid["pwe_td_mle"], s2_valid["cls_quad_agr"], s3_valid["gamma_glm_3p"])))},
                {"name": "CCW-DR Target Trial + Local-Quad + Slutsky-Symmetric 3x3", "answer": list(core.wave1_call(core.combine(s1_valid["ccw_dr"], s2_valid["cls_local_quad"], s3_valid["sym_cross_3p"])))},
                {"name": "DT-12h + Per-Class Huber + Quarterly-FE 3x3", "answer": list(core.wave1_call(core.combine(s1_valid["dt_logit_12h"], s2_valid["cls_quad_huber"], s3_valid["quarterly_fe_3p"])))},
            ],
            "shortcuts": [
                {"name": "Direct raw defaults (final-lane mean + terminal mean + own-price)", "answer": routes_out["direct"]["wave1"]},
                {"name": "Rigorous standard (T-learner + 2027 mix reweight + own-price quad)", "answer": routes_out["rigorous"]["wave1"]},
                {"name": "Frontier Comb B (static IPW + additive linear + own Poisson GLM)", "answer": routes_out["frontier_comb_b"]["wave1"]},
                {"name": "Frontier Comb C (pooled TD + pooled quad + pooled cross)", "answer": routes_out["frontier_comb_c"]["wave1"]},
            ],
            "perturbations": perturbations,
            "nearest_margin": _r2(worst_gap34),
            "nearest_margin_ratio": _r2(mrg_ratios[min_mrg_term]),
        },
        "factorial": {
            "golden_answer": gold_call,
            "reflex_route": {"answer": routes_out["rigorous"]["wave1"]},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "Per-terminal time-dependent competing-risks hazard Day-0 PRIORITY_LANE counterfactual",
                    "precedent": ["L123", "L115", "L09"],
                    "dropped": {"answer": routes_out["drop_S1"]["wave1"], "results_moved": ["R2"]},
                    "alone": {"answer": routes_out["drop_S2_S3"]["wave1"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "Per-terminal per-shipper-class curved rail-window compression response surface",
                    "precedent": ["L127", "L15", "L09"],
                    "dropped": {"answer": routes_out["drop_S2"]["wave1"], "results_moved": ["R3"]},
                    "alone": {"answer": routes_out["drop_S1_S3"]["wave1"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "Per-terminal multivariate 3x3 cross-price gate-window demand system",
                    "precedent": ["L118", "L16", "L09"],
                    "dropped": {"answer": routes_out["drop_S3"]["wave1"], "results_moved": ["R4"]},
                    "alone": {"answer": routes_out["drop_S1_S2"]["wave1"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "Legacy Q1 2024 yard crosswalk, exact primary-key deduplication, and APPROVED_2027 filter",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    if write_outputs:
        fig_path = os.path.join(HERE, "figures.json")
        eff_path = os.path.join(HERE, "effort.json")
        with open(fig_path, "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(eff_path, "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")
        print(f"Wrote {fig_path} and {eff_path}")
        print(f"Wave 1 ({wave1_crew_weeks}/{WD.WAVE1_CAP_WEEKS} crew-weeks): {wave1_ordered}; gap34={figures['golden_gap34_cad_k']:.2f}k; worst_cart={figures['worst_cartesian_margin']:.2f}k; min_mrg/dev={figures['nearest_margin_ratio_maxdev']:.2f}x ({min_mrg_term})")
    return figures, effort


if __name__ == "__main__":
    compute_all()
