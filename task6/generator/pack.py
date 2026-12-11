#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 11): Materialize all 10 tabular/spreadsheet input files
in task6/target/ directly from frozen core.simulate_step1/2/3(SEED+1/+2/+3) with authentic Layer-1
operational mess that cleans back identically to core.py's canonical arrays, plus 3 unlabelled
aerospace MRO distractors.

Zero Never-Filed columns (no d_latent, z_state, streak_clean, r5, pi_t, t_r, t_l, t_w, csp1).
Zero numeric 0/1 indicator columns (uses INTACT/COATING_SPALL/SUBSURFACE_CRACK, PASS/REJECT,
LP_COMPRESSOR_STD/HP_TURBINE_HOT). Zero em dashes. Deterministic byte-identical rebuilds.
"""
import csv
import datetime as dt
import math
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
FLEETS = WD.FLEETS
START = WD.START_DATE
FREEZE_DT = dt.date(2026, 12, 31)
YEAR_DAYS = {
    2024: (dt.date(2024, 1, 1), 366),
    2025: (dt.date(2025, 1, 1), 365),
    2026: (dt.date(2026, 1, 1), 365),
}


def _fmt_fleet(fleet_code, date_iso):
    if date_iso <= "2024-03-31":
        return WD.FLEET_META[fleet_code]["legacy"]
    return fleet_code


def _nonconst_ids(prefix, n, rng, start=100000, width=7):
    """Generate unique integer IDs with irregular non-constant step (passes H37)."""
    steps = rng.integers(1, 7, size=n)
    nums = start + np.cumsum(steps)
    fmt = f"{{prefix}}{{v:0{width}d}}"
    return [fmt.format(prefix=prefix, v=int(v)) for v in nums]


def _draw_dates_for_years(years_arr, rng):
    """Draw realistic YYYY-MM-DD dates strictly inside each row's calendar year (<= 2026-12-31)."""
    out = [None] * len(years_arr)
    for yr, (d0, ndays) in YEAR_DAYS.items():
        idx = np.flatnonzero(years_arr == yr)
        if len(idx) == 0:
            continue
        offs = rng.integers(0, ndays, size=len(idx))
        day_lut = [(d0 + dt.timedelta(days=k)).isoformat() for k in range(ndays)]
        for pos, o in zip(idx, offs):
            out[int(pos)] = day_lut[int(o)]
    return out


def _style_header(ws, n_cols):
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A2"


def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def write_crosswalk(target_dir):
    header = ["legacy_q1_2024_code", "fleet_code", "fleet_name", "region", "facility_type", "hub_code_or_city"]
    rows = []
    # West-to-east Northern/Central Italy fleet order (non-alphabetical)
    for g in FLEETS:
        m = WD.FLEET_META[g]
        rows.append([m["legacy"], g, m["name"], m["region"], "OPERATOR_FLEET", m["hub_icao"]])
    for cid in ("CELL-ALP", "CELL-PAD", "CELL-ADR"):
        m = WD.CELL_META[cid]
        rows.append([m["legacy"], cid, m["name"], m["region"], "OEM_TEARDOWN_CELL", m["city"]])
    _write_csv(os.path.join(target_dir, F["crosswalk"]), header, rows)


