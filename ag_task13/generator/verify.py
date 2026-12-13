#!/usr/bin/env python3
"""Independent bundle-only verifier for ag_task13 v2.

Reads ONLY target.zip, golden.zip, and submission.md (no core.py imports!),
runs the shipped staging ETL from target.zip, independently recomputes all
graded Step 1-3 figures and six-tier Newsvendor valuations, and cross-checks
every deliverable in golden.zip and submission.md.
"""
import csv
import json
import math
import os
import re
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

        # 1) Verify PDF readable and states commercial parameters without leaks
        pdf_text = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(t_dir, "schedule_bv_ffr_2028.pdf")).pages)
        for must_have in ("5,200", "340", "5.5", "0.145", "0.50", "DRY_RUN_ABORT"):
            assert must_have in pdf_text, f"Missing {must_have} in schedule PDF"
        for must_not in ("anchoring", "prior shift", "450 MW", "1.50 bar", "1.80 bar", "purge interlock", "log-price"):
            assert must_not.lower() not in pdf_text.lower(), f"Leak phrase {must_not!r} in schedule PDF"

        # 2) Run shipped ETL on unzipped target
        r_etl = subprocess.run(
            [sys.executable, os.path.join(t_dir, "bow_valley_scada_historian_etl.py"),
             "--input-dir", t_dir, "--output-dir", s_dir, "--verify-staging"],
            capture_output=True, text=True,
        )
        assert r_etl.returncode == 0, f"Unzipped ETL failed:\n{r_etl.stdout}\n{r_etl.stderr}"

        # 3) Independently recompute Step 1, Step 2, Step 3, and V(K) from staged CSVs + 2028 files
        comm = list(csv.DictReader(open(os.path.join(s_dir, "staged_commissioning_tests.csv"), encoding="utf-8")))
        assert len(comm) == 960
        mod_p = {}
        for r in comm:
            if r["bank_id"] == "Bank_C":
                mod_p.setdefault(r["module_id"], []).append((float(r["verified_mw"]) - float(r["nominal_mw"]), float(r["pmu_audit_mw"]) - float(r["nominal_mw"])))
        mdv = np.array([np.mean([x[0] for x in v]) for v in mod_p.values()])
        mdb = np.array([np.mean([x[1] for x in v]) for v in mod_p.values()])
        k_hat = float(np.dot(mdb, mdv) / np.dot(mdb, mdb))
        nom_bank = 8 * float(comm[0]["nominal_mw"])
        ba = nom_bank + 8 * float(np.mean([float(r["verified_mw"]) - float(r["nominal_mw"]) for r in comm if r["bank_id"] == "Bank_A"])) / k_hat
        bb = nom_bank + 8 * float(np.mean([float(r["verified_mw"]) - float(r["nominal_mw"]) for r in comm if r["bank_id"] == "Bank_B"])) / k_hat
        bc = nom_bank + 8 * float(np.mean([float(r["pmu_audit_mw"]) - float(r["nominal_mw"]) for r in comm if r["bank_id"] == "Bank_C"]))
        ceff = ba + bb + bc

        tranches = ("Low_Wind", "Moderate_Wind", "High_Wind")
        h_aeso = list(csv.DictReader(open(os.path.join(s_dir, "staged_aeso_clearing.csv"), encoding="utf-8")))
        assert len(h_aeso) == 26280
        X2 = np.array([
            [1.0 if r["wind_tranche"] == t else 0.0 for t in tranches]
            + [float(r["base_pool_cad_mwh"]), 1.0 if float(r["reserve_margin_mw"]) < 450.0 else 0.0, max(0.0, 450.0 - float(r["reserve_margin_mw"]))]
            for r in h_aeso
        ])
        y2 = np.array([float(r["ffr_spread_cad_mwh"]) for r in h_aeso])
        b2 = np.linalg.lstsq(X2, y2, rcond=None)[0]
        p_aeso = list(csv.DictReader(open(os.path.join(t_dir, "aeso_2028_wind_reserve_outlook.csv"), encoding="utf-8")))
        assert len(p_aeso) == 8760
        X28 = np.array([
            [1.0 if r["wind_tranche"] == t else 0.0 for t in tranches]
            + [float(r["base_pool_cad_mwh"]), 1.0 if float(r["reserve_margin_mw"]) < 450.0 else 0.0, max(0.0, 450.0 - float(r["reserve_margin_mw"]))]
            for r in p_aeso
        ])
        pred28 = X28 @ b2
        r_net = 0.50 * float(np.sum(pred28)) / 1000.0

        hist_p = {int(r["hour_index"]): float(r["stack_diff_pressure_bar"]) for r in csv.DictReader(open(os.path.join(s_dir, "staged_historian_pressure.csv"), encoding="utf-8"))}
        trips = list(csv.DictReader(open(os.path.join(s_dir, "staged_dcs_trips.csv"), encoding="utf-8")))
        n_safe = sum(1 for p in hist_p.values() if p < 1.80)
        n_high = sum(1 for p in hist_p.values() if p >= 1.80)
        s_sevs = [float(r["curtailment_mwh"]) for r in trips if hist_p[int(r["hour_index"])] < 1.80]
        h_sevs = [float(r["curtailment_mwh"]) for r in trips if hist_p[int(r["hour_index"])] >= 1.80]
        lam_g = 1000.0 * len(s_sevs) / n_safe
        d_g = float(np.mean(s_sevs))
        lam_p = 1000.0 * len(h_sevs) / n_high - lam_g
        d_p = (1000.0 * sum(h_sevs) / n_high - 1000.0 * sum(s_sevs) / n_safe) / lam_p

        wb_env = openpyxl.load_workbook(os.path.join(t_dir, "plant_dispatch_envelope_2028.xlsx"), data_only=False)
        tiers_mw, w_hp = {}, {}
        for row in wb_env["Dispatch_Envelope_2028"].iter_rows(min_row=2, values_only=True):
            if row[0]:
                tiers_mw[row[0]] = float(row[1])
                w_hp[row[0]] = float(row[2])

        vals = {}
        for t, k in tiers_mw.items():
            z = (k - ceff) / 5.5
            short_mw = 5.5 * (math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi) + z * 0.5 * (1 + math.erf(z / math.sqrt(2))))
            trip_mwh = 8.760 * (lam_g * d_g + w_hp[t] * lam_p * d_p)
            vals[t] = k * r_net / 1000.0 - (5200.0 / 1e6) * (340.0 * short_mw + 0.145 * trip_mwh)
        best = max(vals, key=lambda t: vals[t])
        assert best == "T100", f"Independent verify expected T100, got {best}"

        # 4) Cross-check golden JSON and golden pipeline output
        g_bid = json.load(open(os.path.join(g_dir, "bow_valley_2028_ffr_bid.json"), encoding="utf-8"))
        assert g_bid["recommended_tier"] == best
        assert abs(g_bid["fast_ramp_headroom_mw"]["Facility_Ceff_mw"] - ceff) < 0.02
        assert abs(g_bid["clearing_margin_2028"]["R_net_cad_k_mw_yr"] - r_net) < 0.1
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
        for tok in ("T100", f"{ceff:.2f}", f"{r_net:.1f}", f"{lam_g:.2f}", f"{lam_p:.2f}", f"{vals['T100']:.2f}"):
            assert tok in sub_txt, f"Expected {tok} in submission.md"

    print(f"INDEPENDENT VERIFY PASS: T100 (CAD {vals['T100']:.2f}M), C_eff={ceff:.2f} MW, R_net={r_net:.1f} CAD k/MW-yr, lam_G={lam_g:.2f}, lam_P={lam_p:.2f}")


if __name__ == "__main__":
    verify()
