#!/usr/bin/env python3
"""task33/generator/reader.py: Independent archive conformance and ingestion from task33/target/ CSVs.

Performs Layer 1 hygiene (mixed ISO/Chilean DD-MM-YYYY date parsing, exact key-level duplicate
batch removal with payload-consistency assertions, hPa->kPa pressure unit harmonization, and
enclosure-ID continuity across optical mount replacements) and returns the conformed arrays
used by results.py so every golden figure is computed strictly from shipped target/ files.
"""
import csv
import datetime as dt
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402


def parse_mixed_date(s):
    s = str(s).strip()
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    if len(s) == 10 and s[2] == "-" and s[5] == "-":
        return dt.date(int(s[6:10]), int(s[3:5]), int(s[0:2]))
    raise ValueError(f"Unrecognized date string: {s!r}")


def _dedup_csv(path, key_col, payload_cols):
    raw_count = 0
    seen = {}
    ordered = []
    with open(path, "r", encoding="utf-8", newline="") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            raw_count += 1
            k = row[key_col].strip()
            pay = tuple(row[c].strip() for c in payload_cols)
            if k in seen:
                assert seen[k] == pay, f"Conflicting duplicate for {key_col}={k} in {path}"
                continue
            seen[k] = pay
            ordered.append(row)
    return raw_count, ordered