def write_step1_files(target_dir, s1_sim):
    rng_p = np.random.default_rng(WD.SEED + 101)

    # 1. oem_teardown_reference_2024_2026.csv (12,000 rows, 3 classes)
    ref = s1_sim["ref"]
    cell_names = [c["id"] for c in core.S1_CELLS]
    n_ref = len(ref["year"])
    r_dates = _draw_dates_for_years(ref["year"], rng_p)
    order_r = sorted(range(n_ref), key=lambda i: (r_dates[i], int(ref["cell"][i]), i))
    td_ids = _nonconst_ids("OEMTD-", n_ref, rng_p, start=18000, width=6)

    ref_rows = []
    for pos, i in enumerate(order_r):
        c_id = cell_names[int(ref["cell"][i])]
        reg = WD.S1_REGIMES[int(ref["c"][i])]
        zv = ref["z"][i]
        st_lbl = WD.S1_STATES[int(ref["d"][i])]
        ref_rows.append([
            td_ids[pos],
            c_id,
            r_dates[i],
            reg,
            f"{float(zv[0]):.5f}",
            f"{float(zv[1]):.5f}",
            f"{float(zv[2]):.5f}",
            st_lbl,
        ])
    _write_csv(
        os.path.join(target_dir, F["oem_ref"]),
        [
            "teardown_id", "lab_cell_id", "section_date", "duty_regime",
            "ultrasonic_atten_z1", "eddy_phase_z2", "ir_thermal_lag_z3", "metallurgy_state",
        ],
        ref_rows,
    )

    # 2. blade_ndi_telemetry_2024_2026.csv (147,000 canonical + fleet-varying ~520 exact duplicates + Q1 legacy codes)
    comm = s1_sim["comm"]
    dup_rates = {
        "TOR-01": 0.0028, "MXP-02": 0.0043, "VCE-03": 0.0034, "BLQ-04": 0.0045,
        "GOA-05": 0.0025, "VRN-06": 0.0039, "TRS-07": 0.0033,
    }
    raw_records = []
    for g in FLEETS:
        cg = comm[g]
        n_g = len(cg["year"])
        dates_g = _draw_dates_for_years(cg["year"], rng_p)
        z_arr = cg["z"]
        c_arr = cg["c"]
        for i in range(n_g):
            raw_records.append((dates_g[i], g, int(c_arr[i]), float(z_arr[i, 0]), float(z_arr[i, 1]), float(z_arr[i, 2])))

    raw_records.sort(key=lambda r: (r[0], r[1]))
    n_comm = len(raw_records)
    ndi_ids = _nonconst_ids("NDI-", n_comm, rng_p, start=340000, width=7)

    clean_rows = []
    fleet_row_idx = {g: [] for g in FLEETS}
    for pos, rec in enumerate(raw_records):
        d_iso, g, c_i, z1, z2, z3 = rec
        fleet_row_idx[g].append(pos)
        clean_rows.append([
            ndi_ids[pos],
            _fmt_fleet(g, d_iso),
            d_iso,
            WD.S1_REGIMES[c_i],
            f"{z1:.5f}",
            f"{z2:.5f}",
            f"{z3:.5f}",
        ])

    all_rows = list(clean_rows)
    for g in FLEETS:
        idxs = fleet_row_idx[g]
        n_dup = int(round(dup_rates[g] * len(idxs)))
        picks = rng_p.choice(idxs, size=n_dup, replace=False)
        for p in picks:
            all_rows.append(list(clean_rows[int(p)]))
    all_rows.sort(key=lambda r: (r[2], r[0]))

    _write_csv(
        os.path.join(target_dir, F["ndi_comm"]),
        [
            "ndi_record_id", "fleet_code", "inspection_date", "duty_regime",
            "ultrasonic_atten_z1", "eddy_phase_z2", "ir_thermal_lag_z3",
        ],
        all_rows,
    )


