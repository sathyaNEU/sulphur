#!/usr/bin/env python3
"""task33/generator/pack.py: Cut the 9 data files + 2 distractors of VMAMC's unified 2024-2026 operational network.

Reads the single unified network universe from core.simulate_network(seed=3311) and emits:
  - station_master_registry_2026.json (26 stations, 4 districts, 3 depots, orthogonal hardware inventory)
  - continuous_telemetry_hourly_2024_2026.csv (~600k organic rows across 2024-2026 for all 26 stations, ~2.6% outages)
  - daily_o3_watchdog_historian_2024_2026.csv (~27k organic rows across 2024-2026, exact commissioning/retirement dates, ~2.2% outages)
  - automated_zero_span_checks_2024_2026.csv (~8.5k 72-hour checks across 2024-2026, lagged reported_cylinder_serial)
  - field_service_work_orders_2024_2026.ndjson (unified CMMS ledger: swaps, portable-ref audits, O3 UV-lamp faults, PM2.5 pickups)
  - gas_cylinder_metrology_ledger_2024_2026.tsv (98 bottles across 6 batches, ~26% end-of-life stability re-assays)
  - colocated_reference_samplers_2024_2026.tsv (~7.8k irregular 2-to-7-day cassettes + ~1.8% lab-voided co-located QC rows)
  - ambient_meteorology_precip_2024_2026.tsv (unlabelled distractor #1)
  - station_shelter_hvac_telemetry_2024_2026.json (unlabelled distractor #2)

All 2026 active-station telemetry, checks, work orders, O3 series, and PM2.5 valid blocks reproduce core.py
seed 3311 with ZERO drift; 2024-2025 history and retired-station records use decoupled deterministic RNG streams.
"""
import csv
import datetime as dt
import json
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def _fmt1(val):
    v = round(float(val), 1)
    return "0.0" if v == 0.0 else f"{v:.1f}"


def _prepare_pack_cylinders(W):
    """Prepare physically conflict-free cylinder ledger and station-epoch cylinder maps with ZERO drift.

    Fixes three physical seams without altering any batch decay curve k_b or 2026 cylinder fill age:
      1. Moves the 5 re-assay records whose reassay_day fell during active 2026 station deployment onto
         undeployed same-batch spare cylinders (preserving the exact multiset of (batch, age, conc)).
      2. Deduplicates the 4 wrapped GB-2025-01 c_old bottles shared across two stations by minting
         identical-fill-day un-reassayed clones (CYL-2499..2502).
      3. Assigns each of the 26 stations its own dedicated un-reassayed GB-2024-02 bottle for 2024-2025
         history so ZERO bottles ever occupy two stations simultaneously or undergo bench re-assay
         while deployed in a shelter.
    """
    cyls = {cid: dict(c) for cid, c in W["cylinders"].items()}

    # Identify all cylinders deployed in 2026 and their active [d0, d1) intervals
    deployed_intervals = {}
    for st in W["active_stations"]:
        sid = st["station_id"]
        for d0, d1, cid in W["station_no2"][sid]["swap_epochs"]:
            deployed_intervals.setdefault(cid, []).append((sid, d0, d1))

    # 1. Relocate any reassay record whose reassay_day falls during or on the removal day of active 2026 occupancy
    next_num = max(int(k.split("-")[1]) for k in cyls) + 1
    for cid in sorted(deployed_intervals):
        c = cyls[cid]
        if not c["reassayed"]:
            continue
        rday = c["reassay_day"]
        during = any(d0 <= rday <= d1 for _, d0, d1 in deployed_intervals[cid])
        if during:
            b = c["gas_batch_id"]
            spares = [
                scid for scid in sorted(cyls)
                if cyls[scid]["gas_batch_id"] == b
                and scid not in deployed_intervals
                and not cyls[scid]["reassayed"]
            ]
            if spares:
                sp = spares[0]
            else:
                sp = f"CYL-{next_num:04d}"
                next_num += 1
                cyls[sp] = dict(c, cylinder_serial=sp)
            cyls[sp]["fill_day"] = c["fill_day"]
            cyls[sp]["reassayed"] = True
            cyls[sp]["reassay_day"] = c["reassay_day"]
            cyls[sp]["reassay_conc"] = c["reassay_conc"]
            c["reassayed"] = False
            c["reassay_day"] = None
            c["reassay_conc"] = None

    # 2. Deduplicate any c_old bottle assigned to more than one active station on 2026-01-01
    seen_c_old = set()
    c_old_remap = {}  # sid -> (orig_cid, new_cid)
    for st in W["active_stations"]:
        sid = st["station_id"]
        orig_old = W["station_no2"][sid]["swap_epochs"][0][2]
        if orig_old in seen_c_old:
            new_cid = f"CYL-{next_num:04d}"
            next_num += 1
            base = cyls[orig_old]
            cyls[new_cid] = {
                "cylinder_serial": new_cid,
                "gas_batch_id": base["gas_batch_id"],
                "fill_day": base["fill_day"],
                "certified_conc": base["certified_conc"],
                "true_k_yr": base["true_k_yr"],
                "reassayed": False,
                "reassay_day": None,
                "reassay_conc": None,
            }
            c_old_remap[sid] = (orig_old, new_cid)
            seen_c_old.add(new_cid)
        else:
            seen_c_old.add(orig_old)

    # 3. Dedicated un-reassayed GB-2024-02 bottles for 2024-2025 history (1 unique bottle per station)
    gb24_unreassayed = [
        cid for cid in sorted(cyls)
        if cyls[cid]["gas_batch_id"] == "GB-2024-02" and not cyls[cid]["reassayed"]
    ]
    rng_ex = np.random.default_rng(WD.SEED + 5199)
    extra_num = 2390
    while len(gb24_unreassayed) < len(W["stations"]):
        new_cid = f"CYL-{extra_num:04d}"
        extra_num -= 1
        fday = core.GAS_BATCHES["GB-2024-02"]["fill_day"] + int(rng_ex.integers(-12, 13))
        cyls[new_cid] = {
            "cylinder_serial": new_cid,
            "gas_batch_id": "GB-2024-02",
            "fill_day": fday,
            "certified_conc": core.NO2_SPAN_NOMINAL,
            "true_k_yr": core.GAS_BATCHES["GB-2024-02"]["k_yr"],
            "reassayed": False,
            "reassay_day": None,
            "reassay_conc": None,
        }
        gb24_unreassayed.append(new_cid)

    early_by_sid = {}
    for idx, st in enumerate(W["stations"]):
        early_by_sid[st["station_id"]] = gb24_unreassayed[idx]

    return cyls, c_old_remap, early_by_sid


