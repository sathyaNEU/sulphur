#!/usr/bin/env python3
"""ag_task12/generator/results.py: End-to-end analytical computation reading strictly from the
cut ag_task12/target/ pack (zero access to latent generator arrays). Emits generator/figures.json
and generator/effort.json from the exact same computed objects.
"""
import csv
import datetime as dt
import itertools
import json
import math
import os
import re
import sys

import numpy as np
import openpyxl
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

SECTORS = WD.SECTORS
LABELS = WD.SECTOR_LABELS
SEED = 20270514


def parse_date(s):
    s = str(s).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Unparseable date: {s!r}")


def parse_num(s):
    s = str(s).strip()
    s = re.sub(r"^(?:CAD|C\$|\$)\s*", "", s, flags=re.I).strip()
    s = s.replace(",", "")
    if not s:
        return None
    return float(s)


def load_pack_inputs(target_dir=WD.TARGET_DIR):
    """Read and clean all in-scope operational CSVs and commercial terms XLSX from target_dir."""
    # 0. Commercial terms from buyout_pro_forma_summary_fy28.xlsx
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["pro_forma_xlsx"]), data_only=True)
    ws_terms = wb["Buyout Terms & Costs"]
    fixed_amort = {}
    for row in ws_terms.iter_rows(min_row=5, max_row=7, values_only=True):
        code = str(row[0]).strip()
        fixed_amort[code] = float(row[4])
    hurdle = float(ws_terms["C9"].value)

    # 1. Step 1 inputs: facility_daily_balances.csv, import_lc_schedules.csv, fy28_facility_lc_plan.csv
    raw_daily_n = 0
    daily_dedup = {}
    with open(os.path.join(target_dir, WD.FILES["facility_daily_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw_daily_n += 1
            fac = row["facility_id"].strip()
            sec = row["sector"].strip()
            d = parse_date(row["obs_date"])
            key = (fac, d)
            if key not in daily_dedup:
                daily_dedup[key] = (sec, parse_num(row["credit_limit_cad_m"]), parse_num(row["drawn_balance_cad_m"]))

    raw_lc_n = 0
    lc_dedup = {}
    lc_void_n = 0
    with open(os.path.join(target_dir, WD.FILES["import_lc_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw_lc_n += 1
            lcid = row["lc_id"].strip()
            if lcid in lc_dedup:
                continue
            status = row["status"].strip().upper()
            lc_dedup[lcid] = (
                row["facility_id"].strip(),
                row["sector"].strip(),
                parse_date(row["issue_date"]),
                parse_date(row["expiry_date"]),
                parse_num(row["lc_face_cad_m"]),
                status,
            )
    active_lcs_by_fac = {}
    for lcid, (fac, sec, iss, exp, face, status) in lc_dedup.items():
        if status == "CANCELLED_PRE_ISSUE":
            lc_void_n += 1
            continue
        assert status in ("ISSUED", "SETTLED"), status
        active_lcs_by_fac.setdefault(fac, []).append((iss, exp, face))

    # Reconstruct daily concurrent active LC balance per (facility_id, obs_date) via exact sweep
    all_dates = sorted({d for (_, d) in daily_dedup})
    date_to_idx = {d: i for i, d in enumerate(all_dates)}
    n_days = len(all_dates)

    fac_by_sec = {}
    for (fac, d), (sec, lim, drw) in daily_dedup.items():
        fac_by_sec.setdefault(sec, set()).add(fac)

    rec1 = {}
    for s in SECTORS:
        facs = sorted(fac_by_sec[s])
        fac_ids, days_arr, lim_arr, lc_r_arr, u_arr = [], [], [], [], []
        for fi, fac in enumerate(facs):
            diff = np.zeros(n_days + 1, dtype=float)
            for iss, exp, face in active_lcs_by_fac.get(fac, []):
                # Find business-day index span [lo, hi] where iss <= d <= exp
                lo = int(np.searchsorted(all_dates, iss, side="left"))
                hi = int(np.searchsorted(all_dates, exp, side="right")) - 1
                if lo <= hi and lo < n_days and hi >= 0:
                    lo = max(0, lo)
                    hi = min(n_days - 1, hi)
                    diff[lo] += face
                    diff[hi + 1] -= face
            active_lc = np.cumsum(diff[:-1])
            lims = np.array([daily_dedup[(fac, d)][1] for d in all_dates], dtype=float)
            drws = np.array([daily_dedup[(fac, d)][2] for d in all_dates], dtype=float)
            fac_ids.append(np.full(n_days, fi, dtype=int))
            days_arr.append(np.arange(n_days, dtype=int))
            lim_arr.append(lims)
            lc_r_arr.append(active_lc / lims)
            u_arr.append(drws / lims)
        rec1[s] = {
            "fac": np.concatenate(fac_ids),
            "day": np.concatenate(days_arr),
            "limit": np.concatenate(lim_arr),
            "lc_ratio": np.concatenate(lc_r_arr),
            "u_obs": np.concatenate(u_arr),
        }

    plan1 = {s: {"limit": [], "lc": [], "demand": [], "fee_rate": None, "months": []} for s in SECTORS}
    with open(os.path.join(target_dir, WD.FILES["fy28_lc_plan_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            s = row["buyout_option"].strip()
            plan1[s]["months"].append(row["fiscal_month"].strip())
            plan1[s]["limit"].append(float(row["planned_limit_cad_m"]))
            plan1[s]["lc"].append(float(row["scheduled_lc_face_cad_m"]))
            plan1[s]["demand"].append(float(row["pipeline_demand_cad_m"]))
            plan1[s]["fee_rate"] = float(row["contracted_annual_fee_rate"])
    for s in SECTORS:
        for k in ("limit", "lc", "demand"):
            plan1[s][k] = np.array(plan1[s][k], dtype=float)

    # 2. Step 2 inputs: monthly_funded_balances.csv, shipment_lot_billings.csv, fy28_lane_lot_plan.csv
    monthly_map = {}
    with open(os.path.join(target_dir, WD.FILES["monthly_funded_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            pid = row["program_id"].strip()
            ym = row["month"].strip()
            monthly_map[(pid, ym)] = {
                "sector": row["sector"].strip(),
                "mv": float(row["monthly_factored_volume_cad_m"]),
                "dv": float(row["daily_throughput_cad_m"]),
                "ead": float(row["avg_funded_ead_cad_m"]),
                "dso": float(row["contractual_dso_days"]),
                "buyers": int(row["active_buyers_count"]),
            }

    raw_batch_n = 0
    batch_dedup = {}
    with open(os.path.join(target_dir, WD.FILES["shipment_lots_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw_batch_n += 1
            bid = row["settlement_batch_id"].strip()
            if bid in batch_dedup:
                continue
            d = parse_date(row["billing_date"])
            batch_dedup[bid] = (
                row["program_id"].strip(),
                row["sector"].strip(),
                f"{d.year:04d}-{d.month:02d}",
                int(row["active_lanes"]),
                int(row["lots_billed"]),
                parse_num(row["batch_face_cad_k"]),
            )

    agg_lots = {}
    for bid, (pid, sec, ym, lanes, nlots, face_k) in batch_dedup.items():
        st = agg_lots.setdefault((pid, ym), {"lanes": [], "lots": 0, "face_k": 0.0, "daily_ratios": []})
        st["lanes"].append(lanes)
        st["lots"] += nlots
        st["face_k"] += face_k
        st["daily_ratios"].append(face_k / nlots / 1000.0)

    all_months = sorted({ym for (_, ym) in monthly_map})
    month_to_idx = {ym: i for i, ym in enumerate(all_months)}
    progs_by_sec = {}
    for (pid, ym), info in monthly_map.items():
        progs_by_sec.setdefault(info["sector"], set()).add(pid)

    rec2 = {}
    max_vol_recon_err = 0.0
    for s in SECTORS:
        progs = sorted(progs_by_sec[s])
        prog_ids, m_arr, lanes_arr, lot_arr, lot_unw_arr, dv_arr, ead_arr, dso_arr, shifted_arr = (
            [], [], [], [], [], [], [], [], []
        )
        for pi, pid in enumerate(progs):
            # Compute monthly lot series first to detect empirical mid-archive ERP lot-cadence shifts (>30% step)
            p_lots = []
            for ym in all_months:
                ag = agg_lots[(pid, ym)]
                p_lots.append((ag["face_k"] / ag["lots"]) / 1000.0)
            p_lots = np.array(p_lots, dtype=float)
            first_half = float(np.mean(p_lots[:36]))
            second_half = float(np.mean(p_lots[36:]))
            rel_shift = abs(second_half - first_half) / first_half
            is_shifted_prog = rel_shift > 0.30

            for mi, ym in enumerate(all_months):
                m_info = monthly_map[(pid, ym)]
                ag = agg_lots[(pid, ym)]
                vol_from_batches = ag["face_k"] / 1000.0
                max_vol_recon_err = max(max_vol_recon_err, abs(vol_from_batches - m_info["mv"]))
                lanes_m = float(np.mean(ag["lanes"]))
                lot_m = (ag["face_k"] / ag["lots"]) / 1000.0
                lot_unw = float(np.mean(ag["daily_ratios"]))

                prog_ids.append(pi)
                m_arr.append(mi)
                lanes_arr.append(lanes_m)
                lot_arr.append(lot_m)
                lot_unw_arr.append(lot_unw)
                dv_arr.append(m_info["dv"])
                ead_arr.append(m_info["ead"])
                dso_arr.append(m_info["dso"])
                shifted_arr.append(1 if (is_shifted_prog and mi >= 36) else 0)
        lanes_np = np.array(lanes_arr, dtype=float)
        lot_np = np.array(lot_arr, dtype=float)
        rec2[s] = {
            "prog": np.array(prog_ids, dtype=int),
            "month": np.array(m_arr, dtype=int),
            "lanes": lanes_np,
            "lot_size": lot_np,
            "lot_size_unw": np.array(lot_unw_arr, dtype=float),
            "cycle_exp": lanes_np * lot_np,
            "cycle_exp_unw": lanes_np * np.array(lot_unw_arr, dtype=float),
            "daily_v": np.array(dv_arr, dtype=float),
            "ead": np.array(ead_arr, dtype=float),
            "dso": np.array(dso_arr, dtype=float),
            "shifted": np.array(shifted_arr, dtype=int),
        }

    plan2 = {}
    with open(os.path.join(target_dir, WD.FILES["fy28_lot_plan_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            s = row["buyout_option"].strip()
            plan2[s] = {
                "lanes": float(row["active_lanes"]),
                "lot_size": float(row["mean_lot_size_cad_m"]),
                "daily_v": float(row["daily_throughput_cad_m"]),
                "carry_rate": float(row["annual_carry_rate"]),
            }

    # 3. Step 3 inputs: obligor_loss_records.csv, fy28_tranche_treaty_terms.csv
    raw_loss_n = 0
    loss_dedup = {}
    loss_void_n = 0
    with open(os.path.join(target_dir, WD.FILES["obligor_loss_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw_loss_n += 1
            oqid = row["obligor_qtr_id"].strip()
            if oqid in loss_dedup:
                continue
            status = row["record_status"].strip().upper()
            lr = parse_num(row["realized_loss_rate"])
            loss_dedup[oqid] = (
                row["sector"].strip(),
                row["quarter"].strip(),
                row["pool_id"].strip(),
                row["obligor_id"].strip(),
                lr,
                status,
            )

    all_qtrs = sorted({v[1] for v in loss_dedup.values()})
    qtr_to_idx = {q: i for i, q in enumerate(all_qtrs)}
    pq_groups = {s: {} for s in SECTORS}
    for oqid, (sec, qtr, pid, obid, lr, status) in loss_dedup.items():
        if status == "VOID_REVERSED":
            loss_void_n += 1
            continue
        assert status == "SETTLED" and lr is not None
        pq_groups[sec].setdefault((qtr_to_idx[qtr], pid), []).append(lr)

    rec3 = {}
    for s in SECTORS:
        keys = sorted(pq_groups[s].keys())
        sizes, qtr_pq, pq_means, all_obs, all_pq, all_qtr = [], [], [], [], [], []
        for pq_i, (qi, pid) in enumerate(keys):
            vals = np.array(pq_groups[s][(qi, pid)], dtype=float)
            sizes.append(len(vals))
            qtr_pq.append(qi)
            pq_means.append(float(np.mean(vals)))
            all_obs.append(vals)
            all_pq.append(np.full(len(vals), pq_i, dtype=int))
            all_qtr.append(np.full(len(vals), qi, dtype=int))
        rec3[s] = {
            "sizes": np.array(sizes, dtype=int),
            "qtr_pq": np.array(qtr_pq, dtype=int),
            "pq_means": np.array(pq_means, dtype=float),
            "obs": np.concatenate(all_obs),
            "pq": np.concatenate(all_pq),
            "qtr": np.concatenate(all_qtr),
        }

    plan3 = {}
    with open(os.path.join(target_dir, WD.FILES["fy28_treaty_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            s = row["buyout_option"].strip()
            plan3[s] = {
                "E_annual": float(row["annual_insured_exposure_cad_m"]),
                "m_fy28": int(row["quarterly_tranche_obligors"]),
                "D": float(row["stop_loss_deductible_rate"]),
            }

    controls = {
        "daily_raw_rows": raw_daily_n,
        "daily_unique_rows": len(daily_dedup),
        "lc_raw_rows": raw_lc_n,
        "lc_unique_rows": len(lc_dedup),
        "lc_void_rows": lc_void_n,
        "lc_active_rows": len(lc_dedup) - lc_void_n,
        "monthly_rows": len(monthly_map),
        "batch_raw_rows": raw_batch_n,
        "batch_unique_rows": len(batch_dedup),
        "max_vol_recon_err_cad_m": round(max_vol_recon_err, 6),
        "loss_raw_rows": raw_loss_n,
        "loss_unique_rows": len(loss_dedup),
        "loss_void_rows": loss_void_n,
        "loss_settled_rows": len(loss_dedup) - loss_void_n,
    }
    return rec1, rec2, rec3, plan1, plan2, plan3, fixed_amort, hurdle, controls


# =============================================================================
# STEP 1 ESTIMATORS
# =============================================================================
def fit_quantile_line(x, y, tau=0.97, weights=None):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    w = np.ones(n, dtype=float) if weights is None else np.asarray(weights, dtype=float)
    # Exact dual LP for weighted linear quantile regression via HiGHS (2 equality rows)
    A_eq = np.vstack([np.ones(n, dtype=float), x])
    b_eq = np.zeros(2, dtype=float)
    bounds = list(zip((tau - 1.0) * w, tau * w))
    res = optimize.linprog(-y, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not res.success:
        raise RuntimeError(f"HiGHS LP quantile regression failed: {res.message}")
    b_neg = -res.eqlin.marginals
    b_pos = res.eqlin.marginals

    def obj(b):
        r = y - (b[0] + b[1] * x)
        return float(np.sum(w * np.where(r >= 0.0, tau * r, (tau - 1.0) * r)))

    b = b_neg if obj(b_neg) <= obj(b_pos) else b_pos
    return float(b[0]), float(-b[1])


def fit_binned_frontier(x, y, tau=0.97, n_bins=16):
    edges = np.quantile(x, np.linspace(0.0, 1.0, n_bins + 1))
    bx, by = [], []
    for i in range(n_bins):
        mask = (x >= edges[i]) & (x <= edges[i + 1] if i == n_bins - 1 else x < edges[i + 1])
        if np.sum(mask) >= 30:
            xm, ym = x[mask], y[mask]
            bx.append(float(np.mean(xm)))
            by.append(float(np.quantile(ym, tau)))
    slope, intercept = np.polyfit(bx, by, 1)
    return float(intercept), float(-slope)


def s1_fee_revenue(plan1, sector, alpha, phi):
    pl = plan1[sector]
    lc_r = pl["lc"] / pl["limit"]
    eff_cap = pl["limit"] * np.maximum(0.0, alpha - phi * lc_r)
    deployable = np.minimum(pl["demand"], eff_cap)
    return float(np.sum((pl["fee_rate"] / 12.0) * deployable))


def compute_step1(rec1, plan1):
    g_params = {s: fit_quantile_line(rec1[s]["lc_ratio"], rec1[s]["u_obs"], tau=0.97) for s in SECTORS}
    golden = {s: s1_fee_revenue(plan1, s, *g_params[s]) for s in SECTORS}

    v_specs = [
        ("qr_97",         lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.97)),
        ("qr_95",         lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.95)),
        ("qr_96",         lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.96)),
        ("qr_98",         lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.98)),
        ("qr_985",        lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.985)),
        ("bin16_p97",     lambda r: fit_binned_frontier(r["lc_ratio"], r["u_obs"], tau=0.97, n_bins=16)),
        ("bin20_p96",     lambda r: fit_binned_frontier(r["lc_ratio"], r["u_obs"], tau=0.96, n_bins=20)),
        ("bin24_p98",     lambda r: fit_binned_frontier(r["lc_ratio"], r["u_obs"], tau=0.98, n_bins=24)),
        ("recent4y_qr97", lambda r: fit_quantile_line(r["lc_ratio"][r["day"] >= 500], r["u_obs"][r["day"] >= 500], tau=0.97)),
        ("limw_qr97",     lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.97, weights=r["limit"])),
    ]
    variants = {vname: {s: s1_fee_revenue(plan1, s, *fn(rec1[s])) for s in SECTORS} for vname, fn in v_specs}

    raw_headroom = {s: s1_fee_revenue(plan1, s, 1.0, 0.0) for s in SECTORS}
    ols_slopes, ols_mean_route = {}, {}
    for s in SECTORS:
        sl, _ = np.polyfit(rec1[s]["lc_ratio"], rec1[s]["u_obs"], 1)
        ols_slopes[s] = float(sl)
        ols_mean_route[s] = s1_fee_revenue(plan1, s, 1.0, max(0.0, float(-sl)))
    one_to_one = {s: s1_fee_revenue(plan1, s, 1.0, 1.00) for s in SECTORS}
    all_x = np.concatenate([rec1[s]["lc_ratio"] for s in SECTORS])
    all_y = np.concatenate([rec1[s]["u_obs"] for s in SECTORS])
    a_pool, phi_pool = fit_quantile_line(all_x, all_y, tau=0.97)
    pooled_frontier = {s: s1_fee_revenue(plan1, s, a_pool, phi_pool) for s in SECTORS}
    over_side = {s: s1_fee_revenue(plan1, s, 1.0, 1.95) for s in SECTORS}
    generous = {s: s1_fee_revenue(plan1, s, 0.960, 1.10) for s in SECTORS}

    cutoff_q75, cutoff_q85 = {}, {}
    for s in SECTORS:
        r = rec1[s]
        q75 = np.quantile(r["lc_ratio"], 0.75)
        q85 = np.quantile(r["lc_ratio"], 0.85)
        cap75 = float(np.quantile(r["u_obs"][r["lc_ratio"] <= q75], 0.97))
        cap85 = float(np.quantile(r["u_obs"][r["lc_ratio"] <= q85], 0.97))
        cutoff_q75[s] = s1_fee_revenue(plan1, s, cap75, 0.0)
        cutoff_q85[s] = s1_fee_revenue(plan1, s, cap85, 0.0)

    hedge = {s: 0.65 * raw_headroom[s] + 0.35 * one_to_one[s] for s in SECTORS}
    hedge_20 = {s: 0.80 * raw_headroom[s] + 0.20 * one_to_one[s] for s in SECTORS}
    hedge_50 = {s: 0.50 * raw_headroom[s] + 0.50 * one_to_one[s] for s in SECTORS}

    # Falsification check F1 (top-quartile active-LC P97 utilization MAE across sectors, literal alpha=1.0 rivals)
    obs_hi, g_hi, raw_hi, one_hi, pool_hi = [], [], [], [], []
    f1_by_sec = {}
    for s in SECTORS:
        r = rec1[s]
        hi = r["lc_ratio"] >= np.quantile(r["lc_ratio"], 0.75)
        med_lc = float(np.median(r["lc_ratio"][hi]))
        o = float(np.quantile(r["u_obs"][hi], 0.97))
        g = g_params[s][0] - g_params[s][1] * med_lc
        rw = 1.0
        on = 1.0 - 1.00 * med_lc
        pl = a_pool - phi_pool * med_lc
        obs_hi.append(o); g_hi.append(g); raw_hi.append(rw); one_hi.append(on); pool_hi.append(pl)
        f1_by_sec[s] = {
            "med_lc_q4": round(med_lc, 4), "obs_p97": round(o, 4),
            "golden_pred": round(g, 4), "raw_pred": round(rw, 4),
            "one_to_one_pred": round(on, 4), "pooled_pred": round(pl, 4),
        }
    # Direct data-identity pin falsifying 1-to-1 LC subtraction on CORE_DISC (drawn + active_lc > credit_limit)
    r_cd = rec1["CORE_DISC"]
    exc_cd = (r_cd["u_obs"] + r_cd["lc_ratio"]) > 1.0
    hi_cd = r_cd["lc_ratio"] >= np.quantile(r_cd["lc_ratio"], 0.75)
    core_lc_exceed_all_pct = round(float(np.mean(exc_cd) * 100.0), 1)
    core_lc_exceed_q4_pct = round(float(np.mean(exc_cd[hi_cd]) * 100.0), 1)

    f1 = {
        "golden": float(np.mean(np.abs(np.array(g_hi) - np.array(obs_hi)))),
        "rivals": {
            "raw_headroom": float(np.mean(np.abs(np.array(raw_hi) - np.array(obs_hi)))),
            "one_to_one_lc": float(np.mean(np.abs(np.array(one_hi) - np.array(obs_hi)))),
            "pooled_frontier": float(np.mean(np.abs(np.array(pool_hi) - np.array(obs_hi)))),
        },
        "by_sector": f1_by_sec,
        "ols_mean_slopes": ols_slopes,
        "pooled_params": {"alpha": round(a_pool, 4), "phi": round(phi_pool, 4)},
        "core_lc_exceed_all_pct": core_lc_exceed_all_pct,
        "core_lc_exceed_q4_pct": core_lc_exceed_q4_pct,
    }
    return {
        "golden": golden, "params": g_params, "variants": variants,
        "hurried": raw_headroom, "direct": raw_headroom, "rigorous": one_to_one,
        "one_fact": one_to_one, "pooled": pooled_frontier, "ols_mean": ols_mean_route,
        "over": over_side, "generous": generous, "hedge": hedge, "hedge_20": hedge_20,
        "hedge_50": hedge_50, "cutoff": cutoff_q75, "cutoff_strict": cutoff_q85, "f1": f1,
    }


# =============================================================================
# STEP 2 ESTIMATORS
# =============================================================================
def s2_carry_cost(plan2, sector, c0, c1, intercept=0.0):
    pl = plan2[sector]
    ead_fy28 = intercept + c0 * (pl["lanes"] * pl["lot_size"]) + c1 * pl["daily_v"]
    return float(pl["carry_rate"] * ead_fy28)


def fit_s2_ols(r, with_intercept=False, w=None, huber=False, ridge=0.0, mask=None, use_unw=False):
    if mask is None:
        mask = np.ones(len(r["ead"]), dtype=bool)
    ce = r["cycle_exp_unw"][mask] if use_unw else r["cycle_exp"][mask]
    dv = r["daily_v"][mask]
    y = r["ead"][mask]
    X = np.column_stack([np.ones_like(ce), ce, dv]) if with_intercept else np.column_stack([ce, dv])
    wt = np.ones_like(y) if w is None else np.asarray(w[mask], dtype=float)
    if huber:
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(25):
            res = y - X @ b
            mad = np.median(np.abs(res)) * 1.4826 + 1e-6
            delta = 1.345 * mad
            hw = np.where(np.abs(res) <= delta, 1.0, delta / np.abs(res))
            sw = np.sqrt(wt * hw)
            b = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    else:
        sw = np.sqrt(wt)
        Xw = X * sw[:, None]
        yw = y * sw
        if ridge > 0.0:
            pen = ridge * np.eye(X.shape[1])
            if with_intercept:
                pen[0, 0] = 0.0
            b = np.linalg.solve(Xw.T @ Xw + pen, Xw.T @ yw)
        else:
            b = np.linalg.lstsq(Xw, yw, rcond=None)[0]
    if with_intercept:
        return float(b[1]), float(b[2]), float(b[0])
    return float(b[0]), float(b[1]), 0.0


def compute_step2(rec2, plan2):
    g_params = {s: fit_s2_ols(rec2[s], with_intercept=False) for s in SECTORS}
    golden = {s: s2_carry_cost(plan2, s, *g_params[s]) for s in SECTORS}
    golden_unw = {s: s2_carry_cost(plan2, s, *fit_s2_ols(rec2[s], use_unw=True)) for s in SECTORS}

    variants = {}
    for vname, fn in [
        ("ols_noint",    lambda r: fit_s2_ols(r, with_intercept=False)),
        ("ols_int",      lambda r: fit_s2_ols(r, with_intercept=True)),
        ("wls_inv_v2",   lambda r: fit_s2_ols(r, with_intercept=False, w=1.0 / (r["daily_v"] ** 2))),
        ("wls_int",      lambda r: fit_s2_ols(r, with_intercept=True,  w=1.0 / (r["daily_v"] ** 2))),
        ("huber_noint",  lambda r: fit_s2_ols(r, with_intercept=False, huber=True)),
        ("huber_int",    lambda r: fit_s2_ols(r, with_intercept=True,  huber=True)),
        ("ridge_small",  lambda r: fit_s2_ols(r, with_intercept=False, ridge=1.0)),
        ("recent4y_ols", lambda r: fit_s2_ols(r, with_intercept=False, mask=(r["month"] >= 24))),
    ]:
        variants[vname] = {s: s2_carry_cost(plan2, s, *fn(rec2[s])) for s in SECTORS}

    dso_scaling, panel_fe_glm, within_corrs, within_corrs_all = {}, {}, {}, {}
    for s in SECTORS:
        r = rec2[s]
        wrs_steady = [float(np.corrcoef(r["ead"][r["prog"] == pr], r["daily_v"][r["prog"] == pr])[0, 1]) for pr in range(6)]
        wrs_all = [float(np.corrcoef(r["ead"][r["prog"] == pr], r["daily_v"][r["prog"] == pr])[0, 1]) for pr in range(8)]
        within_corrs[s] = float(np.mean(wrs_steady))
        within_corrs_all[s] = float(np.mean(wrs_all))
        dso_eff = float(np.sum(r["ead"]) / np.sum(r["daily_v"]))
        dso_scaling[s] = float(plan2[s]["carry_rate"] * dso_eff * plan2[s]["daily_v"])
        progs = np.unique(r["prog"])
        D_fe = np.column_stack([(r["prog"] == pr).astype(float) for pr in progs])
        X_fe = np.column_stack([r["daily_v"], r["dso"], D_fe])
        b_fe = np.linalg.lstsq(X_fe, r["ead"], rcond=None)[0]
        ead_fe_28 = b_fe[0] * plan2[s]["daily_v"] + b_fe[1] * float(np.mean(r["dso"])) + float(np.mean(b_fe[2:]))
        panel_fe_glm[s] = float(plan2[s]["carry_rate"] * ead_fe_28)

    pure_lot_1 = {s: s2_carry_cost(plan2, s, 1.0, 0.0) for s in SECTORS}
    ce_all = np.concatenate([rec2[s]["cycle_exp"] for s in SECTORS])
    dv_all = np.concatenate([rec2[s]["daily_v"] for s in SECTORS])
    y_all = np.concatenate([rec2[s]["ead"] for s in SECTORS])
    b_pool = np.linalg.lstsq(np.column_stack([ce_all, dv_all]), y_all, rcond=None)[0]
    pooled_c0c1 = {s: s2_carry_cost(plan2, s, float(b_pool[0]), float(b_pool[1])) for s in SECTORS}
    over_side = {s: s2_carry_cost(plan2, s, g_params[s][0] * 2.80, g_params[s][1]) for s in SECTORS}
    generous = {s: 1.18 * dso_scaling[s] for s in SECTORS}

    cutoff_stable, cutoff_recent = {}, {}
    for s in SECTORS:
        r = rec2[s]
        # Stable programs (no mid-archive ERP lot-cadence shift)
        m_st = r["prog"] < 6
        dso_st = float(np.sum(r["ead"][m_st]) / np.sum(r["daily_v"][m_st]))
        cutoff_stable[s] = float(plan2[s]["carry_rate"] * dso_st * plan2[s]["daily_v"])
        m_rc = (r["prog"] < 6) & (r["month"] >= 48)
        dso_rc = float(np.sum(r["ead"][m_rc]) / np.sum(r["daily_v"][m_rc]))
        cutoff_recent[s] = float(plan2[s]["carry_rate"] * dso_rc * plan2[s]["daily_v"])

    hedge = {s: 0.65 * dso_scaling[s] + 0.35 * pooled_c0c1[s] for s in SECTORS}
    hedge_20 = {s: 0.80 * dso_scaling[s] + 0.20 * pooled_c0c1[s] for s in SECTORS}
    hedge_50 = {s: 0.50 * dso_scaling[s] + 0.50 * pooled_c0c1[s] for s in SECTORS}

    # Falsification check F2: out-of-regime post-ERP-migration relative EAD MAE
    # All four models trained strictly on the identical 1,512-row pre-shift/steady split (shifted == 0)
    # and evaluated on the identical 216-row post-shift test split (shifted == 1).
    ce_tr_all = np.concatenate([rec2[s]["cycle_exp"][rec2[s]["shifted"] == 0] for s in SECTORS])
    dv_tr_all = np.concatenate([rec2[s]["daily_v"][rec2[s]["shifted"] == 0] for s in SECTORS])
    y_tr_all = np.concatenate([rec2[s]["ead"][rec2[s]["shifted"] == 0] for s in SECTORS])
    b_pool_tr = np.linalg.lstsq(np.column_stack([ce_tr_all, dv_tr_all]), y_tr_all, rcond=None)[0]

    g_errs, dso_errs, pool_errs, pure_errs = [], [], [], []
    f2_by_sec = {}
    for s in SECTORS:
        r = rec2[s]
        sh = r["shifted"] == 1
        y_sh = r["ead"][sh]
        c0_tr, c1_tr, _ = fit_s2_ols(r, with_intercept=False, mask=(r["shifted"] == 0))
        dso_tr = float(np.sum(r["ead"][r["shifted"] == 0]) / np.sum(r["daily_v"][r["shifted"] == 0]))
        g_e = float(np.mean(np.abs((c0_tr * r["cycle_exp"][sh] + c1_tr * r["daily_v"][sh]) - y_sh) / y_sh))
        d_e = float(np.mean(np.abs((dso_tr * r["daily_v"][sh]) - y_sh) / y_sh))
        p_e = float(np.mean(np.abs((b_pool_tr[0] * r["cycle_exp"][sh] + b_pool_tr[1] * r["daily_v"][sh]) - y_sh) / y_sh))
        u_e = float(np.mean(np.abs((1.0 * r["cycle_exp"][sh]) - y_sh) / y_sh))
        g_errs.append(g_e); dso_errs.append(d_e); pool_errs.append(p_e); pure_errs.append(u_e)
        f2_by_sec[s] = {"golden": round(g_e, 4), "dso": round(d_e, 4), "pooled": round(p_e, 4), "pure_lot": round(u_e, 4)}

    f2 = {
        "golden": float(np.mean(g_errs)),
        "rivals": {
            "dso_throughput": float(np.mean(dso_errs)),
            "pooled_c0c1": float(np.mean(pool_errs)),
            "pure_lot_1x": float(np.mean(pure_errs)),
        },
        "by_sector": f2_by_sec,
        "within_program_r": within_corrs,
        "within_program_r_all": within_corrs_all,
        "pooled_params": {"c0": round(float(b_pool[0]), 4), "c1": round(float(b_pool[1]), 4)},
    }
    return {
        "golden": golden, "golden_unw": golden_unw, "params": g_params, "variants": variants,
        "hurried": dso_scaling, "direct": dso_scaling, "rigorous": panel_fe_glm,
        "one_fact": pure_lot_1, "pooled": pooled_c0c1, "over": over_side,
        "generous": generous, "hedge": hedge, "hedge_20": hedge_20, "hedge_50": hedge_50,
        "cutoff": cutoff_stable, "cutoff_strict": cutoff_recent, "f2": f2,
    }


# =============================================================================
# STEP 3 ESTIMATORS
# =============================================================================
def e_min_gamma(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    k = (mu / sd) ** 2
    th = (sd ** 2) / mu
    return float(mu * stats.gamma.cdf(D, a=k + 1.0, scale=th) + D * stats.gamma.sf(D, a=k, scale=th))


def e_min_lognorm(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    s2 = math.log(1.0 + (sd / mu) ** 2)
    s = math.sqrt(s2)
    m = math.log(mu) - 0.5 * s2
    return float(mu * stats.norm.cdf((math.log(D) - m - s2) / s) + D * stats.norm.sf((math.log(D) - m) / s))


def e_min_norm_clip(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    a, b = (0.0 - mu) / sd, (D - mu) / sd
    ex = mu * (stats.norm.cdf(b) - stats.norm.cdf(a)) - sd * (stats.norm.pdf(b) - stats.norm.pdf(a))
    return float(ex + D * stats.norm.sf(b))


def e_min_beta(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    v = sd ** 2
    t = mu * (1.0 - mu) / v - 1.0
    a, b = mu * t, (1.0 - mu) * t
    return float(mu * stats.beta.cdf(D, a + 1.0, b) + D * stats.beta.sf(D, a, b))


def e_min_invgauss(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    lam = (mu ** 3) / (sd ** 2)
    xs = np.linspace(1e-6, D, 1200)
    dist = stats.invgauss(mu=mu / lam, scale=lam)
    return float(np.trapezoid(dist.sf(xs), xs))


def anova_vc(obs, pq, sizes):
    N = len(obs)
    G = len(sizes)
    grand = float(obs.mean())
    means = np.bincount(pq, weights=obs) / sizes
    msw = float(np.sum((obs - means[pq]) ** 2) / (N - G))
    msb = float(np.sum(sizes * (means - grand) ** 2) / (G - 1))
    n0 = float((N - np.sum(sizes ** 2) / N) / (G - 1))
    tau2 = max(1e-10, (msb - msw) / n0)
    return grand, tau2, msw


def reml_vc(obs, pq, sizes):
    """Exact profile REML variance components for unbalanced one-way random effects."""
    means = np.bincount(pq, weights=obs) / sizes
    ssw = float(np.sum((obs - means[pq]) ** 2))

    def neg_reml(th):
        tau2 = math.exp(th[0])
        se2 = math.exp(th[1])
        w = sizes / (se2 + sizes * tau2)
        sw = float(np.sum(w))
        mu = float(np.sum(w * means) / sw)
        logdet = float(np.sum((sizes - 1.0) * np.log(se2) + np.log(se2 + sizes * tau2))) + math.log(sw)
        quad = ssw / se2 + float(np.sum(w * ((means - mu) ** 2)))
        return 0.5 * (logdet + quad)

    _, tau2_0, se2_0 = anova_vc(obs, pq, sizes)
    res = optimize.minimize(
        neg_reml,
        [math.log(tau2_0), math.log(se2_0)],
        method="Nelder-Mead",
        options={"xatol": 1e-10, "fatol": 1e-10, "maxiter": 5000},
    )
    tau2 = max(1e-10, math.exp(float(res.x[0])))
    se2 = max(1e-10, math.exp(float(res.x[1])))
    w = sizes / (se2 + sizes * tau2)
    mu_hat = float(np.sum(w * means) / np.sum(w))
    return mu_hat, tau2, se2


def wls_support_vc(obs, pq_means, sizes):
    vs = np.array([1.0, 2.0, 3.0, 4.0, 6.0, 8.0])
    emp_v = np.array([float(np.var(obs, ddof=1))] + [float(np.var(pq_means[sizes == v], ddof=1)) for v in [2, 3, 4, 6, 8]])
    ns = np.array([float(len(obs))] + [float(np.sum(sizes == v)) for v in [2, 3, 4, 6, 8]])
    w = ns / (2.0 * emp_v ** 2)
    X = np.column_stack([np.ones_like(vs), 1.0 / vs])
    b = np.linalg.lstsq(X * np.sqrt(w)[:, None], emp_v * np.sqrt(w), rcond=None)[0]
    return float(obs.mean()), max(1e-10, float(b[0])), max(1e-10, float(b[1]))


def _gaussian_mixed_ll(tau2, se2, obs, pq, sizes):
    N = len(obs)
    means = np.bincount(pq, weights=obs) / sizes
    ssw = float(np.sum((obs - means[pq]) ** 2))
    v = tau2 + se2 / sizes
    mu = float(np.sum(means / v) / np.sum(1.0 / v))
    logdet = float(np.sum((sizes - 1.0) * np.log(se2) + np.log(se2 + sizes * tau2)))
    quad = ssw / se2 + float(np.sum(sizes * ((means - mu) ** 2) / (se2 + sizes * tau2)))
    return -0.5 * (N * math.log(2.0 * math.pi) + logdet + quad)


def compute_step3(rec3, plan3):
    ests = {s: anova_vc(rec3[s]["obs"], rec3[s]["pq"], rec3[s]["sizes"]) for s in SECTORS}
    remls = {s: reml_vc(rec3[s]["obs"], rec3[s]["pq"], rec3[s]["sizes"]) for s in SECTORS}
    wlss = {s: wls_support_vc(rec3[s]["obs"], rec3[s]["pq_means"], rec3[s]["sizes"]) for s in SECTORS}
    rec_ests = {}
    for s in SECTORS:
        r = rec3[s]
        keep_pq = r["qtr_pq"] >= 9
        pq_map = np.where(keep_pq)[0]
        remap = {old: new for new, old in enumerate(pq_map)}
        keep_obs = np.isin(r["pq"], pq_map)
        new_pq = np.array([remap[x] for x in r["pq"][keep_obs]], dtype=int)
        rec_ests[s] = anova_vc(r["obs"][keep_obs], new_pq, r["sizes"][keep_pq])

    golden = {}
    variants = {k: {} for k in [
        "anova_gamma", "reml_gamma", "anova_lognorm", "anova_beta",
        "anova_norm", "anova_invgauss", "wls_gamma", "recent4y_gamma",
    ]}
    for s in SECTORS:
        p = plan3[s]
        E, D, m = p["E_annual"], p["D"], p["m_fy28"]
        mu_h, tau2_h, se2_h = ests[s]
        sd_h = math.sqrt(tau2_h + se2_h / m)
        mu_r, tau2_r, se2_r = remls[s]
        sd_r = math.sqrt(tau2_r + se2_r / m)
        mu_w, tau2_w, se2_w = wlss[s]
        sd_w = math.sqrt(tau2_w + se2_w / m)
        mu_rc, tau2_rc, se2_rc = rec_ests[s]
        sd_rc = math.sqrt(tau2_rc + se2_rc / m)

        golden[s] = E * e_min_gamma(mu_h, sd_h, D)
        variants["anova_gamma"][s] = golden[s]
        variants["reml_gamma"][s] = E * e_min_gamma(mu_r, sd_r, D)
        variants["anova_lognorm"][s] = E * e_min_lognorm(mu_h, sd_h, D)
        variants["anova_beta"][s] = E * e_min_beta(mu_h, sd_h, D)
        variants["anova_norm"][s] = E * e_min_norm_clip(mu_h, sd_h, D)
        variants["anova_invgauss"][s] = E * e_min_invgauss(mu_h, sd_h, D)
        variants["wls_gamma"][s] = E * e_min_gamma(mu_w, sd_w, D)
        variants["recent4y_gamma"][s] = E * e_min_gamma(mu_rc, sd_rc, D)

    tau2_pool = float(np.mean([ests[s][1] for s in SECTORS]))
    se2_pool = float(np.mean([ests[s][2] for s in SECTORS]))

    clt_iid, emp_obligor, emp_pq, emp_v8, emp_v6plus, emp_secq, pooled_vc, generous_pq_var = (
        {}, {}, {}, {}, {}, {}, {}, {}
    )
    for s in SECTORS:
        p = plan3[s]
        E, D, m = p["E_annual"], p["D"], p["m_fy28"]
        mu_h, tau2_h, se2_h = ests[s]
        r = rec3[s]
        sd_clt = math.sqrt(float(np.var(r["obs"], ddof=1)) / m)
        clt_iid[s] = E * e_min_gamma(mu_h, sd_clt, D)
        emp_obligor[s] = E * float(np.mean(np.minimum(r["obs"], D)))
        emp_pq[s] = E * float(np.mean(np.minimum(r["pq_means"], D)))
        emp_v8[s] = E * float(np.mean(np.minimum(r["pq_means"][r["sizes"] == 8], D)))
        emp_v6plus[s] = E * float(np.mean(np.minimum(r["pq_means"][r["sizes"] >= 6], D)))
        sec_q = np.array([float(np.mean(r["pq_means"][r["qtr_pq"] == q])) for q in range(len(np.unique(r["qtr_pq"])))])
        emp_secq[s] = E * float(np.mean(np.minimum(sec_q, D)))
        sd_pol = math.sqrt(tau2_pool + se2_pool / m)
        pooled_vc[s] = E * e_min_gamma(mu_h, sd_pol, D)
        sd_gen = float(np.std(r["pq_means"], ddof=1))
        generous_pq_var[s] = E * e_min_gamma(mu_h, sd_gen, D)

    hedge = {s: 0.80 * clt_iid[s] + 0.20 * pooled_vc[s] for s in SECTORS}
    hedge_20 = {s: 0.85 * clt_iid[s] + 0.15 * pooled_vc[s] for s in SECTORS}
    hedge_50 = {s: 0.65 * clt_iid[s] + 0.35 * pooled_vc[s] for s in SECTORS}

    # Falsification F3a: held-out v=8 block-SD MAE trained strictly on v <= 6
    g_f3, clt_f3, ob_f3, pool_f3 = [], [], [], []
    sub_ests = {}
    for s in SECTORS:
        r = rec3[s]
        keep_pq = r["sizes"] <= 6
        pq_map = np.where(keep_pq)[0]
        remap = {old: new for new, old in enumerate(pq_map)}
        keep_obs = np.isin(r["pq"], pq_map)
        new_pq = np.array([remap[x] for x in r["pq"][keep_obs]], dtype=int)
        sub_ests[s] = anova_vc(r["obs"][keep_obs], new_pq, r["sizes"][keep_pq])
    t2_sub_pool = float(np.mean([sub_ests[s][1] for s in SECTORS]))
    s2_sub_pool = float(np.mean([sub_ests[s][2] for s in SECTORS]))
    f3_by_sec = {}
    for s in SECTORS:
        r = rec3[s]
        obs_sd8 = float(np.std(r["pq_means"][r["sizes"] == 8], ddof=1))
        _, t2, s2 = sub_ests[s]
        pred_g = math.sqrt(t2 + s2 / 8.0)
        pred_clt = math.sqrt(float(np.var(r["obs"][np.isin(r["pq"], np.where(r["sizes"] <= 6)[0])], ddof=1)) / 8.0)
        pred_ob = float(np.std(r["pq_means"][r["sizes"] <= 6], ddof=1))
        pred_pool = math.sqrt(t2_sub_pool + s2_sub_pool / 8.0)
        g_f3.append(abs(pred_g - obs_sd8))
        clt_f3.append(abs(pred_clt - obs_sd8))
        ob_f3.append(abs(pred_ob - obs_sd8))
        pool_f3.append(abs(pred_pool - obs_sd8))
        f3_by_sec[s] = {
            "obs_sd_v8": round(obs_sd8, 5), "golden_pred_v8": round(pred_g, 5),
            "clt_pred_v8": round(pred_clt, 5), "unrescaled_pred_v8": round(pred_ob, 5),
            "pooled_vc_pred_v8": round(pred_pool, 5),
        }

    # Falsification F3b: within-sector random-effects ANOVA F-tests (H0: tau_s=0) &
    # cross-sector dispersion ANOVA / Levene / Bartlett / Mixed-Effects LRT across v in {2,3,4,6,8}
    within_anova = {}
    within_res = []
    for s in SECTORS:
        r = rec3[s]
        N, G = len(r["obs"]), len(r["sizes"])
        grand = float(r["obs"].mean())
        means = np.bincount(r["pq"], weights=r["obs"]) / r["sizes"]
        msw = float(np.sum((r["obs"] - means[r["pq"]]) ** 2) / (N - G))
        msb = float(np.sum(r["sizes"] * (means - grand) ** 2) / (G - 1))
        F_stat = msb / msw
        p_val = float(stats.f.sf(F_stat, G - 1, N - G))
        within_anova[s] = {"F": round(F_stat, 3), "df1": G - 1, "df2": N - G, "p": p_val}
        within_res.append(r["obs"] - means[r["pq"]])

    lev_F, lev_p = stats.levene(*within_res, center="median")
    bart_chi2, bart_p = stats.bartlett(*within_res)

    # Full Gaussian mixed-effects LRT across all 33,120 obligor-quarters and v in {2,3,4,6,8}
    ll_sep = 0.0
    for s in SECTORS:
        r = rec3[s]
        res = optimize.minimize(
            lambda th: -_gaussian_mixed_ll(math.exp(th[0]), math.exp(th[1]), r["obs"], r["pq"], r["sizes"]),
            [math.log(0.0005), math.log(0.008)],
            method="Nelder-Mead",
        )
        ll_sep += -float(res.fun)
    res_p = optimize.minimize(
        lambda th: -sum(_gaussian_mixed_ll(math.exp(th[0]), math.exp(th[1]), rec3[s]["obs"], rec3[s]["pq"], rec3[s]["sizes"]) for s in SECTORS),
        [math.log(0.0005), math.log(0.008)],
        method="Nelder-Mead",
    )
    lr_chi2 = 2.0 * (ll_sep - (-float(res_p.fun)))
    lr_p = float(stats.chi2.sf(lr_chi2, df=4))

    # Nested dispersion ANOVA F-test across v in {2,3,4,6,8} on (L_bar - mu_s)^2 ~ sector * (1 + 1/v)
    X_null, X_full, y_all = [], [], []
    for idx, s in enumerate(SECTORS):
        r = rec3[s]
        y = (r["pq_means"] - float(r["obs"].mean())) ** 2
        inv_v = 1.0 / r["sizes"]
        n = len(y)
        X_null.append(np.column_stack([np.ones(n), inv_v]))
        blk = np.zeros((n, 6))
        blk[:, 2 * idx] = 1.0
        blk[:, 2 * idx + 1] = inv_v
        X_full.append(blk)
        y_all.append(y)
    Xn = np.vstack(X_null); Xf = np.vstack(X_full); ya = np.concatenate(y_all)
    rss0 = float(np.sum((ya - Xn @ np.linalg.lstsq(Xn, ya, rcond=None)[0]) ** 2))
    rss1 = float(np.sum((ya - Xf @ np.linalg.lstsq(Xf, ya, rcond=None)[0]) ** 2))
    F_nest = ((rss0 - rss1) / 4.0) / (rss1 / (len(ya) - 6))
    p_nest = float(stats.f.sf(F_nest, 4, len(ya) - 6))

    # Empirical block SDs by support size v in {2,3,4,6,8}
    emp_sd_by_v = {}
    for s in SECTORS:
        r = rec3[s]
        emp_sd_by_v[s] = {
            "v1": round(float(np.std(r["obs"], ddof=1)), 4),
            **{f"v{v}": round(float(np.std(r["pq_means"][r["sizes"] == v], ddof=1)), 4) for v in (2, 3, 4, 6, 8)},
        }

    f3 = {
        "golden": float(np.mean(g_f3)),
        "rivals": {
            "clt_iid": float(np.mean(clt_f3)),
            "unrescaled_pq": float(np.mean(ob_f3)),
            "pooled_vc": float(np.mean(pool_f3)),
        },
        "by_sector": f3_by_sec,
        "emp_sd_by_v": emp_sd_by_v,
        "within_sector_anova": within_anova,
        "cross_sector_levene_F": round(float(lev_F), 2),
        "cross_sector_levene_p": float(lev_p),
        "cross_sector_bartlett_chi2": round(float(bart_chi2), 1),
        "cross_sector_bartlett_p": float(bart_p),
        "cross_sector_lrt_chi2": round(float(lr_chi2), 1),
        "cross_sector_lrt_df": 4,
        "cross_sector_lrt_p": float(lr_p),
        "nested_dispersion_anova_F": round(float(F_nest), 2),
        "nested_dispersion_anova_df1": 4,
        "nested_dispersion_anova_df2": int(len(ya) - 6),
        "nested_dispersion_anova_p": float(p_nest),
        "pooled_params": {"tau": round(math.sqrt(tau2_pool), 4), "se": round(math.sqrt(se2_pool), 4)},
    }
    return {
        "golden": golden, "params": ests, "variants": variants,
        "hurried": clt_iid, "direct": emp_obligor, "rigorous": clt_iid,
        "one_fact": pooled_vc, "over": emp_obligor, "emp_pq": emp_pq, "secq": emp_secq,
        "generous": generous_pq_var, "hedge": hedge, "hedge_20": hedge_20, "hedge_50": hedge_50,
        "cutoff": emp_v8, "cutoff_strict": emp_v6plus, "f3": f3,
    }


def net_contrib(s1_map, s2_map, s3_map, fixed_amort, hurdle):
    out = {s: round(s1_map[s] - s2_map[s] - s3_map[s] - fixed_amort[s], 6) for s in SECTORS}
    out["PASS"] = hurdle
    return out


def winner_of(nc):
    return max(nc, key=lambda k: nc[k])


def compute_all(target_dir=WD.TARGET_DIR):
    rec1, rec2, rec3, plan1, plan2, plan3, fixed_amort, hurdle, controls = load_pack_inputs(target_dir)
    r1 = compute_step1(rec1, plan1)
    r2 = compute_step2(rec2, plan2)
    r3 = compute_step3(rec3, plan3)

    golden_nc = net_contrib(r1["golden"], r2["golden"], r3["golden"], fixed_amort, hurdle)
    call = winner_of(golden_nc)
    assert call == "CORE_DISC", f"Unexpected winner {call}: {golden_nc}"

    # Full 640 Cartesian variant battery
    v1_names = list(r1["variants"].keys())
    v2_names = list(r2["variants"].keys())
    v3_names = list(r3["variants"].keys())
    cart_flips = 0
    cart_nc = {m: [] for m in list(SECTORS) + ["PASS"]}
    cart_rows = []
    for n1, n2, n3 in itertools.product(v1_names, v2_names, v3_names):
        nc = net_contrib(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3], fixed_amort, hurdle)
        w = winner_of(nc)
        if w != call:
            cart_flips += 1
        for m in cart_nc:
            cart_nc[m].append(nc[m])
        cart_rows.append({"name": f"{n1}__{n2}__{n3}", "winner": w, "nc": nc})

    ranked = sorted(golden_nc.items(), key=lambda kv: -kv[1])
    min_clearance = ranked[0][1] - ranked[1][1]
    max_spread = max(max(abs(v - golden_nc[m]) for v in cart_nc[m]) for m in SECTORS)
    clearance_ratio = min_clearance / max_spread

    # Bands: wider of +/-3% floor and defensible variant family span
    def make_bands(r_obj):
        out_b = {}
        out_v = {}
        for s in SECTORS:
            g = r_obj["golden"][s]
            vvals = [r_obj["variants"][vn][s] for vn in r_obj["variants"]]
            lo_v, hi_v = min(vvals), max(vvals)
            lo_b = min(lo_v, g * 0.97)
            hi_b = max(hi_v, g * 1.03)
            out_b[s] = [round(lo_b, 2), round(hi_b, 2)]
            out_v[s] = [round(lo_v, 3), round(hi_v, 3)]
        return out_b, out_v

    b1, v1_rng = make_bands(r1)
    b2, v2_rng = make_bands(r2)
    b3, v3_rng = make_bands(r3)

    # All named routes & factorial lattice
    def route_entry(m1, m2, m3):
        nc = net_contrib(m1, m2, m3, fixed_amort, hurdle)
        return {
            "winner": winner_of(nc),
            "winner_label": LABELS[winner_of(nc)],
            "nc": {k: round(v, 3) for k, v in nc.items()},
            "s1": {s: round(m1[s], 3) for s in SECTORS},
            "s2": {s: round(m2[s], 3) for s in SECTORS},
            "s3": {s: round(m3[s], 3) for s in SECTORS},
        }

    routes = {
        "golden": route_entry(r1["golden"], r2["golden"], r3["golden"]),
        "reflex": route_entry(r1["hurried"], r2["hurried"], r3["hurried"]),
        "direct": route_entry(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous": route_entry(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "cutoff": route_entry(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "cutoff_strict": route_entry(r1["cutoff_strict"], r2["cutoff_strict"], r3["cutoff_strict"]),
        "generous": route_entry(r1["generous"], r2["generous"], r3["generous"]),
        "hedge": route_entry(r1["hedge"], r2["hedge"], r3["hedge"]),
        "hedge_20": route_entry(r1["hedge_20"], r2["hedge_20"], r3["hedge_20"]),
        "hedge_50": route_entry(r1["hedge_50"], r2["hedge_50"], r3["hedge_50"]),
        "S1_dropped": route_entry(r1["hurried"], r2["golden"], r3["golden"]),
        "S2_dropped": route_entry(r1["golden"], r2["hurried"], r3["golden"]),
        "S3_dropped": route_entry(r1["golden"], r2["golden"], r3["hurried"]),
        "S1_S2_dropped": route_entry(r1["hurried"], r2["hurried"], r3["golden"]),
        "S1_S3_dropped": route_entry(r1["hurried"], r2["golden"], r3["hurried"]),
        "S2_S3_dropped": route_entry(r1["golden"], r2["hurried"], r3["hurried"]),
        "S1_alone": route_entry(r1["golden"], r2["hurried"], r3["hurried"]),
        "S2_alone": route_entry(r1["hurried"], r2["golden"], r3["hurried"]),
        "S3_alone": route_entry(r1["hurried"], r2["hurried"], r3["golden"]),
        "ofs_S1": route_entry(r1["one_fact"], r2["golden"], r3["golden"]),
        "ofs_S2": route_entry(r1["golden"], r2["one_fact"], r3["golden"]),
        "ofs_S3": route_entry(r1["golden"], r2["golden"], r3["one_fact"]),
        "over_S1": route_entry(r1["over"], r2["golden"], r3["golden"]),
        "over_S2": route_entry(r1["golden"], r2["over"], r3["golden"]),
        "over_S3": route_entry(r1["golden"], r2["golden"], r3["over"]),
    }

    # Composite falsification scores
    comp_fals = {
        "golden": round(r1["f1"]["golden"] + r2["f2"]["golden"] + 10.0 * r3["f3"]["golden"], 4),
        "reflex_raw_dso_clt": round(r1["f1"]["rivals"]["raw_headroom"] + r2["f2"]["rivals"]["dso_throughput"] + 10.0 * r3["f3"]["rivals"]["clt_iid"], 4),
        "rigorous_1to1_dso_clt": round(r1["f1"]["rivals"]["one_to_one_lc"] + r2["f2"]["rivals"]["dso_throughput"] + 10.0 * r3["f3"]["rivals"]["clt_iid"], 4),
        "pooled_all_steps": round(r1["f1"]["rivals"]["pooled_frontier"] + r2["f2"]["rivals"]["pooled_c0c1"] + 10.0 * r3["f3"]["rivals"]["pooled_vc"], 4),
        "unrescaled_pure_lot": round(r1["f1"]["rivals"]["one_to_one_lc"] + r2["f2"]["rivals"]["pure_lot_1x"] + 10.0 * r3["f3"]["rivals"]["unrescaled_pq"], 4),
    }

    # Parameter perturbations across defensible spread (and +/-10% stress on fitted structural parameters)
    perturbations = []
    for label_p, mult_phi, mult_c0, mult_tau in [
        ("phi_s -10%", 0.90, 1.00, 1.00),
        ("phi_s +10%", 1.10, 1.00, 1.00),
        ("c0_s -10%",  1.00, 0.90, 1.00),
        ("c0_s +10%",  1.00, 1.10, 1.00),
        ("tau_s -10%", 1.00, 1.00, 0.90),
        ("tau_s +10%", 1.00, 1.00, 1.10),
    ]:
        p_s1 = {s: s1_fee_revenue(plan1, s, r1["params"][s][0], r1["params"][s][1] * mult_phi) for s in SECTORS}
        p_s2 = {s: s2_carry_cost(plan2, s, r2["params"][s][0] * mult_c0, r2["params"][s][1]) for s in SECTORS}
        p_s3 = {
            s: plan3[s]["E_annual"] * e_min_gamma(
                r3["params"][s][0],
                math.sqrt((math.sqrt(r3["params"][s][1]) * mult_tau) ** 2 + r3["params"][s][2] / plan3[s]["m_fy28"]),
                plan3[s]["D"],
            )
            for s in SECTORS
        }
        nc_p = net_contrib(p_s1, p_s2, p_s3, fixed_amort, hurdle)
        w_p = winner_of(nc_p)
        perturbations.append({
            "input": label_p,
            "answer": w_p,
            "core_nc_cad_m": round(nc_p["CORE_DISC"], 3),
            "runner_up": sorted(nc_p.items(), key=lambda kv: -kv[1])[1][0],
            "runner_up_nc_cad_m": round(sorted(nc_p.items(), key=lambda kv: -kv[1])[1][1], 3),
        })

    # Monthly Step 1 detail for golden workbook
    s1_monthly_table = []
    for s in SECTORS:
        pl = plan1[s]
        a_h, p_h = r1["params"][s]
        for mi, fm in enumerate(pl["months"]):
            lim = float(pl["limit"][mi])
            lc = float(pl["lc"][mi])
            dem = float(pl["demand"][mi])
            lcr = lc / lim
            eff_cap = lim * max(0.0, a_h - p_h * lcr)
            dep = min(dem, eff_cap)
            fee = dep * (pl["fee_rate"] / 12.0)
            s1_monthly_table.append({
                "sector": s, "month": fm, "limit": lim, "lc": lc, "demand": dem,
                "lc_ratio": round(lcr, 5), "eff_cap": round(eff_cap, 4),
                "deployable": round(dep, 4), "fee_cad_m": round(fee, 5),
                "fee_rate": pl["fee_rate"],
            })

    # Step 2 FY28 detail for golden workbook
    s2_table = []
    for s in SECTORS:
        pl = plan2[s]
        c0, c1, _ = r2["params"][s]
        cyc = pl["lanes"] * pl["lot_size"]
        ead_28 = c0 * cyc + c1 * pl["daily_v"]
        carry = pl["carry_rate"] * ead_28
        s2_table.append({
            "sector": s, "label": LABELS[s],
            "lanes": int(round(pl["lanes"])), "lot_size": pl["lot_size"],
            "cycle_exp": round(cyc, 4), "daily_v": pl["daily_v"],
            "c0": round(c0, 4), "c1": round(c1, 4),
            "ead_fy28": round(ead_28, 4), "carry_rate": pl["carry_rate"],
            "carry_cad_m": round(carry, 3),
            "dso_carry_cad_m": round(r2["hurried"][s], 3),
            "fe_glm_carry_cad_m": round(r2["rigorous"][s], 3),
        })

    # Step 3 FY28 detail for golden workbook
    s3_table = []
    for s in SECTORS:
        pl = plan3[s]
        mu_h, t2_h, s2_h = r3["params"][s]
        sd_m = math.sqrt(t2_h + s2_h / pl["m_fy28"])
        emin = e_min_gamma(mu_h, sd_m, pl["D"])
        s3_table.append({
            "sector": s, "label": LABELS[s],
            "E_annual": pl["E_annual"], "m_fy28": pl["m_fy28"], "D": pl["D"],
            "mu": round(mu_h, 5), "tau": round(math.sqrt(t2_h), 5), "se": round(math.sqrt(s2_h), 5),
            "tau2": round(t2_h, 7), "se2": round(s2_h, 7),
            "block_var_m": round(t2_h + s2_h / pl["m_fy28"], 7),
            "block_sd_m": round(sd_m, 5),
            "retained_rate": round(emin, 6),
            "retained_ecl_cad_m": round(pl["E_annual"] * emin, 3),
            "clt_ecl_cad_m": round(r3["hurried"][s], 3),
            "obligor_ecl_cad_m": round(r3["direct"][s], 3),
            "pooled_vc_ecl_cad_m": round(r3["one_fact"][s], 3),
        })

    # Main summary table
    summary_table = []
    for s in SECTORS:
        nc_val = golden_nc[s]
        summary_table.append({
            "sector": s,
            "label": LABELS[s],
            "step1_fee_cad_m": round(r1["golden"][s], 3),
            "step2_carry_cad_m": round(r2["golden"][s], 3),
            "step3_ecl_cad_m": round(r3["golden"][s], 3),
            "fixed_amort_cad_m": round(fixed_amort[s], 2),
            "net_contrib_cad_m": round(nc_val, 3),
            "vs_hurdle_cad_m": round(nc_val - hurdle, 3),
            "decision": "ACQUIRE" if s == call else "REJECT",
        })

    # Valid routes summary (6 clean routes for Alternative Answers / Paths box)
    valid_routes = [
        {
            "name": "Step 1 QR tau=0.95 frontier",
            "step": "Step 1",
            "s1": {s: round(r1["variants"]["qr_95"][s], 3) for s in SECTORS},
            "nc_core": round(net_contrib(r1["variants"]["qr_95"], r2["golden"], r3["golden"], fixed_amort, hurdle)["CORE_DISC"], 3),
            "winner": winner_of(net_contrib(r1["variants"]["qr_95"], r2["golden"], r3["golden"], fixed_amort, hurdle)),
        },
        {
            "name": "Step 1 16-quantile-bin mean-x P97 OLS frontier",
            "step": "Step 1",
            "s1": {s: round(r1["variants"]["bin16_p97"][s], 3) for s in SECTORS},
            "nc_core": round(net_contrib(r1["variants"]["bin16_p97"], r2["golden"], r3["golden"], fixed_amort, hurdle)["CORE_DISC"], 3),
            "winner": winner_of(net_contrib(r1["variants"]["bin16_p97"], r2["golden"], r3["golden"], fixed_amort, hurdle)),
        },
        {
            "name": "Step 2 WLS (1/V^2) cycle-stock model",
            "step": "Step 2",
            "s2": {s: round(r2["variants"]["wls_inv_v2"][s], 3) for s in SECTORS},
            "nc_core": round(net_contrib(r1["golden"], r2["variants"]["wls_inv_v2"], r3["golden"], fixed_amort, hurdle)["CORE_DISC"], 3),
            "winner": winner_of(net_contrib(r1["golden"], r2["variants"]["wls_inv_v2"], r3["golden"], fixed_amort, hurdle)),
        },
        {
            "name": "Step 2 Huber robust regression with intercept",
            "step": "Step 2",
            "s2": {s: round(r2["variants"]["huber_int"][s], 3) for s in SECTORS},
            "nc_core": round(net_contrib(r1["golden"], r2["variants"]["huber_int"], r3["golden"], fixed_amort, hurdle)["CORE_DISC"], 3),
            "winner": winner_of(net_contrib(r1["golden"], r2["variants"]["huber_int"], r3["golden"], fixed_amort, hurdle)),
        },
        {
            "name": "Step 3 exact profile REML variance components + Gamma",
            "step": "Step 3",
            "s3": {s: round(r3["variants"]["reml_gamma"][s], 3) for s in SECTORS},
            "nc_core": round(net_contrib(r1["golden"], r2["golden"], r3["variants"]["reml_gamma"], fixed_amort, hurdle)["CORE_DISC"], 3),
            "winner": winner_of(net_contrib(r1["golden"], r2["golden"], r3["variants"]["reml_gamma"], fixed_amort, hurdle)),
        },
        {
            "name": "Step 3 ANOVA variance components + Lognormal stop-loss",
            "step": "Step 3",
            "s3": {s: round(r3["variants"]["anova_lognorm"][s], 3) for s in SECTORS},
            "nc_core": round(net_contrib(r1["golden"], r2["golden"], r3["variants"]["anova_lognorm"], fixed_amort, hurdle)["CORE_DISC"], 3),
            "winner": winner_of(net_contrib(r1["golden"], r2["golden"], r3["variants"]["anova_lognorm"], fixed_amort, hurdle)),
        },
    ]

    figures = {
        "seed": SEED,
        "call": call,
        "call_label": LABELS[call],
        "hurdle_cad_m": hurdle,
        "fixed_amort_cad_m": fixed_amort,
        "controls": controls,
        "step1_golden": {s: round(r1["golden"][s], 3) for s in SECTORS},
        "step1_bands": b1,
        "step1_variant_ranges": v1_rng,
        "step1_params": {s: {"alpha": round(r1["params"][s][0], 4), "phi": round(r1["params"][s][1], 4)} for s in SECTORS},
        "step1_variants": {vn: {s: round(v[s], 3) for s in SECTORS} for vn, v in r1["variants"].items()},
        "step1_monthly_table": s1_monthly_table,
        "step2_golden": {s: round(r2["golden"][s], 3) for s in SECTORS},
        "step2_golden_unw": {s: round(r2["golden_unw"][s], 3) for s in SECTORS},
        "step2_bands": b2,
        "step2_variant_ranges": v2_rng,
        "step2_params": {s: {"c0": round(r2["params"][s][0], 4), "c1": round(r2["params"][s][1], 4)} for s in SECTORS},
        "step2_variants": {vn: {s: round(v[s], 3) for s in SECTORS} for vn, v in r2["variants"].items()},
        "step2_table": s2_table,
        "step3_golden": {s: round(r3["golden"][s], 3) for s in SECTORS},
        "step3_bands": b3,
        "step3_variant_ranges": v3_rng,
        "step3_params": {
            s: {"mu": round(r3["params"][s][0], 5), "tau": round(math.sqrt(r3["params"][s][1]), 5), "se": round(math.sqrt(r3["params"][s][2]), 5)}
            for s in SECTORS
        },
        "step3_variants": {vn: {s: round(v[s], 3) for s in SECTORS} for vn, v in r3["variants"].items()},
        "step3_table": s3_table,
        "summary_table": summary_table,
        "golden_nc": {k: round(v, 3) for k, v in golden_nc.items()},
        "golden_nc_full": {k: round(v, 6) for k, v in golden_nc.items()},
        "clearance_vs_xbdr_full_cad_m": round(golden_nc["CORE_DISC"] - golden_nc["XBDR_EXPT"], 3),
        "clearance_vs_xbdr_full_6dp": round(golden_nc["CORE_DISC"] - golden_nc["XBDR_EXPT"], 6),
        "clearance_vs_xbdr_display_cad_m": round(round(golden_nc["CORE_DISC"], 3) - round(golden_nc["XBDR_EXPT"], 3), 3),
        "cartesian": {
            "total": len(cart_rows),
            "flips": cart_flips,
            "min_clearance_cad_m": round(min_clearance, 3),
            "max_spread_cad_m": round(max_spread, 3),
            "clearance_to_spread_ratio": round(clearance_ratio, 2),
            "ranges": {m: [round(min(cart_nc[m]), 3), round(max(cart_nc[m]), 3)] for m in cart_nc},
        },
        "falsification": {
            "f1": {
                "golden": round(r1["f1"]["golden"], 4),
                "rivals": {k: round(v, 4) for k, v in r1["f1"]["rivals"].items()},
                "ratios": {k: round(v / r1["f1"]["golden"], 1) for k, v in r1["f1"]["rivals"].items()},
                "by_sector": r1["f1"]["by_sector"],
                "ols_mean_slopes": {k: round(v, 3) for k, v in r1["f1"]["ols_mean_slopes"].items()},
                "pooled_params": r1["f1"]["pooled_params"],
                "core_lc_exceed_all_pct": r1["f1"]["core_lc_exceed_all_pct"],
                "core_lc_exceed_q4_pct": r1["f1"]["core_lc_exceed_q4_pct"],
            },
            "f2": {
                "golden": round(r2["f2"]["golden"], 4),
                "rivals": {k: round(v, 4) for k, v in r2["f2"]["rivals"].items()},
                "ratios": {k: round(v / r2["f2"]["golden"], 1) for k, v in r2["f2"]["rivals"].items()},
                "by_sector": r2["f2"]["by_sector"],
                "within_program_r": {k: round(v, 3) for k, v in r2["f2"]["within_program_r"].items()},
                "within_program_r_all": {k: round(v, 3) for k, v in r2["f2"]["within_program_r_all"].items()},
                "pooled_params": r2["f2"]["pooled_params"],
            },
            "f3": {
                "golden": round(r3["f3"]["golden"], 5),
                "rivals": {k: round(v, 5) for k, v in r3["f3"]["rivals"].items()},
                "ratios": {k: round(v / r3["f3"]["golden"], 1) for k, v in r3["f3"]["rivals"].items()},
                "by_sector": r3["f3"]["by_sector"],
                "emp_sd_by_v": r3["f3"]["emp_sd_by_v"],
                "within_sector_anova": r3["f3"]["within_sector_anova"],
                "cross_sector_levene_F": r3["f3"]["cross_sector_levene_F"],
                "cross_sector_levene_p": r3["f3"]["cross_sector_levene_p"],
                "cross_sector_bartlett_chi2": r3["f3"]["cross_sector_bartlett_chi2"],
                "cross_sector_bartlett_p": r3["f3"]["cross_sector_bartlett_p"],
                "cross_sector_lrt_chi2": r3["f3"]["cross_sector_lrt_chi2"],
                "cross_sector_lrt_df": r3["f3"]["cross_sector_lrt_df"],
                "cross_sector_lrt_p": r3["f3"]["cross_sector_lrt_p"],
                "nested_dispersion_anova_F": r3["f3"]["nested_dispersion_anova_F"],
                "nested_dispersion_anova_df1": r3["f3"]["nested_dispersion_anova_df1"],
                "nested_dispersion_anova_df2": r3["f3"]["nested_dispersion_anova_df2"],
                "nested_dispersion_anova_p": r3["f3"]["nested_dispersion_anova_p"],
                "pooled_params": r3["f3"]["pooled_params"],
            },
            "composite": comp_fals,
            "composite_ratios": {
                k: round(v / comp_fals["golden"], 1)
                for k, v in comp_fals.items()
                if k != "golden"
            },
        },
        # R3 archive falsification & hygiene bundle (tied to effort.json R3)
        "r3_falsification_checks": {
            "f1_high_lc_mae": round(r1["f1"]["golden"], 4),
            "f2_erp_shift_mae": round(r2["f2"]["golden"], 4),
            "f3_heldout_v8_sd_mae": round(r3["f3"]["golden"], 5),
            "composite_error": comp_fals["golden"],
            "archive_hygiene_unique_daily": controls["daily_unique_rows"],
            "archive_hygiene_settled_obligor": controls["loss_settled_rows"],
        },
        "routes": routes,
        "valid_routes": valid_routes,
        "perturbations": perturbations,
    }

    # Build effort.json directly from figures (exact match to DESIGN_NOTE.md ## Effort test & ## Results chain)
    # Note: R3 has 6 cells: quick misses all 6 (0/6 -> Missed); careful cleans archive hygiene (2/6) + checks
    # within-program R2/mean checks (3/6 -> Partly, 50% share), thorough passes all 6 (6/6 -> Right).
    r3_quick = {
        "f1_high_lc_mae": figures["falsification"]["f1"]["rivals"]["raw_headroom"],
        "f2_erp_shift_mae": figures["falsification"]["f2"]["rivals"]["dso_throughput"],
        "f3_heldout_v8_sd_mae": figures["falsification"]["f3"]["rivals"]["unrescaled_pq"],
        "composite_error": comp_fals["reflex_raw_dso_clt"],
        "archive_hygiene_unique_daily": controls["daily_raw_rows"],
        "archive_hygiene_settled_obligor": controls["loss_raw_rows"],
    }
    r3_careful = {
        "f1_high_lc_mae": figures["falsification"]["f1"]["rivals"]["raw_headroom"],
        "f2_erp_shift_mae": figures["falsification"]["f2"]["rivals"]["dso_throughput"],
        "f3_heldout_v8_sd_mae": figures["falsification"]["f3"]["rivals"]["clt_iid"],
        "composite_error": comp_fals["reflex_raw_dso_clt"],
        "archive_hygiene_unique_daily": controls["daily_unique_rows"],
        "archive_hygiene_settled_obligor": controls["loss_settled_rows"],
    }

    # Select 32 representative Cartesian variants (including extremes) for effort.json forcing block
    sorted_cart = sorted(cart_rows, key=lambda x: x["nc"]["CORE_DISC"])
    fam_sample = sorted_cart[:10] + sorted_cart[len(sorted_cart) // 2 - 6 : len(sorted_cart) // 2 + 6] + sorted_cart[-10:]
    seen_fn = set()
    golden_family_effort = []
    for row in fam_sample:
        if row["name"] not in seen_fn:
            seen_fn.add(row["name"])
            golden_family_effort.append({
                "name": row["name"],
                "answer": row["winner"],
                "core_nc_cad_m": round(row["nc"]["CORE_DISC"], 3),
            })

    effort = {
        "rubric": "v6",
        "steps": {
            "step1": {"title": "FY2027/28 Deployable Factoring Fee Revenue (CAD M)", "hard": True, "share": 25.0},
            "step2": {"title": "FY2027/28 Funded Working-Capital & EAD Carrying Charge (CAD M)", "hard": True, "share": 25.0},
            "step3": {"title": "FY2027/28 Expected Retained Stop-Loss Tranche ECL (CAD M)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "FY2027/28 deployable factoring fee revenue",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_golden",
                "depends": [],
                "independent": "facility_daily_balances.csv, import_lc_schedules.csv, fy28_facility_lc_plan.csv",
                "golden": figures["step1_golden"],
                "bands": b1,
                "precedent": ["L09", "L28", "N38"],
                "passes": {
                    "quick": routes["direct"]["s1"],
                    "careful": routes["reflex"]["s1"],
                    "thorough": figures["step1_golden"],
                },
            },
            {
                "id": "R2",
                "name": "FY2027/28 funded working-capital & EAD carry",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_golden",
                "depends": [],
                "independent": "monthly_funded_balances.csv, shipment_lot_billings.csv, fy28_lane_lot_plan.csv",
                "golden": figures["step2_golden"],
                "bands": b2,
                "precedent": ["L28", "N01", "N04", "L102"],
                "passes": {
                    "quick": routes["direct"]["s2"],
                    "careful": routes["reflex"]["s2"],
                    "thorough": figures["step2_golden"],
                },
            },
            {
                "id": "R3",
                "name": "Archive falsification checks F1-F3",
                "graded_as": "Step-by-Step",
                "figure": "r3_falsification_checks",
                "depends": [],
                "independent": "historical operational archives only (no FY2027/28 plan files)",
                "golden": figures["r3_falsification_checks"],
                "bands": {
                    "f1_high_lc_mae": [0.0, 0.05],
                    "f2_erp_shift_mae": [0.0, 0.05],
                    "f3_heldout_v8_sd_mae": [0.0, 0.004],
                    "composite_error": [0.0, 0.12],
                    "archive_hygiene_unique_daily": [26999, 27001],
                    "archive_hygiene_settled_obligor": [33119, 33121],
                },
                "partly_share": 0.30,
                "precedent": ["N38", "N04"],
                "passes": {
                    "quick": r3_quick,
                    "careful": r3_careful,
                    "thorough": figures["r3_falsification_checks"],
                },
            },
            {
                "id": "R4",
                "name": "FY2027/28 expected retained stop-loss tranche ECL",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_golden",
                "depends": [],
                "independent": "obligor_loss_records.csv, fy28_tranche_treaty_terms.csv",
                "golden": figures["step3_golden"],
                "bands": b3,
                "precedent": ["L35", "L114", "L22"],
                "passes": {
                    "quick": routes["direct"]["s3"],
                    "careful": routes["reflex"]["s3"],
                    "thorough": figures["step3_golden"],
                },
            },
            {
                "id": "R5",
                "name": "FY2027/28 portfolio buyout recommendation",
                "graded_as": "Recommendation",
                "figure": "call",
                "depends": ["R1", "R2", "R4"],
                "independent": "",
                "golden": call,
                "precedent": ["L63", "L11"],
                "passes": {
                    "quick": routes["direct"]["winner"],
                    "careful": routes["reflex"]["winner"],
                    "thorough": call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Reconstructing concurrent active import LCs from the trade-finance contract schedule to fit sector-specific upper-envelope utilization ceilings recovers Step 1 fee revenue.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Aggregating daily shipment lot billings to active trade lanes and mean lot size identifies the discrete lot-cycle component of funded receivables EAD.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Decomposing nested historical obligor-pool loss rates into sector-specific systematic and idiosyncratic variance components rescales quarterly tranche stop-loss dispersion to contractual FY2027/28 block sizes.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": call, "golden": True},
            {"name": "reflex_raw_dso_clt", "answer": routes["reflex"]["winner"]},
            {"name": "rigorous_1to1_fe_clt", "answer": routes["rigorous"]["winner"]},
            {"name": "S1_dropped_alone", "answer": routes["S1_dropped"]["winner"]},
            {"name": "S2_dropped_alone", "answer": routes["S2_dropped"]["winner"]},
            {"name": "S3_dropped_alone", "answer": routes["S3_dropped"]["winner"]},
            {"name": "direct_obligor_raw", "answer": routes["direct"]["winner"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": call,
            "golden_family": golden_family_effort,
            "shortcuts": [
                {"name": k, "answer": routes[k]["winner"]}
                for k in ("direct", "reflex", "rigorous", "cutoff", "generous", "hedge",
                          "S1_dropped", "S2_dropped", "S3_dropped",
                          "S1_S2_dropped", "S1_S3_dropped", "S2_S3_dropped",
                          "ofs_S1", "ofs_S2", "over_S1", "over_S2", "over_S3")
            ],
            "perturbations": [{"input": p["input"], "answer": p["answer"]} for p in perturbations],
        },
        "factorial": {
            "golden_answer": call,
            "reflex_route": {"answer": routes["reflex"]["winner"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "Sector-specific revolving facility LC capacity lock frontier (phi_s)",
                    "precedent": ["L09", "L28", "N38"],
                    "dropped": {"answer": routes["S1_dropped"]["winner"], "results_moved": ["R1"]},
                    "alone": {"answer": routes["S1_alone"]["winner"], "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "Discrete shipment billing-lot cycle-stock plus clearing-float EAD decomposition",
                    "precedent": ["L28", "N01", "N04", "L102"],
                    "dropped": {"answer": routes["S2_dropped"]["winner"], "results_moved": ["R2"]},
                    "alone": {"answer": routes["S2_alone"]["winner"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "Change-of-support Krige variance-component rescaling for stop-loss tranche ECL",
                    "precedent": ["L35", "L114", "L22"],
                    "dropped": {"answer": routes["S3_dropped"]["winner"], "results_moved": ["R4"]},
                    "alone": {"answer": routes["S3_alone"]["winner"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R_HYG",
                    "kind": "reflex",
                    "name": "Layer-1 duplicate deduplication, mixed-date normalization, CAD suffix parsing, void exclusion",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    return figures, effort


def main():
    figures, effort = compute_all(WD.TARGET_DIR)
    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    with open(fig_path, "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)
        fh.write("\n")
    with open(eff_path, "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")

    print("=== AG_TASK12 RESULTS COMPUTED FROM TARGET/ ===")
    print("Call:", figures["call"], f"({figures['call_label']})")
    print("Golden Net Contrib (CAD M):", figures["golden_nc"])
    print("Step 1 Fee Rev (CAD M):", figures["step1_golden"], "params:", figures["step1_params"])
    print("Step 2 Carry   (CAD M):", figures["step2_golden"], "params:", figures["step2_params"])
    print("Step 3 Ret ECL (CAD M):", figures["step3_golden"], "params:", figures["step3_params"])
    print("Cartesian:", figures["cartesian"])
    print("Falsification composite:", figures["falsification"]["composite"])
    print("Step 3 cross-sector LRT chi2:", figures["falsification"]["f3"]["cross_sector_lrt_chi2"],
          "p:", figures["falsification"]["f3"]["cross_sector_lrt_p"],
          "Levene F:", figures["falsification"]["f3"]["cross_sector_levene_F"],
          "p:", figures["falsification"]["f3"]["cross_sector_levene_p"])
    print("Perturbations:", [(p["input"], p["answer"], p["core_nc_cad_m"]) for p in figures["perturbations"]])
    print("Wrote:", fig_path, "and", eff_path)


if __name__ == "__main__":
    main()
