#!/usr/bin/env python3
"""Independent zip-only verifier for ag_task8 Pass 3 (reads ONLY target.zip and golden.zip; zero imports from core/analysis)."""
import csv
import datetime as dt
import io
import json
import os
import zipfile
import numpy as np
import openpyxl
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")

HUBS = ["BALT-CEN", "ANNA-BAY", "FRED-VAL", "COLU-COR", "SALI-SHR", "HAGE-WST", "ROCK-MET"]


def _pdate(s: str) -> dt.date:
    s = s.strip()
    return dt.datetime.strptime(s, "%m/%d/%Y").date() if "/" in s else dt.datetime.strptime(s, "%Y-%m-%d").date()


def _replay_daily(fills, ehr_all, hosp_stays, init_dose, cutoff):
    fills = sorted(fills, key=lambda x: x[0])
    f1 = fills[0][0]
    n_days = (cutoff - f1).days + 1
    disp = {}
    for fd, units in fills:
        off = (fd - f1).days
        if 0 <= off < n_days:
            disp[off] = disp.get(off, 0.0) + units
    dchg = {}
    for ed, dv in sorted(ehr_all, key=lambda x: x[0]):
        dchg[max(0, (ed - f1).days)] = dv
    paused = set()
    for a, d in hosp_stays:
        for dd in range(max(0, (a - f1).days), min(n_days, (d - f1).days)):
            paused.add(dd)
    pills = 0.0
    dose = float(init_dose)
    cur_g = 0
    max_g = 0
    for day in range(n_days):
        if day in dchg:
            dose = dchg[day]
        if day in disp:
            pills += disp[day]
        if day in paused:
            cur_g = 0
            continue
        if pills >= dose - 1e-9:
            pills -= dose
            cur_g = 0
        elif pills > 1e-9:
            pills = 0.0
            cur_g = 0
        else:
            cur_g += 1
            if cur_g > max_g:
                max_g = cur_g
    return max_g