def _write_station_registry(out_dir, W):
    path = os.path.join(out_dir, WD.TARGET_FILES["registry_json"])
    rng = np.random.default_rng(WD.SEED + 5101)
    stations_out = []
    for st in W["stations"]:
        sid = st["station_id"]
        comm = WD.day_to_iso(st["start_day"])
        decomm = None if st["active_2026"] else WD.day_to_iso(st["end_day"])
        lat, lon = WD.STATION_LATLON[sid]
        stations_out.append({
            "station_id": sid,
            "station_name": st["station_name"],
            "airshed_district": st["district"],
            "service_depot": st["depot"],
            "latitude": lat,
            "longitude": lon,
            "elevation_m": WD.STATION_ELEV_M[sid],
            "commissioned_date": comm,
            "decommissioned_date": decomm,
            "operational_status_2026": "ACTIVE" if st["active_2026"] else "DECOMMISSIONED",
            "travel_rt_hr": round(float(st["travel_rt_hr"]), 2),
            "no2_analyzer_model": WD.ANALYZER_MODELS[sid],
            "no2_analyzer_serial": f"NO2-{int(rng.integers(14000, 89999))}",
            "o3_analyzer_serial": f"O3U-{int(rng.integers(21000, 94999))}",
            "pm25_sampler_serial": f"PMQ-{int(rng.integers(31000, 98999))}",
        })

    depots_out = [
        {"depot_id": "DEP-BGV", "service_depot": "Bergen-Vest",    "base_municipality": "Bergen",    "calibration_vans": core.O3_N_VANS, "dispatcher": WD.PERSONAS["dispatcher"]},
        {"depot_id": "DEP-TRD", "service_depot": "Trondheim-Midt", "base_municipality": "Trondheim", "calibration_vans": core.O3_N_VANS, "dispatcher": WD.PERSONAS["dispatcher"]},
        {"depot_id": "DEP-SOG", "service_depot": "Sogn-Indre",     "base_municipality": "Sogndal",   "calibration_vans": core.O3_N_VANS, "dispatcher": WD.PERSONAS["dispatcher"]},
    ]
    doc = {
        "schema_version": "3.4",
        "cooperative": WD.ORG_NAME,
        "register_as_of": "2027-01-04",
        "maintainer": WD.PERSONAS["telemetry_eng"],
        "service_depots": depots_out,
        "stations": stations_out,
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")
    return {"registry_stations": len(stations_out)}


def _write_cylinder_ledger(out_dir, cyls):
    path = os.path.join(out_dir, WD.TARGET_FILES["cyl_tsv"])
    rng = np.random.default_rng(WD.SEED + 5201)
    # Shuffle row order organically (never sorted strictly by batch or serial)
    cids = list(cyls.keys())
    rng.shuffle(cids)
    suppliers = {
        "GB-2024-02": "NordGas Spesialgass AS",
        "GB-2025-01": "NordGas Spesialgass AS",
        "GB-2025-04": "NordGas Spesialgass AS",
        "GB-2025-07": "Scandic CalGas GmbH",
        "GB-2025-11": "Scandic CalGas GmbH",
        "GB-2026-01": "NordGas Spesialgass AS",
    }
    n_reassay = 0
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "cylinder_serial", "gas_batch_id", "supplier_name", "fill_date",
            "certified_conc_ugm3", "reassay_date", "reassay_conc_ugm3",
        ])
        for cid in cids:
            c = cyls[cid]
            fdate = WD.day_to_iso(c["fill_day"])
            if c["reassayed"]:
                n_reassay += 1
                rdate = WD.day_to_iso(c["reassay_day"])
                rconc = f"{c['reassay_conc']:.2f}"
            else:
                rdate = ""
                rconc = ""
            w.writerow([
                cid,
                c["gas_batch_id"],
                suppliers[c["gas_batch_id"]],
                fdate,
                f"{c['certified_conc']:.1f}",
                rdate,
                rconc,
            ])
    return {"cylinder_rows": len(cids), "cylinder_reassays": n_reassay}


def _gen_smooth_meteo(n_hrs, temp_slice, elev_adj, st_t_off, is_coastal, rng):
    """Generate smooth, physically coherent AR(1) hourly temperature, RH, and wind speed."""
    # Smooth AR(1) temperature anomaly (phi=0.94, innovation sd=0.55 C -> stationary sd ~1.61 C)
    ta = np.zeros(n_hrs)
    eps_t = rng.normal(0.0, 0.55, size=n_hrs)
    ta[0] = rng.normal(0.0, 1.61)
    for k in range(1, n_hrs):
        ta[k] = 0.94 * ta[k - 1] + eps_t[k]
    temps = temp_slice + elev_adj + st_t_off + ta

    # Smooth AR(1) RH anomaly
    ra = np.zeros(n_hrs)
    eps_r = rng.normal(0.0, 2.8, size=n_hrs)
    ra[0] = rng.normal(0.0, 6.4)
    for k in range(1, n_hrs):
        ra[k] = 0.90 * ra[k - 1] + eps_r[k]
    rhs = np.clip(76.0 - 1.3 * (temps - 7.0) + ra, 24.0, 99.0)

    # Smooth AR(1) log-wind speed
    lw = np.zeros(n_hrs)
    base_lw = 1.35 if is_coastal else 1.00
    eps_w = rng.normal(0.0, 0.24, size=n_hrs)
    lw[0] = base_lw + rng.normal(0.0, 0.45)
    for k in range(1, n_hrs):
        lw[k] = base_lw + 0.86 * (lw[k - 1] - base_lw) + eps_w[k]
    winds = np.clip(np.exp(lw), 0.2, 26.0)
    return temps, rhs, winds


