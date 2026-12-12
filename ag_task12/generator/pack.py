#!/usr/bin/env python3
"""ag_task12/generator/pack.py: Deterministic input-pack generator for Laurentian Commercial
Factoring Inc. (Architecture v7). Imports frozen core parameters and exact stochastic arrays
directly from core.py (SEED = 20270514 with independent child streams rng1/rng2/rng3) and
builds all 12 CSV/XLSX files under target/.
"""
import csv
import datetime as dt
import os
import re
import sys
import zipfile

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402


def _inject_cached_values(xlsx_path, cached_by_sheet):
    """Inject cached <v> values into formula cells so openpyxl(data_only=True) reads every value."""
    with zipfile.ZipFile(xlsx_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    new_items = []
    for nm, data in items:
        if nm in cached_by_sheet:
            s = data.decode("utf-8")
            for cref, val in cached_by_sheet[nm].items():
                s = re.sub(
                    rf'(<c r="{cref}"[^>]*><f>[^<]*</f>)(?:<v>[^<]*</v>)?(</c>)',
                    rf"\g<1><v>{val}</v>\g<2>",
                    s,
                )
            data = s.encode("utf-8")
        new_items.append((nm, data))
    with zipfile.ZipFile(xlsx_path, "w") as zout:
        for nm, data in new_items:
            zout.writestr(nm, data)


def _simulate_step1_with_lc_contracts(bdays):
    """Replay core.py exact Step 1 RNG stream (default_rng(SEED)) and construct authentic
    overlapping documentary LC contracts (20 to 65 business-day tenors) whose daily active
    sum drives effective facility capacity with zero errors-in-variables attenuation.
    """
    rng_core = np.random.default_rng(core.SEED)
    prng = np.random.default_rng(2027051401)
    n_fac_per_sec = 6
    n_days = len(bdays)
    t_idx = np.arange(n_days)
    season = 0.08 * np.sin(2.0 * np.pi * t_idx / 250.0 - 0.6)
    hols = set()
    for yr in range(2020, 2029):
        hols |= WD._canadian_holidays(yr)

    ccy_probs = {
        "CORE_DISC": (["CAD", "USD", "EUR"], [0.58, 0.34, 0.08]),
        "XBDR_EXPT": (["USD", "EUR", "GBP", "CNY"], [0.66, 0.21, 0.08, 0.05]),
        "INDL_CONF": (["USD", "EUR", "CNY", "CAD"], [0.48, 0.29, 0.14, 0.09]),
    }

    daily_rows = []
    lc_rows = []

    for s in core.SECTORS:
        p = core.S1_TRUE[s]
        ccys, probs = ccy_probs[s]
        for f in range(n_fac_per_sec):
            fac_id = WD.FACILITY_IDS[s][f]
            base_lim = rng_core.uniform(45.0, 82.0)
            lim_f = base_lim * (1.0 + 0.03 * (t_idx / 250.0))
            ar = np.zeros(n_days)
            ar[0] = rng_core.normal(0.0, 0.04)
            for d in range(1, n_days):
                ar[d] = 0.96 * ar[d - 1] + rng_core.normal(0.0, 0.022)
            lc_r_latent = np.clip(
                0.22 + 0.09 * np.sin(2.0 * np.pi * t_idx / 250.0 - 0.5) + ar + rng_core.normal(0.0, 0.015, n_days),
                0.04,
                0.45,
            )
            fac_offset = rng_core.normal(0.0, 0.015)
            dem_noise = rng_core.normal(0.0, 0.145, n_days)
            wave = (t_idx % 20 >= 12).astype(float) * rng_core.uniform(0.18, 0.34, n_days)
            cap_noise = rng_core.normal(0.0, 0.012, n_days)

            lc_t = lc_r_latent * lim_f
            intervals = []
            for st in np.linspace(-30, n_days - 10, 195):
                s0 = int(round(st + prng.integers(-4, 5)))
                dur = int(prng.integers(20, 66))
                intervals.append((s0, s0 + dur))
            A = np.zeros((n_days, len(intervals)), dtype=float)
            for j, (a, b) in enumerate(intervals):
                lo, hi = max(0, a), min(n_days - 1, b)
                if lo <= hi:
                    A[lo : hi + 1, j] = 1.0
            w, _ = optimize.nnls(A, lc_t)
            keep = w >= 0.15
            w_k, A_k = w[keep], A[:, keep]
            int_k = [intervals[j] for j in range(len(intervals)) if keep[j]]
            w_k, _ = optimize.nnls(A_k, lc_t)
            keep2 = w_k >= 0.15
            w_k, A_k = w_k[keep2], A_k[:, keep2]
            int_k = [int_k[j] for j in range(len(int_k)) if keep2[j]]
            w_k = np.round(w_k, 3)

            lc_r_sched = (A_k @ w_k) / lim_f
            u_dem = p["base_u"] + fac_offset + 0.42 * lc_r_sched + season + dem_noise
            u_cap = p["alpha"] - p["phi"] * lc_r_sched + cap_noise
            u_obs = np.clip(np.minimum(u_dem + wave, u_cap), 0.08, 0.992)

            for (a, b), face in zip(int_k, w_k):
                if a < 0:
                    iss_d = WD.shift_business_days(bdays[0], a, hols)
                else:
                    iss_d = bdays[min(a, n_days - 1)]
                if b >= n_days:
                    exp_d = WD.shift_business_days(bdays[-1], b - (n_days - 1), hols)
                elif b < 0:
                    exp_d = WD.shift_business_days(bdays[0], b, hols)
                else:
                    exp_d = bdays[b]
                if exp_d < iss_d:
                    exp_d = WD.shift_business_days(iss_d, 20, hols)
                status = "SETTLED" if exp_d <= dt.date(2027, 4, 30) else "ISSUED"
                ccy = str(prng.choice(ccys, p=probs))
                lc_rows.append(
                    {
                        "sort_date": iss_d,
                        "facility_id": fac_id,
                        "sector": s,
                        "issue_date": iss_d,
                        "expiry_date": exp_d,
                        "lc_face_cad_m": float(face),
                        "settlement_currency": ccy,
                        "status": status,
                    }
                )

            n_void = int(prng.integers(18, 25))
            for _ in range(n_void):
                v_a = int(prng.integers(5, n_days - 20))
                v_dur = int(prng.integers(25, 65))
                iss_d = bdays[v_a]
                exp_d = WD.shift_business_days(iss_d, v_dur, hols)
                face = round(float(prng.uniform(0.65, 4.80)), 3)
                ccy = str(prng.choice(ccys, p=probs))
                lc_rows.append(
                    {
                        "sort_date": iss_d,
                        "facility_id": fac_id,
                        "sector": s,
                        "issue_date": iss_d,
                        "expiry_date": exp_d,
                        "lc_face_cad_m": face,
                        "settlement_currency": ccy,
                        "status": "CANCELLED_PRE_ISSUE",
                    }
                )

            drawn = np.round(lim_f * u_obs, 4)
            lim_r = np.round(lim_f, 4)
            fee_k = np.round(drawn * 1000.0 * (p["fee_rate"] / 250.0) * prng.normal(1.0, 0.004, n_days), 2)
            for d_i in range(n_days):
                daily_rows.append(
                    {
                        "sort_date": bdays[d_i],
                        "facility_id": fac_id,
                        "sector": s,
                        "obs_date": bdays[d_i],
                        "credit_limit_cad_m": float(lim_r[d_i]),
                        "drawn_balance_cad_m": float(drawn[d_i]),
                        "daily_fee_accrual_cad_k": float(fee_k[d_i]),
                    }
                )

    return daily_rows, lc_rows


def _write_step1_files(out_dir, bdays, prng):
    daily_rows, lc_rows = _simulate_step1_with_lc_contracts(bdays)

    daily_rows.sort(key=lambda r: (r["sort_date"], r["facility_id"]))
    n_daily_clean = len(daily_rows)
    dup_idx_daily = set(prng.choice(n_daily_clean, size=int(round(0.02 * n_daily_clean)), replace=False).tolist())

    p_daily = os.path.join(out_dir, WD.FILES["facility_daily_csv"])
    daily_written = 0
    with open(p_daily, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["facility_id", "sector", "obs_date", "credit_limit_cad_m", "drawn_balance_cad_m", "daily_fee_accrual_cad_k"])
        for idx, r in enumerate(daily_rows):
            fac_str = f" {r['facility_id']} " if prng.random() < 0.03 else r["facility_id"]
            dt_str = WD.format_date_messy(r["obs_date"], prng, iso_prob=0.84)
            lim_str = WD.format_num_messy(r["credit_limit_cad_m"], 4, prng, cad_prob=0.05, pad_prob=0.03)
            drw_str = WD.format_num_messy(r["drawn_balance_cad_m"], 4, prng, cad_prob=0.05, pad_prob=0.03)
            fee_str = f"{r['daily_fee_accrual_cad_k']:.2f}"
            w.writerow([fac_str, r["sector"], dt_str, lim_str, drw_str, fee_str])
            daily_written += 1
            if idx in dup_idx_daily:
                w.writerow([r["facility_id"], r["sector"], r["obs_date"].strftime("%Y-%m-%d"),
                            f"{r['credit_limit_cad_m']:.4f}", f"{r['drawn_balance_cad_m']:.4f}", fee_str])
                daily_written += 1

    lc_rows.sort(key=lambda r: (r["sort_date"], r["facility_id"], r["lc_face_cad_m"]))
    lc_ids = WD.nonseq_ids("LC_", len(lc_rows), prng, start=214800, step_lo=3, step_hi=17)
    dup_idx_lc = set(prng.choice(len(lc_rows), size=int(round(0.02 * len(lc_rows))), replace=False).tolist())

    p_lc = os.path.join(out_dir, WD.FILES["import_lc_csv"])
    lc_written = 0
    with open(p_lc, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["lc_id", "facility_id", "sector", "issue_date", "expiry_date", "lc_face_cad_m", "settlement_currency", "status"])
        for idx, (lcid, r) in enumerate(zip(lc_ids, lc_rows)):
            iss_s = WD.format_date_messy(r["issue_date"], prng, iso_prob=0.86)
            exp_s = WD.format_date_messy(r["expiry_date"], prng, iso_prob=0.86)
            face_s = WD.format_num_messy(r["lc_face_cad_m"], 3, prng, cad_prob=0.04, pad_prob=0.03)
            w.writerow([lcid, r["facility_id"], r["sector"], iss_s, exp_s, face_s, r["settlement_currency"], r["status"]])
            lc_written += 1
            if idx in dup_idx_lc:
                w.writerow([lcid, r["facility_id"], r["sector"], r["issue_date"].strftime("%Y-%m-%d"),
                            r["expiry_date"].strftime("%Y-%m-%d"), f"{r['lc_face_cad_m']:.3f}",
                            r["settlement_currency"], r["status"]])
                lc_written += 1

    fy28_months = WD.get_fy28_months()
    p_plan1 = os.path.join(out_dir, WD.FILES["fy28_lc_plan_csv"])
    with open(p_plan1, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["buyout_option", "fiscal_month", "planned_limit_cad_m", "scheduled_lc_face_cad_m",
                    "pipeline_demand_cad_m", "contracted_annual_fee_rate"])
        for s in core.SECTORS:
            pl = core.S1_FY28_PLAN[s]
            rate = core.S1_TRUE[s]["fee_rate"]
            for mi, fm in enumerate(fy28_months):
                w.writerow([s, fm, f"{pl['limit'][mi]:.1f}", f"{pl['lc'][mi]:.1f}", f"{pl['demand'][mi]:.1f}", f"{rate:.3f}"])

    return {
        "daily_rows": daily_written,
        "lc_rows": lc_written,
        "lc_active_clean": sum(1 for r in lc_rows if r["status"] != "CANCELLED_PRE_ISSUE"),
    }


def _write_step2_files(out_dir, rec2, prng):
    """Write the four Step 2 syndicated co-lending files directly from core.py's exact rec2 arrays:
      1. syndicated_facility_quotes.csv (~25,100+ raw rows -> exact 12,300 FINAL pairs of core.py)
      2. syndicate_facilities_register.csv (5,900 facilities)
      3. buyout_legacy_spread_quotes.csv (90 seller-quoted underlying buyout facilities)
      4. fy28_buyout_funding_schedules.csv (3 buyout funding schedule rows)
    """
    s2_quarters = WD.get_s2_quarters()
    q_bday_map = {q: WD.quarter_business_days(q) for q in s2_quarters}
    n_fac = int(rec2["n_fac"])

    # Group quote indices by facility id 0..n_fac-1
    fac_arr = rec2["fac"]
    ag_arr = rec2["agent"]
    qtr_arr = rec2["quarter"]
    tr_arr = rec2["tranche"]
    sp_arr = rec2["spread"]

    fac_quotes = [[] for _ in range(n_fac)]
    for k in range(len(sp_arr)):
        fac_quotes[int(fac_arr[k])].append(k)

    # Build facility metadata with randomized chronological ordering before assigning non-seq SYNF IDs
    # so IDs never expose graph layer or edge blocks
    fac_meta = []
    perm_rank = prng.permutation(n_fac)
    for fi in range(n_fac):
        q_idxs = fac_quotes[fi]
        q_int = int(qtr_arr[q_idxs[0]])
        q_lbl = s2_quarters[q_int]
        orig_lag = int(prng.choice([0, 1, 2, 3, 4], p=[0.34, 0.28, 0.19, 0.12, 0.07]))
        orig_q = WD.shift_quarter_label(q_lbl, -orig_lag)
        tr_val = float(tr_arr[q_idxs[0]])
        lim_val = round(tr_val * float(prng.uniform(1.14, 1.48)), 2)
        ags = [core.S2_AGENTS[int(ag_arr[k])] for k in q_idxs]
        lead_ag = str(ags[int(prng.integers(0, len(ags)))])
        tenor = int(prng.integers(38, 118))
        coll = str(WD.COLLATERAL_CLASSES[int(prng.integers(0, len(WD.COLLATERAL_CLASSES)))])
        fac_meta.append(
            {
                "core_fid": fi,
                "q_int": q_int,
                "assessment_quarter": q_lbl,
                "origination_quarter": orig_q,
                "perm": int(perm_rank[fi]),
                "facility_limit_cad_m": lim_val,
                "lead_arranger_agent": lead_ag,
                "co_lender_count": len(q_idxs),
                "avg_tenor_days": tenor,
                "collateral_class": coll,
            }
        )

    # Sort chronologically by origination_quarter + random tie-break and assign non-sequential SYNF_ IDs
    fac_meta.sort(key=lambda r: (r["origination_quarter"], r["perm"]))
    synf_ids = WD.nonseq_ids("SYNF_", n_fac, prng, start=140200, step_lo=3, step_hi=17)
    core_to_synf = {}
    for sid, r in zip(synf_ids, fac_meta):
        r["facility_id"] = sid
        core_to_synf[r["core_fid"]] = sid

    # Write syndicate_facilities_register.csv (5,900 rows)
    p_reg = os.path.join(out_dir, WD.FILES["syndicate_register_csv"])
    with open(p_reg, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "facility_id", "origination_quarter", "facility_limit_cad_m",
            "lead_arranger_agent", "co_lender_count", "avg_tenor_days", "collateral_class",
        ])
        for r in fac_meta:
            w.writerow([
                r["facility_id"], r["origination_quarter"], f"{r['facility_limit_cad_m']:.2f}",
                r["lead_arranger_agent"], str(r["co_lender_count"]), str(r["avg_tenor_days"]),
                r["collateral_class"],
            ])

    # Build quote rows: 12,300 exact FINAL quotes from core.py + realistic VOID_SUPERSEDED preliminary drafts
    quote_rows = []
    # Assign a closing business day inside each facility's assessment quarter
    fac_close_idx = {}
    for fi in range(n_fac):
        q_lbl = s2_quarters[int(qtr_arr[fac_quotes[fi][0]])]
        nb = len(q_bday_map[q_lbl])
        fac_close_idx[fi] = int(prng.integers(12, nb))

    final_count = 0
    void_count = 0
    for fi in range(n_fac):
        synf = core_to_synf[fi]
        q_idxs = fac_quotes[fi]
        q_lbl = s2_quarters[int(qtr_arr[q_idxs[0]])]
        q_bd = q_bday_map[q_lbl]
        nb = len(q_bd)
        base_c = fac_close_idx[fi]

        for k in q_idxs:
            ag_name = core.S2_AGENTS[int(ag_arr[k])]
            tr_val = round(float(tr_arr[k]), 2)
            sp_val = round(float(sp_arr[k]), 2)
            c_idx = int(np.clip(base_c + int(prng.integers(-2, 3)), 10, nb - 1))
            f_date = q_bd[c_idx]
            quote_rows.append(
                {
                    "sort_date": f_date,
                    "facility_id": synf,
                    "assessment_quarter": q_lbl,
                    "assessment_date": f_date,
                    "syndicate_agent_id": ag_name,
                    "funded_tranche_cad_m": tr_val,
                    "quoted_spread_bps": sp_val,
                    "quote_status": "FINAL",
                }
            )
            final_count += 1

            # Realistic 0, 1, or 2 preliminary credit-committee drafts marked VOID_SUPERSEDED
            n_drafts = int(prng.choice([0, 1, 2], p=[0.13, 0.72, 0.15]))
            if n_drafts == 1:
                lag_days = [int(prng.integers(3, 10))]
            elif n_drafts == 2:
                d1 = int(prng.integers(2, 6))
                d2 = d1 + int(prng.integers(3, 6))
                lag_days = [d2, d1]
            else:
                lag_days = []
            for lag in lag_days:
                d_idx = max(0, c_idx - lag)
                if d_idx == c_idx and c_idx > 0:
                    d_idx = c_idx - 1
                v_date = q_bd[d_idx]
                v_spread = max(25.0, round(sp_val + float(prng.normal(0.0, 14.5)), 2))
                quote_rows.append(
                    {
                        "sort_date": v_date,
                        "facility_id": synf,
                        "assessment_quarter": q_lbl,
                        "assessment_date": v_date,
                        "syndicate_agent_id": ag_name,
                        "funded_tranche_cad_m": tr_val,
                        "quoted_spread_bps": v_spread,
                        "quote_status": "VOID_SUPERSEDED",
                    }
                )
                void_count += 1

    assert final_count == 12300, final_count

    # Sort chronologically and assign non-sequential quote_ids, then interleave ~2.2% exact export duplicates
    quote_rows.sort(key=lambda r: (r["sort_date"], r["facility_id"], r["syndicate_agent_id"], r["quote_status"]))
    q_ids = WD.nonseq_ids("SQ_", len(quote_rows), prng, start=308100, step_lo=3, step_hi=17)
    dup_idx_q = set(prng.choice(len(quote_rows), size=int(round(0.022 * len(quote_rows))), replace=False).tolist())

    p_quotes = os.path.join(out_dir, WD.FILES["syndicated_quotes_csv"])
    quotes_written = 0
    with open(p_quotes, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "quote_id", "facility_id", "assessment_quarter", "assessment_date",
            "syndicate_agent_id", "funded_tranche_cad_m", "quoted_spread_bps", "quote_status",
        ])
        for idx, (qid, r) in enumerate(zip(q_ids, quote_rows)):
            fac_s = f" {r['facility_id']} " if prng.random() < 0.025 else r["facility_id"]
            dt_s = WD.format_date_messy(r["assessment_date"], prng, iso_prob=0.84)
            tr_s = WD.format_num_messy(r["funded_tranche_cad_m"], 2, prng, cad_prob=0.05, pad_prob=0.03)
            sp_s = WD.format_bps_messy(r["quoted_spread_bps"], 2, prng, bps_prob=0.06, pad_prob=0.03)
            w.writerow([
                qid, fac_s, r["assessment_quarter"], dt_s, r["syndicate_agent_id"],
                tr_s, sp_s, r["quote_status"],
            ])
            quotes_written += 1
            if idx in dup_idx_q:
                w.writerow([
                    qid, r["facility_id"], r["assessment_quarter"],
                    r["assessment_date"].strftime("%Y-%m-%d"), r["syndicate_agent_id"],
                    f"{r['funded_tranche_cad_m']:.2f}", f"{r['quoted_spread_bps']:.2f}",
                    r["quote_status"],
                ])
                quotes_written += 1

    # Write buyout_legacy_spread_quotes.csv (90 rows = 30 per candidate buyout structure)
    p_buyout = os.path.join(out_dir, WD.FILES["buyout_legacy_spreads_csv"])
    with open(p_buyout, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "buyout_option", "legacy_facility_id", "seller_syndicate_agent",
            "funded_balance_cad_m", "balance_share", "quoted_spread_bps",
        ])
        for s in core.SECTORS:
            cfg = core.S2_FY28_BUYOUTS[s]
            br = rec2["buyouts"][s]
            pref = WD.SECTOR_PREFIX[s]
            lf_ids = WD.nonseq_ids(f"LFAC_{pref}_", len(br["weights"]), prng, start=71200, step_lo=3, step_hi=17)
            ead_tot = float(cfg["funded_ead_cad_m"])
            bals = np.round(br["weights"] * ead_tot, 4)
            # Absorb rounding dust on largest facility so sum(funded_balance_cad_m) == ead_tot exactly
            max_i = int(np.argmax(bals))
            bals[max_i] = round(float(bals[max_i]) + round(ead_tot - float(np.sum(bals)), 4), 4)
            shares = bals / ead_tot
            for lfid, bal, sh, sp in zip(lf_ids, bals, shares, br["quoted_spread_bps"]):
                w.writerow([s, lfid, br["seller_agent"], f"{bal:.4f}", f"{sh:.6f}", f"{float(sp):.2f}"])

    # Write fy28_buyout_funding_schedules.csv (3 clean rows)
    p_sched = os.path.join(out_dir, WD.FILES["fy28_funding_sched_csv"])
    with open(p_sched, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["buyout_option", "fy28_funded_ead_cad_m", "seller_syndicate_agent", "fy28_corra_benchmark_pct"])
        for s in core.SECTORS:
            cfg = core.S2_FY28_BUYOUTS[s]
            w.writerow([s, f"{cfg['funded_ead_cad_m']:.1f}", cfg["seller_agent"], f"{core.FY28_CORRA_PCT:.2f}"])

    return {
        "register_rows": n_fac,
        "quote_raw_rows": quotes_written,
        "quote_unique_rows": len(quote_rows),
        "quote_final_rows": final_count,
        "quote_void_rows": void_count,
        "buyout_legacy_rows": 90,
    }


