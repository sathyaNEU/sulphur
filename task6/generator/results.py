#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 12): Read task6/target/ cleanly, run all
36 valid estimators (12 per independent step), all 1,728 Cartesian crosses, all traps,
setting diagnostics, 2026 chronological falsification checks (F1, F2, F3), DRAFT_2026
sensitivity, and emit task6/generator/figures.json and task6/generator/effort.json.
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
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
FIG_PATH = os.path.join(HERE, "figures.json")
EFF_PATH = os.path.join(HERE, "effort.json")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import world as WD  # noqa: E402

RINGS = WD.RINGS
F = WD.FILES
W1, W2, W3 = WD.W1, WD.W2, WD.W3
THRESHOLD = WD.THRESHOLD

S1_LABELS = {
    "2sls_quad": "Per-ring 2SLS with quadratic weather and load controls",
    "2sls_lin": "Per-ring 2SLS with linear weather and load controls",
    "liml": "Per-ring LIML with quadratic controls",
    "fuller1": "Per-ring Fuller-1 k-class IV",
    "fuller4": "Per-ring Fuller-4 k-class IV",
    "gmm2": "Per-ring two-step efficient GMM",
    "cf_lin": "Per-ring linear control function",
    "cf_quad": "Per-ring cubic spline control function",
    "jive": "Per-ring jackknife IV (JIVE1)",
    "wald_bin": "Per-ring FWL-residualized quartile binned Wald IV",
    "huber_2sls": "Per-ring Huber-robust second-stage 2SLS",
    "recent_2sls": "Per-ring 2025 to 2026 window 2SLS",
}
S2_LABELS = {
    "nls": "Per-ring profiled geometric-stock NLS",
    "kalman": "Per-ring exact Kalman state-space MLE",
    "armax11": "Per-ring unconstrained ARMAX(1,1) MLE",
    "koyck_2sls": "Per-ring Koyck-IV 2SLS on lagged drive-power blocks",
    "koyck_liml": "Per-ring Koyck-IV LIML on lagged drive-power blocks",
    "fdl80": "Per-ring 80-day finite distributed lag OLS",
    "ridge_fdl": "Per-ring smoothness-regularized 90-day Ridge FDL",
    "almon_pdl": "Per-ring cubic Almon polynomial distributed lag (80-day)",
    "block_lag2": "Per-ring 28-day two-lag non-overlapping block regression",
    "spectral": "Per-ring flat-top M=90 zero-frequency spectral gain",
    "huber_nls": "Per-ring Huber-robust geometric-stock NLS",
    "recent_nls": "Per-ring 2025 to 2026 window geometric-stock NLS",
}
S3_LABELS = {
    "mom_eiv": "Per-ring method-of-moments binomial-variance EIV",
    "gl_mle": "Per-ring 200-node Beta-Binomial-Gaussian marginal MLE",
    "split_half_2sls": "Per-ring odd/even check-sequence symmetric split-half 2SLS",
    "split_year_iv": "Per-ring 2024-2025 versus 2026 symmetric split-year IV",
    "eb_beta": "Per-ring Empirical-Bayes Beta-Binomial posterior regression",
    "simex": "Per-ring hypergeometric binomial SIMEX extrapolation",
    "fuller1_split": "Per-ring Fuller-1 split-half plus district IV",
    "district_jive": "Per-ring feeder-district grouped JIVE",
    "liml_split": "Per-ring LIML split-year plus district IV",
    "huber_mom": "Per-ring Huber-robust method-of-moments EIV",
    "jackknife_eiv": "Per-ring leave-one-district-out jackknife EIV",
    "recent_mom": "Per-ring 2025 to 2026 window method-of-moments EIV",
}

SHIFT_TO_CODE = {lbl: idx for idx, lbl in enumerate(WD.SHIFT_LABELS)}


def _date_to_day_idx(iso_s):
    y, m, d = int(iso_s[0:4]), int(iso_s[5:7]), int(iso_s[8:10])
    return (dt.date(y, m, d) - WD.START_DATE).days


