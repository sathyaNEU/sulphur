#!/usr/bin/env python3
"""100% blind analysis engine for ag_task10 v4 (Wisla Transport Indemnity S.A.).

Reads ONLY raw files from target/ (or an extracted target.zip directory) with ZERO imports
from core.py and ZERO hard-coded generative parameters.
"""
import csv
import datetime as dt
import os
import numpy as np
import openpyxl
from scipy import stats
from scipy.optimize import minimize

CAP_PLN_M = 60.0
HURDLE_ROAC = 12.0
TOP_K = 3
SUBROG_LIMIT_MO = 36.0
AS_OF = dt.date(2026, 12, 31)


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _load_target(target_dir):
    # 1. Crosswalk: legacy Q1-2024 codes -> canonical book_code
    cw_rows = _read_csv(os.path.join(target_dir, "regional_book_crosswalk.csv"))
    cw = {r["legacy_book_code"].strip(): r["book_code"].strip() for r in cw_rows}
    for r in cw_rows:
        cw[r["book_code"].strip()] = r["book_code"].strip()

    def norm_b(code):
        return cw[code.strip()]

    # 2. Approved 2027 tariff & capital filings (exclude superseded DRAFT_2026 rows)
    wb_p = openpyxl.load_workbook(os.path.join(target_dir, "tariff_and_capital_plan_2027.xlsx"), data_only=True)
    ws_p = wb_p["Approved_2027_Filings"]
    hdr_p = [c.value for c in ws_p[1]]
    plan = {}
    draft_count = 0
    for row in ws_p.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_p, row))
        if rec["filing_status"] != "APPROVED_2027":
            draft_count += 1
            continue
        b = norm_b(rec["book_code"])
        plan[b] = dict(
            book_code=b,
            book_name=str(rec["book_name"]),
            expiring_units_2026=int(rec["expiring_units_2026"]),
            avg_rate_2026=float(rec["avg_rate_2026_pln"]),
            rate_chg_2027=float(rec["filed_rate_change_2027_pct"]) / 100.0,
            comm_pct=float(rec["commission_pct"]) / 100.0,
            fixed_oh_m=float(rec["fixed_overhead_2027_pln_m"]),
            req_cap_m=float(rec["required_economic_capital_2027_pln_m"]),
        )
    books = list(plan.keys())

    # 3. Historical earned exposure (2019-2026)
    exp_rows = _read_csv(os.path.join(target_dir, "historical_earned_exposure_2019_2026.csv"))
    evy_hist = {}
    sub_face_hist = {}
    for r in exp_rows:
        b = norm_b(r["book_code"])
        yr = int(r["underwriting_year"])
        evy_hist[(b, yr)] = float(r["earned_vehicle_years"])
        sub_face_hist[(b, yr)] = float(r["subrogation_claimed_pln"])

    # 4. Claim lifecycle transactions (deduplicate on txn_id; assemble AY x dev 1..4 triangles)
    raw_clm = _read_csv(os.path.join(target_dir, "claim_lifecycle_transactions_2019_2026.csv"))
    seen_txn = set()
    clean_clm = []
    for r in raw_clm:
        tid = r["txn_id"]
        if tid in seen_txn:
            continue
        seen_txn.add(tid)
        clean_clm.append(r)
    clm_dups = len(raw_clm) - len(clean_clm)

    # Accumulate paid, reserve delta, FNOL reported, and FINAL_CLOSE counts per (b, ay, dev)
    paid_inc = {}
    res_inc = {}
    rep_set = {}
    cls_set = {}
    for r in clean_clm:
        b = norm_b(r["book_code"])
        ay = int(r["accident_year"])
        ty = int(r["txn_date"][:4])
        dev = ty - ay + 1
        if dev < 1 or dev > 4:
            continue
        k = (b, ay, dev)
        paid_inc[k] = paid_inc.get(k, 0.0) + float(r["paid_delta_pln"])
        res_inc[k] = res_inc.get(k, 0.0) + float(r["reserve_delta_pln"])
        if r["txn_type"] == "FNOL_OPEN":
            rep_set.setdefault((b, ay), set()).add(r["claim_id"])
        elif r["txn_type"] == "FINAL_CLOSE":
            cls_set.setdefault(k, set()).add(r["claim_id"])

    s1_cells = {}
    for b in books:
        for ay in range(2019, 2027):
            max_dev = min(4, 2027 - ay)
            n_ult = len(rep_set[(b, ay)])
            cp = 0.0
            cr = 0.0
            nc = 0
            for dev in range(1, max_dev + 1):
                k = (b, ay, dev)
                cp += paid_inc.get(k, 0.0)
                cr += res_inc.get(k, 0.0)
                nc += len(cls_set.get(k, set()))
                s1_cells[k] = dict(
                    evy=evy_hist[(b, ay)],
                    n_ult=n_ult,
                    n_closed=nc,
                    c=nc / float(n_ult),
                    cum_paid=cp,
                    case_res=max(cr, 0.0),
                    cum_inc=cp + max(cr, 0.0),
                )

    # 5. Policy renewal panel + mid-term endorsement ledger (deduplicate on endorsement_id)
    ren_rows = _read_csv(os.path.join(target_dir, "policy_renewal_panel_2021_2026.csv"))
    raw_end = _read_csv(os.path.join(target_dir, "midterm_endorsement_ledger_2021_2026.csv"))
    seen_end = set()
    clean_end = []
    for r in raw_end:
        eid = r["endorsement_id"]
        if eid in seen_end:
            continue
        seen_end.add(eid)
        clean_end.append(r)
    end_dups = len(raw_end) - len(clean_end)

    # Compute exact pro-rata earned-exposure delta per policy (both actual term_days and fixed 365-day basis)
    pol_term = {}
    for r in ren_rows:
        incept = dt.date.fromisoformat(r["inception_date"])
        expiry = dt.date.fromisoformat(r["expiry_date"])
        pol_term[r["policy_id"]] = (expiry, (expiry - incept).days + 1)

    end_delta_act = {}
    end_delta_365 = {}
    for r in clean_end:
        pid = r["policy_id"]
        expiry, term_days = pol_term[pid]
        eff = dt.date.fromisoformat(r["effective_date"])
        rem_days = (expiry - eff).days + 1
        vd = float(r["vehicle_delta"])
        end_delta_act[pid] = end_delta_act.get(pid, 0.0) + vd * (rem_days / float(term_days))
        end_delta_365[pid] = end_delta_365.get(pid, 0.0) + vd * (rem_days / 365.0)

    s2_panel = []
    s2_panel_365 = []
    for r in ren_rows:
        pid = r["policy_id"]
        b = norm_b(r["book_code"])
        yr = int(r["renewal_year"])
        u_exp = float(r["expiring_units"])
        dr = float(r["offered_rate_change_pct"]) / 100.0
        ren = 1 if r["renewal_outcome"].strip() == "RENEWED" else 0
        if ren == 1:
            evy_act = max(u_exp + end_delta_act.get(pid, 0.0), 0.1)
            evy_365 = max(u_exp + end_delta_365.get(pid, 0.0), 0.1)
            er_act = evy_act / u_exp
            er_365 = evy_365 / u_exp
        else:
            er_act = 0.0
            er_365 = 0.0
        s2_panel.append((b, yr, u_exp, dr, ren, er_act))
        s2_panel_365.append((b, yr, u_exp, dr, ren, er_365))

    # 6. Expiring 2026 commercial fleet roster
    exp26_rows = _read_csv(os.path.join(target_dir, "expiring_fleet_roster_2026.csv"))
    s2_exp26 = {b: [] for b in books}
    for r in exp26_rows:
        s2_exp26[norm_b(r["book_code"])].append(float(r["expiring_units"]))
    for b in books:
        s2_exp26[b] = np.array(s2_exp26[b], dtype=float)

    # 7. Subrogation recovery cases (2021-2026)
    sub_rows = _read_csv(os.path.join(target_dir, "subrogation_recovery_cases_2021_2026.csv"))
    st_code_map = {"OPEN": 0, "RECOVERED": 1, "ABANDONED_INSOLVENT": 2, "TIME_BARRED_CLOSED": 3}
    s3_cases = []
    s3_cases_30d = []
    claimed_post_by_b = {b: 0.0 for b in books}
    for r in sub_rows:
        b = norm_b(r["book_code"])
        yr = int(r["open_year"])
        od = dt.date.fromisoformat(r["open_date"])
        st = st_code_map[r["case_status"]]
        claimed = float(r["claimed_pln"])
        if yr >= 2024:
            claimed_post_by_b[b] += claimed
        settled = float(r["settled_pln"]) if r["settled_pln"] != "" else 0.0
        pay_r = (settled / claimed) if (st == 1 and claimed > 0.0) else 0.0
        if st == 0:
            dur_days = (AS_OF - od).days
        else:
            rd = dt.date.fromisoformat(r["resolution_date"])
            dur_days = (rd - od).days
        open_m = (od - dt.date(2021, 1, 1)).days / 30.4375
        dur_m = max(dur_days / 30.4375, 0.01)
        dur_30 = max(dur_days / 30.0, 0.01)
        s3_cases.append((b, yr, open_m, dur_m, st, claimed, pay_r))
        s3_cases_30d.append((b, yr, open_m, dur_30, st, claimed, pay_r))

    face_per_evy_2426 = {}
    for b in books:
        evy_2426 = sum(evy_hist[(b, yr)] for yr in (2024, 2025, 2026))
        face_per_evy_2426[b] = claimed_post_by_b[b] / evy_2426

    controls = dict(
        raw_claim_rows=len(raw_clm),
        clean_claim_rows=len(clean_clm),
        claim_dups_dropped=clm_dups,
        raw_endorsement_rows=len(raw_end),
        clean_endorsement_rows=len(clean_end),
        endorsement_dups_dropped=end_dups,
        renewal_panel_rows=len(ren_rows),
        expiring_roster_policies=len(exp26_rows),
        expiring_roster_units=int(sum(np.sum(s2_exp26[b]) for b in books)),
        subrogation_case_rows=len(sub_rows),
        approved_books=len(books),
        draft_filings_excluded=draft_count,
    )
    return dict(
        books=books, plan=plan, evy_hist=evy_hist, s1_cells=s1_cells,
        s2_panel=s2_panel, s2_panel_365=s2_panel_365, s2_exp26=s2_exp26,
        s3_cases=s3_cases, s3_cases_30d=s3_cases_30d, face_per_evy=face_per_evy_2426,
        controls=controls,
    )


