#!/usr/bin/env python3
"""ag_task12/generator/results.py: End-to-end analytical computation reading strictly from the
cut ag_task12/target/ pack (zero access to latent generator arrays; Architecture v7).
Emits generator/figures.json and generator/effort.json from the exact same computed objects.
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
REF_AGENT = "LAURENTIAN_REF"
TERMINAL_AGENTS = ("SYN_QC_NORD", "SYN_ATL_EX", "SYN_WEST_IND")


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
    s = re.sub(r"\s*bps$", "", s, flags=re.I).strip()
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
        fixed_amort[code] = float(row[6])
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

    all_dates = sorted({d for (_, d) in daily_dedup})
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
            "fac_names": facs,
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

    # 2. Step 2 inputs: syndicated_facility_quotes.csv, syndicate_facilities_register.csv,
    #    buyout_legacy_spread_quotes.csv, fy28_buyout_funding_schedules.csv
    reg_map = {}
    with open(os.path.join(target_dir, WD.FILES["syndicate_register_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            fid = row["facility_id"].strip()
            reg_map[fid] = {
                "origination_quarter": row["origination_quarter"].strip(),
                "facility_limit_cad_m": float(row["facility_limit_cad_m"]),
                "lead_arranger_agent": row["lead_arranger_agent"].strip(),
                "co_lender_count": int(row["co_lender_count"]),
                "avg_tenor_days": int(row["avg_tenor_days"]),
                "collateral_class": row["collateral_class"].strip(),
            }

    raw_quote_n = 0
    quote_dedup = {}
    with open(os.path.join(target_dir, WD.FILES["syndicated_quotes_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw_quote_n += 1
            qid = row["quote_id"].strip()
            if qid in quote_dedup:
                continue
            quote_dedup[qid] = (
                row["facility_id"].strip(),
                row["assessment_quarter"].strip(),
                parse_date(row["assessment_date"]),
                row["syndicate_agent_id"].strip(),
                parse_num(row["funded_tranche_cad_m"]),
                parse_num(row["quoted_spread_bps"]),
                row["quote_status"].strip().upper(),
            )

    final_pairs = {}
    quote_void_n = 0
    for qid, (fid, aq, ad, ag, tr, sp, st) in quote_dedup.items():
        if st == "VOID_SUPERSEDED":
            quote_void_n += 1
            continue
        assert st == "FINAL", st
        key = (fid, ag)
        assert key not in final_pairs, f"Duplicate FINAL pair {key}"
        final_pairs[key] = (aq, ad, tr, sp)

    all_fac_ids = sorted({fid for (fid, _) in final_pairs})
    assert len(all_fac_ids) == len(reg_map), (len(all_fac_ids), len(reg_map))
    fac_to_idx = {fid: i for i, fid in enumerate(all_fac_ids)}

    all_agents_set = {ag for (_, ag) in final_pairs}
    assert REF_AGENT in all_agents_set
    # Deterministic agent ordering anchored at LAURENTIAN_REF = index 0
    agents_list = [REF_AGENT] + sorted(a for a in all_agents_set if a != REF_AGENT)
    ag_to_idx = {a: i for i, a in enumerate(agents_list)}

    all_s2_qtrs = sorted({v[0] for v in final_pairs.values()})
    s2_q_to_idx = {q: i for i, q in enumerate(all_s2_qtrs)}

    s2_fac, s2_ag, s2_qtr, s2_tr, s2_sp = [], [], [], [], []
    fac_agent_counts = {}
    for (fid, ag), (aq, ad, tr, sp) in sorted(final_pairs.items()):
        s2_fac.append(fac_to_idx[fid])
        s2_ag.append(ag_to_idx[ag])
        s2_qtr.append(s2_q_to_idx[aq])
        s2_tr.append(tr)
        s2_sp.append(sp)
        fac_agent_counts[fid] = fac_agent_counts.get(fid, 0) + 1
    for fid, cnt in fac_agent_counts.items():
        assert cnt == reg_map[fid]["co_lender_count"], (fid, cnt, reg_map[fid]["co_lender_count"])

    plan2 = {}
    with open(os.path.join(target_dir, WD.FILES["fy28_funding_sched_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            s = row["buyout_option"].strip()
            plan2[s] = {
                "funded_ead_cad_m": float(row["fy28_funded_ead_cad_m"]),
                "seller_agent": row["seller_syndicate_agent"].strip(),
                "corra_pct": float(row["fy28_corra_benchmark_pct"]),
            }

    buyouts_raw = {s: {"ids": [], "seller_agent": None, "balances": [], "shares": [], "spreads": []} for s in SECTORS}
    with open(os.path.join(target_dir, WD.FILES["buyout_legacy_spreads_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            s = row["buyout_option"].strip()
            buyouts_raw[s]["ids"].append(row["legacy_facility_id"].strip())
            buyouts_raw[s]["seller_agent"] = row["seller_syndicate_agent"].strip()
            buyouts_raw[s]["balances"].append(float(row["funded_balance_cad_m"]))
            buyouts_raw[s]["shares"].append(float(row["balance_share"]))
            buyouts_raw[s]["spreads"].append(float(row["quoted_spread_bps"]))

    buyouts = {}
    for s in SECTORS:
        br = buyouts_raw[s]
        bals = np.array(br["balances"], dtype=float)
        shs = np.array(br["shares"], dtype=float)
        sps = np.array(br["spreads"], dtype=float)
        assert abs(float(np.sum(bals)) - plan2[s]["funded_ead_cad_m"]) < 1e-3, (s, np.sum(bals))
        assert abs(float(np.sum(shs)) - 1.0) < 1e-4, (s, np.sum(shs))
        assert br["seller_agent"] == plan2[s]["seller_agent"]
        w_bal = bals / float(np.sum(bals))
        buyouts[s] = {
            "seller_agent": br["seller_agent"],
            "agent_idx": ag_to_idx[br["seller_agent"]],
            "balances": bals,
            "weights": w_bal,
            "shares": shs,
            "quoted_spread_bps": sps,
            "weighted_quoted_bps": float(np.sum(w_bal * sps)),
        }

    rec2 = {
        "n_fac": len(all_fac_ids),
        "n_agents": len(agents_list),
        "agents": agents_list,
        "ag_to_idx": ag_to_idx,
        "fac_ids": all_fac_ids,
        "quarters": all_s2_qtrs,
        "fac": np.array(s2_fac, dtype=int),
        "agent": np.array(s2_ag, dtype=int),
        "quarter": np.array(s2_qtr, dtype=int),
        "tranche": np.array(s2_tr, dtype=float),
        "spread": np.array(s2_sp, dtype=float),
        "buyouts": buyouts,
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
        "syndicate_register_rows": len(reg_map),
        "quote_raw_rows": raw_quote_n,
        "quote_unique_rows": len(quote_dedup),
        "quote_void_rows": quote_void_n,
        "quote_final_rows": len(final_pairs),
        "quote_agent_count": len(agents_list),
        "buyout_legacy_rows": sum(len(buyouts[s]["balances"]) for s in SECTORS),
        "loss_raw_rows": raw_loss_n,
        "loss_unique_rows": len(loss_dedup),
        "loss_void_rows": loss_void_n,
        "loss_settled_rows": len(loss_dedup) - loss_void_n,
    }
    return rec1, rec2, rec3, plan1, plan2, plan3, fixed_amort, hurdle, controls


# =============================================================================
# STEP 1 ESTIMATORS (LC Headroom Frontier)
# =============================================================================
def fit_quantile_line(x, y, tau=0.97, weights=None):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    w = np.ones(n, dtype=float) if weights is None else np.asarray(weights, dtype=float)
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

    # Per-facility P97 frontier slopes (proves pooled frontier fails at every XBDR/INDL facility)
    fac_phis = {}
    for s in SECTORS:
        r = rec1[s]
        fac_phis[s] = [
            round(fit_quantile_line(r["lc_ratio"][r["fac"] == f], r["u_obs"][r["fac"] == f], tau=0.97)[1], 4)
            for f in range(len(r["fac_names"]))
        ]
    # Facility-level slope ANOVA across 18 facilities (3 sectors x 6 facilities)
    fac_F, fac_p = stats.f_oneway(fac_phis["CORE_DISC"], fac_phis["XBDR_EXPT"], fac_phis["INDL_CONF"])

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

    r_cd = rec1["CORE_DISC"]
    exc_cd = (r_cd["u_obs"] + r_cd["lc_ratio"]) > 1.0
    hi_cd = r_cd["lc_ratio"] >= np.quantile(r_cd["lc_ratio"], 0.75)
    core_lc_exceed_all_pct = round(float(np.mean(exc_cd) * 100.0), 1)
    core_lc_exceed_q4_pct = round(float(np.mean(exc_cd[hi_cd]) * 100.0), 1)

    xbdr_indl_phis = fac_phis["XBDR_EXPT"] + fac_phis["INDL_CONF"]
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
        "fac_phis": fac_phis,
        "fac_phi_ranges": {
            "CORE_DISC": [round(min(fac_phis["CORE_DISC"]), 3), round(max(fac_phis["CORE_DISC"]), 3)],
            "XBDR_EXPT": [round(min(fac_phis["XBDR_EXPT"]), 3), round(max(fac_phis["XBDR_EXPT"]), 3)],
            "INDL_CONF": [round(min(fac_phis["INDL_CONF"]), 3), round(max(fac_phis["INDL_CONF"]), 3)],
            "XBDR_INDL": [round(min(xbdr_indl_phis), 3), round(max(xbdr_indl_phis), 3)],
        },
        "fac_slope_anova_F": round(float(fac_F), 1),
        "fac_slope_anova_p": float(fac_p),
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
# STEP 2 ESTIMATORS (Multi-Hop Affine Syndicated Lender Spread Linking)
# =============================================================================
def _re_index_fac(fac):
    uniq, inv = np.unique(fac, return_inverse=True)
    return inv, len(uniq)


def fit_s2_twfe(fac, agent, y, n_agents, weights=None, log_scale=False):
    """Exact Two-Way Fixed Effects y ~ theta_i + alpha_j (or log(y)), alpha_0 = 0."""
    f_inv, n_f = _re_index_fac(fac)
    yy = np.log(np.maximum(y, 1.0)) if log_scale else np.asarray(y, dtype=float)
    w = np.ones_like(yy) if weights is None else np.asarray(weights, dtype=float)
    w_fac = np.bincount(f_inv, weights=w, minlength=n_f)
    K = n_agents - 1
    y_fbar = np.bincount(f_inv, weights=w * yy, minlength=n_f) / np.maximum(w_fac, 1e-12)
    y_tilde = yy - y_fbar[f_inv]

    rhs = np.zeros(K, dtype=float)
    cols = []
    for k in range(K):
        d = (agent == (k + 1)).astype(float)
        d_fbar = np.bincount(f_inv, weights=w * d, minlength=n_f) / np.maximum(w_fac, 1e-12)
        d_tilde = d - d_fbar[f_inv]
        cols.append(d_tilde)
        rhs[k] = float(np.sum(w * d_tilde * y_tilde))
    D_mat = np.column_stack(cols)
    G = (D_mat * w[:, None]).T @ D_mat
    alpha_free = np.linalg.solve(G, rhs)
    alpha = np.zeros(n_agents, dtype=float)
    alpha[1:] = alpha_free
    theta = np.bincount(f_inv, weights=w * (yy - alpha[agent]), minlength=n_f) / np.maximum(w_fac, 1e-12)
    pred = theta[f_inv] + alpha[agent]
    res = yy - pred
    ss_res = float(np.sum(w * res ** 2))
    ss_tot = float(np.sum(w * (yy - float(np.average(yy, weights=w))) ** 2))
    r2 = 1.0 - ss_res / max(ss_tot, 1e-12)
    max_ag_mean_res = max(abs(float(np.mean(res[agent == j]))) for j in range(n_agents))
    return alpha, theta, r2, max_ag_mean_res


def _pairwise_line(x, y, method="ols"):
    mx, my = float(np.mean(x)), float(np.mean(y))
    dx, dy = x - mx, y - my
    sxx = float(np.mean(dx * dx))
    syy = float(np.mean(dy * dy))
    sxy = float(np.mean(dx * dy))
    if method == "ols":
        m = sxy / max(sxx, 1e-12)
    elif method == "deming":
        m = ((syy - sxx) + math.sqrt((syy - sxx) ** 2 + 4.0 * sxy * sxy)) / max(2.0 * sxy, 1e-12)
    elif method == "rma":
        m = math.copysign(math.sqrt(syy / max(sxx, 1e-12)), sxy)
    else:
        raise ValueError(method)
    c = my - m * mx
    return c, m


def fit_s2_graph_pairwise(fac, agent, y, n_agents, edge_method="ols", shortest_only=False):
    order = np.argsort(fac, kind="mergesort")
    f_s, a_s, y_s = fac[order], agent[order], y[order]
    splits = np.flatnonzero(np.diff(f_s)) + 1
    starts = np.concatenate([[0], splits])
    ends = np.concatenate([splits, [len(f_s)]])

    pair_data = {}
    for st, en in zip(starts, ends):
        if en - st < 2:
            continue
        ags = a_s[st:en]
        ys = y_s[st:en]
        for i in range(len(ags)):
            for j in range(i + 1, len(ags)):
                u, v = int(ags[i]), int(ags[j])
                yu, yv = float(ys[i]), float(ys[j])
                if u > v:
                    u, v, yu, yv = v, u, yv, yu
                pair_data.setdefault((u, v), []).append((yu, yv))

    edge_fits = []
    for (u, v), pts in sorted(pair_data.items()):
        if len(pts) < 15:
            continue
        arr = np.asarray(pts, dtype=float)
        c_uv, m_uv = _pairwise_line(arr[:, 0], arr[:, 1], method=edge_method)
        if m_uv > 0.05:
            edge_fits.append((u, v, c_uv, m_uv, float(len(pts))))

    if shortest_only:
        adj = {i: [] for i in range(n_agents)}
        for u, v, c_uv, m_uv, n_p in edge_fits:
            adj[u].append((v, c_uv, m_uv, n_p))
            adj[v].append((u, -c_uv / m_uv, 1.0 / m_uv, n_p))
        a = np.zeros(n_agents, dtype=float)
        b = np.ones(n_agents, dtype=float)
        visited = {0}
        queue = [0]
        while queue:
            u = queue.pop(0)
            for v, c_uv, m_uv, _ in sorted(adj[u], key=lambda t: (-t[3], t[0])):
                if v not in visited:
                    visited.add(v)
                    b[v] = b[u] * m_uv
                    a[v] = c_uv + m_uv * a[u]
                    queue.append(v)
        return a, b

    K = n_agents - 1
    rows_B, rhs_B, wt_B = [], [], []
    for u, v, c_uv, m_uv, n_p in edge_fits:
        row = np.zeros(K, dtype=float)
        if v > 0:
            row[v - 1] = 1.0
        if u > 0:
            row[u - 1] = -1.0
        rows_B.append(row)
        rhs_B.append(math.log(m_uv))
        wt_B.append(n_p)
    X_B = np.asarray(rows_B)
    y_B = np.asarray(rhs_B)
    sw_B = np.sqrt(np.asarray(wt_B))
    log_b_free = np.linalg.lstsq(X_B * sw_B[:, None], y_B * sw_B, rcond=None)[0]
    b = np.ones(n_agents, dtype=float)
    b[1:] = np.exp(log_b_free)

    rows_A, rhs_A, wt_A = [], [], []
    for u, v, c_uv, m_uv, n_p in edge_fits:
        row = np.zeros(K, dtype=float)
        ratio = b[v] / b[u]
        if v > 0:
            row[v - 1] = 1.0
        if u > 0:
            row[u - 1] = -ratio
        rows_A.append(row)
        rhs_A.append(c_uv)
        wt_A.append(n_p)
    X_A = np.asarray(rows_A)
    y_A = np.asarray(rhs_A)
    sw_A = np.sqrt(np.asarray(wt_A))
    a_free = np.linalg.lstsq(X_A * sw_A[:, None], y_A * sw_A, rcond=None)[0]
    a = np.zeros(n_agents, dtype=float)
    a[1:] = a_free
    return a, b


def fit_s2_als_affine(fac, agent, y, n_agents, weights=None, loss="l2", trim_frac=0.0):
    """Joint bilinear ALS / IRLS affine network fit: y_ij = a_j + b_j * theta_i, anchored at a_0=0, b_0=1."""
    f_inv, n_f = _re_index_fac(fac)
    yy = np.asarray(y, dtype=float)
    base_w = np.ones_like(yy) if weights is None else np.asarray(weights, dtype=float)
    a, b = fit_s2_graph_pairwise(fac, agent, yy, n_agents, edge_method="ols")
    w = base_w.copy()

    for it in range(180):
        b_obs = b[agent]
        a_obs = a[agent]
        num = np.bincount(f_inv, weights=w * b_obs * (yy - a_obs), minlength=n_f)
        den = np.bincount(f_inv, weights=w * (b_obs ** 2), minlength=n_f)
        theta = num / np.maximum(den, 1e-12)

        a_new = a.copy()
        b_new = b.copy()
        for j in range(1, n_agents):
            m = agent == j
            if np.sum(m) < 5:
                continue
            th_j = theta[f_inv[m]]
            y_j = yy[m]
            w_j = w[m]
            sw = float(np.sum(w_j))
            mt = float(np.sum(w_j * th_j) / sw)
            my = float(np.sum(w_j * y_j) / sw)
            dt = th_j - mt
            dy = y_j - my
            b_hat = float(np.sum(w_j * dt * dy) / max(float(np.sum(w_j * dt * dt)), 1e-12))
            a_hat = my - b_hat * mt
            a_new[j] = a_hat
            b_new[j] = b_hat

        delta = max(float(np.max(np.abs(a_new - a))), float(np.max(np.abs(b_new - b))) * 100.0)
        a, b = a_new, b_new

        if loss in ("huber", "l1") or trim_frac > 0.0:
            res = yy - (a[agent] + b[agent] * theta[f_inv])
            mad = float(np.median(np.abs(res))) * 1.4826 + 1e-6
            if loss == "huber":
                d_cut = 1.345 * mad
                w = base_w * np.where(np.abs(res) <= d_cut, 1.0, d_cut / np.abs(res))
            elif loss == "l1":
                w = base_w * (1.0 / np.maximum(np.abs(res), 0.15 * mad))
            elif trim_frac > 0.0 and it >= 10:
                hi_q = float(np.quantile(np.abs(res), 1.0 - trim_frac))
                w = base_w * (np.abs(res) <= hi_q).astype(float)
        if delta < 1e-8 and it >= 15:
            break
    return a, b


def s2_carry_from_ab(rec2, plan2, a, b):
    out = {}
    for s in SECTORS:
        cfg = plan2[s]
        br = rec2["buyouts"][s]
        j = br["agent_idx"]
        ref_spreads = (br["quoted_spread_bps"] - a[j]) / b[j]
        mean_ref_bps = float(np.sum(br["weights"] * ref_spreads))
        all_in_rate = (cfg["corra_pct"] + mean_ref_bps / 100.0) / 100.0
        out[s] = float(cfg["funded_ead_cad_m"] * all_in_rate)
    return out


def s2_carry_from_ref_spread(plan2, spread_map):
    out = {}
    for s in SECTORS:
        cfg = plan2[s]
        all_in_rate = (cfg["corra_pct"] + spread_map[s] / 100.0) / 100.0
        out[s] = float(cfg["funded_ead_cad_m"] * all_in_rate)
    return out


def compute_step2(rec2, plan2):
    fac, ag, y = rec2["fac"], rec2["agent"], rec2["spread"]
    n_ag = rec2["n_agents"]
    agents = rec2["agents"]
    ag_to_idx = rec2["ag_to_idx"]

    a_g, b_g = fit_s2_als_affine(fac, ag, y, n_ag)
    golden = s2_carry_from_ab(rec2, plan2, a_g, b_g)

    # Also verify exact invariance between balance_share vs funded_balance_cad_m weighting
    golden_share_w = {}
    for s in SECTORS:
        cfg = plan2[s]
        br = rec2["buyouts"][s]
        j = br["agent_idx"]
        ref_sp = (br["quoted_spread_bps"] - a_g[j]) / b_g[j]
        mean_ref_bps = float(np.sum(br["shares"] * ref_sp))
        golden_share_w[s] = float(cfg["funded_ead_cad_m"] * ((cfg["corra_pct"] + mean_ref_bps / 100.0) / 100.0))

    m_4y = rec2["quarter"] >= 8
    v_specs = [
        ("als_affine_full",   lambda: (a_g, b_g)),
        ("graph_ols_gls",     lambda: fit_s2_graph_pairwise(fac, ag, y, n_ag, edge_method="ols")),
        ("graph_deming_tls",  lambda: fit_s2_graph_pairwise(fac, ag, y, n_ag, edge_method="deming")),
        ("graph_rma_geom",    lambda: fit_s2_graph_pairwise(fac, ag, y, n_ag, edge_method="rma")),
        ("huber_affine_als",  lambda: fit_s2_als_affine(fac, ag, y, n_ag, loss="huber")),
        ("lad_affine_l1",     lambda: fit_s2_als_affine(fac, ag, y, n_ag, loss="l1")),
        ("trimmed_5pct_als",  lambda: fit_s2_als_affine(fac, ag, y, n_ag, trim_frac=0.05)),
        ("tranche_w_als",     lambda: fit_s2_als_affine(fac, ag, y, n_ag, weights=rec2["tranche"])),
        ("recent4y_als",      lambda: fit_s2_als_affine(fac[m_4y], ag[m_4y], y[m_4y], n_ag)),
        ("shortest_path_ols", lambda: fit_s2_graph_pairwise(fac, ag, y, n_ag, edge_method="ols", shortest_only=True)),
    ]
    variants = {}
    for vname, fn in v_specs:
        av, bv = fn()
        variants[vname] = s2_carry_from_ab(rec2, plan2, av, bv)

    # Direct: seller face value
    direct = s2_carry_from_ref_spread(plan2, {s: rec2["buyouts"][s]["weighted_quoted_bps"] for s in SECTORS})

    # Hurried / Reflex: raw lender-mean difference vs LAURENTIAN_REF
    ref_raw_mean = float(np.mean(y[ag == 0]))
    hurried_sp = {}
    for s in SECTORS:
        br = rec2["buyouts"][s]
        j = br["agent_idx"]
        ag_raw_mean = float(np.mean(y[ag == j]))
        hurried_sp[s] = br["weighted_quoted_bps"] - (ag_raw_mean - ref_raw_mean)
    hurried = s2_carry_from_ref_spread(plan2, hurried_sp)

    # Rigorous Standard / One-Fact: textbook additive TWFE
    alpha_twfe, _, twfe_r2, twfe_max_res = fit_s2_twfe(fac, ag, y, n_ag, log_scale=False)
    twfe_sp = {s: rec2["buyouts"][s]["weighted_quoted_bps"] - alpha_twfe[rec2["buyouts"][s]["agent_idx"]] for s in SECTORS}
    rigorous = s2_carry_from_ref_spread(plan2, twfe_sp)
    one_fact = rigorous

    # Multiplicative log-TWFE ratio-only (a_j = 0)
    log_alpha_twfe, _, log_twfe_r2, _ = fit_s2_twfe(fac, ag, y, n_ag, log_scale=True)
    ratio_mult = np.exp(log_alpha_twfe)
    log_twfe_sp = {s: rec2["buyouts"][s]["weighted_quoted_bps"] / ratio_mult[rec2["buyouts"][s]["agent_idx"]] for s in SECTORS}
    log_twfe = s2_carry_from_ref_spread(plan2, log_twfe_sp)

    # Over-corrected side
    a_over = a_g * 0.55
    b_over = np.where(np.arange(n_ag) == 0, 1.0, b_g * 0.78)
    over_side = s2_carry_from_ab(rec2, plan2, a_over, b_over)

    # Generous, cutoff, hedge run routes
    generous = {s: 1.12 * rigorous[s] for s in SECTORS}
    q15, q85 = np.quantile(y, [0.15, 0.85])
    q25, q75 = np.quantile(y, [0.25, 0.75])

    def _twfe_trimmed(mask):
        f_m, a_m, y_m = fac[mask], ag[mask], y[mask]
        cnt = np.bincount(f_m, minlength=rec2["n_fac"])
        keep = cnt[f_m] >= 2
        if len(np.unique(a_m[keep])) < n_ag:
            return rigorous
        al_c, _, _, _ = fit_s2_twfe(f_m[keep], a_m[keep], y_m[keep], n_ag, log_scale=False)
        return s2_carry_from_ref_spread(plan2, {s: rec2["buyouts"][s]["weighted_quoted_bps"] - al_c[rec2["buyouts"][s]["agent_idx"]] for s in SECTORS})

    cutoff = _twfe_trimmed((y >= q15) & (y <= q85))
    cutoff_strict = _twfe_trimmed((y >= q25) & (y <= q75))
    hedge = {s: 0.65 * direct[s] + 0.35 * rigorous[s] for s in SECTORS}
    hedge_20 = {s: 0.80 * direct[s] + 0.20 * rigorous[s] for s in SECTORS}
    hedge_50 = {s: 0.50 * direct[s] + 0.50 * rigorous[s] for s in SECTORS}

    # Graph hop-distance check from LAURENTIAN_REF (verify zero direct overlap and min 3 hops to terminals)
    adj_sets = {i: set() for i in range(n_ag)}
    ord_f = np.argsort(fac, kind="mergesort")
    f_s, a_s = fac[ord_f], ag[ord_f]
    sp_f = np.flatnonzero(np.diff(f_s)) + 1
    for st, en in zip(np.concatenate([[0], sp_f]), np.concatenate([sp_f, [len(f_s)]])):
        ags_u = set(int(x) for x in a_s[st:en])
        for u in ags_u:
            for v in ags_u:
                if u != v:
                    adj_sets[u].add(v)
    hop_dist = {0: 0}
    bfs_q = [0]
    while bfs_q:
        u = bfs_q.pop(0)
        for v in sorted(adj_sets[u]):
            if v not in hop_dist:
                hop_dist[v] = hop_dist[u] + 1
                bfs_q.append(v)

    # Native-unit Archive Falsification Check F2:
    # Deterministic 1-in-4 holdout on historical terminal-agent co-lent facilities (465 held-out pairs)
    term_idxs = {ag_to_idx[t] for t in TERMINAL_AGENTS}
    term_facs = np.unique(fac[np.isin(ag, list(term_idxs))])
    hold_facs = term_facs[::4]
    m_train = ~np.isin(fac, hold_facs)

    a_tr, b_tr = fit_s2_als_affine(fac[m_train], ag[m_train], y[m_train], n_ag)
    al_tr, _, _, _ = fit_s2_twfe(fac[m_train], ag[m_train], y[m_train], n_ag, log_scale=False)
    lal_tr, _, _, _ = fit_s2_twfe(fac[m_train], ag[m_train], y[m_train], n_ag, log_scale=True)
    rm_tr = np.exp(lal_tr)
    raw_means_tr = np.array([float(np.mean(y[m_train][ag[m_train] == j])) for j in range(n_ag)])

    err_g, err_twfe, err_log, err_raw, err_face = [], [], [], [], []
    err_by_term = {t: {"g": [], "twfe": [], "log": [], "raw": [], "face": []} for t in TERMINAL_AGENTS}
    m_hold = np.isin(fac, hold_facs)
    f_h, a_h, y_h = fac[m_hold], ag[m_hold], y[m_hold]
    ord_h = np.argsort(f_h, kind="mergesort")
    f_h, a_h, y_h = f_h[ord_h], a_h[ord_h], y_h[ord_h]
    sp_h = np.flatnonzero(np.diff(f_h)) + 1
    for st, en in zip(np.concatenate([[0], sp_h]), np.concatenate([sp_h, [len(f_h)]])):
        ags = a_h[st:en]
        ys = y_h[st:en]
        t_pos = [k for k in range(len(ags)) if int(ags[k]) in term_idxs]
        b_pos = [k for k in range(len(ags)) if int(ags[k]) not in term_idxs]
        if not t_pos or not b_pos:
            continue
        jt = int(ags[t_pos[0]])
        yt = float(ys[t_pos[0]])
        jb = int(ags[b_pos[0]])
        yb = float(ys[b_pos[0]])
        tname = agents[jt]
        pred_g = a_tr[jt] + b_tr[jt] * ((yb - a_tr[jb]) / b_tr[jb])
        pred_twfe = yb - al_tr[jb] + al_tr[jt]
        pred_log = yb * (rm_tr[jt] / rm_tr[jb])
        pred_raw = yb - raw_means_tr[jb] + raw_means_tr[jt]
        pred_face = yb
        eg = abs(pred_g - yt) / 100.0
        et = abs(pred_twfe - yt) / 100.0
        el = abs(pred_log - yt) / 100.0
        er = abs(pred_raw - yt) / 100.0
        ef = abs(pred_face - yt) / 100.0
        err_g.append(eg); err_twfe.append(et); err_log.append(el); err_raw.append(er); err_face.append(ef)
        err_by_term[tname]["g"].append(eg)
        err_by_term[tname]["twfe"].append(et)
        err_by_term[tname]["log"].append(el)
        err_by_term[tname]["raw"].append(er)
        err_by_term[tname]["face"].append(ef)

    f2_by_agent = {}
    for tname in TERMINAL_AGENTS:
        d = err_by_term[tname]
        f2_by_agent[tname] = {
            "n_pairs": len(d["g"]),
            "golden_bps": round(float(np.mean(d["g"])) * 100.0, 2),
            "twfe_bps": round(float(np.mean(d["twfe"])) * 100.0, 2),
            "log_twfe_bps": round(float(np.mean(d["log"])) * 100.0, 2),
            "raw_mean_bps": round(float(np.mean(d["raw"])) * 100.0, 2),
            "face_bps": round(float(np.mean(d["face"])) * 100.0, 2),
        }

    # Agent parameter table (for golden workbook & verification)
    agent_params = []
    for j, aname in enumerate(agents):
        m_j = ag == j
        agent_params.append({
            "agent": aname,
            "hop_distance": int(hop_dist[j]),
            "n_final_quotes": int(np.sum(m_j)),
            "raw_mean_bps": round(float(np.mean(y[m_j])), 2),
            "als_a_bps": round(float(a_g[j]), 2),
            "als_b_slope": round(float(b_g[j]), 4),
            "twfe_alpha_bps": round(float(alpha_twfe[j]), 2),
            "log_twfe_ratio": round(float(ratio_mult[j]), 4),
        })

    f2 = {
        "golden": float(np.mean(err_g)),
        "rivals": {
            "additive_twfe": float(np.mean(err_twfe)),
            "log_twfe_ratio": float(np.mean(err_log)),
            "raw_lender_mean": float(np.mean(err_raw)),
            "face_value": float(np.mean(err_face)),
        },
        "golden_bps": round(float(np.mean(err_g)) * 100.0, 1),
        "rivals_bps": {
            "additive_twfe": round(float(np.mean(err_twfe)) * 100.0, 1),
            "log_twfe_ratio": round(float(np.mean(err_log)) * 100.0, 1),
            "raw_lender_mean": round(float(np.mean(err_raw)) * 100.0, 1),
            "face_value": round(float(np.mean(err_face)) * 100.0, 1),
        },
        "by_agent": f2_by_agent,
        "twfe_r2": round(float(twfe_r2), 4),
        "twfe_max_agent_mean_resid_bps": round(float(twfe_max_res), 4),
        "log_twfe_r2": round(float(log_twfe_r2), 4),
        "n_hold_pairs": len(err_g),
        "terminal_hops": {t: int(hop_dist[ag_to_idx[t]]) for t in TERMINAL_AGENTS},
    }

    return {
        "golden": golden, "golden_share_w": golden_share_w,
        "params": (a_g, b_g), "agent_params": agent_params, "variants": variants,
        "hurried": hurried, "direct": direct, "rigorous": rigorous,
        "one_fact": one_fact, "log_twfe": log_twfe, "over": over_side,
        "generous": generous, "hedge": hedge, "hedge_20": hedge_20, "hedge_50": hedge_50,
        "cutoff": cutoff, "cutoff_strict": cutoff_strict, "f2": f2,
    }


# =============================================================================
# STEP 3 ESTIMATORS (Stop-Loss Tranche Change-of-Support ECL)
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

    # Falsification F3b: within-sector random-effects ANOVA F-tests & cross-sector heterogeneity tests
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

    # Full 800 Cartesian variant battery (10 Step 1 x 10 Step 2 x 8 Step 3)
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
        "pooled_S1": route_entry(r1["pooled"], r2["golden"], r3["golden"]),
        "log_twfe_S2": route_entry(r1["golden"], r2["log_twfe"], r3["golden"]),
        "face_S2": route_entry(r1["golden"], r2["direct"], r3["golden"]),
        "over_S1": route_entry(r1["over"], r2["golden"], r3["golden"]),
        "over_S2": route_entry(r1["golden"], r2["over"], r3["golden"]),
        "over_S3": route_entry(r1["golden"], r2["golden"], r3["over"]),
    }

    # Composite falsification scores (F1 + F2_pct_pts + 10 * F3)
    comp_fals = {
        "golden": round(r1["f1"]["golden"] + r2["f2"]["golden"] + 10.0 * r3["f3"]["golden"], 4),
        "reflex_raw_rawmean_clt": round(r1["f1"]["rivals"]["raw_headroom"] + r2["f2"]["rivals"]["raw_lender_mean"] + 10.0 * r3["f3"]["rivals"]["clt_iid"], 4),
        "rigorous_1to1_twfe_clt": round(r1["f1"]["rivals"]["one_to_one_lc"] + r2["f2"]["rivals"]["additive_twfe"] + 10.0 * r3["f3"]["rivals"]["clt_iid"], 4),
        "onefact_1to1_logtwfe_pl": round(r1["f1"]["rivals"]["one_to_one_lc"] + r2["f2"]["rivals"]["log_twfe_ratio"] + 10.0 * r3["f3"]["rivals"]["pooled_vc"], 4),
        "pooled_face_unrescaled": round(r1["f1"]["rivals"]["pooled_frontier"] + r2["f2"]["rivals"]["face_value"] + 10.0 * r3["f3"]["rivals"]["unrescaled_pq"], 4),
    }

    # 6 +/-10% forcing perturbations on the three primary mechanism parameters (phi_s, b_j, tau_s)
    a_g, b_g = r2["params"]
    perturbations = []
    for label_p, mult_phi, mult_b, mult_tau in [
        ("phi_s -10%", 0.90, 1.00, 1.00),
        ("phi_s +10%", 1.10, 1.00, 1.00),
        ("b_j -10%",   1.00, 0.90, 1.00),
        ("b_j +10%",   1.00, 1.10, 1.00),
        ("tau_s -10%", 1.00, 1.00, 0.90),
        ("tau_s +10%", 1.00, 1.00, 1.10),
    ]:
        p_s1 = {s: s1_fee_revenue(plan1, s, r1["params"][s][0], r1["params"][s][1] * mult_phi) for s in SECTORS}
        b_p = b_g.copy()
        b_p[1:] = 1.0 + (b_g[1:] - 1.0) * mult_b
        p_s2 = s2_carry_from_ab(rec2, plan2, a_g, b_p)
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
        runner = sorted(nc_p.items(), key=lambda kv: -kv[1])[1]
        perturbations.append({
            "input": label_p,
            "answer": w_p,
            "core_nc_cad_m": round(nc_p["CORE_DISC"], 3),
            "runner_up": runner[0],
            "runner_up_nc_cad_m": round(runner[1], 3),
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

    # Step 2 FY28 buyout funding detail for golden workbook
    s2_table = []
    s2_seller_params = {}
    for s in SECTORS:
        cfg = plan2[s]
        br = rec2["buyouts"][s]
        j = br["agent_idx"]
        aj = float(a_g[j])
        bj = float(b_g[j])
        w_quoted = br["weighted_quoted_bps"]
        ref_bps = (w_quoted - aj) / bj
        all_in_pct = cfg["corra_pct"] + ref_bps / 100.0
        carry = cfg["funded_ead_cad_m"] * (all_in_pct / 100.0)
        s2_seller_params[s] = {
            "seller_agent": cfg["seller_agent"],
            "a_bps": round(aj, 2),
            "b_slope": round(bj, 4),
            "weighted_quoted_bps": round(w_quoted, 2),
            "restated_ref_bps": round(ref_bps, 2),
            "all_in_rate_pct": round(all_in_pct, 4),
        }
        s2_table.append({
            "sector": s, "label": LABELS[s],
            "seller_agent": cfg["seller_agent"],
            "funded_ead_cad_m": cfg["funded_ead_cad_m"],
            "corra_pct": cfg["corra_pct"],
            "weighted_quoted_bps": round(w_quoted, 2),
            "a_bps": round(aj, 2),
            "b_slope": round(bj, 4),
            "restated_ref_bps": round(ref_bps, 2),
            "all_in_rate_pct": round(all_in_pct, 4),
            "carry_cad_m": round(carry, 3),
            "twfe_carry_cad_m": round(r2["rigorous"][s], 3),
            "log_twfe_carry_cad_m": round(r2["log_twfe"][s], 3),
            "raw_mean_carry_cad_m": round(r2["hurried"][s], 3),
            "face_carry_cad_m": round(r2["direct"][s], 3),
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

    # 6 clean valid routes for Alternative Answers / Paths box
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
            "name": "Step 2 full-graph WLS pairwise Deming/TLS affine network adjustment",
            "step": "Step 2",
            "s2": {s: round(r2["variants"]["graph_deming_tls"][s], 3) for s in SECTORS},
            "nc_core": round(net_contrib(r1["golden"], r2["variants"]["graph_deming_tls"], r3["golden"], fixed_amort, hurdle)["CORE_DISC"], 3),
            "winner": winner_of(net_contrib(r1["golden"], r2["variants"]["graph_deming_tls"], r3["golden"], fixed_amort, hurdle)),
        },
        {
            "name": "Step 2 Huber robust ALS affine network linking",
            "step": "Step 2",
            "s2": {s: round(r2["variants"]["huber_affine_als"][s], 3) for s in SECTORS},
            "nc_core": round(net_contrib(r1["golden"], r2["variants"]["huber_affine_als"], r3["golden"], fixed_amort, hurdle)["CORE_DISC"], 3),
            "winner": winner_of(net_contrib(r1["golden"], r2["variants"]["huber_affine_als"], r3["golden"], fixed_amort, hurdle)),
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
        "step2_golden_share_w": {s: round(r2["golden_share_w"][s], 3) for s in SECTORS},
        "step2_bands": b2,
        "step2_variant_ranges": v2_rng,
        "step2_params": s2_seller_params,
        "step2_agent_params": r2["agent_params"],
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
                "fac_phis": r1["f1"]["fac_phis"],
                "fac_phi_ranges": r1["f1"]["fac_phi_ranges"],
                "fac_slope_anova_F": r1["f1"]["fac_slope_anova_F"],
                "fac_slope_anova_p": r1["f1"]["fac_slope_anova_p"],
                "core_lc_exceed_all_pct": r1["f1"]["core_lc_exceed_all_pct"],
                "core_lc_exceed_q4_pct": r1["f1"]["core_lc_exceed_q4_pct"],
            },
            "f2": {
                "golden": round(r2["f2"]["golden"], 4),
                "rivals": {k: round(v, 4) for k, v in r2["f2"]["rivals"].items()},
                "ratios": {k: round(v / r2["f2"]["golden"], 1) for k, v in r2["f2"]["rivals"].items()},
                "golden_bps": r2["f2"]["golden_bps"],
                "rivals_bps": r2["f2"]["rivals_bps"],
                "by_agent": r2["f2"]["by_agent"],
                "twfe_r2": r2["f2"]["twfe_r2"],
                "twfe_max_agent_mean_resid_bps": r2["f2"]["twfe_max_agent_mean_resid_bps"],
                "log_twfe_r2": r2["f2"]["log_twfe_r2"],
                "n_hold_pairs": r2["f2"]["n_hold_pairs"],
                "terminal_hops": r2["f2"]["terminal_hops"],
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
        "r3_falsification_checks": {
            "f1_high_lc_mae": round(r1["f1"]["golden"], 4),
            "f2_terminal_spread_mae": round(r2["f2"]["golden"], 4),
            "f3_heldout_v8_sd_mae": round(r3["f3"]["golden"], 5),
            "composite_error": comp_fals["golden"],
            "archive_hygiene_unique_daily": controls["daily_unique_rows"],
            "archive_hygiene_final_quotes": controls["quote_final_rows"],
            "archive_hygiene_settled_obligor": controls["loss_settled_rows"],
        },
        "routes": routes,
        "valid_routes": valid_routes,
        "perturbations": perturbations,
        "presentation_refs": {
            "clearance_vs_xbdr_cad_m": round(round(golden_nc["CORE_DISC"], 3) - round(golden_nc["XBDR_EXPT"], 3), 3),
            "clearance_vs_xbdr_full_cad_m": round(golden_nc["CORE_DISC"] - golden_nc["XBDR_EXPT"], 3),
            "step1_fee_rates_pct": [16.8, 18.4, 17.8],
            "step2_corra_pct": 3.80,
            "step2_funded_ead_cad_m": [135.0, 225.0, 315.0],
            "step2_buyout_fac_per_opt": 30,
            "step2_agent_count": 12,
            "step2_quarter_count": 24,
            "step2_min_hops": 3,
            "step2_anchor_a": 0.0,
            "step2_anchor_b": 1.0,
            "step3_deductible_pct": 5.90,
            "step3_insured_exp_cad_m": 475.0,
            "step3_tranche_obligors": [120, 180, 160],
            "step1_facility_count": 18,
            "step1_business_days": 1500,
            "step1_tau_golden": 0.97,
            "step1_tau_low": 0.95,
            "step1_tau_high": 0.985,
            "step1_unit_alpha": 1.0,
            "step1_naive_phi": 0.0,
            "step1_one_to_one_phi": 1.0,
            "step3_pool_qtrs_per_sec": 2400,
            "step3_pool_qtrs_total": 7200,
            "step3_quarters": 25,
            "step3_pool_sizes": [2, 3, 4, 6, 8],
            "band_floor_pct": 3.0,
            "perturbation_pct": 10.0,
            "multi_seed_count": 5,
            "fac_anova_df1": 2,
            "fac_anova_df2": 15,
            "fac_anova_p_exp": 25,
            "levene_df1": 2,
            "levene_df2": 33117,
            "levene_p_exp": 110,
            "lrt_p_exp": 30,
            "core_anova_p_exp": 200,
            "xbdr_anova_p_exp": 7,
            "indl_anova_p_val": round(r3["f3"]["within_sector_anova"]["INDL_CONF"]["p"], 6),
            "nest_p_val": round(r3["f3"]["nested_dispersion_anova_p"], 7),
            "f1_q4_pct": 75,
            "f1_p97": 97,
            "s1_variant_count": len(v1_names),
            "s2_variant_count": len(v2_names),
            "s3_variant_count": len(v3_names),
            "bin16_count": 16,
            "pct_100": 100,
            "bps_10000": 10000,
        },
    }

    # Build effort.json directly from figures (exact match to DESIGN_NOTE.md)
    r3_quick = {
        "f1_high_lc_mae": figures["falsification"]["f1"]["rivals"]["raw_headroom"],
        "f2_terminal_spread_mae": figures["falsification"]["f2"]["rivals"]["face_value"],
        "f3_heldout_v8_sd_mae": figures["falsification"]["f3"]["rivals"]["unrescaled_pq"],
        "composite_error": comp_fals["pooled_face_unrescaled"],
        "archive_hygiene_unique_daily": controls["daily_raw_rows"],
        "archive_hygiene_final_quotes": controls["quote_raw_rows"],
        "archive_hygiene_settled_obligor": controls["loss_raw_rows"],
    }
    r3_careful = {
        "f1_high_lc_mae": figures["falsification"]["f1"]["rivals"]["raw_headroom"],
        "f2_terminal_spread_mae": figures["falsification"]["f2"]["rivals"]["raw_lender_mean"],
        "f3_heldout_v8_sd_mae": figures["falsification"]["f3"]["rivals"]["clt_iid"],
        "composite_error": comp_fals["reflex_raw_rawmean_clt"],
        "archive_hygiene_unique_daily": controls["daily_unique_rows"],
        "archive_hygiene_final_quotes": controls["quote_final_rows"],
        "archive_hygiene_settled_obligor": controls["loss_settled_rows"],
    }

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
            "step2": {"title": "FY2027/28 Funded Carrying Charge (CAD M)", "hard": True, "share": 25.0},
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
                "precedent": ["L134", "L09", "L28", "N38"],
                "passes": {
                    "quick": routes["direct"]["s1"],
                    "careful": routes["reflex"]["s1"],
                    "thorough": figures["step1_golden"],
                },
            },
            {
                "id": "R2",
                "name": "FY2027/28 funded carrying charge",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_golden",
                "depends": [],
                "independent": "syndicated_facility_quotes.csv, syndicate_facilities_register.csv, buyout_legacy_spread_quotes.csv, fy28_buyout_funding_schedules.csv",
                "golden": figures["step2_golden"],
                "bands": b2,
                "precedent": ["L28", "L37", "L40", "L78", "L108"],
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
                "independent": "historical operational archives only (no FY2027/28 target files)",
                "golden": figures["r3_falsification_checks"],
                "bands": {
                    "f1_high_lc_mae": [0.0, 0.05],
                    "f2_terminal_spread_mae": [0.0, 0.10],
                    "f3_heldout_v8_sd_mae": [0.0, 0.004],
                    "composite_error": [0.0, 0.15],
                    "archive_hygiene_unique_daily": [26999, 27001],
                    "archive_hygiene_final_quotes": [12299, 12301],
                    "archive_hygiene_settled_obligor": [33119, 33121],
                },
                "partly_share": 0.35,
                "precedent": ["L134", "N38"],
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
                "precedent": ["L135", "L35", "L114", "L22"],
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
                "sentence": "Linking regional syndicate agents onto LAURENTIAN_REF via multi-hop joint location-and-scale affine adjustment across co-lent facilities recovers Step 2 funded carrying charges.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Decomposing nested historical obligor-pool loss rates into sector-specific systematic and idiosyncratic variance components rescales quarterly tranche stop-loss dispersion to contractual FY2027/28 block sizes.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": call, "golden": True},
            {"name": "reflex_raw_rawmean_clt", "answer": routes["reflex"]["winner"]},
            {"name": "rigorous_1to1_twfe_clt", "answer": routes["rigorous"]["winner"]},
            {"name": "S1_dropped_alone", "answer": routes["S1_dropped"]["winner"]},
            {"name": "S2_dropped_alone", "answer": routes["S2_dropped"]["winner"]},
            {"name": "S3_dropped_alone", "answer": routes["S3_dropped"]["winner"]},
            {"name": "direct_face_obligor", "answer": routes["direct"]["winner"]},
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
                          "ofs_S1", "ofs_S2", "pooled_S1", "over_S1", "over_S2", "over_S3")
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
                    "precedent": ["L134", "L09", "L28", "N38"],
                    "dropped": {"answer": routes["S1_dropped"]["winner"], "results_moved": ["R1"]},
                    "alone": {"answer": routes["S1_alone"]["winner"], "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "Multi-hop affine (location + scale) syndicated lender funding-spread network linking",
                    "precedent": ["L28", "L37", "L40", "L78", "L108"],
                    "dropped": {"answer": routes["S2_dropped"]["winner"], "results_moved": ["R2"]},
                    "alone": {"answer": routes["S2_alone"]["winner"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "Change-of-support Krige variance-component rescaling for stop-loss tranche ECL",
                    "precedent": ["L135", "L35", "L114", "L22"],
                    "dropped": {"answer": routes["S3_dropped"]["winner"], "results_moved": ["R4"]},
                    "alone": {"answer": routes["S3_alone"]["winner"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R_HYG",
                    "kind": "reflex",
                    "name": "Layer-1 duplicate deduplication, mixed-date normalization, CAD/bps suffix parsing, void exclusion",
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

    print("=== AG_TASK12 v7 RESULTS COMPUTED FROM TARGET/ ===")
    print("Call:", figures["call"], f"({figures['call_label']})")
    print("Golden Net Contrib (CAD M):", figures["golden_nc"])
    print("Step 1 Fee Rev (CAD M):", figures["step1_golden"], "params:", figures["step1_params"])
    print("Step 2 Carry   (CAD M):", figures["step2_golden"], "params:", figures["step2_params"])
    print("Step 3 Ret ECL (CAD M):", figures["step3_golden"], "params:", figures["step3_params"])
    print("Cartesian:", figures["cartesian"])
    print("Falsification composite:", figures["falsification"]["composite"])
    print("F2 bps:", figures["falsification"]["f2"]["golden_bps"], "vs rivals:", figures["falsification"]["f2"]["rivals_bps"], "TWFE R2:", figures["falsification"]["f2"]["twfe_r2"])
    print("Step 1 pooled:", figures["falsification"]["f1"]["pooled_params"], "fees:", figures["routes"]["pooled_S1"]["s1"], "fac_phi_ranges:", figures["falsification"]["f1"]["fac_phi_ranges"])
    print("Perturbations:", [(p["input"], p["answer"], p["core_nc_cad_m"]) for p in figures["perturbations"]])
    print("Wrote:", fig_path, "and", eff_path)


if __name__ == "__main__":
    main()
