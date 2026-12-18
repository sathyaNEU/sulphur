#!/usr/bin/env python3
"""Completely independent forward verifier for task4 v20 (Unified Conserved Edition).

Imports ZERO code from core.py, pack.py, analysis.py, deliver.py, or writeup.py.
Unzips ONLY task4/target.zip and task4/golden.zip into an isolated scratch folder,
performs independent NFKC normalization, clinic merger tier recovery, multi-hop
courier transfer netting, monthly vendor rebate credit netting, simplex ecological QP,
transitive GEKS-Fisher indexing, and Vansteelandt-Xie imperfect-assay group-testing MLE
on raw patient_age_years (sample-standardized independently), and verifies exact
agreement against golden.zip's CSV, PPTX, and generator/figures.json.
"""
import csv
import json
import math
import shutil
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from pptx import Presentation
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent


def _extract_zips(work):
    tdir = work / "t_extract"
    gdir = work / "g_extract"
    with zipfile.ZipFile(TASK_DIR / "target.zip") as zf:
        zf.extractall(tdir)
    if (tdir / "target").is_dir():
        tdir = tdir / "target"
    with zipfile.ZipFile(TASK_DIR / "golden.zip") as zf:
        zf.extractall(gdir)
    return tdir, gdir


def _solve_simplex_qp_independent(N_mat, V_mat):
    """Independent SLSQP column-simplex solver minimizing ||N - Pi @ V||_F^2."""
    L, T = N_mat.shape
    G = V_mat.shape[0]
    if L == 1:
        return np.ones((1, G), dtype=float)
    sc = max(1.0, float(np.mean(V_mat)))
    Ns, Vs = N_mat / sc, V_mat / sc

    def obj(x):
        Pi = x.reshape(L, G)
        r = Pi @ Vs - Ns
        return 0.5 * float(np.sum(r * r))

    def grad(x):
        Pi = x.reshape(L, G)
        r = Pi @ Vs - Ns
        return (r @ Vs.T).ravel()

    x0 = np.full(L * G, 1.0 / L, dtype=float)
    cons = [{"type": "eq", "fun": lambda x, g=g: float(np.sum(x.reshape(L, G)[:, g]) - 1.0)} for g in range(G)]
    bounds = [(0.0, 1.0)] * (L * G)
    res = minimize(obj, x0, jac=grad, method="SLSQP", bounds=bounds, constraints=cons, options={"ftol": 1e-12, "maxiter": 600})
    Pi = np.clip(res.x.reshape(L, G), 0.0, 1.0)
    Pi /= Pi.sum(axis=0, keepdims=True)
    return Pi


def _geks_fisher_independent(P_mat, Q_mat):
    """Independent 32-month transitive GEKS-Fisher index series."""
    K, T = P_mat.shape
    log_F = np.zeros((T, T), dtype=float)
    for s in range(T):
        ps, qs = P_mat[:, s], Q_mat[:, s]
        for t in range(T):
            if s == t:
                continue
            pt, qt = P_mat[:, t], Q_mat[:, t]
            ok = np.isfinite(ps) & np.isfinite(pt) & (qs > 0) & (qt > 0)
            num_l = float(np.sum(pt[ok] * qs[ok]))
            den_l = float(np.sum(ps[ok] * qs[ok]))
            num_p = float(np.sum(pt[ok] * qt[ok]))
            den_p = float(np.sum(ps[ok] * qt[ok]))
            f_st = math.sqrt((num_l / den_l) * (num_p / den_p))
            log_F[s, t] = math.log(f_st)
    log_I = np.mean(log_F, axis=0)
    log_I -= log_I[0]
    return np.exp(log_I)