def write_step2_files(target_dir, s2_sim):
    rng_p = np.random.default_rng(WD.SEED + 202)
    fleets_d = s2_sim["fleets"]
    day_lut = [WD.day_to_iso(d) for d in range(core.S2_DAYS)]

    wo_dup_rates = {
        "TOR-01": 0.0025, "MXP-02": 0.0038, "VCE-03": 0.0029, "BLQ-04": 0.0041,
        "GOA-05": 0.0032, "VRN-06": 0.0021, "TRS-07": 0.0036,
    }
    aud_dup_rates = {
        "TOR-01": 0.0037, "MXP-02": 0.0048, "VCE-03": 0.0033, "BLQ-04": 0.0051,
        "GOA-05": 0.0042, "VRN-06": 0.0029, "TRS-07": 0.0046,
    }

    wo_clean = []
    wo_by_fleet = {g: [] for g in FLEETS}
    audit_raw = []

    for g in FLEETS:
        d = fleets_d[g]
        N = len(d["day"])
        wo_ids = _nonconst_ids(f"WO-{g[:3]}-", N, rng_p, start=12500, width=6)
        day_arr = d["day"]
        mc_arr = d["mod_cls"]
        insp_arr = d["insp"]
        y_arr = d["y_obs"]
        bays = WD.FLEET_META[g]["bays"]
        next_day_draw = rng_p.random(N)
        bay_draw = rng_p.integers(0, len(bays), size=N)

        for t in range(N):
            d_idx = int(day_arr[t])
            d_iso = day_lut[d_idx]
            f_disp = _fmt_fleet(g, d_iso)
            mc_lbl = WD.MODULE_CLASSES[int(mc_arr[t])]
            wid = wo_ids[t]
            r_pos = len(wo_clean)
            wo_by_fleet[g].append(r_pos)
            wo_clean.append([wid, f_disp, d_iso, str(t + 1), mc_lbl])

            if int(insp_arr[t]) == 1:
                ad_idx = min(core.S2_DAYS - 1, d_idx + (1 if next_day_draw[t] < 0.16 else 0))
                ad_iso = day_lut[ad_idx]
                out_lbl = "REJECT" if int(y_arr[t]) == 1 else "PASS"
                audit_raw.append((ad_iso, g, wid, _fmt_fleet(g, ad_iso), out_lbl, bays[int(bay_draw[t])]))

    wo_all = list(wo_clean)
    for g in FLEETS:
        idxs = wo_by_fleet[g]
        n_dup = int(round(wo_dup_rates[g] * len(idxs)))
        for p in rng_p.choice(idxs, size=n_dup, replace=False):
            wo_all.append(list(wo_clean[int(p)]))
    wo_all.sort(key=lambda r: (r[2], r[1], int(r[3]), r[0]))
    _write_csv(
        os.path.join(target_dir, F["work_orders"]),
        ["work_order_id", "fleet_code", "shop_date", "lot_seq", "module_class"],
        wo_all,
    )

    audit_raw.sort(key=lambda r: (r[0], r[2]))
    a_ids = _nonconst_ids("BAUD-", len(audit_raw), rng_p, start=54000, width=6)
    audit_clean = []
    audit_by_fleet = {g: [] for g in FLEETS}
    for pos, rec in enumerate(audit_raw):
        ad_iso, g, wid, f_disp, out_lbl, bay = rec
        audit_by_fleet[g].append(pos)
        audit_clean.append([a_ids[pos], wid, f_disp, ad_iso, out_lbl, bay])

    audit_all = list(audit_clean)
    for g in FLEETS:
        idxs = audit_by_fleet[g]
        n_dup = int(round(aud_dup_rates[g] * len(idxs)))
        for p in rng_p.choice(idxs, size=n_dup, replace=False):
            audit_all.append(list(audit_clean[int(p)]))
    audit_all.sort(key=lambda r: (r[3], r[0]))
    _write_csv(
        os.path.join(target_dir, F["audit_results"]),
        ["audit_id", "work_order_id", "fleet_code", "audit_date", "audit_outcome", "borescope_bay"],
        audit_all,
    )


