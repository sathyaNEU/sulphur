#!/usr/bin/env python3
"""Independent bundle-only verifier for ag_task13 v3.

Reads ONLY target.zip, golden.zip, and submission.md (no core.py imports!),
runs the shipped staging ETL from target.zip, independently recomputes all
graded Step 1-3 figures and six-tier Newsvendor valuations, and cross-checks
every deliverable in golden.zip and submission.md.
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
        for must_have in ("6,800", "1,150", "4.6", "0.145", "8,760", "DRY_RUN_ABORT"):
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
        bank_dv = {"Bank_A": {}, "Bank_B": {}}
        bank_c_pmu = {}
        for r in comm:
            nom = float(r["nominal_mw"])
            ver = float(r["verified_mw"])
            if r["bank_id"] == "Bank_C":
                pmu = float(r["pmu_audit_mw"])
                mod_p.setdefault(r["module_id"], []).append((ver - nom, pmu - nom))
                bank_c_pmu.setdefault(r["module_id"], []).append(pmu)
            else:
                bank_dv[r["bank_id"]].setdefault(r["module_id"], []).append(ver - nom)
        mdv = np.array([np.mean([x[0] for x in v]) for v in mod_p.values()])
        mdb = np.array([np.mean([x[1] for x in v]) for v in mod_p.values()])
        k_hat = float(np.dot(mdb, mdv) / np.dot(mdb, mdb))
        nom_mod = float(comm[0]["nominal_mw"])
        ba = float(sum(nom_mod + float(np.mean(v)) / k_hat for v in bank_dv["Bank_A"].values()))
        bb = float(sum(nom_mod + float(np.mean(v)) / k_hat for v in bank_dv["Bank_B"].values()))
        bc = float(sum(float(np.mean(v)) for v in bank_c_pmu.values()))
        ceff = ba + bb + bc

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
        sevs = []
        for r in csv.DictReader(open(os.path.join(s_dir, "staged_dcs_trips.csv"), encoding="utf-8")):
            trips_mat[int(r["hour_index"]), bank_map[r["bank_id"]]] += 1
            sevs.append(float(r["curtailment_mwh"]))
        d_mwh = float(np.mean(sevs))
        l_other = np.sum(loads, axis=1, keepdims=True) - loads
        li_flat, lo_flat = loads.reshape(-1), l_other.reshape(-1)
        y_rate_1k = trips_mat.reshape(-1).astype(float) * 1000.0
        bj = np.linalg.lstsq(np.column_stack([np.ones_like(li_flat), li_flat, li_flat * lo_flat]), y_rate_1k, rcond=None)[0]
        lam0, b_own, b_cross = float(bj[0]), float(bj[1]), float(bj[2])

        wb_env = openpyxl.load_workbook(os.path.join(t_dir, "plant_dispatch_envelope_2028.xlsx"), data_only=False)
        tiers_mw = {}
        for row in wb_env["Bid_Tier_Schedule_2028"].iter_rows(min_row=2, values_only=True):
            if row[0]:
                tiers_mw[row[0]] = float(row[1])

        vals = {}
        etrip = {}
        for t, k in tiers_mw.items():
            z = (k - ceff) / 4.6
            short_mw = 4.6 * (math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi) + z * 0.5 * (1 + math.erf(z / math.sqrt(2))))
            li, lo = k / 3.0, 2.0 * k / 3.0
            etrip[t] = 3.0 * 8.760 * max(0.0, lam0 + b_own * li + b_cross * li * lo) * d_mwh
            vals[t] = k * r_net / 1000.0 - (6800.0 / 1e6) * (1150.0 * short_mw + 0.145 * etrip[t])
        best = max(vals, key=lambda t: vals[t])
        assert best == "T100", f"Independent verify expected T100, got {best}"

        # 4) Cross-check golden JSON and golden pipeline output
        g_bid = json.load(open(os.path.join(g_dir, "bow_valley_2028_ffr_bid.json"), encoding="utf-8"))
        assert g_bid["recommended_tier"] == best
        assert abs(g_bid["fast_ramp_headroom_mw"]["Facility_Ceff_mw"] - ceff) < 0.02
        assert abs(g_bid["clearing_margin_2028"]["R_net_cad_k_mw_yr"] - r_net) < 0.15
        assert abs(g_bid["curtailment_risk_envelope"]["simultaneous_exposure_120mw_mwh_yr"] - etrip["T120"]) < 5.0
        assert abs(g_bid["expected_net_annual_value_cad_m"] - vals["T100"]) < 0.02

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
        for tok in ("T100", f"{ceff:.2f}", f"{abs(beta_iv):.4f}", f"{r_net:,.1f}", f"{etrip['T080']:,.0f}", f"{etrip['T100']:,.0f}", f"{etrip['T120']:,.0f}", f"{vals['T100']:.2f}"):
            assert tok in sub_txt, f"Expected {tok} in submission.md"

    print(
        f"INDEPENDENT VERIFY PASS: T100 (CAD {vals['T100']:.2f}M), "
        f"C_eff={ceff:.2f} MW, R_net={r_net:,.1f} CAD k/MW-yr, "
        f"E080={etrip['T080']:,.0f}, E100={etrip['T100']:,.0f}, E120={etrip['T120']:,.0f} MWh/yr"
    )


if __name__ == "__main__":
    verify()
