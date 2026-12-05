"""Generate all CSV and XLSX input files for ag_task4/target/ strictly from core.simulate_world(SEED).

10 active files + 3 unlabelled distractors = 13 files across 3 formats (CSV, XLSX, PDF):
  Active CSVs (6):
    1. fleet_battery_telemetry_2026.csv        (25,200 clock-hour telemetry polls: 7 x 3,600, >20k CSV #1)
    2. daily_fare_channel_boardings_2026.csv   (7,644 daily channel clearing rows: 364d x 7 x 3, >150pp CSV #2)
    3. municipal_substation_works_2021_2026.csv (180 substation projects with pre-2023 meters vs km & right-censoring)
    4. regional_tariff_adjustments_2024_2025.csv (91 channel-specific historical fare revision observations)
    5. corridor_code_crosswalk.csv             (7 active + 2 retired legacy GBG route codes)
    6. corridor_ridership_summary_2026.csv     (monthly reconciled corridor channel boarding controls)
  Active XLSX (1):
    7. capital_works_schedule_2027.xlsx        (Corridor_Schedule_2027 with APPROVED/DRAFT_SUPERSEDED + Allocation_Policy_2027)
  Active PDFs (2, written by docs.py):
    8. kmma_capital_allocation_standard_2027.pdf (Standard KMMA-CAP-2027, clean 1-page typography)
    9. kmma_electrification_board_brief_2027.pdf
  Unlabelled Distractors (3):
   10. harbor_ferry_boardings_2026.csv
   11. street_lighting_energy_2026.xlsx
   12. transit_shelter_ad_revenue_2026.pdf     (written by docs.py, distinct author Henrik Sjoberg)
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, HERE)
sys.path.insert(0, WRITERS)
import core as C  # noqa: E402
import postprocess  # noqa: E402

ORG = "Kattegat Metropolitan Mobility Agency"
AS_OF = "2027-01-20"
CET = dt.timezone(dt.timedelta(hours=1))

PEOPLE = {
    "director": "Christoffer Jansson",
    "econ": "Adnan Bengtsson",
    "elec": "Charlotte Hansson",
    "fare": "Marianne Martinsson",
    "depot": "Valter Karlsson",
    "media": "Henrik Sjoberg",
}

CORR_META = {
    "HAGA-01": ("GBG-11", "Haga - Linne - Central Station", "DEPOT-CENTRUM"),
    "LIND-02": ("GBG-22", "Lindholmen - Hisingen Bridge - Eriksberg", "DEPOT-HISINGEN"),
    "MOLO-03": ("GBG-33", "Molndal - Korsvagen - Sahlgrenska", "DEPOT-SYD"),
    "FRID-04": ("GBG-44", "Frolunda Torg - Majorna - Jarntorget", "DEPOT-VAST"),
    "ANGE-05": ("GBG-55", "Angered - Gamlestaden - Nordstan", "DEPOT-NORD"),
    "PART-06": ("GBG-66", "Partille - Savedalen - Redbergsplatsen", "DEPOT-OST"),
    "TORSL-07": ("GBG-77", "Torslanda - Biskopsgarden - Volvo Torslanda", "DEPOT-ARENDAL"),
}

FILES = {
    "telemetry": "fleet_battery_telemetry_2026.csv",
    "boardings": "daily_fare_channel_boardings_2026.csv",
    "works": "municipal_substation_works_2021_2026.csv",
    "tariffs": "regional_tariff_adjustments_2024_2025.csv",
    "xwalk": "corridor_code_crosswalk.csv",
    "ridership_sum": "corridor_ridership_summary_2026.csv",
    "schedule_xlsx": "capital_works_schedule_2027.xlsx",
    "ferry_csv": "harbor_ferry_boardings_2026.tsv",
    "lighting_xlsx": "street_lighting_energy_2026.xlsx",
}


def _fmt_date(d, legacy_eu=False):
    return d.strftime("%d.%m.%Y") if legacy_eu else d.isoformat()


def _write_csv(path, headers, rows, delimiter=","):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delimiter)
        w.writerow(headers)
        w.writerows(rows)


def _style_sheet(ws, widths):
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for idx, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = w
    ws.freeze_panes = "A2"


def write_all(out_dir, data):
    rng = np.random.default_rng(C.SEED + 601)
    # 52 full weeks starting Monday 2026-01-05 (Wait: Jan 1 2026 is Thursday; 364 days 2026-01-01..2026-12-30)
    year_days = [dt.date(2026, 1, 1) + dt.timedelta(days=i) for i in range(364)]

    # 1. corridor_code_crosswalk.csv
    xrows = []
    for r in C.CORRIDORS:
        leg, cname, depot = CORR_META[r]
        cp = C.CORR_PARAMS[r]
        xrows.append([r, leg, cname, depot, f"{cp['cycle_min']:.1f}", f"{cp['grade_pct']:.2f}", "ACTIVE"])
    xrows.append(["KUNG-98", "GBG-98", "Kungalv Express Legacy Trunk (Transferred 2024)", "DEPOT-NORD", "65.0", "2.60", "RETIRED"])
    xrows.append(["ASKI-99", "GBG-99", "Askim Coastal Feeder (Merged 2024)", "DEPOT-VAST", "44.0", "1.90", "RETIRED"])
    _write_csv(
        os.path.join(out_dir, FILES["xwalk"]),
        ["corridor_id", "legacy_route_code", "corridor_name", "depot_zone",
         "cycle_duration_min", "route_grade_pct", "status"],
        xrows,
    )

    # 2. fleet_battery_telemetry_2026.csv (25,200 rows: 7 corridors x 3,600 clock-hour polls)
    tel_rows = []
    pseq = 100001
    for r in C.CORRIDORS:
        sd = data["s1"][r]
        cp = C.CORR_PARAMS[r]
        leg = CORR_META[r][0]
        n = len(sd["phi"])
        # Align colder ambient temperatures gently toward winter months while preserving exact arrays
        order_temp = np.argsort(sd["temp_c"])
        winter_score = np.array([np.cos(2.0 * np.pi * (d.timetuple().tm_yday - 15) / 365.0) for d in year_days])
        # Assign each poll a 2026 date drawn smoothly by season
        day_indices = np.zeros(n, dtype=int)
        for rank_i, idx_p in enumerate(order_temp):
            # coldest polls lean winter (Jan/Feb/Dec), warmest lean summer (Jun/Jul/Aug)
            target_ws = 1.0 - 2.0 * (rank_i / max(1, n - 1)) + float(rng.normal(0.0, 0.35))
            cand = int(np.argmin(np.abs(winter_score - np.clip(target_ws, -1.0, 1.0))))
            jitter = int(rng.integers(-18, 19))
            day_indices[idx_p] = (cand + jitter) % 364
        for i in range(n):
            d = year_days[int(day_indices[i])]
            use_leg = d < dt.date(2026, 4, 1)
            ccode = leg if use_leg else r
            dstr = _fmt_date(d, legacy_eu=use_leg)
            vid = f"EB-{r[:4]}-{int(rng.integers(101, 146))}"
            elapsed_min = float(sd["phi"][i]) * cp["cycle_min"]
            tel_rows.append([
                f"TEL-2026-{pseq:06d}", dstr, ccode, vid,
                f"{elapsed_min:.4f}", f"{float(sd['temp_c'][i]):.3f}",
                f"{float(sd['load_t'][i]):.4f}", f"{float(sd['soc_obs'][i]):.4f}",
            ])
            pseq += 1
    rng.shuffle(tel_rows)
    _write_csv(
        os.path.join(out_dir, FILES["telemetry"]),
        ["poll_id", "poll_date", "corridor_code", "vehicle_id",
         "cycle_elapsed_min", "ambient_temp_c", "payload_tons", "soc_observed_pct"],
        tel_rows,
    )

    # 3. daily_fare_channel_boardings_2026.csv (7,644 rows = 52 weeks x 7 days x 7 corridors x 3 channels)
    # Weekly sums match core.py s3_pilot[r]["ch_board"][w, k] EXACTLY!
    day_profile = np.array([0.168, 0.172, 0.174, 0.171, 0.160, 0.088, 0.067], dtype=float)
    day_profile = day_profile / day_profile.sum()
    brd_rows = []
    monthly_ctrl = {}
    bseq = 400001
    for r in C.CORRIDORS:
        sp = data["s3_pilot"][r]
        leg = CORR_META[r][0]
        for w_i in range(52):
            pflag = "Y" if int(sp["pilot_on"][w_i]) == 1 else "N"
            for k_i, ch_name in enumerate(C.CHANNELS):
                wk_tot = float(sp["ch_board"][w_i, k_i])
                # Add gentle day-level noise while preserving exact 7-day weekly sum!
                raw_w = day_profile * np.exp(rng.normal(0.0, 0.035, size=7))
                raw_w = raw_w / raw_w.sum()
                daily_vals = wk_tot * raw_w
                for d_off in range(7):
                    d = year_days[w_i * 7 + d_off]
                    use_leg = d < dt.date(2026, 4, 1)
                    ccode = leg if use_leg else r
                    dstr = _fmt_date(d, legacy_eu=use_leg)
                    val = float(daily_vals[d_off])
                    brd_rows.append([
                        f"AFC-2026-{bseq:06d}", dstr, w_i + 1, ccode, ch_name, pflag, f"{val:.4f}",
                    ])
                    bseq += 1
                    ym = d.strftime("%Y-%m")
                    mk = (ym, r, ch_name)
                    monthly_ctrl[mk] = monthly_ctrl.get(mk, 0.0) + val
    rng.shuffle(brd_rows)
    _write_csv(
        os.path.join(out_dir, FILES["boardings"]),
        ["clearing_batch_id", "service_date", "week_index", "corridor_code",
         "payment_channel", "pilot_active_flag", "boardings"],
        brd_rows,
    )

    # 4. corridor_ridership_summary_2026.csv (monthly reconciled channel controls)
    sum_rows = []
    for (ym, r, ch_name) in sorted(monthly_ctrl.keys()):
        sum_rows.append([ym, r, ch_name, f"{monthly_ctrl[(ym, r, ch_name)]:.2f}"])
    _write_csv(
        os.path.join(out_dir, FILES["ridership_sum"]),
        ["service_month", "corridor_id", "payment_channel", "reconciled_monthly_boardings"],
        sum_rows,
    )

    # 5. municipal_substation_works_2021_2026.csv (180 projects; pre-2023 in meters, 2023-2026 in km; right-censored)
    lg = data["s2"]
    wrk_rows = []
    districts = ["CENTRUM", "HISINGEN", "SYD", "VAST", "NORD", "OST", "ARENDAL"]
    base_d = dt.date(2021, 1, 1)
    for i in range(len(lg["obs_slip"])):
        p_m = float(lg["plan_start_m"][i])
        start_d = base_d + dt.timedelta(days=int(round(p_m * 30.4375)))
        if start_d > dt.date(2026, 9, 15):
            start_d = dt.date(2026, 9, 15)
        vy = int(lg["vintage_year"][i])
        use_meters = vy <= 2022
        t_km = float(lg["trench_km"][i])
        t_val = t_km * 1000.0 if use_meters else t_km
        t_unit = "meters" if use_meters else "kilometers"
        use_eu = vy <= 2022
        wrk_rows.append([
            f"SUB-{vy}-{i + 1:03d}",
            _fmt_date(start_d, legacy_eu=use_eu),
            vy,
            districts[int(rng.integers(0, len(districts)))],
            f"{t_val:.2f}",
            t_unit,
            "Y" if int(lg["heritage"][i]) == 1 else "N",
            "Y" if int(lg["hi_kv"][i]) == 1 else "N",
            int(lg["queue_depth"][i]),
            "Y" if int(lg["completed"][i]) == 1 else "N",
            f"{float(lg['obs_slip'][i]):.4f}",
        ])
    rng.shuffle(wrk_rows)
    _write_csv(
        os.path.join(out_dir, FILES["works"]),
        ["project_id", "planned_start_date", "vintage_year", "municipal_district",
         "trenching_length", "trenching_unit", "heritage_permit_flag",
         "high_voltage_tier_flag", "utility_queue_depth", "completed_flag", "observed_slippage_months"],
        wrk_rows,
    )

    # 6. regional_tariff_adjustments_2024_2025.csv (exact historical tariff events)
    tar_rows = []
    for i, t in enumerate(data["s3_tariff"], 1):
        tar_rows.append([
            f"TAR-{t['event']}-{i:03d}",
            t["event"],
            t["corridor"],
            C.CHANNELS[int(t["channel"])],
            f"{float(t['dlog_p']):.5f}",
            f"{float(t['dlog_q']):.6f}",
        ])
    rng.shuffle(tar_rows)
    _write_csv(
        os.path.join(out_dir, FILES["tariffs"]),
        ["tariff_event_id", "effective_quarter", "corridor_id", "payment_channel",
         "log_fare_change", "log_boardings_change"],
        tar_rows,
    )

    # 7. capital_works_schedule_2027.xlsx (APPROVED rows + 3 superseded DRAFT_SUPERSEDED rows + Policy Constants)
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Corridor_Schedule_2027"
    ws1.append([
        "corridor_id", "corridor_name", "cycle_duration_min", "route_grade_pct", "design_payload_tons",
        "swap_val_per_pp_sek_m", "planned_commissioning_month", "trenching_km", "heritage_permit_flag",
        "high_voltage_tier_flag", "utility_queue_depth", "full_year_elec_savings_sek_m",
        "annual_mode_revenue_sek_m", "schedule_status",
    ])
    for r in C.CORRIDORS:
        cp = C.CORR_PARAMS[r]
        _, cname, _ = CORR_META[r]
        ws1.append([
            r, cname, float(cp["cycle_min"]), float(cp["grade_pct"]), float(cp["load_ton"]),
            float(cp["swap_val_per_pp"]), float(cp["plan_month"]), float(cp["trench_km"]),
            "Y" if cp["heritage"] == 1 else "N",
            "Y" if cp["hi_kv"] == 1 else "N",
            int(cp["queue_depth"]), float(cp["full_yr_elec_m"]),
            float(cp["annual_mode_rev_m"]), "APPROVED",
        ])
    # 3 earlier Q3 2026 superseded draft rows clearly tagged DRAFT_SUPERSEDED
    for r in ("LIND-02", "PART-06", "HAGA-01"):
        cp = C.CORR_PARAMS[r]
        _, cname, _ = CORR_META[r]
        ws1.append([
            r, cname, float(cp["cycle_min"]), float(cp["grade_pct"]), float(cp["load_ton"]),
            round(float(cp["swap_val_per_pp"]) * 0.92, 3), max(1.0, float(cp["plan_month"]) - 0.5),
            round(float(cp["trench_km"]) * 0.85, 2),
            "Y" if cp["heritage"] == 1 else "N",
            "Y" if cp["hi_kv"] == 1 else "N",
            int(cp["queue_depth"]), round(float(cp["full_yr_elec_m"]) * 1.12, 1),
            round(float(cp["annual_mode_rev_m"]) * 0.94, 1), "DRAFT_SUPERSEDED",
        ])
    _style_sheet(ws1, [13, 38, 18, 16, 18, 20, 24, 14, 18, 20, 18, 24, 24, 18])

    ws2 = wb.create_sheet("Allocation_Policy_2027")
    ws2.append(["parameter_code", "description", "value", "unit"])
    ws2.append(["CAPITAL_ENVELOPE_SEK_M", "Fixed 2027 Metropolitan Electric Fleet & Depot Capital Budget", 420.0, "SEK_M"])
    ws2.append(["TIER_FULL_CONV_MIN", "Full Depot & E-Bus Conversion lower bound (inclusive)", 42.0, "SEK_M"])
    ws2.append(["TIER_STD_UPGRADE_MIN", "Standard E-Bus Fleet Upgrade lower bound (inclusive)", 25.0, "SEK_M"])
    ws2.append(["WINTER_DESIGN_TEMP_C", "Standard Gothenburg winter design temperature", -6.0, "deg_C"])
    ws2.append(["TERMINAL_DEPARTURE_SOC_PCT", "Standard terminal departure battery state of charge", 92.0, "pct"])
    ws2.append(["BATTERY_BUFFER_PP", "Baseline battery thermal reserve buffer before relief-bus deficit", 30.0, "pp"])
    ws2.append(["ROLLOUT_FARE_DISCOUNT_PCT", "2027 all-channel transfer-fare integration discount", 25.0, "pct"])
    _style_sheet(ws2, [28, 56, 12, 12])

    sched_path = os.path.join(out_dir, FILES["schedule_xlsx"])
    wb.save(sched_path)
    postprocess.normalize_ooxml(
        sched_path, PEOPLE["elec"], PEOPLE["director"],
        "2027-01-08T08:40:00Z", "2027-01-15T14:22:36Z",
        excel=True, company=ORG,
    )

    # 8. Distractor TSV: harbor_ferry_boardings_2026.tsv (2,184 daily harbor ferry records)
    ferry_rows = []
    ferry_lines = ["ALVSNABBEN-285", "ALVSNABBEN-286", "STYRSO-281", "STYRSO-282", "LINDHOLMEN-FERRY", "MARSTRAND-289"]
    for i, d in enumerate(year_days):
        for fl in ferry_lines:
            pax = int(rng.poisson(1450 if "ALVSNABBEN" in fl else 780))
            ferry_rows.append([f"FRY-2026-{i + 1:03d}-{fl[:4]}", d.isoformat(), fl, pax, round(float(rng.uniform(96.5, 99.8)), 1)])
    _write_csv(
        os.path.join(out_dir, FILES["ferry_csv"]),
        ["ferry_log_id", "service_date", "ferry_line_code", "daily_passengers", "schedule_reliability_pct"],
        ferry_rows,
        delimiter="\t",
    )

    # 9. Distractor XLSX: street_lighting_energy_2026.xlsx (municipal street-lighting energy ledger)
    wb_l = openpyxl.Workbook()
    wsl = wb_l.active
    wsl.title = "LED_StreetLighting_2026"
    wsl.append(["district_zone", "luminaire_count", "led_conversion_pct", "annual_mwh_2026", "maintenance_cost_sek_k"])
    light_rows = [
        ("CENTRUM", 14280, 94.2, 4120.5, 6840),
        ("HISINGEN", 18640, 88.5, 5890.2, 8120),
        ("SYD", 11420, 91.0, 3480.8, 5290),
        ("VAST", 12950, 86.4, 4015.4, 5910),
        ("NORD", 10380, 83.7, 3620.0, 5140),
        ("OST", 9640, 89.2, 2945.6, 4680),
        ("ARENDAL", 7820, 92.6, 2410.3, 3920),
    ]
    for lr in light_rows:
        wsl.append(list(lr))
    _style_sheet(wsl, [16, 18, 20, 18, 24])
    light_path = os.path.join(out_dir, FILES["lighting_xlsx"])
    wb_l.save(light_path)
    postprocess.normalize_ooxml(
        light_path, PEOPLE["depot"], PEOPLE["director"],
        "2027-01-05T09:18:00Z", "2027-01-11T15:10:04Z",
        excel=True, company=ORG,
    )
