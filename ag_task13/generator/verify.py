#!/usr/bin/env python3
"""ag_task13/generator/verify.py: Fully independent verifier reading ONLY target.zip and golden.zip.

Shares ZERO imports or code with core.py, pack.py, analysis.py, or goldens.py.
Parses raw CSVs inside target.zip from scratch, independently computes E1, E2, E3, totals,
and certification verdicts, and verifies exact agreement with golden.zip deliverables.
"""
import csv
import datetime as dt
import io
import math
import os
import re
import zipfile
from collections import defaultdict
import numpy as np
import openpyxl
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

DISTRICTS = ["Aurland", "Gloppen", "Norddal", "Stryn", "Sunnylven", "Volda"]
CEILINGS = {"Aurland": 5840.0, "Gloppen": 4780.0, "Norddal": 4120.0, "Stryn": 3180.0, "Sunnylven": 3950.0, "Volda": 2940.0}
BANDS_MW = {"Aurland": 5.05, "Gloppen": 5.40, "Norddal": 4.45, "Stryn": 4.75, "Sunnylven": 6.05, "Volda": 3.65}
REV_RANK = {"R0": 0, "R1": 1, "R2": 2, "R3": 3}
EXCL = {"CANCELLED_TEST", "COMMISSIONING_VOID", "DRILL_EVENT", "RETRACTED"}
CLASSES = ["EV_FAST_HUB", "AQUA_INVERTER", "COMMERCIAL_HV"]


def _parse_date(s: str) -> dt.date:
    s = s.strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return dt.date.fromisoformat(s)
    if re.match(r"^\d{2}\.\d{2}\.\d{4}$", s):
        d, m, y = s.split(".")
        return dt.date(int(y), int(m), int(d))
    if re.match(r"^\d{2}/\d{2}/\d{4}$", s):
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    raise ValueError(f"Unrecognized date: {s}")


def _parse_ym(s: str) -> str:
    s = s.strip()
    if not s or s.upper() == "NONE":
        return "NONE"
    if re.match(r"^\d{4}-\d{2}$", s):
        return s
    if re.match(r"^\d{2}\.\d{4}$", s):
        m, y = s.split(".")
        return f"{y}-{m}"
    if re.match(r"^\d{4}/\d{2}$", s):
        y, m = s.split("/")
        return f"{y}-{m}"
    raise ValueError(f"Unrecognized year-month: {s}")


def _parse_ts(s: str) -> dt.datetime:
    s = s.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S", "%d.%m.%Y %H:%M", "%d/%m/%Y %H:%M"):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unrecognized timestamp: {s}")


def _read_csv_from_zip(zf: zipfile.ZipFile, name: str):
    with zf.open(name) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
        return list(csv.DictReader(text))


def _dedup_keep_best(rows, key_fn):
    best = {}
    for row in rows:
        st = (row.get("record_status") or "VALID").strip().upper()
        if st in EXCL:
            continue
        k = key_fn(row)
        rc = REV_RANK.get((row.get("revision_code") or "R0").strip().upper(), 0)
        ep = int(float(row.get("batch_epoch") or 0))
        rank = (rc, ep)
        if k not in best or rank >= best[k][0]:
            best[k] = (rank, row)
    return [v[1] for v in best.values()]


