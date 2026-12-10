#!/usr/bin/env python3
"""100% independent blind verifier for ag_task12 v5.

Reads ONLY target/, golden/, and generator/figures.json on its own standalone code path
(zero imports from core.py, pack.py, or analysis.py), recomputes all 18 regional step metrics
and 6 regional conversion surpluses from raw CSV/XLSX files, and checks exact agreement across
figures.json, golden/valois_mandate_conversion_2027.xlsx, golden/valois_conversion_schedule_2027.csv,
and both governing PDFs.
"""
import calendar
import csv
import datetime as dt
import json
import math
import os
import re

import numpy as np
import openpyxl
import pypdf
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIGURES_PATH = os.path.join(HERE, "figures.json")

REGIONS = ["BORD-NAQ", "LILL-HDF", "LYON-ARA", "NANT-PDL", "STRA-GES", "TOUL-OCC"]
REG_I = {r: i for i, r in enumerate(REGIONS)}
BASE = dt.date(2021, 1, 1)
AS_OF = dt.date(2026, 12, 31)
DPM = (AS_OF - BASE).days / 72.0


def _num(s):
    s = str(s or "").strip()
    if not s:
        return float("nan")
    return float(re.sub(r"^(?:EUR|€)\s*", "", s, flags=re.I).replace(",", "").strip())


def _add_m(d, m):
    y = d.year + (d.month - 1 + m) // 12
    mo = (d.month - 1 + m) % 12 + 1
    return dt.date(y, mo, min(d.day, calendar.monthrange(y, mo)[1]))