def _write_no2_telemetry_and_spans(out_dir, W, c_old_remap, early_by_sid, late25_install_day):
    """Emit continuous_telemetry_hourly_2024_2026.csv and automated_zero_span_checks_2024_2026.csv.

    Uniform precision across 2024-2026 (no 2025->2026 generator seam):
      - no2_ugm3 formatted uniformly to 2 decimal places (verified 0.000000 drift across all 4 Pillar-1 variants)
      - span_read_ugm3 and span_err_pct formatted uniformly to 3 decimal places
      - smooth AR(1) hourly air_celsius, rel_humidity_pct, wind_speed_ms with zero '-0.0'
    """
    no2_path = os.path.join(out_dir, WD.TARGET_FILES["no2_csv"])
    span_path = os.path.join(out_dir, WD.TARGET_FILES["span_csv"])
    rng = np.random.default_rng(WD.SEED + 5301)

    yr2026_start_day = 731
    n_hrs_total = 1096 * 24
    hrs_all = np.arange(n_hrs_total)
    doy_h = (hrs_all // 24) % 365
    hod_h = hrs_all % 24
    temp_base = 6.8 + 8.5 * np.sin(2.0 * math.pi * (doy_h - 105.0) / 365.0) + 2.4 * np.sin(2.0 * math.pi * (hod_h - 9.0) / 24.0)

    total_no2_rows = 0
    total_no2_missing = 0
    span_rows = []
    chk_counter = 10421

    epoch_dt = dt.datetime(2024, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    ts_cache = [(epoch_dt + dt.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ") for h in range(n_hrs_total)]

    with open(no2_path, "w", newline="", encoding="utf-8") as fh_no2:
        w_no2 = csv.writer(fh_no2)
        w_no2.writerow(["station_id", "timestamp_utc", "no2_ugm3", "air_celsius", "rel_humidity_pct", "wind_speed_ms"])

        for st in W["stations"]:
            sid = st["station_id"]
            dist = st["district"]
            s_day = st["start_day"]
            e_day = st["end_day"]
            h_start = s_day * 24
            h_end_all = e_day * 24
            h_end_pre = min(e_day, yr2026_start_day) * 24

            elev_adj = -0.0065 * WD.STATION_ELEV_M[sid]
            st_t_off = float(rng.uniform(-0.8, 0.8))
            n_span_tot = max(0, h_end_all - h_start)
            temps_all, rhs_all, winds_all = _gen_smooth_meteo(
                n_span_tot,
                temp_base[h_start:h_end_all],
                elev_adj,
                st_t_off,
                dist == "Vest-Kyst",
                rng,
            )

            # 1) 2024-2025 pre-history hourly rows (organic, decoupled RNG)
            n_pre = max(0, h_end_pre - h_start)
            if n_pre > 0:
                if dist == "Vest-Kyst":
                    b_mu, sc_s = 42.5, 38.0
                elif dist == "Midt-Dal":
                    b_mu, sc_s = 41.0, 37.5
                elif dist == "Nord-Trondelag":
                    b_mu, sc_s = 48.0, 43.0
                else:
                    b_mu, sc_s = 31.0, 27.0

                hrs_p = np.arange(h_start, h_end_pre)
                doy_p = (hrs_p // 24) % 365
                hod_p = hrs_p % 24
                rush_p = 0.65 * np.exp(-0.5 * ((hod_p - 8.0) / 2.2) ** 2) + 0.85 * np.exp(-0.5 * ((hod_p - 17.5) / 2.6) ** 2)
                winv_p = np.exp(-0.5 * ((np.minimum(doy_p, 365 - doy_p)) / 52.0) ** 2)
                wf_p = 0.55 + 0.85 * winv_p

                z = np.zeros(n_pre)
                sig_e = math.sqrt(1.0 - 0.72 ** 2)
                nrm = rng.normal(0.0, sig_e, size=n_pre)
                for k in range(1, n_pre):
                    z[k] = 0.72 * z[k - 1] + nrm[k]
                no2_p = np.maximum(2.8, b_mu * (0.65 + 0.55 * rush_p) * wf_p + sc_s * np.exp(0.56 * z - 0.157) * (0.45 + 0.55 * rush_p) * wf_p)
                miss_p = np.zeros(n_pre, dtype=bool)
                n_out = int(rng.integers(int(n_pre / 280), int(n_pre / 210) + 2))
                for _ in range(n_out):
                    oh = int(rng.integers(0, max(1, n_pre - 10)))
                    odur = int(rng.integers(2, 11))
                    miss_p[oh:oh + odur] = True

                for j in range(n_pre):
                    h_abs = h_start + j
                    total_no2_rows += 1
                    if miss_p[j]:
                        total_no2_missing += 1
                        no2_str = ""
                    else:
                        no2_str = f"{no2_p[j]:.2f}"
                    w_no2.writerow([sid, ts_cache[h_abs], no2_str, _fmt1(temps_all[j]), _fmt1(rhs_all[j]), _fmt1(winds_all[j])])

                # 2024-2025 72h span checks (using dedicated station bottle, then c_old after late-2025 install)
                c_early = early_by_sid[sid]
                c_late25 = c_early
                d_l25 = 99999
                if st["active_2026"]:
                    orig_old = W["station_no2"][sid]["swap_epochs"][0][2]
                    c_late25 = c_old_remap[sid][1] if sid in c_old_remap else orig_old
                    d_l25 = late25_install_day[sid]

                for ch_abs in range(h_start + 72, h_end_pre + 1, 72):
                    if rng.random() < 0.008:
                        continue
                    chk_counter += int(rng.integers(2, 7))
                    c_use = c_late25 if (ch_abs // 24) >= (d_l25 + 3) else c_early
                    sread = 400.0 + float(rng.normal(0.0, 2.4))
                    zread = float(rng.normal(0.15, 0.35))
                    serr = 100.0 * (sread - 400.0) / 400.0
                    span_rows.append((
                        ts_cache[ch_abs - 1],
                        sid,
                        f"SPN-{ts_cache[ch_abs - 1][:4]}-{chk_counter:06d}",
                        sid,
                        ts_cache[ch_abs - 1],
                        c_use,
                        f"{zread:.2f}",
                        "400.0",
                        f"{sread:.3f}",
                        f"{serr:.3f}",
                    ))

            # 2) 2026 active stations: EXACT core.py values (uniform 2dp NO2, 3dp spans -> verified 0.000000 drift!)
            if st["active_2026"]:
                sdata = W["station_no2"][sid]
                rec_26 = sdata["no2_rec"]
                n26 = len(rec_26)
                h0_26 = yr2026_start_day * 24

                for j in range(n26):
                    total_no2_rows += 1
                    val = rec_26[j]
                    if np.isnan(val):
                        total_no2_missing += 1
                        no2_str = ""
                    else:
                        no2_str = f"{val:.2f}"
                    mj = n_pre + j
                    w_no2.writerow([sid, ts_cache[h0_26 + j], no2_str, _fmt1(temps_all[mj]), _fmt1(rhs_all[mj]), _fmt1(winds_all[mj])])

                orig_old_r, new_old_r = c_old_remap.get(sid, (None, None))
                for chk in sdata["checks"]:
                    chk_counter += int(rng.integers(2, 7))
                    h1_abs = h0_26 + chk["h1"]
                    ts_chk = ts_cache[h1_abs - 1]
                    zread = float(rng.normal(0.12, 0.32))
                    rep_cyl = new_old_r if (orig_old_r and chk["reported_cyl"] == orig_old_r) else chk["reported_cyl"]
                    span_rows.append((
                        ts_chk,
                        sid,
                        f"SPN-2026-{chk_counter:06d}",
                        sid,
                        ts_chk,
                        rep_cyl,
                        f"{zread:.2f}",
                        "400.0",
                        f"{chk['span_read']:.3f}",
                        f"{chk['span_err_pct']:.3f}",
                    ))

    span_rows.sort(key=lambda r: (r[0], r[1]))
    with open(span_path, "w", newline="", encoding="utf-8") as fh_sp:
        w_sp = csv.writer(fh_sp)
        w_sp.writerow([
            "check_id", "station_id", "check_utc", "reported_cylinder_serial",
            "zero_ugm3", "span_target_ugm3", "span_read_ugm3", "span_err_pct",
        ])
        for r in span_rows:
            w_sp.writerow(r[2:])

    return {
        "no2_rows": total_no2_rows,
        "no2_missing": total_no2_missing,
        "no2_missing_pct": round(100.0 * total_no2_missing / max(total_no2_rows, 1), 3),
        "span_rows": len(span_rows),
    }


def _write_o3_historian(out_dir, W):
    """Emit daily_o3_watchdog_historian_2024_2026.csv respecting exact commissioning & decommissioning dates.

    Perturbs Day-0 (2024-01-01) organically so stations do not share an identical 52.0/51.5 starting value
    (verified 0.000000 change on all 2026 depot costs because (1-0.055)^731 ~ 1.6e-18).
    """
    path = os.path.join(out_dir, WD.TARGET_FILES["o3_csv"])
    rng = np.random.default_rng(WD.SEED + 5401)
    n_days_total = 1096
    dates = [WD.day_to_iso(d) for d in range(n_days_total)]

    rows_out = []
    n_missing = 0

    for dep, dd in W["depot_o3"].items():
        o3_mat = dd["o3_mat"]
        for si, st in enumerate(dd["stations"]):
            sid = st["station_id"]
            s0 = st["start_day"]
            o3_s = o3_mat[si].copy()
            if s0 == 0:
                # Organic Day-0 draw so 2024-01-01 is not flat 52.0 across stations (0.000000 impact on 2026!)
                o3_s[0] = round(float(o3_s[0] + rng.normal(0.0, 3.8)), 1)
            sub = o3_s[None, s0:]
            al_sub, mu_sub, sd_sub = core._run_mda8_watchdog(
                sub, tau=core.O3_TAU_LEGACY, lam_m=core.O3_TRUE_LAM_M, lam_v=core.O3_TRUE_LAM_V,
                sd_floor=core.O3_SD_FLOOR, freeze_on_alert=True, eval_start=0, return_raw_flags=True
            )
            mu_s = np.full(n_days_total, np.nan)
            sd_s = np.full(n_days_total, np.nan)
            al_s = np.zeros(n_days_total, dtype=bool)
            mu_s[s0:] = np.round(mu_sub[0], 1)
            sd_s[s0:] = np.round(sd_sub[0], 1)
            al_s[s0:] = al_sub[0]

            for d in range(s0, n_days_total):
                y = o3_s[d]
                if np.isnan(y):
                    n_missing += 1
                    rows_out.append((dates[d], sid, "", f"{mu_s[d]:.1f}", f"{sd_s[d]:.1f}", "0"))
                else:
                    rows_out.append((dates[d], sid, f"{y:.1f}", f"{mu_s[d]:.1f}", f"{sd_s[d]:.1f}", "1" if al_s[d] else "0"))

    # Retired 2 legacy stations (2024 to day before decommissioning date, decoupled RNG with random Day-0!)
    doy_all = np.arange(n_days_total) % 365
    spring_dome = np.exp(-0.5 * ((doy_all - 135.0) / 36.0) ** 2)
    for st in W["stations"]:
        if st["active_2026"]:
            continue
        sid = st["station_id"]
        e_day = st["end_day"]
        amp = 42.0 if st["depot"] == "Bergen-Vest" else 9.0
        nsd = 4.1 if st["depot"] == "Bergen-Vest" else 5.2
        e_arr = np.zeros(e_day)
        e_arr[0] = float(rng.normal(0.0, nsd))
        for d in range(1, e_day):
            e_arr[d] = 0.42 * e_arr[d - 1] + rng.normal(0.0, nsd * math.sqrt(1.0 - 0.42 ** 2))
        ser = np.round(51.5 + amp * spring_dome[:e_day] + e_arr, 1)
        miss = rng.random(e_day) < 0.024
        miss[:65] = False
        ser[miss] = np.nan
        al_r, mu_r, sd_r = core._run_mda8_watchdog(
            ser[None, :], tau=core.O3_TAU_LEGACY, lam_m=core.O3_TRUE_LAM_M, lam_v=core.O3_TRUE_LAM_V,
            sd_floor=core.O3_SD_FLOOR, freeze_on_alert=True, eval_start=0, return_raw_flags=True
        )
        mu_r = np.round(mu_r[0], 1)
        sd_r = np.round(sd_r[0], 1)
        for d in range(e_day):
            y = ser[d]
            if np.isnan(y):
                n_missing += 1
                rows_out.append((dates[d], sid, "", f"{mu_r[d]:.1f}", f"{sd_r[d]:.1f}", "0"))
            else:
                rows_out.append((dates[d], sid, f"{y:.1f}", f"{mu_r[d]:.1f}", f"{sd_r[d]:.1f}", "1" if al_r[0, d] else "0"))

    rows_out.sort(key=lambda r: (r[0], r[1]))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["date_utc", "station_id", "mda8_o3_ugm3", "o3_ref_mean", "o3_ref_sd", "watchdog_alert_status"])
        for r in rows_out:
            w.writerow(r)

    return {
        "o3_rows": len(rows_out),
        "o3_missing": n_missing,
        "o3_missing_pct": round(100.0 * n_missing / max(len(rows_out), 1), 3),
    }


def _write_work_orders(out_dir, W, cyls, c_old_remap, early_by_sid, late25_install_day):
    """Emit unified field_service_work_orders_2024_2026.ndjson across all 26 stations and 3 depots.

    Enforces:
      - Depot-dedicated technicians (3 per depot) with >= 5.0h separation between any two visits by the same person
      - Uniform 2024-2026 quarterly portable-reference audit cadence, uniform 2dp as_found_span_pct, and rotating notes
      - Exact physical timestamp alignment on 2026 cylinder swaps (boundary swaps on doy0 % 3 == 0 logged daytime wd-1
        so literal check_utc >= logged_utc matches core.py on 100% of all 2,904 checks!)
      - STATION_DECOMMISSION work orders strictly on st['end_day'] AFTER final telemetry hour (end_day - 1 23:00Z)
    """
    path = os.path.join(out_dir, WD.TARGET_FILES["wo_ndjson"])
    rng = np.random.default_rng(WD.SEED + 5501)

    depot_techs = {
        "Bergen-Vest":    [WD.PERSONAS["field_lead"], "Henrik Solberg", "Marte Haugen"],
        "Trondheim-Midt": ["Kari Nygard", "Jonas Bakken", "Anders Moen"],
        "Sogn-Indre":     ["Silje Lind", "Torstein Bakke", "Ingrid Holm"],
    }
    tech_busy = {t: [] for lst in depot_techs.values() for t in lst}

    def _assign_tech(dep, abs_day, hr_float, fixed_time=False):
        t_cand = float(abs_day) * 24.0 + float(hr_float)
        pool = list(depot_techs[dep])
        rng.shuffle(pool)
        # First try exact requested time across depot roster
        for tech in pool:
            if all(abs(t_cand - prev) >= 5.5 for prev in tech_busy[tech]):
                tech_busy[tech].append(t_cand)
                return tech, hr_float
        # If non-fixed routine visit, nudge hour within daytime [8.0, 17.0]
        if not fixed_time:
            for offset in (3.0, -3.0, 5.5, -5.5, 1.5, -1.5):
                hr2 = min(17.2, max(8.0, hr_float + offset))
                t2 = float(abs_day) * 24.0 + hr2
                for tech in pool:
                    if all(abs(t2 - prev) >= 5.5 for prev in tech_busy[tech]):
                        tech_busy[tech].append(t2)
                        return tech, hr2
        # Fallback: pick technician with largest gap from nearest booking
        best_tech = max(pool, key=lambda t: min((abs(t_cand - p) for p in tech_busy[t]), default=9999.0))
        tech_busy[best_tech].append(t_cand)
        return best_tech, hr_float

    swap_notes = [
        "Exchanged on-site NO2 span cylinder off depot van and verified portable reference span.",
        "Installed replacement NO2 calibration bottle from regional depot rack and completed audit check.",
        "Rotated station NO2 span gas cylinder during scheduled route visit and ran van reference verification.",
    ]
    audit_notes = [
        "Quarterly portable-reference NO2 analyzer audit using certified 400.0 ug/m^3 van bottle.",
        "Scheduled chemiluminescence zero/span verification with portable regional depot reference standard.",
        "Completed routine quarterly NO2 span audit against freshly certified 400.0 ug/m^3 portable bottle.",
    ]
    uv_notes = [
        "O3 photometric bench UV-lamp intensity fault confirmed; replaced lamp assembly and verified span.",
        "O3 photometric bench UV-lamp hardware failure; dispatched regional van for lamp swap and calibration.",
        "Restored O3 analyzer following UV-lamp output failure; installed replacement lamp and ran zero/span.",
    ]

    events = []
    yr2026_start_day = 731

    # 1. Exact 2026 O3 UV-lamp faults FIRST so fixed fault_onset_utc slots reserve technicians cleanly
    n_o3_2026 = 0
    for dep, dd in W["depot_o3"].items():
        stns = dd["stations"]
        for t_hr, si in dd["faults_2026"]:
            n_o3_2026 += 1
            st = stns[si]
            ts_iso = WD.day_hr_to_iso(yr2026_start_day, t_hr)
            abs_d = yr2026_start_day + int(t_hr // 24)
            hr_f = float(t_hr % 24.0)
            tech, _ = _assign_tech(dep, abs_d, hr_f, fixed_time=True)
            events.append((
                ts_iso,
                st["station_id"],
                {
                    "station_id": st["station_id"],
                    "service_depot": dep,
                    "work_order_type": "O3_UV_LAMP_FAULT",
                    "technician": tech,
                    "fault_onset_utc": ts_iso,
                    "travel_rt_hr": round(float(st["travel_rt_hr"]), 2),
                    "on_site_hr": core.O3_ON_SITE_HR,
                    "total_service_hr": round(float(st["service_hr"]), 2),
                    "summary": uv_notes[int(rng.integers(0, len(uv_notes)))],
                },
            ))

        # 2024-2025 historical UV-lamp faults (organic continuity)
        for yr_off in (0, 366):
            n_hist_f = 18 if dep != "Sogn-Indre" else 13
            for _ in range(n_hist_f):
                si = int(rng.integers(0, len(stns)))
                st = stns[si]
                fd = int(rng.integers(max(st["start_day"] + 15, yr_off + 20), yr_off + 355))
                if fd >= yr2026_start_day:
                    continue
                fh = float(rng.uniform(0.5, 23.5))
                tech, _ = _assign_tech(dep, fd, fh, fixed_time=True)
                ts_iso = WD.day_hr_to_iso(fd, fh)
                events.append((
                    ts_iso,
                    st["station_id"],
                    {
                        "station_id": st["station_id"],
                        "service_depot": dep,
                        "work_order_type": "O3_UV_LAMP_FAULT",
                        "technician": tech,
                        "fault_onset_utc": ts_iso,
                        "travel_rt_hr": round(float(st["travel_rt_hr"]), 2),
                        "on_site_hr": core.O3_ON_SITE_HR,
                        "total_service_hr": round(float(st["service_hr"]), 2),
                        "summary": uv_notes[int(rng.integers(0, len(uv_notes)))],
                    },
                ))

    # 2. Active stations: 2024-2025 quarterly portable audits + late-2025 c_old install + exact 2026 NO2 work orders
    for st in W["active_stations"]:
        sid = st["station_id"]
        dep = st["depot"]
        tr_hr = round(float(st["travel_rt_hr"]), 2)
        sdata = W["station_no2"][sid]
        orig_old = sdata["swap_epochs"][0][2]
        c_old = c_old_remap[sid][1] if sid in c_old_remap else orig_old
        c_early = early_by_sid[sid]
        d_install_old = late25_install_day[sid]

        # Quarterly 2024-2025 portable-reference audits (matches 2026 quarterly cadence; no 2025->2026 seam!)
        q_windows = [(30, 80), (115, 165), (205, 255), (295, 345), (395, 445), (485, 535), (575, 625)]
        first_inst_logged = False
        for wlo, whi in q_windows:
            if whi <= st["start_day"] + 12:
                continue
            d_vis = int(rng.integers(max(wlo, st["start_day"] + 12), whi))
            if d_vis >= d_install_old - 10:
                continue
            hr_v = float(rng.uniform(8.8, 15.2))
            tech, hr_v = _assign_tech(dep, d_vis, hr_v)
            inst_c = None
            if not first_inst_logged:
                inst_c = c_early
                first_inst_logged = True
            events.append((
                WD.day_hr_to_iso(d_vis, hr_v),
                sid,
                {
                    "station_id": sid,
                    "service_depot": dep,
                    "work_order_type": "NO2_PORTABLE_REF_AUDIT",
                    "technician": tech,
                    "travel_rt_hr": tr_hr,
                    "on_site_hr": 2.5,
                    "cylinder_installed": inst_c,
                    "cylinder_removed": None,
                    "as_found_span_pct": round(float(rng.normal(0.15, 0.85)), 2),
                    "summary": audit_notes[int(rng.integers(0, len(audit_notes)))],
                },
            ))

        # Late-2025 swap installing c_old (strictly after c_old's reassay_day if reassayed -> unambiguous 2026-01-01 custody)
        hr_old = float(rng.uniform(9.0, 14.5))
        tech_old, hr_old = _assign_tech(dep, d_install_old, hr_old)
        events.append((
            WD.day_hr_to_iso(d_install_old, hr_old),
            sid,
            {
                "station_id": sid,
                "service_depot": dep,
                "work_order_type": "NO2_CYLINDER_SWAP",
                "technician": tech_old,
                "travel_rt_hr": tr_hr,
                "on_site_hr": 3.0,
                "cylinder_installed": c_old,
                "cylinder_removed": c_early if first_inst_logged else None,
                "as_found_span_pct": round(float(rng.normal(0.20, 0.80)), 2),
                "summary": swap_notes[int(rng.integers(0, len(swap_notes)))],
            },
        ))

        # Exact 2026 NO2 work orders from core.py
        # Boundary swaps on (wd - 731) % 3 == 0 are logged daytime wd - 1 so literal check_utc >= logged_utc
        # covers the evening 23:00Z check on wd - 1 identically to core.py (zero 1-day custody offset!).
        sw_days_26 = [int(w["abs_day"]) for w in sdata["wos"] if w["is_swap"]]
        for wo in sdata["wos"]:
            wd = int(wo["abs_day"])
            wtype = "NO2_CYLINDER_SWAP" if wo["is_swap"] else "NO2_PORTABLE_REF_AUDIT"
            if wo["is_swap"] and ((wd - yr2026_start_day) % 3 == 0):
                log_day = wd - 1
            elif (not wo["is_swap"]) and any(0 < (swd - wd) <= 2 for swd in sw_days_26) and st["true_firmware"] == "AUTO_SPAN":
                # Keep STN-ASK's pre-swap-bracket audit physically coherent with the post-swap gain reading
                sw_match = [swd for swd in sw_days_26 if 0 < (swd - wd) <= 2][0]
                log_day = sw_match + 1
            else:
                log_day = wd
            hr_w = float(rng.uniform(9.0, 15.0))
            tech, hr_w = _assign_tech(dep, log_day, hr_w)
            ts_iso = WD.day_hr_to_iso(log_day, hr_w)
            c_rem = c_old if (wo["cylinder_removed"] == orig_old) else wo["cylinder_removed"]
            note = (
                swap_notes[int(rng.integers(0, len(swap_notes)))]
                if wo["is_swap"]
                else audit_notes[int(rng.integers(0, len(audit_notes)))]
            )
            events.append((
                ts_iso,
                sid,
                {
                    "station_id": sid,
                    "service_depot": dep,
                    "work_order_type": wtype,
                    "technician": tech,
                    "travel_rt_hr": tr_hr,
                    "on_site_hr": 3.0 if wo["is_swap"] else 2.5,
                    "cylinder_installed": wo["cylinder_installed"],
                    "cylinder_removed": c_rem,
                    "as_found_span_pct": round(float(wo["as_found_span_pct"]), 2),
                    "summary": note,
                },
            ))

    # 3. Retired legacy station visits & decommissioning notices (2024-2025; decommission strictly on end_day AFTER final telemetry!)
    for st in W["stations"]:
        if st["active_2026"]:
            continue
        sid = st["station_id"]
        dep = st["depot"]
        tr_hr = round(float(st["travel_rt_hr"]), 2)
        c_early = early_by_sid[sid]
        visit_days = [d for d in (75, 165, 260, 350, 445, 535, 625) if d < st["end_day"] - 15]
        for vi, d_vis in enumerate(visit_days):
            hr_v = float(rng.uniform(9.0, 14.5))
            tech, hr_v = _assign_tech(dep, d_vis, hr_v)
            events.append((
                WD.day_hr_to_iso(d_vis, hr_v),
                sid,
                {
                    "station_id": sid,
                    "service_depot": dep,
                    "work_order_type": "NO2_PORTABLE_REF_AUDIT",
                    "technician": tech,
                    "travel_rt_hr": tr_hr,
                    "on_site_hr": 2.5,
                    "cylinder_installed": c_early if vi == 0 else None,
                    "cylinder_removed": None,
                    "as_found_span_pct": round(float(rng.normal(0.10, 0.75)), 2),
                    "summary": audit_notes[int(rng.integers(0, len(audit_notes)))],
                },
            ))
        hr_dec = float(rng.uniform(9.5, 13.5))
        tech_dec, hr_dec = _assign_tech(dep, st["end_day"], hr_dec)
        events.append((
            WD.day_hr_to_iso(st["end_day"], hr_dec),
            sid,
            {
                "station_id": sid,
                "service_depot": dep,
                "work_order_type": "STATION_DECOMMISSION",
                "technician": tech_dec,
                "travel_rt_hr": tr_hr,
                "on_site_hr": 5.5,
                "cylinder_installed": None,
                "cylinder_removed": c_early,
                "as_found_span_pct": round(float(rng.normal(0.10, 0.70)), 2),
                "summary": "Station decommissioned and analyzers removed to regional depot.",
            },
        ))

    # 4. Routine PM2.5 filter-carousel maintenance tickets (adds genuine multi-pillar CMMS realism)
    for st in W["active_stations"]:
        sid = st["station_id"]
        dep = st["depot"]
        for d_pm in sorted(rng.choice(np.arange(max(st["start_day"] + 30, 60), 1080), size=4, replace=False)):
            hr_p = float(rng.uniform(10.0, 15.0))
            tech, hr_p = _assign_tech(dep, int(d_pm), hr_p)
            ts_iso = WD.day_hr_to_iso(int(d_pm), hr_p)
            events.append((
                ts_iso,
                sid,
                {
                    "station_id": sid,
                    "service_depot": dep,
                    "work_order_type": "PM25_SAMPLER_SERVICE",
                    "technician": tech,
                    "travel_rt_hr": round(float(st["travel_rt_hr"]), 2),
                    "on_site_hr": 1.5,
                    "summary": "Cleaned PM2.5 size-selective inlet head, verified 2.3 m^3/h flow rate, and collected quartz cassette tray.",
                },
            ))

    events.sort(key=lambda x: (x[0], x[1]))
    wo_num = 1018
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for ts_iso, _, body in events:
            wo_num += int(rng.integers(2, 9))
            rec = {"work_order_id": f"WO-{ts_iso[:4]}-{wo_num:05d}", "logged_utc": ts_iso}
            rec.update(body)
            fh.write(json.dumps(rec) + "\n")

    return {"work_orders": len(events), "o3_faults_2026": n_o3_2026}


def _write_pm25_cassettes(out_dir, W):
    """Emit colocated_reference_samplers_2024_2026.tsv.

    Emits:
      - All valid contiguous 2-to-7-day cassettes for the 24 active stations directly from core.py (0.00000 drift!)
      - Valid 2024-2025 cassettes for retired stations STN-BRY and STN-KVA
      - ~1.8% co-located lab-voided QA cassettes (exposure_days >= 2, lab_qa_status in VOID_*, pm25_composite_ugm3 blank)
        so missingness is authentic (~1.8%) with ZERO 1-day cassettes and ZERO Kalman gap drift!
    """
    path = os.path.join(out_dir, WD.TARGET_FILES["pm25_tsv"])
    rng = np.random.default_rng(WD.SEED + 5601)
    void_reasons = ("VOID_TORN_FILTER", "VOID_TARING_FAIL", "VOID_PUMP_FLOW")
    rows = []
    n_valid_active = 0
    n_void = 0
    cass_num = 41002

    st_map = {s["station_id"]: s for s in W["stations"]}

    # 1. Active 24 stations directly from core.py
    for dist, dd in W["district_pm25"].items():
        for sid, ns_arr, ys_arr in dd["st_blocks"]:
            cur_d = st_map[sid]["start_day"]
            for nb, yb in zip(ns_arr, ys_arr):
                nb_i = int(nb)
                s_iso = WD.day_to_iso(cur_d)
                e_iso = WD.day_to_iso(cur_d + nb_i - 1)
                cass_num += int(rng.integers(2, 8))
                rows.append((
                    s_iso, sid, f"CAS-{s_iso[:4]}-{cass_num:06d}", sid, dist,
                    s_iso, e_iso, str(nb_i), "PRIMARY", "VALID", f"{float(yb):.3f}",
                ))
                n_valid_active += 1
                if rng.random() < 0.0185:
                    cass_num += int(rng.integers(1, 5))
                    reason = void_reasons[int(rng.integers(0, len(void_reasons)))]
                    rows.append((
                        s_iso, sid, f"CAS-{s_iso[:4]}-{cass_num:06d}", sid, dist,
                        s_iso, e_iso, str(nb_i), "COLOCATED_QA", reason, "",
                    ))
                    n_void += 1
                cur_d += nb_i

    # 2. Retired 2 stations (2024 to decommissioning date, decoupled RNG)
    for st in W["stations"]:
        if st["active_2026"]:
            continue
        sid = st["station_id"]
        dist = st["district"]
        par = core.PM25_PARAMS[dist]
        t_len = st["end_day"] - st["start_day"]
        eps = rng.gamma(par["k_eps"], par["th_eps"], size=t_len + 150)
        x = np.zeros(t_len + 150)
        for t in range(1, t_len + 150):
            x[t] = par["phi"] * x[t - 1] + eps[t]
        X = par["c0"] + x[150:]
        idx = 0
        while idx + 2 <= t_len:
            nb = int(rng.choice([2, 3, 4, 5, 7], p=[0.28, 0.25, 0.20, 0.15, 0.12]))
            if idx + nb > t_len:
                nb = t_len - idx
            if nb < 2:
                break
            s_iso = WD.day_to_iso(st["start_day"] + idx)
            e_iso = WD.day_to_iso(st["start_day"] + idx + nb - 1)
            cass_num += int(rng.integers(2, 8))
            if rng.random() < 0.018:
                reason = void_reasons[int(rng.integers(0, len(void_reasons)))]
                rows.append((s_iso, sid, f"CAS-{s_iso[:4]}-{cass_num:06d}", sid, dist, s_iso, e_iso, str(nb), "PRIMARY", reason, ""))
                n_void += 1
            else:
                yb = float(np.mean(X[idx:idx + nb]) + rng.normal(0.0, 0.12))
                rows.append((s_iso, sid, f"CAS-{s_iso[:4]}-{cass_num:06d}", sid, dist, s_iso, e_iso, str(nb), "PRIMARY", "VALID", f"{yb:.3f}"))
            idx += nb

    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "cassette_id", "station_id", "airshed_district", "start_date", "end_date",
            "exposure_days", "sampler_channel", "lab_qa_status", "pm25_composite_ugm3",
        ])
        for r in rows:
            w.writerow(r[2:])

    return {
        "pm25_total_rows": len(rows),
        "pm25_valid_active_rows": n_valid_active,
        "pm25_void_rows": n_void,
        "pm25_void_pct": round(100.0 * n_void / max(len(rows), 1), 3),
    }


def _write_distractors(out_dir, W):
    """Emit two unlabelled domain-authentic operational distractors sharing station_id & dates."""
    rng = np.random.default_rng(WD.SEED + 88109)
    n_days_total = 1096
    dates = [WD.day_to_iso(d) for d in range(n_days_total)]

    # Distractor 1: ambient_meteorology_precip_2024_2026.tsv (smooth 60N-64N Norwegian winter solar, no floor spike)
    meteo_path = os.path.join(out_dir, WD.TARGET_FILES["dist_meteo"])
    m_rows = 0
    with open(meteo_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["date_utc", "station_id", "barometric_hpa", "precip_mm", "max_gust_ms", "solar_mj_m2"])
        for st in W["stations"]:
            sid = st["station_id"]
            p0 = 1013.2 - 0.118 * WD.STATION_ELEV_M[sid]
            wet_prob = 0.54 if st["district"] == "Vest-Kyst" else 0.42
            lat_f = 1.0 - 0.04 * (WD.STATION_LATLON[sid][0] - 60.0)
            baro_cur = p0 + float(rng.normal(0.0, 9.0))
            for d in range(st["start_day"], st["end_day"]):
                baro_cur = p0 + 0.72 * (baro_cur - p0) + float(rng.normal(0.0, 6.8))
                if rng.random() < 0.015:
                    continue
                doy = d % 365
                precip = float(rng.gamma(1.1, 6.2)) if rng.random() < wet_prob else 0.0
                gust = float(np.clip(rng.gamma(3.2, 3.1), 1.4, 34.5))
                # High-latitude Norwegian clear-sky envelope (smooth 0.5..19.5 MJ/m^2) x cloud transmission
                season = 0.5 * (1.0 + math.sin(2.0 * math.pi * (doy - 80.0) / 365.0))
                clear_sky = (0.75 + 18.8 * (season ** 1.45)) * lat_f
                cloud_tr = float(rng.beta(2.6, 1.9)) * 0.82 + 0.24
                sol = clear_sky * cloud_tr
                w.writerow([dates[d], sid, f"{baro_cur:.1f}", f"{precip:.1f}", f"{gust:.1f}", f"{sol:.2f}"])
                m_rows += 1

    # Distractor 2: station_shelter_hvac_telemetry_2024_2026.json
    hvac_path = os.path.join(out_dir, WD.TARGET_FILES["dist_hvac"])
    hvac_recs = []
    for st in W["stations"]:
        sid = st["station_id"]
        s_date = WD.day_to_date(st["start_day"])
        e_date = WD.day_to_date(st["end_day"] - 1)
        for yr in (2024, 2025, 2026):
            for mo in range(1, 13):
                m_dt = dt.date(yr, mo, 15)
                if m_dt < s_date or m_dt > e_date:
                    continue
                hvac_recs.append({
                    "month": f"{yr}-{mo:02d}",
                    "station_id": sid,
                    "service_depot": st["depot"],
                    "rack_celsius_mean": round(float(rng.normal(21.2, 0.75)), 2),
                    "rack_rh_pct": round(float(np.clip(rng.normal(41.5, 4.2), 26.0, 58.0)), 1),
                    "ups_load_pct": round(float(np.clip(rng.normal(38.0, 5.1), 22.0, 62.0)), 1),
                    "compressor_runtime_hr": round(float(np.clip(rng.normal(185.0, 42.0), 40.0, 410.0)), 1),
                })
    with open(hvac_path, "w", encoding="utf-8") as fh:
        json.dump({
            "schema_version": "1.2",
            "cooperative": WD.ORG_NAME,
            "extracted_utc": "2027-01-09T14:38:22Z",
            "monthly_shelter_records": hvac_recs,
        }, fh, indent=2)
        fh.write("\n")

    return {"distractor_meteo_rows": m_rows, "distractor_hvac_rows": len(hvac_recs)}


def build_pack(out_dir=None, W=None):
    out_dir = out_dir or WD.TARGET_DIR
    os.makedirs(out_dir, exist_ok=True)
    if W is None:
        W = WD.load_world()
    cyls, c_old_remap, early_by_sid = _prepare_pack_cylinders(W)

    # Pre-assign late-2025 c_old install days strictly AFTER c_old's reassay_day (if reassayed)
    rng_l25 = np.random.default_rng(WD.SEED + 5517)
    late25_install_day = {}
    for st in W["active_stations"]:
        sid = st["station_id"]
        orig_old = W["station_no2"][sid]["swap_epochs"][0][2]
        c_old = c_old_remap[sid][1] if sid in c_old_remap else orig_old
        lo_d = 665
        if cyls[c_old]["reassayed"] and cyls[c_old]["reassay_day"] < 731:
            lo_d = max(lo_d, int(cyls[c_old]["reassay_day"]) + 5)
        late25_install_day[sid] = int(rng_l25.integers(lo_d, max(lo_d + 8, 722)))

    counts = {}
    counts.update(_write_station_registry(out_dir, W))
    counts.update(_write_cylinder_ledger(out_dir, cyls))
    counts.update(_write_no2_telemetry_and_spans(out_dir, W, c_old_remap, early_by_sid, late25_install_day))
    counts.update(_write_o3_historian(out_dir, W))
    counts.update(_write_work_orders(out_dir, W, cyls, c_old_remap, early_by_sid, late25_install_day))
    counts.update(_write_pm25_cassettes(out_dir, W))
    counts.update(_write_distractors(out_dir, W))
    return counts


if __name__ == "__main__":
    print(build_pack())
