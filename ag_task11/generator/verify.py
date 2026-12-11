#!/usr/bin/env python3
"""Independent zero-shared-code verifier for ag_task11 v3 reading strictly from target.zip and golden.zip."""
from __future__ import annotations

import csv
import datetime as dt
import math
import os
import tempfile
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
REGIONS = ("MADR-CEN", "BARC-CAT", "VALE-LEV", "SEVI-AND", "BILB-EUS", "VIGO-GAL")
SKUS = ("CAPSULE_ESPRESSO", "WHOLE_BEAN_ROAST", "COLD_BREW_RTD")
TIERS = ("HYPERMARKET", "SUPERMARKET", "CONVENIENCE")


def _pdate(raw: str) -> dt.date:
    s = str(raw).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def verify() -> None:
    with tempfile.TemporaryDirectory(prefix="ver_ag11_") as td:
        tdir, gdir = os.path.join(td, "t"), os.path.join(td, "g")
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            zf.extractall(gdir)

        cw = {r["legacy_region_code"].strip(): r["canonical_region_code"].strip()
              for r in csv.DictReader(open(os.path.join(tdir, "region_code_crosswalk.csv"), encoding="utf-8"))}
        norm = lambda c: cw.get(c.strip(), c.strip())

        def _active_rows(fname, sname):
            wb = openpyxl.load_workbook(os.path.join(tdir, fname), data_only=True)
            rows = list(wb[sname].iter_rows(values_only=True))
            hdr = [str(x) for x in rows[0]]
            return [dict(zip(hdr, r)) for r in rows[1:] if r[0] is not None and dict(zip(hdr, r))["status"] == "ACTIVE_2027"]

        roster = {r["region_code"]: r for r in _active_rows("commercial_region_roster_2027.xlsx", "Region_Roster_2027")}
        line = float(next(iter(roster.values()))["authorization_threshold_eur_k"])
        s1p = {r["region_code"]: r for r in _active_rows("ctv_rollout_plan_2027.xlsx", "CTV_Rollout_2027")}
        skuc = {r["sku_code"]: r for r in _active_rows("coffee_sku_cost_schedule_2027.xlsx", "SKU_Cost_Schedule_2027")}
        s2p = {(r["region_code"], r["sku_code"]): r for r in _active_rows("sku_campaign_pricing_plan_2027.xlsx", "Pricing_Plan_2027")}
        s3p = {r["region_code"]: r for r in _active_rows("digital_audience_plan_2027.xlsx", "Digital_Audience_2027")}

        # Step 1: Independent Callaway-Sant'Anna quarterly event-time DiD vs never-treated
        seen1, r1 = set(), []
        for row in csv.DictReader(open(os.path.join(tdir, "ctv_regional_panel_2024_2026.csv"), encoding="utf-8")):
            if row["ctv_obs_id"] in seen1:
                continue
            seen1.add(row["ctv_obs_id"])
            dd = _pdate(row["month_end_date"])
            r1.append((int(row["store_cluster_id"].split("-")[1]), (dd.year - 2024) * 12 + (dd.month - 1),
                       int(row["ctv_active_flag"]), float(row["cluster_margin_eur_k"])))
        cid = np.array([x[0] for x in r1])
        tm = np.array([x[1] for x in r1])
        act = np.array([x[2] for x in r1])
        ym = np.array([x[3] for x in r1])
        t0m = {int(c): (int(np.min(tm[(cid == c) & (act == 1)])) if np.any((cid == c) & (act == 1)) else 999) for c in np.unique(cid)}
        t0v = np.array([t0m[int(c)] for c in cid])
        cpre = {int(c): float(np.mean(ym[(cid == c) & (tm < 3)])) for c in np.unique(cid)}
        dy = np.array([ym[i] - cpre[int(cid[i])] for i in range(len(ym))])
        ctrl_t = np.array([float(np.mean(dy[(tm == t) & (t0v == 999)])) for t in range(36)])
        m_tr = act == 1
        taus = tm[m_tr] - t0v[m_tr]
        eff = dy[m_tr] - ctrl_t[tm[m_tr]]
        qbins = [(0, 2), (3, 5), (6, 8), (9, 11), (12, 14), (15, 17), (18, 20), (21, 999)]
        qvals = [float(np.mean(eff[(taus >= lo) & (taus <= hi)])) for lo, hi in qbins]
        def _qfn(tv):
            for (lo, hi), bv in zip(qbins, qvals):
                if lo <= tv <= hi:
                    return bv
            return qvals[-1]
        c1 = {r: float(int(s1p[r]["planned_ctv_clusters_2027"]) * sum(_qfn(int(s1p[r]["cohort_active_months_jan2027"]) + m) for m in range(12))
                       - float(s1p[r]["annual_ctv_media_fee_eur_k"])) for r in REGIONS}

        # Step 2: Independent 3x3 seasonal log-log cross-price OLS
        seen2, r2 = set(), []
        for row in csv.DictReader(open(os.path.join(tdir, "weekly_sku_price_volume_2024_2026.csv"), encoding="utf-8")):
            if row["pos_row_id"] in seen2:
                continue
            seen2.add(row["pos_row_id"])
            dd = _pdate(row["week_end_date"])
            woy = min(51, (dd - dt.date(dd.year, 1, 7)).days // 7)
            r2.append((norm(row["region_code"]), row["store_tier"], woy, row["sku_code"],
                       float(row["capsule_price_eur"]), float(row["whole_bean_price_eur"]), float(row["cold_brew_price_eur"]),
                       float(row["packs_sold_k"])))
        p0 = np.array([float(skuc[sk]["reference_list_price_eur"]) for sk in SKUS])
        uc = np.array([float(skuc[sk]["unit_variable_cost_eur"]) for sk in SKUS])
        E = np.zeros((3, 3))
        for ji, sk in enumerate(SKUS):
            sub = [x for x in r2 if x[3] == sk]
            n = len(sub)
            X = np.zeros((n, 18 + 2 + 3))
            y = np.zeros(n)
            for i, (rc, tr, wk, _, pc, pb, prtd, qk) in enumerate(sub):
                X[i, REGIONS.index(rc) * 3 + TIERS.index(tr)] = 1.0
                X[i, 18] = math.sin(2.0 * math.pi * (wk % 52) / 52.0)
                X[i, 19] = math.cos(2.0 * math.pi * (wk % 52) / 52.0)
                X[i, 20] = math.log(pc / p0[0])
                X[i, 21] = math.log(pb / p0[1])
                X[i, 22] = math.log(prtd / p0[2])
                y[i] = math.log(qk)
            E[ji] = np.linalg.lstsq(X, y, rcond=None)[0][20:23]
        c2 = {}
        for r in REGIONS:
            q0 = [float(s2p[(r, sk)]["baseline_12wk_packs_k"]) for sk in SKUS]
            p27 = [float(s2p[(r, sk)]["planned_2027_price_eur"]) for sk in SKUS]
            lpr = np.log(np.array(p27) / p0)
            c2[r] = float(sum(q0[j] * math.exp(float(E[j] @ lpr)) * (p27[j] - uc[j]) for j in range(3)))

        # Step 3: Independent arm-calibrated 2-D Gaussian-mixture EM prior-shift
        seen3, r3 = set(), []
        for row in csv.DictReader(open(os.path.join(tdir, "shopper_campaign_panel_2025_2026.csv"), encoding="utf-8")):
            if row["panel_record_id"] in seen3:
                continue
            seen3.add(row["panel_record_id"])
            r3.append((norm(row["region_code"]), 1 if row["campaign_arm"] == "TREATMENT" else 0,
                       float(row["basket_affinity_z"]), float(row["category_velocity_z"]),
                       1 if row["receipt_scan_status"] == "SCANNED" else 0,
                       int(row["reported_adopted_flag"]) if row["reported_adopted_flag"] != "" else -1))
        reg3 = np.array([x[0] for x in r3], dtype=object)
        arm3 = np.array([x[1] for x in r3])
        X3 = np.array([[x[2], x[3]] for x in r3])
        obs3 = np.array([x[4] for x in r3])
        lab3 = np.array([x[5] for x in r3])
        def _lpdf(X, mu, cov):
            inv = np.linalg.inv(cov)
            _, ld = np.linalg.slogdet(cov)
            d = X - mu
            return -0.5 * (2.0 * math.log(2.0 * math.pi) + ld + np.sum((d @ inv) * d, axis=1))
        cal = {}
        for a in (0, 1):
            m1, m0 = (arm3 == a) & (obs3 == 1) & (lab3 == 1), (arm3 == a) & (obs3 == 1) & (lab3 == 0)
            cal[a] = (np.mean(X3[m1], axis=0), np.mean(X3[m0], axis=0), np.cov(X3[m1].T), np.cov(X3[m0].T))
        c3 = {}
        for r in REGIONS:
            pis = []
            for a in (0, 1):
                mu1, mu0, S1, S0 = cal[a]
                Xs = X3[(reg3 == r) & (arm3 == a)]
                ll1, ll0 = _lpdf(Xs, mu1, S1), _lpdf(Xs, mu0, S0)
                pi = 0.25
                for _ in range(80):
                    r1_e = np.exp(ll1 + math.log(pi + 1e-12) - np.maximum(ll1 + math.log(pi + 1e-12), ll0 + math.log(1.0 - pi + 1e-12)))
                    r0_e = np.exp(ll0 + math.log(1.0 - pi + 1e-12) - np.maximum(ll1 + math.log(pi + 1e-12), ll0 + math.log(1.0 - pi + 1e-12)))
                    pi = float(np.clip(np.mean(r1_e / (r1_e + r0_e)), 0.005, 0.995))
                pis.append(pi)
            c3[r] = float((pis[1] - pis[0]) * float(s3p[r]["addressable_households_k"]) * float(s3p[r]["margin_per_adopted_hh_eur"]))

        tot = {r: c1[r] + c2[r] + c3[r] for r in REGIONS}
        tiers = {r: ("AUTHORIZE_ROLLOUT" if tot[r] >= line else "HOLD_CAMPAIGN") for r in REGIONS}

        # Verify against golden Calc-cached Excel workbook and PPTX deck
        wb = openpyxl.load_workbook(os.path.join(gdir, "solterra_2027_campaign_eval_model.xlsx"), data_only=True)
        ws = wb["00_Rollout_Summary"]
        seen_regs = set()
        for row_i in range(6, 12):
            rc = ws.cell(row_i, 2).value
            seen_regs.add(rc)
            assert abs(float(ws.cell(row_i, 5).value) - c1[rc]) < 0.03, f"C1 mismatch {rc}"
            assert abs(float(ws.cell(row_i, 6).value) - c2[rc]) < 0.03, f"C2 mismatch {rc}"
            assert abs(float(ws.cell(row_i, 7).value) - c3[rc]) < 0.03, f"C3 mismatch {rc}"
            assert abs(float(ws.cell(row_i, 8).value) - tot[rc]) < 0.03, f"Total mismatch {rc}"
            assert ws.cell(row_i, 11).value == tiers[rc], f"Call mismatch {rc}"
        assert seen_regs == set(REGIONS), f"Missing regions in workbook: {seen_regs}"

        prs = Presentation(os.path.join(gdir, "solterra_2027_brand_board_deck.pptx"))
        assert len(prs.slides) == 6, f"Expected 6 slides, got {len(prs.slides)}"
        print(f"VERIFY PASS (independent zero-shared-code match from target.zip & golden.zip; tiers={tiers}).")


if __name__ == "__main__":
    verify()
