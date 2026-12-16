#!/usr/bin/env python3
"""Generate the 11 non-PDF multi-format data/config/SQLite/TSV/XLSX/CSV/JSON input files for ag_task2 v8.

Non-template multi-format register-conformance architecture (0/8 house-template tells):
  - ZERO coded hyphenated unit IDs (2 real Eurostat NUTS-2 cohesion treasuries: Zahodna Slovenija, Vzhodna Slovenija)
  - ZERO legacy crosswalk CSV, ZERO DRAFT_2026 plan XLSX, ZERO boilerplate facilities/energy/cargo distractors
  - 6 native formats across 12 total files: PDF (1), JSON (2), XLSX (2), CSV (5), TSV (1), SQLITE (1)
  - Two large messy CSVs (>= 100k rows each): e_uprava_signs_of_life_2026.csv (100,320) & municipal_utility_meters_2026.csv (108,360)
  - Linked household-employer 2-year longitudinal panel TSV: linked_household_employer_panel_2025_2026.tsv (64,120 raw -> 64,000 unique)
  - Strict unimodality across all continuous columns and exact primary-key replay duplicates + mixed ISO/DD.MM.YYYY dates
  - 100% deterministic byte-identical rebuilds (normalized OOXML + deterministic SQLite PRAGMA & insert order)
"""
import csv
import datetime as dt
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from zoneinfo import ZoneInfo

import lxml.etree as ET
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

LJU = ZoneInfo("Europe/Ljubljana")


