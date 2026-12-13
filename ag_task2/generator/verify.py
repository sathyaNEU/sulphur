#!/usr/bin/env python3
"""Completely independent zero-shared-code verifier for ag_task2 v5.

Unzips ag_task2/target.zip into a temporary directory and recomputes all four steps,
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
from scipy import optimize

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


def verify_independent():
    zpath = os.path.join(TASK_DIR, "target.zip")
    assert os.path.isfile(zpath), f"Missing {zpath}"

    with tempfile.TemporaryDirectory(prefix="verify_ag2v5_") as tmp:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)

        # 1. Bands & Cadastral Frame
        bands = json.load(open(os.path.join(tmp, "statutory_appropriation_bands_2027.json"), encoding="utf-8"))["appropriation_ceiling_tiers"]
        wb = openpyxl.load_workbook(os.path.join(tmp, "cadastral_dwelling_frame_2027.xlsx"), data_only=True)
        ws = wb["Municipal_Cadastral_Stock"]
        D_k = {t: 0.0 for t in TREASURIES}
        for r in ws.iter_rows(min_row=5, values_only=True):
            if r[1] in D_k:
                D_k[r[1]] += float(r[4])
        wb.close()
        assert D_k == {"Zahodna Slovenija": 420.0, "Vzhodna Slovenija": 440.0}

        # 2. Step 1: Channel-stratified Gaussian EM
        seen_a = set()
        Xa, ya, ca = [], [], []
        with open(os.path.join(tmp, "field_residency_audits_2024_2025.csv"), encoding="utf-8") as f:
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
            gp[c] = (x0.mean(0), np.cov(x0.T, ddof=1), x1.mean(0), np.cov(x1.T, ddof=1))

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
            pi = 0.08
            for _ in range(400):
                pnew = float(np.mean((pi * lr) / (pi * lr + 1.0 - pi)))
                if abs(pnew - pi) < 1e-10:
                    pi = pnew
                    break
                pi = pnew
            prim[t] = 100.0 * (1.0 - pi)

        # 3. Step 2: Mode-specific unfolding-bracket inversion from TSV
        seen_i = set()
        ent_rows = {t: [[], [], []] for t in TREASURIES}
        with open(os.path.join(tmp, "housing_entitlement_interviews_2026.tsv"), encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["interview_id"] in seen_i:
                    continue
                seen_i.add(r["interview_id"])
                _dt(r["interview_date"])
                ent_rows[r["treasury"]][0].append(1 if r["interview_mode"] == "CATI_TELEPHONE" else 0)
                ent_rows[r["treasury"]][1].append(float(r["opening_prompt_eur"]))
                ent_rows[r["treasury"]][2].append(float(r["reported_entitlement_eur"]))
        ent = {}
        for t in TREASURIES:
            M, A, R = np.array(ent_rows[t][0]), np.array(ent_rows[t][1]), np.array(ent_rows[t][2])
            gm = {}
            for m in (0, 1):
                mm = (M == m)
                gm[m] = float(np.cov(A[mm], R[mm], ddof=1)[0, 1] / np.var(A[mm], ddof=1))
            gv = np.where(M == 1, gm[1], gm[0])
            ent[t] = float(np.mean((R - gv * A) / (1.0 - gv)))

        # 4. Step 3: SQLite permit competing-risk survival
        conn = sqlite3.connect(os.path.join(tmp, "slovenia_permit_registry_2024_2026.sqlite"))
        cur = conn.cursor()
        cur.execute("""
            SELECT p.treasury, p.permit_class, p.households_covered, p.issue_month_idx,
                   p.nominal_expiry_month_idx, p.status_as_of_2026_12_31,
                   COALESCE(MAX(CASE WHEN e.event_type != 'ISSUED' THEN e.event_month_idx END), -1)
            FROM permits p LEFT JOIN permit_status_events e ON p.permit_id = e.permit_id
            GROUP BY p.permit_id
        """)
        prows = cur.fetchall()
        conn.close()
        pm = {"STANDARD_WORK": 0.0, "EU_BLUE_CARD": 0.0}
        ne = {"STANDARD_WORK": 0.0, "EU_BLUE_CARD": 0.0}
        nre = {"STANDARD_WORK": 0.0, "EU_BLUE_CARD": 0.0}
        nle = {"STANDARD_WORK": 0.0, "EU_BLUE_CARD": 0.0}
        for _, pcls, _, mi, me, st, ev in prows:
            t0 = max(0, mi)
            t1 = 36 if st == "ACTIVE" else ((ev + 1) if st == "EARLY_UNREPORTED_EXIT" else ev)
            if t1 > t0:
                pm[pcls] += (t1 - t0)
            if st == "EARLY_UNREPORTED_EXIT" and ev >= 0:
                ne[pcls] += 1.0
            if st in ("EXPIRED_OVERCOVERAGE", "GRACE_DEFERRED_RENEWAL", "RENEWED_ON_TIME") and ev >= 0:
                nre[pcls] += 1.0
                if st == "EXPIRED_OVERCOVERAGE":
                    nle[pcls] += 1.0
        lapse = {t: 0.0 for t in TREASURIES}
        for t, pcls, hhc, mi, me, st, ev in prows:
            if st != "ACTIVE":
                continue
            he, pl = ne[pcls] / pm[pcls], nle[pcls] / nre[pcls]
            nm, rch = (12, False) if me >= 48 else (max(0, me - 36), True)
            sv = (1.0 - he) ** nm
            lapse[t] += ((1.0 - sv) + (sv * pl if rch else 0.0)) * (float(hhc) / 1000.0)

        # 5. Step 4: Utility post-cutoff accrual conservation
        seen_s, snaps = set(), {}
        with open(os.path.join(tmp, "utility_occupancy_snapshots_2025_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["snapshot_id"] in seen_s:
                    continue
                seen_s.add(r["snapshot_id"])
                snaps[r["dwelling_id"]] = (
                    int(r["snapshot_year"]), r["treasury"], float(r["utility_posted_index"]),
                    1 if r["verified_occupancy_status"] == "VACANT" else (0 if r["verified_occupancy_status"] == "OCCUPIED" else -1),
                )
        seen_p, last_p = set(), {}
        with open(os.path.join(tmp, "municipal_utility_postings_2025_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["posting_id"] in seen_p:
                    continue
                seen_p.add(r["posting_id"])
                ds, de = _dt(r["period_start_date"]), _dt(r["period_end_date"])
                key = (r["dwelling_id"], r["utility_stream"])
                days = (de - ds).days + 1
                bu = float(r["billed_units"])
                if key not in last_p or de > last_p[key][0]:
                    last_p[key] = (de, bu, days)

        u25, y25, u26 = [], [], {t: [] for t in TREASURIES}
        for dw, (yr, t, us, yv) in snaps.items():
            ye = dt.date(yr, 12, 31)
            ew, bw, dw_d = last_p[(dw, "WATER_SETTLEMENT")]
            eh, bh, dh_d = last_p[(dw, "HEATING_LEVY")]
            ur = us + (bw / dw_d) * (ye - ew).days + (bh / dh_d) * (ye - eh).days
            if yr == 2025:
                u25.append(ur)
                y25.append(yv)
            else:
                u26[t].append(ur)
        u25, y25 = np.array(u25), np.array(y25)
        X25 = np.column_stack([np.ones(len(u25)), u25])
        def fg(b):
            pr = 1.0 / (1.0 + np.exp(-np.clip(X25 @ b, -30.0, 30.0)))
            loss = -float(np.sum(y25 * np.log(np.clip(pr, 1e-15, 1.0)) + (1.0 - y25) * np.log(np.clip(1.0 - pr, 1e-15, 1.0)))) + 0.5e-4 * b[1] ** 2
            g = X25.T @ (pr - y25)
            g[1] += 1e-4 * b[1]
            return loss, g
        b4 = optimize.minimize(fg, np.zeros(2), jac=True, method="BFGS").x
        occ = {t: 100.0 * (1.0 - float(np.mean(1.0 / (1.0 + np.exp(-np.clip(b4[0] + b4[1] * np.array(u26[t]), -30.0, 30.0)))))) for t in TREASURIES}

        # 6. Combine and cross-check against golden JSON manifest
        man = json.load(open(os.path.join(TASK_DIR, "golden", "slovenia_2027_equalization_filing.json"), encoding="utf-8"))
        for idx, t in enumerate(TREASURIES):
            elig_k = D_k[t] * (prim[t] / 100.0) * (occ[t] / 100.0) - lapse[t]
            liab_m = elig_k * ent[t] / 1000.0
            tier = next(b["tier_code"] for b in bands if liab_m >= b["min_liability_eur_m"] and (b["max_liability_eur_m_exclusive"] is None or liab_m < b["max_liability_eur_m_exclusive"]))
            mt = man["cohesion_treasuries"][idx]
            assert mt["treasury"] == t
            assert abs(prim[t] - mt["primary_residence_share_pct"]) < 0.02, f"S1 diff on {t}"
            assert abs(ent[t] - mt["annual_entitlement_eur"]) < 0.05, f"S2 diff on {t}"
            assert abs(lapse[t] - mt["permit_overcoverage_k"]) < 0.02, f"S3 diff on {t}"
            assert abs(occ[t] - mt["active_occupancy_share_pct"]) < 0.02, f"S4 diff on {t}"
            assert abs(liab_m - mt["projected_liability_eur_m"]) < 0.02, f"Liab diff on {t}"
            assert tier == mt["assigned_tier_code"], f"Tier diff on {t}"

    print("INDEPENDENT VERIFY PASS: 100% zero-shared-code recomputation from target.zip matches golden deliverables.")


if __name__ == "__main__":
    verify_independent()
