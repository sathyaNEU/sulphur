#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 14): Deterministic tabular pack generator for
Tasman Precision Instruments Ltd. (New Zealand, NZD, seed 61401).

Generates 11 tabular files under task6/target/ (complementing the 2 narrative documents from docs.py):
  1. network_code_crosswalk.csv
  2. network_calibration_plan_2027.xlsx (APPROVED_2027 + superseded DRAFT_2026; postprocessed)
  3. field_severity_brackets_2024_2026.csv (42,000 clean + 347 delayed dups; Q1 2024 legacy codes)
  4. field_assessment_dispatch_2024_2026.csv (42,000 rows; 3 randomized protocol forms; mixed SI dates)
  5. daily_rig_telemetry_2024_2026.csv (231,000 clean + 1,084 delayed dups; 308 rigs x 750 op days)
  6. calibration_reset_log_2024_2026.csv (~4,700 reset dates only, zero as-found error values)
  7. commissioning_verification_2024_2026.csv (84,000 clean + 518 delayed dups; ~48% unreturned)
  8. outreach_contact_attempts_2024_2026.csv (84,000 rows; exogenous 4-tier contact retry schedule)
  9. nz_industrial_power_tariffs_2024_2026.csv (unlabelled distractor 1)
 10. depot_fleet_fuel_and_lease_ledger_2024_2026.xlsx (unlabelled distractor 2; postprocessed)
 11. spare_sensor_freight_manifest_2024_2026.csv (unlabelled distractor 3)

Zero synthetic/planted/decoy tokens, non-constant ID increments (H37), all historical dates <= 2026-12-31.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core             # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD      # noqa: E402

F = WD.FILES
NETWORKS = WD.NETWORKS
META = WD.NETWORK_META


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)


def _style_sheet(ws):
    fill = PatternFill("solid", fgColor="1B3A57")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in ws[1]:
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"
    for col in ws.columns:
        letter = col[0].column_letter
        mx = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[letter].width = min(max(mx + 3, 12), 36)


def _maybe_legacy(g, iso_date):
    if iso_date <= "2024-03-31":
        return META[g]["legacy"]
    return g


def _insert_delayed_dups(rows_sorted, dup_count, rng_loc, min_lag=14, max_lag=88):
    """Insert exact duplicate EDI retransmission rows at realistic delayed batch offsets."""
    out_rows = list(rows_sorted)
    n0 = len(out_rows)
    dup_idx = rng_loc.choice(n0, size=dup_count, replace=False)
    inserts = []
    for k in sorted(dup_idx):
        lag = int(rng_loc.integers(min_lag, max_lag))
        pos_ins = min(n0, int(k) + lag)
        inserts.append((pos_ins, list(rows_sorted[int(k)])))
    for offset, (pos_ins, dup_row) in enumerate(sorted(inserts, key=lambda x: x[0])):
        out_rows.insert(pos_ins + offset, dup_row)
    return out_rows


def _non_holiday_dates_by_year():
    """Return realistic NZ service/commissioning dates by year (excluding Dec 24-31, Jan 1-3, Feb 6, Apr 25)."""
    by_yr = {}
    closed = {(1, 1), (1, 2), (1, 3), (2, 6), (4, 25), (12, 24), (12, 25), (12, 26),
              (12, 27), (12, 28), (12, 29), (12, 30), (12, 31)}
    for yr in (2024, 2025, 2026):
        arr = []
        d = dt.date(yr, 1, 1)
        end = dt.date(yr, 12, 23)
        while d <= end:
            if (d.month, d.day) not in closed:
                arr.append(d)
            d += dt.timedelta(days=1)
        by_yr[yr] = arr
    return by_yr


def write_crosswalk(target_dir):
    rows = []
    for g in NETWORKS:
        m = META[g]
        rows.append([
            m["legacy"], g, m["name"], m["island"], m["corridor"],
            m["depot"], m["active_rigs"],
        ])
    _write_csv(
        os.path.join(target_dir, F["crosswalk"]),
        ["legacy_q1_2024_code", "network_code", "network_name", "island",
         "industrial_corridor", "regional_depot", "active_rigs_2027"],
        rows,
    )


