#!/usr/bin/env python3
"""task34/generator/verify.py: Completely independent zip-only verifier reading ONLY
task34/target.zip and task34/task34_golden.zip.

NEVER imports core.py, reader.py, results.py, world.py, or generator/figures.json!
Independently parses all shipped CSVs, XLSX, and PDFs from target.zip, recomputes all
21 regional channel 2027 PDs, all 7 net credit spreads, and the Top-3 funded call
(UPP, LNK, MLM; runner-up UME), and reconciles every figure against all three files
inside task34_golden.zip.
"""
import csv
import datetime as dt
import io
import itertools
import math
import os
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl
from pptx import Presentation
from pypdf import PdfReader
from scipy.optimize import minimize
from scipy.special import erf, expit

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task34_golden.zip")

REGIONS = ("UPP", "LNK", "MLM", "UME", "ORB", "JNK", "KRL")
GRADES = {"G1": 0, "G2": 1, "G3": 2, "G4": 3}
PATHS = np.array(list(itertools.product(range(4), repeat=4)), dtype=int)
P0, P1, P2, P3 = PATHS[:, 0], PATHS[:, 1], PATHS[:, 2], PATHS[:, 3]


def _norm_cdf(x):
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=float) / math.sqrt(2.0)))


def _parse_date(s):
    s = s.strip()
    if len(s) == 10 and s[4] == "-":
        return dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    if len(s) == 10 and s[2] == "/":
        return dt.date(int(s[6:10]), int(s[3:5]), int(s[0:2]))
    raise ValueError(f"Bad date: {s!r}")


def _fit_probit(X, y, l2=1e-4):
    def nll_grad(b):
        eta = np.clip(X @ b, -12.0, 12.0)
        mu = np.clip(_norm_cdf(eta), 1e-12, 1.0 - 1e-12)
        dmu = np.exp(-0.5 * eta * eta) / math.sqrt(2.0 * math.pi)
        nll = -np.sum(y * np.log(mu) + (1.0 - y) * np.log(1.0 - mu)) + 0.5 * l2 * np.sum(b[1:] ** 2)
        g = X.T @ ((mu - y) * dmu / (mu * (1.0 - mu)))
        g[1:] += l2 * b[1:]
        return float(nll), g

    b0 = np.zeros(X.shape[1])
    b0[0] = -2.0
    return minimize(nll_grad, b0, jac=True, method="BFGS", options={"gtol": 1e-6, "maxiter": 200}).x


def _emit_sym(eps, dec):
    e, d = float(np.clip(eps, 1e-5, 0.72)), float(np.clip(dec, 0.05, 0.98))
    M = np.zeros((4, 4))
    for z in range(4):
        w = np.array([0.0 if y == z else d ** abs(y - z) for y in range(4)])
        w /= w.sum()
        M[z] = e * w
        M[z, z] = 1.0 - e
    return M


def _unpack_t4(p):
    lg = np.zeros((4, 4))
    k = 0
    for i in range(4):
        for j in range(4):
            if i != j:
                lg[i, j] = p[k]
                k += 1
    lg -= lg.max(axis=1, keepdims=True)
    e = np.exp(lg)
    return e / e.sum(axis=1, keepdims=True)


def _hmm_fwd(pi1, T4, M):
    a1 = pi1[None, :] * M[:, P0].T
    a2 = (a1 @ T4) * M[:, P1].T
    a3 = (a2 @ T4) * M[:, P2].T
    a4 = (a3 @ T4) * M[:, P3].T
    pp = np.clip(a4.sum(axis=1), 1e-15, 1.0)
    return pp, a4 / pp[:, None]