def verify():
    cutoff = dt.date(2026, 12, 31)
    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        xwalk = {}
        with io.TextIOWrapper(zt.open("hub_code_crosswalk.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                xwalk[r["legacy_branch_code"]] = r["hub_id"]
                xwalk[r["hub_id"]] = r["hub_id"]

        wb6 = openpyxl.load_workbook(io.BytesIO(zt.read("ndc_dosing_payer_schedule.xlsx")), data_only=True)
        ws_h = wb6["Hub_Payer_Schedule_2027"]
        hh = [c.value for c in next(ws_h.iter_rows(min_row=1, max_row=1))]
        copay = {}
        for row in ws_h.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            d = dict(zip(hh, row))
            if d["schedule_status"] == "ACTIVE":
                copay[d["hub_id"]] = int(d["payer_copay_tier"])
        assert len(copay) == 7

        ws_n = wb6["NDC_Dosing_Schedule"]
        hn = [c.value for c in next(ws_n.iter_rows(min_row=1, max_row=1))]
        ndc_dose = {}
        for row in ws_n.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            d = dict(zip(hn, row))
            if d["schedule_status"] == "ACTIVE":
                ndc_dose[d["ndc_code"]] = float(d["standard_daily_units"])

        claims = {}
        pt_hub = {}
        pt_ndc = {}
        with io.TextIOWrapper(zt.open("pharmacy_dispense_claims_2025_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                pid = r["patient_id"]
                pt_hub[pid] = xwalk[r["branch_code"]]
                pt_ndc[pid] = r["ndc_code"]
                claims.setdefault(pid, []).append((_pdate(r["fill_date"]), float(r["units_dispensed"])))

        # Replay ALL EHR rows chronologically (including MAINTAIN!)
        ehr = {}
        with io.TextIOWrapper(zt.open("ehr_prescribing_titrations_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ehr.setdefault(r["patient_id"], []).append((_pdate(r["encounter_date"]), float(r["prescribed_daily_units"])))

        hosp = {}
        with io.TextIOWrapper(zt.open("inpatient_ed_admissions_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["care_setting"] == "INPATIENT_WARD":
                    hosp.setdefault(r["patient_id"], []).append((_pdate(r["admit_date"]), _pdate(r["discharge_date"])))

        ar = json.loads(zt.read("autorefill_rts_log_2026.json").decode("utf-8"))
        auto = {r["patient_id"]: (1 if r["auto_refill_status"] == "ENROLLED" else 0) for r in ar["records"]}

        # 1. Exact patient-day pill stock-flow replay (S1)
        sf_cont = {}
        hub_n = {h: 0 for h in HUBS}
        for pid, fls in claims.items():
            hub_n[pt_hub[pid]] += 1
            max_g = _replay_daily(fls, ehr.get(pid, []), hosp.get(pid, []), ndc_dose[pt_ndc[pid]], cutoff)
            sf_cont[pid] = 1 if max_g < 60 else 0
        c1 = {h: 100.0 * float(np.mean([sf_cont[p] for p in claims if pt_hub[p] == h])) for h in HUBS}

        # 2. Filter D4a strictly to verified sf_cont == 0 physical gaps, derive duration from operational dates, fit Weibull PH MLE (S2)
        spells = []
        with io.TextIOWrapper(zt.open("post_gap_outreach_register_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                pid = r["patient_id"]
                if sf_cont[pid] == 0:
                    h = xwalk[r["branch_code"]]
                    ad = _pdate(r["alert_date"])
                    fu = float(min(180, (cutoff - ad).days))
                    ov = 1 if r["navigator_contacted"] == "YES" else 0
                    ev = 1 if r["reinitiated_in_window"] == "YES" else 0
                    obs = float((_pdate(r["reinitiation_date"]) - ad).days) if ev == 1 else fu
                    spells.append((h, pid, ov, copay[h], obs, ev))

        t_v = np.maximum(0.5, np.array([s[4] for s in spells]))
        ev_v = np.array([s[5] for s in spells], dtype=float)
        X2 = np.column_stack([np.ones(len(t_v)), [s[2] for s in spells], [s[3] - 1 for s in spells]])

        def nll_w(pv):
            b, k = pv[:3], float(np.exp(pv[3]))
            eta = np.clip(X2 @ b, -12.0, 2.0)
            lt = np.log(t_v)
            u = np.clip(k * (eta + lt), -20.0, 15.0)
            eu = np.exp(u)
            ll = ev_v * (np.log(k) - lt + u) - eu
            wg = k * (ev_v - eu)
            return -float(np.sum(ll)), -np.append(X2.T @ wg, float(np.sum(ev_v + wg * (eta + lt))))

        sol2 = minimize(nll_w, x0=np.array([-6.0, 1.4, -0.5, 0.2]), jac=True, method="BFGS")
        b2, k2 = sol2.x[:3], float(np.exp(sol2.x[3]))
        c2 = {}
        for h in HUBS:
            sp_h = [s for s in spells if s[0] == h]
            rec = sum(1.0 - float(np.exp(-((np.exp(b2[0] + b2[1] * s[2] + b2[2] * (s[3] - 1)) * 180.0) ** k2))) for s in sp_h)
            c2[h] = 100.0 * rec / float(hub_n[h])

        # 3. Fit S3 Logistic GLM streak decay evaluated at consecutive fill 12 normalized by network manual baseline
        labs = []
        with io.TextIOWrapper(zt.open("drug_trough_lab_panels_2026.tsv"), encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["lab_context"] == "ROUTINE_MONITORING":
                    labs.append((
                        xwalk[r["branch_code"]],
                        auto[r["patient_id"]],
                        int(r["fill_streak_num"]),
                        1 if float(r["trough_level_ng_ml"]) >= 10.0 else 0,
                    ))
        p_man = float(np.mean([l[3] for l in labs if l[1] == 0]))
        c3 = {}
        for h in HUBS:
            sub = [l for l in labs if l[0] == h and l[1] == 1]
            kk = np.array([l[2] for l in sub], dtype=float)
            yy = np.array([l[3] for l in sub], dtype=float)
            X3 = np.column_stack([np.ones(len(kk)), kk])

            def nll3(b):
                z = np.clip(X3 @ b, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                return float(np.sum(np.logaddexp(0.0, z) - yy * z)), X3.T @ (p - yy)

            sol3 = minimize(nll3, x0=np.array([3.1, -0.15]), jac=True, method="BFGS")
            p12 = float(1.0 / (1.0 + np.exp(-(sol3.x[0] + sol3.x[1] * 12.0))))
            ac_sh = float(np.mean([sf_cont[p] * auto[p] for p in claims if pt_hub[p] == h]))
            c3[h] = 100.0 * ac_sh * max(0.0, 1.0 - p12 / p_man)

        tot = {h: c1[h] + c2[h] - c3[h] for h in HUBS}
        tot_n = float(sum(hub_n.values()))
        net_pts = float(sum(hub_n[h] * tot[h] / 100.0 for h in HUBS))
        net_pct = 100.0 * net_pts / tot_n
        spread = 0.5 * (c3["ROCK-MET"] + c3["BALT-CEN"]) - c3["SALI-SHR"]

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        names = sorted(zg.namelist())
        assert names == [
            "chesapeake_adherence_briefing_2027.pptx",
            "chesapeake_adherence_reconciliation_2027.xlsx",
            "chesapeake_persistence_funnel_2027.csv",
        ], f"Unexpected golden.zip contents: {names}"
        with io.TextIOWrapper(zg.open("chesapeake_persistence_funnel_2027.csv"), encoding="utf-8") as f:
            csv_rows = {r["hub_id"]: r for r in csv.DictReader(f)}
        for h in HUBS:
            assert abs(float(csv_rows[h]["true_12mo_persistence_pct"]) - tot[h]) < 0.02, f"CSV mismatch on {h}"
        assert abs(float(csv_rows["NETWORK"]["true_12mo_persistence_pct"]) - net_pct) < 0.02, "CSV network mismatch"

    with open(SUBMISSION_MD, encoding="utf-8") as f:
        sub = f.read()
    for h in HUBS:
        assert f"{tot[h]:.2f}%" in sub, f"Independent {h}={tot[h]:.2f}% missing in submission.md"
    assert f"{net_pct:.2f}%" in sub, f"Independent network {net_pct:.2f}% missing"
    assert f"{spread:.2f} pp" in sub, f"Independent spread {spread:.2f} pp missing"

    print(
        f"PASS ag_task8 Pass 3 independent verify.py: C1_ANNA={c1['ANNA-BAY']:.2f}%, C2_FRED={c2['FRED-VAL']:.2f}%, "
        f"C3_SPREAD={spread:.2f}pp, Net={net_pct:.2f}% ({net_pts:.0f}/4,200 pts)."
    )


if __name__ == "__main__":
    verify()