def _roac_all(plan, books, s1_lc, s2_evy, s3_sub):
    out_roac, out_margin = {}, {}
    for b in books:
        p = plan[b]
        r27 = p["avg_rate_2026"] * (1.0 + p["rate_chg_2027"])
        contrib = r27 * (1.0 - p["comm_pct"]) - s1_lc[b] + s3_sub[b]
        nm = (s2_evy[b] * contrib) / 1e6 - p["fixed_oh_m"]
        out_margin[b] = nm
        out_roac[b] = 100.0 * nm / p["req_cap_m"]
    return out_roac, out_margin


def _admit_slate(plan, books, roac):
    order = sorted(books, key=lambda b: roac[b], reverse=True)
    admitted = []
    cum_cap = 0.0
    for b in order:
        rc = plan[b]["req_cap_m"]
        if roac[b] >= HURDLE_ROAC and (cum_cap + rc <= CAP_PLN_M + 1e-9):
            admitted.append(b)
            cum_cap += rc
        else:
            break
    return tuple(admitted), order, round(cum_cap, 4), round(CAP_PLN_M - cum_cap, 4)


# =============================================================================
# STEP 1 BLIND ESTIMATORS
# =============================================================================

def _fit_s1_gamma(cells, books, min_ay=2019, max_ay=2023):
    cs, gs, ws = [], [], []
    for b in books:
        for ay in range(min_ay, max_ay + 1):
            if (b, ay, 4) not in cells:
                continue
            ult = cells[(b, ay, 4)]["cum_paid"]
            for dev in (1, 2, 3):
                rec = cells[(b, ay, dev)]
                cs.append(rec["c"])
                gs.append(rec["cum_paid"] / max(ult, 1.0))
                ws.append(rec["evy"])
    cs, gs, ws = np.array(cs), np.array(gs), np.array(ws)
    gam = float(minimize(lambda p: float(np.mean((gs - cs ** p[0]) ** 2)), [1.8], bounds=[(0.5, 4.0)], method="L-BFGS-B").x[0])
    return gam, cs, gs, ws


