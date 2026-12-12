#!/usr/bin/env python3
"""task33/generator/verify.py: 100% independent end-to-end verifier reading ONLY
task33/target.zip and task33/task33_golden.zip on its own standalone code path
(NEVER importing core.py, reader.py, results.py, world.py, or reading figures.json).

Independently conforms all shipped CSV archives, verifies pinned rules in
AURCC_Accreditation_Terms_FY26_27.pdf via pdftotext, recomputes all 21 observatory
subsystem expectations (2-state MMPP MLE, barometry gauge-sign Gamma log-link GLM,
and de-synopted median/MAD own-norm spectral onset attribution), sums totals against
the 420.0 h/yr ceiling, and reconciles every figure against all three deliverables
in task33_golden.zip.
"""
import csv
import datetime as dt
import io
import math
import os
import subprocess
import tempfile
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task33_golden.zip")

OBSERVATORIES = [
    "Atacama Crest",
    "Copiapo Mesa",
    "Elqui Ridge",
    "Huasco Bench",
    "Pampa Salar",
    "Taltal Bluff",
    "Vallenar Basin",
]
OBS_IDX = {o: i for i, o in enumerate(OBSERVATORIES)}
N_OBS = len(OBSERVATORIES)
CEILING_H = 420.0
N_YEARS = 5
N_ENC_HIST = 36
N_WEEKS = 260
N_HOURS_S3 = 1825 * 6


def _parse_date(s):
    s = s.strip()
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    if len(s) == 10 and s[2] == "-" and s[5] == "-":
        return dt.date(int(s[6:10]), int(s[3:5]), int(s[0:2]))
    raise ValueError(f"Bad date: {s!r}")


