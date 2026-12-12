#!/usr/bin/env python3
"""task38/generator/verify.py: Completely independent standalone verifier (Architecture v3).

Reads ONLY task38/target.zip, task38/golden.zip, and task38/submission.md with ZERO imports from
task38/generator/. Independently recomputes:
  - Step 1 (2-state continuous-time MMPP MLE using scipy.linalg.expm & independent eigendecomp)
  - Step 2 (within-endpoint and calendar-week 10-bin cycle-progress TWFE reset-drift deconvolution)
  - Step 3 (per-rail turnover-weighted additive-intensity Poisson MLE via L-BFGS-B)
  - Combine totals, AUD 50.00 M safeguarding ceiling test, and F1/F2/F3 archive diagnostics
  - PDF text extraction via pypdf and pdftotext -layout (positive controls + absence of method hints)
  - Exact agreement across target.zip recomputation, golden.zip (CSV + PPTX), and submission.md
"""
import csv
import datetime as dt
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from pypdf import PdfReader
from scipy.linalg import expm
from scipy.optimize import minimize

TASK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")

HIST_START = dt.datetime(2024, 7, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
HIST_YEARS = 3.0
WEEKS_PER_YEAR = 52.0
WEEKS_TOTAL = 156
QUARTERS = [
    "FY25Q1", "FY25Q2", "FY25Q3", "FY25Q4",
    "FY26Q1", "FY26Q2", "FY26Q3", "FY26Q4",
    "FY27Q1", "FY27Q2", "FY27Q3", "FY27Q4",
]


def _parse_ts(s):
    s = s.strip()
    fmt = "%d/%m/%Y %H:%M:%S" if "/" in s else "%Y-%m-%d %H:%M:%S"
    return dt.datetime.strptime(s, fmt).replace(tzinfo=dt.timezone.utc)


def _expm_2x2_batch(A, dts):
    vals, vecs = np.linalg.eig(A)
    vecs_inv = np.linalg.inv(vecs)
    exp_d = np.exp(np.outer(dts, vals))
    m00 = vecs[0, 0] * exp_d[:, 0] * vecs_inv[0, 0] + vecs[0, 1] * exp_d[:, 1] * vecs_inv[1, 0]
    m01 = vecs[0, 0] * exp_d[:, 0] * vecs_inv[0, 1] + vecs[0, 1] * exp_d[:, 1] * vecs_inv[1, 1]
    m10 = vecs[1, 0] * exp_d[:, 0] * vecs_inv[0, 0] + vecs[1, 1] * exp_d[:, 1] * vecs_inv[1, 0]
    m11 = vecs[1, 0] * exp_d[:, 0] * vecs_inv[0, 1] + vecs[1, 1] * exp_d[:, 1] * vecs_inv[1, 1]
    return np.real(m00), np.real(m01), np.real(m10), np.real(m11)


def _fit_mmpp_independent(w_ids, r_times, r_states, n_panel):
    order = np.lexsort((r_times, w_ids))
    w_ids, r_times, r_states = w_ids[order], r_times[order], r_states[order]
    same = w_ids[1:] == w_ids[:-1]
    dt_int = r_times[1:][same] - r_times[:-1][same]
    s0_int, s1_int = r_states[:-1][same], r_states[1:][same]
    first_mask = np.concatenate(([True], ~same))
    last_mask = np.concatenate((~same, [True]))
    t_first, s_first = r_times[first_mask], r_states[first_mask]
    t_last, s_last = r_times[last_mask], r_states[last_mask]
    dt_tail = np.maximum(HIST_YEARS - t_last, 1e-4)
    n_zero = n_panel - int(first_mask.sum())

    m00_i = (s0_int == 0) & (s1_int == 0)
    m01_i = (s0_int == 0) & (s1_int == 1)
    m10_i = (s0_int == 1) & (s1_int == 0)
    m11_i = (s0_int == 1) & (s1_int == 1)

    def neg_ll(log_theta):
        q01, q10, nu0, nu1 = np.exp(np.clip(log_theta, -6.0, 4.0))
        A = np.array([[-(q01 + nu0), q01], [q10, -(q10 + nu1)]], dtype=float)
        p00, p01, p10, p11 = _expm_2x2_batch(A, dt_int)
        ll = 0.0
        if np.any(m00_i):
            ll += float(np.sum(np.log(np.maximum(p00[m00_i] * nu0, 1e-300))))
        if np.any(m01_i):
            ll += float(np.sum(np.log(np.maximum(p01[m01_i] * nu1, 1e-300))))
        if np.any(m10_i):
            ll += float(np.sum(np.log(np.maximum(p10[m10_i] * nu0, 1e-300))))
        if np.any(m11_i):
            ll += float(np.sum(np.log(np.maximum(p11[m11_i] * nu1, 1e-300))))

        t00, t01, t10, t11 = _expm_2x2_batch(A, dt_tail)
        surv = np.where(s_last == 0, t00 + t01, t10 + t11)
        ll += float(np.sum(np.log(np.maximum(surv, 1e-300))))

        pi1 = q01 / (q01 + q10)
        pi0 = 1.0 - pi1
        f00, f01, f10, f11 = _expm_2x2_batch(A, t_first)
        pf = np.where(s_first == 0, (pi0 * f00 + pi1 * f10) * nu0, (pi0 * f01 + pi1 * f11) * nu1)
        ll += float(np.sum(np.log(np.maximum(pf, 1e-300))))

        if n_zero > 0:
            Z = expm(A * HIST_YEARS)
            pz = float(pi0 * (Z[0, 0] + Z[0, 1]) + pi1 * (Z[1, 0] + Z[1, 1]))
            ll += n_zero * math.log(max(pz, 1e-300))
        return -ll

    res = minimize(neg_ll, np.log([0.5, 3.0, 1.8, 1.8]), method="L-BFGS-B", bounds=[(-5.0, 3.5)] * 4)
    q01, q10, nu0, nu1 = np.exp(res.x)
    return float(q01), float(q10), float(nu0), float(nu1), float(q01 / (q01 + q10))


def _fit_s2_twfe_independent(U, is_aud, S_aud, cycle_len, tau):
    """Independent 10-bin cycle-progress TWFE via direct balanced-panel demeaning and normal equations."""
    N, W = U.shape
    s_aud_bar = float(np.mean([np.nanmean(S_aud[i]) for i in range(N)]))
    prog = np.where(is_aud, -1.0, (tau - 1.0) / np.maximum(cycle_len[:, None] - 1.0, 1.0))
    K = 10
    edges = np.linspace(0.0, 1.0 + 1e-9, K + 1)
    X = np.zeros((N, W, K), dtype=float)
    for k in range(K):
        X[:, :, k] = ((~is_aud) & (prog >= edges[k]) & (prog < edges[k + 1])).astype(float)

    y_dm = U - U.mean(axis=1, keepdims=True) - U.mean(axis=0, keepdims=True) + U.mean()
    X_dm = X - X.mean(axis=1, keepdims=True) - X.mean(axis=0, keepdims=True) + X.mean(axis=(0, 1), keepdims=True)
    Xm = X_dm.reshape(N * W, K)
    ym = y_dm.reshape(N * W)
    beta = np.linalg.solve(Xm.T @ Xm, Xm.T @ ym)
    delta_grid = np.einsum("ijk,k->ij", X, beta)
    s_cont = s_aud_bar + float(np.mean(delta_grid))
    drop1 = float(np.mean(delta_grid[tau == 1]))
    return s_cont, drop1


def _fit_s3_poisson_independent(V, x, y):
    """Independent turnover-weighted additive-intensity Poisson MLE via L-BFGS-B with analytical gradient."""
    v = V.ravel() * 1e-4
    xv = x.ravel()
    yv = y.ravel()

    def obj_and_grad(theta):
        a, b = np.exp(np.clip(theta, -8.0, 6.0))
        mu = np.maximum(v * (a + b * xv), 1e-12)
        loss = float(np.sum(mu - yv * np.log(mu)))
        fac = 1.0 - yv / mu
        ga = float(np.sum(fac * v * a))
        gb = float(np.sum(fac * v * xv * b))
        return loss, np.array([ga, gb])

    res = minimize(obj_and_grad, np.log([15.0, 15.0]), jac=True, method="L-BFGS-B", bounds=[(-8.0, 6.0)] * 2)
    a, b = np.exp(res.x)
    return float(a * 1e-4), float(b * 1e-4)


def main():
    assert os.path.isfile(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.isfile(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"
    assert os.path.isfile(SUBMISSION_MD), f"Missing {SUBMISSION_MD}"

    work = tempfile.mkdtemp(prefix="verify-task38-")
    try:
        tdir = os.path.join(work, "target")
        gdir = os.path.join(work, "golden")
        os.makedirs(tdir)
        os.makedirs(gdir)
        with zipfile.ZipFile(TARGET_ZIP) as z:
            z.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as z:
            z.extractall(gdir)

        # 1. Verify governing PDF readable via both pypdf and pdftotext -layout
        pdf_path = os.path.join(tdir, "coralpay_risk_committee_minute_fy28.pdf")
        txt_pypdf = " ".join("\n".join(p.extract_text() or "" for p in PdfReader(pdf_path).pages).split())
        txt_layout = " ".join(subprocess.run(
            ["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True
        ).stdout.split())
        for needle in ("CP-RC-FY28-04", "AUD 50.00 million", "1 July 2027 to 30 June 2028", "empirical estimates"):
            assert needle in txt_pypdf, f"PDF pypdf missing {needle}"
            assert needle in txt_layout, f"PDF pdftotext missing {needle}"
        for bad in ("MMPP", "Markov", "TWFE", "FIDO2", "SMS-OTP", "Simpson", "remediation", "cadence", "misreport"):
            assert bad.lower() not in txt_pypdf.lower(), f"Method leak in PDF: {bad}"

        # 2. Load rule catalogue JSON and operating forecast XLSX
        cat = json.load(open(os.path.join(tdir, "npp_rule_catalogue_fy28.json"), "r", encoding="utf-8"))
        ceiling = float(cat["safeguarding_ceiling_aud_m"])
        cand_rules = sorted(cat["candidate_rules"], key=lambda x: x["disruption_rank"])
        rules = [c["rule_name"] for c in cand_rules]
        rails = [r["rail"] for r in cat["wallet_rails"]]

        wb = openpyxl.load_workbook(os.path.join(tdir, "coralpay_npp_operating_forecast_fy28.xlsx"), data_only=True)
        w_fy28 = {str(r[0]): int(r[3]) for r in list(wb["rail_wallet_forecast"].iter_rows(values_only=True))[1:] if r[0]}
        e_fy28 = {str(r[0]): int(r[3]) for r in list(wb["endpoint_count_forecast"].iter_rows(values_only=True))[1:] if r[0]}
        g_fy28 = {str(r[0]): float(r[3]) for r in list(wb["dispute_volume_growth"].iter_rows(values_only=True))[1:] if r[0]}

        # 3. Independent Step 1: 2-state MMPP MLE
        active_by_rail = {r: set() for r in rails}
        with open(os.path.join(tdir, "wallet_pkyc_registry_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["panel_status"] == "ACTIVE_FY25_FY27":
                    active_by_rail[row["rail"]].add(row["wallet_id"])

        seen_r = set()
        revs = {r: [] for r in rails}
        with open(os.path.join(tdir, "pkyc_wallet_reviews_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                rid = row["review_id"]
                if rid in seen_r:
                    continue
                seen_r.add(rid)
                r = row["rail"]
                if row["wallet_id"] not in active_by_rail[r]:
                    continue
                t_yr = (_parse_ts(row["review_timestamp"]) - HIST_START).total_seconds() / (365.0 * 86400.0)
                st = 1 if row["verified_state"] == "ACTIVE_MULE" else 0
                fl = float(row["verified_annual_illicit_aud"]) / 1e6 if row["verified_annual_illicit_aud"] else None
                revs[r].append((row["wallet_id"], t_yr, st, fl))

        s1_rail_base = {}
        s1_params = {}
        s1_arrays = {}
        for r in rails:
            w_map = {}
            w_ids, r_times, r_states, flows = [], [], [], []
            for wid, t_yr, st, fl in revs[r]:
                if wid not in w_map:
                    w_map[wid] = len(w_map)
                w_ids.append(w_map[wid])
                r_times.append(t_yr)
                r_states.append(st)
                if st == 1 and fl is not None:
                    flows.append(fl)
            wa, ta, sa = np.array(w_ids), np.array(r_times), np.array(r_states)
            q01, q10, nu0, nu1, pi1 = _fit_mmpp_independent(wa, ta, sa, len(active_by_rail[r]))
            s1_params[r] = (q01, q10, nu0, nu1, pi1)
            s1_arrays[r] = (wa, ta, sa)
            s1_rail_base[r] = w_fy28[r] * pi1 * float(np.mean(flows))

        l1_by_rule = {
            c["rule_name"]: sum(s1_rail_base[r] * (1.0 - float(c["velocity_cap_reduction"][r])) for r in rails)
            for c in cand_rules
        }

        # 4. Independent Step 2: within-endpoint + calendar-week 10-bin TWFE
        seen_a = set()
        aud_lookup = {}
        with open(os.path.join(tdir, "endpoint_security_audits_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["audit_id"] in seen_a:
                    continue
                seen_a.add(row["audit_id"])
                aud_lookup[(row["rail"], row["endpoint_id"], int(row["week_idx"]))] = float(row["verified_compromised_scam_aud"])

        seen_c = set()
        ep_by_rail = {r: set() for r in rails}
        u_lookup = {}
        with open(os.path.join(tdir, "endpoint_weekly_claims_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["claim_week_id"] in seen_c:
                    continue
                seen_c.add(row["claim_week_id"])
                r, eid, w = row["rail"], row["endpoint_id"], int(row["week_idx"])
                ep_by_rail[r].add(eid)
                u_lookup[(r, eid, w)] = float(row["total_unauth_claims_aud"])

        s2_rail_base = {}
        f2_obs_list, f2_gold_list = [], []
        for r in rails:
            eids = sorted(ep_by_rail[r])
            N = len(eids)
            U = np.zeros((N, WEEKS_TOTAL), dtype=float)
            is_aud = np.zeros((N, WEEKS_TOTAL), dtype=bool)
            S_aud = np.full((N, WEEKS_TOTAL), np.nan, dtype=float)
            L_arr = np.zeros(N, dtype=int)
            tau = np.zeros((N, WEEKS_TOTAL), dtype=int)
            for ei, eid in enumerate(eids):
                awks = []
                for w in range(WEEKS_TOTAL):
                    U[ei, w] = u_lookup[(r, eid, w)]
                    if (r, eid, w) in aud_lookup:
                        is_aud[ei, w] = True
                        S_aud[ei, w] = aud_lookup[(r, eid, w)]
                        awks.append(w)
                L_e = int(np.diff(awks)[0])
                L_arr[ei] = L_e
                tau[ei] = (np.arange(WEEKS_TOTAL) - (awks[0] % L_e)) % L_e
            s_wk, drop1 = _fit_s2_twfe_independent(U, is_aud, S_aud, L_arr, tau)
            s2_rail_base[r] = e_fy28[r] * s_wk * WEEKS_PER_YEAR / 1e6
            if r in ("payid_p2p", "qr_merchant"):
                wm = U.mean(axis=0)
                diff_u = (U[:, 1:] - U[:, :-1]) - (wm[1:] - wm[:-1])[None, :]
                f2_obs_list.append(float(np.mean(diff_u[is_aud[:, :-1]])))
                f2_gold_list.append(drop1)

        l2_by_rule = {
            c["rule_name"]: sum(s2_rail_base[r] * (1.0 - float(c["endpoint_api_screening_reduction"][r])) for r in rails)
            for c in cand_rules
        }

        # 5. Independent Step 3: turnover-weighted additive-intensity Poisson MLE
        q_idx = {q: i for i, q in enumerate(QUARTERS)}
        seen_p = set()
        acc_by_rail = {r: set() for r in rails}
        pos_lookup = {}
        with open(os.path.join(tdir, "account_auth_posture_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["posture_id"] in seen_p:
                    continue
                seen_p.add(row["posture_id"])
                r, aid, qi = row["rail"], row["account_id"], q_idx[row["quarter_id"]]
                acc_by_rail[r].add(aid)
                pos_lookup[(r, aid, qi)] = (float(row["quarterly_npp_outflow_aud"]), float(row["legacy_sms_session_share"]))

        seen_d = set()
        ato_rep = {}
        scam_rep = {}
        with open(os.path.join(tdir, "npp_disputed_transfers_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["claim_id"] in seen_d:
                    continue
                seen_d.add(row["claim_id"])
                k = (row["rail"], row["account_id"], q_idx[row["quarter_id"]])
                amt = float(row["amount_aud"])
                if row["claimant_reported_type"] == "UNAUTHORISED_ATO":
                    ato_rep[k] = ato_rep.get(k, 0.0) + amt
                else:
                    scam_rep[k] = scam_rep.get(k, 0.0) + amt

        s3_ato, s3_scam = {}, {}
        f3_obs_list = []
        for r in rails:
            aids = sorted(acc_by_rail[r])
            N = len(aids)
            V = np.zeros((N, len(QUARTERS)), dtype=float)
            x = np.zeros((N, len(QUARTERS)), dtype=float)
            yra = np.zeros((N, len(QUARTERS)), dtype=float)
            yrs = np.zeros((N, len(QUARTERS)), dtype=float)
            for ai, aid in enumerate(aids):
                for qi in range(len(QUARTERS)):
                    V[ai, qi], x[ai, qi] = pos_lookup[(r, aid, qi)]
                    yra[ai, qi] = ato_rep.get((r, aid, qi), 0.0)
                    yrs[ai, qi] = scam_rep.get((r, aid, qi), 0.0)
            lam, beta = _fit_s3_poisson_independent(V, x, yra + yrs)
            s3_ato[r] = float(np.sum(V * beta * x) / HIST_YEARS * g_fy28[r] / 1e6)
            s3_scam[r] = float(np.sum(V * lam) / HIST_YEARS * g_fy28[r] / 1e6)
            if r in ("payid_p2p", "qr_merchant"):
                r0 = float(np.sum(yra[x == 0.0]) / np.sum(V[x == 0.0]))
                r1 = float(np.sum(yra[x > 0.5]) / np.sum(V[x > 0.5]))
                f3_obs_list.append(r0 / r1)

        l3_by_rule = {}
        for c in cand_rules:
            tot3 = 0.0
            for r in rails:
                ae = float(c["disputed_transfer_controls"][r]["ato_control_eff"])
                se = float(c["disputed_transfer_controls"][r]["app_scam_control_eff"])
                tot3 += s3_ato[r] * (1.0 - ae) + s3_scam[r] * (1.0 - se)
            l3_by_rule[c["rule_name"]] = tot3

        # 6. Combine & verify exact call + archive diagnostics F1-F3
        tot_by_rule = {r: l1_by_rule[r] + l2_by_rule[r] + l3_by_rule[r] for r in rules}
        qual = [r for r in rules if tot_by_rule[r] < ceiling]
        call = qual[0] if qual else "Emergency Throttle"
        assert call == "Rule B", f"Independent verifier call={call}, totals={tot_by_rule}"

        f2_obs = float(np.mean(f2_obs_list))
        f3_obs = float(np.mean(f3_obs_list))
        assert f2_obs < -2400.0, f"Unexpected F2 obs={f2_obs}"
        assert f3_obs > 0.70, f"Unexpected F3 obs={f3_obs}"

        # 7. Verify golden.zip CSV and PPTX + submission.md match independently recomputed values!
        g_members = sorted(os.listdir(gdir))
        assert g_members == [
            "coralpay_npp_rule_selection_fy28.csv",
            "coralpay_risk_committee_deck_fy28.pptx",
        ], f"Unexpected golden.zip members: {g_members}"

        csv_rows = list(csv.DictReader(open(os.path.join(gdir, "coralpay_npp_rule_selection_fy28.csv"), "r", encoding="utf-8")))
        assert len(csv_rows) == 4
        for idx, row in enumerate(csv_rows):
            rn = row["rule_name"]
            assert rn == rules[idx]
            assert abs(float(row["l1_persistent_mule_aud_m"]) - l1_by_rule[rn]) <= 0.015, (rn, row["l1_persistent_mule_aud_m"], l1_by_rule[rn])
            assert abs(float(row["l2_endpoint_scam_aud_m"]) - l2_by_rule[rn]) <= 0.015, (rn, row["l2_endpoint_scam_aud_m"], l2_by_rule[rn])
            assert abs(float(row["l3_disputed_transfer_aud_m"]) - l3_by_rule[rn]) <= 0.015, (rn, row["l3_disputed_transfer_aud_m"], l3_by_rule[rn])
            assert abs(float(row["total_projected_outflows_aud_m"]) - tot_by_rule[rn]) <= 0.015, (rn, row["total_projected_outflows_aud_m"], tot_by_rule[rn])
            assert abs(float(row["headroom_aud_m"]) - (ceiling - tot_by_rule[rn])) <= 0.015

        prs = Presentation(os.path.join(gdir, "coralpay_risk_committee_deck_fy28.pptx"))
        assert len(prs.slides) == 7
        deck_txt = "\n".join(
            sh.text_frame.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
        ) + "\n" + "\n".join(
            c.text for sl in prs.slides for sh in sl.shapes if sh.has_table for rw in sh.table.rows for c in rw.cells
        )
        sub_txt = open(SUBMISSION_MD, "r", encoding="utf-8").read()
        for rn in rules:
            for val in (l1_by_rule[rn], l2_by_rule[rn], l3_by_rule[rn], tot_by_rule[rn]):
                s_val = f"{val:.2f}"
                assert s_val in deck_txt, f"Missing {s_val} ({rn}) in golden PPTX"
                assert s_val in sub_txt, f"Missing {s_val} ({rn}) in submission.md"

        print(
            "PASS  task38/generator/verify.py: independent recomputation matches golden.zip and submission.md "
            f"(Call={call}, Rule B={tot_by_rule['Rule B']:.2f} M, Keep Current={tot_by_rule['Keep Current']:.2f} M, "
            f"Rule A={tot_by_rule['Rule A']:.2f} M, Rule C={tot_by_rule['Rule C']:.2f} M, "
            f"F2_obs={f2_obs:.1f}, F3_obs={f3_obs:.4f})"
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
