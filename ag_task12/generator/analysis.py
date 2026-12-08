#!/usr/bin/env python3
"""Blind end-to-end statistical solver reading ONLY shipped files under ag_task12/target/."""
import csv
import datetime as dt
import math
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

POOLS = [
    "JOEN-KARJ", "JYVA-KESK", "KOUV-KYMI", "KUOP-SAVO",
    "PORI-SATA", "TAMP-PIRK", "VAAS-POHJ",
]
ASSET_CLASSES = ["RESIDENTIAL_APT", "COMMERCIAL_RETAIL", "LIGHT_INDUSTRIAL", "TIMBERLAND"]
CLS_IDX = {c: i for i, c in enumerate(ASSET_CLASSES)}
SECTORS = ["MANUFACTURING", "TIMBER_FORESTRY", "RETAIL_HOSPITALITY", "PUBLIC_SERVICES"]
SEC_IDX = {s: i for i, s in enumerate(SECTORS)}

HURDLE_SALE = 32.0
HURDLE_LEGAL = 52.0
HORIZON_M = 24


def tier_of(val):
    if val >= HURDLE_LEGAL:
        return "Internal Legal"
    if val >= HURDLE_SALE:
        return "Hybrid Agency"
    return "External Sale"


def parse_date(s):
    s = s.strip()
    if len(s) == 10 and s[4] == "-":
        return dt.date(int(s[:4]), int(s[5:7]), int(s[8:10]))
    if len(s) == 10 and s[2] == "-":
        return dt.date(int(s[6:10]), int(s[3:5]), int(s[:2]))
    raise ValueError(f"Unrecognized date format: {s}")


def pv_two_stage(mu_a, mu_b, r=0.005, h=HORIZON_M):
    mu_a = max(1e-5, float(mu_a))
    mu_b = max(1e-5, float(mu_b))
    if abs(mu_a - mu_b) < 1e-6:
        m = 0.5 * (mu_a + mu_b)
        x = m + r
        return float((m / x) ** 2 * (1.0 - math.exp(-h * x) * (1.0 + h * x)))
    t1 = (1.0 - math.exp(-h * (mu_a + r))) / (mu_a + r)
    t2 = (1.0 - math.exp(-h * (mu_b + r))) / (mu_b + r)
    return float((mu_a * mu_b / (mu_b - mu_a)) * (t1 - t2))


def pv_one_stage(v, r=0.005, h=HORIZON_M):
    v = max(1e-5, float(v))
    return float((v / (v + r)) * (1.0 - math.exp(-h * (v + r))))


def waterfall_payout(ead, v_app, p_prior, cls_idx, alpha, unsec):
    gross = alpha[cls_idx] * v_app
    avail = np.maximum(0.0, gross - p_prior)
    coll = np.minimum(ead, avail)
    defic = np.maximum(0.0, ead - coll)
    return coll + unsec * defic


def garn_monthly(wage, etuoik, savo_claim, other_ord, sec_idx, gamma):
    surplus = np.maximum(0.0, gamma[sec_idx] * wage - etuoik)
    share = savo_claim / np.maximum(1e-9, savo_claim + other_ord)
    return surplus * share


