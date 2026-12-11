#!/usr/bin/env python3
"""task34/generator/reader.py: Deterministic clean-archive reader for task34.
Reads ONLY files under target_dir (default: task34/target/), applies SKH-CRD-2027 Section 1.3-1.4
archive conformance (APPROVED_2027 superseding DRAFT_2026, REGIONAL_CROSSWALK mapping, mixed
date normalization, exact duplicate batch deduplication, performing-book scoping), and
reconstructs exact archive dictionaries (policy, w1, w2, w3, meta_counts) for results.py.
Never imports core.world_* streams.
"""
import csv
import os
import sys
from collections import defaultdict

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

GRADE_TO_IDX = {"G1": 0, "G2": 1, "G3": 2, "G4": 3}
TIER_TO_IDX = {"T1": 0, "T2": 1, "T3": 2}
REG_TO_IDX = {r: i for i, r in enumerate(WD.REGIONS)}


def parse_mixed_date(s):
    s = str(s).strip()
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return s
    if len(s) == 10 and s[2] == "/" and s[5] == "/":
        dd, mm, yyyy = s.split("/")
        return f"{yyyy}-{mm}-{dd}"
    raise ValueError(f"Unrecognized date format: {s!r}")


def _norm_reg(raw, xwalk):
    s = str(raw).strip()
    if s in xwalk:
        return xwalk[s]
    sl = s.lower()
    if sl in xwalk:
        return xwalk[sl]
    raise KeyError(f"Unmapped region token: {raw!r}")


def load_policy(target_dir=WD.TARGET_DIR):
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["params_xlsx"]), data_only=True)

    # Binding APPROVED_2027 sheet (DRAFT_2026 is superseded per SKH-CRD-2027 Sec 1.3)
    ws = wb["APPROVED_2027"]
    hdr = [c.value for c in ws[1]]
    margins = {}
    params = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hdr, row))
        if rec["policy_version"] == "APPROVED_2027" and rec["governance_status"] == "BINDING":
            reg = str(rec["region_code"]).strip()
            margins[reg] = float(rec["net_lending_margin_2027_bps"])
            params = {
                "w_wc": float(rec["wc_sleeve_weight"]),
                "w_tl": float(rec["tl_sleeve_weight"]),
                "w_cre": float(rec["cre_sleeve_weight"]),
                "lgd_wc": float(rec["wc_lgd"]),
                "lgd_tl": float(rec["tl_lgd"]),
                "lgd_cre": float(rec["cre_lgd"]),
                "hurdle_bps": float(rec["hurdle_net_spread_bps"]),
                "sleeve_sekm": float(rec["sleeve_allocation_sekm"]),
                "budget_sekm": float(rec["total_budget_sekm"]),
                "top_k": int(rec["top_k_funded_desks"]),
                "macro_2027": float(rec["macro_credit_stress_2027_baseline"]),
            }
    assert set(margins.keys()) == set(WD.REGIONS), f"Incomplete APPROVED_2027 margins: {margins}"

    # WC_EXPANSION_PLAN_2027
    ws_plan = wb["WC_EXPANSION_PLAN_2027"]
    hp = [c.value for c in ws_plan[1]]
    n27_by_cell = {}
    for row in ws_plan.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hp, row))
        if rec["policy_version"] == "APPROVED_2027":
            reg = str(rec["region_code"]).strip()
            ti = TIER_TO_IDX[str(rec["uc_tier"]).strip()]
            n27_by_cell[(reg, ti)] = int(rec["planned_2027_new_facilities"])
    assert len(n27_by_cell) == 21

    # REGIONAL_CROSSWALK
    ws_xw = wb["REGIONAL_CROSSWALK"]
    hx = [c.value for c in ws_xw[1]]
    xwalk = {}
    for row in ws_xw.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hx, row))
        canon = str(rec["canonical_region_code"]).strip()
        for col in ("canonical_region_code", "region_name", "legacy_branch_code", "core_system_alias", "desk_display_name"):
            tok = str(rec[col]).strip()
            xwalk[tok] = canon
            xwalk[tok.lower()] = canon

    return {
        "margins": margins,
        "params": params,
        "n27_by_cell": n27_by_cell,
        "xwalk": xwalk,
    }


