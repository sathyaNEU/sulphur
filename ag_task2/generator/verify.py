#!/usr/bin/env python3
"""Completely independent zero-shared-code verifier for ag_task2 v7 HLE.

Unzips ag_task2/target.zip into a temporary directory and recomputes all three steps,
eligible households, projected statutory liabilities, and ceiling tiers purely from raw
shipped files (JSON, XLSX, CSV, TSV, SQLITE) without importing core.py or analysis.py.
"""
import csv
import datetime as dt
import json
import math
import os
import sqlite3
import tempfile
import zipfile
import numpy as np
import openpyxl
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TREASURIES = ("Zahodna Slovenija", "Vzhodna Slovenija")


def _dt(s):
    s = s.strip()
    if "-" in s:
        return dt.date.fromisoformat(s)
    d, m, y = s.split(".")
    return dt.date(int(y), int(m), int(d))


def _logpdf_mvn(X, mu, cov):
    inv_c = np.linalg.inv(cov)
    _, ld = np.linalg.slogdet(cov)
    df = X - mu[None, :]
    return -0.5 * (X.shape[1] * math.log(2.0 * math.pi) + ld + np.einsum("ij,jk,ik->i", df, inv_c, df))


def _nig_pdf_fft(xs, n_val, mu_m, ta, sw, rh, d_g, M=1024, hw=150000.0):
    g = math.sqrt(d_g / (1.0 - rh ** 2)) / sw
    al = g / math.sqrt(1.0 - rh ** 2)
    be = rh * al
    dl = d_g / g
    ml = mu_m - dl * be / g
    dx = 2.0 * hw / M
    dt_ = math.pi / hw
    k = np.arange(M)
    t = (k - M / 2.0) * dt_
    x_grid = mu_m - hw + k * dx
    ts = t / float(n_val)
    cf = np.exp(1j * t * ml - 0.5 * (ta ** 2) * (t ** 2) + n_val * dl * (g - np.sqrt(al ** 2 - (be + 1j * ts) ** 2)))
    vals = np.fft.fft(cf * np.exp(-1j * t * (mu_m - hw)))
    pdf = np.maximum(np.real(vals * np.exp(1j * (M / 2.0) * dt_ * k * dx)) * (dt_ / (2.0 * math.pi)), 1e-300)
    return np.interp(xs, x_grid, pdf, left=1e-300, right=1e-300)


def _nig_cdf_gil_pelaez(x_cut, mu_m, ta, sw, rh, d_g):
    g = math.sqrt(d_g / (1.0 - rh ** 2)) / sw
    al = g / math.sqrt(1.0 - rh ** 2)
    be = rh * al
    dl = d_g / g
    ml = mu_m - dl * be / g
    t = np.linspace(1e-6, 0.0045, 4500)
    cf = np.exp(1j * t * ml - 0.5 * (ta ** 2) * (t ** 2) + dl * (g - np.sqrt(al ** 2 - (be + 1j * t) ** 2)))
    return float(np.clip(0.5 - (1.0 / math.pi) * np.trapezoid(np.imag(np.exp(-1j * t * x_cut) * cf) / t, t), 1e-6, 1.0 - 1e-6))


