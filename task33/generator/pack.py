#!/usr/bin/env python3
"""task33/generator/pack.py: Deterministic Swiss alpine hydro-chemical monitoring pack builder.

Calls core.world(3306) without modifying any parameter, equation, threshold, or seed, and writes
all 17 CSV/XLSX data files (15 core monitoring/permit files + 2 unlabelled Swiss alpine distractors)
under task33/target/ (or --out dir). All three 2027 permit workbooks pass through
postprocess.normalize_ooxml(..., excel=True, company=WD.ORG_NAME).

Strict guarantees:
  - NO gate_mode column in hydropower_flushing_log_2022_2026.csv
  - NO limb or protocol column in lab_ic_reference_splits_2022_2026.csv
  - NO pre-computed Q_4h or Q_turb in powerhouse_dispatch_4h_2022_2026.csv (electrical gen_mw only)
  - Full 6-decimal precision on continuous telemetry so reader.py -> results.py matches core.py
  - Authentic Layer 1 mess: pre-2024 Swiss DD.MM.YYYY dates & legacy cantonal station codes,
    exact duplicate SCADA midnight batch rows (zero payload conflict), superseded DRAFT_2026
    tabs beside APPROVED_2027, non-constant structured ID steps, non-alphabetical entity registers.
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
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402

F = WD.FILES
# Non-alphabetical cantonal order for reference registers (realism sweep)
CANTONAL_ORDER = ["ALP-REU", "ALP-ALB", "ALP-KLO", "ALP-ENG", "ALP-BIN", "ALP-SIM", "ALP-MAG"]


def _fmt_date(d, legacy_fmt):
    return d.strftime("%d.%m.%Y") if legacy_fmt else d.strftime("%Y-%m-%d")


def _fmt_ts(d, hour, legacy_fmt):
    if legacy_fmt:
        return f"{d.strftime('%d.%m.%Y')} {hour:02d}:00"
    return f"{d.strftime('%Y-%m-%d')} {hour:02d}:00:00"


def _code_for(st, legacy_code):
    return WD.STATION_META[st]["legacy_code"] if legacy_code else st


def _write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def _style_sheet(ws, headers, rows, widths, num_fmts=None, start_row=1):
    num_fmts = num_fmts or {}
    navy = PatternFill("solid", fgColor="1B365D")
    zebra = PatternFill("solid", fgColor="F5F8FB")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    for ci, h in enumerate(headers, start=1):
        c = ws.cell(start_row, ci, h)
        c.font = f_hdr
        c.fill = navy
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = bdr
    ws.row_dimensions[start_row].height = 24

    for idx, row in enumerate(rows):
        ri = start_row + 1 + idx
        fill = zebra if idx % 2 == 1 else None
        for ci, val in enumerate(row, start=1):
            c = ws.cell(ri, ci, val)
            c.font = f_body
            if fill:
                c.fill = fill
            c.border = bdr
            if ci in num_fmts:
                c.number_format = num_fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    for ci, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w
    ws.freeze_panes = f"A{start_row + 1}"


def _add_cover_sheet(wb, doc_code, title_line, approval_note, owner_key, reviewer_key):
    ws = wb.active
    ws.title = "Cover_Notice"
    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_lbl = Font(name="Calibri", size=10, bold=True, color="1B365D")
    f_val = Font(name="Calibri", size=10, color="111827")
    ws["A1"] = title_line
    ws["A1"].font = f_title
    rows = [
        ("Document Reference", doc_code),
        ("Issuing Body", WD.ORG_NAME),
        ("Statutory Filing Authority", WD.INSPECTORATE_NAME),
        ("Governing Standard", WD.STANDARD_CODE),
        ("Effective Permit Tab", "APPROVED_2027 (signed 18 December 2026)"),
        ("Superseded Tab", "DRAFT_2026 (working schedule dated 14 September 2026, retained for audit trail only)"),
        ("Prepared By", f"{WD.PERSONAS[owner_key][0]}, {WD.PERSONAS[owner_key][1]}"),
        ("Reviewed By", f"{WD.PERSONAS[reviewer_key][0]}, {WD.PERSONAS[reviewer_key][1]}"),
        ("Filing Basis", approval_note),
    ]
    for r_idx, (k, v) in enumerate(rows, start=3):
        c1 = ws.cell(r_idx, 1, k)
        c2 = ws.cell(r_idx, 2, v)
        c1.font = f_lbl
        c2.font = f_val
        c2.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 88


def _write_crosswalk_and_registers(out_dir):
    # 1. station_code_crosswalk.csv
    rows = []
    for st in CANTONAL_ORDER:
        m = WD.STATION_META[st]
        rows.append([
            st, m["name"], m["canton_code"], m["canton_name"],
            m["legacy_code"], m["scada_hub_id"], m["elevation_m"], f"{m['catchment_area_km2']:.1f}",
        ])
    _write_csv(
        os.path.join(out_dir, F["crosswalk_csv"]),
        ["station_id", "station_name", "canton_code", "canton_name",
         "legacy_cantonal_code", "scada_hub_id", "elevation_m", "catchment_area_km2"],
        rows,
    )

    # 2. reservoir_catchment_map.csv
    res_rows = []
    for st in CANTONAL_ORDER:
        m = WD.STATION_META[st]
        for rid, rname, vol, elev, holder in m["reservoirs"]:
            res_rows.append([rid, st, rname, m["canton_code"], f"{vol:.1f}", elev, holder])
    _write_csv(
        os.path.join(out_dir, F["reservoir_csv"]),
        ["reservoir_id", "station_id", "reservoir_name", "canton_code",
         "storage_mcm", "crest_elev_m", "concession_holder"],
        res_rows,
    )

    # 3. subsonde_hydro_weights.csv
    w_rows = []
    comm_years = [2019, 2019, 2020, 2020, 2021, 2021]
    for st in CANTONAL_ORDER:
        i = WD.STATIONS.index(st)
        sondes = WD.STATION_META[st]["sondes"]
        for k in range(6):
            w_rows.append([
                st, f"S{k + 1}", sondes[k],
                f"{core.S2_WEIGHTS[i, k]:.4f}", f"{core.S2_SONDE_RATIO[i, k]:.4f}",
                comm_years[k] + (i % 2),
            ])
    _write_csv(
        os.path.join(out_dir, F["weights_csv"]),
        ["station_id", "sonde_id", "tributary_reach", "flow_weight",
         "relative_conc_ratio", "commissioned_year"],
        w_rows,
    )

    # 4. powerhouse_catchment_register.csv
    ph_rows = []
    for st in CANTONAL_ORDER:
        i = WD.STATIONS.index(st)
        for p_idx, (ph_id, pname, ttype, mw_cap, op_name) in enumerate(WD.STATION_META[st]["powerhouses"]):
            ph_rows.append([
                ph_id, st, pname, ttype,
                f"{core.S3_PH_HEAD[i, p_idx]:.1f}", f"{core.S3_PH_ETA[i, p_idx]:.4f}",
                f"{mw_cap:.1f}", op_name,
            ])
    _write_csv(
        os.path.join(out_dir, F["powerhouse_csv"]),
        ["powerhouse_id", "station_id", "plant_name", "turbine_type",
         "rated_head_m", "rated_efficiency", "installed_mw", "operator_name"],
        ph_rows,
    )


def _write_stream1_files(out_dir, W, prng, hist_dates):
    s1 = W["s1"]
    Q = s1["Q"]
    exc = s1["exc_hrs"]
    flushes = s1["flushes"]

    # 5. turbidity_daily_2022_2026.csv
    t_rows = []
    tid = 10412
    dup_count = 0
    for i, st in enumerate(WD.STATIONS):
        for t, d in enumerate(hist_dates):
            tid += int(prng.integers(2, 11))
            leg = d.year < 2024
            eh = float(exc[i, t])
            mean_ntu = max(2.1, 11.4 + 4.35 * eh + float(prng.normal(0.0, 2.4)))
            status = "CALIB_CHK" if prng.random() < 0.014 else "OK"
            row = [
                f"TRB-{tid:06d}", _code_for(st, leg), _fmt_date(d, leg),
                f"{eh:.6f}", f"{mean_ntu:.2f}", status,
            ]
            t_rows.append(row)
            if prng.random() < 0.012:
                t_rows.append(list(row))
                dup_count += 1
    _write_csv(
        os.path.join(out_dir, F["turbidity_csv"]),
        ["record_id", "station_code", "obs_date", "turbidity_exc_hours",
         "mean_ntu_daily", "sensor_status"],
        t_rows,
    )

    # 6. alpine_hydrology_daily_2022_2026.csv
    h_rows = []
    hid = 21805
    doy_arr = np.tile(np.arange(WD.DAYS_PER_YEAR), WD.N_YEARS_HIST)
    for i, st in enumerate(WD.STATIONS):
        temp_ar = 0.0
        for t, d in enumerate(hist_dates):
            hid += int(prng.integers(3, 12))
            leg = d.year < 2024
            temp_ar = 0.72 * temp_ar + float(prng.normal(0.0, 0.45))
            w_temp = float(np.clip(5.6 + 4.1 * math.sin(2.0 * math.pi * (doy_arr[t] - 110.0) / 365.0) + temp_ar, 0.6, 15.8))
            g_qual = "VERIFIED" if prng.random() > 0.018 else "PROVISIONAL"
            row = [
                f"HYD-{hid:06d}", _code_for(st, leg), _fmt_date(d, leg),
                f"{float(Q[i, t]):.6f}", f"{w_temp:.2f}", g_qual,
            ]
            h_rows.append(row)
            if prng.random() < 0.011:
                h_rows.append(list(row))
    _write_csv(
        os.path.join(out_dir, F["hydrology_csv"]),
        ["hydro_rec_id", "station_code", "obs_date", "discharge_m3s",
         "water_temperature_c", "gauge_quality"],
        h_rows,
    )

    # 7. hydropower_flushing_log_2022_2026.csv (STRICTLY NO gate_mode column!)
    fl_rows = []
    fid = 3104
    op_map = {st: WD.STATION_META[st]["reservoirs"][0][4] for st in WD.STATIONS}
    for fl in sorted(flushes, key=lambda x: (x["start_day"], x["station"])):
        fid += int(prng.integers(3, 14))
        st = fl["station"]
        d0 = hist_dates[fl["start_day"]]
        d1 = hist_dates[fl["start_day"] + fl["dur"] - 1]
        leg = d0.year < 2024
        gate_h = float(np.clip(prng.normal(41.5, 4.2), 32.0, 47.6))
        row = [
            f"FLC-{d0.year}-{fid:04d}", fl["reservoir_id"], _code_for(st, leg),
            _fmt_date(d0, leg), _fmt_date(d1, leg), f"{gate_h:.1f}",
            f"{float(fl['mass']):.4f}", f"{float(fl['q_flush']):.4f}", op_map[st],
        ]
        fl_rows.append(row)
        if prng.random() < 0.022:
            fl_rows.append(list(row))
    _write_csv(
        os.path.join(out_dir, F["flushing_csv"]),
        ["campaign_id", "reservoir_id", "station_code", "start_date", "end_date",
         "active_gate_hours", "sediment_mass_tonnes", "flush_outflow_m3s", "concession_holder"],
        fl_rows,
    )

    # 8. concession_flushing_plan_2027.xlsx (APPROVED_2027 + superseded DRAFT_2026)
    wb = openpyxl.Workbook()
    _add_cover_sheet(
        wb,
        "AHMI-CON-2027-01",
        "Cantonal Hydropower Reservoir Sediment-Flushing Concession Schedule (Calendar 2027)",
        "Approved calendar-2027 flushing campaigns, planned sediment volumes, and permitted flushing outflows per station.",
        "hydro_lead",
        "director",
    )
    ws_app = wb.create_sheet("APPROVED_2027")
    app_rows = []
    for st in CANTONAL_ORDER:
        res_ids = [r[0] for r in WD.STATION_META[st]["reservoirs"]]
        for c_idx, (d0, dur, mass, qf) in enumerate(s1["plan_2027"][st], start=1):
            sd = WD.doy_to_2027_date(d0)
            ed = WD.doy_to_2027_date(d0 + dur - 1)
            app_rows.append([
                "APPROVED_2027", "2026-12-18", st, res_ids[(c_idx - 1) % 2], c_idx,
                sd.isoformat(), ed.isoformat(), int(dur), round(float(mass), 1), round(float(qf), 2),
                f"CON-{WD.STATION_META[st]['canton_code']}-2027-{c_idx:02d}",
            ])
    _style_sheet(
        ws_app,
        ["permit_version", "approval_date", "station_id", "reservoir_id", "campaign_seq",
         "start_date", "end_date", "duration_days", "planned_sediment_tonnes",
         "permitted_outflow_m3s", "cantonal_permit_ref"],
        app_rows,
        [15, 13, 11, 14, 13, 12, 12, 13, 21, 20, 20],
        num_fmts={5: "0", 8: "0", 9: "#,##0.0", 10: "0.00"},
    )

    ws_dr = wb.create_sheet("DRAFT_2026")
    draft_qf = {
        "ALP-ALB": 42.0, "ALP-BIN": 28.0, "ALP-ENG": 28.5, "ALP-KLO": 13.5,
        "ALP-MAG": 29.0, "ALP-REU": 26.0, "ALP-SIM": 27.5,
    }
    draft_rows = []
    for st in CANTONAL_ORDER:
        res_ids = [r[0] for r in WD.STATION_META[st]["reservoirs"]]
        for c_idx, (d0, dur, mass, _qf) in enumerate(s1["plan_2027"][st][:4], start=1):
            sd = WD.doy_to_2027_date(d0)
            ed = WD.doy_to_2027_date(d0 + dur - 1)
            draft_rows.append([
                "DRAFT_2026", "2026-09-14", st, res_ids[(c_idx - 1) % 2], c_idx,
                sd.isoformat(), ed.isoformat(), int(dur), round(float(mass) * 0.92, 1), draft_qf[st],
                "SUPERSEDED_WORKING_DRAFT",
            ])
    _style_sheet(
        ws_dr,
        ["permit_version", "draft_date", "station_id", "reservoir_id", "campaign_seq",
         "start_date", "end_date", "duration_days", "planned_sediment_tonnes",
         "permitted_outflow_m3s", "status_code"],
        draft_rows,
        [15, 13, 11, 14, 13, 12, 12, 13, 21, 20, 24],
        num_fmts={5: "0", 8: "0", 9: "#,##0.0", 10: "0.00"},
    )

    out_xlsx = os.path.join(out_dir, F["flush_plan_xlsx"])
    wb.save(out_xlsx)
    c_dt, m_dt = WD.TARGET_STAMPS[F["flush_plan_xlsx"]]
    postprocess.normalize_ooxml(
        out_xlsx,
        creator=WD.PERSONAS["hydro_lead"][0],
        last_by=WD.PERSONAS["director"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="AHMI 2027 Hydropower Reservoir Flushing Concession Plan",
        excel=True,
        company=WD.ORG_NAME,
    )
    return {"turbidity_rows": len(t_rows), "flushing_rows": len(fl_rows), "hydrology_rows": len(h_rows)}


def _write_stream2_files(out_dir, W, prng, hist_dates):
    s2 = W["s2"]
    X = s2["X_served"]
    ok = s2["refresh_ok"]
    ft = s2["fail_tick"]
    lab_splits = s2["lab_splits"]
    n_blk = X.shape[1]
    hours_6h = [0, 6, 12, 18]

    # 9. nitrate_catchment_6h_2022_2026.csv (LARGE MESSY CSV #1: 51,100+ rows)
    n_rows = []
    nid = 40012
    for i, st in enumerate(WD.STATIONS):
        hub = WD.STATION_META[st]["scada_hub_id"]
        for tb in range(n_blk):
            nid += int(prng.integers(2, 9))
            d = hist_dates[tb // 4]
            hr = hours_6h[tb % 4]
            leg = d.year < 2024
            row = [
                f"NO3-{nid:07d}", _code_for(st, leg), _fmt_ts(d, hr, leg),
                f"{float(X[i, tb]):.6f}", hub,
            ]
            n_rows.append(row)
            if prng.random() < 0.012:
                n_rows.append(list(row))
    _write_csv(
        os.path.join(out_dir, F["nitrate_csv"]),
        ["obs_id", "station_code", "block_timestamp", "composite_no3_mg_l", "scada_concentrator_id"],
        n_rows,
    )

    # 10. subsonde_refresh_events_2022_2026.csv (REFRESH_FAIL onset & REFRESH_OK recovery events)
    ev_records = []
    for i, st in enumerate(WD.STATIONS):
        for k in range(6):
            sonde = f"S{k + 1}"
            chan = f"LoRa-CH{(i * 2 + k) % 8 + 1}"
            for tb in range(n_blk):
                if ft[i, k, tb]:
                    # Failure onset at tb
                    ev_records.append((tb, st, sonde, "REFRESH_FAIL", chan))
                    # Find exact recovery block where ok becomes True again
                    t_rec = tb + 1
                    while t_rec < n_blk and not ok[i, k, t_rec]:
                        t_rec += 1
                    if t_rec < n_blk:
                        ev_records.append((t_rec, st, sonde, "REFRESH_OK", chan))
    ev_records.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    ev_rows = []
    eid = 80511
    for tb, st, sonde, status, chan in ev_records:
        eid += int(prng.integers(3, 15))
        d = hist_dates[tb // 4]
        hr = hours_6h[tb % 4]
        leg = d.year < 2024
        row = [
            f"SRF-{eid:06d}", _code_for(st, leg), sonde,
            _fmt_ts(d, hr, leg), status, chan,
        ]
        ev_rows.append(row)
        if prng.random() < 0.013:
            ev_rows.append(list(row))
    _write_csv(
        os.path.join(out_dir, F["refresh_csv"]),
        ["event_id", "station_code", "sonde_id", "event_timestamp", "event_status", "radio_channel"],
        ev_rows,
    )

    # 11. lab_ic_reference_splits_2022_2026.csv (STRICTLY NO limb or protocol column!)
    lab_rows = []
    lid = 5109
    lab_ids = ["SAS-IC-ZH01", "SAS-IC-BE02", "SAS-IC-BS03"]
    for i, tb, lv in sorted(lab_splits, key=lambda x: (x[1], x[0])):
        lid += int(prng.integers(2, 13))
        st = WD.STATIONS[i]
        d = hist_dates[tb // 4]
        hr = hours_6h[tb % 4]
        leg = d.year < 2024
        lab_rows.append([
            f"IC-{d.year}-{lid:05d}", _code_for(st, leg), _fmt_ts(d, hr, leg),
            f"{float(lv):.6f}", "ISO-10304-1", lab_ids[i % len(lab_ids)],
        ])
    _write_csv(
        os.path.join(out_dir, F["lab_csv"]),
        ["lab_sample_id", "station_code", "sample_timestamp", "lab_no3_n_mg_l",
         "ic_method_code", "accred_lab_id"],
        lab_rows,
    )

    # 12. nitrate_basin_plan_2027.xlsx (APPROVED_2027 + superseded DRAFT_2026)
    wb = openpyxl.Workbook()
    _add_cover_sheet(
        wb,
        "AHMI-NIT-2027-02",
        "Cantonal Agricultural Catchment Nitrogen Load Index Schedule (Calendar 2027)",
        "Approved calendar-2027 catchment dissolved-nitrate load indices relative to the 2022-2026 baseline archive.",
        "chem_lead",
        "stats_head",
    )
    ws_app = wb.create_sheet("APPROVED_2027")
    app_rows = []
    for st in CANTONAL_ORDER:
        i = WD.STATIONS.index(st)
        app_rows.append([
            "APPROVED_2027", "2026-12-18", st, WD.STATION_META[st]["canton_code"],
            round(float(core.S2_LOAD_2027[i]), 4), WD.NO3_LIMIT,
            f"AGR-{WD.STATION_META[st]['canton_code']}-2027",
        ])
    _style_sheet(
        ws_app,
        ["permit_version", "approval_date", "station_id", "canton_code",
         "n_load_index_2027", "statutory_limit_mg_l", "cantonal_agri_order_ref"],
        app_rows,
        [15, 13, 11, 12, 18, 19, 22],
        num_fmts={5: "0.0000", 6: "0.0"},
    )

    ws_dr = wb.create_sheet("DRAFT_2026")
    draft_load = {
        "ALP-ALB": 1.00, "ALP-BIN": 0.96, "ALP-ENG": 1.00, "ALP-KLO": 1.04,
        "ALP-MAG": 1.06, "ALP-REU": 1.00, "ALP-SIM": 1.02,
    }
    dr_rows = []
    for st in CANTONAL_ORDER:
        dr_rows.append([
            "DRAFT_2026", "2026-09-14", st, WD.STATION_META[st]["canton_code"],
            draft_load[st], WD.NO3_LIMIT, "SUPERSEDED_WORKING_DRAFT",
        ])
    _style_sheet(
        ws_dr,
        ["permit_version", "draft_date", "station_id", "canton_code",
         "n_load_index_2027", "statutory_limit_mg_l", "status_code"],
        dr_rows,
        [15, 13, 11, 12, 18, 19, 24],
        num_fmts={5: "0.0000", 6: "0.0"},
    )

    out_xlsx = os.path.join(out_dir, F["nitrate_plan_xlsx"])
    wb.save(out_xlsx)
    c_dt, m_dt = WD.TARGET_STAMPS[F["nitrate_plan_xlsx"]]
    postprocess.normalize_ooxml(
        out_xlsx,
        creator=WD.PERSONAS["chem_lead"][0],
        last_by=WD.PERSONAS["stats_head"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="AHMI 2027 Catchment Nitrate Basin Load Plan",
        excel=True,
        company=WD.ORG_NAME,
    )
    return {"nitrate_rows": len(n_rows), "refresh_rows": len(ev_rows), "lab_rows": len(lab_rows)}


def _write_stream3_files(out_dir, W, prng, w_dates, w_seasons, w_perm):
    s3 = W["s3"]
    Q_dm = s3["Q_daily_mean"]
    salt = s3["salt_kg"]
    c_dm = s3["cond_daily_mean"]
    c_eh = s3["cond_exc_hrs"]
    gen_mw = s3["gen_mw"]
    hours_4h = [0, 4, 8, 12, 16, 20]

    # 13. conductivity_daily_2022_2026.csv (6,300 unique rows + ~80 exact duplicates)
    c_rows = []
    cid = 60215
    for i, st in enumerate(WD.STATIONS):
        for j, (d, seas) in enumerate(zip(w_dates, w_seasons)):
            core_d = int(w_perm[j])
            cid += int(prng.integers(2, 11))
            leg = d.year < 2024
            row = [
                f"CND-{cid:06d}", _code_for(st, leg), seas, _fmt_date(d, leg),
                f"{float(Q_dm[i, core_d]):.6f}", f"{float(salt[i, core_d]):.6f}",
                f"{float(c_dm[i, core_d]):.6f}", f"{float(c_eh[i, core_d]):.1f}",
            ]
            c_rows.append(row)
            if prng.random() < 0.012:
                c_rows.append(list(row))
    _write_csv(
        os.path.join(out_dir, F["cond_csv"]),
        ["cond_rec_id", "station_code", "winter_season", "obs_date",
         "q_daily_mean_m3s", "road_salt_load_kg", "cond_daily_mean_us_cm", "cond_exc_hours"],
        c_rows,
    )

    # 14. powerhouse_dispatch_4h_2022_2026.csv (LARGE MESSY CSV #2: 75,600+ rows; electrical gen_mw ONLY!)
    p_rows = []
    pid = 100401
    for i, st in enumerate(WD.STATIONS):
        ph_ids = [ph[0] for ph in WD.STATION_META[st]["powerhouses"]]
        for j, (d, seas) in enumerate(zip(w_dates, w_seasons)):
            core_d = int(w_perm[j])
            leg = d.year < 2024
            sc = _code_for(st, leg)
            for p_idx in range(2):
                ph_id = ph_ids[p_idx]
                for b_idx, hr in enumerate(hours_4h):
                    pid += int(prng.integers(2, 8))
                    row = [
                        f"DSP-{pid:07d}", ph_id, sc, seas,
                        _fmt_ts(d, hr, leg), f"{float(gen_mw[i, p_idx, core_d, b_idx]):.6f}",
                    ]
                    p_rows.append(row)
                    if prng.random() < 0.012:
                        p_rows.append(list(row))
    _write_csv(
        os.path.join(out_dir, F["dispatch_csv"]),
        ["dispatch_id", "powerhouse_id", "station_code", "winter_season",
         "block_start_ts", "gen_mw"],
        p_rows,
    )

    # 15. gschg_hydropeaking_plan_2027.xlsx (APPROVED_2027 + superseded DRAFT_2026)
    wb = openpyxl.Workbook()
    _add_cover_sheet(
        wb,
        "AHMI-GSC-2027-03",
        "Federal Water Protection Act Art. 39a GSchG Winter Hydropeaking Operating Permits (Calendar 2027)",
        "Approved calendar-2027 weekday and weekend 4-hour turbine operating profiles per alpine catchment "
        "(sunk flow ratio is the off-peak fraction of daily mean turbine discharge, conserving daily natural baseflow).",
        "grid_eng",
        "hydro_lead",
    )
    ws_app = wb.create_sheet("APPROVED_2027")
    app_rows = []
    for st in CANTONAL_ORDER:
        i = WD.STATIONS.index(st)
        ns = int(core.S3_NSUNK_2027[i])
        idx_str = "0,1,5" if ns == 3 else "0,5"
        app_rows.append([
            "APPROVED_2027", "2026-12-18", st, WD.STATION_META[st]["canton_code"],
            round(float(core.S3_SUNK_2027[i]), 4), ns, idx_str,
            0.8800, 2, "0,5", WD.COND_LIMIT,
            f"GSCHG-39A-{WD.STATION_META[st]['canton_code']}-2027",
        ])
    _style_sheet(
        ws_app,
        ["permit_version", "approval_date", "station_id", "canton_code",
         "weekday_sunk_flow_ratio", "weekday_sunk_blocks_4h", "weekday_sunk_block_indices",
         "weekend_sunk_flow_ratio", "weekend_sunk_blocks_4h", "weekend_sunk_block_indices",
         "statutory_limit_us_cm", "gschg_art39a_order_ref"],
        app_rows,
        [15, 13, 11, 12, 22, 21, 24, 22, 21, 24, 19, 24],
        num_fmts={5: "0.0000", 6: "0", 8: "0.0000", 9: "0", 11: "0.0"},
    )

    ws_dr = wb.create_sheet("DRAFT_2026")
    dr_rows = []
    for st in CANTONAL_ORDER:
        i = WD.STATIONS.index(st)
        ns_h = int(core.S3_NSUNK_HIST[i])
        idx_h = "0,1,5" if ns_h == 3 else "0,5"
        dr_rows.append([
            "DRAFT_2026", "2026-09-14", st, WD.STATION_META[st]["canton_code"],
            round(float(core.S3_SUNK_HIST[i]), 4), ns_h, idx_h,
            0.8800, 2, "0,5", WD.COND_LIMIT, "SUPERSEDED_WORKING_DRAFT",
        ])
    _style_sheet(
        ws_dr,
        ["permit_version", "draft_date", "station_id", "canton_code",
         "weekday_sunk_flow_ratio", "weekday_sunk_blocks_4h", "weekday_sunk_block_indices",
         "weekend_sunk_flow_ratio", "weekend_sunk_blocks_4h", "weekend_sunk_block_indices",
         "statutory_limit_us_cm", "status_code"],
        dr_rows,
        [15, 13, 11, 12, 22, 21, 24, 22, 21, 24, 19, 24],
        num_fmts={5: "0.0000", 6: "0", 8: "0.0000", 9: "0", 11: "0.0"},
    )

    out_xlsx = os.path.join(out_dir, F["peaking_plan_xlsx"])
    wb.save(out_xlsx)
    c_dt, m_dt = WD.TARGET_STAMPS[F["peaking_plan_xlsx"]]
    postprocess.normalize_ooxml(
        out_xlsx,
        creator=WD.PERSONAS["grid_eng"][0],
        last_by=WD.PERSONAS["hydro_lead"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="AHMI 2027 Art. 39a GSchG Winter Hydropeaking Operating Plan",
        excel=True,
        company=WD.ORG_NAME,
    )
    return {"cond_rows": len(c_rows), "dispatch_rows": len(p_rows)}


def _write_distractors(out_dir, prng):
    # 16. alpine_groundwater_temperature_2022_2026.csv (non-uniform piezometer counts per canton)
    gw_counts = {"ALP-REU": 4, "ALP-ALB": 5, "ALP-KLO": 3, "ALP-ENG": 4, "ALP-BIN": 5, "ALP-SIM": 3, "ALP-MAG": 6}
    gw_rows = []
    gid = 70112
    months = [(y, m) for y in range(2022, 2027) for m in range(1, 13)]
    for st in CANTONAL_ORDER:
        m_meta = WD.STATION_META[st]
        cc = m_meta["canton_code"]
        n_bh = gw_counts[st]
        for b_idx in range(1, n_bh + 1):
            bh_id = f"PZM-{cc}-{b_idx * 7 + 10:02d}"
            base_t = float(prng.uniform(5.2, 8.6))
            base_d = float(prng.uniform(4.8, 22.5))
            phase = float(prng.uniform(0.0, 1.2))
            for y, mo in months:
                gid += int(prng.integers(2, 11))
                obs_d = dt.date(y, mo, int(prng.integers(12, 25)))
                temp_c = base_t + 1.45 * math.sin(2.0 * math.pi * (mo - 5.0) / 12.0 + phase) + float(prng.normal(0.0, 0.28))
                wt_m = max(1.2, base_d - 1.15 * math.sin(2.0 * math.pi * (mo - 3.5) / 12.0) + float(prng.normal(0.0, 0.42)))
                gw_rows.append([
                    f"GWT-{gid:06d}", bh_id, st, cc, obs_d.isoformat(),
                    f"{temp_c:.2f}", f"{wt_m:.2f}", "PIEZO-PT100",
                ])
    _write_csv(
        os.path.join(out_dir, F["dist_gw_csv"]),
        ["borehole_obs_id", "piezometer_id", "nearest_station_id", "canton_code",
         "sample_date", "borehole_temperature_c", "water_table_depth_m", "probe_model"],
        gw_rows,
    )

    # 17. cantonal_lake_bathymetry_survey_2025.csv (non-uniform transect counts per alpine lake)
    lk_counts = {"ALP-REU": 63, "ALP-ALB": 52, "ALP-KLO": 71, "ALP-ENG": 48, "ALP-BIN": 55, "ALP-SIM": 59, "ALP-MAG": 64}
    lk_rows = []
    tid = 9104
    base_depths = {"ALP-REU": 42.0, "ALP-ALB": 18.5, "ALP-KLO": 49.0, "ALP-ENG": 14.8, "ALP-BIN": 29.4, "ALP-SIM": 21.6, "ALP-MAG": 58.2}
    for st in CANTONAL_ORDER:
        m_meta = WD.STATION_META[st]
        cc = m_meta["canton_code"]
        lk_name = m_meta["lake_name"]
        n_tr = lk_counts[st]
        survey_base = dt.date(2025, 7, 4) + dt.timedelta(days=int(prng.integers(0, 48)))
        for k in range(1, n_tr + 1):
            tid += int(prng.integers(3, 14))
            sd = survey_base + dt.timedelta(days=k // 18)
            depth_m = max(1.8, base_depths[st] * float(prng.uniform(0.22, 1.08)) + float(prng.normal(0.0, 1.4)))
            slope_deg = float(np.clip(abs(prng.normal(11.5, 5.2)), 0.8, 38.0))
            backscatter_db = float(prng.normal(-24.6, 3.8))
            lk_rows.append([
                f"BTH-2025-{tid:05d}", lk_name, cc, st, sd.isoformat(),
                f"TR-{k:03d}", f"{depth_m:.2f}", f"{slope_deg:.1f}", f"{backscatter_db:.1f}",
            ])
    _write_csv(
        os.path.join(out_dir, F["dist_lake_csv"]),
        ["transect_id", "lake_name", "canton_code", "catchment_station_id",
         "survey_date", "line_code", "mean_depth_m", "bed_slope_deg", "sonar_backscatter_db"],
        lk_rows,
    )
    return {"gw_rows": len(gw_rows), "lake_rows": len(lk_rows)}


def build_pack(out_dir=WD.TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    W = WD.load_core_world(WD.SEED)
    prng = np.random.default_rng(WD.SEED * 100 + 7)
    hist_dates = WD.hist_365_dates()
    w_dates, w_seasons, w_perm = WD.winter_dates_and_perm()

    _write_crosswalk_and_registers(out_dir)
    info = {}
    info.update(_write_stream1_files(out_dir, W, prng, hist_dates))
    info.update(_write_stream2_files(out_dir, W, prng, hist_dates))
    info.update(_write_stream3_files(out_dir, W, prng, w_dates, w_seasons, w_perm))
    info.update(_write_distractors(out_dir, prng))
    return info


if __name__ == "__main__":
    stats = build_pack()
    print("Pack CSV/XLSX built cleanly:", stats)