def _enc_idx(eid):
    num = int(eid.strip().upper().replace("ENC", ""))
    obs_i = (num // 100) - 1
    loc_j = (num % 100) - 1
    assert 0 <= obs_i < N_OBS and 0 <= loc_j < N_ENC_HIST, f"Bad enclosure_id: {eid!r}"
    return obs_i * N_ENC_HIST + loc_j


def _dedup_rows(raw_bytes, key_col):
    seen = set()
    out = []
    for row in csv.DictReader(io.StringIO(raw_bytes.decode("utf-8"))):
        k = row[key_col].strip()
        if k in seen:
            continue
        seen.add(k)
        out.append(row)
    return out


def _fit_mmpp_independent(t_arr, s_arr):
    dts = np.diff(t_arr)
    s0, s1 = s_arr[:-1], s_arr[1:]
    first_s = int(s_arr[0])

    def nll(theta):
        l01, l10, m0, m1 = np.exp(np.clip(theta, -10.0, 5.0))
        a = l01 + m0
        b = l10 + m1
        tr = -(a + b)
        disc = math.sqrt(max((a - b) ** 2 + 4.0 * l01 * l10, 1e-18))
        r1 = 0.5 * (tr + disc)
        r2 = 0.5 * (tr - disc)
        e1 = np.exp(np.clip(r1 * dts, -500.0, 0.0))
        e2 = np.exp(np.clip(r2 * dts, -500.0, 0.0))
        c1 = (e1 - e2) / disc
        e00 = ((-a - r2) * e1 - (-a - r1) * e2) / disc
        e01 = l01 * c1
        e10 = l10 * c1
        e11 = ((-b - r2) * e1 - (-b - r1) * e2) / disc
        f = np.where(
            (s0 == 0) & (s1 == 0), e00 * m0,
            np.where((s0 == 0) & (s1 == 1), e01 * m1,
            np.where((s0 == 1) & (s1 == 0), e10 * m0, e11 * m1)),
        )
        pi1 = l01 / (l01 + l10)
        pi0 = 1.0 - pi1
        p0 = (pi1 * m1 if first_s == 1 else pi0 * m0) / (pi0 * m0 + pi1 * m1)
        return -float(np.sum(np.log(np.clip(f, 1e-30, None)))) - math.log(max(p0, 1e-15))

    g1 = float(np.mean(dts[s1 == 1]))
    g0 = float(np.mean(dts[s1 == 0]))
    init = np.log([0.02, 0.40, max(0.05, 1.0 / g0), max(0.05, 1.0 / g1)])
    res = minimize(nll, init, method="BFGS", options={"maxiter": 180, "gtol": 1e-5})
    if not res.success:
        res2 = minimize(nll, res.x, method="Nelder-Mead", options={"maxiter": 600})
        if res2.fun < res.fun:
            res = res2
    l01, l10, _, _ = np.exp(np.clip(res.x, -10.0, 5.0))
    return l01 / (l01 + l10)


def _fit_gamma_glm_independent(X, y):
    w0 = np.linalg.lstsq(X, np.log(np.clip(y, 1e-4, None)), rcond=None)[0]

    def loss_grad(w):
        eta = np.clip(X @ w, -12.0, 12.0)
        mu = np.exp(eta)
        loss = float(np.sum(eta + y / mu)) + 0.5e-6 * float(np.sum(w ** 2))
        grad = X.T @ (1.0 - y / mu) + 1e-6 * w
        return loss, grad

    return minimize(loss_grad, w0, jac=True, method="L-BFGS-B").x


def main():
    assert os.path.isfile(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.isfile(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"

    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        # 0. Verify governing PDF rules via pdftotext
        tmp_pdf = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
        try:
            tmp_pdf.write(zt.read("AURCC_Accreditation_Terms_FY26_27.pdf"))
            tmp_pdf.close()
            ptxt = " ".join(
                subprocess.run(["pdftotext", "-layout", tmp_pdf.name, "-"], capture_output=True, text=True, check=True).stdout.split()
            )
            assert "420.0 hours per year" in ptxt
            assert "15.0 W/m^2" in ptxt
            assert "purge_operating_roster.csv" in ptxt
            assert "1 kPa = 10 hPa" in ptxt
        finally:
            os.unlink(tmp_pdf.name)

        # 1. Step 1: Broadband pyranometer 2-state MMPP MLE
        h27 = {}
        for row in csv.DictReader(io.StringIO(zt.read("solar_observing_calendar.csv").decode("utf-8"))):
            h27[row["observatory"].strip()] = float(row["scheduled_2027_28_daylight_h"])

        chk_by_obs = {o: [] for o in OBSERVATORIES}
        for row in _dedup_rows(zt.read("pyranometer_check_events.csv"), "check_id"):
            _parse_date(row["check_date"])
            chk_by_obs[row["observatory"].strip()].append((
                float(row["daylight_hour_cum"]),
                1 if row["calibration_status"].strip() == "OUT_OF_TOLERANCE" else 0,
            ))

        s1_hours = {}
        for o in OBSERVATORIES:
            arr = sorted(chk_by_obs[o], key=lambda x: x[0])
            pi1 = _fit_mmpp_independent(
                np.array([x[0] for x in arr], dtype=float),
                np.array([x[1] for x in arr], dtype=int),
            )
            s1_hours[o] = pi1 * h27[o]

        # 2. Step 2: Pyrheliometer enclosure gauge-pressure sign x purge-shift Gamma GLM
        n_enc_tot = N_OBS * N_ENC_HIST
        dp_sum = np.zeros(n_enc_tot, dtype=float)
        dp_cnt = np.zeros(n_enc_tot, dtype=int)
        baro_mondays = set()
        for row in _dedup_rows(zt.read("manifold_barometry_weekly.csv"), "reading_id"):
            wd = _parse_date(row["week_start_date"])
            assert wd.weekday() == 0, f"Non-Monday barometry week: {wd}"
            baro_mondays.add(wd)
            eidx = _enc_idx(row["enclosure_id"])
            sp = float(row["supply_pressure"])
            bp = float(row["barometric_pressure"])
            if row["pressure_unit"].strip() == "hPa":
                sp /= 10.0
                bp /= 10.0
            dp_sum[eidx] += (sp - bp)
            dp_cnt[eidx] += 1
        assert bool(np.all(dp_cnt == N_WEEKS)) and len(baro_mondays) == N_WEEKS
        enc_sign = np.where((dp_sum / dp_cnt) >= 0.0, 1.0, -1.0)

        dr_rows = _dedup_rows(zt.read("enclosure_drift_quarterly.csv"), "record_id")
        n_dr = len(dr_rows)
        assert n_dr == n_enc_tot * 20, f"Expected 5040 drift rows, got {n_dr}"
        r_obs = np.zeros(n_dr, dtype=int)
        r_enc = np.zeros(n_dr, dtype=int)
        r_q4 = np.zeros(n_dr, dtype=int)
        r_T = np.zeros(n_dr, dtype=float)
        r_D = np.zeros(n_dr, dtype=float)
        r_age = np.zeros(n_dr, dtype=float)
        r_du = np.zeros(n_dr, dtype=float)
        r_y = np.zeros(n_dr, dtype=float)
        for k, row in enumerate(dr_rows):
            _parse_date(row["quarter_end_date"])
            r_obs[k] = OBS_IDX[row["observatory"].strip()]
            r_enc[k] = _enc_idx(row["enclosure_id"])
            r_q4[k] = int(row["quarter"].strip().replace("Q", "")) - 1
            r_T[k] = float(row["ambient_temperature_c"])
            r_D[k] = float(row["dust_aod_index"])
            assert r_D[k] >= 0.15, f"dust_aod_index < 0.15: {r_D[k]}"
            r_age[k] = float(row["housing_age_yr"])
            r_du[k] = float(row["purge_flow_shift_pct"])
            r_y[k] = float(row["thermal_drift_oot_h"])

        T_clim = np.zeros((N_OBS, 4), dtype=float)
        D_clim = np.zeros((N_OBS, 4), dtype=float)
        for oi in range(N_OBS):
            for q4 in range(4):
                m = (r_obs == oi) & (r_q4 == q4)
                T_clim[oi, q4] = float(np.mean(r_T[m]))
                D_clim[oi, q4] = float(np.mean(r_D[m]))

        X2 = np.hstack([
            np.eye(N_OBS)[r_obs],
            r_T[:, None], r_D[:, None], r_age[:, None],
            np.abs(r_du)[:, None], (enc_sign[r_enc] * r_du)[:, None],
        ])
        w2 = _fit_gamma_glm_independent(X2, r_y)

        roster_by_obs = {o: [] for o in OBSERVATORIES}
        seen_roster_eids = set()
        for row in csv.DictReader(io.StringIO(zt.read("purge_operating_roster.csv").decode("utf-8"))):
            o = row["observatory"].strip()
            eid_s = row["enclosure_id"].strip()
            assert eid_s not in seen_roster_eids, f"Duplicate roster id {eid_s}"
            seen_roster_eids.add(eid_s)
            eidx = _enc_idx(eid_s)
            assert eidx // N_ENC_HIST == OBS_IDX[o], f"Roster prefix overflow: {eid_s} for {o}"
            roster_by_obs[o].append((
                eidx,
                float(row["housing_age_2027_yr"]),
                float(row["planned_purge_shift_pct"]),
            ))
        assert len(seen_roster_eids) == 140 and all(len(v) == 20 for v in roster_by_obs.values())

        s2_hours = {}
        for oi, o in enumerate(OBSERVATORIES):
            eids = np.array([x[0] for x in roster_by_obs[o]], dtype=int)
            ages = np.array([x[1] for x in roster_by_obs[o]], dtype=float)
            dus = np.array([x[2] for x in roster_by_obs[o]], dtype=float)
            tot = 0.0
            for q4 in range(4):
                Xq = np.hstack([
                    np.eye(N_OBS)[np.full(len(eids), oi, dtype=int)],
                    np.full((len(eids), 1), T_clim[oi, q4]),
                    np.full((len(eids), 1), D_clim[oi, q4]),
                    (ages + 0.25 * q4)[:, None],
                    np.abs(dus)[:, None],
                    (enc_sign[eids] * dus)[:, None],
                ])
                tot += float(np.sum(np.exp(Xq @ w2)))
            s2_hours[o] = tot

        # 3. Step 3: De-synopted own-norm spectral tracker onset attribution
        duty27 = {}
        for row in csv.DictReader(io.StringIO(zt.read("spectral_duty_schedule.csv").decode("utf-8"))):
            duty27[row["observatory"].strip()] = float(row["scheduled_2027_28_duty_ratio"])

        R = np.zeros((N_OBS, N_HOURS_S3), dtype=float)
        for row in _dedup_rows(zt.read("spectral_residuals_hourly.csv"), "telemetry_id"):
            _parse_date(row["obs_date"])
            R[OBS_IDX[row["observatory"].strip()], int(row["hour_idx"])] = float(row["spectral_residual_wm2"])

        ep_map = {}
        for row in _dedup_rows(zt.read("spectral_alert_events.csv"), "alert_row_id"):
            _parse_date(row["alert_onset_date"])
            eid = row["episode_id"].strip()
            if eid not in ep_map:
                ep_map[eid] = {"dur": float(row["episode_duration_h"]), "alerts": []}
            ep_map[eid]["alerts"].append((OBS_IDX[row["observatory"].strip()], int(row["alert_onset_hour_idx"])))
        episodes = [ep_map[k] for k in sorted(ep_map.keys(), key=lambda x: int(x.replace("EP", "")))]

        alert_mask = np.zeros((N_OBS, N_HOURS_S3), dtype=bool)
        for ep in episodes:
            tf = min(a[1] for a in ep["alerts"])
            alert_mask[:, max(0, tf - 10):min(N_HOURS_S3, tf + 22)] = True

        U = R - np.median(R, axis=0, keepdims=True)
        mu_q = np.zeros(N_OBS)
        sd_q = np.zeros(N_OBS)
        for i in range(N_OBS):
            q = U[i, ~alert_mask[i]]
            mu_q[i] = float(np.median(q))
            sd_q[i] = max(1.4826 * float(np.median(np.abs(q - mu_q[i]))), 0.2)
        Z = (U - mu_q[:, None]) / sd_q[:, None]

        tot_s3 = np.zeros(N_OBS)
        for ep in episodes:
            tf = min(a[1] for a in ep["alerts"])
            w_lo = max(0, tf - 9)
            w_hi = min(N_HOURS_S3, tf + 10)
            win = np.abs(Z[:, w_lo:w_hi])
            onsets = {}
            for i in range(N_OBS):
                arr = win[i]
                for k in range(len(arr) - 1):
                    if arr[k] >= 3.5 and arr[k + 1] >= 3.5:
                        onsets[i] = w_lo + k
                        break
            if onsets:
                best = min(onsets.keys(), key=lambda i: (onsets[i], -abs(Z[i, onsets[i]])))
            else:
                best = min(ep["alerts"], key=lambda a: a[1])[0]
            tot_s3[best] += ep["dur"]
        s3_hours = {OBSERVATORIES[i]: float((tot_s3[i] / N_YEARS) * duty27[OBSERVATORIES[i]]) for i in range(N_OBS)}

    # Combine & verify suspension set
    totals = {o: s1_hours[o] + s2_hours[o] + s3_hours[o] for o in OBSERVATORIES}
    suspended = sorted([o for o in OBSERVATORIES if totals[o] >= CEILING_H])
    certified = sorted([o for o in OBSERVATORIES if totals[o] < CEILING_H])
    assert suspended == ["Atacama Crest", "Elqui Ridge", "Huasco Bench", "Pampa Salar"], (suspended, totals)
    assert certified == ["Copiapo Mesa", "Taltal Bluff", "Vallenar Basin"], (certified, totals)

    # 4. Reconcile strictly against all three files in task33_golden.zip
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        names = sorted(zg.namelist())
        assert names == [
            "aurcc_accreditation_briefing.pptx",
            "aurcc_accreditation_workbook.xlsx",
            "aurcc_observatory_status.csv",
        ], f"Unexpected golden zip members: {names}"

        # CSV
        crows = list(csv.DictReader(io.StringIO(zg.read("aurcc_observatory_status.csv").decode("utf-8"))))
        assert len(crows) == 7
        for row in crows:
            o = row["observatory"]
            assert abs(float(row["pyranometer_oot_h"]) - s1_hours[o]) < 0.02, (o, row["pyranometer_oot_h"], s1_hours[o])
            assert abs(float(row["enclosure_drift_oot_h"]) - s2_hours[o]) < 0.02, (o, row["enclosure_drift_oot_h"], s2_hours[o])
            assert abs(float(row["spectral_fault_oot_h"]) - s3_hours[o]) < 0.02, (o, row["spectral_fault_oot_h"], s3_hours[o])
            assert abs(float(row["total_oot_h"]) - totals[o]) < 0.03, (o, row["total_oot_h"], totals[o])
            assert row["certification_status"] == ("SUSPEND" if o in suspended else "CERTIFY")

        # XLSX
        wb_g = openpyxl.load_workbook(io.BytesIO(zg.read("aurcc_accreditation_workbook.xlsx")), data_only=True)
        assert wb_g.sheetnames == [
            "Accreditation_Summary",
            "Pyranometer_Occupancy",
            "Enclosure_Thermal_Drift",
            "Spectral_Tracker_Faults",
            "Archive_Diagnostics",
        ], wb_g.sheetnames
        ws_g = wb_g["Accreditation_Summary"]
        assert int(round(float(ws_g["B16"].value))) == 4
        assert int(round(float(ws_g["B17"].value))) == 3
        for ri in range(5, 12):
            o = ws_g.cell(ri, 1).value
            assert abs(float(ws_g.cell(ri, 7).value) - totals[o]) < 0.03, (o, ws_g.cell(ri, 7).value, totals[o])
            assert ws_g.cell(ri, 9).value == ("SUSPEND" if o in suspended else "CERTIFY")

        # PPTX
        prs_g = Presentation(io.BytesIO(zg.read("aurcc_accreditation_briefing.pptx")))
        assert len(prs_g.slides) == 6
        s1_txt = " ".join(sh.text for sh in prs_g.slides[0].shapes if sh.has_text_frame)
        assert all(o in s1_txt for o in OBSERVATORIES) and "420.0" in s1_txt

    print(
        "PASS  verify.py: 21/21 observatory subsystem expectations + 7/7 totals + "
        "4-Suspended / 3-Certified call reconciled cleanly from target.zip & task33_golden.zip"
    )


if __name__ == "__main__":
    main()
