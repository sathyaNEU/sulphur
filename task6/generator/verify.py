#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 13): Completely standalone independent verifier.
Reads ONLY task6/target/, task6/golden/ (JSON + XLSX), and task6/generator/figures.json.
Imports ZERO generator modules (no core.py, results.py, world.py, pack.py, docs.py).
Recomputes all three independent steps from raw target/ files on independent valid estimators:
  - Step 1: Per-terminal continuous-time piecewise-exponential cause-specific hazard MLE (6 x 12h intervals)
  - Step 2: Per-terminal agreement-grain per-shipper-class cubic OLS
  - Step 3: Per-terminal multivariate 3x3 Gamma GLM
Verifies Charter PDF literal pins via pdftotext, checks golden JSON rows, and evaluates golden
Excel formulas via LibreOffice Calc headless recalculation (0 formula errors).
"""
import csv
import datetime as dt
import json
import os
import subprocess
import tempfile

import numpy as np
import openpyxl
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN_JSON = os.path.join(TASK_DIR, "golden", "boreal_2027_wave1_schedule.json")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "boreal_2027_terminal_risk_model.xlsx")
FIG_PATH = os.path.join(HERE, "figures.json")

TERMINALS = ["VAN-01", "PRU-02", "CGY-03", "WPG-04", "TOR-05", "MTL-06", "HAL-07"]
CLASSES = ["EXPRESS_REEFER", "STANDARD_DOMESTIC", "HEAVY_BULK"]
WINDOWS = ["PEAK_DAY", "EVENING", "OVERNIGHT"]
START_DATE = dt.date(2024, 1, 1)


def _ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def read_crosswalk():
    legacy = {}
    with open(os.path.join(TARGET, "terminal_code_crosswalk.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["terminal_code"]
    return legacy


def read_approved_plan():
    wb = openpyxl.load_workbook(os.path.join(TARGET, "terminal_operating_plan_2027.xlsx"), data_only=True)
    ws = wb["APPROVED_2027"]
    hdr = [c.value for c in ws[1]]
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr, row))
        out[rec["terminal_code"]] = rec
    wb.close()
    return out


def verify_step1_pwe(legacy):
    """Independent Step 1: Continuous-time piecewise-exponential cause-specific MLE."""
    acts = {}
    with open(os.path.join(TARGET, "priority_lane_activations_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            acts[r["spell_id"]] = float(r["hours_since_discharge"])

    seen = set()
    by_t = {g: [] for g in TERMINALS}
    om = {"EXPRESS_CLEAR": 0, "RAIL_CUTOFF_MISS": 1, "EXTENDED_STORAGE": 2}
    with open(os.path.join(TARGET, "import_container_dwell_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sid = r["spell_id"]
            if sid in seen:
                continue
            seen.add(sid)
            g = legacy.get(r["terminal_code"], r["terminal_code"])
            by_t[g].append((
                float(r["dwell_hours"]),
                acts.get(sid, float("nan")),
                om[r["exit_outcome"]],
                float(r["penalty_cad"]),
                float(r["customs_risk_score"]),
                float(r["vessel_delay_hrs"]),
                1.0 if r["container_equipment"] == "REEFER" else 0.0,
                1.0 if r["operating_season"] == "WINTER" else 0.0,
            ))
    assert len(seen) == 42000

    knots = np.array([0.0, 12.0, 24.0, 36.0, 48.0, 60.0, 72.0])
    n_iv = len(knots) - 1
    out = {}
    for g in TERMINALS:
        arr = np.array(by_t[g], dtype=float)
        N = len(arr)
        dh = np.minimum(arr[:, 0], 72.0)
        ah = arr[:, 1]
        oc = arr[:, 2].astype(int)
        pen = arr[:, 3]
        w1 = (arr[:, 4] - np.mean(arr[:, 4])) / np.std(arr[:, 4])
        w2 = (arr[:, 5] - np.mean(arr[:, 5])) / np.std(arr[:, 5])
        w3, w4 = arr[:, 6], arr[:, 7]

        r_iv, r_ap, r_dt, r_ev, r_id = [], [], [], [], []
        for iv in range(n_iv):
            lo, hi = knots[iv], knots[iv + 1]
            m = dh > lo
            ii = np.flatnonzero(m)
            et = np.minimum(dh[ii], hi)
            at = ah[ii]
            has_sp = (~np.isnan(at)) & (at > lo) & (at < et)
            alr = (~np.isnan(at)) & (at <= lo)
            pre = (~has_sp) & (~alr)
            for mask_s, ap_v in ((pre, 0.0), (alr, 1.0)):
                if np.any(mask_s):
                    jj = ii[mask_s]
                    r_iv.append(np.full(len(jj), iv))
                    r_ap.append(np.full(len(jj), ap_v))
                    r_dt.append(et[mask_s] - lo)
                    r_ev.append(np.where((dh[jj] <= hi) & (oc[jj] < 2), oc[jj] + 1, 0))
                    r_id.append(jj)
            if np.any(has_sp):
                jj = ii[has_sp]
                r_iv.append(np.full(len(jj), iv)); r_ap.append(np.zeros(len(jj))); r_dt.append(at[has_sp] - lo); r_ev.append(np.zeros(len(jj), dtype=int)); r_id.append(jj)
                r_iv.append(np.full(len(jj), iv)); r_ap.append(np.ones(len(jj))); r_dt.append(et[has_sp] - at[has_sp]); r_ev.append(np.where((dh[jj] <= hi) & (oc[jj] < 2), oc[jj] + 1, 0)); r_id.append(jj)

        iv_v, ap_v, dt_v, ev_v, id_v = np.concatenate(r_iv), np.concatenate(r_ap), np.maximum(np.concatenate(r_dt), 1e-6), np.concatenate(r_ev), np.concatenate(r_id)
        Tmat = np.zeros((len(iv_v), n_iv))
        Tmat[np.arange(len(iv_v)), iv_v] = 1.0
        X = np.column_stack([Tmat, w1[id_v], w2[id_v], w3[id_v], w4[id_v], ap_v])
        log_dt = np.log(dt_v)

        def fit_p(tgt):
            y = (ev_v == tgt).astype(float)
            def fg(b):
                eta = np.clip(X @ b + log_dt, -15.0, 12.0)
                mu = np.exp(eta)
                return float(np.sum(mu - y * eta)) + 0.5e-4 * float(b @ b), X.T @ (mu - y) + 1e-4 * b
            return optimize.minimize(fg, np.zeros(X.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 90}).x

        bc, bk = fit_p(1), fit_p(2)
        Wp = np.column_stack([np.ones(N), w1, w2, w3, w4])
        bpc = _ols(Wp[oc == 1], pen[oc == 1])
        bpe = _ols(Wp[oc == 2], pen[oc == 2])
        Wh = Wp[:, 1:]
        S, Pc = np.ones(N), np.zeros(N)
        for iv in range(n_iv):
            dur = knots[iv + 1] - knots[iv]
            lc = np.exp(bc[iv] + Wh @ bc[n_iv:-1] + bc[-1]) * dur
            lk = np.exp(bk[iv] + Wh @ bk[n_iv:-1] + bk[-1]) * dur
            tot = lc + lk
            Pc += S * (1.0 - np.exp(-tot)) * (lk / np.maximum(tot, 1e-12))
            S *= np.exp(-tot)
        out[g] = float(np.mean(Pc * (Wp @ bpc) + S * (Wp @ bpe)))
    return out


def verify_step2_agr_cubic(legacy, plan):
    """Independent Step 2: Agreement-grain per-shipper-class cubic OLS."""
    agr = {}
    with open(os.path.join(TARGET, "shipper_service_agreements_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            agr[r["agreement_id"]] = (r["terminal_code"], r["shipper_class"], float(r["window_compression_pct"]))

    seen = set()
    by_agr = {}
    w1_all = {g: [] for g in TERMINALS}
    w2_all = {g: [] for g in TERMINALS}
    with open(os.path.join(TARGET, "yard_turnaround_events_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            tid = r["turnaround_id"]
            if tid in seen:
                continue
            seen.add(tid)
            g = legacy.get(r["terminal_code"], r["terminal_code"])
            aid = r["agreement_id"]
            t_c, u_p, y_v = float(r["air_celsius"]), float(r["yard_util_pct"]), float(r["rehandle_overrun_hrs_per_1k"])
            w1_all[g].append(t_c)
            w2_all[g].append(u_p)
            by_agr.setdefault(aid, []).append((t_c, u_p, y_v))
    assert len(seen) == 42000

    out = {}
    for g in TERMINALS:
        c27 = float(plan[g]["window_compression_2027_pct"]) / 10.0
        mix = [
            float(plan[g]["share_express_reefer_2027"]),
            float(plan[g]["share_standard_domestic_2027"]),
            float(plan[g]["share_heavy_bulk_2027"]),
        ]
        t_bar, u_bar = float(np.mean(w1_all[g])), float(np.mean(w2_all[g]))
        preds = []
        for cls_lbl in CLASSES:
            rows = []
            for aid, (ag_g, ag_c, comp) in agr.items():
                if ag_g == g and ag_c == cls_lbl:
                    arr = np.array(by_agr[aid], dtype=float)
                    rows.append((comp / 10.0, float(np.mean(arr[:, 0])), float(np.mean(arr[:, 1])), float(np.mean(arr[:, 2]))))
            A = np.array(rows, dtype=float)
            c = A[:, 0]
            X = np.column_stack([np.ones(len(c)), c, c ** 2, c ** 3, A[:, 1], A[:, 2]])
            b = _ols(X, A[:, 3])
            preds.append(float(b[0] + b[1] * c27 + b[2] * (c27 ** 2) + b[3] * (c27 ** 3) + b[4] * t_bar + b[5] * u_bar))
        out[g] = float(sum(mix[i] * preds[i] for i in range(3)))
    return out


def verify_step3_gamma(legacy, plan):
    """Independent Step 3: Multivariate 3x3 Gamma GLM."""
    wmap = {w: i for i, w in enumerate(WINDOWS)}
    n_days = 1096
    fees = {g: np.zeros((n_days, 3)) for g in TERMINALS}
    with open(os.path.join(TARGET, "gate_surcharge_tariffs_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            g = r["terminal_code"]
            wi = wmap[r["gate_window"]]
            d0 = (dt.date.fromisoformat(r["effective_from"]) - START_DATE).days
            d1 = (dt.date.fromisoformat(r["effective_to"]) - START_DATE).days
            fees[g][d0:d1 + 1, wi] = float(r["surcharge_cad_per_teu"])

    seen = set()
    vol = {g: np.zeros((n_days, 3)) for g in TERMINALS}
    rfi = {g: np.zeros(n_days) for g in TERMINALS}
    hol = {g: np.zeros(n_days) for g in TERMINALS}
    with open(os.path.join(TARGET, "terminal_gate_volumes_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            gid = r["gate_obs_id"]
            if gid in seen:
                continue
            seen.add(gid)
            g = legacy.get(r["terminal_code"], r["terminal_code"])
            di = (dt.date.fromisoformat(r["obs_date"]) - START_DATE).days
            wi = wmap[r["gate_window"]]
            vol[g][di, wi] = float(r["teu_volume"])
            rfi[g][di] = float(r["rail_freight_index"])
            hol[g][di] = 1.0 if r["holiday_status"] == "STAT_HOLIDAY" else 0.0
    assert len(seen) == 23016

    days = np.arange(n_days)
    sin_y = np.sin(2.0 * np.pi * days / 365.25)
    cos_y = np.cos(2.0 * np.pi * days / 365.25)
    out = {}
    for g in TERMINALS:
        lp = np.log(fees[g])
        W = np.column_stack([rfi[g], hol[g], sin_y, cos_y])
        Wm = np.mean(W, axis=0)
        X = np.column_stack([np.ones(n_days), lp, W])
        bf = np.array([float(plan[g]["base_fee_peak_day_cad"]), float(plan[g]["base_fee_evening_cad"]), float(plan[g]["base_fee_overnight_cad"])])
        pf = np.array([float(plan[g]["plan_fee_peak_day_2027_cad"]), float(plan[g]["plan_fee_evening_2027_cad"]), float(plan[g]["plan_fee_overnight_2027_cad"])])
        vb, vp = 0.0, 0.0
        for k in range(3):
            yk = vol[g][:, k]
            b0 = _ols(X, np.log(yk))
            def fg(th):
                eta = np.clip(X @ th, 0.5, 9.0)
                mu = np.exp(eta)
                return float(np.sum(yk / mu + eta)) + 0.5e-4 * float(th @ th), X.T @ (1.0 - yk / mu) + 1e-4 * th
            b = optimize.minimize(fg, b0, jac=True, method="L-BFGS-B", options={"maxiter": 100}).x
            vb += float(np.exp(b[0] + b[1:4] @ np.log(bf) + b[4:] @ Wm))
            vp += float(np.exp(b[0] + b[1:4] @ np.log(pf) + b[4:] @ Wm))
        out[g] = 1000.0 * (vb - vp) / vb
    return out


def verify_excel_formulas(fig):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, GOLDEN_XLSX],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc_path = os.path.join(td, os.path.basename(GOLDEN_XLSX))
        wb = openpyxl.load_workbook(recalc_path, data_only=True)
        errs = []
        for sname in wb.sheetnames:
            ws = wb[sname]
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith("#"):
                        errs.append((sname, val))
        assert not errs, f"Excel formula errors: {errs}"
        ws_dec = wb["00 Wave-1 Decision"]
        w1_from_xl = []
        for r in range(7, 14):
            tcode = ws_dec.cell(r, 2).value
            tot_v = float(ws_dec.cell(r, 8).value)
            wave = ws_dec.cell(r, 9).value
            exp_v = fig["terminals"][tcode]["total_exposure_cad_k"]
            assert abs(tot_v - exp_v) < 0.05, f"Excel formula mismatch on {tcode}: {tot_v} vs {exp_v}"
            if wave == "Wave 1 (2027)":
                w1_from_xl.append(tcode)
        assert w1_from_xl == fig["wave1_ordered"], f"Excel Wave-1 mismatch: {w1_from_xl} vs {fig['wave1_ordered']}"
        assert int(round(float(ws_dec["D15"].value))) == 108
        wb.close()


def main():
    fig = json.load(open(FIG_PATH, encoding="utf-8"))
    legacy = read_crosswalk()
    plan = read_approved_plan()

    # Verify Charter PDF literal pins
    pdf_txt = " ".join(subprocess.run(
        ["pdftotext", "-layout", os.path.join(TARGET, "BIF_OPS_2027_Charter.pdf"), "-"],
        capture_output=True, text=True, check=True,
    ).stdout.split())
    for tok in ("BIF-OPS-2027", "110 crew-weeks", "CAD 450", "CAD 250", "APPROVED_2027", "PRIORITY_LANE"):
        assert tok in pdf_txt, f"Missing Charter pin: {tok}"

    s1 = verify_step1_pwe(legacy)
    s2 = verify_step2_agr_cubic(legacy, plan)
    s3 = verify_step3_gamma(legacy, plan)

    B = fig["bands"]
    tots = {}
    for g in TERMINALS:
        lo1, hi1 = B["step1"][g]
        lo2, hi2 = B["step2"][g]
        lo3, hi3 = B["step3"][g]
        assert lo1 <= s1[g] <= hi1, f"Verify S1 out of band on {g}: {s1[g]:.2f} not in [{lo1},{hi1}]"
        assert lo2 <= s2[g] <= hi2, f"Verify S2 out of band on {g}: {s2[g]:.2f} not in [{lo2},{hi2}]"
        assert lo3 <= s3[g] <= hi3, f"Verify S3 out of band on {g}: {s3[g]:.2f} not in [{lo3},{hi3}]"
        tots[g] = 1.00 * s1[g] + 0.45 * s2[g] + 0.25 * s3[g]

    order = sorted(TERMINALS, key=lambda g: (-tots[g], g))
    w1, used = [], 0
    for g in order:
        cw = int(plan[g]["crew_weeks_required"])
        if used + cw <= 110:
            w1.append(g)
            used += cw
    assert w1 == fig["wave1_ordered"], f"Independent Wave-1 mismatch: {w1} vs {fig['wave1_ordered']}"

    gj = json.load(open(GOLDEN_JSON, encoding="utf-8"))
    assert gj["wave1_capacity_summary"]["wave1_terminals_ordered"] == w1
    verify_excel_formulas(fig)

    print("VERIFY PASS (standalone PWE-MLE + Agr-Cubic + 3x3 Gamma GLM + LibreOffice Calc 0 errors)")
    print(f"Independent Wave 1 ({used}/110 crew-weeks): {w1}")


if __name__ == "__main__":
    main()
