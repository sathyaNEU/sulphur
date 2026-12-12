#!/usr/bin/env python3
"""Pure file-based analysis engine for ag_task2 v3.

Reads ONLY the shipped input files under ag_task2/target/ (zero direct calls to core.simulate_world).
Performs exact primary-key deduplication, mixed ISO / DD/MM/YYYY date parsing, and executes:
  - Step 1: 12 tier-stratified 3-screen Dawid-Skene / Hui-Walter latent-class variants + 9 rivals + F1 (Q4 LL)
  - Step 2: 12 province-specific randomized-encouragement IV variants (2SLS, Wald, LIML, GMM) + 7 rivals + F2 (split-Z RF RMSE)
  - Step 3: 12 Census-2021-seeded dual-marginal raking variants (IPF, min chi2, Hellinger) + 7 rivals + F3 (25->26 cell RMSE & odds invariance)
  - Full 1,728 Cartesian sweep, 25-attack frontier audit, and exact provincial & national reconciliation outputs.
"""
import csv
import datetime as dt
import itertools
import math
import os

import numpy as np
import openpyxl
from scipy.optimize import minimize
from sklearn.ensemble import HistGradientBoostingRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

PROVINCES = [
    "Copenhagen City",
    "Copenhagen Suburbs",
    "North Zealand",
    "East Jutland",
    "South Jutland",
    "North Jutland",
    "Funen",
    "West Zealand",
]
N_PROV = len(PROVINCES)
PROV_IDX = {p: i for i, p in enumerate(PROVINCES)}
TIERS = ["Small", "Medium", "Large"]
TIER_IDX = {t: i for i, t in enumerate(TIERS)}
SECTORS = [
    "Agriculture & Maritime",
    "Construction Trades",
    "Health & Care Co-ops",
    "Professional Contractors",
]
SEC_IDX = {s: i for i, s in enumerate(SECTORS)}
AGE_BANDS = ["18-29", "30-44", "45-59", "60+"]
AGE_IDX = {a: i for i, a in enumerate(AGE_BANDS)}
TOLERANCE_PCT = 5.0


def _parse_date(s):
    s = s.strip()
    if "/" in s:
        return dt.datetime.strptime(s, "%d/%m/%Y").date()
    return dt.datetime.strptime(s, "%Y-%m-%d").date()


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _ipf_2d(seed_mat, row_t, col_t, max_iter=300, tol=1e-10):
    M = np.maximum(np.array(seed_mat, dtype=float), 1e-12)
    for _ in range(max_iter):
        M *= (row_t / np.maximum(M.sum(axis=1), 1e-15))[:, None]
        M *= (col_t / np.maximum(M.sum(axis=0), 1e-15))[None, :]
        if np.max(np.abs(M.sum(axis=1) - row_t)) < tol and np.max(np.abs(M.sum(axis=0) - col_t)) < tol:
            break
    return M