def _run_step1(data):
    cells = data["s1_cells"]
    books = data["books"]
    gam_hat, cs_m, gs_m, ws_m = _fit_s1_gamma(cells, books)

    def _eval(g_fn, ays=(2024, 2025, 2026), weighted=True):
        out = {}
        for b in books:
            num = den = 0.0
            vals = []
            for ay in ays:
                rec = cells[(b, ay, min(4, 2027 - ay))]
                gv = float(np.clip(g_fn(rec["c"]), 0.02, 1.0))
                ulc = (rec["cum_paid"] / gv) / rec["evy"]
                num += ulc * rec["evy"]
                den += rec["evy"]
                vals.append(ulc)
            out[b] = num / den if weighted else float(np.mean(vals))
        return out

    gold = _eval(lambda c: c ** gam_hat)

    v = {}
    v["V_S1_power_nls"] = gold
    v["V_S1_equal_ay_wt"] = _eval(lambda c: c ** gam_hat, (2024, 2025, 2026), weighted=False)
    v["V_S1_ay_2526"] = _eval(lambda c: c ** gam_hat, (2025, 2026), weighted=True)
    v["V_S1_ay_2425"] = _eval(lambda c: c ** gam_hat, (2024, 2025), weighted=True)
    gam_log = float(np.sum(np.log(cs_m) * np.log(np.maximum(gs_m, 1e-6))) / np.sum(np.log(cs_m) ** 2))
    v["V_S1_log_ols"] = _eval(lambda c: c ** gam_log)
    gam_l1 = float(minimize(lambda p: float(np.mean(np.abs(gs_m - cs_m ** p[0]))), [1.8], bounds=[(0.5, 4.0)], method="L-BFGS-B").x[0])
    v["V_S1_lad_l1"] = _eval(lambda c: c ** gam_l1)
    a_p = float(minimize(lambda p: float(np.mean((gs_m - (p[0] * cs_m + (1.0 - p[0]) * cs_m ** 2)) ** 2)), [0.2], method="BFGS").x[0])
    v["V_S1_poly_quad"] = _eval(lambda c: max(a_p * c + (1.0 - a_p) * (c ** 2), 0.02))
    res_b = minimize(lambda p: float(np.mean((gs_m - stats.beta.cdf(cs_m, np.exp(p[0]), np.exp(p[1]))) ** 2)), [np.log(1.8), 0.0], method="Nelder-Mead")
    ba, bb = float(np.exp(res_b.x[0])), float(np.exp(res_b.x[1]))
    v["V_S1_beta_cdf"] = _eval(lambda c: float(stats.beta.cdf(c, ba, bb)))
    b_edges = np.linspace(0.20, 1.00, 9)
    bx, by = [0.0], [0.0]
    for k in range(len(b_edges) - 1):
        mk = (cs_m >= b_edges[k]) & (cs_m < b_edges[k + 1])
        if np.any(mk):
            bx.append(float(np.mean(cs_m[mk]))); by.append(float(np.mean(gs_m[mk])))
    bx.append(1.0); by.append(1.0)
    v["V_S1_piecewise_interp"] = _eval(lambda c: float(np.interp(c, bx, by)))
    lc_m = np.log(cs_m)
    b_ql, *_ = np.linalg.lstsq(np.column_stack([lc_m, lc_m ** 2]), np.log(np.maximum(gs_m, 1e-6)), rcond=None)
    v["V_S1_quad_log"] = _eval(lambda c: float(np.exp(b_ql[0] * np.log(c) + b_ql[1] * (np.log(c) ** 2))))
    gam_2023, _, _, _ = _fit_s1_gamma(cells, books, min_ay=2020, max_ay=2023)
    v["V_S1_cal_2020_2023"] = _eval(lambda c: c ** gam_2023)
    gam_w = float(minimize(lambda p: float(np.sum(ws_m * (gs_m - cs_m ** p[0]) ** 2)), [1.8], bounds=[(0.5, 4.0)], method="L-BFGS-B").x[0])
    v["V_S1_evy_weighted_nls"] = _eval(lambda c: c ** gam_w)
    # Adequacy-adjusted Incurred Berquist-Sherman
    v_adj = {}
    for b in books:
        ratios = []
        for ay in (2024, 2025):
            rec = cells[(b, ay, 2027 - ay)]
            imp_u = rec["cum_paid"] / (rec["c"] ** gam_hat)
            ratios.append(rec["case_res"] / max(imp_u - rec["cum_paid"], 1.0))
        adeq = float(np.mean(ratios))
        v_adj[b] = sum(cells[(b, ay, 2027 - ay)]["cum_paid"] + cells[(b, ay, 2027 - ay)]["case_res"] / max(adeq, 0.35) for ay in (2024, 2025, 2026)) / sum(cells[(b, ay, 2027 - ay)]["evy"] for ay in (2024, 2025, 2026))
    v["V_S1_adequacy_adj_incurred"] = v_adj

    # Shortcuts
    pool_ldf = {d: sum(cells[(b, ay, d + 1)]["cum_paid"] for b in books for ay in range(2019, 2027 - d)) / sum(cells[(b, ay, d)]["cum_paid"] for b in books for ay in range(2019, 2027 - d)) for d in (1, 2, 3)}
    paid_cl, inc_cl, direct, ofs, cutoff, over = {}, {}, {}, {}, {}, {}
    for b in books:
        pldf = {d: sum(cells[(b, ay, d + 1)]["cum_paid"] for ay in range(2019, 2027 - d)) / sum(cells[(b, ay, d)]["cum_paid"] for ay in range(2019, 2027 - d)) for d in (1, 2, 3)}
        ildf = {d: sum(cells[(b, ay, d + 1)]["cum_inc"] for ay in range(2019, 2027 - d)) / sum(cells[(b, ay, d)]["cum_inc"] for ay in range(2019, 2027 - d)) for d in (1, 2, 3)}
        pcum = {1: pldf[1] * pldf[2] * pldf[3], 2: pldf[2] * pldf[3], 3: pldf[3], 4: 1.0}
        icum = {1: ildf[1] * ildf[2] * ildf[3], 2: ildf[2] * ildf[3], 3: ildf[3], 4: 1.0}
        evy_24 = sum(cells[(b, ay, 2027 - ay)]["evy"] for ay in (2024, 2025, 2026))
        paid_cl[b] = sum(cells[(b, ay, 2027 - ay)]["cum_paid"] * pcum[2027 - ay] for ay in (2024, 2025, 2026)) / evy_24
        inc_cl[b] = sum(cells[(b, ay, 2027 - ay)]["cum_inc"] * icum[2027 - ay] for ay in (2024, 2025, 2026)) / evy_24
        direct[b] = sum(cells[(b, ay, 2027 - ay)]["cum_inc"] for ay in (2024, 2025, 2026)) / evy_24
        ofs[b] = sum(cells[(b, ay, 2027 - ay)]["cum_paid"] / cells[(b, ay, 2027 - ay)]["c"] for ay in (2024, 2025, 2026)) / evy_24
        cutoff[b] = sum(cells[(b, ay, 4)]["cum_paid"] for ay in range(2019, 2024)) / sum(cells[(b, ay, 4)]["evy"] for ay in range(2019, 2024))
        over[b] = sum(cells[(b, ay, 2027 - ay)]["cum_paid"] / (cells[(b, ay, 2027 - ay)]["c"] ** 3.4) for ay in (2024, 2025, 2026)) / evy_24

    # Out-of-time F1: 2019-2023 mature calibration -> predict 2025->2026 incremental paid on AY 2024 (d 2->3) & AY 2025 (d 1->2)
    pldf_h = {(b, d): sum(cells[(b, ay, d + 1)]["cum_paid"] for ay in range(2019, 2024)) / sum(cells[(b, ay, d)]["cum_paid"] for ay in range(2019, 2024)) for b in books for d in (1, 2)}

    def _f1_mae(fn):
        errs = []
        for b in books:
            for ay, dc in ((2024, 2), (2025, 1)):
                r0, r1 = cells[(b, ay, dc)], cells[(b, ay, dc + 1)]
                errs.append(abs(fn(b, ay, dc, r0, r1) - (r1["cum_paid"] - r0["cum_paid"]) / r0["evy"]))
        return float(np.mean(errs))

    f1 = dict(
        golden=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * ((r1["c"] ** gam_hat) / (r0["c"] ** gam_hat) - 1.0)),
        rigorous=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * (pldf_h[(b, d)] - 1.0)),
        direct=_f1_mae(lambda b, ay, d, r0, r1: 0.0),
        ofs=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * (r1["c"] / r0["c"] - 1.0)),
        cutoff=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * (pool_ldf[d] - 1.0)),
        over=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * ((r1["c"] ** 3.4) / (r0["c"] ** 3.4) - 1.0)),
    )
    return dict(
        gold=gold, variants=v, gam_hat=gam_hat,
        rigorous=paid_cl, inc_cl=inc_cl, direct=direct, ofs=ofs, cutoff=cutoff, over=over, f1=f1,
    )


# =============================================================================
# STEP 2 BLIND ESTIMATORS
# =============================================================================

