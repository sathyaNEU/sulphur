#!/usr/bin/env python3
"""Independent bundle-only verifier for ag_task13 v4.

Reads ONLY target.zip, golden.zip, and submission.md (no core.py imports!),
runs the shipped staging ETL from target.zip, independently recomputes all
graded Step 1-3 figures, six-tier Newsvendor valuations, and Review 2's
combined row-level S1 + direct log-link MWh S3 robustness check, and
cross-checks every deliverable in golden.zip and submission.md.
"""
import csv
import json
import math
import os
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
        for must_have in ("6,800", "1,150", "4.6", "0.145", "8,760", "DRY_RUN_ABORT", "T025", "T125", "T150"):
            assert must_have in pdf_text, f"Missing {must_have} in schedule PDF"
        for must_not in (
            "anchoring", "prior shift", "errors-in-variables", "endogeneity", "instrumental",
            "2SLS", "Wu-Hausman", "cross-bank", "bilinear", "sibling", "w_highP", "&amp;", "&",
        ):
            assert must_not.lower() not in pdf_text.lower(), f"Leak or banned token {must_not!r} in schedule PDF"

        # 2) Run shipped ETL on unzipped target
        r_etl = subprocess.run(
            [sys.executable, os.path.join(t_dir, "bow_valley_scada_historian_etl.py"),
             "--input-dir", t_dir, "--output-dir", s_dir, "--verify-staging"],
            capture_output=True, text=True,
        )
        assert r_etl.returncode == 0, f"Unzipped ETL failed:\n{r_etl.stdout}\n{r_etl.stderr}"

        # 3) Independently recompute Step 1, Step 2, Step 3, and V(K) from staged CSVs + 2028 files
        comm = list(csv.DictReader(open(os.path.join(s_dir, "staged_commissioning_tests.csv"), encoding="utf-8")))
        assert len(comm) == 6720
        mod_p = {}
        row_dv_c, row_db_c = [], []
        bank_dv = {"Bank_A": {}, "Bank_B": {}}
        bank_c_pmu = {}
        for r in comm:
            nom = float(r["nominal_mw"])
            ver = float(r["verified_mw"])
            if r["bank_id"] == "Bank_C":
                pmu = float(r["pmu_audit_mw"])
                mod_p.setdefault(r["module_id"], []).append((ver - nom, pmu - nom))
                row_dv_c.append(ver - nom)
                row_db_c.append(pmu - nom)
                bank_c_pmu.setdefault(r["module_id"], []).append(pmu)
            else:
                bank_dv[r["bank_id"]].setdefault(r["module_id"], []).append(ver - nom)
        mdv = np.array([np.mean([x[0] for x in v]) for v in mod_p.values()])
        mdb = np.array([np.mean([x[1] for x in v]) for v in mod_p.values()])
        k_hat = float(np.dot(mdb, mdv) / np.dot(mdb, mdb))
        rdv, rdb = np.array(row_dv_c), np.array(row_db_c)
        k_row = float(np.dot(rdb, rdv) / np.dot(rdb, rdb))
        nom_mod = float(comm[0]["nominal_mw"])
        ba = float(sum(nom_mod + float(np.mean(v)) / k_hat for v in bank_dv["Bank_A"].values()))
        bb = float(sum(nom_mod + float(np.mean(v)) / k_hat for v in bank_dv["Bank_B"].values()))
        bc = float(sum(float(np.mean(v)) for v in bank_c_pmu.values()))
        ceff = ba + bb + bc
        ceff_row = (
            float(sum(nom_mod + float(np.mean(v)) / k_row for v in bank_dv["Bank_A"].values()))
            + float(sum(nom_mod + float(np.mean(v)) / k_row for v in bank_dv["Bank_B"].values()))
            + bc
        )

        tranches = ("Low_Wind", "Moderate_Wind", "High_Wind")
        tr_map = {t: i for i, t in enumerate(tranches)}
        tr_h = np.zeros(26280, dtype=int)
        lz_h = np.zeros(26280, dtype=float)
        sc_h = np.zeros(26280, dtype=float)
        pf_h = np.zeros(26280, dtype=float)
        h_aeso = list(csv.DictReader(open(os.path.join(s_dir, "staged_aeso_clearing.csv"), encoding="utf-8")))
        assert len(h_aeso) == 26280
        for r in h_aeso:
            hi = int(r["hour_index"])
            tr_h[hi] = tr_map[r["wind_tranche"]]
            lz_h[hi] = float(r["load_index_z"])
            sc_h[hi] = float(r["competing_ffr_supply_mw"])
            pf_h[hi] = float(r["ffr_clearing_cad_mwh"])

        z_tot = np.zeros(26280, dtype=float)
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

        bank_map = {"Bank_A": 0, "Bank_B": 1, "Bank_C": 2}
        loads = np.zeros((26280, 3), dtype=float)
        bd_rows = list(csv.DictReader(open(os.path.join(s_dir, "staged_bank_dispatch.csv"), encoding="utf-8")))
        assert len(bd_rows) == 78840
        for r in bd_rows:
            loads[int(r["hour_index"]), bank_map[r["bank_id"]]] = float(r["bank_load_mw"])

        trips_mat = np.zeros((26280, 3), dtype=int)
        trips_mwh = np.zeros((26280, 3), dtype=float)
        sevs = []
        for r in csv.DictReader(open(os.path.join(s_dir, "staged_dcs_trips.csv"), encoding="utf-8")):
            hi, bi = int(r["hour_index"]), bank_map[r["bank_id"]]
            cmwh = float(r["curtailment_mwh"])
            trips_mat[hi, bi] += 1
            trips_mwh[hi, bi] += cmwh
            sevs.append(cmwh)
        d_mwh = float(np.mean(sevs))
        l_other = np.sum(loads, axis=1, keepdims=True) - loads
        li_flat, lo_flat = loads.reshape(-1), l_other.reshape(-1)
        y_rate_1k = trips_mat.reshape(-1).astype(float) * 1000.0
        bj = np.linalg.lstsq(np.column_stack([np.ones_like(li_flat), li_flat, li_flat * lo_flat]), y_rate_1k, rcond=None)[0]
        lam0, b_own, b_cross = float(bj[0]), float(bj[1]), float(bj[2])

        # Independent Review 2 direct log-link MWh fit on (log L_i, log L_-i)
        X_pl = np.column_stack([np.ones_like(li_flat), np.log(li_flat), np.log(lo_flat)])
        y_mwh = trips_mwh.reshape(-1)
        b0 = np.array([math.log(max(float(np.mean(y_mwh)), 1e-6)), 0.0, 0.0])

        def _pl_obj(b):
            eta = np.clip(X_pl @ b, -20.0, 12.0)
            mu = np.exp(eta)
            return float(np.sum(mu - y_mwh * eta)), X_pl.T @ (mu - y_mwh)

        b_plm = minimize(_pl_obj, b0, jac=True, method="BFGS").x

        wb_env = openpyxl.load_workbook(os.path.join(t_dir, "plant_dispatch_envelope_2028.xlsx"), data_only=False)
        tiers_mw = {}
        for row in wb_env["Bid_Tier_Schedule_2028"].iter_rows(min_row=2, values_only=True):
            if row[0]:
                tiers_mw[row[0]] = float(row[1])
        assert set(tiers_mw.keys()) == {"T025", "T050", "T075", "T100", "T125", "T150"}

        vals, vals_r2 = {}, {}
        etrip, etrip_plm = {}, {}
        for t, k in tiers_mw.items():
            li, lo = k / 3.0, 2.0 * k / 3.0
            etrip[t] = 3.0 * 8.760 * max(0.0, lam0 + b_own * li + b_cross * li * lo) * d_mwh
            etrip_plm[t] = 3.0 * 8760.0 * float(np.exp(b_plm[0] + b_plm[1] * math.log(li) + b_plm[2] * math.log(lo)))
            for c_use, e_use, dst in ((ceff, etrip[t], vals), (ceff_row, etrip_plm[t], vals_r2)):
                z = (k - c_use) / 4.6
                short_mw = 4.6 * (math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi) + z * 0.5 * (1 + math.erf(z / math.sqrt(2))))
                dst[t] = k * r_net / 1000.0 - (6800.0 / 1e6) * (1150.0 * short_mw + 0.145 * e_use)

        best = max(vals, key=lambda t: vals[t])
        best_r2 = max(vals_r2, key=lambda t: vals_r2[t])
        assert best == "T100", f"Independent verify expected T100, got {best}"
        assert best_r2 == "T100" and (vals_r2["T100"] - vals_r2["T125"]) >= 10.0, f"Review 2 combined route failed: {best_r2} ({vals_r2['T100']-vals_r2['T125']:.2f}M)"

        # Independent SF7 shared-bus Poisson log-link check (active + T/100 + other_active indicators)
        act_m = (loads > 10.0).astype(int)
        oa_m = np.sum(act_m, axis=1, keepdims=True) - act_m
        act_f = act_m.reshape(-1).astype(float)
        oa_f = oa_m.reshape(-1)
        lt_f = np.repeat(np.sum(loads, axis=1), 3)
        y_cnt = trips_mat.reshape(-1).astype(float)
        sev_act = float(np.sum(y_mwh[act_f == 1.0]) / np.sum(y_cnt[act_f == 1.0]))
        sev_stb = float(np.sum(y_mwh[act_f == 0.0]) / np.sum(y_cnt[act_f == 0.0]))
        X_sb = np.column_stack([np.ones_like(li_flat), act_f, lt_f / 100.0, (oa_f == 1).astype(float), (oa_f == 2).astype(float)])
        b_sb0 = np.array([math.log(max(float(np.mean(y_cnt)), 1e-6)), 0.0, 0.0, 0.0, 0.0])

        def _sb_obj(b):
            eta = np.clip(X_sb @ b, -20.0, 12.0)
            mu = np.exp(eta)
            return float(np.sum(mu - y_cnt * eta)), X_sb.T @ (mu - y_cnt)

        b_sb = minimize(_sb_obj, b_sb0, jac=True, method="BFGS").x
        etrip_sb = {}
        vals_sb = {}
        for t, k in tiers_mw.items():
            a_t = 1.0 if (k / 3.0) > 10.0 else 0.0
            o2 = 1.0 if a_t == 1.0 else 0.0
            sev = sev_act if a_t == 1.0 else sev_stb
            etrip_sb[t] = 3.0 * 8760.0 * float(np.exp(b_sb[0] + b_sb[1] * a_t + b_sb[2] * (k / 100.0) + b_sb[4] * o2)) * sev
            z = (k - ceff) / 4.6
            short_mw = 4.6 * (math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi) + z * 0.5 * (1 + math.erf(z / math.sqrt(2))))
            vals_sb[t] = k * r_net / 1000.0 - (6800.0 / 1e6) * (1150.0 * short_mw + 0.145 * etrip_sb[t])
        assert max(vals_sb, key=lambda t: vals_sb[t]) == "T100", f"SF7 shared-bus Poisson flipped: {vals_sb}"

        # 4) Cross-check golden JSON and golden pipeline output
        g_bid = json.load(open(os.path.join(g_dir, "bow_valley_2028_ffr_bid.json"), encoding="utf-8"))
        assert g_bid["recommended_tier"] == best
        assert abs(g_bid["fast_ramp_headroom_mw"]["Facility_Ceff_mw"] - ceff) < 0.02
        assert abs(g_bid["clearing_margin_2028"]["R_net_cad_k_mw_yr"] - r_net) < 0.15
        assert abs(g_bid["curtailment_risk_envelope"]["simultaneous_exposure_125mw_mwh_yr"] - etrip["T125"]) < 5.0
        assert abs(g_bid["expected_net_annual_value_cad_m"] - vals["T100"]) < 0.02
        b_e075 = g_bid["curtailment_risk_envelope"]["bands"]["E_trip_075_mwh_yr"]
        b_e100 = g_bid["curtailment_risk_envelope"]["bands"]["E_trip_100_mwh_yr"]
        b_e125 = g_bid["curtailment_risk_envelope"]["bands"]["E_trip_125_mwh_yr"]
        assert b_e075[0] <= etrip_sb["T075"] <= b_e075[1], f"SF7 shared-bus T075 {etrip_sb['T075']} outside {b_e075}"
        assert b_e100[0] <= etrip_sb["T100"] <= b_e100[1], f"SF7 shared-bus T100 {etrip_sb['T100']} outside {b_e100}"
        assert b_e125[0] <= etrip_sb["T125"] <= b_e125[1], f"SF7 shared-bus T125 {etrip_sb['T125']} outside {b_e125}"

        out_gp = os.path.join(td, "gp_out.json")
        r_gp = subprocess.run(
            [sys.executable, os.path.join(g_dir, "bow_valley_2028_ffr_pipeline.py"),
             "--target-dir", t_dir, "--output-json", out_gp],
            capture_output=True, text=True,
        )
        assert r_gp.returncode == 0, f"Unzipped golden pipeline failed:\n{r_gp.stderr}"
        gp_json = json.load(open(out_gp, encoding="utf-8"))
        assert gp_json["recommended_tier"] == "T100"

        # 5) Cross-check submission.md contains exact recomputed headline numbers
        sub_txt = open(sub_md, encoding="utf-8").read()
        for tok in ("T100", f"{ceff:.2f}", f"{abs(beta_iv):.4f}", f"{r_net:,.1f}", f"{etrip['T075']:,.0f}", f"{etrip['T100']:,.0f}", f"{etrip['T125']:,.0f}", f"{vals['T100']:.2f}"):
            assert tok in sub_txt, f"Expected {tok} in submission.md"

    print(
        f"INDEPENDENT VERIFY PASS: T100 (CAD {vals['T100']:.2f}M), "
        f"C_eff={ceff:.2f} MW (row={ceff_row:.2f}), R_net={r_net:,.1f} CAD k/MW-yr, "
        f"E075={etrip['T075']:,.0f}, E100={etrip['T100']:,.0f}, E125={etrip['T125']:,.0f} MWh/yr | "
        f"Review2 row+PL_MWh={best_r2} (+CAD {vals_r2['T100']-vals_r2['T125']:.2f}M)"
    )


if __name__ == "__main__":
    verify()
