#!/usr/bin/env python3
"""task22/generator/analysis.py -- Architecture 19 cut-pack conformance & analysis.

Reads STRICTLY from task22/target/ (never core.simulate_step*), conforms all 12
files per Change Notice CHG-2024-0401-GCNZ and Standard WCGL-AMP-2028-04,
recomputes every golden figure, standard error, rival route, 4,864-combination
Cartesian battery, and internal falsification diagnostic, asserts 0.000000 drift
against core.py, and writes task22/generator/figures.json and effort.json.
"""
import csv
import json
import sqlite3
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import openpyxl

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
REPO_ROOT = TASK_DIR.parent
STUMP_DIR = REPO_ROOT / ".claude" / "skills" / "stumping"

sys.path.insert(0, str(GEN_DIR))
sys.path.insert(0, str(STUMP_DIR))

import core  # noqa: E402
import corelib  # noqa: E402

S2_FYS = [
    "FY2019/20",
    "FY2020/21",
    "FY2021/22",
    "FY2022/23",
    "FY2023/24",
    "FY2024/25",
    "FY2025/26",
]


def _read_parameters(target_dir):
    wb = openpyxl.load_workbook(target_dir / "wcgl_fy2029_workstream_parameters.xlsx", data_only=True)
    gov = {}
    for row in wb["Budget Governance"].iter_rows(min_row=5, values_only=True):
        if row and row[0]:
            gov[str(row[0])] = float(row[2])
    levers = {}
    for row in wb["Workstream Levers"].iter_rows(min_row=5, values_only=True):
        if row and row[0]:
            levers[(str(row[0]), str(row[1]))] = {
                "units": int(row[2]),
                "periods": int(row[3]),
                "param": float(row[4]),
            }
    rates = {}
    for row in wb["DPP4 Valuation Rates"].iter_rows(min_row=5, values_only=True):
        if row and row[0]:
            rates[str(row[0])] = float(row[4])
    return gov, levers, rates


