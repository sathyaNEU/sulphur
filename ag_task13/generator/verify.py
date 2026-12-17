#!/usr/bin/env python3
"""Independent bundle-only verifier for ag_task13 v5.

Reads ONLY target.zip, golden.zip, and submission.md (zero core.py or analysis.py imports),
runs the shipped staging ETL from target.zip, independently recomputes all graded Step 1
(multi-lag VAR(1) SOBI), Step 2 (HVDC intertie 2SLS), Step 3 (Ljung 1974 4-mode closed-loop
Gaussian FIML), and six-tier Schedule BV-FFR-2028 Newsvendor valuations, and cross-checks
every deliverable in golden.zip and submission.md.
"""
import csv
import json
import math
import os
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def _solve_ljung_4mode_fiml(x_res: np.ndarray, y_res: np.ndarray, mode_ids: np.ndarray):
    """Independent 7-parameter Ljung (1974) closed-loop Gaussian FIML over 4 governor modes."""
    n_modes = 4
    s_emp, n_m = [], []
    for m in range(n_modes):
        idx = mode_ids == m
        nm = int(np.sum(idx))
        xm, ym = x_res[idx], y_res[idx]
        s_emp.append(np.array([
            [float(np.dot(xm, xm)) / nm, float(np.dot(xm, ym)) / nm],
            [float(np.dot(xm, ym)) / nm, float(np.dot(ym, ym)) / nm],
        ]))
        n_m.append(nm)

    def _nll(theta):
        beta = theta[0]
        se2 = math.exp(theta[1])
        sn2 = math.exp(theta[2])
        ks = theta[3:]
        val = 0.0
        for m in range(n_modes):
            km = ks[m]
            d = 1.0 + beta * km
            if abs(d) < 1e-6:
                return 1e12
            s11 = (sn2 + km * km * se2) / (d * d)
            s22 = (beta * beta * sn2 + se2) / (d * d)
            s12 = (beta * sn2 - km * se2) / (d * d)
            det = se2 * sn2 / (d * d)
            if det <= 1e-18:
                return 1e12
            inv_s = np.array([[s22, -s12], [-s12, s11]]) / det
            val += 0.5 * n_m[m] * (math.log(det) + float(np.trace(inv_s @ s_emp[m])))
        return val

    best_res = None
    for b0 in (6.0, 10.0, 14.0):
        x0 = np.array([b0, math.log(1.8), math.log(0.18), 0.02, 0.08, 0.16, 0.25])
        r1 = minimize(_nll, x0, method="Nelder-Mead", options={"maxiter": 8000, "xatol": 1e-9, "fatol": 1e-9})
        r2 = minimize(_nll, r1.x, method="BFGS", options={"gtol": 1e-8, "maxiter": 2000})
        cand = r2 if r2.fun <= r1.fun else r1
        if best_res is None or cand.fun < best_res.fun:
            best_res = cand

    nll_sat = sum(0.5 * n_m[m] * (math.log(float(np.linalg.det(s_emp[m]))) + 2.0) for m in range(n_modes))
    lrt_oid = max(0.0, 2.0 * (float(best_res.fun) - nll_sat))
    return float(best_res.x[0]), lrt_oid