def _fit_imperfect_gt_mle_independent(df_pq):
    """Independent BFGS Vansteelandt-Xie imperfect-assay group-testing MLE using sample-standardized patient_age_years."""
    df_pq = df_pq.sort_values(["lab_name", "pool_id", "specimen_seq"], kind="mergesort").reset_index(drop=True)
    ages = df_pq["patient_age_years"].to_numpy(dtype=float)
    age_mu, age_sd = float(np.mean(ages)), float(np.std(ages))
    age_std = (ages - age_mu) / age_sd

    X = np.column_stack([
        np.ones(len(df_pq), dtype=float),
        age_std,
        df_pq["ward_acuity_score"].to_numpy(dtype=float),
        df_pq["regional_ili_index"].to_numpy(dtype=float),
        df_pq["urgent_triage_flag"].to_numpy(dtype=float),
    ])
    pids = df_pq["pool_id"].to_numpy()
    ch = np.flatnonzero(pids[1:] != pids[:-1]) + 1
    starts = np.concatenate([[0], ch])
    ends = np.concatenate([ch, [len(df_pq)]])
    Z = df_pq["stage1_pool_positive"].to_numpy(dtype=float)[starts]

    def nll(theta):
        beta = theta[:5]
        se = float(expit(theta[5]))
        sp = float(expit(theta[6]))
        p = np.clip(expit(X @ beta), 1e-12, 1.0 - 1e-12)
        csum = np.concatenate([[0.0], np.cumsum(np.log(1.0 - p))])
        p_neg = np.exp(csum[ends] - csum[starts])
        q = np.clip(se * (1.0 - p_neg) + (1.0 - sp) * p_neg, 1e-12, 1.0 - 1e-12)
        return -float(np.sum(Z * np.log(q) + (1.0 - Z) * np.log(1.0 - q)))

    x0 = np.array([-3.0, 0.7, 1.8, 0.7, 1.2, 2.0, 2.2], dtype=float)
    res = minimize(nll, x0, method="BFGS", options={"gtol": 1e-7, "maxiter": 500})
    beta = res.x[:5]
    se = float(expit(res.x[5]))
    sp = float(expit(res.x[6]))
    return beta, se, sp, age_mu, age_sd