def load_wc(target_dir, policy):
    xwalk = policy["xwalk"]
    n27_by_cell = policy["n27_by_cell"]

    # Macro index
    macro_by_yr = {}
    with open(os.path.join(target_dir, WD.FILES["macro_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["period_type"] in ("ANNUAL_ACTUAL", "POLICY_BASELINE"):
                macro_by_yr[int(r["calendar_year"])] = float(r["sme_credit_stress_index"])
    assert abs(macro_by_yr[2027] - policy["params"]["macro_2027"]) < 1e-9

    # Deposit universe stock
    uni_cell = {}
    with open(os.path.join(target_dir, WD.FILES["wc_universe_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            reg = _norm_reg(r["region_code"], xwalk)
            ti = TIER_TO_IDX[r["uc_tier"].strip()]
            uni_cell[(reg, ti)] = {
                "U": int(r["eligible_sme_count"]),
                "n_pre22": int(r["pre_2022_banked_count"]),
                "orig_22_26": int(r["originated_2022_2026_count"]),
                "n_rem_26": int(r["unbanked_dec2026_count"]),
            }
    assert len(uni_cell) == 21

    # Origination waves (dedup on facility_id, verify zero payload conflict)
    seen = {}
    raw_rows = 0
    with open(os.path.join(target_dir, WD.FILES["wc_waves_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            raw_rows += 1
            fid = r["facility_id"].strip()
            d_iso = parse_mixed_date(r["origination_date"])
            yr = int(r["performance_year"])
            reg = _norm_reg(r["region_code"], xwalk)
            ti = TIER_TO_IDX[r["uc_tier"].strip()]
            uc = float(r["uc_score_z"])
            eq = float(r["equity_ratio_z"])
            y = int(r["default_12m_ind"])
            payload = (d_iso, yr, reg, ti, uc, eq, y)
            if fid in seen:
                assert seen[fid] == payload, f"Conflicting WC duplicate for {fid}"
                continue
            seen[fid] = payload

    # Group by (reg, ti, yr), sort by (d_iso, fid) to reconstruct exact penetration sequence
    grouped = defaultdict(list)
    for fid, (d_iso, yr, reg, ti, uc, eq, y) in seen.items():
        grouped[(reg, ti, yr)].append((d_iso, fid, uc, eq, y))

    # Unbanked pool 2026Q4
    unb_grouped = defaultdict(list)
    unb_raw = 0
    with open(os.path.join(target_dir, WD.FILES["wc_unbanked_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            unb_raw += 1
            reg = _norm_reg(r["region_code"], xwalk)
            ti = TIER_TO_IDX[r["uc_tier"].strip()]
            unb_grouped[(reg, ti)].append((
                r["deposit_account_id"].strip(),
                float(r["uc_score_z"]),
                float(r["equity_ratio_z"]),
            ))

    chunks = {"reg_idx": [], "tier_idx": [], "yr": [], "uc": [], "eq": [], "q_firm": [], "q_wave": [], "y": [], "macro": []}
    cell_state = {}
    for ri, reg in enumerate(WD.REGIONS):
        for ti in range(3):
            u_info = uni_cell[(reg, ti)]
            u_cell = u_info["U"]
            cursor = u_info["n_pre22"]
            for yr in WD.WC_YEARS:
                items = sorted(grouped[(reg, ti, yr)], key=lambda x: (x[0], x[1]))
                n_w = len(items)
                q_lo = cursor / u_cell
                q_hi = (cursor + n_w) / u_cell
                idx_seq = np.arange(cursor, cursor + n_w)
                chunks["reg_idx"].append(np.full(n_w, ri, dtype=int))
                chunks["tier_idx"].append(np.full(n_w, ti, dtype=int))
                chunks["yr"].append(np.full(n_w, yr, dtype=int))
                chunks["uc"].append(np.array([x[2] for x in items], dtype=float))
                chunks["eq"].append(np.array([x[3] for x in items], dtype=float))
                chunks["q_firm"].append((idx_seq + 0.5) / u_cell)
                chunks["q_wave"].append(np.full(n_w, 0.5 * (q_lo + q_hi), dtype=float))
                chunks["y"].append(np.array([x[4] for x in items], dtype=int))
                chunks["macro"].append(np.full(n_w, macro_by_yr[yr], dtype=float))
                cursor += n_w

            assert cursor - u_info["n_pre22"] == u_info["orig_22_26"]
            assert u_cell - cursor == u_info["n_rem_26"]

            unb_items = sorted(unb_grouped[(reg, ti)], key=lambda x: x[0])
            assert len(unb_items) == u_info["n_rem_26"]
            n_27 = n27_by_cell[(reg, ti)]
            cell_state[(reg, ti)] = {
                "U": u_cell,
                "n_pre22": u_info["n_pre22"],
                "n_orig_26": cursor,
                "n_rem_26": u_info["n_rem_26"],
                "n_27": n_27,
                "q_lo": cursor / u_cell,
                "q_hi": (cursor + n_27) / u_cell,
                "uc_rem": np.array([x[1] for x in unb_items], dtype=float),
                "eq_rem": np.array([x[2] for x in unb_items], dtype=float),
            }

    w1 = {k: np.concatenate(v) for k, v in chunks.items()}
    w1["cell_state"] = cell_state
    w1["macro_by_yr"] = macro_by_yr
    meta = {
        "wc_waves_raw": raw_rows,
        "wc_waves_unique": len(seen),
        "wc_unbanked_rows": unb_raw,
        "wc_total_n27": sum(n27_by_cell.values()),
    }
    return w1, meta


def load_tl(target_dir, policy):
    xwalk = policy["xwalk"]
    hist_counts = {(yr, reg): np.zeros(256, dtype=int) for yr in (2022, 2023, 2024, 2025) for reg in WD.REGIONS}
    hist_defs = {(yr, reg): np.zeros(256, dtype=int) for yr in (2022, 2023, 2024, 2025) for reg in WD.REGIONS}

    seen_h = {}
    raw_h = 0
    with open(os.path.join(target_dir, WD.FILES["tl_hist_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            raw_h += 1
            lid = r["loan_id"].strip()
            yr = int(r["cohort_year"])
            reg = _norm_reg(r["region_code"], xwalk)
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
            reg = _norm_reg(r["region_code"], xwalk)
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


def load_cre(target_dir, policy):
    xwalk = policy["xwalk"]

    parents = {}
    with open(os.path.join(target_dir, WD.FILES["cre_parents_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            pg_id = r["parent_group_id"].strip()
            yr = int(r["snapshot_year"])
            assets = float(r["consolidated_assets_sekm"])
            liq = float(r["refinancing_liquidity_sekm"])
            parents[(pg_id, yr)] = (assets, liq, _norm_reg(r["region_code"], xwalk))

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
            reg = _norm_reg(r["region_code"], xwalk)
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

    # Sort deterministically by spv_id so optimizer starts from identical row ordering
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
            reg = _norm_reg(r["region_code"], xwalk)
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
    w1, m1 = load_wc(target_dir, policy)
    w2, m2 = load_tl(target_dir, policy)
    w3, m3 = load_cre(target_dir, policy)
    meta = {}
    meta.update(m1)
    meta.update(m2)
    meta.update(m3)
    return policy, w1, w2, w3, meta


if __name__ == "__main__":
    pol, w1, w2, w3, meta = load_all()
    print("Reader loaded cleanly:", meta)