def verify():
    t_zip = os.path.join(TASK_DIR, "target.zip")
    g_zip = os.path.join(TASK_DIR, "golden.zip")
    sub_md = os.path.join(TASK_DIR, "submission.md")
    assert os.path.isfile(t_zip) and os.path.isfile(g_zip) and os.path.isfile(sub_md)

    with tempfile.TemporaryDirectory() as td:
        t_dir = os.path.join(td, "target")
        g_dir = os.path.join(td, "golden")
        s_dir = os.path.join(td, "staged")
        with zipfile.ZipFile(t_zip) as zf:
            zf.extractall(t_dir)
        with zipfile.ZipFile(g_zip) as zf:
            zf.extractall(g_dir)

        # 1) Verify PDF readable, clean of ampersands, and states commercial parameters without leaks
        pdf_text = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(t_dir, "schedule_bv_ffr_2028.pdf")).pages)
        for must_have in ("6,800", "1,150", "4.6", "0.145", "8,760", "DRY_RUN_ABORT", "T025", "T100", "T125", "T150"):
            assert must_have in pdf_text, f"Missing {must_have} in schedule PDF"
        for must_not in (
            "SOBI", "AR(1)", "unmixing", "eigenvector", "endogeneity", "instrumental",
            "2SLS", "Wu-Hausman", "Ljung", "FIML", "Rigobon", "gain-switching",
            "closed-loop", "&amp;", "&",
        ):
            assert must_not.lower() not in pdf_text.lower(), f"Leak or banned token {must_not!r} in schedule PDF"

        # 2) Run shipped ETL on unzipped target
        r_etl = subprocess.run(
            [sys.executable, os.path.join(t_dir, "bow_valley_scada_historian_etl.py"),
             "--input-dir", t_dir, "--output-dir", s_dir, "--verify-staging"],
            capture_output=True, text=True,
        )
        assert r_etl.returncode == 0, f"Unzipped ETL failed:\n{r_etl.stdout}\n{r_etl.stderr}"

        # 3) Independently recompute Step 1 (multi-lag VAR(1) SOBI)
        n_hrs = 26280
        banks = ("Bank_A", "Bank_B", "Bank_C")
        p_net = {b: np.zeros(n_hrs, dtype=float) for b in banks}
        h_cool = {b: np.zeros(n_hrs, dtype=float) for b in banks}
        bpm = list(csv.DictReader(open(os.path.join(s_dir, "staged_bank_power_metering.csv"), encoding="utf-8")))
        assert len(bpm) == 78840
        for r in bpm:
            p_net[r["bank_id"]][int(r["hour_index"])] = float(r["net_export_mw"])

        zero_h = []
        n_op = 0
        with open(os.path.join(t_dir, "cooling_manifold_telemetry_2025_2027.jsonl"), "r", encoding="utf-8") as fh:
            for line in fh:
                rec = json.loads(line)
                if rec["record_type"] == "OPERATING":
                    h_cool[rec["bank_id"]][int(rec["hour_index"])] = float(rec["heat_rejection_mwth"])
                    n_op += 1
                elif rec["record_type"] == "ZERO_LOAD_CHECK":
                    zero_h.append(float(rec["heat_rejection_mwth"]))
        assert n_op == 78840 and len(zero_h) == 36
        assert abs(float(np.mean(zero_h))) < 0.05, f"Cold-standby offset too large: {np.mean(zero_h)}"

        bank_sffr = {}
        for b in banks:
            X = np.column_stack([p_net[b], h_cool[b]])
            Xc = X - np.mean(X, axis=0, keepdims=True)
            R0 = (Xc.T @ Xc) / len(Xc)
            R1 = (Xc[1:].T @ Xc[:-1]) / (len(Xc) - 1)
            _, vecs = np.linalg.eig(R1 @ np.linalg.inv(R0))
            vecs = np.real(vecs)
            slopes = [float(vecs[1, i] / vecs[0, i]) for i in range(2)]
            pos_s = [s for s in slopes if s > 0.0]
            neg_s = [s for s in slopes if s < 0.0]
            assert len(pos_s) == 1 and len(neg_s) == 1, f"Expected opposite-signed eigenvectors for {b}: {slopes}"
            k1 = pos_s[0]
            k2 = -neg_s[0]
            bank_sffr[b] = float((k2 * np.mean(p_net[b]) + np.mean(h_cool[b])) / (k1 + k2))
        ceff = sum(bank_sffr.values())

        # 4) Independently recompute Step 2 (HVDC intertie 2SLS)
        tranches = ("Low_Wind", "Moderate_Wind", "High_Wind")
        tr_map = {t: i for i, t in enumerate(tranches)}
        tr_h = np.zeros(n_hrs, dtype=int)
        lz_h = np.zeros(n_hrs, dtype=float)
        sc_h = np.zeros(n_hrs, dtype=float)
        pf_h = np.zeros(n_hrs, dtype=float)
        h_aeso = list(csv.DictReader(open(os.path.join(s_dir, "staged_aeso_clearing.csv"), encoding="utf-8")))
        assert len(h_aeso) == n_hrs
        for r in h_aeso:
            hi = int(r["hour_index"])
            tr_h[hi] = tr_map[r["wind_tranche"]]
            lz_h[hi] = float(r["load_index_z"])
            sc_h[hi] = float(r["competing_ffr_supply_mw"])
            pf_h[hi] = float(r["ffr_clearing_cad_mwh"])

        z_tot = np.zeros(n_hrs, dtype=float)
        for r in csv.DictReader(open(os.path.join(t_dir, "aeso_intertie_maintenance_2025_2027.csv"), encoding="utf-8")):
            z_tot[int(r["start_hour_idx"]):int(r["end_hour_idx"])] += float(r["planned_derate_mw"])

        W_h = np.column_stack([
            item for ti in range(3)
            for item in ((tr_h == ti).astype(float), (tr_h == ti).astype(float) * lz_h)
        ])
        X1 = np.column_stack([W_h, z_tot])
        s_hat = X1 @ np.linalg.lstsq(X1, sc_h, rcond=None)[0]
        b2 = np.linalg.lstsq(np.column_stack([s_hat, W_h]), pf_h, rcond=None)[0]
        beta_iv, gamma_iv = float(b2[0]), b2[1:]

        tr_28 = np.zeros(8760, dtype=int)
        lz_28 = np.zeros(8760, dtype=float)
        sc_28 = np.zeros(8760, dtype=float)
        p_aeso = list(csv.DictReader(open(os.path.join(t_dir, "aeso_2028_wind_reserve_outlook.csv"), encoding="utf-8")))
        assert len(p_aeso) == 8760
        for r in p_aeso:
            hi = int(r["contract_hour_idx"])
            tr_28[hi] = tr_map[r["wind_tranche"]]
            lz_28[hi] = float(r["load_index_z"])
            sc_28[hi] = float(r["projected_competing_ffr_supply_mw"])
        W_28 = np.column_stack([
            item for ti in range(3)
            for item in ((tr_28 == ti).astype(float), (tr_28 == ti).astype(float) * lz_28)
        ])
        pred_28 = np.clip(beta_iv * sc_28 + W_28 @ gamma_iv, 4.0, 520.0)
        r_net = float(np.mean(pred_28) * 8.760)

        # 5) Independently recompute Step 3 (Ljung 1974 4-mode closed-loop Gaussian FIML)
        curt_mwh = np.zeros(n_hrs, dtype=float)
        curt_rows = list(csv.DictReader(open(os.path.join(s_dir, "staged_dcs_curtailment.csv"), encoding="utf-8")))
        assert len(curt_rows) == n_hrs
        for r in curt_rows:
            curt_mwh[int(r["hour_index"])] = float(r["curtailment_mwh"])
        assert float(np.min(curt_mwh)) >= 0.05

        load_mw = np.zeros(n_hrs, dtype=float)
        grid_thd = np.zeros(n_hrs, dtype=float)
        pd_rows = list(csv.DictReader(open(os.path.join(s_dir, "staged_plant_dispatch.csv"), encoding="utf-8")))
        assert len(pd_rows) == n_hrs
        for r in pd_rows:
            hi = int(r["hour_index"])
            load_mw[hi] = float(r["plant_dispatch_mw"])
            grid_thd[hi] = float(r["grid_thd_pct"])

        mode_map = {"G1_SOFT": 0, "G2_STANDARD": 1, "G3_FIRM": 2, "G4_TIGHT": 3}
        mode_ids = np.full(n_hrs, -1, dtype=int)
        conn = sqlite3.connect(os.path.join(t_dir, "ems_governor_modes.db"))
        try:
            for mcode, st_h, en_h in conn.execute("SELECT mode_code, start_hour, end_hour FROM governor_schedule_blocks"):
                mode_ids[int(st_h):int(en_h)] = mode_map[mcode]
        finally:
            conn.close()
        assert int(np.sum(mode_ids < 0)) == 0

        x_sc = load_mw / 100.0
        w_c = grid_thd - float(np.mean(grid_thd))
        x_res = np.zeros(n_hrs, dtype=float)
        y_res = np.zeros(n_hrs, dtype=float)
        for m in range(4):
            idx = mode_ids == m
            Xm = np.column_stack([np.ones(int(np.sum(idx))), w_c[idx]])
            x_res[idx] = x_sc[idx] - Xm @ np.linalg.lstsq(Xm, x_sc[idx], rcond=None)[0]
            y_res[idx] = curt_mwh[idx] - Xm @ np.linalg.lstsq(Xm, curt_mwh[idx], rcond=None)[0]

        beta_ol, lrt_oid = _solve_ljung_4mode_fiml(x_res, y_res, mode_ids)
        assert lrt_oid < 11.0, f"Ljung 4-mode overidentification LRT too large: {lrt_oid}"
        alpha_ol = float(np.mean(curt_mwh - beta_ol * x_sc))

        # 6) Evaluate Schedule BV-FFR-2028 Newsvendor curve across all 6 discrete tiers
        wb_env = openpyxl.load_workbook(os.path.join(t_dir, "plant_dispatch_envelope_2028.xlsx"), data_only=False)
        tiers_mw = {}
        for row in wb_env["Bid_Tier_Schedule_2028"].iter_rows(min_row=2, values_only=True):
            if row[0]:
                tiers_mw[row[0]] = float(row[1])
        assert set(tiers_mw.keys()) == {"T025", "T050", "T075", "T100", "T125", "T150"}

        vals, etrip = {}, {}
        for t, k in tiers_mw.items():
            etrip[t] = 8760.0 * (alpha_ol + beta_ol * (k / 100.0))
            z = (k - ceff) / 4.6
            short_mw = 4.6 * (math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi) + z * 0.5 * (1.0 + math.erf(z / math.sqrt(2.0))))
            vals[t] = k * r_net / 1000.0 - (6800.0 / 1e6) * (1150.0 * short_mw + 0.145 * etrip[t])

        best = max(vals, key=lambda t: vals[t])
        assert best == "T100", f"Independent verify expected T100, got {best}: {vals}"

        # 7) Cross-check golden JSON, golden workbook, and golden pipeline execution
        g_bid = json.load(open(os.path.join(g_dir, "bow_valley_2028_ffr_bid.json"), encoding="utf-8"))
        assert g_bid["recommended_tier"] == best
        assert abs(g_bid["fast_ramp_headroom_mw"]["Facility_Ceff_mw"] - ceff) < 0.03
        assert abs(g_bid["clearing_margin_2028"]["R_net_cad_k_mw_yr"] - r_net) < 0.15
        assert abs(g_bid["curtailment_risk_envelope"]["open_loop_exposure_025mw_mwh_yr"] - etrip["T025"]) < 2.0
        assert abs(g_bid["curtailment_risk_envelope"]["open_loop_exposure_100mw_mwh_yr"] - etrip["T100"]) < 2.0
        assert abs(g_bid["curtailment_risk_envelope"]["open_loop_exposure_125mw_mwh_yr"] - etrip["T125"]) < 2.0
        assert abs(g_bid["expected_net_annual_value_cad_m"] - vals["T100"]) < 0.02

        wb_g = openpyxl.load_workbook(os.path.join(g_dir, "bow_valley_2028_ffr_sizing.xlsx"), data_only=False)
        assert len(wb_g.sheetnames) == 6

        out_gp = os.path.join(td, "gp_out.json")
        r_gp = subprocess.run(
            [sys.executable, os.path.join(g_dir, "bow_valley_2028_ffr_pipeline.py"),
             "--target-dir", t_dir, "--output-json", out_gp],
            capture_output=True, text=True,
        )
        assert r_gp.returncode == 0, f"Unzipped golden pipeline failed:\n{r_gp.stderr}"
        gp_json = json.load(open(out_gp, encoding="utf-8"))
        assert gp_json["recommended_tier"] == "T100"
        assert gp_json["expected_net_annual_value_cad_m"] == g_bid["expected_net_annual_value_cad_m"]

        # 8) Cross-check submission.md contains exact verified headline numbers
        sub_txt = open(sub_md, encoding="utf-8").read()
        cre = g_bid["curtailment_risk_envelope"]
        for tok in (
            "T100",
            f"{bank_sffr['Bank_A']:.2f}",
            f"{bank_sffr['Bank_B']:.2f}",
            f"{bank_sffr['Bank_C']:.2f}",
            f"{ceff:.2f}",
            f"{abs(beta_iv):.4f}",
            f"{r_net:,.1f}",
            f"{cre['open_loop_exposure_025mw_mwh_yr']:,d}",
            f"{cre['open_loop_exposure_100mw_mwh_yr']:,d}",
            f"{cre['open_loop_exposure_125mw_mwh_yr']:,d}",
            f"{vals['T100']:.2f}",
        ):
            assert tok in sub_txt, f"Expected {tok} in submission.md"

    print(
        f"INDEPENDENT VERIFY PASS: T100 (CAD {vals['T100']:.2f}M), "
        f"C_eff={ceff:.2f} MW (A={bank_sffr['Bank_A']:.2f}, B={bank_sffr['Bank_B']:.2f}, C={bank_sffr['Bank_C']:.2f}), "
        f"R_net={r_net:,.1f} CAD k/MW-yr, "
        f"E025={etrip['T025']:,.0f}, E100={etrip['T100']:,.0f}, E125={etrip['T125']:,.0f} MWh/yr "
        f"(beta={beta_ol:.3f}, LRT_oid={lrt_oid:.2f})"
    )


if __name__ == "__main__":
    verify()
