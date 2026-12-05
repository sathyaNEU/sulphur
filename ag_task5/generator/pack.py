"""Generate all 10 usable production files + 3 distractors for ag_task5/target/ directly from core.py (Seed 5057)."""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

ORG = "Tasman Rail Operations Control"
AS_OF = "2027-01-18"

PEOPLE = {
    "director": "Edward Richard",
    "hf_lead": "Deanna Brown",
    "scada_lead": "Susan Cameron",
    "roster_mgr": "Richard Nichols",
    "superintendent": "Jennifer Francis",
    "atp_analyst": "Jason Hines",
}

DESK_META = {
    "MEL-EAST": ("VL-E1", "Melbourne Eastern Suburban & Box Hill Control", "Metropolitan East"),
    "MEL-WEST": ("VL-W2", "Melbourne Western Suburban & Sunshine Control", "Metropolitan West"),
    "GEEL-COR": ("VL-GC", "Geelong Interurban & Warrnambool Control", "South-West Corridor"),
    "BEND-LIN": ("VL-BL", "Bendigo Regional & Echuca Line Control", "Northern Regional"),
    "BALL-COR": ("VL-BC", "Ballarat Corridor & Ararat Freight Control", "Central Highlands"),
    "GIPP-REG": ("VL-GR", "Gippsland Regional & Bairnsdale Line Control", "Eastern Regional"),
    "ALBU-FRT": ("VL-AF", "Albury-Wodonga Interstate Freight Control", "North-East Freight"),
}

GW_NAMES = {0: "GW-METRO-1", 1: "GW-REG-WEST", 2: "GW-REG-EAST"}

# Distinct pre-setting Australia/Melbourne (AEDT = UTC+11) mtimes for every shipped target file
AEDT = dt.timezone(dt.timedelta(hours=11))
FILE_MTIMES = {
    "scada_alarm_acknowledgements_2026.csv": dt.datetime(2027, 1, 5, 8, 14, 22, tzinfo=AEDT),
    "roster_shift_chains_2026.csv": dt.datetime(2027, 1, 6, 9, 31, 45, tzinfo=AEDT),
    "night_console_amalgamation_log_2026.csv": dt.datetime(2027, 1, 7, 11, 22, 10, tzinfo=AEDT),
    "locomotive_atp_triggers_2026.csv": dt.datetime(2027, 1, 8, 14, 5, 38, tzinfo=AEDT),
    "desk_code_crosswalk.csv": dt.datetime(2027, 1, 4, 16, 42, 19, tzinfo=AEDT),
    "scada_gateway_diagnostics_2026.json": dt.datetime(2027, 1, 9, 10, 18, 54, tzinfo=AEDT),
    "console_topology_amalgamations_2026.xlsx": dt.datetime(2027, 1, 11, 13, 47, 12, tzinfo=AEDT),
    "timetable_2027_roster_plan.xlsx": dt.datetime(2027, 1, 14, 15, 26, 8, tzinfo=AEDT),
    "tasman_rail_2027_roster_brief.pdf": dt.datetime(2027, 1, 16, 9, 52, 33, tzinfo=AEDT),
    "scada_architecture_ops_note.pdf": dt.datetime(2027, 1, 15, 11, 8, 41, tzinfo=AEDT),
    "station_retail_leases_2026.csv": dt.datetime(2027, 1, 10, 14, 19, 7, tzinfo=AEDT),
    "regional_diesel_depot_stock_2026.xlsx": dt.datetime(2027, 1, 12, 16, 3, 29, tzinfo=AEDT),
    "passenger_kiosk_feedback_2026.pdf": dt.datetime(2027, 1, 13, 12, 44, 51, tzinfo=AEDT),
}