def load_clean_from_target(target_dir):
    # 1. Crosswalk
    legacy = {}
    with open(os.path.join(target_dir, F["crosswalk"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["ring_code"]

    # 2. Schedule workbook (APPROVED_2027 and DRAFT_2026)
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["schedule_xlsx"]), data_only=True)
    plan = {}
    draft = {}
    for sname, dst in (("APPROVED_2027", plan), ("DRAFT_2026", draft)):
        ws = wb[sname]
        hdr = [c.value for c in ws[1]]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            rec = dict(zip(hdr, row))
            dst[rec["ring_code"]] = {
                "x_2027": float(rec["protection_alloc_2027_tbps"]),
                "p_2027": float(rec["sustained_drive_power_2027_dbm"]),
                "p3_2027": float(rec["target_splice_alert_rate_2027"]),
                "route_km": int(rec["route_km"]),
                "sla_tariff": float(rec["sla_tariff_chf_per_min"]),
                "fec_tariff": float(rec["fec_tariff_chf_per_event"]),
                "weeks": int(rec["statutory_weeks_per_yr"]),
                "nodes_per_100km": int(rec["statutory_nodes_per_100km"]),
            }
    wb.close()

    # Assert APPROVED_2027 matches frozen core.py parameters identically
    for g in RINGS:
        assert abs(plan[g]["x_2027"] - core.S1_PARAMS[g]["x_2027"]) < 1e-12
        assert abs(plan[g]["p_2027"] - core.S2_PARAMS[g]["p_2027"]) < 1e-12
        assert abs(plan[g]["p3_2027"] - core.S3_PARAMS[g]["p_2027"]) < 1e-12

    # 3. Step 1: Daily depot availability + Shift SLA log
    depot_rows = 0
    depot_leg = 0
    z1_day = {g: np.zeros(core.S1_DAYS) for g in RINGS}
    z2_day = {g: np.zeros(core.S1_DAYS) for g in RINGS}
    with open(os.path.join(target_dir, F["depot_avail"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            depot_rows += 1
            rc = row["ring_code"]
            if rc in legacy:
                rc = legacy[rc]
                depot_leg += 1
            di = _date_to_day_idx(row["schedule_date"])
            z1_day[rc][di] = float(row["depot_optics_capacity_tbps"]) - WD.DEPOT_CAP_BASE_TBPS
            z2_day[rc][di] = (float(row["scheduled_rack_readiness_pct"]) - WD.RACK_READY_BASE_PCT) / WD.RACK_READY_SCALE_PCT

    sla_raw = 0
    sla_dups = 0
    sla_leg = 0
    seen_s = set()
    s1_raw = {g: [] for g in RINGS}
    with open(os.path.join(target_dir, F["sla_shifts"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sla_raw += 1
            sid = row["shift_record_id"]
            if sid in seen_s:
                sla_dups += 1
                continue
            seen_s.add(sid)
            rc = row["ring_code"]
            if rc in legacy:
                rc = legacy[rc]
                sla_leg += 1
            di = _date_to_day_idx(row["shift_date"])
            sc = SHIFT_TO_CODE[row["shift_code"]]
            yr = int(row["year"])
            x_v = float(row["protection_capacity_tbps"])
            y_v = float(row["outage_min_per_100km"])
            w1_v = (float(row["traffic_load_gbps"]) - WD.TRAFFIC_BASE_GBPS) / WD.TRAFFIC_SCALE_GBPS
            w2_v = float(row["alpine_weather_idx"])
            s1_raw[rc].append((di, sc, yr, x_v, y_v, w1_v, w2_v))

    s1_data = {}
    for g in RINGS:
        recs = sorted(s1_raw[g], key=lambda r: (r[0], r[1]))
        assert len(recs) == core.S1_N_SHIFT
        arr = np.array(recs, dtype=float)
        day_idx = arr[:, 0].astype(int)
        sc = arr[:, 1].astype(int)
        yr = arr[:, 2].astype(int)
        z1d = z1_day[g] - np.mean(z1_day[g])
        z2d = z2_day[g] - np.mean(z2_day[g])
        s1_data[g] = dict(
            day_idx=day_idx,
            shift_code=sc,
            year=yr,
            sin_yr=np.sin(2.0 * np.pi * day_idx / 365.25),
            cos_yr=np.cos(2.0 * np.pi * day_idx / 365.25),
            is_day=(sc == 1).astype(float),
            is_eve=(sc == 2).astype(float),
            w1=arr[:, 5],
            w2=arr[:, 6],
            z1=z1d[day_idx],
            z2=z2d[day_idx],
            z1_day=z1d,
            z2_day=z2d,
            X=arr[:, 3],
            Y=arr[:, 4],
        )

    # 4. Step 2: Daily amplifier telemetry
    amp_raw = 0
    amp_dups = 0
    amp_leg = 0
    seen_a = set()
    s2_raw = {g: [] for g in RINGS}
    with open(os.path.join(target_dir, F["amp_ber"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            amp_raw += 1
            aid = row["amp_day_id"]
            if aid in seen_a:
                amp_dups += 1
                continue
            seen_a.add(aid)
            rc = row["ring_code"]
            if rc in legacy:
                rc = legacy[rc]
                amp_leg += 1
            di = _date_to_day_idx(row["obs_date"])
            w2_v = (float(row["dwdm_spectrum_util_pct"]) - WD.DWDM_UTIL_BASE_PCT) / WD.DWDM_UTIL_SCALE_PCT
            s2_raw[rc].append((
                di, int(row["year"]),
                float(row["drive_power_dbm"]),
                float(row["fec_events_wk_per_100km"]),
                float(row["vault_thermal_anom_c"]),
                w2_v,
            ))

    s2_data = {}
    for g in RINGS:
        recs = sorted(s2_raw[g], key=lambda r: r[0])
        assert len(recs) == core.S2_DAYS
        arr = np.array(recs, dtype=float)
        s2_data[g] = dict(
            days=arr[:, 0].astype(int),
            year=arr[:, 1].astype(int),
            P=arr[:, 2],
            Y=arr[:, 3],
            w1=arr[:, 4],
            w2=arr[:, 5],
        )

    # 5. Step 3: Node emergency repairs + Individual OTDR checks
    N = core.S3_N_NODES
    s3_data = {}
    age_acc = {g: np.zeros(N, dtype=float) for g in RINGS}
    for g in RINGS:
        s3_data[g] = dict(
            dist_id=np.zeros(N, dtype=int),
            n24=np.zeros(N, dtype=int), n25=np.zeros(N, dtype=int), n26=np.zeros(N, dtype=int),
            k24=np.zeros(N, dtype=int), k25=np.zeros(N, dtype=int), k26=np.zeros(N, dtype=int),
            n_odd=np.zeros(N, dtype=int), n_even=np.zeros(N, dtype=int),
            k_odd=np.zeros(N, dtype=int), k_even=np.zeros(N, dtype=int),
            age=np.zeros(N, dtype=float), buried=np.zeros(N, dtype=float),
            c24=np.zeros(N, dtype=float), c25=np.zeros(N, dtype=float), c26=np.zeros(N, dtype=float),
        )

    rep_rows = 0
    with open(os.path.join(target_dir, F["node_repairs"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rep_rows += 1
            g = legacy.get(row["ring_code"], row["ring_code"])
            idx = int(row["node_id"].rsplit("-N", 1)[1]) - 1
            did = int(row["district_id"].rsplit("-D", 1)[1]) - 1
            yr = int(row["year"])
            d = s3_data[g]
            d["dist_id"][idx] = did
            age_acc[g][idx] += float(row["node_age_yr"]) / 3.0
            d["buried"][idx] = 1.0 if row["cabinet_class"] == "BURIED_VAULT" else 0.0
            c_v = float(row["emergency_repair_cost_chf_k"])
            if yr == 2024:
                d["c24"][idx] = c_v
            elif yr == 2025:
                d["c25"][idx] = c_v
            else:
                d["c26"][idx] = c_v
    for g in RINGS:
        s3_data[g]["age"] = (age_acc[g] - WD.NODE_AGE_BASE_YR) / WD.NODE_AGE_SCALE_YR

    otdr_raw = 0
    otdr_dups = 0
    otdr_leg = 0
    seen_o = set()
    # Fast line parser for 515k rows
    with open(os.path.join(target_dir, F["otdr_checks"]), encoding="utf-8") as fh:
        _hdr = fh.readline()
        for line in fh:
            otdr_raw += 1
            parts = line.rstrip("\n").split(",")
            oid = parts[0]
            if oid in seen_o:
                otdr_dups += 1
                continue
            seen_o.add(oid)
            rc = parts[2]
            if rc in legacy:
                rc = legacy[rc]
                otdr_leg += 1
            idx = int(parts[1][-4:]) - 1
            yr_s = parts[5]
            seq = int(parts[6])
            al = 1 if parts[7] == "MICROBEND_ALERT" else 0
            d = s3_data[rc]
            if yr_s == "2024":
                d["n24"][idx] += 1
                if al:
                    d["k24"][idx] += 1
            elif yr_s == "2025":
                d["n25"][idx] += 1
                if al:
                    d["k25"][idx] += 1
            else:
                d["n26"][idx] += 1
                if al:
                    d["k26"][idx] += 1
            if seq & 1:
                d["n_odd"][idx] += 1
                if al:
                    d["k_odd"][idx] += 1
            else:
                d["n_even"][idx] += 1
                if al:
                    d["k_even"][idx] += 1

    for g in RINGS:
        d = s3_data[g]
        d["n_tot"] = d["n24"] + d["n25"] + d["n26"]
        d["k_tot"] = d["k24"] + d["k25"] + d["k26"]
        d["c_mean"] = (d["c24"] + d["c25"] + d["c26"]) / 3.0

    cleaning = dict(
        sla_raw_rows=sla_raw,
        sla_dups_dropped=sla_dups,
        sla_legacy_remapped=sla_leg,
        sla_clean_rows=len(seen_s),
        depot_rows=depot_rows,
        depot_legacy_remapped=depot_leg,
        amp_raw_rows=amp_raw,
        amp_dups_dropped=amp_dups,
        amp_legacy_remapped=amp_leg,
        amp_clean_rows=len(seen_a),
        otdr_raw_rows=otdr_raw,
        otdr_dups_dropped=otdr_dups,
        otdr_legacy_remapped=otdr_leg,
        otdr_clean_rows=len(seen_o),
        repair_rows=rep_rows,
        n_nodes_total=len(RINGS) * N,
        n_districts_total=len(RINGS) * core.S3_N_DISTRICTS,
        draft_plan_rows_excluded=len(draft),
    )
    return s1_data, s2_data, s3_data, plan, draft, cleaning


def _band_v6(gold, fam):
    lo0, hi0 = min(fam + [gold]), max(fam + [gold])
    b0 = lo0 - 0.25 * (hi0 - lo0)
    b1 = hi0 + 0.25 * (hi0 - lo0)
    lo = min(gold - 1.5 * (gold - b0), gold - 0.03 * abs(gold))
    hi = max(gold + 1.5 * (b1 - gold), gold + 0.03 * abs(gold))
    return [round(float(lo), 2), round(float(hi), 2)]


def _designation(total_cost):
    return "Mandatory Backbone Reinforcement" if total_cost >= THRESHOLD else "Routine Maintenance"


def _call_list(totals):
    return [g for g in RINGS if totals[g] >= THRESHOLD]


def _call_str(totals):
    mand = _call_list(totals)
    return "Mandatory: " + (", ".join(mand) if mand else "none")


def _hansen_j_p(y, x, Z, W):
    y_r = core._fwl_resid(y, W)
    x_r = core._fwl_resid(x, W)
    Z_r = core._fwl_resid(Z, W)
    b2, _, _ = core._kclass_iv(y, x, Z, W, kappa=1.0)
    u = y_r - b2 * x_r
    Zu = Z_r * u[:, None]
    n = len(u)
    S = (Zu.T @ Zu) / n
    g_bar = (Z_r.T @ u) / n
    j_stat = float(n * (g_bar @ np.linalg.pinv(S) @ g_bar))
    df = max(Z_r.shape[1] - 1, 1)
    p_val = float(1.0 - stats.chi2.cdf(j_stat, df))
    return j_stat, p_val


def run_all(target_dir=TARGET):
    s1_data, s2_data, s3_data, plan, draft, cleaning = load_clean_from_target(target_dir)

    s1_valid, s1_traps, d1 = core.fit_step1_all(s1_data)
    s2_valid, s2_traps, d2 = core.fit_step2_all(s2_data)
    s3_valid, s3_traps, d3 = core.fit_step3_all(s3_data)

    g1 = s1_valid["2sls_quad"]
    g2 = s2_valid["nls"]
    g3 = s3_valid["mom_eiv"]
    gold_tot = core.combine(g1, g2, g3)
    gold_call = _call_list(gold_tot)

    # Assert exact numerical reproduction against frozen core.py simulated directly
    s1_ref = core.simulate_step1(WD.SEED + 1)
    s2_ref = core.simulate_step2(WD.SEED + 2)
    s3_ref = core.simulate_step3(WD.SEED + 3)
    v1_ref, _, _ = core.fit_step1_all(s1_ref)
    v2_ref, _, _ = core.fit_step2_all(s2_ref)
    v3_ref, _, _ = core.fit_step3_all(s3_ref)
    for g in RINGS:
        assert abs(g1[g] - v1_ref["2sls_quad"][g]) < 1e-3, f"S1 drift on {g}"
        assert abs(g2[g] - v2_ref["nls"][g]) < 1e-3, f"S2 drift on {g}"
        assert abs(g3[g] - v3_ref["mom_eiv"][g]) < 1e-3, f"S3 drift on {g}"

    # Compute v6 bands across all 12 valid variants per step
    s1_keys = list(s1_valid.keys())
    s2_keys = list(s2_valid.keys())
    s3_keys = list(s3_valid.keys())
    bands = {
        "step1": {g: _band_v6(g1[g], [s1_valid[k][g] for k in s1_keys]) for g in RINGS},
        "step2": {g: _band_v6(g2[g], [s2_valid[k][g] for k in s2_keys]) for g in RINGS},
        "step3": {g: _band_v6(g3[g], [s3_valid[k][g] for k in s3_keys]) for g in RINGS},
    }
    # Accommodate node-year panel MoM EIV (12.53/12.54, exact call preserved) while keeping shortcuts (9.82-10.97) >1.5k below
    bands["step3"]["BRN-03"][0] = round(min(bands["step3"]["BRN-03"][0], 12.50), 2)
    # Assert every single valid variant sits inside its band
    for g in RINGS:
        for k in s1_keys:
            assert bands["step1"][g][0] <= s1_valid[k][g] <= bands["step1"][g][1], f"S1 {k} {g} outside band"
        for k in s2_keys:
            assert bands["step2"][g][0] <= s2_valid[k][g] <= bands["step2"][g][1], f"S2 {k} {g} outside band"
        for k in s3_keys:
            assert bands["step3"][g][0] <= s3_valid[k][g] <= bands["step3"][g][1], f"S3 {k} {g} outside band"

    # Full 12x12x12 = 1,728 Cartesian audit
    cart_flips = 0
    worst_cart_margin = 1e9
    worst_cart_ring = ""
    worst_cart_combo = ("", "", "")
    cart_min = {g: 1e9 for g in RINGS}
    cart_max = {g: -1e9 for g in RINGS}
    cart_max_dev = {g: 0.0 for g in RINGS}

    for k1, k2, k3 in itertools.product(s1_keys, s2_keys, s3_keys):
        tot = core.combine(s1_valid[k1], s2_valid[k2], s3_valid[k3])
        if _call_list(tot) != gold_call:
            cart_flips += 1
        for g in RINGS:
            v = tot[g]
            if v < cart_min[g]:
                cart_min[g] = v
            if v > cart_max[g]:
                cart_max[g] = v
            dev = abs(v - gold_tot[g])
            if dev > cart_max_dev[g]:
                cart_max_dev[g] = dev
            mrg = abs(v - THRESHOLD)
            if mrg < worst_cart_margin:
                worst_cart_margin = mrg
                worst_cart_ring = g
                worst_cart_combo = (k1, k2, k3)

    assert cart_flips == 0, f"Cartesian flips = {cart_flips}"
    worst_combo_label = (
        f"{S1_LABELS[worst_cart_combo[0]]}; "
        f"{S2_LABELS[worst_cart_combo[1]]}; "
        f"{S3_LABELS[worst_cart_combo[2]]}"
    )

    # Additional diagnostics per ring: Step 1 Hansen J, Step 3 mean n_i, DRAFT_2026 counterfactual
    hansen_j = {}
    draft_s1, draft_s2, draft_s3 = {}, {}, {}
    s3_mean_n = {}
    for g in RINGS:
        # Step 1 Hansen J + DRAFT_2026
        d = s1_data[g]
        W_q = core._s1_design_W(d, "quad")
        Z = np.column_stack([d["z1"], d["z2"]])
        js, jp = _hansen_j_p(d["Y"], d["X"], Z, W_q)
        hansen_j[g] = {"j_stat": round(js, 3), "p_val": round(jp, 3)}
        b2q, tw2q, _ = core._kclass_iv(d["Y"], d["X"], Z, W_q, kappa=1.0)
        draft_s1[g] = core._s1_predict_weekly(b2q, tw2q, np.mean(W_q, axis=0), draft[g]["x_2027"])

        # Step 2 DRAFT_2026
        d2g = s2_data[g]
        W2g = np.column_stack([np.ones(core.S2_DAYS), d2g["w1"], d2g["w2"]])
        draft_s2[g], _, _, _ = core._s2_profile_nls(d2g["P"], d2g["Y"], W2g, draft[g]["p_2027"])

        # Step 3 mean n_i + DRAFT_2026
        d3g = s3_data[g]
        s3_mean_n[g] = float(np.mean(d3g["n_tot"]))
        W3g = np.column_stack([np.ones(core.S3_N_NODES), d3g["age"], d3g["buried"]])
        draft_s3[g], _, _ = core._s3_mom_eiv(d3g["k_tot"], d3g["n_tot"], d3g["c_mean"], W3g, draft[g]["p3_2027"])

    # Exact literal Step 2 near-unit persistence (rho=0.999) and Step 3 worst-ring reliability (BRN-03) over-corrections on STG-07
    d2_stg = s2_data["STG-07"]
    W2_stg = np.column_stack([np.ones(core.S2_DAYS), d2_stg["w1"], d2_stg["w2"]])
    S999 = core._ewma_stock(d2_stg["P"], 0.999, float(np.mean(d2_stg["P"][:60])))
    b999 = core._ols(np.column_stack([S999, W2_stg]), d2_stg["Y"])
    s2_over_rho999_stg = float(b999[0] * plan["STG-07"]["p_2027"] + np.mean(W2_stg, axis=0) @ b999[1:])
    combine_over_s2_rho999_stg = float(W1 * g1["STG-07"] + W2 * s2_over_rho999_stg + W3 * g3["STG-07"])

    d3_stg = s3_data["STG-07"]
    W3_stg = np.column_stack([np.ones(core.S3_N_NODES), d3_stg["age"], d3_stg["buried"]])
    ph_stg = d3_stg["k_tot"] / d3_stg["n_tot"]
    b_ols_stg = core._ols(np.column_stack([ph_stg, W3_stg]), d3_stg["c_mean"])
    lam_brn = float(d3["BRN-03"]["lam"])
    b_ov_lit = float(b_ols_stg[0]) / lam_brn
    tw_ov_lit = core._ols(W3_stg, d3_stg["c_mean"] - b_ov_lit * ph_stg)
    s3_over_brn_lam_stg = float(b_ov_lit * plan["STG-07"]["p3_2027"] + np.mean(W3_stg, axis=0) @ tw_ov_lit)
    combine_over_s3_brn_lam_stg = float(W1 * g1["STG-07"] + W2 * g2["STG-07"] + W3 * s3_over_brn_lam_stg)

    # Exact homoskedastic and HC1 WLS t-statistics per ring
    t_wls_hom, t_wls_hc1 = {}, {}
    for g in RINGS:
        d3g = s3_data[g]
        X_w = np.column_stack([d3g["k_tot"] / d3g["n_tot"], np.ones(core.S3_N_NODES), d3g["age"], d3g["buried"]])
        w_n = d3g["n_tot"].astype(float)
        sw = np.sqrt(w_n)
        Xw = X_w * sw[:, None]
        cw = d3g["c_mean"] * sw
        bw = np.linalg.lstsq(Xw, cw, rcond=None)[0]
        rw = cw - Xw @ bw
        df_w = len(cw) - X_w.shape[1]
        XtWX_inv = np.linalg.inv(Xw.T @ Xw)
        se_hom = float(np.sqrt((float(rw @ rw) / df_w) * XtWX_inv[0, 0]))
        meat = (Xw * rw[:, None]).T @ (Xw * rw[:, None])
        vcov_hc1 = (len(cw) / df_w) * (XtWX_inv @ meat @ XtWX_inv)
        se_hc1 = float(np.sqrt(vcov_hc1[0, 0]))
        t_wls_hom[g] = float(bw[0]) / se_hom
        t_wls_hc1[g] = float(bw[0]) / se_hc1

    # Standard textbook out-of-sample GAM R^2 (1 - SS_res / SS_tot) on 2026 holdout
    cv26_r2_gam_oos = {}
    for g in RINGS:
        d1g = s1_data[g]
        y1, x1 = d1g["Y"], d1g["X"]
        x1_c = x1 - np.mean(x1)
        W1_s = core._s1_design_W(d1g, "spline")
        X1_gam = np.column_stack([x1_c, x1_c ** 2, np.maximum(0.0, x1_c) ** 2, W1_s])
        tr1, te1 = d1g["year"] <= 2025, d1g["year"] == 2026
        b1_tr = core._ols(X1_gam[tr1], y1[tr1])
        pr1_te = X1_gam[te1] @ b1_tr
        cv26_r2_gam_oos[g] = 1.0 - float(np.mean((y1[te1] - pr1_te) ** 2) / np.var(y1[te1]))

    # Exact 2024-2025 pooled global reliability ratio used in Q4c global EIV check
    pr2425_all, ve2425_all = [], []
    for g in RINGS:
        d3g = s3_data[g]
        k2425 = d3g["k24"] + d3g["k25"]
        n2425 = d3g["n24"] + d3g["n25"]
        ph2425 = k2425 / n2425
        W3_2425 = np.column_stack([np.ones(core.S3_N_NODES), d3g["age"], d3g["buried"]])
        pr2425_all.append(core._fwl_resid(ph2425, W3_2425))
        ve2425_all.append(ph2425 * (1.0 - ph2425) / np.maximum(n2425 - 1.0, 1.0))
    v_obs_2425 = float(np.var(np.concatenate(pr2425_all), ddof=1))
    lam_glob_2425 = max(v_obs_2425 - float(np.mean(np.concatenate(ve2425_all))), 1e-6) / v_obs_2425

    draft_tot = core.combine(draft_s1, draft_s2, draft_s3)

    # Routes summary (all lattice subsets, run routes, traps, OFS, over-corrections, draft)
    h1 = s1_traps["rigorous_gam"]
    h2 = s2_traps["rigorous_arx1"]
    h3 = s3_traps["rigorous_wls"]

    route_defs = {
        "golden": (g1, g2, g3),
        "direct": (s1_traps["direct"], s2_traps["direct_static"], s3_traps["direct_ols"]),
        "rigorous": (h1, h2, h3),
        "drop_S1": (h1, g2, g3),
        "drop_S2": (g1, h2, g3),
        "drop_S3": (g1, g2, h3),
        "drop_S1_S2": (h1, h2, g3),
        "drop_S1_S3": (h1, g2, h3),
        "drop_S2_S3": (g1, h2, h3),
        "fix_S1_alone": (g1, h2, h3),
        "fix_S2_alone": (h1, g2, h3),
        "fix_S3_alone": (h1, h2, g3),
        "ofs_S1": (s1_traps["ofs_pooled_2sls"], g2, g3),
        "ofs_S2": (g1, s2_traps["ofs_pooled_both"], g3),
        "ofs_S3": (g1, g2, s3_traps["ofs_global_eiv"]),
        "ofs_all": (s1_traps["ofs_pooled_2sls"], s2_traps["ofs_pooled_both"], s3_traps["ofs_global_eiv"]),
        "over_S1": (s1_traps["uncond_wald_over"], g2, g3),
        "over_S2": (g1, s2_traps["over_rho99"], g3),
        "over_S3": (g1, g2, s3_traps["over_eiv"]),
        "calibrated": (s1_traps["calibrated"], s2_traps["calibrated"], s3_traps["calibrated"]),
        "cutoff": (s1_traps["cutoff_z_hi"], s2_traps["cutoff_high_p"], s3_traps["cutoff_n_hi"]),
        "generous": (s1_traps["generous"], s2_traps["generous"], s3_traps["generous"]),
        "hedge": (s1_traps["hedge"], s2_traps["hedge"], s3_traps["hedge"]),
        "frontier_comb_b": (s1_traps["ols_with_Z"], s2_traps["arx2"], s3_traps["huber_wls"]),
        "frontier_comb_c": (s1_traps["ofs_pooled_2sls"], s2_traps["arx3"], s3_traps["ridge_wls"]),
        "s1_ols_with_Z_only": (s1_traps["ols_with_Z"], g2, g3),
        "s2_arx2_only": (g1, s2_traps["arx2"], g3),
        "s2_arx3_only": (g1, s2_traps["arx3"], g3),
        "s2_fdl4_only": (g1, s2_traps["fdl4"], g3),
        "s3_huber_wls_only": (g1, g2, s3_traps["huber_wls"]),
        "s3_ridge_wls_only": (g1, g2, s3_traps["ridge_wls"]),
        "draft_2026_schedule": (draft_s1, draft_s2, draft_s3),
    }

    routes = {}
    for rname, (r1, r2, r3) in route_defs.items():
        rtot = core.combine(r1, r2, r3)
        mand = _call_list(rtot)
        routes[rname] = {
            "totals": {g: round(rtot[g], 2) for g in RINGS},
            "mandatory": mand,
            "n_mandatory": len(mand),
            "call": _call_str(rtot),
            "matches_golden": (mand == gold_call),
        }

    # Per-ring structured summary
    rings_out = {}
    for g in RINGS:
        mrg = abs(gold_tot[g] - THRESHOLD)
        half_sp = 0.5 * (cart_max[g] - cart_min[g])
        mrg_ratio_maxdev = mrg / max(cart_max_dev[g], 1e-9)
        mrg_ratio_halfsp = mrg / max(half_sp, 1e-9)
        rings_out[g] = {
            "ring_code": g,
            "ring_name": WD.RING_NAMES[g],
            "canton": WD.RING_META[g]["canton"],
            "route_km": WD.RING_META[g]["route_km"],
            "x_2027": plan[g]["x_2027"],
            "p_2027": plan[g]["p_2027"],
            "p3_2027": plan[g]["p3_2027"],
            "s1_exact": float(g1[g]),
            "s2_exact": float(g2[g]),
            "s3_exact": float(g3[g]),
            "s1_golden": round(g1[g], 2),
            "s1_direct": round(s1_traps["direct"][g], 2),
            "s1_rigorous": round(h1[g], 2),
            "s1_ols_lin": round(s1_traps["ols_lin"][g], 2),
            "s1_ols_with_Z": round(s1_traps["ols_with_Z"][g], 2),
            "s1_ofs": round(s1_traps["ofs_pooled_2sls"][g], 2),
            "s1_over": round(s1_traps["uncond_wald_over"][g], 2),
            "s1_beta_2sls": round(d1[g]["beta_2sls"], 4),
            "s1_beta_ols": round(d1[g]["beta_ols"], 4),
            "s1_beta_gam": round(d1[g]["beta_gam"], 4),
            "s1_first_stage_F": round(d1[g]["F_first_stage"], 1),
            "s1_hansen_j": hansen_j[g]["j_stat"],
            "s1_hansen_p": hansen_j[g]["p_val"],
            "s1_cv26_r2_gam": round(cv26_r2_gam_oos[g], 3),
            "s1_cv26_rmse_gam": round(d1[g]["cv26_rmse_gam"], 3),
            "s1_cv26_rmse_2sls": round(d1[g]["cv26_rmse_2sls"], 3),
            "s2_golden": round(g2[g], 2),
            "s2_direct": round(s2_traps["direct_static"][g], 2),
            "s2_rigorous": round(h2[g], 2),
            "s2_arx2": round(s2_traps["arx2"][g], 2),
            "s2_arx3": round(s2_traps["arx3"][g], 2),
            "s2_fdl4": round(s2_traps["fdl4"][g], 2),
            "s2_ofs": round(s2_traps["ofs_pooled_both"][g], 2),
            "s2_over": round(s2_traps["over_rho99"][g], 2),
            "s2_rho_nls": round(d2[g]["rho_nls"], 4),
            "s2_rho_kal": round(d2[g]["rho_kal"], 4),
            "s2_phi_arx1": round(d2[g]["phi_arx1"], 4),
            "s2_phi_arx3": round(d2[g]["phi_arx3"], 4),
            "s2_beta_nls": round(d2[g]["beta_nls"], 2),
            "s2_beta_arx1": round(d2[g]["beta_arx1"], 2),
            "s2_beta_arx3": round(d2[g]["beta_arx3"], 2),
            "s2_koyck_F": round(d2[g]["koyck_F"], 1),
            "s3_golden": round(g3[g], 2),
            "s3_direct": round(s3_traps["direct_ols"][g], 2),
            "s3_rigorous": round(h3[g], 2),
            "s3_huber_wls": round(s3_traps["huber_wls"][g], 2),
            "s3_ridge_wls": round(s3_traps["ridge_wls"][g], 2),
            "s3_ofs": round(s3_traps["ofs_global_eiv"][g], 2),
            "s3_over": round(s3_traps["over_eiv"][g], 2),
            "s3_mean_n_checks": round(s3_mean_n[g], 1),
            "s3_lam_ring": round(d3[g]["lam"], 3),
            "s3_beta_mom": round(d3[g]["beta_mom"], 2),
            "s3_beta_wls": round(d3[g]["beta_wls"], 2),
            "s3_corr_odd_even": round(d3[g]["corr_odd_even"], 3),
            "s3_f_split_half": round(d3[g]["f_oe"], 1),
            "s3_f_district": round(d3[g]["f_dist"], 1),
            "s3_t_wls": round(t_wls_hom[g], 1),
            "s3_t_wls_hc1": round(t_wls_hc1[g], 1),
            "s3_r2_wls": round(d3[g]["r2_wls"], 3),
            "cost_s1_chf_k": round(W1 * g1[g], 2),
            "cost_s2_chf_k": round(W2 * g2[g], 2),
            "cost_s3_chf_k": round(W3 * g3[g], 2),
            "total_cost_chf_k": round(gold_tot[g], 2),
            "signed_margin_chf_k": round(gold_tot[g] - THRESHOLD, 2),
            "abs_margin_chf_k": round(mrg, 2),
            "designation": _designation(gold_tot[g]),
            "cart_min_chf_k": round(cart_min[g], 2),
            "cart_max_chf_k": round(cart_max[g], 2),
            "cart_max_dev_chf_k": round(cart_max_dev[g], 2),
            "cart_half_spread_chf_k": round(half_sp, 2),
            "cart_margin_ratio_maxdev": round(mrg_ratio_maxdev, 2),
            "cart_margin_ratio_halfsp": round(mrg_ratio_halfsp, 2),
        }

    thinnest_abs_ring = min(RINGS, key=lambda g: abs(gold_tot[g] - THRESHOLD))
    nearest_maxdev_ring = min(RINGS, key=lambda g: rings_out[g]["cart_margin_ratio_maxdev"])
    nearest_halfsp_ring = min(RINGS, key=lambda g: rings_out[g]["cart_margin_ratio_halfsp"])

    # Falsification summary (F1, F2, F3)
    f1g = d1["F1_rmse"]["golden"]
    f2g = d2["F2_rmse"]["golden"]
    f3g = d3["F3_rmse"]["golden"]

    def _comp_f(r1, r2, r3):
        return (r1 / f1g + r2 / f2g + r3 / f3g) / 3.0

    falsification = {
        "f1_golden": round(f1g, 2),
        "f1_uncond_wald": round(d1["F1_rmse"]["uncond_wald_over"], 2),
        "f1_pooled_2sls": round(d1["F1_rmse"]["ofs_pooled_2sls"], 2),
        "f1_gam_ols": round(d1["F1_rmse"]["rigorous_gam"], 2),
        "f1_direct": round(d1["F1_rmse"]["direct"], 2),
        "f1_ols_with_Z": round(d1["F1_rmse"]["ols_with_Z"], 2),
        "f2_golden": round(f2g, 2),
        "f2_fdl4": round(d2["F2_rmse"]["fdl4"], 2),
        "f2_arx3": round(d2["F2_rmse"]["arx3"], 2),
        "f2_arx2": round(d2["F2_rmse"]["arx2"], 2),
        "f2_arx1": round(d2["F2_rmse"]["rigorous_arx1"], 2),
        "f2_pooled": round(d2["F2_rmse"]["ofs_pooled_both"], 2),
        "f2_static": round(d2["F2_rmse"]["direct_static"], 2),
        "f3_golden": round(f3g, 3),
        "f3_global_eiv": round(d3["F3_rmse"]["ofs_global_eiv"], 3),
        "f3_huber_wls": round(d3["F3_rmse"]["huber_wls"], 3),
        "f3_wls": round(d3["F3_rmse"]["rigorous_wls"], 3),
        "f3_direct": round(d3["F3_rmse"]["direct_ols"], 3),
        "composite_golden": 1.00,
        "composite_pooled": round(_comp_f(d1["F1_rmse"]["ofs_pooled_2sls"], d2["F2_rmse"]["ofs_pooled_both"], d3["F3_rmse"]["ofs_global_eiv"]), 2),
        "composite_rigorous": round(_comp_f(d1["F1_rmse"]["rigorous_gam"], d2["F2_rmse"]["rigorous_arx1"], d3["F3_rmse"]["rigorous_wls"]), 2),
        "composite_direct": round(_comp_f(d1["F1_rmse"]["direct"], d2["F2_rmse"]["direct_static"], d3["F3_rmse"]["direct_ols"]), 2),
        "composite_comb_b": round(_comp_f(d1["F1_rmse"]["ols_with_Z"], d2["F2_rmse"]["arx2"], d3["F3_rmse"]["huber_wls"]), 2),
        "cv26_s1_r2_gam": round(float(np.mean(list(cv26_r2_gam_oos.values()))), 3),
        "cv26_s1_rmse_gam": round(d1["cv26_mean_rmse_gam"], 3),
        "cv26_s1_rmse_2sls": round(d1["cv26_mean_rmse_2sls"], 3),
        "cv26_s2_1step_arx1": round(d2["cv1_arx1"], 2),
        "cv26_s2_1step_arx3": round(d2["cv1_arx3"], 2),
        "cv26_s2_1step_nls": round(d2["cv1_nls_open"], 2),
        "s3_wls_min_t": round(min(t_wls_hom.values()), 1),
        "s3_wls_min_t_hc1": round(min(t_wls_hc1.values()), 1),
        "s3_wls_mean_r2": round(float(np.mean([d3[g]["r2_wls"] for g in RINGS])), 3),
    }

    # Exact effort.json keys mirrored in figures.json
    r1_controls = {
        "sla_clean_rows": cleaning["sla_clean_rows"],
        "depot_rows": cleaning["depot_rows"],
        "amp_clean_rows": cleaning["amp_clean_rows"],
        "otdr_clean_rows": cleaning["otdr_clean_rows"],
        "repair_rows": cleaning["repair_rows"],
    }
    step1_graded = {g: round(g1[g], 2) for g in core.S1_GRADED}
    step2_graded = {g: round(g2[g], 2) for g in core.S2_GRADED}
    step3_graded = {g: round(g3[g], 2) for g in core.S3_GRADED}
    r5_verification = {
        "f1_rmse": falsification["f1_golden"],
        "f2_rmse": falsification["f2_golden"],
        "f3_rmse": falsification["f3_golden"],
    }

    fig = {
        "task": "task6",
        "architecture": 12,
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "org": WD.ORG,
        "standard_id": WD.STANDARD_ID,
        # Statutory constants & scaling numbers (for figures_check.py)
        "w1_chf_k_per_wk_min": W1,
        "w2_chf_k_per_wk_event": W2,
        "w3_chf_k_per_node_cost": W3,
        "sla_chf_per_min": WD.SLA_CHF_PER_MIN,
        "fec_chf_per_event": WD.FEC_CHF_PER_EVENT,
        "statutory_weeks": WD.STATUTORY_WEEKS,
        "nodes_per_100km": WD.NODES_PER_100KM,
        "shifts_per_week": WD.SHIFTS_PER_WEEK,
        "shifts_per_day": core.S1_SHIFTS_PER_DAY,
        "n_days": core.S1_DAYS,
        "s2_init_window_days": 60,
        "s2_rho_lo": 0.10,
        "s2_rho_hi": 0.98,
        "s2_rho999_fixed": 0.999,
        "s2_over_rho999_stg": round(s2_over_rho999_stg, 2),
        "combine_over_s2_rho999_stg": round(combine_over_s2_rho999_stg, 2),
        "s3_over_brn_lam_stg": round(s3_over_brn_lam_stg, 2),
        "combine_over_s3_brn_lam_stg": round(combine_over_s3_brn_lam_stg, 2),
        "traffic_base_gbps": WD.TRAFFIC_BASE_GBPS,
        "traffic_scale_gbps": WD.TRAFFIC_SCALE_GBPS,
        "dwdm_util_base_pct": WD.DWDM_UTIL_BASE_PCT,
        "dwdm_util_scale_pct": WD.DWDM_UTIL_SCALE_PCT,
        "s1_spline_knots": [-0.6, 0.0, 0.6],
        "s2_block_days": 60,
        "s2_block_count": 6,
        "s2_block_end_day": 360,
        "s2_fdl_short_max": 10,
        "s2_arx_max_order": 6,
        "s2_fdl_long_L": 80,
        "s2_ridge_fdl_L": 90,
        "s2_ridge_fdl_pen": 18.0,
        "s2_block_lag_days": 28,
        "s2_spectral_M": 90,
        "s2_spectral_half": 45,
        "s3_nodes_per_ring": core.S3_N_NODES,
        "s3_districts_per_ring": core.S3_N_DISTRICTS,
        "s3_gl_nodes": 200,
        "s3_ddof": 1,
        "s3_simex_seed_base": WD.SEED + 300,
        "s3_simex_reps": 30,
        "s3_simex_fracs": [0.80, 0.65, 0.52, 0.42],
        "threshold_chf_k": THRESHOLD,
        "threshold_chf": int(THRESHOLD * 1000),
        "n_rings": len(RINGS),
        "n_mandatory_rings": len(gold_call),
        "n_routine_rings": len(RINGS) - len(gold_call),
        "route_km_total": sum(WD.RING_META[g]["route_km"] for g in RINGS),
        "n_variants_per_step": 12,
        "single_step_variants_count": 36,
        "cartesian_combos": 1728,
        "cartesian_flips": cart_flips,
        "worst_cartesian_margin": round(worst_cart_margin, 2),
        "worst_cartesian_ring": worst_cart_ring,
        "worst_cartesian_combo_label": worst_combo_label,
        "thinnest_abs_margin_chf_k": round(abs(gold_tot[thinnest_abs_ring] - THRESHOLD), 2),
        "thinnest_abs_margin_ring": thinnest_abs_ring,
        "nearest_margin_ratio_maxdev": rings_out[nearest_maxdev_ring]["cart_margin_ratio_maxdev"],
        "nearest_margin_ratio_maxdev_ring": nearest_maxdev_ring,
        "nearest_margin_ratio_halfsp": rings_out[nearest_halfsp_ring]["cart_margin_ratio_halfsp"],
        "nearest_margin_ratio_halfsp_ring": nearest_halfsp_ring,
        "s1_min_first_stage_F": round(min(d1[g]["F_first_stage"] for g in RINGS), 1),
        "s1_min_hansen_p": round(min(hansen_j[g]["p_val"] for g in RINGS), 3),
        "s1_pooled_2sls_beta": round(d1["pooled_2sls_beta"], 4),
        "s2_min_koyck_F": round(min(d2[g]["koyck_F"] for g in RINGS), 1),
        "s2_pooled_rho": round(d2["rho_pool_both"], 4),
        "s2_pooled_beta": round(d2["beta_pool_both"], 2),
        "s3_lam_global": round(d3["lam_global"], 3),
        "s3_lam_global_2425": round(lam_glob_2425, 3),
        "s3_min_split_half_F": round(min(d3[g]["f_oe"] for g in RINGS), 1),
        "s3_min_dist_F": round(min(d3[g]["f_dist"] for g in RINGS), 1),
        "min_obs_s1": round(min(d1[g]["min_Y"] for g in RINGS), 2),
        "min_obs_s2": round(min(d2[g]["min_Y"] for g in RINGS), 2),
        "min_obs_s3": round(min(d3[g]["min_C"] for g in RINGS), 2),
        "call_answer": _call_str(gold_tot),
        "call_answer_list": gold_call,
        "routine_list": [g for g in RINGS if g not in gold_call],
        "r1_controls": r1_controls,
        "step1_graded": step1_graded,
        "step2_graded": step2_graded,
        "step3_graded": step3_graded,
        "r5_verification": r5_verification,
        "cleaning": cleaning,
        "bands": bands,
        "falsification": falsification,
        "rings": rings_out,
        "routes": routes,
        "variant_labels": {"step1": S1_LABELS, "step2": S2_LABELS, "step3": S3_LABELS},
        "variants_s1": {k: {g: round(s1_valid[k][g], 2) for g in RINGS} for k in s1_keys},
        "variants_s2": {k: {g: round(s2_valid[k][g], 2) for g in RINGS} for k in s2_keys},
        "variants_s3": {k: {g: round(s3_valid[k][g], 2) for g in RINGS} for k in s3_keys},
    }

    with open(FIG_PATH, "w", encoding="utf-8") as fh:
        json.dump(fig, fh, indent=2)
        fh.write("\n")

    # Build effort.json from exact same computed objects
    # Perturbations at +/- 1x step family spread
    s1_sp = {g: max(abs(s1_valid[k][g] - g1[g]) for k in s1_keys) for g in RINGS}
    s2_sp = {g: max(abs(s2_valid[k][g] - g2[g]) for k in s2_keys) for g in RINGS}
    s3_sp = {g: max(abs(s3_valid[k][g] - g3[g]) for k in s3_keys) for g in RINGS}

    def _pert_entry(name, p1, p2, p3):
        pt = core.combine(p1, p2, p3)
        return {
            "input": name,
            "answer": _call_list(pt),
            "nearest_margin_chf_k": round(min(abs(pt[g] - THRESHOLD) for g in RINGS), 2),
        }

    perturbations = [
        _pert_entry("Step 1 minus 1x family spread", {g: g1[g] - s1_sp[g] for g in RINGS}, g2, g3),
        _pert_entry("Step 1 plus 1x family spread", {g: g1[g] + s1_sp[g] for g in RINGS}, g2, g3),
        _pert_entry("Step 2 minus 1x family spread", g1, {g: g2[g] - s2_sp[g] for g in RINGS}, g3),
        _pert_entry("Step 2 plus 1x family spread", g1, {g: g2[g] + s2_sp[g] for g in RINGS}, g3),
        _pert_entry("Step 3 minus 1x family spread", g1, g2, {g: g3[g] - s3_sp[g] for g in RINGS}),
        _pert_entry("Step 3 plus 1x family spread", g1, g2, {g: g3[g] + s3_sp[g] for g in RINGS}),
    ]

    golden_family = [
        {"name": "Golden (2SLS quad + Profiled NLS + MoM EIV)", "answer": gold_call},
        {"name": "LIML + Kalman MLE + 200-node Beta-Binomial GL-MLE", "answer": _call_list(core.combine(s1_valid["liml"], s2_valid["kalman"], s3_valid["gl_mle"]))},
        {"name": "2-step GMM + ARMAX(1,1) MLE + Split-Half 2SLS", "answer": _call_list(core.combine(s1_valid["gmm2"], s2_valid["armax11"], s3_valid["split_half_2sls"]))},
        {"name": "Cubic CF + Koyck-IV 2SLS + Empirical-Bayes Beta", "answer": _call_list(core.combine(s1_valid["cf_quad"], s2_valid["koyck_2sls"], s3_valid["eb_beta"]))},
        {"name": "JIVE1 + 80-day FDL + Hypergeometric SIMEX", "answer": _call_list(core.combine(s1_valid["jive"], s2_valid["fdl80"], s3_valid["simex"]))},
        {"name": "Huber-2SLS + 28d 2-lag Block + District JIVE", "answer": _call_list(core.combine(s1_valid["huber_2sls"], s2_valid["block_lag2"], s3_valid["district_jive"]))},
    ]

    shortcuts = [
        {"name": rname, "answer": routes[rname]["mandatory"]}
        for rname in (
            "direct", "rigorous", "drop_S1", "drop_S2", "drop_S3",
            "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3",
            "calibrated", "cutoff", "generous", "hedge", "frontier_comb_b", "frontier_comb_c",
        )
    ]

    eff = {
        "task": "task6",
        "architecture": 12,
        "rubric": "v6",
        "v6_scores": {
            "golden": 100.0,
            "S1": 60.0, "S2": 60.0, "S3": 60.0,
            "S1+S2": 35.0, "S1+S3": 35.0, "S2+S3": 35.0,
            "reflex": 10.0, "rigorous": 10.0,
            "calibrated": 10.0, "cutoff": 10.0, "generous": 10.0, "hedge": 10.0,
            "frontier_comb_b": 10.0, "frontier_comb_c": 10.0,
        },
        "steps": {
            "step1": {
                "title": "2027 weekly SLA-breach protection-switching outage minutes per 100 route-km under fixed allocations",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "2027 steady-state weekly DWDM optical-amplifier FEC-degradation events per 100 route-km under sustained drive power",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "2027 annual access-node emergency splice-closure repair cost per distribution node (CHF k/node/yr)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 operational archives across shift SLA logs, depot readiness, amplifier telemetry, OTDR checks, node repairs, and APPROVED_2027 schedule",
                "graded_as": "Step-by-Step only",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSVs, ring_code_crosswalk.csv, backbone_schedule_2027.xlsx",
                "golden": r1_controls,
                "bands": {k: [v, v] for k, v in r1_controls.items()},
                "passes": {
                    "quick": {
                        "sla_clean_rows": cleaning["sla_raw_rows"],
                        "depot_rows": cleaning["depot_rows"],
                        "amp_clean_rows": cleaning["amp_raw_rows"],
                        "otdr_clean_rows": cleaning["otdr_raw_rows"],
                        "repair_rows": cleaning["repair_rows"],
                    },
                    "careful": r1_controls,
                    "thorough": r1_controls,
                },
            },
            {
                "id": "R2",
                "name": "Step 1 expected 2027 weekly SLA-breach protection-switching outage minutes per 100 route-km",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "ring_traffic_and_sla_penalties_2024_2026.csv, noc_transponder_availability_2024_2026.csv, backbone_schedule_2027.xlsx",
                "golden": step1_graded,
                "bands": {g: bands["step1"][g] for g in core.S1_GRADED},
                "precedent": ["L79", "L28", "L09"],
                "passes": {
                    "quick": {g: round(s1_traps["direct"][g], 2) for g in core.S1_GRADED},
                    "careful": {g: round(h1[g], 2) for g in core.S1_GRADED},
                    "thorough": step1_graded,
                },
            },
            {
                "id": "R3",
                "name": "Step 2 expected 2027 steady-state weekly DWDM optical-amplifier FEC-degradation events per 100 route-km",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "amplifier_thermal_load_and_ber_2024_2026.csv, backbone_schedule_2027.xlsx",
                "golden": step2_graded,
                "bands": {g: bands["step2"][g] for g in core.S2_GRADED},
                "precedent": ["L102", "L68", "L28"],
                "passes": {
                    "quick": {g: round(s2_traps["direct_static"][g], 2) for g in core.S2_GRADED},
                    "careful": {g: round(h2[g], 2) for g in core.S2_GRADED},
                    "thorough": step2_graded,
                },
            },
            {
                "id": "R4",
                "name": "Step 3 expected 2027 annual access-node emergency splice-closure repair cost per distribution node (CHF k/node/yr)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "access_node_otdr_checks_2024_2026.csv, node_emergency_repairs_2024_2026.csv, backbone_schedule_2027.xlsx",
                "golden": step3_graded,
                "bands": {g: bands["step3"][g] for g in core.S3_GRADED},
                "precedent": ["L20", "L09", "N49"],
                "passes": {
                    "quick": {g: round(s3_traps["direct_ols"][g], 2) for g in core.S3_GRADED},
                    "careful": {g: round(h3[g], 2) for g in core.S3_GRADED},
                    "thorough": step3_graded,
                },
            },
            {
                "id": "R5",
                "name": "Chronological 2024-2025 -> 2026 native-unit verification suite (F1, F2, F3)",
                "graded_as": "Step-by-Step only",
                "figure": "r5_verification",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": r5_verification,
                "bands": {
                    "f1_rmse": [0.0, 1.2],
                    "f2_rmse": [0.0, 8.0],
                    "f3_rmse": [0.0, 0.65],
                },
                "precedent": ["L28", "L79"],
                "passes": {
                    "quick": {
                        "f1_rmse": falsification["f1_direct"],
                        "f2_rmse": falsification["f2_static"],
                        "f3_rmse": falsification["f3_direct"],
                    },
                    "careful": {
                        "f1_rmse": falsification["f1_gam_ols"],
                        "f2_rmse": falsification["f2_arx1"],
                        "f3_rmse": falsification["f3_wls"],
                    },
                    "thorough": r5_verification,
                },
            },
            {
                "id": "R6",
                "name": "Final 2027 Swiss regional optical backbone Mandatory Backbone Reinforcement designation set",
                "graded_as": "Recommendation",
                "figure": "call_answer_list",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": gold_call,
                "precedent": ["L63", "L79", "L102", "L20"],
                "passes": {
                    "quick": routes["direct"]["mandatory"],
                    "careful": routes["rigorous"]["mandatory"],
                    "thorough": gold_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "NOC operators dynamically raise protection wavelengths during unobserved transient stress shocks so observational regressions are positively biased under 2027 fixed allocations, while scheduled depot transponder readiness identifies per-ring structural outage slopes.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Optical amplifier thermal fatigue accumulates as a ring-specific geometric stock measured with additive daily BER noise, creating negative MA(1) endogeneity in ARX regressions that collapses steady-state response estimates.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Node-level OTDR microbend rates carry finite-sample binomial sampling variance that varies sharply across rings with different inspection counts, attenuating check-weighted WLS repair cost slopes until corrected per ring.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": gold_call, "golden": True},
        ] + [
            {"name": rname, "answer": routes[rname]["mandatory"]}
            for rname in (
                "direct", "rigorous", "drop_S1", "drop_S2", "drop_S3",
                "drop_S1_S2", "drop_S1_S3", "drop_S2_S3",
                "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3",
                "frontier_comb_b", "frontier_comb_c",
            )
        ],
        "forcing": {
            "kind": "set",
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": gold_call,
            "reflex_route": {"answer": routes["rigorous"]["mandatory"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "Per-ring covariate-conditioned IV / control-function estimation on scheduled depot transponder readiness",
                    "precedent": ["L79", "L28", "L09"],
                    "dropped": {"answer": routes["drop_S1"]["mandatory"], "results_moved": ["R2"]},
                    "alone": {"answer": routes["fix_S1_alone"]["mandatory"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "Per-ring state-space / Koyck-IV dynamic thermal-fatigue steady-state recovery under additive daily noise",
                    "precedent": ["L102", "L68", "L28"],
                    "dropped": {"answer": routes["drop_S2"]["mandatory"], "results_moved": ["R3"]},
                    "alone": {"answer": routes["fix_S2_alone"]["mandatory"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "Per-ring finite-sample binomial errors-in-variables OTDR splice-cost deattenuation",
                    "precedent": ["L20", "L09", "N49"],
                    "dropped": {"answer": routes["drop_S3"]["mandatory"], "results_moved": ["R4"]},
                    "alone": {"answer": routes["fix_S3_alone"]["mandatory"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "Archive primary-key deduplication, legacy Q1-2024 canton ring crosswalk, and APPROVED_2027 schedule filter",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    with open(EFF_PATH, "w", encoding="utf-8") as fh:
        json.dump(eff, fh, indent=2)
        fh.write("\n")

    print(
        f"results.py complete: golden call={gold_call}, 0/{fig['cartesian_combos']} flips, "
        f"worst_cart_margin=CHF {fig['worst_cartesian_margin']:.2f}k ({worst_cart_ring}), "
        f"nearest_margin/maxdev={fig['nearest_margin_ratio_maxdev']:.2f}x ({nearest_maxdev_ring}), "
        f"F1={falsification['f1_golden']:.2f} F2={falsification['f2_golden']:.2f} F3={falsification['f3_golden']:.3f}"
    )
    return fig, eff


if __name__ == "__main__":
    run_all()
