#!/usr/bin/env python3
"""Completely independent zero-shared-code verifier for ag_task2 v8 HLE.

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
from scipy import sparse, stats
from sklearn.decomposition import FastICA
from sklearn.mixture import GaussianMixture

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

    with tempfile.TemporaryDirectory(prefix="verify_ag2v8_") as tmp:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)

        # 1. Governance bands, grant rule & Cadastral Frame
        cfg = json.load(open(os.path.join(tmp, "statutory_appropriation_bands_2027.json"), encoding="utf-8"))
        bands = cfg["appropriation_ceiling_tiers"]
        T_CUT = float(cfg["household_entitlement_rule"]["income_threshold_eur"])
        LOG_CUT = math.log(T_CUT)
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

        # 3. Step 2: Independent KSS (2020) Leave-Out AKM from linked_household_employer_panel_2025_2026.tsv
        seen_p = set()
        pnl = {t: {} for t in TREASURIES}
        with open(os.path.join(tmp, "linked_household_employer_panel_2025_2026.tsv"), encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["panel_record_id"] in seen_p:
                    continue
                seen_p.add(r["panel_record_id"])
                _dt(r["filing_date"])
                pnl[r["treasury"]].setdefault(r["household_id"], {})[int(r["tax_year"])] = (
                    r["employer_id"],
                    math.log(float(r["annual_equivalized_income_eur"])),
                )
        ent = {}
        for t in TREASURIES:
            hhs = sorted(pnl[t].keys())
            firms = sorted({pnl[t][h][yr][0] for h in hhs for yr in (2025, 2026)})
            fmap = {e: i for i, e in enumerate(firms)}
            n_w, n_f = len(hhs), len(firms)
            j1 = np.array([fmap[pnl[t][h][2025][0]] for h in hhs], dtype=np.int32)
            j2 = np.array([fmap[pnl[t][h][2026][0]] for h in hhs], dtype=np.int32)
            y1 = np.array([pnl[t][h][2025][1] for h in hhs], dtype=np.float64)
            y2 = np.array([pnl[t][h][2026][1] for h in hhs], dtype=np.float64)
            dy = y2 - y1
            mov = np.where(j1 != j2)[0]
            nfr = n_f - 1
            D = np.zeros((len(mov), nfr), dtype=np.float64)
            for k, m in enumerate(mov):
                if j2[m] < nfr: D[k, j2[m]] = 1.0
                if j1[m] < nfr: D[k, j1[m]] = -1.0
            GtG_inv = np.linalg.inv(D.T @ D)
            psi_r = GtG_inv @ (D.T @ dy[mov])
            psi = np.append(psi_r, 0.0)
            f_all = np.concatenate([j1, j2])
            psi -= float(psi[f_all].mean())
            alpha = 0.5 * (y1 + y2) - 0.5 * (psi[j1] + psi[j2])
            res_m = dy[mov] - D @ psi_r
            h_m = np.einsum("ij,jk,ik->i", D, GtG_inv, D)
            s_m = dy[mov] * res_m / (1.0 - h_m)
            C_psi = np.zeros((n_f, n_f))
            C_psi[:nfr, :nfr] = GtG_inv @ (D.T @ (D * s_m[:, None])) @ GtG_inv
            s_all = dy ** 2
            s_all[mov] = s_m
            M_bar = sparse.csr_matrix(
                (np.full(2 * n_w, 0.5), (np.concatenate([np.arange(n_w), np.arange(n_w)]), np.concatenate([j1, j2]))),
                shape=(n_w, n_f),
            )
            mb = np.asarray(M_bar.mean(axis=0)).ravel()
            M_gram = (M_bar.T @ M_bar).toarray() / n_w - np.outer(mb, mb)
            var_kss = float(np.var(alpha)) - float(np.mean(s_all) / 4.0 * (1.0 - 1.0 / n_w)) - float(np.sum(C_psi * M_gram))
            ent[t] = GRANT * float(stats.norm.cdf((LOG_CUT - float(alpha.mean())) / math.sqrt(var_kss)))

        # 4. Step 3: Independent SQLite + CSV join -> FastICA(logcosh) + 1D 2-component GMM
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
        p_ica_by_t, p_gmm_hi_by_t, p_olsw_by_t, keys_by_t = {}, {}, {}, {}
        for t in TREASURIES:
            keys_t = sorted(dws[t].keys())
            keys_by_t[t] = {k: i for i, k in enumerate(keys_t)}
            X_log = np.log(np.array([dws[t][k] for k in keys_t], dtype=float))
            ica = FastICA(n_components=3, fun="logcosh", random_state=0, max_iter=1500)
            S_hat = ica.fit_transform(X_log)
            A_hat = ica.mixing_
            best_score, best_pi, best_p = -1.0, 0.5, None
            for j in range(3):
                col = A_hat[:, j]
                sgn = 1.0 if float(col.sum()) >= 0 else -1.0
                col_o = col * sgn
                c = S_hat[:, j] * sgn
                c_std = (c - c.mean()) / c.std()
                g = np.linspace(float(np.percentile(c_std, 0.5)), float(np.percentile(c_std, 99.5)), 350)
                dv = stats.gaussian_kde(c_std, bw_method=1.25 * (len(c_std) ** (-0.2)))(g)
                pk = float(dv.max())
                n_pks = sum(1 for i in range(1, 349) if dv[i] > dv[i - 1] and dv[i] > dv[i + 1] and dv[i] > 0.08 * pk)
                gm = GaussianMixture(n_components=2, n_init=5, random_state=0).fit(c_std.reshape(-1, 1))
                hi = int(np.argmax(gm.means_.ravel()))
                sep = abs(float(gm.means_[0, 0] - gm.means_[1, 0])) / math.sqrt(0.5 * float(gm.covariances_[0, 0, 0] + gm.covariances_[1, 0, 0]))
                sc = (10.0 if (n_pks == 2 and bool(np.all(col_o > 0))) else 0.0) + sep
                if sc > best_score:
                    best_score = sc
                    best_pi = float(gm.weights_[hi])
                    best_p = gm.predict_proba(c_std.reshape(-1, 1))[:, hi]
            occ[t] = 100.0 * best_pi
            p_ica_by_t[t] = best_p
            gm3 = GaussianMixture(n_components=2, covariance_type="full", n_init=5, random_state=0).fit(X_log)
            hi3 = int(np.argmax(gm3.means_.sum(axis=1)))
            p_gmm_hi_by_t[t] = gm3.predict_proba(X_log)[:, hi3]
            M_ols = np.column_stack([np.ones(len(X_log)), X_log[:, 1:]])
            r_w = X_log[:, 0] - M_ols @ np.linalg.lstsq(M_ols, X_log[:, 0], rcond=None)[0]
            gm_w = GaussianMixture(n_components=2, n_init=5, random_state=0).fit(r_w.reshape(-1, 1))
            hi_w = int(np.argmax(gm_w.means_.ravel()))
            p_olsw_by_t[t] = gm_w.predict_proba(r_w.reshape(-1, 1))[:, hi_w]

        # 4b. Independent validation against municipal_occupancy_inspections_2026.json & Resolution PDF
        from pypdf import PdfReader
        pdf_txt = " ".join(
            (p.extract_text() or "") for p in PdfReader(os.path.join(tmp, "Parliamentary_Resolution_2027_Housing_Equalization.pdf")).pages
        ).lower()
        assert "positive metered usage does not establish active occupancy" in " ".join(pdf_txt.split())
        insp = json.load(open(os.path.join(tmp, "municipal_occupancy_inspections_2026.json"), encoding="utf-8"))
        assert len(insp["inspection_blocks"]) == 6
        ica_errs, all_errs, gmm_hi_errs, gmm_lo_errs, olsw_errs = [], [], [], [], []
        for blk in insp["inspection_blocks"]:
            t = blk["treasury"]
            idx = np.array([keys_by_t[t][did] for did in blk["dwelling_ids"]], dtype=int)
            obs = 100.0 * blk["verified_occupied_dwellings"] / blk["inspected_dwellings"]
            ica_errs.append(abs(100.0 * float(p_ica_by_t[t][idx].mean()) - obs))
            all_errs.append(abs(100.0 - obs))
            p_hi = 100.0 * float(p_gmm_hi_by_t[t][idx].mean())
            gmm_hi_errs.append(abs(p_hi - obs))
            gmm_lo_errs.append(abs((100.0 - p_hi) - obs))
            olsw_errs.append(abs(100.0 * float(p_olsw_by_t[t][idx].mean()) - obs))
        ica_mae = float(np.mean(ica_errs))
        assert ica_mae < 2.5 and max(ica_errs) < 5.0, f"Independent ICA block mismatch: MAE={ica_mae:.2f}, max={max(ica_errs):.2f}"
        assert max(all_errs) >= 30.0 and max(gmm_hi_errs) >= 30.0 and max(gmm_lo_errs) >= 30.0 and max(olsw_errs) >= 18.0, "Rivals failed to separate on inspection blocks"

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
            assert abs(ent[t] - ft["entitlement_eur"]) < 0.15, f"Ent mismatch {t}: {ent[t]} vs {ft['entitlement_eur']}"
            assert abs(occ[t] - ft["active_occupancy_pct"]) < 0.05, f"Occ mismatch {t}: {occ[t]} vs {ft['active_occupancy_pct']}"
            assert abs(liab_m - ft["liability_eur_m"]) < 0.15, f"Liab mismatch {t}: {liab_m} vs {ft['liability_eur_m']}"
            assert tc == ft["tier_code"] == mt["assigned_tier_code"], f"Tier mismatch {t}: {tc}"

        print(
            f"VERIFY PASS (independent zero-shared-code recomputation from target.zip, 6-block ICA MAE {ica_mae:.2f} pp): "
            f"Zahodna EUR {D_k['Zahodna Slovenija']*(prim['Zahodna Slovenija']/100)*(occ['Zahodna Slovenija']/100)*ent['Zahodna Slovenija']/1000:.2f}M (Tier II), "
            f"Vzhodna EUR {D_k['Vzhodna Slovenija']*(prim['Vzhodna Slovenija']/100)*(occ['Vzhodna Slovenija']/100)*ent['Vzhodna Slovenija']/1000:.2f}M (Tier III)."
        )


if __name__ == "__main__":
    verify_independent()