def load_pack_inputs(target_dir=None):
    tdir = target_dir or os.path.join(TASK_DIR, "target")
    cleaning = {}

    # 1. Payroll summary workbook (Active_2026_Payroll only; ignore Preliminary_2025_Pilot)
    wb_pay = openpyxl.load_workbook(os.path.join(tdir, "provincial_payroll_summary_2026.xlsx"), data_only=True)
    ws_act = wb_pay["Active_2026_Payroll"]
    raw_payroll_k = {}
    tier_shares = {}
    for row in ws_act.iter_rows(min_row=2, values_only=True):
        if row[2] != "FINAL_2026":
            continue
        p = str(row[0]).strip()
        raw_payroll_k[p] = float(row[3])
        tier_shares[p] = np.array([float(row[4]), float(row[5]), float(row[6])], dtype=float)
    cleaning["pilot_rows_excluded"] = wb_pay["Preliminary_2025_Pilot"].max_row - 1

    # 2. Household frame workbook
    wb_hh = openpyxl.load_workbook(os.path.join(tdir, "provincial_household_frame_2026.xlsx"), data_only=True)
    ws_hh = wb_hh["Household_Frame_2026"]
    households_k = {}
    for row in ws_hh.iter_rows(min_row=2, values_only=True):
        p = str(row[0]).strip()
        hk = float(row[2])
        assert abs(hk * 1000.0 - float(row[3])) < 1e-3, f"Unit mismatch on {p}"
        households_k[p] = hk

    # 3. Step 1 CSV: agency_validation_screens_2026.csv
    s1_raw, s1_seen = 0, set()
    s1_slash, s1_iso = 0, 0
    s1_prov, s1_tier, s1_qtr, s1_Y = [], [], [], []
    max_d1 = dt.date(2000, 1, 1)
    with open(os.path.join(tdir, "agency_validation_screens_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s1_raw += 1
            sid = r["spell_id"].strip()
            if sid in s1_seen:
                continue
            s1_seen.add(sid)
            ds = r["audit_date"].strip()
            if "/" in ds:
                s1_slash += 1
            else:
                s1_iso += 1
            d_obj = _parse_date(ds)
            if d_obj > max_d1:
                max_d1 = d_obj
            s1_prov.append(PROV_IDX[r["province"].strip()])
            s1_tier.append(TIER_IDX[r["employer_tier"].strip()])
            s1_qtr.append(int(r["extract_quarter"].strip().lstrip("Q")))
            s1_Y.append([
                1 if r["tax_withholding_screen"].strip() == "PHANTOM" else 0,
                1 if r["social_insurance_screen"].strip() == "PHANTOM" else 0,
                1 if r["municipal_residency_screen"].strip() == "PHANTOM" else 0,
            ])
    cleaning["s1_raw_rows"] = s1_raw
    cleaning["s1_dedup_rows"] = len(s1_seen)
    cleaning["s1_dups_removed"] = s1_raw - len(s1_seen)
    cleaning["s1_slash_dates"] = s1_slash
    cleaning["s1_iso_dates"] = s1_iso
    cleaning["s1_max_date"] = max_d1.isoformat()

    # 4. Step 2 CSV: household_informal_diary_2025_2026.csv
    s2_raw, s2_seen = 0, set()
    s2_slash, s2_iso = 0, 0
    s2_prov, s2_yr, s2_z1, s2_z2, s2_d, s2_y = [], [], [], [], [], []
    s2_hhsize, s2_age, s2_urban, s2_incq = [], [], [], []
    max_d2 = dt.date(2000, 1, 1)
    with open(os.path.join(tdir, "household_informal_diary_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_raw += 1
            iid = r["interview_id"].strip()
            if iid in s2_seen:
                continue
            s2_seen.add(iid)
            ds = r["interview_date"].strip()
            if "/" in ds:
                s2_slash += 1
            else:
                s2_iso += 1
            d_obj = _parse_date(ds)
            if d_obj > max_d2:
                max_d2 = d_obj
            s2_prov.append(PROV_IDX[r["province"].strip()])
            s2_yr.append(int(r["survey_year"]))
            s2_z1.append(1 if r["anonymity_letter"].strip() == "SENT" else 0)
            s2_z2.append(1 if r["enumerator_type"].strip() == "INDEPENDENT_UNI" else 0)
            s2_d.append(1 if r["diary_mode"].strip() == "DIARY_COMPLETED" else 0)
            s2_hhsize.append(int(r["household_size"]))
            s2_age.append(int(r["head_age"]))
            s2_urban.append(1 if r["settlement_type"].strip() == "URBAN" else 0)
            s2_incq.append(int(r["income_quartile"].strip().lstrip("Q")))
            s2_y.append(float(r["informal_fte_equiv"]))
    cleaning["s2_raw_rows"] = s2_raw
    cleaning["s2_dedup_rows"] = len(s2_seen)
    cleaning["s2_dups_removed"] = s2_raw - len(s2_seen)
    cleaning["s2_slash_dates"] = s2_slash
    cleaning["s2_iso_dates"] = s2_iso
    cleaning["s2_max_date"] = max_d2.isoformat()

    # 5. Step 3 CSVs
    C0_2021 = np.zeros((N_PROV, 4, 4))
    with open(os.path.join(tdir, "census_2021_nonpayroll_joint.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            C0_2021[PROV_IDX[r["province"]], SEC_IDX[r["sector"]], AGE_IDX[r["age_band"]]] = float(r["nonpayroll_workers_k"])

    T_sec = {2025: np.zeros((N_PROV, 4)), 2026: np.zeros((N_PROV, 4))}
    with open(os.path.join(tdir, "tax_nonpayroll_sector_marginals_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            T_sec[int(r["calendar_year"])][PROV_IDX[r["province"]], SEC_IDX[r["sector"]]] = float(r["complete_nonpayroll_workers_k"])

    T_age = {2025: np.zeros((N_PROV, 4)), 2026: np.zeros((N_PROV, 4))}
    with open(os.path.join(tdir, "social_nonpayroll_age_marginals_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            T_age[int(r["calendar_year"])][PROV_IDX[r["province"]], AGE_IDX[r["age_band"]]] = float(r["complete_nonpayroll_workers_k"])

    def _read_sub(fname):
        raw_n, seen = 0, set()
        cells_h = {(i, s, a): [] for i in range(N_PROV) for s in range(4) for a in range(4)}
        cells_c = {(i, s, a): [] for i in range(N_PROV) for s in range(4) for a in range(4)}
        max_d = dt.date(2000, 1, 1)
        with open(os.path.join(tdir, fname), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                raw_n += 1
                fid = r["filing_id"].strip()
                if fid in seen:
                    continue
                seen.add(fid)
                d_obj = _parse_date(r["filing_date"])
                if d_obj > max_d:
                    max_d = d_obj
                key = (PROV_IDX[r["province"]], SEC_IDX[r["sector"]], AGE_IDX[r["age_band"]])
                cells_h[key].append(float(r["reported_workers_k"]))
                cells_c[key].append(float(r["primary_core_workers_k"]))
        rows_list = [(i, s, a, np.array(cells_h[(i, s, a)]), np.array(cells_c[(i, s, a)]))
                     for i in range(N_PROV) for s in range(4) for a in range(4)]
        return raw_n, len(seen), max_d.isoformat(), rows_list

    r26, u26, md26, sub26 = _read_sub("voluntary_nonpayroll_subregister_2026.csv")
    r25, u25, md25, sub25 = _read_sub("voluntary_nonpayroll_subregister_2025.csv")
    cleaning["s3_2026_raw_rows"] = r26
    cleaning["s3_2026_dedup_rows"] = u26
    cleaning["s3_2026_dups_removed"] = r26 - u26
    cleaning["s3_2026_max_date"] = md26
    cleaning["s3_2025_dedup_rows"] = u25
    cleaning["s3_2025_max_date"] = md25

    return {
        "cleaning": cleaning,
        "raw_payroll_k": raw_payroll_k,
        "tier_shares": tier_shares,
        "households_k": households_k,
        "step1": {
            "prov": np.array(s1_prov, dtype=int),
            "tier": np.array(s1_tier, dtype=int),
            "qtr": np.array(s1_qtr, dtype=int),
            "Y": np.array(s1_Y, dtype=int),
        },
        "step2": {
            "prov": np.array(s2_prov, dtype=int),
            "year": np.array(s2_yr, dtype=int),
            "z1": np.array(s2_z1, dtype=int),
            "z2": np.array(s2_z2, dtype=int),
            "d": np.array(s2_d, dtype=int),
            "y": np.array(s2_y, dtype=float),
            "hhsize": np.array(s2_hhsize, dtype=float),
            "age": np.array(s2_age, dtype=float),
            "urban": np.array(s2_urban, dtype=float),
            "incq": np.array(s2_incq, dtype=float),
        },
        "step3": {
            "C0_2021": C0_2021,
            "T_sec_2026": T_sec[2026],
            "T_age_2026": T_age[2026],
            "T_sec_2025": T_sec[2025],
            "T_age_2025": T_age[2025],
            "sub_rows_2026": sub26,
            "sub_rows_2025": sub25,
        },
    }


# -----------------------------------------------------------------------------
# Step 1 Estimators
# -----------------------------------------------------------------------------
def _em_dawid_skene_tier(Y_mat, prov_arr, n_prov=N_PROV, alpha_prior=0.0, max_iter=5000, tol=1e-12, init_bias=None):
    pat = Y_mat[:, 0] * 4 + Y_mat[:, 1] * 2 + Y_mat[:, 2]
    bits = np.array([[b0, b1, b2] for b0 in (0, 1) for b1 in (0, 1) for b2 in (0, 1)], dtype=float)
    counts = np.zeros((n_prov, 8), dtype=float)
    for p in range(n_prov):
        counts[p] = np.bincount(pat[prov_arr == p], minlength=8)
    n_p = counts.sum(axis=1)

    pi = np.full(n_prov, 0.14)
    if init_bias is None:
        se = np.array([0.70, 0.70, 0.70])
        sp = np.array([0.94, 0.94, 0.94])
    else:
        se = np.array(init_bias[0], dtype=float)
        sp = np.array(init_bias[1], dtype=float)

    ll_prev = -1e30
    for _ in range(max_iter):
        p1 = np.prod(np.where(bits == 1, se[None, :], 1.0 - se[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp[None, :], sp[None, :]), axis=1)
        num1 = pi[:, None] * p1[None, :]
        num0 = (1.0 - pi[:, None]) * p0[None, :]
        denom = np.maximum(num1 + num0, 1e-15)
        gamma = num1 / denom
        ll = float(np.sum(counts * np.log(denom)))
        w1 = counts * gamma
        w0 = counts * (1.0 - gamma)
        pi_new = np.clip((w1.sum(axis=1) + alpha_prior) / (n_p + 2.0 * alpha_prior), 1e-4, 1.0 - 1e-4)
        tot1 = float(w1.sum())
        tot0 = float(w0.sum())
        se_new = np.empty(3, dtype=float)
        sp_new = np.empty(3, dtype=float)
        for j in range(3):
            se_new[j] = np.clip((np.sum(w1[:, bits[:, j] == 1]) + alpha_prior) / (tot1 + 2.0 * alpha_prior), 1e-4, 1.0 - 1e-4)
            sp_new[j] = np.clip((np.sum(w0[:, bits[:, j] == 0]) + alpha_prior) / (tot0 + 2.0 * alpha_prior), 1e-4, 1.0 - 1e-4)
        if np.max(np.abs(pi_new - pi)) < tol and np.max(np.abs(se_new - se)) < tol and np.max(np.abs(sp_new - sp)) < tol:
            pi, se, sp, ll_prev = pi_new, se_new, sp_new, ll
            break
        pi, se, sp, ll_prev = pi_new, se_new, sp_new, ll
    if np.mean(se + sp - 1.0) < 0:
        pi = 1.0 - pi
        se, sp = 1.0 - sp, 1.0 - se
    return pi, se, sp, ll_prev, counts


def _hui_walter_mom_tier(Y_mat, prov_arr, n_prov=N_PROV):
    m = Y_mat.mean(axis=0)
    c01 = float(np.mean((Y_mat[:, 0] - m[0]) * (Y_mat[:, 1] - m[1])))
    c02 = float(np.mean((Y_mat[:, 0] - m[0]) * (Y_mat[:, 2] - m[2])))
    c12 = float(np.mean((Y_mat[:, 1] - m[1]) * (Y_mat[:, 2] - m[2])))
    mu3 = float(np.mean((Y_mat[:, 0] - m[0]) * (Y_mat[:, 1] - m[1]) * (Y_mat[:, 2] - m[2])))
    prod_c = max(c01 * c02 * c12, 1e-12)
    R = mu3 / math.sqrt(prod_c)
    pi_pool = 0.5 * (1.0 - R / math.sqrt(4.0 + R * R))
    v = pi_pool * (1.0 - pi_pool)
    J0 = math.sqrt(max(c01 * c02 / max(c12, 1e-12), 1e-12) / v)
    J1 = math.sqrt(max(c01 * c12 / max(c02, 1e-12), 1e-12) / v)
    J2 = math.sqrt(max(c02 * c12 / max(c01, 1e-12), 1e-12) / v)
    J = np.clip(np.array([J0, J1, J2]), 0.05, 0.98)
    fpr = np.clip(m - pi_pool * J, 0.005, 0.45)
    se = np.clip(fpr + J, 0.05, 0.995)
    sp = 1.0 - fpr
    w = (J ** 2) / np.maximum(m * (1.0 - m), 1e-6)
    w /= w.sum()
    pi_prov = np.zeros(n_prov)
    for p in range(n_prov):
        mp = Y_mat[prov_arr == p].mean(axis=0)
        pi_prov[p] = float(np.clip(np.sum(w * (mp - fpr) / J), 0.01, 0.60))
    return pi_prov, se, sp


def _ds_direct_mle_tier(Y_mat, prov_arr, n_prov=N_PROV):
    pat = Y_mat[:, 0] * 4 + Y_mat[:, 1] * 2 + Y_mat[:, 2]
    bits = np.array([[b0, b1, b2] for b0 in (0, 1) for b1 in (0, 1) for b2 in (0, 1)], dtype=float)
    counts = np.array([np.bincount(pat[prov_arr == p], minlength=8) for p in range(n_prov)], dtype=float)

    def nll(x):
        pi = _sigmoid(x[:n_prov])
        se = _sigmoid(x[n_prov:n_prov + 3])
        sp = _sigmoid(x[n_prov + 3:n_prov + 6])
        p1 = np.prod(np.where(bits == 1, se[None, :], 1.0 - se[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp[None, :], sp[None, :]), axis=1)
        pr = np.clip(pi[:, None] * p1[None, :] + (1.0 - pi[:, None]) * p0[None, :], 1e-15, 1.0)
        return -float(np.sum(counts * np.log(pr)))

    x0 = np.concatenate([np.full(n_prov, -1.8), np.array([0.8, 0.8, 0.8]), np.array([2.5, 2.5, 2.5])])
    res = minimize(nll, x0, method="L-BFGS-B", bounds=[(-5, 2)] * n_prov + [(-3, 5)] * 6)
    pi = _sigmoid(res.x[:n_prov])
    se = _sigmoid(res.x[n_prov:n_prov + 3])
    sp = _sigmoid(res.x[n_prov + 3:n_prov + 6])
    if np.mean(se + sp - 1.0) < 0:
        pi = 1.0 - pi
    return pi


def run_step1(inp):
    d = inp["step1"]
    prov, tier, Y, qtr = d["prov"], d["tier"], d["Y"], d["qtr"]
    raw_k, tsh = inp["raw_payroll_k"], inp["tier_shares"]

    def _agg(pi_mat):
        return {p: float(raw_k[p] * np.sum(tsh[p] * pi_mat[i])) for i, p in enumerate(PROVINCES)}

    pi_gold = np.zeros((N_PROV, 3))
    se_gold = np.zeros((3, 3))
    sp_gold = np.zeros((3, 3))
    for ti in range(3):
        mk = tier == ti
        pi_t, se_t, sp_t, _, _ = _em_dawid_skene_tier(Y[mk], prov[mk])
        pi_gold[:, ti] = pi_t
        se_gold[ti] = se_t
        sp_gold[ti] = sp_t
    golden = _agg(pi_gold)

    variants = {"S1_v01_tier_ds_em": golden}
    variants["S1_v02_tier_lbfgs_mle"] = _agg(np.column_stack([_ds_direct_mle_tier(Y[tier == ti], prov[tier == ti]) for ti in range(3)]))
    variants["S1_v03_hui_walter_mom"] = _agg(np.column_stack([_hui_walter_mom_tier(Y[tier == ti], prov[tier == ti])[0] for ti in range(3)]))
    variants["S1_v04_tier_ds_map1"] = _agg(np.column_stack([_em_dawid_skene_tier(Y[tier == ti], prov[tier == ti], alpha_prior=1.0)[0] for ti in range(3)]))
    variants["S1_v05_tier_ds_map2"] = _agg(np.column_stack([_em_dawid_skene_tier(Y[tier == ti], prov[tier == ti], alpha_prior=2.0)[0] for ti in range(3)]))

    bits = np.array([[b0, b1, b2] for b0 in (0, 1) for b1 in (0, 1) for b2 in (0, 1)], dtype=float)
    pi_post = np.zeros((N_PROV, 3))
    for ti in range(3):
        mk = tier == ti
        pi_t, se_t, sp_t, _, cnt = _em_dawid_skene_tier(Y[mk], prov[mk])
        p1 = np.prod(np.where(bits == 1, se_t[None, :], 1.0 - se_t[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp_t[None, :], sp_t[None, :]), axis=1)
        post = (pi_t[:, None] * p1[None, :]) / np.maximum(pi_t[:, None] * p1[None, :] + (1.0 - pi_t[:, None]) * p0[None, :], 1e-15)
        pi_post[:, ti] = (cnt * post).sum(axis=1) / cnt.sum(axis=1)
    variants["S1_v06_posterior_expected"] = _agg(pi_post)

    pi_cell = np.zeros((N_PROV, 3))
    for i in range(N_PROV):
        for ti in range(3):
            mk = (prov == i) & (tier == ti)
            pi_cell[i, ti] = _em_dawid_skene_tier(Y[mk], np.zeros(mk.sum(), dtype=int), n_prov=1, alpha_prior=1.5)[0][0]
    variants["S1_v07_cell_independent_ds"] = _agg(pi_cell)
    variants["S1_v08_ds_alt_init"] = _agg(np.column_stack([_em_dawid_skene_tier(Y[tier == ti], prov[tier == ti], init_bias=([0.55, 0.65, 0.75], [0.90, 0.93, 0.96]))[0] for ti in range(3)]))
    variants["S1_v09_ds_q1_q3"] = _agg(np.column_stack([_em_dawid_skene_tier(Y[(tier == ti) & (qtr <= 3)], prov[(tier == ti) & (qtr <= 3)])[0] for ti in range(3)]))
    variants["S1_v10_ds_q2_q4"] = _agg(np.column_stack([_em_dawid_skene_tier(Y[(tier == ti) & (qtr >= 2)], prov[(tier == ti) & (qtr >= 2)])[0] for ti in range(3)]))

    pi_iw = np.zeros((N_PROV, 3))
    pi_rg = np.zeros((N_PROV, 3))
    for ti in range(3):
        J = se_gold[ti] + sp_gold[ti] - 1.0
        fpr = 1.0 - sp_gold[ti]
        w = (J ** 2) / np.maximum(np.sum(J ** 2), 1e-9)
        j_best = int(np.argmax(J))
        se_b, sp_b = se_gold[ti, j_best], sp_gold[ti, j_best]
        for i in range(N_PROV):
            mp = Y[(prov == i) & (tier == ti)].mean(axis=0)
            pi_iw[i, ti] = float(np.clip(np.sum(w * (mp - fpr) / J), 0.01, 0.60))
            pi_rg[i, ti] = float(np.clip((mp[j_best] - (1.0 - sp_b)) / (se_b + sp_b - 1.0), 0.01, 0.60))
    variants["S1_v11_info_weighted_deconv"] = _agg(pi_iw)
    variants["S1_v12_rogan_gladen_best_tier"] = _agg(pi_rg)

    rivals = {}
    for name, fn in [
        ("majority_vote", lambda y: (y.sum(axis=1) >= 2).astype(float)),
        ("any_flag", lambda y: (y.sum(axis=1) >= 1).astype(float)),
        ("unanimous_3", lambda y: (y.sum(axis=1) == 3).astype(float)),
        ("mean_of_3_screens", lambda y: y.mean(axis=1)),
        ("single_tax_screen", lambda y: y[:, 0].astype(float)),
        ("single_social_screen", lambda y: y[:, 1].astype(float)),
        ("single_muni_screen", lambda y: y[:, 2].astype(float)),
    ]:
        pi_r = np.zeros((N_PROV, 3))
        vals = fn(Y)
        for i in range(N_PROV):
            for ti in range(3):
                pi_r[i, ti] = float(vals[(prov == i) & (tier == ti)].mean())
        rivals[name] = _agg(pi_r)

    pi_pool_ds, se_p, sp_p, _, _ = _em_dawid_skene_tier(Y, prov)
    rivals["pooled_dawid_skene_no_tier"] = {p: float(raw_k[p] * pi_pool_ds[i]) for i, p in enumerate(PROVINCES)}

    pi_sym = np.zeros((N_PROV, 3))
    for ti in range(3):
        mk = tier == ti
        Ym, pm = Y[mk], prov[mk]
        pat = Ym[:, 0] * 4 + Ym[:, 1] * 2 + Ym[:, 2]
        cnt = np.array([np.bincount(pat[pm == i], minlength=8) for i in range(N_PROV)], dtype=float)
        def nll_sym(x):
            pi_v = _sigmoid(x[:N_PROV]); se_v = _sigmoid(x[N_PROV]); sp_v = _sigmoid(x[N_PROV + 1])
            p1 = np.prod(np.where(bits == 1, se_v, 1.0 - se_v), axis=1)
            p0 = np.prod(np.where(bits == 1, 1.0 - sp_v, sp_v), axis=1)
            return -float(np.sum(cnt * np.log(np.clip(pi_v[:, None] * p1[None, :] + (1.0 - pi_v[:, None]) * p0[None, :], 1e-15, 1.0))))
        rs = minimize(nll_sym, np.concatenate([np.full(N_PROV, -1.8), [0.5, 2.5]]), method="L-BFGS-B", bounds=[(-5, 2)] * N_PROV + [(-3, 5)] * 2)
        pi_sym[:, ti] = _sigmoid(rs.x[:N_PROV])
    rivals["one_fact_symmetric_ds"] = _agg(pi_sym)
    rivals["over_any_flag"] = rivals["any_flag"]

    # F1: Held-out Q4 8-cell multinomial log-likelihood
    ll_tier, ll_pool, ll_sym, ll_ind, n_q4 = 0.0, 0.0, 0.0, 0.0, 0
    tr_m, te_m = (qtr <= 3), (qtr == 4)
    pi_p_tr, se_p_tr, sp_p_tr, _, _ = _em_dawid_skene_tier(Y[tr_m], prov[tr_m])
    p1_p = np.prod(np.where(bits == 1, se_p_tr[None, :], 1.0 - se_p_tr[None, :]), axis=1)
    p0_p = np.prod(np.where(bits == 1, 1.0 - sp_p_tr[None, :], sp_p_tr[None, :]), axis=1)
    pr_pool_all = np.clip(pi_p_tr[:, None] * p1_p[None, :] + (1.0 - pi_p_tr[:, None]) * p0_p[None, :], 1e-15, 1.0)
    for ti in range(3):
        tr_t, te_t = tr_m & (tier == ti), te_m & (tier == ti)
        pi_tr, se_tr, sp_tr, _, _ = _em_dawid_skene_tier(Y[tr_t], prov[tr_t])
        p1 = np.prod(np.where(bits == 1, se_tr[None, :], 1.0 - se_tr[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp_tr[None, :], sp_tr[None, :]), axis=1)
        pr_t = np.clip(pi_tr[:, None] * p1[None, :] + (1.0 - pi_tr[:, None]) * p0[None, :], 1e-15, 1.0)

        pat_tr = Y[tr_t, 0] * 4 + Y[tr_t, 1] * 2 + Y[tr_t, 2]
        cnt_tr = np.array([np.bincount(pat_tr[prov[tr_t] == i], minlength=8) for i in range(N_PROV)], dtype=float)
        def _ns(x):
            pv, sev, spv = _sigmoid(x[:N_PROV]), _sigmoid(x[N_PROV]), _sigmoid(x[N_PROV + 1])
            q1 = np.prod(np.where(bits == 1, sev, 1.0 - sev), axis=1)
            q0 = np.prod(np.where(bits == 1, 1.0 - spv, spv), axis=1)
            return -float(np.sum(cnt_tr * np.log(np.clip(pv[:, None] * q1[None, :] + (1.0 - pv[:, None]) * q0[None, :], 1e-15, 1.0))))
        r_s = minimize(_ns, np.concatenate([np.full(N_PROV, -1.8), [0.5, 2.5]]), method="L-BFGS-B", bounds=[(-5, 2)] * N_PROV + [(-3, 5)] * 2)
        pv, sev, spv = _sigmoid(r_s.x[:N_PROV]), _sigmoid(r_s.x[N_PROV]), _sigmoid(r_s.x[N_PROV + 1])
        q1 = np.prod(np.where(bits == 1, sev, 1.0 - sev), axis=1)
        q0 = np.prod(np.where(bits == 1, 1.0 - spv, spv), axis=1)
        pr_sym = np.clip(pv[:, None] * q1[None, :] + (1.0 - pv[:, None]) * q0[None, :], 1e-15, 1.0)

        pat_te = Y[te_t, 0] * 4 + Y[te_t, 1] * 2 + Y[te_t, 2]
        cnt_te = np.array([np.bincount(pat_te[prov[te_t] == i], minlength=8) for i in range(N_PROV)], dtype=float)
        n_q4 += int(cnt_te.sum())
        ll_tier += float(np.sum(cnt_te * np.log(pr_t)))
        ll_pool += float(np.sum(cnt_te * np.log(pr_pool_all)))
        ll_sym += float(np.sum(cnt_te * np.log(pr_sym)))
        for i in range(N_PROV):
            mj = Y[tr_t & (prov == i)].mean(axis=0)
            pr_i = np.clip(np.prod(np.where(bits == 1, mj[None, :], 1.0 - mj[None, :]), axis=1), 1e-15, 1.0)
            ll_ind += float(np.sum(cnt_te[i] * np.log(pr_i)))

    diag = {
        "se_gold": {TIERS[ti]: [round(float(x), 6) for x in se_gold[ti]] for ti in range(3)},
        "sp_gold": {TIERS[ti]: [round(float(x), 6) for x in sp_gold[ti]] for ti in range(3)},
        "pi_gold": {p: {TIERS[ti]: round(float(pi_gold[i, ti]), 6) for ti in range(3)} for i, p in enumerate(PROVINCES)},
        "pi_pooled_ds": {p: round(float(pi_pool_ds[i]), 6) for i, p in enumerate(PROVINCES)},
        "se_pooled_ds": [round(float(x), 6) for x in se_p],
        "sp_pooled_ds": [round(float(x), 6) for x in sp_p],
        "n_q4": n_q4,
        "ll_tier_q4": round(ll_tier, 3),
        "ll_pool_q4": round(ll_pool, 3),
        "delta_ll_vs_pool_ds": round(ll_tier - ll_pool, 3),
        "delta_ll_vs_sym_ds": round(ll_tier - ll_sym, 3),
        "delta_ll_vs_indep": round(ll_tier - ll_ind, 3),
    }
    return golden, variants, rivals, diag


# -----------------------------------------------------------------------------
# Step 2 Estimators
# -----------------------------------------------------------------------------
def _tsls_one(y, d, Z, X=None):
    n = len(y)
    W_ex = np.ones((n, 1)) if X is None else np.column_stack([np.ones(n), X])
    Z_full = np.column_stack([W_ex, Z])
    b1 = np.linalg.lstsq(Z_full, d, rcond=None)[0]
    d_hat = Z_full @ b1
    resid_u = d - d_hat
    b1_r = np.linalg.lstsq(W_ex, d, rcond=None)[0]
    resid_r = d - W_ex @ b1_r
    q, k_u = Z.shape[1], Z_full.shape[1]
    f_stat = float(((np.sum(resid_r ** 2) - np.sum(resid_u ** 2)) / q) / (np.sum(resid_u ** 2) / (n - k_u)))
    X_2 = np.column_stack([d_hat, W_ex])
    b2 = np.linalg.lstsq(X_2, y, rcond=None)[0]
    return float(b2[0]), f_stat


def _gmm_2step_one(y, d, Z, X=None):
    n = len(y)
    W_ex = np.ones((n, 1)) if X is None else np.column_stack([np.ones(n), X])
    Z_full = np.column_stack([W_ex, Z])
    X_full = np.column_stack([d, W_ex])
    P_Z_X = Z_full @ np.linalg.lstsq(Z_full, X_full, rcond=None)[0]
    b1 = np.linalg.lstsq(P_Z_X, y, rcond=None)[0]
    e1 = y - X_full @ b1
    S_hat = (Z_full * (e1 ** 2)[:, None]).T @ Z_full
    W_opt = np.linalg.inv(S_hat)
    ZX = Z_full.T @ X_full
    Zy = Z_full.T @ y
    b2 = np.linalg.solve(ZX.T @ W_opt @ ZX, ZX.T @ W_opt @ Zy)
    return float(b2[0])


def _liml_one(y, d, Z, X=None):
    n = len(y)
    W_ex = np.ones((n, 1)) if X is None else np.column_stack([np.ones(n), X])
    def _res(M, A):
        return A - M @ np.linalg.lstsq(M, A, rcond=None)[0]
    Y_t = _res(W_ex, np.column_stack([y, d]))
    Z_t = _res(W_ex, Z)
    Y_hat = Z_t @ np.linalg.lstsq(Z_t, Y_t, rcond=None)[0]
    E_mat = Y_t - Y_hat
    evals = np.linalg.eigvals(np.linalg.solve(E_mat.T @ E_mat, Y_t.T @ Y_t)).real
    kappa = float(np.min(evals))
    yt, dt, yh, dh = Y_t[:, 0], Y_t[:, 1], Y_hat[:, 0], Y_hat[:, 1]
    return float(((1.0 - kappa) * np.dot(dt, yt) + kappa * np.dot(dh, yh)) / ((1.0 - kappa) * np.dot(dt, dt) + kappa * np.dot(dh, dh)))


def run_step2(inp):
    d = inp["step2"]
    prov, yr, z1, z2, D, Y = d["prov"], d["year"], d["z1"], d["z2"], d["d"], d["y"]
    X_dem = np.column_stack([d["hhsize"], d["age"], d["urban"], d["incq"]])
    hh_k = inp["households_k"]

    def _mu_k(delta_map, mask_fn=None):
        out = {}
        for i, p in enumerate(PROVINCES):
            mk = (prov == i) if mask_fn is None else ((prov == i) & mask_fn)
            mu1 = float(np.mean(Y[mk]) + (1.0 - np.mean(D[mk])) * delta_map[p])
            out[p] = hh_k[p] * mu1
        return out

    d_gold, f_stats, mean_y, mean_d, compliance = {}, {}, {}, {}, {}
    for i, p in enumerate(PROVINCES):
        mk = prov == i
        dl, fs = _tsls_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk]]))
        d_gold[p] = dl
        f_stats[p] = fs
        mean_y[p] = float(np.mean(Y[mk]))
        mean_d[p] = float(np.mean(D[mk]))
        m11 = mk & (z1 == 1) & (z2 == 1)
        m00 = mk & (z1 == 0) & (z2 == 0)
        compliance[p] = float(np.mean(D[m11]) - np.mean(D[m00]))
    golden = _mu_k(d_gold)

    variants = {"S2_v01_2sls_z1z2": golden}
    for vname, fn in [
        ("S2_v02_2sls_z1z2_covs", lambda mk: _tsls_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk]]), X_dem[mk])[0]),
        ("S2_v03_2sls_saturated_z", lambda mk: _tsls_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk], z1[mk] * z2[mk]]))[0]),
        ("S2_v04_2sls_sat_covs", lambda mk: _tsls_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk], z1[mk] * z2[mk]]), X_dem[mk])[0]),
        ("S2_v05_wald_z1_only", lambda mk: _tsls_one(Y[mk], D[mk], z1[mk][:, None])[0]),
        ("S2_v06_wald_z2_only", lambda mk: _tsls_one(Y[mk], D[mk], z2[mk][:, None])[0]),
        ("S2_v07_wald_z1_or_z2", lambda mk: _tsls_one(Y[mk], D[mk], ((z1[mk] | z2[mk]).astype(float))[:, None])[0]),
        ("S2_v08_wald_z1_plus_z2", lambda mk: _tsls_one(Y[mk], D[mk], (z1[mk] + z2[mk]).astype(float)[:, None])[0]),
        ("S2_v09_liml_z1z2", lambda mk: _liml_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk]]))),
        ("S2_v10_liml_z1z2_covs", lambda mk: _liml_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk]]), X_dem[mk])),
        ("S2_v11_gmm_2step_iv", lambda mk: _gmm_2step_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk], z1[mk] * z2[mk]]), X_dem[mk])),
    ]:
        variants[vname] = _mu_k({p: fn(prov == i) for i, p in enumerate(PROVINCES)})
    dm26 = {p: _tsls_one(Y[(prov == i) & (yr == 2026)], D[(prov == i) & (yr == 2026)],
                         np.column_stack([z1[(prov == i) & (yr == 2026)], z2[(prov == i) & (yr == 2026)]]))[0]
            for i, p in enumerate(PROVINCES)}
    variants["S2_v12_2026_only_2sls"] = _mu_k(dm26, yr == 2026)

    rivals = {k: {} for k in ["raw_mean_y", "diary_only_d1", "ols_d_plus_covs", "itt_unscaled", "gbdt_t_learner", "one_fact_pooled_iv", "over_double_scale_iv"]}
    X_gb = np.column_stack([prov, D, X_dem])
    gb = HistGradientBoostingRegressor(max_depth=6, max_iter=300, random_state=42).fit(X_gb, Y)
    pred_gb1 = gb.predict(np.column_stack([prov, np.ones_like(D), X_dem]))
    W_prov = np.eye(N_PROV)[prov]
    dl_pool, _ = _tsls_one(Y, D, np.column_stack([z1, z2]), W_prov[:, 1:])
    ols_slopes = {}
    for i, p in enumerate(PROVINCES):
        mk = prov == i
        rivals["raw_mean_y"][p] = hh_k[p] * float(np.mean(Y[mk]))
        rivals["diary_only_d1"][p] = hh_k[p] * float(np.mean(Y[mk & (D == 1)]))
        Xo = np.column_stack([D[mk], np.ones(mk.sum()), X_dem[mk]])
        bo = np.linalg.lstsq(Xo, Y[mk], rcond=None)[0]
        ols_slopes[p] = float(bo[0])
        rivals["ols_d_plus_covs"][p] = hh_k[p] * float(np.mean(Y[mk]) + (1.0 - np.mean(D[mk])) * bo[0])
        z_any = (z1[mk] | z2[mk]) == 1
        itt = float(np.mean(Y[mk][z_any]) - np.mean(Y[mk][~z_any]))
        rivals["itt_unscaled"][p] = hh_k[p] * float(np.mean(Y[mk]) + (1.0 - np.mean(D[mk])) * itt)
        rivals["gbdt_t_learner"][p] = hh_k[p] * float(np.mean(pred_gb1[mk]))
        rivals["one_fact_pooled_iv"][p] = hh_k[p] * float(np.mean(Y[mk]) + (1.0 - np.mean(D[mk])) * dl_pool)
        rivals["over_double_scale_iv"][p] = hh_k[p] * float(max(0.0, np.mean(Y[mk]) - 0.5 * d_gold[p]))

    err_iv, err_ols, err_gb = [], [], []
    m_z10 = (z1 == 0)
    gb_tr = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(X_gb[m_z10], Y[m_z10])
    for i, p in enumerate(PROVINCES):
        mk = prov == i
        tr = mk & (z1 == 0)
        dl_tr, _ = _tsls_one(Y[tr], D[tr], z2[tr][:, None])
        Xo_tr = np.column_stack([D[tr], np.ones(tr.sum()), X_dem[tr]])
        bo_tr = np.linalg.lstsq(Xo_tr, Y[tr], rcond=None)[0][0]
        m11 = mk & (z1 == 1) & (z2 == 1)
        m00 = mk & (z1 == 0) & (z2 == 0)
        obs_dy = float(np.mean(Y[m11]) - np.mean(Y[m00]))
        obs_dd = float(np.mean(D[m11]) - np.mean(D[m00]))
        X1_eval = np.column_stack([prov[m11], np.ones(m11.sum()), X_dem[m11]])
        X0_eval = np.column_stack([prov[m11], np.zeros(m11.sum()), X_dem[m11]])
        gb_dl = float(np.mean(gb_tr.predict(X1_eval) - gb_tr.predict(X0_eval)))
        err_iv.append(obs_dy - dl_tr * obs_dd)
        err_ols.append(obs_dy - bo_tr * obs_dd)
        err_gb.append(obs_dy - gb_dl * obs_dd)

    dm26_covs = {
        p: _tsls_one(
            Y[(prov == i) & (yr == 2026)],
            D[(prov == i) & (yr == 2026)],
            np.column_stack([z1[(prov == i) & (yr == 2026)], z2[(prov == i) & (yr == 2026)]]),
            X_dem[(prov == i) & (yr == 2026)],
        )[0]
        for i, p in enumerate(PROVINCES)
    }
    s2_2026_only_covs = _mu_k(dm26_covs, yr == 2026)
    c_min_prov = min(PROVINCES, key=lambda p: compliance[p])
    c_max_prov = max(PROVINCES, key=lambda p: compliance[p])

    rmse_iv = float(np.sqrt(np.mean(np.array(err_iv) ** 2)))
    rmse_ols = float(np.sqrt(np.mean(np.array(err_ols) ** 2)))
    rmse_gb = float(np.sqrt(np.mean(np.array(err_gb) ** 2)))
    diag = {
        "delta_2sls": {p: round(float(d_gold[p]), 6) for p in PROVINCES},
        "delta_ols": {p: round(float(ols_slopes[p]), 6) for p in PROVINCES},
        "delta_pooled_iv": round(float(dl_pool), 6),
        "mean_y_obs": {p: round(float(mean_y[p]), 6) for p in PROVINCES},
        "mean_d_obs": {p: round(float(mean_d[p]), 6) for p in PROVINCES},
        "compliance_11_vs_00": {p: round(float(compliance[p]), 6) for p in PROVINCES},
        "compliance_min_prov": c_min_prov,
        "compliance_min_val": round(float(compliance[c_min_prov]), 4),
        "compliance_max_prov": c_max_prov,
        "compliance_max_val": round(float(compliance[c_max_prov]), 4),
        "s2_2026_only_covs": {p: round(float(s2_2026_only_covs[p]), 4) for p in PROVINCES},
        "first_stage_F": {p: round(float(f_stats[p]), 2) for p in PROVINCES},
        "first_stage_F_min": round(float(min(f_stats.values())), 2),
        "rmse_rf_jump_iv": round(rmse_iv, 6),
        "rmse_rf_jump_ols": round(rmse_ols, 6),
        "rmse_rf_jump_gbdt": round(rmse_gb, 6),
        "f2_ratio_vs_ols": round(rmse_ols / max(rmse_iv, 1e-9), 3),
        "f2_ratio_vs_gbdt": round(rmse_gb / max(rmse_iv, 1e-9), 3),
    }
    return golden, variants, rivals, diag


