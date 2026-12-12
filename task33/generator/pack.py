#!/usr/bin/env python3
"""task33/generator/pack.py: Cut the 12 CSV archives under task33/target/ directly from
core.world(SEED) with natural Layer 1 metrology texture (mixed ISO/Chilean DD-MM-YYYY dates,
exact duplicate upload batches, mixed kPa/hPa barometry units, optical mount swaps, and two
unlabelled geophysical distractors).

Zero leakage: never emits trigger_type, delta_p, pressurization_sign, true_origin, cascade_flag,
crosswalk tables, DRAFT_2026 rows, or 2027/28 forecasts.
"""
import csv
import datetime as dt
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core as CORE  # noqa: E402
import world as WD  # noqa: E402


def _write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def build_csv_pack(W=None, out_dir=WD.TARGET_DIR):
    if W is None:
        W = CORE.world(WD.SEED)
    os.makedirs(out_dir, exist_ok=True)

    # Dedicated texture RNG so core.world(SEED) streams are untouched
    trng = np.random.default_rng(WD.SEED + 9901)
    dates_1825 = WD.std_365_dates()
    s1, s2, s3 = W["s1"], W["s2"], W["s3"]

    meta = {}

    # ------------------------------------------------------------------
    # 1. solar_observing_calendar.csv (7 rows)
    # ------------------------------------------------------------------
    cal_rows = []
    for i, obs in enumerate(WD.OBSERVATORIES):
        cal_rows.append([
            obs,
            WD.OBS_META[obs]["region"],
            f"{WD.OBS_META[obs]['lat']:.3f}",
            f"{WD.S1_H_HIST[i]:.1f}",
            WD.N_YEARS,
            f"{WD.N_YEARS * WD.S1_H_HIST[i]:.1f}",
            f"{WD.S1_H_2027[i]:.1f}",
        ])
    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["calendar_csv"]),
        [
            "observatory", "region", "latitude_deg",
            "hist_annual_daylight_h", "hist_years", "hist_total_daylight_h",
            "scheduled_2027_28_daylight_h",
        ],
        cal_rows,
    )
    meta["calendar_rows"] = len(cal_rows)

    # ------------------------------------------------------------------
    # 2. pyranometer_check_events.csv (~55k+ rows + ~1.2% exact duplicates)
    # ------------------------------------------------------------------
    pyr_rows = []
    pyr_unique = 0
    pyr_dups = 0
    chk_seq = 0
    s1_raw_counts = {}
    s1_raw_fail_pct = {}

    for i, obs in enumerate(WD.OBSERVATORIES):
        ot, os_ = s1["checks"][obs]
        h_yr = float(WD.S1_H_HIST[i])
        serial = WD.OBS_META[obs]["pyranometer_serial"]
        n_obs_chk = len(ot)
        s1_raw_counts[obs] = n_obs_chk
        s1_raw_fail_pct[obs] = float(np.mean(os_)) * 100.0

        # Realistic clear-sky global horizontal irradiance (W/m^2) orthogonal to fault status
        irr = np.clip(trng.normal(640.0 + 0.04 * WD.ALTITUDE_M[i], 185.0, size=n_obs_chk), 140.0, 1180.0)
        dup_flags = trng.random(n_obs_chk) < 0.012
        cl_flags = trng.random(n_obs_chk) < 0.16

        for k in range(n_obs_chk):
            chk_seq += 1
            t_val = float(ot[k])
            yr_off = min(WD.N_YEARS - 1, int(t_val // h_yr))
            doy = min(WD.DAYS_PER_YEAR - 1, int(((t_val - yr_off * h_yr) / h_yr) * WD.DAYS_PER_YEAR))
            d_obj = dates_1825[yr_off * WD.DAYS_PER_YEAR + doy]
            q_num = (d_obj.month - 1) // 3 + 1
            cid = f"CHK{chk_seq:06d}"
            status = "OUT_OF_TOLERANCE" if int(os_[k]) == 1 else "IN_TOLERANCE"
            batch = f"UPL{d_obj.year}Q{q_num}"
            row = [
                cid,
                obs,
                serial,
                WD.fmt_date(d_obj, chilean=bool(cl_flags[k])),
                f"{t_val:.8f}",
                status,
                f"{irr[k]:.1f}",
                batch,
            ]
            pyr_rows.append(row)
            pyr_unique += 1
            if dup_flags[k]:
                dup_row = list(row)
                dup_row[7] = f"{batch}R2"
                pyr_rows.append(dup_row)
                pyr_dups += 1

    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["pyranometer_csv"]),
        [
            "check_id", "observatory", "pyranometer_serial", "check_date",
            "daylight_hour_cum", "calibration_status", "irradiance_wm2", "upload_batch_id",
        ],
        pyr_rows,
    )
    meta["pyranometer_raw_rows"] = len(pyr_rows)
    meta["pyranometer_unique_rows"] = pyr_unique
    meta["pyranometer_dup_rows"] = pyr_dups

    # ------------------------------------------------------------------
    # 3. instrument_mount_history.csv (~330 rows) & mount serial timeline
    #    Reconciles installed_date with 2022 Q1 housing_age_yr per enclosure
    # ------------------------------------------------------------------
    n_tot_enc = WD.N_OBS * WD.N_ENC_HIST
    q1_2022_age = {}
    for k in range(len(s2["rows_enc"])):
        if int(s2["rows_q"][k]) == 0:
            q1_2022_age[int(s2["rows_enc"][k])] = float(s2["rows_age"][k])
    assert len(q1_2022_age) == n_tot_enc, f"Expected {n_tot_enc} Q1-2022 ages, got {len(q1_2022_age)}"

    mount_rows = []
    enc_mount_by_q = {}
    enc_active_mount = {}
    mnt_seq = 1000
    mev_seq = 0
    reasons = [
        "Scheduled biennial gimbal bearing service",
        "Desiccant cartridge housing reseal",
        "Quartz window anti-reflective replacement",
        "Azimuth stepper encoder refurbishment",
    ]
    techs = [
        WD.PEOPLE["engineer"],
        WD.PEOPLE["coordinator"],
        WD.PEOPLE["physicist"],
        "station maintenance crew",
    ]
    q1_end = dt.date(2022, 3, 31)

    for eidx in range(n_tot_enc):
        obs = WD.OBSERVATORIES[eidx // WD.N_ENC_HIST]
        eid = WD.enc_id(eidx)
        mnt_seq += 1
        m1 = f"MNT{mnt_seq}"
        mev_seq += 1
        install_d = q1_end - dt.timedelta(days=int(round(q1_2022_age[eidx] * 365.25)))
        has_swap = bool(trng.random() < 0.30)
        if has_swap:
            swap_q = int(trng.integers(4, 17))
            swap_d = WD.quarter_end_date(swap_q - 1) + dt.timedelta(days=int(trng.integers(3, 18)))
            mnt_seq += 1
            m2 = f"MNT{mnt_seq}"
            mount_rows.append([
                f"MEV{mev_seq:04d}", obs, eid, m1,
                WD.fmt_date(install_d), WD.fmt_date(swap_d),
                reasons[int(trng.integers(0, len(reasons)))],
                techs[(eidx * 3) % len(techs)],
            ])
            mev_seq += 1
            mount_rows.append([
                f"MEV{mev_seq:04d}", obs, eid, m2,
                WD.fmt_date(swap_d), "",
                "Replacement mount commissioned",
                techs[(eidx * 3 + 1) % len(techs)],
            ])
            for q in range(WD.N_QUARTERS):
                enc_mount_by_q[(eidx, q)] = m1 if q < swap_q else m2
            enc_active_mount[eidx] = m2
        else:
            mount_rows.append([
                f"MEV{mev_seq:04d}", obs, eid, m1,
                WD.fmt_date(install_d), "",
                "Initial observatory commissioning",
                techs[(eidx * 3 + 2) % len(techs)],
            ])
            for q in range(WD.N_QUARTERS):
                enc_mount_by_q[(eidx, q)] = m1
            enc_active_mount[eidx] = m1

    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["mounts_csv"]),
        [
            "mount_event_id", "observatory", "enclosure_id", "mount_serial",
            "installed_date", "removed_date", "maintenance_reason", "technician",
        ],
        mount_rows,
    )
    meta["mount_rows"] = len(mount_rows)

    # ------------------------------------------------------------------
    # 4. enclosure_drift_quarterly.csv (5,040 unique + ~1.5% exact duplicates)
    # ------------------------------------------------------------------
    assert float(np.min(s2["rows_D"])) >= 0.15, f"dust_aod_index below 0.15: {np.min(s2['rows_D'])}"
    drift_rows = []
    drift_unique = 0
    drift_dups = 0
    n_dr = len(s2["rows_obs"])
    assert n_dr == n_tot_enc * WD.N_QUARTERS, f"Expected {n_tot_enc * WD.N_QUARTERS} drift rows, got {n_dr}"
    dr_dup_flags = trng.random(n_dr) < 0.015
    dr_cl_flags = trng.random(n_dr) < 0.18
    s2_obs_q_means = {obs: [] for obs in WD.OBSERVATORIES}

    for k in range(n_dr):
        oi = int(s2["rows_obs"][k])
        obs = WD.OBSERVATORIES[oi]
        eidx = int(s2["rows_enc"][k])
        eid = WD.enc_id(eidx)
        qi = int(s2["rows_q"][k])
        yr = 2022 + qi // 4
        q_lbl = f"Q{(qi % 4) + 1}"
        q_end = WD.quarter_end_date(qi)
        rid = f"DRF{k + 1:05d}"
        batch = f"QTR{yr}{q_lbl}"
        val_h = float(s2["drift_h"][k])
        d_val = float(s2["rows_D"][k])
        assert d_val >= 0.15, f"dust_aod_index < 0.15 at row {k}: {d_val}"
        s2_obs_q_means[obs].append(val_h)
        row = [
            rid,
            obs,
            eid,
            enc_mount_by_q[(eidx, qi)],
            WD.fmt_date(q_end, chilean=bool(dr_cl_flags[k])),
            yr,
            q_lbl,
            f"{float(s2['rows_T'][k]):.6f}",
            f"{d_val:.6f}",
            f"{float(s2['rows_age'][k]):.6f}",
            f"{float(s2['rows_du'][k]):.6f}",
            f"{val_h:.6f}",
            batch,
        ]
        drift_rows.append(row)
        drift_unique += 1
        if dr_dup_flags[k]:
            drow = list(row)
            drow[12] = f"{batch}R2"
            drift_rows.append(drow)
            drift_dups += 1

    assert drift_unique == 5040, f"Expected 5040 unique drift rows, got {drift_unique}"
    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["drift_csv"]),
        [
            "record_id", "observatory", "enclosure_id", "mount_serial",
            "quarter_end_date", "year", "quarter",
            "ambient_temperature_c", "dust_aod_index", "housing_age_yr",
            "purge_flow_shift_pct", "thermal_drift_oot_h", "upload_batch_id",
        ],
        drift_rows,
    )
    meta["drift_raw_rows"] = len(drift_rows)
    meta["drift_unique_rows"] = drift_unique
    meta["drift_dup_rows"] = drift_dups

    # ------------------------------------------------------------------
    # 5. manifold_barometry_weekly.csv (65,520 unique + ~1.0% duplicates; Large Messy CSV #1)
    # ------------------------------------------------------------------
    baro_rows = []
    baro_unique = 0
    baro_dups = 0
    hpa_count = 0
    b_seq = 0
    baro_wk = s2["baro_wk"]
    supply_wk = s2["supply_wk"]

    for eidx in range(n_tot_enc):
        obs = WD.OBSERVATORIES[eidx // WD.N_ENC_HIST]
        eid = WD.enc_id(eidx)
        use_hpa = trng.random(WD.N_WEEKS) < 0.24
        use_cl = trng.random(WD.N_WEEKS) < 0.14
        use_dup = trng.random(WD.N_WEEKS) < 0.010

        for w in range(WD.N_WEEKS):
            b_seq += 1
            ws = WD.week_start_date(w)
            sp_kpa = float(supply_wk[eidx, w])
            bp_kpa = float(baro_wk[eidx, w])
            if use_hpa[w]:
                unit = "hPa"
                sp_s = f"{sp_kpa * 10.0:.5f}"
                bp_s = f"{bp_kpa * 10.0:.5f}"
                hpa_count += 1
            else:
                unit = "kPa"
                sp_s = f"{sp_kpa:.6f}"
                bp_s = f"{bp_kpa:.6f}"
            iso_yr, iso_wk, _ = ws.isocalendar()
            batch = f"SCADA{iso_yr}W{iso_wk:02d}"
            row = [
                f"BAR{b_seq:06d}",
                obs,
                eid,
                WD.fmt_date(ws, chilean=bool(use_cl[w])),
                w + 1,
                unit,
                sp_s,
                bp_s,
                batch,
            ]
            baro_rows.append(row)
            baro_unique += 1
            if use_dup[w]:
                drow = list(row)
                drow[8] = f"{batch}R2"
                baro_rows.append(drow)
                baro_dups += 1

    assert baro_unique == 65520, f"Expected 65520 unique barometry rows, got {baro_unique}"
    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["barometry_csv"]),
        [
            "reading_id", "observatory", "enclosure_id", "week_start_date",
            "week_index", "pressure_unit", "supply_pressure", "barometric_pressure",
            "upload_batch_id",
        ],
        baro_rows,
    )
    meta["baro_raw_rows"] = len(baro_rows)
    meta["baro_unique_rows"] = baro_unique
    meta["baro_dup_rows"] = baro_dups
    meta["baro_hpa_rows"] = hpa_count

    # ------------------------------------------------------------------
    # 6. purge_operating_roster.csv (140 unique active enclosures = 7 x 20)
    # ------------------------------------------------------------------
    man_rows = []
    seen_eids = set()
    obs_roster_counts = {o: 0 for o in WD.OBSERVATORIES}
    for k in range(len(s2["manifest_enc"])):
        eidx = int(s2["manifest_enc"][k])
        oi = int(s2["manifest_obs"][k])
        obs = WD.OBSERVATORIES[oi]
        eid = WD.enc_id(eidx)
        assert eidx // WD.N_ENC_HIST == oi, f"Roster overflow: {eid} assigned to {obs}"
        assert eid.startswith(f"ENC{oi + 1}"), f"Prefix mismatch: {eid} for {obs}"
        assert eid not in seen_eids, f"Duplicate enclosure_id in roster: {eid}"
        seen_eids.add(eid)
        obs_roster_counts[obs] += 1
        man_rows.append([
            obs,
            eid,
            enc_active_mount[eidx],
            f"{float(s2['manifest_age27'][k]):.3f}",
            f"{float(s2['manifest_du'][k]):.1f}",
            "ACTIVE_2027_28",
        ])
    assert len(man_rows) == 140 and len(seen_eids) == 140
    assert all(c == WD.N_ENC_ACTIVE for c in obs_roster_counts.values()), str(obs_roster_counts)
    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["manifest_csv"]),
        [
            "observatory", "enclosure_id", "active_mount_serial",
            "housing_age_2027_yr", "planned_purge_shift_pct", "operating_status",
        ],
        man_rows,
    )
    meta["manifest_rows"] = len(man_rows)

    # ------------------------------------------------------------------
    # 7. spectral_alert_events.csv (logged alert rows + ~1.5% duplicates)
    # ------------------------------------------------------------------
    alert_rows = []
    alert_unique = 0
    alert_dups = 0
    a_seq = 0
    s3_alert_row_counts = {obs: 0 for obs in WD.OBSERVATORIES}
    s3_alert_sum_hours = {obs: 0.0 for obs in WD.OBSERVATORIES}

    for ep in s3["episodes"]:
        ep_id_str = f"EP{int(ep['ep_id']):04d}"
        dur_h = float(ep["duration_h"])
        ordered_alerts = sorted(
            ep["alerts"],
            key=lambda x: (int(x["alert_onset_h"]), WD.OBSERVATORIES[int(x["obs"])]),
        )
        for a in ordered_alerts:
            a_seq += 1
            oi = int(a["obs"])
            obs = WD.OBSERVATORIES[oi]
            h_idx = int(a["alert_onset_h"])
            day_i = min(WD.N_DAYS - 1, h_idx // WD.HOURS_PER_DAY_S3)
            slot_i = h_idx % WD.HOURS_PER_DAY_S3
            d_obj = dates_1825[day_i]
            utc_hr = 13 + slot_i
            onset_utc = f"{d_obj.isoformat()}T{utc_hr:02d}:00:00Z"
            clear_dt = dt.datetime(d_obj.year, d_obj.month, d_obj.day, utc_hr, 0, tzinfo=WD.UTC) + dt.timedelta(hours=dur_h)
            if clear_dt.month == 2 and clear_dt.day == 29:
                clear_dt += dt.timedelta(days=1)
            clear_utc = clear_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            use_cl = bool(trng.random() < 0.17)
            batch = f"ALR{d_obj.year}Q{(d_obj.month - 1) // 3 + 1}"

            s3_alert_row_counts[obs] += 1
            s3_alert_sum_hours[obs] += dur_h

            row = [
                f"ALR{a_seq:05d}",
                ep_id_str,
                obs,
                WD.fmt_date(d_obj, chilean=use_cl),
                h_idx,
                onset_utc,
                clear_utc,
                f"{dur_h:.2f}",
                f"{float(a['peak_wm2']):.4f}",
                int(a["peak_sign"]),
                batch,
            ]
            alert_rows.append(row)
            alert_unique += 1
            if trng.random() < 0.015:
                drow = list(row)
                drow[10] = f"{batch}R2"
                alert_rows.append(drow)
                alert_dups += 1

    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["alerts_csv"]),
        [
            "alert_row_id", "episode_id", "observatory", "alert_onset_date",
            "alert_onset_hour_idx", "alert_onset_utc", "alert_clear_utc",
            "episode_duration_h", "peak_residual_wm2", "peak_sign", "upload_batch_id",
        ],
        alert_rows,
    )
    meta["alerts_raw_rows"] = len(alert_rows)
    meta["alerts_unique_rows"] = alert_unique
    meta["alerts_dup_rows"] = alert_dups
    meta["episodes_unique"] = len(s3["episodes"])

    # ------------------------------------------------------------------
    # 8. spectral_residuals_hourly.csv (76,650 unique + ~1.0% duplicates; Large Messy CSV #2)
    # ------------------------------------------------------------------
    res_rows = []
    res_unique = 0
    res_dups = 0
    t_seq = 0
    R = s3["residuals_hourly"]

    for oi, obs in enumerate(WD.OBSERVATORIES):
        use_cl = trng.random(WD.N_HOURS_S3) < 0.15
        use_dup = trng.random(WD.N_HOURS_S3) < 0.010
        for h_idx in range(WD.N_HOURS_S3):
            t_seq += 1
            day_i = h_idx // WD.HOURS_PER_DAY_S3
            slot_i = h_idx % WD.HOURS_PER_DAY_S3
            d_obj = dates_1825[day_i]
            batch = f"SPC{d_obj.year}M{d_obj.month:02d}"
            row = [
                f"TEL{t_seq:06d}",
                obs,
                WD.fmt_date(d_obj, chilean=bool(use_cl[h_idx])),
                slot_i + 1,
                h_idx,
                f"{float(R[oi, h_idx]):.6f}",
                batch,
            ]
            res_rows.append(row)
            res_unique += 1
            if use_dup[h_idx]:
                drow = list(row)
                drow[6] = f"{batch}R2"
                res_rows.append(drow)
                res_dups += 1

    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["residuals_csv"]),
        [
            "telemetry_id", "observatory", "obs_date", "daylight_hour_slot",
            "hour_idx", "spectral_residual_wm2", "upload_batch_id",
        ],
        res_rows,
    )
    meta["residuals_raw_rows"] = len(res_rows)
    meta["residuals_unique_rows"] = res_unique
    meta["residuals_dup_rows"] = res_dups

    # ------------------------------------------------------------------
    # 9. spectral_duty_schedule.csv (7 rows)
    # ------------------------------------------------------------------
    duty_rows = []
    for i, obs in enumerate(WD.OBSERVATORIES):
        duty_rows.append([
            obs,
            WD.N_YEARS,
            f"{float(WD.S3_DUTY_2027[i]):.4f}",
            f"{WD.ALERT_THRESH_WM2:.1f}",
        ])
    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["duty_csv"]),
        ["observatory", "hist_years", "scheduled_2027_28_duty_ratio", "alarm_threshold_wm2"],
        duty_rows,
    )
    meta["duty_rows"] = len(duty_rows)

    # ------------------------------------------------------------------
    # 10. observatory_network_bulletin.csv (7 rows, alphabetical, Gate G safe)
    # ------------------------------------------------------------------
    obs_notes = {
        "Atacama Crest": "2022 to 2026 high-plateau pad logger export; unadjusted historical counts only",
        "Copiapo Mesa": "2022 to 2026 Copiapo campus telemetry archive; raw five-year logger totals",
        "Elqui Ridge": "2022 to 2026 Coquimbo ridge station archive; raw historical logger counts",
        "Huasco Bench": "2022 to 2026 Huasco valley bench export; unadjusted five-year logger counts",
        "Pampa Salar": "2022 to 2026 remote salar pad telemetry log; raw historical counts only",
        "Taltal Bluff": "2022 to 2026 coastal bluff logger export; raw five-year archive totals",
        "Vallenar Basin": "2022 to 2026 Vallenar basin station archive; unadjusted logger totals",
    }
    bul_rows = []
    bulletin_stats = {}
    for obs in WD.OBSERVATORIES:
        m = WD.OBS_META[obs]
        mean_q_drift = float(np.mean(s2_obs_q_means[obs]))
        ann_alert_h = s3_alert_sum_hours[obs] / WD.N_YEARS
        bulletin_stats[obs] = {
            "checks": s1_raw_counts[obs],
            "raw_fail_pct": s1_raw_fail_pct[obs],
            "mean_q_drift_h": mean_q_drift,
            "alert_rows": s3_alert_row_counts[obs],
            "alert_h_yr": ann_alert_h,
        }
        bul_rows.append([
            obs,
            m["region"],
            f"{m['lat']:.3f}",
            f"{m['lon']:.3f}",
            m["elevation_m"],
            s1_raw_counts[obs],
            f"{s1_raw_fail_pct[obs]:.2f}",
            WD.N_ENC_HIST * WD.N_QUARTERS,
            f"{mean_q_drift:.3f}",
            s3_alert_row_counts[obs],
            f"{ann_alert_h:.2f}",
            obs_notes[obs],
        ])
    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["bulletin_csv"]),
        [
            "observatory", "region", "latitude_deg", "longitude_deg", "elevation_m",
            "hist_pyranometer_checks", "hist_raw_fail_pct",
            "hist_enclosure_quarters", "hist_mean_quarterly_drift_h",
            "hist_logged_alert_rows", "hist_logged_alert_h_per_yr", "archive_note",
        ],
        bul_rows,
    )
    meta["bulletin_rows"] = len(bul_rows)

    # ------------------------------------------------------------------
    # 11. geomagnetic_magnetometer_hourly.csv (Unlabelled Distractor #1)
    #     True 1-hour contiguous Dec 2026 campaign: 744 h x 7 sites = 5,208 unique + ~1% retries
    # ------------------------------------------------------------------
    geo_rows = []
    geo_unique = 0
    geo_dups = 0
    g_seq = 0
    t_dec0 = dt.datetime(2026, 12, 1, 0, 0, tzinfo=WD.UTC)
    n_dec_hours = 31 * 24  # 744 contiguous hours

    for obs in WD.OBSERVATORIES:
        bx0 = trng.uniform(21800.0, 23400.0)
        by0 = trng.uniform(-1600.0, -450.0)
        bz0 = trng.uniform(-14200.0, -9800.0)
        bx_drift = 0.0
        by_drift = 0.0
        bz_drift = 0.0
        use_cl = trng.random(n_dec_hours) < 0.14
        use_dup = trng.random(n_dec_hours) < 0.010
        for h in range(n_dec_hours):
            g_seq += 1
            cur_dt = t_dec0 + dt.timedelta(hours=h)
            bx_drift = 0.92 * bx_drift + trng.normal(0.0, 4.8)
            by_drift = 0.92 * by_drift + trng.normal(0.0, 3.6)
            bz_drift = 0.92 * bz_drift + trng.normal(0.0, 3.1)
            batch = "MAG2026M12"
            row = [
                f"MAG{g_seq:05d}",
                obs,
                WD.fmt_date(cur_dt.date(), chilean=bool(use_cl[h])),
                cur_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                f"{bx0 + bx_drift:.2f}",
                f"{by0 + by_drift:.2f}",
                f"{bz0 + bz_drift:.2f}",
                f"{float(np.clip(trng.gamma(2.2, 0.85), 0.3, 6.7)):.2f}",
                "FLUXGATE_3AXIS",
                batch,
            ]
            geo_rows.append(row)
            geo_unique += 1
            if use_dup[h]:
                drow = list(row)
                drow[9] = f"{batch}R2"
                geo_rows.append(drow)
                geo_dups += 1

    assert geo_unique == 5208, f"Expected 5208 unique geomagnetic rows, got {geo_unique}"
    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["geomag_csv"]),
        [
            "mag_reading_id", "observatory", "reading_date", "timestamp_utc",
            "bx_nt", "by_nt", "bz_nt", "kp_local_index", "sensor_class", "upload_batch_id",
        ],
        geo_rows,
    )
    meta["geomag_rows"] = len(geo_rows)
    meta["geomag_unique_rows"] = geo_unique
    meta["geomag_dup_rows"] = geo_dups

    # ------------------------------------------------------------------
    # 12. seismic_microtremor_survey.csv (Unlabelled Distractor #2: 420 unique + ~1% retries)
    #     Jittered monthly campaign dates (days 8..23) + mixed dates + upload_batch_id
    # ------------------------------------------------------------------
    seis_rows = []
    seis_unique = 0
    seis_dups = 0
    s_seq = 0
    for obs in WD.OBSERVATORIES:
        base_vel = trng.uniform(0.35, 1.45)
        for m_idx in range(60):
            s_seq += 1
            yr = 2022 + m_idx // 12
            mo = (m_idx % 12) + 1
            day = int(trng.integers(8, 24))
            d_obj = dt.date(yr, mo, day)
            q_num = (mo - 1) // 3 + 1
            batch = f"SEI{yr}Q{q_num}"
            row = [
                f"SEI{s_seq:04d}",
                obs,
                WD.fmt_date(d_obj, chilean=bool(trng.random() < 0.15)),
                f"{max(0.08, base_vel + trng.normal(0.0, 0.14)):.3f}",
                f"{trng.uniform(1.8, 6.4):.2f}",
                f"{trng.uniform(1.1, 3.2):.2f}",
                "BEDROCK_PAD_SURVEY",
                batch,
            ]
            seis_rows.append(row)
            seis_unique += 1
            if trng.random() < 0.012:
                drow = list(row)
                drow[7] = f"{batch}R2"
                seis_rows.append(drow)
                seis_dups += 1

    assert seis_unique == 420, f"Expected 420 unique seismic rows, got {seis_unique}"
    _write_csv(
        os.path.join(out_dir, WD.TARGET_FILES["seismic_csv"]),
        [
            "survey_id", "observatory", "survey_date",
            "rms_velocity_um_s", "dominant_freq_hz", "hv_spectral_ratio",
            "survey_type", "upload_batch_id",
        ],
        seis_rows,
    )
    meta["seismic_rows"] = len(seis_rows)
    meta["seismic_unique_rows"] = seis_unique
    meta["seismic_dup_rows"] = seis_dups

    return meta, bulletin_stats


if __name__ == "__main__":
    m, _ = build_csv_pack()
    for k, v in sorted(m.items()):
        print(f"  {k}: {v}")