def _run_step2(data):
    books = data["books"]
    plan = data["plan"]
    exp26 = data["s2_exp26"]

    def _fit_panel(panel_rows):
        b_a = np.array([r[0] for r in panel_rows])
        yr_a = np.array([r[1] for r in panel_rows])
        u_a = np.array([r[2] for r in panel_rows])
        dr_a = np.array([r[3] for r in panel_rows])
        ren_a = np.array([r[4] for r in panel_rows], dtype=float)
        er_a = np.array([r[5] for r in panel_rows], dtype=float)

        def _ext(mask):
            X = np.column_stack([np.ones(np.sum(mask)), dr_a[mask], np.log(u_a[mask])])
            y = ren_a[mask]
            return minimize(lambda p: float(np.sum(np.logaddexp(0.0, X @ p) - y * (X @ p))), [1.5, -3.0, 0.25], method="BFGS").x

        def _int(mask, form="quad_hinge", phi_k=1.5):
            mk = mask & (ren_a == 1) & (u_a > 1.0)
            um, dm, rm = u_a[mk], dr_a[mk], er_a[mk]
            phi = np.maximum(um - 1.0, 0.0) / (um + phi_k)
            yl = np.log(np.maximum(rm, 1e-4))
            if form == "quad_hinge":
                X = np.column_stack([np.ones_like(um), dm * phi, (np.maximum(dm - 0.04, 0.0) ** 2) * phi])
            elif form == "quad_smooth":
                X = np.column_stack([np.ones_like(um), dm * phi, (dm ** 2) * phi])
            elif form == "cubic_phi":
                X = np.column_stack([np.ones_like(um), dm * phi, (dm ** 2) * phi, (dm ** 3) * phi])
            elif form == "log_u_inter":
                lu = np.log(um) / np.log(15.0)
                X = np.column_stack([np.ones_like(um), dm * lu, (np.maximum(dm - 0.04, 0.0) ** 2) * lu])
            elif form == "tier_inter":
                t1 = ((um >= 2) & (um <= 4)).astype(float); t2 = (um >= 5).astype(float)
                X = np.column_stack([np.ones_like(um), dm * t1, dm * t2, (dm ** 2) * t1, (dm ** 2) * t2])
            coef, *_ = np.linalg.lstsq(X, yl, rcond=None)
            sd = float(np.std(yl - X @ coef, ddof=X.shape[1]))
            return coef, sd

        def _pred(pe, ci, sdi, form="quad_hinge", phi_k=1.5, smearing=True):
            out = {}
            for b in books:
                ub = exp26[b]
                dr = plan[b]["rate_chg_2027"]
                Xe = np.column_stack([np.ones_like(ub), np.full_like(ub, dr), np.log(ub)])
                pr = 1.0 / (1.0 + np.exp(-(Xe @ pe)))
                phib = np.maximum(ub - 1.0, 0.0) / (ub + phi_k)
                drb = np.full_like(ub, dr)
                if form == "quad_hinge":
                    Xi = np.column_stack([np.ones_like(ub), drb * phib, (np.maximum(drb - 0.04, 0.0) ** 2) * phib])
                elif form == "quad_smooth":
                    Xi = np.column_stack([np.ones_like(ub), drb * phib, (drb ** 2) * phib])
                elif form == "cubic_phi":
                    Xi = np.column_stack([np.ones_like(ub), drb * phib, (drb ** 2) * phib, (drb ** 3) * phib])
                elif form == "log_u_inter":
                    lu = np.log(ub) / np.log(15.0)
                    Xi = np.column_stack([np.ones_like(ub), drb * lu, (np.maximum(drb - 0.04, 0.0) ** 2) * lu])
                elif form == "tier_inter":
                    t1 = ((ub >= 2) & (ub <= 4)).astype(float); t2 = (ub >= 5).astype(float)
                    Xi = np.column_stack([np.ones_like(ub), drb * t1, drb * t2, (drb ** 2) * t1, (drb ** 2) * t2])
                sm = 0.5 * (sdi ** 2) if smearing else 0.0
                mult = np.where(ub > 1.0, np.exp(Xi @ ci + sm), 1.0)
                out[b] = float(np.sum(ub * pr * mult))
            return out

        return b_a, yr_a, u_a, dr_a, ren_a, er_a, _ext, _int, _pred

    b_a, yr_a, u_a, dr_a, ren_a, er_a, _ext, _int, _pred = _fit_panel(data["s2_panel"])
    all_mk = np.ones(len(u_a), dtype=bool)
    p_ext = _ext(all_mk)
    c_g, sd_g = _int(all_mk, "quad_hinge", 1.5)
    gold = _pred(p_ext, c_g, sd_g, "quad_hinge", 1.5, smearing=True)

    v = {}
    v["V_S2_two_part_hinge"] = gold
    v["V_S2_no_smearing"] = _pred(p_ext, c_g, sd_g, "quad_hinge", 1.5, smearing=False)
    v["V_S2_quad_smooth"] = _pred(p_ext, *_int(all_mk, "quad_smooth", 1.5), "quad_smooth", 1.5)
    v["V_S2_cubic_phi"] = _pred(p_ext, *_int(all_mk, "cubic_phi", 1.5), "cubic_phi", 1.5)
    v["V_S2_phi_k_1_0"] = _pred(p_ext, *_int(all_mk, "quad_hinge", 1.0), "quad_hinge", 1.0)
    v["V_S2_phi_k_2_5"] = _pred(p_ext, *_int(all_mk, "quad_hinge", 2.5), "quad_hinge", 2.5)
    v["V_S2_log_u_inter"] = _pred(p_ext, *_int(all_mk, "log_u_inter", 1.5), "log_u_inter", 1.5)
    v["V_S2_tier_inter"] = _pred(p_ext, *_int(all_mk, "tier_inter", 1.5), "tier_inter", 1.5)
    mk_23 = (yr_a >= 2023)
    v["V_S2_recent_2326"] = _pred(_ext(mk_23), *_int(mk_23, "quad_hinge", 1.5), "quad_hinge", 1.5)
    # WLS intensive
    mk_m = (ren_a == 1) & (u_a > 1.0)
    phim = np.maximum(u_a[mk_m] - 1.0, 0.0) / (u_a[mk_m] + 1.5)
    Xm = np.column_stack([np.ones(np.sum(mk_m)), dr_a[mk_m] * phim, (np.maximum(dr_a[mk_m] - 0.04, 0.0) ** 2) * phim])
    sw = np.sqrt(u_a[mk_m])
    c_wls, *_ = np.linalg.lstsq(Xm * sw[:, None], np.log(np.maximum(er_a[mk_m], 1e-4)) * sw, rcond=None)
    v["V_S2_wls_intensive"] = _pred(p_ext, c_wls, sd_g, "quad_hinge", 1.5)
    # Direct level NLS
    res_nls = minimize(
        lambda p: float(np.mean((er_a[mk_m] - np.exp(p[0] + p[1] * dr_a[mk_m] * phim + p[2] * (np.maximum(dr_a[mk_m] - 0.04, 0.0) ** 2) * phim)) ** 2)),
        c_g, method="BFGS",
    )
    v["V_S2_level_nls"] = _pred(p_ext, res_nls.x, 0.0, "quad_hinge", 1.5, smearing=False)
    # Direct 1-step total earned-ratio quadratic WLS
    t_all = np.where(u_a == 1, 0, np.where(u_a <= 4, 1, 2))
    tc = {}
    for ti in (0, 1, 2):
        mt = (t_all == ti)
        Xt = np.column_stack([np.ones(np.sum(mt)), dr_a[mt], dr_a[mt] ** 2])
        wt = np.sqrt(u_a[mt])
        tc[ti], *_ = np.linalg.lstsq(Xt * wt[:, None], er_a[mt] * wt, rcond=None)
    v_1step = {}
    for b in books:
        ub = exp26[b]; dr = plan[b]["rate_chg_2027"]
        tb = np.where(ub == 1, 0, np.where(ub <= 4, 1, 2))
        v_1step[b] = float(sum(np.sum(ub[tb == ti]) * float(tc[ti] @ np.array([1.0, dr, dr ** 2])) for ti in (0, 1, 2) if np.any(tb == ti)))
    v["V_S2_1step_wls"] = v_1step
    # Non-parametric 2D tier x rate-change lookup
    dr_edges = np.array([-0.15, -0.06, 0.0, 0.05, 0.10, 0.14, 0.25])
    ctbl = {}
    for ti in (0, 1, 2):
        for di in range(len(dr_edges) - 1):
            mc = (t_all == ti) & (dr_a >= dr_edges[di]) & (dr_a < dr_edges[di + 1])
            ctbl[(ti, di)] = float(np.sum(u_a[mc] * er_a[mc]) / max(np.sum(u_a[mc]), 1.0))
    v_b2d = {}
    for b in books:
        ub = exp26[b]; dr = plan[b]["rate_chg_2027"]
        di = int(np.clip(np.searchsorted(dr_edges, dr, side="right") - 1, 0, len(dr_edges) - 2))
        tb = np.where(ub == 1, 0, np.where(ub <= 4, 1, 2))
        v_b2d[b] = float(sum(np.sum(ub[tb == ti]) * ctbl[(ti, di)] for ti in (0, 1, 2)))
    v["V_S2_bin2d_nonparam"] = v_b2d
    # Fixed 365-day endorsement pro-ration basis (vs actual 366-day leap 2024)
    _, _, u365, _, _, _, ext365, int365, pred365 = _fit_panel(data["s2_panel_365"])
    mk365 = np.ones(len(u365), dtype=bool)
    v["V_S2_365day_basis"] = pred365(ext365(mk365), *int365(mk365, "quad_hinge", 1.5), "quad_hinge", 1.5)

    # Shortcuts
    rig, direct, ofs, cutoff, over = {}, {}, {}, {}, {}
    for b in books:
        ub = exp26[b]; dr = plan[b]["rate_chg_2027"]
        Xe = np.column_stack([np.ones_like(ub), np.full_like(ub, dr), np.log(ub)])
        pr = 1.0 / (1.0 + np.exp(-(Xe @ p_ext)))
        rig[b] = float(np.sum(ub * pr))
        m26 = (b_a == b) & (yr_a == 2026)
        direct[b] = float(np.sum(ub) * (np.sum(u_a[m26] * er_a[m26]) / np.sum(u_a[m26])))
        mbr = (b_a == b) & (ren_a == 1)
        ofs[b] = float(np.sum(ub * pr) * (np.sum(u_a[mbr] * er_a[mbr]) / np.sum(u_a[mbr])))
        cutoff[b] = float(np.sum(ub * pr) * (0.90 if dr >= 0.08 else 1.00))
        over[b] = float(np.sum(ub * pr * np.exp(c_g[0] + 1.8 * c_g[1] * dr + 1.8 * c_g[2] * (max(dr - 0.04, 0.0) ** 2))))

    # F2: 2021-2024 train -> 2025-2026 held-out multi-unit policies split by 4 rate-change quartiles
    mk_tr = (yr_a <= 2024)
    mk_te = (yr_a >= 2025) & (u_a >= 5.0)
    pe_tr = _ext(mk_tr)
    ci_tr, sdi_tr = _int(mk_tr, "quad_hinge", 1.5)
    dr_te, u_te, y_te = dr_a[mk_te], u_a[mk_te], er_a[mk_te]
    pr_te = 1.0 / (1.0 + np.exp(-(np.column_stack([np.ones_like(u_te), dr_te, np.log(u_te)]) @ pe_tr)))
    phi_te = np.maximum(u_te - 1.0, 0.0) / (u_te + 1.5)
    Xi_te = np.column_stack([np.ones_like(u_te), dr_te * phi_te, (np.maximum(dr_te - 0.04, 0.0) ** 2) * phi_te])
    pg_te = pr_te * np.exp(Xi_te @ ci_tr + 0.5 * sdi_tr ** 2)
    flat_tr = float(np.sum(u_a[mk_tr & (ren_a == 1)] * er_a[mk_tr & (ren_a == 1)]) / np.sum(u_a[mk_tr & (ren_a == 1)]))
    dir_tr = float(np.sum(u_a[mk_tr] * er_a[mk_tr]) / np.sum(u_a[mk_tr]))
    qe = np.quantile(dr_te, [0.0, 0.25, 0.50, 0.75, 1.0]); qe[-1] += 0.01

    def _f2_mae(pv):
        errs = []
        for qi in range(4):
            mq = (dr_te >= qe[qi]) & (dr_te < qe[qi + 1])
            errs.append(abs(float(np.sum(u_te[mq] * pv[mq]) / np.sum(u_te[mq])) - float(np.sum(u_te[mq] * y_te[mq]) / np.sum(u_te[mq]))))
        return float(np.mean(errs))

    f2 = dict(
        golden=_f2_mae(pg_te),
        rigorous=_f2_mae(pr_te),
        direct=_f2_mae(np.full_like(pr_te, dir_tr)),
        ofs=_f2_mae(pr_te * flat_tr),
        cutoff=_f2_mae(pr_te * np.where(dr_te >= 0.08, 0.90, 1.00)),
        over=_f2_mae(pr_te * np.exp(ci_tr[0] + 1.8 * ci_tr[1] * dr_te + 1.8 * ci_tr[2] * (np.maximum(dr_te - 0.04, 0.0) ** 2))),
    )
    return dict(
        gold=gold, variants=v, p_ext=p_ext.tolist(), c_int=c_g.tolist(), sd_int=sd_g,
        rigorous=rig, direct=direct, ofs=ofs, cutoff=cutoff, over=over, f2=f2,
    )