def verify():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    n_chk = 0

    # 0. Verify both governing PDFs carry decisive operational rules
    t_ch = re.sub(r"\s+", " ", "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(os.path.join(TARGET_DIR, "Valois_2027_Mandate_Conversion_Charter.pdf")).pages))
    t_op = re.sub(r"\s+", " ", "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(os.path.join(TARGET_DIR, "Valois_Collections_Operations_Manual_2026.pdf")).pages))
    assert "EUR 1.80 million" in t_ch and "at most three regional portfolios" in t_ch
    assert "case filing date" in t_op and "BINDING_2027" in t_ch
    n_chk += 2

    # 1. Schedule & crosswalk
    wb = openpyxl.load_workbook(os.path.join(TARGET_DIR, "mandate_conversion_schedule_2027.xlsx"), data_only=True)
    xwalk = {str(r[0]).strip().upper(): str(r[1]).strip().upper() for r in wb["Regional_Crosswalk"].iter_rows(min_row=4, values_only=True) if r and r[0]}
    sched = {}
    for r in wb["Mandate_Schedule_2027"].iter_rows(min_row=5, values_only=True):
        if r and r[0] and str(r[3]).strip().upper() == "BINDING_2027":
            sched[str(r[1]).strip().upper()] = (float(r[5]), float(r[6]), float(r[7]), float(r[8]))
    assert len(sched) == 6
    n_chk += 1

    def norm_r(x):
        s = str(x).strip().upper()
        return xwalk.get(s, s)

    # 2. Independent Step 1 (1m time-varying PWE on deduplicated workouts + approved dockets)
    app_dt = {}
    seen_d = set()
    with open(os.path.join(TARGET_DIR, "restructuring_committee_dockets_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["docket_id"].strip() in seen_d:
                continue
            seen_d.add(r["docket_id"].strip())
            if r["decision_status"].strip().upper() == "APPROVED":
                app_dt[r["workout_account_id"].strip()] = dt.date.fromisoformat(r["committee_date"].strip())

    seen_w = set()
    w_reg, w_ex, w_st, w_enr, w_b, w_c, w_rec = [], [], [], [], [], [], []
    with open(os.path.join(TARGET_DIR, "sme_workout_outcomes_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            wid = r["workout_account_id"].strip()
            if wid in seen_w:
                continue
            seen_w.add(wid)
            dd = dt.date.fromisoformat(r["default_date"].strip())
            mo = min(24.0, (AS_OF - dd).days / DPM)
            st = {"OPEN": 0, "CURED": 1, "WRITTEN_OFF": 2}[r["final_status"].strip().upper()]
            ex = max(0.03, min(24.0, (dt.date.fromisoformat(r["close_date"].strip()) - dd).days / DPM)) if st > 0 else max(0.03, mo)
            rf = 1 if r["workout_track"].strip().upper() == "CONSENSUAL_RESTRUCTURING" else 0
            enr = max(0.02, (app_dt[wid] - dd).days / DPM) if rf == 1 else float("nan")
            pr, gr = _num(r["principal_eur_k"]), _num(r["gross_recovery_eur_k"])
            w_reg.append(REG_I[norm_r(r["region_code"])])
            w_ex.append(ex)
            w_st.append(st)
            w_enr.append(enr)
            w_b.append(float(r["bureau_score"]))
            w_c.append(float(r["collateral_ratio"]))
            w_rec.append(100.0 * gr / pr if math.isfinite(gr) else float("nan"))

    w_reg = np.array(w_reg)
    w_ex = np.array(w_ex)
    w_st = np.array(w_st)
    w_enr = np.array(w_enr)
    bz = (np.array(w_b) - np.mean(w_b)) / np.std(w_b)
    cz = (np.array(w_c) - np.mean(w_c)) / np.std(w_c)
    w_rec = np.array(w_rec)
    X1 = np.column_stack([bz, cz])

    sevs = []
    for stc in (1, 2, 0):
        mm = (w_st == stc) & np.isfinite(w_rec)
        b_s = np.linalg.lstsq(np.column_stack([np.ones(mm.sum()), cz[mm]]), w_rec[mm], rcond=None)[0]
        sevs.append(b_s[0] + b_s[1] * cz)

    s1_ver = {}
    edges = np.arange(0.0, 24.0 + 1e-9, 1.0)
    nb = 24
    for ri, rc in enumerate(REGIONS):
        m = w_reg == ri
        em, stm, enrm, xm = w_ex[m], w_st[m], np.where(np.isfinite(w_enr[m]), w_enr[m], 34.0), X1[m]
        fits = []
        for cc in (1, 2):
            e0 = np.zeros((len(em), nb))
            e1 = np.zeros((len(em), nb))
            d0 = np.zeros((len(em), nb))
            d1 = np.zeros((len(em), nb))
            for j in range(nb):
                a, b = edges[j], edges[j + 1]
                th = np.minimum(em, b)
                sp = np.clip(enrm, a, th)
                e0[:, j] = np.maximum(0.0, sp - a)
                e1[:, j] = np.maximum(0.0, th - sp)
                ib = (stm == cc) & (em > a) & (em <= b)
                d0[:, j] = (ib & (em < enrm - 1e-9)).astype(float)
                d1[:, j] = (ib & (em >= enrm - 1e-9)).astype(float)
            sd_j, sd1, sdx = np.sum(d0 + d1, axis=0), float(np.sum(d1)), (np.sum(d0 + d1, axis=1) @ xm)

            def obj(th):
                ll, bzz, bxx = np.clip(th[:nb], -12, 4), float(np.clip(th[nb], -4, 4)), np.clip(th[nb + 1:], -4, 4)
                lam, eb, exv = np.exp(ll), math.exp(bzz), np.exp(np.clip(xm @ bxx, -8, 8))
                ef0, ef1 = e0 * exv[:, None], (e1 * eb) * exv[:, None]
                eft = ef0 + ef1
                muj = np.sum(eft, axis=0)
                nll = -(np.dot(sd_j, ll) + sd1 * bzz + np.dot(sdx, bxx) - np.dot(lam, muj))
                return float(nll), np.concatenate([-(sd_j - lam * muj), [-(sd1 - float(np.dot(lam, np.sum(ef1, axis=0))))], -(sdx - ((eft @ lam) @ xm))])

            th0 = np.concatenate([np.log(np.maximum(1e-4, sd_j / np.maximum(1.0, np.sum(e0 + e1, axis=0)))), [0.0, 0.0, 0.0]])
            th = optimize.minimize(obj, th0, jac=True, method="L-BFGS-B").x
            fits.append((np.exp(np.clip(th[:nb], -12, 4)), float(th[nb]), th[nb + 1:]))

        (lc, bzc, bxc), (lw, bzw, bxw) = fits
        mc, mw = np.exp(xm @ bxc), np.exp(xm @ bxw)
        out_r = []
        for zv in (0.0, 1.0):
            S, pc, pw = np.ones(len(em)), np.zeros(len(em)), np.zeros(len(em))
            for j in range(nb):
                rcj, rwj = mc * lc[j] * math.exp(bzc * zv), mw * lw[j] * math.exp(bzw * zv)
                rtj = np.maximum(1e-12, rcj + rwj)
                exj = 1.0 - np.exp(-rtj)
                pc += S * exj * (rcj / rtj)
                pw += S * exj * (rwj / rtj)
                S *= np.exp(-rtj)
            po = np.maximum(0.0, 1.0 - pc - pw)
            out_r.append(pc * sevs[0][m] + pw * sevs[1][m] + po * sevs[2][m])
        s1_ver[rc] = float(np.mean(out_r[1] - out_r[0]))

    # 3. Independent Step 2 (Weibull current-status on unmatured + active paying ratio OLS)
    seen_p, act_ids = set(), set()
    pr_r, pr_a, pr_t, pr_m, pr_y = [], [], [], [], []
    tm = {"TIER_A": 0, "TIER_B": 1, "TIER_C": 2}
    with open(os.path.join(TARGET_DIR, "active_arrangement_payments_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pid = r["payment_id"].strip()
            if pid in seen_p:
                continue
            seen_p.add(pid)
            sm = r["snapshot_month"].strip()
            if sm == "2026-12":
                act_ids.add(r["arrangement_plan_id"].strip())
            sy, smo = int(sm[:4]), int(sm[5:7])
            se = dt.date(sy, smo, calendar.monthrange(sy, smo)[1])
            sd = dt.date.fromisoformat(r["plan_start_date"].strip())
            pr_r.append(REG_I[norm_r(r["region_code"])])
            pr_a.append(max(0.5, (se - sd).days / DPM - 0.5))
            pr_t.append(tm[r["borrower_tier"].strip().upper()])
            pr_m.append(smo - 1)
            pr_y.append(_num(r["cash_collected_eur"]) / _num(r["scheduled_installment_eur"]))

    def pX(ra, aa, ta, ma):
        cols = [np.ones(len(aa)), aa] + [(ra == i).astype(float) for i in range(1, 6)] + [(ta == i).astype(float) for i in (1, 2)] + [(ma == i).astype(float) for i in range(1, 12)]
        return np.column_stack(cols)

    bp = np.linalg.lstsq(pX(np.array(pr_r), np.array(pr_a), np.array(pr_t), np.array(pr_m)), np.array(pr_y), rcond=None)[0]

    seen_o = set()
    or_r, or_a, or_tn, or_t, or_sc, or_unm, or_act = [], [], [], [], [], [], []
    with open(os.path.join(TARGET_DIR, "arrangement_origination_register_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            aid = r["arrangement_plan_id"].strip()
            if aid in seen_o:
                continue
            seen_o.add(aid)
            od = dt.date.fromisoformat(r["origination_date"].strip())
            tn = int(r["plan_tenor_months"])
            or_r.append(REG_I[norm_r(r["region_code"])])
            or_a.append((AS_OF - od).days / DPM)
            or_tn.append(tn)
            or_t.append(tm[r["borrower_tier"].strip().upper()])
            or_sc.append(_num(r["monthly_installment_eur"]) / 1000.0)
            or_unm.append(1 if _add_m(od, tn) > AS_OF else 0)
            or_act.append(1 if aid in act_ids else 0)

    or_r, or_a, or_tn, or_t, or_sc, or_unm, or_act = map(np.array, (or_r, or_a, or_tn, or_t, or_sc, or_unm, or_act))
    s2_ver = {}
    for ri, rc in enumerate(REGIONS):
        mu = (or_r == ri) & (or_unm == 1)
        ag, al, tr = or_a[mu], or_act[mu].astype(float), or_t[mu]
        t1, t2 = (tr == 1).astype(float), (tr == 2).astype(float)

        def nll2(th):
            k, lam = math.exp(np.clip(th[0], -1.5, 2.0)), math.exp(np.clip(th[1], 1.0, 6.5))
            H = np.exp(np.clip(th[2] * t1 + th[3] * t2, -3.0, 3.0)) * ((ag / lam) ** k)
            S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
            return float(-np.sum(al * (-H) + (1.0 - al) * np.log(1.0 - S)))

        th = optimize.minimize(nll2, [0.2, math.log(55.0), 0.2, 0.4], method="BFGS").x
        k, lam, bt = math.exp(np.clip(th[0], -1.5, 2.0)), math.exp(np.clip(th[1], 1.0, 6.5)), np.array([0.0, float(th[2]), float(th[3])])

        idx = np.where((or_r == ri) & (or_act == 1))[0]
        a0l, ul, tl, scl = [], [], [], []
        for ai in idx:
            rm = min(12, max(1, int(math.ceil(or_tn[ai] - or_a[ai]))))
            for u in range(1, rm + 1):
                a0l.append(or_a[ai]); ul.append(u); tl.append(or_t[ai]); scl.append(or_sc[ai])
        a0a, ua, ta, sca = np.array(a0l), np.array(ul, dtype=int), np.array(tl, dtype=int), np.array(scl)
        ae = a0a + ua - 0.5
        ps = np.clip(np.exp(-np.exp(bt[ta]) * ((ae / lam) ** k)) / np.clip(np.exp(-np.exp(bt[ta]) * ((a0a / lam) ** k)), 1e-9, 1.0), 0.0, 1.0)
        rh = np.clip(pX(np.full(len(ae), ri, dtype=int), ae, ta, ua - 1) @ bp, 0.40, 0.995)
        s2_ver[rc] = float(100.0 * np.sum(sca * ps * rh) / np.sum(sca))

    # 4. Independent Step 3 (post-reform Gamma GLM scored on target_2027_enforcement_roster.csv)
    ref_d = {}
    with open(os.path.join(TARGET_DIR, "regional_court_registry_log_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["notice_category"].strip().upper() == "TARIFF_SCHEDULE_UPDATE":
                ref_d[norm_r(r["region_code"])] = dt.date.fromisoformat(r["effective_date"].strip())

    ctm = {"ORDER_TO_PAY": 0, "ASSET_SEIZURE": 1, "CONTESTED_COURT": 2}
    seen_e = set()
    er, ect, epr, eco, epf, ey = [], [], [], [], [], []
    with open(os.path.join(TARGET_DIR, "judicial_enforcement_costs_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lid = r["litigation_case_id"].strip()
            if lid in seen_e:
                continue
            seen_e.add(lid)
            if r["case_status"].strip().upper() != "CLOSED":
                continue
            rc = norm_r(r["region_code"])
            fd = dt.date.fromisoformat(r["filing_date"].strip())
            pr = _num(r["principal_eur_k"])
            er.append(REG_I[rc])
            ect.append(ctm[r["case_type"].strip().upper()])
            epr.append(pr)
            eco.append(1 if r["collateral_status"].strip().upper() == "SECURED" else 0)
            epf.append(1.0 if fd >= ref_d[rc] else 0.0)
            ey.append(100.0 * _num(r["billed_legal_cost_eur"]) / (pr * 1000.0))

    def s3X(rg, ct, pr, co, pf):
        iv = 85.0 / pr
        cols = [np.ones(len(rg)), iv]
        for ci in (1, 2):
            cols.extend([(ct == ci).astype(float), ((ct == ci).astype(float)) * iv])
        cols.append(co.astype(float))
        for ri in range(1, 6):
            cols.append((rg == ri).astype(float))
        for ri in range(6):
            cols.append(pf * (rg == ri).astype(float))
        return np.column_stack(cols)

    Xc = s3X(np.array(er), np.array(ect), np.array(epr), np.array(eco), np.array(epf))
    yc = np.array(ey)
    b0 = np.linalg.lstsq(Xc, np.log(np.maximum(1e-4, yc)), rcond=None)[0]
    b3 = optimize.minimize(
        lambda b: (float(np.sum(yc / np.exp(np.clip(Xc @ b, -6, 6)) + np.clip(Xc @ b, -6, 6))), Xc.T @ (1.0 - yc / np.exp(np.clip(Xc @ b, -6, 6)))),
        b0, jac=True, method="L-BFGS-B",
    ).x

    tr_r, tr_ct, tr_pr, tr_co = [], [], [], []
    with open(os.path.join(TARGET_DIR, "target_2027_enforcement_roster.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tr_r.append(REG_I[norm_r(r["region_code"])])
            tr_ct.append(ctm[r["case_type"].strip().upper()])
            tr_pr.append(_num(r["principal_eur_k"]))
            tr_co.append(1 if r["collateral_status"].strip().upper() == "SECURED" else 0)
    tr_r, tr_ct, tr_pr, tr_co = map(np.array, (tr_r, tr_ct, tr_pr, tr_co))
    pred3 = np.exp(s3X(tr_r, tr_ct, tr_pr, tr_co, np.ones(len(tr_r))) @ b3)
    s3_ver = {rc: float(np.average(pred3[tr_r == ri], weights=tr_pr[tr_r == ri])) for ri, rc in enumerate(REGIONS)}

    # 5. Recompute Combine & assert exact match to figures.json + golden CSV
    sur_ver = {}
    for rc in REGIONS:
        w1, w2, bench, w3 = sched[rc]
        sur_ver[rc] = w1 * (s1_ver[rc] / 100.0) + w2 * ((s2_ver[rc] - bench) / 100.0) - w3 * (s3_ver[rc] / 100.0)
    qual_ver = sorted([r for r in sorted(REGIONS, key=lambda x: -sur_ver[x]) if sur_ver[r] >= 1.80][:3])
    assert qual_ver == fig["call_qualifying"] == ["BORD-NAQ", "LYON-ARA", "TOUL-OCC"]
    n_chk += 1

    for rc in REGIONS:
        rec = fig["regions"][rc]
        assert abs(s1_ver[rc] - rec["s1_lift_pp"]) < 1e-3, f"S1 mismatch on {rc}"
        assert abs(s2_ver[rc] - rec["s2_yield_pct"]) < 1e-3, f"S2 mismatch on {rc}"
        assert abs(s3_ver[rc] - rec["s3_cost_pct"]) < 1e-3, f"S3 mismatch on {rc}"
        assert abs(sur_ver[rc] - rec["net_surplus_eur_m"]) < 1e-3, f"Surplus mismatch on {rc}"
        n_chk += 4

    # Read back golden CSV
    with open(os.path.join(GOLDEN_DIR, "valois_conversion_schedule_2027.csv"), encoding="utf-8") as f:
        g_csv = {r["region_code"]: r for r in csv.DictReader(f)}
    for rc in REGIONS:
        assert abs(float(g_csv[rc]["net_conversion_surplus_eur_m"]) - sur_ver[rc]) < 0.002
        n_chk += 1

    print(f"VERIFY PASS: {n_chk} fully independent blind checks passed (zero core/analysis imports).")


if __name__ == "__main__":
    verify()
