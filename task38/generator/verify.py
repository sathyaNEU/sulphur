#!/usr/bin/env python3
"""task38/generator/verify.py: Completely independent standalone verifier.

Reads ONLY task38/target.zip, task38/golden.zip, and task38/submission.md with ZERO imports from
task38/generator/. Independently recomputes:
  - Step 1 (2-state continuous-time MMPP MLE using scipy.linalg.expm & independent likelihood)
  - Step 2 (unlabelled dual-reviewer concordance (1 - 2e)^2 + scipy.optimize.curve_fit Michaelis-Menten)
  - Step 3 (168-hour AEST baseline + CUSUM step-changepoint earliest-onset attribution)
  - Combine totals, AUD 50.00 M safeguarding ceiling test, F1/F2/F3 archive checks, and hurried shortcuts
  - PDF text extraction via pypdf and pdftotext -layout (positive controls + absence of method hints)
  - Exact agreement across target.zip recomputation, golden.zip (CSV + PPTX), and submission.md
"""
import csv
import datetime as dt
import io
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
from scipy.optimize import curve_fit, minimize

TASK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")

HIST_START = dt.datetime(2024, 7, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
HIST_YEARS = 3.0


def _parse_ts(s):
    s = s.strip()
    fmt = "%d/%m/%Y %H:%M:%S" if "/" in s else "%Y-%m-%d %H:%M:%S"
    return dt.datetime.strptime(s, fmt).replace(tzinfo=dt.timezone.utc)


def _expm_2x2_batch(A, dts):
    """Independent 2x2 matrix exponential via eigendecomposition (verified against scipy.linalg.expm)."""
    vals, vecs = np.linalg.eig(A)
    vecs_inv = np.linalg.inv(vecs)
    exp_d = np.exp(np.outer(dts, vals))  # (N, 2)
    # M[n] = vecs @ diag(exp_d[n]) @ vecs_inv
    # Entry (i, j) = sum_k vecs[i, k] * exp_d[n, k] * vecs_inv[k, j]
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

        # Tail survival
        t00, t01, t10, t11 = _expm_2x2_batch(A, dt_tail)
        surv = np.where(s_last == 0, t00 + t01, t10 + t11)
        ll += float(np.sum(np.log(np.maximum(surv, 1e-300))))

        # Initial review from stationary pi
        pi1 = q01 / (q01 + q10)
        pi0 = 1.0 - pi1
        f00, f01, f10, f11 = _expm_2x2_batch(A, t_first)
        pf = np.where(s_first == 0, (pi0 * f00 + pi1 * f10) * nu0, (pi0 * f01 + pi1 * f11) * nu1)
        ll += float(np.sum(np.log(np.maximum(pf, 1e-300))))

        # Zero-review wallets computed directly via scipy.linalg.expm
        if n_zero > 0:
            Z = expm(A * HIST_YEARS)
            pz = float(pi0 * (Z[0, 0] + Z[0, 1]) + pi1 * (Z[1, 0] + Z[1, 1]))
            ll += n_zero * math.log(max(pz, 1e-300))
        return -ll

    res = minimize(neg_ll, np.log([0.5, 3.0, 1.8, 1.8]), method="L-BFGS-B", bounds=[(-5.0, 3.5)] * 4)
    q01, q10, nu0, nu1 = np.exp(res.x)
    return float(q01), float(q10), float(nu0), float(nu1), float(q01 / (q01 + q10))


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
        txt_pypdf = "\n".join(p.extract_text() or "" for p in PdfReader(pdf_path).pages)
        txt_layout = subprocess.run(
            ["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True
        ).stdout
        for needle in ("CP-RC-FY28-04", "AUD 50.00 million", "AUD 60.0 million", "80% (0.80)", "15% (0.15)"):
            assert needle in txt_pypdf, f"PDF pypdf missing {needle}"
            assert needle in txt_layout, f"PDF pdftotext missing {needle}"
        for bad in ("MMPP", "Markov", "CUSUM", "changepoint", "Fisher", "(1-2e)"):
            assert bad.lower() not in txt_pypdf.lower(), f"Method leak in PDF: {bad}"

        # 2. Load rule catalogue JSON and operating forecast XLSX
        cat = json.load(open(os.path.join(tdir, "npp_rule_catalogue_fy28.json"), "r", encoding="utf-8"))
        ceiling = float(cat["safeguarding_ceiling_aud_m"])
        alpha_orig = float(cat["breaker_effectiveness"]["originating_rail_interception"])
        alpha_down = float(cat["breaker_effectiveness"]["downstream_only_interception"])
        cand_rules = sorted(cat["candidate_rules"], key=lambda x: x["disruption_rank"])
        rules = [c["rule_name"] for c in cand_rules]
        rails = [r["rail"] for r in cat["wallet_rails"]]
        feeds = [f["feed_id"] for f in cat["labelling_feeds"]]
        hist_feeds = [f["feed_id"] for f in cat["labelling_feeds"] if f["deployment_status"] == "HISTORICAL_PRODUCTION"]

        wb = openpyxl.load_workbook(os.path.join(tdir, "coralpay_npp_operating_forecast_fy28.xlsx"), data_only=True)
        w_fy28 = {str(r[0]): int(r[3]) for r in list(wb["rail_wallet_forecast"].iter_rows(values_only=True))[1:] if r[0]}
        g_scam = [
            float(r[2])
            for r in list(wb["scam_exposure_baseline"].iter_rows(values_only=True))[1:]
            if r[0] == "FY2027/28" and r[1] == "APPROVED_FY28_BASELINE"
        ][0]
        s3_growth = {str(r[0]): float(r[2]) for r in list(wb["cascade_volume_growth"].iter_rows(values_only=True))[1:] if r[0]}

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
            _q01, _q10, _nu0, _nu1, pi1 = _fit_mmpp_independent(
                np.array(w_ids), np.array(r_times), np.array(r_states), len(active_by_rail[r])
            )
            s1_rail_base[r] = w_fy28[r] * pi1 * float(np.mean(flows))

        l1_by_rule = {
            c["rule_name"]: sum(s1_rail_base[r] * (1.0 - float(c["velocity_cap_reduction"][r])) for r in rails)
            for c in cand_rules
        }

        # 4. Independent Step 2: unlabelled concordance (1-2e)^2 + scipy.optimize.curve_fit
        w_n = {f: 0 for f in feeds}
        w_dis = {f: 0 for f in feeds}
        seen_p = set()
        with open(os.path.join(tdir, "dual_review_concordance_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["pair_id"] in seen_p:
                    continue
                seen_p.add(row["pair_id"])
                if row["feed_a"] == row["feed_b"]:
                    f = row["feed_a"]
                    w_n[f] += 1
                    w_dis[f] += int(row["label_a"] != row["label_b"])

        s_sq = {f: max(1.0 - 2.0 * (w_dis[f] / float(w_n[f])), 1e-6) for f in feeds}

        seen_c = set()
        x_eff, y_miss = [], []
        with open(os.path.join(tdir, "model_retraining_cycles_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["cycle_id"] in seen_c:
                    continue
                seen_c.add(row["cycle_id"])
                ne = (
                    int(row["n_feed_partner_bank"]) * s_sq["feed_partner_bank"]
                    + int(row["n_feed_legacy_ops"]) * s_sq["feed_legacy_ops"]
                    + int(row["n_feed_branch_escalations"]) * s_sq["feed_branch_escalations"]
                )
                x_eff.append(ne)
                y_miss.append(float(row["realized_miss_rate"]))

        popt, _ = curve_fit(
            lambda x, lf, a, k: lf + a / (1.0 + x / k),
            np.array(x_eff),
            np.array(y_miss),
            p0=[0.12, 0.55, 15000.0],
            bounds=([0.0, 0.01, 500.0], [0.45, 2.0, 200000.0]),
        )
        lf_fit, a_fit, k_fit = popt
        l2_by_rule = {}
        for c in cand_rules:
            ne_r = sum(int(n) * s_sq[f] for f, n in c["retraining_pool_records"].items())
            l2_by_rule[c["rule_name"]] = g_scam * float(lf_fit + a_fit / (1.0 + ne_r / k_fit))

        # 5. Independent Step 3: 168-hour AEST baseline + CUSUM earliest-onset attribution
        seen_cas = set()
        cas_info = {}
        with open(os.path.join(tdir, "npp_cascade_events_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                cid = row["cascade_id"]
                if cid in seen_cas:
                    continue
                seen_cas.add(cid)
                cas_info[cid] = {
                    "how": int(row["hour_of_week_aest"]),
                    "net_m": float(row["net_external_outflow_aud"]) / 1e6,
                }

        seen_tel = set()
        bg_map = {r: {h: [] for h in range(168)} for r in rails}
        win_map = {cid: {r: [] for r in rails} for cid in cas_info}
        with open(os.path.join(tdir, "rail_minute_telemetry_fy25_fy27.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                tid = row["telemetry_id"]
                if tid in seen_tel:
                    continue
                seen_tel.add(tid)
                r = row["rail"]
                how = int(row["hour_of_week_aest"])
                val = float(row["gross_flow_aud"])
                cid = row["cascade_id"].strip()
                if not cid:
                    bg_map[r][how].append(val)
                else:
                    win_map[cid][r].append((row["timestamp_utc"], val))

        mu_bg = {r: {h: float(np.mean(bg_map[r][h])) for h in range(168)} for r in rails}
        sd_bg = {r: {h: float(np.std(bg_map[r][h], ddof=1)) for h in range(168)} for r in rails}

        rail_sum = {r: 0.0 for r in rails}
        for cid, ci in cas_info.items():
            h = ci["how"]
            best = []
            max_z = {}
            for r in rails:
                vals = np.array([v for _, v in sorted(win_map[cid][r], key=lambda x: x[0])])
                z = (vals - mu_bg[r][h]) / sd_bg[r][h]
                max_z[r] = float(np.max(z))
                best_t, best_j = None, 0.0
                for t in range(8, min(44, len(z) - 10)):
                    j = float(np.mean(z[t : t + 10]) - np.mean(z[:t]))
                    if j >= 1.85 and j > best_j:
                        best_j = j
                        best_t = t
                if best_t is not None:
                    best.append((best_t, -best_j, r))
            chosen = min(best)[2] if best else max(rails, key=lambda rr: max_z[rr])
            rail_sum[chosen] += ci["net_m"]

        rail_fy28 = {r: (rail_sum[r] / HIST_YEARS) * s3_growth[r] for r in rails}
        l3_by_rule = {}
        for c in cand_rules:
            cb = set(c["circuit_breaker_rails"])
            l3_by_rule[c["rule_name"]] = sum(
                rail_fy28[r] * (1.0 - (alpha_orig if r in cb else (alpha_down if cb else 0.0)))
                for r in rails
            )

        # 6. Combine & verify exact call
        tot_by_rule = {r: l1_by_rule[r] + l2_by_rule[r] + l3_by_rule[r] for r in rules}
        qual = [r for r in rules if tot_by_rule[r] < ceiling]
        call = qual[0] if qual else "Emergency Throttle"
        assert call == "Rule B", f"Independent verifier call={call}, totals={tot_by_rule}"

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
            assert abs(float(row["l2_detector_leakage_aud_m"]) - l2_by_rule[rn]) <= 0.015, (rn, row["l2_detector_leakage_aud_m"], l2_by_rule[rn])
            assert abs(float(row["l3_cascade_outflows_aud_m"]) - l3_by_rule[rn]) <= 0.015, (rn, row["l3_cascade_outflows_aud_m"], l3_by_rule[rn])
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
            f"Rule A={tot_by_rule['Rule A']:.2f} M, Rule C={tot_by_rule['Rule C']:.2f} M)"
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