def write_step3_files(target_dir, s3_sim):
    rng_p = np.random.default_rng(WD.SEED + 303)
    fleets_d = s3_sim["fleets"]

    hold_rates = {
        "TOR-01": 0.066, "MXP-02": 0.083, "VCE-03": 0.072, "BLQ-04": 0.091,
        "GOA-05": 0.063, "VRN-06": 0.078, "TRS-07": 0.086,
    }
    ledger_events = []

    for g in FLEETS:
        d = fleets_d[g]
        n = len(d["year"])
        ep_ids = _nonconst_ids(f"AOG-{g[:3]}-", n, rng_p, start=22400, width=6)
        onset_days = d["onset_day"]
        t_cont = d["t_cont"]
        ex = d["exit"]
        cyc = d["engine_cycles"]
        tmp = d["ambient_temp_c"]
        iyr = d["install_year"]
        hold_u = rng_p.random(n)
        hold_frac = rng_p.uniform(0.25, 0.72, size=n)

        for i in range(n):
            ep_id = ep_ids[i]
            od_int = int(math.floor(float(onset_days[i])))
            onset_dt = START + dt.timedelta(days=od_int)
            onset_iso = onset_dt.isoformat()
            dur = float(t_cont[i])
            ex_i = int(ex[i])
            if ex_i == 3:
                res_dt = FREEZE_DT
                rec_status = "OPEN_AT_FREEZE"
                out_s = "OPEN_AT_FREEZE"
            else:
                res_dt = min(FREEZE_DT, onset_dt + dt.timedelta(days=int(round(dur))))
                if res_dt < onset_dt:
                    res_dt = onset_dt
                rec_status = "TERMINAL_EXIT"
                out_s = WD.EXIT_OUTCOMES[ex_i]
            res_iso = res_dt.isoformat()

            cyc_s = f"{float(cyc[i]):.2f}"
            tmp_s = f"{float(tmp[i]):.2f}"
            iyr_s = str(int(iyr[i]))

            # Canonical latest status record (TERMINAL_EXIT or OPEN_AT_FREEZE)
            ledger_events.append((
                res_iso, ep_id, _fmt_fleet(g, res_iso), onset_iso, res_iso,
                f"{dur:.1f}", cyc_s, tmp_s, iyr_s, rec_status, out_s,
            ))

            # Realistic interim AOG_INSPECTION_HOLD log update ahead of terminal/freeze status
            if dur >= 4.0 and hold_u[i] < hold_rates[g]:
                h_dur = round(max(1.0, min(dur - 1.0, dur * float(hold_frac[i]))), 1)
                h_dt = onset_dt + dt.timedelta(days=int(round(h_dur)))
                if h_dt >= res_dt:
                    h_dt = res_dt - dt.timedelta(days=1)
                if onset_dt < h_dt <= FREEZE_DT:
                    h_iso = h_dt.isoformat()
                    ledger_events.append((
                        h_iso, ep_id, _fmt_fleet(g, h_iso), onset_iso, h_iso,
                        f"{h_dur:.1f}", cyc_s, tmp_s, iyr_s, "AOG_INSPECTION_HOLD", "IN_PROGRESS",
                    ))

    ledger_events.sort(key=lambda r: (r[0], r[1], 0 if r[9] == "AOG_INSPECTION_HOLD" else 1))
    rec_ids = _nonconst_ids("AOGEVT-", len(ledger_events), rng_p, start=73000, width=6)
    rows = [
        [rec_ids[i], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10]]
        for i, r in enumerate(ledger_events)
    ]
    _write_csv(
        os.path.join(target_dir, F["aog_ledger"]),
        [
            "record_id", "episode_id", "fleet_code", "onset_date", "status_date",
            "duration_days", "engine_cycles", "egt_margin_c", "install_year",
            "record_status", "exit_outcome",
        ],
        rows,
    )


def write_operating_plan_xlsx(target_dir):
    wb = openpyxl.Workbook()
    headers = [
        "fleet_code", "fleet_name", "region", "plan_status", "active_insured_engines",
        "share_standard_cruise", "share_high_thermal_cycle",
        "share_lp_compressor_std", "share_hp_turbine_hot",
        "statutory_work_orders_per_engine_yr", "statutory_aog_events_per_engine_yr",
    ]

    # Sheet 1: APPROVED_2027
    ws_app = wb.active
    ws_app.title = "APPROVED_2027"
    ws_app.append(headers)
    _style_header(ws_app, len(headers))
    for g in FLEETS:
        m = WD.FLEET_META[g]
        pc = core.S1_FLEETS[g]["plan_c"]
        w27 = float(core.S2_FLEETS[g]["w_2027"])
        ws_app.append([
            g, m["name"], m["region"], "APPROVED_2027", int(m["engines_2027"]),
            round(float(pc[0]), 4), round(float(pc[1]), 4),
            round(1.0 - w27, 4), round(w27, 4),
            20, 0.40,
        ])

    # Sheet 2: DRAFT_2026 (superseded preliminary Oct 2026 working plan)
    ws_dr = wb.create_sheet("DRAFT_2026")
    ws_dr.append(headers)
    _style_header(ws_dr, len(headers))
    draft_c_shifts = {
        "TOR-01": [0.22, 0.78],
        "MXP-02": [0.50, 0.50],
        "VCE-03": [0.30, 0.70],
        "BLQ-04": [0.76, 0.24],
        "GOA-05": [0.26, 0.74],
        "VRN-06": [0.28, 0.72],
        "TRS-07": [0.72, 0.28],
    }
    draft_w_shifts = {
        "TOR-01": 0.37, "MXP-02": 0.44, "VCE-03": 0.40, "BLQ-04": 0.46,
        "GOA-05": 0.49, "VRN-06": 0.32, "TRS-07": 0.51,
    }
    for g in FLEETS:
        m = WD.FLEET_META[g]
        pc = draft_c_shifts[g]
        wd = draft_w_shifts[g]
        ws_dr.append([
            g, m["name"], m["region"], "DRAFT_2026", int(m["engines_draft"]),
            round(float(pc[0]), 4), round(float(pc[1]), 4),
            round(1.0 - wd, 4), round(wd, 4),
            20, 0.40,
        ])

    widths = [12, 17, 20, 16, 22, 22, 24, 24, 22, 32, 32]
    for ws in (ws_app, ws_dr):
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        for row in ws.iter_rows(min_row=2, max_row=8):
            row[4].number_format = "#,##0"
            for ci in range(5, 9):
                row[ci].number_format = "0.00"
            row[9].number_format = "#,##0"
            row[10].number_format = "0.00"
    wb.save(os.path.join(target_dir, F["plan_xlsx"]))


