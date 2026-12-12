#!/usr/bin/env python3
"""ag_task12/generator/verify.py: Completely independent bundle verifier (Architecture v7).
ZERO imports from ag_task12/generator/!
Reads ONLY ag_task12/target.zip, ag_task12/golden.zip, and ag_task12/submission.md,
independently recomputes Step 1 (LC interval sweep + tau=0.97 quantile frontier),
Step 2 (FINAL syndicated quote dedup + pairwise graph init + joint bilinear ALS affine
linking anchored at LAURENTIAN_REF + buyout roster inverse map + 3.80% CORRA),
Step 3 (unbalanced random-effects ANOVA + Gamma stop-loss E[min(L, D)] + Levene test),
verifies LibreOffice Calc recalculation has 0 errors, verifies PDF text extraction,
and confirms exact parity across golden.zip and submission.md.
"""
import csv
import datetime as dt
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy import optimize, stats

TASK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")
SECTORS = ("CORE_DISC", "XBDR_EXPT", "INDL_CONF")
REF_AGENT = "LAURENTIAN_REF"


def _parse_date(s):
    s = s.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Bad date: {s!r}")


def _parse_num(s):
    s = re.sub(r"^(?:CAD|C\$|\$)\s*", "", s.strip(), flags=re.I)
    s = re.sub(r"\s*bps$", "", s, flags=re.I).replace(",", "").strip()
    return None if not s else float(s)


def _fit_qr(x, y, tau=0.97):
    X = np.column_stack([np.ones_like(x), x])

    def obj(b):
        r = y - X @ b
        return float(np.sum(np.where(r >= 0.0, tau * r, (tau - 1.0) * r)))

    q10, q90 = np.quantile(x, [0.1, 0.9])
    y_lo = np.quantile(y[x <= np.quantile(x, 0.2)], tau)
    y_hi = np.quantile(y[x >= np.quantile(x, 0.8)], tau)
    sl0 = (y_hi - y_lo) / max(q90 - q10, 1e-4)
    b0 = np.array([y_lo - sl0 * q10, sl0])
    res = optimize.minimize(obj, b0, method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-7, "maxiter": 2000})
    return float(res.x[0]), float(-res.x[1])


def _fit_als_affine(fac, ag, y, n_ag):
    """Independent joint bilinear ALS affine linking initialized from pairwise graph OLS."""
    uniq, inv = np.unique(fac, return_inverse=True)
    n_f = len(uniq)
    order = np.argsort(inv, kind="mergesort")
    f_s, a_s, y_s = inv[order], ag[order], y[order]
    splits = np.flatnonzero(np.diff(f_s)) + 1
    pairs = {}
    for st, en in zip(np.concatenate([[0], splits]), np.concatenate([splits, [len(f_s)]])):
        if en - st < 2:
            continue
        for i in range(st, en):
            for j in range(i + 1, en):
                u, v, yu, yv = int(a_s[i]), int(a_s[j]), float(y_s[i]), float(y_s[j])
                if u > v:
                    u, v, yu, yv = v, u, yv, yu
                pairs.setdefault((u, v), []).append((yu, yv))
    edges = []
    for (u, v), pts in sorted(pairs.items()):
        if len(pts) < 15:
            continue
        arr = np.asarray(pts, dtype=float)
        sl, ic = np.polyfit(arr[:, 0], arr[:, 1], 1)
        if sl > 0.05:
            edges.append((u, v, float(ic), float(sl), float(len(pts))))
    K = n_ag - 1
    XB, yB, wB = [], [], []
    for u, v, c_uv, m_uv, np_ in edges:
        row = np.zeros(K)
        if v > 0:
            row[v - 1] = 1.0
        if u > 0:
            row[u - 1] = -1.0
        XB.append(row); yB.append(math.log(m_uv)); wB.append(np_)
    sw = np.sqrt(np.asarray(wB))
    b = np.ones(n_ag)
    b[1:] = np.exp(np.linalg.lstsq(np.asarray(XB) * sw[:, None], np.asarray(yB) * sw, rcond=None)[0])
    XA, yA = [], []
    for u, v, c_uv, _, _ in edges:
        row = np.zeros(K)
        if v > 0:
            row[v - 1] = 1.0
        if u > 0:
            row[u - 1] = -(b[v] / b[u])
        XA.append(row); yA.append(c_uv)
    a = np.zeros(n_ag)
    a[1:] = np.linalg.lstsq(np.asarray(XA) * sw[:, None], np.asarray(yA) * sw, rcond=None)[0]

    for _ in range(180):
        bo, ao = b[ag], a[ag]
        th = np.bincount(inv, weights=bo * (y - ao), minlength=n_f) / np.maximum(np.bincount(inv, weights=bo * bo, minlength=n_f), 1e-12)
        a_n, b_n = a.copy(), b.copy()
        for j in range(1, n_ag):
            m = ag == j
            tj, yj = th[inv[m]], y[m]
            mt, my = float(tj.mean()), float(yj.mean())
            bj = float(np.sum((tj - mt) * (yj - my)) / max(float(np.sum((tj - mt) ** 2)), 1e-12))
            a_n[j] = my - bj * mt
            b_n[j] = bj
        if max(float(np.max(np.abs(a_n - a))), float(np.max(np.abs(b_n - b))) * 100.0) < 1e-8:
            a, b = a_n, b_n
            break
        a, b = a_n, b_n
    return a, b


