#!/usr/bin/env python3
"""task22/generator/verify.py (Architecture 7): Independent standalone verifier.

Shares ZERO data-loading or model-fitting code with core.py or results.py.
Reads ONLY task22/target/, task22/golden/, and task22/submission.md:
  1. Independently cleans and conforms all 3 operational systems from raw CSV/XLSX files.
  2. Independently fits Step 1 (time-varying competing-risks logit + log-severity smearing),
     Step 2 (signed directional bus-flow r_c * delta + delta^2 log-OLS + smearing), and
     Step 3 (permanent register vs active telemetry survival cloglog + WLS availability).
  3. Asserts every one of the 18 graded figures matches golden CSV to < 0.05 MWh and reproduces
     the exact 1,390 MWh standby reserve call (Biobio 480, Los Lagos 370, Valparaiso 540).
  4. Runs dual PDF text extraction (pdftotext AND pypdf) verifying all statutory constants.
  5. Evaluates golden XLSX formulas independently via LibreOffice Calc headless conversion
     and asserts 0 Excel formula errors and exact calculated cell readbacks.
  6. Reads back golden PPTX slide text and submission.md figures.
"""
import csv
import datetime as dt
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import minimize
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

ZONES = ["Atacama", "Biobio", "Coquimbo", "Los Lagos", "Maule", "Valparaiso"]
Z2I = {z: i for i, z in enumerate(ZONES)}
NZ = len(ZONES)
CEILINGS = np.array([500.0, 1460.0, 460.0, 1380.0, 580.0, 1580.0])
BLOCKS = np.array([260, 480, 310, 370, 290, 540])
SECTORS = ["MINING_SMELTER", "COLD_STORAGE", "PULP_CHEMICAL", "COMMERCIAL_HVAC"]
S2I = {s: i for i, s in enumerate(SECTORS)}


def _parse_dt(s):
    s = (s or "").strip()
    if not s:
        return None
    if "-" in s and len(s) == 10 and s[4] == "-":
        return dt.date.fromisoformat(s)
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    if "-" in s:
        d, m, y = s.split("-")
        return dt.date(int(y), int(m), int(d))
    raise ValueError(s)


def _ym_idx(ym):
    y, m = ym.strip().split("-")
    return (int(y) - 2021) * 12 + int(m)


def _date_ym_idx(d):
    return (d.year - 2021) * 12 + d.month


def _indep_glm(X, y, link="logit", l2=1e-3):
    def fn(b):
        eta = np.clip(X @ b, -20.0, 20.0)
        if link == "logit":
            p = expit(eta)
            val = np.sum(np.logaddexp(0.0, eta) - y * eta) + 0.5 * l2 * np.sum(b[1:] ** 2)
            grad = X.T @ (p - y)
            grad[1:] += l2 * b[1:]
            return val, grad
        ee = np.exp(np.clip(eta, -20.0, 8.0))
        p = np.clip(-np.expm1(-ee), 1e-12, 1.0 - 1e-12)
        val = -np.sum(y * np.log(p) + (1.0 - y) * (-ee)) + 0.5 * l2 * np.sum(b[1:] ** 2)
        d = (1.0 - y) * ee - y * ee * np.exp(-ee) / p
        grad = X.T @ d
        grad[1:] += l2 * b[1:]
        return val, grad

    b0 = np.zeros(X.shape[1])
    m0 = float(np.clip(np.mean(y), 1e-4, 1.0 - 1e-4))
    b0[0] = np.log(m0 / (1.0 - m0))
    return minimize(fn, b0, jac=True, method="L-BFGS-B", options={"maxiter": 250, "ftol": 1e-11}).x


