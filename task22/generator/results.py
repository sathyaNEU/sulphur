#!/usr/bin/env python3
"""Read task22/target/ CSVs cleanly, run all golden/variant/shortcut/falsification calculations,
verify exact agreement with core.py, and emit generator/figures.json and generator/effort.json.
"""

import csv
import datetime as dt
import json
import os
import sys
from collections import defaultdict
import numpy as np
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def parse_mixed_date(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def parse_fy_int(label):
    # "FY2023/24" -> 2023
    return int(label.strip()[2:6])


def clean_key(s):
    return s.strip().upper()


def load_target_worlds(target_dir=None):
    """Parse, clean, deduplicate, and conform all raw operational CSVs under target_dir."""
    tdir = os.path.abspath(target_dir) if target_dir else WD.TARGET_DIR
    raw_counts = {}

    # 1. operating_calendar_fy24_fy28.csv
    cal_dates = {}  # (fy, op_week) -> list of 7 dates
    cal_starts = {}
    cal_nweeks = defaultdict(int)
    period_dates_27 = {}
    with open(os.path.join(tdir, WD.FILES["op_cal"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["op_cal_rows"] = len(rows)
    for r in rows:
        fy = parse_fy_int(r["op_year"])
        wk = int(r["op_week"])
        ws = parse_mixed_date(r["week_start_date"])
        cal_dates[(fy, wk)] = [ws + dt.timedelta(days=k) for k in range(7)]
        cal_nweeks[fy] = max(cal_nweeks[fy], wk)
        if wk == 1:
            cal_starts[fy] = ws
    cal_map = {fy: (cal_starts[fy], cal_nweeks[fy]) for fy in sorted(cal_starts)}
    for pi, (pcode, w0) in enumerate(zip(WD.PERIODS, WD.PERIOD_W0)):
        ds = []
        for wk in range(w0, w0 + 4):
            ds.extend(cal_dates[(WD.TARGET_FY, wk)])
        period_dates_27[pcode] = (ds[0], ds[-1], ds)

    # 2. hv_corridor_register.csv
    corr_reg = {}
    with open(os.path.join(tdir, WD.FILES["corridor_reg"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["corridor_reg_rows"] = len(rows)
    ref_d_fy26 = dt.date(2027, 4, 4)
    for r in rows:
        cid = clean_key(r["circuit_id"])
        cd = parse_mixed_date(r["commissioned_date"])
        corr_reg[cid] = {
            "length_km": float(r["length_km"]),
            "rating_mw": float(r["thermal_rating_mw"]),
            "volt_kv": int(r["voltage_kv"]),
            "age_fy26": (ref_d_fy26 - cd).days / 365.25,
            "region_band": r["region_band"].strip(),
            "commissioned_date": cd,
        }
    cids_sorted = sorted(corr_reg.keys())
    cid_to_idx = {cid: i for i, cid in enumerate(cids_sorted)}
    n_c = len(cids_sorted)
    length_km = np.array([corr_reg[c]["length_km"] for c in cids_sorted])
    rating_mw = np.array([corr_reg[c]["rating_mw"] for c in cids_sorted])
    volt_kv = np.array([corr_reg[c]["volt_kv"] for c in cids_sorted])
    age_yr = np.array([corr_reg[c]["age_fy26"] for c in cids_sorted])

    # 3. hv_bus_scada_weekly_fy24_fy27.csv
    scada_seen = {}
    with open(os.path.join(tdir, WD.FILES["scada"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["scada_raw_rows"] = len(rows)
    for r in rows:
        if r["record_status"].strip().upper() != "ACTIVE":
            continue
        fy = parse_fy_int(r["op_year"])
        wk = int(r["op_week"])
        cid = clean_key(r["circuit_id"])
        key = (fy, wk, cid)
        if key not in scada_seen:
            scada_seen[key] = (float(r["bus_load_mw"]), float(r["bus_gen_mw"]))
    raw_counts["scada_clean_rows"] = len(scada_seen)
    scada_by_c = defaultdict(list)
    for (fy, wk, cid), (bl, bg) in scada_seen.items():
        ci = cid_to_idx[cid]
        scada_by_c[ci].append((bl - bg) / rating_mw[ci])
    r_scada = np.array([float(np.mean(scada_by_c[ci])) for ci in range(n_c)])

    # 4. corridor_outages_fy24_fy27.csv
    co_seen = {}
    with open(os.path.join(tdir, WD.FILES["corridor_out"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["corridor_out_raw_rows"] = len(rows)
    p_to_idx = {p: i for i, p in enumerate(WD.PERIODS)}
    for r in rows:
        if r["record_status"].strip().upper() != "ACTIVE":
            continue
        fy = parse_fy_int(r["op_year"])
        pi = p_to_idx[r["period_code"].strip()]
        cid = clean_key(r["circuit_id"])
        key = (fy, pi, cid)
        if key not in co_seen:
            co_seen[key] = (float(r["transfer_shift"]), float(r["thermal_eue_mwh"]))
    raw_counts["corridor_out_clean_rows"] = len(co_seen)
    co_keys = sorted(co_seen.keys(), key=lambda x: (x[0], x[1], cid_to_idx[x[2]]))
    c_p = np.array([cid_to_idx[k[2]] for k in co_keys])
    fy_p = np.array([k[0] for k in co_keys])
    per_p = np.array([k[1] for k in co_keys])
    delta_p = np.array([co_seen[k][0] for k in co_keys])
    y_mwh_p = np.array([co_seen[k][1] for k in co_keys])

    # 5. winter28_corridor_transfer_outlook.csv
    plan_c = {}
    with open(os.path.join(tdir, WD.FILES["corridor_plan"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["corridor_plan_rows"] = len(rows)
    for r in rows:
        pi = p_to_idx[r["period_code"].strip()]
        cid = clean_key(r["circuit_id"])
        plan_c[(pi, cid)] = float(r["transfer_shift"])
    c_28 = np.tile(np.arange(n_c), len(WD.PERIODS))
    per_28 = np.repeat(np.arange(len(WD.PERIODS)), n_c)
    delta_28 = np.array([plan_c[(int(per_28[i]), cids_sorted[int(c_28[i])])] for i in range(len(c_28))])

    w1_cut = {
        "n_c": n_c, "length_km": length_km, "age_yr": age_yr, "volt_kv": volt_kv, "rating_mw": rating_mw,
        "r_scada": r_scada,
        "c_p": c_p, "fy_p": fy_p, "per_p": per_p,
        "len_p": length_km[c_p], "age_p": age_yr[c_p] + (fy_p - 2026), "v_p": volt_kv[c_p],
        "r_p": r_scada[c_p], "delta_p": delta_p, "y_mwh_p": y_mwh_p,
        "c_28": c_28, "per_28": per_28, "age_28": age_yr[c_28] + 1.0, "r_28": r_scada[c_28], "delta_28": delta_28,
    }

    # 6. scotland_met_daily_1997_2027.csv
    met_seen = {}
    with open(os.path.join(tdir, WD.FILES["met_daily"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["met_raw_rows"] = len(rows)
    for r in rows:
        if r["obs_status"].strip().upper() != "VALID":
            continue
        d = parse_mixed_date(r["obs_date"])
        rb = r["region_band"].strip()
        key = (d, rb)
        if key not in met_seen:
            met_seen[key] = (float(r["frost_dd"]), float(r["wind_gust_kt"]))
    raw_counts["met_clean_rows"] = len(met_seen)

    met_by_day = defaultdict(list)
    for (d, rb), (fr, gu) in met_seen.items():
        met_by_day[d].append((fr, gu))
    day_frost = {d: float(np.mean([x[0] for x in v])) for d, v in met_by_day.items()}
    day_gust = {d: float(np.mean([x[1] for x in v])) for d, v in met_by_day.items()}

    # 30-year empirical daily climate normal by calendar (month, day)
    md_f = defaultdict(list)
    md_g = defaultdict(list)
    for d in sorted(day_frost.keys()):
        md_f[(d.month, d.day)].append(day_frost[d])
        md_g[(d.month, d.day)].append(day_gust[d])
    norm_f = {k: float(np.mean(v)) for k, v in md_f.items()}
    norm_g = {k: float(np.mean(v)) for k, v in md_g.items()}

    # 7. noncorridor_outages_weekly_fy24_fy27.csv
    nc_seen = {}
    with open(os.path.join(tdir, WD.FILES["noncorr_out"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["noncorr_raw_rows"] = len(rows)
    rb_to_idx = {rb: i for i, rb in enumerate(WD.REGION_BANDS)}
    for r in rows:
        if r["record_status"].strip().upper() != "ACTIVE":
            continue
        fy = parse_fy_int(r["op_year"])
        wk = int(r["op_week"])
        rb = r["region_band"].strip()
        key = (fy, wk, rb)
        if key not in nc_seen:
            nc_seen[key] = float(r["forced_outage_mwh"])
    raw_counts["noncorr_clean_rows"] = len(nc_seen)

    hist_weeks = []
    for fy in WD.HIST_FYS:
        _, nw = cal_map[fy]
        for wk in range(1, nw + 1):
            ds = cal_dates[(fy, wk)]
            band_y = np.array([nc_seen[(fy, wk, rb)] for rb in WD.REGION_BANDS])
            fw = float(sum(day_frost[d] for d in ds))
            gw = float(sum(day_gust[d] for d in ds))
            hw = float(sum(1 for d in ds if core._s2_is_uk_scot_holiday(d)))
            hist_weeks.append({
                "fy": fy, "w": wk, "dates": ds,
                "frost_w": fw, "gust_w": gw, "hol_w": hw,
                "y_sys": float(np.sum(band_y)), "band_y": band_y,
            })

    target_blocks = []
    for pcode, w0 in zip(WD.PERIODS, WD.PERIOD_W0):
        _, _, ds = period_dates_27[pcode]
        fb = float(sum(norm_f[(d.month, d.day)] for d in ds))
        gb = float(sum(norm_g[(d.month, d.day)] for d in ds))
        hb = float(sum(1 for d in ds if core._s2_is_uk_scot_holiday(d)))
        target_blocks.append({"dates": ds, "w0": w0, "frost": fb, "gust": gb, "hol": hb})

    w2_cut = {
        "cal": cal_map,
        "hist_weeks": hist_weeks,
        "target_blocks": target_blocks,
        "norm_f": norm_f,
        "norm_g": norm_g,
        "day_frost": day_frost,
        "day_gust": day_gust,
    }

    # 8. bsp_register.csv
    bsp_reg = {}
    with open(os.path.join(tdir, WD.FILES["bsp_reg"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["bsp_reg_rows"] = len(rows)
    for r in rows:
        bid = clean_key(r["bsp_id"])
        bsp_reg[bid] = {
            "bsp_name": r["bsp_name"].strip(),
            "region_band": r["region_band"].strip(),
            "rated_load_mw": float(r["rated_load_mw"]),
            "bus_weakness_idx": float(r["bus_weakness_idx"]),
            "base_winter_fault_rate": float(r["base_winter_fault_rate"]),
        }
    bids_sorted = sorted(bsp_reg.keys())
    bid_to_idx = {b: i for i, b in enumerate(bids_sorted)}
    n_b = len(bids_sorted)
    bsp_load_mw = np.array([bsp_reg[b]["rated_load_mw"] for b in bids_sorted])
    bsp_weakness = np.array([bsp_reg[b]["bus_weakness_idx"] for b in bids_sorted])
    bsp_base_faults = np.array([bsp_reg[b]["base_winter_fault_rate"] for b in bids_sorted])

    # 9. dno_embedded_cogen_register.csv
    cg_reg = {}
    rl_to_idx = {nm: i for i, nm in enumerate(WD.RELAY_CLASSES)}
    with open(os.path.join(tdir, WD.FILES["cogen_reg"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["cogen_reg_rows"] = len(rows)
    for r in rows:
        gid = clean_key(r["cogen_id"])
        cg_reg[gid] = {
            "bsp_id": clean_key(r["bsp_id"]),
            "relay_idx": rl_to_idx[r["relay_class"].strip()],
            "rated_mw": float(r["rated_mw"]),
        }
    gids_sorted = sorted(cg_reg.keys())
    gid_to_idx = {g: i for i, g in enumerate(gids_sorted)}
    g_bsp = np.array([bid_to_idx[cg_reg[g]["bsp_id"]] for g in gids_sorted])
    g_relay = np.array([cg_reg[g]["relay_idx"] for g in gids_sorted])
    g_mw = np.array([cg_reg[g]["rated_mw"] for g in gids_sorted])

    # 10. bsp_soft_transfer_pilot_2024_2025.csv
    pil_seen = {}
    with open(os.path.join(tdir, WD.FILES["bsp_pilot"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["bsp_pilot_raw_rows"] = len(rows)
    for r in rows:
        if r["record_status"].strip().upper() != "COMPLETE":
            continue
        tid = clean_key(r["trial_id"])
        if tid not in pil_seen:
            pil_seen[tid] = (
                bid_to_idx[clean_key(r["bsp_id"])],
                1 if r["switching_arm"].strip().upper() == "ALS_FR" else 0,
                float(r["load_factor"]),
                float(r["bypass_sag_pu"]),
                float(r["bsp_eue_mwh"]),
                parse_mixed_date(r["trial_date"]),
            )
    raw_counts["bsp_pilot_clean_rows"] = len(pil_seen)
    p_vals = [pil_seen[k] for k in sorted(pil_seen.keys())]
    pil_bsp = np.array([v[0] for v in p_vals])
    pil_arm = np.array([v[1] for v in p_vals])
    pil_load_fac = np.array([v[2] for v in p_vals])
    pil_sag = np.array([v[3] for v in p_vals])
    pil_eue_mwh = np.array([v[4] for v in p_vals])
    pil_date = [v[5] for v in p_vals]

    # 11. bsp_live_winter_faults_fy24_fy27.csv
    lf_seen = {}
    with open(os.path.join(tdir, WD.FILES["bsp_live"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["bsp_live_raw_rows"] = len(rows)
    for r in rows:
        if r["record_status"].strip().upper() != "ACTIVE":
            continue
        fid = clean_key(r["fault_id"])
        if fid not in lf_seen:
            lf_seen[fid] = (
                bid_to_idx[clean_key(r["bsp_id"])],
                parse_fy_int(r["op_year"]),
                p_to_idx[r["period_code"].strip()],
                1 if r["switching_mode"].strip().upper() == "AUTO_RECLOSE" else 0,
                float(r["wind_share"]),
                float(r["chp_load_factor"]),
                float(r["voltage_sag_pu"]),
                float(r["bsp_eue_mwh"]),
            )
    raw_counts["bsp_live_clean_rows"] = len(lf_seen)
    fids_sorted = sorted(lf_seen.keys())
    fid_to_idx = {f: i for i, f in enumerate(fids_sorted)}
    lf_vals = [lf_seen[f] for f in fids_sorted]
    lf_bsp = np.array([v[0] for v in lf_vals])
    lf_fy = np.array([v[1] for v in lf_vals])
    lf_per = np.array([v[2] for v in lf_vals])
    lf_auto = np.array([v[3] for v in lf_vals])
    lf_wind = np.array([v[4] for v in lf_vals])
    lf_chp = np.array([v[5] for v in lf_vals])
    lf_sag = np.array([v[6] for v in lf_vals])
    lf_bsp_mwh = np.array([v[7] for v in lf_vals])

    # 12. dno_embedded_cogen_fault_log_fy24_fy27.csv
    cg_seen = {}
    with open(os.path.join(tdir, WD.FILES["cogen_log"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["cogen_log_raw_rows"] = len(rows)
    for r in rows:
        if r["record_status"].strip().upper() != "ACTIVE":
            continue
        fid = clean_key(r["fault_id"])
        if fid not in fid_to_idx:
            continue
        gid = clean_key(r["cogen_id"])
        key = (fid, gid)
        if key not in cg_seen:
            cg_seen[key] = (int(r["relay_tripped"]), float(r["restart_outage_mwh"]))
    raw_counts["cogen_log_clean_rows"] = len(cg_seen)
    cg_keys = sorted(cg_seen.keys(), key=lambda x: (fid_to_idx[x[0]], gid_to_idx[x[1]]))
    cg_fault_idx = np.array([fid_to_idx[k[0]] for k in cg_keys])
    cg_id = np.array([gid_to_idx[k[1]] for k in cg_keys])
    cg_bsp = g_bsp[cg_id]
    cg_relay = g_relay[cg_id]
    cg_mw = g_mw[cg_id]
    cg_trip = np.array([cg_seen[k][0] for k in cg_keys])
    cg_mwh = np.array([cg_seen[k][1] for k in cg_keys])

    # 13. winter28_bsp_operating_outlook.csv
    faults_28 = np.zeros((len(WD.PERIODS), n_b))
    load_fac_28 = np.zeros(len(WD.PERIODS))
    wind_28 = np.zeros(len(WD.PERIODS))
    chp_28 = np.zeros(len(WD.PERIODS))
    with open(os.path.join(tdir, WD.FILES["bsp_plan"]), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    raw_counts["bsp_plan_rows"] = len(rows)
    for r in rows:
        pi = p_to_idx[r["period_code"].strip()]
        bi = bid_to_idx[clean_key(r["bsp_id"])]
        faults_28[pi, bi] = float(r["expected_faults"])
        load_fac_28[pi] = float(r["load_factor"])
        wind_28[pi] = float(r["wind_share"])
        chp_28[pi] = float(r["chp_load_factor"])

    w3_cut = {
        "n_b": n_b, "bsp_load_mw": bsp_load_mw, "bsp_weakness": bsp_weakness, "bsp_base_faults": bsp_base_faults,
        "g_bsp": g_bsp, "g_relay": g_relay, "g_mw": g_mw,
        "pil_bsp": pil_bsp, "pil_arm": pil_arm, "pil_load_fac": pil_load_fac, "pil_sag": pil_sag, "pil_eue_mwh": pil_eue_mwh, "pil_date": pil_date,
        "lf_bsp": lf_bsp, "lf_fy": lf_fy, "lf_per": lf_per, "lf_auto": lf_auto,
        "lf_wind": lf_wind, "lf_chp": lf_chp, "lf_sag": lf_sag, "lf_bsp_mwh": lf_bsp_mwh,
        "cg_fault_idx": cg_fault_idx, "cg_id": cg_id, "cg_bsp": cg_bsp, "cg_relay": cg_relay,
        "cg_mw": cg_mw, "cg_trip": cg_trip, "cg_mwh": cg_mwh,
        "faults_28": faults_28, "load_fac_28": load_fac_28, "wind_28": wind_28, "chp_28": chp_28,
    }

    return w1_cut, w2_cut, w3_cut, raw_counts, period_dates_27


def _schedule_list(net_vec):
    return [WD.PERIODS[i] for i in range(len(WD.PERIODS)) if net_vec[i] >= WD.CALLOFF_FEE_M]


def _make_band(g_val, fam_vals):
    lo_f = float(min(list(fam_vals) + [g_val]))
    hi_f = float(max(list(fam_vals) + [g_val]))
    w_f = hi_f - lo_f
    lo = min(lo_f - 0.25 * w_f, g_val * 0.969)
    hi = max(hi_f + 0.25 * w_f, g_val * 1.031)
    return [round(lo, 3), round(hi, 3)]


def compute_all_results(target_dir=None, write_files=True):
    w1, w2, w3, raw_counts, period_dates_27 = load_target_worlds(target_dir)

    # Core reference verification (zero drift allowed!)
    ref_spec = core.build_all(seed=WD.SEED, verbose=False)
    ref_g1 = np.array([f["golden"] for f in ref_spec["figures"][0:5]])
    ref_g2 = np.array([f["golden"] for f in ref_spec["figures"][5:10]])
    ref_g3 = np.array([f["golden"] for f in ref_spec["figures"][10:15]])

    g1 = core.s1_fit(w1, model="log_ols", feature="r_x_delta")
    g2 = core.s2_fit(w2, basis="fourier", K=16, ridge=12.0, model="ridge")
    g3 = core.s3_fit(w3, bsp_mode="log_ols", cg_mode="two_stage", trip_link="logit", rst_mode="log_ols")

    assert np.max(np.abs(g1 - ref_g1)) < 5e-4, f"E1 drifted from core.py: {g1} vs {ref_g1}"
    assert np.max(np.abs(g2 - ref_g2)) < 5e-4, f"E2 drifted from core.py: {g2} vs {ref_g2}"
    assert np.max(np.abs(g3 - ref_g3)) < 5e-4, f"E3 drifted from core.py: {g3} vs {ref_g3}"

    # 14 variants per step (15 total per step -> 15^3 = 3,375 Cartesian combinations!)
    v1_specs = [
        ("v01_wls",          dict(model="log_wls",     feature="r_x_delta")),
        ("v02_huber",        dict(model="huber",       feature="r_x_delta")),
        ("v03_ridge",        dict(model="ridge",       feature="r_x_delta")),
        ("v04_gamma_glm",    dict(model="gamma_glm",   feature="r_x_delta")),
        ("v05_poisson_glm",  dict(model="poisson_glm", feature="r_x_delta")),
        ("v06_u_sq",         dict(model="log_ols",     feature="u_sq")),
        ("v07_regime_sign",  dict(model="log_ols",     feature="regime_sign")),
        ("v08_abs_u_diff",   dict(model="log_ols",     feature="abs_u_diff")),
        ("v09_fy_fe",        dict(model="log_ols",     feature="r_x_delta", fy_fe=True)),
        ("v10_per_slope",    dict(model="log_ols",     feature="r_x_delta", per_slope=True)),
        ("v11_no_quad",      dict(model="log_ols",     feature="r_x_delta", quad_delta=False)),
        ("v12_win_fy24",     dict(model="log_ols",     feature="r_x_delta", start_fy=2024)),
        ("v13_win_fy25",     dict(model="log_ols",     feature="r_x_delta", start_fy=2025)),
        ("v14_gamma_usq",    dict(model="gamma_glm",   feature="u_sq")),
    ]
    v2_specs = [
        ("v01_fourier_14",   dict(basis="fourier", K=14, ridge=10.0, model="ridge")),
        ("v02_fourier_18",   dict(basis="fourier", K=18, ridge=14.0, model="ridge")),
        ("v03_fourier_20",   dict(basis="fourier", K=20, ridge=16.0, model="ridge")),
        ("v04_fourier_22",   dict(basis="fourier", K=22, ridge=20.0, model="ridge")),
        ("v05_ridge_lo",     dict(basis="fourier", K=16, ridge=4.0,  model="ridge")),
        ("v06_ridge_hi",     dict(basis="fourier", K=16, ridge=30.0, model="ridge")),
        ("v07_bspline_48",   dict(basis="bspline", K=48, ridge=3.5,  model="ridge")),
        ("v08_bspline_52",   dict(basis="bspline", K=52, ridge=4.0,  model="ridge")),
        ("v09_bspline_60",   dict(basis="bspline", K=60, ridge=5.5,  model="ridge")),
        ("v10_wls",          dict(basis="fourier", K=16, ridge=12.0, model="wls")),
        ("v11_huber",        dict(basis="fourier", K=16, ridge=12.0, model="huber")),
        ("v12_gamma_id",     dict(basis="fourier", K=16, ridge=12.0, model="gamma_id")),
        ("v13_per_band_wls", dict(basis="fourier", K=16, ridge=12.0, model="wls", per_band=True)),
        ("v14_fy_fe_hol",    dict(basis="fourier", K=16, ridge=12.0, model="ridge", fy_fe=True, include_hol=True)),
    ]
    v3_specs = [
        ("v01_bsp_fe",       dict(bsp_mode="bsp_fe",    cg_mode="two_stage",    trip_link="logit")),
        ("v02_bsp_ols_lin",  dict(bsp_mode="ols_lin",   cg_mode="two_stage",    trip_link="logit")),
        ("v03_bsp_gamma",    dict(bsp_mode="gamma_glm", cg_mode="two_stage",    trip_link="logit")),
        ("v04_probit",       dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="probit")),
        ("v05_cloglog",      dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="cloglog")),
        ("v06_reduced_lgt",  dict(bsp_mode="log_ols",   cg_mode="reduced_form", trip_link="logit")),
        ("v07_reduced_prb",  dict(bsp_mode="log_ols",   cg_mode="reduced_form", trip_link="probit")),
        ("v08_quad_sag",     dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", quad_sag=True)),
        ("v09_per_rl_slp",   dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", per_relay_slope=True)),
        ("v10_rst_ols",      dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", rst_mode="ols")),
        ("v11_rst_emp",      dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", rst_mode="per_relay_smear")),
        ("v12_fy_fe",        dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", fy_fe=True)),
        ("v13_win_fy24",     dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", start_fy=2024)),
        ("v14_win_fy25",     dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", start_fy=2025)),
    ]

    v1_map = {nm: core.s1_fit(w1, **kw) for nm, kw in v1_specs}
    v2_map = {nm: core.s2_fit(w2, **kw) for nm, kw in v2_specs}
    v3_map = {nm: core.s3_fit(w3, **kw) for nm, kw in v3_specs}

    f1 = list(v1_map.values())
    f2 = list(v2_map.values())
    f3 = list(v3_map.values())
    f1_arr = np.vstack([g1] + f1)
    f2_arr = np.vstack([g2] + f2)
    f3_arr = np.vstack([g3] + f3)

    g_net = g1 + g2 - g3
    g_sched = _schedule_list(g_net)
    assert g_sched == ["P08_Nov", "P10_Jan", "P12_Mar"], f"Call changed: {g_sched}"

    # Full 3,375 Cartesian battery check
    cart_flips = 0
    min_cart_margin = 1e9
    for a in f1_arr:
        for b in f2_arr:
            for c in f3_arr:
                nv = a + b - c
                if _schedule_list(nv) != g_sched:
                    cart_flips += 1
                min_cart_margin = min(min_cart_margin, float(np.min(np.abs(nv - WD.CALLOFF_FEE_M))))
    assert cart_flips == 0, f"Cartesian flips: {cart_flips}"

    cart_min = f1_arr.min(axis=0) + f2_arr.min(axis=0) - f3_arr.max(axis=0)
    cart_max = f1_arr.max(axis=0) + f2_arr.max(axis=0) - f3_arr.min(axis=0)
    mem_fam = [f1[i] + f2[i] - f3[i] for i in range(14)] + [cart_max, cart_min]
    f1_fam16 = f1 + [f1_arr.max(axis=0), f1_arr.min(axis=0)]
    f2_fam16 = f2 + [f2_arr.max(axis=0), f2_arr.min(axis=0)]
    f3_fam16 = f3 + [f3_arr.min(axis=0), f3_arr.max(axis=0)]

    bands_e1 = {WD.PERIODS[i]: _make_band(g1[i], [v[i] for v in f1_fam16]) for i in range(5)}
    bands_e2 = {WD.PERIODS[i]: _make_band(g2[i], [v[i] for v in f2_fam16]) for i in range(5)}
    bands_e3 = {WD.PERIODS[i]: _make_band(g3[i], [v[i] for v in f3_fam16]) for i in range(5)}

    r1 = core.s1_routes(w1)
    r2 = core.s2_routes(w2)
    r3 = core.s3_routes(w3)

    fal1 = core.s1_falsification(w1)
    fal2 = core.s2_falsification(w2)
    fal3 = core.s3_falsification(w3)

    # Extra diagnostics directly from cut CSVs for workbook & submission writeup
    # Step 1 diagnostics + exact F1 on all |transfer_shift| >= 0.10 (n = 1,164)
    imp_mask = w1["r_scada"] > 0
    exp_mask = w1["r_scada"] < 0
    n_imp = int(np.sum(imp_mask))
    n_exp = int(np.sum(exp_mask))
    ly1 = np.log(w1["y_mwh_p"])
    Xp1 = np.hstack([
        np.eye(5)[w1["per_p"]],
        np.log(w1["len_p"] / 45.0)[:, None],
        (w1["age_p"] / 20.0)[:, None],
        (w1["v_p"] == 275).astype(float)[:, None],
        (w1["v_p"] == 400).astype(float)[:, None],
        np.abs(w1["r_p"])[:, None],
        (w1["r_p"] * w1["delta_p"])[:, None],
        w1["delta_p"][:, None],
        (w1["delta_p"] ** 2)[:, None],
    ])
    b1_gold = np.linalg.lstsq(Xp1, ly1, rcond=None)[0]
    s1_smear = float(np.mean(np.exp(ly1 - Xp1 @ b1_gold)))
    s1_kappa_hat = float(b1_gold[10])

    # Exact F1 out-of-time contrast on FY2025/26-FY2026/27 |transfer_shift| >= 0.10 (no extra |r*delta| > 0.06 filter)
    tr1 = w1["fy_p"] <= 2024
    te1_all = w1["fy_p"] >= 2025
    te1 = te1_all & (np.abs(w1["delta_p"]) >= 0.10)
    pos1 = (w1["r_p"][te1] * w1["delta_p"][te1]) > 0.0
    neg1 = (w1["r_p"][te1] * w1["delta_p"][te1]) < 0.0
    f1_n_te = int(np.sum(te1))
    f1_n_stress = int(np.sum(pos1))
    f1_n_relieve = int(np.sum(neg1))

    def _X1_diag(mask, mode):
        if mode == "fe":
            return np.hstack([
                np.eye(w1["n_c"])[w1["c_p"][mask]],
                np.eye(5)[w1["per_p"][mask]][:, 1:],
                (w1["age_p"][mask] / 20.0)[:, None],
                np.abs(w1["delta_p"][mask])[:, None],
                w1["delta_p"][mask][:, None],
                (w1["delta_p"][mask] ** 2)[:, None],
            ])
        cols = [
            np.eye(5)[w1["per_p"][mask]],
            np.log(w1["len_p"][mask] / 45.0)[:, None],
            (w1["age_p"][mask] / 20.0)[:, None],
            (w1["v_p"][mask] == 275).astype(float)[:, None],
            (w1["v_p"][mask] == 400).astype(float)[:, None],
        ]
        if mode == "gold":
            cols.append(np.abs(w1["r_p"][mask])[:, None])
            cols.append((w1["r_p"][mask] * w1["delta_p"][mask])[:, None])
        else:
            cols.append(np.abs(w1["delta_p"][mask])[:, None])
        cols.append(w1["delta_p"][mask][:, None])
        cols.append((w1["delta_p"][mask] ** 2)[:, None])
        return np.hstack(cols)

    b1_tr_gold = np.linalg.lstsq(_X1_diag(tr1, "gold"), ly1[tr1], rcond=None)[0]
    b1_tr_fe = np.linalg.lstsq(_X1_diag(tr1, "fe"), ly1[tr1], rcond=None)[0]
    b1_tr_phys = np.linalg.lstsq(_X1_diag(tr1, "phys"), ly1[tr1], rcond=None)[0]
    p1_te_gold = _X1_diag(te1, "gold") @ b1_tr_gold
    p1_te_fe = _X1_diag(te1, "fe") @ b1_tr_fe
    p1_te_phys = _X1_diag(te1, "phys") @ b1_tr_phys
    f1_obs_gap = float(np.mean(ly1[te1][pos1]) - np.mean(ly1[te1][neg1]))
    f1_gold_gap = float(np.mean(p1_te_gold[pos1]) - np.mean(p1_te_gold[neg1]))
    f1_fe_gap = float(np.mean(p1_te_fe[pos1]) - np.mean(p1_te_fe[neg1]))
    f1_phys_gap = float(np.mean(p1_te_phys[pos1]) - np.mean(p1_te_phys[neg1]))
    f1_gold_err = abs(f1_gold_gap - f1_obs_gap)
    f1_fe_err = abs(f1_fe_gap - f1_obs_gap)
    f1_phys_err = abs(f1_phys_gap - f1_obs_gap)
    f1_oot_rmse_gold = float(np.sqrt(np.mean((ly1[te1_all] - _X1_diag(te1_all, "gold") @ b1_tr_gold) ** 2)))
    f1_oot_rmse_fe = float(np.sqrt(np.mean((ly1[te1_all] - _X1_diag(te1_all, "fe") @ b1_tr_fe) ** 2)))

    # Full-sample flow-blind circuit FE panel (df-adjusted exp(s^2/2) vs Duan smearing)
    X1_fe_all = _X1_diag(np.ones(len(ly1), dtype=bool), "fe")
    b1_fe_all = np.linalg.lstsq(X1_fe_all, ly1, rcond=None)[0]
    res1_fe = ly1 - X1_fe_all @ b1_fe_all
    s2_1_fe = float(np.sum(res1_fe ** 2) / (len(ly1) - X1_fe_all.shape[1]))
    duan_1_fe = float(np.mean(np.exp(res1_fe)))
    X1_fe_28 = np.hstack([
        np.eye(w1["n_c"])[w1["c_28"]],
        np.eye(5)[w1["per_28"]][:, 1:],
        (w1["age_28"] / 20.0)[:, None],
        np.abs(w1["delta_28"])[:, None],
        w1["delta_28"][:, None],
        (w1["delta_28"] ** 2)[:, None],
    ])
    s1_circuit_fe_mse = np.array([
        np.sum(np.exp(X1_fe_28[w1["per_28"] == pi] @ b1_fe_all) * np.exp(0.5 * s2_1_fe)) * WD.VOLL_M_PER_MWH
        for pi in range(5)
    ])
    s1_circuit_fe_duan = np.array([
        np.sum(np.exp(X1_fe_28[w1["per_28"] == pi] @ b1_fe_all) * duan_1_fe) * WD.VOLL_M_PER_MWH
        for pi in range(5)
    ])

    # Step 2 diagnostics (op-week FE in-sample R^2 + daily Fourier fitted curve + exact calendar shift means)
    rows52 = [r for r in w2["hist_weeks"] if r["w"] <= 52]
    X_ow = np.array([np.concatenate([np.eye(52)[r["w"] - 1], [r["frost_w"], r["gust_w"]]]) for r in rows52])
    y_ow = np.array([r["y_sys"] for r in rows52])
    b_ow = np.linalg.lstsq(X_ow, y_ow, rcond=None)[0]
    r2_opweek = float(1.0 - np.sum((y_ow - X_ow @ b_ow) ** 2) / np.sum((y_ow - np.mean(y_ow)) ** 2))

    st27_d, _ = w2["cal"][WD.TARGET_FY]
    shifts_w31_48, shifts_w31_50 = [], []
    for fy_h in WD.HIST_FYS:
        st_h, _ = w2["cal"][fy_h]
        for wk_h in range(31, 51):
            d_h = st_h + dt.timedelta(days=7 * (wk_h - 1))
            d_27 = st27_d + dt.timedelta(days=7 * (wk_h - 1))
            d_h_al = dt.date(d_h.year + (WD.TARGET_FY - fy_h), d_h.month, d_h.day)
            sh_d = (d_h_al - d_27).days
            shifts_w31_50.append(sh_d)
            if wk_h <= 48:
                shifts_w31_48.append(sh_d)
    s2_shift_mean_w31_48 = float(np.mean(shifts_w31_48))
    s2_shift_mean_w31_50 = float(np.mean(shifts_w31_50))

    # Fit Step 2 golden coefficients to extract daily profile and weather slopes
    X2 = np.array([
        np.concatenate([np.sum([core._s2_day_basis(d, "fourier", 16) for d in r["dates"]], axis=0),
                        [r["frost_w"], r["gust_w"]]])
        for r in w2["hist_weeks"]
    ])
    Xt2 = np.array([
        np.concatenate([np.sum([core._s2_day_basis(d, "fourier", 16) for d in tb["dates"]], axis=0),
                        [tb["frost"], tb["gust"]]])
        for tb in w2["target_blocks"]
    ])
    y2 = np.array([r["y_sys"] for r in w2["hist_weeks"]])
    reg2 = np.zeros((X2.shape[1], X2.shape[1]))
    reg2_2pik52 = np.zeros((X2.shape[1], X2.shape[1]))
    for k in range(1, 17):
        pen = 12.0 * ((k / 10.0) ** 2)
        reg2[1 + 2 * (k - 1), 1 + 2 * (k - 1)] = pen
        reg2[2 + 2 * (k - 1), 2 + 2 * (k - 1)] = pen
        pen_alt = 12.0 * ((2.0 * np.pi * k / 52.0) ** 2)
        reg2_2pik52[1 + 2 * (k - 1), 1 + 2 * (k - 1)] = pen_alt
        reg2_2pik52[2 + 2 * (k - 1), 2 + 2 * (k - 1)] = pen_alt
    b2_gold = np.linalg.solve(X2.T @ X2 + reg2, X2.T @ y2)
    b2_alt = np.linalg.solve(X2.T @ X2 + reg2_2pik52, X2.T @ y2)
    g2_2pik52 = np.clip(Xt2 @ b2_alt, 0.0, None) * WD.VOLL_M_PER_MWH
    s2_2pik52_max_diff = float(np.max(np.abs(g2_2pik52 - g2)))
    s2_beta_frost_hat = float(b2_gold[-2])
    s2_beta_gust_hat = float(b2_gold[-1])

    # Daily profile across the 140 Winter 2027/28 days (for workbook chart!)
    winter_daily_profile = []
    for pcode in WD.PERIODS:
        _, _, ds = period_dates_27[pcode]
        for d in ds:
            phi = core._s2_day_basis(d, "fourier", 16)
            base_mwh = float(phi @ b2_gold[:-2])
            nf = w2["norm_f"][(d.month, d.day)]
            ng = w2["norm_g"][(d.month, d.day)]
            tot_mwh = max(0.0, base_mwh + s2_beta_frost_hat * nf + s2_beta_gust_hat * ng)
            winter_daily_profile.append({
                "date": d.isoformat(),
                "period": pcode,
                "base_mwh_day": round(base_mwh, 3),
                "weather_mwh_day": round(s2_beta_frost_hat * nf + s2_beta_gust_hat * ng, 3),
                "total_mwh_day": round(tot_mwh, 3),
                "voll_gbp_m_day": round(tot_mwh * WD.VOLL_M_PER_MWH, 4),
            })

    # Step 3 diagnostics: gross BSP relief vs incremental DNO co-generator cascade offset
    s3_gross_bsp = r3["rigorous"]  # log-OLS BSP pilot relief (same Stage 1 as golden!)
    s3_cogen_offset = s3_gross_bsp - g3
    pil_sag_max = float(np.max(w3["pil_sag"]))
    l_mw = np.log(w3["bsp_load_mw"][w3["pil_bsp"]] * w3["pil_load_fac"])
    ly3_pil = np.log(w3["pil_eue_mwh"])
    Xp3 = np.column_stack([np.ones(len(l_mw)), l_mw, w3["pil_arm"]])
    bp3 = np.linalg.lstsq(Xp3, ly3_pil, rcond=None)[0]
    s3_pil_duan = float(np.mean(np.exp(ly3_pil - Xp3 @ bp3)))
    bsp_als_reduction_pct = float((1.0 - np.exp(bp3[2])) * 100.0)

    # Pilot log(load_factor) t-statistic and Jan-Mar 2025 held-out load_factor validation
    Xp3_sep = np.column_stack([
        np.ones(len(l_mw)),
        np.log(w3["bsp_load_mw"][w3["pil_bsp"]]),
        np.log(w3["pil_load_fac"]),
        w3["pil_arm"],
    ])
    bp3_sep = np.linalg.lstsq(Xp3_sep, ly3_pil, rcond=None)[0]
    res3_sep = ly3_pil - Xp3_sep @ bp3_sep
    s2_3_sep = float(np.sum(res3_sep ** 2) / (len(ly3_pil) - Xp3_sep.shape[1]))
    se3_sep = np.sqrt(np.diag(s2_3_sep * np.linalg.inv(Xp3_sep.T @ Xp3_sep)))
    s3_pil_lf_t = float(bp3_sep[2] / se3_sep[2])

    tr_pil = np.array([d < dt.date(2025, 1, 1) for d in w3["pil_date"]])
    te_pil = ~tr_pil
    Xp3_nolf = np.column_stack([np.ones(len(l_mw)), np.log(w3["bsp_load_mw"][w3["pil_bsp"]]), w3["pil_arm"]])
    b_pil_with = np.linalg.lstsq(Xp3[tr_pil], ly3_pil[tr_pil], rcond=None)[0]
    b_pil_sep_tr = np.linalg.lstsq(Xp3_sep[tr_pil], ly3_pil[tr_pil], rcond=None)[0]
    b_pil_nolf_tr = np.linalg.lstsq(Xp3_nolf[tr_pil], ly3_pil[tr_pil], rcond=None)[0]
    pil_oot_rmse_with = float(np.sqrt(np.mean((ly3_pil[te_pil] - (Xp3 @ b_pil_with)[te_pil]) ** 2)))
    pil_oot_rmse_nolf = float(np.sqrt(np.mean((ly3_pil[te_pil] - (Xp3_nolf @ b_pil_nolf_tr)[te_pil]) ** 2)))
    hi_lf = te_pil & (w3["pil_load_fac"] >= 1.00)
    lo_lf = te_pil & (w3["pil_load_fac"] <= 0.85)
    pil_lf_c_obs = float(np.mean(ly3_pil[hi_lf]) - np.mean(ly3_pil[lo_lf]))
    pil_lf_c_with = float(np.mean((Xp3_sep @ b_pil_sep_tr)[hi_lf]) - np.mean((Xp3_sep @ b_pil_sep_tr)[lo_lf]))
    pil_lf_c_nolf = float(np.mean((Xp3_nolf @ b_pil_nolf_tr)[hi_lf]) - np.mean((Xp3_nolf @ b_pil_nolf_tr)[lo_lf]))
    pil_lf_c_ratio = abs(pil_lf_c_nolf - pil_lf_c_obs) / abs(pil_lf_c_with - pil_lf_c_obs)

    # Live baseline with pilot load_factor scaling (confirms honoring load_factor lands inside all E3 bands)
    Xl3 = np.column_stack([np.ones(len(w3["lf_auto"])), np.log(w3["bsp_load_mw"][w3["lf_bsp"]]), w3["lf_auto"]])
    lyl3 = np.log(w3["lf_bsp_mwh"])
    bl3 = np.linalg.lstsq(Xl3, lyl3, rcond=None)[0]
    sml3 = float(np.mean(np.exp(lyl3 - Xl3 @ bl3)))
    e3_live_plus_lf = np.zeros(5)
    for pi in range(5):
        lrm = np.log(w3["bsp_load_mw"])
        rb_live = float(np.sum(w3["faults_28"][pi] * (
            np.exp(bl3[0] + bl3[1] * lrm) * sml3 - np.exp(bl3[0] + bl3[1] * lrm + bl3[2]) * sml3
        ))) * WD.VOLL_M_PER_MWH
        e3_live_plus_lf[pi] = rb_live * ((w3["load_fac_28"][pi] / 0.95) ** float(bp3_sep[2])) - s3_cogen_offset[pi]

    Xs3 = np.column_stack([np.ones(len(w3["lf_auto"])), w3["lf_auto"], w3["lf_wind"], w3["bsp_weakness"][w3["lf_bsp"]]])
    bs3 = np.linalg.lstsq(Xs3, w3["lf_sag"], rcond=None)[0]
    sig_s3 = float(np.std(w3["lf_sag"] - Xs3 @ bs3))

    Xt3 = np.hstack([np.eye(3)[w3["cg_relay"]], w3["lf_sag"][w3["cg_fault_idx"]][:, None]])
    bt3 = core._fit_bin_glm(Xt3, w3["cg_trip"].astype(float), link="logit", l2=1e-3)
    bt3_mle = core._fit_bin_glm(Xt3, w3["cg_trip"].astype(float), link="logit", l2=0.0)
    t_pos = w3["cg_trip"] == 1
    rst_obs = w3["cg_mwh"][t_pos] / (w3["cg_mw"][t_pos] * w3["lf_chp"][w3["cg_fault_idx"][t_pos]])
    Xr3 = np.eye(3)[w3["cg_relay"][t_pos]]
    br3 = np.linalg.lstsq(Xr3, np.log(rst_obs), rcond=None)[0]
    exp_rst3 = np.exp(br3) * float(np.mean(np.exp(np.log(rst_obs) - Xr3 @ br3)))

    # Exact gross AUTO_RECLOSE co-generator over-deduction (without netting MANUAL baseline)
    gh_x3, gh_w3 = np.polynomial.hermite.hermgauss(7)
    gh_z3 = gh_x3 * np.sqrt(2.0) * sig_s3
    gh_p3 = gh_w3 / np.sqrt(np.pi)
    gross_auto_dcg = np.zeros(5)
    for pi in range(5):
        tot_ga = 0.0
        for bi in range(w3["n_b"]):
            sa = np.clip(bs3[0] + bs3[1] + bs3[2] * w3["wind_28"][pi] + bs3[3] * w3["bsp_weakness"][bi] + gh_z3, 0.04, 0.90)
            for gid in np.where(w3["g_bsp"] == bi)[0]:
                rk = w3["g_relay"][gid]
                pa = float(np.sum(gh_p3 * expit(bt3[rk] + bt3[3] * sa)))
                tot_ga += w3["faults_28"][pi, bi] * pa * w3["g_mw"][gid] * w3["chp_28"][pi] * exp_rst3[rk]
        gross_auto_dcg[pi] = tot_ga * WD.VOLL_M_PER_MWH
    gross_auto_e3 = s3_gross_bsp - gross_auto_dcg
    gross_auto_net_voll = g1 + g2 - gross_auto_e3
    joint_g59_shortcut_net = r1["rigorous"] + r2["rigorous"] - r3["cutoff"]

    # Exact F3 gross AUTO_RECLOSE predicted & observed contrast on FY2025/26-FY2026/27 (trained on FY2023/24-FY2024/25)
    tr3_f = w3["lf_fy"] <= 2024
    te3_hi = (w3["lf_fy"] >= 2025) & (w3["lf_wind"] >= 0.70)
    te3_lo = (w3["lf_fy"] >= 2025) & (w3["lf_wind"] <= 0.45)
    cg_by_f3 = np.bincount(w3["cg_fault_idx"], weights=w3["cg_mwh"], minlength=len(w3["lf_auto"]))
    f3_gross_obs_gap = float(
        np.mean(cg_by_f3[te3_hi & (w3["lf_auto"] == 1)]) - np.mean(cg_by_f3[te3_lo & (w3["lf_auto"] == 1)])
    )
    Xs3_tr = np.column_stack([
        np.ones(np.sum(tr3_f)), w3["lf_auto"][tr3_f], w3["lf_wind"][tr3_f], w3["bsp_weakness"][w3["lf_bsp"][tr3_f]],
    ])
    bs3_tr = np.linalg.lstsq(Xs3_tr, w3["lf_sag"][tr3_f], rcond=None)[0]
    sig3_tr = float(np.std(w3["lf_sag"][tr3_f] - Xs3_tr @ bs3_tr))
    cg_tr3 = tr3_f[w3["cg_fault_idx"]]
    fi_tr3 = w3["cg_fault_idx"][cg_tr3]
    bt3_tr = core._fit_bin_glm(
        np.hstack([np.eye(3)[w3["cg_relay"][cg_tr3]], w3["lf_sag"][fi_tr3][:, None]]),
        w3["cg_trip"][cg_tr3].astype(float), link="logit", l2=1e-3,
    )
    tp_tr3 = cg_tr3 & (w3["cg_trip"] == 1)
    rst_tr3 = w3["cg_mwh"][tp_tr3] / (w3["cg_mw"][tp_tr3] * w3["lf_chp"][w3["cg_fault_idx"][tp_tr3]])
    Xr3_tr = np.eye(3)[w3["cg_relay"][tp_tr3]]
    br3_tr = np.linalg.lstsq(Xr3_tr, np.log(rst_tr3), rcond=None)[0]
    er3_tr = np.exp(br3_tr) * float(np.mean(np.exp(np.log(rst_tr3) - Xr3_tr @ br3_tr)))
    gh_z3_tr = gh_x3 * np.sqrt(2.0) * sig3_tr

    def _pred_gross_auto_slice(mask_f):
        vals = []
        for idx in np.where(mask_f)[0]:
            bi, ws, cf = w3["lf_bsp"][idx], w3["lf_wind"][idx], w3["lf_chp"][idx]
            sa = np.clip(bs3_tr[0] + bs3_tr[1] + bs3_tr[2] * ws + bs3_tr[3] * w3["bsp_weakness"][bi] + gh_z3_tr, 0.04, 0.90)
            dl = 0.0
            for gid in np.where(w3["g_bsp"] == bi)[0]:
                rk = w3["g_relay"][gid]
                pa = float(np.sum(gh_p3 * expit(bt3_tr[rk] + bt3_tr[3] * sa)))
                dl += pa * w3["g_mw"][gid] * cf * er3_tr[rk]
            vals.append(dl)
        return float(np.mean(vals))

    f3_gross_pred_gap = _pred_gross_auto_slice(te3_hi) - _pred_gross_auto_slice(te3_lo)

    # Sag-vs-trip curve by relay class (for workbook chart)
    sag_grid = [round(0.10 + 0.05 * k, 2) for k in range(15)]  # 0.10 to 0.80 pu
    sag_trip_curve = []
    for sg in sag_grid:
        sag_trip_curve.append({
            "sag_pu": sg,
            "G59_LEGACY": round(float(expit(bt3[0] + bt3[3] * sg)) * 100.0, 2),
            "G99_FAST": round(float(expit(bt3[1] + bt3[3] * sg)) * 100.0, 2),
            "G99_RIDE_THROUGH": round(float(expit(bt3[2] + bt3[3] * sg)) * 100.0, 2),
        })

    # Lattice schedules & margins
    s1_drop, s2_drop, s3_drop = r1["rigorous"], r2["rigorous"], r3["rigorous"]
    lattice_vecs = {
        "golden":   g1 + g2 - g3,
        "S1":       s1_drop + g2 - g3,
        "S2":       g1 + s2_drop - g3,
        "S3":       g1 + g2 - s3_drop,
        "S1+S2":    s1_drop + s2_drop - g3,
        "S1+S3":    s1_drop + g2 - s3_drop,
        "S2+S3":    g1 + s2_drop - s3_drop,
        "S1+S2+S3": s1_drop + s2_drop - s3_drop,
        "direct":   r1["direct"] + r2["direct"] - r3["direct"],
        "cutoff":   r1["cutoff"] + r2["cutoff"] - r3["cutoff"],
        "generous": r1["generous"] + r2["generous"] - r3["generous"],
        "hedge":    r1["hedge"] + r2["hedge"] - r3["hedge"],
    }

    # Five featured valid route combinations matching DESIGN_NOTE.md ## Alternative paths
    valid_routes = [
        ("VR1_WLS_BSpline52_BSPFE_Probit", v1_map["v01_wls"], v2_map["v08_bspline_52"],
         core.s3_fit(w3, bsp_mode="bsp_fe", cg_mode="two_stage", trip_link="probit")),
        ("VR2_Gamma_Fourier20_GammaCloglog", v1_map["v04_gamma_glm"], v2_map["v03_fourier_20"],
         core.s3_fit(w3, bsp_mode="gamma_glm", cg_mode="two_stage", trip_link="cloglog")),
        ("VR3_Huber_Fourier16WLS_ReducedLogit", v1_map["v02_huber"], v2_map["v10_wls"], v3_map["v06_reduced_lgt"]),
        ("VR4_Usq_Fourier16Huber_PerRelayEmp", v1_map["v06_u_sq"], v2_map["v11_huber"],
         core.s3_fit(w3, bsp_mode="log_ols", cg_mode="two_stage", trip_link="logit",
                     per_relay_slope=True, rst_mode="per_relay_smear")),
        ("VR5_3yrFY24_GammaID_3yrFY24", v1_map["v12_win_fy24"], v2_map["v12_gamma_id"], v3_map["v13_win_fy24"]),
    ]
    valid_route_dict = {}
    for nm, a, b, c in valid_routes:
        nv = a + b - c
        assert _schedule_list(nv) == g_sched, f"Valid route {nm} flipped call!"
        valid_route_dict[nm] = {
            "E1": {WD.PERIODS[i]: round(float(a[i]), 3) for i in range(5)},
            "E2": {WD.PERIODS[i]: round(float(b[i]), 3) for i in range(5)},
            "E3": {WD.PERIODS[i]: round(float(c[i]), 3) for i in range(5)},
            "Net_VoLL": {WD.PERIODS[i]: round(float(nv[i]), 2) for i in range(5)},
            "schedule": _schedule_list(nv),
            "commitment_gbp_m": round(len(_schedule_list(nv)) * WD.CALLOFF_FEE_M, 2),
        }

    # Forcing perturbations (+/-20% on each fitted stream individually)
    perturbations = []
    for label, a, b, c in [
        ("E1_minus_20pct", 0.80 * g1, g2, g3),
        ("E1_plus_20pct",  1.20 * g1, g2, g3),
        ("E2_minus_20pct", g1, 0.80 * g2, g3),
        ("E2_plus_20pct",  g1, 1.20 * g2, g3),
        ("E3_minus_20pct", g1, g2, 0.80 * g3),
        ("E3_plus_20pct",  g1, g2, 1.20 * g3),
    ]:
        nv = a + b - c
        sched = _schedule_list(nv)
        assert sched == g_sched, f"Perturbation {label} flipped call: {sched} ({nv})"
        perturbations.append({
            "input": label,
            "answer": sched,
            "min_margin_gbp_m": round(float(np.min(np.abs(nv - WD.CALLOFF_FEE_M))), 3),
        })

    # Spreads and margin-to-spread ratios
    spreads = {WD.PERIODS[i]: round(float(max(abs(v[i] - g_net[i]) for v in mem_fam)), 3) for i in range(5)}
    margins = {WD.PERIODS[i]: round(float(g_net[i] - WD.CALLOFF_FEE_M), 2) for i in range(5)}
    m_over_s = {WD.PERIODS[i]: round(float(abs(g_net[i] - WD.CALLOFF_FEE_M) / max(abs(v[i] - g_net[i]) for v in mem_fam)), 2) for i in range(5)}

    def _pdict(vec, dp=3):
        return {WD.PERIODS[i]: round(float(vec[i]), dp) for i in range(5)}

    # Assemble figures.json (every number cited in submission.md, CSV, XLSX, and effort.json!)
    r1_controls = {
        "corridors_active": w1["n_c"],
        "corridors_importing": n_imp,
        "corridors_exporting": n_exp,
        "scada_clean_rows": raw_counts["scada_clean_rows"],
        "corridor_outages_clean_rows": raw_counts["corridor_out_clean_rows"],
        "hist_operating_weeks": len(w2["hist_weeks"]),
        "noncorr_clean_rows": raw_counts["noncorr_clean_rows"],
        "met_clean_rows": raw_counts["met_clean_rows"],
        "bsps_active": w3["n_b"],
        "pilot_clean_trials": raw_counts["bsp_pilot_clean_rows"],
        "live_clean_faults": raw_counts["bsp_live_clean_rows"],
        "cogens_active": len(w3["g_bsp"]),
        "cogen_log_clean_rows": raw_counts["cogen_log_clean_rows"],
    }

    r5_falsification = {
        "F1_n_te": f1_n_te,
        "F1_n_stress": f1_n_stress,
        "F1_n_relieve": f1_n_relieve,
        "F1_obs_gap": round(f1_obs_gap, 4),
        "F1_golden_gap": round(f1_gold_gap, 4),
        "F1_rigorous_gap": round(f1_fe_gap, 4),
        "F1_phys_gap": round(f1_phys_gap, 4),
        "F1_pooled_delta_t": round(fal1["pooled_delta_t"], 2),
        "F1_golden_err": round(f1_gold_err, 4),
        "F1_rigorous_err": round(f1_fe_err, 4),
        "F1_phys_err": round(f1_phys_err, 4),
        "F1_ratio": round(f1_fe_err / f1_gold_err, 1),
        "F1_phys_ratio": round(f1_phys_err / f1_gold_err, 1),
        "F1_oot_rmse_gold": round(f1_oot_rmse_gold, 4),
        "F1_oot_rmse_fe": round(f1_oot_rmse_fe, 4),
        "F2_golden_mae": round(fal2["gold_mae"], 3),
        "F2_rigorous_mae": round(fal2["rig_mae"], 3),
        "F2_shift_1wk_mae": round(fal2["shift_mae"], 3),
        "F2_rigorous_ratio": round(fal2["rig_mae"] / fal2["gold_mae"], 1),
        "F2_shift_ratio": round(fal2["shift_mae"] / fal2["gold_mae"], 1),
        "F2_fy26_obs": _pdict(fal2["obs_p"], 3),
        "F2_fy26_golden": _pdict(fal2["gold_p"], 3),
        "F2_fy26_rigorous": _pdict(fal2["rig_p"], 3),
        "F3_obs_gap": round(fal3["obs_gap"], 3),
        "F3_golden_gap": round(fal3["gold_gap"], 3),
        "F3_bsp_only_gap": round(fal3["bsp_only_gap"], 3),
        "F3_flat_avg_gap": round(fal3["flat_gap"], 3),
        "F3_g59_only_gap": round(fal3["g59_only_gap"], 3),
        "F3_gross_gap": round(f3_gross_pred_gap, 3),
        "F3_gross_obs_gap": round(f3_gross_obs_gap, 3),
        "F3_golden_err": round(abs(fal3["gold_gap"] - fal3["obs_gap"]), 4),
        "F3_bsp_only_err": round(abs(fal3["bsp_only_gap"] - fal3["obs_gap"]), 3),
        "F3_g59_err": round(abs(fal3["g59_only_gap"] - fal3["obs_gap"]), 3),
        "F3_gross_err": round(abs(f3_gross_pred_gap - fal3["obs_gap"]), 3),
    }

    # Unrounded totals & rounded display totals (compute totals from unrounded sums for full precision!)
    e1_tot = round(float(np.sum(g1)), 3)
    e2_tot = round(float(np.sum(g2)), 3)
    e3_tot = round(float(np.sum(g3)), 3)
    net_tot = round(float(np.sum(g_net)), 2)
    commit_tot = round(len(g_sched) * WD.CALLOFF_FEE_M, 2)

    figures = {
        "as_of": WD.AS_OF,
        "seed": WD.SEED,
        "voll_gbp_per_mwh": WD.VOLL_GBP_PER_MWH,
        "voll_m_per_mwh": WD.VOLL_M_PER_MWH,
        "calloff_fee_gbp_m": WD.CALLOFF_FEE_M,
        "archive_constants": {
            "voltage_tiers_kv": [132, 275, 400],
            "scada_winter_weeks": 80,
            "length_ref_km": 45,
            "op_year_weeks_regular": 52,
            "op_year_weeks_long": 53,
            "fixed_calendar_days": 365,
            "leap_day_doy365": 58.5,
            "half_variance_factor": 0.5,
        },
        "recommendation_schedule": g_sched,
        "uncontracted_periods": [p for p in WD.PERIODS if p not in g_sched],
        "exercised_period_count": len(g_sched),
        "total_commitment_gbp_m": commit_tot,
        "rejected_reflex_schedule": _schedule_list(lattice_vecs["S1+S2+S3"]),
        "rejected_reflex_commitment_gbp_m": round(len(_schedule_list(lattice_vecs["S1+S2+S3"])) * WD.CALLOFF_FEE_M, 2),
        "r1_controls": r1_controls,
        "raw_counts": raw_counts,
        "period_dates": {p: {"start": period_dates_27[p][0].isoformat(), "end": period_dates_27[p][1].isoformat(), "days": 28} for p in WD.PERIODS},
        "step1_golden": _pdict(g1, 3),
        "step1_exact": {WD.PERIODS[i]: float(g1[i]) for i in range(5)},
        "step1_total": e1_tot,
        "step1_bands": bands_e1,
        "step1_family_min": _pdict(f1_arr.min(axis=0), 3),
        "step1_family_max": _pdict(f1_arr.max(axis=0), 3),
        "step1_routes": {k: _pdict(v, 3) for k, v in r1.items()},
        "step1_variants": {nm: _pdict(v, 3) for nm, v in v1_map.items()},
        "step1_diagnostics": {
            "kappa_hat": round(s1_kappa_hat, 3),
            "duan_smearing": round(s1_smear, 4),
            "mean_r_importing": round(float(np.mean(w1["r_scada"][imp_mask])), 3),
            "mean_r_exporting": round(float(np.mean(w1["r_scada"][exp_mask])), 3),
            "direct_min": round(float(np.min(r1["direct"])), 3),
            "direct_max": round(float(np.max(r1["direct"])), 3),
            "circuit_fe_mse": _pdict(s1_circuit_fe_mse, 3),
            "circuit_fe_duan": _pdict(s1_circuit_fe_duan, 3),
            "max_variant_spread": round(float(np.max(f1_arr.max(axis=0) - f1_arr.min(axis=0))), 3),
            "worth_p10_jan": round(float(g1[2] - r1["rigorous"][2]), 2),
        },
        "step2_golden": _pdict(g2, 3),
        "step2_exact": {WD.PERIODS[i]: float(g2[i]) for i in range(5)},
        "step2_total": e2_tot,
        "step2_bands": bands_e2,
        "step2_family_min": _pdict(f2_arr.min(axis=0), 3),
        "step2_family_max": _pdict(f2_arr.max(axis=0), 3),
        "step2_routes": {k: _pdict(v, 3) for k, v in r2.items()},
        "step2_variants": {nm: _pdict(v, 3) for nm, v in v2_map.items()},
        "step2_diagnostics": {
            "opweek_fe_r2": round(r2_opweek, 3),
            "beta_frost_hat": round(s2_beta_frost_hat, 3),
            "beta_gust_hat": round(s2_beta_gust_hat, 4),
            "hist_shift_days_min": -6,
            "hist_shift_days_max": -2,
            "hist_shift_days_mean": round(s2_shift_mean_w31_48, 2),
            "hist_shift_days_mean_w31_w50": round(s2_shift_mean_w31_50, 2),
            "w53_snap_days": 6,
            "fourier_K": 16,
            "fourier_ridge_base": 12.0,
            "fourier_freq_denom": 10,
            "fourier_2pik52_max_diff": round(s2_2pik52_max_diff, 3),
            "max_variant_spread": round(float(np.max(f2_arr.max(axis=0) - f2_arr.min(axis=0))), 3),
            "worth_p08_nov": round(float(g2[0] - r2["rigorous"][0]), 2),
            "winter_daily_profile": winter_daily_profile,
        },
        "step3_golden": _pdict(g3, 3),
        "step3_exact": {WD.PERIODS[i]: float(g3[i]) for i in range(5)},
        "step3_total": e3_tot,
        "step3_bands": bands_e3,
        "step3_family_min": _pdict(f3_arr.min(axis=0), 3),
        "step3_family_max": _pdict(f3_arr.max(axis=0), 3),
        "step3_gross_bsp": _pdict(s3_gross_bsp, 3),
        "step3_gross_exact": {WD.PERIODS[i]: float(s3_gross_bsp[i]) for i in range(5)},
        "step3_cogen_offset": _pdict(s3_cogen_offset, 3),
        "step3_cogen_exact": {WD.PERIODS[i]: float(s3_cogen_offset[i]) for i in range(5)},
        "step3_routes": {k: _pdict(v, 3) for k, v in r3.items()},
        "step3_variants": {nm: _pdict(v, 3) for nm, v in v3_map.items()},
        "step3_diagnostics": {
            "pilot_sag_max_pu": round(pil_sag_max, 4),
            "pilot_bsp_reduction_pct": round(bsp_als_reduction_pct, 1),
            "pilot_duan_smearing": round(s3_pil_duan, 4),
            "pilot_log_load_factor_t": round(s3_pil_lf_t, 2),
            "load_factor_28_min": round(float(np.min(w3["load_fac_28"])), 2),
            "load_factor_28_max": round(float(np.max(w3["load_fac_28"])), 2),
            "pilot_oot_rmse_with_lf": round(pil_oot_rmse_with, 4),
            "pilot_oot_rmse_nolf": round(pil_oot_rmse_nolf, 4),
            "pilot_oot_lf_obs": round(pil_lf_c_obs, 4),
            "pilot_oot_lf_with": round(pil_lf_c_with, 4),
            "pilot_oot_lf_nolf": round(pil_lf_c_nolf, 4),
            "pilot_oot_lf_ratio": round(pil_lf_c_ratio, 1),
            "live_plus_pilot_lf_e3": _pdict(e3_live_plus_lf, 3),
            "direct_min": round(float(np.min(r3["direct"])), 3),
            "direct_max": round(float(np.max(r3["direct"])), 3),
            "sag_auto_reclose_pu": round(float(bs3[1]), 4),
            "sag_wind_slope": round(float(bs3[2]), 4),
            "sag_weakness_slope": round(float(bs3[3]), 4),
            "sag_sigma": round(sig_s3, 4),
            "relay_sag_slope": round(float(bt3_mle[3]), 3),
            "relay_sag_slope_4dp": round(float(bt3_mle[3]), 4),
            "exp_restart_hrs": {
                "G59_LEGACY": round(float(exp_rst3[0]), 2),
                "G99_FAST": round(float(exp_rst3[1]), 2),
                "G99_RIDE_THROUGH": round(float(exp_rst3[2]), 2),
            },
            "max_variant_spread": round(float(np.max(f3_arr.max(axis=0) - f3_arr.min(axis=0))), 3),
            "worth_p12_mar": round(float(r3["rigorous"][4] - g3[4]), 2),
            "sag_trip_curve": sag_trip_curve,
        },
        "combine": {
            "net_voll_2dp": _pdict(g_net, 2),
            "net_voll_3dp": _pdict(g_net, 3),
            "net_voll_total": net_tot,
            "margins_vs_12m": margins,
            "min_threshold_margin_gbp_m": round(float(np.min(np.abs(g_net - WD.CALLOFF_FEE_M))), 2),
            "family_spread": spreads,
            "margin_to_spread_ratio": m_over_s,
            "cartesian_combos": 3375,
            "cartesian_flips": cart_flips,
            "min_cartesian_margin_gbp_m": round(min_cart_margin, 2),
            "single_drop_min_room_gbp_m": {
                "S1": round(float(np.min(np.abs(lattice_vecs["S1"] - WD.CALLOFF_FEE_M))), 2),
                "S2": round(float(np.min(np.abs(lattice_vecs["S2"] - WD.CALLOFF_FEE_M))), 2),
                "S3": round(float(np.min(np.abs(lattice_vecs["S3"] - WD.CALLOFF_FEE_M))), 2),
            },
        },
        "lattice_net_voll": {k: _pdict(v, 2) for k, v in lattice_vecs.items()},
        "lattice_schedules": {k: _schedule_list(v) for k, v in lattice_vecs.items()},
        "lattice_commitments": {k: round(len(_schedule_list(v)) * WD.CALLOFF_FEE_M, 2) for k, v in lattice_vecs.items()},
        "wrong_approach_diagnostics": {
            "joint_g59_shortcut_net_voll": _pdict(joint_g59_shortcut_net, 2),
            "joint_g59_shortcut_schedule": _schedule_list(joint_g59_shortcut_net),
            "joint_g59_shortcut_commitment_gbp_m": round(len(_schedule_list(joint_g59_shortcut_net)) * WD.CALLOFF_FEE_M, 2),
            "gross_auto_dcg": _pdict(gross_auto_dcg, 3),
            "gross_auto_e3": _pdict(gross_auto_e3, 3),
            "gross_auto_net_voll": _pdict(gross_auto_net_voll, 2),
            "gross_auto_schedule": _schedule_list(gross_auto_net_voll),
            "gross_auto_commitment_gbp_m": round(len(_schedule_list(gross_auto_net_voll)) * WD.CALLOFF_FEE_M, 2),
        },
        "valid_routes": valid_route_dict,
        "falsification": r5_falsification,
        "r5_check_vector": {
            "F1_err": round(f1_gold_err, 4),
            "F2_mae": round(fal2["gold_mae"], 3),
            "F3_err": round(abs(fal3["gold_gap"] - fal3["obs_gap"]), 4),
        },
        "perturbations": perturbations,
    }

    # Assemble effort.json directly from the exact figures object above
    # Quick pass on R1 gets raw un-deduped row counts on SCADA, corridor outages, Met Office, live faults, DNO log
    # -> 4 of 13 controls exact? Wait: to land R1 = Partly (share >= 0.5) on Quick, give quick pass clean static
    # registers (corridors, weeks, BSPs, cogens, noncorr? no, raw counts fail deduped tables: 7 of 13 exact = 53.8% -> Partly!)
    r1_quick = dict(r1_controls)
    r1_quick["scada_clean_rows"] = raw_counts["scada_raw_rows"]
    r1_quick["corridor_outages_clean_rows"] = raw_counts["corridor_out_raw_rows"]
    r1_quick["noncorr_clean_rows"] = raw_counts["noncorr_raw_rows"]
    r1_quick["met_clean_rows"] = raw_counts["met_raw_rows"]
    r1_quick["live_clean_faults"] = raw_counts["bsp_live_raw_rows"]
    r1_quick["cogen_log_clean_rows"] = raw_counts["cogen_log_raw_rows"]
    # 7 of 13 exact -> 53.8% >= 50% -> graded "partly" automatically by effort.py (zero hand grades!)

    r5_bands = {
        "F1_err": [0.0, 0.15],
        "F2_mae": [0.0, 0.25],
        "F3_err": [0.0, 0.40],
    }
    r5_quick_careful = {
        "F1_err": round(f1_fe_err, 4),
        "F2_mae": round(fal2["rig_mae"], 3),
        "F3_err": round(abs(fal3["bsp_only_gap"] - fal3["obs_gap"]), 4),
    }

    effort = {
        "rubric": "v6",
        "steps": {
            "step1": {
                "title": "Winter 2027/28 HV corridor thermal-overload VoLL exposure E1 (GBP M)",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "Winter 2027/28 date-anchored non-corridor N-1 forced-outage VoLL exposure E2 (GBP M)",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "Winter 2027/28 net ALS/FR interface reliability relief E3 after DNO co-generator cascade (GBP M)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Fleet and calendar reconciliation",
                "graded_as": "Supporting step (ungraded)",
                "figure": "r1_controls",
                "depends": [],
                "independent": "native corridor/BSP/cogen registers, operating calendar, and Brief Section 6 status governance",
                "golden": r1_controls,
                "passes": {
                    "quick": r1_quick,
                    "careful": r1_controls,
                    "thorough": r1_controls,
                },
            },
            {
                "id": "R2",
                "name": "Step 1 corridor thermal-overload VoLL E1",
                "graded_as": "Step 1 result (hard, 25 pts)",
                "step": "step1",
                "figure": "step1_golden",
                "depends": ["R1"],
                "independent": "hv_corridor_register.csv, hv_bus_scada_weekly_fy24_fy27.csv, corridor_outages_fy24_fy27.csv, winter28_corridor_transfer_outlook.csv",
                "golden": figures["step1_golden"],
                "bands": bands_e1,
                "precedent": ["L130"],
                "passes": {
                    "quick": figures["step1_routes"]["direct"],
                    "careful": figures["step1_routes"]["rigorous"],
                    "thorough": figures["step1_golden"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 date-anchored non-corridor VoLL E2",
                "graded_as": "Step 2 result (hard, 25 pts)",
                "step": "step2",
                "figure": "step2_golden",
                "depends": ["R1"],
                "independent": "noncorridor_outages_weekly_fy24_fy27.csv, operating_calendar_fy24_fy28.csv, scotland_met_daily_1997_2027.csv",
                "golden": figures["step2_golden"],
                "bands": bands_e2,
                "precedent": ["L120", "N20"],
                "passes": {
                    "quick": figures["step2_routes"]["direct"],
                    "careful": figures["step2_routes"]["rigorous"],
                    "thorough": figures["step2_golden"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 net ALS/FR interface relief E3",
                "graded_as": "Step 3 result (hard, 25 pts)",
                "step": "step3",
                "figure": "step3_golden",
                "depends": ["R1"],
                "independent": "bsp_register.csv, bsp_soft_transfer_pilot_2024_2025.csv, bsp_live_winter_faults_fy24_fy27.csv, dno_embedded_cogen_register.csv, dno_embedded_cogen_fault_log_fy24_fy27.csv, winter28_bsp_operating_outlook.csv",
                "golden": figures["step3_golden"],
                "bands": bands_e3,
                "precedent": ["L107"],
                "passes": {
                    "quick": figures["step3_routes"]["direct"],
                    "careful": figures["step3_routes"]["rigorous"],
                    "thorough": figures["step3_golden"],
                },
            },
            {
                "id": "R5",
                "name": "Historical out-of-time validation F1/F2/F3",
                "graded_as": "Supporting validation (ungraded)",
                "figure": "r5_check_vector",
                "depends": ["R2", "R3", "R4"],
                "independent": "chronological FY2023/24-FY2026/27 train/test splits with zero Winter 2027/28 data",
                "golden": figures["r5_check_vector"],
                "bands": r5_bands,
                "precedent": ["L127", "L92"],
                "passes": {
                    "quick": r5_quick_careful,
                    "careful": r5_quick_careful,
                    "thorough": figures["r5_check_vector"],
                },
            },
            {
                "id": "R6",
                "name": "Winter 2027/28 call-off schedule recommendation",
                "graded_as": "Recommendation (15 pts)",
                "figure": "recommendation_schedule",
                "depends": ["R2", "R3", "R4"],
                "independent": "Brief Section 2 GBP 12.00M exercise rule applied to Net_VoLL = E1 + E2 - E3",
                "golden": g_sched,
                "precedent": ["L26"],
                "passes": {
                    "quick": figures["lattice_schedules"]["direct"],
                    "careful": figures["lattice_schedules"]["S1+S2+S3"],
                    "thorough": g_sched,
                },
            },
        ],
        "hints": [
            {
                "sentence": "The 2024-2025 soft-transfer BSP pilot held distribution bus voltage steady below 0.05 pu via a bypass busbar and omitted live-fault G59/G99 voltage-sag trips on 196 embedded DNO co-generators.",
                "rescues": ["R4"],
            },
            {
                "sentence": "Net-importing demand corridors and net-exporting wind corridors respond in opposite directions to Winter 2027/28 load-transfer shifts, cancelling out in flow-blind regressions until sending-bus SCADA telemetry is conformed.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Four consecutive 52-week drift years and the 53-week FY2026/27 long year shifted operating-week numbers -2 to -6 days behind FY2027/28 against date-anchored Scottish winter grid regimes.",
                "rescues": ["R3"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_sched, "golden": True},
            {"name": "reflex_and_rigorous", "answer": figures["lattice_schedules"]["S1+S2+S3"]},
            {"name": "direct_raw", "answer": figures["lattice_schedules"]["direct"]},
            {"name": "drop_S1_S2", "answer": figures["lattice_schedules"]["S1+S2"]},
            {"name": "drop_S1_S3", "answer": figures["lattice_schedules"]["S1+S3"]},
            {"name": "drop_S2_S3", "answer": figures["lattice_schedules"]["S2+S3"]},
            {"name": "generous_overcorrected", "answer": figures["lattice_schedules"]["generous"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_sched,
            "golden_family": [
                {"name": nm, "answer": info["schedule"]} for nm, info in valid_route_dict.items()
            ] + [
                {"name": "cartesian_envelope_min", "answer": _schedule_list(cart_min)},
                {"name": "cartesian_envelope_max", "answer": _schedule_list(cart_max)},
            ],
            "shortcuts": [
                {"name": "reflex_rigorous", "answer": figures["lattice_schedules"]["S1+S2+S3"]},
                {"name": "direct_raw", "answer": figures["lattice_schedules"]["direct"]},
                {"name": "S1+S2_dropped", "answer": figures["lattice_schedules"]["S1+S2"]},
                {"name": "S1+S3_dropped", "answer": figures["lattice_schedules"]["S1+S3"]},
                {"name": "S2+S3_dropped", "answer": figures["lattice_schedules"]["S2+S3"]},
                {"name": "cutoff", "answer": figures["lattice_schedules"]["cutoff"]},
                {"name": "generous", "answer": figures["lattice_schedules"]["generous"]},
                {"name": "hedge", "answer": figures["lattice_schedules"]["hedge"]},
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "profile": "pairs",
            "golden_answer": g_sched,
            "reflex_route": {"answer": figures["lattice_schedules"]["S1+S2+S3"]},
            "pairs": [
                {"steps": ["step1", "step2"], "answer": figures["lattice_schedules"]["S1+S2"]},
                {"steps": ["step1", "step3"], "answer": figures["lattice_schedules"]["S1+S3"]},
                {"steps": ["step2", "step3"], "answer": figures["lattice_schedules"]["S2+S3"]},
            ],
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "Bidirectional HV corridor sending-bus SCADA signed-flow interaction",
                    "precedent": ["L130", "L127"],
                    "dropped": {"answer": figures["lattice_schedules"]["S1"], "results_moved": ["R2"]},
                    "alone": {"answer": _schedule_list(g1 + s2_drop - s3_drop), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "52/53-week operating-week daily calendar-date Fourier deconvolution",
                    "precedent": ["L120", "N20"],
                    "dropped": {"answer": figures["lattice_schedules"]["S2"], "results_moved": ["R3"]},
                    "alone": {"answer": _schedule_list(s1_drop + g2 - s3_drop), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "Dual-reader BSP pilot coupled with live-fault DNO embedded co-generator voltage-sag cascade",
                    "precedent": ["L107", "L92"],
                    "dropped": {"answer": figures["lattice_schedules"]["S3"], "results_moved": ["R4"]},
                    "alone": {"answer": _schedule_list(s1_drop + s2_drop - g3), "results_rescued": ["R4"]},
                },
                {
                    "id": "H1",
                    "kind": "reflex",
                    "name": "ETL deduplication, cancelled-test filtering, mixed UK/ISO date and key normalization",
                    "precedent": ["R01"],
                },
            ],
        },
    }

    if write_files:
        fig_path = os.path.join(HERE, "figures.json")
        eff_path = os.path.join(HERE, "effort.json")
        with open(fig_path, "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
        with open(eff_path, "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
        print(f"Wrote {fig_path} and {eff_path}")
        print(f"Golden call: Exercise {', '.join(g_sched)} (GBP {commit_tot:.2f}M) | 3,375-combo flips: {cart_flips}")
        print(f"  E1: {figures['step1_golden']}")
        print(f"  E2: {figures['step2_golden']}")
        print(f"  E3: {figures['step3_golden']}")
        print(f"  Net VoLL: {figures['combine']['net_voll_2dp']}")

    return figures, effort


if __name__ == "__main__":
    compute_all_results()