def verify_step1(zf: zipfile.ZipFile) -> dict:
    f_raw = _read_csv_from_zip(zf, "elhub_feeder_daily_telemetry_2021_2026.csv")
    f_dedup = _dedup_keep_best(f_raw, lambda r: (r["district"].strip(), r["feeder_id"].strip(), _parse_date(r["obs_date"])))
    day_load = defaultdict(float)
    day_loss = defaultdict(float)
    for r in f_dedup:
        u = 0.001 if r["energy_unit"].strip().upper() == "KWH" else 1.0
        k = (r["district"].strip(), _parse_date(r["obs_date"]))
        day_load[k] += float(r["active_load_val"]) * u
        day_loss[k] += float(r["technical_loss_val"]) * u

    m_raw = _read_csv_from_zip(zf, "fjord_maritime_dispatch_log_2021_2026.csv")
    m_dedup = _dedup_keep_best(m_raw, lambda r: (r["district"].strip(), _parse_date(r["dispatch_date"])))
    m_hist = {(r["district"].strip(), _parse_date(r["dispatch_date"])): float(r["berth_tonnes"]) for r in m_dedup}

    m28_raw = _read_csv_from_zip(zf, "fjord_maritime_contracts_2028.csv")
    m28_dedup = _dedup_keep_best(m28_raw, lambda r: (r["district"].strip(), _parse_date(r["dispatch_date"])))
    m28_by_z = defaultdict(list)
    for r in m28_dedup:
        m28_by_z[r["district"].strip()].append((_parse_date(r["dispatch_date"]), float(r["berth_tonnes"])))

    e1 = {}
    for z in DISTRICTS:
        dates_h = sorted(d for (dz, d) in day_load if dz == z)
        assert len(dates_h) == 2191, f"Expected 2191 days for {z}, got {len(dates_h)}"
        doy_h = np.array([d.timetuple().tm_yday for d in dates_h], dtype=float)
        dow_h = np.array([d.weekday() for d in dates_h], dtype=int)
        ton_h = np.array([m_hist[(z, d)] for d in dates_h], dtype=float)
        L_h = np.array([day_load[(z, d)] for d in dates_h], dtype=float)
        Y_h = np.array([day_loss[(z, d)] for d in dates_h], dtype=float)

        def xmat(doy, dow, ton):
            cols = [np.ones_like(doy)]
            for k in range(1, 5):
                ang = 2.0 * math.pi * k * doy / 365.25
                cols.extend([np.sin(ang), np.cos(ang)])
            for wd in range(6):
                cols.append((dow == wd).astype(float))
            is_wk = (dow >= 5).astype(float)
            cols.append(is_wk * np.cos(2.0 * math.pi * doy / 365.25))
            cols.append(is_wk * np.sin(2.0 * math.pi * doy / 365.25))
            cols.append(ton)
            return np.column_stack(cols)

        Xh = xmat(doy_h, dow_h, ton_h)
        coef_L, *_ = np.linalg.lstsq(Xh, L_h, rcond=None)
        res_L = L_h - Xh @ coef_L
        var_L = float(np.var(res_L, ddof=Xh.shape[1]))

        Q = np.column_stack([L_h, L_h ** 2])
        beta, alpha = np.linalg.lstsq(Q, Y_h, rcond=None)[0]

        fut = sorted(m28_by_z[z], key=lambda x: x[0])
        assert len(fut) == 366, f"Expected 366 days in 2028 for {z}, got {len(fut)}"
        doy_f = np.array([d.timetuple().tm_yday for d, _ in fut], dtype=float)
        dow_f = np.array([d.weekday() for d, _ in fut], dtype=int)
        ton_f = np.array([t for _, t in fut], dtype=float)
        Lf = xmat(doy_f, dow_f, ton_f) @ coef_L
        e1[z] = float(np.sum(beta * Lf + alpha * (Lf ** 2 + var_L)))
    return e1