# =============================================================================
# STEP 3 BLIND ESTIMATORS
# =============================================================================

def _aj_binned(durs, st, t_max=SUBROG_LIMIT_MO, step=0.5):
    edges = np.arange(0.0, t_max + step * 0.5, step)
    sp, c1 = 1.0, 0.0
    for k in range(len(edges) - 1):
        t0, t1 = edges[k], edges[k + 1]
        ar = float(np.sum(durs >= t0))
        if ar < 1.0:
            break
        ib = (durs >= t0) & (durs < t1)
        d1 = float(np.sum(ib & (st == 1)))
        d2 = float(np.sum(ib & (st == 2)))
        c1 += sp * (d1 / ar)
        sp *= max(1.0 - (d1 + d2) / ar, 0.0)
    return float(c1)


def _aj_exact(durs, st, t_max=SUBROG_LIMIT_MO):
    ev_t = np.sort(np.unique(durs[((st == 1) | (st == 2)) & (durs <= t_max)]))
    sp, c1 = 1.0, 0.0
    for t in ev_t:
        ar = float(np.sum(durs >= t))
        if ar < 1.0:
            break
        at = (durs == t)
        d1 = float(np.sum(at & (st == 1)))
        d2 = float(np.sum(at & (st == 2)))
        c1 += sp * (d1 / ar)
        sp *= max(1.0 - (d1 + d2) / ar, 0.0)
    return float(c1)


def _cs_wb(durs, st, t_max=SUBROG_LIMIT_MO, k1_fix=None, k2_fix=None):
    dp = np.maximum(durs, 1e-3)
    e1 = (st == 1).astype(float)
    e2 = (st == 2).astype(float)

    def _fit(ev, kf):
        if kf is not None:
            k = float(kf)
            return k, float((np.sum(dp ** k) / max(np.sum(ev), 1.0)) ** (1.0 / k))
        res = minimize(
            lambda p: -float(np.sum(ev * (p[0] - np.exp(p[0]) * p[1] + (np.exp(p[0]) - 1.0) * np.log(dp)) - (dp / np.exp(p[1])) ** np.exp(p[0]))),
            [np.log(1.3), np.log(20.0)], method="Nelder-Mead",
        )
        return float(np.exp(res.x[0])), float(np.exp(res.x[1]))

    k1, e1_sc = _fit(e1, k1_fix)
    k2, e2_sc = _fit(e2, k2_fix)
    ts = (np.arange(360) + 0.5) * (t_max / 360.0)
    S = np.exp(-((ts / e1_sc) ** k1 + (ts / e2_sc) ** k2))
    h1 = (k1 / e1_sc) * ((ts / e1_sc) ** (k1 - 1.0))
    return float(np.sum(S * h1) * (t_max / 360.0)), (k1, e1_sc, k2, e2_sc)


def _cs_pwe(durs, st, breaks):
    sp, c1 = 1.0, 0.0
    for k in range(len(breaks) - 1):
        t0, t1 = breaks[k], breaks[k + 1]
        et = float(np.sum(np.clip(durs - t0, 0.0, t1 - t0)))
        if et < 1.0:
            break
        ib = (durs >= t0) & (durs < t1)
        h1 = float(np.sum(ib & (st == 1))) / et
        h2 = float(np.sum(ib & (st == 2))) / et
        ht = h1 + h2
        if ht > 1e-9:
            c1 += sp * (h1 / ht) * (1.0 - float(np.exp(-ht * (t1 - t0))))
            sp *= float(np.exp(-ht * (t1 - t0)))
    return float(c1)


