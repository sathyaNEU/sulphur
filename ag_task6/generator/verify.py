#!/usr/bin/env python3
"""Zero-shared-code independent verifier for ag_task6 v2 from target.zip and golden.zip."""
import csv
import json
import os
import subprocess
import tempfile
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")

CLUSTERS = ["TROND-MAR", "ORDA-MET", "STEI-AGR", "VERD-FAB", "STJO-LOG", "NAMS-FOR"]
TIERS = ["MICRO_LOCAL", "MID_DOMESTIC", "LARGE_EXPORTER"]


def verify():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="ver_ag6_t_") as td, tempfile.TemporaryDirectory(prefix="ver_ag6_g_") as gd:
        with zipfile.ZipFile(TARGET_ZIP) as zt: zt.extractall(td)
        with zipfile.ZipFile(GOLDEN_ZIP) as zg: zg.extractall(gd)

        xw = {}
        with open(os.path.join(td, "cluster_code_crosswalk.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f): xw[r["legacy_cluster_code"].strip()] = r["canonical_cluster_code"].strip()
        canon = lambda c: xw.get(c.strip(), c.strip())

        wb_p = openpyxl.load_workbook(os.path.join(td, "cluster_renewal_proposals_2027.xlsx"), data_only=True)
        ws_p = wb_p["Cluster_Renewal_Proposals"]; hp = [c.value for c in ws_p[1]]
        plan = {}
        for row in ws_p.iter_rows(min_row=2, values_only=True):
            if not row[0]: continue
            d = dict(zip(hp, row))
            if d["status"] == "PROPOSED_2027":
                plan[canon(d["cluster_code"])] = d
                lr, lt = float(d["full_renewal_threshold_nok_m"]), float(d["transition_threshold_nok_m"])

        # Step 1
        wb_m = openpyxl.load_workbook(os.path.join(td, "cluster_firm_register_2027.xlsx"), data_only=True)
        ws_m = wb_m["Eligible_Grant_Mix_2027"]; hm = [c.value for c in ws_m[1]]
        mix = {}
        for row in ws_m.iter_rows(min_row=2, values_only=True):
            if not row[0]: continue
            d = dict(zip(hm, row))
            if d["status"] == "PROPOSED_2027":
                mix[canon(d["cluster_code"])] = [int(d["micro_local_firms_2027"]), int(d["mid_domestic_firms_2027"]), int(d["large_exporter_firms_2027"])]
        seen1, yr1, tr1, ag1, em1, d1, y1 = set(), [], [], [], [], [], []
        with open(os.path.join(td, "sme_modernization_grant_panel_2023_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["grant_obs_id"] in seen1: continue
                seen1.add(r["grant_obs_id"])
                yr1.append(int(r["fiscal_year"])); tr1.append(TIERS.index(r["firm_size_tier"].strip()))
                ag1.append(float(r["firm_age_years"])); em1.append(float(r["employees_fte"]))
                d1.append(1.0 if r["grant_award_status"].strip() == "AWARDED" else 0.0); y1.append(float(r["annual_value_added_knok"]))
        yr1, tr1, ag1, em1, d1, y1 = map(np.array, (yr1, tr1, ag1, em1, d1, y1))
        taus = {}
        for g in range(3):
            mg = tr1 == g; ag, em, dg = ag1[mg] - np.mean(ag1[mg]), em1[mg] - np.mean(em1[mg]), d1[mg]
            X = np.column_stack([np.ones(len(dg)), dg, ag, em, dg * ag, dg * em] + [(yr1[mg] == yv).astype(float) for yv in range(2024, 2027)])
            taus[g] = float(np.linalg.lstsq(X, y1[mg], rcond=None)[0][1])
        s1_v = {c: sum(mix[c][g] * taus[g] for g in range(3)) / 1000.0 for c in CLUSTERS}

        # Step 2
        wb_s2 = openpyxl.load_workbook(os.path.join(td, "stabilization_eligibility_2027.xlsx"), data_only=True)
        ws_s2 = wb_s2["Eligible_Firms_2027"]; hs2 = [c.value for c in ws_s2[1]]
        sc2 = defaultdict(list)
        for row in ws_s2.iter_rows(min_row=2, values_only=True):
            if not row[0]: continue
            d = dict(zip(hs2, row)); sc2[canon(d["cluster_code"])].append(float(d["capital_intensity_index"]))
        seen2, f2 = set(), {}
        with open(os.path.join(td, "stabilization_credit_quarterly_panel_2024_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["panel_obs_id"] in seen2: continue
                seen2.add(r["panel_obs_id"])
                o = r["org_number"].strip(); qi = int(r["quarter_index"])
                if o not in f2: f2[o] = {"cap": float(r["capital_intensity_index"]), "sc": float(r["baseline_dip_score"]), "D": 0.0, "y": {}}
                if r["credit_program_status"].strip() == "ENROLLED": f2[o]["D"] = 1.0
                f2[o]["y"][qi] = float(r["quarterly_value_added_knok"])
        ks = sorted(f2); ym = np.array([[f2[o]["y"][t] for t in range(10)] for o in ks])
        cap = np.array([f2[o]["cap"] for o in ks]); sc = np.array([f2[o]["sc"] for o in ks]); D2 = np.array([f2[o]["D"] for o in ks])
        yp = np.mean(ym[:, 5:], axis=1); x = sc + 0.07; m = np.abs(x) <= 0.14
        sw = np.sqrt(np.maximum(1e-4, 1.0 - np.abs(x[m]) / 0.14))
        X2 = np.column_stack([
            np.ones(np.sum(m)), D2[m], cap[m], D2[m] * cap[m],
            x[m], D2[m] * x[m], cap[m] * x[m], D2[m] * cap[m] * x[m],
            0.5 * (ym[m, 0] + ym[m, 1]), ym[m, 2], 0.5 * (ym[m, 3] + ym[m, 4]),
        ])
        b2 = np.linalg.lstsq(X2 * sw[:, None], yp[m] * sw, rcond=None)[0]
        s2_v = {c: float(np.sum(4.0 * (b2[1] + b2[3] * np.array(sc2[c]))) / 1000.0) for c in CLUSTERS}

        # Step 3
        est, e2i = [], {}
        with open(os.path.join(td, "catchment_market_structure_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                idx = len(est); e2i[r["establishment_id"].strip()] = idx
                est.append({"id": idx, "role": r["catchment_role"].strip(), "paired": r["paired_establishment_id"].strip(), "loc": float(r["local_market_share"]), "am": 999})
        with open(os.path.join(td, "voucher_rollout_schedule_2025_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ei = e2i[r["establishment_id"].strip()]; am = int(r["activation_month_index"]); est[ei]["am"] = am
                if est[ei]["paired"]: est[e2i[est[ei]["paired"]]]["am"] = am
        seen3, ea, ma, sa = set(), [], [], []
        with open(os.path.join(td, "export_voucher_establishment_sales_2023_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["sales_obs_id"] in seen3: continue
                seen3.add(r["sales_obs_id"])
                ea.append(e2i[r["establishment_id"].strip()]); ma.append(int(r["month_index"])); sa.append(float(r["monthly_vat_value_added_knok"]))
        ea, ma, sa = np.array(ea), np.array(ma), np.array(sa)
        roles = np.array([est[i]["role"] for i in ea])
        dc = {mv: float(np.mean(sa[(roles == "DISTANT_CONTROL") & (ma == mv)])) for mv in range(48)}
        sadj = sa - np.array([dc[int(mv)] for mv in ma])
        rl, nl, nloc = [], [], []
        for e in est:
            if e["role"] == "DISTANT_CONTROL": continue
            me = ea == e["id"]; mse = ma[me].astype(float); tre = (mse >= e["am"]).astype(float)
            lift = float(np.linalg.lstsq(np.column_stack([np.ones(len(mse)), mse, tre]), sadj[me], rcond=None)[0][-1])
            if e["role"] == "RECIPIENT": rl.append(lift)
            else: nl.append(-lift); nloc.append(e["loc"])
        gm = float(np.mean(rl)); nl, nloc = np.array(nl), np.array(nloc)
        cs = float(np.dot(nloc, nl) / np.dot(nloc, nloc))
        s3_v = {c: float(int(plan[c]["planned_2027_voucher_estabs"]) * 12.0 * (gm - cs * float(plan[c]["cluster_local_market_share"])) / 1000.0) for c in CLUSTERS}

        tot_v = {c: s1_v[c] + s2_v[c] + s3_v[c] for c in CLUSTERS}
        tier_v = {c: ("FULL_RENEWAL" if tot_v[c] >= lr else ("TRANSITION" if tot_v[c] >= lt else "SUNSET")) for c in CLUSTERS}

        g_xlsx = os.path.join(gd, "treb_2027_cluster_renewal_model.xlsx")
        subprocess.run(["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, g_xlsx], check=True, capture_output=True)
        wb_c = openpyxl.load_workbook(os.path.join(td, os.path.basename(g_xlsx)), data_only=True)
        ws = wb_c["Renewal_Summary"]
        for r in range(7, 13):
            c = ws[f"B{r}"].value
            assert abs(float(ws[f"D{r}"].value) - s1_v[c]) < 0.03, f"S1 mismatch {c}"
            assert abs(float(ws[f"E{r}"].value) - s2_v[c]) < 0.03, f"S2 mismatch {c}"
            assert abs(float(ws[f"F{r}"].value) - s3_v[c]) < 0.03, f"S3 mismatch {c}"
            assert abs(float(ws[f"G{r}"].value) - tot_v[c]) < 0.05, f"Total mismatch {c}"
            assert ws[f"J{r}"].value == tier_v[c] == fig["call_tiers"][c], f"Tier mismatch {c}"
        print(f"VERIFY PASS (independent zero-shared-code match from target.zip & golden.zip; tiers={tier_v}).")


if __name__ == "__main__":
    verify()
