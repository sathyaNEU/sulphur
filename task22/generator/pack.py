#!/usr/bin/env python3
"""Build all 15 CSV and XLSX files of the task22 v8 Caledonian Grid input pack directly from core.py."""

import csv
import datetime as dt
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


def _fmt_date(d, rng, uk_prob=0.0):
    if uk_prob > 0.0 and rng.random() < uk_prob:
        return d.strftime("%d/%m/%Y")
    return d.isoformat()


def _mess_key(val, rng, prob=0.015):
    if rng.random() < prob:
        r = rng.random()
        if r < 0.45:
            return f" {val} "
        if r < 0.80:
            return val.lower()
        return f"  {val.lower()} "
    return val


def _period_code_for_week(op_week, nw):
    if op_week == 53:
        return "P13_W53"
    for p_code, w0 in zip(WD.PERIODS, WD.PERIOD_W0):
        if w0 <= op_week < w0 + 4:
            return p_code
    mapping = [
        (1, 4, "P01_Apr"),
        (5, 8, "P02_May"),
        (9, 12, "P03_Jun"),
        (13, 16, "P04_Jul"),
        (17, 21, "P05_Aug"),
        (22, 26, "P06_Sep"),
        (27, 30, "P07_Oct"),
        (51, 52, "P13_Mar"),
    ]
    for lo, hi, lbl in mapping:
        if lo <= op_week <= hi:
            return lbl
    return "P13_Mar"