def main():
    assert os.path.exists(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.exists(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"

    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        # 1. Read governing brief PDF and verify key pinned clauses
        brief_txt = " ".join(" ".join((p.extract_text() or "").split()) for p in PdfReader(io.BytesIO(zt.read("SKH_2027_SME_Credit_Allocation_Brief.pdf"))).pages)
        assert "SEK 900.0 million" in brief_txt and "200.0 basis points" in brief_txt and "M_2027 = 0.00" in brief_txt
        assert "drawn overdraft balance minus operating account cash balance" in brief_txt

        # Parameters workbook
        wb_p = openpyxl.load_workbook(io.BytesIO(zt.read("book_parameters_2027.xlsx")), data_only=True)
        margins = {}
        for row in wb_p["DESK_MARGINS"].iter_rows(min_row=2, values_only=True):
            if row[0]:
                margins[str(row[0]).strip().upper()] = float(row[3])
        w_map, lgd_map = {}, {}
        for row in wb_p["SLEEVE_WEIGHTS_LGD"].iter_rows(min_row=2, values_only=True):
            if row[0]:
                bk = str(row[0]).strip().upper()
                w_map[bk], lgd_map[bk] = float(row[2]), float(row[3])
        b_map = {str(r[0]).strip(): r[1] for r in wb_p["MACRO_BASELINE_2027"].iter_rows(min_row=2, values_only=True) if r[0]}
        w_wc, w_tl, w_cre = w_map["WC"], w_map["TL"], w_map["CRE"]
        l_wc, l_tl, l_cre = lgd_map["WC"], lgd_map["TL"], lgd_map["CRE"]
        hurdle, top_k = float(b_map["min_net_spread_bps"]), int(b_map["max_funded_desk_count"])

        # 2. Step 1 independent WC cycle-rebuilt accrual probit
        macro_yr = {
            int(r["calendar_year"]): float(r["annual_credit_stress_index"])
            for r in csv.DictReader(io.StringIO(zt.read("macro_credit_index_2022_2027.csv").decode()))
        }
        seen_tx = set()
        sup_ev = defaultdict(list)
        tax_ev = defaultdict(list)
        for r in csv.DictReader(io.StringIO(zt.read("wc_clearing_flows_2022_2026.csv").decode())):
            tx = r["clearing_txn_id"].strip()
            if tx in seen_tx:
                continue
            seen_tx.add(tx)
            cat = r["flow_category"].strip().upper()
            if cat not in ("SUPPLIER_SETTLEMENT", "TAX_REMITTANCE"):
                continue
            syr = int(r["snapshot_year"])
            doy = (_parse_date(r["clearing_date"]) - dt.date(syr, 1, 1)).days + 1
            key = (r["firm_id"].strip(), syr)
            if cat == "SUPPLIER_SETTLEMENT":
                sup_ev[key].append((doy, int(r["amount_sek"])))
            else:
                tax_ev[key].append((doy, int(r["amount_sek"])))

        def _accrual_gap(evs, lim, yr_days):
            es = sorted(evs, key=lambda x: x[0])
            s_d = float(yr_days - es[-1][0])
            span = float(es[-1][0] - es[0][0])
            rate_L = sum(float(a) / lim for _, a in es[1:]) / span
            return rate_L * s_d

        seen_h1 = {}
        for r in csv.DictReader(io.StringIO(zt.read("wc_closed_book_2022_2025.csv").decode())):
            fid = r["facility_id"].strip()
            if fid in seen_h1:
                continue
            seen_h1[fid] = (
                r["firm_id"].strip(), r["region_desk"].strip().upper(), int(r["snapshot_year"]),
                int(r["performance_year"]), float(int(r["committed_limit_sek"])),
                float(int(r["net_drawn_sek"])), float(r["uc_score_z"]),
                float(r["equity_ratio_z"]), int(r["default_12m"]),
            )
        X1_h, y1_h = [], []
        for _, (firm, _, syr, pyr, lim, drawn, uc, eq, yv) in sorted(seen_h1.items()):
            yd = 366 if syr == 2024 else 365
            u_reb = (drawn / lim) + _accrual_gap(sup_ev[(firm, syr)], lim, yd) + _accrual_gap(tax_ev[(firm, syr)], lim, yd)
            X1_h.append([1.0, u_reb, uc, eq, macro_yr[pyr]])
            y1_h.append(yv)
        b1 = _fit_probit(np.array(X1_h), np.array(y1_h, dtype=float))

        seen_a1 = {}
        for r in csv.DictReader(io.StringIO(zt.read("wc_active_book_2026q4.csv").decode())):
            if r["performing_status"].strip().upper() != "PERFORMING":
                continue
            fid = r["facility_id"].strip()
            if fid in seen_a1:
                continue
            seen_a1[fid] = (
                r["firm_id"].strip(), r["region_desk"].strip().upper(),
                float(int(r["committed_limit_sek"])), float(int(r["net_drawn_sek"])),
                float(r["uc_score_z"]), float(r["equity_ratio_z"]),
            )
        p1_by_reg = defaultdict(list)
        for _, (firm, reg, lim, drawn, uc, eq) in sorted(seen_a1.items()):
            u_reb = (drawn / lim) + _accrual_gap(sup_ev[(firm, 2026)], lim, 365) + _accrual_gap(tax_ev[(firm, 2026)], lim, 365)
            eta = b1[0] + b1[1] * u_reb + b1[2] * uc + b1[3] * eq + b1[4] * macro_yr[2027]
            p1_by_reg[reg].append(float(_norm_cdf(eta)))
        pd_wc = {reg: 100.0 * float(np.mean(p1_by_reg[reg])) for reg in REGIONS}

        # 3. Step 2 independent TL 4-state HMM deconvolution
        hc = np.zeros(256, dtype=float)
        hd = np.zeros(256, dtype=float)
        seen_tl = set()
        for r in csv.DictReader(io.StringIO(zt.read("tl_quarterly_ratings_2022_2025.csv").decode())):
            k = (r["loan_id"].strip(), int(r["cohort_year"]))
            if k in seen_tl:
                continue
            seen_tl.add(k)
            pidx = GRADES[r["rating_q1"]] * 64 + GRADES[r["rating_q2"]] * 16 + GRADES[r["rating_q3"]] * 4 + GRADES[r["rating_q4"]]
            hc[pidx] += 1.0
            hd[pidx] += float(r["default_next_12m"])
        hs = hc - hd

        def nll_h(th):
            T4 = _unpack_t4(th[:12])
            pl = np.concatenate([[0.0], th[12:15]]); pl -= pl.max()
            pi1 = np.exp(pl); pi1 /= pi1.sum()
            eps = float(expit(th[15])) * 0.70
            dec = 0.08 + float(expit(th[20])) * 0.85
            dl = expit(np.clip(th[16:20], -9.0, 4.0))
            pp, pz = _hmm_fwd(pi1, T4, _emit_sym(eps, dec))
            pd_p = np.clip(pz @ dl, 1e-12, 1.0 - 1e-12)
            return float(-(np.sum(hc * np.log(pp)) + np.sum(hd * np.log(pd_p) + hs * np.log(1.0 - pd_p))) + 1e-3 * np.sum(th[:12] ** 2))

        th0 = np.zeros(21)
        th0[:12] = -3.2; th0[12:15] = [-0.2, -0.9, -1.4]; th0[15] = -3.0; th0[16:20] = [-5.5, -4.2, -2.8, -1.0]
        th_h = minimize(nll_h, th0, method="BFGS", options={"gtol": 1e-5, "maxiter": 300}).x
        T4_h = _unpack_t4(th_h[:12])
        dl_h = expit(np.clip(th_h[16:20], -9.0, 4.0))

        c26 = {reg: np.zeros(256, dtype=float) for reg in REGIONS}
        seen_26 = set()
        for r in csv.DictReader(io.StringIO(zt.read("tl_quarterly_ratings_2026.csv").decode())):
            lid = r["loan_id"].strip()
            if lid in seen_26:
                continue
            seen_26.add(lid)
            reg = r["region_code"].strip().upper()
            pidx = GRADES[r["rating_q1"]] * 64 + GRADES[r["rating_q2"]] * 16 + GRADES[r["rating_q3"]] * 4 + GRADES[r["rating_q4"]]
            c26[reg][pidx] += 1.0

        pd_tl = {}
        for reg in REGIONS:
            cf = c26[reg]

            def nll_r(th):
                pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
                pi1 = np.exp(pl); pi1 /= pi1.sum()
                pp, _ = _hmm_fwd(pi1, T4_h, _emit_sym(float(expit(th[3])) * 0.72, 0.08 + float(expit(th[4])) * 0.85))
                return float(-np.sum(cf * np.log(pp)))

            best = min((minimize(nll_r, np.array([-0.2, -0.8, -0.8, ep0, 0.0]), method="BFGS") for ep0 in (-2.5, -0.3, 0.6)), key=lambda r: r.fun)
            th = best.x
            pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
            pi1 = np.exp(pl); pi1 /= pi1.sum()
            _, pz = _hmm_fwd(pi1, T4_h, _emit_sym(float(expit(th[3])) * 0.72, 0.08 + float(expit(th[4])) * 0.85))
            pd_tl[reg] = 100.0 * float(np.sum(cf * (pz @ dl_h)) / np.sum(cf))

        # 4. Step 3 independent CRE parent pre-maturity kernel MLE
        pars = {}
        for r in csv.DictReader(io.StringIO(zt.read("parent_group_register.csv").decode())):
            pars[(r["parent_group_id"].strip(), int(r["snapshot_year"]))] = (
                float(r["consolidated_assets_sekm"]), float(r["refinancing_liquidity_sekm"])
            )
        mats = defaultdict(lambda: np.zeros(8, dtype=float))
        for r in csv.DictReader(io.StringIO(zt.read("nordic_debt_maturity_schedule.csv").decode())):
            mats[(r["parent_group_id"].strip(), int(r["snapshot_year"]))][int(r["forward_quarter_idx"]) - 1] += float(r["maturity_amount_sekm"])

        h_seen = {}
        for r in csv.DictReader(io.StringIO(zt.read("cre_spv_history_2022_2025.csv").decode())):
            sid = r["spv_id"].strip()
            if sid in h_seen:
                continue
            h_seen[sid] = (
                r["parent_group_id"].strip(), int(r["snapshot_year"]),
                float(r["ltv_z"]), float(r["dscr_z"]),
                int(r["own_spv_maturing_12m"]), int(r["default_next_12m"]),
            )
        Xh_b, mrh, crh, yh = [], [], [], []
        for _, (pg, yr, ltv, dscr, om, yv) in sorted(h_seen.items()):
            ass, liq = pars[(pg, yr)]
            Xh_b.append([1.0, ltv, dscr, float(om)])
            mrh.append(mats[(pg, yr)] / ass)
            crh.append(liq / ass)
            yh.append(yv)
        Xh_b, mrh, crh, yh = map(np.array, (Xh_b, mrh, crh, yh))

        qgrid = np.arange(1.0, 9.0)

        def nll3(th):
            b, bg = th[:4], th[4]
            mu_q = 1.0 + 7.0 * expit(th[5])
            sig_q = 0.4 + 3.0 * expit(th[6])
            kw = np.exp(-0.5 * ((qgrid - mu_q) / sig_q) ** 2)
            gap = np.maximum(0.0, mrh @ kw - crh)
            mu = np.clip(expit(np.clip(Xh_b @ b + bg * gap, -12.0, 12.0)), 1e-12, 1.0 - 1e-12)
            return float(-np.sum(yh * np.log(mu) + (1.0 - yh) * np.log(1.0 - mu)) + 1e-4 * np.sum(th ** 2))

        th3 = minimize(nll3, np.array([-4.0, 0.0, 0.0, 0.0, 5.0, 0.4, -0.3]), method="BFGS", options={"gtol": 1e-5, "maxiter": 250}).x
        kw = np.exp(-0.5 * ((qgrid - (1.0 + 7.0 * expit(th3[5]))) / (0.4 + 3.0 * expit(th3[6]))) ** 2)

        b_by_reg = defaultdict(list)
        for r in csv.DictReader(io.StringIO(zt.read("cre_spv_book_2026q4.csv").decode())):
            if r["performing_status"].strip().upper() != "PERFORMING":
                continue
            reg = r["region_code"].strip().upper()
            pg, yr = r["parent_group_id"].strip(), int(r["snapshot_year"])
            ass, liq = pars[(pg, yr)]
            gap = max(0.0, float(mats[(pg, yr)] @ kw) / ass - liq / ass)
            eta = th3[0] + th3[1] * float(r["ltv_z"]) + th3[2] * float(r["dscr_z"]) + th3[3] * float(r["own_spv_maturing_2027"]) + th3[4] * gap
            b_by_reg[reg].append(float(expit(eta)))
        pd_cre = {reg: 100.0 * float(np.mean(b_by_reg[reg])) for reg in REGIONS}

    # Combine & rank
    ns = {
        reg: margins[reg] - 100.0 * (w_wc * l_wc * pd_wc[reg] + w_tl * l_tl * pd_tl[reg] + w_cre * l_cre * pd_cre[reg])
        for reg in REGIONS
    }
    ranked = sorted(REGIONS, key=lambda r: -ns[r])
    top3 = ranked[:top_k]
    assert top3 == ["UPP", "LNK", "MLM"] and ranked[top_k] == "UME" and all(ns[r] >= hurdle for r in top3), (ranked, ns)

    # 5. Reconcile strictly against all three files in task34_golden.zip
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        names = sorted(zg.namelist())
        assert names == [
            "regional_pd_and_spread_2027.csv",
            "svealand_credit_committee_2027.pptx",
            "svealand_sme_allocation_2027.xlsx",
        ], f"Unexpected golden zip members: {names}"

        crows = list(csv.DictReader(io.StringIO(zg.read("regional_pd_and_spread_2027.csv").decode())))
        assert len(crows) == 7
        for row in crows:
            r = row["region_code"]
            assert abs(float(row["wc_pd_2027_pct"]) - pd_wc[r]) < 0.002, (r, row["wc_pd_2027_pct"], pd_wc[r])
            assert abs(float(row["tl_pd_2027_pct"]) - pd_tl[r]) < 0.002, (r, row["tl_pd_2027_pct"], pd_tl[r])
            assert abs(float(row["cre_pd_2027_pct"]) - pd_cre[r]) < 0.002, (r, row["cre_pd_2027_pct"], pd_cre[r])
            assert abs(float(row["net_credit_spread_2027_bps"]) - ns[r]) < 0.05, (r, row["net_credit_spread_2027_bps"], ns[r])

        wb_g = openpyxl.load_workbook(io.BytesIO(zg.read("svealand_sme_allocation_2027.xlsx")), data_only=True)
        assert wb_g.sheetnames == [
            "Executive_Call", "Regional_Net_Spreads", "WC_Cycle_Book",
            "Term_Loan_Book", "CRE_SPV_Book", "Model_Checks", "Method_Comparisons",
        ], wb_g.sheetnames
        ws_e = wb_g["Executive_Call"]
        assert [ws_e.cell(r, 1).value for r in range(5, 9)] == ["UPP", "LNK", "MLM", "UME"]
        assert abs(float(ws_e["G12"].value) - 900.0) < 1e-6
        ws_s = wb_g["Regional_Net_Spreads"]
        assert [ws_s.cell(r, 1).value for r in range(5, 9)] == ["UPP", "LNK", "MLM", "UME"]
        assert abs(float(ws_s["L12"].value) - 900.0) < 1e-6

        prs_g = Presentation(io.BytesIO(zg.read("svealand_credit_committee_2027.pptx")))
        s1_t = " ".join(sh.text for sh in prs_g.slides[0].shapes if sh.has_text_frame)
        assert "Uppsala" in s1_t and "Linkoping" in s1_t and "Malmo" in s1_t and "Umea" in s1_t

    print("PASS  verify.py: 21/21 regional channel PDs + 7/7 net spreads + Top-3 call (UPP, LNK, MLM; runner-up UME) reconciled cleanly from target.zip & task34_golden.zip")


if __name__ == "__main__":
    main()