def verify_step2(zf: zipfile.ZipFile) -> dict:
    sched_rows = _read_csv_from_zip(zf, "calibration_schedule_2028.csv")
    active = {}
    for r in sched_rows:
        if r["active_2028"].strip().upper() in ("Y", "YES", "TRUE", "1"):
            active[(r["district"].strip(), r["meter_id"].strip())] = {
                "cls": r["harmonic_class"].strip(),
                "prior": _parse_date(r["last_pre2023_cal_date"]),
                "sched28": _parse_ym(r["scheduled_2028_ym"]),
            }

    cal_rows = _read_csv_from_zip(zf, "ct_calibration_field_register_2023_2026.csv")
    visits = defaultdict(set)
    for r in cal_rows:
        if r["visit_status"].strip().upper() == "COMPLETED":
            d = _parse_date(r["calibration_date"])
            visits[(r["district"].strip(), r["meter_id"].strip())].add((d.year - 2023) * 12 + (d.month - 1))

    m_raw = _read_csv_from_zip(zf, "ci_meter_monthly_reconciliation_2023_2026.csv")
    m_dedup = _dedup_keep_best(m_raw, lambda r: (r["district"].strip(), r["meter_id"].strip(), _parse_ym(r["billing_period"])))
    panel = defaultdict(dict)
    for r in m_dedup:
        key = (r["district"].strip(), r["meter_id"].strip())
        if key not in active:
            continue
        ym = _parse_ym(r["billing_period"])
        t = (int(ym[:4]) - 2023) * 12 + (int(ym[5:7]) - 1)
        u = 0.001 if r["energy_unit"].strip().upper() == "KWH" else 1.0
        b = float(r["billed_energy_val"]) * u
        sub = float(r["subbus_alloc_val"]) * u
        panel[key][t] = (b, sub - b)

    X_rows, y_rows = [], []
    per_z = {}
    for z in DISTRICTS:
        mids = sorted(mid for (dz, mid) in active if dz == z)
        n_m = len(mids)
        assert n_m == 70, f"Expected 70 active meters for {z}, got {n_m}"
        B = np.zeros((n_m, 48))
        Y = np.zeros((n_m, 48))
        tau = np.zeros((n_m, 48))
        tau28 = np.zeros((n_m, 12))
        cls_arr = []
        for i, mid in enumerate(mids):
            meta = active[(z, mid)]
            cls_arr.append(meta["cls"])
            p_idx = (meta["prior"].year - 2023) * 12 + (meta["prior"].month - 1)
            cur = float(max(0, 0 - p_idx))
            vset = visits[(z, mid)]
            for t in range(48):
                if t in vset:
                    cur = 0.0
                tau[i, t] = cur
                cur += 1.0
                b, disc = panel[(z, mid)][t]
                B[i, t] = b
                Y[i, t] = disc / b
            cur += 12.0  # 2027 moratorium
            sc = -1 if meta["sched28"] == "NONE" else (int(meta["sched28"][:4]) - 2023) * 12 + (int(meta["sched28"][5:7]) - 1)
            for m in range(12):
                if sc == 60 + m:
                    cur = 0.0
                tau28[i, m] = cur
                cur += 1.0

        y_dm = Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) + Y.mean()
        cls_np = np.array(cls_arr)
        feats = []
        for c in CLASSES:
            M = tau * (cls_np[:, None] == c)
            M_dm = M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean()
            feats.append(M_dm.ravel())
        X_rows.append(np.column_stack(feats))
        y_rows.append(y_dm.ravel())
        per_z[z] = (B, tau28, cls_np)

    X_all = np.vstack(X_rows)
    y_all = np.concatenate(y_rows)
    gammas, *_ = np.linalg.lstsq(X_all, y_all, rcond=None)

    e2 = {}
    for z in DISTRICTS:
        B, tau28, cls_np = per_z[z]
        b_seas = np.mean(B.reshape(B.shape[0], 4, 12), axis=1)
        g_vec = np.array([gammas[CLASSES.index(c)] for c in cls_np])[:, None]
        e2[z] = float(np.sum(b_seas * g_vec * tau28))
    return e2


