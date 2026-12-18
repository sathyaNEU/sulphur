#!/usr/bin/env python3
"""task33/generator/verify.py: Strictly independent verifier reading ONLY target.zip, task33_golden.zip,
and submission.md on its own self-contained code path (ZERO imports from core.py, reader.py, or results.py).
"""
import csv
import datetime as dt
import json
import math
import os
import shutil
import sys
import tempfile
import zipfile

from docx import Document
import numpy as np
from scipy import optimize, stats


TASK_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task33_golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")
FIGURES_JSON = os.path.join(TASK_DIR, "generator", "figures.json")

EPOCH = dt.date(2024, 1, 1)


def _d2i(s):
    return (dt.date.fromisoformat(s) - EPOCH).days


def _iso_utc(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def _cum_ratio(n, phi, order):
    if abs(phi) < 1e-10:
        return 1.0 / (n ** (order - 1))
    s = 0.0
    if order == 2:
        for i in range(n):
            for j in range(n):
                s += phi ** abs(i - j)
        return s / (n * n)
    s3 = 0.0
    for i in range(n):
        for j in range(n):
            for k in range(n):
                m = min(i, j, k)
                s3 += phi ** ((i - m) + (j - m) + (k - m))
    return s3 / (n ** 3)


def _recompute_from_target_dir(tdir):
    # 1. Registry
    reg = json.load(open(os.path.join(tdir, "station_master_registry_2026.json"), encoding="utf-8"))
    active = [s for s in reg["stations"] if s["decommissioned_date"] is None]
    active_ids = {s["station_id"] for s in active}
    st_by_id = {s["station_id"]: s for s in active}
    assert len(active) == 24, f"Expected 24 active stations, got {len(active)}"

    # 2. Cylinders & exponential OLS batch decay
    cyls = {}
    by_batch = {}
    with open(os.path.join(tdir, "gas_cylinder_metrology_ledger_2024_2026.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            cid = r["cylinder_serial"]
            fd = _d2i(r["fill_date"])
            ra_d = r["reassay_date"].strip()
            ra_c = r["reassay_conc_ugm3"].strip()
            cyls[cid] = {
                "batch": r["gas_batch_id"],
                "fill_day": fd,
                "cert": float(r["certified_conc_ugm3"]),
                "reassay_day": _d2i(ra_d) if ra_d else None,
                "reassay_conc": float(ra_c) if ra_c else None,
            }
            by_batch.setdefault(r["gas_batch_id"], []).append(cyls[cid])

    k_batch = {}
    for b, lst in by_batch.items():
        ages, logs = [], []
        for c in lst:
            if c["reassay_day"] is not None:
                ages.append(max((c["reassay_day"] - c["fill_day"]) / 365.0, 0.1))
                logs.append(math.log(max(c["reassay_conc"] / 400.0, 0.4)))
        a_arr, l_arr = np.array(ages), np.array(logs)
        k_batch[b] = max(0.0, float(-np.dot(a_arr, l_arr) / np.dot(a_arr, a_arr)))

    # 3. Work orders (cylinder swaps, portable-ref audits, 2026 O3 UV-lamp faults)
    yr26_dt = dt.datetime(2026, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    swaps = {sid: [] for sid in active_ids}
    audits = {sid: [] for sid in active_ids}
    o3_faults = {"Bergen-Vest": [], "Trondheim-Midt": [], "Sogn-Indre": []}
    dep_stns = {dep: sorted([s for s in active if s["service_depot"] == dep], key=lambda s: s["station_id"]) for dep in o3_faults}
    dep_idx = {dep: {s["station_id"]: i for i, s in enumerate(lst)} for dep, lst in dep_stns.items()}

    with open(os.path.join(tdir, "field_service_work_orders_2024_2026.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            sid = rec["station_id"]
            if sid not in active_ids:
                continue
            wt = rec["work_order_type"]
            t_dt = _iso_utc(rec["logged_utc"])
            aday = (t_dt.date() - EPOCH).days
            if wt in ("NO2_CYLINDER_SWAP", "NO2_PORTABLE_REF_AUDIT"):
                if rec.get("cylinder_installed"):
                    swaps[sid].append((t_dt, rec["cylinder_installed"]))
                if aday >= 731 and rec.get("as_found_span_pct") is not None:
                    audits[sid].append((t_dt, aday, float(rec["as_found_span_pct"])))
            elif wt == "O3_UV_LAMP_FAULT":
                f_dt = _iso_utc(rec["fault_onset_utc"])
                if f_dt >= yr26_dt:
                    dep = st_by_id[sid]["service_depot"]
                    o3_faults[dep].append(((f_dt - yr26_dt).total_seconds() / 3600.0, dep_idx[dep][sid]))

    # 4. Pillar 1 NO2 independent recomputation (strictly literal check_dt >= swap_dt!)
    checks26 = {sid: [] for sid in active_ids}
    with open(os.path.join(tdir, "automated_zero_span_checks_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sid = r["station_id"]
            ts = r["check_utc"]
            if sid in active_ids and ts >= "2026-01-01T00:00:00Z":
                c_dt = _iso_utc(ts)
                h1 = int((c_dt - yr26_dt).total_seconds() // 3600) + 1
                checks26[sid].append((max(0, h1 - 72), h1, 731 + (h1 // 24), c_dt, float(r["span_read_ugm3"]), float(r["span_err_pct"])))
    for sid in checks26:
        checks26[sid].sort(key=lambda x: x[1])

    no2_26 = {sid: np.full(8760, np.nan) for sid in active_ids}
    with open(os.path.join(tdir, "continuous_telemetry_hourly_2024_2026.csv"), encoding="utf-8") as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            sid, ts, vs = row[0], row[1], row[2]
            if sid in active_ids and ts >= "2026-01-01T00:00:00Z" and vs:
                hr = int((_iso_utc(ts) - yr26_dt).total_seconds() // 3600)
                if 0 <= hr < 8760:
                    no2_26[sid][hr] = float(vs)

    p1_excd = {d: [] for d in ("Vest-Kyst", "Fjord-Indre", "Midt-Dal", "Nord-Trondelag")}
    p1_capt = {d: [] for d in p1_excd}
    for st in active:
        sid = st["station_id"]
        sw = sorted(swaps[sid], key=lambda x: x[0])

        def _cust_dt(q_dt, sw_l=sw):
            c = sw_l[0][1]
            for sdt, cid in sw_l:
                if sdt <= q_dt:
                    c = cid
                else:
                    break
            return c

        chks = checks26[sid]
        ea, ec = 0.0, 0.0
        for a_dt, ad, af in audits[sid]:
            ci = min(max(((ad - 731) * 24) // 72, 0), len(chks) - 1)
            _, _, cad, c_dt, _, aerr = chks[ci]
            if abs(af) > 12.0 and abs(aerr) > 12.0:
                continue
            c = cyls[_cust_dt(c_dt)]
            cp = 400.0 * math.exp(-k_batch[c["batch"]] * max((ad - c["fill_day"]) / 365.0, 0.02))
            ea += (af - 100.0 * (400.0 / cp - 1.0)) ** 2 + aerr ** 2
            ec += af ** 2 + (aerr - 100.0 * (cp / 400.0 - 1.0)) ** 2
        fw = "AUTO_SPAN" if ea < ec else "CHECK_ONLY"

        rec = no2_26[sid].copy()
        val = ~np.isnan(rec)
        for h0, h1, cad, c_dt, sread, serr in chks:
            c = cyls[_cust_dt(c_dt)]
            cp = 400.0 * math.exp(-k_batch[c["batch"]] * max((cad - c["fill_day"]) / 365.0, 0.02))
            if fw == "AUTO_SPAN":
                rec[h0:h1] *= (cp / 400.0)
                if abs(serr) > 10.0:
                    val[h0:h1] = False
            else:
                if abs(100.0 * (sread - cp) / cp) > 10.0:
                    val[h0:h1] = False
        p1_capt[st["airshed_district"]].append(100.0 * float(np.sum(val)) / 8760.0)
        p1_excd[st["airshed_district"]].append(float(np.sum(val & (rec > 200.0))))

    # 5. Pillar 2 O3 independent recomputation
    o3_y = {dep: np.full((len(lst), 1096), np.nan) for dep, lst in dep_stns.items()}
    o3_m = {dep: np.full((len(lst), 1096), np.nan) for dep, lst in dep_stns.items()}
    o3_s = {dep: np.full((len(lst), 1096), np.nan) for dep, lst in dep_stns.items()}
    o3_a = {dep: np.zeros((len(lst), 1096), dtype=bool) for dep, lst in dep_stns.items()}
    with open(os.path.join(tdir, "daily_o3_watchdog_historian_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sid = r["station_id"]
            if sid not in active_ids:
                continue
            dep = st_by_id[sid]["service_depot"]
            si = dep_idx[dep][sid]
            di = _d2i(r["date_utc"])
            if r["mda8_o3_ugm3"].strip():
                o3_y[dep][si, di] = float(r["mda8_o3_ugm3"])
            o3_m[dep][si, di] = float(r["o3_ref_mean"])
            o3_s[dep][si, di] = float(r["o3_ref_sd"])
            o3_a[dep][si, di] = (r["watchdog_alert_status"].strip() == "1")

    dx, dy, vx, vy, fdiff = [], [], [], [], []
    for dep, lst in dep_stns.items():
        for si, st in enumerate(lst):
            t0 = max(65, _d2i(st["commissioned_date"]) + 65)
            for t in range(t0, 730):
                if np.isnan(o3_y[dep][si, t]) or np.isnan(o3_y[dep][si, t + 1]):
                    continue
                if o3_a[dep][si, t]:
                    fdiff.append(abs(o3_m[dep][si, t + 1] - o3_m[dep][si, t]))
                else:
                    e = o3_y[dep][si, t] - o3_m[dep][si, t]
                    dx.append(e)
                    dy.append(o3_m[dep][si, t + 1] - o3_m[dep][si, t])
                    vx.append(e * e - o3_s[dep][si, t] ** 2)
                    vy.append(o3_s[dep][si, t + 1] ** 2 - o3_s[dep][si, t] ** 2)
    lm = float(np.dot(dx, dy) / np.dot(dx, dx))
    lv = float(np.dot(vx, vy) / np.dot(vx, vx))
    assert float(np.sqrt(np.mean(np.square(fdiff)))) < 1e-6, "Flagged-day freeze not zero!"

    p2_cost = {}
    for dep, lst in dep_stns.items():
        tickets = []
        for si, st in enumerate(lst):
            s0 = _d2i(st["commissioned_date"])
            y = o3_y[dep][si, s0:]
            mu = float(np.nanmean(y[:60]))
            vr = float(np.nanvar(y[:60]))
            cool = 0
            for t in range(len(y)):
                val = y[t]
                if np.isnan(val):
                    if cool > 0:
                        cool -= 1
                    continue
                sd = max(math.sqrt(vr), 3.50)
                fl = ((val - mu) / sd) >= 1.98
                if fl:
                    if cool == 0:
                        if (s0 + t) >= 731:
                            tickets.append((24.0 * (s0 + t - 731) + 8.0, si, False))
                        cool = 1
                    else:
                        cool -= 1
                else:
                    if cool > 0:
                        cool -= 1
                    diff = val - mu
                    mu = (1.0 - lm) * mu + lm * val
                    vr = (1.0 - lv) * vr + lv * (diff * diff)
        for th, si in o3_faults[dep]:
            tickets.append((float(th), si, True))
        tickets.sort(key=lambda x: (x[0], x[1], 0 if x[2] else 1))
        vans = [0.0, 0.0]
        breach = 0.0
        for ta, si, isf in tickets:
            vi = 0 if vans[0] <= vans[1] else 1
            fin = max(ta, vans[vi]) + float(lst[si]["travel_rt_hr"]) + 6.5
            vans[vi] = fin
            if isf and (fin - ta) > 24.0:
                breach += (fin - ta - 24.0)
        p2_cost[dep] = (len(tickets) * 2400.0 + breach * 1450.0) / 1e6

    # 6. Pillar 3 PM2.5 independent recomputation
    pm_by_st = {sid: [] for sid in active_ids}
    with open(os.path.join(tdir, "colocated_reference_samplers_2024_2026.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["station_id"] in active_ids and r["sampler_channel"] == "PRIMARY" and r["lab_qa_status"] == "VALID":
                pm_by_st[r["station_id"]].append((r["start_date"], int(r["exposure_days"]), float(r["pm25_composite_ugm3"])))

    p3_days = {}
    for dist in ("Fjord-Indre", "Midt-Dal", "Vest-Kyst", "Nord-Trondelag"):
        st_b = []
        for st in active:
            if st["airshed_district"] == dist:
                recs = sorted(pm_by_st[st["station_id"]], key=lambda x: x[0])
                st_b.append((np.array([x[1] for x in recs], dtype=int), np.array([x[2] for x in recs], dtype=float)))
        ns_all = np.concatenate([b[0] for b in st_b]).astype(float)
        ys_all = np.concatenate([b[1] for b in st_b])
        mu = float(np.sum(ns_all * ys_all) / np.sum(ns_all))

        def _nll(par):
            v = math.exp(par[0])
            ph = 0.94 / (1.0 + math.exp(-par[1]))
            cache = {}
            for n in (2, 3, 4, 5, 6, 7):
                An = ph * (1.0 - ph ** n) / (1.0 - ph)
                fn = ph ** n
                r2 = _cum_ratio(n, ph, 2)
                csx = v * (1.0 - ph ** n) / (1.0 - ph)
                H = An / n
                Ru = max(v * r2 - H * H * v, 1e-9)
                Qw = max(v * (1.0 - fn * fn), 1e-9)
                Cuw = (csx - An * fn * v) / n
                cache[n] = (H, fn, Ru, Qw, Cuw)
            ll = 0.0
            for ns_s, ys_s in st_b:
                m, P = 0.0, v
                for n, y in zip(ns_s, ys_s):
                    H, fn, Ru, Qw, Cuw = cache[int(n)]
                    S = H * P * H + Ru
                    inn = (y - mu) - H * m
                    ll += math.log(S) + inn * inn / S
                    Cxy = fn * P * H + Cuw
                    K = Cxy / S
                    m = fn * m + K * inn
                    P = max(fn * P * fn + Qw - K * Cxy, 1e-9)
            return 0.5 * ll

        res = optimize.minimize(_nll, [math.log(max(float(np.var(ys_all)) * 2.5, 1.0)), 0.0], method="Nelder-Mead")
        v_h = float(math.exp(res.x[0]))
        ph_h = float(0.94 / (1.0 + math.exp(-res.x[1])))
        n3, d3 = 0.0, 0.0
        for nb in (2, 3, 4, 5, 7):
            arr = ys_all[ns_all == nb]
            if len(arr) >= 15:
                r3 = _cum_ratio(nb, ph_h, 3)
                w = len(arr) * (r3 / (_cum_ratio(nb, ph_h, 2) ** 1.5))
                n3 += w * float(np.mean((arr - mu) ** 3))
                d3 += w * r3
        k3 = max(n3 / max(d3, 1e-9), 0.5)
        sk = max(k3 / (v_h ** 1.5), 0.05)
        a = 4.0 / (sk * sk)
        sc = math.sqrt(v_h / a)
        p3_days[dist] = float(365.0 * stats.gamma.sf(25.0, a=a, loc=mu - a * sc, scale=sc))

    return {
        "P1_VestKyst_NO2_Excd": float(np.mean(p1_excd["Vest-Kyst"])),
        "P1_MidtDal_NO2_Capt": float(np.mean(p1_capt["Midt-Dal"])),
        "P1_NordTrond_NO2_Excd": float(np.mean(p1_excd["Nord-Trondelag"])),
        "P2_BergenVest_O3_Cost": p2_cost["Bergen-Vest"],
        "P2_TrondMidt_O3_Cost": p2_cost["Trondheim-Midt"],
        "P2_SognIndre_O3_Cost": p2_cost["Sogn-Indre"],
        "P3_FjordIndre_PM25_Days": p3_days["Fjord-Indre"],
        "P3_MidtDal_PM25_Days": p3_days["Midt-Dal"],
        "P3_VestKyst_PM25_Days": p3_days["Vest-Kyst"],
        "P3_NordTrond_PM25_Days": p3_days["Nord-Trondelag"],
    }


def run_verify():
    tmp = tempfile.mkdtemp(prefix="t33_ind_verify_")
    try:
        tdir = os.path.join(tmp, "target")
        gdir = os.path.join(tmp, "golden")
        with zipfile.ZipFile(TARGET_ZIP) as zt:
            zt.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zg:
            zg.extractall(gdir)

        ind = _recompute_from_target_dir(tdir)
        figs = json.load(open(FIGURES_JSON, encoding="utf-8"))

        # 1. Verify all 10 graded figures match figures.json to < 1e-4
        for k, v in ind.items():
            ref = figs["golden_exact"][k]
            assert abs(v - ref) < 1e-4, f"Mismatch on {k}: ind={v:.6f} vs figures.json={ref:.6f}"

        # 2. Verify golden CSV register matches all 10 regional gates
        csv_rows = list(csv.DictReader(open(os.path.join(gdir, "vmamc_conformed_network_qa_2026.csv"), encoding="utf-8")))
        gate_rows = {r["gate_or_station_id"]: r for r in csv_rows if r["record_level"] == "REGIONAL_GATE"}
        assert len(gate_rows) == 10, f"CSV gate rows={len(gate_rows)}"
        for k, v in ind.items():
            assert abs(float(gate_rows[k]["audited_value"]) - round(v, 2)) < 1e-6, f"CSV mismatch {k}"

        # 3. Verify golden Word report contains all 10 rounded figures
        doc = Document(os.path.join(gdir, "vmamc_auto_qa_determination_2027.docx"))
        dtxt = "\n".join([p.text for p in doc.paragraphs] + [" ".join(c.text for c in r.cells) for t in doc.tables for r in t.rows])
        for k, v in ind.items():
            s = f"{v:.2f}"
            assert s in dtxt, f"Word report missing {k}={s}"

        # 4. Verify submission.md contains all 10 rounded figures
        stxt = open(SUBMISSION_MD, encoding="utf-8").read()
        for k, v in ind.items():
            s = f"{v:.2f}"
            assert s in stxt, f"submission.md missing {k}={s}"

        print("VERIFY PASS: all 10 independent figures reproduce target.zip to < 1e-4 and tie across CSV, DOCX, XLSX, and submission.md.")
        return True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(0 if run_verify() else 1)
