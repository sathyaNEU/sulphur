"""Generate all 10 usable production files + 3 distractors for ag_task6/target/ directly from core.py (Seed 6067)."""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

ORG = "Straits Industrial Park Authority"
AS_OF = "2027-01-19"

PEOPLE = {
    "director": "Wei-Jie Lim",
    "econ_lead": "Kavitha Nair",
    "plant_eng": "Marcus Chew",
    "grid_mgr": "Farah Abdullah",
    "metering": "Desmond Goh",
    "facilities": "Rachel Yeo",
}

ESTATE_META = {
    "JURONG-W": ("SG-JW1", "Jurong West Precision Manufacturing Cluster", "West Region"),
    "TUAS-STH": ("SG-TS2", "Tuas South Advanced Logistics & Process Park", "West Region"),
    "WOODL-IND": ("SG-WL3", "Woodlands Industrial Legacy Loop", "North Region"),
    "CHANG-BIZ": ("SG-CB4", "Changi Business & Aviation Support Park", "East Region"),
    "PUNG-DIG": ("SG-PD5", "Punggol Digital & Data Campus", "North-East Region"),
    "TAMP-WAF": ("SG-TW6", "Tampines Wafer Fabrication & Cleanroom Park", "East Region"),
    "SELET-AERO": ("SG-SA7", "Seletar Aerospace Maintenance Estate", "North-East Region"),
}

# Distinct pre-setting Asia/Singapore (SGT = UTC+8) mtimes for every shipped target file
SGT = dt.timezone(dt.timedelta(hours=8))
FILE_MTIMES = {
    "estate_chilled_water_meters_2025_2026.csv": dt.datetime(2027, 1, 5, 9, 12, 18, tzinfo=SGT),
    "chiller_plant_daily_dispatch_2026.csv": dt.datetime(2027, 1, 6, 10, 24, 41, tzinfo=SGT),
    "estate_curtailment_events_2026.csv": dt.datetime(2027, 1, 7, 11, 35, 9, tzinfo=SGT),
    "grant_lottery_enrolment_log_2026.csv": dt.datetime(2027, 1, 8, 14, 18, 52, tzinfo=SGT),
    "tenant_electric_subbills_2026.csv": dt.datetime(2027, 1, 9, 15, 42, 27, tzinfo=SGT),
    "estate_code_crosswalk.csv": dt.datetime(2027, 1, 4, 16, 10, 33, tzinfo=SGT),
    "loop_bypass_valve_inspections_2026.txt": dt.datetime(2027, 1, 10, 13, 5, 44, tzinfo=SGT),
    "sipa_2027_tariff_and_dr_schedule.xlsx": dt.datetime(2027, 1, 14, 11, 48, 15, tzinfo=SGT),
    "sipa_cooling_program_board_memo_2027.pdf": dt.datetime(2027, 1, 17, 9, 32, 20, tzinfo=SGT),
    "district_cooling_network_ops_note.pdf": dt.datetime(2027, 1, 16, 14, 11, 6, tzinfo=SGT),
    "tuas_port_gate_volumes_2026.csv": dt.datetime(2027, 1, 11, 10, 49, 12, tzinfo=SGT),
    "industrial_shuttle_bus_logs_2026.xlsx": dt.datetime(2027, 1, 12, 16, 22, 39, tzinfo=SGT),
    "rooftop_solar_lease_notice_2026.pdf": dt.datetime(2027, 1, 13, 12, 15, 51, tzinfo=SGT),
}


def _fmt_date(d_obj, legacy_sg=False):
    return d_obj.strftime("%d/%m/%Y") if legacy_sg else d_obj.strftime("%Y-%m-%d")


def _style_sheet(ws, max_col, widths):
    fill = PatternFill("solid", fgColor="1E3A5F")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, max_col + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for idx, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = w