def load_pack(target_dir=TARGET_DIR):
    # 1. Master workbook (Credit_Pool_Register, Pool_Court_Crosswalk, District_Court_Census_2021)
    wb = openpyxl.load_workbook(os.path.join(target_dir, "regional_credit_pool_master.xlsx"), data_only=True)
    ws_reg = wb["Credit_Pool_Register"]
    hdr1 = [c.value for c in ws_reg[1]]
    pools = {}
    draft_excl = 0
    for row in ws_reg.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        rec = dict(zip(hdr1, row))
        if rec["register_status"] != "ACTIVE":
            draft_excl += 1
            continue
        p = rec["pool_code"]
        pools[p] = {
            "pool_code": p,
            "pool_name": rec["pool_name"],
            "region": rec["region"],
            "court_code": rec["court_district_code"],
            "active_accounts": int(rec["active_accounts_oct2026"]),
            "active_ead_eur_m": float(rec["active_ead_eur_m"]),
            "monthly_r": float(rec["monthly_discount_rate"]),
        }

    ws_cw = wb["Pool_Court_Crosswalk"]
    hdr2 = [c.value for c in ws_cw[1]]
    pool_map = {}
    court_map = {}
    for row in ws_cw.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        rec = dict(zip(hdr2, row))
        pool_map[rec["legacy_pool_code"]] = rec["canonical_pool_code"]
        pool_map[rec["canonical_pool_code"]] = rec["canonical_pool_code"]
        court_map[rec["legacy_court_code"]] = rec["canonical_court_code"]
        court_map[rec["canonical_court_code"]] = rec["canonical_court_code"]

    ws_cen = wb["District_Court_Census_2021"]
    hdr3 = [c.value for c in ws_cen[1]]
    court_census = {}
    court_to_pool = {pools[p]["court_code"]: p for p in pools}
    for row in ws_cen.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        rec = dict(zip(hdr3, row))
        cc = rec["court_district_code"]
        p = court_to_pool[cc]
        pools[p]["court_name"] = rec["court_name"]
        court_census[p] = {
            "court_code": cc,
            "court_name": rec["court_name"],
            "qa_init": int(rec["stage_a_pending_cases"]),
            "qb_init": int(rec["stage_b_pending_cases"]),
            "writ_fee": int(rec["writ_intake_fee_eur"]),
            "auction_fee": int(rec["auction_order_fee_eur"]),
        }

    monthly_r = pools[POOLS[0]]["monthly_r"]
    annuity_24m = (1.0 - math.exp(-monthly_r * HORIZON_M)) / monthly_r

    # 2. Land Registry bearer mortgage deeds: group by parcel_id -> (appraised_value, list of (rank, face))
    parcel_val = {}
    parcel_deeds = defaultdict(list)
    deed_rows = 0
    deed_legacy_dates = 0
    with open(os.path.join(target_dir, "kiinteistorekisteri_mortgage_deeds_2021_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            deed_rows += 1
            if r["registration_date"][2] == "-":
                deed_legacy_dates += 1
            par = r["parcel_id"]
            parcel_val[par] = float(r["appraised_parcel_value_eur_k"])
            parcel_deeds[par].append((int(r["deed_rank"]), float(r["deed_face_eur_k"]), r["deed_holder_type"]))

    def _prior_deeds(par, savo_rank):
        return sum(face for rk, face, _ in parcel_deeds[par] if rk < savo_rank)

    # 3. Delinquent Account Ledger (filter ACTIVE_DISTRESSED as of 2026-10-31)
    active_by_bor = {}
    active_by_pool = {p: {"ead": [], "v_app": [], "p_prior": [], "cls": [], "sec": [], "wage": [], "other_ord": [], "etuoik": [], "bor": []} for p in POOLS}
    ledger_rows = 0
    ledger_legacy_rows = 0
    active_count = 0
    with open(os.path.join(target_dir, "delinquent_account_ledger_2022_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ledger_rows += 1
            if r["pool_code"].startswith("SK-P"):
                ledger_legacy_rows += 1
            if r["account_status"] != "ACTIVE_DISTRESSED":
                continue
            active_count += 1
            p = pool_map[r["pool_code"]]
            par = r["parcel_id"]
            srk = int(r["savo_deed_rank"])
            rec = {
                "pool": p, "bor": r["borrower_id"], "ead": float(r["ead_eur_k"]),
                "v_app": parcel_val[par], "p_prior": _prior_deeds(par, srk),
                "cls": CLS_IDX[r["asset_class"]], "sec": SEC_IDX[r["employer_sector"]],
                "wage": float(r["orig_monthly_net_wage_eur"]),
            }
            active_by_bor[r["borrower_id"]] = rec

    # 4. Ulosottolaitos Creditor Docket (2024-Q1..2026-Q4 GARNISHMENT_PANEL + ACTIVE_BOOK 2026-10-31)
    q_to_idx = {f"{y}-Q{q}": (y - 2024) * 4 + (q - 1) for y in (2024, 2025, 2026) for q in (1, 2, 3, 4)}
    docket_rows = 0
    panel_workers = {}
    panel_other = defaultdict(dict)
    panel_etuoik = defaultdict(dict)
    with open(os.path.join(target_dir, "ulosotto_creditor_docket_2024_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            docket_rows += 1
            if r["record_scope"] == "ACTIVE_BOOK":
                rec = active_by_bor[r["borrower_id"]]
                p = rec["pool"]
                ap = active_by_pool[p]
                ap["bor"].append(rec["bor"])
                ap["ead"].append(rec["ead"])
                ap["v_app"].append(rec["v_app"])
                ap["p_prior"].append(rec["p_prior"])
                ap["cls"].append(rec["cls"])
                ap["sec"].append(rec["sec"])
                ap["wage"].append(rec["wage"])
                ap["other_ord"].append(float(r["other_ordinary_claims_eur_k"]))
                ap["etuoik"].append(float(r["super_priority_monthly_eur"]))
            else:
                wid = r["borrower_id"]
                qi = q_to_idx[r["docket_quarter"]]
                if wid not in panel_workers:
                    panel_workers[wid] = (
                        r["employer_ytunnus"],
                        POOLS.index(pool_map[r["pool_code"]]),
                        SEC_IDX[r["employer_sector"]],
                        float(r["orig_monthly_net_wage_eur"]),
                        float(r["savo_claim_eur_k"]),
                    )
                panel_other[qi][wid] = float(r["other_ordinary_claims_eur_k"])
                panel_etuoik[qi][wid] = float(r["super_priority_monthly_eur"])

    for p in POOLS:
        ap = active_by_pool[p]
        for k in ("ead", "v_app", "p_prior", "wage", "other_ord", "etuoik"):
            ap[k] = np.array(ap[k], dtype=float)
        for k in ("cls", "sec"):
            ap[k] = np.array(ap[k], dtype=int)

    # 5. Settlement Bundles & Manifest (S1)
    bundle_idx = {}
    b_pool_idx, b_month, b_ead, b_cash = [], [], [], []
    bundle_legacy_rows = 0
    with open(os.path.join(target_dir, "settlement_bundle_ledger_2022_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            bid = r["bundle_id"]
            bundle_idx[bid] = len(b_cash)
            if r["pool_code"].startswith("SK-P"):
                bundle_legacy_rows += 1
            cd = parse_date(r["close_date"])
            b_pool_idx.append(POOLS.index(pool_map[r["pool_code"]]))
            b_month.append((cd.year - 2022) * 12 + (cd.month - 1))
            b_ead.append(float(r["bundle_gross_ead_eur_k"]))
            b_cash.append(float(r["bundle_net_cash_eur_k"]))

    bl_bid, bl_cls, bl_ead, bl_v, bl_prior = [], [], [], [], []
    with open(os.path.join(target_dir, "closed_bundle_loan_schedule_2022_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            par = r["parcel_id"]
            srk = int(r["savo_deed_rank"])
            bl_bid.append(bundle_idx[r["bundle_id"]])
            bl_cls.append(CLS_IDX[r["asset_class"]])
            bl_ead.append(float(r["ead_eur_k"]))
            bl_v.append(parcel_val[par])
            bl_prior.append(_prior_deeds(par, srk))

    n_b = len(b_cash)
    bl_bid = np.array(bl_bid, dtype=int)
    bl_cls = np.array(bl_cls, dtype=int)
    bl_ead = np.array(bl_ead, dtype=float)
    bl_v = np.array(bl_v, dtype=float)
    bl_prior = np.array(bl_prior, dtype=float)
    b_total_v = np.bincount(bl_bid, weights=bl_v, minlength=n_b)
    b_total_prior = np.bincount(bl_bid, weights=bl_prior, minlength=n_b)

    bundles = {
        "n_bundles": n_b, "n_manifest": len(bl_ead),
        "b_pool_idx": np.array(b_pool_idx, dtype=int),
        "b_month": np.array(b_month, dtype=int),
        "b_total_ead": np.array(b_ead, dtype=float),
        "b_obs_cash": np.array(b_cash, dtype=float),
        "b_total_v": b_total_v, "b_total_prior": b_total_prior,
        "b_id": bl_bid, "bl_cls": bl_cls, "bl_ead": bl_ead, "bl_v": bl_v, "bl_p_prior": bl_prior,
    }

    # 6. Employer Garnishment Batches (S2)
    emp_list = sorted({v[0] for v in panel_workers.values()})
    emp_to_idx = {e: i for i, e in enumerate(emp_list)}
    n_emp = len(emp_list)
    w_ids = sorted(panel_workers.keys())
    n_w = len(w_ids)
    w_emp = np.array([emp_to_idx[panel_workers[w][0]] for w in w_ids], dtype=int)
    w_pool = np.array([panel_workers[w][1] for w in w_ids], dtype=int)
    w_sec = np.array([panel_workers[w][2] for w in w_ids], dtype=int)
    w_wage = np.array([panel_workers[w][3] for w in w_ids], dtype=float)
    w_ead = np.array([panel_workers[w][4] for w in w_ids], dtype=float)

    n_q = 12
    w_other_q = np.zeros((n_q, n_w))
    w_etuoik_q = np.zeros((n_q, n_w))
    for q in range(n_q):
        for i, wid in enumerate(w_ids):
            w_other_q[q, i] = panel_other[q][wid]
            w_etuoik_q[q, i] = panel_etuoik[q][wid]

    n_gm = 34
    batch_remit = np.zeros((n_gm, n_emp))
    emp_pool_idx = np.zeros(n_emp, dtype=int)
    garn_batch_rows = 0
    with open(os.path.join(target_dir, "employer_garnishment_batches_2024_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            garn_batch_rows += 1
            ei = emp_to_idx[r["employer_ytunnus"]]
            y, mo = int(r["remittance_month"][:4]), int(r["remittance_month"][5:7])
            mi = (y - 2024) * 12 + (mo - 1)
            batch_remit[mi, ei] = float(r["batch_remitted_eur"])
            emp_pool_idx[ei] = POOLS.index(pool_map[r["pool_code"]])

    batch_savo_ead = np.bincount(w_emp, weights=w_ead, minlength=n_emp)
    # Empirical employer ETUOIK intensity (mean worker ETUOIK share across quarters -> purely observable!)
    w_et_flag_mean = np.mean((w_etuoik_q > 0.0).astype(float), axis=0)
    emp_et_share = np.bincount(w_emp, weights=w_et_flag_mean, minlength=n_emp) / np.maximum(1.0, np.bincount(w_emp, minlength=n_emp))

    garn = {
        "n_emp": n_emp, "n_gmonths": n_gm, "n_q": n_q, "n_workers": n_w,
        "emp_pool_idx": emp_pool_idx, "emp_et_share": emp_et_share,
        "w_emp": w_emp, "w_pool": w_pool, "w_sec": w_sec, "w_ead": w_ead, "w_wage": w_wage,
        "w_other_q": w_other_q, "w_etuoik_q": w_etuoik_q,
        "batch_remit": batch_remit, "batch_savo_ead": batch_savo_ead,
    }

    # 7. District-Court Monthly Dockets & Statutory Fee Ledger (S3)
    court_mo = {p: {} for p in POOLS}
    court_mo_rows = 0
    court_legacy_rows = 0
    with open(os.path.join(target_dir, "district_court_monthly_dockets_2022_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            court_mo_rows += 1
            if r["court_district_code"].startswith("KO-"):
                court_legacy_rows += 1
            cc = court_map[r["court_district_code"]]
            p = court_to_pool[cc]
            court_mo[p][r["month_ym"]] = {
                "arr": int(r["new_writs_filed"]),
                "bout": int(r["final_auctions_settled"]),
                "qtot": int(r["month_end_total_pending_dockets"]),
            }

    fee_a2b = {p: defaultdict(int) for p in POOLS}
    fee_writ = {p: defaultdict(int) for p in POOLS}
    fee_rows = 0
    fee_legacy_rows = 0
    with open(os.path.join(target_dir, "court_statutory_fee_ledger_2022_2026.tsv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            fee_rows += 1
            if r["court_district_code"].startswith("KO-"):
                fee_legacy_rows += 1
            cc = court_map[r["court_district_code"]]
            p = court_to_pool[cc]
            id_dt = parse_date(r["invoice_date"])
            ym = f"{id_dt.year:04d}-{id_dt.month:02d}"
            cnt = int(r["case_count"])
            if r["fee_type"] == "AUCTION_ORDER":
                fee_a2b[p][ym] += cnt
            elif r["fee_type"] == "WRIT_INTAKE":
                fee_writ[p][ym] += cnt

    courts = {}
    yms = sorted(court_mo[POOLS[0]].keys())
    for p in POOLS:
        cen = court_census[p]
        arr = np.array([court_mo[p][ym]["arr"] for ym in yms], dtype=int)
        bout = np.array([court_mo[p][ym]["bout"] for ym in yms], dtype=int)
        qtot = np.array([court_mo[p][ym]["qtot"] for ym in yms], dtype=int)
        a2b = np.array([fee_a2b[p][ym] for ym in yms], dtype=int)
        wchk = np.array([fee_writ[p][ym] for ym in yms], dtype=int)
        assert np.array_equal(arr, wchk), f"WRIT_INTAKE fee mismatch on {p}"
        qa = np.empty(len(yms), dtype=int)
        qb = np.empty(len(yms), dtype=int)
        qa_p, qb_p = cen["qa_init"], cen["qb_init"]
        for t in range(len(yms)):
            qa_p = qa_p + int(arr[t]) - int(a2b[t])
            qb_p = qb_p + int(a2b[t]) - int(bout[t])
            qa[t], qb[t] = qa_p, qb_p
        assert np.array_equal(qa + qb, qtot), f"Two-stage conservation failure on {p}"
        courts[p] = {
            "yms": yms, "qa_init": cen["qa_init"], "qb_init": cen["qb_init"],
            "arr": arr, "a2b": a2b, "bout": bout, "qa": qa, "qb": qb, "qtot": qtot,
        }

    controls = {
        "d6_active_pools": len(pools),
        "d6_draft_rows_excluded": draft_excl,
        "ledger_rows": ledger_rows,
        "ledger_active_accounts": active_count,
        "ledger_legacy_rows": ledger_legacy_rows,
        "deed_rows": deed_rows,
        "deed_legacy_dates": deed_legacy_dates,
        "bundle_rows": n_b,
        "bundle_legacy_rows": bundle_legacy_rows,
        "manifest_rows": len(bl_ead),
        "garn_batch_rows": garn_batch_rows,
        "docket_rows": docket_rows,
        "court_mo_rows": court_mo_rows,
        "court_legacy_rows": court_legacy_rows,
        "fee_rows": fee_rows,
        "fee_legacy_rows": fee_legacy_rows,
    }

    return {
        "pools": pools, "active": active_by_pool, "bundles": bundles, "garn": garn,
        "courts": courts, "monthly_r": monthly_r, "annuity_24m": annuity_24m, "controls": controls,
    }


def estimate_s1(data, mode="golden"):
    b = data["bundles"]
    b_id = b["b_id"]
    n_b = b["n_bundles"]
    obs = b["b_obs_cash"]
    b_ead = b["b_total_ead"]

    def _pred_b(theta):
        lp = waterfall_payout(b["bl_ead"], b["bl_v"], b["bl_p_prior"], b["bl_cls"], theta[:4], theta[4])
        return np.bincount(b_id, weights=lp, minlength=n_b)

    if mode in ("golden", "nls_rel", "nls_unwt", "huber", "soft_l1", "lad_l1", "recent_36m", "trimmed_5pct"):
        bmask = (b["b_month"] >= 22) if mode == "recent_36m" else np.ones(n_b, dtype=bool)
        w_scale = np.ones(n_b) if mode == "nls_unwt" else b_ead
        loss_fn = "huber" if mode == "huber" else ("soft_l1" if mode in ("soft_l1", "lad_l1") else "linear")
        fsc = 0.003 if mode == "lad_l1" else 0.05

        def _res(theta):
            r = (_pred_b(theta)[bmask] - obs[bmask]) / w_scale[bmask]
            if mode == "trimmed_5pct":
                q95 = np.quantile(np.abs(r), 0.95)
                r = np.where(np.abs(r) <= q95, r, 0.0)
            return r

        opt = least_squares(
            _res, x0=np.array([0.65, 0.65, 0.65, 0.65, 0.05]),
            bounds=([0.10, 0.10, 0.10, 0.10, 0.0], [1.0, 1.0, 1.0, 1.0, 0.40]),
            loss=loss_fn, f_scale=fsc,
        )
        alpha_h, unsec_h = opt.x[:4], float(opt.x[4])
        pred_b = _pred_b(opt.x)
        out, det = {}, {}
        for p in POOLS:
            ap = data["active"][p]
            lp = waterfall_payout(ap["ead"], ap["v_app"], ap["p_prior"], ap["cls"], alpha_h, unsec_h)
            out[p] = 100.0 * float(np.sum(lp) / np.sum(ap["ead"]))
            det[p] = {
                "n_active": len(ap["ead"]),
                "total_ead_eur_m": float(np.sum(ap["ead"]) / 1000.0),
                "prior_encumbered_ead_pct": 100.0 * float(np.sum(ap["ead"][ap["p_prior"] > 0.0]) / np.sum(ap["ead"])),
                "mean_ltv": float(np.sum(ap["v_app"]) / np.sum(ap["ead"])),
                "mean_prior_to_appraised_pct": 100.0 * float(np.sum(ap["p_prior"]) / np.sum(ap["v_app"])),
            }
        meta = {"alpha": alpha_h.tolist(), "unsec": unsec_h, "detail": det}
    elif mode == "direct":
        out = {p: 100.0 * float(np.sum(np.minimum(data["active"][p]["ead"], data["active"][p]["v_app"])) / np.sum(data["active"][p]["ead"])) for p in POOLS}
        pred_b = np.bincount(b_id, weights=np.minimum(b["bl_ead"], b["bl_v"]), minlength=n_b)
        meta = {}
    elif mode == "reflex":
        out, pred_b = {}, np.zeros(n_b)
        for pi, p in enumerate(POOLS):
            m = b["b_pool_idx"] == pi
            r = float(np.sum(obs[m]) / np.sum(b_ead[m]))
            out[p] = 100.0 * r
            pred_b[m] = r * b_ead[m]
        meta = {}
    elif mode == "rigorous_linear_equity":
        ne = np.minimum(b["bl_ead"], np.maximum(0.0, b["bl_v"] - b["bl_p_prior"]))
        X = np.column_stack([np.bincount(b_id, weights=np.where(b["bl_cls"] == c, ne, 0.0), minlength=n_b) for c in range(4)] + [b_ead])
        beta = np.linalg.lstsq(X / b_ead[:, None], obs / b_ead, rcond=None)[0]
        pred_b = X @ beta
        out = {}
        for p in POOLS:
            ap = data["active"][p]
            ne_a = np.minimum(ap["ead"], np.maximum(0.0, ap["v_app"] - ap["p_prior"]))
            tot = sum(beta[c] * float(np.sum(ne_a[ap["cls"] == c])) for c in range(4)) + beta[4] * float(np.sum(ap["ead"]))
            out[p] = 100.0 * float(np.clip(tot / np.sum(ap["ead"]), 0.0, 1.0))
        meta = {"beta": beta.tolist()}
    elif mode == "ofs_single_alpha_no_prior":
        def _res0(theta):
            lp = waterfall_payout(b["bl_ead"], b["bl_v"], np.zeros_like(b["bl_p_prior"]), b["bl_cls"], theta[:4], theta[4])
            return (np.bincount(b_id, weights=lp, minlength=n_b) - obs) / b_ead
        opt = least_squares(_res0, x0=np.array([0.6]*4+[0.05]), bounds=([0.1]*4+[0.0], [1.0]*4+[0.4]))
        pred_b = np.bincount(b_id, weights=waterfall_payout(b["bl_ead"], b["bl_v"], np.zeros_like(b["bl_p_prior"]), b["bl_cls"], opt.x[:4], opt.x[4]), minlength=n_b)
        out = {p: 100.0 * float(np.sum(waterfall_payout(data["active"][p]["ead"], data["active"][p]["v_app"], np.zeros_like(data["active"][p]["p_prior"]), data["active"][p]["cls"], opt.x[:4], opt.x[4])) / np.sum(data["active"][p]["ead"])) for p in POOLS}
        meta = {}
    elif mode == "cutoff_clean_bundles_only":
        clean_b = (b["b_total_prior"] / np.maximum(1.0, b["b_total_v"])) < 0.05
        def _resc(theta):
            lp = waterfall_payout(b["bl_ead"], b["bl_v"], b["bl_p_prior"], b["bl_cls"], theta[:4], theta[4])
            return (np.bincount(b_id, weights=lp, minlength=n_b)[clean_b] - obs[clean_b]) / b_ead[clean_b]
        opt = least_squares(_resc, x0=np.array([0.65]*4+[0.05]), bounds=([0.1]*4+[0.0], [1.0]*4+[0.4]))
        pred_b = np.bincount(b_id, weights=np.minimum(b["bl_ead"], opt.x[:4][b["bl_cls"]] * np.maximum(0.0, b["bl_v"] - b["bl_p_prior"])), minlength=n_b)
        out = {p: 100.0 * float(np.sum(np.minimum(data["active"][p]["ead"], opt.x[:4][data["active"][p]["cls"]] * np.maximum(0.0, data["active"][p]["v_app"] - data["active"][p]["p_prior"]))) / np.sum(data["active"][p]["ead"])) for p in POOLS}
        meta = {}
    elif mode == "over_s1":
        # Pure empirical worst-case stress: lowest fitted asset-class realization applied to all loans with 0% unsecured recovery
        _, _, _, gmeta = estimate_s1(data, "golden")
        a_ov = np.full(4, float(np.min(gmeta["alpha"])))
        pred_b = np.bincount(b_id, weights=waterfall_payout(b["bl_ead"], b["bl_v"], b["bl_p_prior"], b["bl_cls"], a_ov, 0.0), minlength=n_b)
        out = {p: 100.0 * float(np.sum(waterfall_payout(data["active"][p]["ead"], data["active"][p]["v_app"], data["active"][p]["p_prior"], data["active"][p]["cls"], a_ov, 0.0)) / np.sum(data["active"][p]["ead"])) for p in POOLS}
        meta = {}
    else:
        raise ValueError(mode)

    # Indirect F1 falsification (observable bundle encumbrance ratio >= 0.35 -> high-encumbrance closed bundles)
    hi_enc = (b["b_total_prior"] / np.maximum(1.0, b["b_total_v"])) >= 0.35
    f1_bias = 100.0 * abs(float(np.mean((pred_b[hi_enc] - obs[hi_enc]) / b_ead[hi_enc])))
    f1_rmse = 100.0 * float(np.sqrt(np.mean(((pred_b[hi_enc] - obs[hi_enc]) / b_ead[hi_enc]) ** 2)))
    return out, f1_bias, f1_rmse, meta


def estimate_s2(data, mode="golden"):
    g = data["garn"]
    n_emp, n_m, n_q = g["n_emp"], g["n_gmonths"], g["n_q"]
    w_emp, w_sec, w_ead, w_wage = g["w_emp"], g["w_sec"], g["w_ead"], g["w_wage"]
    obs_m = g["batch_remit"]
    ann = data["annuity_24m"]

    q_obs = np.zeros((n_q, n_emp))
    q_cnt = np.zeros(n_q)
    for m in range(n_m):
        q = min(n_q - 1, m // 3)
        q_obs[q] += obs_m[m]
        q_cnt[q] += 1
    q_obs /= q_cnt[:, None]

    def _pred_q(gamma, use_et=True, prorata_et=False):
        pq = np.zeros((n_q, n_emp))
        for q in range(n_q):
            if prorata_et:
                eq_ead = g["w_etuoik_q"][q] * HORIZON_M / 1000.0
                wc = gamma[w_sec] * w_wage * (w_ead / np.maximum(1e-9, w_ead + g["w_other_q"][q] + eq_ead))
            elif use_et:
                wc = garn_monthly(w_wage, g["w_etuoik_q"][q], w_ead, g["w_other_q"][q], w_sec, gamma)
            else:
                wc = garn_monthly(w_wage, np.zeros_like(w_wage), w_ead, g["w_other_q"][q], w_sec, gamma)
            pq[q] = np.bincount(w_emp, weights=wc, minlength=n_emp)
        return pq

    if mode in ("golden", "nls_unwt", "nls_eadwt", "huber", "soft_l1", "recent_2025_2026", "full_quarters_ex_q4", "trimmed_5pct"):
        if mode == "recent_2025_2026":
            q_idx = np.arange(4, n_q)
        elif mode == "full_quarters_ex_q4":
            q_idx = np.arange(0, n_q - 1)
        else:
            q_idx = np.arange(n_q)
        w_sc = g["batch_savo_ead"] if mode == "nls_eadwt" else np.ones(n_emp)
        loss_fn = "huber" if mode == "huber" else ("soft_l1" if mode == "soft_l1" else "linear")

        def _res(gamma):
            r = ((_pred_q(gamma, use_et=True)[q_idx] - q_obs[q_idx]) / w_sc[None, :]).ravel()
            if mode == "trimmed_5pct":
                q95 = np.quantile(np.abs(r), 0.95)
                r = np.where(np.abs(r) <= q95, r, 0.0)
            return r

        opt = least_squares(_res, x0=np.full(4, 0.20), bounds=(0.02, 0.60), loss=loss_fn, f_scale=40.0)
        gh = opt.x
        pq_h = _pred_q(gh, use_et=True)
        out, det = {}, {}
        for p in POOLS:
            ap = data["active"][p]
            m_eur = garn_monthly(ap["wage"], ap["etuoik"], ap["ead"], ap["other_ord"], ap["sec"], gh)
            out[p] = 100.0 * float(np.sum(m_eur) * ann / 1000.0) / float(np.sum(ap["ead"]))
            det[p] = {
                "etuoik_active_pct": 100.0 * float(np.mean(ap["etuoik"] > 0.0)),
                "mean_savo_ord_share_pct": 100.0 * float(np.mean(ap["ead"] / (ap["ead"] + ap["other_ord"]))),
                "mean_monthly_remit_eur": float(np.mean(m_eur)),
            }
        meta = {"gamma": gh.tolist(), "detail": det}
    elif mode == "direct":
        out = {p: 100.0 * float(np.sum(0.25 * data["active"][p]["wage"]) * ann / 1000.0) / float(np.sum(data["active"][p]["ead"])) for p in POOLS}
        pq_h = np.zeros_like(q_obs)
        for q in range(n_q):
            pq_h[q] = np.bincount(w_emp, weights=0.25 * w_wage, minlength=n_emp)
        meta = {}
    elif mode == "reflex":
        out, pq_h = {}, np.zeros_like(q_obs)
        for pi, p in enumerate(POOLS):
            em = g["emp_pool_idx"] == pi
            rate = float(np.mean(obs_m[:, em].sum(axis=1)) / np.sum(g["batch_savo_ead"][em]))
            out[p] = 100.0 * (rate * ann / 1000.0)
            pq_h[:, em] = rate * g["batch_savo_ead"][None, em]
        meta = {}
    elif mode == "rigorous_no_etuoik_firstcut":
        opt = least_squares(lambda gm: (_pred_q(gm, use_et=False) - q_obs).ravel(), x0=np.full(4, 0.20), bounds=(0.02, 0.60))
        gh = opt.x
        pq_h = _pred_q(gh, use_et=False)
        out = {p: 100.0 * float(np.sum(garn_monthly(data["active"][p]["wage"], np.zeros_like(data["active"][p]["etuoik"]), data["active"][p]["ead"], data["active"][p]["other_ord"], data["active"][p]["sec"], gh)) * ann / 1000.0) / float(np.sum(data["active"][p]["ead"])) for p in POOLS}
        meta = {}
    elif mode == "ofs_prorata_etuoik":
        opt = least_squares(lambda gm: (_pred_q(gm, use_et=True, prorata_et=True) - q_obs).ravel(), x0=np.full(4, 0.20), bounds=(0.02, 0.60))
        gh = opt.x
        pq_h = _pred_q(gh, use_et=True, prorata_et=True)
        out = {}
        for p in POOLS:
            ap = data["active"][p]
            eq_ead = ap["etuoik"] * HORIZON_M / 1000.0
            m_eur = gh[ap["sec"]] * ap["wage"] * (ap["ead"] / np.maximum(1e-9, ap["ead"] + ap["other_ord"] + eq_ead))
            out[p] = 100.0 * float(np.sum(m_eur) * ann / 1000.0) / float(np.sum(ap["ead"]))
        meta = {}
    elif mode == "cutoff_zero_etuoik_employers":
        clean_e = g["emp_et_share"] < 0.15
        opt = least_squares(lambda gm: (_pred_q(gm, use_et=False)[:, clean_e] - q_obs[:, clean_e]).ravel(), x0=np.full(4, 0.20), bounds=(0.02, 0.60))
        gh = opt.x
        pq_h = _pred_q(gh, use_et=False)
        out = {p: 100.0 * float(np.sum(garn_monthly(data["active"][p]["wage"], np.zeros_like(data["active"][p]["etuoik"]), data["active"][p]["ead"], data["active"][p]["other_ord"], data["active"][p]["sec"], gh)) * ann / 1000.0) / float(np.sum(data["active"][p]["ead"])) for p in POOLS}
        meta = {}
    elif mode == "over_s2":
        # Pure empirical worst-case stress: any debtor with ETUOIK > 0 yields 0, remaining at lowest fitted sector gamma
        _, _, _, gmeta = estimate_s2(data, "golden")
        g_min = np.full(4, float(np.min(gmeta["gamma"])))
        out = {}
        for p in POOLS:
            ap = data["active"][p]
            m_eur = np.where(ap["etuoik"] > 0.0, 0.0, g_min[ap["sec"]] * ap["wage"] * (ap["ead"] / np.maximum(1e-9, ap["ead"] + ap["other_ord"])))
            out[p] = 100.0 * float(np.sum(m_eur) * ann / 1000.0) / float(np.sum(ap["ead"]))
        pq_h = np.zeros_like(q_obs)
        for q in range(n_q):
            wc = np.where(g["w_etuoik_q"][q] > 0.0, 0.0, g_min[w_sec] * w_wage * (w_ead / np.maximum(1e-9, w_ead + g["w_other_q"][q])))
            pq_h[q] = np.bincount(w_emp, weights=wc, minlength=n_emp)
        meta = {}
    else:
        raise ValueError(mode)

    # Indirect F2 falsification on heavy-ETUOIK employer batches (observable emp_et_share >= 0.60)
    hi_et = g["emp_et_share"] >= 0.60
    f2_bias = 100.0 * abs(float(np.mean(pq_h[:, hi_et] - q_obs[:, hi_et]) / np.mean(q_obs[:, hi_et])))
    f2_rmse = 100.0 * float(np.sqrt(np.mean(((pq_h[:, hi_et] - q_obs[:, hi_et]) / np.maximum(1.0, np.mean(q_obs[:, hi_et]))) ** 2)))
    return out, f2_bias, f2_rmse, meta


def estimate_s3(data, mode="golden"):
    r_mo = data["monthly_r"]
    pv_map, det = {}, {}
    for p in POOLS:
        c = data["courts"][p]
        qa_start = np.concatenate([[c["qa_init"]], c["qa"][:-1]]).astype(float)
        qb_start = np.concatenate([[c["qb_init"]], c["qb"][:-1]]).astype(float)
        qtot_start = qa_start + qb_start
        ha = c["a2b"] / np.maximum(1.0, qa_start)
        hb = c["bout"] / np.maximum(1.0, qb_start)
        h1 = c["bout"] / np.maximum(1.0, qtot_start)
        m_idx = np.arange(len(ha), dtype=float)
        m_max = float(m_idx[-1])

        if mode in ("golden", "ewma_hl6"):
            w = 0.5 ** ((m_max - m_idx) / 6.0)
            ma, mb = float(np.average(ha, weights=w)), float(np.average(hb, weights=w))
            pv = pv_two_stage(ma, mb, r_mo)
        elif mode == "ewma_hl4":
            w = 0.5 ** ((m_max - m_idx) / 4.0)
            ma, mb = float(np.average(ha, weights=w)), float(np.average(hb, weights=w))
            pv = pv_two_stage(ma, mb, r_mo)
        elif mode == "ewma_hl8":
            w = 0.5 ** ((m_max - m_idx) / 8.0)
            ma, mb = float(np.average(ha, weights=w)), float(np.average(hb, weights=w))
            pv = pv_two_stage(ma, mb, r_mo)
        elif mode == "recent_12m_ratio":
            ma = float(np.sum(c["a2b"][-12:]) / np.sum(qa_start[-12:]))
            mb = float(np.sum(c["bout"][-12:]) / np.sum(qb_start[-12:]))
            pv = pv_two_stage(ma, mb, r_mo)
        elif mode == "recent_6m_ratio":
            ma = float(np.sum(c["a2b"][-6:]) / np.sum(qa_start[-6:]))
            mb = float(np.sum(c["bout"][-6:]) / np.sum(qb_start[-6:]))
            pv = pv_two_stage(ma, mb, r_mo)
        elif mode == "recent_10m_2026":
            ma = float(np.sum(c["a2b"][-10:]) / np.sum(qa_start[-10:]))
            mb = float(np.sum(c["bout"][-10:]) / np.sum(qb_start[-10:]))
            pv = pv_two_stage(ma, mb, r_mo)
        elif mode == "post_break_2024_2026":
            ma = float(np.sum(c["a2b"][-34:]) / np.sum(qa_start[-34:]))
            mb = float(np.sum(c["bout"][-34:]) / np.sum(qb_start[-34:]))
            pv = pv_two_stage(ma, mb, r_mo)
        elif mode == "post_break_2025_2026":
            ma = float(np.sum(c["a2b"][-22:]) / np.sum(qa_start[-22:]))
            mb = float(np.sum(c["bout"][-22:]) / np.sum(qb_start[-22:]))
            pv = pv_two_stage(ma, mb, r_mo)
        elif mode == "direct":
            ma, mb, pv = 1.0, 1.0, 1.0
        elif mode == "reflex":
            v = float(np.sum(c["bout"]) / np.sum(qtot_start))
            ma, mb, pv = v, v, pv_one_stage(v, r_mo)
        elif mode == "rigorous_recent_1stage":
            w = 0.5 ** ((m_max - m_idx) / 6.0)
            v = float(np.average(h1, weights=w))
            ma, mb, pv = v, v, pv_one_stage(v, r_mo)
        elif mode == "ofs_recent_12m_1stage":
            v = float(np.sum(c["bout"][-12:]) / np.sum(qtot_start[-12:]))
            ma, mb, pv = v, v, pv_one_stage(v, r_mo)
        elif mode == "cutoff_min_stage_1stage":
            v = float(np.sum(c["bout"][-12:]) / np.sum(qtot_start[-12:]))
            ma, mb, pv = 2.0 * v, 2.0 * v, pv_two_stage(2.0 * v, 2.0 * v, r_mo)
        elif mode == "over_s3":
            # Pure empirical worst-case stress: slowest observed stage clearing rate applied to both stages
            w = 0.5 ** ((m_max - m_idx) / 6.0)
            ma_g, mb_g = float(np.average(ha, weights=w)), float(np.average(hb, weights=w))
            m_low = min(ma_g, mb_g)
            ma, mb, pv = m_low, m_low, pv_two_stage(m_low, m_low, r_mo)
        else:
            raise ValueError(mode)

        pv_map[p] = pv
        det[p] = {
            "mu_a": ma, "mu_b": mb, "pv_24m": pv, "pv_24m_pct": 100.0 * pv,
            "qa_init": int(c["qa_init"]), "qb_init": int(c["qb_init"]),
            "qa_oct2026": int(c["qa"][-1]), "qb_oct2026": int(c["qb"][-1]),
            "qtot_oct2026": int(c["qtot"][-1]),
            "mean_a2b_2026": float(np.mean(c["a2b"][-10:])),
            "mean_bout_2026": float(np.mean(c["bout"][-10:])),
        }

    # Indirect F3 falsification on TAMP-PIRK 2026 Stage A->B transition throughput vs implied monthly transition flow
    ct = data["courts"]["TAMP-PIRK"]
    obs_a2b = float(np.mean(ct["a2b"][-10:]))
    qa_26 = float(np.mean(ct["qa"][-10:]))
    qtot_26 = float(np.mean(ct["qtot"][-10:]))
    if mode in ("golden", "ewma_hl6", "ewma_hl4", "ewma_hl8", "recent_12m_ratio", "recent_6m_ratio", "recent_10m_2026", "post_break_2024_2026", "post_break_2025_2026", "over_s3"):
        pred_a2b = det["TAMP-PIRK"]["mu_a"] * qa_26
    elif mode == "direct":
        pred_a2b = qtot_26
    else:
        pred_a2b = det["TAMP-PIRK"]["mu_a"] * qtot_26
    f3_err_pct = 100.0 * abs(pred_a2b - obs_a2b) / obs_a2b
    return pv_map, f3_err_pct, det


def assemble(c1, c2, c3):
    net = {p: float(c1[p] * c3[p] + c2[p]) for p in POOLS}
    figs = {
        "C1_kuop_coll_realization_pct": float(c1["KUOP-SAVO"]),
        "C2_joen_garn_pv_pct": float(c2["JOEN-KARJ"]),
        "C3_tamp_court_pv_pct": float(100.0 * c3["TAMP-PIRK"]),
    }
    for p in POOLS:
        figs[f"A_{p.replace('-', '_')}"] = net[p]
    figs["A_portfolio_mean_recovery_pct"] = float(np.mean([net[p] for p in POOLS]))
    figs["A_total_shortfall_pp"] = float(sum(max(0.0, HURDLE_LEGAL - net[p]) for p in POOLS))
    return net, figs


def solve_all(target_dir=TARGET_DIR):
    data = load_pack(target_dir)
    c1_g, f1_b, f1_r, s1_meta = estimate_s1(data, "golden")
    c2_g, f2_b, f2_r, s2_meta = estimate_s2(data, "golden")
    c3_g, f3_e, s3_det = estimate_s3(data, "golden")
    gold_m, gold_f = assemble(c1_g, c2_g, c3_g)
    gold_tiers = {p: tier_of(gold_m[p]) for p in POOLS}
    gold_rank = sorted(POOLS, key=lambda p: gold_m[p], reverse=True)

    s1_vars = ["nls_rel", "nls_unwt", "huber", "lad_l1", "recent_36m", "trimmed_5pct"]
    s2_vars = ["golden", "nls_eadwt", "huber", "soft_l1", "recent_2025_2026", "full_quarters_ex_q4"]
    s3_vars = ["ewma_hl6", "ewma_hl4", "recent_12m_ratio", "recent_6m_ratio", "post_break_2024_2026", "post_break_2025_2026"]

    s1_c = {m: estimate_s1(data, m)[0] for m in s1_vars}
    s2_c = {m: estimate_s2(data, m)[0] for m in s2_vars}
    s3_c = {m: estimate_s3(data, m)[0] for m in s3_vars}

    oat_variants = {}
    for m in s1_vars:
        oat_variants[f"S1_{m}"] = assemble(s1_c[m], c2_g, c3_g)[1]
    for m in s2_vars:
        oat_variants[f"S2_{m}"] = assemble(c1_g, s2_c[m], c3_g)[1]
    for m in s3_vars:
        oat_variants[f"S3_{m}"] = assemble(c1_g, c2_g, s3_c[m])[1]

    cart_min = {fid: float("inf") for fid in gold_f}
    cart_max = {fid: float("-inf") for fid in gold_f}
    cart_flips = 0
    cart_rank_swaps = 0
    cart_n = 0
    for m1 in s1_vars:
        for m2 in s2_vars:
            for m3 in s3_vars:
                mv, fv = assemble(s1_c[m1], s2_c[m2], s3_c[m3])
                cart_n += 1
                if {p: tier_of(mv[p]) for p in POOLS} != gold_tiers:
                    cart_flips += 1
                if sorted(POOLS, key=lambda p: mv[p], reverse=True) != gold_rank:
                    cart_rank_swaps += 1
                for fid, val in fv.items():
                    cart_min[fid] = min(cart_min[fid], val)
                    cart_max[fid] = max(cart_max[fid], val)

    def _pack_route(m1, m2, m3):
        a1, e1b, e1r, _ = estimate_s1(data, m1)
        a2, e2b, e2r, _ = estimate_s2(data, m2)
        a3, e3, _ = estimate_s3(data, m3)
        mv, fv = assemble(a1, a2, a3)
        return {
            "c1": a1, "c2": a2, "c3": a3, "margins": mv, "figures": fv,
            "tiers": {p: tier_of(mv[p]) for p in POOLS},
            "f1_bias": e1b, "f1_rmse": e1r, "f2_bias": e2b, "f2_rmse": e2r, "f3_err": e3,
            "fal_sum": e1b + e2b + e3,
        }

    routes = {
        "golden": _pack_route("golden", "golden", "golden"),
        "rigorous": _pack_route("rigorous_linear_equity", "rigorous_no_etuoik_firstcut", "rigorous_recent_1stage"),
        "reflex": _pack_route("reflex", "reflex", "reflex"),
        "direct": _pack_route("direct", "direct", "direct"),
        "ofs_s1": _pack_route("ofs_single_alpha_no_prior", "golden", "golden"),
        "ofs_s2": _pack_route("golden", "ofs_prorata_etuoik", "golden"),
        "ofs_s3": _pack_route("golden", "golden", "ofs_recent_12m_1stage"),
        "ofs_all": _pack_route("ofs_single_alpha_no_prior", "ofs_prorata_etuoik", "ofs_recent_12m_1stage"),
        "cutoff": _pack_route("cutoff_clean_bundles_only", "cutoff_zero_etuoik_employers", "cutoff_min_stage_1stage"),
        "over_all": _pack_route("over_s1", "over_s2", "over_s3"),
    }

    return {
        "data": data, "c1": c1_g, "c2": c2_g, "c3": c3_g,
        "margins": gold_m, "figures": gold_f, "tiers": gold_tiers,
        "s1_meta": s1_meta, "s2_meta": s2_meta, "s3_det": s3_det,
        "oat_variants": oat_variants, "cart_min": cart_min, "cart_max": cart_max,
        "cart_n": cart_n, "cart_flips": cart_flips, "cart_rank_swaps": cart_rank_swaps,
        "routes": routes,
    }


if __name__ == "__main__":
    r = solve_all()
    print("Golden recoveries:", {p: round(r["margins"][p], 2) for p in sorted(POOLS, key=lambda x: r["margins"][x], reverse=True)})
    print(f"C1={r['figures']['C1_kuop_coll_realization_pct']:.2f}%, C2={r['figures']['C2_joen_garn_pv_pct']:.2f}%, C3={r['figures']['C3_tamp_court_pv_pct']:.2f}%")
    print(f"Cart flips: {r['cart_flips']}/{r['cart_n']} | rank swaps: {r['cart_rank_swaps']}/{r['cart_n']}")
    print(f"Falsification sum: gold={r['routes']['golden']['fal_sum']:.2f}, rig={r['routes']['rigorous']['fal_sum']:.2f}, ref={r['routes']['reflex']['fal_sum']:.2f}, ofs={r['routes']['ofs_all']['fal_sum']:.2f}")