def _write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def _build_oil_inventory_xlsx(path, corr_meta, seed=WD.SEED):
    """Unlabelled distractor #1: Substation dielectric ester oil inventory, moisture tests, and supplier invoices."""
    rng = np.random.default_rng([seed, 901])
    wb = openpyxl.Workbook()

    # Palette: corporate slate navy and cool grey (non-default Office theme)
    hdr_fill = PatternFill("solid", fgColor="243B53")
    sub_fill = PatternFill("solid", fgColor="E6EDF5")
    zebra_fill = PatternFill("solid", fgColor="F7F9FC")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    title_font = Font(name="Calibri", size=12, bold=True, color="102A43")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(style="thin", color="CBD2D9")
    med_bot = Side(style="medium", color="243B53")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hdr_border = Border(left=thin, right=thin, top=thin, bottom=med_bot)

    def _style_sheet(ws, title, subtitle, headers, rows, widths, fmts):
        ws.views.sheetView[0].showGridLines = True
        ws["A1"] = title
        ws["A1"].font = title_font
        ws["A2"] = subtitle
        ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="52606D")
        start_r = 4
        for ci, h in enumerate(headers, 1):
            c = ws.cell(start_r, ci, h)
            c.font = hdr_font
            c.fill = hdr_fill
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = hdr_border
        ws.row_dimensions[start_r].height = 24
        for ri, rdata in enumerate(rows, start_r + 1):
            is_zebra = (ri - start_r) % 2 == 0
            for ci, val in enumerate(rdata, 1):
                c = ws.cell(ri, ci, val)
                c.font = body_font
                if is_zebra:
                    c.fill = zebra_fill
                c.border = cell_border
                if fmts[ci - 1]:
                    c.number_format = fmts[ci - 1]
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")
        ws.freeze_panes = f"A{start_r + 1}"
        for ci, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(ci)].width = w

    # Sheet 1: Drum_Stock_Ledger
    ws1 = wb.active
    ws1.title = "Drum_Stock_Ledger"
    depots = [
        ("Beauly Stores", "Highland_West"), ("Fort Augustus Yard", "Highland_West"),
        ("Inveraray Compound", "Highland_West"), ("Tain Transformer Bay", "Highland_West"),
        ("Strathaven Central Depot", "Clyde_Forth"), ("Neilston Grid Stores", "Clyde_Forth"),
        ("Portobello Fluid Store", "Clyde_Forth"), ("Grangemouth Bay 4", "Clyde_Forth"),
        ("Kintore Oil Compound", "Grampian_North"), ("Peterhead Grid Store", "Grampian_North"),
        ("Tealing Yard Dundee", "Grampian_North"), ("Elgin Substation Bay", "Grampian_North"),
        ("Eccles Border Compound", "Borders_South"), ("Galashiels Yard", "Borders_South"),
        ("Dumfries South Stores", "Borders_South"), ("Ayr Coastal Depot", "Borders_South"),
    ]
    grades = ["MIDEL_7131_Synthetic", "FR3_Natural_Ester", "Nynas_Nitro_10GBN"]
    s1_rows = []
    lot_num = 4108
    for dep, reg in depots:
        n_lots = int(rng.integers(2, 5))
        chosen_grades = rng.choice(grades, size=n_lots, replace=False if n_lots <= 3 else True)
        for gr in chosen_grades:
            lot_num += int(rng.integers(7, 29))
            drums = int(rng.integers(6, 38))
            litres = drums * 205
            unit_cost = round(float(rng.uniform(4.15, 6.85)), 2)
            stock_val = round(litres * unit_cost, 2)
            audit_d = dt.date(2027, 4, 1) + dt.timedelta(days=int(rng.integers(2, 30)))
            custodian = WD.PEOPLE[int(rng.choice([2, 3]))]
            s1_rows.append([
                f"EST_{lot_num}", dep, reg, gr, drums, litres, unit_cost, stock_val,
                audit_d.isoformat(), custodian,
            ])
    _style_sheet(
        ws1,
        "Caledonian Grid Substation Dielectric Ester Oil Stock Ledger",
        "Physical warehouse count across Scottish transmission maintenance depots as of May 2027 (GBP)",
        ["Batch_Code", "Depot_Name", "Region_Band", "Fluid_Grade", "Sealed_Drums", "Volume_Litres",
         "Unit_Cost_GBP_L", "Book_Value_GBP", "Last_Stocktake", "Depot_Custodian"],
        s1_rows,
        [14, 26, 16, 22, 14, 15, 16, 16, 15, 16],
        [None, None, None, None, "#,##0", "#,##0", "#,##0.00", "#,##0.00", None, None],
    )

    # Sheet 2: Lab_Moisture_Tests
    ws2 = wb.create_sheet("Lab_Moisture_Tests")
    s2_rows = []
    samp_id = 72011
    for _ in range(74):
        samp_id += int(rng.integers(5, 23))
        dep, reg = depots[int(rng.integers(0, len(depots)))]
        tx_no = f"SGT{int(rng.integers(1, 5))}"
        sdate = dt.date(2026, 5, 4) + dt.timedelta(days=int(rng.integers(0, 355)))
        moisture_ppm = round(float(rng.uniform(4.2, 18.6)), 1)
        bdv_kv = round(float(rng.uniform(58.4, 78.9)), 1)
        acidity = round(float(rng.uniform(0.014, 0.089)), 3)
        status = "RESAMPLE_DUE" if moisture_ppm > 15.8 else "PASS_IEC60422"
        analyst = WD.PEOPLE[int(rng.choice([2, 3]))]
        s2_rows.append([
            f"DGA_{samp_id}", sdate.isoformat(), dep, reg, tx_no,
            moisture_ppm, bdv_kv, acidity, status, analyst,
        ])
    s2_rows.sort(key=lambda r: r[1])
    _style_sheet(
        ws2,
        "Transformer Insulating Fluid Laboratory Test Register",
        "Karl Fischer moisture, dielectric breakdown voltage, and acidity screening (FY2026/27)",
        ["Sample_ID", "Sample_Date", "Substation_Depot", "Region_Band", "Transformer_Unit",
         "Moisture_ppm", "Breakdown_kV", "Acidity_mgKOH_g", "Lab_Disposition", "Reviewed_By"],
        s2_rows,
        [14, 14, 26, 16, 17, 14, 14, 16, 16, 16],
        [None, None, None, None, None, "0.0", "0.0", "0.000", None, None],
    )

    # Sheet 3: Supplier_Invoices
    ws3 = wb.create_sheet("Supplier_Invoices")
    suppliers = [
        "Forth Valley Dielectric Supplies Ltd",
        "Clydebank Transformer Fluids Ltd",
        "Aberdeen Insulating Oils Ltd",
        "Solway Industrial Lubricants Ltd",
    ]
    s3_rows = []
    inv_no = 88304
    for _ in range(41):
        inv_no += int(rng.integers(11, 47))
        idate = dt.date(2026, 4, 8) + dt.timedelta(days=int(rng.integers(0, 382)))
        sup = suppliers[int(rng.integers(0, len(suppliers)))]
        gr = grades[int(rng.integers(0, len(grades)))]
        litres = int(rng.integers(6, 26)) * 205
        rate = round(float(rng.uniform(4.25, 6.70)), 2)
        net_gbp = round(litres * rate, 2)
        vat_gbp = round(net_gbp * 0.20, 2)
        gross_gbp = round(net_gbp + vat_gbp, 2)
        approver = WD.PEOPLE[int(rng.choice([0, 2]))]
        s3_rows.append([
            f"PO_OIL_{inv_no}", idate.isoformat(), sup, gr, litres, rate, net_gbp, vat_gbp, gross_gbp, approver,
        ])
    s3_rows.sort(key=lambda r: r[1])
    _style_sheet(
        ws3,
        "Dielectric Fluid Procurement Invoices",
        "Settled purchase orders for bulk ester and mineral transformer oil replenishment (GBP)",
        ["Purchase_Order", "Invoice_Date", "Supplier_Name", "Fluid_Grade", "Litres_Delivered",
         "Rate_GBP_L", "Net_GBP", "VAT_20pct_GBP", "Gross_GBP", "Approved_By"],
        s3_rows,
        [16, 14, 34, 22, 16, 13, 14, 14, 14, 16],
        [None, None, None, None, "#,##0", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", None],
    )

    wb.save(path)
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["oil_inv"]]
    postprocess.normalize_ooxml(
        path,
        creator="Kevin Fraser",
        last_by="Jill Kelly",
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Substation Ester Oil Inventory and Lab Register",
        excel=True,
        company=WD.ORG,
    )