def write_all_data(target_dir):
    os.makedirs(target_dir, exist_ok=True)
    data = C.simulate_world(C.SEED)
    rng = np.random.default_rng(C.SEED + 101)
    base_panel = dt.date(2025, 7, 7)  # Monday start of 52-week pre/post panel
    base_2026 = dt.date(2026, 1, 1)

    # 1. estate_code_crosswalk.csv
    with open(os.path.join(target_dir, "estate_code_crosswalk.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["legacy_park_code", "canonical_estate_id", "estate_name", "planning_region", "cutover_date"])
        for e in C.ESTATES:
            leg, name, reg = ESTATE_META[e]
            w.writerow([leg, e, name, reg, "2026-01-05"])

    # 2. D1: estate_chilled_water_meters_2025_2026.csv (~47,528 rows -> >20k CSV #1)
    # All active estate industrial tenants x 52 weeks (wk 1..26 pre-program with legacy SG- codes & DD/MM/YYYY, wk 27..52 post-program)
    wb_wk = data["wetbulb_wk"]
    mid = 100001
    with open(os.path.join(target_dir, "estate_chilled_water_meters_2025_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "meter_row_id", "week_num", "week_start_date", "grant_phase",
            "estate_code", "tenant_id", "weekly_wetbulb_c", "weekly_rt_hr",
        ])
        for e_idx, e in enumerate(C.ESTATES):
            sp = data["s1"][e]
            leg = ESTATE_META[e][0]
            y_rt = sp["y_rt"]
            n_t = y_rt.shape[0]
            for ti in range(n_t):
                tid = f"TEN-{e_idx + 1}{ti + 1:03d}"
                for wk in range(52):
                    w_num = wk + 1
                    is_pre = wk < 26
                    d_obj = base_panel + dt.timedelta(days=7 * wk)
                    ecode = leg if is_pre else e
                    w.writerow([
                        f"MTR-{mid}", w_num, _fmt_date(d_obj, legacy_sg=is_pre),
                        "PRE_GRANT" if is_pre else "POST_GRANT",
                        ecode, tid, f"{wb_wk[wk]:.4f}", f"{y_rt[ti, wk]:.3f}",
                    ])
                    mid += 1

    # 3. D3: grant_lottery_enrolment_log_2026.csv (914 active industrial tenants across all 7 estates)
    with open(os.path.join(target_dir, "grant_lottery_enrolment_log_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tenant_id", "estate_id", "grant_queue_group", "valve_retrofit_installed", "wave_notice_date"])
        for e_idx, e in enumerate(C.ESTATES):
            sp = data["s1"][e]
            for ti in range(len(sp["z"])):
                tid = f"TEN-{e_idx + 1}{ti + 1:03d}"
                arm = "PRIORITY_WAVE" if int(sp["z"][ti]) == 1 else "STANDARD_QUEUE"
                inst = "Y" if int(sp["d"][ti]) == 1 else "N"
                ndate = dt.date(2025, 12, 15) + dt.timedelta(days=int(rng.integers(0, 14)))
                w.writerow([tid, e, arm, inst, ndate.strftime("%Y-%m-%d")])

    # 4. D2: chiller_plant_daily_dispatch_2026.csv (2,555 rows = 7 estates x 365 days; real calendar dates only!)
    with open(os.path.join(target_dir, "chiller_plant_daily_dispatch_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "dispatch_date", "estate_id", "active_valve_dispatch_share",
            "loop_diff_pressure_bar", "ambient_wetbulb_c", "net_chilled_rt_hr",
            "plant_elec_kwh", "chiller_feeder_peak_kw",
        ])
        for e in C.ESTATES:
            sp2 = data["s2"][e]
            sp3 = data["s3"][e]
            for j in range(365):
                d_obj = base_2026 + dt.timedelta(days=j)
                w.writerow([
                    d_obj.strftime("%Y-%m-%d"), e,
                    f"{sp2['pen_day'][j]:.5f}", f"{sp2['dp_day'][j]:.4f}",
                    f"{sp2['wb_day'][j]:.4f}", f"{sp2['net_rt_day'][j]:.2f}",
                    f"{sp2['plant_kwh_day'][j]:.2f}", f"{sp3['plant_peak_kw'][j]:.3f}",
                ])

    # 5. D1-Daily: estate_curtailment_events_2026.csv (2,555 rows -> >80 printed pages CSV #2; real dates + exact RT units!)
    with open(os.path.join(target_dir, "estate_curtailment_events_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "event_id", "event_date", "estate_id",
            "peak_window_curtail_rt", "ema_dispatch_signal",
        ])
        eid = 20001
        for e in C.ESTATES:
            sp3 = data["s3"][e]
            for j in range(365):
                d_obj = base_2026 + dt.timedelta(days=j)
                curt = float(sp3["curtail_rt_day"][j])
                sig = "PEAK_CURTAIL_HIGH" if curt >= 4200.0 else ("PEAK_CURTAIL_MOD" if curt >= 2400.0 else "BASELINE_TRIM")
                w.writerow([
                    f"DR-{eid}", _fmt_date(d_obj, legacy_sg=(j < 90)), e, f"{curt:.3f}", sig,
                ])
                eid += 1

    # 6. D4: loop_bypass_valve_inspections_2026.txt (1,820 pipe-delimited field records; real calendar dates only!)
    with open(os.path.join(target_dir, "loop_bypass_valve_inspections_2026.txt"), "w", encoding="utf-8") as f:
        f.write("inspection_id|inspection_date|estate_id|valve_dispatch_share|loop_dp_bar|bypass_flow_fraction\n")
        for idx, rec in enumerate(data["d4_bypass"], 1):
            d_obj = base_2026 + dt.timedelta(days=rec["day"])
            f.write(
                f"BPV-{idx:04d}|{d_obj.strftime('%Y-%m-%d')}|{rec['estate']}|"
                f"{rec['pen']:.5f}|{rec['dp_bar']:.4f}|{rec['bypass_frac_obs']:.5f}\n"
            )

    # 7. D5: tenant_electric_subbills_2026.csv (175 staggered 14-day billing cycles; real calendar dates only; early batch in MWh!)
    with open(os.path.join(target_dir, "tenant_electric_subbills_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "subbill_id", "estate_id", "cycle_num", "cycle_start_date", "cycle_end_date",
            "backup_dx_elec", "elec_unit",
        ])
        bid = 1
        for e in C.ESTATES:
            for cyc in data["s3"][e]["d5_cycles"]:
                d0, d1 = cyc["start_day"], cyc["end_day"]
                ds = base_2026 + dt.timedelta(days=d0)
                de = base_2026 + dt.timedelta(days=d1 - 1)
                in_mwh = (e in ("WOODL-IND", "CHANG-BIZ") and cyc["cycle_idx"] < 8)
                val = cyc["dx_kwh_14d"] / 1000.0 if in_mwh else cyc["dx_kwh_14d"]
                w.writerow([
                    f"SBL-{bid:04d}", e, cyc["cycle_idx"] + 1,
                    ds.strftime("%Y-%m-%d"), de.strftime("%Y-%m-%d"),
                    f"{val:.4f}", "MWh" if in_mwh else "kWh",
                ])
                bid += 1

    # 8. D6: sipa_2027_tariff_and_dr_schedule.xlsx (GAZETTED 2027 tariffs & exact RT capacities + 3 DRAFT_2026 rows)
    wb_t = openpyxl.Workbook()
    ws_t = wb_t.active
    ws_t.title = "Gazetted_2027_Schedule"
    ws_t.append([
        "estate_id", "estate_name", "schedule_status", "tenants_2027",
        "commodity_tariff_sgd_rt_hr", "plant_elec_tariff_sgd_kwh",
        "peak_demand_sgd_kw_mo", "registered_ema_curtail_rt",
    ])
    for e in ("JURONG-W", "TUAS-STH", "TAMP-WAF"):
        ep = C.ESTATE_PARAMS[e]
        ws_t.append([
            e, ESTATE_META[e][1], "DRAFT_2026", int(ep["n_tenants"] * 0.85),
            0.195, 0.195, 36.00, round(ep["sched_peak_curtail_rt"] * 0.78, 1),
        ])
    for e in C.ESTATES:
        ep = C.ESTATE_PARAMS[e]
        ws_t.append([
            e, ESTATE_META[e][1], "GAZETTED", ep["n_tenants"],
            C.TARIFF_RT_HR_SGD, C.TARIFF_PLANT_KWH_SGD,
            C.TARIFF_PEAK_KW_MO_SGD, ep["sched_peak_curtail_rt"],
        ])
    _style_sheet(ws_t, 8, [14, 44, 16, 14, 24, 24, 22, 24])
    wb_t.save(os.path.join(target_dir, "sipa_2027_tariff_and_dr_schedule.xlsx"))

    # 9. Distractors (2 tabular distractors + 1 PDF in docs.py)
    gates = ["GATE-T1", "GATE-T2", "GATE-T3", "GATE-T4", "GATE-B1", "GATE-B2"]
    with open(os.path.join(target_dir, "tuas_port_gate_volumes_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["week_num", "terminal_gate", "container_teu_in", "container_teu_out", "avg_turnaround_min"])
        for wk in range(1, 53):
            for g in gates:
                w.writerow([
                    wk, g, int(rng.integers(4200, 7800)), int(rng.integers(4100, 7600)),
                    round(float(rng.uniform(28.5, 44.2)), 1),
                ])

    wb_b = openpyxl.Workbook()
    ws_b = wb_b.active
    ws_b.title = "Shuttle_Ridership_2026"
    ws_b.append(["route_code", "mrt_interchange", "month_2026", "scheduled_trips", "boardings_count", "on_time_pct"])
    routes = [("SH-01", "Boon Lay MRT"), ("SH-02", "Tuas Link MRT"), ("SH-03", "Woodlands MRT"),
              ("SH-04", "Expo MRT"), ("SH-05", "Punggol MRT"), ("SH-06", "Tampines MRT")]
    for rc, mrt in routes:
        for mo in range(1, 13):
            ws_b.append([rc, mrt, f"2026-{mo:02d}", int(rng.integers(480, 620)),
                         int(rng.integers(14200, 26800)), round(float(rng.uniform(93.2, 98.4)), 1)])
    _style_sheet(ws_b, 6, [14, 22, 14, 16, 18, 14])
    wb_b.save(os.path.join(target_dir, "industrial_shuttle_bus_logs_2026.xlsx"))
