#!/usr/bin/env python3
"""task34/generator/verify.py: 100% independent end-to-end verifier reading ONLY
task34/target.zip and task34/task34_golden.zip on its own standalone code path
(NEVER importing core.py, reader.py, results.py, or world.py).

Recomputes all 7 regional desks x 3 independent credit books (WC depletion probit,
TL 4-state HMM deconvolution, CRE parent pre-maturity Gaussian kernel MLE) and
combined 2027 risk-adjusted net credit spreads, verifies the pinned SKH-CRD-2027.pdf
clauses, and asserts exact agreement with all three golden deliverables in task34_golden.zip.
"""
import csv
import io
import itertools
import math
import os
import subprocess
import tempfile
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import minimize
from scipy.special import erf, erfinv, expit

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task34_golden.zip")

REGIONS = ("UPP", "LNK", "MLM", "UME", "ORB", "JNK", "KRL")
TIERS = ("T1", "T2", "T3")
GRADES = {"G1": 0, "G2": 1, "G3": 2, "G4": 3}
PATHS = np.array(list(itertools.product(range(4), repeat=4)), dtype=int)
P0, P1, P2, P3 = PATHS[:, 0], PATHS[:, 1], PATHS[:, 2], PATHS[:, 3]


def _ncdf(x):
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=float) / math.sqrt(2.0)))


def _nppf(p):
    return math.sqrt(2.0) * erfinv(2.0 * np.clip(np.asarray(p, dtype=float), 1e-6, 1.0 - 1e-6) - 1.0)


def _norm_date(s):
    s = s.strip()
    if len(s) == 10 and s[2] == "/" and s[5] == "/":
        dd, mm, yy = s.split("/")
        return f"{yy}-{mm}-{dd}"
    return s


def _emit_sym(eps, dec):
    e = np.clip(float(eps), 1e-5, 0.72)
    d = np.clip(float(dec), 0.05, 0.98)
    M = np.zeros((4, 4), dtype=float)
    for z in range(4):
        w = np.array([0.0 if y == z else (d ** abs(y - z)) for y in range(4)], dtype=float)
        w /= w.sum()
        M[z] = e * w
        M[z, z] = 1.0 - e
    return M


def _hmm_fwd(pi1, T4, M):
    a1 = pi1[None, :] * M[:, P0].T
    a2 = (a1 @ T4) * M[:, P1].T
    a3 = (a2 @ T4) * M[:, P2].T
    a4 = (a3 @ T4) * M[:, P3].T
    pp = np.clip(a4.sum(axis=1), 1e-15, 1.0)
    return pp, a4 / pp[:, None]


def _unpack_t4(params):
    lg = np.zeros((4, 4), dtype=float)
    k = 0
    for i in range(4):
        for j in range(4):
            if i != j:
                lg[i, j] = params[k]
                k += 1
    lg -= lg.max(axis=1, keepdims=True)
    e = np.exp(lg)
    return e / e.sum(axis=1, keepdims=True)