def verify_step1():
    # 1. Crosswalk
    xw = {}
    with open(os.path.join(TARGET_DIR, "bay_id_migration_crosswalk_2024.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            xw[row["legacy_bay_id"].strip()] = row["canonical_bay_id"].strip()

    # 2. Spells (deduplicate by latest export_date, drop TEST_CANCELLED)
    sp_map = {}
    with open(os.path.join(TARGET_DIR, "substation_watch_spells_2021_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["record_status"].strip() == "TEST_CANCELLED":
                continue
            sid = row["spell_id"].strip()
            ed = _parse_dt(row["export_date"])
            if sid not in sp_map or ed > sp_map[sid][0]:
                sp_map[sid] = (ed, row)

    # 3. Commissioning log (drop TEST_CANCELLED, deduplicate by latest export_date, map legacy IDs)
    comm_raw = {}
    with open(os.path.join(TARGET_DIR, "acpu_commissioning_log_2021_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["record_status"].strip() == "TEST_CANCELLED":
                continue
            sid = row["spell_id"].strip()
            ed = _parse_dt(row["export_date"])
            if sid not in comm_raw or ed > comm_raw[sid][0]:
                comm_raw[sid] = (ed, row)
    comm = {}
    for sid, (_, row) in comm_raw.items():
        bid = xw.get(row["bay_id"].strip(), row["bay_id"].strip())
        comm[sid] = (bid, _parse_dt(row["commissioning_date"]))

    # Build arrays
    n = len(sp_map)
    z = np.zeros(n, dtype=int)
    X = np.zeros((n, 5))
    end_m = np.zeros(n, dtype=int)
    comm_m = np.zeros(n, dtype=int)
    outc = np.zeros(n, dtype=int)
    sev = np.zeros(n)

    for i, (sid, (_, r)) in enumerate(sp_map.items()):
        bid = xw.get(r["bay_id"].strip(), r["bay_id"].strip())
        z[i] = Z2I[r["zone"].strip()]
        X[i, 0] = (float(r["age_yr"]) - 20.0) / 10.0
        X[i, 1] = (float(r["loading_pct"]) - 70.0) / 12.0
        X[i, 2] = (float(r["dga_index"]) - 2.6) / 1.1
        v = int(float(r["voltage_kv"]))
        X[i, 3] = 1.0 if v == 220 else 0.0
        X[i, 4] = 1.0 if v == 500 else 0.0
        ent = _parse_dt(r["entry_date"])
        eym = _date_ym_idx(ent)
        oc = r["spell_outcome"].strip()
        if oc == "OPEN_ACTIVE":
            end_m[i] = 72 - eym + 1
            outc[i] = 0
        else:
            ed = _parse_dt(r["end_date"])
            end_m[i] = _date_ym_idx(ed) - eym + 1
            outc[i] = 1 if oc == "FORCED_TRIP" else (2 if oc == "CLEARED_NO_TRIP" else 0)
        sev[i] = float(r["forced_outage_mwh"])
        if sid in comm:
            assert comm[sid][0] == bid
            comm_m[i] = _date_ym_idx(comm[sid][1]) - eym + 1

    # Fleet
    zf_l, Xf_l = [], []
    with open(os.path.join(TARGET_DIR, "watch_fleet_2026_12.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            zf_l.append(Z2I[r["zone"].strip()])
            v = int(float(r["voltage_kv"]))
            Xf_l.append([
                (float(r["age_yr"]) - 20.0) / 10.0,
                (float(r["loading_pct"]) - 70.0) / 12.0,
                (float(r["dga_index"]) - 2.6) / 1.1,
                1.0 if v == 220 else 0.0,
                1.0 if v == 500 else 0.0,
            ])
    zf = np.array(zf_l, dtype=int)
    Xf = np.array(Xf_l)

    # Pooled severity
    tm = outc == 1
    Ds = np.column_stack([np.eye(NZ)[z[tm]], X[tm]])
    ys = np.log(sev[tm])
    bs = np.linalg.lstsq(Ds, ys, rcond=None)[0]
    sm = float(np.mean(np.exp(ys - Ds @ bs)))
    exp_sev = np.exp(np.column_stack([np.eye(NZ)[zf], Xf]) @ bs) * sm

    # Person-month expansion
    tot = int(np.sum(end_m))
    sp_rep = np.repeat(np.arange(n), end_m)
    ends = np.cumsum(end_m)
    m_arr = np.arange(tot) - np.repeat(ends - end_m, end_m) + 1
    last = m_arr == np.repeat(end_m, end_m)
    yt = (last & (outc[sp_rep] == 1)).astype(float)
    yc = (last & (outc[sp_rep] == 2)).astype(float)
    cm = comm_m[sp_rep]
    ztv = ((cm > 0) & (m_arr >= cm)).astype(float)
    zp = z[sp_rep]
    Xp = X[sp_rep]

    e1 = np.zeros(NZ)
    for zi in range(NZ):
        mz = zp == zi
        TB = np.eye(12)[m_arr[mz] - 1]
        Dt = np.hstack([TB, Xp[mz], ztv[mz][:, None]])
        bt = _indep_glm(Dt, yt[mz], link="logit", l2=1e-3)
        bc = _indep_glm(Dt, yc[mz], link="logit", l2=1e-3)

        mf = zf == zi
        Xfz = Xf[mf]
        nf = len(Xfz)
        surv = np.ones(nf)
        ptc = np.zeros(nf)
        for m in range(1, 13):
            TBf = np.eye(12)[np.full(nf, m - 1, dtype=int)]
            Df = np.hstack([TBf, Xfz, np.ones((nf, 1))])
            ht = expit(Df @ bt)
            hc = expit(Df @ bc)
            sc = np.where(ht + hc > 0.99, 0.99 / np.maximum(ht + hc, 1e-12), 1.0)
            ptc += surv * ht * sc
            surv *= 1.0 - (ht + hc) * sc
        e1[zi] = float(np.sum(ptc * exp_sev[mf]))
    return e1


def verify_step2():
    # Register
    reg = {}
    with open(os.path.join(TARGET_DIR, "corridor_asset_register.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            reg[r["corridor_id"].strip()] = (
                Z2I[r["zone"].strip()],
                float(r["length_km"]),
                float(r["conductor_age_yr"]),
                int(float(r["voltage_kv"])),
                float(r["thermal_rating_mw"]),
            )
    # Quarterly bus flows -> mean r_c
    bf_sum = {cid: [0.0, 0] for cid in reg}
    with open(os.path.join(TARGET_DIR, "substation_bus_flows_2021_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cid = r["corridor_id"].strip()
            bf_sum[cid][0] += float(r["mean_bus_load_mw"]) - float(r["mean_bus_gen_mw"])
            bf_sum[cid][1] += 1
    r_base = {cid: (bf_sum[cid][0] / bf_sum[cid][1]) / reg[cid][4] for cid in reg}

    # Panel (drop TEST_CANCELLED, deduplicate by latest export_date)
    p_map = {}
    with open(os.path.join(TARGET_DIR, "corridor_outage_panel_2021_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["record_status"].strip() == "TEST_CANCELLED":
                continue
            key = (r["corridor_id"].strip(), int(r["year"]))
            ed = _parse_dt(r["export_date"])
            if key not in p_map or ed > p_map[key][0]:
                p_map[key] = (ed, r)

    rows_p = [v[1] for v in p_map.values()]
    zp = np.array([reg[r["corridor_id"].strip()][0] for r in rows_p], dtype=int)
    lp = np.array([np.log(reg[r["corridor_id"].strip()][1] / 45.0) for r in rows_p])
    ap = np.array([(reg[r["corridor_id"].strip()][2] + (int(r["year"]) - 2026)) / 20.0 for r in rows_p])
    v110 = np.array([1.0 if reg[r["corridor_id"].strip()][3] == 110 else 0.0 for r in rows_p])
    v220 = np.array([1.0 if reg[r["corridor_id"].strip()][3] == 220 else 0.0 for r in rows_p])
    rp = np.array([r_base[r["corridor_id"].strip()] for r in rows_p])
    dp = np.array([float(r["annual_net_load_shift_pct"]) / 100.0 for r in rows_p])
    yp = np.array([float(r["forced_outage_mwh"]) for r in rows_p])

    Xp = np.hstack([
        np.eye(NZ)[zp], lp[:, None], ap[:, None], v110[:, None], v220[:, None],
        np.abs(rp)[:, None], (rp * dp)[:, None], dp[:, None], (dp ** 2)[:, None],
    ])
    b = np.linalg.lstsq(Xp, np.log(yp), rcond=None)[0]
    sm = float(np.mean(np.exp(np.log(yp) - Xp @ b)))

    # 2027 plan XLSX
    wb = openpyxl.load_workbook(os.path.join(TARGET_DIR, "grid_transfer_plan_2027.xlsx"), data_only=True)
    ws = wb.active
    hdr = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]
    c_id = hdr.index("corridor_id") + 1
    c_sh = hdr.index("planned_net_load_shift_2027_pct") + 1
    d27 = {}
    for ri in range(2, ws.max_row + 1):
        cid = str(ws.cell(row=ri, column=c_id).value).strip()
        d27[cid] = float(ws.cell(row=ri, column=c_sh).value) / 100.0

    cids = sorted(reg.keys())
    zc = np.array([reg[c][0] for c in cids], dtype=int)
    lc = np.array([np.log(reg[c][1] / 45.0) for c in cids])
    ac = np.array([(reg[c][2] + 1.0) / 20.0 for c in cids])
    v110c = np.array([1.0 if reg[c][3] == 110 else 0.0 for c in cids])
    v220c = np.array([1.0 if reg[c][3] == 220 else 0.0 for c in cids])
    rc = np.array([r_base[c] for c in cids])
    dc = np.array([d27[c] for c in cids])

    Xc = np.hstack([
        np.eye(NZ)[zc], lc[:, None], ac[:, None], v110c[:, None], v220c[:, None],
        np.abs(rc)[:, None], (rc * dc)[:, None], dc[:, None], (dc ** 2)[:, None],
    ])
    pred = np.exp(Xc @ b) * sm
    return np.array([float(np.sum(pred[zc == zi])) for zi in range(NZ)])


def verify_step3():
    # Register
    reg = {}
    with open(os.path.join(TARGET_DIR, "ffr_contract_register_2021_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            reg[r["facility_id"].strip()] = (
                Z2I[r["zone"].strip()],
                S2I[r["sector"].strip()],
                float(r["contracted_mw"]),
                _ym_idx(r["enrollment_month"]),
                _ym_idx(r["contract_end_month"]),
            )
    # Telemetry (drop TEST_CANCELLED, deduplicate (fid, month) by latest export_date)
    tel_map = {}
    with open(os.path.join(TARGET_DIR, "ffr_monthly_telemetry_2021_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["record_status"].strip() == "TEST_CANCELLED":
                continue
            key = (r["facility_id"].strip(), _ym_idx(r["month"]))
            ed = _parse_dt(r["export_date"])
            if key not in tel_map or ed > tel_map[key][0]:
                tel_map[key] = (ed, float(r["availability_ratio"]))

    last_m = {fid: reg[fid][3] for fid in reg}
    sec_t, ten_t, cm_t, av_t, wt_t = [], [], [], [], []
    for (fid, cal_m), (_, av) in tel_map.items():
        if cal_m > last_m[fid]:
            last_m[fid] = cal_m
        zi, si, mw, en_m, _ = reg[fid]
        sec_t.append(si)
        ten_t.append(cal_m - en_m + 1)
        cm_t.append(((cal_m - 1) % 12) + 1)
        av_t.append(av)
        wt_t.append(mw)

    sec_t = np.array(sec_t, dtype=int)
    ten_t = np.array(ten_t, dtype=float)
    cm_t = np.array(cm_t, dtype=int)
    av_t = np.array(av_t, dtype=float)
    sw = np.sqrt(np.array(wt_t, dtype=float))
    Xav = np.hstack([np.eye(4)[sec_t], np.log1p(ten_t / 12.0)[:, None], np.eye(12)[cm_t - 1][:, 1:]])
    b_av = np.linalg.lstsq(Xav * sw[:, None], av_t * sw, rcond=None)[0]

    # Survival person-month risk set
    fids = sorted(reg.keys())
    n = len(fids)
    z = np.array([reg[f][0] for f in fids], dtype=int)
    s = np.array([reg[f][1] for f in fids], dtype=int)
    mw = np.array([reg[f][2] for f in fids], dtype=float)
    en = np.array([reg[f][3] for f in fids], dtype=int)
    ce = np.array([reg[f][4] for f in fids], dtype=int)
    lm = np.array([last_m[f] for f in fids], dtype=int)
    exited = (lm < 72) & (lm < ce)

    max_t = np.where(exited, (lm - en + 1) + 1, (lm - en + 1))
    nr = np.maximum(max_t - 1, 0)
    tot = int(np.sum(nr))
    f_r = np.repeat(np.arange(n), nr)
    ends = np.cumsum(nr)
    ten_r = np.arange(tot) - np.repeat(ends - nr, nr) + 2
    ev_r = ((ten_r == np.repeat(max_t, nr)) & exited[f_r]).astype(float)

    Dh = np.hstack([np.eye(NZ)[z[f_r]], np.eye(4)[s[f_r]][:, 1:], np.log(ten_r / 12.0)[:, None]])
    bh = _indep_glm(Dh, ev_r, link="cloglog", l2=1e-3)

    # Peak hours
    ph = np.zeros(12)
    with open(os.path.join(TARGET_DIR, "peak_contingency_hours_2027.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ph[int(r["month"].split("-")[1]) - 1] = float(r["expected_n1_contingency_hours"])

    # Active Dec 2026 roster
    rost = set()
    with open(os.path.join(TARGET_DIR, "active_ffr_roster_2026_12.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rost.add(r["facility_id"].strip())
    r_idx = np.array([i for i, f in enumerate(fids) if f in rost], dtype=int)

    e3 = np.zeros(NZ)
    for zi in range(NZ):
        mz = r_idx[z[r_idx] == zi]
        surv = np.ones(len(mz))
        acc = 0.0
        for m27 in range(1, 13):
            cal_m = 72 + m27
            ten = cal_m - en[mz] + 1
            inc = (cal_m <= ce[mz]).astype(float)
            Df = np.hstack([np.eye(NZ)[z[mz]], np.eye(4)[s[mz]][:, 1:], np.log(ten / 12.0)[:, None]])
            h = -np.expm1(-np.exp(np.clip(Df @ bh, -20.0, 8.0)))
            surv *= 1.0 - h
            cm_d = np.zeros((len(mz), 11))
            if m27 > 1:
                cm_d[:, m27 - 2] = 1.0
            av = np.clip(np.hstack([np.eye(4)[s[mz]], np.log1p(ten / 12.0)[:, None], cm_d]) @ b_av, 0.35, 0.98)
            acc += float(np.sum(inc * surv * mw[mz] * av * ph[m27 - 1]))
        e3[zi] = acc
    return e3


def verify_dual_pdf():
    pdf_path = os.path.join(TARGET_DIR, "rs_2027_reliability_standard.pdf")
    t1 = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True).stdout
    try:
        from pypdf import PdfReader
        t2 = "\n".join(pg.extract_text() or "" for pg in PdfReader(pdf_path).pages)
    except ImportError:
        t2 = subprocess.run(["pdftotext", "-raw", pdf_path, "-"], capture_output=True, text=True, check=True).stdout
    for tok in ("RS-2027", "40.0", "500", "1,460", "460", "1,380", "580", "1,580", "260", "480", "310", "370", "290", "540", "4.00"):
        assert tok in t1, f"pdftotext missing {tok}"
        assert tok in t2, f"second PDF extractor missing {tok}"


def verify_libreoffice_xlsx(e1, e2, e3):
    xlsx_path = os.path.join(GOLDEN_DIR, "red_austral_2027_reliability_conformation.xlsx")
    tmp = tempfile.mkdtemp(prefix="lo-verify-")
    try:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            capture_output=True, text=True, check=True, timeout=120,
        )
        recalc_path = os.path.join(tmp, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(recalc_path, data_only=True)
        errs = []
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, str) and (v.startswith("#") or v.startswith("Err:")):
                        errs.append(f"{ws.title}:{v}")
        assert not errs, f"LibreOffice formula errors: {errs[:8]}"

        ws = wb["Standby_Reserve_Schedule"]
        for i in range(NZ):
            r = 6 + i
            v_e1 = float(ws.cell(row=r, column=3).value)
            v_e2 = float(ws.cell(row=r, column=4).value)
            v_e3 = float(ws.cell(row=r, column=5).value)
            v_net = float(ws.cell(row=r, column=6).value)
            v_sb = int(round(float(ws.cell(row=r, column=11).value)))
            assert abs(v_e1 - e1[i]) < 0.05, f"XLSX E1 mismatch {ZONES[i]}: {v_e1} vs {e1[i]}"
            assert abs(v_e2 - e2[i]) < 0.05, f"XLSX E2 mismatch {ZONES[i]}: {v_e2} vs {e2[i]}"
            assert abs(v_e3 - e3[i]) < 0.05, f"XLSX E3 mismatch {ZONES[i]}: {v_e3} vs {e3[i]}"
            assert abs(v_net - (v_e1 + v_e2 - v_e3)) < 0.05, f"XLSX Net EUE formula mismatch {ZONES[i]}"
            exp_sb = int(BLOCKS[i]) if (e1[i] + e2[i] - e3[i]) >= CEILINGS[i] else 0
            assert v_sb == exp_sb, f"XLSX standby mismatch {ZONES[i]}: {v_sb} vs {exp_sb}"
        tot_sb = int(round(float(ws.cell(row=12, column=11).value)))
        assert tot_sb == 1390, f"XLSX total standby mismatch: {tot_sb}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def verify_deliverables_and_submission(e1, e2, e3):
    # 1. Golden CSV
    g_csv = os.path.join(GOLDEN_DIR, "red_austral_2027_standby_reserve.csv")
    with open(g_csv, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 6
    tot_sb = 0
    for i, r in enumerate(rows):
        assert r["zone"] == ZONES[i]
        assert abs(float(r["substation_bay_outage_mwh"]) - e1[i]) < 0.05
        assert abs(float(r["corridor_outage_mwh"]) - e2[i]) < 0.05
        assert abs(float(r["ffr_firming_relief_mwh"]) - e3[i]) < 0.05
        net_i = e1[i] + e2[i] - e3[i]
        assert abs(float(r["net_eue_mwh"]) - net_i) < 0.1
        sb = int(r["mandatory_standby_reserve_mwh"])
        exp_sb = int(BLOCKS[i]) if net_i >= CEILINGS[i] else 0
        assert sb == exp_sb
        tot_sb += sb
    assert tot_sb == 1390

    # 2. Golden PPTX
    prs = Presentation(os.path.join(GOLDEN_DIR, "red_austral_2027_committee_briefing.pptx"))
    assert len(prs.slides) == 6
    full_pptx = "\n".join(
        sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
    )
    assert "1,390 MWh" in full_pptx
    for z in ("Biobio", "Los Lagos", "Valparaiso", "Atacama", "Coquimbo", "Maule"):
        assert z in full_pptx

    # 3. submission.md
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    assert "1,390 MWh" in sub_txt
    for i in range(NZ):
        for v in (e1[i], e2[i], e3[i]):
            s_comma = f"{v:,.2f}"
            s_plain = f"{v:.2f}"
            assert s_comma in sub_txt or s_plain in sub_txt, f"submission.md missing {s_comma}"


def main():
    e1 = verify_step1()
    e2 = verify_step2()
    e3 = verify_step3()
    net = e1 + e2 - e3
    call_blocks = [int(BLOCKS[i]) if net[i] >= CEILINGS[i] else 0 for i in range(NZ)]
    assert sum(call_blocks) == 1390 and call_blocks == [0, 480, 0, 370, 0, 540], f"Independent call mismatch: {call_blocks}"
    verify_dual_pdf()
    verify_libreoffice_xlsx(e1, e2, e3)
    verify_deliverables_and_submission(e1, e2, e3)
    print("verify.py: PASS (independent E1/E2/E3 recompute <0.05 MWh, dual PDF, LibreOffice Calc 0 errors, PPTX & submission.md verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
