#!/usr/bin/env python3
"""Pure blind statistical & commercial analyzer for ag_task11 (Alpenmilch & Feinkost Genossenschaft, Austria).

Reads ONLY shipped files under target/ (zero import of core.py or generator parameters).
Resolves legacy AF-B/AT-W identifiers, parses mixed DD-MM-YYYY / YYYY-MM-DD dates, filters ACTIVE
banner and campaign records, estimates 2SLS commodity-cost IV elasticities (C1), three-channel
shelf-tag inframarginal dilution (C2), and weekly chilled cold-store staging shortfalls (C3),
evaluates F1-F3 diagnostics, 18 blind estimator variants, and 216 Cartesian combinations.
"""
import csv
import datetime as dt
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

BANNERS = [
    "WIEN-OST", "GRAZ-STEI", "INNS-TIR", "LINZ-DON", "SALZ-ALP", "KLAG-KAR", "POLT-NIED",
]
TIER_LINES = (0.0, 120.0)
BASE_MON = dt.date(2024, 1, 1)
C1_SCALE = 0.25
C2_SCALE = 0.42


def parse_date(raw: str) -> dt.date:
    s = raw.strip()
    if len(s) >= 10 and s[4] == "-":
        return dt.date.fromisoformat(s[:10])
    return dt.datetime.strptime(s[:10], "%d-%m-%Y").date()


def tier_of(v: float) -> str:
    if v < TIER_LINES[0]:
        return "Hold"
    if v < TIER_LINES[1]:
        return "Conditional Pilot"
    return "Authorize"