def _write_step3_files(out_dir, rec3, prng):
    """Write obligor_loss_records.csv (exact 33,120 settled rows from core.py rec3 + Layer-1
    duplicates & void reversals) and fy28_tranche_treaty_terms.csv (3 rows).
    """
    quarters = WD.get_archive_quarters()
    rows = []

    for s in core.SECTORS:
        r = rec3[s]
        pref = WD.SECTOR_PREFIX[s]
        n_pq = len(r["sizes"])
        pool_ids = WD.nonseq_ids(f"PL_{pref}_", n_pq, prng, start=11200, step_lo=3, step_hi=13)
        obligor_roster = WD.nonseq_ids(f"OB_{pref}_", 720, prng, start=50100, step_lo=4, step_hi=19)

        obs_arr = r["obs"]
        pq_arr = r["pq"]
        qtr_arr = r["qtr"]

        cursor = 0
        for pq_i in range(n_pq):
            sz = int(r["sizes"][pq_i])
            pid = pool_ids[pq_i]
            q_label = quarters[int(r["qtr_pq"][pq_i])]
            chosen_obs = prng.choice(obligor_roster, size=sz, replace=False)
            for j in range(sz):
                assert int(pq_arr[cursor]) == pq_i and int(qtr_arr[cursor]) == int(r["qtr_pq"][pq_i])
                exp_k = round(float(prng.lognormal(mean=7.08, sigma=0.22)), 2)
                rows.append(
                    {
                        "qtr_idx": int(r["qtr_pq"][pq_i]),
                        "sector": s,
                        "quarter": q_label,
                        "pool_id": pid,
                        "obligor_id": str(chosen_obs[j]),
                        "insured_exposure_cad_k": exp_k,
                        "realized_loss_rate": float(obs_arr[cursor]),
                        "record_status": "SETTLED",
                    }
                )
                cursor += 1
        assert cursor == len(obs_arr)

        for _ in range(90):
            pq_i = int(prng.integers(0, n_pq))
            q_label = quarters[int(r["qtr_pq"][pq_i])]
            exp_k = round(float(prng.lognormal(mean=7.05, sigma=0.22)), 2)
            rows.append(
                {
                    "qtr_idx": int(r["qtr_pq"][pq_i]),
                    "sector": s,
                    "quarter": q_label,
                    "pool_id": pool_ids[pq_i],
                    "obligor_id": str(prng.choice(obligor_roster)),
                    "insured_exposure_cad_k": exp_k,
                    "realized_loss_rate": None,
                    "record_status": "VOID_REVERSED",
                }
            )

    perm_rng = np.random.default_rng(2027051488)
    unique_qp = sorted({(r["qtr_idx"], r["pool_id"]) for r in rows})
    perm_order = perm_rng.permutation(len(unique_qp))
    qp_rank = {qp: int(perm_order[i]) for i, qp in enumerate(unique_qp)}
    rows.sort(key=lambda r: (r["qtr_idx"], qp_rank[(r["qtr_idx"], r["pool_id"])], r["obligor_id"], r["record_status"]))
    oq_ids = WD.nonseq_ids("OQ_", len(rows), prng, start=601500, step_lo=3, step_hi=17)
    dup_idx = set(prng.choice(len(rows), size=int(round(0.02 * len(rows))), replace=False).tolist())

    p_loss = os.path.join(out_dir, WD.FILES["obligor_loss_csv"])
    written = 0
    with open(p_loss, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["obligor_qtr_id", "sector", "quarter", "pool_id", "obligor_id",
                    "insured_exposure_cad_k", "realized_loss_rate", "record_status"])
        for idx, (oqid, r) in enumerate(zip(oq_ids, rows)):
            exp_s = WD.format_num_messy(r["insured_exposure_cad_k"], 2, prng, cad_prob=0.05, pad_prob=0.03)
            loss_s = "" if r["realized_loss_rate"] is None else f"{r['realized_loss_rate']:.6f}"
            sec_s = f" {r['sector']} " if prng.random() < 0.02 else r["sector"]
            w.writerow([oqid, sec_s, r["quarter"], r["pool_id"], r["obligor_id"], exp_s, loss_s, r["record_status"]])
            written += 1
            if idx in dup_idx:
                w.writerow([oqid, r["sector"], r["quarter"], r["pool_id"], r["obligor_id"],
                            f"{r['insured_exposure_cad_k']:.2f}", loss_s, r["record_status"]])
                written += 1

    p_tr = os.path.join(out_dir, WD.FILES["fy28_treaty_csv"])
    with open(p_tr, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["buyout_option", "annual_insured_exposure_cad_m", "quarterly_tranche_obligors", "stop_loss_deductible_rate"])
        for s in core.SECTORS:
            p = core.S3_TRUE[s]
            w.writerow([s, f"{p['E_annual']:.1f}", str(int(p["m_fy28"])), f"{p['D']:.4f}"])

    return {"obligor_rows": written, "settled_clean": sum(1 for r in rows if r["record_status"] == "SETTLED")}