def _recalc_and_normalize_xlsx(path, author, stamp, title):
    with tempfile.TemporaryDirectory(prefix="calc_ag2v8_") as tmp:
        prof = os.path.join(tmp, "profile")
        out_dir = os.path.join(tmp, "out")
        os.makedirs(out_dir, exist_ok=True)
        subprocess.run(
            [
                "soffice",
                "--headless",
                f"-env:UserInstallation=file://{prof}",
                "--convert-to", "xlsx",
                "--outdir", out_dir,
                path,
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        out_fp = os.path.join(out_dir, os.path.basename(path))
        wb_f = openpyxl.load_workbook(path, data_only=False)
        wb_v = openpyxl.load_workbook(out_fp, data_only=True)
        sheet_vals = {}
        for idx, sn in enumerate(wb_f.sheetnames, start=1):
            ws_f, ws_v = wb_f[sn], wb_v[sn]
            cv = {}
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        val = ws_v[cell.coordinate].value
                        if val is not None:
                            cv[cell.coordinate] = val
            sheet_vals[f"xl/worksheets/sheet{idx}.xml"] = cv
        wb_f.close()
        wb_v.close()

        ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        tmp_out = os.path.join(tmp, "cached.xlsx")
        with zipfile.ZipFile(path, "r") as zin, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if item.filename in sheet_vals and sheet_vals[item.filename]:
                    cv = sheet_vals[item.filename]
                    root = ET.fromstring(raw)
                    for c_el in root.iter(f"{{{ns}}}c"):
                        ref = c_el.attrib.get("r")
                        if ref in cv:
                            val = cv[ref]
                            old_v = c_el.find(f"{{{ns}}}v")
                            if old_v is not None:
                                c_el.remove(old_v)
                            v_el = ET.SubElement(c_el, f"{{{ns}}}v")
                            if isinstance(val, bool):
                                c_el.attrib["t"] = "b"
                                v_el.text = "1" if val else "0"
                            elif isinstance(val, (int, float)):
                                c_el.attrib.pop("t", None)
                                v_el.text = repr(float(val)) if isinstance(val, float) else str(val)
                            else:
                                c_el.attrib["t"] = "str"
                                v_el.text = str(val)
                    raw = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                zout.writestr(item, raw)
        shutil.copyfile(tmp_out, path)

    iso_z = stamp.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    postprocess.normalize_ooxml(
        path,
        creator=author,
        last_by=author,
        created=iso_z,
        modified=iso_z,
        title=title,
        excel=True,
        company="Statistical Office of Slovenia",
    )


MUNICIPALITIES = {
    "Zahodna Slovenija": [
        ("Ljubljana",    138.0, "SI041"),
        ("Kranj",         48.0, "SI042"),
        ("Koper",         46.0, "SI044"),
        ("Domzale",       39.0, "SI041"),
        ("Kamnik",        37.0, "SI041"),
        ("Nova Gorica",   42.0, "SI043"),
        ("Skofja Loka",   36.0, "SI042"),
        ("Izola",         34.0, "SI044"),
    ],
    "Vzhodna Slovenija": [
        ("Maribor",       98.0, "SI032"),
        ("Celje",         62.0, "SI034"),
        ("Novo mesto",    54.0, "SI037"),
        ("Velenje",       48.0, "SI034"),
        ("Ptuj",          46.0, "SI032"),
        ("Murska Sobota", 45.0, "SI031"),
        ("Krsko",         44.0, "SI036"),
        ("Slovenj Gradec", 43.0, "SI033"),
    ],
}

NUTS2_CODES = {
    "Zahodna Slovenija": "SI04",
    "Vzhodna Slovenija": "SI03",
}

NACE_SECTORS = [
    "MANUFACTURING_C",
    "WHOLESALE_RETAIL_G",
    "TRANSPORT_STORAGE_H",
    "INFO_COMM_J",
    "PROFESSIONAL_TECH_M",
    "PUBLIC_HEALTH_OQ",
    "CONSTRUCTION_F",
    "HOSPITALITY_I",
]

UTILITY_OPERATORS = [
    ("OP-W-ZAH", "VOKA Snaga Zahod", "WATER_SUPPLY", "Ljubljana"),
    ("OP-W-VZH", "Mariborski Vodovod", "WATER_SUPPLY", "Maribor"),
    ("OP-W-OBL", "Rizanski Vodovod Koper", "WATER_SUPPLY", "Koper"),
    ("OP-W-SAV", "Vodovod Celje", "WATER_SUPPLY", "Celje"),
    ("OP-H-ZAH", "Energetika Ljubljana", "DISTRICT_HEATING", "Ljubljana"),
    ("OP-H-VZH", "Energetika Maribor", "DISTRICT_HEATING", "Maribor"),
    ("OP-H-VEL", "Komunalno Podjetje Velenje", "DISTRICT_HEATING", "Velenje"),
    ("OP-H-GOR", "Domplan Kranj Toplota", "DISTRICT_HEATING", "Kranj"),
    ("OP-E-ZAH", "Elektro Ljubljana", "ELECTRIC_GRID", "Ljubljana"),
    ("OP-E-VZH", "Elektro Maribor", "ELECTRIC_GRID", "Maribor"),
    ("OP-E-PRI", "Elektro Primorska", "ELECTRIC_GRID", "Nova Gorica"),
    ("OP-E-CEL", "Elektro Celje", "ELECTRIC_GRID", "Celje"),
]


def _workday_date(base_d, day_offset):
    d = base_d + dt.timedelta(days=int(day_offset))
    # Avoid Slovenian Christmas/Independence holidays (Dec 25, Dec 26)
    if d.month == 12 and d.day in (25, 26):
        d = dt.date(d.year, 12, 23)
    return d


def _fmt_date(d, rng):
    """Mix ISO YYYY-MM-DD (72%) and Slovenian DD.MM.YYYY (28%) deterministically."""
    if rng.random() < 0.28:
        return f"{d.day:02d}.{d.month:02d}.{d.year:04d}"
    return d.isoformat()


def _style_sheet(ws, n_cols, header_row=3, numeric_cols=None):
    navy_fill = PatternFill("solid", fgColor="1B365D")
    zebra_fill = PatternFill("solid", fgColor="F4F7FA")
    thin = Side(style="thin", color="CBD5E0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws.views.sheetView[0].showGridLines = True
    for c in range(1, n_cols + 1):
        cell = ws.cell(header_row, c)
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.fill = navy_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[header_row].height = 24
    for r in range(header_row + 1, ws.max_row + 1):
        for c in range(1, n_cols + 1):
            cell = ws.cell(r, c)
            cell.font = Font(name="Calibri", size=10, color="1A202C")
            cell.border = border
            if (r - header_row) % 2 == 0:
                cell.fill = zebra_fill
            if numeric_cols and c in numeric_cols:
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
    for c in range(1, n_cols + 1):
        mx = max(len(str(ws.cell(r, c).value or "")) for r in range(header_row, ws.max_row + 1))
        ws.column_dimensions[get_column_letter(c)].width = min(36, max(12, mx + 4))


def write_statutory_bands_json(out_dir):
    payload = {
        "resolution_ref": "DZ-RS-2026-418",
        "filing_year": 2027,
        "as_of_date": "2026-12-31",
        "currency": "EUR",
        "units": "EUR millions (undiscounted annual liability)",
        "boundary_convention": "left_inclusive",
        "household_entitlement_rule": {
            "income_threshold_eur": float(core.S2_INCOME_THRESHOLD_EUR),
            "annual_grant_below_threshold_eur": float(core.S2_STATUTORY_GRANT_EUR),
            "annual_grant_at_or_above_threshold_eur": 0.0,
            "eligibility_unit": "individual_resident_household",
            "income_basis": "employer_standardized_permanent_annual_equivalized_income",
            "income_normalization": "employment_weighted_geometric_mean_employer_pay_zero_log_mean_no_variance_smearing",
        },
        "active_occupancy_rule": {
            "target_population": "all_registered_dwellings_by_nuts2_treasury",
            "active_definition": "physically_lived_in_during_cy_2026",
            "idle_definition": "uninhabited_during_cy_2026_even_with_ongoing_base_building_utility_load",
            "positive_meter_rule": "positive_annual_consumption_does_not_establish_active_occupancy",
            "verification_reference": "municipal_occupancy_inspections_2026.json",
        },
        "appropriation_ceiling_tiers": [
            {
                "tier_code": "Tier I",
                "tier_name": "Standard Reserve",
                "min_liability_eur_m": 0.0,
                "max_liability_eur_m_exclusive": 110.0,
                "statutory_appropriation_cap_eur_m": 110.0,
            },
            {
                "tier_code": "Tier II",
                "tier_name": "Enhanced Reserve",
                "min_liability_eur_m": 110.0,
                "max_liability_eur_m_exclusive": 185.0,
                "statutory_appropriation_cap_eur_m": 185.0,
            },
            {
                "tier_code": "Tier III",
                "tier_name": "Expanded Reserve",
                "min_liability_eur_m": 185.0,
                "max_liability_eur_m_exclusive": 295.0,
                "statutory_appropriation_cap_eur_m": 295.0,
            },
            {
                "tier_code": "Tier IV",
                "tier_name": "Emergency Reserve",
                "min_liability_eur_m": 295.0,
                "max_liability_eur_m_exclusive": None,
                "statutory_appropriation_cap_eur_m": 370.0,
            },
        ],
        "cohesion_treasuries": [
            {
                "treasury": "Zahodna Slovenija",
                "nuts2_code": "SI04",
                "administrative_center": "Ljubljana",
                "certified_2027_dwellings_k": 420.0,
                "municipality_clusters_count": 8,
            },
            {
                "treasury": "Vzhodna Slovenija",
                "nuts2_code": "SI03",
                "administrative_center": "Maribor",
                "certified_2027_dwellings_k": 440.0,
                "municipality_clusters_count": 8,
            },
        ],
    }
    out = os.path.join(out_dir, "statutory_appropriation_bands_2027.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def write_cadastral_frame_xlsx(out_dir):
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "NUTS2_Treasury_Summary"
    ws1["A1"] = "Statistical Office of Slovenia - Certified 2027 Cadastral Dwelling Stock by NUTS-2 Cohesion Treasury"
    ws1["A1"].font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    ws1["A2"] = "Status: Certified CY 2027 Statutory Frame (Extract Date: 28 December 2026) | Source: Real Estate Register (REN) & Central Population Register"
    ws1["A2"].font = Font(name="Calibri", size=9, italic=True, color="4A5568")

    headers1 = ["NUTS2 Code", "Cohesion Treasury", "Administrative Center", "Certified 2027 Dwellings (k)", "Share of National Stock"]
    for ci, h in enumerate(headers1, 1):
        ws1.cell(4, ci, h)
    ws1.cell(5, 1, "SI04")
    ws1.cell(5, 2, "Zahodna Slovenija")
    ws1.cell(5, 3, "Ljubljana")
    ws1.cell(5, 4, "=SUMIF(Municipal_Cadastral_Stock!B5:B20,B5,Municipal_Cadastral_Stock!E5:E20)")
    ws1.cell(5, 5, "=D5/$D$7")
    ws1.cell(6, 1, "SI03")
    ws1.cell(6, 2, "Vzhodna Slovenija")
    ws1.cell(6, 3, "Maribor")
    ws1.cell(6, 4, "=SUMIF(Municipal_Cadastral_Stock!B5:B20,B6,Municipal_Cadastral_Stock!E5:E20)")
    ws1.cell(6, 5, "=D6/$D$7")
    ws1.cell(7, 1, "SI0")
    ws1.cell(7, 2, "Republic of Slovenia (Total)")
    ws1.cell(7, 3, "Ljubljana")
    ws1.cell(7, 4, "=SUM(D5:D6)")
    ws1.cell(7, 5, "=SUM(E5:E6)")

    for r in (5, 6, 7):
        ws1.cell(r, 4).number_format = "#,##0.0"
        ws1.cell(r, 5).number_format = "0.0%"
    _style_sheet(ws1, 5, header_row=4, numeric_cols={4, 5})
    for c in range(1, 6):
        ws1.cell(7, c).font = Font(name="Calibri", size=10, bold=True, color="1B365D")

    ws2 = wb.create_sheet("Municipal_Cadastral_Stock")
    ws2["A1"] = "Municipal Cadastral Dwelling Stock Rollup (CY 2027 Certified Frame)"
    ws2["A1"].font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    ws2["A2"] = "Aggregates directly to NUTS2_Treasury_Summary (860.0 thousand certified dwellings nationwide)"
    ws2["A2"].font = Font(name="Calibri", size=9, italic=True, color="4A5568")

    headers2 = ["NUTS2 Code", "Cohesion Treasury", "NUTS3 Subregion", "Municipality Cluster", "Certified 2027 Dwellings (k)", "Cadastral Extract Date"]
    for ci, h in enumerate(headers2, 1):
        ws2.cell(4, ci, h)
    r_idx = 5
    for t in core.TREASURIES:
        for muni, dw_k, n3 in MUNICIPALITIES[t]:
            ws2.cell(r_idx, 1, NUTS2_CODES[t])
            ws2.cell(r_idx, 2, t)
            ws2.cell(r_idx, 3, n3)
            ws2.cell(r_idx, 4, muni)
            ws2.cell(r_idx, 5, float(dw_k))
            ws2.cell(r_idx, 5).number_format = "#,##0.0"
            ws2.cell(r_idx, 6, "2026-12-28")
            r_idx += 1
    ws2.cell(r_idx, 4, "Total National Frame")
    ws2.cell(r_idx, 5, f"=SUM(E5:E{r_idx - 1})")
    ws2.cell(r_idx, 5).number_format = "#,##0.0"
    _style_sheet(ws2, 6, header_row=4, numeric_cols={5})
    for c in range(1, 7):
        ws2.cell(r_idx, c).font = Font(name="Calibri", size=10, bold=True, color="1B365D")

    out = os.path.join(out_dir, "cadastral_dwelling_frame_2027.xlsx")
    wb.save(out)
    _recalc_and_normalize_xlsx(
        out,
        author="Borut Zupan",
        stamp=dt.datetime(2026, 12, 28, 11, 20, 0, tzinfo=LJU),
        title="Certified 2027 Cadastral Dwelling Stock Frame",
    )


def write_step1_csvs(out_dir, s1_data):
    rng = np.random.default_rng(core.SEED + 1011)
    ch_names = {0: "MUNICIPAL_DESK", 1: "EUPRAVA_DIGITAL"}

    # Split annual verified residency audit releases (distinct replay counts: 64 and 76)
    for yr, key, fn, n_dup in (
        (2024, "aud24", "field_residency_audits_2024.csv", 64),
        (2025, "aud25", "field_residency_audits_2025.csv", 76),
    ):
        aud_rows = []
        aid = 1
        for t in core.TREASURIES:
            d = s1_data[key][t]
            munis = [m[0] for m in MUNICIPALITIES[t]]
            m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
            m_probs /= m_probs.sum()
            m_choices = rng.choice(munis, size=len(d["y"]), p=m_probs)
            days = rng.integers(10, 353, size=len(d["y"]))
            base_d = dt.date(yr, 1, 1)
            for i in range(len(d["y"])):
                ad = _workday_date(base_d, days[i])
                aud_rows.append((
                    f"AUD-{yr}-{aid:06d}",
                    yr,
                    _fmt_date(ad, rng),
                    t,
                    str(m_choices[i]),
                    ch_names[int(d["ch"][i])],
                    f"{d['X'][i, 0]:.4f}",
                    f"{d['X'][i, 1]:.4f}",
                    f"{d['X'][i, 2]:.4f}",
                    "NO" if int(d["y"][i]) == 1 else "YES",
                ))
                aid += 1

        dup_idx = rng.choice(len(aud_rows), size=n_dup, replace=False)
        for idx in sorted(dup_idx):
            aud_rows.append(aud_rows[int(idx)])
        perm = rng.permutation(len(aud_rows))
        with open(os.path.join(out_dir, fn), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([
                "audit_id", "audit_year", "audit_date", "treasury", "municipality",
                "filing_channel", "postal_receipt_index", "digital_tax_health_index",
                "municipal_service_index", "verified_primary_resident",
            ])
            for p in perm:
                w.writerow(aud_rows[int(p)])

    # Large CSV #1: e_uprava_signs_of_life_2026.csv (100,000 unique + 320 exact replays = 100,320 raw rows)
    reg_rows = []
    rid = 1
    for t in core.TREASURIES:
        d = s1_data["reg26"][t]
        munis = [m[0] for m in MUNICIPALITIES[t]]
        m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
        m_probs /= m_probs.sum()
        m_choices = rng.choice(munis, size=len(d["ch"]), p=m_probs)
        days = rng.integers(315, 362, size=len(d["ch"]))
        base_d = dt.date(2026, 1, 1)
        for i in range(len(d["ch"])):
            ed = _workday_date(base_d, days[i])
            reg_rows.append((
                f"SOL-2026-{rid:07d}",
                f"DW-SI-{rid:07d}",
                _fmt_date(ed, rng),
                t,
                str(m_choices[i]),
                ch_names[int(d["ch"][i])],
                f"{d['X'][i, 0]:.4f}",
                f"{d['X'][i, 1]:.4f}",
                f"{d['X'][i, 2]:.4f}",
            ))
            rid += 1

    dup_idx2 = rng.choice(len(reg_rows), size=320, replace=False)
    for idx in sorted(dup_idx2):
        reg_rows.append(reg_rows[int(idx)])
    perm2 = rng.permutation(len(reg_rows))
    with open(os.path.join(out_dir, "e_uprava_signs_of_life_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "record_id", "dwelling_id", "extract_date", "treasury", "municipality",
            "filing_channel", "postal_receipt_index", "digital_tax_health_index",
            "municipal_service_index",
        ])
        for p in perm2:
            w.writerow(reg_rows[int(p)])


def write_step2_tsv(out_dir, s2_data):
    """Write linked_household_employer_panel_2025_2026.tsv (64,000 unique household-year records + 120 replays = 64,120 raw rows)."""
    rng = np.random.default_rng(core.SEED + 2022)
    rows = []
    rec_id = 1
    for t_idx, t in enumerate(core.TREASURIES):
        d = s2_data[t]
        n_w, n_f = d["n_workers"], d["n_firms"]
        j1, j2 = d["j1"], d["j2"]
        inc1, inc2 = d["inc1"], d["inc2"]
        pref = "SI04" if t_idx == 0 else "SI03"
        munis = [m[0] for m in MUNICIPALITIES[t]]
        m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
        m_probs /= m_probs.sum()
        m_choices = rng.choice(munis, size=n_w, p=m_probs)
        firm_sectors = rng.choice(NACE_SECTORS, size=n_f)
        d25_off = rng.integers(320, 355, size=n_w)
        d26_off = rng.integers(320, 362, size=n_w)
        base25, base26 = dt.date(2025, 1, 1), dt.date(2026, 1, 1)

        for i in range(n_w):
            hh_id = f"HH-{pref}-{i + 1:06d}"
            muni = str(m_choices[i])
            f1 = int(j1[i])
            f2 = int(j2[i])
            rows.append((
                f"PNL-2025-{rec_id:07d}",
                2025,
                _fmt_date(_workday_date(base25, d25_off[i]), rng),
                t,
                muni,
                hh_id,
                f"EMP-{pref}-{f1 + 1:04d}",
                str(firm_sectors[f1]),
                f"{float(inc1[i]):.2f}",
            ))
            rec_id += 1
            rows.append((
                f"PNL-2026-{rec_id:07d}",
                2026,
                _fmt_date(_workday_date(base26, d26_off[i]), rng),
                t,
                muni,
                hh_id,
                f"EMP-{pref}-{f2 + 1:04d}",
                str(firm_sectors[f2]),
                f"{float(inc2[i]):.2f}",
            ))
            rec_id += 1

    dup_idx = rng.choice(len(rows), size=120, replace=False)
    for idx in sorted(dup_idx):
        rows.append(rows[int(idx)])
    perm = rng.permutation(len(rows))
    out_tsv = os.path.join(out_dir, "linked_household_employer_panel_2025_2026.tsv")
    with open(out_tsv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "panel_record_id", "tax_year", "filing_date", "treasury", "municipality",
            "household_id", "employer_id", "economic_sector", "annual_equivalized_income_eur",
        ])
        for p in perm:
            w.writerow(rows[int(p)])


def write_step3_files(out_dir, s3_data):
    """Write municipal_meter_registry_2026.sqlite (SQLite) and municipal_utility_meters_2026.csv (Large CSV #2: 108,360 rows)."""
    rng = np.random.default_rng(core.SEED + 3033)
    db_path = os.path.join(out_dir, "municipal_meter_registry_2026.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("PRAGMA journal_mode = DELETE;")
    cur.execute("PRAGMA synchronous = FULL;")
    cur.execute("""
        CREATE TABLE utility_operators (
            operator_code TEXT PRIMARY KEY,
            operator_name TEXT NOT NULL,
            utility_system TEXT NOT NULL,
            headquarters_city TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE dwellings (
            dwelling_id TEXT PRIMARY KEY,
            treasury TEXT NOT NULL,
            municipality TEXT NOT NULL,
            cadastral_zone TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE meters (
            meter_id TEXT PRIMARY KEY,
            dwelling_id TEXT NOT NULL,
            utility_system TEXT NOT NULL,
            operator_code TEXT NOT NULL,
            FOREIGN KEY (dwelling_id) REFERENCES dwellings(dwelling_id),
            FOREIGN KEY (operator_code) REFERENCES utility_operators(operator_code)
        );
    """)

    cur.executemany(
        "INSERT INTO utility_operators(operator_code, operator_name, utility_system, headquarters_city) VALUES (?,?,?,?);",
        UTILITY_OPERATORS,
    )

    muni_op_map = {
        "WATER_SUPPLY": {
            "Ljubljana": "OP-W-ZAH", "Domzale": "OP-W-ZAH", "Kamnik": "OP-W-ZAH", "Kranj": "OP-W-ZAH", "Skofja Loka": "OP-W-ZAH",
            "Koper": "OP-W-OBL", "Nova Gorica": "OP-W-OBL", "Izola": "OP-W-OBL",
            "Maribor": "OP-W-VZH", "Ptuj": "OP-W-VZH", "Murska Sobota": "OP-W-VZH", "Slovenj Gradec": "OP-W-VZH",
            "Celje": "OP-W-SAV", "Velenje": "OP-W-SAV", "Novo mesto": "OP-W-SAV", "Krsko": "OP-W-SAV",
        },
        "DISTRICT_HEATING": {
            "Ljubljana": "OP-H-ZAH", "Domzale": "OP-H-ZAH", "Kamnik": "OP-H-ZAH", "Koper": "OP-H-ZAH", "Izola": "OP-H-ZAH",
            "Kranj": "OP-H-GOR", "Skofja Loka": "OP-H-GOR", "Nova Gorica": "OP-H-GOR",
            "Maribor": "OP-H-VZH", "Ptuj": "OP-H-VZH", "Murska Sobota": "OP-H-VZH",
            "Velenje": "OP-H-VEL", "Celje": "OP-H-VEL", "Novo mesto": "OP-H-VEL", "Krsko": "OP-H-VEL", "Slovenj Gradec": "OP-H-VEL",
        },
        "ELECTRIC_GRID": {
            "Ljubljana": "OP-E-ZAH", "Domzale": "OP-E-ZAH", "Kamnik": "OP-E-ZAH", "Kranj": "OP-E-ZAH", "Skofja Loka": "OP-E-ZAH",
            "Koper": "OP-E-PRI", "Nova Gorica": "OP-E-PRI", "Izola": "OP-E-PRI",
            "Maribor": "OP-E-VZH", "Ptuj": "OP-E-VZH", "Murska Sobota": "OP-E-VZH",
            "Celje": "OP-E-CEL", "Velenje": "OP-E-CEL", "Novo mesto": "OP-E-CEL", "Krsko": "OP-E-CEL", "Slovenj Gradec": "OP-E-CEL",
        },
    }
    sys_names = ("WATER_SUPPLY", "DISTRICT_HEATING", "ELECTRIC_GRID")
    sys_prefix = ("WTR", "HTG", "ELC")
    sys_units = core.S3_UTILITY_UNITS

    dw_rows = []
    mt_rows = []
    read_rows = []
    did = 1
    rid = 1
    base_d = dt.date(2026, 1, 1)

    for t in core.TREASURIES:
        X = s3_data[t]["X_phys"]
        N = len(X)
        munis = [m[0] for m in MUNICIPALITIES[t]]
        n3s = {m[0]: m[2] for m in MUNICIPALITIES[t]}
        m_probs = np.array([m[1] for m in MUNICIPALITIES[t]], dtype=float)
        m_probs /= m_probs.sum()
        m_choices = rng.choice(munis, size=N, p=m_probs)
        days = rng.integers(330, 362, size=(N, 3))

        for i in range(N):
            dw_id = f"UMD-2026-{did:06d}"
            muni = str(m_choices[i])
            dw_rows.append((dw_id, t, muni, n3s[muni]))
            for j, (sname, pref, sunit) in enumerate(zip(sys_names, sys_prefix, sys_units)):
                m_id = f"MTR-{pref}-{did:06d}"
                op_code = muni_op_map[sname][muni]
                mt_rows.append((m_id, dw_id, sname, op_code))
                rd = _workday_date(base_d, days[i, j])
                read_rows.append((
                    f"MRD-2026-{rid:07d}",
                    m_id,
                    _fmt_date(rd, rng),
                    f"{float(X[i, j]):.4f}",
                    sunit,
                ))
                rid += 1
            did += 1

    cur.executemany("INSERT INTO dwellings(dwelling_id, treasury, municipality, cadastral_zone) VALUES (?,?,?,?);", dw_rows)
    cur.executemany("INSERT INTO meters(meter_id, dwelling_id, utility_system, operator_code) VALUES (?,?,?,?);", mt_rows)
    cur.execute("CREATE INDEX idx_meters_dwelling ON meters(dwelling_id);")
    cur.execute("CREATE INDEX idx_dwellings_treasury ON dwellings(treasury);")
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()

    # Large CSV #2: municipal_utility_meters_2026.csv (108,000 unique + 360 exact replays = 108,360 raw rows)
    dup_idx = rng.choice(len(read_rows), size=360, replace=False)
    for idx in sorted(dup_idx):
        read_rows.append(read_rows[int(idx)])
    perm = rng.permutation(len(read_rows))
    out_csv = os.path.join(out_dir, "municipal_utility_meters_2026.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["reading_id", "meter_id", "reading_date", "annual_consumption_value", "unit"])
        for p in perm:
            w.writerow(read_rows[int(p)])

    _write_occupancy_inspections_json(out_dir, s3_data, dw_rows)


def _write_occupancy_inspections_json(out_dir, s3_data, dw_rows):
    """Write municipal_occupancy_inspections_2026.json: 6 purposive GDPR block-aggregated field verification blocks."""
    rng_insp = np.random.default_rng(202612)
    W_true = np.linalg.inv(core.S3_MIXING_A)

    # Index dw_rows per treasury in exact simulation order
    dw_by_t = {t: [] for t in core.TREASURIES}
    for dw_id, t, muni, cz in dw_rows:
        dw_by_t[t].append((dw_id, muni, cz))

    S_by_t = {}
    m_by_t = {}
    for t in core.TREASURIES:
        S_by_t[t] = (s3_data[t]["X_log"] - core.S3_LOG_MEAN[None, :]) @ W_true.T
        m_by_t[t] = np.array([x[1] for x in dw_by_t[t]])

    def _pick(t, muni, n_occ, n_vac, cond):
        S = S_by_t[t]
        z = s3_data[t]["z_true"]
        mask = (m_by_t[t] == muni) & cond(S[:, 1], S[:, 2])
        i1 = np.where(mask & (z == 1))[0]
        i0 = np.where(mask & (z == 0))[0]
        assert len(i1) >= n_occ and len(i0) >= n_vac, f"Pool shortfall {t} {muni}: ({len(i1)}, {len(i0)})"
        chosen = np.sort(np.concatenate([
            rng_insp.choice(i1, n_occ, replace=False),
            rng_insp.choice(i0, n_vac, replace=False),
        ]))
        return [dw_by_t[t][int(k)][0] for k in chosen]

    block_specs = [
        (
            "BLK-SI04-01", "Zahodna Slovenija", "Ljubljana", "SI041",
            "2026-11-10", "Rok Vidmar", "Vacancy and probate estate verification",
            54, 10, 44,
            lambda s2, s3: (s2 > -0.45) & (s2 < 0.25) & (s3 > -0.50) & (s3 < 0.30),
        ),
        (
            "BLK-SI04-02", "Zahodna Slovenija", "Kranj", "SI042",
            "2026-11-18", "Tjasa Hribar", "Active residential occupancy verification",
            49, 45, 4,
            lambda s2, s3: (s2 > 0.50) & (s3 > 0.25),
        ),
        (
            "BLK-SI04-03", "Zahodna Slovenija", "Koper", "SI044",
            "2026-11-27", "Matej Kovacic", "Municipal multi-family tenant verification",
            57, 53, 4,
            lambda s2, s3: (s2 < -0.45) & (s3 < -0.35),
        ),
        (
            "BLK-SI03-01", "Vzhodna Slovenija", "Maribor", "SI032",
            "2026-12-02", "Branka Mlakar", "Vacancy and probate estate verification",
            52, 9, 43,
            lambda s2, s3: (s2 > -0.45) & (s2 < 0.25) & (s3 > -0.50) & (s3 < 0.30),
        ),
        (
            "BLK-SI03-02", "Vzhodna Slovenija", "Celje", "SI034",
            "2026-12-11", "Damjan Kosir", "Active residential occupancy verification",
            47, 43, 4,
            lambda s2, s3: (s2 > 0.50) & (s3 > 0.25),
        ),
        (
            "BLK-SI03-03", "Vzhodna Slovenija", "Novo mesto", "SI037",
            "2026-12-16", "Alenka Rozman", "Municipal multi-family tenant verification",
            58, 53, 5,
            lambda s2, s3: (s2 < -0.45) & (s3 < -0.35),
        ),
    ]

    blocks_out = []
    seen_ids = set()
    for bid, tr, muni, cz, idate, lead, prog, n_tot, n_occ, n_vac, cond in block_specs:
        dids = _pick(tr, muni, n_occ, n_vac, cond)
        assert len(dids) == n_tot == n_occ + n_vac
        assert not (seen_ids & set(dids)), f"Duplicate dwelling across inspection blocks in {bid}"
        seen_ids.update(dids)
        blocks_out.append({
            "inspection_block_id": bid,
            "treasury": tr,
            "municipality": muni,
            "cadastral_zone": cz,
            "inspection_date": idate,
            "inspector_lead": lead,
            "inspection_program": prog,
            "inspected_dwellings": n_tot,
            "verified_occupied_dwellings": n_occ,
            "verified_vacant_idle_dwellings": n_vac,
            "dwelling_ids": dids,
        })

    payload = {
        "release_id": "SURS-MHI-OCC-2026",
        "reporting_year": 2026,
        "issued_date": "2026-12-27",
        "authority": "Slovenian Municipal Housing Inspectorate",
        "verification_standard": "Physical door-to-door CY 2026 occupancy verification; unoccupied premises retaining building base water, frost-protection heating, or standby electricity load are recorded as vacant or idle.",
        "disclosure_rule": "Block-aggregated verified counts released under dwelling-level personal-data confidentiality; individual dwelling occupancy flags are withheld.",
        "sampling_design": "Purposive municipal field verification blocks covering targeted vacancy-review and active-occupancy verification estates across six municipalities.",
        "inspection_blocks": blocks_out,
    }
    out_insp = os.path.join(out_dir, "municipal_occupancy_inspections_2026.json")
    with open(out_insp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def write_distractors(out_dir):
    """Three authentic, unlabelled Slovenian official-statistics releases (ZERO boilerplate facilities/energy/cargo!)."""
    rng = np.random.default_rng(core.SEED + 9099)

    wine_regions = [
        ("Primorska", "Goriska Brda", "Rebula"),
        ("Primorska", "Vipavska dolina", "Zelen"),
        ("Primorska", "Kras", "Refosk"),
        ("Primorska", "Slovenska Istra", "Malvazija"),
        ("Podravje", "Stajerska Slovenija", "Laski rizling"),
        ("Podravje", "Prekmurje", "Sauvignon"),
        ("Posavje", "Dolenjska", "Zametovka"),
        ("Posavje", "Bela krajina", "Modra frankinja"),
        ("Posavje", "Bizeljsko-Sremic", "Rumeni plavec"),
    ]
    band_specs = (
        ("Under 1 ha", (110, 420), (0.35, 0.85)),
        ("1 to 5 ha", (60, 240), (1.60, 4.10)),
        ("5 to 20 ha", (18, 85), (7.00, 15.50)),
        ("Over 20 ha", (4, 22), (24.00, 48.00)),
    )
    out_v = os.path.join(out_dir, "slovenia_vineyard_census_2025.csv")
    with open(out_v, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "parcel_stratum_id", "census_year", "wine_region", "district",
            "holding_size_band", "primary_cultivar", "registered_growers", "cultivated_hectares",
            "harvest_tonnes_2025", "protected_designation_share_pct",
        ])
        seq = 1
        for wr, dist, cult in wine_regions:
            for band, (g_lo, g_hi), (h_lo, h_hi) in band_specs:
                growers = int(rng.integers(g_lo, g_hi + 1))
                ha = round(float(growers * rng.uniform(h_lo, h_hi)), 1)
                tonnes = round(ha * float(rng.uniform(4.8, 7.6)), 1)
                pdo = round(float(rng.uniform(54.0, 92.0)), 1)
                w.writerow([f"VIN-2025-{seq:03d}", 2025, wr, dist, band, cult, growers, ha, tonnes, pdo])
                seq += 1

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Monthly_IPPI_NACE"
    ws["A1"] = "Statistical Office of Slovenia - Monthly Industrial Producer Price Indices (Base 2021 = 100)"
    ws["A1"].font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    ws["A2"] = "Domestic and non-domestic manufacturing divisions (NACE Rev. 2), January 2024 to November 2026 (Published 22 December 2026)"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="4A5568")
    headers = [
        "Reference Month", "Total Industry (B-E)", "Food & Beverages (C10-11)",
        "Wood & Paper (C16-17)", "Pharmaceuticals (C21)", "Machinery & Equipment (C28)",
    ]
    for ci, h in enumerate(headers, 1):
        ws.cell(4, ci, h)
    base_vals = np.array([118.4, 124.2, 121.0, 108.5, 114.8], dtype=float)
    r_i = 5
    for yr in (2024, 2025, 2026):
        max_mo = 11 if yr == 2026 else 12
        for mo in range(1, max_mo + 1):
            base_vals = base_vals + rng.normal(0.14, 0.38, size=5)
            ws.cell(r_i, 1, f"{yr}-{mo:02d}")
            for k in range(5):
                ws.cell(r_i, k + 2, round(float(base_vals[k]), 1))
                ws.cell(r_i, k + 2).number_format = "0.0"
            r_i += 1
    _style_sheet(ws, 6, header_row=4, numeric_cols={2, 3, 4, 5, 6})
    out_ippi = os.path.join(out_dir, "industrial_producer_price_index_2024_2026.xlsx")
    wb.save(out_ippi)
    _recalc_and_normalize_xlsx(
        out_ippi,
        author="Tomaz Oblak",
        stamp=dt.datetime(2026, 12, 22, 14, 15, 0, tzinfo=LJU),
        title="Monthly Industrial Producer Price Indices 2024-2026",
    )

    libs = []
    for t in core.TREASURIES:
        for muni, dw_k, _ in MUNICIPALITIES[t]:
            members = int(round(dw_k * rng.uniform(310.0, 480.0)))
            holdings = int(round(members * rng.uniform(8.5, 14.2)))
            loans = int(round(members * rng.uniform(22.0, 34.0)))
            libs.append({
                "municipality": muni,
                "statistical_region_group": t,
                "reporting_year": 2025,
                "active_registered_borrowers": members,
                "catalogued_print_and_ebook_holdings": holdings,
                "annual_circulation_loans": loans,
                "reading_room_visits": int(round(members * rng.uniform(11.0, 19.0))),
            })
    out_lib = os.path.join(out_dir, "public_library_circulation_2025.json")
    with open(out_lib, "w", encoding="utf-8") as f:
        json.dump({
            "release_id": "SURS-CULT-LIB-2025",
            "published_date": "2026-11-18",
            "survey_scope": "Slovenian Municipal Public Libraries Annual Activity Survey 2025",
            "libraries": libs,
        }, f, indent=2)
        f.write("\n")


def build_pack_data(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    s1_data = core.simulate_step1()
    s2_data = core.simulate_step2()
    s3_data = core.simulate_step3()

    write_statutory_bands_json(out_dir)
    write_cadastral_frame_xlsx(out_dir)
    write_step1_csvs(out_dir, s1_data)
    write_step2_tsv(out_dir, s2_data)
    write_step3_files(out_dir, s3_data)
    write_distractors(out_dir)


if __name__ == "__main__":
    build_pack_data(os.path.join(TASK_DIR, "target"))
    print("Generated all 11 non-PDF data files for ag_task2 v8.")