def _build_helicopter_patrol_csv(path, corr_meta, seed=WD.SEED):
    """Unlabelled distractor #2: Routine aerial LiDAR and infrared helicopter patrol log (FY2025/26-FY2026/27)."""
    rng = np.random.default_rng([seed, 902])
    aircraft = ["G_CGTA", "G_CGTB", "G_SCOT"]
    airfields = {
        "Highland_West": ["Inverness Dalcross", "Oban North Connel"],
        "Clyde_Forth": ["Cumbernauld Airfield", "Glasgow Heliport"],
        "Grampian_North": ["Aberdeen Dyce", "Perth Scone"],
        "Borders_South": ["Carlisle Lake District", "Edinburgh Turnhouse"],
    }
    crew_by_reg = {
        "Highland_West": ["HeliCrew-North-1", "HeliCrew-West-2"],
        "Clyde_Forth": ["HeliCrew-West-2", "HeliCrew-South-4"],
        "Grampian_North": ["HeliCrew-North-1", "HeliCrew-East-3"],
        "Borders_South": ["HeliCrew-East-3", "HeliCrew-South-4"],
    }
    skip_dates = {(12, 25), (12, 26), (1, 1), (1, 2)}
    hotspot_codes = ["NONE", "NONE", "NONE", "NONE", "SPLICE_WARM", "INSULATOR_CORONA", "VEG_CLEARANCE"]
    n_c = len(corr_meta["circuit_ids"])
    rows = []
    pat_seq = 14019
    for _ in range(318):
        pat_seq += int(rng.integers(3, 17))
        ci = int(rng.integers(0, n_c))
        cid = corr_meta["circuit_ids"][ci]
        reg = corr_meta["region_bands"][ci]
        while True:
            fdate = dt.date(2025, 4, 10) + dt.timedelta(days=int(rng.integers(0, 748)))
            if (fdate.month, fdate.day) not in skip_dates:
                break
        tail = aircraft[int(rng.integers(0, len(aircraft)))]
        base = airfields[reg][int(rng.integers(0, len(airfields[reg])))]
        fhrs = round(float(rng.uniform(0.85, 3.65)), 2)
        km_done = round(float(rng.uniform(18.0, 89.5)), 1)
        ir_code = hotspot_codes[int(rng.integers(0, len(hotspot_codes)))]
        crew = crew_by_reg[reg][int(rng.integers(0, len(crew_by_reg[reg])))]
        rows.append([
            f"PAT_{pat_seq}", fdate.isoformat(), tail, base, reg, cid,
            f"{fhrs:.2f}", f"{km_done:.1f}", ir_code, crew,
        ])
    rows.sort(key=lambda r: (r[1], r[0]))
    _write_csv(
        path,
        ["patrol_id", "flight_date", "aircraft_reg", "base_airfield", "region_band",
         "circuit_id", "flight_hours", "line_km_inspected", "ir_hotspot_code", "patrol_crew"],
        rows,
    )
    return len(rows)


