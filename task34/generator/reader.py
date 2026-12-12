#!/usr/bin/env python3
"""task34/generator/reader.py: Independent data ingestion and conformance layer reading ONLY
shipped files under task34/target/ (never importing core.world_*).

Performs standard deterministic deduplication, whitespace/case desk-code normalization, and
mixed ISO/DMY date parsing across all three credit archives (WC, TL, CRE) and parameters.
"""
import csv
import datetime as dt
import os
import sys
from collections import defaultdict

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

REG_TO_IDX = {r: i for i, r in enumerate(WD.REGIONS)}
GRADE_TO_IDX = {"G1": 0, "G2": 1, "G3": 2, "G4": 3}


def _norm_reg(raw):
    s = str(raw).strip().upper()
    if s in REG_TO_IDX:
        return s
    raise KeyError(f"Unrecognized regional desk code: {raw!r}")


def _parse_date(raw):
    s = str(raw).strip()
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    if len(s) == 10 and s[2] == "/" and s[5] == "/":
        return dt.date(int(s[6:10]), int(s[3:5]), int(s[0:2]))
    raise ValueError(f"Unrecognized date format: {raw!r}")


def load_policy(target_dir=WD.TARGET_DIR):
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["params_xlsx"]), data_only=True)

    margins = {}
    hurdles = set()
    ws_m = wb["DESK_MARGINS"]
    for row in ws_m.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        reg = _norm_reg(row[0])
        margins[reg] = float(row[3])
        hurdles.add(float(row[4]))
    assert len(margins) == len(WD.REGIONS), f"Expected 7 regional margins, got {len(margins)}"
    assert len(hurdles) == 1, f"Inconsistent hurdle values: {hurdles}"

    ws_w = wb["SLEEVE_WEIGHTS_LGD"]
    weights, lgds = {}, {}
    for row in ws_w.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        bk = str(row[0]).strip().upper()
        weights[bk] = float(row[2])
        lgds[bk] = float(row[3])

    ws_b = wb["MACRO_BASELINE_2027"]
    bmap = {}
    for row in ws_b.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        bmap[str(row[0]).strip()] = row[1]

    params = {
        "w_wc": weights["WC"],
        "w_tl": weights["TL"],
        "w_cre": weights["CRE"],
        "lgd_wc": lgds["WC"],
        "lgd_tl": lgds["TL"],
        "lgd_cre": lgds["CRE"],
        "macro_2027": float(bmap["M_2027"]),
        "budget_sekm": float(bmap["budget_sekm"]),
        "sleeve_sekm": float(bmap["sleeve_sekm"]),
        "top_k": int(bmap["max_funded_desk_count"]),
        "hurdle_bps": float(bmap["min_net_spread_bps"]),
    }
    return {"margins": margins, "params": params}


def _clearing_stats(events, limit_sek, yr_days):
    """Compute exact clearing-cycle observables from sorted [(doy, amount_sek), ...] for one rail."""
    events_s = sorted(events, key=lambda x: x[0])
    dates = [d for d, _ in events_s]
    batches = [float(a) / float(limit_sek) for _, a in events_s]
    n_ev = len(dates)
    assert n_ev >= 3, f"Expected >= 3 clearing events, got {n_ev}"
    s_days = float(yr_days - dates[-1])
    tot = sum(batches)
    ann_rate_L = tot / float(yr_days)
    mean_batch_L = tot / float(n_ev)
    dec_out_L = sum(b for d, b in zip(dates, batches) if d > yr_days - 31)
    span = float(dates[-1] - dates[0])
    gap_rate_L = sum(batches[1:]) / span
    ratios = [batches[k] / float(dates[k] - dates[k - 1]) for k in range(1, n_ev)]
    last_rate_L = ratios[-1]
    med_rate_L = float(np.median(ratios))
    return (
        s_days,
        gap_rate_L * s_days,
        ann_rate_L * s_days,
        last_rate_L * s_days,
        med_rate_L * s_days,
        tot,
        float(n_ev),
        mean_batch_L,
        dec_out_L,
    )