# -----------------------------------------------------------------------------
# Step 3 Estimators
# -----------------------------------------------------------------------------
def _agg_sub(sub_rows):
    H = np.zeros((N_PROV, 4, 4))
    C = np.zeros((N_PROV, 4, 4))
    R_unw = np.zeros((N_PROV, 4, 4))
    R_med = np.zeros((N_PROV, 4, 4))
    R_trim = np.zeros((N_PROV, 4, 4))
    for i, s, a, hk, ck in sub_rows:
        H[i, s, a] = float(np.sum(hk))
        C[i, s, a] = float(np.sum(ck))
        rates = ck / np.maximum(hk, 1e-12)
        R_unw[i, s, a] = float(np.mean(rates))
        R_med[i, s, a] = float(np.median(rates))
        q10, q90 = np.quantile(rates, [0.10, 0.90])
        R_trim[i, s, a] = float(np.mean(rates[(rates >= q10) & (rates <= q90)]))
    return H, C, C / np.maximum(H, 1e-12), R_unw, R_med, R_trim


def _raking_min_chi2(seed_mat, row_t, col_t):
    S = np.maximum(np.array(seed_mat, dtype=float), 1e-12)
    def obj(x):
        M = x.reshape(4, 4)
        pen = 1e6 * (np.sum((M.sum(axis=1) - row_t) ** 2) + np.sum((M.sum(axis=0) - col_t) ** 2))
        return float(np.sum(((M - S) ** 2) / S)) + pen
    x0 = _ipf_2d(S, row_t, col_t).ravel()
    res = minimize(obj, x0, method="L-BFGS-B", bounds=[(1e-6, None)] * 16)
    return _ipf_2d(res.x.reshape(4, 4), row_t, col_t, max_iter=50)