def read_pack(target_dir=WD.TARGET_DIR):
    meta = {}

    # 1. solar_observing_calendar.csv
    H_hist = np.zeros(WD.N_OBS, dtype=float)
    H_2027 = np.zeros(WD.N_OBS, dtype=float)
    with open(os.path.join(target_dir, WD.TARGET_FILES["calendar_csv"]), "r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == WD.N_OBS
    for row in rows:
        oi = WD.OBS_IDX[row["observatory"].strip()]
        H_hist[oi] = float(row["hist_annual_daylight_h"])
        H_2027[oi] = float(row["scheduled_2027_28_daylight_h"])

    # 2. pyranometer_check_events.csv
    pyr_raw, pyr_uniq = _dedup_csv(
        os.path.join(target_dir, WD.TARGET_FILES["pyranometer_csv"]),
        "check_id",
        ["observatory", "pyranometer_serial", "check_date", "daylight_hour_cum", "calibration_status", "irradiance_wm2"],
    )
    meta["pyranometer_raw_rows"] = pyr_raw
    meta["pyranometer_unique_rows"] = len(pyr_uniq)
    meta["pyranometer_dup_rows"] = pyr_raw - len(pyr_uniq)

    checks_tmp = {obs: [] for obs in WD.OBSERVATORIES}
    for row in pyr_uniq:
        parse_mixed_date(row["check_date"])
        obs = row["observatory"].strip()
        t_val = float(row["daylight_hour_cum"])
        st = 1 if row["calibration_status"].strip() == "OUT_OF_TOLERANCE" else 0
        checks_tmp[obs].append((t_val, st))
    checks = {}
    for obs in WD.OBSERVATORIES:
        arr = sorted(checks_tmp[obs], key=lambda x: x[0])
        checks[obs] = (
            np.array([x[0] for x in arr], dtype=float),
            np.array([x[1] for x in arr], dtype=int),
        )

    # 3. enclosure_drift_quarterly.csv
    dr_raw, dr_uniq = _dedup_csv(
        os.path.join(target_dir, WD.TARGET_FILES["drift_csv"]),
        "record_id",
        [
            "observatory", "enclosure_id", "mount_serial", "quarter_end_date",
            "year", "quarter", "ambient_temperature_c", "dust_aod_index",
            "housing_age_yr", "purge_flow_shift_pct", "thermal_drift_oot_h",
        ],
    )
    meta["drift_raw_rows"] = dr_raw
    meta["drift_unique_rows"] = len(dr_uniq)
    meta["drift_dup_rows"] = dr_raw - len(dr_uniq)

    n_dr = len(dr_uniq)
    rows_obs = np.zeros(n_dr, dtype=int)
    rows_enc = np.zeros(n_dr, dtype=int)
    rows_q = np.zeros(n_dr, dtype=int)
    rows_T = np.zeros(n_dr, dtype=float)
    rows_D = np.zeros(n_dr, dtype=float)
    rows_age = np.zeros(n_dr, dtype=float)
    rows_du = np.zeros(n_dr, dtype=float)
    drift_h = np.zeros(n_dr, dtype=float)

    for k, row in enumerate(dr_uniq):
        parse_mixed_date(row["quarter_end_date"])
        oi = WD.OBS_IDX[row["observatory"].strip()]
        eidx = WD.enc_idx_from_id(row["enclosure_id"])
        yr = int(row["year"])
        qnum = int(row["quarter"].strip().replace("Q", "")) - 1
        qi = (yr - 2022) * 4 + qnum
        rows_obs[k] = oi
        rows_enc[k] = eidx
        rows_q[k] = qi
        rows_T[k] = float(row["ambient_temperature_c"])
        rows_D[k] = float(row["dust_aod_index"])
        rows_age[k] = float(row["housing_age_yr"])
        rows_du[k] = float(row["purge_flow_shift_pct"])
        drift_h[k] = float(row["thermal_drift_oot_h"])

    # 5-year quarterly climatology per observatory directly from conformed archive
    T_clim_2027 = np.zeros((WD.N_OBS, 4), dtype=float)
    D_clim_2027 = np.zeros((WD.N_OBS, 4), dtype=float)
    for oi in range(WD.N_OBS):
        for q4 in range(4):
            mask = (rows_obs == oi) & ((rows_q % 4) == q4)
            T_clim_2027[oi, q4] = float(np.mean(rows_T[mask]))
            D_clim_2027[oi, q4] = float(np.mean(rows_D[mask]))

    # 4. manifold_barometry_weekly.csv
    baro_raw, baro_uniq = _dedup_csv(
        os.path.join(target_dir, WD.TARGET_FILES["barometry_csv"]),
        "reading_id",
        [
            "observatory", "enclosure_id", "week_start_date", "week_index",
            "pressure_unit", "supply_pressure", "barometric_pressure",
        ],
    )
    meta["baro_raw_rows"] = baro_raw
    meta["baro_unique_rows"] = len(baro_uniq)
    meta["baro_dup_rows"] = baro_raw - len(baro_uniq)

    n_tot_enc = WD.N_OBS * WD.N_ENC_HIST
    baro_wk = np.zeros((n_tot_enc, WD.N_WEEKS), dtype=float)
    supply_wk = np.zeros((n_tot_enc, WD.N_WEEKS), dtype=float)
    hpa_cnt = 0
    for row in baro_uniq:
        parse_mixed_date(row["week_start_date"])
        eidx = WD.enc_idx_from_id(row["enclosure_id"])
        w = int(row["week_index"]) - 1
        unit = row["pressure_unit"].strip()
        sp = float(row["supply_pressure"])
        bp = float(row["barometric_pressure"])
        if unit == "hPa":
            sp /= 10.0
            bp /= 10.0
            hpa_cnt += 1
        elif unit != "kPa":
            raise ValueError(f"Unexpected pressure unit: {unit!r}")
        supply_wk[eidx, w] = sp
        baro_wk[eidx, w] = bp
    meta["baro_hpa_rows"] = hpa_cnt

    # 5. purge_operating_roster.csv
    with open(os.path.join(target_dir, WD.TARGET_FILES["manifest_csv"]), "r", encoding="utf-8") as fh:
        man_rows = list(csv.DictReader(fh))
    meta["manifest_rows"] = len(man_rows)
    manifest_enc = np.array([WD.enc_idx_from_id(r["enclosure_id"]) for r in man_rows], dtype=int)
    manifest_obs = np.array([WD.OBS_IDX[r["observatory"].strip()] for r in man_rows], dtype=int)
    manifest_age27 = np.array([float(r["housing_age_2027_yr"]) for r in man_rows], dtype=float)
    manifest_du = np.array([float(r["planned_purge_shift_pct"]) for r in man_rows], dtype=float)

    # 6. spectral_duty_schedule.csv
    duty_2027 = np.zeros(WD.N_OBS, dtype=float)
    with open(os.path.join(target_dir, WD.TARGET_FILES["duty_csv"]), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            oi = WD.OBS_IDX[row["observatory"].strip()]
            duty_2027[oi] = float(row["scheduled_2027_28_duty_ratio"])

    # 7. spectral_alert_events.csv
    al_raw, al_uniq = _dedup_csv(
        os.path.join(target_dir, WD.TARGET_FILES["alerts_csv"]),
        "alert_row_id",
        [
            "episode_id", "observatory", "alert_onset_date", "alert_onset_hour_idx",
            "alert_onset_utc", "alert_clear_utc", "episode_duration_h",
            "peak_residual_wm2", "peak_sign",
        ],
    )
    meta["alerts_raw_rows"] = al_raw
    meta["alerts_unique_rows"] = len(al_uniq)
    meta["alerts_dup_rows"] = al_raw - len(al_uniq)

    ep_map = {}
    for row in al_uniq:
        parse_mixed_date(row["alert_onset_date"])
        eid = row["episode_id"].strip()
        dur_h = float(row["episode_duration_h"])
        if eid not in ep_map:
            ep_map[eid] = {
                "ep_id": int(eid.replace("EP", "")),
                "duration_h": dur_h,
                "alerts": [],
            }
        else:
            assert abs(ep_map[eid]["duration_h"] - dur_h) < 1e-6
        ep_map[eid]["alerts"].append({
            "obs": WD.OBS_IDX[row["observatory"].strip()],
            "alert_onset_h": int(row["alert_onset_hour_idx"]),
            "peak_wm2": float(row["peak_residual_wm2"]),
            "peak_sign": int(row["peak_sign"]),
        })
    episodes = [ep_map[k] for k in sorted(ep_map.keys(), key=lambda x: int(x.replace("EP", "")))]
    meta["episodes_unique"] = len(episodes)

    # 8. spectral_residuals_hourly.csv
    res_raw, res_uniq = _dedup_csv(
        os.path.join(target_dir, WD.TARGET_FILES["residuals_csv"]),
        "telemetry_id",
        ["observatory", "obs_date", "daylight_hour_slot", "hour_idx", "spectral_residual_wm2"],
    )
    meta["residuals_raw_rows"] = res_raw
    meta["residuals_unique_rows"] = len(res_uniq)
    meta["residuals_dup_rows"] = res_raw - len(res_uniq)

    R = np.zeros((WD.N_OBS, WD.N_HOURS_S3), dtype=float)
    seen_oh = np.zeros((WD.N_OBS, WD.N_HOURS_S3), dtype=bool)
    for row in res_uniq:
        parse_mixed_date(row["obs_date"])
        oi = WD.OBS_IDX[row["observatory"].strip()]
        hi = int(row["hour_idx"])
        assert not seen_oh[oi, hi], f"Duplicate (obs, hour_idx)=({oi}, {hi})"
        seen_oh[oi, hi] = True
        R[oi, hi] = float(row["spectral_residual_wm2"])
    assert bool(np.all(seen_oh)), "Missing hourly residual cells!"

    # 9. Verify auxiliary & distractor tables parse cleanly (tolerant of stubbed distractors in invariance test)
    def _count_optional_csv(path, key_col):
        raw_n = 0
        seen_k = set()
        with open(path, "r", encoding="utf-8", newline="") as fh:
            rdr = csv.DictReader(fh)
            for r in rdr:
                raw_n += 1
                if key_col in r and r[key_col] is not None:
                    seen_k.add(r[key_col].strip())
        uniq_n = len(seen_k) if seen_k else raw_n
        return raw_n, uniq_n, raw_n - uniq_n

    with open(os.path.join(target_dir, WD.TARGET_FILES["mounts_csv"]), "r", encoding="utf-8") as fh:
        meta["mount_rows"] = sum(1 for _ in csv.DictReader(fh))
    with open(os.path.join(target_dir, WD.TARGET_FILES["bulletin_csv"]), "r", encoding="utf-8") as fh:
        meta["bulletin_rows"] = sum(1 for _ in csv.DictReader(fh))
    g_raw, g_uniq, g_dup = _count_optional_csv(os.path.join(target_dir, WD.TARGET_FILES["geomag_csv"]), "mag_reading_id")
    s_raw, s_uniq, s_dup = _count_optional_csv(os.path.join(target_dir, WD.TARGET_FILES["seismic_csv"]), "survey_id")
    meta["geomag_rows"] = g_raw
    meta["geomag_unique_rows"] = g_uniq
    meta["geomag_dup_rows"] = g_dup
    meta["seismic_rows"] = s_raw
    meta["seismic_unique_rows"] = s_uniq
    meta["seismic_dup_rows"] = s_dup

    return {
        "seed": WD.SEED,
        "meta": meta,
        "s1": {
            "checks": checks,
            "H_hist": H_hist,
            "H_2027": H_2027,
        },
        "s2": {
            "baro_wk": baro_wk,
            "supply_wk": supply_wk,
            "rows_obs": rows_obs,
            "rows_enc": rows_enc,
            "rows_q": rows_q,
            "rows_T": rows_T,
            "rows_D": rows_D,
            "rows_age": rows_age,
            "rows_du": rows_du,
            "drift_h": drift_h,
            "T_clim_2027": T_clim_2027,
            "D_clim_2027": D_clim_2027,
            "manifest_enc": manifest_enc,
            "manifest_obs": manifest_obs,
            "manifest_du": manifest_du,
            "manifest_age27": manifest_age27,
        },
        "s3": {
            "residuals_hourly": R,
            "episodes": episodes,
            "duty_2027": duty_2027,
        },
    }


if __name__ == "__main__":
    p = read_pack()
    for k, v in sorted(p["meta"].items()):
        print(f"  {k}: {v}")