def write_calibration_plan_xlsx(target_dir):
    wb = openpyxl.Workbook()
    ws_app = wb.active
    ws_app.title = "APPROVED_2027"
    ws_drf = wb.create_sheet("DRAFT_2026")

    headers = [
        "network_code", "network_name", "island", "active_rigs_2027",
        "cadence_operating_days_2027", "annual_operating_days_basis",
        "major_repair_threshold_nzd_k", "drift_tolerance_mv",
        "weight_r1_nzd_k", "weight_r2_nzd_k", "weight_r3_nzd_k",
        "priority_screen_nzd_k",
    ]
    ws_app.append(headers)
    ws_drf.append(headers)

    for g in NETWORKS:
        m = META[g]
        c_app = int(core.S2_PARAMS[g]["c_2027"])
        c_drf = int(m["draft_c_2027"])
        ws_app.append([
            g, m["name"], m["island"], m["active_rigs"],
            c_app, WD.S2_OP_DAYS_PER_YR,
            WD.S1_TAU_NZD_K, WD.S2_TOL_MV,
            WD.W1, WD.W2, WD.W3, WD.SCREEN_NZD_K,
        ])
        ws_drf.append([
            g, m["name"], m["island"], m["active_rigs"],
            c_drf, WD.S2_OP_DAYS_PER_YR,
            WD.S1_TAU_NZD_K, WD.S2_TOL_MV,
            WD.W1, WD.W2, WD.W3, WD.SCREEN_NZD_K,
        ])

    for ws in (ws_app, ws_drf):
        _style_sheet(ws)

    out_path = os.path.join(target_dir, F["plan_xlsx"])
    wb.save(out_path)
    creator, last_by, created, modified = WD.XLSX_STAMPS[F["plan_xlsx"]]
    PP.normalize_ooxml(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Tasman Precision Instruments Ltd. 2027 Network Calibration Plan",
        excel=True,
        company=WD.ORG,
    )


def write_step1_csvs(target_dir, s1_raw, dates_by_yr):
    rng = np.random.default_rng(WD.SEED + 111)
    asset_classes = ("LOAD_CELL_ARRAY", "TORQUE_TRANSDUCER", "PROCESS_WEIGH_BRIDGE")
    resp_tiers = ("STANDARD_DISPATCH", "PRIORITY_CALLOUT")
    desks = ("NORTH_DESK", "CENTRAL_DESK", "SOUTH_DESK")

    brk_rows = []
    dsp_rows = []
    asm_seq = 310240
    dsp_seq = 740110

    for g in NETWORKS:
        d = s1_raw[g]
        N = len(d["years"])
        fmt = META[g]["date_fmt"]
        desk = desks[0] if g in ("AKL-01", "HLZ-04", "TRG-05") else (desks[1] if g in ("WLG-02", "NPE-07") else desks[2])
        for j in range(N):
            yr = int(d["years"][j])
            yr_pool = dates_by_yr[yr]
            inc_d = yr_pool[int(rng.integers(0, len(yr_pool)))]
            dsp_d = inc_d + dt.timedelta(days=int(rng.integers(0, 2)))
            iso_inc = inc_d.isoformat()
            dsp_str = dsp_d.strftime("%d/%m/%Y") if fmt == "dmy" else dsp_d.isoformat()
            ncode = _maybe_legacy(g, iso_inc)

            asm_seq += int(rng.integers(1, 8))
            dsp_seq += int(rng.integers(1, 7))
            aid = f"TPI-ASM-{asm_seq:07d}"
            did = f"TPI-DSP-{dsp_seq:07d}"

            brk_idx = int(d["brk"][j])
            arm_idx = int(d["arm"][j])
            acls = asset_classes[int(rng.choice(3, p=[0.46, 0.34, 0.20]))]
            rtier = resp_tiers[0] if rng.random() < 0.72 else resp_tiers[1]

            brk_rows.append([
                aid, ncode, iso_inc, WD.S1_BRACKET_LABELS[brk_idx], acls, rtier,
            ])
            dsp_rows.append([
                did, aid, ncode, dsp_str, WD.S1_FORM_CODES[arm_idx],
                f"{WD.S1_ARM_VALUES[arm_idx]:.1f}", desk,
            ])

    brk_rows.sort(key=lambda r: (r[2], r[0]))
    brk_rows = _insert_delayed_dups(brk_rows, dup_count=347, rng_loc=rng, min_lag=15, max_lag=85)
    dsp_rows.sort(key=lambda r: (r[1], r[0]))

    _write_csv(
        os.path.join(target_dir, F["brackets_csv"]),
        ["assessment_id", "network_code", "incident_date", "severity_bracket_nzd",
         "asset_class", "crew_response_tier"],
        brk_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["dispatch_csv"]),
        ["dispatch_id", "assessment_id", "network_code", "dispatch_date",
         "protocol_form_code", "opening_reference_nzd_k", "regional_desk"],
        dsp_rows,
    )


