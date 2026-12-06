#!/usr/bin/env python3
"""Pure blind statistical & credit-recovery analyzer for ag_task12 (Savo-Karjala Osuusluotto, Finland).

Reads ONLY shipped files under target/ (zero import of core.py or generator parameters).
Unwinds:
  - S1: Multi-hop pledged_asset_id senior-lien inheritance across active distressed accounts & co-obligors
        using 2024-2025 judicial foreclosure auction realizations (D1 + D2a + D2b + D6), out-of-sample F1 on 2025H2 lots.
  - S2: Linked employer Y-tunnus PRH insolvency status (SOLVENT / KONKURSSI / SANEERAUS) payroll-garnishment
        loss rates from 2025-2026 remittance advices (D1 + D3a + D3b + D6), out-of-sample F2 on 2026 remittances.
  - S3: 70-month district-court enforcement remittance velocity (2021-01..2026-10) with recency-weighted
        24-month continuous-hazard PV discount (r = 0.005/month) (D5a + D5b + D6), walk-forward F3 on 2026-05..10.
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

POOLS = [
    "KUOP-SAVO", "JOEN-KARJ", "TAMP-PIRK", "JYVA-KESK", "PORI-SATA", "VAAS-POHJ", "KOUV-KYMI",
]
TIER_LINES = (35.0, 58.0)


def parse_date(raw: str) -> dt.date:
    s = raw.strip()
    if len(s) >= 10 and s[4] == "-":
        return dt.date.fromisoformat(s[:10])
    return dt.datetime.strptime(s[:10], "%d-%m-%Y").date()


def tier_of(v: float) -> str:
    if v < TIER_LINES[0]:
        return "External Sale"
    if v < TIER_LINES[1]:
        return "Hybrid Agency"
    return "Internal Legal"


def pv_discount_from_vel(vel_m: float, court_share_pct: float, r: float = 0.005) -> float:
    v = max(0.002, float(vel_m))
    pv_factor = (v / (v + r)) * (1.0 - np.exp(-24.0 * (v + r)))
    return float(court_share_pct * (1.0 - pv_factor))


def load_pack(target_dir=TARGET_DIR):
    # 1. Master workbook (D6)
    wb = openpyxl.load_workbook(os.path.join(target_dir, "regional_credit_pool_master.xlsx"), data_only=True)
    ws_reg = wb["Credit_Pool_Register"]
    hdr_reg = [c.value for c in ws_reg[1]]
    pools = {}
    n_reg_tot = 0
    n_reg_draft = 0
    for row in ws_reg.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        n_reg_tot += 1
        rec = dict(zip(hdr_reg, row))
        if str(rec["register_status"]).strip() != "ACTIVE":
            n_reg_draft += 1
            continue
        p = str(rec["pool_code"]).strip()
        pools[p] = {
            "pool_code": p,
            "pool_name": str(rec["pool_name"]).strip(),
            "court_code": str(rec["court_district_code"]).strip(),
            "region": str(rec["region"]).strip(),
            "pool_ead_eur_m": float(rec["pool_ead_eur_m"]),
            "gross_book_pct": float(rec["gross_book_recovery_pct"]),
            "garn_base_pct": float(rec["garnishment_base_share_pct"]),
            "court_share_pct": float(rec["court_enforcement_share_pct"]),
        }

    ws_xw = wb["Pool_Court_Crosswalk"]
    hdr_xw = [c.value for c in ws_xw[1]]
    p_map, c_map = {}, {}
    for row in ws_xw.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        rec = dict(zip(hdr_xw, row))
        p_map[str(rec["legacy_pool_code"]).strip()] = str(rec["canonical_pool_code"]).strip()
        c_map[str(rec["legacy_court_code"]).strip()] = str(rec["canonical_court_code"]).strip()

    ws_crt = wb["District_Court_Directory"]
    hdr_crt = [c.value for c in ws_crt[1]]
    court_to_pool = {}
    monthly_r = 0.005
    for row in ws_crt.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        rec = dict(zip(hdr_crt, row))
        cc = str(rec["court_district_code"]).strip()
        pp = str(rec["pool_code"]).strip()
        court_to_pool[cc] = pp
        pools[pp]["court_name"] = str(rec["court_name"]).strip()
        monthly_r = float(rec["monthly_discount_rate"])

    def norm_p(code: str) -> str:
        c = code.strip()
        return p_map.get(c, c)

    def norm_c(code: str) -> str:
        c = code.strip()
        return c_map.get(c, c)

    # 2. D1 Delinquent account ledger -> active distressed accounts
    active_accts = {p: [] for p in POOLS}
    n_d1_rows = 0
    n_d1_legacy = 0
    with open(os.path.join(target_dir, "delinquent_account_ledger_2021_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d1_rows += 1
            raw_p = row["pool_code"].strip()
            if raw_p in p_map:
                n_d1_legacy += 1
            p = norm_p(raw_p)
            _ = parse_date(row["snapshot_date"])
            if row["account_status"].strip() == "ACTIVE_DISTRESSED":
                active_accts[p].append({
                    "account_id": row["account_id"].strip(),
                    "borrower_id": row["borrower_id"].strip(),
                    "facility_group_id": row["facility_group_id"].strip(),
                    "employer_ytunnus": row["employer_ytunnus"].strip(),
                    "ead_eur_k": float(row["ead_eur_k"]),
                })

    # 3. D2a Collateral lien registry -> multi-hop pledged_asset_id senior-lien classification
    d2a_all = []
    n_d2_legacy = 0
    asset_seniors = defaultdict(list)  # pledged_asset_id -> list of (borrower_id, lien_holder, reg_date)
    with open(os.path.join(target_dir, "collateral_lien_registry_2024_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            raw_p = row["pool_code"].strip()
            if raw_p in p_map:
                n_d2_legacy += 1
            p = norm_p(raw_p)
            r_dt = parse_date(row["registration_date"])
            rec = {
                "status": row["record_status"].strip(),
                "pool": p,
                "account_id": row["account_id"].strip(),
                "borrower_id": row["borrower_id"].strip(),
                "asset_id": row["pledged_asset_id"].strip(),
                "rank": int(row["borrower_lien_rank"]),
                "holder": row["lien_holder"].strip(),
                "reg_date": r_dt,
            }
            d2a_all.append(rec)
            if rec["holder"] != "SAVO_KARJALA" and rec["rank"] == 1:
                asset_seniors[rec["asset_id"]].append((rec["borrower_id"], rec["holder"], r_dt))

    def _classify_lien(bor_id: str, asset_id: str, sko_dt: dt.date) -> int:
        sens = [s for s in asset_seniors.get(asset_id, []) if s[2] < sko_dt]
        if not sens:
            return 0  # clean first-rank Savo-Karjala pledge
        if any(sb != bor_id for sb, _, _ in sens):
            return 2  # cross-collateralized co-obligor prior senior mortgage on sibling borrower_id
        return 1  # same-borrower prior external senior mortgage

    acct_lien_cat = {}
    asset_lien_cat = {}
    for rec in d2a_all:
        if rec["holder"] != "SAVO_KARJALA":
            continue
        cat_v = _classify_lien(rec["borrower_id"], rec["asset_id"], rec["reg_date"])
        if rec["status"] == "ACTIVE_PLEDGE":
            acct_lien_cat[rec["account_id"]] = cat_v
        elif rec["status"] == "CLOSED_LIQUIDATED":
            asset_lien_cat[rec["asset_id"]] = cat_v

    # 4. D2b Foreclosure liquidation log -> join pledged_asset_id to D2a to obtain realized haircuts by lien state
    s1_liq = {p: {"cat": [], "hc": [], "is_holdout": []} for p in POOLS}
    n_d2b_rows = 0
    with open(os.path.join(target_dir, "foreclosure_liquidation_log_2024_2026.tsv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            n_d2b_rows += 1
            p = norm_p(row["pool_code"])
            ast = row["pledged_asset_id"].strip()
            c_dt = parse_date(row["auction_close_date"])
            gross_k = float(row["gross_collateral_eur_k"])
            net_k = float(row["net_liquidation_proceeds_eur_k"])
            s1_liq[p]["cat"].append(asset_lien_cat[ast])
            s1_liq[p]["hc"].append(1.0 - net_k / gross_k)
            s1_liq[p]["is_holdout"].append(c_dt >= dt.date(2025, 7, 1))

    for p in POOLS:
        s1_liq[p]["cat"] = np.array(s1_liq[p]["cat"], dtype=int)
        s1_liq[p]["hc"] = np.array(s1_liq[p]["hc"], dtype=float)
        s1_liq[p]["is_holdout"] = np.array(s1_liq[p]["is_holdout"], dtype=bool)

    # 5. D3a PRH employer insolvency register -> Y-tunnus -> status
    st_code_map = {"SOLVENT": 0, "KONKURSSI": 1, "SANEERAUS": 2}
    emp_status = {}
    with open(os.path.join(target_dir, "prh_employer_insolvency_register_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            _ = parse_date(row["status_effective_date"])
            emp_status[row["employer_ytunnus"].strip()] = st_code_map[row["insolvency_status"].strip()]

    # 6. D3b Payroll garnishment remittances -> join Y-tunnus to D3a
    s2_hist = {p: {"emp_st": [], "loss_r": [], "is_holdout": []} for p in POOLS}
    n_d3b_rows = 0
    with open(os.path.join(target_dir, "payroll_garnishment_remittances_2025_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d3b_rows += 1
            p = norm_p(row["pool_code"])
            yt = row["employer_ytunnus"].strip()
            r_dt = parse_date(row["remittance_date"])
            ord_v = float(row["ordered_garnishment_eur"])
            rem_v = float(row["remitted_garnishment_eur"])
            s2_hist[p]["emp_st"].append(emp_status[yt])
            s2_hist[p]["loss_r"].append(1.0 - rem_v / ord_v)
            s2_hist[p]["is_holdout"].append(r_dt >= dt.date(2026, 1, 1))

    for p in POOLS:
        s2_hist[p]["emp_st"] = np.array(s2_hist[p]["emp_st"], dtype=int)
        s2_hist[p]["loss_r"] = np.array(s2_hist[p]["loss_r"], dtype=float)
        s2_hist[p]["is_holdout"] = np.array(s2_hist[p]["is_holdout"], dtype=bool)

    # Build active pool arrays linked across D1 + D2a + D3a
    s1_pool, s2_pool = {}, {}
    for p in POOLS:
        accts = active_accts[p]
        eads = np.array([a["ead_eur_k"] for a in accts], dtype=float)
        ead_w = eads / np.sum(eads)
        cats = np.array([acct_lien_cat[a["account_id"]] for a in accts], dtype=int)
        ests = np.array([emp_status[a["employer_ytunnus"]] for a in accts], dtype=int)
        s1_pool[p] = {"cat": cats, "ead": ead_w, "ead_eur_k": eads}
        s2_pool[p] = {"emp_st": ests, "ead": ead_w, "ead_eur_k": eads}

    # 7. D5a Enforcement remittance ledger -> 70 monthly court velocities per district
    court_mo = defaultdict(lambda: [0.0, 0.0])
    n_d5a_rows = 0
    n_d5a_legacy = 0
    with open(os.path.join(target_dir, "enforcement_remittance_ledger_2021_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d5a_rows += 1
            raw_c = row["court_district_code"].strip()
            if raw_c in c_map:
                n_d5a_legacy += 1
            cc = norm_c(raw_c)
            p = court_to_pool[cc]
            dt_p = parse_date(row["posting_date"])
            m_idx = (dt_p.year - 2021) * 12 + (dt_p.month - 1)
            acc = court_mo[(p, m_idx)]
            acc[0] += float(row["open_docket_ead_eur_k"])
            acc[1] += float(row["monthly_remitted_eur_k"])

    s3_court = {}
    for p in POOLS:
        ms = sorted(m for (pp, m) in court_mo if pp == p)
        v_obs = np.array([court_mo[(p, m)][1] / court_mo[(p, m)][0] for m in ms], dtype=float)
        s3_court[p] = {"m": np.array(ms, dtype=float), "vel_obs": v_obs}

    # 8. D5b District court quarterly caseload & pending backlog register
    court_intake = {p: {} for p in POOLS}
    n_d5b_rows = 0
    n_d5b_legacy = 0
    with open(os.path.join(target_dir, "district_court_case_intake_2021_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n_d5b_rows += 1
            raw_c = row["court_district_code"].strip()
            if raw_c in c_map:
                n_d5b_legacy += 1
            cc = norm_c(raw_c)
            p = court_to_pool[cc]
            qtr = row["calendar_quarter"].strip()
            court_intake[p][qtr] = {
                "new_filings": int(row["new_enforcement_filings"]),
                "closed": int(row["closed_dockets"]),
                "backlog": int(row["pending_backlog_end_q"]),
                "med_disp_mo": float(row["median_disposition_months"]),
            }

    controls = {
        "d1_ledger_rows": n_d1_rows,
        "d1_legacy_rows": n_d1_legacy,
        "d1_active_accounts": sum(len(active_accts[p]) for p in POOLS),
        "d2a_lien_rows": len(d2a_all),
        "d2a_legacy_rows": n_d2_legacy,
        "d2b_liquidated_loans": n_d2b_rows,
        "d3a_employers_registered": len(emp_status),
        "d3b_garnishment_actuals": n_d3b_rows,
        "d5a_remittance_rows": n_d5a_rows,
        "d5a_legacy_rows": n_d5a_legacy,
        "d5b_intake_rows": n_d5b_rows,
        "d5b_legacy_rows": n_d5b_legacy,
        "d6_register_total_rows": n_reg_tot,
        "d6_draft_rows_excluded": n_reg_draft,
        "d6_active_pools": len(pools),
    }
    return {
        "pools": pools,
        "monthly_r": monthly_r,
        "s1_liq": s1_liq, "s1_pool": s1_pool,
        "s2_hist": s2_hist, "s2_pool": s2_pool,
        "s3_court": s3_court, "court_intake": court_intake,
        "controls": controls,
    }


def _fit_s1_rates(data, p, mode, use_train_only=False):
    def _sel(q):
        lq = data["s1_liq"][q]
        mask = ~lq["is_holdout"] if use_train_only else np.ones(len(lq["cat"]), dtype=bool)
        return lq["cat"][mask], lq["hc"][mask]

    cat_p, hc_p = _sel(p)
    if mode in ("golden", "cell_mean", "ead_unweighted"):
        return [float(np.mean(hc_p[cat_p == k])) for k in (0, 1, 2)]
    if mode == "cell_median":
        return [float(np.median(hc_p[cat_p == k])) for k in (0, 1, 2)]
    if mode == "cell_trim":
        return [float(np.mean(np.sort(hc_p[cat_p == k])[3:-3])) for k in (0, 1, 2)]
    if mode == "pooled_cat_mean":
        out = []
        for k in (0, 1, 2):
            arrs = [_sel(q)[1][_sel(q)[0] == k] for q in POOLS]
            out.append(float(np.mean(np.concatenate(arrs))))
        return out
    if mode == "huber_cell":
        out = []
        for k in (0, 1, 2):
            arr = hc_p[cat_p == k]
            m0 = float(np.median(arr))
            res = minimize(
                lambda x: float(np.sum(np.where(np.abs(arr - x[0]) <= 0.04, 0.5 * (arr - x[0]) ** 2, 0.04 * (np.abs(arr - x[0]) - 0.02)))),
                [m0], method="BFGS",
            )
            out.append(float(res.x[0]))
        return out
    if mode == "direct":
        return [0.0, 0.0, 0.0]
    if mode == "reflex_flat":
        # Clean first-mortgage baseline skipping lien-registry stratification
        r0 = float(np.mean(hc_p[cat_p == 0]))
        return [r0, r0, r0]
    if mode == "ofs_same_borrower_only":
        r0 = float(np.mean(hc_p[cat_p == 0]))
        r1 = float(np.mean(hc_p[cat_p == 1]))
        return [r0, r1, r0]
    if mode == "over_s1":
        # Worst-case stress: apply empirical co-obligor senior-lien haircut across all loans
        r2 = float(np.mean(hc_p[cat_p == 2]))
        return [r2, r2, r2]
    raise ValueError(mode)


def estimate_s1(data, mode="golden"):
    c1, detail, hold_sq = {}, {}, []
    for p in POOLS:
        pl = data["s1_pool"][p]
        lq = data["s1_liq"][p]
        r_full = _fit_s1_rates(data, p, mode, use_train_only=False)
        if mode == "ead_unweighted":
            val = 100.0 * float(np.mean([r_full[k] for k in pl["cat"]]))
        else:
            val = 100.0 * float(np.sum(pl["ead"] * np.array([r_full[k] for k in pl["cat"]])))
        c1[p] = val

        # Out-of-sample lot-level F1 falsification on 2025H2 closed foreclosure auctions
        r_tr = _fit_s1_rates(data, p, mode, use_train_only=True)
        hm = lq["is_holdout"]
        preds_h = 100.0 * np.array([r_tr[k] for k in lq["cat"][hm]])
        actual_h = 100.0 * lq["hc"][hm]
        errs_p = preds_h - actual_h
        hold_sq.extend((errs_p ** 2).tolist())

        if mode == "golden":
            sh0 = float(np.sum(pl["ead"][pl["cat"] == 0])) * 100.0
            sh1 = float(np.sum(pl["ead"][pl["cat"] == 1])) * 100.0
            sh2 = float(np.sum(pl["ead"][pl["cat"] == 2])) * 100.0
            detail[p] = {
                "n_active": len(pl["cat"]),
                "n_liq": len(lq["cat"]),
                "n_liq_holdout": int(np.sum(hm)),
                "ead_share_clean_pct": sh0,
                "ead_share_same_lien_pct": sh1,
                "ead_share_coob_lien_pct": sh2,
                "hc_clean_pct": r_full[0] * 100.0,
                "hc_same_lien_pct": r_full[1] * 100.0,
                "hc_coob_lien_pct": r_full[2] * 100.0,
                "f1_holdout_rmse_pp": float(np.sqrt(np.mean(errs_p ** 2))),
            }
    return c1, float(np.sqrt(np.mean(hold_sq))), detail


def _fit_s2_rates(data, p, mode, use_train_only=False):
    def _sel(q):
        hs = data["s2_hist"][q]
        mask = ~hs["is_holdout"] if use_train_only else np.ones(len(hs["emp_st"]), dtype=bool)
        return hs["emp_st"][mask], hs["loss_r"][mask]

    st_p, lr_p = _sel(p)
    if mode in ("golden", "cell_mean", "unweighted_pool"):
        return [float(np.mean(lr_p[st_p == k])) for k in (0, 1, 2)]
    if mode == "cell_median":
        return [float(np.median(lr_p[st_p == k])) for k in (0, 1, 2)]
    if mode == "cell_trim":
        return [float(np.mean(np.sort(lr_p[st_p == k])[3:-3])) for k in (0, 1, 2)]
    if mode == "pooled_emp_mean":
        out = []
        for k in (0, 1, 2):
            arrs = [_sel(q)[1][_sel(q)[0] == k] for q in POOLS]
            out.append(float(np.mean(np.concatenate(arrs))))
        return out
    if mode == "huber_cell":
        out = []
        for k in (0, 1, 2):
            arr = lr_p[st_p == k]
            m0 = float(np.median(arr))
            res = minimize(
                lambda x: float(np.sum(np.where(np.abs(arr - x[0]) <= 0.04, 0.5 * (arr - x[0]) ** 2, 0.04 * (np.abs(arr - x[0]) - 0.02)))),
                [m0], method="BFGS",
            )
            out.append(float(res.x[0]))
        return out
    if mode == "direct":
        return [0.0, 0.0, 0.0]
    if mode == "reflex_flat":
        # Standard hurried route relying on origination_employment=EMPLOYED_AT_ORIG (SOLVENT baseline loss rate)
        r0 = float(np.mean(lr_p[st_p == 0]))
        return [r0, r0, r0]
    if mode == "ofs_konkurssi_only":
        r0 = float(np.mean(lr_p[st_p == 0]))
        r1 = float(np.mean(lr_p[st_p == 1]))
        return [r0, r1, r0]
    if mode == "over_s2":
        # Worst-case stress: apply empirical KONKURSSI garnishment loss rate across all employers
        r1 = float(np.mean(lr_p[st_p == 1]))
        return [r1, r1, r1]
    raise ValueError(mode)


def estimate_s2(data, mode="golden"):
    c2, detail, hold_sq = {}, {}, []
    for p in POOLS:
        pp = data["pools"][p]
        hs = data["s2_hist"][p]
        pl = data["s2_pool"][p]
        r_full = _fit_s2_rates(data, p, mode, use_train_only=False)
        if mode == "unweighted_pool":
            val = pp["garn_base_pct"] * float(np.mean([r_full[k] for k in pl["emp_st"]]))
        else:
            val = pp["garn_base_pct"] * float(np.sum(pl["ead"] * np.array([r_full[k] for k in pl["emp_st"]])))
        c2[p] = val

        # Out-of-sample case-level F2 falsification on 2026 Ulosottolaitos payroll-garnishment advices
        r_tr = _fit_s2_rates(data, p, mode, use_train_only=True)
        hm = hs["is_holdout"]
        preds_h = 100.0 * np.array([r_tr[k] for k in hs["emp_st"][hm]])
        actual_h = 100.0 * hs["loss_r"][hm]
        errs_p = preds_h - actual_h
        hold_sq.extend((errs_p ** 2).tolist())

        if mode == "golden":
            sh0 = float(np.sum(pl["ead"][pl["emp_st"] == 0])) * 100.0
            sh1 = float(np.sum(pl["ead"][pl["emp_st"] == 1])) * 100.0
            sh2 = float(np.sum(pl["ead"][pl["emp_st"] == 2])) * 100.0
            detail[p] = {
                "n_garn_actuals": len(hs["emp_st"]),
                "n_garn_holdout": int(np.sum(hm)),
                "ead_share_solvent_pct": sh0,
                "ead_share_konkurssi_pct": sh1,
                "ead_share_saneeraus_pct": sh2,
                "loss_solvent_pct": r_full[0] * 100.0,
                "loss_konkurssi_pct": r_full[1] * 100.0,
                "loss_saneeraus_pct": r_full[2] * 100.0,
                "weighted_garn_loss_rate_pct": float(np.sum(pl["ead"] * np.array([r_full[k] for k in pl["emp_st"]]))) * 100.0,
                "f2_holdout_rmse_pp": float(np.sqrt(np.mean(errs_p ** 2))),
            }
    return c2, float(np.sqrt(np.mean(hold_sq))), detail


def _fit_s3_vel(m_arr, v_arr, mode):
    m_max = float(np.max(m_arr))
    if mode in ("golden", "ewma_hl6"):
        w = 0.5 ** ((m_max - m_arr) / 6.0)
        return float(np.average(v_arr, weights=w))
    if mode == "ewma_hl4":
        w = 0.5 ** ((m_max - m_arr) / 4.0)
        return float(np.average(v_arr, weights=w))
    if mode == "ewma_hl8":
        w = 0.5 ** ((m_max - m_arr) / 8.0)
        return float(np.average(v_arr, weights=w))
    if mode == "recent_12m":
        return float(np.mean(v_arr[-12:]))
    if mode == "recent_18m":
        return float(np.mean(v_arr[-18:]))
    if mode == "local_linear_24m":
        mr, vr = m_arr[-24:], v_arr[-24:]
        w = 0.5 ** ((m_max - mr) / 8.0)
        X = np.column_stack([np.ones_like(mr), mr - m_max])
        b = np.linalg.lstsq(X * np.sqrt(w)[:, None], vr * np.sqrt(w), rcond=None)[0]
        return float(np.clip(b[0], 0.005, 0.07))
    if mode == "direct":
        return 1.0
    if mode == "reflex_pooled_6yr":
        return float(np.mean(v_arr))
    if mode == "ofs_drop_2021_22":
        return float(np.mean(v_arr[24:]))
    if mode == "over_s3":
        return float(np.min(v_arr))
    raise ValueError(mode)


def estimate_s3(data, mode="golden"):
    c3, detail, hold_sq = {}, {}, []
    r_mo = data["monthly_r"]
    for p in POOLS:
        pp = data["pools"][p]
        m = data["s3_court"][p]["m"]
        v = data["s3_court"][p]["vel_obs"]
        v_hat = _fit_s3_vel(m, v, mode)
        c3[p] = 0.0 if mode == "direct" else pv_discount_from_vel(v_hat, pp["court_share_pct"], r_mo)

        # Trailing walk-forward F3 falsification: fit on 2021-01..2026-04 (m < 64), evaluate on 2026-05..2026-10 (m >= 64)
        v_tr = _fit_s3_vel(m[:64], v[:64], mode)
        pred_1000 = min(80.0, v_tr * 1000.0)
        act_1000 = v[64:] * 1000.0
        errs_p = pred_1000 - act_1000
        hold_sq.extend((errs_p ** 2).tolist())

        if mode == "golden":
            pv_f = (v_hat / (v_hat + r_mo)) * (1.0 - np.exp(-24.0 * (v_hat + r_mo)))
            ci = data["court_intake"][p]
            detail[p] = {
                "n_months": len(m),
                "vel_ewma_hl6": v_hat,
                "vel_ewma_per_1000": v_hat * 1000.0,
                "vel_6yr_mean_per_1000": float(np.mean(v)) * 1000.0,
                "vel_2021_mean_per_1000": float(np.mean(v[:12])) * 1000.0,
                "vel_recent12_per_1000": float(np.mean(v[-12:])) * 1000.0,
                "vel_holdout_6m_per_1000": float(np.mean(act_1000)),
                "pv_24m_factor": float(pv_f),
                "f3_holdout_rmse_per_1000": float(np.sqrt(np.mean(errs_p ** 2))),
                "backlog_2021q1": ci["2021-Q1"]["backlog"],
                "backlog_2026q3": ci["2026-Q3"]["backlog"],
                "med_disp_2026q3_mo": ci["2026-Q3"]["med_disp_mo"],
            }
    return c3, float(np.sqrt(np.mean(hold_sq))), detail


def assemble_figures(data, c1, c2, c3):
    vals = {p: float(data["pools"][p]["gross_book_pct"] - c1[p] - c2[p] - c3[p]) for p in POOLS}
    figs = {
        "C1_kuop_lien_haircut_pct": float(c1["KUOP-SAVO"]),
        "C2_joen_insolvency_loss_pct": float(c2["JOEN-KARJ"]),
        "C3_tamp_velocity_discount_pct": float(c3["TAMP-PIRK"]),
    }
    for p in POOLS:
        figs[f"A_{p.replace('-', '_')}"] = vals[p]
    figs["A_sale_group_mean_pct"] = float(np.mean([vals[p] for p in ("KUOP-SAVO", "JOEN-KARJ", "TAMP-PIRK")]))
    figs["A_legal_group_mean_pct"] = float(np.mean([vals[p] for p in ("VAAS-POHJ", "KOUV-KYMI")]))
    figs["A_portfolio_mean_recovery_pct"] = float(np.mean([vals[p] for p in POOLS]))
    figs["A_total_recovery_shortfall_pp"] = float(sum(max(0.0, 58.0 - vals[p]) for p in POOLS))
    return vals, figs


def solve_all(target_dir=TARGET_DIR):
    data = load_pack(target_dir)
    c1_g, f1_g, s1_det = estimate_s1(data, "golden")
    c2_g, f2_g, s2_det = estimate_s2(data, "golden")
    c3_g, f3_g, s3_det = estimate_s3(data, "golden")
    gold_m, gold_f = assemble_figures(data, c1_g, c2_g, c3_g)
    gold_tiers = {p: tier_of(gold_m[p]) for p in POOLS}
    gold_rank = sorted(POOLS, key=lambda p: gold_m[p], reverse=True)

    s1_vars = ["cell_mean", "cell_median", "cell_trim", "pooled_cat_mean", "huber_cell", "ead_unweighted"]
    s2_vars = ["cell_mean", "cell_median", "cell_trim", "pooled_emp_mean", "huber_cell", "unweighted_pool"]
    s3_vars = ["ewma_hl6", "ewma_hl4", "ewma_hl8", "recent_12m", "recent_18m", "local_linear_24m"]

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
    hybrid_vals = []
    cart_flips = 0
    cart_rank_swaps = 0
    cart_n = 0
    for m1 in s1_vars:
        for m2 in s2_vars:
            for m3 in s3_vars:
                mv, fv = assemble_figures(data, s1_c[m1], s2_c[m2], s3_c[m3])
                cart_n += 1
                if {p: tier_of(mv[p]) for p in POOLS} != gold_tiers:
                    cart_flips += 1
                if sorted(POOLS, key=lambda p: mv[p], reverse=True) != gold_rank:
                    cart_rank_swaps += 1
                for fid, val in fv.items():
                    cart_min[fid] = min(cart_min[fid], val)
                    cart_max[fid] = max(cart_max[fid], val)
                hybrid_vals.append(float(np.mean([mv["JYVA-KESK"], mv["PORI-SATA"]])))

    def _f_idx(f1, f2, f3):
        return float(np.mean([f1 / max(0.3, f1_g), f2 / max(0.3, f2_g), f3 / max(0.3, f3_g)]))

    def _pack_route(m1, m2, m3):
        a1, e1, _ = estimate_s1(data, m1)
        a2, e2, _ = estimate_s2(data, m2)
        a3, e3, _ = estimate_s3(data, m3)
        mv, fv = assemble_figures(data, a1, a2, a3)
        return {
            "c1": a1, "c2": a2, "c3": a3,
            "margins": mv, "figures": fv,
            "tiers": {p: tier_of(mv[p]) for p in POOLS},
            "f1": e1, "f2": e2, "f3": e3,
            "composite_f": _f_idx(e1, e2, e3),
        }

    routes = {
        "golden": _pack_route("golden", "golden", "golden"),
        "reflex": _pack_route("reflex_flat", "reflex_flat", "reflex_pooled_6yr"),
        "direct": _pack_route("direct", "direct", "direct"),
        "ofs_s1": _pack_route("ofs_same_borrower_only", "golden", "golden"),
        "ofs_s2": _pack_route("golden", "ofs_konkurssi_only", "golden"),
        "ofs_s3": _pack_route("golden", "golden", "ofs_drop_2021_22"),
        "ofs_all": _pack_route("ofs_same_borrower_only", "ofs_konkurssi_only", "ofs_drop_2021_22"),
        "over_all": _pack_route("over_s1", "over_s2", "over_s3"),
    }

    return {
        "data": data,
        "c1": c1_g, "c2": c2_g, "c3": c3_g,
        "margins": gold_m, "figures": gold_f, "tiers": gold_tiers,
        "s1_detail": s1_det, "s2_detail": s2_det, "s3_detail": s3_det,
        "oat_variants": oat_variants,
        "cart_min": cart_min, "cart_max": cart_max,
        "hybrid_cart_band": [float(min(hybrid_vals)), float(max(hybrid_vals))],
        "cart_n": cart_n, "cart_flips": cart_flips, "cart_rank_swaps": cart_rank_swaps,
        "routes": routes,
    }


if __name__ == "__main__":
    r = solve_all()
    print("Golden recoveries:", {p: round(r["margins"][p], 2) for p in sorted(POOLS, key=lambda x: r["margins"][x], reverse=True)})
    print(f"C1={r['figures']['C1_kuop_lien_haircut_pct']:.2f}, C2={r['figures']['C2_joen_insolvency_loss_pct']:.2f}, C3={r['figures']['C3_tamp_velocity_discount_pct']:.2f}")
    print(f"F1={r['routes']['golden']['f1']:.2f} vs OFS {r['routes']['ofs_s1']['f1']:.2f} vs reflex {r['routes']['reflex']['f1']:.2f}")
    print(f"F2={r['routes']['golden']['f2']:.2f} vs OFS {r['routes']['ofs_s2']['f2']:.2f} vs reflex {r['routes']['reflex']['f2']:.2f}")
    print(f"F3={r['routes']['golden']['f3']:.2f} vs OFS {r['routes']['ofs_s3']['f3']:.2f} vs reflex {r['routes']['reflex']['f3']:.2f}")
    print(f"Composite: OFS={r['routes']['ofs_all']['composite_f']:.2f}x, reflex={r['routes']['reflex']['composite_f']:.2f}x, direct={r['routes']['direct']['composite_f']:.2f}x")
    print(f"Cart flips: {r['cart_flips']}/{r['cart_n']} | rank swaps: {r['cart_rank_swaps']}/{r['cart_n']}")