def _write_pro_forma_xlsx(out_dir):
    """Write buyout_pro_forma_summary_fy28.xlsx (commercial schedules & fixed costs only;
    NO DRAFT_2026 rows, NO crosswalk, NO rankings or projected net contributions).
    """
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1E3A5F")
    sub_fill = PatternFill("solid", fgColor="EBF3FA")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    tot_fill = PatternFill("solid", fgColor="DCE6F1")

    f_title = Font(name="Calibri", size=12, bold=True, color="1E3A5F")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    thin = Side(style="thin", color="CBD5E1")
    med = Side(style="medium", color="1E3A5F")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=med, bottom=med)

    # Sheet 1: Buyout Terms & Costs (alphabetical by buyout option name, never ranked)
    ws1 = wb.active
    ws1.title = "Buyout Terms & Costs"
    ws1["A1"] = "Laurentian Commercial Factoring Inc. - FY2027/28 Portfolio Buyout Contracted Commercial Schedule"
    ws1["A1"].font = f_title
    ws1["A2"] = "Prepared for Investment Committee review (14 May 2027); all currency amounts in CAD millions (CAD M)."
    ws1["A2"].font = f_note

    hdr1 = [
        "Buyout Option Code", "Portfolio Structure Name", "Contracted Annual Fee Rate",
        "FY28 Funded Receivables EAD (CAD M)", "Seller Syndicate Agent",
        "FY28 CORRA Benchmark", "Fixed Acquisition Amortization (CAD M)",
        "Annual Insured Exposure (CAD M)", "Quarterly Tranche Obligors", "Stop-Loss Deductible Rate",
    ]
    for ci, h in enumerate(hdr1, 1):
        c = ws1.cell(4, ci, h)
        c.font = f_hdr
        c.fill = navy
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = bdr
    ws1.row_dimensions[4].height = 30

    ordered_opts = sorted(core.SECTORS, key=lambda s: WD.SECTOR_LABELS[s])
    for idx, s in enumerate(ordered_opts):
        ri = 5 + idx
        cfg2 = core.S2_FY28_BUYOUTS[s]
        row_vals = [
            s, WD.SECTOR_LABELS[s],
            core.S1_TRUE[s]["fee_rate"],
            cfg2["funded_ead_cad_m"],
            cfg2["seller_agent"],
            core.FY28_CORRA_PCT / 100.0,
            core.FIXED_ACQ_AMORT[s],
            core.S3_TRUE[s]["E_annual"],
            int(core.S3_TRUE[s]["m_fy28"]),
            core.S3_TRUE[s]["D"],
        ]
        fmts = {3: "0.0%", 4: "#,##0.0", 6: "0.00%", 7: "#,##0.00", 8: "#,##0.0", 9: "#,##0", 10: "0.00%"}
        for ci, val in enumerate(row_vals, 1):
            c = ws1.cell(ri, ci, val)
            c.font = f_body
            if idx % 2 == 1:
                c.fill = zebra
            c.border = bdr
            if ci in fmts:
                c.number_format = fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    ws1["A9"] = "Investment Committee Mandate Hurdle"
    ws1["A9"].font = f_bold
    ws1["A9"].fill = sub_fill
    ws1["B9"] = "Minimum FY2027/28 Net Economic Contribution (CAD M)"
    ws1["B9"].font = f_body
    ws1["B9"].fill = sub_fill
    ws1["C9"] = core.HURDLE_CAD_M
    ws1["C9"].font = f_bold
    ws1["C9"].fill = sub_fill
    ws1["C9"].number_format = "#,##0.00"
    for ci in (1, 2, 3):
        ws1.cell(9, ci).border = bdr
    ws1["A11"] = "Options listed alphabetically by portfolio structure name. Single structure mandate (or Pass if below CAD 5.00M hurdle)."
    ws1["A11"].font = f_note

    for ci, w in enumerate([20, 34, 18, 22, 20, 18, 22, 20, 18, 18], 1):
        ws1.column_dimensions[get_column_letter(ci)].width = w
    ws1.freeze_panes = "A5"

    # Sheet 2: FY28 Facility Plan (36 monthly rows + sector average formulas)
    ws2 = wb.create_sheet("FY28 Facility Plan")
    ws2["A1"] = "FY2027/28 Monthly Revolving Credit Limits, Scheduled Import LCs, and Pipeline Demand (CAD M)"
    ws2["A1"].font = f_title
    hdr2 = [
        "Buyout Option", "Fiscal Month", "Planned Limit (CAD M)",
        "Scheduled LC Face (CAD M)", "Pipeline Demand (CAD M)", "Scheduled LC / Limit Ratio",
    ]
    for ci, h in enumerate(hdr2, 1):
        c = ws2.cell(3, ci, h)
        c.font = f_hdr
        c.fill = navy
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = bdr
    ws2.row_dimensions[3].height = 26

    fy28_months = WD.get_fy28_months()
    cached_s2 = {}
    ri = 4
    for s in ordered_opts:
        pl = core.S1_FY28_PLAN[s]
        start_r = ri
        for mi, fm in enumerate(fy28_months):
            lim_v = float(pl["limit"][mi])
            lc_v = float(pl["lc"][mi])
            dem_v = float(pl["demand"][mi])
            ws2.cell(ri, 1, s)
            ws2.cell(ri, 2, fm)
            ws2.cell(ri, 3, lim_v)
            ws2.cell(ri, 4, lc_v)
            ws2.cell(ri, 5, dem_v)
            ws2.cell(ri, 6, f"=D{ri}/C{ri}")
            cached_s2[f"F{ri}"] = f"{lc_v / lim_v:.6f}"
            for ci in range(1, 7):
                c = ws2.cell(ri, ci)
                c.font = f_body
                if mi % 2 == 1:
                    c.fill = zebra
                c.border = bdr
                if ci in (3, 4, 5):
                    c.number_format = "#,##0.0"
                    c.alignment = Alignment(horizontal="right", vertical="center")
                elif ci == 6:
                    c.number_format = "0.0%"
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")
            ri += 1
        end_r = ri - 1
        ws2.cell(ri, 1, f"{s} 12-Month Avg")
        ws2.cell(ri, 2, "FY2027/28")
        ws2.cell(ri, 3, f"=AVERAGE(C{start_r}:C{end_r})")
        ws2.cell(ri, 4, f"=AVERAGE(D{start_r}:D{end_r})")
        ws2.cell(ri, 5, f"=AVERAGE(E{start_r}:E{end_r})")
        ws2.cell(ri, 6, f"=D{ri}/C{ri}")
        avg_lim = float(np.mean(pl["limit"]))
        avg_lc = float(np.mean(pl["lc"]))
        avg_dem = float(np.mean(pl["demand"]))
        cached_s2[f"C{ri}"] = f"{avg_lim:.4f}"
        cached_s2[f"D{ri}"] = f"{avg_lc:.4f}"
        cached_s2[f"E{ri}"] = f"{avg_dem:.4f}"
        cached_s2[f"F{ri}"] = f"{avg_lc / avg_lim:.6f}"
        for ci in range(1, 7):
            c = ws2.cell(ri, ci)
            c.font = f_bold
            c.fill = tot_fill
            c.border = bdr_tot
            if ci in (3, 4, 5):
                c.number_format = "#,##0.0"
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif ci == 6:
                c.number_format = "0.0%"
                c.alignment = Alignment(horizontal="right", vertical="center")
        ri += 1

    for ci, w in enumerate([22, 14, 20, 22, 20, 22], 1):
        ws2.column_dimensions[get_column_letter(ci)].width = w
    ws2.freeze_panes = "A4"

    # Sheet 3: FY28 Funding & Treaty Terms
    ws3 = wb.create_sheet("FY28 Funding & Treaty Terms")
    ws3["A1"] = "FY2027/28 Contracted Buyout Funding Schedules and Stop-Loss Treaty Terms"
    ws3["A1"].font = f_title
    hdr3 = [
        "Buyout Option", "FY28 Funded EAD (CAD M)", "Seller Syndicate Agent",
        "Laurentian Funding Basis", "FY28 CORRA Benchmark", "Seller Roster Facilities",
        "Annual Insured Exposure (CAD M)", "Quarterly Tranche Obligors", "Stop-Loss Deductible Rate",
    ]
    for ci, h in enumerate(hdr3, 1):
        c = ws3.cell(3, ci, h)
        c.font = f_hdr
        c.fill = navy
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = bdr
    ws3.row_dimensions[3].height = 28

    for idx, s in enumerate(ordered_opts):
        ri = 4 + idx
        cfg2 = core.S2_FY28_BUYOUTS[s]
        p3 = core.S3_TRUE[s]
        vals = [
            s, cfg2["funded_ead_cad_m"], cfg2["seller_agent"], "LAURENTIAN_REF",
            core.FY28_CORRA_PCT / 100.0, 30, p3["E_annual"], int(p3["m_fy28"]), p3["D"],
        ]
        fmts = {2: "#,##0.0", 5: "0.00%", 6: "#,##0", 7: "#,##0.0", 8: "#,##0", 9: "0.00%"}
        for ci, val in enumerate(vals, 1):
            c = ws3.cell(ri, ci, val)
            c.font = f_body
            if idx % 2 == 1:
                c.fill = zebra
            c.border = bdr
            if ci in fmts:
                c.number_format = fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
    for ci, w in enumerate([18, 22, 20, 22, 18, 20, 22, 20, 20], 1):
        ws3.column_dimensions[get_column_letter(ci)].width = w
    ws3.freeze_panes = "A4"

    out_path = os.path.join(out_dir, WD.FILES["pro_forma_xlsx"])
    wb.save(out_path)
    _inject_cached_values(out_path, {"xl/worksheets/sheet2.xml": cached_s2})
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["pro_forma_xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["vp_sourcing"][0],
        last_by=WD.PERSONAS["treasury_dir"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Laurentian FY2027/28 Portfolio Buyout Pro Forma Commercial Summary",
        excel=True,
        company=WD.ORG_NAME,
    )
    return out_path


def _write_distractors(out_dir, prng):
    """Write two realistic, unlabelled Canadian banking distractors (strictly unused by golden)."""
    months = WD.get_archive_months()
    base_corra = np.interp(
        np.arange(72),
        [0, 10, 14, 20, 26, 36, 44, 54, 64, 71],
        [0.24, 0.50, 2.48, 4.25, 5.01, 4.98, 3.74, 2.98, 2.75, 2.74],
    )
    dist_rng = np.random.default_rng(2027051499)
    fx_anchor = np.interp(
        np.arange(72),
        [0, 12, 24, 36, 48, 60, 71],
        [1.326, 1.341, 1.356, 1.371, 1.387, 1.378, 1.367],
    )
    p_corra = os.path.join(out_dir, WD.FILES["dist_corra_csv"])
    with open(p_corra, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["obs_month", "corra_overnight_pct", "corra_3m_term_pct", "goc_2y_yield_pct",
                    "goc_5y_yield_pct", "goc_10y_yield_pct", "cad_usd_month_end_fx"])
        fx = float(fx_anchor[0])
        for i, ym in enumerate(months):
            corra = max(0.18, float(base_corra[i] + dist_rng.normal(0.0, 0.03)))
            c3m = corra + float(dist_rng.normal(0.08, 0.05))
            g2y = corra + float(dist_rng.normal(0.15 if i < 16 else (-0.42 if i < 40 else 0.12), 0.11))
            g5y = g2y + float(dist_rng.normal(0.28 if i < 18 else (-0.25 if i < 42 else 0.24), 0.09))
            g10y = g5y + float(dist_rng.normal(0.35 if i < 20 else (0.05 if i < 44 else 0.34), 0.08))
            fx = fx + 0.32 * (float(fx_anchor[i]) - fx) + float(dist_rng.normal(0.0, 0.010))
            w.writerow([ym, f"{corra:.3f}", f"{c3m:.3f}", f"{g2y:.3f}", f"{g5y:.3f}", f"{g10y:.3f}", f"{fx:.4f}"])

    staff_months = [ym for ym in months if ym >= "2024-01"]
    p_staff = os.path.join(out_dir, WD.FILES["dist_staffing_csv"])
    with open(p_staff, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["report_month", "ops_center", "credit_ops_fte", "trade_doc_checkers_fte",
                    "tickets_closed", "median_sla_hours", "overtime_expense_cad_k"])
        for i, ym in enumerate(staff_months):
            for hub, base_fte, base_doc, base_tkt in (("Montreal", 41, 17, 1420), ("Toronto", 53, 22, 1890)):
                fte = base_fte + int(round(0.18 * i + prng.normal(0.0, 1.4)))
                doc_fte = base_doc + int(round(0.08 * i + prng.normal(0.0, 0.9)))
                tkt = int(round(base_tkt * (1.0 + 0.07 * np.sin(2.0 * np.pi * i / 12.0)) + prng.normal(0.0, 54.0)))
                sla = round(float(np.clip(4.6 + 0.55 * np.sin(2.0 * np.pi * i / 12.0 + 0.7) + prng.normal(0.0, 0.32), 2.8, 7.9)), 2)
                ot_k = round(float(max(4.5, 14.2 + 2.8 * (sla - 4.5) + prng.normal(0.0, 2.4))), 2)
                w.writerow([ym, hub, str(fte), str(doc_fte), str(tkt), f"{sla:.2f}", f"{ot_k:.2f}"])


def build_pack(out_dir=WD.TARGET_DIR):
    """Build all 12 CSV/XLSX input pack files under out_dir from frozen core.py child RNG streams."""
    os.makedirs(out_dir, exist_ok=True)
    # Exact independent core.py child RNG streams (v7 frozen spec)
    rng2 = np.random.default_rng(core.SEED + 10007)
    rng3 = np.random.default_rng(core.SEED + 20011)
    rec2 = core.simulate_step2(rng2)
    rec3 = core.simulate_step3(rng3)

    prng = np.random.default_rng(2027051477)
    bdays = WD.get_business_days(1500, end_date=dt.date(2027, 4, 30))

    info = {}
    info["step1"] = _write_step1_files(out_dir, bdays, prng)
    info["step2"] = _write_step2_files(out_dir, rec2, prng)
    info["step3"] = _write_step3_files(out_dir, rec3, prng)
    _write_pro_forma_xlsx(out_dir)
    _write_distractors(out_dir, prng)
    info["bdays_range"] = (bdays[0].isoformat(), bdays[-1].isoformat())
    return info


if __name__ == "__main__":
    res = build_pack()
    print("Pack built:", res)