def _e_min_gamma(mu, sd, D):
    k = (mu / sd) ** 2
    th = (sd ** 2) / mu
    return float(mu * stats.gamma.cdf(D, a=k + 1.0, scale=th) + D * stats.gamma.sf(D, a=k, scale=th))


def main():
    assert os.path.isfile(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.isfile(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"
    assert os.path.isfile(SUBMISSION_MD), f"Missing {SUBMISSION_MD}"
    sub_txt = open(SUBMISSION_MD, encoding="utf-8").read()

    work = tempfile.mkdtemp(prefix="verify-ag12-v7-")
    try:
        tdir = os.path.join(work, "target")
        gdir = os.path.join(work, "golden")
        os.makedirs(tdir); os.makedirs(gdir)
        with zipfile.ZipFile(TARGET_ZIP) as zt:
            zt.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zg:
            zg.extractall(gdir)
        if os.path.isdir(os.path.join(tdir, "target")):
            tdir = os.path.join(tdir, "target")

        # 0. Verify Term Sheet PDF text extraction and pinned constants
        pdf_path = os.path.join(tdir, "Laurentian_FY28_Buyout_Term_Sheet.pdf")
        pdf_txt = re.sub(r"\s+", " ", "\n".join((p.extract_text() or "") for p in PdfReader(pdf_path).pages))
        for token in (
            "CAD 5.00M", "1 July 2027 to 30 June 2028", "30 April 2027", "14 May 2027",
            "CANCELLED_PRE_ISSUE", "VOID_SUPERSEDED", "LAURENTIAN_REF", "3.80%",
            "135.0M", "225.0M", "315.0M", "VOID_REVERSED", "5.90%", "475.0M", "3.40", "3.60", "3.80",
        ):
            assert token in pdf_txt, f"Term Sheet PDF missing pinned token: {token}"

        # Read commercial terms from pro forma XLSX
        wb_pf = openpyxl.load_workbook(os.path.join(tdir, "buyout_pro_forma_summary_fy28.xlsx"), data_only=True)
        ws_pf = wb_pf["Buyout Terms & Costs"]
        fixed_amort = {str(r[0]).strip(): float(r[6]) for r in ws_pf.iter_rows(min_row=5, max_row=7, values_only=True)}
        hurdle = float(ws_pf["C9"].value)
        assert abs(hurdle - 5.0) < 1e-9

        # ---------------------------------------------------------------------
        # STEP 1: Independent LC interval reconstruction + QR frontier
        # ---------------------------------------------------------------------
        daily = {}
        with open(os.path.join(tdir, "facility_daily_balances.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                k = (row["facility_id"].strip(), _parse_date(row["obs_date"]))
                if k not in daily:
                    daily[k] = (row["sector"].strip(), _parse_num(row["credit_limit_cad_m"]), _parse_num(row["drawn_balance_cad_m"]))
        assert len(daily) == 27000, f"Expected 27,000 unique facility-days, got {len(daily)}"

        lcs = {}
        with open(os.path.join(tdir, "import_lc_schedules.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                lcid = row["lc_id"].strip()
                if lcid not in lcs:
                    lcs[lcid] = (
                        row["facility_id"].strip(),
                        _parse_date(row["issue_date"]),
                        _parse_date(row["expiry_date"]),
                        _parse_num(row["lc_face_cad_m"]),
                        row["status"].strip().upper(),
                    )
        by_fac_lc = {}
        for fac, iss, exp, face, st in lcs.values():
            if st in ("ISSUED", "SETTLED"):
                by_fac_lc.setdefault(fac, []).append((iss, exp, face))

        all_dates = sorted({d for (_, d) in daily})
        nd = len(all_dates)
        facs_by_sec = {}
        for (fac, _), (sec, _, _) in daily.items():
            facs_by_sec.setdefault(sec, set()).add(fac)

        s1_params = {}
        for s in SECTORS:
            xs, ys = [], []
            for fac in sorted(facs_by_sec[s]):
                diff = np.zeros(nd + 1)
                for iss, exp, face in by_fac_lc.get(fac, []):
                    lo = max(0, int(np.searchsorted(all_dates, iss, side="left")))
                    hi = min(nd - 1, int(np.searchsorted(all_dates, exp, side="right")) - 1)
                    if lo <= hi:
                        diff[lo] += face
                        diff[hi + 1] -= face
                act = np.cumsum(diff[:-1])
                lims = np.array([daily[(fac, d)][1] for d in all_dates])
                drws = np.array([daily[(fac, d)][2] for d in all_dates])
                xs.append(act / lims)
                ys.append(drws / lims)
            s1_params[s] = _fit_qr(np.concatenate(xs), np.concatenate(ys), tau=0.97)

        s1_fee = {s: 0.0 for s in SECTORS}
        with open(os.path.join(tdir, "fy28_facility_lc_plan.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                s = row["buyout_option"].strip()
                lim = float(row["planned_limit_cad_m"])
                lc = float(row["scheduled_lc_face_cad_m"])
                dem = float(row["pipeline_demand_cad_m"])
                fr = float(row["contracted_annual_fee_rate"])
                a, ph = s1_params[s]
                cap = lim * max(0.0, a - ph * (lc / lim))
                s1_fee[s] += min(dem, cap) * (fr / 12.0)

        # ---------------------------------------------------------------------
        # STEP 2: Independent multi-hop affine syndicated spread network linking
        # ---------------------------------------------------------------------
        q_dedup = {}
        with open(os.path.join(tdir, "syndicated_facility_quotes.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                qid = row["quote_id"].strip()
                if qid not in q_dedup:
                    q_dedup[qid] = (
                        row["facility_id"].strip(),
                        row["syndicate_agent_id"].strip(),
                        _parse_num(row["quoted_spread_bps"]),
                        row["quote_status"].strip().upper(),
                    )
        final_q = [(fid, ag, sp) for fid, ag, sp, st in q_dedup.values() if st == "FINAL"]
        assert len(final_q) == 12300, f"Expected 12,300 FINAL quotes, got {len(final_q)}"

        reg_cnt = 0
        with open(os.path.join(tdir, "syndicate_facilities_register.csv"), encoding="utf-8") as fh:
            for _ in csv.DictReader(fh):
                reg_cnt += 1
        assert reg_cnt == 5900, f"Expected 5,900 facilities in register, got {reg_cnt}"

        facs_u = sorted({fid for fid, _, _ in final_q})
        ags_u = [REF_AGENT] + sorted({ag for _, ag, _ in final_q if ag != REF_AGENT})
        f_idx = {f: i for i, f in enumerate(facs_u)}
        a_idx = {a: i for i, a in enumerate(ags_u)}
        arr_f = np.array([f_idx[fid] for fid, _, _ in final_q], dtype=int)
        arr_a = np.array([a_idx[ag] for _, ag, _ in final_q], dtype=int)
        arr_y = np.array([sp for _, _, sp in final_q], dtype=float)
        a_hat, b_hat = _fit_als_affine(arr_f, arr_a, arr_y, len(ags_u))

        f_sched = {}
        with open(os.path.join(tdir, "fy28_buyout_funding_schedules.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                f_sched[row["buyout_option"].strip()] = (
                    float(row["fy28_funded_ead_cad_m"]),
                    row["seller_syndicate_agent"].strip(),
                    float(row["fy28_corra_benchmark_pct"]),
                )
        by_b = {s: [] for s in SECTORS}
        with open(os.path.join(tdir, "buyout_legacy_spread_quotes.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                by_b[row["buyout_option"].strip()].append((
                    row["seller_syndicate_agent"].strip(),
                    float(row["funded_balance_cad_m"]),
                    float(row["quoted_spread_bps"]),
                ))
        s2_carry = {}
        for s in SECTORS:
            ead, sag, corra = f_sched[s]
            j = a_idx[sag]
            bals = np.array([x[1] for x in by_b[s]])
            sps = np.array([x[2] for x in by_b[s]])
            ref_bps = float(np.sum((bals / bals.sum()) * ((sps - a_hat[j]) / b_hat[j])))
            s2_carry[s] = ead * ((corra + ref_bps / 100.0) / 100.0)

        # ---------------------------------------------------------------------
        # STEP 3: Independent ANOVA variance components + Gamma stop-loss
        # ---------------------------------------------------------------------
        obs_dedup = {}
        with open(os.path.join(tdir, "obligor_loss_records.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                oqid = row["obligor_qtr_id"].strip()
                if oqid not in obs_dedup:
                    obs_dedup[oqid] = (
                        row["sector"].strip(),
                        row["pool_id"].strip(),
                        _parse_num(row["realized_loss_rate"]),
                        row["record_status"].strip().upper(),
                    )
        by_sec_pool = {s: {} for s in SECTORS}
        settled_n = 0
        for sec, pid, lr, st in obs_dedup.values():
            if st == "SETTLED":
                settled_n += 1
                by_sec_pool[sec].setdefault(pid, []).append(lr)
        assert settled_n == 33120, f"Expected 33,120 settled obligor-quarters, got {settled_n}"

        s3_params = {}
        within_res = []
        for s in SECTORS:
            pools = list(by_sec_pool[s].values())
            sizes = np.array([len(p) for p in pools], dtype=float)
            means = np.array([np.mean(p) for p in pools], dtype=float)
            obs_all = np.concatenate([np.array(p, dtype=float) for p in pools])
            pq_idx = np.concatenate([np.full(len(p), i, dtype=int) for i, p in enumerate(pools)])
            N, G = len(obs_all), len(pools)
            grand = float(obs_all.mean())
            msw = float(np.sum((obs_all - means[pq_idx]) ** 2) / (N - G))
            msb = float(np.sum(sizes * (means - grand) ** 2) / (G - 1))
            n0 = float((N - np.sum(sizes ** 2) / N) / (G - 1))
            tau2 = max(1e-10, (msb - msw) / n0)
            s3_params[s] = (grand, tau2, msw)
            within_res.append(obs_all - means[pq_idx])
        lev_F, lev_p = stats.levene(*within_res, center="median")
        assert lev_p < 1e-30, f"Levene p={lev_p}"

        s3_ecl = {}
        with open(os.path.join(tdir, "fy28_tranche_treaty_terms.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                s = row["buyout_option"].strip()
                E = float(row["annual_insured_exposure_cad_m"])
                m = int(row["quarterly_tranche_obligors"])
                D = float(row["stop_loss_deductible_rate"])
                mu, t2, s2 = s3_params[s]
                sd_m = math.sqrt(t2 + s2 / m)
                s3_ecl[s] = E * _e_min_gamma(mu, sd_m, D)

        nc = {s: s1_fee[s] - s2_carry[s] - s3_ecl[s] - fixed_amort[s] for s in SECTORS}
        nc["PASS"] = hurdle
        winner = max(nc, key=lambda k: nc[k])
        assert winner == "CORE_DISC", f"Independent verifier winner={winner}: {nc}"

        # ---------------------------------------------------------------------
        # Verify golden.zip (exact file + LibreOffice Calc recalc + parity)
        # ---------------------------------------------------------------------
        gfiles = sorted(os.listdir(gdir))
        assert gfiles == ["laurentian_buyout_valuation_fy28.xlsx"], gfiles
        gpath = os.path.join(gdir, gfiles[0])
        prof = "file://" + os.path.join(work, "lo-profile")
        calc_dir = os.path.join(work, "calc_out")
        os.makedirs(calc_dir)
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx",
             "--outdir", calc_dir, gpath],
            check=True, capture_output=True, timeout=120,
        )
        wb_calc = openpyxl.load_workbook(os.path.join(calc_dir, gfiles[0]), data_only=True)
        bad_toks = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "Err:")
        for sname in wb_calc.sheetnames:
            for row in wb_calc[sname].iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, str) and any(t in v for t in bad_toks):
                        raise AssertionError(f"Calc formula error in {sname}: {v}")
        ws1 = wb_calc["Buyout Recommendation"]
        for idx, s in enumerate(SECTORS):
            r = 6 + idx
            assert abs(float(ws1[f"C{r}"].value) - s1_fee[s]) < 0.005, (s, "S1", ws1[f"C{r}"].value, s1_fee[s])
            assert abs(float(ws1[f"D{r}"].value) - s2_carry[s]) < 0.005, (s, "S2", ws1[f"D{r}"].value, s2_carry[s])
            assert abs(float(ws1[f"E{r}"].value) - s3_ecl[s]) < 0.005, (s, "S3", ws1[f"E{r}"].value, s3_ecl[s])
            assert abs(float(ws1[f"G{r}"].value) - nc[s]) < 0.005, (s, "NC", ws1[f"G{r}"].value, nc[s])
        assert str(ws1["I6"].value) == "ACQUIRE"
        assert str(ws1["I7"].value) == "REJECT"
        assert str(ws1["I8"].value) == "REJECT"

        assert "Acquire Core Invoice Discounting" in sub_txt
        for s in SECTORS:
            assert f"{s1_fee[s]:.3f}" in sub_txt, f"S1 {s}={s1_fee[s]:.3f} missing from submission.md"
            assert f"{s2_carry[s]:.3f}" in sub_txt, f"S2 {s}={s2_carry[s]:.3f} missing from submission.md"
            assert f"{s3_ecl[s]:.3f}" in sub_txt, f"S3 {s}={s3_ecl[s]:.3f} missing from submission.md"
            assert f"{nc[s]:.3f}" in sub_txt, f"NC {s}={nc[s]:.3f} missing from submission.md"

        print("PASS  verify.py (independent zero-generator-import verification complete)")
        print("  Recomputed S1 Fee Rev:", {s: round(s1_fee[s], 3) for s in SECTORS})
        print("  Recomputed S2 Carry  :", {s: round(s2_carry[s], 3) for s in SECTORS})
        print("  Recomputed S3 Ret ECL:", {s: round(s3_ecl[s], 3) for s in SECTORS})
        print("  Recomputed Net Contrib:", {k: round(v, 3) for k, v in nc.items()}, "-> winner:", winner)
        print(f"  Cross-sector Levene F={lev_F:.2f}, p={lev_p:.2e}; Calc 0 formula errors; PDF & submission.md verified.")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