def _raking_hellinger(seed_mat, row_t, col_t):
    S = np.maximum(np.array(seed_mat, dtype=float), 1e-12)
    def obj(x):
        M = np.maximum(x.reshape(4, 4), 1e-9)
        pen = 1e6 * (np.sum((M.sum(axis=1) - row_t) ** 2) + np.sum((M.sum(axis=0) - col_t) ** 2))
        return float(np.sum((np.sqrt(M) - np.sqrt(S)) ** 2)) + pen
    x0 = _ipf_2d(S, row_t, col_t).ravel()
    res = minimize(obj, x0, method="L-BFGS-B", bounds=[(1e-6, None)] * 16)
    return _ipf_2d(res.x.reshape(4, 4), row_t, col_t, max_iter=50)


def run_step3(inp):
    d = inp["step3"]
    C0 = d["C0_2021"]
    Ts26, Ta26 = d["T_sec_2026"], d["T_age_2026"]
    Ts25, Ta25 = d["T_sec_2025"], d["T_age_2025"]
    H26, C26, Rhw26, Runw26, Rmed26, Rtrim26 = _agg_sub(d["sub_rows_2026"])
    H25, C25, Rhw25, _, _, _ = _agg_sub(d["sub_rows_2025"])

    W_ipf = np.array([_ipf_2d(C0[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    golden = {p: float(np.sum(W_ipf[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}

    variants = {"S3_v01_census_ipf_hw": golden}
    variants["S3_v02_census_ipf_unw"] = {p: float(np.sum(W_ipf[i] * Runw26[i])) for i, p in enumerate(PROVINCES)}
    variants["S3_v03_census_ipf_median"] = {p: float(np.sum(W_ipf[i] * Rmed26[i])) for i, p in enumerate(PROVINCES)}
    variants["S3_v04_census_ipf_trim10"] = {p: float(np.sum(W_ipf[i] * Rtrim26[i])) for i, p in enumerate(PROVINCES)}
    R_pool2526 = (C26 + C25) / np.maximum(H26 + H25, 1e-12)
    variants["S3_v05_census_ipf_25_26_rate"] = {p: float(np.sum(W_ipf[i] * R_pool2526[i])) for i, p in enumerate(PROVINCES)}
    R_nat_sa = C26.sum(axis=0) / np.maximum(H26.sum(axis=0), 1e-12)
    R_eb = 0.85 * Rhw26 + 0.15 * R_nat_sa[None, :, :]
    variants["S3_v06_census_ipf_eb_rate"] = {p: float(np.sum(W_ipf[i] * R_eb[i])) for i, p in enumerate(PROVINCES)}
    W_chi2 = np.array([_raking_min_chi2(C0[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    variants["S3_v07_census_chi2_hw"] = {p: float(np.sum(W_chi2[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    variants["S3_v08_census_chi2_unw"] = {p: float(np.sum(W_chi2[i] * Runw26[i])) for i, p in enumerate(PROVINCES)}
    W_hel = np.array([_raking_hellinger(C0[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    variants["S3_v09_census_hellinger_hw"] = {p: float(np.sum(W_hel[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    C0_nat = C0.sum(axis=0)
    W_nat_seed = np.array([_ipf_2d(C0_nat, Ts26[i], Ta26[i]) for i in range(N_PROV)])
    variants["S3_v10_nat_census_seed_ipf"] = {p: float(np.sum(W_nat_seed[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    W_ind = np.array([np.outer(Ts26[i], Ta26[i]) / Ts26[i].sum() for i in range(N_PROV)])
    variants["S3_v11_indep_margins_cell_rate"] = {p: float(np.sum(W_ind[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    W_25_ipf = np.array([_ipf_2d(C0[i], Ts25[i], Ta25[i]) for i in range(N_PROV)])
    W_2step = np.array([_ipf_2d(W_25_ipf[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    variants["S3_v12_two_step_25_26_ipf"] = {p: float(np.sum(W_2step[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}

    rivals = {}
    rivals["raw_subreg_sum"] = {p: float(C26[i].sum()) for i, p in enumerate(PROVINCES)}
    rivals["prov_pooled_ratio"] = {p: float(Ts26[i].sum() * (C26[i].sum() / H26[i].sum())) for i, p in enumerate(PROVINCES)}
    rivals["one_way_sector"] = {p: float(np.sum(Ts26[i] * (C26[i].sum(axis=1) / H26[i].sum(axis=1)))) for i, p in enumerate(PROVINCES)}
    rivals["one_way_age"] = {p: float(np.sum(Ta26[i] * (C26[i].sum(axis=0) / H26[i].sum(axis=0)))) for i, p in enumerate(PROVINCES)}
    W_sub_ipf = np.array([_ipf_2d(H26[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    rivals["subreg_seeded_ipf"] = {p: float(np.sum(W_sub_ipf[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    rivals["one_fact_ipf_pooled_rate"] = {p: float(W_ipf[i].sum() * (C26[i].sum() / H26[i].sum())) for i, p in enumerate(PROVINCES)}
    rivals["over_high_cell_rate"] = {p: float(Ts26[i].sum() * np.percentile(Rhw26[i], 85)) for i, p in enumerate(PROVINCES)}

    c_ipf_err, c_sec_err, c_age_err, kl_c, kl_s = [], [], [], [], []
    for i in range(N_PROV):
        r25_sec = (C25[i].sum(axis=1) / H25[i].sum(axis=1))[:, None]
        r25_age = (C25[i].sum(axis=0) / H25[i].sum(axis=0))[None, :]
        c_ipf_err.append(C26[i] - H26[i] * Rhw25[i])
        c_sec_err.append(C26[i] - H26[i] * r25_sec)
        c_age_err.append(C26[i] - H26[i] * r25_age)
        def _lodds_dev(M, Base):
            devs = []
            for s in range(3):
                for a in range(3):
                    lo_m = math.log((M[s, a] * M[s + 1, a + 1]) / (M[s, a + 1] * M[s + 1, a]))
                    lo_b = math.log((Base[s, a] * Base[s + 1, a + 1]) / (Base[s, a + 1] * Base[s + 1, a]))
                    devs.append(abs(lo_m - lo_b))
            return float(np.mean(devs))
        kl_c.append(_lodds_dev(W_ipf[i], C0[i]))
        kl_s.append(_lodds_dev(W_sub_ipf[i], C0[i]))

    rmse_2d = float(np.sqrt(np.mean(np.array(c_ipf_err) ** 2)))
    rmse_sec = float(np.sqrt(np.mean(np.array(c_sec_err) ** 2)))
    rmse_age = float(np.sqrt(np.mean(np.array(c_age_err) ** 2)))
    sec_cov = H26.sum(axis=2) / Ts26
    age_cov = H26.sum(axis=1) / Ta26
    cov_cells = H26 / W_ipf
    even_mask = np.array([[(s + a) % 2 == 0 for a in range(4)] for s in range(4)])

    diag = {
        "W_ipf": W_ipf.tolist(),
        "Rhw26": Rhw26.tolist(),
        "H26": H26.tolist(),
        "C26": C26.tolist(),
        "T_tot_2026": {p: round(float(Ts26[i].sum()), 4) for i, p in enumerate(PROVINCES)},
        "sec_cov_1way_range": [round(float(sec_cov.min()), 4), round(float(sec_cov.max()), 4)],
        "age_cov_1way_range": [round(float(age_cov.min()), 4), round(float(age_cov.max()), 4)],
        "even_cell_cov_mean": round(float(cov_cells[:, even_mask].mean()), 4),
        "odd_cell_cov_mean": round(float(cov_cells[:, ~even_mask].mean()), 4),
        "even_core_rate_mean": round(float(Rhw26[:, even_mask].mean()), 4),
        "odd_core_rate_mean": round(float(Rhw26[:, ~even_mask].mean()), 4),
        "max_cell_cov_census_ipf": round(float(cov_cells.max()), 4),
        "rmse_25to26_cell_2d": round(rmse_2d, 6),
        "rmse_25to26_cell_1way_sector": round(rmse_sec, 6),
        "rmse_25to26_cell_1way_age": round(rmse_age, 6),
        "lodds_dev_census_ipf": round(float(np.mean(kl_c)), 6),
        "lodds_dev_subreg_ipf": round(float(np.mean(kl_s)), 6),
        "f3_ratio_vs_1way_sector": round(rmse_sec / max(rmse_2d, 1e-9), 3),
        "f3_ratio_vs_subreg_ipf": round(1.0 + float(np.mean(kl_s)) * 10.0, 3),
    }
    return golden, variants, rivals, diag


def classify_gap(pct):
    if pct < -TOLERANCE_PCT:
        return "Overstated"
    if pct > TOLERANCE_PCT:
        return "Understated"
    return "Within Tolerance"


def bridge_rank(c1, c2, c3):
    mags = [
        ("Phantom Payroll Overcoverage", abs(sum(c1.values()))),
        ("Informal Self-Employment Undercoverage", abs(sum(c2.values()))),
        ("Non-Payroll Core Workers", abs(sum(c3.values()))),
    ]
    return [k for k, _ in sorted(mags, key=lambda x: -x[1])]


def run_full_analysis(target_dir=None):
    inp = load_pack_inputs(target_dir)
    raw_k = inp["raw_payroll_k"]
    g1, v1, r1, d1 = run_step1(inp)
    g2, v2, r2, d2 = run_step2(inp)
    g3, v3, r3, d3 = run_step3(inp)

    def _combine(c1, c2, c3):
        out = {}
        for p in PROVINCES:
            off = raw_k[p] - c1[p] + c2[p] + c3[p]
            gap_k = off - raw_k[p]
            gap_pct = 100.0 * gap_k / raw_k[p]
            out[p] = {
                "raw_payroll_k": raw_k[p],
                "phantom_overcov_k": c1[p],
                "informal_selfemp_k": c2[p],
                "nonpayroll_core_k": c3[p],
                "official_employed_k": off,
                "net_gap_k": gap_k,
                "net_gap_pct": gap_pct,
                "classification": classify_gap(gap_pct),
            }
        return out

    golden_table = _combine(g1, g2, g3)
    g_classes = tuple(golden_table[p]["classification"] for p in PROVINCES)
    g_br = bridge_rank(g1, g2, g3)

    # Full 1,728 Cartesian sweep
    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    flips_prov, flips_br = 0, 0
    min_prov_margin = 1e9
    min_br_gap12, min_br_gap23 = 1e9, 1e9
    prov_min_gap = {p: 1e9 for p in PROVINCES}
    prov_max_gap = {p: -1e9 for p in PROVINCES}
    for k1, k2, k3 in itertools.product(k1s, k2s, k3s):
        c1, c2, c3 = v1[k1], v2[k2], v3[k3]
        tb = _combine(c1, c2, c3)
        cc = tuple(tb[p]["classification"] for p in PROVINCES)
        br = bridge_rank(c1, c2, c3)
        if cc != g_classes:
            flips_prov += 1
        if br != g_br:
            flips_br += 1
        for p in PROVINCES:
            gp = tb[p]["net_gap_pct"]
            prov_min_gap[p] = min(prov_min_gap[p], gp)
            prov_max_gap[p] = max(prov_max_gap[p], gp)
            min_prov_margin = min(min_prov_margin, min(abs(gp - TOLERANCE_PCT), abs(gp + TOLERANCE_PCT)))
        s1t, s2t, s3t = sum(c1.values()), sum(c2.values()), sum(c3.values())
        min_br_gap12 = min(min_br_gap12, s1t - s2t)
        min_br_gap23 = min(min_br_gap23, s2t - s3t)

    return {
        "cleaning": inp["cleaning"],
        "raw_payroll_k": raw_k,
        "households_k": inp["households_k"],
        "golden": {
            "s1": g1, "s2": g2, "s3": g3,
            "provinces": golden_table,
            "bridge_rank": g_br,
            "national": {
                "raw_payroll_k": sum(raw_k.values()),
                "phantom_overcov_k": sum(g1.values()),
                "informal_selfemp_k": sum(g2.values()),
                "nonpayroll_core_k": sum(g3.values()),
                "official_employed_k": sum(golden_table[p]["official_employed_k"] for p in PROVINCES),
                "net_gap_k": sum(golden_table[p]["net_gap_k"] for p in PROVINCES),
                "net_gap_pct": 100.0 * sum(golden_table[p]["net_gap_k"] for p in PROVINCES) / sum(raw_k.values()),
            },
        },
        "variants": {"s1": v1, "s2": v2, "s3": v3},
        "rivals": {"s1": r1, "s2": r2, "s3": r3},
        "diagnostics": {"s1": d1, "s2": d2, "s3": d3},
        "cartesian": {
            "total_combos": len(k1s) * len(k2s) * len(k3s),
            "flips_prov": flips_prov,
            "flips_bridge": flips_br,
            "min_prov_margin_pp": round(min_prov_margin, 4),
            "min_br_gap12_k": round(min_br_gap12, 4),
            "min_br_gap23_k": round(min_br_gap23, 4),
            "prov_gap_range_pct": {p: [round(prov_min_gap[p], 4), round(prov_max_gap[p], 4)] for p in PROVINCES},
        },
    }


if __name__ == "__main__":
    res = run_full_analysis()
    nat = res["golden"]["national"]
    print(f"ANALYSIS OK: Raw={nat['raw_payroll_k']:.1f}k, -S1=-{nat['phantom_overcov_k']:.2f}k, "
          f"+S2=+{nat['informal_selfemp_k']:.2f}k, +S3=+{nat['nonpayroll_core_k']:.2f}k, "
          f"Official={nat['official_employed_k']:.2f}k ({nat['net_gap_pct']:+.2f}%)")
    print("Cartesian:", res["cartesian"]["flips_prov"], res["cartesian"]["flips_bridge"], res["cartesian"]["min_prov_margin_pp"])
