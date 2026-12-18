#!/usr/bin/env python3
"""task33/generator/reader.py: Reconstruct the unified VMAMC monitoring network strictly from task33/target/.

Zero imports of core.simulate_network; reads only the cut files under target_dir so every downstream
figure, golden deliverable, and submission block is 100% derived from the shipped bundle.
"""
import csv
import datetime as dt
import json
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def _parse_iso_utc(ts_str):
    return dt.datetime.strptime(ts_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def read_pack(target_dir=None):
    tdir = target_dir or WD.TARGET_DIR
    epoch_dt = dt.datetime(2024, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    yr2026_dt = dt.datetime(2026, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    yr2026_start_day = 731
    n_days_total = 1096
    n_hrs_2026 = 365 * 24  # 8,760

    # 1. Master station registry
    reg = json.load(open(os.path.join(tdir, WD.TARGET_FILES["registry_json"]), "r", encoding="utf-8"))
    stations = []
    for idx, row in enumerate(reg["stations"]):
        s_day = WD.date_to_day(row["commissioned_date"])
        e_day = n_days_total if row["decommissioned_date"] is None else WD.date_to_day(row["decommissioned_date"])
        stations.append({
            "idx": idx,
            "station_id": row["station_id"],
            "station_name": row["station_name"],
            "district": row["airshed_district"],
            "depot": row["service_depot"],
            "start_day": s_day,
            "end_day": e_day,
            "active_2026": row["decommissioned_date"] is None,
            "travel_rt_hr": float(row["travel_rt_hr"]),
            "service_hr": float(row["travel_rt_hr"]) + core.O3_ON_SITE_HR,
            "no2_analyzer_model": row["no2_analyzer_model"],
        })
    active_stations = [s for s in stations if s["active_2026"]]
    active_ids = {s["station_id"] for s in active_stations}
    st_by_id = {s["station_id"]: s for s in stations}

    # 2. Specialty-gas cylinder metrology ledger
    cylinders = {}
    with open(os.path.join(tdir, WD.TARGET_FILES["cyl_tsv"]), "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            cid = r["cylinder_serial"]
            ra_d = r["reassay_date"].strip()
            ra_c = r["reassay_conc_ugm3"].strip()
            cylinders[cid] = {
                "cylinder_serial": cid,
                "gas_batch_id": r["gas_batch_id"],
                "supplier_name": r["supplier_name"],
                "fill_day": WD.date_to_day(r["fill_date"]),
                "certified_conc": float(r["certified_conc_ugm3"]),
                "reassayed": bool(ra_d and ra_c),
                "reassay_day": WD.date_to_day(ra_d) if ra_d else None,
                "reassay_conc": float(ra_c) if ra_c else None,
            }

    # 3. Continuous hourly NO2 telemetry (count all 2024-2026 rows; load 2026 active 8,760h vectors)
    no2_2026 = {sid: np.full(n_hrs_2026, np.nan, dtype=float) for sid in active_ids}
    no2_total_rows = 0
    no2_missing_rows = 0
    no2_2026_active_rows = 0
    with open(os.path.join(tdir, WD.TARGET_FILES["no2_csv"]), "r", encoding="utf-8") as fh:
        rd = csv.reader(fh)
        next(rd)  # header
        for row in rd:
            no2_total_rows += 1
            sid, ts, val_s = row[0], row[1], row[2]
            if not val_s:
                no2_missing_rows += 1
            if sid in active_ids and ts >= "2026-01-01T00:00:00Z":
                no2_2026_active_rows += 1
                hr = int((_parse_iso_utc(ts) - yr2026_dt).total_seconds() // 3600)
                if 0 <= hr < n_hrs_2026 and val_s:
                    no2_2026[sid][hr] = float(val_s)

    # 4. Automated 72h zero/span checks (count all 2024-2026; load 2026 active checks)
    checks_2026 = {sid: [] for sid in active_ids}
    span_total_rows = 0
    with open(os.path.join(tdir, WD.TARGET_FILES["span_csv"]), "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            span_total_rows += 1
            sid = r["station_id"]
            ts = r["check_utc"]
            if sid in active_ids and ts >= "2026-01-01T00:00:00Z":
                chk_dt = _parse_iso_utc(ts)
                hr_end = int((chk_dt - yr2026_dt).total_seconds() // 3600) + 1
                h0 = max(0, hr_end - 72)
                abs_day = yr2026_start_day + (hr_end // 24)
                checks_2026[sid].append({
                    "h0": h0,
                    "h1": hr_end,
                    "abs_day": abs_day,
                    "check_dt": chk_dt,
                    "reported_cyl": r["reported_cylinder_serial"],
                    "span_read": float(r["span_read_ugm3"]),
                    "span_err_pct": float(r["span_err_pct"]),
                })
    for sid in checks_2026:
        checks_2026[sid].sort(key=lambda c: c["h1"])
        for ci, c in enumerate(checks_2026[sid]):
            c["check_idx"] = ci

    # 5. Unified CMMS field service work orders (physical cylinder swaps, portable-ref audits, O3 UV-lamp faults)
    wo_total_rows = 0
    swaps_by_sid = {sid: [] for sid in active_ids}
    audits_2026_by_sid = {sid: [] for sid in active_ids}
    faults_2026_by_dep = {dep: [] for dep in core.DEPOTS}
    # Sort depot stations alphabetically by station_id ascending per Manual Sec. 3.2(d) FIFO tie-break rule
    dep_stns_sorted = {
        dep: sorted([s for s in active_stations if s["depot"] == dep], key=lambda s: s["station_id"])
        for dep in core.DEPOTS
    }
    dep_stn_index = {
        dep: {st["station_id"]: si for si, st in enumerate(dep_stns_sorted[dep])}
        for dep in core.DEPOTS
    }
    with open(os.path.join(tdir, WD.TARGET_FILES["wo_ndjson"]), "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            wo_total_rows += 1
            rec = json.loads(line)
            sid = rec["station_id"]
            wtype = rec["work_order_type"]
            t_dt = _parse_iso_utc(rec["logged_utc"])
            abs_day = (t_dt.date() - WD.EPOCH_START).days

            if sid in active_ids and wtype in ("NO2_CYLINDER_SWAP", "NO2_PORTABLE_REF_AUDIT"):
                if rec.get("cylinder_installed"):
                    swaps_by_sid[sid].append((t_dt, abs_day, rec["cylinder_installed"]))
                if abs_day >= yr2026_start_day and rec.get("as_found_span_pct") is not None:
                    audits_2026_by_sid[sid].append({
                        "station_id": sid,
                        "logged_dt": t_dt,
                        "abs_day": abs_day,
                        "is_swap": (wtype == "NO2_CYLINDER_SWAP"),
                        "cylinder_installed": rec.get("cylinder_installed"),
                        "cylinder_removed": rec.get("cylinder_removed"),
                        "as_found_span_pct": float(rec["as_found_span_pct"]),
                    })
            elif sid in active_ids and wtype == "O3_UV_LAMP_FAULT":
                f_dt = _parse_iso_utc(rec["fault_onset_utc"])
                if f_dt >= yr2026_dt:
                    t_hr = (f_dt - yr2026_dt).total_seconds() / 3600.0
                    dep = st_by_id[sid]["depot"]
                    faults_2026_by_dep[dep].append((float(t_hr), dep_stn_index[dep][sid]))

    # Reconstruct 2026 physical cylinder custody epochs via literal check_dt >= swap_dt timestamps
    station_no2 = {}
    for st in active_stations:
        sid = st["station_id"]
        sw = sorted(swaps_by_sid[sid], key=lambda x: x[0])
        pre = [x for x in sw if x[0] < yr2026_dt]
        in26 = [x for x in sw if x[0] >= yr2026_dt]
        cur_cyl = pre[-1][2]
        epochs = []
        d_prev = yr2026_start_day
        for sw_dt, d_sw, c_new in in26:
            epochs.append((d_prev, d_sw, cur_cyl))
            cur_cyl = c_new
            d_prev = d_sw
        epochs.append((d_prev, n_days_total, cur_cyl))

        def _custody_dt(q_dt, sw_list=sw):
            c = sw_list[0][2]
            for sw_dt, _, cid in sw_list:
                if sw_dt <= q_dt:
                    c = cid
                else:
                    break
            return c

        chks = checks_2026[sid]
        n_chk = len(chks)
        wos = sorted(audits_2026_by_sid[sid], key=lambda x: x["logged_dt"])
        for wo in wos:
            hr_v = (wo["abs_day"] - yr2026_start_day) * 24
            ci = min(max(hr_v // 72, 0), n_chk - 1)
            chk = chks[ci]
            wo["concurrent_auto_span_err_pct"] = chk["span_err_pct"]
            wo["phys_cyl_before"] = _custody_dt(chk["check_dt"])

        rec_arr = no2_2026[sid]
        station_no2[sid] = {
            "station": st,
            "no2_rec": rec_arr,
            "missing_mask": np.isnan(rec_arr),
            "checks": chks,
            "wos": wos,
            "swap_epochs": epochs,
            "swap_events": sw,
        }

    # 6. Daily O3 watchdog historian (2024-2026), depot stations sorted by station_id ascending
    o3_total_rows = 0
    o3_missing_rows = 0
    depot_o3 = {}
    for dep in core.DEPOTS:
        dep_stns = dep_stns_sorted[dep]
        n_s = len(dep_stns)
        depot_o3[dep] = {
            "stations": dep_stns,
            "service_hr": np.array([s["service_hr"] for s in dep_stns], dtype=float),
            "o3_mat": np.full((n_s, n_days_total), np.nan, dtype=float),
            "hist_mu": np.full((n_s, n_days_total), np.nan, dtype=float),
            "hist_sd": np.full((n_s, n_days_total), np.nan, dtype=float),
            "hist_alert": np.zeros((n_s, n_days_total), dtype=bool),
            "faults_2026": sorted(faults_2026_by_dep[dep]),
            "yr2026_start": yr2026_start_day,
        }

    with open(os.path.join(tdir, WD.TARGET_FILES["o3_csv"]), "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            o3_total_rows += 1
            sid = r["station_id"]
            y_s = r["mda8_o3_ugm3"].strip()
            if not y_s:
                o3_missing_rows += 1
            if sid not in active_ids:
                continue
            d_idx = WD.date_to_day(r["date_utc"])
            dep = st_by_id[sid]["depot"]
            si = dep_stn_index[dep][sid]
            dd = depot_o3[dep]
            if y_s:
                dd["o3_mat"][si, d_idx] = float(y_s)
            dd["hist_mu"][si, d_idx] = float(r["o3_ref_mean"])
            dd["hist_sd"][si, d_idx] = float(r["o3_ref_sd"])
            dd["hist_alert"][si, d_idx] = (r["watchdog_alert_status"].strip() == "1")

    # 7. Co-located gravimetric PM2.5 cassettes (2024-2026)
    pm25_total_rows = 0
    pm25_void_rows = 0
    pm25_by_sid = {sid: [] for sid in active_ids}
    with open(os.path.join(tdir, WD.TARGET_FILES["pm25_tsv"]), "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            pm25_total_rows += 1
            status = r["lab_qa_status"].strip()
            val_s = r["pm25_composite_ugm3"].strip()
            if status != "VALID" or not val_s:
                pm25_void_rows += 1
                continue
            sid = r["station_id"]
            if sid in active_ids and r["sampler_channel"].strip() == "PRIMARY":
                pm25_by_sid[sid].append((r["start_date"], int(r["exposure_days"]), float(val_s)))

    district_pm25 = {}
    for dist in core.DISTRICTS:
        dist_stns = [s for s in active_stations if s["district"] == dist]
        st_blocks = []
        for st in dist_stns:
            sid = st["station_id"]
            recs = sorted(pm25_by_sid[sid], key=lambda x: x[0])
            ns = np.array([x[1] for x in recs], dtype=int)
            ys = np.array([x[2] for x in recs], dtype=float)
            st_blocks.append((sid, ns, ys))
        district_pm25[dist] = {"stations": dist_stns, "st_blocks": st_blocks}

    return {
        "stations": stations,
        "active_stations": active_stations,
        "cylinders": cylinders,
        "station_no2": station_no2,
        "depot_o3": depot_o3,
        "district_pm25": district_pm25,
        "archive_counts": {
            "total_stations": len(stations),
            "active_stations": len(active_stations),
            "retired_stations": len(stations) - len(active_stations),
            "cylinder_rows": len(cylinders),
            "cylinder_reassays": sum(1 for c in cylinders.values() if c["reassayed"]),
            "no2_total_rows": no2_total_rows,
            "no2_missing_rows": no2_missing_rows,
            "no2_2026_active_rows": no2_2026_active_rows,
            "span_total_rows": span_total_rows,
            "wo_total_rows": wo_total_rows,
            "o3_total_rows": o3_total_rows,
            "o3_missing_rows": o3_missing_rows,
            "o3_faults_2026": sum(len(dd["faults_2026"]) for dd in depot_o3.values()),
            "pm25_total_rows": pm25_total_rows,
            "pm25_void_rows": pm25_void_rows,
            "pm25_valid_active_rows": sum(len(b[1]) for dd in district_pm25.values() for b in dd["st_blocks"]),
        },
    }


if __name__ == "__main__":
    p = read_pack()
    print("Read pack cleanly:", json.dumps(p["archive_counts"], indent=2))