def load_wc(target_dir=WD.TARGET_DIR):
    macro_by_yr = {}
    with open(os.path.join(target_dir, WD.FILES["macro_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            macro_by_yr[int(r["calendar_year"])] = float(r["annual_credit_stress_index"])

    # Ingest and deduplicate dated transaction-grain clearing ledger
    seen_tx = {}
    raw_flows = 0
    sup_by_fy = defaultdict(list)
    tax_by_fy = defaultdict(list)
    rec_count = 0
    with open(os.path.join(target_dir, WD.FILES["wc_flows_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            raw_flows += 1
            tx_id = r["clearing_txn_id"].strip()
            firm_id = r["firm_id"].strip()
            syr = int(r["snapshot_year"])
            cdate = _parse_date(r["clearing_date"])
            assert cdate.year == syr, f"Clearing date year mismatch: {tx_id} {cdate} vs {syr}"
            doy = (cdate - dt.date(syr, 1, 1)).days + 1
            cat = r["flow_category"].strip().upper()
            amt = int(r["amount_sek"])
            val = (firm_id, syr, doy, cat, amt)
            if tx_id in seen_tx:
                assert seen_tx[tx_id] == val, f"Conflicting WC flow duplicate: {tx_id}"
                continue
            seen_tx[tx_id] = val
            if cat == "SUPPLIER_SETTLEMENT":
                sup_by_fy[(firm_id, syr)].append((doy, amt))
            elif cat == "TAX_REMITTANCE":
                tax_by_fy[(firm_id, syr)].append((doy, amt))
            elif cat == "OPERATING_RECEIPT":
                rec_count += 1
            else:
                raise ValueError(f"Unknown flow_category: {cat!r}")

    def parse_book(csv_path, is_closed):
        seen = {}
        raw_n = 0
        with open(csv_path, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                raw_n += 1
                if not is_closed and r["performing_status"].strip().upper() != "PERFORMING":
                    continue
                fid = r["facility_id"].strip()
                firm_id = r["firm_id"].strip()
                reg = _norm_reg(r["region_desk"])
                syr = int(r["snapshot_year"])
                pyr = int(r["performance_year"]) if is_closed else 2027
                sdate = _parse_date(r["snapshot_date"])
                assert sdate == dt.date(syr, 12, 31), f"Unexpected snapshot_date {sdate} for {fid}"
                lim = float(int(r["committed_limit_sek"]))
                drawn = float(int(r["net_drawn_sek"]))
                uc = float(r["uc_score_z"])
                eq = float(r["equity_ratio_z"])
                y = int(r["default_12m"]) if is_closed else 0
                val = (firm_id, reg, syr, pyr, lim, drawn, uc, eq, y)
                if fid in seen:
                    assert seen[fid] == val, f"Conflicting WC book duplicate: {fid}"
                    continue
                seen[fid] = val

        items = sorted(seen.items(), key=lambda kv: kv[0])
        cols = [
            "reg_idx", "snap_yr", "perf_yr", "limit_sek", "net_drawn_sek",
            "u_snap", "uc", "eq", "macro",
            "s_sup", "s_tax",
            "a_sup_gap", "a_tax_gap", "a_sup_ann", "a_tax_ann",
            "a_sup_last", "a_tax_last", "a_sup_med", "a_tax_med",
            "ann_sup_L", "ann_tax_L", "n_sup", "n_tax", "mb_sup_L", "mb_tax_L", "dec_out_L",
            "y",
        ]
        buf = {k: [] for k in cols}
        for _, (firm_id, reg, syr, pyr, lim, drawn, uc, eq, y) in items:
            yr_days = 366 if syr == 2024 else 365
            ss = _clearing_stats(sup_by_fy[(firm_id, syr)], lim, yr_days)
            st = _clearing_stats(tax_by_fy[(firm_id, syr)], lim, yr_days)
            buf["reg_idx"].append(REG_TO_IDX[reg])
            buf["snap_yr"].append(syr)
            buf["perf_yr"].append(pyr)
            buf["limit_sek"].append(lim)
            buf["net_drawn_sek"].append(drawn)
            buf["u_snap"].append(drawn / lim)
            buf["uc"].append(uc)
            buf["eq"].append(eq)
            buf["macro"].append(macro_by_yr[pyr])
            buf["s_sup"].append(ss[0])
            buf["s_tax"].append(st[0])
            buf["a_sup_gap"].append(ss[1])
            buf["a_tax_gap"].append(st[1])
            buf["a_sup_ann"].append(ss[2])
            buf["a_tax_ann"].append(st[2])
            buf["a_sup_last"].append(ss[3])
            buf["a_tax_last"].append(st[3])
            buf["a_sup_med"].append(ss[4])
            buf["a_tax_med"].append(st[4])
            buf["ann_sup_L"].append(ss[5])
            buf["ann_tax_L"].append(st[5])
            buf["n_sup"].append(ss[6])
            buf["n_tax"].append(st[6])
            buf["mb_sup_L"].append(ss[7])
            buf["mb_tax_L"].append(st[7])
            buf["dec_out_L"].append(ss[8] + st[8])
            buf["y"].append(y)

        int_cols = {"reg_idx", "snap_yr", "perf_yr", "y"}
        out = {k: np.array(v, dtype=int if k in int_cols else float) for k, v in buf.items()}
        return out, raw_n, len(seen)

    hist, h_raw, h_uniq = parse_book(os.path.join(target_dir, WD.FILES["wc_closed_csv"]), is_closed=True)
    book27, b_raw, b_uniq = parse_book(os.path.join(target_dir, WD.FILES["wc_active_csv"]), is_closed=False)

    w1 = {"hist": hist, "book27": book27, "macro_by_yr": macro_by_yr}
    meta = {
        "wc_closed_raw": h_raw,
        "wc_closed_unique": h_uniq,
        "wc_active_raw": b_raw,
        "wc_active_unique": b_uniq,
        "wc_flows_raw": raw_flows,
        "wc_flows_unique": len(seen_tx),
        "wc_flows_receipts": rec_count,
    }
    return w1, meta


def load_tl(target_dir=WD.TARGET_DIR):
    hist_counts = {(yr, reg): np.zeros(256, dtype=int) for yr in (2022, 2023, 2024, 2025) for reg in WD.REGIONS}
    hist_defs = {(yr, reg): np.zeros(256, dtype=int) for yr in (2022, 2023, 2024, 2025) for reg in WD.REGIONS}

    seen_h = {}
    raw_h = 0
    with open(os.path.join(target_dir, WD.FILES["tl_hist_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            raw_h += 1
            lid = r["loan_id"].strip()
            yr = int(r["cohort_year"])
            reg = _norm_reg(r["region_code"])
            pidx = (
                GRADE_TO_IDX[r["rating_q1"].strip()] * 64
                + GRADE_TO_IDX[r["rating_q2"].strip()] * 16
                + GRADE_TO_IDX[r["rating_q3"].strip()] * 4
                + GRADE_TO_IDX[r["rating_q4"].strip()]
            )
            y = int(r["default_next_12m"])
            key = (lid, yr)
            val = (reg, pidx, y)
            if key in seen_h:
                assert seen_h[key] == val, f"Conflicting TL hist duplicate {key}"
                continue
            seen_h[key] = val
            hist_counts[(yr, reg)][pidx] += 1
            hist_defs[(yr, reg)][pidx] += y

    c2026 = {reg: np.zeros(256, dtype=int) for reg in WD.REGIONS}
    seen_26 = {}
    raw_26 = 0
    with open(os.path.join(target_dir, WD.FILES["tl_2026_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            raw_26 += 1
            lid = r["loan_id"].strip()
            reg = _norm_reg(r["region_code"])
            pidx = (
                GRADE_TO_IDX[r["rating_q1"].strip()] * 64
                + GRADE_TO_IDX[r["rating_q2"].strip()] * 16
                + GRADE_TO_IDX[r["rating_q3"].strip()] * 4
                + GRADE_TO_IDX[r["rating_q4"].strip()]
            )
            val = (reg, pidx)
            if lid in seen_26:
                assert seen_26[lid] == val, f"Conflicting TL 2026 duplicate {lid}"
                continue
            seen_26[lid] = val
            c2026[reg][pidx] += 1

    w2 = {"hist_counts": hist_counts, "hist_defs": hist_defs, "c2026": c2026}
    meta = {
        "tl_hist_raw": raw_h,
        "tl_hist_unique": len(seen_h),
        "tl_2026_raw": raw_26,
        "tl_2026_unique": len(seen_26),
    }
    return w2, meta


def load_cre(target_dir=WD.TARGET_DIR):
    parents = {}
    with open(os.path.join(target_dir, WD.FILES["cre_parents_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            pg_id = r["parent_group_id"].strip()
            yr = int(r["snapshot_year"])
            assets = float(r["consolidated_assets_sekm"])
            liq = float(r["refinancing_liquidity_sekm"])
            parents[(pg_id, yr)] = (assets, liq, _norm_reg(r["region_code"]))

    mat_by_pg = defaultdict(lambda: np.zeros(8, dtype=float))
    mat_raw = 0
    with open(os.path.join(target_dir, WD.FILES["cre_maturity_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            mat_raw += 1
            pg_id = r["parent_group_id"].strip()
            yr = int(r["snapshot_year"])
            dq = int(r["forward_quarter_idx"])
            mat_by_pg[(pg_id, yr)][dq - 1] += float(r["maturity_amount_sekm"])

    seen_h = {}
    raw_h = 0
    parent_spv_counts = defaultdict(int)
    with open(os.path.join(target_dir, WD.FILES["cre_hist_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            raw_h += 1
            sid = r["spv_id"].strip()
            pg_id = r["parent_group_id"].strip()
            reg = _norm_reg(r["region_code"])
            yr = int(r["snapshot_year"])
            ltv = float(r["ltv_z"])
            dscr = float(r["dscr_z"])
            own_mat = int(r["own_spv_maturing_12m"])
            y = int(r["default_next_12m"])
            val = (pg_id, reg, yr, ltv, dscr, own_mat, y)
            if sid in seen_h:
                assert seen_h[sid] == val, f"Conflicting CRE hist duplicate {sid}"
                continue
            seen_h[sid] = val
            parent_spv_counts[(pg_id, yr)] += 1

    h_items = sorted(seen_h.items(), key=lambda kv: kv[0])
    h_reg, h_yr, h_ltv, h_dscr, h_om, h_mr, h_cr, h_y = [], [], [], [], [], [], [], []
    for _, (pg_id, reg, yr, ltv, dscr, own_mat, y) in h_items:
        assets, liq, _ = parents[(pg_id, yr)]
        h_reg.append(REG_TO_IDX[reg])
        h_yr.append(yr)
        h_ltv.append(ltv)
        h_dscr.append(dscr)
        h_om.append(own_mat)
        h_mr.append(mat_by_pg[(pg_id, yr)] / assets)
        h_cr.append(liq / assets)
        h_y.append(y)

    b_items = []
    with open(os.path.join(target_dir, WD.FILES["cre_book26_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["performing_status"].strip().upper() != "PERFORMING":
                continue
            sid = r["spv_id"].strip()
            pg_id = r["parent_group_id"].strip()
            reg = _norm_reg(r["region_code"])
            yr = int(r["snapshot_year"])
            b_items.append((
                sid, pg_id, reg, yr,
                float(r["ltv_z"]), float(r["dscr_z"]), int(r["own_spv_maturing_2027"]),
            ))
            parent_spv_counts[(pg_id, yr)] += 1
    b_items.sort(key=lambda x: x[0])

    b_reg, b_yr, b_ltv, b_dscr, b_om, b_mr, b_cr = [], [], [], [], [], [], []
    for _, pg_id, reg, yr, ltv, dscr, own_mat in b_items:
        assets, liq, _ = parents[(pg_id, yr)]
        b_reg.append(REG_TO_IDX[reg])
        b_yr.append(2027)
        b_ltv.append(ltv)
        b_dscr.append(dscr)
        b_om.append(own_mat)
        b_mr.append(mat_by_pg[(pg_id, yr)] / assets)
        b_cr.append(liq / assets)

    w3 = {
        "hist": {
            "reg_idx": np.array(h_reg, dtype=int),
            "yr": np.array(h_yr, dtype=int),
            "ltv": np.array(h_ltv, dtype=float),
            "dscr": np.array(h_dscr, dtype=float),
            "own_mat": np.array(h_om, dtype=float),
            "mat_r": np.array(h_mr, dtype=float),
            "cap_r": np.array(h_cr, dtype=float),
            "y": np.array(h_y, dtype=int),
        },
        "book27": {
            "reg_idx": np.array(b_reg, dtype=int),
            "yr": np.array(b_yr, dtype=int),
            "ltv": np.array(b_ltv, dtype=float),
            "dscr": np.array(b_dscr, dtype=float),
            "own_mat": np.array(b_om, dtype=float),
            "mat_r": np.array(b_mr, dtype=float),
            "cap_r": np.array(b_cr, dtype=float),
        },
    }
    meta = {
        "cre_hist_raw": raw_h,
        "cre_hist_unique": len(seen_h),
        "cre_book26_rows": len(b_items),
        "cre_parents_rows": len(parents),
        "cre_maturity_rows": mat_raw,
        "cre_parent_spv_count_min": min(parent_spv_counts.values()),
        "cre_parent_spv_count_max": max(parent_spv_counts.values()),
        "cre_parent_spv_distinct_counts": len(set(parent_spv_counts.values())),
    }
    return w3, meta


def load_all(target_dir=WD.TARGET_DIR):
    policy = load_policy(target_dir)
    w1, m1 = load_wc(target_dir)
    w2, m2 = load_tl(target_dir)
    w3, m3 = load_cre(target_dir)
    meta = {}
    meta.update(m1)
    meta.update(m2)
    meta.update(m3)
    return policy, w1, w2, w3, meta


if __name__ == "__main__":
    pol, w1, w2, w3, meta = load_all()
    print("Reader loaded cleanly:", meta)
