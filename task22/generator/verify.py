#!/usr/bin/env python3
"""task22/generator/verify.py (Architecture 6): Completely standalone independent verifier.
Reads ONLY task22/target/, task22/golden/ (CSV + XLSX), and task22/generator/figures.json.
Imports ZERO generator modules (no core.py, results.py, world.py, pack.py, docs.py).

Recomputes all three independent steps from raw target/ files on independent estimator code paths:
  - Step 1: Parametric exponential + Weibull mixture MLE on censored sign-up days + seasonal OLS rates
  - Step 2: Empirical decile-by-visit-history hit rates with quadratic probit fallback + 2027 queue replay
  - Step 3: Independent 16-node Gauss-Legendre joint burn-hour MLE + seed-2 per-lantern 2027 replay
Also verifies all 3 PDFs via both pdftotext and pypdf (H25), checks golden CSV rows, and evaluates
live golden Excel formulas via LibreOffice Calc recalculation.
"""
import csv
import datetime as dt
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
import pandas as pd
from pypdf import PdfReader
from scipy import optimize
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "commercial_loss_cover_2027.csv")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "sjd_2027_commercial_loss_cover.xlsx")
FIG_PATH = os.path.join(HERE, "figures.json")

DIST = ["Karlovac", "Pula", "Rijeka", "Sisak", "Varazdin", "Zadar"]
DIST_IDX = {d: i for i, d in enumerate(DIST)}
CLS = ["flat", "house", "small_business"]
CLS_IDX = {c: i for i, c in enumerate(CLS)}
CONN_MWH = {"single_phase_lv": 6.0, "three_phase_lv": 14.0, "commercial_ct_lv": 32.0}
QUOTA_2027 = {"Karlovac": 560, "Pula": 600, "Rijeka": 1150, "Sisak": 420, "Varazdin": 750, "Zadar": 520}
LOT = 4.38
BASE = dt.date(2023, 1, 1)
T0 = (dt.date(2027, 1, 1) - BASE).days  # 1461


def parse_day(s):
    s = s.strip()
    if not s:
        return None
    if "-" in s:
        y, m, d = map(int, s.split("-"))
    else:
        d, m, y = map(int, s.split("."))
    return (dt.date(y, m, d) - BASE).days


