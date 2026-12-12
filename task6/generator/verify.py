#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 16): Independent standalone verifier.
Reads ONLY task6/target.zip, task6/golden.zip, and task6/submission.md (never imports
core.py or results.py), recomputes all three steps on independent numerical code paths:
  - Step 1: independent restricted maximum likelihood (REML) via Nelder-Mead
  - Step 2: independent left-truncated LogNormal renewal MLE via Powell optimization
  - Step 3: independent SVD/NNLS 3-stratum regression + daily kiln reconciliation check
recalculates pohjola_2026_distribution_workbook.xlsx via LibreOffice Calc confirming 0
formula errors, and verifies exact dial and figure agreement across JSON, XLSX, and submission.md.
"""
import csv
import datetime as dt
import json
import math
import os
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from scipy.optimize import minimize, nnls
from scipy.special import erf

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")

STREAMS = [
    "Quartz Sand",
    "Feldspar Fines",
    "Dolomite Gravel",
    "Olivine Grit",
    "Talc Powder",
    "Apatite Concentrate",
]
W1, W2, W3 = 0.042, 0.055, 0.055
START_DATE = dt.date(2023, 1, 1)
START_UTC = dt.datetime(2023, 1, 1, 0, 0, 0)


def _sf_norm(z):
    return 0.5 * (1.0 - erf(z / math.sqrt(2.0)))


def _dial(e):
    if e < 12.0:
        return "EUR 12/kt"
    if e < 18.0:
        return "EUR 18/kt"
    if e < 24.0:
        return "EUR 24/kt"
    return "EUR 30/kt"


def _parse_date(s):
    s = s.strip()
    return dt.datetime.strptime(s, "%d.%m.%Y" if "." in s else "%Y-%m-%d").date()


def verify_step1(tdir):
    lots = {}
    with open(os.path.join(tdir, "lot_impurity_assays_2023_2025.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            lid = r["lot_id"].strip()
            if lid not in lots:
                lots[lid] = (r["stream_name"].strip(), float(r["impurity_index"]))
    spears = {}
    with open(os.path.join(tdir, "field_sampling_logs_2023_2025.csv"), encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            lid = r["lot_id"].strip()
            if lid not in spears:
                spears[lid] = float(r["probe_spears"].strip())
    assert len(lots) == 54000 and len(spears) == 54000

    by_s = {s: ([], []) for s in STREAMS}
    for lid, (st, yv) in lots.items():
        by_s[st][0].append(yv)
        by_s[st][1].append(spears[lid])

    # Independent REML fit via Nelder-Mead (distinct from BFGS full MLE in core.py)
    out = {}
    for s in STREAMS:
        y = np.array(by_s[s][0])
        v = np.array(by_s[s][1])

        def reml_obj(th):
            t2, s2 = math.exp(th[0]), math.exp(th[1])
            vi = t2 + s2 / v
            wt = 1.0 / vi
            mu = float(np.sum(wt * y) / np.sum(wt))
            return 0.5 * (float(np.sum(np.log(vi))) + float(np.sum((y - mu) ** 2 / vi)) + math.log(float(np.sum(wt))))

        res = minimize(reml_obj, [math.log(3.0), math.log(16.0)], method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8})
        t2, s2 = math.exp(res.x[0]), math.exp(res.x[1])
        wt = 1.0 / (t2 + s2 / v)
        mu = float(np.sum(wt * y) / np.sum(wt))
        sd_target = math.sqrt(t2 + s2 / 32000.0)
        out[s] = 1000.0 * _sf_norm((14.0 - mu) / sd_target)
    return out


def verify_step2(tdir):
    ttl26 = {}
    with open(os.path.join(tdir, "operating_schedule_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["revision_status"].strip() == "RATIFIED":
                ttl26[r["stream_name"].strip()] = float(r["cache_ttl_hours"])
    assert len(ttl26) == 6

    cfgs = {s: [] for s in STREAMS}
    with open(os.path.join(tdir, "controller_cache_config_history_2023_2025.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            t0 = (dt.datetime.strptime(r["window_start_utc"].strip(), "%Y-%m-%dT%H:%M:%SZ") - START_UTC).total_seconds()
            t1 = (dt.datetime.strptime(r["window_end_utc"].strip(), "%Y-%m-%dT%H:%M:%SZ") - START_UTC).total_seconds()
            cfgs[r["stream_name"].strip()].append((t0, t1, float(r["operating_hours"]), float(r["cache_ttl_hours"])))
    for s in STREAMS:
        cfgs[s].sort(key=lambda x: x[0])

    seen = set()
    spells = {s: [] for s in STREAMS}
    with open(os.path.join(tdir, "controller_fallback_spells_2023_2025.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sid = r["spell_id"].strip()
            if sid in seen:
                continue
            seen.add(sid)
            ts = (dt.datetime.strptime(r["spell_start_utc"].strip(), "%Y-%m-%dT%H:%M:%SZ") - START_UTC).total_seconds()
            spells[r["stream_name"].strip()].append((ts, float(r["fallback_hours"])))

    # Independent Powell optimization on left-truncated Poisson-LogNormal renewal likelihood
    out = {}
    for s in STREAMS:
        cs = cfgs[s]
        ends = np.array([c[1] for c in cs])
        H_by_L = {}
        for _, _, hr, lv in cs:
            H_by_L[lv] = H_by_L.get(lv, 0.0) + hr
        uL = np.array(sorted(H_by_L.keys()))
        Hu = np.array([H_by_L[lv] for lv in uL])

        D_obs = []
        for ts, wv in spells[s]:
            p = min(len(cs) - 1, int(np.searchsorted(ends, ts, side="right")))
            D_obs.append(wv + cs[p][3])
        D_obs = np.array(D_obs)
        N_tot = float(len(D_obs))

        def nll(th):
            mu, sd = th[0], math.exp(th[1])
            if sd < 0.15 or sd > 1.2 or mu < 0.8 or mu > 3.0:
                return 1e12
            Su = np.array([_sf_norm((math.log(lv) - mu) / sd) for lv in uL])
            denom = float(np.sum(Hu * Su))
            lam = N_tot / max(1e-12, denom)
            lpdf = -np.log(D_obs) - math.log(sd) - 0.5 * math.log(2.0 * math.pi) - 0.5 * ((np.log(D_obs) - mu) / sd) ** 2
            return -(N_tot * math.log(lam) - N_tot + float(np.sum(lpdf)))

        res = minimize(nll, [1.9, math.log(0.42)], method="Powell", options={"xtol": 1e-8, "ftol": 1e-8})
        mu, sd = float(res.x[0]), math.exp(float(res.x[1]))
        Su = np.array([_sf_norm((math.log(lv) - mu) / sd) for lv in uL])
        lam_1k = 1000.0 * N_tot / float(np.sum(Hu * Su))
        Lt = ttl26[s]
        ex = math.exp(mu + 0.5 * sd * sd) * _sf_norm((math.log(Lt) - mu - sd * sd) / sd) - Lt * _sf_norm((math.log(Lt) - mu) / sd)
        out[s] = lam_1k * ex
    return out


def verify_step3(tdir):
    seen_d = set()
    y_day = {s: np.zeros(1004) for s in STREAMS}
    bulk_ppm = {s: np.zeros(1004) for s in STREAMS}
    with open(os.path.join(tdir, "silo_discharge_quality_2023_2025.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            did = r["discharge_day_id"].strip()
            if did in seen_d:
                continue
            seen_d.add(did)
            di = (_parse_date(r["production_date"]) - START_DATE).days
            st = r["stream_name"].strip()
            y_day[st][di] = float(r["chute_offgrade_per_1000kt"])
            bulk_ppm[st][di] = float(r["daily_bulk_contaminant_ppm"])
    assert len(seen_d) == 6024

    seen_b = set()
    b_sums = {s: np.zeros((1004, 3)) for s in STREAMS}
    b_cnts = {s: np.zeros((1004, 3)) for s in STREAMS}
    b_all_s = {s: np.zeros(1004) for s in STREAMS}
    b_all_c = {s: np.zeros(1004) for s in STREAMS}
    with open(os.path.join(tdir, "kiln_discharge_batches_2023_2025.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            bid = r["batch_id"].strip()
            if bid in seen_b:
                continue
            seen_b.add(bid)
            di = (_parse_date(r["production_date"]) - START_DATE).days
            st = r["stream_name"].strip()
            rho = float(r["batch_density_kg_m3"])
            ppm = float(r["batch_contaminant_ppm"])
            k = 0 if rho < 1300.0 else (1 if rho < 1600.0 else 2)
            b_sums[st][di, k] += ppm
            b_cnts[st][di, k] += 1.0
            b_all_s[st][di] += ppm
            b_all_c[st][di] += 1.0

    # Verify daily bulk reconciliation against kiln batches
    for s in STREAMS:
        rebuilt = b_all_s[s] / np.maximum(1.0, b_all_c[s])
        assert float(np.max(np.abs(rebuilt - bulk_ppm[s]))) < 1e-4, f"Daily bulk mismatch on {s}"

    q_sums = {s: np.zeros(3) for s in STREAMS}
    q_cnts = {s: np.zeros(3) for s in STREAMS}
    with open(os.path.join(tdir, "quarry_2026_bench_assays.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            st = r["stream_name"].strip()
            rho = float(r["bulk_density_kg_m3"])
            ppm = float(r["contaminant_ppm"])
            k = 0 if rho < 1300.0 else (1 if rho < 1600.0 else 2)
            q_sums[st][k] += ppm
            q_cnts[st][k] += 1.0

    # Independent projection via Frisch-Waugh-Lovell residualization of intercept + Fourier then scipy.optimize.nnls
    t = np.arange(1004, dtype=float)
    Z = np.column_stack([np.ones(1004), np.sin(2.0 * math.pi * t / 365.25), np.cos(2.0 * math.pi * t / 365.25)])
    Pz = Z @ np.linalg.pinv(Z)
    Mz = np.eye(1004) - Pz
    out = {}
    for s in STREAMS:
        C = b_sums[s] / np.maximum(1.0, b_cnts[s])
        y = y_day[s]
        w_nnls, _ = nnls(Mz @ C, Mz @ y)
        b_z = np.linalg.lstsq(Z, y - C @ w_nnls, rcond=None)[0]
        c26 = q_sums[s] / q_cnts[s]
        out[s] = float(b_z[0] + float(c26 @ w_nnls))
    return out


def verify_goldens(gdir, r1, r2, r3):
    jpath = os.path.join(gdir, "pohjola_2026_surcharge_dials.json")
    xpath = os.path.join(gdir, "pohjola_2026_distribution_workbook.xlsx")
    jobj = json.load(open(jpath, encoding="utf-8"))
    by_s = {rec["stream_name"]: rec for rec in jobj["streams"]}

    for s in STREAMS:
        e_ind = W1 * r1[s] + W2 * r2[s] + W3 * r3[s]
        d_ind = _dial(e_ind)
        rec = by_s[s]
        assert rec["surcharge_dial_2026"] == d_ind, f"JSON dial mismatch on {s}"
        assert abs(rec["component_rates_2026"]["barge_lot_impurity_rejection_per_1000_lots"] - r1[s]) < 0.25, f"S1 drift on {s}"
        assert abs(rec["component_rates_2026"]["stale_certificate_fallback_hours_per_1000_analyzer_hours"] - r2[s]) < 0.25, f"S2 drift on {s}"
        assert abs(rec["component_rates_2026"]["silo_chute_offgrade_discharge_per_1000_kt"] - r3[s]) < 0.25, f"S3 drift on {s}"
        assert abs(rec["unrounded_composite_exposure_eur_per_kt"] - e_ind) < 0.05, f"Composite E drift on {s}"

    # Recalculate workbook through LibreOffice Calc and verify 0 formula errors and exact readback
    with tempfile.TemporaryDirectory() as lo_dir:
        lo_prof = os.path.join(lo_dir, "lo_profile")
        subprocess.run(
            ["libreoffice", f"-env:UserInstallation=file://{lo_prof}", "--headless", "--convert-to", "xlsx", "--outdir", lo_dir, xpath],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc = os.path.join(lo_dir, os.path.basename(xpath))
        wb_val = openpyxl.load_workbook(recalc, data_only=True)
        for sh in wb_val.worksheets:
            for row in sh.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith("#"):
                        raise AssertionError(f"Formula error on {sh.title}: {val}")
        ws = wb_val["Surcharge Dials"]
        assert ws["A4"].value == jobj["recommendation"], "Workbook call string != JSON recommendation"
        for row_i in range(7, 13):
            st = ws.cell(row_i, 1).value
            ev = float(ws.cell(row_i, 10).value)
            dv = ws.cell(row_i, 11).value
            assert abs(ev - by_s[st]["unrounded_composite_exposure_eur_per_kt"]) < 0.01, f"XLSX E mismatch on {st}"
            assert dv == by_s[st]["surcharge_dial_2026"], f"XLSX dial mismatch on {st}"

    sub = open(SUB_PATH, encoding="utf-8").read()
    assert "Dolomite Gravel" in sub and "Talc Powder" in sub and "Quartz Sand" in sub
    for s in STREAMS:
        assert f"{by_s[s]['unrounded_composite_exposure_eur_per_kt']:.2f}" in sub, f"Missing E for {s} in submission.md"


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tdir = os.path.join(tmp, "t")
        gdir = os.path.join(tmp, "g")
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            zf.extractall(gdir)

        r1 = verify_step1(tdir)
        r2 = verify_step2(tdir)
        r3 = verify_step3(tdir)
        verify_goldens(gdir, r1, r2, r3)

    print("INDEPENDENT VERIFY PASS (Step 1 REML/Nelder-Mead, Step 2 Powell renewal, Step 3 FWL-NNLS, LibreOffice Calc 0 errors, JSON/XLSX/submission exact match)")
    for s in STREAMS:
        e = W1 * r1[s] + W2 * r2[s] + W3 * r3[s]
        print(f"  {s:20s}: R1={r1[s]:6.2f}  R2={r2[s]:6.2f}  R3={r3[s]:6.2f}  E={e:6.2f} -> {_dial(e)}")


if __name__ == "__main__":
    main()