def _km_single(durs, st, t_max=SUBROG_LIMIT_MO, step=0.5):
    edges = np.arange(0.0, t_max + step * 0.5, step)
    s = 1.0
    for k in range(len(edges) - 1):
        t0, t1 = edges[k], edges[k + 1]
        ar = float(np.sum(durs >= t0))
        if ar < 1.0:
            break
        d1 = float(np.sum((durs >= t0) & (durs < t1) & (st == 1)))
        s *= max(1.0 - d1 / ar, 0.0)
    return float(1.0 - s)


def _run_step3(data):
    books = data["books"]
    cases = data["s3_cases"]
    cases30 = data["s3_cases_30d"]
    face = data["face_per_evy"]

    pay_pool = float(np.mean([r[6] for r in cases if r[1] >= 2024 and r[4] == 1]))
    pay_all = float(np.mean([r[6] for r in cases if r[4] == 1]))
    all_dp = np.array([r[3] for r in cases if r[1] >= 2024])
    all_sp = np.array([r[4] for r in cases if r[1] >= 2024])
    _, (k1_pool, _, k2_pool, _) = _cs_wb(all_dp, all_sp)

    v_names = (
        "V_S3_weibull_cs", "V_S3_aj_exact", "V_S3_aj_05m", "V_S3_aj_10m", "V_S3_aj_025m",
        "V_S3_book_payout", "V_S3_weibull_pool_k", "V_S3_pwe6", "V_S3_pwe12",
        "V_S3_rec2126_c1", "V_S3_face_wt_aj", "V_S3_2526_c2", "V_S3_gamma_cs",
        "V_S3_lognorm_cs", "V_S3_30day_month",
    )
    v = {nm: {} for nm in v_names}
    rig, direct, ofs, cutoff, over = {}, {}, {}, {}, {}
    wb_params = {}
    ts = (np.arange(360) + 0.5) * (SUBROG_LIMIT_MO / 360.0)

    c_lodz = [r for r in cases if r[0] == "LODZ-TRAN" and r[1] >= 2024]
    _, (_, _, k2_lodz, e2_lodz) = _cs_wb(np.array([r[3] for r in c_lodz]), np.array([r[4] for r in c_lodz]))

    for b in books:
        fe = face[b]
        cp = [r for r in cases if r[0] == b and r[1] >= 2024]
        cp30 = [r for r in cases30 if r[0] == b and r[1] >= 2024]
        ca = [r for r in cases if r[0] == b]
        cpre = [r for r in cases if r[0] == b and r[1] <= 2023]
        dp = np.array([r[3] for r in cp]); sp = np.array([r[4] for r in cp]); wp = np.array([r[5] for r in cp])
        pr_b = float(np.mean([r[6] for r in cp if r[4] == 1]))

        cif_wb, (k1b, e1b, k2b, e2b) = _cs_wb(dp, sp)
        wb_params[b] = dict(cif_36m=cif_wb, k1=k1b, eta1=e1b, k2=k2b, eta2=e2b, face_per_evy=fe, pay_pool=pay_pool, pay_book=pr_b)
        v["V_S3_weibull_cs"][b] = fe * cif_wb * pay_pool
        v["V_S3_aj_exact"][b] = fe * _aj_exact(dp, sp) * pay_pool
        v["V_S3_aj_05m"][b] = fe * _aj_binned(dp, sp, step=0.5) * pay_pool
        v["V_S3_aj_10m"][b] = fe * _aj_binned(dp, sp, step=1.0) * pay_pool
        v["V_S3_aj_025m"][b] = fe * _aj_binned(dp, sp, step=0.25) * pay_pool
        v["V_S3_book_payout"][b] = fe * cif_wb * pr_b
        cif_pk, _ = _cs_wb(dp, sp, k1_fix=k1_pool, k2_fix=k2_pool)
        v["V_S3_weibull_pool_k"][b] = fe * cif_pk * pay_pool
        v["V_S3_pwe6"][b] = fe * _cs_pwe(dp, sp, (0.0, 3.0, 6.0, 12.0, 18.0, 24.0, 36.0)) * pay_pool
        v["V_S3_pwe12"][b] = fe * _cs_pwe(dp, sp, tuple(np.linspace(0.0, 36.0, 13))) * pay_pool
        da = np.array([r[3] for r in ca]); sa = np.array([r[4] for r in ca])
        _, (k1a, e1a, _, _) = _cs_wb(da, sa)
        Smix = np.exp(-((ts / e1a) ** k1a + (ts / e2b) ** k2b))
        v["V_S3_rec2126_c1"][b] = fe * float(np.sum(Smix * (k1a / e1a) * ((ts / e1a) ** (k1a - 1.0))) * (36.0 / 360.0)) * pay_pool
        # Face-weighted AJ
        edges = np.arange(0.0, 36.5, 0.5); spw, cfw = 1.0, 0.0
        for k in range(len(edges) - 1):
            t0, t1 = edges[k], edges[k + 1]
            ar = float(np.sum(wp[dp >= t0]))
            if ar < 1.0: break
            ib = (dp >= t0) & (dp < t1)
            d1w = float(np.sum(wp[ib & (sp == 1)])); d2w = float(np.sum(wp[ib & (sp == 2)]))
            cfw += spw * (d1w / ar); spw *= max(1.0 - (d1w + d2w) / ar, 0.0)
        v["V_S3_face_wt_aj"][b] = fe * cfw * pay_pool
        c25 = [r for r in cp if r[1] >= 2025]
        _, (_, _, k225, e225) = _cs_wb(np.array([r[3] for r in c25]), np.array([r[4] for r in c25]), k2_fix=k2_pool)
        S25 = np.exp(-((ts / e1b) ** k1b + (ts / e225) ** k225))
        v["V_S3_2526_c2"][b] = fe * float(np.sum(S25 * (k1b / e1b) * ((ts / e1b) ** (k1b - 1.0))) * (36.0 / 360.0)) * pay_pool
        # Cause-specific Gamma & Log-Normal
        e1p = (sp == 1).astype(float); dpos = np.maximum(dp, 1e-3)
        rg = minimize(lambda p: -float(np.sum(e1p * stats.gamma.logpdf(dpos, np.exp(p[0]), scale=np.exp(p[1])) + (1.0 - e1p) * stats.gamma.logsf(dpos, np.exp(p[0]), scale=np.exp(p[1])))), [np.log(3.0), np.log(7.5)], method="Nelder-Mead")
        ag, sg = float(np.exp(rg.x[0])), float(np.exp(rg.x[1]))
        Sgm = stats.gamma.sf(ts, ag, scale=sg) * np.exp(-((ts / e2b) ** k2b))
        h1gm = stats.gamma.pdf(ts, ag, scale=sg) / np.maximum(stats.gamma.sf(ts, ag, scale=sg), 1e-12)
        v["V_S3_gamma_cs"][b] = fe * float(np.sum(Sgm * h1gm) * (36.0 / 360.0)) * pay_pool
        rl = minimize(lambda p: -float(np.sum(e1p * stats.lognorm.logpdf(dpos, np.exp(p[1]), scale=np.exp(p[0])) + (1.0 - e1p) * stats.lognorm.logsf(dpos, np.exp(p[1]), scale=np.exp(p[0])))), [np.log(20.0), np.log(0.6)], method="Nelder-Mead")
        mul, sigl = float(rl.x[0]), float(np.exp(rl.x[1]))
        Sln = stats.lognorm.sf(ts, sigl, scale=np.exp(mul)) * np.exp(-((ts / e2b) ** k2b))
        h1ln = stats.lognorm.pdf(ts, sigl, scale=np.exp(mul)) / np.maximum(stats.lognorm.sf(ts, sigl, scale=np.exp(mul)), 1e-12)
        v["V_S3_lognorm_cs"][b] = fe * float(np.sum(Sln * h1ln) * (36.0 / 360.0)) * pay_pool
        cif30, _ = _cs_wb(np.array([r[3] for r in cp30]), np.array([r[4] for r in cp30]))
        v["V_S3_30day_month"][b] = fe * cif30 * pay_pool

        # Shortcuts
        rig[b] = fe * _km_single(dp, sp) * pay_pool
        direct[b] = fe * (float(np.sum(sa == 1)) / max(float(np.sum(sa > 0)), 1.0)) * pay_all
        ofs[b] = fe * (float(np.sum(sp == 1)) / max(float(np.sum(sp > 0)), 1.0)) * pay_pool
        spre = np.array([r[4] for r in cpre])
        cutoff[b] = fe * (float(np.sum(spre == 1)) / len(spre)) * pay_pool
        Sov = np.exp(-((ts / e1b) ** k1b + (ts / e2_lodz) ** k2_lodz))
        over[b] = fe * float(np.sum(Sov * (k1b / e1b) * ((ts / e1b) ** (k1b - 1.0))) * (36.0 / 360.0)) * pay_pool

    # F3: As of 2025-12-31 (t_cut=60m), predict 2026 conditional recovery on 2024-2025 still-open cases
    errs = {k: [] for k in ("golden", "rigorous", "direct", "ofs", "cutoff", "over")}
    cl_tr = [r for r in cases if r[0] == "LODZ-TRAN" and 2024 <= r[1] <= 2025]
    dl_tr = np.array([r[3] if (r[3] <= 60.0 - r[2] and r[4] in (1, 2)) else max(60.0 - r[2], 0.05) for r in cl_tr])
    sl_tr = np.array([r[4] if (r[3] <= 60.0 - r[2] and r[4] in (1, 2)) else 0 for r in cl_tr])
    _, (_, _, k2_lt, e2_lt) = _cs_wb(dl_tr, sl_tr, k1_fix=k1_pool, k2_fix=k2_pool)
    for b in books:
        ctr = [r for r in cases if r[0] == b and 2024 <= r[1] <= 2025]
        dtr, str_l, open25 = [], [], []
        for r in ctr:
            om, dur, st = r[2], r[3], r[4]
            a60 = max(60.0 - om, 0.05)
            if dur <= a60 and st in (1, 2):
                dtr.append(dur); str_l.append(st)
            else:
                dtr.append(a60); str_l.append(0)
                rec26 = 1.0 if (st == 1 and dur <= min(72.0 - om, 36.0)) else 0.0
                open25.append((a60, min(a60 + 12.0, 36.0), rec26))
        dtr, str_l = np.array(dtr), np.array(str_l)
        _, (k1t, e1t, k2t, e2t) = _cs_wb(dtr, str_l, k1_fix=k1_pool, k2_fix=k2_pool)
        act26 = float(np.mean([x[2] for x in open25]))
        pgl, prl, pol = [], [], []
        for a0, a1, _ in open25:
            tw = np.linspace(a0, a1, 49); mids = 0.5 * (tw[:-1] + tw[1:]); dtw = (a1 - a0) / 48.0
            h1m = (k1t / e1t) * ((mids / e1t) ** (k1t - 1.0))
            S0 = float(np.exp(-((a0 / e1t) ** k1t + (a0 / e2t) ** k2t)))
            Sm = np.exp(-((mids / e1t) ** k1t + (mids / e2t) ** k2t))
            pgl.append(float(np.sum(Sm * h1m) * dtw) / max(S0, 1e-9))
            prl.append(1.0 - float(np.exp(-((a1 / e1t) ** k1t - (a0 / e1t) ** k1t))))
            S0o = float(np.exp(-((a0 / e1t) ** k1t + (a0 / e2_lt) ** k2_lt)))
            Smo = np.exp(-((mids / e1t) ** k1t + (mids / e2_lt) ** k2_lt))
            pol.append(float(np.sum(Smo * h1m) * dtw) / max(S0o, 1e-9))
        c2125 = [r for r in cases if r[0] == b and r[1] <= 2025]
        s2125 = np.array([r[4] if (r[3] <= 60.0 - r[2] and r[4] in (1, 2)) else (3 if (60.0 - r[2] >= 36.0 and r[4] == 3) else 0) for r in c2125])
        dir_p = float(np.sum(s2125 == 1)) / max(float(np.sum(s2125 > 0)), 1.0)
        ofs_p = float(np.sum(str_l == 1)) / max(float(np.sum(str_l > 0)), 1.0)
        cpre = [r for r in cases if r[0] == b and r[1] <= 2023]
        cut_p = float(np.mean([1.0 if r[4] == 1 else 0.0 for r in cpre]))
        errs["golden"].append(abs(float(np.mean(pgl)) - act26))
        errs["rigorous"].append(abs(float(np.mean(prl)) - act26))
        errs["direct"].append(abs(dir_p - act26))
        errs["ofs"].append(abs(ofs_p - act26))
        errs["cutoff"].append(abs(cut_p - act26))
        errs["over"].append(abs(float(np.mean(pol)) - act26))

    f3 = {k: float(np.mean(val)) for k, val in errs.items()}
    return dict(
        gold=v["V_S3_weibull_cs"], variants=v, params=wb_params, pay_pool=pay_pool,
        rigorous=rig, direct=direct, ofs=ofs, cutoff=cutoff, over=over, f3=f3,
    )