def main():
    assert os.path.isfile(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.isfile(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"

    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        # 0. Verify governing PDF clauses via pdftotext
        tmp_pdf = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
        try:
            tmp_pdf.write(zt.read("SKH_CRD_2027_credit_expansion_standard.pdf"))
            tmp_pdf.close()
            ptxt = " ".join(subprocess.run(["pdftotext", "-layout", tmp_pdf.name, "-"], capture_output=True, text=True, check=True).stdout.split())
            assert "SEK 900.0 million" in ptxt and "200.0 basis points" in ptxt
            assert "0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b" in ptxt
            assert "APPROVED_2027" in ptxt and "M_2027 = 0.00" in ptxt
        finally:
            os.unlink(tmp_pdf.name)

        # 1. Policy workbook (APPROVED_2027, WC_EXPANSION_PLAN_2027, REGIONAL_CROSSWALK)
        wbp = openpyxl.load_workbook(io.BytesIO(zt.read("book_parameters_2027.xlsx")), data_only=True)
        margins = {}
        ws_a = wbp["APPROVED_2027"]
        ha = [c.value for c in ws_a[1]]
        for row in ws_a.iter_rows(min_row=2, values_only=True):
            if row and row[0] == "APPROVED_2027":
                rec = dict(zip(ha, row))
                margins[rec["region_code"]] = float(rec["net_lending_margin_2027_bps"])
                w_wc, w_tl, w_cre = float(rec["wc_sleeve_weight"]), float(rec["tl_sleeve_weight"]), float(rec["cre_sleeve_weight"])
                l_wc, l_tl, l_cre = float(rec["wc_lgd"]), float(rec["tl_lgd"]), float(rec["cre_lgd"])
                hurdle = float(rec["hurdle_net_spread_bps"])
                top_k = int(rec["top_k_funded_desks"])
                m27_base = float(rec["macro_credit_stress_2027_baseline"])

        xwalk = {}
        ws_x = wbp["REGIONAL_CROSSWALK"]
        hx = [c.value for c in ws_x[1]]
        for row in ws_x.iter_rows(min_row=2, values_only=True):
            if row and row[0]:
                rec = dict(zip(hx, row))
                c = rec["canonical_region_code"]
                for col in ("canonical_region_code", "region_name", "legacy_branch_code", "core_system_alias", "desk_display_name"):
                    xwalk[str(rec[col]).strip()] = c
                    xwalk[str(rec[col]).strip().lower()] = c

        n27 = {}
        ws_p = wbp["WC_EXPANSION_PLAN_2027"]
        hp = [c.value for c in ws_p[1]]
        for row in ws_p.iter_rows(min_row=2, values_only=True):
            if row and row[0] == "APPROVED_2027":
                rec = dict(zip(hp, row))
                n27[(rec["region_code"], TIERS.index(rec["uc_tier"]))] = int(rec["planned_2027_new_facilities"])

        # 2. Step 1 independent WC depletion probit fit
        macro = {}
        for r in csv.DictReader(io.StringIO(zt.read("macro_credit_index_2022_2027.csv").decode())):
            if r["period_type"] in ("ANNUAL_ACTUAL", "POLICY_BASELINE"):
                macro[int(r["calendar_year"])] = float(r["sme_credit_stress_index"])
        assert abs(macro[2027] - m27_base) < 1e-9

        uni = {}
        for r in csv.DictReader(io.StringIO(zt.read("sme_deposit_universe_2022_2026.csv").decode())):
            uni[(xwalk[r["region_code"].strip()], TIERS.index(r["uc_tier"].strip()))] = (
                int(r["eligible_sme_count"]), int(r["pre_2022_banked_count"])
            )

        wc_seen = {}
        for r in csv.DictReader(io.StringIO(zt.read("wc_origination_waves_2022_2026.csv").decode())):
            fid = r["facility_id"].strip()
            if fid in wc_seen:
                continue
            wc_seen[fid] = (
                _norm_date(r["origination_date"]), int(r["performance_year"]),
                xwalk[r["region_code"].strip().lower()], TIERS.index(r["uc_tier"].strip()),
                float(r["uc_score_z"]), float(r["equity_ratio_z"]), int(r["default_12m_ind"]),
            )
        wc_grp = defaultdict(list)
        for fid, tup in wc_seen.items():
            wc_grp[(tup[2], tup[3], tup[1])].append((tup[0], fid, tup[4], tup[5], tup[6]))

        unb_grp = defaultdict(list)
        for r in csv.DictReader(io.StringIO(zt.read("sme_unbanked_pool_2026q4.csv").decode())):
            unb_grp[(xwalk[r["region_code"].strip()], TIERS.index(r["uc_tier"].strip()))].append(
                (r["deposit_account_id"].strip(), float(r["uc_score_z"]), float(r["equity_ratio_z"]))
            )

        t_arr, uc_arr, eq_arr, mac_arr, qw_arr, y_arr = [], [], [], [], [], []
        cstate = {}
        for reg in REGIONS:
            for ti in range(3):
                U, cur = uni[(reg, ti)]
                for yr in (2022, 2023, 2024, 2025, 2026):
                    its = sorted(wc_grp[(reg, ti, yr)])
                    nw = len(its)
                    qm = (cur + 0.5 * nw) / U
                    t_arr.extend([ti] * nw)
                    uc_arr.extend([x[2] for x in its])
                    eq_arr.extend([x[3] for x in its])
                    mac_arr.extend([macro[yr]] * nw)
                    qw_arr.extend([qm] * nw)
                    y_arr.extend([x[4] for x in its])
                    cur += nw
                us = sorted(unb_grp[(reg, ti)])
                cstate[(reg, ti)] = (cur / U, (cur + n27[(reg, ti)]) / U, n27[(reg, ti)],
                                     np.array([x[1] for x in us]), np.array([x[2] for x in us]))

        t_arr = np.array(t_arr)
        X1 = np.column_stack([
            np.ones(len(y_arr)), (t_arr == 1).astype(float), (t_arr == 2).astype(float),
            np.array(uc_arr), np.array(eq_arr), np.array(mac_arr), _nppf(qw_arr),
        ])
        y1 = np.array(y_arr, dtype=float)

        def nll1(b):
            eta = np.clip(X1 @ b, -12.0, 12.0)
            mu = np.clip(_ncdf(eta), 1e-12, 1.0 - 1e-12)
            dmu = np.exp(-0.5 * eta * eta) / math.sqrt(2.0 * math.pi)
            val = -np.sum(y1 * np.log(mu) + (1.0 - y1) * np.log(1.0 - mu)) + 0.5e-4 * np.sum(b[1:] ** 2)
            g = X1.T @ ((mu - y1) * dmu / (mu * (1.0 - mu)))
            g[1:] += 1e-4 * b[1:]
            return float(val), g

        b0 = np.zeros(X1.shape[1]); b0[0] = -2.0
        b1 = minimize(nll1, b0, jac=True, method="BFGS", options={"gtol": 1e-6, "maxiter": 200}).x
        gx, gw = np.polynomial.legendre.leggauss(10)
        un, uw = 0.5 * (gx + 1.0), 0.5 * gw
        pd_wc = {}
        for reg in REGIONS:
            td = tn = 0.0
            for ti in range(3):
                qlo, qhi, n27_c, ucs, eqs = cstate[(reg, ti)]
                ns = len(ucs)
                cp = 0.0
                for qi, wi in zip(qlo + (qhi - qlo) * un, uw):
                    Xq = np.column_stack([
                        np.ones(ns), np.full(ns, float(ti == 1)), np.full(ns, float(ti == 2)),
                        ucs, eqs, np.full(ns, macro[2027]), _nppf(np.full(ns, qi)),
                    ])
                    cp += wi * float(_ncdf(Xq @ b1).mean())
                td += n27_c * cp
                tn += n27_c
            pd_wc[reg] = 100.0 * td / tn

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
            reg = xwalk[r["region_code"].strip().lower()]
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
            h_seen[sid] = (r["parent_group_id"].strip(), int(r["snapshot_year"]), float(r["ltv_z"]), float(r["dscr_z"]), int(r["own_spv_maturing_12m"]), int(r["default_next_12m"]))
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
            reg = xwalk[r["region_code"].strip().lower()]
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
    assert set(top3) == {"LNK", "UPP", "MLM"} and top3 == ["LNK", "UPP", "MLM"] and ranked[top_k] == "UME" and all(ns[r] >= hurdle for r in top3), (ranked, ns)

    # 5. Reconcile strictly against all three files in task34_golden.zip
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        names = sorted(zg.namelist())
        assert names == [
            "regional_pd_and_spread_2027.csv",
            "svealand_credit_committee_2027.pptx",
            "svealand_sme_allocation_2027.xlsx",
        ], f"Unexpected golden zip members: {names}"

        # CSV
        crows = list(csv.DictReader(io.StringIO(zg.read("regional_pd_and_spread_2027.csv").decode())))
        assert len(crows) == 7
        for row in crows:
            r = row["region_code"]
            assert abs(float(row["wc_pd_2027_pct"]) - pd_wc[r]) < 0.002, (r, row["wc_pd_2027_pct"], pd_wc[r])
            assert abs(float(row["tl_pd_2027_pct"]) - pd_tl[r]) < 0.002, (r, row["tl_pd_2027_pct"], pd_tl[r])
            assert abs(float(row["cre_pd_2027_pct"]) - pd_cre[r]) < 0.002, (r, row["cre_pd_2027_pct"], pd_cre[r])
            assert abs(float(row["net_credit_spread_2027_bps"]) - ns[r]) < 0.05, (r, row["net_credit_spread_2027_bps"], ns[r])

        # XLSX
        wb_g = openpyxl.load_workbook(io.BytesIO(zg.read("svealand_sme_allocation_2027.xlsx")), data_only=True)
        ws_g = wb_g["Allocation_Summary"]
        assert [ws_g.cell(r, 1).value for r in range(5, 9)] == ["LNK", "UPP", "MLM", "UME"]
        assert abs(float(ws_g["L12"].value) - 900.0) < 1e-6

        # PPTX
        prs_g = Presentation(io.BytesIO(zg.read("svealand_credit_committee_2027.pptx")))
        s1_t = " ".join(sh.text for sh in prs_g.slides[0].shapes if sh.has_text_frame)
        assert "Uppsala" in s1_t and "Linkoping" in s1_t and "Malmo" in s1_t and "Umea" in s1_t

    print("PASS  verify.py: 21/21 regional channel PDs + 7/7 net spreads + Top-3 call (LNK, UPP, MLM; runner-up UME) reconciled cleanly from target.zip & task34_golden.zip")


if __name__ == "__main__":
    main()