def verify():
    work = Path(tempfile.mkdtemp(prefix="verify-task4-"))
    try:
        tdir, gdir = _extract_zips(work)

        # Read quotes & protocol rules
        quotes = json.loads((tdir / "consortium_equipment_quotes_fy27.json").read_text(encoding="utf-8"))
        cap_ceiling = float(quotes["screening_protocol"]["single_facility_capital_ceiling_jpy_m"])
        max_k = int(quotes["screening_protocol"]["max_dorfman_pool_size"])
        capex_by = {r["lab_name"]: float(r["capex_jpy_m"]) for r in quotes["member_laboratories"]}
        wells_by = {r["lab_name"]: float(r["annual_reaction_wells_fy27"]) for r in quotes["member_laboratories"]}
        labs = sorted(capex_by.keys())
        tiers = ["Tertiary_Oncology_Transplant", "Regional_Acute_Inpatient", "Community_Outpatient"]
        l_idx = {l: i for i, l in enumerate(labs)}
        t_idx = {t: i for i, t in enumerate(tiers)}

        # Step 1: Intakes (NFKC district_id + latest pull_date) + Multi-hop Transfers + Clinic Mergers + Referrals + 54 FY27 Commitments
        latest_in = {}
        with open(tdir / "lab_specimen_intakes_fy24_fy26.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                bid = row["batch_id"]
                pd_str = row["pull_date"]
                d_norm = unicodedata.normalize("NFKC", row["district_id"])
                if bid not in latest_in or pd_str > latest_in[bid][0]:
                    latest_in[bid] = (pd_str, row["lab_name"], d_norm, row["intake_month"], int(row["specimens_received"]))

        latest_tr = {}
        with open(tdir / "interlab_courier_transfers_fy24_fy26.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                tid = row["transfer_id"]
                pd_str = row["pull_date"]
                if tid not in latest_tr or pd_str > latest_tr[tid][0]:
                    latest_tr[tid] = (pd_str, row["origin_lab"], row["receiving_lab"], row["district_id"], row["transfer_month"], int(row["specimens_transferred"]))

        months = sorted({v[3] for v in latest_in.values()})
        m_idx = {m: i for i, m in enumerate(months)}
        dists = sorted({v[2] for v in latest_in.values()})
        d_idx = {d: i for i, d in enumerate(dists)}

        N_org = np.zeros((len(labs), len(dists), len(months)), dtype=float)
        for _, ln, dn, ym, q in latest_in.values():
            N_org[l_idx[ln], d_idx[dn], m_idx[ym]] += q
        for _, orig, recv, dn, ym, q in latest_tr.values():
            N_org[l_idx[orig], d_idx[dn], m_idx[ym]] += q
            N_org[l_idx[recv], d_idx[dn], m_idx[ym]] -= q

        merger_tier = {}
        with open(tdir / "prefectural_clinic_mergers_fy25.tsv", encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                merger_tier[row["legacy_clinic_id"]] = row["clinical_tier"]

        V_dist = np.zeros((len(dists), 3, len(months)), dtype=float)
        with open(tdir / "prefectural_clinic_referrals_fy24_fy26.tsv", encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                ct = row["clinical_tier"]
                if ct == "UNASSIGNED_LEGACY":
                    ct = merger_tier[row["clinic_id"]]
                V_dist[d_idx[row["district_id"]], t_idx[ct], m_idx[row["referral_month"]]] += int(row["referred_specimens"])

        assert np.max(np.abs(N_org.sum(axis=0) - V_dist.sum(axis=1))) == 0.0, "Catchment conservation broken"

        V_fy27 = np.zeros((len(dists), 3), dtype=float)
        with open(tdir / "prefectural_fy27_referral_commitments.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                V_fy27[d_idx[row["district_id"]], t_idx[row["clinical_tier"]]] = float(row["fy2027_contracted_specimens"])

        base_months = [m_idx[m] for m in months if "2025-12" <= m <= "2026-11"]
        D_27_arr = np.zeros(len(labs), dtype=float)
        tier_base = np.zeros((len(labs), 3), dtype=float)
        for di in range(len(dists)):
            active_l = [li for li in range(len(labs)) if N_org[li, di, :].sum() > 0]
            Pi_d = _solve_simplex_qp_independent(N_org[active_l, di, :], V_dist[di, :, :])
            v_b = V_dist[di, :, :][:, base_months].sum(axis=1)
            v_27 = V_fy27[di, :]
            for j, li in enumerate(active_l):
                tier_base[li] += Pi_d[j] * v_b
                D_27_arr[li] += float(Pi_d[j] @ v_27)
        D_27 = {labs[i]: float(D_27_arr[i]) for i in range(len(labs))}
        t1_osaka = float(tier_base[l_idx["Osaka-Kita"], 0] / tier_base[l_idx["Osaka-Kita"]].sum())

        # Step 2: Invoices (ASSAY_CHARGE + monthly REBATE_CREDIT netting) + GEKS-Fisher over full 32 months
        skus = [r["assay_sku"] for r in csv.DictReader(open(tdir / "kmdn_assay_catalog_fy24_fy26.csv", encoding="utf-8"))]
        s_idx = {s: i for i, s in enumerate(skus)}
        net_spend = np.zeros((len(labs), len(skus), len(months)), dtype=float)
        C_num = np.zeros((len(labs), len(skus), len(months)), dtype=float)
        Q_inv = np.zeros((len(labs), len(skus), len(months)), dtype=float)
        with open(tdir / "external_reference_invoices_fy24_fy26.jsonl", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                li, ki, ti = l_idx[rec["lab_name"]], s_idx[rec["assay_sku"]], m_idx[rec["invoice_month"]]
                net_spend[li, ki, ti] += float(rec["line_spend_jpy"])
                if rec["line_type"] != "REBATE_CREDIT":
                    q = float(rec["billed_specimens"])
                    C_num[li, ki, ti] += float(rec["reagent_cost_jpy"]) * q
                    Q_inv[li, ki, ti] += q
        P_net = np.where(Q_inv > 0, net_spend / np.maximum(Q_inv, 1.0), np.nan)
        C_reag = np.where(Q_inv > 0, C_num / np.maximum(Q_inv, 1.0), np.nan)
        fy26_m = [m_idx[m] for m in months if "2026-04" <= m <= "2026-11"]

        u_27 = {}
        r_yr = {}
        t_arr = np.arange(len(months), dtype=float)
        for i, ln in enumerate(labs):
            I_geks = _geks_fisher_independent(P_net[i], Q_inv[i])
            slope = float(np.polyfit(t_arr, np.log(I_geks), 1)[0])
            r_val = math.exp(12.0 * slope) - 1.0
            r_yr[ln] = r_val
            ns = P_net[i, :, :][:, fy26_m] - C_reag[i, :, :][:, fy26_m]
            qs = Q_inv[i, :, :][:, fy26_m]
            ok = np.isfinite(ns) & (qs > 0)
            u26 = float(np.sum(ns[ok] * qs[ok]) / np.sum(qs[ok]))
            u_27[ln] = u26 * ((1.0 + r_val) ** (14.0 / 12.0))

        # Step 3: Imperfect-assay group-testing MLE on patient_age_years + optimal risk-ordered Dorfman capacity
        df_pq = pd.read_parquet(tdir / "analyzer_screening_batches_fy24_fy26.parquet")
        beta, se_hat, sp_hat, age_mu, age_sd = _fit_imperfect_gt_mle_independent(df_pq)
        ks = np.arange(2, max_k + 1, dtype=float)[:, None]
        C_27 = {}
        for ln in labs:
            sub = df_pq[df_pq["lab_name"] == ln]
            Xl = np.column_stack([
                np.ones(len(sub), dtype=float),
                (sub["patient_age_years"].to_numpy(dtype=float) - age_mu) / age_sd,
                sub["ward_acuity_score"].to_numpy(dtype=float),
                sub["regional_ili_index"].to_numpy(dtype=float),
                sub["urgent_triage_flag"].to_numpy(dtype=float),
            ])
            p_m = np.clip(expit(Xl @ beta), 1e-12, 1.0 - 1e-12)[None, :]
            p_neg_k = (1.0 - p_m) ** ks
            w_k = (1.0 / ks) + se_hat * (1.0 - p_neg_k) + (1.0 - sp_hat) * p_neg_k
            w_opt = np.minimum(1.0, np.min(w_k, axis=0))
            C_27[ln] = wells_by[ln] / float(np.mean(w_opt))

        # Combine & compare against golden CSV, golden PPTX, and figures.json
        py = {}
        av = {}
        for ln in labs:
            assert capex_by[ln] <= cap_ceiling + 1e-9
            ov = max(0.0, D_27[ln] - C_27[ln])
            av[ln] = ov * u_27[ln] / 1e6
            py[ln] = 100.0 * av[ln] / capex_by[ln]
        ranked = sorted(labs, key=lambda n: (-py[n], capex_by[n], n))
        assert ranked[0] == "Kyoto-Sakyo", f"Independent winner {ranked[0]} != Kyoto-Sakyo"

        # Verify against golden.zip CSV
        csv_rows = list(csv.DictReader(open(gdir / "kansai_fy2027_lab_slate.csv", encoding="utf-8")))
        assert len(csv_rows) == 11
        max_rel_err = 0.0
        for rank_i, row in enumerate(csv_rows):
            ln = row["lab_name"]
            assert ln == ranked[rank_i], f"Rank {rank_i+1} mismatch: {ln} vs {ranked[rank_i]}"
            for got, ref in [
                (D_27[ln], float(row["fy2027_organic_demand"])),
                (C_27[ln], float(row["fy2027_effective_capacity"])),
                (u_27[ln], float(row["fy2027_net_spread_jpy"])),
                (av[ln], float(row["fy2027_avoided_spend_jpy_m"])),
                (py[ln], float(row["priority_yield_jpy_m_per_100m"])),
            ]:
                rel = abs(got - ref) / max(1.0, abs(ref))
                max_rel_err = max(max_rel_err, rel)
                assert rel < 1e-3, f"{ln}: independent {got} vs CSV {ref} (rel {rel})"

        # Verify against figures.json exact precision (< 1e-4 relative)
        figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
        exact_diffs = []
        for s in figs["slate"]:
            ln = s["lab_name"]
            exact_diffs.append(abs(D_27[ln] - s["fy2027_organic_demand_exact"]) / s["fy2027_organic_demand_exact"])
            exact_diffs.append(abs(u_27[ln] - s["fy2027_net_spread_jpy_exact"]) / s["fy2027_net_spread_jpy_exact"])
            exact_diffs.append(abs(C_27[ln] - s["fy2027_effective_capacity_exact"]) / s["fy2027_effective_capacity_exact"])
        exact_diffs.append(abs(t1_osaka - figs["step1"]["Osaka_Kita_T1_share"]))
        exact_diffs.append(abs(sp_hat - figs["step3"]["Assay_Sp"]))
        exact_diffs.append(abs(r_yr["Kyoto-Sakyo"] - figs["step2"]["Kyoto_Sakyo_r"]))
        max_exact = max(exact_diffs)
        assert max_exact < 1e-4, f"Independent exact diff {max_exact} exceeds 1e-4"

        # Verify against golden.zip PPTX text
        prs = Presentation(str(gdir / "kansai_fy2027_capital_brief.pptx"))
        txt = "\n".join(
            sh.text_frame.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
        )
        assert "Kyoto-Sakyo" in txt, "Kyoto-Sakyo missing from PPTX"
        assert f"{figs['winner']['priority_yield']:.1f}" in txt and abs(py["Kyoto-Sakyo"] - figs["winner"]["priority_yield"]) < 0.05
        assert f"{figs['step3']['Assay_Sp']:.4f}" in txt and abs(sp_hat - figs["step3"]["Assay_Sp"]) < 1e-4

        print(
            f"PASS  verify.py independent recomputation from target.zip & golden.zip: "
            f"winner={ranked[0]} ({py[ranked[0]]:.2f} vs #2 {ranked[1]} {py[ranked[1]]:.2f}), "
            f"Se={se_hat:.4f}, Sp={sp_hat:.4f}, max_exact_rel_diff={max_exact:.2e}"
        )
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(verify())