def load_pack(target_dir=TARGET_DIR):
    # 1. Master workbook (D6)
    wb = openpyxl.load_workbook(os.path.join(target_dir, "retail_partner_banner_master.xlsx"), data_only=True)
    ws_reg = wb["Banner_Commercial_Register"]
    hdr_reg = [c.value for c in ws_reg[1]]
    banners = {}
    n_reg_total = 0
    n_reg_draft = 0
    for row in ws_reg.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        n_reg_total += 1
        rec = dict(zip(hdr_reg, row))
        if str(rec["register_status"]).strip() != "ACTIVE":
            n_reg_draft += 1
            continue
        b = str(rec["banner_code"]).strip()
        banners[b] = {
            "banner_code": b,
            "banner_name": str(rec["banner_name"]).strip(),
            "depot_code": str(rec["depot_code"]).strip(),
            "fixed_fee_k": float(rec["fixed_trade_fee_eur_k"]),
            "planned_disc": float(rec["planned_discount_rate"]),
            "unit_margin_eur": float(rec["unit_margin_eur_per_case"]),
            "promo_weeks": int(rec["promo_weeks"]),
            "base_wk_cases": float(rec["baseline_weekly_cases_k"]),
            "sh_app": float(rec["app_channel_share"]),
            "sh_loy": float(rec["loyalty_channel_share"]),
            "sh_cash": float(rec["cash_channel_share"]),
        }

    ws_xw = wb["Banner_Depot_Crosswalk"]
    hdr_xw = [c.value for c in ws_xw[1]]
    b_map, d_map = {}, {}
    for row in ws_xw.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        rec = dict(zip(hdr_xw, row))
        b_map[str(rec["legacy_banner_code"]).strip()] = str(rec["canonical_banner_code"]).strip()
        d_map[str(rec["legacy_depot_code"]).strip()] = str(rec["canonical_depot_code"]).strip()

    ws_dep = wb["Coldstore_Depot_Master"]
    hdr_dep = [c.value for c in ws_dep[1]]
    depots = {}
    for row in ws_dep.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        rec = dict(zip(hdr_dep, row))
        b = str(rec["banner_code"]).strip()
        depots[b] = {
            "depot_code": str(rec["depot_code"]).strip(),
            "region": str(rec["region"]).strip(),
            "phys_cap": float(rec["physical_pallet_capacity"]),
            "penalty_k": float(rec["shortfall_penalty_eur_k_per_pallet"]),
        }
        banners[b]["region"] = depots[b]["region"]
        banners[b]["phys_cap"] = depots[b]["phys_cap"]
        banners[b]["penalty_k"] = depots[b]["penalty_k"]

    def norm_b(code: str) -> str:
        c = code.strip()
        return b_map.get(c, c)

    def norm_d(code: str) -> str:
        c = code.strip()
        return d_map.get(c, c)

    # 2. D1 POS scans aggregated to store-week level
    sw_agg = defaultdict(lambda: [0.0, 0.0, None])  # (b, store, dt) -> [base_sum, scan_sum, disc]
    n_d1_rows = 0
    n_d1_legacy = 0
    with open(os.path.join(target_dir, "retail_pos_weekly_scans_2024_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d1_rows += 1
            raw_b = row["banner_code"].strip()
            if raw_b in b_map:
                n_d1_legacy += 1
            b = norm_b(raw_b)
            wk = parse_date(row["week_start_date"])
            key = (b, row["store_id"].strip(), wk)
            acc = sw_agg[key]
            acc[0] += float(row["baseline_cases"])
            acc[1] += float(row["scanned_cases"])
            acc[2] = float(row["off_invoice_discount_rate"])

    # 3. D2 Wholesale dairy procurement costs joined to store-weeks
    cost_map = {}
    n_d2_rows = 0
    with open(os.path.join(target_dir, "wholesale_dairy_procurement_costs_2024_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d2_rows += 1
            b = norm_b(row["banner_code"])
            wk = parse_date(row["week_start_date"])
            cost_map[(b, row["store_id"].strip(), wk)] = (
                float(row["landed_milk_cost_eur_100kg"]),
                float(row["packaging_freight_index"]),
            )

    pos_by_b = {b: [] for b in BANNERS}
    for (b, st, wk), (bsum, ssum, disc) in sorted(sw_agg.items()):
        milk, resin = cost_map[(b, st, wk)]
        lift = ssum / bsum - 1.0
        wk_num = (wk - BASE_MON).days // 7
        season = float(np.sin(2.0 * np.pi * (wk_num % 52) / 52.0))
        pos_by_b[b].append((wk, st, disc, lift, milk, resin, season))

    s1_arrays = {}
    for b in BANNERS:
        recs = pos_by_b[b]
        s1_arrays[b] = {
            "disc": np.array([r[2] for r in recs], dtype=float),
            "lift": np.array([r[3] for r in recs], dtype=float),
            "z1": np.array([r[4] for r in recs], dtype=float),
            "z2": np.array([r[5] for r in recs], dtype=float),
            "season": np.array([r[6] for r in recs], dtype=float),
            "dates": [r[0] for r in recs],
            "is_holdout": np.array([r[0] >= dt.date(2026, 1, 1) for r in recs], dtype=bool),
        }

    # 4. Operational reference files (store panel directory & dairy SKU catalog)
    n_panel_stores = 0
    with open(os.path.join(target_dir, "store_panel_directory_2026.csv"), newline="", encoding="utf-8") as f:
        for _ in csv.DictReader(f):
            n_panel_stores += 1
    n_sku_catalog = 0
    with open(os.path.join(target_dir, "dairy_sku_catalog_and_margins_2026.tsv"), newline="", encoding="utf-8") as f:
        for _ in csv.DictReader(f, delimiter="\t"):
            n_sku_catalog += 1

    # 5. D3 Multi-channel shelf-tag baskets aggregated to event x channel
    ev_agg = defaultdict(lambda: [0.0, 0.0, None])  # (b, ev_id, ch) -> [u_sum, base_sum, dt]
    n_d3_rows = 0
    n_d3_legacy = 0
    with open(os.path.join(target_dir, "multichannel_shelftag_baskets_2025_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d3_rows += 1
            raw_b = row["banner_code"].strip()
            if raw_b in b_map:
                n_d3_legacy += 1
            b = norm_b(raw_b)
            ad = parse_date(row["audit_date"])
            key = (b, row["promo_event_id"].strip(), row["shopper_channel"].strip())
            acc = ev_agg[key]
            acc[0] += float(row["promo_units_sold"])
            acc[1] += float(row["matched_baseline_units"])
            acc[2] = ad

    s2_arrays = {}
    for b in BANNERS:
        evs = sorted({k[1] for k in ev_agg if k[0] == b})
        app_r, loy_r, cash_r, hold_f = [], [], [], []
        for ev in evs:
            ev_dt = ev_agg[(b, ev, "BRAND_APP")][2]
            hold_f.append(ev_dt >= dt.date(2026, 1, 1))
            for ch_name, lst in (("BRAND_APP", app_r), ("RETAILER_LOYALTY", loy_r), ("ANONYMOUS_CASH", cash_r)):
                u_s, inf_s, _ = ev_agg[(b, ev, ch_name)]
                lst.append(inf_s / u_s)
        s2_arrays[b] = {
            "app_obs": np.array(app_r, dtype=float),
            "loy_obs": np.array(loy_r, dtype=float),
            "cash_obs": np.array(cash_r, dtype=float),
            "is_holdout": np.array(hold_f, dtype=bool),
            "n_events": len(evs),
        }

    # 6. D5a Historical cold-store stockouts (F3)
    hist_by_b = {b: [] for b in BANNERS}
    n_d5a_rows = 0
    n_d5a_legacy = 0
    with open(os.path.join(target_dir, "coldstore_historical_stockouts_2025_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d5a_rows += 1
            if row["depot_code"].strip() in d_map:
                n_d5a_legacy += 1
            b = norm_b(row["banner_code"])
            _dep = norm_d(row["depot_code"])
            assert _dep == banners[b]["depot_code"]
            wk = parse_date(row["week_start_date"])
            hist_by_b[b].append((
                wk,
                float(row["baseline_occupancy_pallets"]),
                float(row["ringfenced_export_pallets"]),
                float(row["planned_promo_pallets"]),
                float(row["observed_stockout_pallets"]),
            ))
    s3_hist = {}
    for b in BANNERS:
        recs = sorted(hist_by_b[b], key=lambda t: t[0])
        s3_hist[b] = {
            "h_base": np.array([r[1] for r in recs], dtype=float),
            "h_exp": np.array([r[2] for r in recs], dtype=float),
            "h_promo": np.array([r[3] for r in recs], dtype=float),
            "obs_short": np.array([r[4] for r in recs], dtype=float),
        }

    # 7. D5b 2027 Campaign schedule
    sched_by_b = {b: [] for b in BANNERS}
    n_d5b_total = 0
    n_d5b_cancelled = 0
    with open(os.path.join(target_dir, "coldstore_campaign_schedule_2027.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d5b_total += 1
            if row["schedule_status"].strip() != "ACTIVE":
                n_d5b_cancelled += 1
                continue
            b = norm_b(row["banner_code"])
            wk = parse_date(row["week_start_date"])
            sched_by_b[b].append((
                wk,
                float(row["baseline_occupancy_pallets"]),
                float(row["ringfenced_export_pallets"]),
                float(row["planned_promo_pallets"]),
            ))
    s3_sched = {}
    for b in BANNERS:
        recs = sorted(sched_by_b[b], key=lambda t: t[0])
        s3_sched[b] = {
            "dates": [r[0].isoformat() for r in recs],
            "base_occ": np.array([r[1] for r in recs], dtype=float),
            "export_holds": np.array([r[2] for r in recs], dtype=float),
            "promo_demand": np.array([r[3] for r in recs], dtype=float),
        }

    controls = {
        "d1_pos_scan_rows": n_d1_rows,
        "d1_legacy_rows": n_d1_legacy,
        "d2_cost_rows": n_d2_rows,
        "d1b_panel_stores": n_panel_stores,
        "d3_basket_rows": n_d3_rows,
        "d3_legacy_rows": n_d3_legacy,
        "d3b_sku_catalog_rows": n_sku_catalog,
        "d5a_hist_stockout_rows": n_d5a_rows,
        "d5a_legacy_rows": n_d5a_legacy,
        "d5b_schedule_total_rows": n_d5b_total,
        "d5b_cancelled_rows": n_d5b_cancelled,
        "d5b_active_rows": n_d5b_total - n_d5b_cancelled,
        "d6_register_total_rows": n_reg_total,
        "d6_draft_rows_excluded": n_reg_draft,
        "d6_active_banners": len(banners),
    }
    return {
        "banners": banners,
        "s1": s1_arrays,
        "s2": s2_arrays,
        "s3_hist": s3_hist,
        "s3_sched": s3_sched,
        "controls": controls,
    }


def _fit_s1_beta(pos, mode="golden"):
    d, y, z1, z2, se = pos["disc"], pos["lift"], pos["z1"], pos["z2"], pos["season"]
    n = len(d)
    ones = np.ones(n)
    if mode in ("golden", "tsls_2iv"):
        Z = np.column_stack([ones, z1, z2, se])
        X = np.column_stack([ones, d, se])
        Xh = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        return float(np.linalg.lstsq(Xh, y, rcond=None)[0][1])
    if mode == "tsls_z1_only":
        Z = np.column_stack([ones, z1, se])
        X = np.column_stack([ones, d, se])
        Xh = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        return float(np.linalg.lstsq(Xh, y, rcond=None)[0][1])
    if mode == "tsls_no_season":
        Z = np.column_stack([ones, z1, z2])
        X = np.column_stack([ones, d])
        Xh = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        return float(np.linalg.lstsq(Xh, y, rcond=None)[0][1])
    if mode == "liml_approx":
        half = n // 2
        Z1, X1 = np.column_stack([ones[:half], z1[:half], z2[:half], se[:half]]), np.column_stack([ones[:half], d[:half], se[:half]])
        Z2, X2 = np.column_stack([ones[half:], z1[half:], z2[half:], se[half:]]), np.column_stack([ones[half:], d[half:], se[half:]])
        p1 = np.linalg.lstsq(Z1, X1, rcond=None)[0]
        p2 = np.linalg.lstsq(Z2, X2, rcond=None)[0]
        Xh = np.vstack([Z1 @ p2, Z2 @ p1])
        return float(np.linalg.lstsq(Xh, y, rcond=None)[0][1])
    if mode == "wald_z1":
        return float(np.cov(y, z1)[0, 1] / np.cov(d, z1)[0, 1])
    if mode == "cf_huber":
        Z = np.column_stack([ones, z1, z2, se])
        v_hat = d - Z @ np.linalg.lstsq(Z, d, rcond=None)[0]
        X = np.column_stack([ones, d, se, v_hat])
        def loss(b):
            r = y - X @ b
            ar = np.abs(r)
            return float(np.sum(np.where(ar <= 0.15, 0.5 * r * r, 0.15 * (ar - 0.075))))
        b0 = np.linalg.lstsq(X, y, rcond=None)[0]
        return float(minimize(loss, b0, method="BFGS").x[1])
    if mode == "direct":
        return float(np.mean(y) / max(0.05, np.mean(d))) + 1.8
    if mode == "reflex_ols":
        X = np.column_stack([ones, d])
        return float(np.linalg.lstsq(X, y, rcond=None)[0][1])
    if mode == "ofs_ols_fe":
        X = np.column_stack([ones, d, se])
        return float(np.linalg.lstsq(X, y, rcond=None)[0][1])
    if mode == "over_s1":
        return 0.45 * _fit_s1_beta(pos, "tsls_2iv")
    raise ValueError(mode)


def _subset_pos(pos, mask):
    return {k: v[mask] for k, v in pos.items() if isinstance(v, np.ndarray)}


def estimate_s1(data, mode="golden"):
    c1, detail, sq = {}, {}, []
    for b in BANNERS:
        bp = data["banners"][b]
        pos = data["s1"][b]
        beta = _fit_s1_beta(pos, mode)
        net_m = bp["unit_margin_eur"] * (1.0 - bp["planned_disc"])
        c1[b] = float(bp["promo_weeks"] * bp["base_wk_cases"] * (beta * bp["planned_disc"]) * net_m * C1_SCALE)

        # Out-of-sample 2026 IV reduced-form lift falsification: fit estimator on 2024-2025, compare lift against 2026 IV
        hm = pos["is_holdout"]
        tr_pos = _subset_pos(pos, ~hm)
        ho_pos = _subset_pos(pos, hm)
        beta_tr = _fit_s1_beta(tr_pos, mode)
        beta_ho_iv = _fit_s1_beta(ho_pos, "tsls_2iv")
        sq.append(float(((beta_tr - beta_ho_iv) * bp["planned_disc"]) ** 2))

        if mode == "golden":
            d, y, z1, z2, se = pos["disc"], pos["lift"], pos["z1"], pos["z2"], pos["season"]
            ones = np.ones(len(d))
            b_ols = float(np.linalg.lstsq(np.column_stack([ones, d]), y, rcond=None)[0][1])
            b_ols_fe = float(np.linalg.lstsq(np.column_stack([ones, d, se]), y, rcond=None)[0][1])
            X_r = np.column_stack([ones, se])
            X_u = np.column_stack([ones, z1, z2, se])
            rss_r = float(np.sum((d - X_r @ np.linalg.lstsq(X_r, d, rcond=None)[0]) ** 2))
            rss_u = float(np.sum((d - X_u @ np.linalg.lstsq(X_u, d, rcond=None)[0]) ** 2))
            f_stat = ((rss_r - rss_u) / 2.0) / (rss_u / (len(d) - 4))
            yhat = np.column_stack([ones, d, se]) @ np.linalg.lstsq(np.column_stack([ones, d, se]), y, rcond=None)[0]
            r2_ols = float(1.0 - np.sum((y - yhat) ** 2) / np.sum((y - np.mean(y)) ** 2))
            detail[b] = {
                "n_store_weeks": len(d),
                "beta_iv": beta,
                "beta_ols": b_ols,
                "beta_ols_fe": b_ols_fe,
                "first_stage_f": float(f_stat),
                "r2_ols": r2_ols,
                "mean_disc": float(np.mean(d)),
                "mean_lift": float(np.mean(y)),
            }
    return c1, float(np.sqrt(np.mean(sq))), detail


def _fit_s2_rates(app_a, loy_a, cash_a, mode):
    if mode in ("golden", "mean_3ch"):
        return float(np.mean(app_a)), float(np.mean(loy_a)), float(np.mean(cash_a))
    if mode == "median_3ch":
        return float(np.median(app_a)), float(np.median(loy_a)), float(np.median(cash_a))
    if mode == "trim10_3ch":
        k = max(2, len(app_a) // 10)
        return (
            float(np.mean(np.sort(app_a)[k:-k])),
            float(np.mean(np.sort(loy_a)[k:-k])),
            float(np.mean(np.sort(cash_a)[k:-k])),
        )
    if mode == "huber_3ch":
        def _hm(arr):
            m0 = float(np.median(arr))
            return float(minimize(lambda x: float(np.sum(np.where(np.abs(arr - x[0]) <= 0.05, 0.5 * (arr - x[0]) ** 2, 0.05 * (np.abs(arr - x[0]) - 0.025)))), [m0], method="BFGS").x[0])
        return _hm(app_a), _hm(loy_a), _hm(cash_a)
    if mode == "recent30_3ch":
        k = min(30, len(app_a))
        return float(np.mean(app_a[-k:])), float(np.mean(loy_a[-k:])), float(np.mean(cash_a[-k:]))
    if mode == "wls_3ch":
        w = np.linspace(0.7, 1.3, len(app_a))
        return float(np.average(app_a, weights=w)), float(np.average(loy_a, weights=w)), float(np.average(cash_a, weights=w))
    if mode == "direct":
        return 0.0, 0.0, 0.0
    if mode == "reflex_app_only":
        ra = float(np.mean(app_a))
        return ra, ra, ra
    if mode == "ofs_no_cash":
        ra = float(np.mean(app_a))
        rl = float(np.mean(loy_a))
        return ra, rl, ra
    if mode == "over_s2":
        return 1.0, 1.0, 1.0
    raise ValueError(mode)


def estimate_s2(data, mode="golden"):
    c2, detail, sq = {}, {}, []
    for b in BANNERS:
        bp = data["banners"][b]
        ch = data["s2"][b]
        ra, rl, rc = _fit_s2_rates(ch["app_obs"], ch["loy_obs"], ch["cash_obs"], mode)
        blend = bp["sh_app"] * ra + bp["sh_loy"] * rl + bp["sh_cash"] * rc
        c2[b] = float(bp["promo_weeks"] * bp["base_wk_cases"] * bp["planned_disc"] * bp["unit_margin_eur"] * blend * C2_SCALE)

        # Out-of-sample 2026 basket-event holdout falsification: fit on 2025 events, test on 2026 events
        hm = ch["is_holdout"]
        tr = ~hm
        ra_tr, rl_tr, rc_tr = _fit_s2_rates(ch["app_obs"][tr], ch["loy_obs"][tr], ch["cash_obs"][tr], mode)
        blend_tr = bp["sh_app"] * ra_tr + bp["sh_loy"] * rl_tr + bp["sh_cash"] * rc_tr
        blend_ho_obs = (
            bp["sh_app"] * float(np.mean(ch["app_obs"][hm]))
            + bp["sh_loy"] * float(np.mean(ch["loy_obs"][hm]))
            + bp["sh_cash"] * float(np.mean(ch["cash_obs"][hm]))
        )
        pred_f2 = 100.0 * bp["planned_disc"] * bp["unit_margin_eur"] * blend_tr
        obs_f2 = 100.0 * bp["planned_disc"] * bp["unit_margin_eur"] * blend_ho_obs
        sq.append((pred_f2 - obs_f2) ** 2)
        if mode == "golden":
            detail[b] = {
                "n_events": ch["n_events"],
                "rate_app": ra,
                "rate_loy": rl,
                "rate_cash": rc,
                "blend_rate": blend,
                "f2_pred": pred_f2,
                "f2_obs": obs_f2,
            }
    return c2, float(np.sqrt(np.mean(sq))), detail


def estimate_s3(data, mode="golden"):
    c3, detail, sq = {}, {}, []
    for b in BANNERS:
        bp = data["banners"][b]
        sc = data["s3_sched"][b]
        hs = data["s3_hist"][b]
        cap = bp["phys_cap"]
        pen = bp["penalty_k"]

        if mode in ("golden", "weekly_exact"):
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"] - sc["export_holds"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - hs["h_exp"]))
        elif mode == "biweekly_avg":
            short_w = []
            for i in range(0, 12, 2):
                hd = max(0.0, cap - float(np.mean(sc["base_occ"][i:i+2])) - float(np.mean(sc["export_holds"][i:i+2])))
                short_w.append(2.0 * max(0.0, float(np.mean(sc["promo_demand"][i:i+2])) - hd))
            short_w = np.array(short_w)
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - hs["h_exp"]))
        elif mode == "cap_plus_3":
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, (cap + 3.0) - sc["base_occ"] - sc["export_holds"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, (cap + 3.0) - hs["h_base"] - hs["h_exp"]))
        elif mode == "cap_minus_3":
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, (cap - 3.0) - sc["base_occ"] - sc["export_holds"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, (cap - 3.0) - hs["h_base"] - hs["h_exp"]))
        elif mode == "emp_slope_fit":
            raw_s = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - hs["h_exp"]))
            sl = float(np.dot(raw_s, hs["obs_short"]) / max(1e-6, np.dot(raw_s, raw_s)))
            short_w = sl * np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"] - sc["export_holds"]))
            h_pred = sl * raw_s
        elif mode == "occ_p75":
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - (sc["base_occ"] + 2.0) - sc["export_holds"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - (hs["h_base"] + 2.0) - hs["h_exp"]))
        elif mode == "direct":
            short_w = np.zeros(12)
            h_pred = np.zeros(len(hs["obs_short"]))
        elif mode == "reflex_phys_only":
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"]))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"]))
        elif mode == "ofs_annual_avg_export":
            avg_e = float(np.mean(hs["h_exp"])) * 0.55
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"] - avg_e))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - avg_e))
        elif mode == "over_s3":
            mx_e = float(np.max(sc["export_holds"])) * 1.45
            short_w = np.maximum(0.0, sc["promo_demand"] - np.maximum(0.0, cap - sc["base_occ"] - mx_e))
            h_pred = np.maximum(0.0, hs["h_promo"] - np.maximum(0.0, cap - hs["h_base"] - mx_e))
        else:
            raise ValueError(mode)

        c3[b] = float(np.sum(short_w) * pen)
        sq.append(float(np.mean((h_pred - hs["obs_short"]) ** 2)))
        if mode == "golden":
            net_hd = np.maximum(0.0, cap - sc["base_occ"] - sc["export_holds"])
            detail[b] = {
                "total_shortfall_pallets": float(np.sum(short_w)),
                "peak_export_pallets": float(np.max(sc["export_holds"])),
                "binding_weeks": int(np.sum(short_w > 0.0)),
                "weekly_trace": [
                    {
                        "week": i + 1,
                        "date": sc["dates"][i],
                        "phys_cap": cap,
                        "base_occ": float(sc["base_occ"][i]),
                        "export_hold": float(sc["export_holds"][i]),
                        "net_headroom": float(net_hd[i]),
                        "promo_demand": float(sc["promo_demand"][i]),
                        "shortfall_pallets": float(short_w[i]),
                        "shortfall_cost_k": float(short_w[i] * pen),
                    }
                    for i in range(12)
                ],
            }
    return c3, float(np.sqrt(np.mean(sq))), detail


def assemble_figures(data, c1, c2, c3):
    vals = {b: float(c1[b] - c2[b] - c3[b] - data["banners"][b]["fixed_fee_k"]) for b in BANNERS}
    figs = {
        "C1_wien_iv_promo_margin_eur_k": float(c1["WIEN-OST"]),
        "C2_graz_shelftag_dilution_eur_k": float(c2["GRAZ-STEI"]),
        "C3_inns_staging_shortfall_eur_k": float(c3["INNS-TIR"]),
    }
    for b in BANNERS:
        figs[f"A_{b.replace('-', '_')}"] = vals[b]
    figs["A_hold_group_mean_eur_k"] = float(np.mean([vals[b] for b in ("WIEN-OST", "GRAZ-STEI", "INNS-TIR")]))
    figs["A_authorize_group_mean_eur_k"] = float(np.mean([vals[b] for b in ("KLAG-KAR", "POLT-NIED")]))
    figs["A_chain_mean_margin_eur_k"] = float(np.mean([vals[b] for b in BANNERS]))
    figs["A_authorized_chain_profit_eur_k"] = float(sum(max(0.0, vals[b]) for b in BANNERS))
    return vals, figs


def solve_all(target_dir=TARGET_DIR):
    data = load_pack(target_dir)
    c1_g, f1_g, s1_det = estimate_s1(data, "golden")
    c2_g, f2_g, s2_det = estimate_s2(data, "golden")
    c3_g, f3_g, s3_det = estimate_s3(data, "golden")
    gold_m, gold_f = assemble_figures(data, c1_g, c2_g, c3_g)
    gold_tiers = {b: tier_of(gold_m[b]) for b in BANNERS}
    gold_rank = sorted(BANNERS, key=lambda b: gold_m[b], reverse=True)

    s1_vars = ["tsls_2iv", "tsls_z1_only", "tsls_no_season", "liml_approx", "wald_z1", "cf_huber"]
    s2_vars = ["mean_3ch", "median_3ch", "trim10_3ch", "huber_3ch", "recent30_3ch", "wls_3ch"]
    s3_vars = ["weekly_exact", "biweekly_avg", "cap_plus_3", "cap_minus_3", "emp_slope_fit", "occ_p75"]

    s1_c = {m: estimate_s1(data, m)[0] for m in s1_vars}
    s2_c = {m: estimate_s2(data, m)[0] for m in s2_vars}
    s3_c = {m: estimate_s3(data, m)[0] for m in s3_vars}

    oat_variants = {}
    for m in s1_vars:
        oat_variants[f"S1_{m}"] = assemble_figures(data, s1_c[m], c2_g, c3_g)[1]
    for m in s2_vars:
        oat_variants[f"S2_{m}"] = assemble_figures(data, c1_g, s2_c[m], c3_g)[1]
    for m in s3_vars:
        oat_variants[f"S3_{m}"] = assemble_figures(data, c1_g, c2_g, s3_c[m])[1]

    cart_min = {fid: float("inf") for fid in gold_f}
    cart_max = {fid: float("-inf") for fid in gold_f}
    pilot_vals = []
    cart_flips = 0
    cart_rank_swaps = 0
    cart_n = 0
    for m1 in s1_vars:
        for m2 in s2_vars:
            for m3 in s3_vars:
                mv, fv = assemble_figures(data, s1_c[m1], s2_c[m2], s3_c[m3])
                cart_n += 1
                if {b: tier_of(mv[b]) for b in BANNERS} != gold_tiers:
                    cart_flips += 1
                if sorted(BANNERS, key=lambda b: mv[b], reverse=True) != gold_rank:
                    cart_rank_swaps += 1
                for fid, val in fv.items():
                    cart_min[fid] = min(cart_min[fid], val)
                    cart_max[fid] = max(cart_max[fid], val)
                pilot_vals.append(float(np.mean([mv["LINZ-DON"], mv["SALZ-ALP"]])))

    def _f_idx(f1, f2, f3):
        return float(np.mean([f1 / max(0.02, f1_g), f2 / max(0.2, f2_g), f3 / max(0.4, f3_g)]))

    def _pack_route(m1, m2, m3):
        a1, e1, _ = estimate_s1(data, m1)
        a2, e2, _ = estimate_s2(data, m2)
        a3, e3, _ = estimate_s3(data, m3)
        mv, fv = assemble_figures(data, a1, a2, a3)
        return {
            "c1": a1, "c2": a2, "c3": a3,
            "margins": mv, "figures": fv,
            "tiers": {b: tier_of(mv[b]) for b in BANNERS},
            "f1": e1, "f2": e2, "f3": e3,
            "composite_f": _f_idx(e1, e2, e3),
        }

    routes = {
        "golden": _pack_route("golden", "golden", "golden"),
        "reflex": _pack_route("reflex_ols", "reflex_app_only", "reflex_phys_only"),
        "direct": _pack_route("direct", "direct", "direct"),
        "ofs_s1": _pack_route("ofs_ols_fe", "golden", "golden"),
        "ofs_s2": _pack_route("golden", "ofs_no_cash", "golden"),
        "ofs_s3": _pack_route("golden", "golden", "ofs_annual_avg_export"),
        "ofs_all": _pack_route("ofs_ols_fe", "ofs_no_cash", "ofs_annual_avg_export"),
        "over_all": _pack_route("over_s1", "over_s2", "over_s3"),
    }

    return {
        "data": data,
        "c1": c1_g, "c2": c2_g, "c3": c3_g,
        "margins": gold_m, "figures": gold_f, "tiers": gold_tiers,
        "s1_detail": s1_det, "s2_detail": s2_det, "s3_detail": s3_det,
        "oat_variants": oat_variants,
        "cart_min": cart_min, "cart_max": cart_max,
        "pilot_cart_band": [float(min(pilot_vals)), float(max(pilot_vals))],
        "cart_n": cart_n, "cart_flips": cart_flips, "cart_rank_swaps": cart_rank_swaps,
        "routes": routes,
    }


if __name__ == "__main__":
    r = solve_all()
    print("Golden margins:", {b: round(r["margins"][b], 2) for b in sorted(BANNERS, key=lambda x: r["margins"][x], reverse=True)})
    print(f"C1={r['figures']['C1_wien_iv_promo_margin_eur_k']:.2f}, C2={r['figures']['C2_graz_shelftag_dilution_eur_k']:.2f}, C3={r['figures']['C3_inns_staging_shortfall_eur_k']:.2f}")
    print(f"Cart flips: {r['cart_flips']}/{r['cart_n']} | rank swaps: {r['cart_rank_swaps']}/{r['cart_n']}")
