#!/usr/bin/env python3
"""Blind end-to-end analytical solver reading ONLY ag_task12/target/ CSVs and XLSXs.

Zero imports of core.py true simulation parameters or synthetic data generators.
Only imports pure statistical estimator routines from core.py and runs them strictly
on the parsed, deduplicated, crosswalked operational files from target/.
"""
import csv
import datetime as dt
import itertools
import math
import os
import sys

import numpy as np
import openpyxl
from scipy import special

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import core  # noqa: E402

AS_OF_DATE = dt.date(2026, 12, 31)
BOOKS = list(core.BOOKS)
BOOK_IDX = {b: i for i, b in enumerate(BOOKS)}


def _read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_target_data(target_dir, dedup=True):
    """Parse, crosswalk, and optionally deduplicate all 13 usable operational files."""
    # 1. Crosswalk
    cw_rows = _read_csv(os.path.join(target_dir, "regional_book_crosswalk.csv"))
    legacy_to_canon = {r["legacy_book_code"]: r["canonical_book_code"] for r in cw_rows}
    book_names = {r["canonical_book_code"]: r["book_name"] for r in cw_rows}
    book_regions = {r["canonical_book_code"]: r["nz_region"] for r in cw_rows}

    def canon(code):
        return legacy_to_canon.get(code, code)

    # 2. Proposals (filter BINDING_2027)
    wb_p = openpyxl.load_workbook(os.path.join(target_dir, "expansion_proposals_2027.xlsx"), data_only=True)
    ws_p = wb_p["Binding_2027_Proposals"]
    p_hdr = [ws_p.cell(4, c).value for c in range(1, 10)]
    proposals = {}
    drafts_dropped = 0
    budget_nzd_m = None
    for ri in range(5, ws_p.max_row + 1):
        vals = [ws_p.cell(ri, c).value for c in range(1, 10)]
        if not vals[0]:
            continue
        rec = dict(zip(p_hdr, vals))
        if rec["schedule_status"] == "BINDING_2027":
            bk = rec["book_code"]
            proposals[bk] = {
                "proposal_id": rec["proposal_id"],
                "book_name": rec["book_name"],
                "nz_region": rec["nz_region"],
                "allocation_nzd_m": float(rec["allocation_nzd_m"]),
                "pre_ecl_margin_pct": float(rec["pre_ecl_margin_pct"]),
                "offer_spread_2027_bps": float(rec["offer_spread_2027_bps"]),
            }
            budget_nzd_m = float(rec["allocation_nzd_m"])
        else:
            drafts_dropped += 1

    # 3. RBNZ sector wholesale benchmarks (2021-2026)
    bm_rows = _read_csv(os.path.join(target_dir, "rbnz_sector_wholesale_benchmarks_2021_2026.csv"))
    bm_lookup = {}
    for r in bm_rows:
        bm_lookup[(r["year_month"], r["book_code"])] = float(r["wholesale_benchmark_pct"])

    # 4. Step 1 matured offers (2021-2025; 12m outcomes mature by 2026-12-31)
    s1_raw = _read_csv(os.path.join(target_dir, "sme_credit_offer_outcomes_2021_2025.csv"))
    seen_off = set()
    s1_clean = []
    s1_dups = 0
    s1_legacy = 0
    for r in s1_raw:
        if dedup:
            if r["offer_id"] in seen_off:
                s1_dups += 1
                continue
            seen_off.add(r["offer_id"])
        if r["book_code"] in legacy_to_canon:
            s1_legacy += 1
        s1_clean.append(r)

    n1 = len(s1_clean)
    s1_book = np.empty(n1, dtype=int)
    s1_month = np.empty(n1, dtype=int)
    s1_year = np.empty(n1, dtype=int)
    s1_score = np.empty(n1, dtype=float)
    s1_lev = np.empty(n1, dtype=float)
    s1_mkt = np.empty(n1, dtype=float)
    s1_off = np.empty(n1, dtype=float)
    s1_spread = np.empty(n1, dtype=float)
    s1_acc = np.empty(n1, dtype=int)
    s1_dft = np.empty(n1, dtype=int)

    for i, r in enumerate(s1_clean):
        bk = canon(r["book_code"])
        odate = r["offer_date"]
        yr = int(odate[:4])
        mo = int(odate[5:7])
        ym = odate[:7]
        sc = float(r["bureau_score"])
        lv = float(r["debt_ebitda"])
        off_r = float(r["offered_rate_pct"])
        mkt_r = bm_lookup[(ym, bk)]
        risk_add = 0.85 * max(0.0, (700.0 - sc) / 100.0)
        sp_bps = 100.0 * (off_r - mkt_r - risk_add)

        m_idx = (yr - 2021) * 12 + (mo - 1)
        s1_book[i] = BOOK_IDX[bk]
        s1_month[i] = m_idx
        s1_year[i] = 2022 + m_idx // 12  # aligns 5 matured cohorts (2021-2025) to core.py's 3y/2y split
        s1_score[i] = sc
        s1_lev[i] = lv
        s1_mkt[i] = mkt_r
        s1_off[i] = off_r
        s1_spread[i] = sp_bps
        s1_acc[i] = 1 if r["offer_status"] == "ACCEPTED" else 0
        s1_dft[i] = 1 if r["bureau_12m_outcome"] == "DEFAULT" else 0

    s1_data = {
        "book": s1_book, "month": s1_month, "year": s1_year,
        "score": s1_score, "dscr_lev": s1_lev, "spread_bps": s1_spread,
        "mkt_rate": s1_mkt, "offered_rate": s1_off,
        "accepted": s1_acc, "default": s1_dft,
    }

    # 5. Step 1 2027 applicant roster
    t1_rows = _read_csv(os.path.join(target_dir, "target_cohort_applicants_2027.csv"))
    s1_2027 = {}
    for bk in BOOKS:
        sub = [r for r in t1_rows if r["book_code"] == bk]
        s1_2027[bk] = {
            "score": np.array([float(r["bureau_score"]) for r in sub], dtype=float),
            "dscr_lev": np.array([float(r["debt_ebitda"]) for r in sub], dtype=float),
            "spread_bps": np.full(len(sub), proposals[bk]["offer_spread_2027_bps"], dtype=float),
            "book_idx": BOOK_IDX[bk],
        }

    # 6. Step 2 primary overdraft + linked sub-facility drawdowns
    od_raw = _read_csv(os.path.join(target_dir, "primary_overdraft_drawdowns_2022_2026.csv"))
    seen_od = set()
    od_clean = []
    od_dups = 0
    od_legacy = 0
    for r in od_raw:
        if dedup:
            if r["drawdown_record_id"] in seen_od:
                od_dups += 1
                continue
            seen_od.add(r["drawdown_record_id"])
        if r["book_code"] in legacy_to_canon:
            od_legacy += 1
        od_clean.append(r)

    sub_raw = _read_csv(os.path.join(target_dir, "linked_subfacility_drawdowns_2022_2026.csv"))
    sub_by_ob = {r["obligor_id"]: r for r in sub_raw}

    n2 = len(od_clean)
    s2_book = np.empty(n2, dtype=int)
    s2_year = np.empty(n2, dtype=int)
    s2_u0 = np.empty(n2, dtype=float)
    s2_rsub = np.empty(n2, dtype=float)
    s2_lod = np.empty(n2, dtype=float)
    s2_od_r = np.empty(n2, dtype=float)
    s2_anc_r = np.empty(n2, dtype=float)

    for i, r in enumerate(od_clean):
        bk = canon(r["book_code"])
        ob = r["obligor_id"]
        sr = sub_by_ob[ob]
        lod = float(r["primary_limit_nzd_k"])
        od_dr = float(r["primary_drawn_at_default_nzd_k"])
        sub_lim = float(sr["subfacility_limit_nzd_k"])
        sub_dr = float(sr["subfacility_drawn_at_default_nzd_k"])

        s2_book[i] = BOOK_IDX[bk]
        s2_year[i] = int(r["default_date"][:4])
        s2_u0[i] = float(r["baseline_util_12m"])
        s2_lod[i] = lod
        s2_rsub[i] = sub_lim / lod
        s2_od_r[i] = od_dr / lod
        s2_anc_r[i] = sub_dr / lod

    s2_data = {
        "book": s2_book, "year": s2_year, "u0": s2_u0, "rsub": s2_rsub,
        "lod_k": s2_lod, "od_ratio": s2_od_r, "anc_ratio": s2_anc_r,
        "ead_mult_pct": 100.0 * (s2_od_r + s2_anc_r),
    }

    # 7. Step 2 2027 facility profile roster
    t2_rows = _read_csv(os.path.join(target_dir, "target_cohort_facility_profile_2027.csv"))
    s2_2027 = {}
    for bk in BOOKS:
        sub = [r for r in t2_rows if r["book_code"] == bk]
        lod = np.array([float(r["primary_limit_nzd_k"]) for r in sub], dtype=float)
        sub_lim = np.array([float(r["subfacility_limit_nzd_k"]) for r in sub], dtype=float)
        s2_2027[bk] = {
            "u0": np.array([float(r["baseline_util_12m"]) for r in sub], dtype=float),
            "rsub": sub_lim / lod,
            "lod_k": lod,
            "book_idx": BOOK_IDX[bk],
        }

    # 8. Step 3 workout resolutions (2020-2026)
    wk_raw = _read_csv(os.path.join(target_dir, "sme_workout_resolutions_2020_2026.csv"))
    ev_map = {"IN_WORKOUT": 0, "CURED": 1, "RECEIVERSHIP_LIQ": 2, "CROWN_BUYOUT": 3}
    n3 = len(wk_raw)
    s3_book = np.empty(n3, dtype=int)
    s3_def_m = np.empty(n3, dtype=float)
    s3_def_y = np.empty(n3, dtype=int)
    s3_time = np.empty(n3, dtype=float)
    s3_ev = np.empty(n3, dtype=int)
    s3_lgd = np.full(n3, np.nan, dtype=float)
    s3_ead = np.empty(n3, dtype=float)
    s3_legacy = 0
    epoch_s3 = dt.date(2020, 1, 1)

    for i, r in enumerate(wk_raw):
        if r["book_code"] in legacy_to_canon:
            s3_legacy += 1
        bk = canon(r["book_code"])
        dd = dt.date.fromisoformat(r["default_date"])
        ev = ev_map[r["status"]]
        s3_book[i] = BOOK_IDX[bk]
        s3_def_m[i] = (dd - epoch_s3).days / 30.4375
        s3_def_y[i] = dd.year
        s3_ev[i] = ev
        s3_ead[i] = float(r["ead_nzd_k"])
        if ev == 0:
            s3_time[i] = min(36.0, max(0.05, (AS_OF_DATE - dd).days / 30.4375))
        else:
            rd = dt.date.fromisoformat(r["resolution_date"])
            s3_time[i] = max(0.05, (rd - dd).days / 30.4375)
            s3_lgd[i] = float(r["realized_lgd_pct"])

    s3_data = {
        "book": s3_book, "def_month": s3_def_m, "def_year": s3_def_y,
        "time_m": s3_time, "event": s3_ev, "lgd_pct": s3_lgd, "ead_k": s3_ead,
    }

    # 9. Historical control workbook cross-check
    wb_h = openpyxl.load_workbook(os.path.join(target_dir, "historical_book_credit_summary_2020_2026.xlsx"), data_only=True)
    ws_h = wb_h["Book_Historical_Controls"]
    max_ctrl_diff = 0.0
    for ri in range(5, 11):
        bk = ws_h.cell(ri, 1).value
        bi = BOOK_IDX[bk]
        m1 = s1_book == bi
        m1_tk = m1 & (s1_acc == 1)
        m2 = s2_book == bi
        m3_nb = (s3_book == bi) & ((s3_ev == 1) | (s3_ev == 2))
        diffs = [
            abs(int(ws_h.cell(ri, 3).value) - int(m1.sum())),
            abs(float(ws_h.cell(ri, 6).value) - 100.0 * float(s1_dft[m1_tk].mean())),
            abs(float(ws_h.cell(ri, 9).value) - float(s2_data["ead_mult_pct"][m2].mean())),
            abs(float(ws_h.cell(ri, 11).value) - float(np.sum(s3_lgd[m3_nb] * s3_ead[m3_nb]) / np.sum(s3_ead[m3_nb]))),
        ]
        max_ctrl_diff = max(max_ctrl_diff, max(diffs))

    controls = {
        "active_books": len(proposals),
        "budget_nzd_m": budget_nzd_m,
        "drafts_dropped": drafts_dropped,
        "s1_raw_rows": len(s1_raw),
        "s1_clean_rows": len(s1_clean),
        "s1_dups_dropped": s1_dups,
        "s1_legacy_mapped": s1_legacy,
        "s1_takers": int(s1_acc.sum()),
        "s1_target_applicants": len(t1_rows),
        "s2_raw_rows": len(od_raw),
        "s2_clean_obligors": len(od_clean),
        "s2_dups_dropped": od_dups,
        "s2_legacy_mapped": od_legacy,
        "s2_target_accounts": len(t2_rows),
        "s3_workouts": len(wk_raw),
        "s3_legacy_mapped": s3_legacy,
        "s3_cured": int((s3_ev == 1).sum()),
        "s3_liq": int((s3_ev == 2).sum()),
        "s3_buyout": int((s3_ev == 3).sum()),
        "s3_open": int((s3_ev == 0).sum()),
        "max_ctrl_diff": max_ctrl_diff,
    }

    return {
        "proposals": proposals, "book_names": book_names, "book_regions": book_regions,
        "s1_data": s1_data, "s1_2027": s1_2027,
        "s2_data": s2_data, "s2_2027": s2_2027,
        "s3_data": s3_data, "controls": controls,
    }