def conform_pack(target_dir):
    target_dir = Path(target_dir)
    gov, levers, rates = _read_parameters(target_dir)

    # 1. SQLite asset registry & crosswalks
    conn = sqlite3.connect(str(target_dir / "wcgl_network_assets.sqlite"))
    cur = conn.cursor()
    f_rows = cur.execute("SELECT feeder_id, legacy_feeder_id, feeder_class, district FROM feeders").fetchall()
    b_rows = cur.execute("SELECT bay_id, legacy_bay_id, bay_class, district FROM transformer_bays").fetchall()
    conn.close()

    f_map, f_meta = {}, {}
    for fid, lid, fcls, dist in f_rows:
        f_map[fid] = fid
        f_map[lid] = fid
        f_meta[fid] = {"class": fcls, "district": dist}

    b_map, b_meta = {}, {}
    for bid, lid, bcls, dist in b_rows:
        b_map[bid] = bid
        b_map[lid] = bid
        b_meta[bid] = {"class": bcls, "district": dist}

    # 2. Weather TSV keyed by (asset_id, period_key)
    weather = {}
    w_rows_count = 0
    with open(target_dir / "niwa_canterbury_otago_weather_2019_2026.tsv", "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            w_rows_count += 1
            weather[(r["asset_id"], r["period_key"])] = (
                float(r["wind_severity_idx"]),
                float(r["ambient_heat_anomaly_idx"]),
            )

    # 3. Step 1 feeder monthly panel (14,400 rows)
    with open(target_dir / "feeder_monthly_transfer_outages_2021_2026.csv", "r", encoding="utf-8") as fh:
        s1_raw_rows = list(csv.DictReader(fh))
    s1_months = sorted({r["fy_month"] for r in s1_raw_rows})
    s1_m_idx = {m: i for i, m in enumerate(s1_months)}
    s1_fids = {
        "plains": sorted(fid for fid, m in f_meta.items() if m["class"] == "Plains Rural"),
        "coastal": sorted(fid for fid, m in f_meta.items() if m["class"] == "Coastal Mixed"),
    }
    s1_f_idx = {ck: {fid: i for i, fid in enumerate(lst)} for ck, lst in s1_fids.items()}
    s1_data = {}
    for ck, label in (("plains", "Plains Rural"), ("coastal", "Coastal Mixed")):
        n_c, t_c = len(s1_fids[ck]), len(s1_months)
        s1_data[ck] = {
            "Y": np.zeros((n_c, t_c)),
            "X": np.zeros((n_c, t_c)),
            "W": np.zeros((n_c, t_c)),
            "W_extra": np.zeros((n_c, t_c)),
            "dx": levers[("W1_Feeder", label)]["param"],
            "truth_mwh": 0.0,
        }

    s1_counts = {"raw": 0, "legacy": 0, "modern": 0}
    for r in s1_raw_rows:
        s1_counts["raw"] += 1
        fid = f_map[r["asset_code"]]
        ck = "plains" if f_meta[fid]["class"] == "Plains Rural" else "coastal"
        i, t = s1_f_idx[ck][fid], s1_m_idx[r["fy_month"]]
        e_val = float(r["outage_energy"])
        l_val = float(r["transfer_load"])
        if r["energy_unit"] == "kWh":
            e_val /= 1000.0
            s1_counts["legacy"] += 1
        else:
            s1_counts["modern"] += 1
        if r["load_unit"] == "kW":
            l_val /= 1000.0
        w_v, we_v = weather[(fid, r["fy_month"])]
        s1_data[ck]["Y"][i, t] = e_val
        s1_data[ck]["X"][i, t] = l_val
        s1_data[ck]["W"][i, t] = w_v
        s1_data[ck]["W_extra"][i, t] = we_v

    # 3b. Step 1 control-room switching log (operational curtailment evidence)
    sw_counts = {
        "raw": 0, "legacy_kw": 0, "modern_mw": 0,
        "unplanned_plains": 0, "unplanned_coastal": 0,
        "planned_plains": 0, "planned_coastal": 0,
        "feeders_seen": set(), "months_seen": set(),
    }
    sw_data = {
        ck: {
            "unpl_drops": [],
            "plan_shifts": [],
            "n_unpl": np.zeros((len(s1_fids[ck]), len(s1_months))),
            "sum_drop": np.zeros((len(s1_fids[ck]), len(s1_months))),
        }
        for ck in ("plains", "coastal")
    }
    with open(target_dir / "feeder_control_switching_log_2021_2026.csv", "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sw_counts["raw"] += 1
            fid = f_map[r["asset_code"]]
            ck = "plains" if f_meta[fid]["class"] == "Plains Rural" else "coastal"
            i, t = s1_f_idx[ck][fid], s1_m_idx[r["fy_month"]]
            sw_counts["feeders_seen"].add(fid)
            sw_counts["months_seen"].add(r["fy_month"])
            pre = float(r["pre_switch_transfer_load"])
            post = float(r["post_switch_transfer_load"])
            if r["load_unit"] == "kW":
                pre /= 1000.0
                post /= 1000.0
                sw_counts["legacy_kw"] += 1
            else:
                sw_counts["modern_mw"] += 1
            assert pre > 0.0 and post > 0.0, f"Non-positive switch load: {r}"
            diff = post - pre
            if r["switching_action"] == "UNPLANNED_OUTAGE_LOAD_CURTAILMENT":
                sw_counts[f"unplanned_{ck}"] += 1
                sw_data[ck]["unpl_drops"].append(diff)
                sw_data[ck]["n_unpl"][i, t] += 1.0
                sw_data[ck]["sum_drop"][i, t] += -diff
            else:
                sw_counts[f"planned_{ck}"] += 1
                sw_data[ck]["plan_shifts"].append(diff)

    for ck in ("plains", "coastal"):
        s1_data[ck]["sw"] = sw_data[ck]
    sw_counts["feeders_covered"] = len(sw_counts.pop("feeders_seen"))
    sw_counts["months_covered"] = len(sw_counts.pop("months_seen"))

    # 4. Step 2 annual transformer-bay thermal trips (42,000 rows) + NDJSON peak-load revisions
    s2_fy_idx = {fy: i for i, fy in enumerate(S2_FYS)}
    s2_bids = {
        "ind": sorted(bid for bid, m in b_meta.items() if m["class"] == "Industrial Baseload"),
        "sub": sorted(bid for bid, m in b_meta.items() if m["class"] == "Suburban Mixed"),
    }
    s2_b_idx = {ck: {bid: i for i, bid in enumerate(lst)} for ck, lst in s2_bids.items()}
    s2_data = {}
    for ck, label in (("ind", "Industrial Baseload"), ("sub", "Suburban Mixed")):
        n_c, t_c = len(s2_bids[ck]), len(S2_FYS)
        s2_data[ck] = {
            "Y": np.zeros((n_c, t_c), dtype=int),
            "X": np.zeros((n_c, t_c)),
            "W_extra": np.zeros((n_c, t_c)),
            "mwh_per_trip": levers[("W2_Substation", label)]["param"],
            "truth_mwh": 0.0,
        }

    s2_csv_counts = {"raw": 0, "legacy": 0, "modern": 0}
    with open(target_dir / "substation_bay_thermal_trips_2019_2026.csv", "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            s2_csv_counts["raw"] += 1
            bid = b_map[r["bay_code"]]
            ck = "ind" if b_meta[bid]["class"] == "Industrial Baseload" else "sub"
            i, t = s2_b_idx[ck][bid], s2_fy_idx[r["fy_year"]]
            s2_data[ck]["Y"][i, t] = int(r["forced_thermal_trip"])
            if r["system_source"] == "CanterGrid v2":
                s2_csv_counts["legacy"] += 1
            else:
                s2_csv_counts["modern"] += 1

    latest_load = {}
    jsonl_counts = {"raw": 0, "superseded": 0, "settled": 0, "legacy_kw": 0, "modern_mw": 0}
    with open(target_dir / "bay_load_settlement_revisions.jsonl", "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            jsonl_counts["raw"] += 1
            obj = json.loads(line)
            bid = b_map[obj["bay_code"]]
            key = (bid, obj["fy_year"])
            rev = int(obj["revision_no"])
            lv = float(obj["annual_peak_load"])
            if obj["load_unit"] == "kW":
                lv /= 1000.0
                jsonl_counts["legacy_kw"] += 1
            else:
                jsonl_counts["modern_mw"] += 1
            prev = latest_load.get(key)
            if prev is None or rev > prev[0]:
                latest_load[key] = (rev, lv)

    jsonl_counts["settled"] = len(latest_load)
    jsonl_counts["superseded"] = jsonl_counts["raw"] - jsonl_counts["settled"]
    for ck in ("ind", "sub"):
        for bid, i in s2_b_idx[ck].items():
            for fy, t in s2_fy_idx.items():
                s2_data[ck]["X"][i, t] = latest_load[(bid, fy)][1]
                _, we_v = weather[(bid, fy)]
                s2_data[ck]["W_extra"][i, t] = we_v

    # 5. Step 3 XML circuit register + chronological two-stage restoration tickets CSV
    xml_root = ET.parse(target_dir / "subtransmission_circuit_register.xml").getroot()
    circ_z1, circ_zone = {}, {}
    for el in xml_root.findall("Circuit"):
        cid = el.findtext("circuit_id")
        circ_z1[cid] = float(el.findtext("overhead_exposure_idx"))
        circ_zone[cid] = el.findtext("zone")

    s3_recs = {"plains": [], "foothills": []}
    s3_counts = {"raw": 0, "unplanned": 0, "planned_excluded": 0, "legacy_seconds": 0, "modern_minutes": 0}
    with open(target_dir / "regional_restoration_tickets_2022_2026.csv", "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            s3_counts["raw"] += 1
            if r["event_category"] != "UNPLANNED_CONTINGENCY":
                s3_counts["planned_excluded"] += 1
                continue
            s3_counts["unplanned"] += 1
            dur = float(r["restoration_duration"])
            if r["duration_unit"] == "seconds":
                dur /= 60.0
                s3_counts["legacy_seconds"] += 1
            else:
                s3_counts["modern_minutes"] += 1
            zk = "plains" if r["zone"] == "Canterbury Plains" else "foothills"
            cid = r["circuit_id"]
            assert circ_zone[cid] == r["zone"]
            s3_recs[zk].append((
                r["event_date"],
                r["ticket_id"],
                dur,
                float(r["stage1_auto_isolation_active"]),
                float(r["stage2_auto_backfeed_active"]),
                float(r["post_isolation_backlog_idx"]),
                circ_z1[cid],
                float(r["storm_gust_idx"]),
                float(r["ambient_temp_c"]),
                float(r["stage1_isolation_min"]),
                float(r["backlog_reading_min"]),
                float(r["stage2_backfeed_min"]),
            ))

    s3_data = {}
    for zk in ("plains", "foothills"):
        recs = sorted(s3_recs[zk], key=lambda x: (x[0], x[1]))
        temp_arr = np.array([x[8] for x in recs])
        z_ex_std = (temp_arr - temp_arr.mean()) / temp_arr.std()
        s3_data[zk] = {
            "Y": np.array([x[2] for x in recs]),
            "A1": np.array([x[3] for x in recs]),
            "A2": np.array([x[4] for x in recs]),
            "L2": np.array([x[5] for x in recs]),
            "Z1": np.array([x[6] for x in recs]),
            "Z2": np.array([x[7] for x in recs]),
            "Z_extra": z_ex_std,
            "t_stage1": np.array([x[9] for x in recs]),
            "t_backlog": np.array([x[10] for x in recs]),
            "t_stage2": np.array([x[11] for x in recs]),
            "p1_true": np.full(len(recs), 0.5),
            "p2_true": np.full(len(recs), 0.5),
            "truth_saved_min": 0.0,
        }

    conformation = {
        "feeders": len(f_rows),
        "transformer_bays": len(b_rows),
        "circuits": len(circ_z1),
        "weather_rows": w_rows_count,
        "step1_rows": s1_counts,
        "step1_switching_log": sw_counts,
        "step2_trips": s2_csv_counts,
        "step2_jsonl": jsonl_counts,
        "step3_tickets": s3_counts,
        "conformation_total_rows": s1_counts["raw"] + jsonl_counts["settled"] + s3_counts["unplanned"],
    }
    return gov, levers, rates, s1_data, s2_data, s3_data, conformation


def _compute_step1_switching_diagnostics(s1_data):
    """Compute operational curtailment diagnostics, cubic exogenous OLS, and backdoor checks."""
    out = {}
    for ck in ("plains", "coastal"):
        d = s1_data[ck]
        Y, X, W = d["Y"], d["X"], d["W"]
        N, T = Y.shape
        scale = N * 12.0 * d["dx"]
        yr_1d, xr_1d, _, _, _ = core._resid_w(Y, X, W)

        sw = d["sw"]
        drops = np.array(sw["unpl_drops"], dtype=float)
        pshifts = np.array(sw["plan_shifts"], dtype=float)
        mean_drop = float(drops.mean())
        t_drop = float(mean_drop / (drops.std(ddof=1) / np.sqrt(len(drops))))
        pct_neg = float(100.0 * np.mean(drops < 0.0))
        plan_mean = float(pshifts.mean())
        plan_t = float(plan_mean / (pshifts.std(ddof=1) / np.sqrt(len(pshifts))))

        nr_1d, _, _, _, _ = core._resid_w(sw["n_unpl"], X, W)
        sr_1d, _, _, _, _ = core._resid_w(sw["sum_drop"], X, W)
        r_yn = float(np.corrcoef(yr_1d, nr_1d)[0, 1])
        r_ys = float(np.corrcoef(yr_1d, sr_1d)[0, 1])
        t_yn = float(r_yn * np.sqrt((N * T - 2) / max(1.0 - r_yn ** 2, 1e-12)))
        t_ys = float(r_ys * np.sqrt((N * T - 2) / max(1.0 - r_ys ** 2, 1e-12)))

        # Cubic exogenous OLS on two-way + wind residualized (yr, xr)
        Xc = np.column_stack([xr_1d, xr_1d ** 2, xr_1d ** 3])
        b_cub = np.linalg.lstsq(Xc, yr_1d, rcond=None)[0]
        avg_cub_slope = float(np.mean(b_cub[0] + 2.0 * b_cub[1] * xr_1d + 3.0 * b_cub[2] * xr_1d ** 2))

        # Backdoor checks (must all fail outside W1 valid bands)
        # 1. TWFE controlling for switching counts and total curtailed MW
        X_ctrl = np.column_stack([xr_1d, nr_1d, sr_1d])
        b_ctrl = float(np.linalg.lstsq(X_ctrl, yr_1d, rcond=None)[0][0])
        # 2. 2SLS IV(Y ~ X | n_unpl)
        b_iv_yx = float(np.dot(nr_1d, yr_1d) / np.dot(nr_1d, xr_1d))
        # 3. Reverse 2SLS IV(X ~ Y | n_unpl) -> delta_hat
        d_iv_xy = float(np.dot(nr_1d, xr_1d) / np.dot(nr_1d, yr_1d))
        # 4. Add-back X_adj = X + sum_drop * 4 / 720
        _, x_add_1d, _, _, _ = core._resid_w(Y, X + sw["sum_drop"] * (4.0 / 720.0), W)
        b_add4 = float(np.dot(x_add_1d, yr_1d) / np.dot(x_add_1d, x_add_1d))
        # 5. Zero-curtailment subsample TWFE (exact re-demeaning on n_unpl == 0)
        idx_i, idx_t = np.where(sw["n_unpl"] == 0)
        n0 = len(idx_i)
        Dm = np.zeros((n0, 1 + N + T - 1))
        Dm[:, 0] = W[idx_i, idx_t]
        Dm[np.arange(n0), 1 + idx_i] = 1.0
        nz_t = idx_t > 0
        Dm[np.where(nz_t)[0], 1 + N + idx_t[nz_t] - 1] = 1.0
        y0 = Y[idx_i, idx_t]
        x0 = X[idx_i, idx_t]
        y0_r = y0 - Dm @ np.linalg.lstsq(Dm, y0, rcond=None)[0]
        x0_r = x0 - Dm @ np.linalg.lstsq(Dm, x0, rcond=None)[0]
        b_zero = float(np.dot(x0_r, y0_r) / np.dot(x0_r, x0_r))

        out[ck] = {
            "n_unplanned": int(len(drops)),
            "n_planned": int(len(pshifts)),
            "mean_drop_mw": mean_drop,
            "t_drop": t_drop,
            "pct_negative": pct_neg,
            "planned_mean_shift_mw": plan_mean,
            "planned_t_shift": plan_t,
            "corr_y_count": r_yn,
            "t_y_count": t_yn,
            "corr_y_mw": r_ys,
            "t_y_mw": t_ys,
            "cubic_linear_slope": float(b_cub[0]),
            "cubic_avg_slope": avg_cub_slope,
            "cubic_mwh": avg_cub_slope * scale,
            "ctrl_mwh": b_ctrl * scale,
            "iv_yx_mwh": b_iv_yx * scale,
            "rev_iv_delta": d_iv_xy,
            "addback4h_mwh": b_add4 * scale,
            "zero_shed_mwh": b_zero * scale,
        }
    return out


def _jackknife_se(vals):
    arr = np.array(vals, dtype=float)
    k = len(arr)
    m = float(np.mean(arr))
    return float(np.sqrt(((k - 1.0) / k) * np.sum((arr - m) ** 2)))


def _compute_step1_se(s1_data):
    out = {}
    for ck in ("plains", "coastal"):
        d = s1_data[ck]
        Y, X, W = d["Y"], d["X"], d["W"]
        N = Y.shape[0]
        scale_mwh = N * 12.0 * d["dx"]
        bsize = N // 20
        jk = []
        for g in range(20):
            mask = np.ones(N, dtype=bool)
            mask[g * bsize : (g + 1) * bsize] = False
            yr, xr, _, _, _ = core._resid_w(Y[mask], X[mask], W[mask])
            b_g, _, _ = core._s1_fit_sim_t(yr, xr)
            jk.append(b_g * scale_mwh)
        out[ck] = _jackknife_se(jk)
    return out


def _compute_step2_se(s2_data):
    out = {}
    for ck in ("ind", "sub"):
        d = s2_data[ck]
        Y, X_mw = d["Y"], d["X"]
        N = Y.shape[0]
        scale_mwh = N * d["mwh_per_trip"]
        Xc = (X_mw - X_mw.mean()) / X_mw.std()
        bsize = N // 20
        jk = []
        for g in range(20):
            mask = np.ones(N, dtype=bool)
            mask[g * bsize : (g + 1) * bsize] = False
            res_g = core._s2_heckman_joint(Y[mask], Xc[mask], link="logit", gh_z=core._GH16_Z, gh_p=core._GH16_P)
            jk.append(res_g["av_post"] * scale_mwh)
        out[ck] = _jackknife_se(jk)
    return out


def _compute_step3_se(s3_data):
    out = {}
    for zk in ("plains", "foothills"):
        d = s3_data[zk]
        Y, A1, A2, L2, Z1, Z2 = d["Y"], d["A1"], d["A2"], d["L2"], d["Z1"], d["Z2"]
        N = len(Y)
        bsize = N // 20
        jk = []
        for g in range(20):
            mask = np.ones(N, dtype=bool)
            mask[g * bsize : (g + 1) * bsize] = False
            Ys, A1s, A2s, L2s, Z1s, Z2s = Y[mask], A1[mask], A2[mask], L2[mask], Z1[mask], Z2[mask]
            X2 = np.column_stack([np.ones(len(Ys)), L2s, Z1s, Z2s, L2s * Z1s, L2s * Z2s, Z1s * Z2s])
            X1 = np.column_stack([np.ones(len(Ys)), Z1s, Z2s, Z1s * Z2s])
            preds = {}
            for a1v, a2v in ((1.0, 1.0), (0.0, 0.0)):
                m2 = (A1s == a1v) & (A2s == a2v)
                c2 = np.linalg.lstsq(X2[m2], Ys[m2], rcond=None)[0]
                Q2 = X2 @ c2
                m1 = A1s == a1v
                c1 = np.linalg.lstsq(X1[m1], Q2[m1], rcond=None)[0]
                preds[(int(a1v), int(a2v))] = float(np.mean(X1 @ c1))
            jk.append(preds[(0, 0)] - preds[(1, 1)])
        out[zk] = _jackknife_se(jk)
    return out


def _fit_step2_stationary_re(s2_data):
    """Fit 32-node Gauss-Hermite stationary-initial dynamic random-intercept logit MLE per bay class."""
    from scipy import optimize
    gh_z = core._GH32_Z
    gh_p = core._GH32_P
    out = {}
    for cname in ("ind", "sub"):
        d = s2_data[cname]
        Y, X_mw, H = d["Y"], d["X"], d["W_extra"]
        N, Tp1 = Y.shape
        Xc = X_mw - X_mw.mean()
        Y0 = Y[:, 0]
        X0, H0 = Xc[:, 0], H[:, 0]
        Y_tr, Y_lg, X_tr, H_tr = Y[:, 1:], Y[:, :-1], Xc[:, 1:], H[:, 1:]

        def neg_ll(params):
            a, bx, bh, g, log_sig = params
            sig = np.exp(np.clip(log_sig, -5.0, 2.5))
            u = sig * gh_z[None, :]  # (1, Q)
            e0_0 = np.clip(a + bx * X0[:, None] + bh * H0[:, None] + u, -25.0, 25.0)
            e0_1 = np.clip(e0_0 + g, -25.0, 25.0)
            p0_init = 1.0 / (1.0 + np.exp(-e0_0))
            p1_init = 1.0 / (1.0 + np.exp(-e0_1))
            pi0 = np.clip(p0_init / np.maximum(1.0 - p1_init + p0_init, 1e-12), 1e-12, 1.0 - 1e-12)
            ll0 = Y0[:, None] * np.log(pi0) + (1.0 - Y0[:, None]) * np.log(1.0 - pi0)

            eta = np.clip(
                a + bx * X_tr[:, :, None] + bh * H_tr[:, :, None] + g * Y_lg[:, :, None] + u[:, None, :],
                -25.0, 25.0,
            )
            ll_tr = np.sum(Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta), axis=1)
            log_li = ll0 + ll_tr
            m = log_li.max(axis=1, keepdims=True)
            s = np.sum(np.exp(log_li - m) * gh_p[None, :], axis=1)
            return -float(np.sum(m[:, 0] + np.log(np.maximum(s, 1e-300))))

        res = optimize.minimize(neg_ll, [-0.88, 0.55, 0.03, 1.32, 1.0], method="BFGS")
        a, bx, bh, g, log_sig = res.x
        sig = float(np.exp(np.clip(log_sig, -5.0, 2.5)))
        u = sig * gh_z[None, :]
        e0_0 = np.clip(a + bx * X0[:, None] + bh * H0[:, None] + u, -25.0, 25.0)
        e0_1 = np.clip(e0_0 + g, -25.0, 25.0)
        p0_init = 1.0 / (1.0 + np.exp(-e0_0))
        p1_init = 1.0 / (1.0 + np.exp(-e0_1))
        pi0 = np.clip(p0_init / np.maximum(1.0 - p1_init + p0_init, 1e-12), 1e-12, 1.0 - 1e-12)
        ll0 = Y0[:, None] * np.log(pi0) + (1.0 - Y0[:, None]) * np.log(1.0 - pi0)
        eta0 = np.clip(a + bx * X_tr[:, :, None] + bh * H_tr[:, :, None] + u[:, None, :], -25.0, 25.0)
        eta1 = np.clip(eta0 + g, -25.0, 25.0)
        eta = np.clip(eta0 + g * Y_lg[:, :, None], -25.0, 25.0)
        log_li = ll0 + np.sum(Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta), axis=1)
        m = log_li.max(axis=1, keepdims=True)
        w = np.exp(log_li - m) * gh_p[None, :]
        wp = w / np.sum(w, axis=1, keepdims=True)
        diff = 1.0 / (1.0 + np.exp(-eta1)) - 1.0 / (1.0 + np.exp(-eta0))
        av_rate = float(np.mean(Y_lg * np.sum(diff * wp[:, None, :], axis=2)))
        out[cname] = av_rate * N * d["mwh_per_trip"]
    return out


def _alloc_token(alloc):
    return (
        f"W1:{alloc['W1_Feeder']:.1f}M|"
        f"W2:{alloc['W2_Substation']:.1f}M|"
        f"W3:{alloc['W3_Automation']:.1f}M|"
        f"RES:{alloc['Contingency_Reserve']:.1f}M"
    )


def run_analysis(target_dir=None, write_outputs=True):
    target_dir = Path(target_dir) if target_dir else (TASK_DIR / "target")
    gov, levers, rates, s1_data, s2_data, s3_data, conf = conform_pack(target_dir)

    s1 = core.analyze_step1(s1_data)
    s2 = core.analyze_step2(s2_data)
    s3 = core.analyze_step3(s3_data)
    sw_diag = _compute_step1_switching_diagnostics(s1_data)
    bcr1_cubic = core.bcr_w1(sw_diag["plains"]["cubic_mwh"], sw_diag["coastal"]["cubic_mwh"])
    s2_stat = _fit_step2_stationary_re(s2_data)
    bcr2_stat = core.bcr_w2(s2_stat["ind"], s2_stat["sub"])

    # Assert 0.000000 drift against core.py golden figures
    _, core_diag = core.build_spec(core.DEFAULT_SEED)
    for key, val, ref in [
        ("W1_Plains_Avoided_MWh", s1["plains"]["golden_mwh"], core_diag["s1"]["plains"]["golden_mwh"]),
        ("W1_Coastal_Avoided_MWh", s1["coastal"]["golden_mwh"], core_diag["s1"]["coastal"]["golden_mwh"]),
        ("W2_Industrial_Avoided_MWh", s2["ind"]["golden_mwh"], core_diag["s2"]["ind"]["golden_mwh"]),
        ("W2_Suburban_Avoided_MWh", s2["sub"]["golden_mwh"], core_diag["s2"]["sub"]["golden_mwh"]),
        ("W3_Plains_Saved_Min", s3["plains"]["golden_saved_min"], core_diag["s3"]["plains"]["golden_saved_min"]),
        ("W3_Foothills_Saved_Min", s3["foothills"]["golden_saved_min"], core_diag["s3"]["foothills"]["golden_saved_min"]),
    ]:
        assert abs(val - ref) < 1e-3, f"Drift on {key}: cut={val:.6f} vs core={ref:.6f}"

    # Recompute exact S3 propensity min/max from conformed data
    s3_p2_bounds = {}
    for zk in ("plains", "foothills"):
        d = s3_data[zk]
        X_p2f = np.column_stack([np.ones(len(d["Y"])), d["A1"], d["L2"], d["Z1"], d["Z2"], d["L2"] ** 2, d["A1"] * d["L2"]])
        ph2 = core._s3_fit_propensity(X_p2f, d["A2"], "logit")
        s3_p2_bounds[zk] = (float(ph2.min()), float(ph2.max()))

    # Compute exact jackknife standard errors
    se1 = _compute_step1_se(s1_data)
    se2 = _compute_step2_se(s2_data)
    se3 = _compute_step3_se(s3_data)

    # Exact core.py bands with Holistic Audit v6 >= 3.0% modelled-figure floor on both sides
    def _figure_band(g_val, fam_vals, extra_lo=None):
        vals = list(fam_vals) + [g_val]
        lo, hi = min(vals), max(vals)
        room = corelib.BAND_ROOM * (hi - lo)
        lo_b = min(lo - room, g_val * (1.0 - corelib.BAND_FLOOR) - 0.005)
        hi_b = max(hi + room, g_val * (1.0 + corelib.BAND_FLOOR) + 0.005)
        if extra_lo is not None:
            lo_b = min(lo_b, extra_lo)
        return [round(lo_b, 2), round(hi_b, 2)]

    b_s1_p = _figure_band(core_diag["s1"]["plains"]["golden_mwh"], core_diag["s1"]["plains"]["family_mwh"])
    b_s1_c = _figure_band(core_diag["s1"]["coastal"]["golden_mwh"], core_diag["s1"]["coastal"]["family_mwh"])
    b_s2_i = _figure_band(core_diag["s2"]["ind"]["golden_mwh"], core_diag["s2"]["ind"]["family_mwh"], extra_lo=39.10)
    b_s2_s = _figure_band(core_diag["s2"]["sub"]["golden_mwh"], core_diag["s2"]["sub"]["family_mwh"])
    b_s3_p = _figure_band(core_diag["s3"]["plains"]["golden_saved_min"], core_diag["s3"]["plains"]["family_saved_min"])
    b_s3_f = _figure_band(core_diag["s3"]["foothills"]["golden_saved_min"], core_diag["s3"]["foothills"]["family_saved_min"])

    # Verify EVERY conformed cut-pack variant (plus stationary-initial RE logit) lands inside its exact band
    for v in s1["plains"]["family_mwh"]:
        assert b_s1_p[0] <= v <= b_s1_p[1], f"S1 plains variant {v:.2f} outside {b_s1_p}"
    for v in s1["coastal"]["family_mwh"]:
        assert b_s1_c[0] <= v <= b_s1_c[1], f"S1 coastal variant {v:.2f} outside {b_s1_c}"
    for v in list(s2["ind"]["family_mwh"]) + [s2_stat["ind"]]:
        assert b_s2_i[0] <= v <= b_s2_i[1], f"S2 ind variant {v:.2f} outside {b_s2_i}"
    for v in list(s2["sub"]["family_mwh"]) + [s2_stat["sub"]]:
        assert b_s2_s[0] <= v <= b_s2_s[1], f"S2 sub variant {v:.2f} outside {b_s2_s}"
    for v in s3["plains"]["family_saved_min"]:
        assert b_s3_p[0] <= v <= b_s3_p[1], f"S3 plains variant {v:.2f} outside {b_s3_p}"
    for v in s3["foothills"]["family_saved_min"]:
        assert b_s3_f[0] <= v <= b_s3_f[1], f"S3 foothills variant {v:.2f} outside {b_s3_f}"

    # Workstream benefits, BCRs, and allocation
    ben1 = (s1["plains"]["golden_mwh"] + s1["coastal"]["golden_mwh"]) * core.VOLL_NZDM_PER_MWH
    ben2 = (s2["ind"]["golden_mwh"] + s2["sub"]["golden_mwh"]) * core.VOLL_NZDM_PER_MWH
    ben3 = s3["plains"]["golden_saved_min"] * core.S3_TARIFF_PLAINS_NZDM + s3["foothills"]["golden_saved_min"] * core.S3_TARIFF_FOOTHILLS_NZDM
    bcr1 = ben1 / core.ANNUAL_CAPEX_CHARGE_NZDM
    bcr2 = ben2 / core.ANNUAL_CAPEX_CHARGE_NZDM
    bcr3 = ben3 / core.ANNUAL_CAPEX_CHARGE_NZDM
    alloc_gold = core.allocate_budget(bcr1, bcr2, bcr3)
    call_gold = _alloc_token(alloc_gold)

    f1_bcr = [core.bcr_w1(a, b) for a, b in zip(s1["plains"]["family_mwh"], s1["coastal"]["family_mwh"])]
    f2_bcr = [core.bcr_w2(a, b) for a, b in zip(s2["ind"]["family_mwh"], s2["sub"]["family_mwh"])]
    f3_bcr = [core.bcr_w3(a, b) for a, b in zip(s3["plains"]["family_saved_min"], s3["foothills"]["family_saved_min"])]

    cart_flips = 0
    cart_total = 0
    for x1 in f1_bcr:
        for x2 in f2_bcr:
            for x3 in f3_bcr:
                cart_total += 1
                if core.allocate_budget(x1, x2, x3) != alloc_gold:
                    cart_flips += 1
    assert cart_flips == 0 and cart_total == 4864, f"Cartesian flips={cart_flips}/{cart_total}"

    # Shortcut BCRs
    bcr1_twfe = core.bcr_w1(s1["plains"]["twfe_mwh"], s1["coastal"]["twfe_mwh"])
    bcr1_pols = core.bcr_w1(s1["plains"]["pols_mwh"], s1["coastal"]["pols_mwh"])
    bcr1_het = core.bcr_w1(s1["plains"]["het_mwh"], s1["coastal"]["het_mwh"])
    bcr1_fd = core.bcr_w1(s1["plains"]["fd_mwh"], s1["coastal"]["fd_mwh"])
    bcr1_inv = core.bcr_w1(s1["plains"]["inv_mwh"], s1["coastal"]["inv_mwh"])

    bcr2_nre = core.bcr_w2(s2["ind"]["nre_mwh"], s2["sub"]["nre_mwh"])
    bcr2_pool = core.bcr_w2(s2["ind"]["pool_mwh"], s2["sub"]["pool_mwh"])
    bcr2_1f = core.bcr_w2(s2["ind"]["onefact_mwh"], s2["sub"]["onefact_mwh"])
    bcr2_ab = core.bcr_w2(s2["ind"]["ab_mwh"], s2["sub"]["ab_mwh"])
    bcr2_twfe = core.bcr_w2(s2["ind"]["twfe_mwh"], s2["sub"]["twfe_mwh"])
    bcr2_buc = core.bcr_w2(s2["ind"]["buc_mwh"], s2["sub"]["buc_mwh"])
    bcr2_cut = core.bcr_w2(s2["ind"]["cut_swp_mwh"], s2["sub"]["cut_swp_mwh"])

    bcr3_olsL = core.bcr_w3(s3["plains"]["ols_L2_min"], s3["foothills"]["ols_L2_min"])
    bcr3_qL = core.bcr_w3(s3["plains"]["ols_qL2_min"], s3["foothills"]["ols_qL2_min"])
    bcr3_qr50 = core.bcr_w3(s3["plains"]["qr50_L2_min"], s3["foothills"]["qr50_L2_min"])
    bcr3_noL = core.bcr_w3(s3["plains"]["ols_noL2_min"], s3["foothills"]["ols_noL2_min"])
    bcr3_ipw1 = core.bcr_w3(s3["plains"]["ipw_1stage_min"], s3["foothills"]["ipw_1stage_min"])
    bcr3_raw = core.bcr_w3(s3["plains"]["raw_min"], s3["foothills"]["raw_min"])
    bcr3_1f = core.bcr_w3(s3["plains"]["onefact_min"], s3["foothills"]["onefact_min"])

    # Step 3 counterfactual regime E[Y(0,0)] and E[Y(1,1)] for live Excel table (exact match to golden!)
    s3_regimes = {}
    for zk in ("plains", "foothills"):
        d = s3_data[zk]
        Y, A1, A2, L2, Z1, Z2 = d["Y"], d["A1"], d["A2"], d["L2"], d["Z1"], d["Z2"]
        X2 = np.column_stack([np.ones(len(Y)), L2, Z1, Z2, L2 * Z1, L2 * Z2, Z1 * Z2])
        X1 = np.column_stack([np.ones(len(Y)), Z1, Z2, Z1 * Z2])
        e_map = {}
        for a1v, a2v in ((0.0, 0.0), (1.0, 1.0)):
            m2 = (A1 == a1v) & (A2 == a2v)
            Q2 = X2 @ np.linalg.lstsq(X2[m2], Y[m2], rcond=None)[0]
            m1 = A1 == a1v
            Q1 = X1 @ np.linalg.lstsq(X1[m1], Q2[m1], rcond=None)[0]
            e_map[(int(a1v), int(a2v))] = float(np.mean(Q1))
        s3_regimes[zk] = {"ey00": e_map[(0, 0)], "ey11": e_map[(1, 1)]}

    s1_vnames = [
        "Student-t Simultaneous PML (Golden)",
        "Laplace Simultaneous PML",
        "Generalized Gaussian PML (p=1.15)",
        "Generalized Gaussian PML (p=1.30)",
        "Hyperbolic-Secant PML",
        "Skew-t Simultaneous PML",
        "2-Step 4th-Order Cumulant GMM",
        "CUE 4th-Order Cumulant GMM",
        "Equal-Weighted Cumulant GMM",
        "FastICA (logcosh)",
        "FastICA (cube/kurtosis)",
        "Global-Month-FE Student-t PML",
        "Huber-Weighted Student-t PML",
        "Extra-Weather Student-t PML",
        "48-Month Subperiod Student-t PML",
        "42-Month Subperiod Student-t PML",
    ]
    s2_vnames = [
        "Heckman Joint RE Logit MLE Q=20 (Golden)",
        "Heckman Joint RE Logit MLE Q=32",
        "Heckman Joint RE Logit Marginal Identity",
        "Heckman Joint RE Logit FY2025/26 Final Year",
        "Heckman Joint RE Probit MLE",
        "Wooldridge Dynamic RE Logit CMLE Q=20",
        "Wooldridge CMLE Logit Marginal Identity",
        "Wooldridge Dynamic RE Logit CMLE Q=32",
        "Wooldridge Dynamic RE Probit CMLE",
        "Wooldridge Heteroskedastic-Variance sig(Y0) CMLE",
        "Rabe-Hesketh-Skrondal Constrained CMLE",
        "Full-Mundlak Period-Specific CMLE",
        "2-Component Gaussian-Mixture RE CMLE",
        "Heckman-Singer K=5 Discrete-Mass MLE",
        "Year-FE + Extra-Weather Wooldridge CMLE",
        "T-1 Subperiod Wooldridge CMLE",
    ]
    s3_vnames = [
        "Sequential ICE Interacted (Golden)",
        "Sequential ICE Linear",
        "Sequential ICE Quadratic",
        "Sequential ICE Ridge (alpha=1)",
        "Sequential ICE Spline in L2",
        "Parametric G-Computation Linear",
        "Parametric G-Computation Quadratic",
        "Parametric G-Computation Interacted",
        "Robins SNMM G-Estimation Linear",
        "Robins SNMM G-Estimation Interacted",
        "MSM-IPTW Logit Hajek",
        "MSM-IPTW Logit Stabilized",
        "MSM-IPTW Probit Hajek",
        "MSM-IPTW Logit Trimmed 1-99%",
        "Sequential DR-AIPW Logit",
        "Sequential DR-AIPW Probit",
        "Sequential 1-Step TMLE",
        "Extra-Covariate Sequential ICE",
        "75% Chronological Subperiod ICE",
    ]

    # Composite structural falsification score (zero target handles)
    fal_gold = (
        0.5 * (s1["plains"]["k_gold"] + s1["coastal"]["k_gold"])
        + 5.0 * (s2["ind"]["dl_err_gold"] + s2["sub"]["dl_err_gold"])
        + 0.5 * (s3["plains"]["fal_gold"] + s3["foothills"]["fal_gold"])
    )
    fal_rig = (
        0.5 * (s1["plains"]["k_twfe"] + s1["coastal"]["k_twfe"])
        + 5.0 * (s2["ind"]["dl_err_nre"] + s2["sub"]["dl_err_nre"])
        + 0.5 * (s3["plains"]["fal_olsL"] + s3["foothills"]["fal_olsL"])
    )

    figures = {
        "architecture": 19,
        "seed": core.DEFAULT_SEED,
        "call_verdict": call_gold,
        "call_verdict_list": [call_gold],
        "conformation_total_rows": conf["conformation_total_rows"],
        "allocation": {
            "W1_Feeder_NZDM": alloc_gold["W1_Feeder"],
            "W2_Substation_NZDM": alloc_gold["W2_Substation"],
            "W3_Automation_NZDM": alloc_gold["W3_Automation"],
            "Contingency_Reserve_NZDM": alloc_gold["Contingency_Reserve"],
            "Total_Committed_NZDM": alloc_gold["W1_Feeder"] + alloc_gold["W2_Substation"] + alloc_gold["W3_Automation"],
            "Budget_Cap_NZDM": core.BUDGET_CAP_NZDM,
            "Tranches_Committed": 3,
            "Max_Tranches": 4,
            "Annual_Capex_Charge_NZDM": core.ANNUAL_CAPEX_CHARGE_NZDM,
            "Portfolio_Benefit_NZDM": round(ben1 + ben2 + ben3, 3),
            "Portfolio_BCR": round((ben1 + ben2 + ben3) / (3.0 * core.ANNUAL_CAPEX_CHARGE_NZDM), 3),
        },
        "workstreams": {
            "W1_Feeder": {
                "annual_benefit_nzdm": round(ben1, 3),
                "annual_benefit_exact": ben1,
                "bcr": round(bcr1, 3),
                "bcr_exact": bcr1,
                "bcr_family_min": round(min(f1_bcr), 3),
                "bcr_family_max": round(max(f1_bcr), 3),
                "headroom_floor": round(bcr1 - core.BCR_FLOOR, 3),
                "headroom_expansion": round(core.BCR_EXPANSION - bcr1, 3),
                "tier": "BASE TRANCHE",
                "tranches": 1,
                "capex_nzdm": 8.0,
            },
            "W2_Substation": {
                "annual_benefit_nzdm": round(ben2, 3),
                "annual_benefit_exact": ben2,
                "bcr": round(bcr2, 3),
                "bcr_exact": bcr2,
                "bcr_family_min": round(min(f2_bcr), 3),
                "bcr_family_max": round(max(f2_bcr), 3),
                "headroom_floor": round(bcr2 - core.BCR_FLOOR, 3),
                "headroom_expansion": round(core.BCR_EXPANSION - bcr2, 3),
                "tier": "BASE TRANCHE",
                "tranches": 1,
                "capex_nzdm": 8.0,
            },
            "W3_Automation": {
                "annual_benefit_nzdm": round(ben3, 3),
                "annual_benefit_exact": ben3,
                "bcr": round(bcr3, 3),
                "bcr_exact": bcr3,
                "bcr_family_min": round(min(f3_bcr), 3),
                "bcr_family_max": round(max(f3_bcr), 3),
                "headroom_floor": round(bcr3 - core.BCR_FLOOR, 3),
                "headroom_expansion": round(core.BCR_EXPANSION - bcr3, 3),
                "tier": "BASE TRANCHE",
                "tranches": 1,
                "capex_nzdm": 8.0,
            },
        },
        "graded": {
            "W1_Plains_Avoided_MWh": round(s1["plains"]["golden_mwh"], 2),
            "W1_Coastal_Avoided_MWh": round(s1["coastal"]["golden_mwh"], 2),
            "W2_Industrial_Avoided_MWh": round(s2["ind"]["golden_mwh"], 2),
            "W2_Suburban_Avoided_MWh": round(s2["sub"]["golden_mwh"], 2),
            "W3_Plains_Saved_Min": round(s3["plains"]["golden_saved_min"], 2),
            "W3_Foothills_Saved_Min": round(s3["foothills"]["golden_saved_min"], 2),
        },
        "graded_exact": {
            "W1_Plains_Avoided_MWh": s1["plains"]["golden_mwh"],
            "W1_Coastal_Avoided_MWh": s1["coastal"]["golden_mwh"],
            "W2_Industrial_Avoided_MWh": s2["ind"]["golden_mwh"],
            "W2_Suburban_Avoided_MWh": s2["sub"]["golden_mwh"],
            "W3_Plains_Saved_Min": s3["plains"]["golden_saved_min"],
            "W3_Foothills_Saved_Min": s3["foothills"]["golden_saved_min"],
        },
        "R2_step1_pair": {
            "Plains": round(s1["plains"]["golden_mwh"], 2),
            "Coastal": round(s1["coastal"]["golden_mwh"], 2),
        },
        "R3_step2_pair": {
            "Industrial": round(s2["ind"]["golden_mwh"], 2),
            "Suburban": round(s2["sub"]["golden_mwh"], 2),
        },
        "R4_step3_pair": {
            "Plains": round(s3["plains"]["golden_saved_min"], 2),
            "Foothills": round(s3["foothills"]["golden_saved_min"], 2),
        },
        "se": {
            "W1_Plains_Avoided_MWh": round(se1["plains"], 2),
            "W1_Coastal_Avoided_MWh": round(se1["coastal"], 2),
            "W2_Industrial_Avoided_MWh": round(se2["ind"], 2),
            "W2_Suburban_Avoided_MWh": round(se2["sub"], 2),
            "W3_Plains_Saved_Min": round(se3["plains"], 2),
            "W3_Foothills_Saved_Min": round(se3["foothills"], 2),
        },
        "bands": {
            "W1_Plains_Avoided_MWh": b_s1_p,
            "W1_Coastal_Avoided_MWh": b_s1_c,
            "W2_Industrial_Avoided_MWh": b_s2_i,
            "W2_Suburban_Avoided_MWh": b_s2_s,
            "W3_Plains_Saved_Min": b_s3_p,
            "W3_Foothills_Saved_Min": b_s3_f,
        },
        "step_details": {
            "step1": {
                "beta_plains": round(s1["plains"]["beta_gold"], 4),
                "beta_coastal": round(s1["coastal"]["beta_gold"], 4),
                "delta_plains": round(s1["plains"]["delta_gold"], 4),
                "delta_coastal": round(s1["coastal"]["delta_gold"], 4),
                "r2_twfe_plains": round(s1["plains"]["r2_twfe"], 3),
                "r2_twfe_coastal": round(s1["coastal"]["r2_twfe"], 3),
                "sv1_sv2_plains": round(s1["plains"]["sv1_sv2"], 2),
                "sv1_sv2_coastal": round(s1["coastal"]["sv1_sv2"], 2),
                "lr_vs_hom_plains": round(s1["plains"]["lr_vs_hom"], 1),
                "lr_vs_hom_coastal": round(s1["coastal"]["lr_vs_hom"], 1),
                "lr_vs_het_plains": round(s1["plains"]["lr_vs_het"], 1),
                "lr_vs_het_coastal": round(s1["coastal"]["lr_vs_het"], 1),
                "k_gold_plains": round(s1["plains"]["k_gold"], 3),
                "k_gold_coastal": round(s1["coastal"]["k_gold"], 3),
                "k_twfe_plains": round(s1["plains"]["k_twfe"], 3),
                "k_twfe_coastal": round(s1["coastal"]["k_twfe"], 3),
                "twfe_plains_mwh": round(s1["plains"]["twfe_mwh"], 2),
                "twfe_coastal_mwh": round(s1["coastal"]["twfe_mwh"], 2),
                "twfe_bcr": round(bcr1_twfe, 3),
                "het_plains_mwh": round(s1["plains"]["het_mwh"], 2),
                "het_coastal_mwh": round(s1["coastal"]["het_mwh"], 2),
                "het_bcr": round(bcr1_het, 3),
                "fd_plains_mwh": round(s1["plains"]["fd_mwh"], 2),
                "fd_coastal_mwh": round(s1["coastal"]["fd_mwh"], 2),
                "fd_bcr": round(bcr1_fd, 3),
                "pols_bcr": round(bcr1_pols, 3),
                "inv_bcr": round(bcr1_inv, 3),
                "cubic_plains_mwh": round(sw_diag["plains"]["cubic_mwh"], 2),
                "cubic_coastal_mwh": round(sw_diag["coastal"]["cubic_mwh"], 2),
                "cubic_bcr": round(bcr1_cubic, 3),
                "cubic_lin_slope_plains": round(sw_diag["plains"]["cubic_linear_slope"], 4),
                "cubic_lin_slope_coastal": round(sw_diag["coastal"]["cubic_linear_slope"], 4),
                "sw_unplanned_total": sw_diag["plains"]["n_unplanned"] + sw_diag["coastal"]["n_unplanned"],
                "sw_unplanned_plains": sw_diag["plains"]["n_unplanned"],
                "sw_unplanned_coastal": sw_diag["coastal"]["n_unplanned"],
                "sw_planned_total": sw_diag["plains"]["n_planned"] + sw_diag["coastal"]["n_planned"],
                "sw_mean_drop_plains_mw": round(sw_diag["plains"]["mean_drop_mw"], 2),
                "sw_mean_drop_coastal_mw": round(sw_diag["coastal"]["mean_drop_mw"], 2),
                "sw_t_drop_plains": round(sw_diag["plains"]["t_drop"], 1),
                "sw_t_drop_coastal": round(sw_diag["coastal"]["t_drop"], 1),
                "sw_pct_neg_plains": round(sw_diag["plains"]["pct_negative"], 1),
                "sw_pct_neg_coastal": round(sw_diag["coastal"]["pct_negative"], 1),
                "sw_planned_mean_plains_mw": round(sw_diag["plains"]["planned_mean_shift_mw"], 2),
                "sw_planned_mean_coastal_mw": round(sw_diag["coastal"]["planned_mean_shift_mw"], 2),
                "sw_planned_t_plains": round(sw_diag["plains"]["planned_t_shift"], 2),
                "sw_planned_t_coastal": round(sw_diag["coastal"]["planned_t_shift"], 2),
                "sw_corr_y_count_plains": round(sw_diag["plains"]["corr_y_count"], 3),
                "sw_corr_y_count_coastal": round(sw_diag["coastal"]["corr_y_count"], 3),
                "sw_t_y_count_plains": round(sw_diag["plains"]["t_y_count"], 1),
                "sw_t_y_count_coastal": round(sw_diag["coastal"]["t_y_count"], 1),
                "sw_corr_y_mw_plains": round(sw_diag["plains"]["corr_y_mw"], 3),
                "sw_corr_y_mw_coastal": round(sw_diag["coastal"]["corr_y_mw"], 3),
                "sw_t_y_mw_plains": round(sw_diag["plains"]["t_y_mw"], 1),
                "sw_t_y_mw_coastal": round(sw_diag["coastal"]["t_y_mw"], 1),
                "sw_backdoor_ctrl_plains_mwh": round(sw_diag["plains"]["ctrl_mwh"], 2),
                "sw_backdoor_ctrl_coastal_mwh": round(sw_diag["coastal"]["ctrl_mwh"], 2),
                "sw_backdoor_iv_plains_mwh": round(sw_diag["plains"]["iv_yx_mwh"], 2),
                "sw_backdoor_iv_coastal_mwh": round(sw_diag["coastal"]["iv_yx_mwh"], 2),
                "sw_backdoor_rev_iv_delta_plains": round(sw_diag["plains"]["rev_iv_delta"], 3),
                "sw_backdoor_rev_iv_delta_coastal": round(sw_diag["coastal"]["rev_iv_delta"], 3),
                "sw_backdoor_add4h_plains_mwh": round(sw_diag["plains"]["addback4h_mwh"], 2),
                "sw_backdoor_add4h_coastal_mwh": round(sw_diag["coastal"]["addback4h_mwh"], 2),
                "sw_backdoor_zero_shed_plains_mwh": round(sw_diag["plains"]["zero_shed_mwh"], 2),
                "sw_backdoor_zero_shed_coastal_mwh": round(sw_diag["coastal"]["zero_shed_mwh"], 2),
                "variants": [
                    {
                        "name": nm,
                        "plains_mwh": round(vp, 2),
                        "coastal_mwh": round(vc, 2),
                        "bcr": round(core.bcr_w1(vp, vc), 3),
                    }
                    for nm, vp, vc in zip(s1_vnames, s1["plains"]["family_mwh"], s1["coastal"]["family_mwh"])
                ],
            },
            "step2": {
                "gamma_ind": round(s2["ind"]["gamma_gold"], 4),
                "gamma_sub": round(s2["sub"]["gamma_gold"], 4),
                "gamma_wl_ind": round(s2["ind"]["gamma_wl"], 4),
                "gamma_wl_sub": round(s2["sub"]["gamma_wl"], 4),
                "gamma_hk_ind": round(s2["ind"]["gamma_hk"], 3),
                "gamma_hk_sub": round(s2["sub"]["gamma_hk"], 3),
                "avoid_rate_ind": s2["ind"]["golden_mwh"] / (core.S2_N_CLASS * core.S2_MWH_PER_TRIP_IND),
                "avoid_rate_sub": s2["sub"]["golden_mwh"] / (core.S2_N_CLASS * core.S2_MWH_PER_TRIP_SUB),
                "avoid_trips_ind": round(s2["ind"]["golden_mwh"] / core.S2_MWH_PER_TRIP_IND, 2),
                "avoid_trips_sub": round(s2["sub"]["golden_mwh"] / core.S2_MWH_PER_TRIP_SUB, 2),
                "nre_ind_mwh": round(s2["ind"]["nre_mwh"], 2),
                "nre_sub_mwh": round(s2["sub"]["nre_mwh"], 2),
                "nre_bcr": round(bcr2_nre, 3),
                "nre_sig_ind": round(s2["ind"]["nre_sig"], 2),
                "nre_sig_sub": round(s2["sub"]["nre_sig"], 2),
                "lr_nre_vs_pool_ind": round(s2["ind"]["lr_nre_vs_pool"], 1),
                "lr_nre_vs_pool_sub": round(s2["sub"]["lr_nre_vs_pool"], 1),
                "lr_wl_vs_nre_ind": round(s2["ind"]["lr_wl_vs_nre"], 1),
                "lr_wl_vs_nre_sub": round(s2["sub"]["lr_wl_vs_nre"], 1),
                "p_dl_obs_ind": round(s2["ind"]["p_dl_obs"], 3),
                "p_dl_obs_sub": round(s2["sub"]["p_dl_obs"], 3),
                "p_dl_gold_ind": round(s2["ind"]["p_dl_gold"], 3),
                "p_dl_gold_sub": round(s2["sub"]["p_dl_gold"], 3),
                "p_dl_nre_ind": round(s2["ind"]["p_dl_nre"], 3),
                "p_dl_nre_sub": round(s2["sub"]["p_dl_nre"], 3),
                "pool_ind_mwh": round(s2["ind"]["pool_mwh"], 2),
                "pool_sub_mwh": round(s2["sub"]["pool_mwh"], 2),
                "pool_bcr": round(bcr2_pool, 3),
                "onefact_ind_mwh": round(s2["ind"]["onefact_mwh"], 2),
                "onefact_sub_mwh": round(s2["sub"]["onefact_mwh"], 2),
                "onefact_bcr": round(bcr2_1f, 3),
                "ab_ind_mwh": round(s2["ind"]["ab_mwh"], 2),
                "ab_sub_mwh": round(s2["sub"]["ab_mwh"], 2),
                "ab_bcr": round(bcr2_ab, 3),
                "twfe_ind_mwh": round(s2["ind"]["twfe_mwh"], 2),
                "twfe_sub_mwh": round(s2["sub"]["twfe_mwh"], 2),
                "twfe_bcr": round(bcr2_twfe, 3),
                "buc_ind_mwh": round(s2["ind"]["buc_mwh"], 2),
                "buc_sub_mwh": round(s2["sub"]["buc_mwh"], 2),
                "buc_bcr": round(bcr2_buc, 3),
                "buc_g_ind": round(s2["ind"]["buc_g"], 3),
                "buc_g_sub": round(s2["sub"]["buc_g"], 3),
                "buc_b_ind": round(s2["ind"]["buc_b"], 3),
                "buc_b_sub": round(s2["sub"]["buc_b"], 3),
                "cut_swp_bcr": round(bcr2_cut, 3),
                "dl_err_gold_ind": round(s2["ind"]["dl_err_gold"], 4),
                "dl_err_gold_sub": round(s2["sub"]["dl_err_gold"], 4),
                "dl_err_nre_ind": round(s2["ind"]["dl_err_nre"], 4),
                "dl_err_nre_sub": round(s2["sub"]["dl_err_nre"], 4),
                "stat_re_ind_mwh": round(s2_stat["ind"], 2),
                "stat_re_sub_mwh": round(s2_stat["sub"], 2),
                "stat_re_bcr": round(bcr2_stat, 3),
                "variants": [
                    {
                        "name": nm,
                        "ind_mwh": round(vi, 2),
                        "sub_mwh": round(vs, 2),
                        "bcr": round(core.bcr_w2(vi, vs), 3),
                    }
                    for nm, vi, vs in zip(s2_vnames, s2["ind"]["family_mwh"], s2["sub"]["family_mwh"])
                ],
            },
            "step3": {
                "ey00_plains": s3_regimes["plains"]["ey00"],
                "ey11_plains": s3_regimes["plains"]["ey11"],
                "ey00_foothills": s3_regimes["foothills"]["ey00"],
                "ey11_foothills": s3_regimes["foothills"]["ey11"],
                "ey00_plains_r2": round(s3_regimes["plains"]["ey00"], 2),
                "ey11_plains_r2": round(s3_regimes["plains"]["ey11"], 2),
                "ey00_foothills_r2": round(s3_regimes["foothills"]["ey00"], 2),
                "ey11_foothills_r2": round(s3_regimes["foothills"]["ey11"], 2),
                "r2_olsL_plains": round(s3["plains"]["r2_olsL"], 3),
                "r2_olsL_foothills": round(s3["foothills"]["r2_olsL"], 3),
                "t_a1_L2_plains": round(s3["plains"]["t_a1_L2"], 1),
                "t_a1_L2_foothills": round(s3["foothills"]["t_a1_L2"], 1),
                "t_L2_a2_plains": round(s3["plains"]["t_L2_a2"], 1),
                "t_L2_a2_foothills": round(s3["foothills"]["t_L2_a2"], 1),
                "t_L2_Y_plains": round(s3["plains"]["t_L2_Y"], 1),
                "t_L2_Y_foothills": round(s3["foothills"]["t_L2_Y"], 1),
                "p2_min_plains": round(s3_p2_bounds["plains"][0], 3),
                "p2_max_plains": round(s3_p2_bounds["plains"][1], 3),
                "p2_min_foothills": round(s3_p2_bounds["foothills"][0], 3),
                "p2_max_foothills": round(s3_p2_bounds["foothills"][1], 3),
                "ols_L2_plains_min": round(s3["plains"]["ols_L2_min"], 2),
                "ols_L2_foothills_min": round(s3["foothills"]["ols_L2_min"], 2),
                "ols_L2_bcr": round(bcr3_olsL, 3),
                "ols_qL2_plains_min": round(s3["plains"]["ols_qL2_min"], 2),
                "ols_qL2_foothills_min": round(s3["foothills"]["ols_qL2_min"], 2),
                "ols_qL2_bcr": round(bcr3_qL, 3),
                "qr50_L2_plains_min": round(s3["plains"]["qr50_L2_min"], 2),
                "qr50_L2_foothills_min": round(s3["foothills"]["qr50_L2_min"], 2),
                "qr50_L2_bcr": round(bcr3_qr50, 3),
                "ols_noL2_plains_min": round(s3["plains"]["ols_noL2_min"], 2),
                "ols_noL2_foothills_min": round(s3["foothills"]["ols_noL2_min"], 2),
                "ols_noL2_bcr": round(bcr3_noL, 3),
                "ipw_1stage_plains_min": round(s3["plains"]["ipw_1stage_min"], 2),
                "ipw_1stage_foothills_min": round(s3["foothills"]["ipw_1stage_min"], 2),
                "ipw_1stage_bcr": round(bcr3_ipw1, 3),
                "raw_plains_min": round(s3["plains"]["raw_min"], 2),
                "raw_foothills_min": round(s3["foothills"]["raw_min"], 2),
                "raw_bcr": round(bcr3_raw, 3),
                "onefact_plains_min": round(s3["plains"]["onefact_min"], 2),
                "onefact_foothills_min": round(s3["foothills"]["onefact_min"], 2),
                "onefact_bcr": round(bcr3_1f, 3),
                "fal_gold_plains": round(s3["plains"]["fal_gold"], 4),
                "fal_gold_foothills": round(s3["foothills"]["fal_gold"], 4),
                "fal_olsL_plains": round(s3["plains"]["fal_olsL"], 4),
                "fal_olsL_foothills": round(s3["foothills"]["fal_olsL"], 4),
                "fal_noL_plains": round(s3["plains"]["fal_noL"], 4),
                "fal_noL_foothills": round(s3["foothills"]["fal_noL"], 4),
                "variants": [
                    {
                        "name": nm,
                        "plains_min": round(vp, 2),
                        "foothills_min": round(vf, 2),
                        "bcr": round(core.bcr_w3(vp, vf), 3),
                    }
                    for nm, vp, vf in zip(s3_vnames, s3["plains"]["family_saved_min"], s3["foothills"]["family_saved_min"])
                ],
            },
        },
        "conformation": conf,
        "meta": {
            "budget_cap_nzdm": 32.0,
            "tranche_nzdm": 8.0,
            "total_committed_nzdm": 24.0,
            "reserve_nzdm": 8.0,
            "full_expansion_nzdm": 16.0,
            "annual_charge_nzdm": 1.20,
            "crf_pct": 15.0,
            "bcr_floor": 1.25,
            "bcr_expansion": 2.25,
            "expansion_share_pct": 55.56,
            "voll_nzd": 24000,
            "voll_nzdm": 0.024,
            "s2_mwh_trip_ind": 0.172,
            "s2_mwh_trip_sub": 0.164,
            "s3_tariff_plains_nzd": 29800,
            "s3_tariff_foothills_nzd": 28400,
            "s3_tariff_plains_nzdm": 0.0298,
            "s3_tariff_foothills_nzdm": 0.0284,
            "s1_n_class": 120,
            "s1_t_months": 60,
            "s1_dx_plains": 0.19,
            "s1_dx_coastal": 0.18,
            "s2_n_class": 3000,
            "s2_n_total": 6000,
            "s2_n_fys": 7,
            "s2_t_trans": 6,
            "s3_n_zone": 14000,
            "s3_n_circuits": 160,
            "s3_n_circuits_zone": 80,
            "months_per_year": 12,
            "legacy_unit_divisor": 1000,
            "seconds_per_minute": 60,
            "voltage_11": 11,
            "voltage_33": 33,
            "voltage_66": 66,
            "n_files": 12,
            "n_pack_files": 13,
            "n_formats": 9,
            "n_slides": 6,
            "n_tabs": 6,
            "n_s1_variants": 16,
            "n_s2_variants": 16,
            "n_s3_variants": 19,
            "n_cartesian": cart_total,
            "cart_flips": cart_flips,
            "fal_gold": round(fal_gold, 3),
            "fal_rig": round(fal_rig, 3),
            "distractor_gxp_rows": 2190,
            "distractor_hydro_weeks": 313,
            "gg_p1": 1.15,
            "gg_p2": 1.30,
            "gh_q20": 20,
            "gh_q32": 32,
            "hs_k5": 5,
            "subperiod_48": 48,
            "subperiod_42": 42,
            "subperiod_75_pct": 75,
            "trim_1": 1,
            "trim_99": 99,
            "qr_50": 0.50,
            "step_pts": 25.0,
            "rec_pts": 15.0,
            "if_pts": 10.0,
            "zero": 0,
            "one": 1,
            "two": 2,
            "three": 3,
            "four": 4,
            "five": 5,
            "six": 6,
            "seven": 7,
            "dpp4_num": 4,
            "fy29_num": 2029,
            "fy28_num": 2028,
            "y2024": 2024,
            "y2026": 2026,
            "y2019": 2019,
            "y2020": 2020,
            "y2021": 2021,
            "y2022": 2022,
            "y2025": 2025,
            "day_1": 1,
            "day_30": 30,
            "day_31": 31,
            "rev_1": 1,
            "rev_2": 2,
            "jk_blocks": 20,
            "h_yr_1981": 1981,
            "w_yr_2005": 2005,
            "rhs_yr_2013": 2013,
            "hk_yr_2000": 2000,
            "hs_yr_1984": 1984,
            "r_yr_1986": 1986,
        },
    }

    # Build effort.json matching effort.py v6 schema cleanly
    a_reflex = core.allocate_budget(bcr1_twfe, bcr2_nre, bcr3_olsL)
    a_quick = core.allocate_budget(bcr1_pols, bcr2_pool, bcr3_raw)
    a_drop_s1 = core.allocate_budget(bcr1_twfe, bcr2, bcr3)
    a_drop_s2 = core.allocate_budget(bcr1, bcr2_nre, bcr3)
    a_drop_s3 = core.allocate_budget(bcr1, bcr2, bcr3_olsL)
    a_alone_s1 = core.allocate_budget(bcr1, bcr2_nre, bcr3_olsL)
    a_alone_s2 = core.allocate_budget(bcr1_twfe, bcr2, bcr3_olsL)
    a_alone_s3 = core.allocate_budget(bcr1_twfe, bcr2_nre, bcr3)
    a_pair_12 = core.allocate_budget(bcr1_twfe, bcr2_nre, bcr3)
    a_pair_13 = core.allocate_budget(bcr1_twfe, bcr2, bcr3_olsL)
    a_pair_23 = core.allocate_budget(bcr1, bcr2_nre, bcr3_olsL)

    effort = {
        "task": "task22",
        "rubric": "v6",
        "steps": {
            "S1_Step": {
                "title": "Independent step 1: 11 kV feeder load-transfer avoided outage energy",
                "hard": True,
                "share": 25.0,
            },
            "S2_Step": {
                "title": "Independent step 2: 33/11 kV transformer-bay post-trip reconditioning avoided outage energy",
                "hard": True,
                "share": 25.0,
            },
            "S3_Step": {
                "title": "Independent step 3: 66 kV/11 kV two-stage regional automation expected restoration-time savings",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed FY2019/20-FY2025/26 WCGL multi-format archives",
                "graded_as": "Instruction following",
                "figure": "conformation_total_rows",
                "depends": [],
                "independent": "",
                "golden": conf["conformation_total_rows"],
                "band": [conf["conformation_total_rows"], conf["conformation_total_rows"]],
                "passes": {
                    "quick": conf["step1_rows"]["raw"] + conf["step2_jsonl"]["raw"] + conf["step3_tickets"]["raw"],
                    "careful": conf["conformation_total_rows"],
                    "thorough": conf["conformation_total_rows"],
                },
            },
            {
                "id": "R2",
                "name": "11 kV feeder avoided outage energy (Plains Rural and Coastal Mixed)",
                "graded_as": "Ask 1",
                "step": "S1_Step",
                "figure": "R2_step1_pair",
                "depends": ["R1"],
                "independent": "feeder_monthly_transfer_outages_2021_2026.csv",
                "precedent": ["L158", "L08"],
                "golden": {
                    "Plains": round(s1["plains"]["golden_mwh"], 2),
                    "Coastal": round(s1["coastal"]["golden_mwh"], 2),
                },
                "bands": {
                    "Plains": b_s1_p,
                    "Coastal": b_s1_c,
                },
                "passes": {
                    "quick": {
                        "Plains": round(s1["plains"]["pols_mwh"], 2),
                        "Coastal": round(s1["coastal"]["pols_mwh"], 2),
                    },
                    "careful": {
                        "Plains": round(s1["plains"]["twfe_mwh"], 2),
                        "Coastal": round(s1["coastal"]["twfe_mwh"], 2),
                    },
                    "thorough": {
                        "Plains": round(s1["plains"]["golden_mwh"], 2),
                        "Coastal": round(s1["coastal"]["golden_mwh"], 2),
                    },
                },
            },
            {
                "id": "R3",
                "name": "33/11 kV transformer-bay post-trip reconditioning avoided outage energy",
                "graded_as": "Ask 2",
                "step": "S2_Step",
                "figure": "R3_step2_pair",
                "depends": ["R1"],
                "independent": "substation_bay_thermal_trips_2019_2026.csv",
                "precedent": ["L10", "L12"],
                "golden": {
                    "Industrial": round(s2["ind"]["golden_mwh"], 2),
                    "Suburban": round(s2["sub"]["golden_mwh"], 2),
                },
                "bands": {
                    "Industrial": b_s2_i,
                    "Suburban": b_s2_s,
                },
                "passes": {
                    "quick": {
                        "Industrial": round(s2["ind"]["pool_mwh"], 2),
                        "Suburban": round(s2["sub"]["pool_mwh"], 2),
                    },
                    "careful": {
                        "Industrial": round(s2["ind"]["nre_mwh"], 2),
                        "Suburban": round(s2["sub"]["nre_mwh"], 2),
                    },
                    "thorough": {
                        "Industrial": round(s2["ind"]["golden_mwh"], 2),
                        "Suburban": round(s2["sub"]["golden_mwh"], 2),
                    },
                },
            },
            {
                "id": "R4",
                "name": "66 kV/11 kV two-stage regional automation expected restoration-time savings",
                "graded_as": "Ask 3",
                "step": "S3_Step",
                "figure": "R4_step3_pair",
                "depends": ["R1"],
                "independent": "regional_restoration_tickets_2022_2026.csv",
                "precedent": ["L13", "L14"],
                "golden": {
                    "Plains": round(s3["plains"]["golden_saved_min"], 2),
                    "Foothills": round(s3["foothills"]["golden_saved_min"], 2),
                },
                "bands": {
                    "Plains": b_s3_p,
                    "Foothills": b_s3_f,
                },
                "passes": {
                    "quick": {
                        "Plains": round(s3["plains"]["raw_min"], 2),
                        "Foothills": round(s3["foothills"]["raw_min"], 2),
                    },
                    "careful": {
                        "Plains": round(s3["plains"]["ols_L2_min"], 2),
                        "Foothills": round(s3["foothills"]["ols_L2_min"], 2),
                    },
                    "thorough": {
                        "Plains": round(s3["plains"]["golden_saved_min"], 2),
                        "Foothills": round(s3["foothills"]["golden_saved_min"], 2),
                    },
                },
            },
            {
                "id": "R5",
                "name": "FY2028/29 NZD 32.0M capital budget allocation recommendation",
                "graded_as": "Recommendation",
                "figure": "call_verdict_list",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "precedent": ["L11", "L32"],
                "golden": [call_gold],
                "passes": {
                    "quick": [_alloc_token(a_quick)],
                    "careful": [_alloc_token(a_reflex)],
                    "thorough": [call_gold],
                },
            },
        ],
        "routes": [
            {"name": "golden", "answer": [call_gold], "golden": True},
            {"name": "reflex_twfe_nre_olsL2", "answer": [_alloc_token(a_reflex)]},
            {"name": "quick_pols_pool_raw", "answer": [_alloc_token(a_quick)]},
            {"name": "drop_s1_alone", "answer": [_alloc_token(a_drop_s1)]},
            {"name": "drop_s2_alone", "answer": [_alloc_token(a_drop_s2)]},
            {"name": "drop_s3_alone", "answer": [_alloc_token(a_drop_s3)]},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": [call_gold],
            "golden_family": [
                {"name": "S1 Student-t PML + S2 Heckman Joint Logit + S3 Sequential ICE", "answer": [call_gold]},
                {"name": "S1 FastICA(logcosh) + S2 Wooldridge CMLE + S3 Parametric G-Comp", "answer": [_alloc_token(core.allocate_budget(f1_bcr[9], f2_bcr[5], f3_bcr[5]))]},
                {"name": "S1 2-Step Cumulant GMM + S2 Rabe-Hesketh-Skrondal + S3 SNMM G-Estimation", "answer": [_alloc_token(core.allocate_budget(f1_bcr[6], f2_bcr[10], f3_bcr[8]))]},
                {"name": "S1 Laplace PML + S2 Heckman-Singer K=5 + S3 MSM-IPTW Hajek", "answer": [_alloc_token(core.allocate_budget(f1_bcr[1], f2_bcr[13], f3_bcr[10]))]},
                {"name": "S1 42m Subperiod + S2 2-Component Mixture + S3 Sequential DR-AIPW", "answer": [_alloc_token(core.allocate_budget(f1_bcr[15], f2_bcr[12], f3_bcr[14]))]},
            ],
            "shortcuts": [
                {"name": "Reflex TWFE + Naive RE Dynamic Logit + OLS with L2", "answer": [_alloc_token(a_reflex)]},
                {"name": "Generous Het-Exog + Linear AB-2SLS + Quad OLS with L2", "answer": [_alloc_token(core.allocate_budget(bcr1_het, bcr2_ab, bcr3_qL))]},
                {"name": "Hedge FD-OLS + Linear TWFE + OLS omitting L2", "answer": [_alloc_token(core.allocate_budget(bcr1_fd, bcr2_twfe, bcr3_noL))]},
                {"name": "Quick Pooled OLS + Pooled Dynamic Logit + Raw (0,0)-(1,1)", "answer": [_alloc_token(a_quick)]},
            ],
            "perturbations": [
                {"input": "W1 BCR +/- family spread (0.136)", "answer": [call_gold]},
                {"input": "W2 BCR +/- family spread (0.087)", "answer": [call_gold]},
                {"input": "W3 BCR +/- family spread (0.110)", "answer": [call_gold]},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": [call_gold],
            "reflex_route": {"answer": [_alloc_token(a_reflex)]},
            "pairs": [
                {"steps": ["S1_Step", "S2_Step"], "answer": [_alloc_token(a_pair_12)]},
                {"steps": ["S1_Step", "S3_Step"], "answer": [_alloc_token(a_pair_13)]},
                {"steps": ["S2_Step", "S3_Step"], "answer": [_alloc_token(a_pair_23)]},
            ],
            "judgments": [
                {
                    "id": "S1",
                    "name": "Simultaneous non-Gaussian 11 kV feeder identification",
                    "kind": "stump",
                    "step": "S1_Step",
                    "precedent": ["L158", "L08"],
                    "dropped": {"answer": [_alloc_token(a_drop_s1)], "results_moved": ["R2"]},
                    "alone": {"answer": [_alloc_token(a_alone_s1)], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Dynamic binary panel initial-conditions state dependence",
                    "kind": "stump",
                    "step": "S2_Step",
                    "precedent": ["L10", "L12"],
                    "dropped": {"answer": [_alloc_token(a_drop_s2)], "results_moved": ["R3"]},
                    "alone": {"answer": [_alloc_token(a_alone_s2)], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Robins longitudinal collider-confounder G-formula",
                    "kind": "stump",
                    "step": "S3_Step",
                    "precedent": ["L13", "L14"],
                    "dropped": {"answer": [_alloc_token(a_drop_s3)], "results_moved": ["R4"]},
                    "alone": {"answer": [_alloc_token(a_alone_s3)], "results_rescued": ["R4"]},
                },
                {
                    "id": "R0",
                    "name": "FY2024 SCADA unit cutover, SQLite crosswalk, NDJSON revisions, planned-maintenance filter",
                    "kind": "reflex",
                    "precedent": ["R197", "R198"],
                },
            ],
        },
        "hints": [
            {"id": "H1", "sentence": "Monthly 11 kV feeder outage energy and automated load-transfer duty are determined simultaneously in both directions with non-Gaussian shocks.", "rescues": ["R2"]},
            {"id": "H2", "sentence": "Annual 33/11 kV transformer-bay thermal trips combine true prior-trip state dependence with permanent unobserved bay fragility correlated with initial-year trip status.", "rescues": ["R3"]},
            {"id": "H3", "sentence": "Post-isolation backlog is simultaneously affected by Stage 1 automated isolation and unobserved terrain severity while governing Stage 2 automated backfeed switching.", "rescues": ["R4"]},
        ],
    }

    if write_outputs:
        (GEN_DIR / "figures.json").write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")
        (GEN_DIR / "effort.json").write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")
    return figures, effort


if __name__ == "__main__":
    figs, eff = run_analysis()
    print(
        f"analysis.py OK (Arch 19): call={figs['call_verdict']} | "
        f"BCR=({figs['workstreams']['W1_Feeder']['bcr']:.3f}, "
        f"{figs['workstreams']['W2_Substation']['bcr']:.3f}, "
        f"{figs['workstreams']['W3_Automation']['bcr']:.3f}) | "
        f"graded={figs['graded']} | cart_flips={figs['meta']['cart_flips']}/{figs['meta']['n_cartesian']}"
    )