def verify_independent():
    zpath = os.path.join(TASK_DIR, "target.zip")
    assert os.path.isfile(zpath), f"Missing {zpath}"

    with tempfile.TemporaryDirectory(prefix="verify_ag2v7_") as tmp:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)

        # 1. Governance bands, grant rule & Cadastral Frame
        cfg = json.load(open(os.path.join(tmp, "statutory_appropriation_bands_2027.json"), encoding="utf-8"))
        bands = cfg["appropriation_ceiling_tiers"]
        T_CUT = float(cfg["household_entitlement_rule"]["income_threshold_eur"])
        GRANT = float(cfg["household_entitlement_rule"]["annual_grant_below_threshold_eur"])
        wb = openpyxl.load_workbook(os.path.join(tmp, "cadastral_dwelling_frame_2027.xlsx"), data_only=True)
        ws = wb["Municipal_Cadastral_Stock"]
        D_k = {t: 0.0 for t in TREASURIES}
        for r in ws.iter_rows(min_row=5, values_only=True):
            if r[1] in D_k:
                D_k[r[1]] += float(r[4])
        wb.close()
        assert D_k == {"Zahodna Slovenija": 420.0, "Vzhodna Slovenija": 440.0}

        # 2. Step 1: Channel-stratified Gaussian EM from 2024+2025 audits & 2026 signs-of-life
        seen_a = set()
        Xa, ya, ca = [], [], []
        for fn in ("field_residency_audits_2024.csv", "field_residency_audits_2025.csv"):
            with open(os.path.join(tmp, fn), encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    if r["audit_id"] in seen_a:
                        continue
                    seen_a.add(r["audit_id"])
                    _dt(r["audit_date"])
                    ca.append(1 if r["filing_channel"] == "EUPRAVA_DIGITAL" else 0)
                    ya.append(1 if r["verified_primary_resident"] == "NO" else 0)
                    Xa.append([float(r["postal_receipt_index"]), float(r["digital_tax_health_index"]), float(r["municipal_service_index"])])
        Xa, ya, ca = np.array(Xa), np.array(ya), np.array(ca)
        gp = {}
        for c in (0, 1):
            x0, x1 = Xa[(ca == c) & (ya == 0)], Xa[(ca == c) & (ya == 1)]
            gp[c] = (x0.mean(0), np.cov(x0.T, ddof=1) + 1e-4 * np.eye(3), x1.mean(0), np.cov(x1.T, ddof=1) + 1e-4 * np.eye(3))

        seen_r = set()
        reg = {t: [[], []] for t in TREASURIES}
        with open(os.path.join(tmp, "e_uprava_signs_of_life_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["record_id"] in seen_r:
                    continue
                seen_r.add(r["record_id"])
                _dt(r["extract_date"])
                reg[r["treasury"]][0].append(1 if r["filing_channel"] == "EUPRAVA_DIGITAL" else 0)
                reg[r["treasury"]][1].append([float(r["postal_receipt_index"]), float(r["digital_tax_health_index"]), float(r["municipal_service_index"])])
        prim = {}
        for t in TREASURIES:
            cu, Xu = np.array(reg[t][0]), np.array(reg[t][1])
            llr = np.empty(len(Xu))
            for c in (0, 1):
                m = (cu == c)
                mu0, s0, mu1, s1 = gp[c]
                llr[m] = _logpdf_mvn(Xu[m], mu1, s1) - _logpdf_mvn(Xu[m], mu0, s0)
            lr = np.exp(np.clip(llr, -30.0, 30.0))
            pi = 0.10
            for _ in range(400):
                pnew = float(np.mean((pi * lr) / (pi * lr + 1.0 - pi)))
                if abs(pnew - pi) < 1e-10:
                    pi = pnew
                    break
                pi = pnew
            prim[t] = 100.0 * (1.0 - pi)

        # 3. Step 2: Independent NIG + Normal n-fold FFT MLE on GDPR building blocks TSV
        seen_b = set()
        blk = {t: [[], []] for t in TREASURIES}
        with open(os.path.join(tmp, "household_income_survey_blocks_2026.tsv"), encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["block_id"] in seen_b:
                    continue
                seen_b.add(r["block_id"])
                _dt(r["release_date"])
                blk[r["treasury"]][0].append(int(r["households_in_block"]))
                blk[r["treasury"]][1].append(float(r["block_mean_equivalized_income_eur"]))
        ent = {}
        for t in TREASURIES:
            nb = np.array(blk[t][0], dtype=float)
            xb = np.array(blk[t][1], dtype=float)
            sizes = np.sort(np.unique(nb))
            subs = {int(n): xb[nb == n] for n in sizes}
            sign_s = 1.0 if float(stats.skew(xb[nb == 4.0])) >= 0.0 else -1.0
            def nll(th):
                mu_m, lt, ls, ar, ld = th
                ta, sw, rh, dg = math.exp(lt), math.exp(ls), math.tanh(ar) * 0.990, math.exp(ld)
                if ta < 100.0 or ta > 25000.0 or sw < 500.0 or sw > 40000.0 or dg < 0.15 or dg > 50.0:
                    return 1e12
                return -sum(float(np.sum(np.log(_nig_pdf_fft(sub, n, mu_m, ta, sw, rh, dg)))) for n, sub in subs.items())
            x0 = [float(np.mean(xb)), math.log(2400.0), math.log(10500.0), math.atanh(0.90 * sign_s / 0.990), math.log(1.3)]
            r1 = optimize.minimize(nll, x0, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 2000})
            th = optimize.minimize(nll, r1.x, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-6}).x
            ent[t] = GRANT * _nig_cdf_gil_pelaez(T_CUT, th[0], math.exp(th[1]), math.exp(th[2]), math.tanh(th[3]) * 0.990, math.exp(th[4]))

        # 4. Step 3: Independent SQLite + CSV join (physical consumption units) -> Nonparametric 8-bin 3-view EM
        conn = sqlite3.connect(os.path.join(tmp, "municipal_meter_registry_2026.sqlite"))
        mmap = {m: (d, tr_n, us) for m, d, tr_n, us in conn.execute("SELECT m.meter_id, m.dwelling_id, d.treasury, m.utility_system FROM meters m JOIN dwellings d ON m.dwelling_id=d.dwelling_id")}
        conn.close()
        smap = {"WATER_SUPPLY": 0, "DISTRICT_HEATING": 1, "ELECTRIC_GRID": 2}
        seen_m = set()
        dws = {t: {} for t in TREASURIES}
        with open(os.path.join(tmp, "municipal_utility_meters_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["reading_id"] in seen_m:
                    continue
                seen_m.add(r["reading_id"])
                _dt(r["reading_date"])
                did, tr_n, us = mmap[r["meter_id"]]
                slot = dws[tr_n].setdefault(did, [0.0, 0.0, 0.0])
                slot[smap[us]] = float(r["annual_consumption_value"])
        occ = {}
        for t in TREASURIES:
            X = np.array([dws[t][k] for k in sorted(dws[t].keys())], dtype=float)
            N = len(X)
            R_u = np.column_stack([stats.rankdata(X[:, j]) / (N + 1.0) for j in range(3)])
            B = 8
            D = np.column_stack([np.clip((R_u[:, j] * B).astype(int), 0, B - 1) for j in range(3)])
            pi = 0.72
            P1 = np.tile(np.linspace(0.5, 1.5, B), (3, 1)); P1 /= P1.sum(1, keepdims=True)
            P0 = np.tile(np.linspace(1.5, 0.5, B), (3, 1)); P0 /= P0.sum(1, keepdims=True)
            for _ in range(1500):
                l1 = pi * P1[0, D[:, 0]] * P1[1, D[:, 1]] * P1[2, D[:, 2]]
                l0 = (1.0 - pi) * P0[0, D[:, 0]] * P0[1, D[:, 1]] * P0[2, D[:, 2]]
                g = l1 / np.clip(l1 + l0, 1e-30, None)
                pnew = float(np.mean(g))
                for j in range(3):
                    P1[j] = np.bincount(D[:, j], weights=g, minlength=B) + 1e-6; P1[j] /= P1[j].sum()
                    P0[j] = np.bincount(D[:, j], weights=1.0 - g, minlength=B) + 1e-6; P0[j] /= P0[j].sum()
                if abs(pnew - pi) < 1e-9:
                    pi = pnew
                    break
                pi = pnew
            m1 = sum(float(np.dot(P1[j], np.arange(B))) for j in range(3))
            m0 = sum(float(np.dot(P0[j], np.arange(B))) for j in range(3))
            occ[t] = 100.0 * (pi if m1 >= m0 else (1.0 - pi))

        # 5. Reconcile against golden figures.json & golden JSON manifest
        fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
        man = json.load(open(os.path.join(TASK_DIR, "golden", "slovenia_2027_equalization_filing.json"), encoding="utf-8"))
        for idx, t in enumerate(TREASURIES):
            elig_k = D_k[t] * (prim[t] / 100.0) * (occ[t] / 100.0)
            liab_m = elig_k * ent[t] / 1000.0
            tc = next(b["tier_code"] for b in bands if liab_m >= b["min_liability_eur_m"] and (b["max_liability_eur_m_exclusive"] is None or liab_m < b["max_liability_eur_m_exclusive"]))
            ft = fig["treasuries"][t]
            mt = man["cohesion_treasuries"][idx]
            assert abs(prim[t] - ft["primary_share_pct"]) < 0.02, f"Prim mismatch {t}: {prim[t]} vs {ft['primary_share_pct']}"
            assert abs(ent[t] - ft["entitlement_eur"]) < 1.0, f"Ent mismatch {t}: {ent[t]} vs {ft['entitlement_eur']}"
            assert abs(occ[t] - ft["active_occupancy_pct"]) < 0.02, f"Occ mismatch {t}: {occ[t]} vs {ft['active_occupancy_pct']}"
            assert abs(liab_m - ft["liability_eur_m"]) < 0.4, f"Liab mismatch {t}: {liab_m} vs {ft['liability_eur_m']}"
            assert tc == ft["tier_code"] == mt["assigned_tier_code"], f"Tier mismatch {t}: {tc}"

        print(
            f"VERIFY PASS (independent zero-shared-code recomputation from target.zip): "
            f"Zahodna EUR {D_k['Zahodna Slovenija']*(prim['Zahodna Slovenija']/100)*(occ['Zahodna Slovenija']/100)*ent['Zahodna Slovenija']/1000:.2f}M (Tier III), "
            f"Vzhodna EUR {D_k['Vzhodna Slovenija']*(prim['Vzhodna Slovenija']/100)*(occ['Vzhodna Slovenija']/100)*ent['Vzhodna Slovenija']/1000:.2f}M (Tier II)."
        )


if __name__ == "__main__":
    verify_independent()