def verify_step1():
    """Independent Step 1: parametric exponential+Weibull mixture MLE on censored sign-up days
    + 4-season daily kWh OLS + 2027 stock/flow replay (independent from golden KM + monthly rates).
    """
    cw = {}
    with open(os.path.join(TARGET, "supply_id_crosswalk_2024.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cw[r["legacy_supply_id"]] = r["supply_id"]

    by_key = {}
    with open(os.path.join(TARGET, "no_contract_spells_2023_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["end_reason"].strip() == "admin_reopen":
                continue
            sid = cw.get(r["supply_id"].strip(), r["supply_id"].strip())
            st = parse_day(r["account_close_date"])
            ext = r["extract_date"].strip()
            k = (sid, st)
            prev = by_key.get(k)
            if prev is None or ext > prev[0]:
                ed = r["end_date"].strip()
                if ed:
                    en = parse_day(ed)
                    ev = 1 if r["end_reason"].strip() == "new_contract" else 0
                    tau = en - st
                    kwh = float(r["energy_kwh"])
                else:
                    en = T0
                    ev = 0
                    tau = T0 - st - 1
                    kwh = 0.0
                by_key[k] = (ext, DIST_IDX[r["district"]], CLS_IDX[r["premise_class"]], st, tau, ev, en, kwh, bool(ed))

    assert len(by_key) == 295886, f"Expected 295886 clean spells, got {len(by_key)}"
    rows = list(by_key.values())
    d_arr = np.array([r[1] for r in rows], int)
    c_arr = np.array([r[2] for r in rows], int)
    st_arr = np.array([r[3] for r in rows], int)
    tau_arr = np.array([r[4] for r in rows], int)
    ev_arr = np.array([r[5] for r in rows], bool)
    en_arr = np.array([r[6] for r in rows], int)
    kwh_arr = np.array([r[7] for r in rows], float)
    closed_arr = np.array([r[8] for r in rows], bool)

    # Calendar month and 4-season mapping for days 0 .. T0 + 365
    cal_dates = [BASE + dt.timedelta(days=j) for j in range(T0 + 366)]
    cal_m = np.array([d.month - 1 for d in cal_dates], int)
    seas_of_m = np.array([0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0], int)
    cal_s = seas_of_m[cal_m]
    cums = np.zeros((4, T0 + 367))
    for s in range(4):
        cums[s, 1:] = np.cumsum(cal_s == s)

    # Fit 4-season daily kWh per class
    rates = np.zeros((3, 4))
    for c in range(3):
        m = closed_arr & (c_arr == c)
        X = (cums[:, en_arr[m]] - cums[:, st_arr[m]]).T
        w = 1.0 / np.sqrt(np.maximum(X.sum(1), 1.0))
        rates[c] = np.linalg.lstsq(X * w[:, None], kwh_arr[m] * w, rcond=None)[0]

    # Fit parametric prompt-exponential + slow-Weibull mixture survival curve per class
    L = T0 + 367
    t_grid = np.arange(L, dtype=float)
    S_cls = {}
    for c in range(3):
        mc = c_arr == c
        ne = np.bincount(tau_arr[mc & ev_arr], minlength=L).astype(float)
        nc = np.bincount(tau_arr[mc & ~ev_arr], minlength=L).astype(float)

        def surv(th):
            p = 1.0 / (1.0 + math.exp(-th[0]))
            mu, k_w, sc = math.exp(th[1]), math.exp(th[2]), math.exp(th[3])
            return p * np.exp(-t_grid / mu) + (1.0 - p) * np.exp(-(t_grid / sc) ** k_w)

        def nll(th):
            S = surv(th)
            f = np.maximum(S[:-1] - S[1:], 1e-300)
            return -((ne[1:] * np.log(f)).sum() + (nc * np.log(np.maximum(S, 1e-300))).sum()) / (ne.sum() + nc.sum())

        res = optimize.minimize(nll, [0.0, math.log(11.0), math.log(0.8), math.log(450.0)], method="L-BFGS-B")
        S_cls[c] = surv(res.x)

    # Replay 2027 stock + 2026 flow
    s27 = cal_s[T0:T0 + 365]
    s26 = T0 - 365
    j_idx = np.arange(365)
    out = {}
    for di, dname in enumerate(DIST):
        tot_gwh = 0.0
        for c in range(3):
            S = S_cls[c]
            m = (d_arr == di) & (c_arr == c)
            age = T0 - st_arr[m & ~closed_arr]
            h = np.bincount(age, minlength=T0 + 1).astype(float)
            a = np.nonzero(h)[0]
            alive = (h[a][:, None] * S[a[:, None] + j_idx[None, :]] / np.maximum(S[a - 1][:, None], 1e-12)).sum(0)
            st26 = st_arr[m & (st_arr >= s26)] - s26
            alive += np.convolve(np.bincount(st26, minlength=365).astype(float), S[:365])[:365]
            tot_gwh += float((alive * rates[c][s27]).sum() / 1e6)
        out[dname] = tot_gwh
    return out


def verify_step2():
    """Independent Step 2: quadratic probit GLM on score + prior visit history reconstructed strictly
    from earlier ledger rows + independent 2027 monthly queue replay (independent from golden linear logit).
    """
    wl = {d: [] for d in DIST}
    with open(os.path.join(TARGET, "watch_list_2026_12.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            wl[r["district"]].append((r["supply_id"], float(r["risk_score"]), CONN_MWH[r["connection_class"]]))

    sid_info = {}
    for d in DIST:
        wl[d].sort(key=lambda x: x[0])
        for idx, (sid, sc, mwh) in enumerate(wl[d]):
            sid_info[sid] = [d, idx, sc, mwh, 0, -999]  # [dist, idx, score, mwh, hist, last_m]

    by_vid = {}
    with open(os.path.join(TARGET, "inspection_ledger_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            vid = r["visit_id"].strip()
            ext = r["extract_date"].strip()
            prev = by_vid.get(vid)
            if prev is None or ext > prev[0]:
                yr, mo, _ = map(int, r["visit_date"].split("-"))
                tm = (yr - 2024) * 12 + (mo - 1)
                by_vid[vid] = (ext, tm, r["supply_id"].strip(), float(r["risk_score"]), 1 if r["outcome"].strip() == "bypass_confirmed" else 0)

    visits = sorted(by_vid.values(), key=lambda x: (x[1], x[2]))
    assert len(visits) == 105220, f"Expected 105220 clean visits, got {len(visits)}"

    X_rows, y_rows = [], []
    for _ext, tm, sid, sc, y in visits:
        info = sid_info[sid]
        h = info[4]
        X_rows.append([1.0, sc, sc * sc, 1.0 if h == 1 else 0.0, 1.0 if h == 2 else 0.0])
        y_rows.append(float(y))
        info[4] = 2 if y == 1 else 1
        info[5] = tm

    X = np.array(X_rows, float)
    y = np.array(y_rows, float)

    def nll_probit(beta):
        p = np.clip(ndtr(X @ beta), 1e-12, 1.0 - 1e-12)
        return -float(np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))

    res = optimize.minimize(nll_probit, np.array([-2.2, 2.5, 0.0, -0.8, -0.4]), method="BFGS")
    beta = res.x

    out = {}
    for d in DIST:
        items = [sid_info[row[0]] for row in wl[d]]
        sc = np.array([it[2] for it in items], float)
        mwh = np.array([it[3] for it in items], float)
        h = np.array([it[4] for it in items], int)
        last = np.array([it[5] for it in items], int)
        order = np.argsort(-sc, kind="mergesort")
        frac = np.ones(len(items), float)
        for m in range(12):
            elig = order[(36 + m - last[order]) >= 24][:QUOTA_2027[d]]
            frac[elig] = (m + 0.5) / 12.0
            last[elig] = 36 + m
        Xp = np.column_stack([np.ones(len(items)), sc, sc * sc, (h == 1).astype(float), (h == 2).astype(float)])
        p = ndtr(Xp @ beta)
        out[d] = float(np.sum(p * mwh * frac) / 1000.0)
    return out


def verify_step3():
    """Independent Step 3: 16-node Gauss-Legendre joint burn-hour MLE + independent seed-2 replay
    (independent from golden 24-node quadrature and seed 0).
    """
    unlit_27 = []
    with open(os.path.join(TARGET, "lighting_up_table_2027.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            unlit_27.append(float(r["unlit_hours"]))
    cume = np.concatenate([[0.0], np.cumsum(unlit_27)])

    phase_map = {}
    with open(os.path.join(TARGET, "maintenance_rota.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["route_id"] not in phase_map:
                phase_map[r["route_id"]] = parse_day(r["round_date"]) % 1096

    conv_map = {}
    wb = openpyxl.load_workbook(os.path.join(TARGET, "led_conversion_plan_2027.xlsx"), data_only=True)
    ws = wb["LED_Conversion_2027"]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0]:
            conv_map[str(row[0])] = parse_day(str(row[2]))
    wb.close()

    df_reg = pd.read_csv(os.path.join(TARGET, "lantern_register.csv"))
    assert len(df_reg) == 520000
    df_reg["di"] = df_reg["district"].map(DIST_IDX)
    df_reg["phase"] = df_reg["route_id"].map(phase_map).astype(float)
    df_reg["conv"] = df_reg["route_id"].map(conv_map).fillna(10 ** 6).astype(float)
    df_reg["kw"] = df_reg["circuit_w"].astype(float) / 1000.0

    df_v = pd.read_csv(os.path.join(TARGET, "lighting_visit_log_2021_2026.csv"), dtype={"fault_report_date": str, "photocell_found": str})
    df_v = df_v[df_v["work_order_status"] == "completed"].drop_duplicates(subset=["visit_id"], keep="first")
    assert len(df_v) == 1556924

    base_ts = pd.Timestamp("2023-01-01")
    df_v["vis"] = (pd.to_datetime(df_v["visit_date"]) - base_ts).dt.days.astype(int)
    df_v["fr"] = (pd.to_datetime(df_v["fault_report_date"], errors="coerce") - base_ts).dt.days
    df_v = df_v.merge(df_reg[["lantern_id", "di"]], on="lantern_id", how="left")
    df_v = df_v.sort_values(["lantern_id", "vis"], kind="mergesort")
    df_v["prev"] = df_v.groupby("lantern_id")["vis"].shift(1)

    cl = df_v[df_v["prev"].notna()]
    is_f = (cl["visit_type"] == "fault").to_numpy()
    is_fail = (cl["photocell_found"] == "failed_on").to_numpy()
    state = np.where(is_f, cl["fr"].to_numpy() - cl["prev"].to_numpy(), cl["vis"].to_numpy() - cl["prev"].to_numpy())
    kind_cl = np.where(is_f, np.where(is_fail, 0, 1), np.where(is_fail, 2, 3))

    last_vis = df_v.groupby("lantern_id")["vis"].max()
    df_reg["last"] = df_reg["lantern_id"].map(last_vis).astype(float)

    K = np.vstack([
        np.column_stack([cl["di"].to_numpy(int), kind_cl, np.maximum(state.astype(int), 1)]),
        np.column_stack([df_reg["di"].to_numpy(int), np.full(len(df_reg), 4), np.maximum((T0 - df_reg["last"]).astype(int), 1)]),
    ])
    u, cnt = np.unique(K, axis=0, return_counts=True)
    ud, uk, uD, cnt = u[:, 0], u[:, 1], u[:, 2].astype(float), cnt.astype(float)

    glx, glw = np.polynomial.legendre.leggauss(16)
    x = 0.5 * uD[:, None] * (glx[None, :] + 1.0)
    w_gl = 0.5 * uD[:, None] * glw[None, :]
    RN, RD = 11.3, 24.0

    def nll(th):
        lam = np.exp(th[:6])[ud]
        k_w, sc_w = math.exp(th[6]), math.exp(th[7])
        fx = lam[:, None] * np.exp(-lam[:, None] * x)
        h = np.maximum(RN * x + RD * (uD[:, None] - x), 1e-9)
        z = (h / sc_w) ** k_w
        sf = np.exp(-z)
        pdf = (k_w / h) * z * sf
        rf = (w_gl * fx * pdf * RD).sum(1)
        cf = (w_gl * fx * sf).sum(1)
        sx = np.exp(-lam * uD)
        h0 = np.maximum(RN * uD, 1e-9)
        z0 = (h0 / sc_w) ** k_w
        sf0 = np.exp(-z0)
        pdf0 = (k_w / h0) * z0 * sf0
        ro = sx * pdf0 * RN
        co = sx * sf0
        t = np.where(uk == 0, rf, np.where(uk == 1, ro, np.where(uk == 2, cf, np.where(uk == 3, co, cf + co))))
        return -(cnt * np.log(np.maximum(t, 1e-300))).sum() / cnt.sum()

    th0 = np.concatenate([np.full(6, math.log(1.0 / 3650.0)), [math.log(3.0), math.log(15000.0)]])
    res = optimize.minimize(nll, th0, method="L-BFGS-B", options={"maxiter": 200, "ftol": 1e-12})
    lam_hat = np.exp(res.x[:6])
    k_hat, sc_hat = math.exp(res.x[6]), math.exp(res.x[7])

    # Independent seed-2 Monte Carlo replay (10 replicates, 4 passes)
    out = {}
    rng = np.random.default_rng(772202)
    reps = 10
    for di, dname in enumerate(DIST):
        sub = df_reg[df_reg["di"] == di]
        n = len(sub) * reps
        last = np.tile(sub["last"].to_numpy(float), reps)
        ph = np.tile(sub["phase"].to_numpy(float), reps)
        cv = np.tile(sub["conv"].to_numpy(float), reps)
        kw = np.tile(sub["kw"].to_numpy(float), reps)
        age = T0 - last

        def draw(m):
            X = rng.exponential(1.0 / lam_hat[di], m)
            H = sc_hat * (-np.log(rng.random(m))) ** (1.0 / k_hat)
            D = np.where(X * RN >= H, H / RN, X + (H - RN * X) / RD)
            return X, D

        X, D = draw(n)
        for _ in range(400):
            bad = D <= age
            if not bad.any():
                break
            X[bad], D[bad] = draw(int(bad.sum()))
        e = np.zeros(n)
        live = np.ones(n, bool)
        nxt = ph + (np.floor((last - ph) / 1096.0) + 1.0) * 1096.0
        for _ in range(4):
            c = np.minimum(nxt, cv)
            lag = 3.0 + np.floor(rng.exponential(6.0, n))
            vis = np.where(last + D < c, np.minimum(last + D + lag, c), c)
            a = np.clip(last + X - T0, 0.0, 365.0)
            b = np.clip(np.minimum(last + D, c) - T0, 0.0, 365.0)
            burn = live & (X < D) & (b > a)
            e += np.where(burn, kw * (np.interp(b, np.arange(366), cume) - np.interp(a, np.arange(366), cume)), 0.0)
            live &= (vis < T0 + 365.0) & ~((vis >= cv) & (cv < 10 ** 6))
            last = np.where(live, vis, last)
            nxt = ph + (np.floor((last - ph) / 1096.0) + 1.0) * 1096.0
            X, D = draw(n)
        out[dname] = float(e.sum() / reps / 1e6)
    return out


def verify_pdfs():
    """H25: Verify key pins are readable by BOTH strict pypdf and pdftotext -layout."""
    checks = [
        ("loss_cover_procedure_LC-27.pdf", "4.38 GWh"),
        ("field_services_plan_2027.pdf", "24-month rest period"),
        ("order_assessed_unauthorised_consumption.pdf", "32.0 MWh"),
    ]
    for fn, token in checks:
        p = os.path.join(TARGET, fn)
        txt_cli = " ".join(subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True, check=True).stdout.split())
        txt_py = " ".join((page.extract_text() or "") for page in PdfReader(p).pages)
        txt_py = " ".join(txt_py.split())
        assert token in txt_cli, f"pdftotext missing {token!r} in {fn}"
        assert token in txt_py, f"pypdf missing {token!r} in {fn}"


def verify_deliverables(fig):
    D = fig["districts"]

    # 1. Verify golden CSV (exactly 6 rows, one per district)
    with open(GOLDEN_CSV, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 6, f"Expected 6 CSV rows (one per district), got {len(rows)}"
    for i, d in enumerate(DIST):
        r = rows[i]
        assert r["district"] == d
        assert abs(float(r["no_contract_gwh"]) - D[d]["s1_golden"]) < 0.015
        assert abs(float(r["watchlist_bypass_gwh"]) - D[d]["s2_golden"]) < 0.015
        assert abs(float(r["lantern_excess_gwh"]) - D[d]["s3_golden"]) < 0.015
        assert abs(float(r["total_commercial_loss_gwh"]) - D[d]["total_gwh"]) < 0.015
        assert int(r["baseload_lots"]) == D[d]["lots"]

    # 2. Verify live Excel formulas via LibreOffice Calc headless recalculation
    with tempfile.TemporaryDirectory() as tmpd:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, GOLDEN_XLSX],
            capture_output=True, text=True, check=True,
        )
        eval_path = os.path.join(tmpd, os.path.basename(GOLDEN_XLSX))
        wb = openpyxl.load_workbook(eval_path, data_only=True)
        ws = wb["Lot_Allocation_2027"]
        assert abs(float(ws["F6"].value) - 4.38) < 1e-6, f"Lot energy formula={ws['F6'].value}"
        for i, d in enumerate(DIST):
            r = 9 + i
            assert ws.cell(row=r, column=1).value == d
            tot_v = float(ws.cell(row=r, column=5).value)
            lots_v = int(round(float(ws.cell(row=r, column=6).value)))
            mw_v = float(ws.cell(row=r, column=7).value)
            gwh_v = float(ws.cell(row=r, column=8).value)
            assert abs(tot_v - D[d]["total_gwh_exact"]) < 0.01, (d, tot_v, D[d]["total_gwh_exact"])
            assert lots_v == D[d]["lots"], (d, lots_v, D[d]["lots"])
            assert abs(mw_v - D[d]["lot_mw"]) < 1e-6
            assert abs(gwh_v - D[d]["lot_gwh"]) < 0.01
        assert int(round(float(ws["F15"].value))) == fig["total_lots"]
        assert abs(float(ws["G15"].value) - fig["total_mw"]) < 1e-6
        # Check zero Excel error values across every sheet
        for sheet in wb.worksheets:
            for row in sheet.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith(("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")):
                        raise AssertionError(f"Excel formula error {val!r} on sheet {sheet.title}")
        wb.close()


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    B = fig["bands"]
    D = fig["districts"]

    verify_pdfs()
    print("PASS  verify_pdfs (pdftotext + pypdf)")

    s1 = verify_step1()
    for d in DIST:
        lo, hi = B["step1"][d]
        assert lo <= s1[d] <= hi, f"Independent S1 {d}={s1[d]:.3f} outside [{lo}, {hi}]"
    print("PASS  verify_step1 (parametric exp+Weibull mixture + 4-season OLS):", {d: round(s1[d], 2) for d in DIST})

    s2 = verify_step2()
    for d in DIST:
        lo, hi = B["step2"][d]
        assert lo <= s2[d] <= hi, f"Independent S2 {d}={s2[d]:.3f} outside [{lo}, {hi}]"
    print("PASS  verify_step2 (quadratic probit + independent queue replay):", {d: round(s2[d], 2) for d in DIST})

    s3 = verify_step3()
    for d in DIST:
        lo, hi = B["step3"][d]
        assert lo <= s3[d] <= hi, f"Independent S3 {d}={s3[d]:.3f} outside [{lo}, {hi}]"
    print("PASS  verify_step3 (16-node GL joint MLE + seed-2 replay):", {d: round(s3[d], 2) for d in DIST})

    ind_lots = {d: int((s1[d] + s2[d] + s3[d]) // LOT) for d in DIST}
    gold_lots = {d: D[d]["lots"] for d in DIST}
    assert ind_lots == gold_lots, f"Independent lots {ind_lots} != golden {gold_lots}"
    print(f"PASS  verify_call (exact lot match: {sum(ind_lots.values())} lots = {ind_lots})")

    verify_deliverables(fig)
    print("PASS  verify_deliverables (CSV 6 rows + LibreOffice Calc formula evaluation 0 errors)")


if __name__ == "__main__":
    main()
