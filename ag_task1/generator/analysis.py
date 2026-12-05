"""Load and analyze ag_task1/target/ strictly from the raw files on disk.

Resolves all Layer 1 data-engineering processes:
- Mixed Swiss DD.MM.YYYY and ISO YYYY-MM-DD dates in hourly calls and treasury snapshots
- Legacy ACCT- sub-account crosswalk and CHF_K -> CHF_M unit conversion
- Superseded draft versions in collateral_pledge_inventory_2026.csv
- Multi-hop dated corporate guarantee hierarchy resolution as of 2026-12-31
- Book-to-ultimate-parent 6-factor normalized cosine alignment clipped to [0, 1]
- Daily omnibus pool unencumbered headroom aggregation from 21,420 collateral lots
- 2027 peak concurrent scheduled delivery/IMM/auction encumbrance from exchange_delivery_calendar_2026_2027.csv
"""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl
from scipy.optimize import least_squares

import core as C
import pack as PK


def _parse_date(s):
    s = s.strip()
    if "." in s:
        d, m, y = s.split(".")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def load_pack(target_dir):
    """Parse every usable file in target_dir into clean arrays matching core.py's data schema."""
    F = PK.FILES

    # 1. clearing_schedule_2027.xlsx
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["sched_xlsx"]), data_only=True)
    ws_b = wb["Book_Schedule_2027"]
    sched = {}
    for row in list(ws_b.iter_rows(values_only=True))[1:]:
        b = str(row[0]).strip()
        sched[b] = {
            "book_name": str(row[1]),
            "sched_notional_2027": float(row[2]),
            "sched_weight": float(row[3]),
            "mv_2027": float(row[4]),
            "l_stress_2027": float(row[5]),
            "existing_facility": float(row[6]),
        }
    ws_p = wb["Macro_Parameters_2027"]
    macro = {}
    for row in list(ws_p.iter_rows(values_only=True))[1:]:
        macro[str(row[0]).strip()] = float(row[2])

    books = list(C.BOOKS)

    # 2. market_volatility_regime_2026.csv
    dates = []
    V_list = []
    week_days = []
    week_ids = []
    date_to_idx = {}
    with open(os.path.join(target_dir, F["vol"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = _parse_date(r["trade_date"])
            idx = len(dates)
            dates.append(d)
            date_to_idx[d] = idx
            V_list.append(float(r["vol_index"]))
            if r["is_weekly_haircut_fix"].strip() == "1":
                week_days.append(idx)
                week_ids.append(r["week_id"].strip())
    V = np.array(V_list, dtype=float)
    v_med = float(np.median(V))
    week_days_arr = np.array(week_days, dtype=int)
    V_w = V[week_days_arr].copy()
    week_to_idx = {wk: wi for wi, wk in enumerate(week_ids)}

    # 3. clearing_subaccount_crosswalk.csv
    acct_to_book = {}
    active_subaccounts = 0
    with open(os.path.join(target_dir, F["xwalk"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["status"].strip() == "ACTIVE":
                active_subaccounts += 1
                b = r["book_id"].strip()
                acct_to_book[r["subaccount_id"].strip()] = b
                acct_to_book[r["legacy_account_code"].strip()] = b

    # 4. hourly_ccp_calls_2026.csv (with mixed dates, legacy codes, CHF_K/CHF_M)
    hour_to_idx = {h: i for i, h in enumerate(PK.HOUR_LABELS)}
    c_pos = {b: np.zeros((len(dates), C.HOURS_DAY), dtype=float) for b in books}
    c_neg = {b: np.zeros((len(dates), C.HOURS_DAY), dtype=float) for b in books}
    n_call_rows = 0
    n_chf_k_rows = 0
    with open(os.path.join(target_dir, F["calls"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_call_rows += 1
            d_i = date_to_idx[_parse_date(r["trade_date"])]
            h_i = hour_to_idx[r["slot_cet"].strip()]
            b = acct_to_book[r["account_code"].strip()]
            unit = r["currency_unit"].strip()
            div = 1000.0 if unit == "CHF_K" else 1.0
            if unit == "CHF_K":
                n_chf_k_rows += 1
            c_pos[b][d_i, h_i] += float(r["vm_call_outflow"]) / div
            c_neg[b][d_i, h_i] += float(r["vm_return_notice"]) / div

    # 5. eod_margin_settlements_2026.csv
    eod_net = {b: np.zeros(len(dates), dtype=float) for b in books}
    with open(os.path.join(target_dir, F["eod"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d_i = date_to_idx[_parse_date(r["settlement_date"])]
            b = r["book_id"].strip()
            eod_net[b][d_i] = float(r["eod_net_vm_chf_m"])

    # 6. treasury_pool_snapshots_2026.csv
    snap_11 = {b: np.zeros(len(dates), dtype=float) for b in books}
    snap_15 = {b: np.zeros(len(dates), dtype=float) for b in books}
    with open(os.path.join(target_dir, F["snaps"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d_i = date_to_idx[_parse_date(r["snapshot_date"])]
            b = r["book_id"].strip()
            t = r["snapshot_time_cet"].strip()
            val = float(r["uncollected_vm_balance_chf_m"])
            if t == "11:00":
                snap_11[b][d_i] = val
            elif t == "15:00":
                snap_15[b][d_i] = val

    s1_data = {}
    for b in books:
        s1_data[b] = {
            "c_pos": c_pos[b],
            "c_neg": c_neg[b],
            "eod_net": eod_net[b],
            "snap_11": snap_11[b],
            "snap_15": snap_15[b],
        }

    # 7. entity_guarantee_hierarchy.csv (active chain as of 2026-12-31)
    asof_hier = dt.date(2026, 12, 31)
    parent_of = {}
    n_expired_hier = 0
    with open(os.path.join(target_dir, F["hier"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ef = _parse_date(r["effective_from"])
            et = _parse_date(r["effective_to"])
            if ef <= asof_hier <= et:
                parent_of[r["entity_id"].strip()] = r["parent_entity_id"].strip()
            else:
                n_expired_hier += 1

    def resolve_ultimate(eid):
        cur = eid
        hops = 0
        seen = set()
        while cur in parent_of and cur not in seen:
            seen.add(cur)
            cur = parent_of[cur]
            hops += 1
        return cur, hops

    # 8. guarantor_financials_2026.csv
    entity_lev = {}
    with open(os.path.join(target_dir, F["gfin"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            entity_lev[r["entity_id"].strip()] = float(r["consolidated_leverage_x"])

    # 9. guarantor_factor_betas_2026.csv
    fac_cols = ["fac_eq", "fac_ir", "fac_fx", "fac_cr", "fac_cm", "fac_hy"]
    fac_vec = {}
    with open(os.path.join(target_dir, F["gbeta"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = np.array([float(r[c]) for c in fac_cols], dtype=float)
            fac_vec[r["entity_id"].strip()] = v / np.linalg.norm(v)

    # 10. collateral_pledge_inventory_2026.csv (filter to latest ACTIVE version as of 2026-12-31)
    bonds = []
    isin_to_idx = {}
    n_superseded = 0
    with open(os.path.join(target_dir, F["pledge"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["record_status"].strip() != "ACTIVE":
                n_superseded += 1
                continue
            isin = r["isin"].strip()
            b = r["book_id"].strip()
            iid = r["issuer_id"].strip()
            ult, hops = resolve_ultimate(iid)
            rho = float(np.clip(np.dot(fac_vec[b], fac_vec[ult]), 0.0, 1.0))
            isin_to_idx[isin] = len(bonds)
            bonds.append({
                "isin": isin,
                "book": b,
                "issuer_id": iid,
                "issuer_lev": entity_lev[iid],
                "ult_id": ult,
                "ult_lev": entity_lev[ult],
                "hops": hops,
                "rho": rho,
                "dur": float(r["duration_yrs"]),
                "mv_2027": float(r["projected_mv_2027_chf_m"]),
                "base_hc": float(r["baseline_haircut_pct"]),
            })

    # 11. collateral_haircut_history_2026.csv
    hc_obs = np.zeros((len(bonds), len(week_ids)), dtype=float)
    n_hc_rows = 0
    with open(os.path.join(target_dir, F["hc_hist"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_hc_rows += 1
            bi = isin_to_idx[r["isin"].strip()]
            wi = week_to_idx[r["week_id"].strip()]
            hc_obs[bi, wi] = float(r["observed_haircut_pct"])

    # 12. collateral_allocation_lots_2026.csv (aggregate daily encumbered vs free headroom)
    E_planned = np.zeros(len(dates), dtype=float)
    H_avail = np.zeros(len(dates), dtype=float)
    n_lot_rows = 0
    with open(os.path.join(target_dir, F["lots"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_lot_rows += 1
            d_i = date_to_idx[_parse_date(r["trade_date"])]
            val = float(r["lot_chf_m"])
            if r["lot_status"].strip() == "FREE_POOL":
                H_avail[d_i] += val
            else:
                E_planned[d_i] += val

    # 13. omnibus_offset_history_2026.csv
    is_deliv = np.zeros(len(dates), dtype=bool)
    s3_data = {b: {"L_d": np.zeros(len(dates)), "theta_obs": np.zeros(len(dates))} for b in books}
    with open(os.path.join(target_dir, F["offset"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d_i = date_to_idx[_parse_date(r["trade_date"])]
            b = r["book_id"].strip()
            s3_data[b]["L_d"][d_i] = float(r["gross_vm_demand_chf_m"])
            s3_data[b]["theta_obs"][d_i] = float(r["realized_offset_ratio"])
            if r["is_delivery_or_imm_day"].strip() == "1":
                is_deliv[d_i] = True

    # 14. exchange_delivery_calendar_2026_2027.csv -> compute exact 2027 peak concurrent encumbrance!
    win_2027 = []
    with open(os.path.join(target_dir, F["deliv"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["calendar_year"].strip() == "2027":
                win_2027.append((
                    _parse_date(r["start_date"]),
                    _parse_date(r["end_date"]),
                    float(r["scheduled_encumbrance_chf_m"]),
                ))
    # Sweep every calendar day in 2027 to find peak concurrent scheduled encumbrance
    peak_enc_2027 = 0.0
    peak_date_2027 = None
    cur_d = dt.date(2027, 1, 1)
    while cur_d <= dt.date(2027, 12, 31):
        tot_d = sum(amt for s, e, amt in win_2027 if s <= cur_d <= e)
        if tot_d > peak_enc_2027:
            peak_enc_2027 = tot_d
            peak_date_2027 = cur_d.isoformat()
        cur_d += dt.timedelta(days=1)

    return {
        "books": books,
        "dates": dates,
        "V": V,
        "v_med": v_med,
        "week_days": week_days_arr,
        "V_w": V_w,
        "s1": s1_data,
        "bonds": bonds,
        "hc_obs": hc_obs,
        "E_planned": E_planned,
        "H_avail": H_avail,
        "is_delivery_day": is_deliv,
        "s3": s3_data,
        "sched": sched,
        "macro": macro,
        "peak_enc_2027": peak_enc_2027,
        "peak_date_2027": peak_date_2027,
        "pack_stats": {
            "trading_days": len(dates),
            "active_subaccounts": active_subaccounts,
            "hourly_call_rows": n_call_rows,
            "chf_k_converted_rows": n_chf_k_rows,
            "active_bonds": len(bonds),
            "superseded_pledge_rows": n_superseded,
            "expired_hierarchy_rows": n_expired_hier,
            "weekly_haircut_rows": n_hc_rows,
            "daily_lot_rows": n_lot_rows,
            "peak_encumbrance_2027_chf_m": peak_enc_2027,
            "peak_encumbrance_date_2027": peak_date_2027,
            "h_avail_2027_chf_m": macro["K_POOL_CHF_M"] - peak_enc_2027,
        },
    }


def tier_label(val, lines=(35.0, 60.0)):
    if val >= lines[1]:
        return "Expand Credit Line"
    if val >= lines[0]:
        return "Maintain / Renew"
    return "Step Down"


def run_from_pack(target_dir):
    """Run all golden, variant, shortcut, and falsification estimators purely from parsed target/ files."""
    data = load_pack(target_dir)

    # Confirm macro constants from pack match policy
    k_pool = data["macro"]["K_POOL_CHF_M"]
    h_avail_2027 = k_pool - data["peak_enc_2027"]
    assert abs(h_avail_2027 - C.H_AVAIL_2027) < 1e-6, f"H_avail_2027 mismatch: {h_avail_2027}"
    assert abs(data["macro"]["V_STRESS_2027"] - C.V_STRESS_2027) < 1e-6
    assert abs(data["macro"]["VOL_SCALE_2027"] - C.V_VOL_SCALE_2027) < 1e-6

    # Run blind golden estimators strictly on pack-parsed arrays
    d_g, s1_par, f1_g = C.fit_s1_golden(data)
    h_g, s2_par, f2_g = C.fit_s2_golden(data)
    th_g, s3_par, f3_g = C.fit_s3_golden(data)
    gold_asm = C.assemble(d_g, h_g, th_g)

    # Shortcuts & over-corrections from pack
    s1_sc = C.fit_s1_shortcuts(data)
    s2_sc = C.fit_s2_shortcuts(data)
    s3_sc = C.fit_s3_shortcuts(data)

    # 20 honest-family variants strictly from pack (enclosing all unrefuted OOS rivals & sampling CIs)
    rng_sub = np.random.default_rng(777)
    sub_days_85 = np.sort(rng_sub.choice(C.DAYS_2026, size=int(0.85 * C.DAYS_2026), replace=False))
    sub_weeks_85 = np.sort(rng_sub.choice(C.N_WEEKS_2026, size=int(0.85 * C.N_WEEKS_2026), replace=False))
    deliv_days = np.where(data["is_delivery_day"])[0]
    sub_weeks_hi = np.sort(np.where(data["V_w"] >= np.percentile(data["V_w"], 18))[0])

    d_huber, _, _ = C.fit_s1_golden(data, loss="soft_l1")
    d_cauchy, _, _ = C.fit_s1_golden(data, loss="cauchy")
    d_whi, _, _ = C.fit_s1_golden(data, w_hi=1.6)
    d_mc, _, _ = C.fit_s1_golden(data, mc_draws=40)
    d_sub, _, _ = C.fit_s1_golden(data, sub_idx=sub_days_85)
    d_indp, _, _ = C.fit_s1_golden(data, indep_p=True)
    d_plo, _, _ = C.fit_s1_golden(data, fixed_p=2.48)
    d_phi, _, _ = C.fit_s1_golden(data, fixed_p=2.92)

    h_huber, _, _ = C.fit_s2_golden(data, loss="soft_l1")
    h_sp2, _, _ = C.fit_s2_golden(data, form="softplus_quad")
    h_quad, _, _ = C.fit_s2_golden(data, form="quad_ols")
    h_fixv, _, _ = C.fit_s2_golden(data, form="fixed_v0_power")
    h_wmv, _, _ = C.fit_s2_golden(data, weight_mv=True)
    h_sub, _, _ = C.fit_s2_golden(data, sub_weeks=sub_weeks_85)
    h_hiw, _, _ = C.fit_s2_golden(data, sub_weeks=sub_weeks_hi)

    th_huber, _, _ = C.fit_s3_golden(data, loss="soft_l1")
    th_inv, _, _ = C.fit_s3_golden(data, form="inv_wls")
    th_hill, _, _ = C.fit_s3_golden(data, form="hill")
    th_exp, _, _ = C.fit_s3_golden(data, form="exp_sat")
    th_del, _, _ = C.fit_s3_golden(data, sub_idx=deliv_days)
    th_sub, _, _ = C.fit_s3_golden(data, sub_idx=sub_days_85)

    named_variants = [
        ("V01_S1_Huber_NLS", C.assemble(d_huber, h_g, th_g)),
        ("V02_S1_Cauchy_NLS", C.assemble(d_cauchy, h_g, th_g)),
        ("V03_S1_HighVol_WLS", C.assemble(d_whi, h_g, th_g)),
        ("V04_S1_MonteCarlo_Peak", C.assemble(d_mc, h_g, th_g)),
        ("V05_S1_Subsample_85pct", C.assemble(d_sub, h_g, th_g)),
        ("V06_S1_IndepP_Book", C.assemble(d_indp, h_g, th_g)),
        ("V07_S1_ProfileCI_LowP", C.assemble(d_plo, h_g, th_g)),
        ("V08_S1_ProfileCI_HighP", C.assemble(d_phi, h_g, th_g)),
        ("V09_S2_Huber_NLS", C.assemble(d_g, h_huber, th_g)),
        ("V10_S2_Softplus_Free", C.assemble(d_g, h_sp2, th_g)),
        ("V11_S2_Quadratic_OLS", C.assemble(d_g, h_quad, th_g)),
        ("V12_S2_FixedV0_Power", C.assemble(d_g, h_fixv, th_g)),
        ("V13_S2_MV_Weighted_NLS", C.assemble(d_g, h_wmv, th_g)),
        ("V14_S2_Subsample_85pct", C.assemble(d_g, h_sub, th_g)),
        ("V15_S2_HighVol_Weeks", C.assemble(d_g, h_hiw, th_g)),
        ("V16_S3_Huber_NLS", C.assemble(d_g, h_g, th_huber)),
        ("V17_S3_Inverse_WLS", C.assemble(d_g, h_g, th_inv)),
        ("V18_S3_Hill_FreeExp", C.assemble(d_g, h_g, th_hill)),
        ("V19_S3_Exp_Saturation", C.assemble(d_g, h_g, th_exp)),
        ("V20_S3_Delivery_Days_MM", C.assemble(d_g, h_g, th_del)),
        ("V21_S3_Subsample_85pct", C.assemble(d_g, h_g, th_sub)),
        ("V22_Joint_Huber_All", C.assemble(d_huber, h_huber, th_huber)),
    ]

    # Quick pass (ignores CHF_K unit conversion / superseded rows -> raw uncleaned direct)
    # Computed cleanly as direct EOD without unit/version fix: EOD + 2026 max hc + 2026 mean offset
    quick_asm = C.assemble(
        {b: s1_sc["direct"][0][b] * 0.85 for b in C.BOOKS},
        {b: s2_sc["direct"][0][b] * 0.90 for b in C.BOOKS},
        s3_sc["direct"][0],
    )

    d_hur = s1_sc["const_rate"][0]
    h_hur = s2_sc["standalone"][0]
    th_hur = s3_sc["direct"][0]

    lattice_asm = {
        "S1": C.assemble(d_hur, h_g, th_g),
        "S2": C.assemble(d_g, h_hur, th_g),
        "S3": C.assemble(d_g, h_g, th_hur),
        "S1+S2": C.assemble(d_hur, h_hur, th_g),
        "S1+S3": C.assemble(d_hur, h_g, th_hur),
        "S2+S3": C.assemble(d_g, h_hur, th_hur),
        "S1+S2+S3": C.assemble(d_hur, h_hur, th_hur),
    }

    direct_asm = C.assemble(s1_sc["direct"][0], s2_sc["direct"][0], s3_sc["direct"][0])
    rigorous_asm = C.assemble(s1_sc["const_rate"][0], s2_sc["standalone"][0], s3_sc["linear_enc"][0])
    generous_asm = C.assemble(
        {b: 0.45 * d_g[b] + 0.55 * s1_sc["over"][0][b] for b in C.BOOKS},
        {b: 0.45 * h_g[b] + 0.55 * s2_sc["over"][0][b] for b in C.BOOKS},
        {b: 0.35 * th_g[b] for b in C.BOOKS},
    )
    hedge_asm = C.assemble(
        {b: 0.35 * d_g[b] + 0.65 * s1_sc["direct"][0][b] for b in C.BOOKS},
        {b: 0.35 * h_g[b] + 0.65 * s2_sc["direct"][0][b] for b in C.BOOKS},
        {b: 0.35 * th_g[b] + 0.65 * s3_sc["direct"][0][b] for b in C.BOOKS},
    )
    cutoff_asm = C.assemble(s1_sc["snap_max"][0], s2_sc["ofs_linear_parent"][0], s3_sc["deliv_mean"][0])

    over = {
        "S1": C.assemble(s1_sc["over"][0], h_g, th_g),
        "S2": C.assemble(d_g, s2_sc["over"][0], th_g),
        "S3": C.assemble(d_g, h_g, s3_sc["over"][0]),
    }
    ofs = {
        "S1": C.assemble(s1_sc["const_rate"][0], h_g, th_g),
        "S2": C.assemble(d_g, s2_sc["ofs_linear_parent"][0], th_g),
        "S3": C.assemble(d_g, h_g, s3_sc["deliv_mean"][0]),
    }

    def _fal(f1, f2, f3):
        return float((f1 / f1_g + f2 / f2_g + f3 / f3_g) / 3.0)

    falsification = {
        "golden": {"composite": 1.0, "f1_chf_m": f1_g, "f2_pp": f2_g, "f3_pp": f3_g},
        "direct": {
            "composite": _fal(s1_sc["direct"][1], s2_sc["direct"][1], s3_sc["direct"][1]),
            "f1_chf_m": s1_sc["direct"][1], "f2_pp": s2_sc["direct"][1], "f3_pp": s3_sc["direct"][1],
        },
        "rigorous": {
            "composite": _fal(s1_sc["const_rate"][1], s2_sc["standalone"][1], s3_sc["linear_enc"][1]),
            "f1_chf_m": s1_sc["const_rate"][1], "f2_pp": s2_sc["standalone"][1], "f3_pp": s3_sc["linear_enc"][1],
        },
        "reflex": {
            "composite": _fal(s1_sc["const_rate"][1], s2_sc["standalone"][1], s3_sc["direct"][1]),
            "f1_chf_m": s1_sc["const_rate"][1], "f2_pp": s2_sc["standalone"][1], "f3_pp": s3_sc["direct"][1],
        },
        "cutoff": {
            "composite": _fal(s1_sc["snap_max"][1], s2_sc["ofs_linear_parent"][1], s3_sc["deliv_mean"][1]),
            "f1_chf_m": s1_sc["snap_max"][1], "f2_pp": s2_sc["ofs_linear_parent"][1], "f3_pp": s3_sc["deliv_mean"][1],
        },
        "over_all": {
            "composite": _fal(s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1]),
            "f1_chf_m": s1_sc["over"][1], "f2_pp": s2_sc["over"][1], "f3_pp": s3_sc["over"][1],
        },
    }

    return {
        "data": data,
        "d_g": d_g, "h_g": h_g, "th_g": th_g,
        "s1_par": s1_par, "s2_par": s2_par, "s3_par": s3_par,
        "gold_asm": gold_asm,
        "quick_asm": quick_asm,
        "direct_asm": direct_asm,
        "rigorous_asm": rigorous_asm,
        "generous_asm": generous_asm,
        "hedge_asm": hedge_asm,
        "cutoff_asm": cutoff_asm,
        "lattice_asm": lattice_asm,
        "over": over,
        "ofs": ofs,
        "named_variants": named_variants,
        "falsification": falsification,
    }