def build_pack(out_dir=None, seed=WD.SEED):
    out_dir = os.path.abspath(out_dir) if out_dir else WD.TARGET_DIR
    os.makedirs(out_dir, exist_ok=True)
    worlds = WD.build_worlds(seed=seed)
    w1, w2, w3 = worlds["w1"], worlds["w2"], worlds["w3"]
    scada_load, scada_gen = worlds["scada_load"], worlds["scada_gen"]
    corr_meta = worlds["corr_meta"]
    met_dates, met_frost, met_gust = worlds["met_dates"], worlds["met_frost"], worlds["met_gust"]
    cogen_meta = worlds["cogen_meta"]
    cal = w2["cal"]

    rng_mess = np.random.default_rng([seed, 777])
    counts = {}

    # 1. operating_calendar_fy24_fy28.csv (261 rows)
    cal_rows = []
    week_start_lookup = {}
    period_dates_lookup = {}
    for fy in range(2023, 2028):
        st, nw = cal[fy]
        fyl = WD.fy_label(fy)
        for wk in range(1, nw + 1):
            ws = st + dt.timedelta(days=7 * (wk - 1))
            we = ws + dt.timedelta(days=6)
            pc = _period_code_for_week(wk, nw)
            cal_rows.append([fyl, wk, pc, ws.isoformat(), we.isoformat(), 7])
            week_start_lookup[(fy, wk)] = ws
        for pi, w0 in enumerate(WD.PERIOD_W0):
            p_st = st + dt.timedelta(days=7 * (w0 - 1))
            period_dates_lookup[(fy, pi)] = [p_st + dt.timedelta(days=k) for k in range(28)]
    _write_csv(
        os.path.join(out_dir, WD.FILES["op_cal"]),
        ["op_year", "op_week", "period_code", "week_start_date", "week_end_date", "n_days"],
        cal_rows,
    )
    counts["op_cal"] = len(cal_rows)

    # 2. hv_corridor_register.csv (420 rows; NO r_c or polarity column!)
    reg_order = rng_mess.permutation(w1["n_c"])
    corr_reg_rows = []
    for ci in reg_order:
        corr_reg_rows.append([
            corr_meta["circuit_ids"][ci],
            corr_meta["corridor_names"][ci],
            corr_meta["region_bands"][ci],
            int(w1["volt_kv"][ci]),
            f"{w1['length_km'][ci]:.2f}",
            f"{w1['rating_mw'][ci]:.2f}",
            corr_meta["commissioned_dates"][ci].isoformat(),
        ])
    _write_csv(
        os.path.join(out_dir, WD.FILES["corridor_reg"]),
        ["circuit_id", "corridor_name", "region_band", "voltage_kv", "length_km",
         "thermal_rating_mw", "commissioned_date"],
        corr_reg_rows,
    )
    counts["corridor_reg"] = len(corr_reg_rows)

    # 3. hv_bus_scada_weekly_fy24_fy27.csv (33,600 clean + ~650 Layer-1 mess rows -> ~34,250 rows)
    scada_rows = []
    sc_seq = 510042
    winter_slots = []
    for fy in WD.HIST_FYS:
        for wk in range(31, 51):  # 20 winter weeks per year -> 80 weeks total
            winter_slots.append((fy, wk, week_start_lookup[(fy, wk)]))
    assert len(winter_slots) == 80

    clean_scada = []
    for w_idx, (fy, wk, ws_d) in enumerate(winter_slots):
        fyl = WD.fy_label(fy)
        for ci in range(w1["n_c"]):
            sc_seq += int(rng_mess.integers(2, 9))
            rid = f"SCW_{sc_seq}"
            cid = _mess_key(corr_meta["circuit_ids"][ci], rng_mess, prob=0.014)
            dstr = _fmt_date(ws_d, rng_mess, uk_prob=0.11)
            row = [
                rid, fyl, wk, dstr, cid,
                f"{scada_load[ci, w_idx]:.2f}",
                f"{scada_gen[ci, w_idx]:.2f}",
                "ACTIVE",
            ]
            clean_scada.append(row)
    scada_rows.extend(clean_scada)

    # Exact duplicates (retransmitted batches with same numeric values)
    dup_idx = rng_mess.choice(len(clean_scada), size=412, replace=False)
    for di in dup_idx:
        r = list(clean_scada[di])
        # Occasionally reformat date or casing on the duplicate retransmission
        if rng_mess.random() < 0.35:
            r[4] = r[4].strip().lower()
        scada_rows.append(r)

    # Cancelled/test telemetry rows (excluded per Brief Section 6)
    for _ in range(238):
        sc_seq += int(rng_mess.integers(3, 14))
        w_idx = int(rng_mess.integers(0, 80))
        fy, wk, ws_d = winter_slots[w_idx]
        ci = int(rng_mess.integers(0, w1["n_c"]))
        st_lbl = "CANCELLED_TEST" if rng_mess.random() < 0.6 else "TEST_SWITCH"
        scada_rows.append([
            f"SCW_{sc_seq}", WD.fy_label(fy), wk, _fmt_date(ws_d, rng_mess, uk_prob=0.12),
            corr_meta["circuit_ids"][ci],
            f"{rng_mess.uniform(5.0, 95.0):.2f}",
            f"{rng_mess.uniform(5.0, 95.0):.2f}",
            st_lbl,
        ])
    # Shuffle slightly inside each year-week block to reflect async SCADA batch ingestion
    order_sc = rng_mess.permutation(len(scada_rows))
    scada_rows = [scada_rows[i] for i in order_sc]
    _write_csv(
        os.path.join(out_dir, WD.FILES["scada"]),
        ["scada_record_id", "op_year", "op_week", "week_start_date", "circuit_id",
         "bus_load_mw", "bus_gen_mw", "record_status"],
        scada_rows,
    )
    counts["scada"] = len(scada_rows)

    # 4. corridor_outages_fy24_fy27.csv (8,400 clean + ~180 Layer-1 mess rows)
    co_clean = []
    co_seq = 20411
    for i in range(len(w1["y_mwh_p"])):
        co_seq += int(rng_mess.integers(2, 11))
        ci = int(w1["c_p"][i])
        fy = int(w1["fy_p"][i])
        pi = int(w1["per_p"][i])
        co_clean.append([
            f"COR_{co_seq}",
            WD.fy_label(fy),
            WD.PERIODS[pi],
            _mess_key(corr_meta["circuit_ids"][ci], rng_mess, prob=0.015),
            f"{w1['delta_p'][i]:.4f}",
            f"{w1['y_mwh_p'][i]:.4f}",
            "ACTIVE",
        ])
    co_rows = list(co_clean)
    for di in rng_mess.choice(len(co_clean), size=112, replace=False):
        co_rows.append(list(co_clean[di]))
    for _ in range(68):
        co_seq += int(rng_mess.integers(3, 15))
        ci = int(rng_mess.integers(0, w1["n_c"]))
        fy = int(rng_mess.choice(WD.HIST_FYS))
        pi = int(rng_mess.integers(0, len(WD.PERIODS)))
        st_lbl = "CANCELLED" if rng_mess.random() < 0.55 else "TEST_SWITCH"
        co_rows.append([
            f"COR_{co_seq}", WD.fy_label(fy), WD.PERIODS[pi], corr_meta["circuit_ids"][ci],
            f"{rng_mess.uniform(-0.18, 0.18):.4f}", f"{rng_mess.uniform(0.05, 4.50):.4f}", st_lbl,
        ])
    co_rows = [co_rows[i] for i in rng_mess.permutation(len(co_rows))]
    _write_csv(
        os.path.join(out_dir, WD.FILES["corridor_out"]),
        ["outage_record_id", "op_year", "period_code", "circuit_id",
         "transfer_shift", "thermal_eue_mwh", "record_status"],
        co_rows,
    )
    counts["corridor_out"] = len(co_rows)

    # 5. winter28_corridor_transfer_outlook.csv (2,100 rows)
    plan_c_rows = []
    for i in range(len(w1["c_28"])):
        ci = int(w1["c_28"][i])
        pi = int(w1["per_28"][i])
        plan_c_rows.append([
            WD.fy_label(WD.TARGET_FY),
            WD.PERIODS[pi],
            corr_meta["circuit_ids"][ci],
            f"{w1['delta_28'][i]:.4f}",
        ])
    _write_csv(
        os.path.join(out_dir, WD.FILES["corridor_plan"]),
        ["op_year", "period_code", "circuit_id", "transfer_shift"],
        plan_c_rows,
    )
    counts["corridor_plan"] = len(plan_c_rows)

    # 6. noncorridor_outages_weekly_fy24_fy27.csv (836 clean + 24 Layer-1 mess rows; NO daily dates!)
    nc_clean = []
    nc_seq = 9104
    for r in w2["hist_weeks"]:
        fyl = WD.fy_label(r["fy"])
        for bi, rband in enumerate(WD.REGION_BANDS):
            nc_seq += int(rng_mess.integers(2, 13))
            nc_clean.append([
                f"NCO_{nc_seq}", fyl, r["w"], rband, f"{r['band_y'][bi]:.3f}", "ACTIVE",
            ])
    nc_rows = list(nc_clean)
    for di in rng_mess.choice(len(nc_clean), size=14, replace=False):
        nc_rows.append(list(nc_clean[di]))
    for _ in range(10):
        nc_seq += int(rng_mess.integers(3, 17))
        rr = w2["hist_weeks"][int(rng_mess.integers(0, len(w2["hist_weeks"])))]
        rband = WD.REGION_BANDS[int(rng_mess.integers(0, len(WD.REGION_BANDS)))]
        st_lbl = "CANCELLED" if rng_mess.random() < 0.5 else "TEST_ENTRY"
        nc_rows.append([
            f"NCO_{nc_seq}", WD.fy_label(rr["fy"]), rr["w"], rband,
            f"{rng_mess.uniform(5.0, 48.0):.3f}", st_lbl,
        ])
    nc_rows = [nc_rows[i] for i in rng_mess.permutation(len(nc_rows))]
    _write_csv(
        os.path.join(out_dir, WD.FILES["noncorr_out"]),
        ["archive_id", "op_year", "op_week", "region_band", "forced_outage_mwh", "record_status"],
        nc_rows,
    )
    counts["noncorr_out"] = len(nc_rows)

    # 7. scotland_met_daily_1997_2027.csv (43,832 clean + 120 Layer-1 mess rows -> 43,952 rows, chronologically interleaved)
    met_clean = []
    met_tagged = []
    for di, d in enumerate(met_dates):
        for zi, rband in enumerate(WD.REGION_BANDS):
            dstr = _fmt_date(d, rng_mess, uk_prob=0.06)
            row = [
                dstr, rband, f"{met_frost[di, zi]:.2f}", f"{met_gust[di, zi]:.2f}", "VALID",
            ]
            met_clean.append(row)
            met_tagged.append((d, zi * 10, row))
    for idx_d in rng_mess.choice(len(met_clean), size=74, replace=False):
        idx_i = int(idx_d)
        met_tagged.append((met_dates[idx_i // 4], (idx_i % 4) * 10 + 1, list(met_clean[idx_i])))
    for _ in range(46):
        di = int(rng_mess.integers(0, len(met_dates)))
        zi = int(rng_mess.integers(0, 4))
        st_lbl = "SENSOR_FAULT" if rng_mess.random() < 0.65 else "TEST_CAL"
        d_bad = met_dates[di]
        dstr_bad = _fmt_date(d_bad, rng_mess, uk_prob=0.10)
        raw_f = float(rng_mess.uniform(0.0, 24.0))
        raw_g = float(rng_mess.uniform(80.0, 125.0))
        # Seasonally plausible out-of-range anomalies (zero frost in warm months; anemometer fault spikes year-round)
        if d_bad.month in (5, 6, 7, 8, 9):
            bad_f = 0.00
        elif d_bad.month in (4, 10):
            bad_f = round(raw_f * 0.20, 2)
        else:
            bad_f = round(float(met_frost[di, zi]) + 6.0 + 0.5 * raw_f, 2)
        met_tagged.append((
            d_bad,
            zi * 10 + 2,
            [dstr_bad, WD.REGION_BANDS[zi], f"{bad_f:.2f}", f"{raw_g:.2f}", st_lbl],
        ))
    met_tagged.sort(key=lambda item: (item[0], item[1]))
    met_rows = [item[2] for item in met_tagged]
    _write_csv(
        os.path.join(out_dir, WD.FILES["met_daily"]),
        ["obs_date", "region_band", "frost_dd", "wind_gust_kt", "obs_status"],
        met_rows,
    )
    counts["met_daily"] = len(met_rows)

    # 8. bsp_register.csv (28 rows)
    bsp_ids = [f"BSP_{i + 1:02d}" for i in range(w3["n_b"])]
    bsp_reg_rows = []
    for bi in rng_mess.permutation(w3["n_b"]):
        nm, rband = WD.BSP_NAMES[bi]
        bsp_reg_rows.append([
            bsp_ids[bi], nm, rband,
            f"{w3['bsp_load_mw'][bi]:.2f}",
            f"{w3['bsp_weakness'][bi]:.4f}",
            f"{w3['bsp_base_faults'][bi]:.4f}",
        ])
    _write_csv(
        os.path.join(out_dir, WD.FILES["bsp_reg"]),
        ["bsp_id", "bsp_name", "region_band", "rated_load_mw", "bus_weakness_idx", "base_winter_fault_rate"],
        bsp_reg_rows,
    )
    counts["bsp_reg"] = len(bsp_reg_rows)

    # 9. bsp_soft_transfer_pilot_2024_2025.csv (2,240 clean + 50 aborted + 26 duplicates)
    pil_clean = []
    tr_seq = 61005
    pil_start = dt.date(2024, 11, 4)
    for i in range(len(w3["pil_bsp"])):
        tr_seq += int(rng_mess.integers(2, 11))
        bi = int(w3["pil_bsp"][i])
        tdate = pil_start + dt.timedelta(days=int(rng_mess.integers(0, 138)))
        arm = "ALS_FR" if int(w3["pil_arm"][i]) == 1 else "MANUAL"
        pil_clean.append([
            f"PLT_{tr_seq}", tdate.isoformat(), bsp_ids[bi], arm,
            f"{w3['pil_load_fac'][i]:.4f}",
            f"{w3['pil_sag'][i]:.4f}",
            f"{w3['pil_eue_mwh'][i]:.4f}",
            "COMPLETE",
        ])
    pil_rows = list(pil_clean)
    for idx_d in rng_mess.choice(len(pil_clean), size=26, replace=False):
        pil_rows.append(list(pil_clean[idx_d]))
    for _ in range(50):
        tr_seq += int(rng_mess.integers(3, 17))
        bi = int(rng_mess.integers(0, w3["n_b"]))
        tdate = pil_start + dt.timedelta(days=int(rng_mess.integers(0, 138)))
        arm = "ALS_FR" if rng_mess.random() < 0.5 else "MANUAL"
        pil_rows.append([
            f"PLT_{tr_seq}", tdate.isoformat(), bsp_ids[bi], arm,
            f"{rng_mess.uniform(0.65, 1.15):.4f}",
            f"{rng_mess.uniform(0.01, 0.045):.4f}",
            f"{rng_mess.uniform(0.4, 28.0):.4f}",
            "ABORTED_TEST",
        ])
    pil_rows = [pil_rows[i] for i in rng_mess.permutation(len(pil_rows))]
    _write_csv(
        os.path.join(out_dir, WD.FILES["bsp_pilot"]),
        ["trial_id", "trial_date", "bsp_id", "switching_arm", "load_factor",
         "bypass_sag_pu", "bsp_eue_mwh", "record_status"],
        pil_rows,
    )
    counts["bsp_pilot"] = len(pil_rows)

    # 10. bsp_live_winter_faults_fy24_fy27.csv (3,404 clean + 70 Layer-1 mess rows)
    n_f = len(w3["lf_auto"])
    fault_ids = []
    fault_dates = []
    flt_seq = 30114
    lf_clean = []
    for fi in range(n_f):
        flt_seq += int(rng_mess.integers(3, 19))
        fy = int(w3["lf_fy"][fi])
        pi = int(w3["lf_per"][fi])
        bi = int(w3["lf_bsp"][fi])
        p_days = period_dates_lookup[(fy, pi)]
        fd = p_days[int(rng_mess.integers(0, len(p_days)))]
        fid = f"FLT{str(fy + 1)[-2:]}_{flt_seq}"
        fault_ids.append(fid)
        fault_dates.append(fd)
        mode = "AUTO_RECLOSE" if int(w3["lf_auto"][fi]) == 1 else "MANUAL"
        lf_clean.append([
            fid, _fmt_date(fd, rng_mess, uk_prob=0.10), WD.fy_label(fy), WD.PERIODS[pi],
            _mess_key(bsp_ids[bi], rng_mess, prob=0.014), mode,
            f"{w3['lf_wind'][fi]:.4f}", f"{w3['lf_chp'][fi]:.4f}",
            f"{w3['lf_sag'][fi]:.4f}", f"{w3['lf_bsp_mwh'][fi]:.4f}", "ACTIVE",
        ])
    lf_rows = list(lf_clean)
    for idx_d in rng_mess.choice(len(lf_clean), size=42, replace=False):
        lf_rows.append(list(lf_clean[idx_d]))

    cancelled_fault_meta = []
    for _ in range(28):
        flt_seq += int(rng_mess.integers(5, 23))
        fy = int(rng_mess.choice(WD.HIST_FYS))
        pi = int(rng_mess.integers(0, len(WD.PERIODS)))
        bi = int(rng_mess.integers(0, w3["n_b"]))
        p_days = period_dates_lookup[(fy, pi)]
        fd = p_days[int(rng_mess.integers(0, len(p_days)))]
        fid = f"FLT{str(fy + 1)[-2:]}_{flt_seq}"
        st_lbl = "CANCELLED" if rng_mess.random() < 0.55 else "TEST_SWITCH"
        mode = "AUTO_RECLOSE" if rng_mess.random() < 0.45 else "MANUAL"
        lf_rows.append([
            fid, _fmt_date(fd, rng_mess, uk_prob=0.10), WD.fy_label(fy), WD.PERIODS[pi],
            bsp_ids[bi], mode,
            f"{rng_mess.uniform(0.20, 0.85):.4f}", f"{rng_mess.uniform(0.40, 0.92):.4f}",
            f"{rng_mess.uniform(0.08, 0.72):.4f}", f"{rng_mess.uniform(1.0, 24.0):.4f}", st_lbl,
        ])
        cancelled_fault_meta.append((fid, fd, bi, st_lbl))

    lf_rows = [lf_rows[i] for i in rng_mess.permutation(len(lf_rows))]
    _write_csv(
        os.path.join(out_dir, WD.FILES["bsp_live"]),
        ["fault_id", "fault_date", "op_year", "period_code", "bsp_id", "switching_mode",
         "wind_share", "chp_load_factor", "voltage_sag_pu", "bsp_eue_mwh", "record_status"],
        lf_rows,
    )
    counts["bsp_live"] = len(lf_rows)

    # 11. dno_embedded_cogen_register.csv (196 rows)
    cg_reg_rows = []
    for gi in rng_mess.permutation(len(w3["g_bsp"])):
        bi = int(w3["g_bsp"][gi])
        rk = int(w3["g_relay"][gi])
        cg_reg_rows.append([
            cogen_meta["cogen_ids"][gi],
            bsp_ids[bi],
            cogen_meta["site_names"][gi],
            cogen_meta["sectors"][gi],
            WD.RELAY_CLASSES[rk],
            f"{w3['g_mw'][gi]:.4f}",
        ])
    _write_csv(
        os.path.join(out_dir, WD.FILES["cogen_reg"]),
        ["cogen_id", "bsp_id", "site_name", "sector", "relay_class", "rated_mw"],
        cg_reg_rows,
    )
    counts["cogen_reg"] = len(cg_reg_rows)

    # 12. dno_embedded_cogen_fault_log_fy24_fy27.csv (23,828 clean + ~420 Layer-1 mess rows -> ~24,250 rows)
    cg_clean = []
    log_seq = 801023
    for i in range(len(w3["cg_trip"])):
        log_seq += int(rng_mess.integers(2, 9))
        fi = int(w3["cg_fault_idx"][i])
        gi = int(w3["cg_id"][i])
        bi = int(w3["cg_bsp"][i])
        cg_clean.append([
            f"DLOG_{log_seq}",
            fault_ids[fi],
            _fmt_date(fault_dates[fi], rng_mess, uk_prob=0.10),
            _mess_key(cogen_meta["cogen_ids"][gi], rng_mess, prob=0.015),
            _mess_key(bsp_ids[bi], rng_mess, prob=0.012),
            int(w3["cg_trip"][i]),
            f"{w3['cg_mwh'][i]:.4f}",
            "ACTIVE",
        ])
    cg_rows = list(cg_clean)
    for idx_d in rng_mess.choice(len(cg_clean), size=236, replace=False):
        r = list(cg_clean[idx_d])
        if rng_mess.random() < 0.30:
            r[3] = r[3].strip().lower()
        cg_rows.append(r)

    # Add corresponding cancelled/test rows for the cancelled live faults (28 * 7 = 196 rows)
    for fid, fd, bi, st_lbl in cancelled_fault_meta:
        g_ids = np.where(w3["g_bsp"] == bi)[0]
        for gi in g_ids:
            log_seq += int(rng_mess.integers(2, 11))
            tr_v = int(rng_mess.random() < 0.35)
            mwh_v = round(float(rng_mess.uniform(0.3, 2.8)), 4) if tr_v else 0.0
            cg_rows.append([
                f"DLOG_{log_seq}", fid, _fmt_date(fd, rng_mess, uk_prob=0.10),
                cogen_meta["cogen_ids"][int(gi)], bsp_ids[bi], tr_v, f"{mwh_v:.4f}", st_lbl,
            ])

    cg_rows = [cg_rows[i] for i in rng_mess.permutation(len(cg_rows))]
    _write_csv(
        os.path.join(out_dir, WD.FILES["cogen_log"]),
        ["log_entry_id", "fault_id", "fault_date", "cogen_id", "bsp_id",
         "relay_tripped", "restart_outage_mwh", "record_status"],
        cg_rows,
    )
    counts["cogen_log"] = len(cg_rows)

    # 13. winter28_bsp_operating_outlook.csv (140 rows)
    bsp_plan_rows = []
    for pi, pcode in enumerate(WD.PERIODS):
        for bi in range(w3["n_b"]):
            bsp_plan_rows.append([
                WD.fy_label(WD.TARGET_FY),
                pcode,
                bsp_ids[bi],
                f"{w3['faults_28'][pi, bi]:.4f}",
                f"{w3['load_fac_28'][pi]:.4f}",
                f"{core.S3_WIND_SHARE_28[pi]:.4f}",
                f"{core.S3_CHP_LOAD_28[pi]:.4f}",
            ])
    _write_csv(
        os.path.join(out_dir, WD.FILES["bsp_plan"]),
        ["op_year", "period_code", "bsp_id", "expected_faults", "load_factor",
         "wind_share", "chp_load_factor"],
        bsp_plan_rows,
    )
    counts["bsp_plan"] = len(bsp_plan_rows)

    # 14-15. Two unlabelled distractors
    _build_oil_inventory_xlsx(os.path.join(out_dir, WD.FILES["oil_inv"]), corr_meta, seed=seed)
    counts["oil_inv"] = 1
    counts["heli_log"] = _build_helicopter_patrol_csv(os.path.join(out_dir, WD.FILES["heli_log"]), corr_meta, seed=seed)

    return counts


if __name__ == "__main__":
    info = build_pack()
    print("Pack CSV/XLSX counts:", info)
