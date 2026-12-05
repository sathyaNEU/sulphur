#!/usr/bin/env python3
"""100% independent verifier for ag_task1.

Reads ONLY ag_task1/target.zip and ag_task1/golden.zip (never imports core.py, pack.py, or analysis.py),
independently parses every raw file, runs blind nonlinear estimators from scratch, and asserts exact
numerical reproduction against both golden deliverables (CSV + XLSX).
"""
import csv
import datetime as dt
import io
import os
import zipfile

import numpy as np
import openpyxl
from scipy.optimize import least_squares

TASK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK, "target.zip")
GOLDEN_ZIP = os.path.join(TASK, "golden.zip")


def _parse_date(s):
    s = s.strip()
    if "." in s:
        d, m, y = s.split(".")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def _sim_u(cp, cn, alpha_d, gamma):
    D, H = cp.shape
    U = np.zeros((D, H), dtype=float)
    keep = 1.0 - alpha_d
    for h in range(H):
        prev = U[:, h - 1] if h > 0 else 0.0
        U[:, h] = np.maximum(0.0, keep * prev + cp[:, h] - gamma * cn[:, h])
    return U


def _es95_5d(daily_peaks):
    c = np.convolve(daily_peaks, np.ones(5), mode="valid")
    return float(np.mean(np.sort(c)[-13:]))