def write_step2_csvs(target_dir, s2_raw, op_dates):
    rng = np.random.default_rng(WD.SEED + 211)
    teams = ("CAL_TEAM_A", "CAL_TEAM_B", "CAL_TEAM_C")
    modes = ("SCHEDULED_ZERO_CHECK", "BENCH_REZERO")
    shifts = ("DAY_SHIFT", "SWING_SHIFT")

    tel_rows = []
    rst_rows = []
    tel_seq = 1200410
    rst_seq = 510080

    # Precompute Southern Hemisphere NZ seasonal ambient temperature per network x operating day
    doy_arr = np.array([(d - dt.date(d.year, 1, 1)).days for d in op_dates], dtype=float)
    nz_summer_wave = np.cos(2.0 * np.pi * (doy_arr - 28.0) / 365.25)  # Warm Jan-Feb, cool Jul-Aug

    for g in NETWORKS:
        d = s2_raw[g]
        Y = d["Y"]
        rmask = d["reset_mask"]
        M, T = Y.shape
        m = META[g]

        # Non-constant rig IDs per network
        r_num = 100
        rig_ids = []
        for _ in range(M):
            r_num += int(rng.integers(2, 7))
            rig_ids.append(f"{g[:3]}-RIG-{r_num:03d}")

        # Shared daily ambient temperature for network g
        day_temp = m["base_temp_c"] + m["temp_amp_c"] * nz_summer_wave + rng.normal(0.0, 1.8, size=T)

        for d_idx in range(T):
            iso_d = op_dates[d_idx].isoformat()
            ncode = _maybe_legacy(g, iso_d)
            t_base = float(day_temp[d_idx])
            for i in range(M):
                tel_seq += int(rng.integers(1, 6))
                rid = rig_ids[i]
                temp_i = t_base + float(rng.normal(0.0, 0.45))
                sh = shifts[0] if rng.random() < 0.64 else shifts[1]
                tel_rows.append([
                    f"TPI-TEL-{tel_seq:08d}", ncode, rid, iso_d,
                    f"{float(Y[i, d_idx]):.4f}", f"{temp_i:.2f}", sh,
                ])
                if bool(rmask[i, d_idx]):
                    rst_seq += int(rng.integers(1, 7))
                    tm = teams[int(rng.integers(0, len(teams)))]
                    md = modes[0] if rng.random() < 0.78 else modes[1]
                    rst_rows.append([
                        f"TPI-RST-{rst_seq:07d}", ncode, rid, iso_d, tm, md,
                    ])

    tel_rows.sort(key=lambda r: (r[3], r[2], r[0]))
    tel_rows = _insert_delayed_dups(tel_rows, dup_count=1084, rng_loc=rng, min_lag=18, max_lag=88)
    rst_rows.sort(key=lambda r: (r[3], r[2], r[0]))

    _write_csv(
        os.path.join(target_dir, F["telemetry_csv"]),
        ["telemetry_id", "network_code", "rig_id", "obs_date",
         "sensor_reading_mv", "air_celsius", "operating_shift"],
        tel_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["resets_csv"]),
        ["reset_event_id", "network_code", "rig_id", "reset_date",
         "calibration_team", "service_mode"],
        rst_rows,
    )