def _combine(proposals, s1_pd, s2_ead, s3_lgd):
    out = {}
    for bk in BOOKS:
        p = proposals[bk]
        ecl = s1_pd[bk] * (s2_ead[bk] / 100.0) * (s3_lgd[bk] / 100.0)
        out[bk] = p["allocation_nzd_m"] * (p["pre_ecl_margin_pct"] - ecl) / 100.0
    return out


def _band_from_variants(g_val, v_vals, floor_frac=0.03):
    lo = min(v_vals + [g_val])
    hi = max(v_vals + [g_val])
    w = hi - lo
    blo = min(g_val - 1.5 * (g_val - (lo - 0.25 * w)), g_val * (1.0 - floor_frac))
    bhi = max(g_val + 1.5 * ((hi + 0.25 * w) - g_val), g_val * (1.0 + floor_frac))
    return [round(float(blo), 2), round(float(bhi), 2)]


def solve_all(target_dir=None, dedup=True):
    target_dir = target_dir or os.path.join(TASK_DIR, "target")
    data = load_target_data(target_dir, dedup=dedup)
    props = data["proposals"]

    r1 = core.run_step1(data["s1_data"], data["s1_2027"])
    r2 = core.run_step2(data["s2_data"], data["s2_2027"])
    r3 = core.run_step3(data["s3_data"])

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    gold_net = _combine(props, g1, g2, g3)
    ranked = sorted(BOOKS, key=lambda b: -gold_net[b])
    winner = ranked[0]

    # Extract fitted structural parameters blindly from target/ data
    bp_params, _ = core._fit_biprobit(data["s1_data"])
    s1_rho_hat = float(0.96 * math.tanh(bp_params[-1]))
    s1_alpha_s_hat = float(bp_params[1])

    s2_params, _ = core._fit_s2_structural(
        data["s2_data"]["u0"], data["s2_data"]["rsub"],
        data["s2_data"]["od_ratio"], data["s2_data"]["anc_ratio"], n_gh=9,
    )
    s2_fitted = {
        "cap1": float(s2_params[0]),
        "tau": float(s2_params[1]),
        "mu_z": float(s2_params[2]),
        "sd_z": float(math.exp(s2_params[3])),
        "base_c2": float(s2_params[4]),
        "kappa": float(s2_params[5]),
        "cap2": float(s2_params[6]),
    }

    s3_sev = {
        "lgd_cure_mean": float(np.nanmean(data["s3_data"]["lgd_pct"][data["s3_data"]["event"] == 1])),
        "lgd_liq_mean": float(np.nanmean(data["s3_data"]["lgd_pct"][data["s3_data"]["event"] == 2])),
        "lgd_buyout_mean": float(np.nanmean(data["s3_data"]["lgd_pct"][data["s3_data"]["event"] == 3])),
    }
    s3_book_params = {}
    for bi, bk in enumerate(BOOKS):
        m = data["s3_data"]["book"] == bi
        t_b = data["s3_data"]["time_m"][m]
        ev_b = data["s3_data"]["event"][m]
        k1, l1 = core._fit_weibull_cs(t_b, ev_b == 1)
        k2, l2 = core._fit_weibull_cs(t_b, ev_b == 2)
        p1_nb, p2_nb = core._integrate_cs_weibull(k1, l1, k2, l2, H=36.0)
        p_open = float(math.exp(-((36.0 / l1) ** k1 + (36.0 / l2) ** k2)))
        s3_book_params[bk] = {
            "k1": float(k1), "lam1": float(l1), "k2": float(k2), "lam2": float(l2),
            "p_cure_post": float(p1_nb), "p_liq_post": float(p2_nb), "p_open_post": float(p_open),
            "p_cure_post_pct": round(100.0 * float(p1_nb), 1),
            "p_liq_post_pct": round(100.0 * float(p2_nb), 1),
            "hist_buyout_share_pct": float(100.0 * np.mean(ev_b == 3)),
        }

    # Full 14x14x14 = 2,744 Cartesian battery
    v1_names = list(r1["variants"].keys())
    v2_names = list(r2["variants"].keys())
    v3_names = list(r3["variants"].keys())
    cart_flips = 0
    cart_min_gap = 1e9
    for n1, n2, n3 in itertools.product(v1_names, v2_names, v3_names):
        net_c = _combine(props, r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        rk = sorted(BOOKS, key=lambda b: -net_c[b])
        if rk[0] != winner:
            cart_flips += 1
        cart_min_gap = min(cart_min_gap, net_c[rk[0]] - net_c[rk[1]])

    # Bands per book across the 14 variants of each step (+3% floor)
    s1_bands = {bk: _band_from_variants(g1[bk], [v[bk] for v in r1["variants"].values()]) for bk in BOOKS}
    s2_bands = {bk: _band_from_variants(g2[bk], [v[bk] for v in r2["variants"].values()]) for bk in BOOKS}
    s3_bands = {bk: _band_from_variants(g3[bk], [v[bk] for v in r3["variants"].values()]) for bk in BOOKS}

    # Combined routes & lattice
    h1, h2, h3 = r1["rigorous"], r2["rigorous"], r3["rigorous"]
    routes = {
        "golden": {"s1": g1, "s2": g2, "s3": g3, "net": gold_net, "winner": winner},
        "direct": {"s1": r1["direct"], "s2": r2["direct"], "s3": r3["direct"],
                   "net": _combine(props, r1["direct"], r2["direct"], r3["direct"])},
        "rigorous": {"s1": h1, "s2": h2, "s3": h3, "net": _combine(props, h1, h2, h3)},
        "cutoff": {"s1": r1["cutoff"], "s2": r2["cutoff"], "s3": r3["cutoff"],
                   "net": _combine(props, r1["cutoff"], r2["cutoff"], r3["cutoff"])},
        "cutoff_s2_only": {"s1": g1, "s2": r2["cutoff"], "s3": g3,
                           "net": _combine(props, g1, r2["cutoff"], g3)},
        "generous": {"s1": r1["over"], "s2": r2["over"], "s3": r3["over"],
                     "net": _combine(props, r1["over"], r2["over"], r3["over"])},
        "hedge": {
            "s1": {bk: 0.75 * r1["direct"][bk] + 0.25 * g1[bk] for bk in BOOKS},
            "s2": {bk: 0.75 * r2["direct"][bk] + 0.25 * g2[bk] for bk in BOOKS},
            "s3": {bk: 0.75 * r3["direct"][bk] + 0.25 * g3[bk] for bk in BOOKS},
        },
        "ofs_S1": {"s1": r1["ofs"], "s2": g2, "s3": g3, "net": _combine(props, r1["ofs"], g2, g3)},
        "ofs_S2": {"s1": g1, "s2": r2["ofs"], "s3": g3, "net": _combine(props, g1, r2["ofs"], g3)},
        "ofs_S3": {"s1": g1, "s2": g2, "s3": r3["ofs"], "net": _combine(props, g1, g2, r3["ofs"])},
        "over_S1": {"s1": r1["over"], "s2": g2, "s3": g3, "net": _combine(props, r1["over"], g2, g3)},
        "over_S2": {"s1": g1, "s2": r2["over"], "s3": g3, "net": _combine(props, g1, r2["over"], g3)},
        "over_S3": {"s1": g1, "s2": g2, "s3": r3["over"], "net": _combine(props, g1, g2, r3["over"])},
    }
    routes["hedge"]["net"] = _combine(props, routes["hedge"]["s1"], routes["hedge"]["s2"], routes["hedge"]["s3"])
    for rk_name, rv in routes.items():
        rv["winner"] = max(BOOKS, key=lambda b: rv["net"][b])

    lattice = {
        "S1": _combine(props, h1, g2, g3),
        "S2": _combine(props, g1, h2, g3),
        "S3": _combine(props, g1, g2, h3),
        "S1+S2": _combine(props, h1, h2, g3),
        "S1+S3": _combine(props, h1, g2, h3),
        "S2+S3": _combine(props, g1, h2, h3),
        "S1+S2+S3": _combine(props, h1, h2, h3),
    }

    # +/-10% single-stream perturbations on golden
    perturbations = {}
    for pname, m1, m2, m3 in [
        ("S1_plus_10pct", 1.10, 1.0, 1.0),
        ("S1_minus_10pct", 0.90, 1.0, 1.0),
        ("S2_plus_10pct", 1.0, 1.10, 1.0),
        ("S2_minus_10pct", 1.0, 0.90, 1.0),
        ("S3_plus_10pct", 1.0, 1.0, 1.10),
        ("S3_minus_10pct", 1.0, 1.0, 0.90),
    ]:
        p_net = _combine(
            props,
            {bk: g1[bk] * m1 for bk in BOOKS},
            {bk: g2[bk] * m2 for bk in BOOKS},
            {bk: g3[bk] * m3 for bk in BOOKS},
        )
        p_win = max(BOOKS, key=lambda b: p_net[b])
        perturbations[pname] = {"winner": p_win, "flipped": p_win != winner, "waik_net": p_net["WAIK-DAIRY"]}

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    def comp_ratio(k):
        return float((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0)

    falsification = {
        "f1": f1, "f2": f2, "f3": f3,
        "composite": {k: comp_ratio(k) for k in ("golden", "direct", "rigorous", "ofs", "over")},
    }

    return {
        "data": data, "ranked": ranked, "winner": winner,
        "r1": r1, "r2": r2, "r3": r3,
        "s1_gold": g1, "s2_gold": g2, "s3_gold": g3,
        "s1_bands": s1_bands, "s2_bands": s2_bands, "s3_bands": s3_bands,
        "gold_net": gold_net, "routes": routes, "lattice": lattice,
        "cart_n": len(v1_names) * len(v2_names) * len(v3_names),
        "cart_flips": cart_flips, "cart_min_gap": cart_min_gap,
        "perturbations": perturbations, "falsification": falsification,
        "fitted_params": {
            "s1": {"rho": s1_rho_hat, "alpha_s": s1_alpha_s_hat},
            "s2": s2_fitted,
            "s3_sev": s3_sev,
            "s3_books": s3_book_params,
        },
    }


if __name__ == "__main__":
    res = solve_all()
    print(f"Blind solver winner: {res['winner']} (NZD {res['gold_net'][res['winner']]:.3f}M), "
          f"#2 {res['ranked'][1]} (NZD {res['gold_net'][res['ranked'][1]]:.3f}M), "
          f"cart_flips={res['cart_flips']}/{res['cart_n']}, min_gap={res['cart_min_gap']:.3f}M")