def write_distractors(target_dir):
    rng_d = np.random.default_rng(WD.SEED + 707)

    # 1. jet_fuel_and_lubricant_index_2024_2026.csv (3,024 rows)
    suppliers = ["Padania AvioFuel S.r.l.", "Tirreno Lubrificanti S.p.A.", "AlpeAero Petrochimica S.r.l."]
    grades = ["JET_A1_BULK", "JET_A1_LOW_SULFUR", "TURBINE_OIL_STD", "TURBINE_OIL_HTS"]
    base_px = {"JET_A1_BULK": 825.0, "JET_A1_LOW_SULFUR": 872.0, "TURBINE_OIL_STD": 4180.0, "TURBINE_OIL_HTS": 4960.0}
    fleet_diff = {"TOR-01": 14.0, "MXP-02": 0.0, "VCE-03": 11.5, "BLQ-04": 9.0, "GOA-05": 6.5, "VRN-06": 12.0, "TRS-07": 18.5}

    fuel_rows = []
    for yr in (2024, 2025, 2026):
        yr_trend = (yr - 2024) * 29.0
        for mo in range(1, 13):
            ym = f"{yr:04d}-{mo:02d}"
            season = 22.0 * math.sin(2.0 * math.pi * (mo - 5) / 12.0)
            for g in FLEETS:
                for s_i, sup in enumerate(suppliers):
                    s_prem = [-15.0, 6.0, 17.5][s_i]
                    for gr in grades:
                        scale = 1.0 if "JET" in gr else 2.2
                        px = base_px[gr] + scale * (yr_trend + season + s_prem) + fleet_diff[g] + float(rng_d.normal(0.0, 19.0 * scale))
                        visc = (1.42 if "JET" in gr else (5.12 if "STD" in gr else 5.38)) + float(rng_d.normal(0.0, 0.08))
                        vol = float(rng_d.lognormal(math.log(620.0 if "JET" in gr else 18.0), 0.31))
                        fuel_rows.append([
                            ym, g, sup, gr,
                            f"{px:.2f}", f"{max(0.8, visc):.3f}", f"{vol:.1f}",
                        ])
    _write_csv(
        os.path.join(target_dir, F["dist_fuel"]),
        [
            "year_month", "fleet_code", "fuel_vendor", "product_grade",
            "delivered_eur_per_mt", "kinematic_viscosity_cst", "volume_mt",
        ],
        fuel_rows,
    )

    # 2. regional_airfield_weather_2024_2026.csv (7,672 rows = 7 hubs x 1,096 days)
    wx_rows = []
    hub_wind = {"TOR-01": 4.9, "MXP-02": 5.3, "VCE-03": 7.6, "BLQ-04": 5.8, "GOA-05": 8.9, "VRN-06": 5.1, "TRS-07": 9.4}
    for d_idx in range(core.S2_DAYS):
        d_iso = WD.day_to_iso(d_idx)
        doy = d_idx % 365
        summer = -math.cos(2.0 * math.pi * (doy - 15) / 365.0)
        syn_w = float(rng_d.normal(0.0, 1.5))
        syn_p = float(rng_d.normal(0.0, 5.8))
        for g in FLEETS:
            icao = WD.FLEET_META[g]["hub_icao"]
            wind = max(0.5, hub_wind[g] - 1.3 * summer + syn_w + float(rng_d.normal(0.0, 1.2)))
            xwind = max(0.2, wind * float(rng_d.uniform(0.32, 0.88)))
            rh = float(np.clip(73.0 - 11.5 * summer + float(rng_d.normal(0.0, 7.8)), 22.0, 99.0))
            pres = 1015.6 + 2.6 * summer + syn_p + float(rng_d.normal(0.0, 1.7))
            wx_rows.append([
                d_iso, icao, g,
                f"{wind:.2f}", f"{xwind:.2f}", f"{rh:.1f}", f"{pres:.1f}",
            ])
    _write_csv(
        os.path.join(target_dir, F["dist_weather"]),
        [
            "obs_date", "hub_icao", "fleet_code",
            "mean_wind_kt", "max_crosswind_kt", "rel_humidity_pct", "qnh_pressure_hpa",
        ],
        wx_rows,
    )

    # 3. spare_engine_transport_tariffs_2024_2026.xlsx (distractor workbook)
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Air_Ride_Haulage_Rates"
    h1 = ["tariff_year", "stand_class", "max_payload_kg", "linehaul_eur_per_km", "escort_fee_eur", "diesel_surcharge_pct"]
    ws1.append(h1)
    _style_header(ws1, len(h1))
    classes = [
        ("Regional Turboprop Cradle", 1850, 4.85, 620.0),
        ("Narrowbody Fan Stand", 3400, 6.40, 940.0),
        ("Industrial Core Transport Frame", 4900, 8.15, 1380.0),
    ]
    for yr, infl, ds in ((2024, 1.00, 9.4), (2025, 1.042, 10.1), (2026, 1.086, 10.8)):
        for cname, pay, kmr, esc in classes:
            ws1.append([yr, cname, pay, round(kmr * infl, 2), round(esc * infl, 2), ds])
    for i, w in enumerate([13, 32, 16, 20, 16, 20], 1):
        ws1.column_dimensions[get_column_letter(i)].width = w

    ws2 = wb.create_sheet("Hub_Handling_and_Customs")
    h2 = ["hub_icao", "city", "crane_lift_eur", "bonded_storage_day_eur", "customs_clearance_hrs"]
    ws2.append(h2)
    _style_header(ws2, len(h2))
    hubs = [
        ("LIMF", "Torino", 1240.0, 290.0, 4.5),
        ("LIMC", "Milano-Malpensa", 1490.0, 365.0, 5.0),
        ("LIPZ", "Venezia", 1310.0, 315.0, 5.5),
        ("LIPE", "Bologna", 1185.0, 280.0, 4.0),
        ("LIMJ", "Genova", 1295.0, 305.0, 6.0),
        ("LIPX", "Verona", 1160.0, 270.0, 4.5),
        ("LIPQ", "Trieste", 1215.0, 285.0, 5.0),
    ]
    for row in hubs:
        ws2.append(list(row))
    for i, w in enumerate([12, 18, 16, 24, 22], 1):
        ws2.column_dimensions[get_column_letter(i)].width = w

    wb.save(os.path.join(target_dir, F["dist_haulage"]))


def write_all(target_dir):
    s1_sim = core.simulate_step1(WD.SEED + 1)
    s2_sim = core.simulate_step2(WD.SEED + 2)
    s3_sim = core.simulate_step3(WD.SEED + 3)

    write_crosswalk(target_dir)
    write_step1_files(target_dir, s1_sim)
    write_step2_files(target_dir, s2_sim)
    write_step3_files(target_dir, s3_sim)
    write_operating_plan_xlsx(target_dir)
    write_distractors(target_dir)