def write_step3_csvs(target_dir, s3_raw, dates_by_yr):
    rng = np.random.default_rng(WD.SEED + 311)
    families = ("SERIES_K200", "SERIES_M450", "SERIES_T800")

    ver_rows = []
    out_rows = []
    mod_seq = 620180
    out_seq = 910320

    for g in NETWORKS:
        d = s3_raw[g]
        N = len(d["years"])
        for j in range(N):
            yr = int(d["years"][j])
            yr_pool = dates_by_yr[yr]
            com_d = yr_pool[int(rng.integers(0, len(yr_pool)))]
            sch_d = com_d + dt.timedelta(days=int(rng.integers(2, 6)))
            iso_com = com_d.isoformat()
            iso_sch = sch_d.isoformat()
            ncode = _maybe_legacy(g, iso_com)

            mod_seq += int(rng.integers(1, 7))
            out_seq += int(rng.integers(1, 7))
            mid = f"TPI-MOD-{mod_seq:07d}"
            oid = f"TPI-OUT-{out_seq:07d}"

            risk_idx = WD.RISK_IDX_BASE + WD.RISK_IDX_SCALE * float(d["X"][j])
            fam = families[int(rng.choice(3, p=[0.42, 0.36, 0.22]))]
            r_obs = int(round(float(d["R"][j])))
            y_obs = int(round(float(d["Y"][j])))
            z_idx = int(round(float(d["Z"][j])))

            v_stat = "COMPLETED" if r_obs == 1 else "UNRETURNED"
            a_out = ("SEVERE_FAULT" if y_obs == 1 else "PASS") if r_obs == 1 else ""

            ver_rows.append([
                mid, ncode, iso_com, f"{risk_idx:.4f}", fam, v_stat, a_out,
            ])
            out_rows.append([
                oid, mid, ncode, iso_sch, WD.S3_TIER_LABELS[z_idx],
                z_idx + 1, WD.S3_TIER_CHANNELS[z_idx],
            ])

    ver_rows.sort(key=lambda r: (r[2], r[0]))
    ver_rows = _insert_delayed_dups(ver_rows, dup_count=518, rng_loc=rng, min_lag=16, max_lag=84)
    out_rows.sort(key=lambda r: (r[3], r[0]))

    _write_csv(
        os.path.join(target_dir, F["verif_csv"]),
        ["module_id", "network_code", "commission_date", "baseline_risk_index",
         "module_family", "verification_status", "audit_outcome"],
        ver_rows,
    )
    _write_csv(
        os.path.join(target_dir, F["outreach_csv"]),
        ["outreach_id", "module_id", "network_code", "scheduled_outreach_date",
         "outreach_tier", "scheduled_retry_rounds", "contact_channel"],
        out_rows,
    )