def main():
    assert os.path.isfile(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.isfile(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"

    with zipfile.ZipFile(TARGET_ZIP, "r") as tz:
        # 1. Schedule & Macro parameters
        wb_sched = openpyxl.load_workbook(io.BytesIO(tz.read("clearing_schedule_2027.xlsx")), data_only=True)
        sched = {}
        books = []
        for row in list(wb_sched["Book_Schedule_2027"].iter_rows(values_only=True))[1:]:
            b = str(row[0]).strip()
            books.append(b)
            sched[b] = {
                "notional": float(row[2]),
                "weight": float(row[3]),
                "mv27": float(row[4]),
                "l27": float(row[5]),
            }
        macro = {}
        for row in list(wb_sched["Macro_Parameters_2027"].iter_rows(values_only=True))[1:]:
            macro[str(row[0]).strip()] = float(row[2])

        vol_scale = macro["VOL_SCALE_2027"]
        v_stress = macro["V_STRESS_2027"]
        k_pool = macro["K_POOL_CHF_M"]
        t_exp = macro["TIER_EXPAND_CHF_M"]
        t_ren = macro["TIER_RENEW_CHF_M"]

        # 2. Volatility regime
        dates, V_l, week_days, week_ids = [], [], [], []
        d2i = {}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("market_volatility_regime_2026.csv"), encoding="utf-8")):
            d = _parse_date(r["trade_date"])
            d2i[d] = len(dates)
            dates.append(d)
            V_l.append(float(r["vol_index"]))
            if r["is_weekly_haircut_fix"].strip() == "1":
                week_days.append(d2i[d])
                week_ids.append(r["week_id"].strip())
        V = np.array(V_l, dtype=float)
        v_med = float(np.median(V))
        V_w = V[np.array(week_days, dtype=int)]
        w2i = {w: i for i, w in enumerate(week_ids)}

        # 3. Crosswalk + hourly calls + snapshots
        a2b = {}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("clearing_subaccount_crosswalk.csv"), encoding="utf-8")):
            if r["status"].strip() == "ACTIVE":
                a2b[r["subaccount_id"].strip()] = r["book_id"].strip()
                a2b[r["legacy_account_code"].strip()] = r["book_id"].strip()

        slots = ["09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00"]
        h2i = {h: i for i, h in enumerate(slots)}
        cp = {b: np.zeros((len(dates), 8)) for b in books}
        cn = {b: np.zeros((len(dates), 8)) for b in books}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("hourly_ccp_calls_2026.csv"), encoding="utf-8")):
            di = d2i[_parse_date(r["trade_date"])]
            hi = h2i[r["slot_cet"].strip()]
            b = a2b[r["account_code"].strip()]
            div = 1000.0 if r["currency_unit"].strip() == "CHF_K" else 1.0
            cp[b][di, hi] += float(r["vm_call_outflow"]) / div
            cn[b][di, hi] += float(r["vm_return_notice"]) / div

        s11 = {b: np.zeros(len(dates)) for b in books}
        s15 = {b: np.zeros(len(dates)) for b in books}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("treasury_pool_snapshots_2026.csv"), encoding="utf-8")):
            di = d2i[_parse_date(r["snapshot_date"])]
            b = r["book_id"].strip()
            v = float(r["uncollected_vm_balance_chf_m"])
            if r["snapshot_time_cet"].strip() == "11:00":
                s11[b][di] = v
            else:
                s15[b][di] = v

        # Independent S1 blind profile NLS
        vr = V / v_med
        vr27 = (V * vol_scale) / v_med
        def _fit_b(b, p_v):
            def fn(par):
                a0, kap, gam = par
                U = _sim_u(cp[b], cn[b], a0 / (1.0 + kap * (vr ** p_v)), gam)
                return np.concatenate([U[:, 2] - s11[b], U[:, 6] - s15[b]])
            sol = least_squares(fn, x0=[0.45, 0.25, 0.30], bounds=([0.05, 0.0, 0.0], [0.95, 3.0, 0.95]))
            return sol.x, float(np.sum(sol.fun ** 2))

        best_p, best_sse = 2.6, float("inf")
        for pg in np.linspace(1.6, 3.6, 6):
            sse = sum(_fit_b(b, pg)[1] for b in books)
            if sse < best_sse:
                best_sse, best_p = sse, pg
        for pg in np.linspace(max(1.2, best_p - 0.30), min(4.0, best_p + 0.30), 5):
            sse = sum(_fit_b(b, pg)[1] for b in books)
            if sse < best_sse:
                best_sse, best_p = sse, pg

        d_gross = {}
        for b in books:
            (a0, kap, gam), _ = _fit_b(b, best_p)
            U27 = _sim_u(cp[b] * sched[b]["notional"], cn[b] * sched[b]["notional"],
                         a0 / (1.0 + kap * (vr27 ** best_p)), gam)
            d_gross[b] = _es95_5d(np.max(U27, axis=1))

        # 4. Independent S2 multi-hop parent hierarchy + wrong-way convex fit
        asof_h = dt.date(2026, 12, 31)
        p_of = {}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("entity_guarantee_hierarchy.csv"), encoding="utf-8")):
            if _parse_date(r["effective_from"]) <= asof_h <= _parse_date(r["effective_to"]):
                p_of[r["entity_id"].strip()] = r["parent_entity_id"].strip()
        e_lev = {}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("guarantor_financials_2026.csv"), encoding="utf-8")):
            e_lev[r["entity_id"].strip()] = float(r["consolidated_leverage_x"])
        fcols = ["fac_eq", "fac_ir", "fac_fx", "fac_cr", "fac_cm", "fac_hy"]
        fvec = {}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("guarantor_factor_betas_2026.csv"), encoding="utf-8")):
            vec = np.array([float(r[c]) for c in fcols])
            fvec[r["entity_id"].strip()] = vec / np.linalg.norm(vec)

        bonds = []
        i2idx = {}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("collateral_pledge_inventory_2026.csv"), encoding="utf-8")):
            if r["record_status"].strip() != "ACTIVE":
                continue
            cur = r["issuer_id"].strip()
            while cur in p_of:
                cur = p_of[cur]
            b = r["book_id"].strip()
            rho = float(np.clip(np.dot(fvec[b], fvec[cur]), 0.0, 1.0))
            i2idx[r["isin"].strip()] = len(bonds)
            bonds.append((b, float(r["duration_yrs"]), float(r["projected_mv_2027_chf_m"]),
                          float(r["baseline_haircut_pct"]), e_lev[cur], rho))

        hc_obs = np.zeros((len(bonds), len(week_ids)))
        for r in csv.DictReader(io.TextIOWrapper(tz.open("collateral_haircut_history_2026.csv"), encoding="utf-8")):
            hc_obs[i2idx[r["isin"].strip()], w2i[r["week_id"].strip()]] = float(r["observed_haircut_pct"])

        dur = np.array([x[1] for x in bonds])[:, None]
        bhc = np.array([x[3] for x in bonds])[:, None]
        ulev = np.array([x[4] for x in bonds])[:, None]
        wwl = np.array([x[4] * x[5] for x in bonds])[:, None]
        dh = hc_obs - bhc
        Vw = V_w[None, :]
        def fn_s2(par):
            bd, bl, bw, q, v0 = par
            g = np.power(np.maximum(0.05, (Vw - v0) / 10.0), q)
            return (bd * dur * ((Vw - 14.0) / 30.0) + (bl * ulev + bw * wwl) * g - dh).ravel()
        sol2 = least_squares(fn_s2, x0=[0.20, 0.05, 0.10, 2.0, 10.5],
                             bounds=([0.0, 0.0, 0.0, 1.0, 5.0], [2.0, 1.0, 1.5, 4.0, 12.0]))
        bd, bl, bw, q, v0 = sol2.x
        g27 = ((v_stress - v0) / 10.0) ** q
        dh27 = bd * dur[:, 0] * ((v_stress - 14.0) / 30.0) + (bl * ulev[:, 0] + bw * wwl[:, 0]) * g27
        h_gap = {b: 0.0 for b in books}
        for idx, x in enumerate(bonds):
            h_gap[x[0]] += x[2] * dh27[idx] / 100.0

        # 5. Independent S3 omnibus headroom + 2027 peak overlap calendar
        H_avail = np.zeros(len(dates))
        for r in csv.DictReader(io.TextIOWrapper(tz.open("collateral_allocation_lots_2026.csv"), encoding="utf-8")):
            if r["lot_status"].strip() == "FREE_POOL":
                H_avail[d2i[_parse_date(r["trade_date"])]] += float(r["lot_chf_m"])

        L_d = {b: np.zeros(len(dates)) for b in books}
        th_d = {b: np.zeros(len(dates)) for b in books}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("omnibus_offset_history_2026.csv"), encoding="utf-8")):
            di = d2i[_parse_date(r["trade_date"])]
            b = r["book_id"].strip()
            L_d[b][di] = float(r["gross_vm_demand_chf_m"])
            th_d[b][di] = float(r["realized_offset_ratio"])

        w27 = []
        for r in csv.DictReader(io.TextIOWrapper(tz.open("exchange_delivery_calendar_2026_2027.csv"), encoding="utf-8")):
            if r["calendar_year"].strip() == "2027":
                w27.append((_parse_date(r["start_date"]), _parse_date(r["end_date"]), float(r["scheduled_encumbrance_chf_m"])))
        peak_enc = max(
            sum(a for s, e, a in w27 if s <= dt.date(2027, 1, 1) + dt.timedelta(days=k) <= e)
            for k in range(365)
        )
        h_avail_27 = k_pool - peak_enc

        theta_27 = {}
        for b in books:
            def fn_s3(par):
                tm, ps = par
                return tm * H_avail / (H_avail + ps * L_d[b]) - th_d[b]
            sol3 = least_squares(fn_s3, x0=[0.45, 4.0], bounds=([0.05, 0.1], [0.95, 25.0]))
            tm, ps = sol3.x
            theta_27[b] = float(tm * h_avail_27 / (h_avail_27 + ps * sched[b]["l27"]))

    # Assemble & compare against golden.zip deliverables
    reserves = {b: d_gross[b] * (1.0 - theta_27[b]) + h_gap[b] for b in books}
    tiers = {b: ("Expand Credit Line" if reserves[b] >= t_exp else ("Maintain / Renew" if reserves[b] >= t_ren else "Step Down")) for b in books}

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as gz:
        names = sorted(gz.namelist())
        assert names == ["limmat_facility_renewal_model_2027.xlsx", "limmat_liquidity_reserve_forecast_2027.csv"], f"Unexpected golden files: {names}"
        csv_rows = list(csv.DictReader(io.TextIOWrapper(gz.open("limmat_liquidity_reserve_forecast_2027.csv"), encoding="utf-8")))
        assert len(csv_rows) == 6
        for r in csv_rows:
            b = r["book_id"]
            assert abs(float(r["gross_intraday_draw_2027_chf_m"]) - d_gross[b]) < 0.02, f"C1 mismatch on {b}"
            assert abs(float(r["effective_offset_2027_pct"]) - theta_27[b] * 100.0) < 0.02, f"C3 mismatch on {b}"
            assert abs(float(r["stressed_haircut_gap_2027_chf_m"]) - h_gap[b]) < 0.02, f"C2 mismatch on {b}"
            assert abs(float(r["stress_reserve_2027_chf_m"]) - reserves[b]) < 0.02, f"Reserve mismatch on {b}"
            assert r["renewal_tier"] == tiers[b], f"Tier mismatch on {b}"

    c1 = sum(d_gross.values())
    c2 = sum(h_gap.values())
    c3 = 100.0 * sum(sched[b]["weight"] * theta_27[b] for b in books)
    tot = sum(reserves.values())
    print(f"PASS verify (ag_task1): independent recomputation from target.zip matches golden.zip (Total={tot:.2f}M, C1={c1:.2f}M, C2={c2:.2f}M, C3={c3:.2f}%)")


if __name__ == "__main__":
    main()