def _fmt_date(d_obj, legacy_au=False):
    return d_obj.strftime("%d/%m/%Y") if legacy_au else d_obj.strftime("%Y-%m-%d")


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
    base_2026 = dt.date(2026, 1, 1)

    # 1. desk_code_crosswalk.csv
    with open(os.path.join(target_dir, "desk_code_crosswalk.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["legacy_vline_code", "canonical_desk_id", "corridor_name", "control_zone", "cutover_date"])
        for d in C.DESKS:
            leg, name, zone = DESK_META[d]
            w.writerow([leg, d, name, zone, "2026-04-01"])

    # 2. D1: scada_alarm_acknowledgements_2026.csv (28,000 rows -> >20k CSV #1)
    # Also assign deterministic alarm_id so D5 ATP triggers link cleanly to D1!
    alarm_ids_by_desk = {}
    aid_counter = 100001
    with open(os.path.join(target_dir, "scada_alarm_acknowledgements_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "alarm_id", "event_date", "week_num", "desk_code", "shift_regime",
            "gateway_burst_load", "recorded_ack_sec", "ack_mode",
        ])
        for d in C.DESKS:
            sd = data["s1"][d]
            leg = DESK_META[d][0]
            n_a = len(sd["wks"])
            aids = []
            for i in range(n_a):
                aid = f"ALM-{aid_counter}"
                aid_counter += 1
                aids.append(aid)
                wk = int(sd["wks"][i])
                day_off = min(364, (wk - 1) * 7 + int(rng.integers(0, 7)))
                d_obj = base_2026 + dt.timedelta(days=day_off)
                is_q1 = wk <= 13
                dcode = leg if is_q1 else d
                mode = "AUTO_SUPPRESS" if int(sd["is_sup"][i]) == 1 else "OPERATOR_MANUAL"
                w.writerow([
                    aid, _fmt_date(d_obj, legacy_au=is_q1), wk, dcode, "STEADY_SINGLE_DESK",
                    f"{sd['rho'][i]:.5f}", f"{sd['rec_ack'][i]:.4f}", mode,
                ])
            alarm_ids_by_desk[d] = aids

    # 3. D5: locomotive_atp_triggers_2026.csv (770 rows linked to D1 alarms)
    # Match each atp record to its exact row in s1[desk] by matching rho & rec_ack
    with open(os.path.join(target_dir, "locomotive_atp_triggers_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "atp_event_id", "alarm_id", "desk_code", "week_num", "gateway_id",
            "gateway_burst_load", "scada_recorded_ack_sec", "ack_mode",
            "atp_human_response_sec", "atp_sla_breach",
        ])
        # Build quick lookup index per desk
        used_idx = {d: set() for d in C.DESKS}
        for k_i, a in enumerate(data["atp"], 1):
            d = a["desk"]
            sd = data["s1"][d]
            # Find matching index
            diffs = np.abs(sd["rho"] - a["rho"]) + np.abs(sd["rec_ack"] - a["rec_ack"])
            order = np.argsort(diffs)
            match_i = int(next(idx for idx in order if int(idx) not in used_idx[d]))
            used_idx[d].add(match_i)
            wk = int(sd["wks"][match_i])
            mode = "AUTO_SUPPRESS" if a["is_sup"] == 1 else "OPERATOR_MANUAL"
            w.writerow([
                f"ATP-{2026000 + k_i}", alarm_ids_by_desk[d][match_i], d, wk,
                GW_NAMES[a["gw"]], f"{a['rho']:.5f}", f"{a['rec_ack']:.4f}", mode,
                f"{a['atp_human']:.4f}", "Y" if a["atp_human"] > C.SLA_SEC else "N",
            ])

    # 4. D4: scada_gateway_diagnostics_2026.json (1,560 burst-load vs ping-latency records; GW-REG-EAST Q1 in ms!)
    diag_rows = []
    ping_id = 1
    for rec in data["d4_gw"]:
        g = rec["gw"]
        gname = GW_NAMES[g]
        for i in range(len(rec["rho"])):
            wk = (i % 52) + 1
            in_ms = (g == 2 and wk <= 13)
            lat_val = float(rec["lat_obs"][i]) * (1000.0 if in_ms else 1.0)
            diag_rows.append({
                "ping_id": f"PNG-{ping_id:04d}",
                "gateway_id": gname,
                "week_num": wk,
                "burst_load_rho": round(float(rec["rho"][i]), 5),
                "ping_latency": round(lat_val, 4),
                "latency_unit": "ms" if in_ms else "s",
            })
            ping_id += 1
    with open(os.path.join(target_dir, "scada_gateway_diagnostics_2026.json"), "w", encoding="utf-8") as f:
        json.dump({
            "source_system": "Tasman Rail SCADA Concentrator Health Monitor",
            "calendar_year": 2026,
            "diagnostics": diag_rows,
        }, f, indent=1)

    # 5. D1-Night + D3: night_console_amalgamation_log_2026.csv & console_topology_amalgamations_2026.xlsx
    with open(os.path.join(target_dir, "night_console_amalgamation_log_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["block_id", "block_date", "control_room_wing", "console_overrun_count"])
        wings = ["WING-A", "WING-B", "WING-C"]
        for r in data["s2_night"]:
            idx = r["shift_idx"]
            d_obj = base_2026 + dt.timedelta(days=int((idx * 365) // len(data["s2_night"])))
            is_q1 = d_obj.month <= 3
            w.writerow([
                f"NGT-{idx + 1:04d}", _fmt_date(d_obj, legacy_au=is_q1),
                wings[idx % 3], int(r["y_pool"]),
            ])

    wb_top = openpyxl.Workbook()
    ws_gw = wb_top.active
    ws_gw.title = "Gateway_Routing"
    ws_gw.append(["desk_id", "effective_week_start", "effective_week_end", "gateway_id", "relay_profile", "routing_note"])
    for d in C.DESKS:
        dp = C.DESK_PARAMS[d]
        if dp["gw_switch_wk"] is None:
            g = dp["gw_primary"]
            prof = "AUTO_SUPPRESS_12S" if g == 1 else "STANDARD_MANUAL"
            ws_gw.append([d, 1, 52, GW_NAMES[g], prof, "Full-year primary SCADA concentrator"])
        else:
            ws_gw.append([d, 1, dp["gw_switch_wk"] - 1, GW_NAMES[dp["gw_primary"]], "STANDARD_MANUAL", "Pre-upgrade regional concentrator"])
            ws_gw.append([d, dp["gw_switch_wk"], 52, GW_NAMES[0], "STANDARD_MANUAL", "Mid-year Week 28 cutover to Metro concentrator"])
    _style_sheet(ws_gw, 6, [14, 20, 20, 16, 20, 44])

    ws_np = wb_top.create_sheet("Night_Pairing_Blocks")
    ws_np.append(["block_id", "desk_count", "primary_desk_id", "amalgamated_desks"])
    for r in data["s2_night"]:
        bid = f"NGT-{r['shift_idx'] + 1:04d}"
        ws_np.append([bid, len(r["desks"]), r["desks"][0], ";".join(r["desks"])])
    _style_sheet(ws_np, 4, [14, 14, 18, 34])

    ws_nt = wb_top.create_sheet("Night_Train_Volumes")
    ws_nt.append(["block_id", "desk_id", "night_trains_per_shift"])
    for r in data["s2_night"]:
        bid = f"NGT-{r['shift_idx'] + 1:04d}"
        for d, mv in r["trains"].items():
            ws_nt.append([bid, d, round(float(mv), 4)])
    _style_sheet(ws_nt, 3, [14, 14, 24])
    wb_top.save(os.path.join(target_dir, "console_topology_amalgamations_2026.xlsx"))

    # 6. D2: roster_shift_chains_2026.csv (16,800 rows -> >200 printed pages CSV #2!)
    # Encode backward vs forward naturally via prev_shift_band -> curr_shift_band!
    fwd_pairs = [("DAY_0600", "AFTERNOON_1400"), ("AFTERNOON_1400", "NIGHT_2200"), ("NIGHT_2200", "DAY_0600")]
    back_pairs = [("NIGHT_2200", "AFTERNOON_1400"), ("AFTERNOON_1400", "DAY_0600"), ("DAY_0600", "NIGHT_2200")]
    hid = 500001
    with open(os.path.join(target_dir, "roster_shift_chains_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "handover_id", "shift_date", "desk_code", "operator_id",
            "prev_shift_band", "curr_shift_band", "cover_type",
            "shift_length_hr", "handover_sla_breach",
        ])
        for d_idx, d in enumerate(C.DESKS):
            sd = data["s3"][d]
            leg = DESK_META[d][0]
            n_sh = len(sd["y_ov"])
            for i in range(n_sh):
                d_obj = base_2026 + dt.timedelta(days=int((i * 365) // n_sh))
                is_q1 = d_obj.month <= 3
                dcode = leg if is_q1 else d
                op_id = f"OP-{d_idx + 1}{(i % 24) + 1:02d}"
                if int(sd["is_back"][i]) == 1:
                    prev_b, curr_b = back_pairs[i % 3]
                else:
                    prev_b, curr_b = fwd_pairs[i % 3]
                cov = "CROSS_DESK_SWAP" if int(sd["is_swap"][i]) == 1 else "REGULAR_RELIEF"
                w.writerow([
                    f"HND-{hid}", _fmt_date(d_obj, legacy_au=is_q1), dcode, op_id,
                    prev_b, curr_b, cov, f"{sd['shift_length_hr' if 'shift_length_hr' in sd else 'shift_len_hr'][i]:.1f}",
                    "Y" if int(sd["y_ov"][i]) == 1 else "N",
                ])
                hid += 1

    # 7. D6: timetable_2027_roster_plan.xlsx (Approved 2027 timetable + 3 superseded DRAFT_REV1 rows)
    wb_tt = openpyxl.Workbook()
    ws_tt = wb_tt.active
    ws_tt.title = "Timetable_2027_Roster"
    ws_tt.append([
        "desk_id", "corridor_name", "plan_status", "active_dispatch_hours_k",
        "steady_alarms_per_1k_hrs", "night_partner_desk", "night_trains_per_shift",
        "night_blocks_2027", "handovers_per_1k_hrs", "planned_backward_rot_share",
        "planned_cross_swap_share", "planned_mean_shift_hr",
    ])
    # Insert 3 superseded DRAFT_REV1 rows first so analyst must filter plan_status == APPROVED
    for d in ("BEND-LIN", "BALL-COR", "GIPP-REG"):
        dp = C.DESK_PARAMS[d]
        ws_tt.append([
            d, DESK_META[d][1], "DRAFT_REV1", round(dp["hours_2027_k"] * 1.12, 2),
            round(dp["s1_alarms_per_1k"] * 0.85, 1), dp["s2_partner"], round(dp["s2_night_trains_per_shift"] * 0.8, 1),
            44, round(dp["s3_base_trans"] * 0.80, 1), 0.25, 0.15, 8.2,
        ])
    for d in C.DESKS:
        dp = C.DESK_PARAMS[d]
        ws_tt.append([
            d, DESK_META[d][1], "APPROVED", dp["hours_2027_k"],
            dp["s1_alarms_per_1k"], dp["s2_partner"], dp["s2_night_trains_per_shift"],
            dp["s2_2027_blocks"], dp["s3_base_trans"], dp["s3_back_share_27"],
            dp["s3_swap_share_27"], 8.55,
        ])
    _style_sheet(ws_tt, 12, [12, 42, 14, 22, 22, 18, 20, 18, 20, 24, 24, 20])
    wb_tt.save(os.path.join(target_dir, "timetable_2027_roster_plan.xlsx"))

    # 8. Distractors (3 realistic unlabelled operational files in Victoria rail)
    # Distractor 1: station_retail_leases_2026.csv
    stations = ["Southern Cross", "Flinders St", "Geelong", "Bendigo", "Ballarat", "Traralgon", "Seymour", "Wangaratta"]
    with open(os.path.join(target_dir, "station_retail_leases_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["lease_id", "station_name", "tenant_category", "leased_sqm", "annual_rent_aud", "lease_start_date"])
        cats = ["Coffee Kiosk", "Newsagent", "Commuter Lockers", "Bike Hub", "Pharmacy"]
        for i in range(64):
            w.writerow([
                f"RTL-2026-{i + 1:03d}", stations[i % len(stations)], cats[i % len(cats)],
                int(rng.integers(18, 145)), round(float(rng.uniform(22000, 118000)), 2),
                f"202{int(rng.integers(2, 7))}-{int(rng.integers(1, 13)):02d}-{int(rng.integers(1, 29)):02d}",
            ])

    # Distractor 2: regional_diesel_depot_stock_2026.xlsx
    wb_dis = openpyxl.Workbook()
    ws_d = wb_dis.active
    ws_d.title = "Weekly_Fuel_Stock"
    ws_d.append(["depot_name", "week_num", "opening_litres", "deliveries_litres", "dispensed_litres", "closing_litres"])
    for dep in ["South Dynon", "Geelong North", "Ballarat East", "Traralgon Depot"]:
        stock = 240000
        for wk in range(1, 53):
            deliv = int(rng.choice([0, 65000, 95000]))
            disp = int(rng.integers(32000, 58000))
            close = max(45000, stock + deliv - disp)
            ws_d.append([dep, wk, stock, deliv, disp, close])
            stock = close
    _style_sheet(ws_d, 6, [18, 12, 16, 18, 18, 16])
    wb_dis.save(os.path.join(target_dir, "regional_diesel_depot_stock_2026.xlsx"))

    return data