def run_blind_analysis(target_dir):
    data = _load_target(target_dir)
    books = data["books"]
    plan = data["plan"]
    s1 = _run_step1(data)
    s2 = _run_step2(data)
    s3 = _run_step3(data)

    roac_gold, margin_gold = _roac_all(plan, books, s1["gold"], s2["gold"], s3["gold"])
    admitted_gold, rank_order, cap_dep, cap_head = _admit_slate(plan, books, roac_gold)

    # Named variant battery (13 S1 + 14 S2 + 15 S3 + 4 joint = 46 named variants!)
    named_variants = {}
    for k, v1 in s1["variants"].items():
        r, _ = _roac_all(plan, books, v1, s2["gold"], s3["gold"])
        ad, _, _, _ = _admit_slate(plan, books, r)
        named_variants[k] = dict(roac=r, admitted=list(ad), matches_golden=(ad == admitted_gold))
    for k, v2 in s2["variants"].items():
        r, _ = _roac_all(plan, books, s1["gold"], v2, s3["gold"])
        ad, _, _, _ = _admit_slate(plan, books, r)
        named_variants[k] = dict(roac=r, admitted=list(ad), matches_golden=(ad == admitted_gold))
    for k, v3 in s3["variants"].items():
        r, _ = _roac_all(plan, books, s1["gold"], s2["gold"], v3)
        ad, _, _, _ = _admit_slate(plan, books, r)
        named_variants[k] = dict(roac=r, admitted=list(ad), matches_golden=(ad == admitted_gold))

    joint_specs = [
        ("V_J1_adjInc_1step_ajExact", s1["variants"]["V_S1_adequacy_adj_incurred"], s2["variants"]["V_S2_1step_wls"], s3["variants"]["V_S3_aj_exact"]),
        ("V_J2_interp_bin2d_gamma", s1["variants"]["V_S1_piecewise_interp"], s2["variants"]["V_S2_bin2d_nonparam"], s3["variants"]["V_S3_gamma_cs"]),
        ("V_J3_beta_quadSmooth_lognorm", s1["variants"]["V_S1_beta_cdf"], s2["variants"]["V_S2_quad_smooth"], s3["variants"]["V_S3_lognorm_cs"]),
        ("V_J4_ay2526_365d_pwe12", s1["variants"]["V_S1_ay_2526"], s2["variants"]["V_S2_365day_basis"], s3["variants"]["V_S3_pwe12"]),
    ]
    for k, v1, v2, v3 in joint_specs:
        r, _ = _roac_all(plan, books, v1, v2, v3)
        ad, _, _, _ = _admit_slate(plan, books, r)
        named_variants[k] = dict(roac=r, admitted=list(ad), matches_golden=(ad == admitted_gold))

    # Full Cartesian check across all S1 x S2 x S3 variants (exact priority ORDER AND set!)
    cart_total = 0
    cart_flips = 0
    cart_min_gap = 1e9
    for v1 in s1["variants"].values():
        for v2 in s2["variants"].values():
            for v3 in s3["variants"].values():
                r, _ = _roac_all(plan, books, v1, v2, v3)
                ad, ord_b, _, _ = _admit_slate(plan, books, r)
                gap = r[ord_b[2]] - r[ord_b[3]]
                if gap < cart_min_gap:
                    cart_min_gap = gap
                cart_total += 1
                if ad != admitted_gold:
                    cart_flips += 1

    # 6 +/-5% single-step perturbations
    pert_flips = 0
    pert_summary = {}
    for nm, s1m, s2m, s3m in [
        ("S1_plus5", 1.05, 1.0, 1.0), ("S1_minus5", 0.95, 1.0, 1.0),
        ("S2_plus5", 1.0, 1.05, 1.0), ("S2_minus5", 1.0, 0.95, 1.0),
        ("S3_plus5", 1.0, 1.0, 1.05), ("S3_minus5", 1.0, 1.0, 0.95),
    ]:
        r, _ = _roac_all(
            plan, books,
            {b: s1["gold"][b] * s1m for b in books},
            {b: s2["gold"][b] * s2m for b in books},
            {b: s3["gold"][b] * s3m for b in books},
        )
        ad, _, _, _ = _admit_slate(plan, books, r)
        ok = (set(ad) == set(admitted_gold))
        if not ok:
            pert_flips += 1
        pert_summary[nm] = dict(admitted=list(ad), matches_golden=ok)

    # Shortcuts & lattice
    def _route(c1, c2, c3):
        r, _ = _roac_all(plan, books, c1, c2, c3)
        ad, _, _, _ = _admit_slate(plan, books, r)
        return dict(roac=r, admitted=list(ad), matches_golden=(set(ad) == set(admitted_gold)))

    def _bl(a, b_d, w):
        return {k: w * a[k] + (1.0 - w) * b_d[k] for k in books}

    routes = dict(
        golden=_route(s1["gold"], s2["gold"], s3["gold"]),
        direct=_route(s1["direct"], s2["direct"], s3["direct"]),
        rigorous=_route(s1["rigorous"], s2["rigorous"], s3["rigorous"]),
        inc_cl_only=_route(s1["inc_cl"], s2["gold"], s3["gold"]),
        rigorous_inc=_route(s1["inc_cl"], s2["rigorous"], s3["rigorous"]),
        drop_S1=_route(s1["rigorous"], s2["gold"], s3["gold"]),
        drop_S2=_route(s1["gold"], s2["rigorous"], s3["gold"]),
        drop_S3=_route(s1["gold"], s2["gold"], s3["rigorous"]),
        drop_S1_S2=_route(s1["rigorous"], s2["rigorous"], s3["gold"]),
        drop_S1_S3=_route(s1["rigorous"], s2["gold"], s3["rigorous"]),
        drop_S2_S3=_route(s1["gold"], s2["rigorous"], s3["rigorous"]),
        ofs_S1=_route(s1["ofs"], s2["gold"], s3["gold"]),
        ofs_S2=_route(s1["gold"], s2["ofs"], s3["gold"]),
        ofs_S3=_route(s1["gold"], s2["gold"], s3["ofs"]),
        over_S1=_route(s1["over"], s2["gold"], s3["gold"]),
        over_S2=_route(s1["gold"], s2["over"], s3["gold"]),
        over_S3=_route(s1["gold"], s2["gold"], s3["over"]),
        cutoff=_route(s1["cutoff"], s2["cutoff"], s3["cutoff"]),
        generous=_route(s1["over"], s2["over"], s3["over"]),
        hedge20=_route(_bl(s1["gold"], s1["rigorous"], 0.20), _bl(s2["gold"], s2["rigorous"], 0.20), _bl(s3["gold"], s3["rigorous"], 0.20)),
        hedge40=_route(_bl(s1["gold"], s1["rigorous"], 0.40), _bl(s2["gold"], s2["rigorous"], 0.40), _bl(s3["gold"], s3["rigorous"], 0.40)),
    )

    # Bands (3% floor around golden, spanning all named variants)
    def _bands(v_dict, g_dict):
        out = {}
        for b in books:
            vals = [vd[b] for vd in v_dict.values()]
            out[b] = dict(
                golden=g_dict[b],
                low=min(min(vals), g_dict[b] * 0.97),
                high=max(max(vals), g_dict[b] * 1.03),
            )
        return out

    bands = dict(
        s1=_bands(s1["variants"], s1["gold"]),
        s2=_bands(s2["variants"], s2["gold"]),
        s3=_bands(s3["variants"], s3["gold"]),
        roac={
            b: dict(
                golden=roac_gold[b],
                low=min(nv["roac"][b] for nv in named_variants.values()),
                high=max(nv["roac"][b] for nv in named_variants.values()),
            )
            for b in books
        },
    )

    # Composite falsification ratios
    f_comp = {
        k: (s1["f1"][k] / s1["f1"]["golden"] + s2["f2"][k] / s2["f2"]["golden"] + s3["f3"][k] / s3["f3"]["golden"]) / 3.0
        for k in ("golden", "rigorous", "direct", "ofs", "cutoff", "over")
    }

    return dict(
        books=books, plan=plan, controls=data["controls"],
        s1=s1, s2=s2, s3=s3,
        roac_gold=roac_gold, margin_gold=margin_gold,
        admitted_gold=list(admitted_gold), rank_order=rank_order,
        capital_deployed_m=cap_dep, capital_headroom_m=cap_head,
        named_variants=named_variants,
        cartesian=dict(total=cart_total, flips=cart_flips, min_rank3_rank4_gap_pp=cart_min_gap),
        perturbations=dict(flips=pert_flips, cases=pert_summary),
        routes=routes, bands=bands,
        falsification=dict(f1=s1["f1"], f2=s2["f2"], f3=s3["f3"], composite=f_comp),
        s1_cells_summary={
            f"{b}_{ay}_{d}": {k: round(v, 4) if isinstance(v, float) else v for k, v in rec.items()}
            for (b, ay, d), rec in data["s1_cells"].items()
        },
    )


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = run_blind_analysis(tdir)
    print("Admitted:", res["admitted_gold"], "Deployed:", res["capital_deployed_m"], "Headroom:", res["capital_headroom_m"])
    print("Rank order:")
    for rk, b in enumerate(res["rank_order"], 1):
        print(f"  #{rk} {b:10s}: RoAC={res['roac_gold'][b]:+6.2f}% Margin={res['margin_gold'][b]:+6.2f}M S1={res['s1']['gold'][b]:7.2f} S2={res['s2']['gold'][b]:7.1f} S3={res['s3']['gold'][b]:7.2f}")
    print("Named variants:", len(res["named_variants"]), "Cartesian:", res["cartesian"], "Perturbations flips:", res["perturbations"]["flips"])
    print("Falsification composite:", {k: round(v, 2) for k, v in res["falsification"]["composite"].items()})
    for rn in ("direct", "rigorous", "inc_cl_only", "drop_S1", "drop_S2", "drop_S3", "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3", "cutoff", "generous", "hedge20"):
        print(f"  route {rn:14s}: admitted={res['routes'][rn]['admitted']} match={res['routes'][rn]['matches_golden']}")