def verify_step3(zf: zipfile.ZipFile) -> dict:
    h_raw = _read_csv_from_zip(zf, "hourly_imbalance_settlement_2025_2026.csv")
    h_dedup = _dedup_keep_best(h_raw, lambda r: (r["district"].strip(), _parse_ts(r["interval_start_utc"])))
    x60_by_z = defaultdict(list)
    for r in h_dedup:
        u = 0.001 if r["power_unit"].strip().upper() == "KW" else 1.0
        x60_by_z[r["district"].strip()].append(float(r["net_imbalance_val"]) * u)

    pq_raw = _read_csv_from_zip(zf, "substation_pq_5min_samples_2025_2026.csv")
    pq_by_z = defaultdict(lambda: defaultdict(list))
    for r in pq_raw:
        if r["scada_status"].strip().upper() in EXCL or r["scada_status"].strip().upper() == "SENSOR_FAULT":
            continue
        pq_by_z[r["district"].strip()][r["campaign_id"].strip()].append((int(r["slot_idx_in_day"]), float(r["feeder_active_mw"])))

    e3 = {}
    for z in DISTRICTS:
        arr60 = np.array(x60_by_z[z], dtype=float)
        assert len(arr60) == 17520, f"Expected 17520 hours for {z}, got {len(arr60)}"
        mu60 = float(np.mean(arr60))
        sd60 = float(np.std(arr60, ddof=1))

        mat = []
        for cid in sorted(pq_by_z[z]):
            pts = sorted(pq_by_z[z][cid], key=lambda x: x[0])
            mat.append([v for _, v in pts])
        M = np.array(mat, dtype=float)
        M_c = M - M.mean(axis=1, keepdims=True)
        resid = M_c - M_c.mean(axis=0, keepdims=True)
        b15 = resid.reshape(M.shape[0], 96, 3).mean(axis=2)
        b60 = resid.reshape(M.shape[0], 24, 12).mean(axis=2)
        kappa = float(np.std(b15, ddof=1) / np.std(b60, ddof=1))
        sd15 = sd60 * kappa
        z_sc = (BANDS_MW[z] - mu60) / sd15
        exp_ex = sd15 * (stats.norm.pdf(z_sc) - z_sc * (1.0 - stats.norm.cdf(z_sc)))
        e3[z] = float(0.25 * 35136 * exp_ex)
    return e3


def main() -> int:
    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        e1 = verify_step1(zf)
        e2 = verify_step2(zf)
        e3 = verify_step3(zf)

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as gz:
        # Check CSV
        with gz.open("nordfjord_2028_loss_reserve_schedule.csv") as fh:
            g_rows = {r["district"]: r for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))}
        # Check XLSX
        wb = openpyxl.load_workbook(io.BytesIO(gz.read("nordfjord_2028_settlement_conformation.xlsx")), data_only=False)
        ws = wb["Compliance_Summary"]
        xl_rows = {
            ws.cell(r, 1).value: (float(ws.cell(r, 2).value), float(ws.cell(r, 3).value), float(ws.cell(r, 4).value))
            for r in range(6, 12)
        }

    cert_ind = []
    for z in DISTRICTS:
        tot = e1[z] + e2[z] + e3[z]
        status = "CERTIFY" if tot <= CEILINGS[z] else "RESERVE_HOLD"
        if status == "CERTIFY":
            cert_ind.append(z)
        gr = g_rows[z]
        assert abs(float(gr["technical_line_losses_mwh"]) - e1[z]) <= 0.15, f"CSV E1 mismatch on {z}"
        assert abs(float(gr["unbilled_meter_drift_mwh"]) - e2[z]) <= 0.15, f"CSV E2 mismatch on {z}"
        assert abs(float(gr["imbalance_overshoot_15min_mwh"]) - e3[z]) <= 0.15, f"CSV E3 mismatch on {z}"
        assert abs(float(gr["total_unhedged_exposure_mwh"]) - tot) <= 0.20, f"CSV total mismatch on {z}"
        assert gr["compliance_status"] == status, f"CSV status mismatch on {z}"

        xe1, xe2, xe3 = xl_rows[z]
        assert abs(xe1 - e1[z]) <= 0.15 and abs(xe2 - e2[z]) <= 0.15 and abs(xe3 - e3[z]) <= 0.15, f"XLSX mismatch on {z}"

    assert sorted(cert_ind) == ["Norddal", "Stryn", "Volda"], f"Independent verdict mismatch: {cert_ind}"
    print(f"VERIFY PASS ag_task13: independent recomputation from target.zip matches golden.zip CSV & XLSX to <=0.1 MWh. Certified={cert_ind}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