def write_distractors(target_dir):
    rng = np.random.default_rng(WD.SEED + 411)

    # 1. NZ industrial power tariffs (Southern Hemisphere winter peak Jun-Aug; 36 mos x 7 = 252 rows)
    p_rows = []
    p_seq = 420090
    grid_zones = {"North Island": "NI_GRID_220KV", "South Island": "SI_GRID_220KV"}
    for yr in (2024, 2025, 2026):
        for mo in range(1, 13):
            ym = f"{yr}-{mo:02d}"
            # Winter peak around July (mo=7) in New Zealand
            win_wave = 16.5 * np.cos(2.0 * np.pi * (mo - 7.0) / 12.0)
            for g in NETWORKS:
                p_seq += int(rng.integers(1, 6))
                m = META[g]
                rate = m["tariff_base_nzd_mwh"] + win_wave + 4.8 * (yr - 2024) + float(rng.normal(0.0, 5.4))
                pk_kw = 18.2 + 0.042 * rate + float(rng.normal(0.0, 0.85))
                p_rows.append([
                    f"TPI-PWR-{p_seq:06d}", g, m["island"], ym,
                    f"{rate:.2f}", f"{pk_kw:.2f}", grid_zones[m["island"]],
                ])
    _write_csv(
        os.path.join(target_dir, F["dist_power"]),
        ["tariff_record_id", "network_code", "island", "billing_month",
         "industrial_tariff_nzd_mwh", "peak_demand_charge_nzd_kw", "grid_zone"],
        p_rows,
    )

    # 2. Depot service-van fleet lease and diesel ledger XLSX (12 qtrs x 7 = 84 rows; postprocessed)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Depot_Fleet_Ledger"
    ws.append([
        "ledger_id", "network_code", "regional_depot", "calendar_quarter",
        "service_vans_active", "diesel_litres", "lease_and_fuel_nzd",
    ])
    f_seq = 810040
    for yr in (2024, 2025, 2026):
        for q in range(1, 5):
            yq = f"{yr}-Q{q}"
            for g in NETWORKS:
                f_seq += int(rng.integers(1, 6))
                m = META[g]
                vans = max(6, int(round(m["active_rigs"] / 15.0 + rng.normal(0.0, 0.7))))
                litres = round(vans * float(rng.uniform(1180.0, 1520.0)), 1)
                diesel_px = 2.18 + 0.05 * (yr - 2024) + float(rng.uniform(-0.08, 0.09))
                spend = round(vans * 3840.0 + litres * diesel_px, 2)
                ws.append([
                    f"TPI-FLT-{f_seq:06d}", g, m["depot"], yq, vans, litres, spend,
                ])
    _style_sheet(ws)
    out_path = os.path.join(target_dir, F["dist_fleet"])
    wb.save(out_path)
    creator, last_by, created, modified = WD.XLSX_STAMPS[F["dist_fleet"]]
    PP.normalize_ooxml(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Tasman Precision Instruments Ltd. Regional Depot Fleet Fuel and Lease Ledger",
        excel=True,
        company=WD.ORG,
    )

    # 3. Spare sensor inter-island freight manifest CSV (36 mos x 7 = 252 rows)
    fr_rows = []
    fr_seq = 550120
    base_hrs = {"AKL-01": 14.5, "WLG-02": 18.0, "CHC-03": 39.5, "HLZ-04": 19.0, "TRG-05": 22.5, "DUD-06": 48.0, "NPE-07": 26.0}
    for yr in (2024, 2025, 2026):
        for mo in range(1, 13):
            ym = f"{yr}-{mo:02d}"
            for g in NETWORKS:
                fr_seq += int(rng.integers(1, 6))
                m = META[g]
                parcels = max(18, int(round(m["active_rigs"] * 0.42 + rng.normal(0.0, 9.0))))
                hrs = max(8.0, base_hrs[g] + float(rng.normal(0.0, 3.2)))
                spend = round(parcels * (28.5 if m["island"] == "North Island" else 44.0) * float(rng.uniform(0.92, 1.09)), 2)
                fr_rows.append([
                    f"TPI-FRT-{fr_seq:06d}", g, m["freight_lane"], ym,
                    parcels, f"{hrs:.1f}", f"{spend:.2f}",
                ])
    _write_csv(
        os.path.join(target_dir, F["dist_freight"]),
        ["freight_log_id", "network_code", "freight_lane", "shipping_month",
         "parcels_shipped", "median_transit_hours", "freight_spend_nzd"],
        fr_rows,
    )


def write_all_tables(target_dir):
    _, _, _, _, s1_raw = core.run_step1(WD.SEED)
    _, _, _, _, s2_raw = core.run_step2(WD.SEED)
    _, _, _, _, s3_raw = core.run_step3(WD.SEED)

    dates_by_yr = _non_holiday_dates_by_year()
    op_dates = WD.build_operating_calendar()

    write_crosswalk(target_dir)
    write_calibration_plan_xlsx(target_dir)
    write_step1_csvs(target_dir, s1_raw, dates_by_yr)
    write_step2_csvs(target_dir, s2_raw, op_dates)
    write_step3_csvs(target_dir, s3_raw, dates_by_yr)
    write_distractors(target_dir)


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out_dir, exist_ok=True)
    write_all_tables(out_dir)
    print("Wrote 11 tabular files into", out_dir)
